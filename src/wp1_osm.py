"""WP1.3: OSM snapshot at the GIP reference date, cut per study area.

Steps
1. `osmium time-filter` on the Austria history file at config.OSM_SNAPSHOT_TIME,
   written WITHOUT contributor metadata (user names, ids, changesets, timestamps).
   Runs once for all of Austria; skipped if the snapshot exists (use --force).
2. Generate an osmconf.ini for GDAL's OSM driver: every key used in
   docs/klassifikation.csv plus config.OSM_ATTRIBUTE_TAGS / OSM_CONTEXT_TAGS gets
   its own column, and `area` is no longer ignored in the multipolygons layer.
3. Per area from config.STUDY_AREAS: `osmium extract` with the area polygon,
   keep only highway ways and relations, convert layers `lines` and
   `multipolygons` to a GeoPackage in EPSG:3416.

Input:  data/raw/osm/austria-internal.osh.pbf      (never modified)
        data/interim/<gebiet>.geojson               (from wp1_gebiete.py)
        docs/klassifikation.csv
Output: data/interim/osm/austria_20260430.osm.pbf
        data/interim/osm/osmconf.ini
        data/interim/osm/<gebiet>_osm.gpkg          layers lines, multipolygons

Run from the repository root inside the conda env:  python src/wp1_osm.py [--force]
"""

import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

sys.path.insert(0, str(Path(__file__).parent))
import config as C


def run(cmd):
    print("  $", " ".join(str(c) for c in cmd))
    t = time.time()
    subprocess.run([str(c) for c in cmd], check=True)
    print(f"    done in {time.time() - t:.0f}s")


def tool(name):
    """Check the tool is on PATH, then call it by its bare name.

    Passing the resolved path breaks osmium on Windows: shutil.which returns
    '...osmium.EXE', and osmium derives its subcommand from argv[0].
    """
    if shutil.which(name) is None:
        raise RuntimeError(f"{name} not found; run inside the conda env 'ip'")
    return name


# --- 1. time filter ----------------------------------------------------------
def make_snapshot(force):
    if C.OSM_SNAPSHOT.exists() and not force:
        print(f"[1] snapshot exists, skipping: {C.OSM_SNAPSHOT.relative_to(C.ROOT)}")
        return
    print(f"[1] time-filter {C.OSM_HISTORY.name} at {C.OSM_SNAPSHOT_TIME}, without metadata")
    C.OSM_DIR.mkdir(parents=True, exist_ok=True)
    run([tool("osmium"), "time-filter", C.OSM_HISTORY, C.OSM_SNAPSHOT_TIME,
         "-o", C.OSM_SNAPSHOT, "-f", "pbf,add_metadata=false", "--overwrite"])


def check_no_metadata(pbf):
    """Fail if any of the first objects still carries user/changeset metadata."""
    proc = subprocess.Popen([tool("osmium"), "cat", str(pbf), "-f", "opl"],
                            stdout=subprocess.PIPE, text=True, encoding="utf-8")
    lines = [proc.stdout.readline() for _ in range(2000)]
    proc.kill()
    # OPL fields: id, v(ersion), d(eleted), c(hangeset), t(imestamp), i(uid), u(ser).
    # Without metadata osmium still prints them empty (c0, i0, "u"), so only
    # non-zero ids or a non-empty user name count as personal data.
    meta = [l for l in lines if re.search(r" (c[1-9]\d*|i[1-9]\d*|u\S+)( |$)", l)]
    if meta:
        raise RuntimeError(f"snapshot still has metadata, e.g.: {meta[0][:120]}")
    print(f"    metadata check: first {len(lines)} objects carry no user/changeset fields")


# --- 2. osmconf.ini ----------------------------------------------------------
def classification_keys():
    k = pd.read_csv(C.KLASSIFIKATION_CSV)
    keys = set()
    for cond in k.loc[k.datensatz == "osm", "bedingung"]:
        keys |= set(re.findall(r"([a-z][a-z0-9_:]*)\s*(?:=|\bIS\b)", cond))
        keys |= set(re.findall(r"\bNOT\s+([a-z][a-z0-9_:]*)", cond))
    return sorted(keys)


def default_osmconf():
    gdal_data = Path(sys.prefix) / "Library" / "share" / "gdal"   # conda on Windows
    if not gdal_data.exists():
        gdal_data = Path(sys.prefix) / "share" / "gdal"            # conda on Linux/macOS
    return (gdal_data / "osmconf.ini").read_text(encoding="utf-8")


def write_osmconf():
    wanted = classification_keys() + C.OSM_ATTRIBUTE_TAGS + C.OSM_CONTEXT_TAGS
    text, section, out = default_osmconf(), None, []
    for line in text.splitlines():
        m = re.match(r"\[(\w+)\]", line)
        if m:
            section = m.group(1)
        if section in ("lines", "multipolygons") and line.startswith("attributes="):
            have = line.split("=", 1)[1].split(",")
            line = "attributes=" + ",".join(dict.fromkeys(have + wanted))
        if section == "multipolygons" and line.startswith("ignore="):
            items = [i for i in line.split("=", 1)[1].split(",") if i != "area"]
            line = "ignore=" + ",".join(items)
        out.append(line)
    C.OSM_CONF.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[2] wrote {C.OSM_CONF.relative_to(C.ROOT)}; keys from klassifikation.csv: "
          f"{', '.join(classification_keys())}")


# --- 3. per area -------------------------------------------------------------
def extract_area(gebiet):
    poly = C.INTERIM / f"{gebiet}.geojson"
    clip = C.OSM_DIR / f"{gebiet}.osm.pbf"
    hw = C.OSM_DIR / f"{gebiet}_hw.osm.pbf"
    gpkg = C.OSM_DIR / f"{gebiet}_osm.gpkg"
    print(f"\n[3] {gebiet}")
    run([tool("osmium"), "extract", "-p", poly, "-s", "smart", C.OSM_SNAPSHOT,
         "-o", clip, "--overwrite"])
    run([tool("osmium"), "tags-filter", clip, "wr/highway", "-o", hw, "--overwrite"])
    if gpkg.exists():
        gpkg.unlink()
    for i, layer in enumerate(["lines", "multipolygons"]):
        run([tool("ogr2ogr"), "--config", "OSM_CONFIG_FILE", C.OSM_CONF,
             "-f", "GPKG", *(["-update"] if i else []), gpkg, hw, layer,
             "-nln", layer, "-t_srs", f"EPSG:{C.TARGET_CRS}"])
    return gpkg


def describe(gebiet, gpkg):
    for layer in ["lines", "multipolygons"]:
        info = pyogrio.read_info(gpkg, layer=layer)
        print(f"  {layer}: {info['features']} features, CRS {info['crs']}")
    lines = gpd.read_file(gpkg, layer="lines")
    print(f"  lines total length {lines.length.sum() / 1000:.1f} km")
    print("  highway top 12:", lines.highway.value_counts().head(12).to_dict())
    for col in ["sidewalk", "sidewalk:left", "sidewalk:right", "sidewalk:both", "footway"]:
        if col in lines:
            print(f"  {col:15s} populated on {lines[col].notna().sum():5d} ways:",
                  lines[col].value_counts().head(5).to_dict())
    mp = gpd.read_file(gpkg, layer="multipolygons")
    if len(mp):
        print("  multipolygons by highway/area:",
              mp.groupby([mp.highway.fillna("-"), mp["area"].fillna("-")]).size().to_dict())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="redo the Austria time filter")
    args = ap.parse_args()

    make_snapshot(args.force)
    check_no_metadata(C.OSM_SNAPSHOT)
    write_osmconf()
    for gebiet in C.STUDY_AREAS:
        gpkg = extract_area(gebiet)
        describe(gebiet, gpkg)


if __name__ == "__main__":
    main()

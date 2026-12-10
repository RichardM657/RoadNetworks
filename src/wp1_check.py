"""WP1.5: verify all WP1 outputs before WP2 builds on them.

Checks, for every area in config.STUDY_AREAS:
- every layer of gebiete.gpkg, <gebiet>_osm.gpkg and <gebiet>_gip.gpkg exists,
  is in config.TARGET_CRS (read from the file) and is not empty;
- every layer actually lies at its area: its bounds overlap the area polygon
  (catches degrees mistaken for metres or unprojected data);
- street network length inside the boundary is plausible (> MIN_KM per km2 of area);
- GIP meta records the expected version.

Exits with an error listing every failed check. Run after the WP1 scripts:
    python src/wp1_check.py
"""

import sys
from pathlib import Path

import geopandas as gpd
import pyogrio
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).parent))
import config as C

MIN_KM_PER_KM2 = 2.0   # sanity floor for street length density; real values are ~10-50


def layers_to_check(gebiet):
    return [
        (C.GEBIETE_GPKG, "gebiete"),
        (C.GEBIETE_GPKG, "zaehlsprengel"),
        (C.OSM_DIR / f"{gebiet}_osm.gpkg", "lines"),
        (C.OSM_DIR / f"{gebiet}_osm.gpkg", "multipolygons"),
        (C.GIP_DIR / f"{gebiet}_gip.gpkg", "edge"),
        (C.GIP_DIR / f"{gebiet}_gip.gpkg", "linear_use"),
    ]


def main():
    failures = []
    gebiete = gpd.read_file(C.GEBIETE_GPKG, layer="gebiete")
    for gebiet in C.STUDY_AREAS:
        poly = gebiete.loc[gebiete.gebiet == gebiet].geometry.iloc[0]
        area_km2 = poly.area / 1e6
        print(f"\n[{gebiet}] {area_km2:.2f} km2")
        for path, layer in layers_to_check(gebiet):
            name = f"{path.name}:{layer}"
            if not path.exists():
                failures.append(f"{gebiet}: {path.name} missing"); print(f"  FAIL {name} missing"); continue
            info = pyogrio.read_info(path, layer=layer)
            epsg = gpd.GeoSeries([], crs=info["crs"]).crs.to_epsg() if info["crs"] else None
            ok_crs = epsg == C.TARGET_CRS
            ok_n = info["features"] > 0
            ok_loc = box(*info["total_bounds"]).intersects(poly)
            status = "ok  " if (ok_crs and ok_n and ok_loc) else "FAIL"
            print(f"  {status} {name:32s} EPSG:{epsg}  {info['features']:6d} features  at area: {ok_loc}")
            if not ok_crs: failures.append(f"{gebiet}: {name} CRS {epsg}")
            if not ok_n: failures.append(f"{gebiet}: {name} empty")
            if not ok_loc: failures.append(f"{gebiet}: {name} does not lie at the area")

        for path, layer, label in [(C.OSM_DIR / f"{gebiet}_osm.gpkg", "lines", "OSM lines"),
                                   (C.GIP_DIR / f"{gebiet}_gip.gpkg", "edge", "GIP edges")]:
            if path.exists():
                km = gpd.read_file(path, layer=layer).intersection(poly).length.sum() / 1000
                dens = km / area_km2
                flag = "ok  " if dens > MIN_KM_PER_KM2 else "FAIL"
                print(f"  {flag} {label} inside boundary: {km:.1f} km ({dens:.1f} km/km2)")
                if dens <= MIN_KM_PER_KM2:
                    failures.append(f"{gebiet}: {label} density {dens:.2f} km/km2 implausible")

        gip = C.GIP_DIR / f"{gebiet}_gip.gpkg"
        if gip.exists():
            meta = pyogrio.read_dataframe(gip, layer="meta", read_geometry=False).iloc[0]
            ok = meta.gip_version == C.GIP_VERSION_EXPECTED
            print(f"  {'ok  ' if ok else 'FAIL'} GIP version {meta.gip_version} ({meta.gip_timestamp}); "
                  f"OSM snapshot {C.OSM_SNAPSHOT_TIME}")
            if not ok:
                failures.append(f"{gebiet}: GIP version {meta.gip_version}")

    print()
    if failures:
        print("FAILED:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print("All WP1 checks passed.")


if __name__ == "__main__":
    main()

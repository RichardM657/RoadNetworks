"""WP2.2: calibrate the rule for highway=footway without a footway=* subkey.

Idea: an untagged footway that runs close to and parallel with a carriageway is
probably a sidewalk, otherwise a free-standing path. The thresholds are not
guessed but read off ways whose meaning is tagged explicitly:

  positive  highway=footway AND footway=sidewalk          (real sidewalks)
  negative  highway=path AND foot=designated AND NOT bicycle=designated
            (free-standing footpaths, same definition as in klassifikation.csv)
  candidate highway=footway AND footway IS NULL, not an area

For every way, points are sampled every FOOTWAY_SAMPLE_STEP_M; a sample counts as
"roadside" if a carriageway within D metres runs within A degrees of parallel.
A way is classified as sidewalk if at least MIN_SHARE of its samples are roadside.
The grid over D and A shows how well each setting separates positives from
negatives, and how many candidates it would turn into sidewalks.

Input:  data/interim/osm/<gebiet>_osm.gpkg  (from wp1_osm.py), all areas pooled
Output: data/processed/footway_calibration.csv       grid of rates
        data/interim/osm/<gebiet>_footway_samples.gpkg per-way metrics, for QGIS

Run: python src/wp2_footway_calibration.py
"""

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C
from geom_utils import nearest_parallel, sample_points

DIST_GRID = [4, 6, 8, 10, 12, 15, 20, 25, 30]
ANGLE_GRID = [15, 20, 30]
SHARE_GRID = [0.5, 0.7]


def groups(lines):
    hw, fw = lines.highway, lines.get("footway")
    foot, bike = lines.get("foot"), lines.get("bicycle")
    not_area = lines.get("area").ne("yes") if "area" in lines else True
    return {
        "positive": (hw == "footway") & (fw == "sidewalk"),
        "negative": (hw == "path") & (foot == "designated") & (bike != "designated"),
        "candidate": (hw == "footway") & fw.isna() & not_area,
    }


def carriageways(lines):
    svc = lines.get("service")
    m = lines.highway.isin(C.OSM_CARRIAGEWAY_HIGHWAY)
    if svc is not None:
        m &= ~svc.isin(C.OSM_CARRIAGEWAY_EXCLUDE_SERVICE)
    return lines.loc[m, "geometry"].values


def way_metrics(ways, targets):
    """Per-sample distance to nearest parallel carriageway for each angle in the grid."""
    geoms = ways.geometry.values
    pts, idx = sample_points(geoms, C.FOOTWAY_SAMPLE_STEP_M)
    out = {"way": idx}
    ang_near = None
    for a in ANGLE_GRID:
        d, ang_near = nearest_parallel(geoms[idx], pts, targets, C.CALIBRATION_SEARCH_M, a)
        out[f"dist_par_a{a}"] = d
    out["angle_nearest"] = ang_near
    return pd.DataFrame(out)


def main():
    rows, samples_all = [], []
    for gebiet in C.STUDY_AREAS:
        lines = gpd.read_file(C.OSM_DIR / f"{gebiet}_osm.gpkg", layer="lines")
        targets = carriageways(lines)
        g = groups(lines)
        print(f"[{gebiet}] carriageways {len(targets)}; "
              + ", ".join(f"{k} {int(v.sum())}" for k, v in g.items()))
        per_way = []
        for name, mask in g.items():
            ways = lines.loc[mask].reset_index(drop=True)
            if ways.empty:
                continue
            s = way_metrics(ways, targets)
            s["group"], s["gebiet"] = name, gebiet
            samples_all.append(s)
            w = ways[["osm_id", "highway", "geometry"]].copy()
            w["group"] = name
            for a in ANGLE_GRID:
                w[f"median_dist_a{a}"] = s.groupby("way")[f"dist_par_a{a}"].median().values
                for dmax in (8, 10, 12, 15):
                    w[f"share_d{dmax}_a{a}"] = (s[f"dist_par_a{a}"] <= dmax).groupby(s.way).mean().values
            per_way.append(w)
        out = C.OSM_DIR / f"{gebiet}_footway_samples.gpkg"
        if out.exists():
            out.unlink()
        gpd.GeoDataFrame(pd.concat(per_way, ignore_index=True), crs=C.TARGET_CRS).to_file(out, driver="GPKG")

    s = pd.concat(samples_all, ignore_index=True)
    s["way_key"] = s.gebiet + ":" + s.group + ":" + s.way.astype(str)

    print("\nPositives (footway=sidewalk), per sample:")
    pos = s[s.group == "positive"]
    q = [0.5, 0.75, 0.9, 0.95]
    print("  angle to nearest carriageway, quantiles", q, ":",
          np.round(pos.angle_nearest.quantile(q).values, 1))
    for a in ANGLE_GRID:
        d = pos[f"dist_par_a{a}"].replace(np.inf, np.nan)
        print(f"  distance to nearest parallel carriageway (A<={a}), quantiles:",
              np.round(d.quantile(q).values, 1), f"| none within {C.CALIBRATION_SEARCH_M:.0f} m:",
              f"{np.isinf(pos[f'dist_par_a{a}']).mean():.1%}")

    print("\nPer area, positives (A<=20): distance quantiles and recognised share at D=10 / 12, min_share 0.5")
    for gebiet in C.STUDY_AREAS:
        p = pos[pos.gebiet == gebiet]
        sh = lambda d: (p["dist_par_a20"] <= d).groupby(p.way).mean().ge(0.5).mean()
        print(f"  {gebiet:8s} ways {p.way.nunique():4d} | quantiles {q}:",
              np.round(p["dist_par_a20"].replace(np.inf, np.nan).quantile(q).values, 1),
              f"| recognised D10 {sh(10):.1%}, D12 {sh(12):.1%}")
        c = s[(s.group == "candidate") & (s.gebiet == gebiet)]
        shc = lambda d: (c["dist_par_a20"] <= d).groupby(c.way).mean().ge(0.5).mean()
        print(f"  {'':8s} candidates {c.way.nunique():4d} -> sidewalk at D10 {shc(10):.1%}, D12 {shc(12):.1%}")

    for a in ANGLE_GRID:
        for dmax in DIST_GRID:
            share = (s[f"dist_par_a{a}"] <= dmax).groupby(s.way_key).mean()
            grp = s.groupby("way_key").group.first()
            for smin in SHARE_GRID:
                is_sw = share >= smin
                r = {"angle_max": a, "dist_max": dmax, "min_share": smin}
                for name in ["positive", "negative", "candidate"]:
                    r[f"{name}_as_sidewalk"] = round(is_sw[grp == name].mean(), 3)
                rows.append(r)
    grid = pd.DataFrame(rows)
    C.PROCESSED.mkdir(parents=True, exist_ok=True)
    grid.to_csv(C.PROCESSED / "footway_calibration.csv", index=False)
    print("\nGrid (share of ways classified as sidewalk), min_share 0.5:")
    print(grid[grid.min_share == 0.5].to_string(index=False))
    print(f"\nwrote {(C.PROCESSED / 'footway_calibration.csv').relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()

"""WP1.2: study-area boundaries and their Zählsprengel, for every configured area.

Areas come from config.STUDY_AREAS; nothing area-specific is hardcoded here.

Input:  data/raw/statistik_austria/{GEM,ZSP}_<vintage>.geojson  (never modified)
Output: data/interim/gebiete.gpkg   layers `gebiete`, `zaehlsprengel` (EPSG:3416,
                                    both with a `gebiet` column)
        data/interim/<gebiet>.geojson  one polygon per area in WGS84, for osmium

Run from the repository root:  python src/wp1_gebiete.py
"""

import sys

import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import config as C


def read_layer(path):
    gdf = gpd.read_file(path)
    if gdf.crs is None:
        raise ValueError(f"{path.name} carries no CRS; refusing to guess")
    gdf["g_id"] = gdf["g_id"].str.strip()
    return gdf


def select_areas(gem):
    rows = []
    for gebiet, spec in C.STUDY_AREAS.items():
        hit = gem.loc[gem["g_name"] == spec["g_name"]]
        if len(hit) != 1:
            raise ValueError(f"{spec['g_name']!r}: expected 1 match, got {len(hit)}")
        if hit["g_id"].iloc[0] != spec["g_id"]:
            raise ValueError(f"{spec['g_name']!r}: code {hit['g_id'].iloc[0]} "
                             f"!= expected {spec['g_id']}")
        rows.append(hit.assign(gebiet=gebiet))
    out = pd.concat(rows, ignore_index=True)
    return out[["gebiet", "g_id", "g_name", "geometry"]]


def describe(gdf, label):
    print(f"\n{label}: {len(gdf)} rows, CRS {gdf.crs.to_epsg()}")
    for _, r in gdf.iterrows():
        geom = r.geometry
        parts = list(getattr(geom, "geoms", [geom]))
        holes = sum(len(p.interiors) for p in parts)
        print(f"  {r.get('gebiet', r['g_id']):8s} {r['g_name']:22s} "
              f"{geom.area / 1e6:7.2f} km2  parts={len(parts)} holes={holes} "
              f"valid={geom.is_valid}")


def main():
    gem = read_layer(C.GEM_FILE)
    zsp = read_layer(C.ZSP_FILE)
    print(f"source CRS: GEM {gem.crs.to_epsg()}, ZSP {zsp.crs.to_epsg()}")

    gebiete = select_areas(gem).to_crs(C.TARGET_CRS)
    describe(gebiete, "gebiete")

    print("\nzaehlsprengel (codes begin with the unit's code):")
    parts = []
    for gebiet, spec in C.STUDY_AREAS.items():
        zs = zsp.loc[zsp["g_id"].str.startswith(spec["g_id"]), ["g_id", "g_name", "geometry"]]
        if zs.empty:
            raise ValueError(f"{gebiet}: no Zählsprengel with prefix {spec['g_id']}")
        zs = zs.to_crs(C.TARGET_CRS).assign(gebiet=gebiet)
        area_poly = gebiete.loc[gebiete.gebiet == gebiet].geometry.iloc[0]
        union = zs.union_all()
        diff = union.symmetric_difference(area_poly).area
        print(f"  {gebiet:8s} {len(zs):4d} units, {zs.area.min()/1e6:.3f} .. "
              f"{zs.area.max()/1e6:.2f} km2; union vs. area: symmetric difference {diff:.1f} m2")
        parts.append(zs)
    zs_all = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=C.TARGET_CRS)
    zs_all = zs_all[["gebiet", "g_id", "g_name", "geometry"]]

    C.INTERIM.mkdir(parents=True, exist_ok=True)
    if C.GEBIETE_GPKG.exists():
        C.GEBIETE_GPKG.unlink()  # derived file, rebuilt completely on every run
    gebiete.to_file(C.GEBIETE_GPKG, layer="gebiete", driver="GPKG")
    zs_all.to_file(C.GEBIETE_GPKG, layer="zaehlsprengel", driver="GPKG")
    print(f"\nwrote {C.GEBIETE_GPKG.relative_to(C.ROOT)}")

    for gebiet in C.STUDY_AREAS:
        g = gebiete.loc[gebiete.gebiet == gebiet, ["gebiet", "geometry"]]
        g = g.to_crs(C.OSMIUM_CRS)
        out = C.INTERIM / f"{gebiet}.geojson"
        g.to_file(out, driver="GeoJSON")
        b = g.total_bounds
        print(f"wrote {out.relative_to(C.ROOT)}  bounds lon {b[0]:.4f}..{b[2]:.4f} "
              f"lat {b[1]:.4f}..{b[3]:.4f}")


if __name__ == "__main__":
    main()

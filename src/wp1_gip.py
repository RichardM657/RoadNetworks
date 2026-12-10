"""WP1.4: GIP network cut per study area.

Pure extraction, no classification (that is WP2, driven by klassifikation.csv).

Steps
1. Check the GeoPackage's `version` layer against config.GIP_VERSION_EXPECTED,
   so a newer download cannot silently break the vintage alignment with OSM.
2. Per area from config.STUDY_AREAS: read config.GIP_LAYERS with a spatial mask
   (mask transformed to the layer's CRS, read from the file), reproject to
   EPSG:3416, write one GeoPackage per area.
3. Check that every LINEAR_USE strip finds its EDGE in the same cut. Strips near
   the boundary can intersect the mask while their edge does not (or vice versa).

Input:  data/raw/gip/gip_network_ogd.gpkg   (never modified)
        data/interim/gebiete.gpkg           (from wp1_gebiete.py)
Output: data/interim/gip/<gebiet>_gip.gpkg  layers edge, linear_use, meta

Note: features are complete edges/strips that intersect the area; lengths
include the overhang beyond the boundary. Exact clipping happens in WP3,
identically for GIP and OSM.

Run from the repository root:  python src/wp1_gip.py
"""

import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

sys.path.insert(0, str(Path(__file__).parent))
import config as C


def check_version():
    v = pyogrio.read_dataframe(C.GIP_GPKG, layer="version", read_geometry=False)
    version, stamp = str(v.iloc[0]["Version"]), str(v.iloc[0]["Timestamp"])
    if version != C.GIP_VERSION_EXPECTED:
        raise ValueError(f"GIP version {version} != expected {C.GIP_VERSION_EXPECTED}; "
                         "update config and the OSM snapshot time together")
    print(f"GIP version {version}, timestamp {stamp}")
    return version, stamp


def main():
    version, stamp = check_version()
    gebiete = gpd.read_file(C.GEBIETE_GPKG, layer="gebiete")
    C.GIP_DIR.mkdir(parents=True, exist_ok=True)

    for gebiet in C.STUDY_AREAS:
        area = gebiete.loc[gebiete.gebiet == gebiet]
        out = C.GIP_DIR / f"{gebiet}_gip.gpkg"
        if out.exists():
            out.unlink()  # derived file, rebuilt completely
        print(f"\n[{gebiet}]")
        poly = area.geometry.iloc[0]
        frames = {}
        for layer in C.GIP_LAYERS:
            crs = pyogrio.read_info(C.GIP_GPKG, layer=layer)["crs"]
            g = gpd.read_file(C.GIP_GPKG, layer=layer, mask=area.to_crs(crs))
            g = g.to_crs(C.TARGET_CRS)
            frames[layer] = g
            inside = g.intersection(poly).length.sum()
            print(f"  {layer:10s} {len(g):6d} features, source CRS {crs} -> {C.TARGET_CRS}, "
                  f"{g.length.sum()/1000:7.1f} km ({inside/1000:.1f} km inside boundary), "
                  f"empty geoms {int(g.geometry.is_empty.sum())}")
            g.to_file(out, layer=layer.lower(), driver="GPKG")

        if {"EDGE", "LINEAR_USE"} <= frames.keys():
            edges, lu = frames["EDGE"], frames["LINEAR_USE"]
            orphan = ~lu.edge_id.isin(edges.object_id)
            print(f"  LINEAR_USE strips whose EDGE is not in the cut: {int(orphan.sum())}"
                  f" ({orphan.mean():.2%})")
            print("  EDGE construction_state:", edges.construction_state.value_counts().to_dict())
            print("  LINEAR_USE base_type top 8:", lu.base_type.value_counts().head(8).to_dict())

        meta = pd.DataFrame([{"gebiet": gebiet, "gip_version": version,
                              "gip_timestamp": stamp, "target_crs": C.TARGET_CRS,
                              "layers": ",".join(C.GIP_LAYERS)}])
        pyogrio.write_dataframe(meta, out, layer="meta", driver="GPKG")
        print(f"  wrote {out.relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()

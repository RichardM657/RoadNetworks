"""WP2.1: attribute inventory of pedestrian infrastructure in both datasets.

Scope: objects that ARE pedestrian infrastructure according to
docs/klassifikation.csv (aussage=vorhanden, entscheidung=verwenden).

OSM   own lines and areas: the inventory tags (config.OSM_ATTRIBUTE_TAGS, plus
      `segregated`) and every other key present on >= MIN_KEY_SHARE of objects.
      Axis-referenced sidewalks (sidewalk=* on carriageways): sidewalk:* subkeys.
GIP   strips (achsbezogen): LINEAR_USE fields. Edges (eigene_linie): EDGE fields
      plus the width of the strip(s) lying on the edge.

"Populated" = not null and not a placeholder (PLACEHOLDERS). Shares are given by
object count and by length. top_values shows the most frequent values so that
defaults (one value dominating) are visible.

Input:  WP1 extracts, docs/klassifikation.csv
Output: data/processed/attribute_inventory.csv
Run:    python src/wp2_attributes.py
"""

import re
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C
import classify as K

MIN_KEY_SHARE = 0.05
PLACEHOLDERS = {"", "0", "0.0", "-1", "-1.0", "None", "nan"}
SKIP_OSM = {"osm_id", "osm_way_id", "layer", "geometry", "other_tags", "z_order",
            "obj_key", "rule_id"} | set(K.RULE_COLS)
GIP_FIELDS_STRIP = ["linear_use.width_average", "linear_use.width_minimal",
                    "linear_use.offset_average", "linear_use.feature_name",
                    "linear_use.remark", "linear_use.geometry_state"]
GIP_FIELDS_EDGE = ["edge.mainname_text", "edge.feature_name", "edge.remark",
                   "edge.functional_class", "edge.edge_category", "edge.sustainer",
                   "width_from_strip"]


def parse_other_tags(s):
    if not isinstance(s, str):
        return {}
    return dict(re.findall(r'"((?:[^"\\]|\\.)*)"=>"((?:[^"\\]|\\.)*)"', s))


def populated(series):
    s = series.astype("string").str.strip()
    return s.notna() & ~s.isin(PLACEHOLDERS)


def summarise(df, cols, gebiet, datensatz, scope):
    rows = []
    length = df.length
    for c in cols:
        v = df[c] if c in df else pd.Series(pd.NA, index=df.index)
        p = populated(v)
        top = v[p].astype("string").value_counts().head(4)
        rows.append({
            "gebiet": gebiet, "datensatz": datensatz, "scope": scope, "attribut": c,
            "n_objects": len(df), "km": round(length.sum() / 1000, 1),
            "populated_count": round(p.mean(), 3) if len(df) else None,
            "populated_length": round(length[p].sum() / length.sum(), 3) if length.sum() else None,
            "top_values": "; ".join(f"{k} ({n})" for k, n in top.items()),
        })
    return rows


def osm_rows(gebiet, rules):
    res = K.pedestrian_objects(K.classify_osm(gebiet, rules))
    rows = []
    own = res[res.erfassungsform != "achsbezogen"].drop_duplicates("obj_key").copy()
    tags = own.other_tags.apply(parse_other_tags)
    extra = pd.DataFrame(list(tags), index=own.index)
    own = own.join(extra[[c for c in extra.columns if c not in own.columns]])
    inventory = C.OSM_ATTRIBUTE_TAGS + ["segregated"]
    others = [c for c in own.columns if c not in SKIP_OSM and c not in inventory
              and populated(own[c]).mean() >= MIN_KEY_SHARE]
    rows += summarise(own, inventory, gebiet, "osm", "own line / area")
    rows += summarise(own, sorted(others), gebiet, "osm", "own line / area, other keys >= 5 %")

    axis = res[res.erfassungsform == "achsbezogen"].drop_duplicates("obj_key").copy()
    if len(axis):
        t = axis.other_tags.apply(parse_other_tags)
        ex = pd.DataFrame(list(t), index=axis.index)
        sub = [c for c in ex.columns if c.startswith("sidewalk:") and
               any(c.endswith(":" + a) for a in C.OSM_ATTRIBUTE_TAGS)]
        rows += summarise(axis.join(ex[sub]), sorted(sub), gebiet, "osm",
                          "axis-referenced (sidewalk:*:attribute on carriageway)")
    return rows


def gip_rows(gebiet, rules):
    res = K.pedestrian_objects(K.classify_gip(gebiet, rules))
    strips = res[res.layer == "linear_use"].drop_duplicates("obj_key")
    edges = res[res.layer == "edge"].drop_duplicates("obj_key").copy()
    lu = gpd.read_file(C.GIP_DIR / f"{gebiet}_gip.gpkg", layer="linear_use")
    w = lu.groupby("edge_id").width_average.max()
    edges["width_from_strip"] = edges["edge.object_id"].map(w)
    return (summarise(strips, GIP_FIELDS_STRIP, gebiet, "gip", "strip on road edge (achsbezogen)")
            + summarise(edges, GIP_FIELDS_EDGE, gebiet, "gip", "pedestrian edge (eigene_linie)"))


def main():
    rules = K.load_rules()
    rows = []
    for gebiet in C.STUDY_AREAS:
        rows += osm_rows(gebiet, rules)
        rows += gip_rows(gebiet, rules)
    inv = pd.DataFrame(rows)
    C.PROCESSED.mkdir(parents=True, exist_ok=True)
    out = C.PROCESSED / "attribute_inventory.csv"
    inv.to_csv(out, index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
    for (g, d, s), part in inv.groupby(["gebiet", "datensatz", "scope"], sort=False):
        print(f"\n=== {g} | {d} | {s} | {part.n_objects.iloc[0]} objects, {part.km.iloc[0]} km")
        print(part[["attribut", "populated_count", "populated_length", "top_values"]].to_string(index=False))
    print(f"\nwrote {out.relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()

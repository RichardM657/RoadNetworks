"""Apply docs/klassifikation.csv to the WP1 extracts.

The classification is data, not code (CLAUDE.md rule 3): this module only
interprets the `bedingung` column. Supported condition syntax:

    key=value            equality (numeric columns compared as numbers)
    key IS NULL          tag/field missing
    key IN (a b c)       membership, values separated by spaces
    key                  tag/field present (so `NOT key` = missing)
    A AND B, A OR B, NOT A, ( ... )
    near_parallel_carriageway   OSM: footway runs along a carriageway (config thresholds)
    edge is road         GIP: edge form_of_way is not one of the pedestrian forms,
                         i.e. not a value used in any `edge.form_of_way` rule

Which layer a rule applies to:
    osm, erfassungsform = flaeche        -> multipolygons layer
    osm, otherwise                       -> lines layer
    gip, condition mentions linear_use.  -> strips, joined with their edge (edge.* columns)
    gip, otherwise                       -> edges (edge.* columns)

Result: one row per (object, matching rule), with the rule's columns attached.
An object can match several rules (e.g. a road with sidewalk=both and
sidewalk:left=separate); callers decide how to aggregate.
"""

import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import config as C
from geom_utils import nearest_parallel, sample_points

RULE_COLS = ["datensatz", "bedingung", "aussage", "klasse", "erfassungsform",
             "entscheidung", "begruendung"]


def load_rules():
    k = pd.read_csv(C.KLASSIFIKATION_CSV)
    k.insert(0, "rule_id", range(1, len(k) + 1))   # CSV row order, stable while the CSV is unchanged
    return k


# --- condition parser --------------------------------------------------------
TOKEN = re.compile(r"\(|\)|[^\s()=]+=[^\s()]+|[^\s()]+")


class Cond:
    """Recursive-descent evaluation of one condition on a DataFrame."""

    def __init__(self, text, df, predicates):
        text = text.replace("edge is road", "__edge_is_road__")
        self.tok = TOKEN.findall(text)
        self.i, self.df, self.pred = 0, df, predicates

    def peek(self):
        return self.tok[self.i] if self.i < len(self.tok) else None

    def take(self, expected=None):
        t = self.peek()
        if expected is not None and t != expected:
            raise ValueError(f"expected {expected!r}, got {t!r} in {' '.join(self.tok)}")
        self.i += 1
        return t

    def evaluate(self):
        m = self.expr()
        if self.peek() is not None:
            raise ValueError(f"unparsed rest {self.tok[self.i:]} in {' '.join(self.tok)}")
        return m

    def expr(self):
        m = self.term()
        while self.peek() == "OR":
            self.take(); m = m | self.term()
        return m

    def term(self):
        m = self.factor()
        while self.peek() == "AND":
            self.take(); m = m & self.factor()
        return m

    def factor(self):
        t = self.peek()
        if t == "NOT":
            self.take(); return ~self.factor()
        if t == "(":
            self.take(); m = self.expr(); self.take(")"); return m
        return self.atom()

    def col(self, key):
        if key in self.df:
            return self.df[key]
        return pd.Series(pd.NA, index=self.df.index, dtype="object")   # tag never present

    def atom(self):
        t = self.take()
        if t in self.pred:
            return self.pred[t]().reindex(self.df.index).fillna(False).astype(bool)
        if "=" in t:
            key, val = t.split("=", 1)
            return self.equals(self.col(key), val)
        if self.peek() == "IS":
            self.take(); self.take("NULL")
            return self.col(t).isna()
        if self.peek() == "IN":
            self.take(); self.take("(")
            vals = []
            while self.peek() != ")":
                vals.append(self.take())
            self.take(")")
            c = self.col(t)
            return pd.concat([self.equals(c, v) for v in vals], axis=1).any(axis=1)
        return self.col(t).notna()

    @staticmethod
    def equals(c, val):
        if pd.api.types.is_numeric_dtype(c):
            try:
                return (c == float(val)).fillna(False)
            except ValueError:
                return pd.Series(False, index=c.index)
        return (c.astype("string") == val).fillna(False).astype(bool)


def evaluate(rules, df, predicates):
    """Long table: one row per (object index, matching rule)."""
    parts = []
    for _, r in rules.iterrows():
        m = Cond(r.bedingung, df, predicates).evaluate()
        if m.any():
            hit = df.loc[m].copy()
            for c in ["rule_id"] + RULE_COLS:
                hit[c] = r[c]
            parts.append(hit)
    if not parts:
        return df.iloc[0:0]
    return pd.concat(parts)


# --- derived predicates ------------------------------------------------------
def osm_carriageways(lines):
    m = lines.highway.isin(C.OSM_CARRIAGEWAY_HIGHWAY)
    if "service" in lines:
        m &= ~lines.service.isin(C.OSM_CARRIAGEWAY_EXCLUDE_SERVICE)
    return lines.loc[m, "geometry"].values


def roadside_share(ways, carriageway_geoms, max_dist, max_angle, step=None):
    """Share of each way's sample points within max_dist of a carriageway
    that runs at most max_angle off parallel. Same function as the calibration."""
    step = step or C.FOOTWAY_SAMPLE_STEP_M
    geoms = ways.geometry.values
    pts, idx = sample_points(geoms, step)
    d, _ = nearest_parallel(geoms[idx], pts, carriageway_geoms, max_dist, max_angle)
    return pd.Series((d <= max_dist), index=None).groupby(idx).mean().set_axis(ways.index)


def osm_predicates(lines):
    cache = {}

    def near_parallel():
        if "np" not in cache:
            share = roadside_share(lines, osm_carriageways(lines),
                                   C.SIDEWALK_MAX_DIST_M, C.SIDEWALK_MAX_ANGLE_DEG)
            cache["np"] = share >= C.SIDEWALK_MIN_SHARE
        return cache["np"]

    return {"near_parallel_carriageway": near_parallel}


def gip_pedestrian_forms(rules):
    vals = set()
    for cond in rules.loc[rules.datensatz == "gip", "bedingung"]:
        if "linear_use." in cond:
            continue
        m = re.search(r"edge\.form_of_way\s*(?:=\s*(\S+)|IN\s*\(([^)]*)\))", cond)
        if m:
            vals |= {float(v) for v in (m.group(1) or m.group(2)).split()}
    return vals


# --- per dataset -------------------------------------------------------------
def classify_osm(gebiet, rules=None):
    rules = load_rules() if rules is None else rules
    r = rules[rules.datensatz == "osm"]
    gpkg = C.OSM_DIR / f"{gebiet}_osm.gpkg"
    out = []
    for layer, sel in [("lines", r.erfassungsform != "flaeche"),
                       ("multipolygons", r.erfassungsform == "flaeche")]:
        df = gpd.read_file(gpkg, layer=layer)
        df["layer"] = layer
        res = evaluate(r[sel], df, osm_predicates(df) if layer == "lines" else {})
        out.append(res)
    res = gpd.GeoDataFrame(pd.concat(out), crs=C.TARGET_CRS)
    res["obj_key"] = res.layer + ":" + res.osm_id.fillna(res.get("osm_way_id")).astype(str)
    return res


def classify_gip(gebiet, rules=None):
    rules = load_rules() if rules is None else rules
    r = rules[rules.datensatz == "gip"]
    gpkg = C.GIP_DIR / f"{gebiet}_gip.gpkg"
    edges = gpd.read_file(gpkg, layer="edge")
    lu = gpd.read_file(gpkg, layer="linear_use")
    e = edges.rename(columns={c: f"edge.{c}" for c in edges.columns if c != "geometry"})
    ped = gip_pedestrian_forms(rules)
    is_road = lambda df: (~df["edge.form_of_way"].isin(ped)) & df["edge.form_of_way"].notna()

    l = lu.rename(columns={c: f"linear_use.{c}" for c in lu.columns if c != "geometry"})
    l = l.merge(e.drop(columns="geometry"), left_on="linear_use.edge_id",
                right_on="edge.object_id", how="left")
    l = gpd.GeoDataFrame(l, geometry="geometry", crs=C.TARGET_CRS)

    strip_rules = r[r.bedingung.str.contains("linear_use.", regex=False)]
    edge_rules = r[~r.index.isin(strip_rules.index)]
    res_e = evaluate(edge_rules, e, {"__edge_is_road__": lambda: is_road(e)})
    res_e["layer"], res_e["obj_key"] = "edge", "edge:" + res_e["edge.object_id"].astype(str)
    res_l = evaluate(strip_rules, l, {"__edge_is_road__": lambda: is_road(l)})
    res_l["layer"], res_l["obj_key"] = "linear_use", "lu:" + res_l["linear_use.object_id"].astype(str)
    return gpd.GeoDataFrame(pd.concat([res_e, res_l]), crs=C.TARGET_CRS)


def pedestrian_objects(res):
    """Objects that ARE pedestrian infrastructure: rule says vorhanden, verwenden."""
    return res[(res.entscheidung == "verwenden") & (res.aussage == "vorhanden")]

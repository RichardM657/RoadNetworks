"""Central configuration: paths, study areas, CRS and analysis parameters.

Every value that is varied, checked or referred to in the report lives here,
not as a literal scattered through the scripts (CLAUDE.md, hard rule 6).
"""

from pathlib import Path

# --- Paths -------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
DOCS = ROOT / "docs"

# --- Coordinate reference systems -------------------------------------------
TARGET_CRS = 3416   # ETRS89 / Austria Lambert, for everything past WP1
OSMIUM_CRS = 4326   # osmium extract expects WGS84 polygons

# --- Boundaries (Statistik Austria WFS, one source, one vintage) -------------
BOUNDARY_VINTAGE = "20260101"
BOUNDARY_DIR = RAW / "statistik_austria"
GEM_FILE = BOUNDARY_DIR / f"GEM_{BOUNDARY_VINTAGE}.geojson"
ZSP_FILE = BOUNDARY_DIR / f"ZSP_{BOUNDARY_VINTAGE}.geojson"

# Study areas: the ONLY place where areas are defined (CLAUDE.md, rule 8).
# Key = short id used in file names and the `gebiet` column.
# g_name selects the unit in the Statistik Austria GEM layer; g_id is a
# cross-check and the prefix of the unit's Zählsprengel codes.
# Any Austrian municipality works; Vienna's districts are their own GEM units
# (codes 9xx01). To add an area: add one line here and rerun the pipeline.
STUDY_AREAS = {
    "krems":   {"g_name": "Krems an der Donau", "g_id": "30101"},
    "wien_05": {"g_name": "Wien-Margareten",    "g_id": "90501"},
}

GEBIETE_GPKG = INTERIM / "gebiete.gpkg"

# --- Classification (data, not code: CLAUDE.md rule 3) -----------------------
KLASSIFIKATION_CSV = DOCS / "klassifikation.csv"

# --- OSM ---------------------------------------------------------------------
OSM_HISTORY = RAW / "osm" / "austria-internal.osh.pbf"   # contains personal data
# Reference date shared with GIP (version layer: GIPOGD2604, 30.04.2026).
# ASSUMPTION: end of that day; docs/datenstand.md, "Vintage alignment".
OSM_SNAPSHOT_TIME = "2026-04-30T23:59:59Z"
OSM_DIR = INTERIM / "osm"
OSM_SNAPSHOT = OSM_DIR / "austria_20260430.osm.pbf"     # no contributor metadata
OSM_CONF = OSM_DIR / "osmconf.ini"                      # generated, see wp1_osm.py
# Tags that get their own column on top of the keys used in klassifikation.csv:
# the attributes inventoried in WP2 (docs/attributinventar.md) and context tags
# needed for carriageway matching in WP3. Everything else stays in other_tags.
OSM_ATTRIBUTE_TAGS = ["width", "surface", "smoothness", "incline", "lit",
                      "tactile_paving", "kerb", "wheelchair"]
OSM_CONTEXT_TAGS = ["name", "ref", "oneway", "service", "access", "layer",
                    "bridge", "tunnel", "junction", "crossing"]

# --- GIP -----------------------------------------------------------------------
GIP_GPKG = RAW / "gip" / "gip_network_ogd.gpkg"
GIP_LUT_DIR = RAW / "gip" / "lut"
# Guard against silently mixing vintages: the script stops if the GeoPackage's
# `version` layer says something else. Change together with OSM_SNAPSHOT_TIME.
GIP_VERSION_EXPECTED = "GIPOGD2604"
GIP_LAYERS = ["EDGE", "LINEAR_USE"]   # NODE, LINK, TURN_USE not needed so far
GIP_DIR = INTERIM / "gip"

# --- WP3 parameters (varied in the sensitivity analysis) ---------------------
SEGMENT_LENGTH_M = 25.0
COVERAGE_THRESHOLD = 0.5
BUFFER_WIDTH_M = None        # to be set on the inspected sample, WP3
BEARING_TOLERANCE_DEG = None # to be set on the inspected sample, WP3

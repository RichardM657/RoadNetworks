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

# Study areas: selected by name, the code is a cross-check only.
# Vienna's districts are their own units in the GEM layer (codes 9xx01).
STUDY_AREAS = {
    "krems":   {"g_name": "Krems an der Donau", "g_id": "30101"},
    "wien_05": {"g_name": "Wien-Margareten",    "g_id": "90501"},
}
# Zählsprengel codes begin with the municipality code.
ZSP_AREA = "krems"

GEBIETE_GPKG = INTERIM / "gebiete.gpkg"

# --- WP3 parameters (varied in the sensitivity analysis) ---------------------
SEGMENT_LENGTH_M = 25.0
COVERAGE_THRESHOLD = 0.5
BUFFER_WIDTH_M = None        # to be set on the inspected sample, WP3
BEARING_TOLERANCE_DEG = None # to be set on the inspected sample, WP3

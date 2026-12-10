# Project context for Claude Code

Interdisciplinary Project in Data Science (5 ECTS), TU Wien, MSc Data Science.
Supervisor: Leo Kostka. Submission: February 2027.

**What this project does:** compares the two Austrian road network datasets GIP
(official transport graph) and OpenStreetMap against each other, for pedestrian
infrastructure, in two study areas. It is a descriptive data-quality comparison,
not a modelling project.

Read `docs/00-overview.md` first. It carries the goal, the research questions and
the design decisions. The work packages each have their own file:

| File | Work package |
| --- | --- |
| `docs/01-wp1-wp2-data-and-schema.md` | WP1 data acquisition, WP2 schema harmonisation |
| `docs/02-wp3-comparison-and-matching.md` | WP3 comparison unit and matching |
| `docs/03-wp4-validation.md` | WP4 validation and indicators |
| `docs/04-wp5-reporting.md` | WP5 figures and reporting |

## Current status

WP1 data part done: boundaries, OSM and GIP extracts for both areas
(`src/wp1_gebiete.py`, `src/wp1_osm.py`, `src/wp1_gip.py`). WP2 next. See the status table in `docs/00-overview.md` and keep it current.
GIP uses the GIP 2.0 format: field names in the older parts of docs/01 are
outdated, see "Findings 2026-12-07" in WP1.4. Both datasets are aligned to the
vintage 2026-04-30 (`docs/datenstand.md`). `data/` is a junction to
`C:\data\ip-roadnetworks` (outside OneDrive).

## Hard rules

1. **`data/raw/` is immutable.** Downloads land there and are never modified,
   never overwritten, never cleaned. Derived data goes to `data/interim/`,
   results to `data/processed/`.
2. **Every number that reaches the report comes from a script in `src/`.**
   Notebooks in `notebooks/` are for exploration and may be messy, but no figure
   or table in the report may depend on one. QGIS is for looking at data only.
3. **The classification of pedestrian infrastructure is data, not code.** It
   lives in `docs/klassifikation.csv` and is read at runtime. Never hardcode tag
   lists or BASETYPE values in Python.
4. **All geometry is EPSG:3416** (ETRS89 / Austria Lambert) once past WP1. Both
   source datasets arrive in geographic coordinates (degrees), so nothing may be
   measured before transformation. Read a layer's CRS from the file; never assume
   it. `set_crs` only relabels, `to_crs` actually reprojects.
5. **Both extracts are pinned to one download date** and recorded in
   `docs/datenstand.md`. GIP updates every two months, OSM continuously; extracts
   taken weeks apart would show the time gap as a quality difference.
6. **Parameters are named constants in one place**, not scattered literals. The
   buffer width, bearing tolerance, segment length and coverage threshold are all
   varied for the sensitivity analysis, so they must be easy to change.
7. **Mark assumptions.** Where a decision is made without confirmation from the
   supervisor or the documentation, write it down as an assumption in the relevant
   docs file rather than burying it in code.
8. **Reproducible and reusable for other areas.** Study areas are defined only
   in `src/config.py` (`STUDY_AREAS`). Scripts in `src/` loop over the configured
   areas and never hardcode an area name, code or bounding box; adding a
   municipality should mean adding one entry there and rerunning. Each script
   documents its inputs and outputs and can be rerun from the raw files. Applies
   where this is possible with reasonable effort; where it is not, say so and
   record it as a limitation. Exploration code may stay area-specific.

## Stack

Python 3.12, GeoPandas, Shapely, pyogrio. `osmium-tool` on the command line for
OSM extraction. matplotlib and contextily for figures. QGIS for inspection.
Conda is the recommended environment manager because pip tends to fail on GDAL.

## Working style for this project

- Explain each step before running it, and say what the expected result is, so
  the outcome can be checked rather than trusted.
- Prefer small, inspectable steps over one long pipeline run.
- When a step produces data, print its shape and a few rows, and state whether
  that matches expectations.
- When something is ambiguous in the source data, stop and say so instead of
  picking a plausible interpretation silently. The open questions in each WP file
  exist for that reason.

# Comparing two road network datasets

Interdisciplinary Project, MSc Data Science, TU Wien. Compares GIP (the official
Austrian transport graph) against OpenStreetMap for pedestrian infrastructure, in
Krems an der Donau and Vienna's 5th district.

## Documentation

Start with [`docs/00-overview.md`](docs/00-overview.md). The work packages have
their own files in `docs/`. `CLAUDE.md` holds the project conventions.

## Setup

```bash
conda env create -f environment.yml
conda activate ip
```

All packages come from conda-forge only; mixing with Anaconda's `defaults`
channel is the usual cause of broken GDAL installs. QGIS is installed separately
(standalone installer from qgis.org).

## Running the pipeline

Scripts in `src/` are run from the repository root, in work-package order. Each
one reads only from `data/raw/` or earlier outputs and rebuilds its outputs
completely.

| Step | Script | Output |
| --- | --- | --- |
| WP1.2 boundaries | `python src/wp1_gebiete.py` | `data/interim/gebiete.gpkg`, `data/interim/<gebiet>.geojson` |
| WP1.3 OSM | `python src/wp1_osm.py` | `data/interim/osm/austria_20260430.osm.pbf` (once), `data/interim/osm/<gebiet>_osm.gpkg` |
| WP1.4 GIP | `python src/wp1_gip.py` | `data/interim/gip/<gebiet>_gip.gpkg` |
| WP1.5 check | `python src/wp1_check.py` | none; fails if any WP1 output has the wrong CRS, is empty, lies elsewhere or has the wrong GIP version |
| WP2.2 footway rule | `python src/wp2_footway_calibration.py` | `data/processed/footway_calibration.csv`, `data/interim/osm/<gebiet>_footway_samples.gpkg` |
| WP2.1 attribute inventory | `python src/wp2_attributes.py` | `data/processed/attribute_inventory.csv` (classification via `src/classify.py`) |

The table grows as scripts are added. Raw data must be fetched first, see
[`docs/datenstand.md`](docs/datenstand.md).

## Adding a study area

Study areas are defined only in `src/config.py` (`STUDY_AREAS`). To add one, add
a line with its name and code as in the Statistik Austria municipality layer
(any Austrian municipality, or a Vienna district as `Wien-<Name>`), then rerun
the pipeline. Scope limit: boundaries come from Statistik Austria and GIP covers
Austria only, so areas outside Austria are not supported.

## Layout

```
CLAUDE.md          project context and conventions
docs/              documentation, lookup tables, data vintage
data/raw/          downloads, never modified
data/interim/      clipped and reprojected
data/processed/    results
notebooks/         exploration
src/               anything that produces a report figure
```

## Data

Not in the repository, it is too large. See
[`docs/datenstand.md`](docs/datenstand.md) for the sources and how to fetch them.
All geometry is EPSG:3416 once past WP1.

## Sources and attribution

- OpenStreetMap: © OpenStreetMap contributors, ODbL
- GIP: open government data via data.gv.at
- Boundaries: Datenquelle: Statistik Austria - data.statistik.gv.at (CC BY 4.0)

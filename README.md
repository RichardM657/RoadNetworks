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

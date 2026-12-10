# Data vintage

Fill this in at download time, not later. Without it nothing is reproducible.

Both network extracts must be downloaded on the **same day**. GIP updates every
two months, OSM continuously; extracts weeks apart would show the time gap as if
it were a difference in data quality.

| File | Source | Download date | Vintage per provider | Size | Licence |
| --- | --- | --- | --- | --- | --- |
| `osm/austria-internal.osh.pbf` | Geofabrik internal server (OSM login), full history | 2026-12-07 | timestamps 2005-04-09 to 2026-11-23 (`osmium fileinfo -e`, read completely without error); **filtered to 2026-04-30** with `osmium time-filter` | 1,944,736,476 B, MD5 `095d490558a19185594c91c1e692175e` (official .md5 not fetched) | ODbL; contains personal data, see below |
| `gip/B_gip_network_ogd.zip` → `gip_network_ogd.gpkg` | open.gip.gv.at/ogd, via data.gv.at dataset "Intermodales Verkehrsreferenzsystem Österreich (GIP.at)" | 2026-12-07 | `version` layer: **GIPOGD2604, 30.04.2026**; GIP 2.0 format | 4.08 GB zip, 7.32 GB gpkg | CC BY 4.0, "Datenquelle: gip.gv.at" |
| `gip/D_lookuptabellen.zip` → `gip/lut/*.csv` | open.gip.gv.at/ogd | 2026-12-07 | CSVs dated 2026-07-08 | 0.3 MB, 20 tables | CC BY 4.0 |
| `gip/GIP_2.0_OGD_Datensatzbeschreibung.pdf`, `gip/0_dokumentation_gipat_ogd.pdf` | open.gip.gv.at/ogd | 2026-12-07 | describe GIP 2.0 format (from 2604) | | |
| `statistik_austria/GEM_20260101.geojson` | Statistik Austria WFS, layer `GEODATA:STATISTIK_AUSTRIA_GEM_20260101` | 2026-12-07 | boundaries as of 2026-01-01 | 83.8 MB, 2114 features | CC BY 4.0 |
| `statistik_austria/ZSP_20260101.geojson` | Statistik Austria WFS, layer `GEODATA:STATISTIK_AUSTRIA_ZSP_20260101` | 2026-12-07 | boundaries as of 2026-01-01 | 145.6 MB, 8842 features | CC BY 4.0 |
| `statistik_austria/GBEZ_20260101.geojson` | Statistik Austria WFS | 2026-12-07 | | 25.8 MB, 112 features | CC BY 4.0, **not used** (Gerichtsbezirke, see docs/01 WP1.2) |
| orthophotos | | | recording date matters for WP4 | | |

Boundary download URL pattern (WFS 2.0, full layer, GeoJSON, native CRS EPSG:31287):
`https://www.statistik.at/gs-open/GEODATA/ows?service=wfs&version=2.0.0&request=GetFeature&typeNames=GEODATA:STATISTIK_AUSTRIA_<LAYER>_20260101&outputFormat=application/json`

## Vintage alignment (decided 2026-12-07)

The rule "both extracts on the same day" exists to align data **vintage**. On
2026-12-07 the newest public GIP export was GIP 2604 (data as of 2026-04-30;
2606, 2608, 2610 were not published as OGD). Geofabrik's public archive has no
Austria extract between 2026-01-01 and 2026-09-01. So OSM is taken from the full
history file and cut to **2026-04-30** with `osmium time-filter`, which gives
both datasets the same reference date. Decision by the student, not yet
confirmed by the supervisor.

## Personal data in the OSM history file

`austria-internal.osh.pbf` contains user names, user ids and changeset ids of
OSM contributors (GDPR applies, Geofabrik terms: OSM-internal use only). The
project needs none of it. Handling:

- the raw file stays in `data/raw/osm/`, is never shared and never committed;
- the first processing step (`osmium time-filter`) writes its output without
  metadata (`-f pbf,add_metadata=false`), so nothing from `data/interim/` on
  carries personal data.

## Storage location

`data/` is a directory junction to `C:\data\ip-roadnetworks` (outside OneDrive,
the GIP GeoPackage alone is 7.3 GB). Paths in code are unchanged.

## Notes

- The GIP GeoPackage carries its own export vintage in the `Version` layer.
  Record that, not only the download date.
- The orthophoto recording date belongs here too: imagery older than the network
  data can make a segment look wrong when it is only out of date.
- Attribution strings to carry into the report:
  - OSM: `© OpenStreetMap contributors, ODbL`
  - Statistik Austria: `Datenquelle: Statistik Austria - data.statistik.gv.at`
  - GIP: `Datenquelle: gip.gv.at` (CC BY 4.0), with "gip.gv.at" linked to https://www.gip.gv.at/

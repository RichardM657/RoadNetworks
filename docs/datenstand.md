# Data vintage

Fill this in at download time, not later. Without it nothing is reproducible.

Both network extracts must be downloaded on the **same day**. GIP updates every
two months, OSM continuously; extracts weeks apart would show the time gap as if
it were a difference in data quality.

| File | Source | Download date | Vintage per provider | Size | Licence |
| --- | --- | --- | --- | --- | --- |
| `austria-latest.osm.pbf` | Geofabrik | | | | ODbL |
| `gip_network.gpkg` | data.gv.at | | `Version` layer in the GeoPackage | | |
| `LUT_*.csv` | data.gv.at | | | | |
| `gebiete.gpkg` | Statistik Austria WFS | | | | CC BY 4.0 |
| orthophotos | | | recording date matters for WP4 | | |

## Notes

- The GIP GeoPackage carries its own export vintage in the `Version` layer.
  Record that, not only the download date.
- The orthophoto recording date belongs here too: imagery older than the network
  data can make a segment look wrong when it is only out of date.
- Attribution strings to carry into the report:
  - OSM: `© OpenStreetMap contributors, ODbL`
  - Statistik Austria: `Datenquelle: Statistik Austria - data.statistik.gv.at`
  - GIP: per the licence stated on its data.gv.at page (record it here)

# WP1 and WP2: data acquisition and schema harmonisation

Budget: about 48 hours together. Target: finished by the end of the Christmas
break, with the open questions sent to the supervisor before Christmas.

**Why these come first:** the GIP data model is the main technical unknown of the
project, and everything in WP3 depends on how pedestrian infrastructure is
actually stored. Getting this wrong is expensive to correct later.

## Definition of done

- [x] environment set up, `osmium-tool` and QGIS working
- [x] boundaries for Krems and Vienna 5th district as one file, plus Krems Zählsprengel
- [ ] OSM extract of both areas as GeoPackage, download date recorded
- [ ] GIP extract of both areas as GeoPackage, same download date
- [ ] everything in EPSG:3416, verified rather than assumed
- [ ] `docs/datenstand.md` filled in
- [ ] `docs/attributinventar.md` filled in, intersection marked
- [ ] `docs/klassifikation.csv` filled in
- [ ] side question decided (left/right distinguishable or not)
- [ ] open questions sent to supervisor

---

## WP1.1 Environment

```bash
conda env create -f environment.yml
conda activate ip
```

`osmium-tool` is a command-line tool, not a Python package. `gdal` is listed
explicitly so `ogr2ogr` is available on the command line. Conda is recommended
over pip because GDAL dependencies frequently fail under pip, especially on
Windows. All packages come from conda-forge only (`nodefaults`).

QGIS 3.44 LTR installed separately (standalone installer). Verified 2026-12-07 on Windows 11: Python 3.12.16, GeoPandas 1.2.1, Shapely
2.2.0, pyogrio 0.13.0, GDAL 3.13.3 (OSM and GPKG drivers present), osmium-tool
1.19.0. A test point in Krems (15.60 E, 48.41 N) reprojects to EPSG:3416 as
x=567746, y=503599, which matches a hand estimate from the projection
parameters. QGIS: not yet installed.

Folder layout (already created in this repository):

```
data/raw/        downloads, never modified
data/interim/    clipped, reprojected
data/processed/  work package results
notebooks/       exploration, may be messy
src/             anything that produces a report figure
docs/            this documentation and the lookup tables
```

## WP1.2 Boundaries

Take **both areas from one source**. Same source means same vintage, same
generalisation, same CRS, and one licence to cite.

Statistik Austria serves administrative boundaries over WFS, licensed CC BY 4.0
with the attribution `Datenquelle: Statistik Austria - data.statistik.gv.at`.

```
https://www.statistik.at/gs-open/GEODATA/ows?service=wfs&version=2.0.0&request=GetCapabilities
```

Read the capabilities first to see the actual layer names. Three things are
needed:

1. **Krems an der Donau** as a municipality boundary. Filter by name, not by code,
   it is more robust. Cross-check: Krems is a Statutarstadt in Lower Austria and
   its municipality code should be 30101. Verify in the attribute rather than
   trusting it.
2. **Vienna 5th district (Margareten).** Gemeindebezirke are not explicitly listed
   on the dataset page, so either there is a layer for them in the capabilities,
   or the district is assembled from its Zählsprengel, whose codes begin with the
   district code. Dissolve them into one polygon.
3. **Zählsprengel of Krems**, needed in WP5 for the core-versus-outskirts
   breakdown. Fetch them now so there is no second trip.

Write the two study-area boundaries as one file with a `gebiet` column
(`krems`, `wien_05`). `osmium extract` needs each boundary separately as GeoJSON
in WGS84, so export those too.

**Check:** open both polygons in QGIS. Do they sit where they should, and is
Krems one connected area without holes?

### What the WFS actually offers (checked 2026-12-07)

- Layer names follow `GEODATA:STATISTIK_AUSTRIA_<TYPE>_<YYYYMMDD>`. Used: `GEM`
  (municipalities) and `ZSP` (Zählsprengel), both vintage `20260101`.
- **`GBEZ` is Gerichtsbezirke (court districts), not Gemeindebezirke.** Not used.
- **Vienna's 23 districts are their own units in the `GEM` layer** (codes
  `90101` to `92301`). Margareten is `90501 Wien-Margareten`, so no dissolving
  from Zählsprengel is needed and both areas come from the same layer.
- All layers have only `g_id`, `g_name`, `geom`. Native CRS is **EPSG:31287**
  (MGI / Austria Lambert), not WGS84. The GeoJSON carries it and pyogrio reads it.
- Zählsprengel carry no names: `g_name` equals the code.

Implemented in `src/wp1_gebiete.py`, study areas defined in `src/config.py`.
Result: Krems 51.70 km², Margareten 2.01 km², each one polygon without holes;
33 Zählsprengel in Krems (0.04 to 7.84 km²), whose union equals the municipality
exactly. Visual check in QGIS 3.44 LTR done 2026-12-07 against a web basemap:
Krems sits on the north bank of the Danube, Margareten borders Mariahilf across
the Wien river. Both as expected.

## WP1.3 OSM data

**Changed 2026-12-07:** OSM is not taken from `austria-latest` but from the full
history file `austria-internal.osh.pbf` (Geofabrik internal server, OSM login),
cut to the GIP vintage 2026-04-30 and stripped of contributor metadata in one step:

```bash
osmium time-filter data/raw/osm/austria-internal.osh.pbf 2026-04-30T00:00:00Z \
  -o data/interim/austria_20260430.osm.pbf -f pbf,add_metadata=false
```

The exact timestamp (start or end of 30 April) is still to be fixed. Everything
below then runs on `austria_20260430.osm.pbf` instead of `austria-latest.osm.pbf`.
Reason and data protection handling: `docs/datenstand.md`.

Geofabrik publishes Austria as a single extract; there are no per-province files.

```bash
cd data/raw
wget https://download.geofabrik.de/europe/austria-latest.osm.pbf
```

Record date and file size in `docs/datenstand.md` before continuing. Then clip,
once per area:

```bash
osmium extract -p data/interim/krems.geojson \
  data/raw/austria-latest.osm.pbf -o data/interim/krems.osm.pbf
osmium tags-filter data/interim/krems.osm.pbf wr/highway \
  -o data/interim/krems_hw.osm.pbf
ogr2ogr -f GPKG data/interim/krems_osm.gpkg \
  data/interim/krems_hw.osm.pbf lines
ogr2ogr -f GPKG -update data/interim/krems_osm.gpkg \
  data/interim/krems_hw.osm.pbf multipolygons
```

**Areas need their own layer.** Pedestrian zones and footways drawn as areas
(`highway=pedestrian` or `highway=footway` with `area=yes`) do not land in
`lines` but in `multipolygons`. Krems has a historic old town, so this matters.
That is why the filter is `wr/highway` and not `w/highway`: larger areas are
mapped as multipolygon relations, and a way-only filter would drop them. These
objects carry `erfassungsform=flaeche` in `docs/klassifikation.csv` and go into
the non-axis category in WP3.

**The trap that bites later:** the GDAL OSM driver writes only a fixed selection
of tags into their own columns and dumps the rest as text into `other_tags`.
`footway`, `sidewalk` and `surface` are exactly the tags needed here, and they
land in `other_tags`. Two ways out:

1. Copy the driver's `osmconf.ini`, add the wanted tags to the attribute list, and
   call `ogr2ogr --config OSM_CONFIG_FILE <your copy>`.
2. Parse `other_tags` in Python; the field holds `"key"=>"value"` pairs as text.

Prefer option 1. The tag list has to be documented explicitly in WP2 anyway, so
this keeps it in one place. The list must cover every key used in
`docs/klassifikation.csv`, including the namespaced `sidewalk:left`,
`sidewalk:right`, `sidewalk:both`, plus `footway`, `foot` and `area`, and it
must be set for both the `lines` and the `multipolygons` layer.

Overpass is useful for checking individual cases, for instance how one particular
street in Krems is tagged. Not as the primary source; the area is too large for
reliable Overpass queries.

## WP1.4 GIP data

Read the documentation first, then download, then explore. Not the other way
round.

### Findings 2026-12-07: GIP 2.0 format (read this before the rest of WP1.4)

The rest of this section was written against the old export format. Since GIP
2604 the OGD export uses the **GIP 2.0 format**; the current documentation is
`GIP_2.0_OGD_Datensatzbeschreibung.pdf` (copy in `data/raw/gip/`). What changes:

- **Open question 1 is answered:** variant B (GeoPackage) is public.
  `gip_network_ogd.gpkg` has layers `EDGE`, `NODE`, `LINK`, `LINEAR_USE`,
  `TURN_USE`, `version`. CRS EPSG:4326, read from the file.
- **Vintage:** `version` layer says `GIPOGD2604`, timestamp 30.04.2026. Newer
  exports were not published (see `docs/datenstand.md`).
- **Field names are new** (snake_case). For `LINEAR_USE`:

  | old (this doc below) | GIP 2.0 |
  | --- | --- |
  | `EDGE_ID` | `edge_id` (UUID), `edge_short_id` |
  | `EDGEPERCFROM`, `EDGEPERCTO` | `edge_percentage_from`, `edge_percentage_to` |
  | `BASETYPE` | `base_type` (resolve via `lut_base_type_*.csv`) |
  | `OFFSETAVG` | `offset_average` |
  | `WIDTHAVERAGE`, `WIDTHMIN` | `width_average`, `width_minimal` |
  | – | `length_m`, `geometry_state`, `valid_from`/`valid_to` |

  Routing export: `LinkUse` → `LINEAR_USE_PART`, `BIKEHIKE` → `BIKE_HIKE`
  (`walk_feature_tow`/`_bkw`). Joins should use the UUID `object_id`, not
  `short_id` (only unique within one object class).
- **`LINEAR_USE` has its own geometry.** The statement below that it cannot be
  filtered spatially is wrong for GIP 2.0. It can be read with a `mask` directly.
  Whether percent positions are 0–100 or 0–1 is still to be checked in the data.
- **Lookup tables** come as CSV only (20 files). **`LUT_WALK_FEATURE` is missing**
  from the zip although the documentation lists it; only needed if `BIKE_HIKE`
  from the routing export is used for the cross-check.
- `construction_state` matters: only `5` (aktiv) is a built, usable element.
  Filtering on it is an assumption to confirm.

### First look at Krems (2026-12-10, exploration only, not yet a `src/` script)

Read with `mask` from the GeoPackage, reprojected to EPSG:3416:

- `EDGE`: 3143 edges, 562.8 km (plausible "few hundred km"); construction_state
  5 = 3125, 3 (Planung) = 17, 2 (Bau) = 1.
- `LINEAR_USE`: 4512 strips, all LineString, none empty. Percent positions are
  **0–100**, not 0–1.
- `LUT_BASE_TYPE` candidates for pedestrian infrastructure: `7` Gehweg (1380 in
  Krems), `36` Geh- und Radweg (143), `6` Stiege (22), `21` Schutzweg (1),
  `37` Fußgängerstreifen (0), plus in-building types 41, 44–46.
- **Side question, GIP side, looks answerable:** of the Gehweg strips 41 % have
  negative, 43 % positive `offset_average` (median |offset| 3.25 m). Never null.
- **Open question 3, first evidence:** the 16 % of Gehweg strips with offset 0 are
  in 98.6 % of cases the only strip on their edge, i.e. the edge itself is a
  footpath. Same for 75 % of Geh- und Radweg and all Stiegen. So GIP has **both**
  forms: roadside sidewalks as axis-referenced strips (offset ≠ 0) and
  free-standing paths as their own edges (offset 0, sole strip). Candidate rule
  for `klassifikation.csv`; to be confirmed visually and with the supervisor.
- `width_average` of Gehweg: populated 100 %, median 1.5 m. Suspiciously round;
  check whether 1.5 is a default before treating it as measured.

Exploration file for QGIS: `data/interim/explore/krems_gip_explore.gpkg`
(layers `edge`, `linear_use_fuss` with columns `side`, `strips_on_edge`).

- [OGD documentation](https://gip.gv.at/assets/downloads/2506_dokumentation_gipat_ogd.pdf)
- [GIP data standard 2.3.4](https://www.gip.gv.at/assets/downloads/GIP_Datenstandard_2.3.4.pdf)

### Which export variant

| Variant | Contents | Suitability |
| --- | --- | --- |
| B, GIP Network as GeoPackage | layers Edge, Node, Link, LinearUse, TurnUse, Version | first choice, geometry and cross-section strips directly usable |
| A, Routingexport as IDF | CSV tables NODE, LINK, LINKCOORDINATE, LINKUSE, BIKEHIKE and others | fallback, line geometry has to be assembled from LINKCOORDINATE |

**First thing to check on the data.gv.at dataset page: which variants are
actually offered for public download.** If only the Routingexport is public, the
work is still possible but line geometry has to be built from LINKCOORDINATE,
which costs one to two extra days. This is open question 1 below.

Variant D, the lookup tables with prefix `LUT_`, is needed regardless. Without
`LUT_BASETYPE` it is impossible to know which numeric value means sidewalk, and
that is the central piece of information for WP2.

### How pedestrian infrastructure is stored

Cross-section elements (Gehweg, Fahrbahn, Radweg) are **not** digitised as their
own segments in GIP. They hang off the road element as cross-section strips
(Nutzungsstreifen).

GeoPackage, layer `LinearUse`:

| Field | Meaning |
| --- | --- |
| `EDGE_ID` | reference to the edge |
| `EDGEPERCFROM`, `EDGEPERCTO` | from/to position along the edge, **in percent** |
| `BASETYPE` | kind of strip, resolve via `LUT_BASETYPE` |
| `OFFSETAVG` | average horizontal distance from the centre axis |
| `WIDTHAVERAGE`, `WIDTHMIN` | width |

Routingexport, table `LINKUSE`: the same things are called `LINK_ID`,
`FROM_PERCENT`, `TO_PERCENT`, `Offset`, `Width`, `MINWIDTH`, `BASETYPE`. **Note
the difference:** the GeoPackage percentages refer to the *Edge*, the
Routingexport percentages to the *Link*. These are not the same objects.

Two consequences:

- **Percent, not metres.** Positions are relative to the element's length, so the
  25 m segments in WP3 require percent times edge length.
- **The side is in the sign.** A negative `OFFSETAVG` means left of the geometric
  direction. There is no dedicated left/right field; the `Count` field that was
  intended for it is documented as unused. So the side is derivable but indirect.

Table `BIKEHIKE` holds `WALKFEATURETOW` and `WALKFEATUREBKW` and contains only
strips with pedestrian or bicycle permission, which makes it a useful pre-filter
and a cross-check on the BASETYPE selection.

### Explore before filtering

```python
import geopandas as gpd

print(gpd.list_layers("data/raw/gip_network.gpkg"))

lu = gpd.read_file("data/raw/gip_network.gpkg", layer="LinearUse", rows=5000)
print(lu.dtypes)
print(lu["BASETYPE"].value_counts())
print(lu["OFFSETAVG"].describe())
```

`rows=5000` matters; the Austria-wide export is large. Work with everything only
after clipping.

Clip spatially while reading, not after loading:

```python
import pyogrio

gebiete = gpd.read_file("data/interim/gebiete.gpkg", layer="gebiete")
krems = gebiete.loc[gebiete.gebiet == "krems"]
crs = pyogrio.read_info("data/raw/gip_network.gpkg", layer="Edge")["crs"]
maske = krems.to_crs(crs)
edges = gpd.read_file("data/raw/gip_network.gpkg", layer="Edge", mask=maske)
```

`mask` is passed through pyogrio to the file and reads only what falls inside the
polygon. The mask must be in the file's CRS, so that CRS is read from the layer,
never assumed (hard rule 4).

`LinearUse` has no geometry of its own, so it cannot be filtered spatially. Clip
`Edge` first, then join the strips via `EDGE_ID`.

## WP1.5 Coordinate systems and data vintage

Both datasets arrive in geographic coordinates: OSM in EPSG:4326, GIP in WGS84
per its documentation. That means degrees, and in degrees lengths and buffer
distances are meaningless. A 0.0002 degree buffer is narrower east-west than
north-south, and the ratio depends on latitude.

Target is **EPSG:3416** (ETRS89 / Austria Lambert), which covers all of Austria
and preserves lengths and angles well enough.

```python
gdf = gdf.set_crs(4326, allow_override=True)  # only sets the label
gdf = gdf.to_crs(3416)                        # actually reprojects
```

Confusing these two is the classic failure: the coordinates are then wrong and it
only shows up when QGIS puts everything in the Gulf of Guinea.

Never guess a CRS, read it:

```python
for layer in ["Edge", "LinearUse"]:
    g = gpd.read_file("data/raw/gip_network.gpkg", layer=layer, rows=1)
    print(layer, g.crs)
```

**Check:** total street network length for Krems should be a plausible few hundred
kilometres. If it comes out as 0.003, the data is still in degrees.

Download both extracts on the same day and record it in `docs/datenstand.md`. The
GIP GeoPackage has a `Version` layer carrying the export's own vintage; record
that too, not only the download date.

---

## WP2.1 Attribute inventory

This is the step the supervisor explicitly asked for: inventory what each dataset
carries, form the intersection, and compare only that. Otherwise a schema
difference looks like a data gap.

**GIP side.** For strips with pedestrian permission, count how often each field
is populated:

```python
fuss = lu[lu.BASETYPE.isin(gehweg_basetypes)]
for col in fuss.columns:
    print(f"{col:20s} {fuss[col].notna().mean():6.1%}")
```

A field that exists in the table but is 98 % empty is effectively absent. That
distinction belongs in the inventory, not just the presence of the column.

**OSM side.** Count tags on the objects classified as pedestrian infrastructure.
At minimum: `width`, `surface`, `smoothness`, `incline`, `lit`, `tactile_paving`,
`kerb`, `wheelchair`.

**Intersection.** Record it in `docs/attributinventar.md`. Only attributes marked
as in-scope enter the quantitative comparison in WP4. Everything else goes into
the separate list of complementary content, which is one of the aspects the
project description asks for.

Note on width, the most likely shared attribute: GIP carries average and minimum
separately, OSM has a single `width`. Decide what is compared against what and
document it. Average is the obvious choice.

**The side question is decided here.** GIP: derivable from the sign of
`OFFSETAVG`, no dedicated field. OSM: `sidewalk=left|right|both|no`, plus the
separate-line variant where the side follows only from geometry. Check how
reliably both are populated. If the GIP sign is often missing or zero, the
indicator stays "pedestrian infrastructure on at least one side", which is the
fallback the exposé already allows for.

## WP2.2 Classification table

The actual deliverable of WP2: a table defining what counts as pedestrian
infrastructure in each dataset. It belongs in the report, because every decision
in it moves the numbers.

It lives in `docs/klassifikation.csv` and is read at runtime. Columns:

| Column | Allowed values |
| --- | --- |
| `datensatz` | `gip`, `osm` |
| `bedingung` | tag combination or BASETYPE value |
| `aussage` | `vorhanden`, `nicht_vorhanden`, `anderswo`, `nicht_zutreffend` |
| `klasse` | `gehsteig`, `freistehender_fussweg`, `fussgaengerzone`, `gemischt_fuss_rad`, `nicht_zutreffend` |
| `erfassungsform` | `eigene_linie`, `achsbezogen`, `flaeche`, `keine` |
| `entscheidung` | `verwenden`, `ignorieren` (`TBD` while open) |
| `begruendung` | one sentence |

The three middle columns each answer one question and must not be mixed:

- `klasse`: what kind of infrastructure the rule is about.
- `aussage`: what the rule claims about it.

  | Value | Meaning | Consequence in WP3 |
  | --- | --- | --- |
  | `vorhanden` | infrastructure exists here | counts as yes |
  | `nicht_vorhanden` | explicitly does not exist | recorded as an explicit no, distinct from a missing tag |
  | `anderswo` | exists, but is mapped as its own line | not counted axis-referenced; triggers the geometric search for that line |
  | `nicht_zutreffend` | rule makes no claim | only with `entscheidung=ignorieren` |

- `entscheidung`: only whether the rule is used at all.

`erfassungsform` is what WP3 needs: it decides which projection procedure
applies (`eigene_linie` geometric, `achsbezogen` arithmetic, `flaeche` into the
non-axis category).

`highway=living_street` needs no rule of its own: it is an ordinary carriageway,
and whether it has a sidewalk is decided by its own `sidewalk` tags. It is listed
as `ignorieren` so the decision is visible.

### OSM cases that need a decision

- `highway=footway` + `footway=sidewalk` is the clear case, own line, in.
- `highway=footway` without the `footway` subkey could be a sidewalk or a
  free-standing path. A rule is needed, probably based on proximity to a carriageway.
- `sidewalk=both|left|right` on the carriageway itself is the axis-referenced
  form, in.
- `sidewalk=no` is an explicit negative statement and therefore more information
  than a missing tag. Worth tracking separately.
- `highway=pedestrian` is a pedestrian zone, own class.
- `highway=path` + `foot=designated` is usually a free-standing path.
- `highway=steps` are stairs, they belong to the second category in WP3.
- `highway=living_street` is not a sidewalk. Out, but with a reason.

### GIP side

Which `BASETYPE` values denote pedestrian infrastructure, resolved via
`LUT_BASETYPE`. Cross-check against `BIKEHIKE`, which holds only strips with
pedestrian or bicycle permission. If the BASETYPE selection and the pedestrian
permission in BIKEHIKE diverge strongly, something is mis-assigned.

### The point where the supervisor is probably needed

The documentation says cross-section elements are not digitised as their own
segments. If that holds without exception, GIP has only the axis-referenced form
for roadside sidewalks, while OSM has both. The exposé currently says both forms
occur in both datasets, which may be a simplification.

Check in the data: are there GIP edges classified as footpaths in their own right?
Free-standing paths through parks and stairs must be in there somehow, and they
cannot be cross-section strips of a carriageway. The likely answer is: roadside
always axis-referenced, free-standing always its own edge. If that is confirmed,
the asymmetry between the datasets is itself a finding, and the sentence in the
exposé needs refining.

---

## Open questions for the supervisor

Send these before Christmas, together with the attribute inventory and the
classification table. Three files, no code.

1. **Which export?** Is the GIP network export available publicly as a GeoPackage
   on data.gv.at, or is only the Routingexport (IDF) public? If only IDF: is there
   a way that avoids assembling line geometry from LINKCOORDINATE by hand?
2. **BASETYPE values.** Which values denote pedestrian infrastructure, and are
   there values that are typically excluded? This is where his experience saves
   the most time.
3. **Own edges for footpaths.** Does "no separate segments for cross-section
   elements" hold without exception, or are free-standing footpaths and stairs
   their own edges in GIP?
4. **Side.** Is the sign of `OFFSETAVG` reliably populated in practice, or is it
   better to drop the left/right distinction altogether?
5. **Completeness of the strips.** Should roadside sidewalk strips be expected to
   be recorded comprehensively in Krems, or does that vary a lot by region? If
   hardly any are recorded in Krems, that is itself a finding, but it changes what
   to expect from the indicators.

The exposé plans a check-in after WP3. These questions are better asked after
WP2, because afterwards they are no longer cheap to correct.

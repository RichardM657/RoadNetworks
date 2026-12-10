# Overview

## Goal in one sentence

Quantify how far GIP and OpenStreetMap differ in their recording of pedestrian
infrastructure, in two contrasting Austrian study areas, and establish which of
the two is closer to reality where they disagree.

The object of comparison is the **pair of datasets**, not the pair of places.
The second area exists so the figures for a small city have a reference point.

## Research questions

1. What share of the street network has pedestrian infrastructure recorded
   alongside it in each dataset, how much of that do the two datasets agree on,
   and how does this differ between Krems an der Donau and the Vienna district?
2. Where the two datasets disagree about whether pedestrian infrastructure
   exists, which of them is right, and what does that imply for how complete each
   dataset is in absolute terms? (Answered for Krems only, see WP4.)
3. For the attributes that both datasets carry, how completely are they populated
   and how consistent are the values between the two; and which attributes does
   each dataset carry that the other does not?

## Study areas

| Area | Extent | Role |
| --- | --- | --- |
| Krems an der Donau | whole municipality, ~52 km², ~25,000 inhabitants | primary area, carries the manual validation |
| Vienna 5th district (Margareten) | ~2 km² | reference point for dense urban fabric |

All primary indicators are **relative** (shares of the street network), never
absolute lengths, because the two areas differ greatly in size and density.
Absolute figures are reported alongside for context only.

## Work packages

| WP | What | File |
| --- | --- | --- |
| 1 | Data acquisition and preparation | `01-wp1-wp2-data-and-schema.md` |
| 2 | Schema harmonisation and attribute inventory | `01-wp1-wp2-data-and-schema.md` |
| 3 | Comparison unit and matching | `02-wp3-comparison-and-matching.md` |
| 4 | Validation and indicators | `03-wp4-validation.md` |
| 5 | Figures and reporting | `04-wp5-reporting.md` |

Budget: roughly 125 hours in total. WP1+WP2 about 48, WP3 about 30, WP4 about 27,
WP5 about 20.

## The three design decisions that carry the project

Everything else follows from these. If one of them turns out to be wrong, the
method changes, so they are stated here rather than buried in a work package.

### 1. The comparison unit is a 25 m reference segment, not a street axis

Neither dataset's own street segments can serve as the unit, for two reasons that
compound:

- Pedestrian infrastructure is recorded in **two different forms**: as a line of
  its own next to the carriageway, or tied to the street axis with only a start
  and an end position stored along it. Both forms occur, and they cannot be
  handled alike.
- The street axes themselves do not line up between the datasets. They can be
  long, the datasets cut them at different points, and a sidewalk often covers
  only part of one.

So the matched carriageways are cut into equal segments of about 25 m and both
datasets are projected onto that frame. The segments are a unit of measurement,
not a feature of the world. Because they are of equal length, counting segments
equals measuring length.

### 2. The result is a four-class cross-tabulation

Each reference segment falls into exactly one class: **both** datasets record
pedestrian infrastructure, **GIP only**, **OSM only**, or **neither**. That table
is the central output of WP3 and the sampling frame for WP4.

### 3. Absolute completeness comes from a stratified orthophoto sample

There is no reference dataset for the Austrian pedestrian network, so a purely
relative comparison cannot say which dataset is closer to reality. A sample drawn
separately from each of the four classes and checked by hand against orthophotos
supplies ground truth for a subset, which converts the relative figures into
completeness estimates. See WP4 for the design and its stated precision.

## Glossary

| Term | Meaning |
| --- | --- |
| GIP | Graphenintegrationsplattform, the official Austrian multimodal transport graph |
| Edge / Link | GIP's network elements; note the percentages in `LinearUse` refer to the Edge, those in `LINKUSE` to the Link |
| LinearUse / LINKUSE | GIP's cross-section strips (Nutzungsstreifen) attached to a road element, where sidewalks live |
| BASETYPE | GIP field saying what kind of cross-section strip it is; resolved via `LUT_BASETYPE` |
| Reference segment | one ~25 m piece of matched carriageway, the unit of analysis |
| Class | one of the four cross-tabulation outcomes (both / GIP only / OSM only / neither) |
| Covered fraction | share of a reference segment along which a dataset records pedestrian infrastructure |

## Out of scope

Routing and travel time analysis, merging the two datasets into one network,
change detection between dataset versions, cycling infrastructure, machine
learning, any area outside the two above. One optional extension is noted in WP5:
one or two further small municipalities, only if everything else finishes early.

## Status

Update this table as work progresses. It is the first thing to read when picking
the project back up.

| WP | Status | Note |
| --- | --- | --- |
| WP1 | in progress | 1.1 env done; 1.2 boundaries done + QGIS-checked; GIP 2604 (30.04.2026) and OSM history (to 2026-11-23) downloaded and verified; `data/` junction to `C:\data\ip-roadnetworks` done. First GIP look at Krems in docs/01 WP1.4. WP1 data part done: OSM (`src/wp1_osm.py`) and GIP (`src/wp1_gip.py`) for both areas, reference date 2026-04-30, EPSG:3416. CSV extended (pedestrian multipolygons, shared foot/cycle, crossings). Orthophoto source still open (WP4). Next: WP2 |
| WP2 | in progress | klassifikation.csv has no TBD left (GIP via form_of_way + base_type; untagged OSM footways via calibrated distance rule, 12 m / 20°, QGIS-checked). Classifier `src/classify.py` reads the CSV; no object matches two pedestrian rules. Attribute inventory done (`src/wp2_attributes.py`, docs/attributinventar.md): no attribute is well populated in both datasets, so none enters the WP4 comparison. Open: questions to supervisor (incl. GIP surface from the routing export) |
| WP3 | not started | |
| WP4 | not started | |
| WP5 | not started | |

## Known corrections to the exposé

Collected here so they can be fixed in the LaTeX source before the report is
written.

- The exposé states that GIP arrives in an Austrian projected coordinate system.
  It does not: the OGD documentation says geographic WGS84 with seven decimal
  places. Both datasets arrive in degrees. The method is unaffected.
- GIP vintage: the analysis uses GIP 2604 (data as of 2026-04-30) and OSM
  filtered to the same date. If the exposé implies a current extract, adjust.
- ~~The exposé states that both recording forms occur in both datasets.~~
  Verified 2026-12-10: the sentence holds. GIP stores roadside sidewalks as
  axis-referenced strips and free-standing paths, stairs, passages and pedestrian
  zones as edges of their own (`form_of_way`). No correction needed. Worth adding
  as a finding: in Krems the two datasets lean in opposite directions (GIP mostly
  axis-referenced, OSM mostly separate lines).

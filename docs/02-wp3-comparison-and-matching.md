# WP3: comparison unit and matching

Budget: about 30 hours. Starts only once WP2 has produced a filled
`docs/klassifikation.csv` and the side question is decided.

## Why not compare street axes directly

Two problems compound:

1. **Two recording forms.** Pedestrian infrastructure appears either as a line of
   its own next to the carriageway, or tied to the street axis with only a start
   and an end position stored along it. The first has to be related to the
   carriageway geometrically, the second already is.
2. **Axes do not line up.** They can be long, the two datasets cut them at
   different points, and a sidewalk often covers only part of one.

Comparing lengths or whole axes would therefore measure recording habits as much
as actual coverage.

## The four steps

### Step 1: match the carriageways

Match the road centrelines of the two datasets with a buffer-based candidate
search plus a bearing criterion, following Koukoletsos et al. (2012).

Streets that only one network has are **counted and reported separately**, then
excluded from the following steps. Otherwise a difference in the road inventory
itself would end up mixed into the sidewalk comparison.

One-to-many and many-to-many cases are counted separately rather than forced into
pairs.

The bearing criterion matters most where streets run parallel: dual carriageways,
service roads. That is where wrong assignments come from.

**Output:** a table of matched carriageway pairs, plus counts of unmatched streets
per dataset.

### Step 2: build the measuring frame

Cut the matched carriageways into equal segments of about 25 m. These segments
are a unit of measurement, not a feature of the world. They exist so that both
datasets and both recording forms can be expressed in the same terms, and they
give WP4 sampling units of equal size.

**Output:** `data/processed/reference_segments.gpkg`, one row per segment, with a
stable segment id, the `gebiet`, and the source carriageway reference.

### Step 3: project both datasets onto the frame

One procedure per recording form.

**Own geometry:** assign geometrically, using a buffer around the carriageway
together with the bearing criterion, so that a sidewalk belonging to the parallel
street is not picked up.

**Axis-referenced:** no geometric search needed. Intersect the stored from/to
positions with the segment boundaries arithmetically. Remember the positions are
**in percent of the element length**, so multiply by edge length first. This is
both simpler and more exact than the geometric case.

**`aussage=anderswo`** (`sidewalk=separate` and its namespaced variants): the tag
says the sidewalk exists but is mapped as its own line. It is **not** counted
axis-referenced. It only says that a separate line should be found nearby; the
coverage comes from that line via the geometric procedure, never from the tag.
Where the tag is set but no separate line is found within the buffer, OSM
contradicts itself. **Count these cases** as a free data-quality observation.
Count only, do not build anything further on it.

**`aussage=nicht_vorhanden`** (`sidewalk=no` and namespaced): record it as an
explicit no per segment, kept apart from "no information". It does not change
the four-class table, but it allows reporting how much of `neither` is an
explicit statement in OSM.

**`erfassungsform=flaeche`** (pedestrian zones and footways drawn as areas) does
not enter this step at all. It goes into the second category below. Pedestrian
zones belong there regardless of whether they are drawn as area or line: the
whole surface is walkable, so they are not a sidewalk along a carriageway.

If the export turns out to carry only a flag for the whole axis instead of
from/to positions, an entry has to be taken to cover its entire axis. That costs
resolution on long axes and must be reported as a known limitation, not hidden.

**Output per segment and dataset:** the **covered fraction** of that segment. A
boolean follows from a threshold at half the segment length. Keep the fraction as
well as the boolean, so the length figures can be recomputed without the
threshold as a cross-check.

### Step 4: cross-tabulate

Each segment falls into exactly one of four classes:

| Class | Meaning |
| --- | --- |
| `both` | both datasets record pedestrian infrastructure |
| `gip_only` | only GIP does |
| `osm_only` | only OSM does |
| `neither` | neither does |

Report per study area, as shares of network length and of segment count. Because
the segments are of equal length, those two shares are the same number.

**Output:** `data/processed/crosstab.csv` and the per-segment class in
`data/processed/segments_classified.gpkg`. The latter is the sampling frame for
WP4, so segment ids must be stable.

## Parameters

Four free parameters. Keep them as named constants in one module.

| Parameter | Start value | Note |
| --- | --- | --- |
| buffer width | to be set on the sample | geometric assignment |
| bearing tolerance | to be set on the sample | guards against parallel streets |
| segment length | 25 m | resolution setting |
| coverage threshold | 0.5 | fraction to boolean |
| sidewalk distance for untagged OSM footways | 12 m | from WP2 calibration (`SIDEWALK_MAX_DIST_M`); decides which untagged footways count as sidewalks |

Fix them on a small, manually inspected sample **before** running on the whole
area. Then repeat the analysis with at least two other values of each, **varied
one at a time, not in combination**, and document the effect. Shorter segments
resolve partly covered streets more finely but react more strongly to small
positional offsets near segment boundaries.

**Output:** `data/processed/sensitivity.csv`, one row per parameter value, with
the resulting class shares.

## Second category: infrastructure with no street axis

Park paths, passages and stairs belong to no street axis. They form a second
category, reported separately and compared with a simple buffer overlap, so they
are neither dropped nor mixed into the street-based figures.

Keep this strictly apart from the four-class table. It has its own small result
section.

**Report it by length, not by count.** In OSM about half of the untagged
footways classified as free-standing are shorter than 13 m (connectors from the
sidewalk to entrances, crossings and stops; Krems 823 ways but only 23.4 km).
A count would be dominated by these pieces; length is not (ways under 15 m are
12–13 % of the length). Finding from the WP2 footway calibration.

## Definition of done

- [ ] carriageway matching runs, unmatched streets counted and reported
- [ ] reference segments generated with stable ids
- [ ] both projection procedures implemented and tested on a handful of known cases
- [ ] cross-tabulation produced for both study areas
- [ ] sensitivity analysis over all four parameters
- [ ] second category (non-axis paths) reported separately
- [ ] a visual spot check in QGIS on 20 or so segments confirms the classification

## Risks and fallbacks

| Risk | Fallback |
| --- | --- |
| matching quality poor | report it as a finding of its own, fall back to a coarser unit such as a regular grid |
| export carries no from/to positions | treat the whole axis as covered, report the resolution loss |
| too slow on the full area | reduce to a subset, the method is unchanged |

A short check-in with the supervisor is planned after this work package.

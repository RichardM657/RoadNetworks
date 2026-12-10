# Attribute inventory

Fill the two tables from the data, then mark the intersection. Only attributes
marked `ja` in "im Vergleich" enter the quantitative comparison in WP4.

A column that exists but is almost always empty is effectively absent. Record the
populated share, not just the presence of the field.

## GIP, cross-section strips with pedestrian permission

| Field | Meaning | Populated share | Note |
| --- | --- | --- | --- |
| `BASETYPE` | kind of strip | | resolve via LUT_BASETYPE |
| `EDGEPERCFROM` | from position, percent of edge | | |
| `EDGEPERCTO` | to position, percent of edge | | |
| `offset_average` (old `OFFSETAVG`) | distance from centre axis, sign gives the side | 100 % (Krems Gehweg) | **positive = left, negative = right** of the digitising direction (verified geometrically 2026-12-10) |
| `WIDTHAVERAGE` | average width | | |
| `WIDTHMIN` | minimum width | | |

## OSM, objects classified as pedestrian infrastructure

| Tag | Populated share | Note |
| --- | --- | --- |
| `width` | | |
| `surface` | | |
| `smoothness` | | |
| `incline` | | |
| `lit` | | |
| `tactile_paving` | | |
| `kerb` | | |
| `wheelchair` | | |

## Intersection

| Attribute | in GIP | in OSM | populated GIP | populated OSM | im Vergleich |
| --- | --- | --- | --- | --- | --- |
| width | `WIDTHAVERAGE`, `WIDTHMIN` | `width` | | | TBD |
| surface | check | `surface` | | | TBD |
| incline | check | `incline` | | | TBD |
| lighting | check | `lit` | | | TBD |
| tactile paving | no | `tactile_paving` | | | no, OSM only |

**Width needs a decision.** GIP carries average and minimum separately, OSM has a
single `width`. Decide which is compared against `width` and record it here.
Average is the obvious choice.

## Complementary content

Attributes one dataset carries and the other does not. This list is a result in
its own right, not leftovers: the project description explicitly asks about
complementary content.

| Attribute | Only in | Note |
| --- | --- | --- |
| | | |

## Side question

Decision: TBD.

- GIP: derivable from the sign of `OFFSETAVG`. No dedicated field; the `Count`
  field intended for it is documented as unused.
- OSM: `sidewalk=left|right|both`, plus the separate-line variant where the side
  follows only from geometry.

If the GIP sign turns out to be unreliable or mostly zero, the primary indicator
stays "pedestrian infrastructure on at least one side". Record the outcome and the
evidence for it here.

# WP4: validation and indicators

Budget: about 27 hours, of which roughly 10 to 12 are manual orthophoto checks.

The cross-tabulation from WP3 shows **where** the datasets disagree. It does not
show **which of them is right**. That is what this work package is for, and it is
built to answer that one question rather than to produce a general quality score.

## Which area gets validated

**Krems only.** Checking segments by hand is the one step that does not get
cheaper once the pipeline is scripted, so doing it twice would cost hours without
producing a new kind of result. The Vienna district contributes the
cross-tabulation and the attribute comparison, which is what the comparison
between the areas needs. A reduced check of the district, enough to see whether
the error pattern carries over, is run only if time allows.

## Sample design

Stratified by the four classes of the cross-tabulation.

| Class | Sample size |
| --- | --- |
| `both` | ~40 |
| `gip_only` | ~40 |
| `osm_only` | ~40 |
| `neither` | ~60 |
| total | ~180 |

The `neither` class gets more because it is the largest and the share of real
infrastructure in it is expected to be small. A sample of the same size as the
others would leave the absolute estimate far more uncertain than the rest.

Draw with a fixed random seed and store the drawn segment ids, so the sample is
reproducible and can be re-examined.

Each sampled segment is inspected by hand on an orthophoto and marked as:

| Verdict | Meaning |
| --- | --- |
| `present` | pedestrian infrastructure visibly exists |
| `absent` | visibly does not exist |
| `undecidable` | cannot be determined from the imagery |

Record the verdicts in `data/processed/validation_sample.csv` with one row per
segment: segment id, class, verdict, and a free-text note.

## The three results

**1. Per class, the share of segments where infrastructure really exists.** This
is what settles who is right. In the `gip_only` class, a high share means GIP
records something real that OSM misses; a low share means GIP records sidewalks
that are not there.

**2. Per dataset, a rate of missed and of wrongly recorded infrastructure.**
Follows from combining the class shares with the class sizes from WP3.

**3. An estimate of how much infrastructure exists in Krems altogether**, as the
sum over classes of class size times estimated share. This turns the relative
comparison into absolute completeness figures for both datasets.

Worked illustration with invented numbers, to show the arithmetic:

| Class | Segments | Share real | Real segments |
| --- | --- | --- | --- |
| both | 5,000 | 95 % | 4,750 |
| gip_only | 2,000 | 80 % | 1,600 |
| osm_only | 1,500 | 60 % | 900 |
| neither | 3,500 | 5 % | 175 |
| total | 12,000 | | 7,425 |

GIP then captures 4,750 + 1,600 = 6,350 of 7,425, about 86 %. OSM captures
4,750 + 900 = 5,650, about 76 %. 175 segments are missed by both.

## Precision, to be stated openly in the report

At about 40 segments per class, the 95 % confidence interval for a class share is
at most about **±15 percentage points**, and narrower where the share is far from
one half. That is enough to tell a large systematic difference between the
datasets from no difference, and to establish its direction. It is not enough to
resolve a few percentage points. A narrower interval would need a far larger
sample than 5 ECTS allows.

Compute and report the intervals explicitly. Do not present the point estimates
without them.

## Three limits, reported with the figures

1. **Orthophotos do not show everything.** Tree cover, carports and the imagery
   date can make a segment undecidable. Report the share of such cases rather
   than dropping it silently. Record the imagery's recording date.
2. **The `neither` class dominates the absolute estimate**, even with the larger
   sample. The absolute figure is therefore the weakest of the three results and
   is reported with its own interval, not as a headline number.
3. **Only existence is validated.** Width and surface cannot be read off aerial
   imagery, so attributes are reported as completeness and as agreement between
   the datasets, explicitly **not** as correctness.

## Separate check of the matching

A smaller check of about 30 matched carriageway pairs tests step 1 of WP3 on its
own, since an error there would carry into everything else. Classify each pair as
correct match, missed match or false match, and report precision and recall of the
matching.

## Attribute comparison

Restricted to the attributes marked as in-scope in `docs/attributinventar.md`.
Report two things per attribute:

- **Completeness:** share of objects where the attribute is populated, per dataset.
- **Agreement:** for matched pairs where both are populated, how often the values
  agree after harmonisation.

The attributes outside the intersection are reported as a separate qualitative
list of complementary content.

## Definition of done

- [ ] sample drawn with a fixed seed, ids stored
- [ ] all ~180 segments checked, verdicts recorded
- [ ] class shares with confidence intervals
- [ ] omission and commission rates per dataset
- [ ] absolute completeness estimate with its interval
- [ ] matching check on ~30 pairs, precision and recall reported
- [ ] attribute completeness and agreement for the in-scope attributes
- [ ] undecidable share reported

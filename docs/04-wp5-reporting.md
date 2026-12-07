# WP5: figures and reporting

Budget: about 20 hours, including writing the report.

## The four figures

Nothing more than these four. Each one answers a specific question; a figure that
answers none does not go in.

### 1. One map per study area, four classes

The reference segments coloured by their cross-tabulation class. Two maps, same
colour scheme, same legend, so they can be read side by side.

Four categories, so four distinguishable colours that also work in greyscale and
for colour-blind readers. `both` and `neither` are the agreement cases and should
read as calmer than the two disagreement cases, which are the point of the figure.

### 2. Class shares, Krems versus the district

**This is the figure that answers research question 1.** Grouped bars: four
classes on one axis, the two areas as the groups, shares on the value axis.

Because the indicators are shares, the two areas are directly comparable despite
their very different sizes. Say so in the caption.

### 3. Class shares by Zählsprengel of Krems

The same shares broken down by the statistical sub-units, so the dense core can
be told apart from the outskirts. Either a choropleth of the disagreement share,
or small multiples. A choropleth is the better fit since the spatial pattern is
the point.

Note in the caption how many segments fall into the smallest sub-unit; if some
hold only a handful of segments, their values are noisy and that has to be
visible.

### 4. Attribute completeness

Bar chart, per attribute and dataset and area, restricted to the attributes
marked in-scope in `docs/attributinventar.md`. Completeness only; agreement is a
small table, not a figure.

## What does not get a figure

- The sensitivity analysis. That is a table.
- The validation sample results. A table with the class shares and their
  intervals is clearer than any chart at n≈40 per class.
- The non-axis category. One or two sentences and a count.

## Report

15 to 20 pages. Structure follows the exposé: motivation, data, method, results,
limitations.

Things that must appear, because the exposé commits to them:

- the classification table from WP2, as an appendix or a figure
- the attribute inventory, with the in-scope column visible
- confidence intervals on every validated share
- the share of undecidable segments
- the sensitivity analysis over the four parameters
- the data vintage of both extracts and of the orthophotos
- the limitation that attributes are not validated for correctness
- the statement that Krems is one case and the figures are not nationally representative
- source attribution: OSM under ODbL with contributor credit, GIP per its licence,
  Statistik Austria boundaries as `Datenquelle: Statistik Austria - data.statistik.gv.at`

## Deliverables

- [ ] report PDF
- [ ] this repository, runnable end to end from the pinned extracts
- [ ] `docs/klassifikation.csv` and `docs/attributinventar.md` as filled documents
- [ ] result tables in `data/processed/`
- [ ] the four figures

## Optional extension

One or two further small municipalities, turning a pair of cases into the start of
a comparison across settlement types. The pipeline needs nothing but a different
boundary as input, so it is cheap. Only if everything above finishes early. Do
not start it before the report draft exists.

## Open administrative question

Whether the code has to be published is still unresolved with the study
coordination. Until that is answered, keep the repository private but written as
if it will be published: no credentials, no absolute local paths, a README that
explains how to run it.

# Attribute inventory

Only attributes marked `ja` in "im Vergleich" enter the quantitative comparison in
WP4. A column that exists but is almost always empty is effectively absent, so the
populated share is recorded, not just the presence of the field.

All numbers come from `src/wp2_attributes.py` (output
`data/processed/attribute_inventory.csv`, run 2026-12-10, vintage 2026-04-30).
Scope: objects that are pedestrian infrastructure according to
`docs/klassifikation.csv` (`aussage=vorhanden`, `entscheidung=verwenden`).
"Populated" means not null and not a placeholder (`0`, `-1`, empty). Shares are
given as count / length.

## GIP, cross-section strips with pedestrian permission (achsbezogen)

Krems: 1213 strips, 102.0 km. Margareten: 845 strips, 61.5 km.

| Field (GIP 2.0) | Meaning | Populated Krems | Populated Margareten | Note |
| --- | --- | --- | --- | --- |
| `base_type` | kind of strip | 100 % | 100 % | used for classification (7, 36) |
| `edge_percentage_from/to` | position along the edge, 0–100 | 100 % | 100 % | |
| `offset_average` | distance from axis, sign gives the side | 97.7 % / 96.5 % | 99.6 % / 99.7 % | **positive = left, negative = right** of the digitising direction (verified geometrically 2026-12-10). The rest is 0 = no side |
| `width_average` | average width | 100 % | 100 % | **Krems: 1.5 m on 1117 of 1213 strips (92 %)**, a default value. Margareten: spread 2.0–2.6 m, looks measured |
| `width_minimal` | minimum width | 92.8 % / 94.9 % | 100 % | same pattern, 1.5 m dominates in Krems |
| `remark` | free text | 0 % | 97.8 % | Margareten: always "Gehsteig", no content |

GIP pedestrian edges (eigene_linie, form_of_way): Krems 375 edges, 62.4 km;
Margareten 394 edges, 13.9 km. They carry no width of their own. The width of the
strip on the edge is populated for 100 % / 98 % (Krems: 3.0 m and 1.0 m dominate,
probably defaults per path type as well). Names (`mainname_text`) only 28 % / 12 %.

**Not in the GIP network export:** surface, lighting, incline, tactile paving.
Surface exists in GIP only in the routing export (`LINEAR_USE_PART`), which was
not downloaded. See open question below.

## OSM, objects classified as pedestrian infrastructure

Own lines and areas: Krems 2033 objects, 124.9 km. Margareten 945 objects, 54.2 km.

| Tag | Krems count / length | Margareten count / length | Note |
| --- | --- | --- | --- |
| `width` | 1.8 % / 4.1 % | 0.5 % / 0.3 % | effectively absent |
| `surface` | 75.4 % / 88.2 % | 68.5 % / 80.1 % | asphalt dominates; well populated |
| `smoothness` | 3.3 % / 4.5 % | 18.9 % / 23.8 % | |
| `incline` | 12.3 % / 3.4 % | 8.3 % / 1.2 % | almost only `up`/`down` on steps, no gradients |
| `lit` | 15.5 % / 21.7 % | 49.6 % / 54.2 % | |
| `tactile_paving` | 2.1 % / 0.4 % | 4.2 % / 0.5 % | |
| `kerb` | 0 % | 0 % | lives on nodes (crossings), not on ways |
| `wheelchair` | 0.1 % / 0.0 % | 2.1 % / 0.4 % | |
| `segregated` | 10.8 % / 18.9 % | 2.2 % / 3.3 % | only meaningful on shared foot/cycle ways |

Other keys on ≥ 5 % of objects: `handrail` and `ramp` (steps), `access`, `name`,
`traffic_sign` (Krems), `indoor`, `level`, `tunnel` (Margareten: passages and
underground stations).

Axis-referenced OSM sidewalks (sidewalk=* on the carriageway): Margareten 221 ways,
`sidewalk:both:surface` on 45 %. In Krems no axis-referenced sidewalk carries any
`sidewalk:*:<attribute>` subkey (no rows in the output).

## Intersection

| Attribute | in GIP | in OSM | populated GIP | populated OSM | im Vergleich |
| --- | --- | --- | --- | --- | --- |
| width | `width_average`, `width_minimal` | `width` | 100 % (Krems 92 % default 1.5 m) | 0.3–4 % by length | **nein** |
| surface | not in the network export | `surface` | – | 80–88 % | **nein**, OSM only |
| incline | no | `incline` | – | 1–3 % | **nein**, OSM only |
| lighting | no | `lit` | – | 22 % / 54 % | **nein**, OSM only |
| tactile paving | no | `tactile_paving` | – | < 1 % | **nein**, OSM only |

**Result: there is no attribute both datasets populate well enough for a
quantitative comparison.** The comparison in WP4 therefore rests on presence,
geometry and the form of capture (achsbezogen vs. eigene Linie). The attribute
side is reported descriptively, as complementary content.

**Width decision.** If width were compared, `width_average` would be the
counterpart of OSM `width`. It is not compared: OSM `width` is populated on
under 5 % of the length in both areas, and the GIP value in Krems is a default on
92 % of the strips. GIP width is reported descriptively, separately per area,
with the default share stated. *Assumption, not yet confirmed by the supervisor.*

## Complementary content

| Attribute | Only in | Note |
| --- | --- | --- |
| width per strip | GIP | complete, but default 1.5 m in Krems (92 %); plausible in Margareten |
| distance from axis (`offset_average`) | GIP | gives the side of axis-referenced sidewalks |
| surface | OSM | 80–88 % by length |
| lighting | OSM | much better in Margareten (54 %) than Krems (22 %) |
| smoothness | OSM | mainly Margareten (24 %) |
| handrail, ramp on steps | OSM | |
| indoor / level / tunnel passages | OSM | Margareten; GIP has in-building strips (base_type 41–46), classified `ignorieren` |
| traffic sign codes | OSM | Krems, mostly on shared foot/cycle ways |

## Side question

Decision: the primary indicator stays **"pedestrian infrastructure on at least one
side"**. Side-specific comparison (left/right) is a secondary analysis, done only
where both datasets carry side information.

Evidence:

- GIP: the sign of `offset_average` is reliable. It is non-zero on 97.7 % (Krems)
  and 99.6 % (Margareten) of the pedestrian strips, and the geometric check showed
  positive = left in 100 % of the tested strips. The remaining strips (offset 0)
  have no side.
- OSM: side comes from `sidewalk=left|right|both` on the carriageway, or for
  separately mapped sidewalks only from geometry (which side of the carriageway
  the line lies on). Krems maps sidewalks mostly as separate lines, Margareten
  mostly axis-referenced, so the source of side information differs by area. A
  geometric side assignment for separate lines is possible with the
  near-parallel matching of WP2.2 but adds a step.

*Assumption, not yet confirmed by the supervisor.*

## Open question

GIP surface (`LINEAR_USE_PART` in the routing export) would make surface the one
attribute in the intersection. Is it worth downloading the second export for this?
To ask the supervisor together with the other questions.

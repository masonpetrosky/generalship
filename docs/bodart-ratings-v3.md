# Bodart ratings v3: anomalous-force image checks and 11 additional alias groups

Fixed on 2026-12-06 before this rerun. The owner's “Sounds good, go ahead” authorizes
this versioned paired rerun on the exact same **542 admitted engagements** and **28
calendar-decade folds** as `bodart-ratings-v1` and `bodart-ratings-v2`. Earlier raw
tables, cohorts, runs, registries, and all 52 reserved-final 1814–1815 entries remain
immutable and unused numerically.

## What changes from v2 to v3

1. **Fixed anomalous-force image checks (`data/bodart/ratings-v3/force-checks.json`):**
   Every unchecked row in `bodart-ratings-v2` triggering any objective screening rule
   (`pre-1800 personnel >= 70,000`, `any personnel >= 150,000`, `any personnel < 1,000`,
   or `|log(pa / pb)| >= 1.8`, **17 rows**), plus `BL243-002` (Torgau) already inspected
   in `bodart-syw-v1`, was inspected directly on its retained Internet Archive page image
   (**18 checked rows** total, raising checked force pairs from **354/542 to 372/542**).
   Nine rows matched printed Bodart totals exactly; **nine rows had real OCR digit errors**
   that are corrected while retaining original v2 readings:
   - `BL165-017` Faltschi / Pruth (1711): `860,000 → 260,000`
   - `BL221-010` Breslau (1757): `90,000 → 30,000`
   - `BL224-023` Krefeld (1758): `81,000 → 31,000`
   - `BL238-019` Landeshut (1760): `88,700 → 38,700`
   - `BL243-002` Torgau (1760): `68,000 → 66,000`
   - `BL493-030` Achaltzikh (1828): `80,000 → 20,000`
   - `BL521-009` Castelfidardo (1860): `90,000 → 30,000`
   - `BL585-015` Elandslaagte (1899): `8,400 → 3,400`
   - `BL597-025` Liao-jang (1904): `160,000 → 150,000` and `136,000 → 135,000`

2. **Eleven additional Bodart alphabetic-index alias groups (`data/bodart/ratings-v3/aliases.json`):**
   Layered on top of v2's eight groups (for **19 total consolidated groups**), each cited to
   inspected Bodart index page images and manual selections (pp. 919, 921, 924, 927, 928,
   932, 933, 935, 945): Jourdan, Hotze, Prinz Eugen Beauharnais, Prinz Karl von Lothringen,
   Karl XII. von Schweden, Hz. Karl Wilhelm von Braunschweig, Prinz Eugen von Savoyen,
   Fürst Kutusow, Colli, FM. Gf. Radetzky, and Prinz Friedrich Karl von Preußen.
   Three index page-list omissions (`BL122-017` under Eugen von Savoyen, `BL194-032` under
   Karl von Lothringen, `BL506-002` under Radetzky) stay explicit in `index_unlisted_battle_ids`.
   As in v2, this is compiler-level co-reference, not independent historical adjudication.

## Fixed model, evaluation, and stopping rule

Reuse the frozen `generalship/bodart_ratings.py` solver unchanged: symmetric force-adjusted
paired comparisons, no intercept, `beta` prior SD `2.0`, `theta` prior SD `1.0`, minimum 3
appearances for within-component ordering, marginal 95% Laplace intervals, fixed
sensitivities (`prior_sd_0.5`, `prior_sd_2`, `checked_personnel_only` now on 372 rows), and
exact leave-one-calendar-decade-out folds (28 decades). Report paired v1 → v2 → v3 held-out
metrics honestly, whether equal-decade log loss beats equal odds (`0.693147`) or not.

Commit this protocol, companion sources, force checks, alias manifest, prepared cohort,
implementation and unit tests before running `python3 -m generalship.bodart_ratings_v3 --run`.
`--write` regenerates the report and CSV without fitting; default mode verifies saved outputs.
Ordinary tests and `make reproduce` never fit historical outcomes.

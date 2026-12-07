# Bodart ratings v4: expanded multi-century rerun with verified SYW & 1701–1714 sections

Fixed on 2026-12-06 before this rerun. The owner's “Sounds good, go ahead” authorizes
folding our already-verified Seven Years' War (`bodart-syw-v1`, 40 rows, 32 image-checked)
and 1701–1714 Spanish Succession & Great Northern War (`bodart-1701-1714-v1`, 42 rows, 38
image-checked) cohorts into a versioned multi-century cohort (`bodart-ratings-v4`), without
fetching any new pages or altering `v1`, `v2`, `v3`, earlier registries, or the 52
reserved-final 1814–1815 entries.

## Cohort construction (542 → 589 engagements)

Start from the 542 rows of `data/bodart/ratings-v3/cohort.json`. Replace the 19 Seven Years'
War rows (pp. 214–249) and 16 1701–1714 rows (pp. 124–171) with the verified cohorts from
`data/bodart/syw-v1/cohort.json` (40 rows: 19 updated + **21 newly rescued**) and
`data/bodart/1701-1714-v1/cohort.json` (42 rows: 16 updated + **26 newly rescued**), giving
**589 engagements** across the exact same **28 calendar decades** (1619–1904).

Two explicit cross-section canonical bridges (already supported by pinned Bodart index
pages `p933.jpg` and `p921.jpg` with zero new sources) align labels that span war sections:
- `prinz karl v lothringen` (SYW) → `fm prinz karl v lothringen` (Austrian Succession 1742–1743 + SYW 1757)
- `erbprinz v braunschweig` (SYW) → `hz v braunschweig` (SYW 1759–1761 + Revolutionary/Napoleonic 1793–1806)

`friedrich ii`, `könig karl xii`, `markgf ludwig v baden`, and `pz eugen v savoyen` already
match identically across sections. If canonical bridging reverses alphabetical side order,
swap sides, negate `x`, and complement `y`.

## Fixed model, evaluation, and stopping rule

Reuse the frozen `generalship/bodart_ratings.py` solver unchanged: symmetric force-adjusted
Bradley-Terry model, no intercept, `beta` prior SD `2.0`, `theta` prior SD `1.0`, minimum 3
appearances for within-component ordering, marginal 95% Laplace intervals, fixed
sensitivities (`prior_sd_0.5`, `prior_sd_2`, `checked_personnel_only`), and 28-decade
leave-one-calendar-decade-out cross-validation.

Report both:
1. **Full 589-row 28-decade held-out evaluation** (`Force + command` vs `Force only` vs
   `Equal odds`), and
2. **Paired 542-row diagnostic** scoring the exact original 542 v1/v2/v3 battle IDs from
   the v4 held-out predictions for transparent comparison alongside v1, v2, and v3.

Commit this protocol, prepared cohort, code, and unit tests before running
`python3 -m generalship.bodart_ratings_v4 --run`. `--write` regenerates the report and CSV
without fitting; default mode verifies saved outputs. Ordinary tests and `make reproduce`
never execute the historical fit.

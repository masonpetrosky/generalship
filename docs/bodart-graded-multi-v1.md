# Bodart multi-era graded-outcome model (`bodart-graded-multi-v1`): fixed design and admission

**Status:** Pre-registered fixed design, committed before executing the historical fit.

## 1. Objective

Scale the exploratory graded-outcome comparison (`bodart-graded-v1` on 31 Seven Years' War battles and `bodart-graded-1701-v1` on 38 1701–1714 battles) to a **~10× larger multi-era cohort** using **zero new downloads**, combining:

1. All `bodart-ratings-v4` engagements present in our double-transcribed, audited Napoleonic Bodart frame (`data/napoleonic/frame-v1.json`, 1791–1815, excluding all 52 reserved-final 1814–1815 French-war entries) that have numeric paired printed losses (`winner_loss_printed` and `loser_loss_printed`);
2. All **31** primary image-checked paired-loss engagements from `data/bodart/graded-v1/losses.json` (Seven Years' War, 1756–1762);
3. All **38** primary image-checked paired-loss engagements from `data/bodart/graded-1701-v1/losses.json` (Spanish Succession & Great Northern War, 1701–1712).

All forces, canonical command labels (including all `v4` index-backed alias groups and cross-section bridges), and binary outcomes `y` are inherited unchanged from `data/bodart/ratings-v4/cohort.json`.

## 2. Deterministic Napoleonic loss extraction & audit rules

For every `v4` row whose ID appears in `data/napoleonic/frame-v1.json`, both `winner_loss_printed` and `loser_loss_printed` are parsed deterministically without manual overrides or silent imputation:

- **Full total (`gesamt_verlust`):** Bodart `SCHLACHT` summary format (`7·2% = 3.000`, `4.000 = 10·0%`, bare `800`), explicit `zus.` / `zusammen` / `Gesamt-Verlust` totals, or single totals with parenthetical prisoner subsets (`1.200 M. (wov. 900 Gefg.)`). Footnote markers (`[1]`, `[2]`) are stripped prior to parsing; explicit ranges (`2—3.000 M.`) use the rounded midpoint.
- **Partial / unqualified (`tot_u_verw`, `gefg_only`, `unqualified_verl`):** Single printed personnel figures without a separate additive prisoner line outside parentheses.
- **Exclusions:** Rows missing either side's loss string, unquantified (`unbekannt`), or blank headers (e.g., `B279d` Courtray, `B403a` Oporto) are excluded transparently and recorded in `cohort.json`.
- **Integrity guards:** Every admitted row must satisfy `0 < loss_a <= personnel_a` and `0 < loss_b <= personnel_b`, and zero rows may overlap the 52 reserved-final 1814–1815 entries.

## 3. Fixed targets, model, and evaluation (unchanged from `bodart-graded-v1`)

For each engagement `i` with sides `a` and `b`, forces `personnel_a`, `personnel_b`, losses `loss_a`, `loss_b`, binary outcome `y in {0, 1}`, and log force ratio `x = log(personnel_a / personnel_b)`:

- **Net loss-share margin:** `m_loss = (loss_b / personnel_b) - (loss_a / personnel_a)`
- **Bounded composite grade:** `g_comp = 0.5 * (2*y - 1) + 0.5 * clip(m_loss / 0.25, -1, 1)`
- **Model:** Symmetric ridge paired-comparison regression (`lambda_beta = 0.01`, `lambda_theta = 1.0`) solved via conjugate gradients (`residual < 1e-9`) alongside the unchanged binary `1/0` logistic model (`bodart_ratings.fit`) on the exact same admitted rows.
- **Held-out evaluation:** Leave-one-year-out cross-validation across all distinct years, reporting both battle-weighted and equal-year-weighted RMSE and MAE for `Force + command`, `Force only`, and `Zero baseline`.
- **Sensitivity:** `Gesamt-Verlust`-only subset (rows where both sides carry explicit full `gesamt_verlust` totals).

## 4. Scope and interpretation limits

- Single-compiler descriptive diagnostic (Bodart 1908); not causal WAR and not a replacement for frozen models.
- Mixed loss composition (`tot u. verw.` vs `Gesamt-Verlust`) remains explicit on every row.
- Disconnected opponent components have no common scale; conditional 95% intervals remain visible in the report, CSV, and JSON.
- All earlier frozen cohorts, runs, raw inputs, and the 52 reserved-final 1814–1815 entries remain unchanged.

# Bodart ratings v5 (624 binary rows + 409 graded rows, 1619–1904): fixed design and admission

**Status:** Pre-registered fixed design, committed before executing the historical fit.

## 1. Expansion from v4

Integrates our primary-verified Thirty Years' War cohort (`bodart-tyw-v1`, 54 rows, 49 image-checked, 10 index alias groups) into `bodart-ratings-v4` (589 rows) with **zero new downloads**:

- **Binary `1/0` multi-century cohort:** **624 field engagements** (`+35` rescued 17th-century engagements beyond `v4`, updating `19` overlapping unverified OCR rows with primary scan readings).
- **Cross-section index-backed bridge:** `a k fürst conde → a k prinz conde` (linking `BL095-009` Seneffe 1674 to Rocroi, Freiburg, Allersheim, Lens, and Charenton), directly supported by pinned Bodart index page `p924.jpg` (`Condé, franz. Gen. ... 70, 72, 74, 76, 77, 79, 82, 83, 84, 95, 787, 829`).
- **Paired multi-era graded cohort (`g_comp` & `m_loss`):** Combines all **364** checked paired-loss engagements from `bodart-graded-multi-v1` (295 Napoleonic/1791–1815, 31 Seven Years' War, 38 1701–1714) with all **45** primary image-checked paired-loss engagements from `bodart-tyw-v1` = **409 checked engagements** spanning four centuries (`1619–1815`).
- **Protection of frozen records:** All 52 reserved-final 1814–1815 French-war entries remain strictly excluded, and all earlier cohorts, runs, and raw inputs remain immutable.

## 2. Fixed models and evaluation

1. **Binary `1/0` logistic paired-comparison model (unchanged from `v1`–`v4`):**
   - Force predictor `x = log(personnel_a / personnel_b)`, `theta_sd = 1.0`, `beta_sd = 10.0`.
   - 28-fold leave-one-decade-out cross-validation (battle-weighted and equal-decade-weighted log loss & Brier), plus paired 542-row diagnostic matching `v1`/`v2`/`v3`/`v4`.
   - Fixed sensitivities: `Prior SD 0.5`, `Prior SD 2.0`, and `Checked-only`.
2. **Multi-era graded-outcome diagnostic (`m_loss` and `g_comp`, unchanged from `bodart-graded-multi-v1`):**
   - Symmetric ridge paired-comparison regression (`lambda_beta = 0.01`, `lambda_theta = 1.0`) across all **409** checked paired-loss rows, evaluated by leave-one-year-out CV (battle-weighted and year-weighted RMSE & MAE vs `Force only` and `Zero baseline`).

## 3. Limits

- Single-compiler descriptive diagnostic (Bodart 1908); not causal WAR or a ranking of record.
- Disconnected opponent components have no common scale; conditional 95% intervals overlap widely for most pairs; OCR and command-label uncertainty remain on unchecked rows.

# Era-varying force-slope experiment (`bodart-era-slope-v1`): fixed design and admission

**Status:** Pre-registered fixed design, committed before executing the historical fit.

## 1. Scientific question

Our compact war comparisons revealed sharp differences in the fitted force-size slope (`beta`) across historical periods (`+0.25` in 1619–1648, `+0.02` in 1701–1714, `+2.18` in 1756–1762, `+1.12` in 1791–1815). In `bodart-ratings-v5`, a single pooled `beta` is dominated by the 348 Napoleonic rows. This experiment tests whether allowing a hierarchically shrunk era-specific force slope improves held-out win/loss prediction across all **624** `v5` engagements (28 calendar-decade folds, zero new downloads):

> Does $\eta_i = (\beta_0 + \delta_{\text{era}(i)}) x_i + \theta_{a_i} - \theta_{b_i}$ beat the single pooled-slope `v5` model ($\delta_e \equiv 0$) on held-out decade log loss and Brier score?

## 2. Pre-registered era partition (4 eras, 624 rows, 28 decades)

1. `17th_c_1619_1699` (67 rows, 8 decades: 1610–1690)
2. `18th_c_1700_1790` (102 rows, 8 decades: 1700–1780)
3. `napoleonic_1791_1815` (348 rows, 3 decades: 1790–1810)
4. `post_1815_1816_1904` (107 rows, 9 decades: 1820–1900)

All 52 reserved-final 1814–1815 French-war entries remain excluded.

## 3. Pre-registered comparators

- **`pooled_v5` (reference):** Single global `beta` ($\beta \sim N(0, 10^2)$) + command labels ($\theta_u \sim N(0, 1^2)$) — exact `bodart-ratings-v5` specification.
- **`era_sd_0.5` (primary candidate):** Global $\beta_0 \sim N(0, 10^2)$ + era deviations $\delta_e \sim N(0, 0.5^2)$ + command labels $\theta_u \sim N(0, 1^2)$.
- **`era_sd_2.0` (weakly shrunk sensitivity):** Same with $\delta_e \sim N(0, 2.0^2)$.
- **`force_only_era_0.5`:** Force-only with era slopes ($\delta_e \sim N(0, 0.5^2)$, no command labels).
- **`force_only_pooled`:** Force-only with single global `beta` (exact `v5` force-only baseline).
- **`equal_odds`:** `p = 0.5`.

## 4. Evaluation and honest reporting rule

Evaluated on all **28 leave-one-decade-out folds** (battle-weighted and equal-decade-weighted `log_loss` and `brier`), plus per-era log-loss breakdown and a deterministic decade-cluster paired bootstrap (`2,000` resamples, seed `20261206`) on `delta = metric(era_slope) - metric(pooled_v5)`. All results — positive, neutral, or negative — are preserved honestly.

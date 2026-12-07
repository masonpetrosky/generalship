# Head-to-head test: graded `g_comp` vs binary `1/0` for held-out win/loss prediction (`bodart-graded-vs-binary-v1`)

**Status:** Pre-registered fixed design, committed before executing the historical fit.

## 1. Scientific question

Our earlier graded studies (`bodart-graded-v1`, `bodart-graded-1701-v1`, `bodart-graded-multi-v1`, `bodart-tyw-v1`, and `bodart-ratings-v5`) showed that a bounded composite grade (`g_comp`) consistently beats force-only on graded RMSE/MAE while discounting pyrrhic victories. This experiment puts graded training **directly head-to-head against binary `1/0` training on the exact same held-out binary win/loss outcome** (`y in {0, 1}`):

> Does fitting commander ratings on graded battle outcomes (`g_comp` or `m_loss`, using training-fold losses only) improve out-of-sample win/loss probability prediction (`log_loss`, `brier`, `auc`) compared with standard binary `1/0` logistic regression?

## 2. Dataset and folds (zero new downloads)

- **Cohort:** All **409** primary-verified / double-transcribed paired-loss engagements from `data/bodart/ratings-v5/cohort.json` (`has_paired_losses == True`), spanning **63 distinct years** across **10 calendar decades** (`1619–1815`): `45` Thirty Years' War, `38` 1701–1714, `31` Seven Years' War, `295` Napoleonic/1791–1815. Zero overlap with the 52 reserved-final 1814–1815 French-war entries.
- **Primary evaluation:** Leave-one-year-out CV (**63 folds**), reporting battle-weighted and equal-year-weighted `log_loss`, `brier`, and overall `auc`.
- **Secondary evaluation:** Leave-one-decade-out CV (**10 folds**), reporting battle-weighted and equal-decade-weighted `log_loss`, `brier`, and `auc`.
- **Paired uncertainty:** Deterministic year-cluster bootstrap (`2,000` resamples, seed `20261206`) on `delta = metric(graded) - metric(binary)` (negative `delta` favors graded for `log_loss`/`brier`; positive favors graded for `auc`).

## 3. Pre-registered comparators (strictly in-fold, zero test-loss leakage)

On every training fold `train`, held-out test losses are **never accessed**; models predict `P(y = 1 | x, a, b)` on `test`:

1. **`equal_odds`:** `p = 0.5`.
2. **`force_only`:** Binary logistic regression with force ratio `x` only (`bodart_ratings.fit(train, commanders=False)`).
3. **`binary`:** Standard binary `1/0` logistic regression (`bodart_ratings.fit(train, commanders=True, theta_sd=1.0)`).
4. **`g_comp_infold`:** Symmetric ridge on `g_comp` (`lambda_beta = 0.01`, `lambda_theta = 1.0`), mapped to probability via a zero-intercept logistic scale `p = sigmoid(k * s)` where `k` is fitted on in-sample `train` scores `s` (weak ridge `0.01 * k^2`).
5. **`g_comp_nested` (primary graded comparator):** Same `g_comp` ridge model, but the logistic scale `k` is fitted on **nested 5-fold (by year) out-of-fold `g_comp` scores strictly inside `train`**, matching out-of-sample shrinkage without touching `test`.
6. **`m_loss_nested`:** Pure net loss-share margin (`m_loss`) ridge model calibrated via the exact same nested 5-fold out-of-fold logistic scale `k`.

## 4. Honest reporting rule

All results — whether `g_comp_nested` beats, ties, or loses to `binary` — are preserved and published verbatim with paired bootstrap 95% intervals. No frozen models or inputs are modified.

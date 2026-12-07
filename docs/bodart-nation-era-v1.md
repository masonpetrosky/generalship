# Bodart Time-Varying Army Quality (`nation × era`) & Era Force-Slope Experiment (`bodart-nation-era-v1`)

- Status: **pre-registered design**, committed before executing `--run`.
- Scope: Milestone 3 specification test — testing whether allowing army/state quality to vary across historical eras (`gamma_nation + phi_nation_era`) and/or adding era-varying force slopes (`(beta + delta_era) * x`) improves held-out 28-decade CV over static `force + nation + command` (`bodart-nation-confounding-v1`), before locking in a formal `bodart-ratings-v6` admission decision.
- Inputs (immutable, zero new downloads):
  - `data/bodart/nation-confounding-v1/cohort.json` (`611 / 624` mapped `v5` engagements across `28` calendar-decade folds, `39` nations/belligerents, `705` commanders; `13` unmapped OCR rows explicitly excluded).

## 1. Era Partition

Identical to `bodart-era-slope-v1`:
- `17th_c_1619_1699`: `year < 1700`
- `18th_c_1700_1790`: `1700 <= year <= 1790`
- `napoleonic_1791_1815`: `1791 <= year <= 1815`
- `post_1815_1816_1904`: `year >= 1816`

Each engagement side carries both its pooled nation (`nation_a`, `nation_b`) and its era-specific nation (`nation_era_a = f"{nation_a}__{era}"`, `nation_era_b = f"{nation_b}__{era}"`).

## 2. Models Compared (Paired 28-Fold Leave-One-Decade-Out CV)

All models are evaluated on the exact same `611` engagements and `28` calendar-decade folds using `generalship.bodart_common.fit_regularized_logistic`:

1. `force_plus_command` (`v5` baseline on the `611` rows):
   $$\eta = \beta x + (\theta_a - \theta_b), \quad \theta \sim \mathcal{N}(0, 1^2)$$
2. `static_joint` (`bodart-nation-confounding-v1` winner):
   $$\eta = \beta x + (\gamma_{\text{nat}(a)} - \gamma_{\text{nat}(b)}) + (\theta_a - \theta_b), \quad \gamma \sim \mathcal{N}(0, 1^2), \; \theta \sim \mathcal{N}(0, 1^2)$$
3. `static_joint_plus_era_slope` (adds hierarchical era force slope $\delta_{\text{era}} \sim \mathcal{N}(0, 0.5^2)$):
   $$\eta = (\beta + \delta_{\text{era}}) x + (\gamma_{\text{nat}(a)} - \gamma_{\text{nat}(b)}) + (\theta_a - \theta_b)$$
4. `hier_nation_era_0.5` (adds hierarchical `nation × era` deviation $\phi_{\text{nat,era}} \sim \mathcal{N}(0, 0.5^2)$):
   $$\eta = \beta x + (\gamma_{\text{nat}(a)} + \phi_{\text{nat}(a),\text{era}} - \gamma_{\text{nat}(b)} - \phi_{\text{nat}(b),\text{era}}) + (\theta_a - \theta_b)$$
5. `hier_nation_era_1.0` (looser `nation × era` prior $\phi_{\text{nat,era}} \sim \mathcal{N}(0, 1.0^2)$):
   $$\eta = \beta x + (\gamma_{\text{nat}(a)} + \phi_{\text{nat}(a),\text{era}} - \gamma_{\text{nat}(b)} - \phi_{\text{nat}(b),\text{era}}) + (\theta_a - \theta_b)$$
6. `full_combined` (`nation × era` $\phi \sim \mathcal{N}(0, 0.5^2)$ **plus** era force slope $\delta_{\text{era}} \sim \mathcal{N}(0, 0.5^2)$):
   $$\eta = (\beta + \delta_{\text{era}}) x + (\gamma_{\text{nat}(a)} + \phi_{\text{nat}(a),\text{era}} - \gamma_{\text{nat}(b)} - \phi_{\text{nat}(b),\text{era}}) + (\theta_a - \theta_b)$$
7. `nation_era_only` (ablation without commanders: $\gamma \sim \mathcal{N}(0, 1^2)$, $\phi \sim \mathcal{N}(0, 0.5^2)$).

## 3. Metrics & Diagnostics

- Held-out battle-weighted and equal-decade-weighted `log_loss` and `brier`.
- Paired decade-cluster bootstrap (`2,000` resamples, seed `20261207`) comparing every candidate against `static_joint`, `hier_nation_era_0.5` vs `nation_era_only` (does commander skill still add signal after era-specific army quality?), and `full_combined` vs `force_plus_command` (`v5`).
- Full-sample **effective nation rating by era** ($\gamma_{\text{nat}} + \phi_{\text{nat,era}}$) for major powers appearing across multiple eras.
- Full-sample **commander shrinkage comparison** (`theta_v5` vs `theta_static_joint` vs `theta_hier_nation_era_0.5`) across all commanders with $\ge 3$ engagements and top 20 commanders.

## 4. Non-Goals

- Diagnostic specification test only; does not modify `bodart-ratings-v5` or touch the `52` reserved-final 1814–1815 entries.
- Per owner policy (`2026-12-06`), data/design SHA-256 bindings and numerical outputs are strictly verified; `.py` file hashes are not pinned (Git commit history preserves exact code).

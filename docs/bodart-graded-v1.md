# Graded-outcome exploratory pilot (bodart-graded-v1): fixed design and admission

Prepared and primary-verified on 2026-12-06, before fitting. The owner's “Sounds good,
go ahead” accepts an exploratory graded-outcome pilot addressing the open owner decision
in `docs/roadmap.md` (“we should probably not reward the same reward for a pyrrhic victory
as we would for Hannibal at Cannae”). This standalone pilot reuses our already-pinned
primary image-checked Seven Years' War engagements (`bodart-syw-v1`) without fetching new
pages or modifying any earlier frozen cohort, model, registry, or the 52 reserved-final
entries.

## Denominator, loss readings, and composition transparency

Start from all **32 primary image-checked engagements** in `data/bodart/syw-v1/cohort.json`.
Every entry's printed `Verluste` / `Verl.` block on its retained scan
(`data/raw/bodart-syw-v1/p*.jpg`) is recorded verbatim in `data/bodart/graded-v1/losses.json`,
preserving composition tags (`gesamt_verlust`, `tot_u_verw_only`, `unqualified_verl`, or
`missing`):

- **31 of 32 engagements** have paired numerical loss totals for both sides.
- **1 engagement (`BL246-013` Hilbersdorf)** omits the winning Reichstruppen loss in Bodart
  and stays explicitly excluded in the ledger.
- **18 of 31 paired engagements** have full `gesamt_verlust` (including prisoners/missing) on
  both sides; the remaining 13 mix `tot_u_verw_only` or `unqualified_verl` on at least one
  side. A fixed `gesamt_verlust_only` sensitivity tests whether results hold when restricted
  strictly to those 18 matched-composition rows.

## Two symmetric graded targets (oriented `A < B`)

For each battle oriented alphabetically (`A < B`) with strengths `N_A, N_B`, printed losses
`L_A, L_B`, and binary winner indicator `y in {0, 1}`:

1. **Net loss-share margin (`m_loss`):**
   `m_loss = (L_B / N_B) - (L_A / N_A)` in `[-1, +1]`.
   Strictly antisymmetric under side swap (`A ↔ B` negates `m_loss`), with zero subjective
   tuning weights. Positive when A inflicts a higher percentage loss on B than A suffers.
   Pyrrhic victories where the winner suffers a higher loss share than the loser (Lobositz
   `-2.2 pp`, Prag `-0.2 pp`, Torgau 1760 `-7.6 pp`) receive negative loss-margin scores,
   while decisive routs (Landeshut `+77.4 pp`, Breslau `+42.8 pp`, Kolin `+27.6 pp`,
   Leuthen `+23.8 pp`) receive large positive scores.
2. **Composite win + loss-margin grade (`g_comp`, sensitivity):**
   `g_comp = 0.5 * (2*y - 1) + 0.5 * clip(m_loss / 0.25, -1, 1)` in `[-1, +1]`.
   Combines the recorded tactical win/loss (`±1`) with the clipped loss-share margin so a
   pyrrhic win remains positive but discounted (e.g., Torgau `+0.35`), an even win scores
   `+0.50`, and a Cannae-like rout (`≥ 25 pp` loss-share edge) scores `+1.00`.

## Fixed ridge paired-comparison model and evaluation

Fit a symmetric regularized linear paired-comparison model with no intercept:
`E[target_AB] = beta * log(N_A / N_B) + theta_A - theta_B`,
minimizing `sum_i (target_i - pred_i)^2 + lambda_beta * beta^2 + lambda_theta * sum_u theta_u^2`,
with fixed penalties `lambda_beta = 0.25`, `lambda_theta = 1.0`, solved via preconditioned
conjugate gradients and verified against the exact normal equations (`||H*coef - rhs||_inf < 1e-10`).
Approximate marginal 95% intervals use the ridge residual variance `s^2 * diag(H^-1)`.

- **Held-out evaluation:** Leave-one-calendar-year-out CV (7 folds, 1756–1762, 31 rows)
  comparing `Force + command`, `Force only`, and `Zero baseline` (`pred = 0`) on **RMSE**
  and **MAE** (both battle-weighted and year-weighted), for both `m_loss` and `g_comp`.
- **Direct comparison with binary `1/0`:** Fit the frozen `bodart_ratings.py` binary
  Bradley-Terry model on the exact same 31 rows so within-component ranks (`≥ 2` appearances)
  can be compared side-by-side across Binary `1/0`, `m_loss`, and `g_comp`, plus the
  `gesamt_verlust_only` (18 rows) sensitivity.

Commit this protocol, loss readings, prepared cohort, code, and unit tests before running
`python3 -m generalship.bodart_graded --run`. `--write` regenerates the report and CSV
without fitting; default mode verifies saved outputs.

# Graded-outcome replication (1701–1714, bodart-graded-1701-v1): fixed design and admission

Prepared and primary-verified on 2026-12-06, before fitting. The owner's “Sounds good,
go ahead” authorizes replicating the exact `bodart-graded-v1` graded-outcome protocol on
our **38 primary image-checked 1701–1714 engagements** (`data/bodart/1701-1714-v1/cohort.json`),
with zero new page downloads and zero changes to earlier cohorts, runs, registries, or the
52 reserved-final entries.

## Denominator and loss composition

All **38 of 38** primary image-checked engagements from `bodart-1701-1714-v1` have paired
printed loss totals in Bodart (`data/bodart/graded-1701-v1/losses.json`), reusing our 24
pinned scans (`p124`, `p126–p169`). Composition tags (`gesamt_verlust`, `tot_u_verw_only`,
`unqualified_verl`) stay explicit, with a fixed `gesamt_verlust_only` sensitivity on the
10 engagements where Bodart prints full `Gesamt-Verlust` tables for both sides.

## Exact replicated targets, model, and evaluation

Reuse `generalship/bodart_graded.py` unchanged:
- **Target 1 (`m_loss`):** `(L_B / N_B) - (L_A / N_A)` in `[-1, +1]`, strictly antisymmetric.
- **Target 2 (`g_comp`):** `0.5 * (2*y - 1) + 0.5 * clip(m_loss / 0.25, -1, 1)` in `[-1, +1]`.
- **Model:** Symmetric ridge paired-comparison model (`lambda_beta = 0.25`, `lambda_theta = 1.0`,
  no intercept), compared directly against the frozen binary `1/0` Bradley-Terry model on the
  exact same 38 rows.
- **Evaluation:** 12-fold leave-one-calendar-year-out CV (1701–1712, 38 rows) comparing
  `Force + command`, `Force only`, and `Zero baseline` on battle-weighted and year-weighted
  RMSE and MAE.

Commit this protocol, loss table, prepared cohort, code, and unit tests before running
`python3 -m generalship.bodart_graded_1701 --run`. `--write` regenerates the report and CSV
without fitting; default mode verifies saved outputs.

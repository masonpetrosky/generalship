# Head-to-head: graded `g_comp` vs binary `1/0` on held-out win/loss prediction (409 checked battles)

Primary-verified head-to-head experiment across all **409** checked paired-loss Bodart engagements (45 Thirty Years' War, 38 1701–1714, 31 Seven Years' War, 295 Napoleonic/1791–1815; all 52 reserved-final 1814–1815 entries excluded). Held-out test losses are never accessed; every model predicts binary win/loss `P(y = 1)` strictly out-of-sample.

## Primary evaluation: leave-one-year-out (63 folds, 409 rows)

| Model | Battle log loss | Battle Brier | Battle AUC | Year-weighted log loss | Year-weighted Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Binary `1/0` (force + command) | 0.592355 | 0.202875 | 0.7498 | 0.636421 | 0.222632 |
| Graded `g_comp` (nested OOF scale `k`) | 0.602918 | 0.206713 | 0.7358 | 0.645135 | 0.225248 |
| Graded `g_comp` (in-fold scale `k`) | 0.992475 | 0.244077 | 0.7404 | 1.139725 | 0.279912 |
| Pure `m_loss` (nested OOF scale `k`) | 0.638127 | 0.221987 | 0.6942 | 0.669146 | 0.236584 |
| Force only (binary logistic) | 0.659032 | 0.232322 | 0.6683 | 0.682481 | 0.244611 |
| Equal odds (0.5) | 0.693147 | 0.250000 | 0.5000 | 0.693147 | 0.250000 |

### Paired year-cluster bootstrap (2,000 resamples; negative delta favors graded over binary `1/0`)

Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.

| Comparison vs binary `1/0` | Battle log-loss Δ (95% CI) | Year-weighted log-loss Δ (95% CI) | Battle Brier Δ (95% CI) |
| --- | --- | --- | --- |
| `g_comp_nested − binary` | `+0.010432` ([`-0.001889`, `+0.024339`]) | `+0.008519` ([`-0.013026`, `+0.033157`]) | `+0.003782` ([`-0.001496`, `+0.009630`]) |
| `g_comp_infold − binary` | `+0.402132` ([`+0.255071`, `+0.580567`]) | `+0.506160` ([`+0.243948`, `+0.806160`]) | `+0.041714` ([`+0.023290`, `+0.062489`]) |
| `m_loss_nested − binary` | `+0.045359` ([`+0.017725`, `+0.073503`]) | `+0.031807` ([`-0.007763`, `+0.071730`]) | `+0.018960` ([`+0.008489`, `+0.030208`]) |

## Secondary evaluation: leave-one-decade-out (11 folds, 409 rows)

| Model | Battle log loss | Battle Brier | Battle AUC | Decade-weighted log loss | Decade-weighted Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Binary `1/0` (force + command) | 0.614378 | 0.213676 | 0.7116 | 0.616194 | 0.214040 |
| Graded `g_comp` (nested OOF scale `k`) | 0.624146 | 0.217265 | 0.7002 | 0.627950 | 0.219134 |
| Graded `g_comp` (in-fold scale `k`) | 1.019001 | 0.271119 | 0.7016 | 0.933601 | 0.270759 |
| Pure `m_loss` (nested OOF scale `k`) | 0.647298 | 0.226941 | 0.6739 | 0.634956 | 0.222038 |
| Force only (binary logistic) | 0.658972 | 0.232661 | 0.6675 | 0.640795 | 0.224443 |
| Equal odds (0.5) | 0.693147 | 0.250000 | 0.5000 | 0.693147 | 0.250000 |

## Provenance

- Design & admission: [`docs/bodart-graded-vs-binary-v1.md`](../docs/bodart-graded-vs-binary-v1.md)
- Prepared cohort (409 rows): [`data/bodart/graded-vs-binary-v1/cohort.json`](../data/bodart/graded-vs-binary-v1/cohort.json)
- Machine-readable CSV: [`artifacts/bodart-graded-vs-binary-v1.csv`](../artifacts/bodart-graded-vs-binary-v1.csv)
- Base Git commit before fit: `c16f5bacf0494d2e72454bddbe2c12dc4f4ec8d1`

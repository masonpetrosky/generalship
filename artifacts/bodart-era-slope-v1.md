# Era-varying force-slope experiment (624 Bodart v5 engagements, 28 decade folds)

Primary-verified pre-registered test of hierarchical era-specific force slopes `(beta_0 + delta_era) * x` across all **624** `bodart-ratings-v5` engagements (zero new downloads; all 52 reserved-final 1814–1815 entries excluded).

## Full-cohort fitted force slopes (`beta`) by era

| Era | Rows | Pooled `v5` `beta` | `era_sd = 0.5` effective `beta` | `era_sd = 2.0` effective `beta` |
| --- | ---: | ---: | ---: | ---: |
| `17th_c_1619_1699` | 67 | +0.8795 | +0.3746 | -0.1680 |
| `18th_c_1700_1790` | 102 | +0.8795 | +0.8208 | +0.8648 |
| `napoleonic_1791_1815` | 348 | +0.8795 | +1.1505 | +1.2388 |
| `post_1815_1816_1904` | 107 | +0.8795 | +0.5394 | +0.4731 |

## Overall leave-one-decade-out evaluation (28 folds, 624 rows)

| Model | Battle log loss | Battle Brier | Decade log loss | Decade Brier |
| --- | ---: | ---: | ---: | ---: |
| Pooled `v5` (single `beta` + command) | 0.621892 | 0.217391 | 0.685216 | 0.246113 |
| Era-varying `beta_era` (`delta_sd = 0.5` + command) | 0.622718 | 0.216661 | 0.676997 | 0.242062 |
| Era-varying `beta_era` (`delta_sd = 2.0` + command) | 0.629180 | 0.217968 | 0.677118 | 0.241396 |
| Force only with era slopes (`delta_sd = 0.5`) | 0.661525 | 0.233274 | 0.695601 | 0.250678 |
| Force only pooled (`v5` baseline) | 0.664921 | 0.235792 | 0.709647 | 0.257627 |
| Equal odds (0.5) | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

### Paired decade-cluster bootstrap (2,000 resamples; negative delta favors era-varying over pooled `v5`)

Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.

| Comparison | Battle log-loss Δ (95% CI) | Decade log-loss Δ (95% CI) | Battle Brier Δ (95% CI) |
| --- | --- | --- | --- |
| `era_sd_0.5 − pooled_v5` | `+0.001184` ([`-0.008107`, `+0.013798`]) | `-0.008193` ([`-0.025713`, `+0.008714`]) | `-0.000551` ([`-0.004019`, `+0.004279`]) |
| `era_sd_2.0 − pooled_v5` | `+0.008023` ([`-0.008622`, `+0.033976`]) | `-0.008106` ([`-0.041844`, `+0.023300`]) | `+0.000914` ([`-0.004640`, `+0.009843`]) |

## Held-out log loss by era

| Era | Rows | Pooled `v5` | `era_sd = 0.5` | `era_sd = 2.0` | Force-only pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| `17th_c_1619_1699` | 67 | 0.713316 | 0.693504 | 0.690177 | 0.730700 |
| `18th_c_1700_1790` | 102 | 0.655598 | 0.689210 | 0.721026 | 0.678511 |
| `napoleonic_1791_1815` | 348 | 0.578220 | 0.576588 | 0.579196 | 0.642242 |
| `post_1815_1816_1904` | 107 | 0.674552 | 0.665042 | 0.666000 | 0.684533 |

## Provenance

- Design & admission: [`docs/bodart-era-slope-v1.md`](../docs/bodart-era-slope-v1.md)
- Prepared cohort (624 rows): [`data/bodart/era-slope-v1/cohort.json`](../data/bodart/era-slope-v1/cohort.json)
- Machine-readable CSV: [`artifacts/bodart-era-slope-v1.csv`](../artifacts/bodart-era-slope-v1.csv)
- Base Git commit before fit: `735dbee4d37c9c3a0928aa9185c7324bf8773cee`

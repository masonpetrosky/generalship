# Bodart provisional ratings v4: expanded 589-engagement multi-century rerun

Primary-verified expansion integrating our verified Seven Years' War (`bodart-syw-v1`, 40 rows) and 1701–1714 Spanish Succession & Great Northern War (`bodart-1701-1714-v1`, 42 rows) cohorts into `bodart-ratings-v3`, using the frozen symmetric force-adjusted solver across the same **28 calendar-decade folds** (1619–1904). All 52 reserved-final 1814–1815 entries remain excluded. This is a development diagnostic, not causal generalship or WAR.

## Held-out comparison: v1 → v2 → v3 → v4 (28 calendar-decade folds)

| Version / model | Rows | Battle log loss | Battle Brier | Decade-weighted log loss | Decade-weighted Brier | Force slope (`beta`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **v4 Force + command (expanded)** | **589** | **0.619021** | 0.215991 | **0.692401** | 0.249312 | 0.888971 |
| v4 Force only (expanded) | 589 | 0.662247 | 0.234359 | 0.715116 | 0.260075 | — |
| v4 Force + command (paired 542 test IDs) | 542 | 0.616504 | 0.214895 | 0.697089 | 0.251191 | — |
| v3 Force + command | 542 | 0.614992 | 0.214283 | 0.688337 | 0.247158 | 0.857733 |
| v2 Force + command | 542 | 0.618308 | 0.215952 | 0.696562 | 0.251044 | 0.826380 |
| v1 Force + command | 542 | 0.638346 | 0.223695 | 0.701488 | 0.253022 | 0.843318 |
| Equal odds (0.5) | — | 0.693147 | 0.250000 | 0.693147 | 0.250000 | — |

## Coverage and connectivity changes (v3 → v4)

- **Engagements:** **542 → 589** (+47 newly rescued primary-checked engagements: +21 Seven Years' War, +26 1701–1714).
- **Checked force pairs:** **372 → 435** (73.9%).
- **Command labels:** **637 → 691** estimated labels; **73 → 82** provisional orders (`≥ 3` appearances).
- **Connectivity:** **189 → 200** opponent components (largest component: **186 → 187** labels).

## Provisional leaders across major opponent components (`≥ 3` appearances)

All 82 provisional orders across components are browsable in the [interactive explorer](../bodart/explorer.html) and downloadable in [`artifacts/bodart-ratings-v4.csv`](../artifacts/bodart-ratings-v4.csv). Marginal 95% Laplace intervals overlap widely; components have no common scale.

| Comp | Rank | Unit | W–L | Checked | Theta | 95% interval | SD 0.5 / SD 2 / Checked-only |
| ---: | ---: | --- | :---: | :---: | ---: | :---: | :---: |
| 1 | 1 | `napoleon i` | 36–2 | 38/38 | +2.272 | [+1.311, +3.233] | 1 / 1 / 1 |
| 1 | 2 | `lord wellington` | 10–0 | 10/10 | +1.559 | [+0.222, +2.896] | 2 / 2 / 2 |
| 1 | 3 | `gouvion st cyr` | 9–1 | 10/10 | +1.229 | [-0.047, +2.506] | 3 / 6 / 3 |
| 1 | 4 | `gf suworow` | 5–0 | 4/5 | +1.211 | [-0.251, +2.673] | 4 / 3 / 6 |
| 1 | 5 | `gf wittgenstein` | 5–2 | 7/7 | +1.136 | [-0.181, +2.452] | 7 / 4 / 4 |
| 1 | 6 | `davoust` | 6–1 | 7/7 | +1.083 | [-0.250, +2.416] | 6 / 5 / 5 |
| 1 | 7 | `baron melas` | 7–1 | 8/8 | +0.964 | [-0.421, +2.349] | 8 / 8 / 7 |
| 1 | 8 | `moreau` | 12–4 | 16/16 | +0.876 | [-0.178, +1.930] | 5 / 10 / 9 |
| 1 | 9 | `sir abercrombie` | 4–0 | 4/4 | +0.862 | [-0.712, +2.436] | 9 / 7 / 8 |
| 1 | 10 | `lannes` | 3–0 | 3/3 | +0.794 | [-0.812, +2.401] | 10 / 9 / 10 |
| 1 | 11 | `richepanse` | 4–0 | 4/4 | +0.716 | [-0.879, +2.311] | 11 / 11 / 11 |
| 1 | 12 | `erzhz karl v österreich` | 11–11 | 22/22 | +0.621 | [-0.314, +1.557] | 14 / 12 / 12 |
| 1 | 13 | `hz v braunschweig` | 4–2 | 4/6 | +0.612 | [-0.725, +1.948] | 12 / 14 / 21 |
| 1 | 14 | `gf wurmser` | 4–3 | 7/7 | +0.579 | [-0.832, +1.991] | 18 / 13 / 13 |
| 1 | 15 | `baron beaulieu` | 2–2 | 4/4 | +0.510 | [-1.094, +2.114] | 20 / 15 / 14 |
| 2 | 1 | `hz v vendôme` | 4–0 | 3/4 | +1.075 | [-0.468, +2.618] | 2 / 1 / 2 |
| 2 | 2 | `pz eugen v savoyen` | 6–1 | 6/7 | +1.071 | [-0.265, +2.407] | 1 / 2 / 1 |
| 2 | 3 | `gf starhemberg` | 2–1 | 3/3 | +0.378 | [-1.210, +1.967] | 3 / 3 / 3 |
| 3 | 1 | `friedrich ii` | 7–2 | 8/9 | +1.033 | [-0.252, +2.318] | 1 / 1 / 1 |
| 3 | 2 | `gf daun` | 2–1 | 3/3 | +0.559 | [-1.023, +2.141] | 2 / 2 / 2 |
| 3 | 3 | `fm prinz karl v lothringen` | 2–3 | 3/5 | -0.198 | [-1.668, +1.272] | 3 / 3 / 3 |
| 4 | 1 | `bern` | 1–2 | 0/3 | -0.150 | [-1.735, +1.434] | 1 / 1 / — |
| 4 | 2 | `görgey` | 1–3 | 0/4 | -0.454 | [-1.952, +1.043] | 2 / 2 / — |
| 5 | 1 | `könig karl xii` | 4–3 | 6/7 | +0.343 | [-0.975, +1.662] | 1 / 1 / 1 |

## Provenance

- Design & admission: [`docs/bodart-ratings-v4.md`](../docs/bodart-ratings-v4.md)
- Prepared v4 cohort: [`data/bodart/ratings-v4/cohort.json`](../data/bodart/ratings-v4/cohort.json)
- Full estimates CSV: [`artifacts/bodart-ratings-v4.csv`](../artifacts/bodart-ratings-v4.csv)
- Saved run JSON: [`artifacts/bodart-ratings-v4.json`](../artifacts/bodart-ratings-v4.json)
- Base Git commit before fit: `a720cbdfff622f48da492eff46f3887cdf91a3fe`

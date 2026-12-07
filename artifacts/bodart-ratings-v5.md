# Bodart ratings v5: 624-engagement multi-century binary & 409-row graded comparison (1619–1904)

Primary-verified multi-century expansion integrating `bodart-tyw-v1` (+35 rescued 17th-century rows and 10 index alias groups, plus the pinned `p924.jpg` Condé bridge linking Seneffe 1674 to the Thirty Years' War) into `bodart-ratings-v4`. Expands checked force pairs from **435/589** to **480/624** (76.9%), provisional binary orders (`≥ 3` appearances) from **82** to **93**, and the paired multi-era graded `g_comp` dataset from **364** to **409** checked engagements (1619–1815). All 52 reserved-final 1814–1815 entries remain excluded. Exploratory descriptive diagnostic, not causal WAR.

## Held-out binary `1/0` evaluation (28 calendar-decade folds)

| Version / Cohort | Rows | Battle log loss | Battle Brier | Decade log loss | Decade Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **v5 Force + command (all rows)** | 624 | **0.621892** | 0.217391 | **0.685216** | 0.246113 |
| v5 Force only (all rows) | 624 | 0.664921 | 0.235792 | 0.709647 | 0.257627 |
| v5 Force + command (paired 542 subset) | 542 | 0.615285 | 0.214358 | 0.691724 | 0.248739 |
| v4 Force + command (all 589 rows) | 589 | 0.619021 | 0.215991 | 0.692401 | 0.249312 |
| v3 Force + command (paired 542 rows) | 542 | 0.614992 | 0.214283 | 0.688337 | 0.247158 |
| Equal odds baseline | — | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

## Multi-era graded-outcome evaluation (409 checked rows, 63 leave-one-year-out folds, 1619–1815)

Covers 45 Thirty Years' War, 38 1701–1714, 31 Seven Years' War, and 295 double-transcribed Napoleonic/1791–1815 engagements (116 full `Gesamt-Verlust`, 293 mixed, 35 pyrrhic wins).

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.2396 | 0.1719 | 0.2468 | 0.2164 |
| Net loss-share margin (`m_loss`) | Force only | 0.2364 | 0.1717 | 0.2468 | 0.2175 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.2649 | 0.1904 | 0.2545 | 0.2185 |
| Composite grade (`g_comp`) | Force + command | 0.7046 | 0.6004 | 0.7120 | 0.6638 |
| Composite grade (`g_comp`) | Force only | 0.7392 | 0.6895 | 0.7635 | 0.7400 |
| Composite grade (`g_comp`) | Zero baseline | 0.7895 | 0.7631 | 0.7976 | 0.7815 |

## Selected top provisional orders (`≥ 3` appearances, 93 total across 201 components)

Checked-only sensitivity covers **480** rows. Full 93-order table is in [`artifacts/bodart-ratings-v5.csv`](../artifacts/bodart-ratings-v5.csv) and the interactive explorer (`bodart/explorer.html`).

| Comp | Rank | Unit | W–L | Binary `theta` (95% CI) | `g_comp` rank (`theta`) |
| ---: | ---: | --- | :---: | --- | --- |
| 1 | #1 | `napoleon i` | 36–2 | `+2.273` ([+1.31, +3.23]) | #2 (`+0.661`) |
| 1 | #2 | `lord wellington` | 10–0 | `+1.560` ([+0.22, +2.90]) | #5 (`+0.543`) |
| 1 | #3 | `gouvion st cyr` | 9–1 | `+1.230` ([-0.05, +2.51]) | #6 (`+0.534`) |
| 1 | #4 | `gf suworow` | 5–0 | `+1.212` ([-0.25, +2.67]) | #1 (`+0.764`) |
| 1 | #5 | `gf wittgenstein` | 5–2 | `+1.135` ([-0.18, +2.45]) | #4 (`+0.609`) |
| 1 | #6 | `davoust` | 6–1 | `+1.084` ([-0.25, +2.42]) | #3 (`+0.643`) |
| 1 | #7 | `baron melas` | 7–1 | `+0.967` ([-0.42, +2.35]) | #7 (`+0.460`) |
| 1 | #8 | `moreau` | 12–4 | `+0.877` ([-0.18, +1.93]) | #8 (`+0.428`) |
| 1 | #12 | `erzhz karl v österreich` | 11–11 | `+0.623` ([-0.31, +1.56]) | #20 (`+0.223`) |
| 1 | #17 | `soult` | 7–6 | `+0.447` ([-0.65, +1.54]) | #10 (`+0.409`) |
| 1 | #18 | `ney` | 6–2 | `+0.435` ([-0.86, +1.73]) | #23 (`+0.150`) |
| 1 | #20 | `pz v koburg` | 6–3 | `+0.384` ([-0.84, +1.61]) | — |
| 1 | #22 | `lecourbe` | 5–3 | `+0.287` ([-0.96, +1.53]) | #16 (`+0.243`) |
| 1 | #28 | `suchet` | 7–4 | `+0.206` ([-1.00, +1.41]) | #30 (`+0.095`) |
| 1 | #34 | `masséna` | 12–11 | `+0.110` ([-0.80, +1.02]) | #29 (`+0.109`) |
| 1 | #37 | `jourdan` | 4–5 | `+0.046` ([-1.15, +1.24]) | #56 (`-0.091`) |
| 1 | #43 | `fh v kray` | 4–6 | `-0.064` ([-1.25, +1.12]) | #31 (`+0.090`) |
| 1 | #51 | `pichegru` | 3–5 | `-0.496` ([-1.81, +0.82]) | #59 (`-0.167`) |
| 1 | #54 | `blake` | 1–7 | `-0.938` ([-2.30, +0.42]) | #70 (`-0.433`) |
| 2 | #1 | `a k prinz conde` | 6–0 | `+1.342` ([-0.09, +2.78]) | #1 (`+0.624`) |
| 2 | #2 | `fm gf torstenson` | 4–0 | `+0.875` ([-0.68, +2.43]) | #2 (`+0.532`) |
| 2 | #3 | `fm gf baner` | 3–0 | `+0.836` ([-0.76, +2.44]) | — |
| 2 | #4 | `fm gf mercy` | 2–2 | `+0.245` ([-1.28, +1.77]) | #4 (`+0.443`) |
| 3 | #1 | `hz v vendôme` | 4–0 | `+1.076` ([-0.47, +2.62]) | #1 (`+0.640`) |
| 3 | #2 | `pz eugen v savoyen` | 6–1 | `+1.069` ([-0.27, +2.41]) | #2 (`+0.287`) |
| 3 | #3 | `gf starhemberg` | 2–1 | `+0.378` ([-1.21, +1.97]) | #3 (`+0.257`) |
| 4 | #1 | `friedrich ii` | 7–2 | `+1.032` ([-0.25, +2.32]) | #2 (`+0.469`) |
| 4 | #2 | `gf daun` | 2–1 | `+0.560` ([-1.02, +2.14]) | #1 (`+0.537`) |
| 4 | #3 | `fm prinz karl v lothringen` | 2–3 | `-0.195` ([-1.66, +1.27]) | #5 (`-0.114`) |
| 5 | #1 | `gustav ii adolf` | 4–1 | `+0.845` ([-0.59, +2.28]) | #1 (`+0.617`) |
| 5 | #2 | `generalissimus hz wallenstein` | 2–1 | `+0.388` ([-1.19, +1.97]) | #2 (`+0.356`) |
| 5 | #3 | `gen lt gf tilly` | 4–3 | `+0.237` ([-1.07, +1.54]) | #3 (`+0.306`) |
| 5 | #4 | `gen lt gf buquoy` | 2–1 | `+0.194` ([-1.38, +1.77]) | #4 (`+0.156`) |
| 5 | #5 | `gf mannsfeld` | 1–2 | `-0.060` ([-1.62, +1.50]) | — |
| 5 | #6 | `hz christian v braunschweig` | 1–2 | `-0.203` ([-1.77, +1.36]) | #5 (`-0.262`) |
| 6 | #1 | `bern` | 1–2 | `-0.151` ([-1.74, +1.43]) | — |
| 6 | #2 | `görgey` | 1–3 | `-0.453` ([-1.95, +1.04]) | — |
| 7 | #1 | `könig karl xii` | 4–3 | `+0.340` ([-0.98, +1.66]) | #3 (`+0.099`) |
| 8 | #1 | `j b hood` | 1–2 | `-0.156` ([-1.75, +1.43]) | — |
| 8 | #2 | `j johnston` | 1–3 | `-0.179` ([-1.72, +1.36]) | — |
| 9 | #1 | `m gf v harcourt` | 3–1 | `+0.488` ([-1.01, +1.98]) | #1 (`+0.175`) |
| 9 | #2 | `gen lt marquis de lleganez` | 1–3 | `-0.493` ([-1.99, +1.00]) | #2 (`-0.175`) |
| 10 | #1 | `don ricardos` | 3–1 | `+0.497` ([-1.00, +2.00]) | #1 (`+0.398`) |
| 10 | #2 | `b g daoust` | 1–2 | `-0.280` ([-1.86, +1.30]) | #2 (`-0.165`) |
| 11 | #1 | `gf radetzky` | 4–0 | `+0.845` ([-0.77, +2.46]) | — |
| 11 | #2 | `könig carlo alberto von sardinien` | 1–2 | `-0.395` ([-2.01, +1.22]) | — |
| 13 | #1 | `gf scheremetjew` | 1–2 | `-0.581` ([-2.17, +1.01]) | #4 (`-0.442`) |
| 14 | #1 | `g garibaldi` | 2–2 | `-0.005` ([-1.48, +1.47]) | — |
| 15 | #1 | `hz ferdinand v braunschweig` | 3–1 | `+0.488` ([-1.01, +1.99]) | #1 (`+0.259`) |
| 16 | #1 | `pz heinrich v preussen` | 2–1 | `+0.326` ([-1.24, +1.89]) | — |
| 18 | #1 | `pz friedrich karl von preussen` | 3–0 | `+0.917` ([-0.68, +2.51]) | — |
| 19 | #1 | `mqs de la roche jacquelin` | 3–1 | `+0.165` ([-1.37, +1.70]) | #1 (`+0.052`) |
| 20 | #1 | `kosciuszko` | 2–1 | `+0.311` ([-1.25, +1.87]) | — |
| 23 | #1 | `gf heister` | 3–0 | `+0.874` ([-0.74, +2.49]) | #1 (`+0.562`) |
| 23 | #2 | `fst rákóczi` | 0–3 | `-0.859` ([-2.48, +0.76]) | #2 (`-0.513`) |
| 26 | #1 | `markgf ludwig v baden` | 2–1 | `+0.411` ([-1.14, +1.97]) | — |
| 29 | #1 | `rosecrans` | 2–1 | `+0.159` ([-1.46, +1.78]) | — |
| 33 | #1 | `gf lambert` | 3–0 | `+0.646` ([-1.01, +2.30]) | — |

## Provenance

- Design & admission: [`docs/bodart-ratings-v5.md`](../docs/bodart-ratings-v5.md)
- Prepared cohort (624 rows): [`data/bodart/ratings-v5/cohort.json`](../data/bodart/ratings-v5/cohort.json)
- Machine-readable CSV (93 orders): [`artifacts/bodart-ratings-v5.csv`](../artifacts/bodart-ratings-v5.csv)
- Base Git commit before fit: `de2fc9a5aaf8e9da7c926fe18d8f1fdcc21a3cf5`

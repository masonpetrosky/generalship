# Multi-era graded-outcome comparison (364 checked Bodart engagements, 1701–1815)

Primary-verified multi-era scaling of `bodart-graded-v1` across **364** checked Bodart engagements (295 double-transcribed Napoleonic/1791–1815 rows from `frame-v1.json`, 31 Seven Years' War rows, and 38 1701–1714 rows) using zero new downloads and the exact same fixed `m_loss`, `g_comp`, and symmetric ridge paired-comparison solver. All 52 reserved-final 1814–1815 French-war entries remain excluded. Exploratory single-compiler diagnostic, not causal WAR.

## Coverage, pyrrhic wins, and force slopes

- **Admitted paired-loss engagements:** **364** (100 full `Gesamt-Verlust` pairs, 264 mixed `tot u. verw.` / unqualified `Verl.`; 52 checked candidates excluded for missing/unquantified losses).
- **Labels & components:** **366** canonical `v4` labels across **78** opponent components (**66** with `≥ 3` appearances, **117** with `≥ 2`).
- **Pyrrhic wins (`winner loss % > loser loss %`):** **31** battles — largest: der Beresina 1812 (Napoleon I., `-49.1 pp`), Golowtschin (= Holowczyn) 1708 (König Karl XII., `-18.3 pp`), Heilsberg 1807 (Napoleon I., `-9.8 pp`), Graz 1809 (Div.-Gen. Broussier, `-8.9 pp`), Sediman 1798 (Div.-Gen. Desaix, `-8.3 pp`).
- **Largest decisive routs:** Alsheim 1793 (Gen.-Lt. Pz. v. Hohenlohe, `+99.0 pp`), Kobrin 1812 (Gen. d. Kav. Gf. Tormassow, `+98.2 pp`), Chur 1799 (Gen. Masséna, `+87.2 pp`), Sendling (= Untersendling) 1705 (GWM. Fh. v. Kriechbaum, `+85.0 pp`), Savenay 1793 (Div.-Gen. Marceau, `+83.2 pp`).
- **Fitted force slope (`beta`):** `+0.1956` (`m_loss`), `+0.4959` (`g_comp`), vs `+1.1223` (binary `1/0`).

## Leave-one-year-out held-out evaluation (41 folds, 364 rows)

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.2256 | 0.1627 | 0.2227 | 0.1848 |
| Net loss-share margin (`m_loss`) | Force only | 0.2246 | 0.1610 | 0.2257 | 0.1879 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.2567 | 0.1819 | 0.2325 | 0.1858 |
| Composite grade (`g_comp`) | Force + command | 0.6905 | 0.5868 | 0.6703 | 0.6095 |
| Composite grade (`g_comp`) | Force only | 0.7235 | 0.6721 | 0.7221 | 0.6919 |
| Composite grade (`g_comp`) | Zero baseline | 0.7800 | 0.7544 | 0.7627 | 0.7453 |

## Binary `1/0` vs Graded within-component orders (`≥ 3` appearances on same 364 rows)

Ordered by `g_comp` within each connected opponent component. Conditional 95% intervals for `g_comp` overlap widely for most pairs; components have no common scale. All `≥ 2` orders appear in the CSV.

| Comp | Label | W–L | Binary `1/0` rank | `g_comp` rank (`theta`, 95% CI) | `m_loss` rank | `Gesamt-Verlust`-only rank |
| ---: | --- | :---: | :---: | --- | :---: | :---: |
| 1 | FM. Gf. Suworow | 3–0 | #7 | **#1** (`+0.765`, [+0.371, +1.158]) | #3 | 1 |
| 1 | Gen. Bonaparte | 34–2 | #1 | **#2** (`+0.662`, [+0.500, +0.823]) | #16 | 3 |
| 1 | Marschall Davoust | 5–0 | #2 | **#3** (`+0.643`, [+0.314, +0.972]) | #21 | 1 |
| 1 | Gen.-Lt. Gf. Wittgenstein | 5–1 | #4 | **#4** (`+0.609`, [+0.313, +0.905]) | #13 | 5 |
| 1 | Gen.-Lt. Sir Wellesley | 8–0 | #3 | **#5** (`+0.543`, [+0.246, +0.840]) | #15 | 1 |
| 1 | Div.-Gen. Gouvion St. Cyr | 7–1 | #6 | **#6** (`+0.535`, [+0.249, +0.820]) | #7 | 4 |
| 1 | Gen. d. Kav. Fh. v. Melas | 7–1 | #8 | **#7** (`+0.461`, [+0.175, +0.747]) | #8 | 7 |
| 1 | Div.-Gen. Moreau | 12–2 | #5 | **#8** (`+0.429`, [+0.207, +0.650]) | #33 | 8 |
| 1 | Marschall Victor | 3–2 | #15 | **#9** (`+0.427`, [+0.100, +0.753]) | #2 | — |
| 1 | Marschall Soult | 7–4 | #12 | **#10** (`+0.409`, [+0.149, +0.669]) | #1 | 1 |
| 1 | Gen.-Lt. Sir Abercrombie | 4–0 | #9 | **#12** (`+0.393`, [+0.003, +0.783]) | #39 | — |
| 1 | Marschall Lannes | 3–0 | #10 | **#14** (`+0.316`, [-0.087, +0.720]) | #29 | — |
| 1 | FZM. Baron Beaulieu | 1–2 | #25 | **#15** (`+0.294`, [-0.089, +0.677]) | #14 | — |
| 1 | Div.-Gen. Lecourbe | 5–3 | #21 | **#16** (`+0.243`, [-0.053, +0.539]) | #9 | — |
| 1 | FML. Fh. v. Elsnitz | 2–1 | #19 | **#17** (`+0.234`, [-0.160, +0.627]) | #10 | — |
| 1 | Gen.-Lt. Erbpz. v. Braunschweig | 2–2 | #17 | **#18** (`+0.233`, [-0.139, +0.605]) | #32 | 2 |
| 1 | FM. Gf. Wurmser | 3–3 | #16 | **#19** (`+0.230`, [-0.063, +0.524]) | #24 | — |
| 1 | FM. Erzhz. Karl v. Österreich | 10–11 | #14 | **#20** (`+0.223`, [+0.039, +0.408]) | #35 | 9 |
| 1 | FZM. Gf. Sztarray | 1–3 | #34 | **#21** (`+0.168`, [-0.178, +0.514]) | #27 | — |
| 1 | Marschall Ney | 4–1 | #18 | **#23** (`+0.150`, [-0.198, +0.499]) | #22 | — |
| 1 | Gen. Championnet | 1–2 | #40 | **#24** (`+0.140`, [-0.264, +0.545]) | #5 | — |
| 1 | FML. Fh. v. Hiller | 1–2 | #28 | **#25** (`+0.138`, [-0.239, +0.515]) | #38 | — |
| 1 | Div.-Gen. Desaix | 2–1 | #22 | **#27** (`+0.115`, [-0.276, +0.507]) | #50 | — |
| 1 | Gen. Dumouriez | 2–2 | #42 | **#28** (`+0.112`, [-0.284, +0.508]) | #56 | — |
| 1 | Gen. Masséna | 12–10 | #37 | **#29** (`+0.110`, [-0.080, +0.300]) | #12 | 2 |
| 1 | Gen. Suchet | 7–4 | #23 | **#30** (`+0.094`, [-0.197, +0.386]) | #4 | — |
| 1 | FML. Fh. v. Kray | 4–6 | #49 | **#31** (`+0.090`, [-0.165, +0.344]) | #23 | 11 |
| 1 | Gen. Brune | 2–2 | #32 | **#32** (`+0.087`, [-0.324, +0.499]) | #52 | 1 |
| 1 | FZM. Gf. Latour | 1–3 | #44 | **#33** (`+0.087`, [-0.269, +0.444]) | #40 | — |
| 1 | Div.-Gen. Lefebvre | 2–2 | #36 | **#34** (`+0.087`, [-0.273, +0.447]) | #20 | — |
| 1 | FML. Baron Davidovich | 1–2 | #39 | **#37** (`+0.065`, [-0.317, +0.448]) | #45 | — |
| 1 | Div.-Gen. Grenier | 1–2 | #47 | **#39** (`+0.059`, [-0.336, +0.454]) | #25 | — |
| 1 | Div.-Gen. Macdonald | 2–2 | #30 | **#41** (`+0.052`, [-0.330, +0.434]) | #60 | 17 |
| 1 | FM. Hz. v. York | 2–2 | #48 | **#42** (`+0.037`, [-0.369, +0.443]) | #48 | 2 |
| 1 | FM. Fürst Schwarzenberg | 3–1 | #20 | **#45** (`+0.019`, [-0.351, +0.389]) | #57 | 14 |
| 1 | FZM. Gf. Clerfayt | 2–1 | #29 | **#46** (`+0.013`, [-0.386, +0.412]) | #41 | — |
| 1 | Gen. Schérer | 1–2 | #58 | **#47** (`+0.011`, [-0.385, +0.407]) | #18 | — |
| 1 | Gen.-Lt. Colli | 1–3 | #45 | **#48** (`+0.008`, [-0.331, +0.347]) | #34 | — |
| 1 | Gen. Kutusow | 1–3 | #33 | **#49** (`+0.007`, [-0.339, +0.352]) | #28 | 13 |
| 1 | Erzhz. Ferdinand v. Österreich | 2–1 | #27 | **#50** (`+0.004`, [-0.414, +0.422]) | #51 | — |
| 1 | Div.-Gen. Hoche | 2–1 | #38 | **#52** (`-0.020`, [-0.417, +0.377]) | #59 | — |
| 1 | Marschall Oudinot | 1–3 | #64 | **#53** (`-0.027`, [-0.390, +0.337]) | #43 | — |
| 1 | Gen. d. Kav. Fh. v. Bennigsen | 0–3 | #67 | **#54** (`-0.042`, [-0.415, +0.330]) | #36 | 12 |
| 1 | Div.-Gen. Jourdan | 2–5 | #60 | **#56** (`-0.091`, [-0.377, +0.195]) | #42 | 6 |
| 1 | Div.-Gen. Pichegru | 1–2 | #63 | **#59** (`-0.167`, [-0.566, +0.232]) | #44 | — |
| 1 | Gen. d. Kav. Erzhz. Johann v. Österreich | 2–3 | #54 | **#62** (`-0.203`, [-0.572, +0.166]) | #66 | 16 |
| 1 | Vizekönig Pz. Eugen Beauharnais | 3–4 | #61 | **#64** (`-0.212`, [-0.556, +0.132]) | #65 | 15 |
| 1 | FML. Fh. v. Hotze | 2–5 | #68 | **#66** (`-0.281`, [-0.574, +0.011]) | #69 | — |
| 1 | Gen.-Kpt. Blake | 1–6 | #73 | **#70** (`-0.433`, [-0.751, -0.114]) | #49 | — |
| 1 | FML. Fh. v. Ott | 0–3 | #72 | **#72** (`-0.506`, [-0.883, -0.129]) | #63 | — |
| 2 | A.-K. Hz. v. Vendôme | 3–0 | #1 | **#1** (`+0.640`, [+0.232, +1.048]) | #1 | — |
| 2 | FM. Pz. Eugen v. Savoyen | 3–1 | #2 | **#2** (`+0.287`, [-0.090, +0.664]) | #3 | — |
| 2 | FM. Gf. Starhemberg | 2–1 | #4 | **#3** (`+0.257`, [-0.167, +0.681]) | #2 | — |
| 3 | FM. Gf. Daun | 2–1 | #2 | **#1** (`+0.537`, [+0.107, +0.968]) | #2 | 1 |
| 3 | Friedrich II. | 6–2 | #1 | **#2** (`+0.469`, [+0.132, +0.805]) | #3 | 3 |
| 3 | FM. Prinz Karl v. Lothringen | 1–2 | #6 | **#5** (`-0.114`, [-0.526, +0.298]) | #4 | 4 |
| 4 | König Karl XII. | 4–2 | #1 | **#3** (`+0.098`, [-0.257, +0.453]) | #2 | — |
| 5 | Gen.-Kpt. Don Ricardos | 3–1 | #1 | **#1** (`+0.398`, [-0.013, +0.809]) | #1 | — |
| 5 | B.-G. Daoust | 1–2 | #2 | **#2** (`-0.165`, [-0.605, +0.274]) | #2 | — |
| 6 | Gen. d. Inf. Barclay de Tolly | 2–1 | #1 | **#1** (`+0.157`, [-0.275, +0.589]) | #1 | — |
| 7 | FM. Gf. Scheremetjew | 1–2 | #4 | **#4** (`-0.442`, [-0.904, +0.020]) | #4 | — |
| 8 | FM. Hz. Ferdinand v. Braunschweig | 3–1 | #1 | **#1** (`+0.259`, [-0.142, +0.661]) | #1 | 1 |
| 9 | Mqs. de La Roche-Jacquelin | 3–1 | #1 | **#1** (`+0.052`, [-0.375, +0.480]) | #1 | — |
| 10 | FM. Gf. Heister | 3–0 | #1 | **#1** (`+0.561`, [+0.108, +1.015]) | #1 | — |
| 10 | Fst. Rákóczi | 0–3 | #2 | **#2** (`-0.513`, [-0.966, -0.059]) | #2 | — |
| 11 | Gen. d. Inf. Fürst Bagration | 1–2 | #1 | **#1** (`-0.083`, [-0.522, +0.357]) | #1 | — |

## Provenance

- Design & admission: [`docs/bodart-graded-multi-v1.md`](../docs/bodart-graded-multi-v1.md)
- Prepared cohort (364 rows): [`data/bodart/graded-multi-v1/cohort.json`](../data/bodart/graded-multi-v1/cohort.json)
- Machine-readable comparison CSV (all `117` `≥ 2` orders): [`artifacts/bodart-graded-multi-v1.csv`](../artifacts/bodart-graded-multi-v1.csv)
- Base Git commit before fit: `4f2be6ceee66d3d69786261cd7628da7363c4e3c`

# Bodart provisional ratings v3: anomalous-force checks and 11 additional alias groups

Primary-verified paired rerun on the exact same **542 field engagements** (1619–1904) and **28 calendar-decade folds** as `bodart-ratings-v1` and `bodart-ratings-v2`, using the frozen symmetric force-adjusted solver without edits. All 52 reserved-final 1814–1815 entries remain excluded. This is a development diagnostic, not causal generalship or WAR.

## Paired held-out comparison: v1 → v2 → v3 (542 rows, 28 decade folds)

| Version / model | Battle log loss | Battle Brier | Decade-weighted log loss | Decade-weighted Brier | Force slope (`beta`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| v3 Force + command labels | **0.614992** | 0.214283 | **0.688337** | 0.247158 | 0.857733 |
| v3 Force only | 0.662347 | 0.234436 | 0.718457 | 0.261604 | — |
| v2 Force + command (8 aliases) | 0.618308 | 0.215952 | 0.696562 | 0.251044 | 0.826380 |
| v1 Force + command (raw labels) | 0.638346 | 0.223695 | 0.701488 | 0.253022 | 0.843318 |
| v1/v2 Force only | 0.663196 | 0.234880 | 0.719430 | 0.261950 | — |
| Equal odds (0.5) | 0.693147 | 0.250000 | 0.693147 | 0.250000 | — |

## Coverage and structure changes (v2 → v3)

- **Engagements:** 542 unchanged IDs; primary-checked force pairs rise from **354** to **372** (18 inspected, **9** corrected).
- **Command labels:** **655 → 637** estimated labels; **68 → 73** provisional orders (`≥ 3` appearances).
- **Connectivity:** **201 → 189** opponent components (largest component: **176 → 186** labels).

## Anomalous-force image checks (9 OCR corrections out of 18 inspected)

| ID | Year | Place | v2 personnel (A vs B) | Checked (A vs B) | Note |
| --- | ---: | --- | --- | --- | --- |
| `BL165-017` | 1711 | Faltschi (= am Pruth) | 860,000 vs 40,000 | 260,000 vs 40,000 | Major OCR correction: Turkish Gesamt-Stärke is 260.000 (140.000 + 120.000), not OCR 860000 (Faltschi 1711). |
| `BL221-010` | 1757 | Breslau (= an der Lohe) | 80,000 vs 90,000 | 80,000 vs 30,000 | Major OCR correction (reused from syw-v1): Bevern Gesamt-Stärke is 30.000 (20.000 + 10.000), not OCR 90000 (Breslau 1757). |
| `BL224-023` | 1758 | Krefeld | 47,000 vs 81,000 | 47,000 vs 31,000 | Major OCR correction (reused from syw-v1): Ferdinand strength is 31.000 M., not OCR 81000 (Krefeld 1758). |
| `BL238-019` | 1760 | Landeshut | 88,700 vs 10,800 | 38,700 vs 10,800 | Major OCR correction (reused from syw-v1): Laudon Gesamt-Stärke is 38.700 (30.000 + 8.700), not OCR 88700 (Landeshut 1760). |
| `BL243-002` | 1760 | Torgau | 44,000 vs 68,000 | 44,000 vs 66,000 | OCR correction (reused from syw-v1): Daun Gesamt-Stärke is 66.000 (46.000 + 20.000), not OCR 68000 (Torgau 1760). |
| `BL493-030` | 1828 | Achaltzikh | 11,000 vs 80,000 | 11,000 vs 20,000 | Major OCR correction: Turkish strength is 20.000 M., not OCR 80000 (Achaltzikh 1828). |
| `BL521-009` | 1860 | Castelfidardo | 90,000 vs 6,000 | 30,000 vs 6,000 | Major OCR correction: Sardinian strength is 30.000 M., not OCR 90000 (Castelfidardo 1860). |
| `BL585-015` | 1899 | Elandslaagte | 8,400 vs 1,200 | 3,400 vs 1,200 | Major OCR correction: British strength is 3.400 M., not OCR 8400 (Elandslaagte 1899). |
| `BL597-025` | 1904 | Liao-jang | 160,000 vs 136,000 | 150,000 vs 135,000 | OCR correction: Russian Gesamt-Stärke is 150.000 (not 160000) and Japanese is 135.000 (not 136000) (Liao-jang 1904). |

Nine additional flagged rows (`BL094-022`, `BL095-009`, `BL115-002`, `BL122-017`, `BL130-023`, `BL175-002`, `BL251-001`, `BL552-002`, `BL576-025`) matched printed Bodart totals exactly.

## Eleven additional Bodart index alias groups (19 total with v2)

| Group | Canonical unit | v2 labels merged | Appearances | Index omissions |
| --- | --- | ---: | ---: | --- |
| Jourdan | `jourdan` | 2 | 9 | none |
| Hotze | `fh v hotze` | 2 | 7 | none |
| Prinz Eugen Beauharnais | `vizekönig pz eugen beauharnais` | 2 | 7 | none |
| Prinz Karl von Lothringen | `fm prinz karl v lothringen` | 4 | 5 | `BL194-032` |
| Karl XII. von Schweden | `könig karl xii` | 2 | 5 | none |
| Hz. Karl Wilhelm von Braunschweig | `hz v braunschweig` | 5 | 5 | none |
| Prinz Eugen von Savoyen | `pz eugen v savoyen` | 2 | 4 | `BL122-017` |
| Fürst Kutusow | `fürst kutusow` | 3 | 4 | none |
| Colli | `colli` | 2 | 4 | none |
| FM. Gf. Radetzky | `gf radetzky` | 2 | 4 | `BL506-002` |
| Prinz Friedrich Karl von Preußen | `pz friedrich karl von preussen` | 3 | 3 | none |

## Top provisional orders in Component 1 (`≥ 3` appearances)

Marginal 95% Laplace intervals are conditional on the model and data; most intervals overlap widely. All 73 provisional orders across components are in [`artifacts/bodart-ratings-v3.csv`](../artifacts/bodart-ratings-v3.csv).

| Rank | Unit | W–L | Checked | Theta | 95% interval | SD 0.5 / SD 2 / Checked-only rank |
| ---: | --- | :---: | :---: | ---: | :---: | :---: |
| 1 | `napoleon i` | 36–2 | 38/38 | +2.276 | [+1.315, +3.236] | 1 / 1 / 1 |
| 2 | `lord wellington` | 10–0 | 10/10 | +1.561 | [+0.224, +2.897] | 2 / 2 / 2 |
| 3 | `gouvion st cyr` | 9–1 | 10/10 | +1.231 | [-0.045, +2.507] | 3 / 6 / 3 |
| 4 | `gf suworow` | 5–0 | 4/5 | +1.213 | [-0.249, +2.674] | 4 / 3 / 6 |
| 5 | `gf wittgenstein` | 5–2 | 7/7 | +1.134 | [-0.182, +2.450] | 7 / 4 / 4 |
| 6 | `davoust` | 6–1 | 7/7 | +1.109 | [-0.227, +2.444] | 6 / 5 / 5 |
| 7 | `baron melas` | 7–1 | 8/8 | +0.976 | [-0.407, +2.358] | 8 / 8 / 7 |
| 8 | `moreau` | 12–4 | 16/16 | +0.881 | [-0.172, +1.934] | 5 / 10 / 9 |
| 9 | `sir abercrombie` | 4–0 | 4/4 | +0.866 | [-0.706, +2.438] | 10 / 7 / 8 |
| 10 | `hz v braunschweig` | 4–1 | 3/5 | +0.815 | [-0.596, +2.226] | 9 / 11 / 15 |
| 11 | `lannes` | 3–0 | 3/3 | +0.794 | [-0.812, +2.400] | 11 / 9 / 10 |
| 12 | `richepanse` | 4–0 | 4/4 | +0.723 | [-0.871, +2.316] | 12 / 12 / 11 |
| 13 | `erzhz karl v österreich` | 11–11 | 22/22 | +0.630 | [-0.305, +1.564] | 14 / 13 / 12 |
| 14 | `gf wurmser` | 4–3 | 7/7 | +0.585 | [-0.824, +1.994] | 17 / 14 / 13 |
| 15 | `baron beaulieu` | 2–2 | 4/4 | +0.506 | [-1.097, +2.109] | 20 / 15 / 14 |
| 16 | `victor` | 4–2 | 6/6 | +0.491 | [-0.879, +1.861] | 19 / 16 / 16 |
| 17 | `soult` | 7–6 | 13/13 | +0.443 | [-0.651, +1.538] | 16 / 17 / 17 |
| 18 | `ney` | 6–2 | 8/8 | +0.437 | [-0.856, +1.730] | 13 / 27 / 18 |
| 19 | `fürst schwarzenberg` | 3–1 | 4/4 | +0.411 | [-1.152, +1.973] | 22 / 19 / 20 |
| 20 | `pz v koburg` | 6–3 | 9/9 | +0.386 | [-0.843, +1.615] | 15 / 23 / 19 |
| 21 | `fh v elsnitz` | 2–1 | 3/3 | +0.323 | [-1.225, +1.871] | 23 / 25 / 21 |
| 22 | `lecourbe` | 5–3 | 8/8 | +0.288 | [-0.955, +1.530] | 21 / 28 / 22 |
| 23 | `macdonald` | 3–2 | 5/5 | +0.285 | [-1.144, +1.715] | 25 / 22 / 24 |
| 24 | `lefebvre` | 3–2 | 5/5 | +0.263 | [-1.181, +1.707] | 24 / 26 / 23 |
| 25 | `hz v york` | 3–2 | 5/5 | +0.235 | [-1.200, +1.670] | 27 / 20 / 25 |

## Provenance

- Design & admission: [`docs/bodart-ratings-v3.md`](../docs/bodart-ratings-v3.md)
- Anomalous-force checks: [`data/bodart/ratings-v3/force-checks.json`](../data/bodart/ratings-v3/force-checks.json)
- v3 alias manifest: [`data/bodart/ratings-v3/aliases.json`](../data/bodart/ratings-v3/aliases.json)
- Prepared v3 cohort: [`data/bodart/ratings-v3/cohort.json`](../data/bodart/ratings-v3/cohort.json)
- Full estimates CSV: [`artifacts/bodart-ratings-v3.csv`](../artifacts/bodart-ratings-v3.csv)
- Saved run JSON: [`artifacts/bodart-ratings-v3.json`](../artifacts/bodart-ratings-v3.json)
- Base Git commit before fit: `ced860d93fc5a6e21b11ea5fdf9bd4c67470c517`

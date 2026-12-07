# Graded-outcome exploratory pilot (Seven Years' War, 31 image-checked battles)

Primary-verified pilot addressing the open owner decision on moving beyond binary `1/0` win/loss (distinguishing pyrrhic victories from decisive routs). Uses the 32 primary image-checked Seven Years' War engagements from `bodart-syw-v1` (31 with paired printed loss totals; Hilbersdorf `BL246-013` excluded for missing winner loss). This is an exploratory diagnostic on one compiler, not causal WAR.

## Coverage and pyrrhic-win highlights

- **Admitted paired-loss engagements:** **31/32** (18 with full `Gesamt-Verlust` on both sides, 13 with `tot u. verw.`-only or unqualified `Verl.` on at least one side; 1 excluded for missing winner loss).
- **Pyrrhic wins (`winner loss % > loser loss %`):** **3** battles — Lobositz (`11.3%` vs `9.1%`, `-2.2 pp`), Prag (`22.5%` vs `22.3%`, `-0.2 pp`), and Torgau 1760 (`31.8%` vs `24.2%`, `-7.6 pp`), all three won by Friedrich II.
- **Largest decisive routs:** Landeshut (`+77.4 pp`, Laudon over Fouqué), Breslau (`+42.8 pp`, Karl von Lothringen over Bevern), Langensalza (`+44.1 pp`), Kolin (`+27.6 pp`, Daun over Friedrich II), and Leuthen (`+23.8 pp`, Friedrich II over Karl).
- **Fitted force slope (`beta`):** `+0.3134` (`m_loss`), `+0.8735` (`g_comp`), vs `+2.2693` (binary `1/0`).

## Leave-one-year-out held-out evaluation (7 folds, 1756–1762, 31 rows)

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.1918 | 0.1512 | 0.1796 | 0.1454 |
| Net loss-share margin (`m_loss`) | Force only | 0.1850 | 0.1433 | 0.1612 | 0.1293 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.2510 | 0.1792 | 0.2220 | 0.1772 |
| Composite grade (`g_comp`) | Force + command | 0.5726 | 0.4583 | 0.4878 | 0.4140 |
| Composite grade (`g_comp`) | Force only | 0.6277 | 0.5234 | 0.5966 | 0.5249 |
| Composite grade (`g_comp`) | Zero baseline | 0.7863 | 0.7584 | 0.7528 | 0.7350 |

## Binary `1/0` vs Graded within-component orders (`≥ 2` appearances on same 31 rows)

Marginal 95% intervals for `m_loss` are conditional ridge intervals and overlap widely. Components have no common scale.

| Comp | Label | W–L | Binary `1/0` rank | `m_loss` rank (`theta`, 95% CI) | `g_comp` rank | `Gesamt-Verlust`-only rank |
| ---: | --- | :---: | :---: | --- | :---: | :---: |
| 1 | FZM. Fh. v. Laudon | 1–1 | #5 | **#1** (`+0.106`, [-0.014, +0.226]) | #4 | 2 |
| 1 | Friedrich II. | 6–2 | #1 | **#2** (`+0.102`, [+0.015, +0.190]) | #1 | 3 |
| 1 | FM. Gf. Daun | 2–1 | #2 | **#3** (`+0.092`, [-0.023, +0.206]) | #2 | 1 |
| 1 | FM. Prinz Karl v. Lothringen | 1–2 | #6 | **#4** (`-0.039`, [-0.149, +0.071]) | #6 | 4 |
| 1 | Gen. d. Inft. Hz. v. Braunschweig-Bevern | 1–1 | #3 | **#5** (`-0.064`, [-0.188, +0.060]) | #5 | — |
| 1 | Gen.-Lt. v. Fouqué | 1–1 | #4 | **#6** (`-0.079`, [-0.205, +0.046]) | #3 | — |
| 2 | FM. Hz. Ferdinand v. Braunschweig | 3–1 | #1 | **#1** (`+0.048`, [-0.056, +0.153]) | #1 | 1 |
| 3 | Gen. d. Inft. Pz. Heinrich v. Preußen | 1–1 | #1 | **#1** (`+0.089`, [-0.039, +0.218]) | #1 | — |

## Provenance

- Design & admission: [`docs/bodart-graded-v1.md`](../docs/bodart-graded-v1.md)
- Primary loss readings (32 entries): [`data/bodart/graded-v1/losses.json`](../data/bodart/graded-v1/losses.json)
- Prepared cohort & exclusion ledger: [`data/bodart/graded-v1/cohort.json`](../data/bodart/graded-v1/cohort.json)
- Machine-readable comparison CSV: [`artifacts/bodart-graded-v1.csv`](../artifacts/bodart-graded-v1.csv)
- Base Git commit before fit: `59821d7fdb5e874ebd4c43879ff83960447369b8`

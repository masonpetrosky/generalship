# Graded-outcome replication (1701–1714, 38 image-checked battles)

Primary-verified cross-era replication of `bodart-graded-v1` on all **38/38** primary image-checked engagements from `bodart-1701-1714-v1` (Spanish Succession & Great Northern War), using the exact same fixed `m_loss`, `g_comp`, and ridge paired-comparison solver. Exploratory single-compiler diagnostic, not causal WAR.

## Coverage and pyrrhic-win highlights

- **Admitted paired-loss engagements:** **38/38** (10 full `Gesamt-Verlust` pairs, 28 mixed `tot u. verw.` / unqualified `Verl.`).
- **Pyrrhic wins (`winner loss % > loser loss %`):** **3** battles — Golowtschin (Karl XII `-18.3 pp`), Riga (Karl XII `-1.0 pp`), and Kasaritsch (`-0.8 pp`).
- **Largest decisive routs:** Sendling (`+85.0 pp`), Almansa (`+65.5 pp`, Berwick over Galway), Fraustadt (`+55.6 pp`, Rhenskjöld over Schulenburg), and Saragossa (`+42.7 pp`, Starhemberg).
- **Fitted force slope (`beta`):** `+0.0955` (`m_loss`), `+0.2393` (`g_comp`), vs `+0.1778` (binary `1/0`).

## Leave-one-year-out held-out evaluation (12 folds, 1701–1712, 38 rows)

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.3006 | 0.2099 | 0.2657 | 0.2256 |
| Net loss-share margin (`m_loss`) | Force only | 0.3081 | 0.2286 | 0.2877 | 0.2525 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.3029 | 0.2232 | 0.2838 | 0.2473 |
| Composite grade (`g_comp`) | Force + command | 0.8120 | 0.7220 | 0.8022 | 0.7451 |
| Composite grade (`g_comp`) | Force only | 0.8256 | 0.7981 | 0.8180 | 0.8047 |
| Composite grade (`g_comp`) | Zero baseline | 0.8111 | 0.7810 | 0.8200 | 0.8045 |

## Binary `1/0` vs Graded within-component orders (`≥ 2` appearances on same 38 rows)

Marginal 95% intervals for `m_loss` are conditional ridge intervals and overlap widely. Components have no common scale.

| Comp | Label | W–L | Binary `1/0` rank | `m_loss` rank (`theta`, 95% CI) | `g_comp` rank | `Gesamt-Verlust`-only rank |
| ---: | --- | :---: | :---: | --- | :---: | :---: |
| 1 | A.-K. Hz. v. Vendôme | 3–0 | #1 | **#1** (`+0.131`, [-0.004, +0.265]) | #1 | — |
| 1 | FM. Gf. Starhemberg | 2–1 | #4 | **#2** (`+0.078`, [-0.061, +0.217]) | #3 | — |
| 1 | FM. Pz. Eugen v. Savoyen | 3–1 | #3 | **#3** (`+0.049`, [-0.075, +0.173]) | #2 | — |
| 1 | Gen.-Cpt. Hz. v. Marlborough | 2–0 | #2 | **#4** (`+0.011`, [-0.147, +0.169]) | #4 | 1 |
| 1 | A.-K. Hz. v. Burgund | 1–1 | #5 | **#5** (`+0.000`, [-0.153, +0.153]) | #5 | — |
| 1 | M. Hz. v. Villeroi | 0–2 | #6 | **#6** (`-0.044`, [-0.195, +0.107]) | #6 | — |
| 2 | Peter I. | 1–1 | #2 | **#1** (`+0.131`, [-0.022, +0.284]) | #1 | 1 |
| 2 | König Karl XII. | 4–2 | #1 | **#2** (`-0.037`, [-0.157, +0.083]) | #3 | — |
| 2 | sächs. Gen.-Lt. Gf. von der Schulenburg | 1–1 | #3 | **#3** (`-0.094`, [-0.246, +0.059]) | #2 | — |
| 2 | FM. Gf. Steinau | 0–2 | #4 | **#4** (`-0.098`, [-0.252, +0.056]) | #4 | — |
| 3 | FM. Fürst Menczikoff | 2–0 | #1 | **#1** (`+0.133`, [-0.025, +0.291]) | #1 | — |
| 3 | GM. Gf. Lewenhaupt | 1–1 | #2 | **#2** (`+0.031`, [-0.122, +0.185]) | #2 | — |
| 3 | FM. Gf. Scheremetjew | 1–2 | #4 | **#3** (`-0.046`, [-0.203, +0.111]) | #4 | — |
| 3 | GM. Gf. Schlippenbach | 1–1 | #3 | **#4** (`-0.084`, [-0.251, +0.082]) | #3 | — |
| 4 | FM. Gf. Heister | 3–0 | #1 | **#1** (`+0.148`, [-0.004, +0.299]) | #1 | — |
| 4 | Fst. Rákóczi | 0–3 | #2 | **#2** (`-0.105`, [-0.255, +0.046]) | #2 | — |
| 5 | FM. Gf. Steenbock | 2–0 | #1 | **#1** (`+0.168`, [+0.007, +0.329]) | #1 | — |

## Provenance

- Design & admission: [`docs/bodart-graded-1701-v1.md`](../docs/bodart-graded-1701-v1.md)
- Primary loss readings (38 entries): [`data/bodart/graded-1701-v1/losses.json`](../data/bodart/graded-1701-v1/losses.json)
- Prepared cohort: [`data/bodart/graded-1701-v1/cohort.json`](../data/bodart/graded-1701-v1/cohort.json)
- Machine-readable comparison CSV: [`artifacts/bodart-graded-1701-v1.csv`](../artifacts/bodart-graded-1701-v1.csv)
- Base Git commit before fit: `ade1257363bab46fe474d5c8d4c895292909c5a0`

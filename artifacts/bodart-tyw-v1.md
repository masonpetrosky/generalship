# Thirty Years' War compact comparison (Bodart pp. 49–77, 1619–1648)

Primary-verified compact comparison on Bodart's contiguous *Periode des dreißigjährigen Krieges* section (pp. 49–77, **92** entries / **70** land field candidates). Selective primary image checks across all 22 `SCHLACHT` pages (**53** field entries checked) and **10** Bodart alphabetic-index alias groups expand admitted rows to **54** (49 primary image-checked, 5 OCR candidates), while keeping genuine joint commands (Marston-Moor, Naseby, Zusmarshausen) and Wolfenbüttel's missing forces excluded. Exploratory single-compiler diagnostic, not causal WAR.

## Coverage and OCR fixes

- **Admitted engagements:** **54** (49 checked, 5 OCR candidates; 16 field candidates excluded).
- **Labels & components:** **64** canonical labels across **16** components (**21** ordered with `≥ 2` appearances, **12** with `≥ 3`).
- **Major OCR fixes:** Breitenfeld 1631 (Tilly `84k → 34k`, Gustavus `missing → 36k`), Tuttlingen 1643 (Mercy `82k → 22k`), Nördlingen 1634 (`36k → 35k`), Allersheim 1645 (year `1646 → 1645`, loser `18k → 16k`, Condé restored), Rocroi 1643 (Condé restored), Lützen (`1633 → 1632`), Lens (`1048 → 1648`).
- **Fitted force slope (`beta`):** `+0.2547` (all 54 rows), `+0.2679` (checked-only 49 rows).

## Binary `1/0` leave-one-year-out evaluation (23 folds, 54 rows)

| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |
| --- | ---: | ---: | ---: | ---: |
| Force + command | 0.668575 | 0.237023 | 0.691812 | 0.246508 |
| Force only | 0.710064 | 0.258344 | 0.712960 | 0.259772 |
| Equal odds | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

## Graded-outcome diagnostic (45 checked paired-loss rows, 16 full `Gesamt-Verlust`, 4 pyrrhic wins)

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.3342 | 0.2503 | 0.2950 | 0.2792 |
| Net loss-share margin (`m_loss`) | Force only | 0.3206 | 0.2619 | 0.2911 | 0.2779 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.3234 | 0.2595 | 0.2954 | 0.2794 |
| Composite grade (`g_comp`) | Force + command | 0.8221 | 0.7223 | 0.8032 | 0.7787 |
| Composite grade (`g_comp`) | Force only | 0.8681 | 0.8411 | 0.8638 | 0.8525 |
| Composite grade (`g_comp`) | Zero baseline | 0.8626 | 0.8332 | 0.8625 | 0.8491 |

## Within-component provisional orders (`≥ 2` appearances)

Conditional 95% intervals overlap widely; disconnected components have no common scale.

| Comp | Label | W–L | Binary rank (`theta`, 95% CI) | SD 0.5 | SD 2.0 | Checked | `g_comp` rank |
| ---: | --- | :---: | --- | :---: | :---: | :---: | :---: |
| 1 | A.-K. Prinz Condé | 4–0 | **#1** (`+1.046`, [-0.49, +2.58]) | 1 | 1 | 1 | 1 |
| 1 | FM. Gf. Torstenson | 4–0 | **#2** (`+0.893`, [-0.66, +2.45]) | 2 | 2 | 2 | 2 |
| 1 | FM. Banér | 3–0 | **#3** (`+0.782`, [-0.83, +2.39]) | 3 | 3 | 3 | 3 |
| 1 | FM. Gf. Mercy | 2–2 | **#4** (`+0.165`, [-1.34, +1.67]) | 4 | 4 | 4 | 4 |
| 1 | Gen.-Lt. Don Francesco de Mello | 1–1 | **#5** (`+0.078`, [-1.61, +1.76]) | 5 | 5 | 5 | 5 |
| 1 | Erzhz. Leopold v. Österreich | 0–2 | **#6** (`-0.418`, [-2.14, +1.31]) | 6 | 6 | 6 | 6 |
| 1 | FM. Gf. Hatzfeld | 0–2 | **#7** (`-0.448`, [-2.16, +1.27]) | 7 | 7 | 7 | 7 |
| 2 | Gustav II. Adolf | 4–1 | **#1** (`+0.817`, [-0.62, +2.25]) | 1 | 1 | 1 | 1 |
| 2 | Gen.-Lt. Gf. Waldstein (Wallenstein) | 2–1 | **#2** (`+0.465`, [-1.12, +2.05]) | 2 | 2 | 2 | 2 |
| 2 | Gen.-Lt. Gf. Buquoy | 2–1 | **#3** (`+0.257`, [-1.31, +1.82]) | 3 | 3 | 3 | 4 |
| 2 | Gen.-Lt. Gf. Tilly | 4–3 | **#4** (`+0.208`, [-1.10, +1.51]) | 4 | 4 | 4 | 3 |
| 2 | Gf. Mannsfeld | 1–2 | **#5** (`-0.124`, [-1.68, +1.43]) | 5 | 5 | 5 | 6 |
| 2 | Hz. Christian v. Braunschweig | 1–2 | **#6** (`-0.270`, [-1.84, +1.30]) | 6 | 6 | 6 | 5 |
| 3 | M. Gf. v. Harcourt | 3–1 | **#1** (`+0.384`, [-1.13, +1.90]) | 1 | 1 | 1 | 1 |
| 3 | Gen.-Lt. Marquis de Lleganez | 1–3 | **#2** (`-0.386`, [-1.90, +1.13]) | 2 | 2 | 2 | 2 |
| 4 | FM. Gf. Lamboy | 1–1 | **#1** (`+0.051`, [-1.60, +1.71]) | 1 | 1 | 1 | 1 |
| 4 | M. Hz. v. Châtillon | 1–1 | **#2** (`-0.090`, [-1.76, +1.58]) | 2 | 2 | 2 | 2 |
| 5 | M. Fürst Rohan | 2–0 | **#1** (`+0.572`, [-1.12, +2.27]) | 1 | 1 | 1 | 1 |
| 5 | Gen.-Lt. Gf. Serbelloni | 0–2 | **#2** (`-0.570`, [-2.27, +1.13]) | 2 | 2 | 2 | 2 |
| 6 | FM. Fürst Piccolomini | 2–0 | **#1** (`+0.540`, [-1.18, +2.26]) | 1 | 1 | 1 | — |
| 7 | Hz. Bernhard v. Sachsen- Weimar | 2–0 | **#1** (`+0.568`, [-1.13, +2.27]) | 1 | 1 | — | — |

## Provenance

- Design & admission: [`docs/bodart-tyw-v1.md`](../docs/bodart-tyw-v1.md)
- Companion source registry (26 new scans): [`data/bodart/tyw-v1/sources.json`](../data/bodart/tyw-v1/sources.json)
- Primary image checks (53 entries): [`data/bodart/tyw-v1/image-checks.json`](../data/bodart/tyw-v1/image-checks.json)
- Index-backed aliases (10 groups): [`data/bodart/tyw-v1/aliases.json`](../data/bodart/tyw-v1/aliases.json)
- Prepared cohort: [`data/bodart/tyw-v1/cohort.json`](../data/bodart/tyw-v1/cohort.json)
- Machine-readable CSV: [`artifacts/bodart-tyw-v1.csv`](../artifacts/bodart-tyw-v1.csv)
- Base Git commit before fit: `f6a1a4237989a90e6af78adb55ceee65ec56f80c`

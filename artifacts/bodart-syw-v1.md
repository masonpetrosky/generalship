# Seven Years' War compact comparison (Bodart pp. 214–249, v1)

Primary-verified exploratory comparison on Gaston Bodart's *Siebenjähriger Krieg* section (printed pp. 214–249). It reuses our `bodart-bulk-v1` table, adds selective primary image checks across all 21 `SCHLACHT` pages plus p. 238 (Landeshut), consolidates five Bodart index alias groups, and fits the frozen symmetric force-adjusted paired-comparison solver. This is a descriptive single-compiler diagnostic, not causal generalship or WAR.

## Coverage and comparison with unverified v2 rows

- **Section denominator:** 112 candidate entries on Bodart pp. 214–249 (59 single-field engagements: `SCHLACHT`, `TREFFEN`, `GEFECHT`).
- **Admitted engagements:** **40** (32 primary image-checked, 8 unchanged OCR candidates), up from **19** unverified rows in `bodart-ratings-v2`.
- **Command labels:** **57** canonical labels across **20** connected opponent components (largest component: **11** labels), vs 31 labels in 13 components in the unverified v2 subset.
- **Ordered labels (`≥ 2` appearances):** 11 (6 also meet `≥ 3`).
- **Fitted force slope (`beta`):** `2.182361` (image-checked-only: `2.338597`; unverified 19-row v2 baseline: `1.104845`).

## Major OCR corrections and genuine exclusions

Inspecting the 21 page images caught large digit substitutions on previously admitted rows and separated genuine source exclusions from OCR misses:

- **Force-size OCR reversals fixed:** Breslau (`BL221-010`, Bevern `90,000 → 30,000`), Krefeld (`BL224-023`, Ferdinand `81,000 → 31,000`), Landeshut (`BL238-019`, Laudon `88,700 → 38,700`), Zorndorf (`BL227-003`, Friedrich II `88,000 → 33,000`), and Torgau (`BL243-002`, Daun `68,000 → 66,000`).
- **Genuine joint commands kept excluded (3 `SCHLACHT`):** Rossbach (`BL220-016`, Soubise und Sachsen-Hildburghausen), Kunersdorf (`BL232-001`, Soltykow, Laudon), and Vellinghausen (`BL244-014`, Broglie und Soubise).
- **Genuine missing commander kept excluded (1 `TREFFEN`):** Warburg (`BL240-002`, no winner commander printed in Bodart).
- **Unchecked OCR exclusions retained:** 16 single-field engagements on the remaining 13 unchecked pages stay excluded in the ledger with their exact missing force/name/year flags.

## Leave-one-year-out held-out evaluation (1756–1762)

Small-sample development diagnostic across 7 calendar-year folds (40 rows). Cold-label coverage in held-out rows: **4** with both labels seen in training, **17** with one label seen, **19** with neither seen.

| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |
| --- | ---: | ---: | ---: | ---: |
| Force + command labels | 0.513290 | 0.171677 | 0.496896 | 0.163413 |
| Force only | 0.567333 | 0.194768 | 0.591144 | 0.206237 |
| Equal odds (0.5) | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

## Provisional within-component orders (`≥ 2` appearances)

Intervals are marginal 95% Laplace intervals conditional on the model and data; they omit OCR, identity, campaign-dependence, and selection uncertainty. Components have no common scale.

| Comp | Rank | Label | W–L | Checked | Theta | 95% interval | ≥3? | SD 0.5 / SD 2 / Chk-only rank |
| ---: | ---: | --- | :---: | :---: | ---: | :---: | :---: | :---: |
| 1 | 1 | Friedrich II. | 6–2 | 8/8 | +1.112 | [-0.229, +2.452] | yes | 1 / 1 / 1 |
| 1 | 2 | FM. Gf. Daun | 2–1 | 3/3 | +0.346 | [-1.252, +1.945] | yes | 3 / 2 / 2 |
| 1 | 3 | Gen. d. Inft. Hz. v. Braunschweig-Bevern | 1–1 | 2/2 | +0.165 | [-1.549, +1.879] | no | 2 / 4 / 3 |
| 1 | 4 | Gen.-Lt. v. Fouqué | 1–1 | 2/2 | +0.119 | [-1.670, +1.908] | no | 4 / 3 / 4 |
| 1 | 5 | FZM. Fh. v. Laudon | 1–1 | 2/2 | -0.147 | [-1.920, +1.626] | no | 5 / 5 / 5 |
| 1 | 6 | FM. Gf. Fermor | 1–1 | 1/2 | -0.356 | [-2.124, +1.411] | no | 6 / 7 / — |
| 1 | 7 | FM. Prinz Karl v. Lothringen | 1–2 | 3/3 | -0.435 | [-2.078, +1.207] | yes | 7 / 6 / 6 |
| 2 | 1 | FM. Hz. Ferdinand v. Braunschweig | 3–1 | 4/4 | +0.576 | [-0.952, +2.105] | yes | 1 / 1 / 1 |
| 3 | 1 | Gen. d. Inft. Pz. Heinrich v. Preußen | 2–1 | 2/3 | +0.366 | [-1.230, +1.962] | yes | 1 / 1 / 1 |
| 3 | 2 | FZM. Pz. zu Stolberg | 1–1 | 2/2 | -0.321 | [-2.061, +1.420] | no | 2 / 2 / 2 |
| 4 | 1 | Gen.-Lt. Erbpz. v. Braunschweig | 2–1 | 1/3 | +0.421 | [-1.204, +2.045] | yes | 1 / 1 / — |

## Scoped Bodart index alias groups (5)

| Group | Canonical unit | Consolidated normalized variants | Admitted appearances |
| --- | --- | --- | ---: |
| Friedrich II. (King of Prussia) | `friedrich ii` | `friedrich ii`, `könig friedrich ii` | 8 |
| Prinz Karl von Lothringen | `prinz karl v lothringen` | `prinz karl v lothringen`, `pz karl v lothringen` | 3 |
| Hz. Ferdinand von Braunschweig | `hz ferdinand v braunschweig` | `hz ferdinand v braunschweig`, `hz ferd v braunschweig` | 4 |
| Erbprinz Karl Wilhelm von Braunschweig | `erbprinz v braunschweig` | `erbprinz v braunschweig`, `erbpz v braunschweig` | 3 |
| Prinz zu Stolberg | `prinz zu stolberg` | `prinz zu stolberg`, `pz zu stolberg` | 2 |

## Provenance

- Design & admission: [`docs/bodart-syw-v1.md`](../docs/bodart-syw-v1.md)
- Image checks (36 entries on 21 pages): [`data/bodart/syw-v1/image-checks.json`](../data/bodart/syw-v1/image-checks.json)
- Alias manifest (5 groups): [`data/bodart/syw-v1/aliases.json`](../data/bodart/syw-v1/aliases.json)
- Prepared cohort & 112-entry ledger: [`data/bodart/syw-v1/cohort.json`](../data/bodart/syw-v1/cohort.json)
- Machine-readable estimates: [`artifacts/bodart-syw-v1.csv`](../artifacts/bodart-syw-v1.csv)
- Base Git commit before fit: `6e64b21697ca759afb6fa755a7f4128ed7c4c669`

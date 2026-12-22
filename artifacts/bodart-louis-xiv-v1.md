# Wars of Louis XIV compact comparison (Bodart pp. 77–122, 1649–1697)

**63** engagements, every one read from its page scan. Leaving out one year at a time, force + command beats force only on **4 of 4 scores** and equal odds on **4 of 4 scores**.

This is primary-verified, exploratory work on a single compiler. It is not causal WAR.

## Held-out results (36 year folds, 63 rows)

| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |
| --- | ---: | ---: | ---: | ---: |
| Force + command | 0.586583 | 0.198591 | 0.584952 | 0.198603 |
| Force only | 0.701953 | 0.253200 | 0.708399 | 0.255891 |
| Equal odds | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

Force + command minus force only, resampling whole years (negative favours force + command):

- Battle log loss: `-0.1156`, 95% interval `[-0.1831, -0.0466]`, which excludes zero.
- Year-weighted log loss: `-0.1228`, 95% interval `[-0.1927, -0.0483]`, which excludes zero.

The resampling keeps the saved predictions fixed, and the folds share most of their training rows. The real uncertainty is therefore wider than these intervals.

Added over all 63 rows, the log-loss gain is `+7.268`. The largest sums are in the rows of M. Hz. v. Luxemburg (`+2.707`, 6 rows) and Generalissimus Hz. Karl v. Lothringen (`+2.364`, 9 rows).

Only **49** of the 63 rows have a commander who also appears in another year, so only those rows can test commander skill:

| Model | Battle log loss | Battle Brier | Year-weighted log loss | Year-weighted Brier |
| --- | ---: | ---: | ---: | ---: |
| Force + command | 0.557266 | 0.184720 | 0.542645 | 0.178972 |
| Force only | 0.709638 | 0.257073 | 0.722128 | 0.262556 |
| Equal odds | 0.693147 | 0.250000 | 0.693147 | 0.250000 |

The full-sample force slope, fitted with the commander effects, is `-0.3344`. It is negative: with commanders accounted for, the larger force did not win more often in these rows.

## Graded outcomes (46 rows with losses printed for both sides)

Rows with a full `Gesamt-Verlust` on both sides: 16. Rows where the winner lost the larger share: 1.

| Target | Model | Battle RMSE | Battle MAE | Year-weighted RMSE | Year-weighted MAE |
| --- | --- | ---: | ---: | ---: | ---: |
| Net loss-share margin (`m_loss`) | Force + command | 0.2514 | 0.1940 | 0.2109 | 0.2023 |
| Net loss-share margin (`m_loss`) | Force only | 0.2656 | 0.1940 | 0.2159 | 0.2082 |
| Net loss-share margin (`m_loss`) | Zero baseline | 0.2627 | 0.1943 | 0.2162 | 0.2097 |
| Composite grade (`g_comp`) | Force + command | 0.6973 | 0.6039 | 0.6163 | 0.5994 |
| Composite grade (`g_comp`) | Force only | 0.7885 | 0.7385 | 0.7574 | 0.7486 |
| Composite grade (`g_comp`) | Zero baseline | 0.8084 | 0.7867 | 0.7988 | 0.7960 |

## Provisional orders (two or more appearances)

Ranks hold only within a connected component, and the intervals overlap widely. "Held-out gain" is the summed log-loss improvement of force + command over force only in that commander's rows; each row counts for both of its commanders. The SD columns give the rank under the two other commander priors.

| Comp | Commander | W–L | Years | Rank (`theta`, 95% interval) | SD 0.5 | SD 2.0 | `g_comp` rank | Held-out gain |
| ---: | --- | :---: | :---: | --- | :---: | :---: | :---: | ---: |
| 1 | Generalissimus Hz. Karl v. Lothringen | 8–1 | 1674–1687 | **#1** (`+1.150`, [-0.14, +2.44]) | 1 | 2 | 3 | `+2.364` |
| 1 | M. Hz. v. Luxemburg | 6–0 | 1677–1693 | **#2** (`+1.074`, [-0.46, +2.61]) | 2 | 1 | 1 | `+2.707` |
| 1 | M. Vicomte de Turenne | 6–2 | 1650–1675 | **#3** (`+0.903`, [-0.37, +2.18]) | 3 | 3 | 2 | `-1.388` |
| 1 | Prinz Condé | 3–2 | 1649–1674 | **#4** (`+0.400`, [-1.04, +1.84]) | 5 | 4 | 4 | `-0.244` |
| 1 | König Johann III. Sobieski | 3–1 | 1673–1683 | **#5** (`+0.321`, [-1.20, +1.85]) | 4 | 6 | 1 | `-0.071` |
| 1 | Kara Mohammed Pascha | 1–1 | 1683–1683 | **#6** (`+0.241`, [-1.41, +1.89]) | 6 | 5 | — | `+0.171` |
| 1 | Gen.-Lt. Marquis de Créqui | 1–1 | 1667–1675 | **#7** (`+0.136`, [-1.53, +1.81]) | 7 | 7 | — | `+0.207` |
| 1 | Kurfürst Friedrich Wilhelm v. Brandenburg | 1–1 | 1675–1675 | **#8** (`+0.050`, [-1.62, +1.72]) | 8 | 8 | 5 | `+0.280` |
| 1 | Großvezier Suleiman Pascha | 0–2 | 1686–1687 | **#9** (`-0.337`, [-2.09, +1.42]) | 9 | 11 | 8 | `+0.805` |
| 1 | FM. Fst. v. Waldeck | 0–2 | 1690–1691 | **#10** (`-0.351`, [-2.11, +1.41]) | 10 | 10 | 7 | `+0.754` |
| 1 | Seraskier Mustafa Pascha | 0–2 | 1684–1684 | **#11** (`-0.389`, [-2.13, +1.35]) | 11 | 12 | — | `+0.862` |
| 1 | Gen.-Kpt. Pz. Wilhelm v. Oranien | 1–5 | 1674–1693 | **#12** (`-0.472`, [-1.94, +1.00]) | 12 | 9 | 6 | `+1.535` |
| 2 | M. Gf. Schomberg | 2–1 | 1663–1674 | **#1** (`+0.222`, [-1.35, +1.79]) | 1 | 1 | 1 | `-0.380` |
| 3 | FM. Markgf. Ludwig v. Baden | 4–0 | 1688–1691 | **#1** (`+0.793`, [-0.83, +2.42]) | 1 | 1 | 1 | `+0.705` |
| 3 | Seraskier Arab Redschid Pascha | 0–2 | 1689–1689 | **#2** (`-0.389`, [-2.14, +1.37]) | 2 | 2 | 2 | `+0.338` |
| 4 | FZM. Gf. de Souches | 2–0 | 1664–1664 | **#1** (`+0.549`, [-1.15, +2.25]) | 1 | 1 | — | `-0.059` |
| 5 | Oliver Cromwell | 2–0 | 1650–1651 | **#1** (`+0.581`, [-1.11, +2.27]) | 1 | 1 | 1 | `+0.298` |
| 6 | Sultan Mustapha II. | 2–0 | 1695–1696 | **#1** (`+0.677`, [-1.03, +2.38]) | 1 | 1 | — | `+0.698` |
| 7 | Generalissimus Gf. Montecuccoli | 2–0 | 1664–1675 | **#1** (`+0.578`, [-1.12, +2.27]) | 1 | 1 | 1 | `+0.290` |
| 12 | Sidi-Achmed, Pascha von Ofen | 2–0 | 1659–1660 | **#1** (`+0.563`, [-1.17, +2.30]) | 1 | 1 | — | `+0.794` |
| 12 | Fürst Georg II. Rákóczi | 0–2 | 1659–1660 | **#2** (`-0.563`, [-2.30, +1.17]) | 2 | 2 | — | `+0.794` |
| 20 | M. de Catinat | 2–0 | 1690–1693 | **#1** (`+0.511`, [-1.23, +2.25]) | 1 | 1 | 1 | `+0.510` |
| 20 | Hz. Victor Amadeus v. Savoyen | 0–2 | 1690–1693 | **#2** (`-0.511`, [-2.25, +1.23]) | 2 | 2 | 2 | `+0.510` |
| 21 | König Karl XI. | 2–0 | 1676–1677 | **#1** (`+0.537`, [-1.19, +2.27]) | 1 | 1 | 1 | `+0.634` |
| 21 | König Christian V. | 0–2 | 1676–1677 | **#2** (`-0.537`, [-2.27, +1.19]) | 2 | 2 | 2 | `+0.634` |

## Coverage

- **Frame:** 139 entries in the section, 37 of them naval. **72** are land field engagements (46 `SCHLACHT`) on 38 pages. The OCR table has both force totals for 31.
- **Image checks:** 72 of 72 entries.
- **Commanders:** 72 in 21 components; 25 appear at least twice and 8 at least three times.
- **Identity checks:** 29 index-checked groups. 10 join different printed names, and 8 link to v5 rows outside this section. 8 similar v5 names are kept apart.
- **Excluded:** 9 entries: 3 joint commands, 5 with an unnamed commander, 1 with a missing force.

| Excluded entry | Year | Place | Reason |
| --- | ---: | --- | --- |
| `BL083-028` | 1656 | Warschau | joint command |
| `BL084-024` | 1658 | Dunkerque (= Dünen bei Dünkirchen) | joint command |
| `BL085-002` | 1658 | Lippa | missing personnel |
| `BL087-016` | 1663 | Párkány | missing commander |
| `BL103-018` | 1679 | Bothwell | missing commander |
| `BL108-001` | 1686 | Zenta | missing commander |
| `BL110-002` | 1689 | Kastanovic (Kostajnica) | missing commander |
| `BL111-032` | 1690 | Kačanik | missing commander |
| `BL120-001` | 1694 | Camaret | joint command |

## Combined with `bodart-ratings-v5`

13 rows are already in v5 and 50 are new. The scans confirm v5's year and forces in 13 of the 13 shared rows, 9 of which v5 had not checked.

The counts below only show what a later merge could test. No combined model was fitted, and v5 is unchanged.

| | v5 | v5 with these rows |
| --- | ---: | ---: |
| Rows | 624 | 674 |
| Commanders | 721 | 765 |
| Commanders in more than one calendar decade | 63 | 76 |
| Rows with at least one such commander | 301 | 343 |
| Rows in the 1640s | 22 | 22 |
| Rows in the 1650s | 0 | 9 |
| Rows in the 1660s | 3 | 9 |
| Rows in the 1670s | 4 | 16 |
| Rows in the 1680s | 2 | 14 |
| Rows in the 1690s | 3 | 14 |

14 commanders are added. One v5 label is dropped: `hz karl v lothringen` joins two dukes of Lorraine whom Bodart's index separates. Wilhelm v. Oranien, later Wilhelm III. of England, is added because v5 uses two labels for that one person. A span can be short: any two battles either side of a decade boundary count.

| Multi-decade commander in this section | Years | Rows | Decades | Decades with a v5 row |
| --- | :---: | ---: | --- | --- |
| Prinz Condé | 1643–1674 | 9 | 1640s, 1650s, 1670s | 1640s, 1670s |
| Oliver Cromwell (added) | 1648–1651 | 3 | 1640s, 1650s | 1640s |
| Fürst Georg II. Rákóczi (added) | 1659–1660 | 2 | 1650s, 1660s | none |
| Gen.-Lt. Marquis de Caracenne (added) | 1648–1665 | 2 | 1640s, 1660s | 1640s |
| Generalissimus Gf. Montecuccoli (added) | 1664–1675 | 2 | 1660s, 1670s | 1670s |
| holl. Gen.-Lt. Gf. Ginckel (added) | 1691–1702 | 2 | 1690s, 1700s | 1700s |
| Generalissimus Hz. Karl v. Lothringen (added) | 1674–1687 | 9 | 1670s, 1680s | 1680s |
| König Johann III. Sobieski (added) | 1673–1683 | 4 | 1670s, 1680s | 1670s |
| M. Gf. Schomberg (added) | 1663–1674 | 3 | 1660s, 1670s | 1660s |
| M. Hz. v. Luxemburg (added) | 1677–1693 | 6 | 1670s, 1690s | none |
| Gen.-Lt. Marquis de Créqui (added) | 1667–1675 | 2 | 1660s, 1670s | none |
| M. Marquis Du Plessis-Praslin (added) | 1648–1650 | 2 | 1640s, 1650s | 1640s |
| M. Vicomte de Turenne (added) | 1645–1675 | 9 | 1640s, 1650s, 1670s | 1640s |
| FM. Markgf. Ludwig v. Baden | 1688–1702 | 5 | 1680s, 1690s, 1700s | 1680s, 1690s, 1700s |
| FM. Pz. Eugen v. Savoyen | 1697–1717 | 7 | 1690s, 1700s, 1710s | 1690s, 1700s, 1710s |
| Sidi-Achmed, Pascha von Ofen (added) | 1659–1660 | 2 | 1650s, 1660s | none |
| Gen.-Kpt. Pz. Wilhelm v. Oranien (added) | 1674–1693 | 6 | 1670s, 1690s | 1670s, 1690s |

The other 59 come from v5 alone: `barclay de tolly`, `baron melas`, `blake`, `cronje`, `davoust`, `de la cuesta`, `erzhz karl v österreich`, `fh v elsnitz`, `fh v gottesheim`, `fh v kray`, `fm furst piccolomini`, `fm gf hatzfeld`, `fm prinz karl v lothringen`, `friedrich ii`, `fürst bagration`, `fürst kutusow`, `fürst schwarzenberg`, `gen lt gf buquoy`, `gen lt gf tilly`, `gen lt marquis de lleganez`, `generalissimus hz wallenstein`, `gf baraguay d hilliers`, `gf daun`, `gf fermor`, `gf hohenzollern`, `gf mannsfeld`, `gf suworow`, `gf sztarray`, `gouvion st cyr`, `gustav ii adolf`, `hz ferdinand v braunschweig`, `hz v braunschweig`, `hz v vendôme`, `ibrahim pascha`, `könig joseph`, `könig karl xii`, `lecourbe`, `lefebvre`, `loison`, `lord wellington`, `m gf v harcourt`, `m hz v chatillon`, `macdonald`, `masséna`, `moreau`, `napoleon i`, `ney`, `oudinot`, `peter i`, `pz friedrich karl von preussen`, `pz heinrich v preussen`, `r lee`, `sir abercrombie`, `soult`, `suchet`, `v fouqué`, `v steinmetz`, `victor`, `vizekönig pz eugen beauharnais`.

3 v5 rows have a doubtful OCR year (`BL499-015`, `BL532-002`, `BL539-019`; see the design). On this list only because of them: `ibrahim pascha`, `r lee`.

## Provenance

- Design, committed before the fit: [`docs/bodart-louis-xiv-v1.md`](../docs/bodart-louis-xiv-v1.md)
- Page scans added here: [`data/bodart/louis-xiv-v1/sources.json`](../data/bodart/louis-xiv-v1/sources.json)
- Image checks: [`data/bodart/louis-xiv-v1/image-checks.json`](../data/bodart/louis-xiv-v1/image-checks.json)
- Index-backed identities: [`data/bodart/louis-xiv-v1/aliases.json`](../data/bodart/louis-xiv-v1/aliases.json)
- Prepared cohort: [`data/bodart/louis-xiv-v1/cohort.json`](../data/bodart/louis-xiv-v1/cohort.json)
- Commander table: [`artifacts/bodart-louis-xiv-v1.csv`](../artifacts/bodart-louis-xiv-v1.csv)
- Git commit before the fit: `a94cb97aec2757695915bf2da19cb44fc1b9097c`

# Bodart ratings v6

The ranking is supported when predicting other years. It is **not shown to hold across decades**.

v6 rates 121 commanders with at least 3 battles, from 674 battles fought between 1619 and 1904. It replaces [v5](bodart-ratings-v5.md) as the current ratings. The [design](../docs/bodart-ratings-v6.md) and battle list were fixed before the single fit. Primary-verified and exploratory: this is prediction from one compiler, Gaston Bodart (1908), not a causal effect or wins above replacement.

## What is new

- **Nation is in the model.** An estimate says how a commander did beyond what troop numbers and his side's overall record would predict. Napoleon is compared with other French commanders, not credited with every French victory.
- **Commander estimates are pulled harder toward zero** (prior SD 0.5; v5 used 1.0). That is the setting with which commander names passed the [robustness test](bodart-commander-robustness-v1.md).
- **More battles:** 50 new ones from the [wars of Louis XIV](bodart-louis-xiv-v1.md), and 13 v5 rows replaced by its checked readings.
- **Errors in v5 corrected:** 5 wrong years, 50 commanders split over 108 labels, and labels that joined two men. Bodart's own errata remove one battle and add another. The [design](../docs/bodart-ratings-v6.md#3-corrections-to-v5) lists each with its source.

## The ranking

Commanders are ranked only against others linked by a chain of opponents. The largest such network has 191 commanders, 63 of them ranked. The estimate is in log-odds of winning, with its 95% interval; zero is an average commander for his nation. **Intervals overlap widely, so nearby ranks mean little:** of the 121 ranked commanders, only Napoleon has an interval that excludes zero.

| Rank | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nation | v5 rank |
|---:|---|---|:---:|---|---:|---:|
| 1 | Napoleon | France | 36–2 | `+1.14` (+0.46 to +1.81) | 1 | 1 |
| 2 | Wellington | Britain | 10–0 | `+0.58` (-0.27 to +1.43) | 2 | 2 |
| 3 | Wittgenstein | Russia | 5–2 | `+0.51` (-0.35 to +1.36) | 7 | 5 |
| 4 | Suvorov | Russia; Austria / Empire | 5–0 | `+0.39` (-0.50 to +1.27) | 4 | 4 |
| 5 | Melas | Austria / Empire | 7–1 | `+0.38` (-0.46 to +1.23) | 8 | 7 |
| 6 | Davout | France | 6–1 | `+0.36` (-0.50 to +1.22) | 6 | 6 |
| 7 | Gouvion Saint-Cyr | France | 9–1 | `+0.35` (-0.48 to +1.19) | 3 | 3 |
| 8 | Lannes | France | 3–0 | `+0.30` (-0.60 to +1.21) | 11 | 10 |
| 9 | Archduke Karl | Austria / Empire | 11–11 | `+0.30` (-0.39 to +1.00) | 16 | 12 |
| 10 | Moreau | France | 12–4 | `+0.27` (-0.48 to +1.03) | 5 | 8 |
| 11 | Coburg | Allies (nations not named); Austria / Empire | 6–3 | `+0.25` (-0.58 to +1.09) | 17 | 20 |
| 12 | Abercromby | Britain | 4–0 | `+0.25` (-0.67 to +1.16) | 9 | 9 |
| 13 | Souham | France | 3–0 | `+0.24` (-0.67 to +1.16) | 10 | — |
| 14 | Wurmser | Austria / Empire | 4–3 | `+0.22` (-0.64 to +1.08) | 19 | 14 |
| 15 | Beaulieu | Austria / Empire | 2–2 | `+0.22` (-0.70 to +1.13) | 22 | 15 |
| 16 | Richepanse | France | 4–0 | `+0.20` (-0.71 to +1.12) | 12 | 11 |
| 17 | Murat | France | 3–0 | `+0.19` (-0.73 to +1.11) | 13 | — |
| 18 | Elsnitz | Austria / Empire | 2–1 | `+0.15` (-0.76 to +1.07) | 25 | 21 |
| 19 | Ney | France | 6–2 | `+0.15` (-0.70 to +1.00) | 15 | 18 |
| 20 | Karl Wilhelm of Brunswick | Britain; Prussia / Germany | 4–2 | `+0.13` (-0.73 to +1.00) | 14 | 13 |
| 21 | Archduke Johann | Austria / Empire | 3–3 | `+0.10` (-0.76 to +0.96) | 34 | 31 |
| 22 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 3–1 | `+0.09` (-0.81 to +0.99) | 23 | 19 |
| 23 | Brune | France | 2–2 | `+0.09` (-0.81 to +0.98) | 35 | 27 |
| 24 | Hohenzollern | Austria / Empire | 2–2 | `+0.09` (-0.82 to +0.99) | 33 | — |
| 25 | Alvinczy | Austria / Empire | 1–2 | `+0.08` (-0.85 to +1.00) | 31 | — |

The other 38 are in the [table](../artifacts/bodart-ratings-v6.csv) and the interactive explorer. v5 ranked fewer commanders, so its ranks are a rough guide only; a dash means v5 had no rank for that commander in its largest network. Where several nations are shown, the commander led allied armies, which take the nation Bodart names first, or served more than one state.

### Who moves when nation is added

The same battles and prior, with and without nation.

| Commander | Nation | Rank without nation | Rank with nation |
|---|---|---:|---:|
| Cuesta | Spain | 57 | 31 |
| Suchet | France | 20 | 43 |
| Colli | Austria / Empire; Sardinia / Italy; Papal States | 49 | 27 |
| Masséna | France | 37 | 59 |
| Victor | France | 21 | 42 |
| Macdonald | France | 27 | 41 |
| Archduke Johann | Austria / Empire | 34 | 21 |
| Schérer | France | 45 | 58 |

### Smaller networks

These cannot be compared with the list above or with one another.

| Network | Ranked commanders, best first |
|---:|---|
| 2 | Condé `+0.41`; Luxembourg `+0.34`; Charles V of Lorraine `+0.22`; Torstensson `+0.20`; Banér `+0.15`; Turenne `+0.14`; Mercy (1643–1645) `+0.12`; John III Sobieski `+0.11`; Schomberg `-0.00`; William III `-0.24` |
| 3 | Eugene of Savoy `+0.36`; Vendôme `+0.28`; Guido Starhemberg `+0.05` |
| 4 | Tilly `+0.28`; Wallenstein `+0.14`; Gustavus Adolphus `+0.11`; Mansfeld `-0.03`; Bucquoy `-0.08`; Christian of Brunswick `-0.21` |
| 5 | Frederick the Great `+0.23`; Daun `+0.19`; Prince Karl of Lorraine (1742–1757) `-0.08` |
| 6 | Harcourt `+0.03`; Leganés `-0.03` |
| 7 | Charles XII of Sweden `-0.07` |
| 8 | Bem `+0.11`; Haynau `+0.09`; Görgey `+0.01` |
| 9 | Ferdinand of Brunswick `+0.19` |
| 10 | Lewenhaupt `+0.10`; Sheremetev `-0.09` |
| 11 | William T. Sherman `+0.13`; Joseph E. Johnston `-0.07`; John Bell Hood `-0.12` |
| 12 | Serbelloni `+0.06` |
| 13 | Friedrich Karl of Prussia `+0.27` |
| 14 | Ricardos `+0.45`; Daoust `-0.30` |
| 15 | Braxton Bragg `+0.10`; Rosecrans `+0.04` |
| 16 | Radetzky `+0.19`; Charles Albert of Sardinia `-0.08` |
| 19 | Garibaldi `-0.09` |
| 20 | Prince Henry of Prussia `+0.01` |
| 21 | Paskevich `+0.20` |
| 22 | Louis William of Baden `+0.17` |
| 24 | La Rochejaquelein `+0.08` |
| 25 | Kościuszko `+0.21` |
| 26 | Steinmetz `+0.16` |
| 27 | Oliver Cromwell `+0.16` |
| 28 | Bernard of Saxe-Weimar `-0.04` |
| 30 | Heister `+0.21`; Rákóczi (1704–1708) `-0.21` |
| 31 | Yorck `+0.06` |
| 32 | William Howe `+0.12` |
| 41 | Lambert `+0.22` |
| 45 | Diebitsch `+0.16` |
| 54 | Suleiman Pasha (1877) `-0.16` |

### Nations

Estimates for nations with at least 10 battles, over the whole period. Troop numbers have slope `1.138` per unit of log ratio.

| Nation | Battles | Estimate |
|---|---:|---:|
| Sweden | 42 | `+1.34` |
| Prussia / Germany | 76 | `+1.19` |
| Britain | 63 | `+1.07` |
| France | 407 | `+0.70` |
| Allies (nations not named) | 11 | `+0.63` |
| Vendée | 12 | `+0.60` |
| United States | 31 | `+0.37` |
| Austria / Empire | 300 | `+0.35` |
| Confederacy | 23 | `+0.30` |
| Russia | 101 | `+0.26` |
| Denmark | 10 | `-0.03` |
| Poland | 21 | `-0.27` |
| Saxony | 12 | `-0.38` |
| Spain | 70 | `-0.71` |
| Sardinia / Italy | 17 | `-0.71` |
| Hungary | 19 | `-1.05` |
| Ottomans | 60 | `-1.53` |

## How well it predicts

Each battle is predicted by a model that never saw its decade, or its year. Lower is better; equal odds score `0.6931`. These numbers describe v6. They did not decide what goes into it, because most of the battles were used in earlier tests.

| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---|---:|---:|---:|---:|
| other decades | Troop numbers only | `0.6712` | `0.2389` | `0.7008` | `0.2532` |
| other decades | + nation | `0.5862` | `0.1995` | `0.6053` | `0.2069` |
| other decades | **+ nation and commander (v6)** | `0.5741` | `0.1948` | `0.6034` | `0.2065` |
| other years | Troop numbers only | `0.6688` | `0.2377` | `0.6987` | `0.2523` |
| other years | + nation | `0.5874` | `0.1991` | `0.6004` | `0.2051` |
| other years | **+ nation and commander (v6)** | `0.5694` | `0.1917` | `0.5911` | `0.2018` |

Against v5, on the 623 battles both rated and predicting from other decades, v6 changes log loss by `-0.0477` (-0.1015 to -0.0144) per battle, from `0.6227` to `0.5750`. With decades weighted equally the change is `-0.1100` (-0.2065 to -0.0029). Brackets are 95% intervals from resampling whole decades.

**What commanders add to troop numbers and nation is small.** Log loss changes by `-0.0121` (-0.0196 to +0.0002) per battle when predicting other decades, and by `-0.0019` (-0.0081 to +0.0045) with decades weighted equally. For other years the changes are `-0.0180` (-0.0286 to -0.0044) and `-0.0092` (-0.0204 to +0.0004). Leaving out Napoleon's 38 battles, the changes per battle are `-0.0002` for other decades and `-0.0049` for other years.

## Do commander names still beat shuffled ones?

The two commander tests from the [robustness test](bodart-commander-robustness-v1.md), repeated on this list without Napoleon (636 battles). Names are shuffled among one nation's battles in the same decade; the real names must beat 95% of shuffles. Most battles are the same as before, so this checks that the result survives the corrections. It is not new evidence.

| Predicted from | Change, real names | Average change, shuffled | Shuffles beaten | Result |
|---|---:|---:|---:|---|
| other years | `-0.0049` | `+0.0018` | 966 of 999 | pass |
| other decades | `-0.0002` | `+0.0024` | 826 of 999 | not shown |

## Does the order depend on our choices?

Agreement is the rank correlation with the main order in the largest network; 1 means the same order.

| Changed setting | Battles | Commanders compared | Agreement |
|---|---:|---:|---:|
| Commander prior SD 1.0 (v5's) instead of 0.5 | 674 | 63 | `0.979` |
| Troop-number prior SD 2 (what v5 really used) instead of 10 | 674 | 63 | `1.000` |
| Without nation | 674 | 63 | `0.875` |
| Only battles whose troop numbers were checked | 540 | 63 | `0.994` |

## How decisive the victories were

For the 456 battles where Bodart gives both sides' losses, a second model grades each result by the losses as well as the winner, from -1 for a crushing defeat to +1 for a crushing victory. It keeps v5's method: troop numbers and commander, without nation. Predicting other years, its typical error (RMSE) is `0.7078`, against `0.7569` from troop numbers alone and `0.7915` from always predicting an even result. The table and explorer show its ranks beside the main ones.

## Limits

- **66 battles are missing by mistake.** This was found after the run, so they wait for the next version ([list](../data/bodart/ratings-v6/left-out.json)). The first version's rule against joint commands also rejects a prefix such as "russ." or "M." (Marshal), letter-spaced names, and the "U." in "U. S. Grant". It left out 55 battles with one commander on each side, among them Eylau and Groß-Görschen (Lützen 1813) for Napoleon, four of Grant's and three of Lee's. Four more are out because two generals named Joubert share a label, and seven because the machine lost the year.
- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where he led a large share of its battles: Oliver Cromwell (English Parliament, 3 of 4 battles); La Rochejaquelein (Vendée, 4 of 12 battles); Joseph E. Johnston (Confederacy, 5 of 23 battles). Some of what such men did is counted as their nation's.
- **A nation has one estimate for the whole period.** Sweden's rests on 42 battles from 1626 to 1808. Judged against it, Gustavus Adolphus is number 3 in his network; without nation he is number 1.
- An estimate also reflects the army, subordinates and opponents a commander had. It is not a causal effect.
- Troop numbers were checked against the page for 540 of 674 battles; the rest are machine-read. 6 index pages used to join commanders, Bodart's errata and the sources for two of the corrected years were read as machine text only; the [design](../docs/bodart-ratings-v6.md) marks them.
- The 52 battles of 1814–1815 reserved for a final test are left out, so late Napoleonic careers are incomplete.
- Bodart lists only battles he judged important, and he is the only source.

## Provenance

- Design and corrections: [`docs/bodart-ratings-v6.md`](../docs/bodart-ratings-v6.md)
- Battle list: [`data/bodart/ratings-v6/cohort.json`](../data/bodart/ratings-v6/cohort.json), built from [`data/bodart/ratings-v6/identities.json`](../data/bodart/ratings-v6/identities.json), [`data/bodart/ratings-v6/corrections.json`](../data/bodart/ratings-v6/corrections.json) and [`data/bodart/ratings-v6/nations.json`](../data/bodart/ratings-v6/nations.json)
- All ranked commanders: [`artifacts/bodart-ratings-v6.csv`](../artifacts/bodart-ratings-v6.csv); full run: [`artifacts/bodart-ratings-v6.json`](../artifacts/bodart-ratings-v6.json)
- Base Git commit before the fit: `5a3f0615aac7ee671055e1ade9f1b590ba4ba4d0`

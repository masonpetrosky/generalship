# Bodart ratings v7

The ranking is supported when predicting other years. Across decades the evidence is unsettled: this list passes a test that v6's shorter list failed, but most of the battles are the same. A fresh test supports it: v6's commander estimates also helped to predict battles v6 had never seen.

v7 rates 167 commanders with at least 3 battles, from 888 battles fought between 1619 and 1905. It replaces [v6](bodart-ratings-v6.md) as the current ratings. The [design](../docs/bodart-ratings-v7.md) and battle list were fixed before the single fit. Primary-verified and exploratory: this is prediction from one compiler, Gaston Bodart (1908), not a causal effect or wins above replacement.

## What is new

The model is v6's: troop numbers, nation and commander together. The battle list is what changed.

- **215 new battles.** v6 had 674. One of them, Mentana (1867), leaves because two men commanded one side.
- **46 more ranked commanders,** among them Robert E. Lee, Ulysses S. Grant, Bazaine, George B. McClellan, Mukhtar Pasha, Osman Pasha (1877), Ducrot, Faidherbe.
- **Bodart's own index decides who is who.** All 1,572 entries were read, so one man is one commander however the book spells him, and namesakes stay apart.
- **Better numbers.** 875 of the 888 battles now have troop numbers checked against the page or an image-checked transcription. 21 battles had a wrong one in v6. Losses are known for both sides in 825 battles, up from 456.
- **Every land battle we found in the book is accounted for:**

| Land battles found in the book | 1,041 |
|---|---:|
| **In v7** | 888 |
| Kept back for the final test (1814–1815) | 40 |
| On a page we have no scan of | 40 |
| Two or more commanders on one side | 33 |
| No troop number for one side | 18 |
| No commander named for one side | 17 |
| Bodart calls it undecided | 5 |

v6's report said that 66 battles were missing by mistake. That was too low, because it did not count battles whose troop numbers the machine had failed to read. The [battle list](../data/bodart/ratings-v7/cohort.json) names every battle left out and why.

## The ranking

Commanders are ranked only against others linked by a chain of opponents. The largest such network has 219 commanders, 71 of them ranked. The estimate is in log-odds of winning, with its 95% interval; zero is an average commander for his nation. **Intervals overlap widely, so nearby ranks mean little:** of the 167 ranked commanders, only Napoleon has an interval that excludes zero.

| Rank | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nation | v6 rank |
|---:|---|---|:---:|---|---:|---:|
| 1 | Napoleon | France | 42–6 | `+1.12` (+0.49 to +1.74) | 1 | 1 |
| 2 | Wellington | Britain | 14–0 | `+0.74` (-0.07 to +1.56) | 2 | 2 |
| 3 | Suvorov | Russia; Austria / Empire | 7–0 | `+0.52` (-0.33 to +1.37) | 4 | 4 |
| 4 | Wittgenstein | Russia; Allies (nations not named) | 6–3 | `+0.49` (-0.33 to +1.32) | 5 | 3 |
| 5 | Gouvion Saint-Cyr | France | 10–1 | `+0.42` (-0.40 to +1.24) | 3 | 7 |
| 6 | Davout | France | 6–1 | `+0.38` (-0.47 to +1.24) | 6 | 6 |
| 7 | Lannes | France | 4–0 | `+0.38` (-0.52 to +1.27) | 9 | 8 |
| 8 | Melas | Austria / Empire | 7–1 | `+0.38` (-0.47 to +1.22) | 10 | 5 |
| 9 | Richepanse | France | 5–0 | `+0.32` (-0.57 to +1.22) | 11 | 16 |
| 10 | Bernadotte | France; Allies (nations not named) | 3–0 | `+0.29` (-0.62 to +1.20) | 14 | — |
| 11 | Souham | France | 3–0 | `+0.29` (-0.63 to +1.20) | 13 | 13 |
| 12 | Wurmser | Austria / Empire | 5–3 | `+0.28` (-0.56 to +1.12) | 19 | 14 |
| 13 | Hereditary Prince of Orange (1793–1794) | Austria / Empire; Netherlands | 2–1 | `+0.28` (-0.65 to +1.20) | 26 | — |
| 14 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 5–1 | `+0.26` (-0.61 to +1.13) | 8 | 22 |
| 15 | Moreau | France | 13–5 | `+0.26` (-0.47 to +0.99) | 7 | 10 |
| 16 | Archduke Karl | Austria / Empire | 11–11 | `+0.25` (-0.44 to +0.95) | 23 | 9 |
| 17 | Abercromby | Britain | 4–0 | `+0.25` (-0.66 to +1.16) | 12 | 12 |
| 18 | Coburg | Austria / Empire; Allies (nations not named) | 8–3 | `+0.23` (-0.58 to +1.03) | 15 | 11 |
| 19 | Alvinczy | Austria / Empire | 2–2 | `+0.22` (-0.68 to +1.12) | 21 | 25 |
| 20 | Beaulieu | Austria / Empire | 2–2 | `+0.20` (-0.71 to +1.12) | 28 | 15 |
| 21 | Kaunitz (1794) | Allies (nations not named); Austria / Empire | 2–1 | `+0.19` (-0.73 to +1.10) | 25 | — |
| 22 | Murat | France | 5–2 | `+0.15` (-0.70 to +1.01) | 20 | 17 |
| 23 | Kutuzov | Russia | 4–4 | `+0.15` (-0.69 to +0.99) | 22 | 48 |
| 24 | Brune | France | 3–2 | `+0.15` (-0.73 to +1.03) | 30 | 23 |
| 25 | Bülow | Prussia / Germany | 3–0 | `+0.13` (-0.81 to +1.06) | 17 | — |

The other 46 are in the [table](../artifacts/bodart-ratings-v7.csv) and the interactive explorer. v6 ranked fewer commanders, so its ranks are a rough guide only; a dash means v6 had no rank for that commander in its largest network. Where several nations are shown, the commander led allied armies, which take the nation Bodart names first, or served more than one state.

### Whose estimate changed most

Commanders ranked in both versions. The model is the same, so the change comes from the battles.

| Commander | Battles in v6 | Battles in v7 | Estimate in v6 | Estimate in v7 |
|---|---:|---:|---:|---:|
| Kutuzov | 4 | 8 | `-0.09` | `+0.15` |
| Friedrich Karl of Prussia | 3 | 9 | `+0.27` | `+0.49` |
| Charles XII of Sweden | 7 | 9 | `-0.07` | `+0.11` |
| Schwarzenberg | 4 | 6 | `+0.09` | `+0.26` |
| Jourdan | 9 | 11 | `-0.09` | `-0.26` |
| Wellington | 10 | 14 | `+0.58` | `+0.74` |
| Haynau | 3 | 4 | `+0.09` | `+0.25` |
| Alvinczy | 3 | 4 | `+0.08` | `+0.22` |
| Radetzky | 4 | 7 | `+0.19` | `+0.34` |
| Suvorov | 5 | 7 | `+0.39` | `+0.52` |

### Smaller networks

These cannot be compared with the list above or with one another.

| Network | Ranked commanders, best first |
|---:|---|
| 2 | Condé `+0.41`; Luxembourg `+0.35`; Charles V of Lorraine `+0.28`; Torstensson `+0.20`; Turenne `+0.17`; John III Sobieski `+0.16`; Banér `+0.14`; Mercy (1643–1645) `+0.11`; Schomberg `+0.03`; William III `-0.24` |
| 3 | Friedrich Karl of Prussia `+0.49`; Steinmetz `+0.26`; Gablenz `+0.24`; Crown Prince Friedrich Wilhelm of Prussia `+0.18`; William I of Prussia `+0.13`; Aurelle de Paladines `-0.02`; Bazaine `-0.26`; Steinmann `-0.26` |
| 4 | Eugene of Savoy `+0.35`; Vendôme `+0.34`; Guido Starhemberg `+0.06` |
| 5 | Ulysses S. Grant `+0.37`; Robert E. Lee `+0.22`; William T. Sherman `+0.10`; Rosecrans `+0.09`; Braxton Bragg `+0.03`; George B. McClellan `+0.02`; Joseph E. Johnston `+0.01`; John Bell Hood `-0.19` |
| 6 | Paskevich `+0.24`; Diebitsch `+0.24`; Ibrahim Pasha of Egypt `+0.23`; Skrzynecki `-0.02`; Reschid Pasha (1829–1832) `-0.21` |
| 7 | Maurice de Saxe `+0.29`; Frederick the Great `+0.24`; Daun `+0.24`; Prince Karl of Lorraine (1742–1757) `-0.20`; Duke of Cumberland `-0.29` |
| 8 | Tilly `+0.36`; Wallenstein `+0.17`; Gustavus Adolphus `+0.11`; Bucquoy `-0.05`; Mansfeld `-0.07`; Christian of Brunswick `-0.24` |
| 9 | Charles XII of Sweden `+0.11`; Steinau `-0.21` |
| 10 | Haynau `+0.25`; Bem `+0.02`; Görgey `-0.00` |
| 11 | Königsegg (1734–1738) `+0.10`; Gages `+0.08` |
| 12 | Radetzky `+0.34`; Charles Albert of Sardinia `-0.18` |
| 13 | Harcourt `+0.05`; Leganés `-0.05` |
| 14 | Mercy (1709–1734) `-0.29` |
| 15 | Ducrot `-0.35` |
| 16 | Mukhtar Pasha `+0.43` |
| 17 | Prince Henry of Prussia `-0.02` |
| 18 | Ferdinand of Brunswick `+0.14` |
| 19 | Goeben `+0.20`; Manteuffel `+0.15`; Faidherbe `-0.27` |
| 20 | Lewenhaupt `+0.10`; Sheremetev `+0.01`; Schlippenbach `-0.13` |
| 21 | Louis William of Baden `+0.23` |
| 22 | Osman Pasha (1877) `+0.49` |
| 23 | Ricardos `+0.43`; Daoust `-0.28` |
| 24 | Cronje `+0.14`; Methuen `+0.10`; De la Rey `-0.16` |
| 25 | Serbelloni `+0.04` |
| 26 | William Howe `+0.21`; George Washington `+0.00` |
| 27 | La Rochejaquelein `+0.18` |
| 28 | La Unión `-0.18` |
| 29 | Bernard of Saxe-Weimar `-0.05` |
| 30 | Yorck `+0.01` |
| 31 | Garibaldi `-0.01` |
| 34 | Oliver Cromwell `+0.20` |
| 35 | Kościuszko `+0.19` |
| 36 | d'Elbée `-0.24` |
| 37 | Heister `+0.26`; Rákóczi (1704–1708) `-0.25` |
| 38 | Willisen `-0.52` |
| 39 | Rumyantsev `+0.12` |
| 40 | Kuroki `+0.09` |
| 41 | Radetzki (Russian) `+0.12`; Suleiman Pasha (1877) `-0.18` |
| 48 | Lambert `+0.22` |
| 56 | Oyama `+0.18`; Kuropatkin `-0.13` |
| 61 | Kuschanz Ali `+0.02` |

### Nations

Estimates for nations with at least 10 battles, over the whole period. Troop numbers have slope `1.110` per unit of log ratio.

| Nation | Battles | Estimate |
|---|---:|---:|
| Japan | 11 | `+1.56` |
| Boers | 14 | `+1.49` |
| Prussia / Germany | 122 | `+1.28` |
| Sweden | 46 | `+1.22` |
| Allies (nations not named) | 15 | `+0.86` |
| Britain | 89 | `+0.78` |
| France | 505 | `+0.43` |
| Vendée | 14 | `+0.40` |
| Denmark | 16 | `+0.38` |
| Confederacy | 42 | `+0.35` |
| United States | 55 | `+0.35` |
| Austria / Empire | 359 | `+0.15` |
| Russia | 156 | `+0.11` |
| Poland | 24 | `-0.31` |
| Bavaria | 10 | `-0.55` |
| Saxony | 15 | `-0.68` |
| Sardinia / Italy | 23 | `-0.79` |
| Spain | 80 | `-0.82` |
| Hungary | 25 | `-0.88` |
| Ottomans | 97 | `-1.28` |

## v6 on battles it had never seen

The 215 new battles are a fresh test of v6 as published, because it was fitted without them. v6 knew both commanders in 59 of them, one in 92 and neither in 64; a commander it did not know counts as average. Lower is better; equal odds score `0.6931`.

| Fitted to v6's 674 battles | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---:|---:|---:|---:|
| Troop numbers only | `0.6731` | `0.2394` | `0.7083` | `0.2561` |
| + nation | `0.6468` | `0.2186` | `0.6377` | `0.2163` |
| **+ nation and commander (v6)** | `0.6285` | `0.2127` | `0.6201` | `0.2108` |

Adding commanders to troop numbers and nation changes log loss by `-0.0183` (-0.0335 to +0.0001) per battle, and by `-0.0176` (-0.0300 to -0.0054) with decades weighted equally. Brackets are 95% intervals from resampling whole decades.

The rule was fixed in advance. Without Napoleon, the real names must beat 95% of 999 fits with names shuffled among one nation's battles in the same decade.

| Predicted | Change, real names | Average change, shuffled | Shuffles beaten | Result |
|---|---:|---:|---:|---|
| 205 new battles | `-0.0200` | `-0.0088` | 997 of 999 | pass |

Simulations made before the fit showed this to be a weak test: if v6's estimates were exactly right, it would pass 22% of the time; if commanders added nothing to nation, 5%. So the design counts a pass as modest support. It passed more clearly than that suggests, perhaps because v6 pulls its estimates toward zero on purpose: real differences between commanders may be larger. The new battles come from the same decades, and often the same campaigns, as the old ones, so the test says nothing about other decades.

## How well v7 predicts

Each battle is predicted by a model that never saw its decade, or its year. These numbers describe v7. They did not decide what goes into it.

| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---|---:|---:|---:|---:|
| other decades | Troop numbers only | `0.6693` | `0.2379` | `0.6917` | `0.2486` |
| other decades | + nation | `0.6132` | `0.2101` | `0.6266` | `0.2139` |
| other decades | **+ nation and commander (v7)** | `0.6006` | `0.2052` | `0.6230` | `0.2129` |
| other years | Troop numbers only | `0.6698` | `0.2381` | `0.6916` | `0.2485` |
| other years | + nation | `0.5972` | `0.2026` | `0.6058` | `0.2049` |
| other years | **+ nation and commander (v7)** | `0.5768` | `0.1942` | `0.5900` | `0.1986` |

Against v6, on the 673 battles both rated and predicting from other decades, v7 changes log loss by `-0.0007` (-0.0131 to +0.0151) per battle, from `0.5727` to `0.5720`. With decades weighted equally the change is `-0.0005` (-0.0355 to +0.0330).

v7's overall score is not as good as v6's `0.5741`, but only because the lists differ. The 215 new battles are harder: predicting them from other decades, v7 scores `0.6899`, against `0.6755` from troop numbers alone. v7 falls behind because of one war, that of 1877–78 between Russia and the Ottomans. The Ottomans won 9 of its 23 battles, but going by their other decades v7 gave them a 12% chance on average. Without that war, v7 scores `0.6561` on the new battles and troop numbers alone `0.6786`. (This paragraph was worked out after the fit.)

**What commanders add to troop numbers and nation is small.** Log loss changes by `-0.0126` (-0.0190 to -0.0046) per battle when predicting other decades, and by `-0.0036` (-0.0108 to +0.0047) with decades weighted equally. For other years the changes are `-0.0204` (-0.0287 to -0.0120) and `-0.0158` (-0.0248 to -0.0073). Leaving out Napoleon's 48 battles, the changes per battle are `-0.0039` for other decades and `-0.0120` for other years.

### Do commander names still beat shuffled ones?

The two tests v6 used, repeated on this list without Napoleon (840 battles). Three quarters of the battles are v6's, so this is mostly not new evidence.

| Predicted from | Change, real names | Average change, shuffled | Shuffles beaten | Result |
|---|---:|---:|---:|---|
| other years | `-0.0120` | `-0.0015` | 998 of 999 | pass |
| other decades | `-0.0039` | `+0.0009` | 965 of 999 | pass |

## Does the order depend on our choices?

Agreement is the rank correlation with the main order in the largest network; 1 means the same order.

| Changed setting | Battles | Commanders compared | Agreement |
|---|---:|---:|---:|
| Commander prior SD 1.0 (v5's) instead of 0.5 | 888 | 71 | `0.984` |
| Troop-number prior SD 2 (what v5 really used) instead of 10 | 888 | 71 | `1.000` |
| Without nation | 888 | 71 | `0.924` |
| Only battles whose troop numbers were checked | 875 | 71 | `0.993` |
| Without mixed kinds of battle (such as "surprise attack and battle") | 850 | 69 | `0.980` |

## How decisive the victories were

For the 825 battles where Bodart gives both sides' losses, a second model grades each result by the losses as well as the winner, from -1 for a crushing defeat to +1 for a crushing victory. It keeps v5's method: troop numbers and commander, without nation. Predicting other years, its typical error (RMSE) is `0.6702`, against `0.7267` from troop numbers alone and `0.7604` from always predicting an even result. The table and explorer show its ranks beside the main ones.

## Limits

- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where he led a large share of its battles: Oliver Cromwell (English Parliament, 3 of 4 battles); Ibrahim Pasha of Egypt (Egypt, 4 of 6 battles); Oyama (Japan, 4 of 11 battles). Some of what such men did is counted as their nation's.
- **A nation has one estimate for the whole period.** Sweden's rests on 46 battles over almost two centuries. Judged against it, Gustavus Adolphus is number 3 in his network; without nation he is number 1.
- An estimate also reflects the army, subordinates and opponents a commander had. It is not a causal effect.
- **Bodart's totals are used, not the troops that fought.** Where he prints both, the larger side can change.
- 13 battles still have machine-read numbers, and 40 more are missing, because their pages have not been scanned here.
- Joint commands are left out, so Marlborough and Eugene lose Höchstädt (Blenheim) and Oudenarde, and Soubise loses Rossbach.
- 40 land battles of 1814–1815 are kept back for a final test, so late Napoleonic careers are incomplete.
- Bodart lists only battles he judged important, and he is the only source.

## Provenance

- Design: [`docs/bodart-ratings-v7.md`](../docs/bodart-ratings-v7.md)
- Battle list and ledger: [`data/bodart/ratings-v7/cohort.json`](../data/bodart/ratings-v7/cohort.json), built from v6, the [page readings](bodart-page-readings-v1.md), [`data/bodart/ratings-v7/readings.json`](../data/bodart/ratings-v7/readings.json), [`data/bodart/ratings-v7/losses.json`](../data/bodart/ratings-v7/losses.json), [`data/bodart/ratings-v7/index.json`](../data/bodart/ratings-v7/index.json), [`data/bodart/ratings-v7/identities.json`](../data/bodart/ratings-v7/identities.json) and [`data/bodart/ratings-v7/nations.json`](../data/bodart/ratings-v7/nations.json)
- All ranked commanders: [`artifacts/bodart-ratings-v7.csv`](../artifacts/bodart-ratings-v7.csv); full run: [`artifacts/bodart-ratings-v7.json`](../artifacts/bodart-ratings-v7.json)
- Base Git commit before the fit: `8e1bc5014ff7e83a054c768eccc52ea309884f29`

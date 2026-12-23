# Bodart ratings v8

**Commander names help to predict battles the model had never seen, and not only because of Napoleon.** The whole model is clearly better here than troop numbers alone. The new model is clearly better than v7's.

That is the result of [one test](bodart-final-test-v1.md), fixed in advance, on 107 battles. Commander names had an easier task there, because each battle was fought within two years of one the model knew. They also help to predict decades the model was not told about. If every decade counts the same, this gain is not clear. Part of this gain comes from [a hint](bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests) found later. [A test without this hint](bodart-forward-test-v1.md), which predicts every battle from earlier years only, confirms that commander names help.

v8 ranks 186 commanders with at least 3 battles, from 995 battles fought between 1619 and 1905. These are all the land battles we found in Gaston Bodart's lexicon (1908) for which he names a winner and gives the troops and commanders of both sides. v8 replaces [v7](bodart-ratings-v7.md) as the current ratings. The [design](../docs/bodart-ratings-v8.md) and battle list were fixed before the single fit. Primary-verified and exploratory: this is prediction from one source, not a causal effect or wins above replacement.

## The ranking

Commanders are ranked only against others they are linked to through battles. The largest such network covers 1741–1828 and has 293 commanders, 90 of them ranked. An estimate of zero is an average commander, given his nation and time. An estimate of +1 turns an even battle into a 73% chance of winning, +2 into 88%.

**Nearby ranks mean little:** of the 186 ranked commanders, only Napoleon has an interval that excludes zero. The second column shows the places between which a commander stands in 95% of the draws from the model.

| Rank | 95% range of ranks | Commander | Nation | Won–lost | Estimate (95% interval) | Rank without nations | v7 rank |
|---:|:---:|---|---|:---:|---|---:|---:|
| 1 | 1–16 | Napoleon | France | 56–10 | `+2.64` (+1.34 to +3.94) | 2 | 1 |
| 2 | 1–50 | Wellington | Britain; Allies (nations not named) | 18–0 | `+2.10` (-0.06 to +4.26) | 1 | 2 |
| 3 | 1–70 | Bianchi | Austria / Empire | 3–0 | `+1.97` (-0.61 to +4.55) | 3 | — |
| 4 | 1–58 | Suvorov | Austria / Empire; Russia | 9–0 | `+1.81` (-0.29 to +3.92) | 4 | 3 |
| 5 | 2–62 | Wittgenstein | Russia; Allies (nations not named) | 6–3 | `+1.61` (-0.28 to +3.49) | 7 | 4 |
| 6 | 2–55 | Frederick the Great | Prussia / Germany | 12–3 | `+1.49` (-0.24 to +3.22) | 16 | — |
| 7 | 2–68 | Alvinczy | Austria / Empire | 2–2 | `+1.45` (-0.64 to +3.55) | 8 | 19 |
| 8 | 2–67 | Melas | Austria / Empire | 7–1 | `+1.32` (-0.65 to +3.29) | 18 | 8 |
| 9 | 2–68 | Gouvion Saint-Cyr | France | 10–1 | `+1.29` (-0.57 to +3.15) | 6 | 5 |
| 10 | 1–76 | Abercromby | Britain | 4–0 | `+1.26` (-1.07 to +3.59) | 14 | 17 |
| 11 | 1–76 | Souham | France | 3–0 | `+1.22` (-1.04 to +3.48) | 13 | 11 |
| 12 | 2–79 | Hereditary Prince of Orange (1793–1794) | Austria / Empire; Netherlands | 2–1 | `+1.18` (-1.05 to +3.41) | 23 | 13 |
| 13 | 2–77 | Lannes | France | 4–0 | `+1.12` (-1.11 to +3.36) | 10 | 7 |
| 14 | 2–77 | Richepanse | France | 5–0 | `+1.10` (-1.13 to +3.33) | 12 | 9 |
| 15 | 2–74 | Davout | France | 6–1 | `+1.10` (-0.82 to +3.01) | 9 | 6 |
| 16 | 3–75 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 8–1 | `+1.03` (-0.88 to +2.93) | 5 | 14 |
| 17 | 1–80 | Bülow | Prussia / Germany | 5–0 | `+1.02` (-1.27 to +3.30) | 17 | 25 |
| 18 | 3–76 | Hoche | France | 4–1 | `+1.00` (-0.90 to +2.90) | 29 | 34 |
| 19 | 2–76 | Ferdinand of Brunswick | Britain; Prussia / Germany | 5–2 | `+1.00` (-0.96 to +2.96) | 22 | — |
| 20 | 3–77 | Kutuzov | Russia | 4–4 | `+0.96` (-0.86 to +2.78) | 20 | 23 |
| 21 | 2–82 | Maurice de Saxe | France | 3–0 | `+0.90` (-1.50 to +3.30) | 25 | — |
| 22 | 2–82 | Broglie (1758–1761) | France | 3–1 | `+0.89` (-1.37 to +3.15) | 19 | — |
| 23 | 2–81 | Bernadotte | France; Allies (nations not named) | 4–0 | `+0.87` (-1.47 to +3.22) | 11 | 10 |
| 24 | 7–66 | Archduke Karl | Austria / Empire | 11–11 | `+0.85` (-0.45 to +2.15) | 28 | 16 |
| 25 | 2–85 | Kléber | France | 3–0 | `+0.83` (-1.53 to +3.19) | 15 | — |
| 26 | 2–83 | Beaulieu | Austria / Empire | 2–2 | `+0.80` (-1.44 to +3.03) | 27 | 20 |
| 27 | 3–83 | Duke of Brunswick-Bevern | Prussia / Germany | 2–1 | `+0.79` (-1.37 to +2.95) | 33 | — |
| 28 | 3–85 | Kaunitz (1794) | Allies (nations not named); Austria / Empire | 2–1 | `+0.66` (-1.56 to +2.88) | 42 | 21 |
| 29 | 9–72 | Moreau | France | 13–5 | `+0.65` (-0.76 to +2.05) | 24 | 15 |
| 30 | 5–81 | Archduke Johann | Austria / Empire | 3–3 | `+0.65` (-1.21 to +2.50) | 43 | 29 |

The other 60 are in the [table](../artifacts/bodart-ratings-v8.csv) and the interactive explorer. A dash means that v7 did not rank the commander in its largest network. Where several nations are shown, he led allied armies, which take the nation Bodart names first, or served more than one state.

**Some places need a word.** Bianchi is third after three victories, two of them over armies more than twice the size of his. With so few battles he could stand almost anywhere. Alvinczy won only two of his four battles, but all four were against Napoleon. Wellington won all of his 18 battles, and without nations he comes before Napoleon.

### Smaller networks

No battle links these to the list above or to one another, so comparing them would be a guess. [The full ranking](ranking.md) makes this guess and puts all of them into one list.

| Network | Years | Ranked commanders, best first |
|---:|---|---|
| 2 | 1635–1693 | Condé `+1.64`; Luxembourg `+0.96`; Charles V of Lorraine `+0.82`; Mercy (1643–1645) `+0.81`; Torstensson `+0.70`; Banér `+0.66`; Turenne `+0.63`; John III Sobieski `+0.53`; Frederick William of Brandenburg `+0.47`; Schomberg `-0.07`; William III `-0.44` |
| 3 | 1688–1717 | Eugene of Savoy `+1.93`; Marlborough `+1.29`; Vendôme `+1.20`; Max Emanuel of Bavaria `+0.81`; Guido Starhemberg `+0.77`; Louis William of Baden `+0.76`; Villars `+0.22`; Duke of Burgundy `-0.68`; Villeroi `-1.32` |
| 4 | 1864–1871 | Gablenz `+1.22`; Friedrich Karl of Prussia `+1.00`; Steinmetz `+0.63`; Aurelle de Paladines `+0.58`; Crown Prince Friedrich Wilhelm of Prussia `+0.45`; William I of Prussia `+0.27`; Bazaine `-0.38`; Steinmann `-0.99` |
| 5 | 1862–1865 | Ulysses S. Grant `+1.35`; Robert E. Lee `+0.85`; Rosecrans `+0.45`; George B. McClellan `+0.32`; Joseph E. Johnston `+0.26`; William T. Sherman `+0.18`; Braxton Bragg `+0.11`; John Bell Hood `-0.70` |
| 6 | 1828–1849 | Diebitsch `+0.87`; Paskevich `+0.82`; Ibrahim Pasha of Egypt `+0.76`; Skrzynecki `-0.05`; Reschid Pasha (1829–1832) `-0.67` |
| 7 | 1619–1634 | Wallenstein `+0.91`; Mansfeld `+0.37`; Tilly `+0.34`; Gustavus Adolphus `+0.08`; Bucquoy `-0.37`; Christian of Brunswick `-0.52` |
| 8 | 1734–1746 | Königsegg (1734–1738) `+0.57`; Gages `-0.18`; Charles Emmanuel of Sardinia `-0.21` |
| 9 | 1700–1745 | Charles XII of Sweden `+0.28`; Steinau `-1.03` |
| 10 | 1849–1849 | Haynau `+1.19`; Bem `+0.02`; Görgey `-0.04` |
| 11 | 1848–1849 | Radetzky `+1.22`; Charles Albert of Sardinia `-0.55` |
| 12 | 1635–1646 | Harcourt `+0.15`; Leganés `-0.13` |
| 13 | 1709–1757 | Mercy (1709–1734) `-0.83` |
| 14 | 1866–1870 | Ducrot `-0.70` |
| 15 | 1642–1651 | Oliver Cromwell `+0.71` |
| 16 | 1877–1877 | Mukhtar Pasha `+0.75` |
| 17 | 1866–1871 | Goeben `+0.44`; Manteuffel `+0.33`; Faidherbe `-0.49` |
| 18 | 1701–1708 | Lewenhaupt `+0.54`; Sheremetev `-0.16`; Schlippenbach `-0.67` |
| 19 | 1794–1814 | Augereau `+0.14`; La Unión `-0.95` |
| 20 | 1634–1638 | Bernard of Saxe-Weimar `-0.19` |
| 22 | 1877–1877 | Osman Pasha (1877) `+1.07` |
| 23 | 1793–1793 | Ricardos `+1.27`; Daoust `-0.82` |
| 24 | 1899–1900 | Methuen `+0.59`; Cronje `+0.46`; De la Rey `-0.78` |
| 25 | 1792–1794 | Kościuszko `+0.72` |
| 26 | 1635–1638 | Rohan (1635) `+0.91`; Serbelloni `+0.25` |
| 27 | 1704–1708 | Heister `+1.10`; Rákóczi (1704–1708) `-0.81` |
| 28 | 1775–1777 | William Howe `+0.87`; George Washington `+0.17` |
| 29 | 1860–1866 | Garibaldi `-0.13` |
| 33 | 1793–1793 | d'Elbée `-0.90` |
| 34 | 1850–1850 | Willisen `-1.63` |
| 35 | 1761–1770 | Rumyantsev `-0.20` |
| 36 | 1904–1904 | Kuroki `+0.27` |
| 38 | 1877–1878 | Radetzki (Russian) `+0.84`; Suleiman Pasha (1877) `-1.20` |
| 50 | 1812–1812 | Lambert `+0.85` |
| 59 | 1904–1905 | Oyama `+0.48`; Kuropatkin `-0.30` |
| 64 | 1810–1810 | Kuschanz Ali `+0.17` |

## What is new

- **How much commanders and nations differ is estimated from the battles.** v7 assumed it. Two parts are new: a nation can be stronger for a time, and a commander can have a good or bad year. The [spreads study](bodart-spreads-v1.md) introduced this model, and in the final test it did clearly better than v7's.
- **107 more battles:** 38 battles of 1814 and 1815 that had been kept back for the final test; 38 on the last pages without a scan; 31 in which several commanders shared a side.
- **Shared commands count.** In 38 battles several commanders led one side. Such a side counts as the average of its commanders. So Marlborough and Eugene now have Höchstädt (Blenheim), and Soubise has Rossbach.
- **19 more ranked commanders,** among them Marlborough, Crown Prince of Württemberg, Broglie (1758–1761), Laudon, Mortier, Augereau.
- **All troop numbers are checked against the page.** v7 had 13 battles from machine-read text, with 1 wrong number.
- **Every land battle we found in the book is accounted for.** What is missing now is missing in the book:

| Land battles found in the book | 1,042 |
|---|---:|
| **In v8** | 995 |
| No troop number for one side | 24 |
| No commander named for one side | 18 |
| Bodart calls it undecided | 5 |

The [battle list](../data/bodart/ratings-v8/cohort.json) names every battle left out and why.

### Commanders v7 did not rank

| Commander | Nation | Won–lost | Estimate (95% interval) | Rank |
|---|---|:---:|---|---|
| Bianchi | Austria / Empire | 3–0 | `+1.97` (-0.61 to +4.55) | 3 of 90 |
| Broglie (1758–1761) | France | 3–1 | `+0.89` (-1.37 to +3.15) | 22 of 90 |
| Kléber | France | 3–0 | `+0.83` (-1.53 to +3.19) | 25 of 90 |
| Duke of Brunswick-Bevern | Prussia / Germany | 2–1 | `+0.79` (-1.37 to +2.95) | 27 of 90 |
| Crown Prince of Württemberg | Austria / Empire; Allies (nations not named) | 4–1 | `+0.61` (-1.67 to +2.89) | 32 of 90 |
| Laudon | Austria / Empire; Russia | 3–1 | `+0.53` (-1.65 to +2.71) | 34 of 90 |
| Marmont | France | 0–3 | `-0.24` (-2.79 to +2.31) | 70 of 90 |
| Maison | France | 1–2 | `-0.30` (-2.66 to +2.05) | 75 of 90 |
| Mortier | France | 0–4 | `-0.68` (-3.04 to +1.69) | 86 of 90 |
| Soubise | France | 0–3 | `-0.88` (-3.43 to +1.66) | 88 of 90 |
| Frederick William of Brandenburg | Sweden; Austria / Empire; Prussia / Germany | 2–1 | `+0.47` (-1.81 to +2.76) | 9 of 11 in network 2 |
| Marlborough | Britain | 6–0 | `+1.29` (-1.17 to +3.75) | 2 of 9 in network 3 |
| Max Emanuel of Bavaria | Bavaria; France | 2–1 | `+0.81` (-1.60 to +3.23) | 4 of 9 in network 3 |
| Villars | France | 2–1 | `+0.22` (-1.99 to +2.43) | 7 of 9 in network 3 |
| Duke of Burgundy | France | 1–2 | `-0.68` (-2.89 to +1.53) | 8 of 9 in network 3 |
| Villeroi | France | 0–3 | `-1.32` (-3.60 to +0.95) | 9 of 9 in network 3 |
| Charles Emmanuel of Sardinia | France; Austria / Empire; Sardinia / Italy | 1–2 | `-0.21` (-2.42 to +1.99) | 3 of 3 in network 8 |
| Augereau | France | 2–1 | `+0.14` (-2.09 to +2.37) | 1 of 2 in network 19 |
| Rohan (1635) | France | 3–0 | `+0.91` (-1.47 to +3.28) | 1 of 2 in network 26 |

### Whose place changed most

Places among the 71 commanders whom both versions rank in the largest network. The middle column uses all battles but v7's model. A change before it comes from the new battles, a change after it from the new model.

| Commander | Battles in v7 | Battles in v8 | Place in v7 | v7's model, all battles | Place in v8 |
|---|---:|---:|---:|---:|---:|
| Dumouriez | 4 | 5 | 55 | 42 | 26 |
| Joaquín Blake | 8 | 8 | 65 | 65 | 39 |
| Karl Wilhelm of Brunswick | 6 | 11 | 28 | 67 | 53 |
| Suchet | 12 | 12 | 27 | 26 | 47 |
| Ney | 9 | 10 | 26 | 31 | 45 |
| Hoche | 3 | 5 | 34 | 20 | 16 |
| Desaix | 3 | 3 | 32 | 33 | 48 |
| Bellegarde | 3 | 4 | 50 | 61 | 66 |
| Alvinczy | 4 | 4 | 19 | 18 | 5 |
| Wurmser | 8 | 10 | 12 | 17 | 25 |

## How much commanders and nations differ

| Differences between | Spread, log-odds (95% range) | One step is worth, in troops | Share of all differences |
|---|---|---|---|
| Troop numbers | | | `13%` (9% to 20%) |
| Nations, lasting | `1.44` (0.28 to 1.97) | `104%` (14% to 205%) | `29%` (1% to 53%) |
| Nations, at the time | `1.46` (0.83 to 1.96) | `107%` (55% to 198%) | `29%` (11% to 56%) |
| Commanders, lasting | `1.35` (0.86 to 1.89) | `99%` (63% to 152%) | `26%` (13% to 41%) |
| Commanders, in one year | `0.24` (0.01 to 0.83) | `13%` (1% to 49%) | `1%` (0% to 9%) |

A spread is the standard deviation of the ratings, called one step here. The last column takes two sides at random and gives each part's share of the variance of their log-odds. Without Napoleon's battles the lasting spread between commanders is `1.35` (0.76 to 1.88). Counted in troops, Napoleon's estimate is worth about 3.8 times his numbers.

The chains agree: the largest ratio of Gelman and Rubin is `1.015`, where 1 means that they cannot be told apart.

### Nations

The lasting part of each nation with at least 10 battles, over the whole period. Troop numbers have slope `1.97` (1.53 to 2.54) per unit of log ratio.

| Nation | Battles | Estimate (95% interval) |
|---|---:|---|
| Japan | 11 | `+1.36` (-1.33 to +4.06) |
| Sweden | 53 | `+1.36` (-0.64 to +3.36) |
| Prussia / Germany | 147 | `+1.30` (-0.41 to +3.01) |
| Allies (nations not named) | 22 | `+1.17` (-1.00 to +3.35) |
| Boers | 14 | `+1.04` (-1.52 to +3.59) |
| France | 578 | `+0.90` (-0.61 to +2.42) |
| Britain | 112 | `+0.79` (-0.85 to +2.43) |
| United States | 55 | `+0.63` (-1.38 to +2.64) |
| Austria / Empire | 403 | `+0.53` (-0.85 to +1.91) |
| Confederacy | 42 | `+0.53` (-1.81 to +2.86) |
| Vendée | 15 | `+0.27` (-1.88 to +2.42) |
| Russia | 165 | `+0.12` (-1.38 to +1.63) |
| Denmark | 17 | `-0.04` (-1.98 to +1.91) |
| Poland | 26 | `-0.39` (-2.18 to +1.40) |
| Spain | 84 | `-0.41` (-1.99 to +1.16) |
| Saxony | 16 | `-0.77` (-2.85 to +1.30) |
| Bavaria | 12 | `-0.79` (-2.99 to +1.41) |
| Netherlands | 10 | `-0.83` (-3.10 to +1.43) |
| Sardinia / Italy | 25 | `-0.99` (-3.01 to +1.02) |
| Hungary | 28 | `-1.07` (-3.06 to +0.91) |
| Ottomans | 99 | `-1.55` (-3.41 to +0.32) |

## How well it predicts

**The final test.** The model was fitted to v7's battles and predicted 107 battles it had never seen. These battles are now part of v8, so no unseen battle is left. Lower log loss is better; equal odds score `0.6931`.

| Model | Called right, of 107 | Log loss | Called right, of 89 without Napoleon | Log loss without Napoleon |
|---|---:|---:|---:|---:|
| Troop numbers only | 74 | `0.6481` | 61 | `0.6564` |
| + nations | 71 | `0.5989` | 59 | `0.5821` |
| v7's model | 76 | `0.5658` | 60 | `0.5989` |
| **+ commanders: the new model** | 78 | `0.5086` | 62 | `0.5391` |

**Other decades and years.** Each battle of v8 is predicted by a model that was not told the winners of its decade, or of its year. This is no fresh evidence, because all these battles were known when the model was chosen.

| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---|---:|---:|---:|---:|
| other decades | Troop numbers only | `0.6667` | `0.2366` | `0.6929` | `0.2490` |
| other decades | + nations | `0.6109` | `0.2106` | `0.5972` | `0.2039` |
| other decades | v7's model | `0.5955` | `0.2036` | `0.6052` | `0.2061` |
| other decades | **+ commanders: the new model** | `0.5910` | `0.2038` | `0.5937` | `0.2034` |
| other years | Troop numbers only | `0.6653` | `0.2359` | `0.6902` | `0.2478` |
| other years | + nations | `0.5750` | `0.1947` | `0.5527` | `0.1852` |
| other years | v7's model | `0.5682` | `0.1911` | `0.5751` | `0.1927` |
| other years | **+ commanders: the new model** | `0.5393` | `0.1806` | `0.5351` | `0.1783` |

| Change in log loss per battle | Other decades | Other years |
|---|---|---|
| Adding commanders to troop numbers and nations | `-0.0198` (-0.0317 to -0.0047) | `-0.0357` (-0.0617 to -0.0152) |
| The new model instead of v7's | `-0.0045` (-0.0239 to +0.0101) | `-0.0290` (-0.0787 to +0.0068) |
| The whole model instead of troop numbers alone | `-0.0757` (-0.1119 to -0.0418) | `-0.1260` (-0.1904 to -0.0676) |

Brackets are 95% intervals from resampling whole decades. In this table every battle counts the same. If every decade counts the same, adding commanders changes the log loss by `-0.0035` (-0.0221 to +0.0153) for other decades and `-0.0176` (-0.0365 to +0.0035) for other years.

**A hint found later.** A commander who loses a battle is often not given another, so one who fought again in a later year had probably won. Models that know the commanders profit from this when they predict other years and decades. In the battles without this hint the gain from commander names is smaller, and its interval includes zero. In the final test the gain is as large without it ([numbers](bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests)). A [later test](bodart-forward-test-v1.md) predicts every battle from earlier years only, so it has no such hint. There commander names help clearly, but nearly the whole gain comes from battles since 1789.

## Does the order depend on our choices?

Agreement is the rank correlation with the main order in the largest network; 1 means the same order.

| Changed setting | Battles | Commanders compared | Agreement |
|---|---:|---:|---:|
| v7's assumptions about how much commanders and nations differ | 995 | 90 | `0.940` |
| Without nations | 995 | 90 | `0.903` |
| Without the battles in which several commanders shared a side | 957 | 77 | `0.982` |
| Without Napoleon's battles | 929 | 83 | `0.994` |

**Army sizes, tested later.** The model takes Bodart's troop numbers as exact. A [later test](bodart-army-sizes-v1.md) gave all battles other sizes, which differ from his as much as another book's do. The ratings hardly change, and the order changes less than with v7's assumptions. But troop numbers then count for much less.

## How decisive the victories were

In 900 battles each side had one commander and Bodart gives both sides' losses. A second model grades these results by the losses as well as the winner, from -1 for a crushing defeat to +1 for a crushing victory. It keeps v5's method: troop numbers and commander, without nations. Predicting other years, its typical error (RMSE) is `0.6623`, against `0.7241` from troop numbers alone. The table and explorer show its ranks beside the main ones.

## Limits

- **Nation and commander cannot be fully separated.** A commander's results also move his nation's estimate, most of all where he led a large share of its battles: Ibrahim Pasha of Egypt (Egypt, 4 of 6 battles); Oliver Cromwell (English Parliament, 4 of 6 battles); La Rochejaquelein (Vendée, 6 of 15 battles). Some of what such men did is counted as their nation's.
- An estimate also holds the army, subordinates and opponents that stayed with a commander. It is not a measure of skill or a causal effect.
- Beforehand, every spread from 0 to 2 was taken to be equally likely. The ranges for nations and for commanders end close to this limit, so the true spreads could be larger. A check after the fit with a limit of 4 stretched the estimates by about 10% and left the order almost unchanged ([log](../docs/research-log.md#bodart-ratings-v8-every-usable-battle-of-the-book-2026-12-22)).
- Several commanders on one side get equal shares of the result, because Bodart does not say who did what.
- **Bodart's totals are used, not the troops that fought.** Where he prints both, the larger side can change.
- Bodart lists only battles he judged important, and he is the only source.

## Provenance

- Design: [`docs/bodart-ratings-v8.md`](../docs/bodart-ratings-v8.md)
- Battle list and ledger: [`data/bodart/ratings-v8/cohort.json`](../data/bodart/ratings-v8/cohort.json), built from [`data/bodart/ratings-v7/cohort.json`](../data/bodart/ratings-v7/cohort.json), [`data/bodart/final-test-v1/battles.json`](../data/bodart/final-test-v1/battles.json) and [`data/bodart/ratings-v8/page-readings.json`](../data/bodart/ratings-v8/page-readings.json); reading names: [`data/bodart/ratings-v8/names.json`](../data/bodart/ratings-v8/names.json)
- All ranked commanders: [`artifacts/bodart-ratings-v8.csv`](../artifacts/bodart-ratings-v8.csv); full run, with the saved draws: [`artifacts/bodart-ratings-v8.json`](../artifacts/bodart-ratings-v8.json)
- Base Git commit before the fit: `30082501a28115b67bd0490e768631518dd3d486`

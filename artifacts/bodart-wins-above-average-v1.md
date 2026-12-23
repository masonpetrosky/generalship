# Wins above an average commander

**Napoleon comes first: he was worth about 21 wins more than an average commander in his 66 battles** (95% range 12 to 29). He won 56 of them. With an average commander in his place, the model expects 34. Under other assumptions he was worth 15 or 31 wins more.

**The ratings keep their worth in years they were not estimated from.** Rated only by his other years, each commander should win more battles than an average one, or fewer if he is below average. Over 502 battles these differences should add up to 63 wins, and they came to 55. This holds for commanders above average. Those below did better than promised, so the list shows who stood out, not who was worse than average.

[Bodart ratings v8](bodart-ratings-v8.md) says how much a commander improves his side's chances. This report turns that into wins. For each of his battles the model gives two chances of winning: with him, and with an average commander in his place. Troops, nations, opponent and fellow commanders stay the same. The differences, added up over his battles, are his **wins above average**. Nothing was fitted anew: v8's own chains were repeated, from 995 battles. The [design](../docs/bodart-wins-above-average-v1.md) was fixed before any of these numbers was computed. Primary-verified and exploratory: this is one model's reckoning from one source, not a causal effect and not wins above replacement.

## The list

- **Average commander:** how many of the same battles the model expects an average commander to win. He has a rating of zero, from which the model starts for everyone, and an ordinary year.
- **Wins above average:** what the commander himself adds to that, through his rating and his good or bad years.
- **Rest:** what is left of his real wins. It is luck, and everything the model does not see.

The three add up to the battles he won. The number grows with the number of battles, so it measures a career, as far as Bodart lists it. The rating measures how good a commander looks per battle.

| Rank | 95% range of ranks | Commander | Nation | Battles | Won | Average commander | **Wins above average** (95% range) | Rest | Rank by rating |
|---:|:---:|---|---|---:|---:|---:|---|---:|---:|
| 1 | 1–1 | Napoleon | France | 66 | 56 | 33.7 | **+20.8** (+12.3 to +29.0) | +1.5 | 1 |
| 2 | 2–53 | Frederick the Great | Prussia / Germany | 15 | 12 | 7.8 | **+3.4** (+0.0 to +7.1) | +0.8 | 6 |
| 3 | 2–43 | Wellington | Britain; Allies (nations not named) | 18 | 18 | 13.4 | **+3.3** (+0.2 to +7.9) | +1.3 | 2 |
| 4 | 2–86 | Archduke Karl | Austria / Empire | 22 | 11 | 7.7 | **+2.8** (-1.2 to +7.0) | +0.5 | 24 |
| 5 | 2–58 | Wittgenstein | Russia; Allies (nations not named) | 9 | 6 | 3.1 | **+2.0** (+0.0 to +4.1) | +0.9 | 5 |
| 6 | 2–88 | Moreau | France | 18 | 13 | 10.9 | **+1.8** (-1.8 to +5.0) | +0.4 | 29 |
| 7 | 3–59 | Suvorov | Austria / Empire; Russia | 9 | 9 | 6.3 | **+1.6** (+0.0 to +3.2) | +1.1 | 4 |
| 8 | 3–77 | Gouvion Saint-Cyr | France | 11 | 10 | 7.9 | **+1.4** (-0.6 to +3.2) | +0.7 | 9 |
| 9 | 4–74 | Melas | Austria / Empire | 8 | 7 | 5.0 | **+1.2** (-0.5 to +3.2) | +0.7 | 8 |
| 10 | 4–83 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 9 | 8 | 6.3 | **+1.1** (-0.9 to +3.4) | +0.6 | 16 |
| 11 | 4–82 | Davout | France | 7 | 6 | 4.3 | **+1.1** (-0.8 to +2.8) | +0.6 | 15 |
| 12 | 4–83 | Ferdinand of Brunswick | Britain; Prussia / Germany | 7 | 5 | 3.4 | **+1.0** (-0.9 to +3.1) | +0.5 | 19 |
| 13 | 4–83 | Kutuzov | Russia | 8 | 4 | 2.4 | **+1.0** (-1.0 to +3.1) | +0.5 | 20 |
| 14 | 6–62 | Alvinczy | Austria / Empire | 4 | 2 | 0.4 | **+0.9** (-0.1 to +2.3) | +0.8 | 7 |
| 15 | 5–79 | Hoche | France | 5 | 4 | 2.6 | **+0.8** (-0.7 to +2.3) | +0.6 | 18 |
| 16 | 4–86 | Archduke Johann | Austria / Empire | 6 | 3 | 1.9 | **+0.8** (-1.2 to +2.9) | +0.4 | 30 |
| 17 | 3–89 | Coburg | Austria / Empire; Allies (nations not named) | 13 | 10 | 9.0 | **+0.7** (-2.1 to +3.7) | +0.3 | 39 |
| 18 | 8–73 | Abercromby | Britain | 4 | 4 | 2.8 | **+0.6** (-0.4 to +1.9) | +0.7 | 10 |
| 19 | 11–74 | Hereditary Prince of Orange (1793–1794) | Austria / Empire; Netherlands | 3 | 2 | 0.8 | **+0.5** (-0.4 to +1.5) | +0.7 | 12 |
| 20 | 12–61 | Bianchi | Austria / Empire | 3 | 3 | 1.4 | **+0.5** (-0.1 to +1.5) | +1.1 | 3 |

This is the largest network of commanders linked by battles, with 90 ranked. At its other end stand Masséna (-1.0), Clerfayt (-0.7), Pichegru (-0.7), Jourdan (-0.6), Hotze (-0.6). All 186 ranked commanders are in the [table](../artifacts/bodart-wins-above-average-v1.csv) and the interactive explorer.

**Most numbers are small and uncertain.** 169 of the 186 commanders are within one win of average. The 95% range lies wholly above zero for Napoleon, Wellington and Eugene of Savoy, and wholly below zero for nobody.

**Some places need a word.** Archduke Karl is fourth, although he won only half of his 22 battles. He met Napoleon six times and led Austrian armies, which the model rates below French ones. So it expects only 8 wins from an average commander in his place. Masséna is last with 13 of 24 battles won, because the model expects 14 from an average commander of French troops. His range includes zero, and without nations he is above average. Bianchi, third by rating, is 20th here, because he has only three battles.

### Smaller networks

No battle links these to the list above or to one another, so comparing them would be a guess. [The full ranking](ranking.md) makes this guess and puts all of them into one list.

| Network | Years | Ranked commanders, most wins above average first |
|---:|---|---|
| 2 | 1635–1693 | Condé `+1.7`; Turenne `+1.0`; Charles V of Lorraine `+0.5`; Mercy (1643–1645) `+0.5`; Luxembourg `+0.4`; John III Sobieski `+0.3`; Frederick William of Brandenburg `+0.2`; Torstensson `+0.2`; Banér `+0.1`; Schomberg `+0.0`; William III `-0.1` |
| 3 | 1688–1717 | Eugene of Savoy `+2.8`; Marlborough `+0.6`; Vendôme `+0.5`; Louis William of Baden `+0.4`; Max Emanuel of Bavaria `+0.3`; Guido Starhemberg `+0.3`; Villars `+0.1`; Duke of Burgundy `-0.3`; Villeroi `-0.6` |
| 4 | 1864–1871 | Gablenz `+0.5`; Friedrich Karl of Prussia `+0.5`; Aurelle de Paladines `+0.2`; Steinmetz `+0.1`; Crown Prince Friedrich Wilhelm of Prussia `+0.0`; Bazaine `+0.0`; William I of Prussia `+0.0`; Steinmann `-0.3` |
| 5 | 1862–1865 | Ulysses S. Grant `+1.8`; Robert E. Lee `+1.4`; George B. McClellan `+0.3`; Joseph E. Johnston `+0.3`; William T. Sherman `+0.3`; Rosecrans `+0.2`; Braxton Bragg `+0.1`; John Bell Hood `-0.5` |
| 6 | 1828–1849 | Diebitsch `+0.3`; Ibrahim Pasha of Egypt `+0.3`; Paskevich `+0.3`; Skrzynecki `+0.0`; Reschid Pasha (1829–1832) `-0.1` |
| 7 | 1619–1633 | Wallenstein `+0.5`; Tilly `+0.4`; Mansfeld `+0.1`; Gustavus Adolphus `+0.1`; Bucquoy `-0.1`; Christian of Brunswick `-0.2` |
| 8 | 1734–1746 | Königsegg (1734–1738) `+0.2`; Charles Emmanuel of Sardinia `-0.1`; Gages `-0.1` |
| 9 | 1700–1715 | Charles XII of Sweden `+0.3`; Steinau `-0.4` |
| 10 | 1849–1849 | Haynau `+0.7`; Bem `+0.0`; Görgey `+0.0` |
| 11 | 1848–1849 | Radetzky `+0.8`; Charles Albert of Sardinia `-0.4` |
| 12 | 1636–1646 | Harcourt `+0.1`; Leganés `-0.1` |
| 13 | 1709–1734 | Mercy (1709–1734) `-0.2` |
| 14 | 1870–1870 | Ducrot `-0.2` |
| 15 | 1645–1651 | Oliver Cromwell `+0.2` |
| 16 | 1877–1877 | Mukhtar Pasha `+0.6` |
| 17 | 1866–1871 | Goeben `+0.0`; Manteuffel `+0.0`; Faidherbe `-0.1` |
| 18 | 1701–1708 | Lewenhaupt `+0.3`; Sheremetev `-0.1`; Schlippenbach `-0.4` |
| 19 | 1794–1814 | Augereau `+0.0`; La Unión `-0.4` |
| 20 | 1634–1638 | Bernard of Saxe-Weimar `-0.1` |
| 22 | 1877–1877 | Osman Pasha (1877) `+0.9` |
| 23 | 1793–1793 | Ricardos `+1.0`; Daoust `-0.4` |
| 24 | 1899–1900 | Methuen `+0.4`; Cronje `+0.2`; De la Rey `-0.2` |
| 25 | 1792–1794 | Kościuszko `+0.4` |
| 26 | 1635–1638 | Rohan (1635) `+0.3`; Serbelloni `+0.1` |
| 27 | 1704–1708 | Heister `+0.5`; Rákóczi (1704–1708) `-0.2` |
| 28 | 1775–1777 | William Howe `+0.3`; George Washington `+0.1` |
| 29 | 1860–1866 | Garibaldi `+0.0` |
| 33 | 1793–1793 | d'Elbée `-0.5` |
| 34 | 1850–1850 | Willisen `-0.7` |
| 35 | 1761–1770 | Rumyantsev `-0.1` |
| 36 | 1904–1904 | Kuroki `+0.0` |
| 38 | 1877–1878 | Radetzki (Russian) `+0.3`; Suleiman Pasha (1877) `-0.6` |
| 50 | 1812–1812 | Lambert `+0.3` |
| 59 | 1904–1905 | Oyama `+0.1`; Kuropatkin `+0.0` |
| 64 | 1810–1810 | Kuschanz Ali `+0.1` |

## Do the wins hold up in other years?

The winners of some years were hidden from the model, and each commander was rated by his other years only, if these had at least three of his battles. For every hidden battle the model then promises a difference: his chance minus that of an average commander in his place. What came is his result, 1 or 0, minus the same chance of an average commander. If the ratings are worth what they promise, one win comes for each one promised. If they are worth nothing, none does.

| Winners hidden | Battles | Commanders | Promised | Came | Came for each promised (95% interval) |
|---|---:|---:|---:|---:|---|
| other years | 502 | 106 | 63.0 | 54.5 | 0.86 (0.52 to 1.43) |
| other years, without Napoleon's battles | 436 | 104 | 40.7 | 31.0 | 0.76 (0.27 to 1.55) |
| other decades | 341 | 64 | 40.7 | 26.4 | 0.65 (0.27 to 1.56) |
| other decades, without Napoleon's battles | 275 | 62 | 24.5 | 10.8 | 0.44 (-0.37 to 1.71) |

The first line, split by how a commander's other years rate him, in wins more or fewer than with average commanders in the same places:

| Rated by his other years | Cases | Promised | Came |
|---|---:|---:|---:|
| above average | 503 | +56.6 | +71.9 |
| below average | 167 | -6.4 | +17.4 |

Intervals come from resampling whole decades. These battles were known when the model was chosen, so this is no fresh evidence.

### Why men below average did better than promised

This part was worked out after the run. A commander who loses a battle is often not given another. In 430 battles only one side's commander fought again in a later year, and that side had won 337 of them (78%). So a battle known from later years hints that he won the hidden one. In 281 cases of the first line a commander counts only because of such battles. There +14.1 wins were promised, and +45.0 came.

The next table keeps only the cases in which the model knew at least three of his battles from earlier years:

| Winners hidden | Battles | Commanders | Promised | Came | Came for each promised (95% interval) |
|---|---:|---:|---:|---:|---|
| other years | 299 | 88 | 42.7 | 37.9 | 0.89 (0.57 to 1.22) |
| other years, without Napoleon's battles | 245 | 83 | 24.6 | 17.5 | 0.71 (0.19 to 1.26) |
| other decades | 174 | 44 | 24.4 | 18.4 | 0.76 (0.28 to 1.68) |
| other decades, without Napoleon's battles | 129 | 41 | 12.6 | 6.7 | 0.53 (-0.20 to 1.79) |

The first line, split by how a commander's other years rate him, in wins more or fewer than with average commanders in the same places:

| Rated by his other years | Cases | Promised | Came |
|---|---:|---:|---:|
| above average | 306 | +39.4 | +41.1 |
| below average | 83 | -3.4 | +3.2 |

The answer stays the same: the ratings are worth something for commanders above average, while those below again did no worse than average ones. For other decades without Napoleon's battles, both checks leave open whether the ratings are worth anything.

### The same hint in v8's tests

v8 was tested on hidden years and decades too, and there the hint helps commander names. The table shows by how much names change the log loss per battle. A minus sign is a gain.

| Battles predicted | All | Only one side's commander is known to have fought again | Both or neither: no hint |
|---|---|---|---|
| other years | `-0.0357` (-0.0617 to -0.0152), 995 battles | `-0.0556` (-0.0767 to -0.0286), 430 battles | `-0.0206` (-0.0524 to +0.0043), 565 battles |
| other decades | `-0.0198` (-0.0317 to -0.0047), 995 battles | `-0.0407` (-0.0676 to -0.0055), 275 battles | `-0.0119` (-0.0262 to +0.0058), 720 battles |
| the battles never seen before | `-0.0904` (-0.1410 to -0.0070), 107 battles | `-0.0796` (-0.1354 to -0.0089), 27 battles | `-0.0940` (-0.1540 to +0.0154), 80 battles |

Without the hint the gain in other years and decades is smaller, and its interval includes zero. In the one test on battles never seen before the gain is as large without the hint, but 80 battles are too few to settle it alone. The checks of earlier versions on hidden years and decades have the same weakness. A [later test](bodart-forward-test-v1.md) predicts every battle from earlier years only, so it has no such hint, and there commander names help clearly.

## Does it depend on our choices?

v8's report has two other views. Without nations, a strong army's record goes to its commanders. v7's assumptions pull every commander harder toward the average.

| Commander | v8 | Without nations | v7's assumptions |
|---|---:|---:|---:|
| Napoleon | +20.8 | +30.6 | +14.9 |
| Frederick the Great | +3.4 | +4.8 | +1.0 |
| Wellington | +3.3 | +8.2 | +2.9 |
| Archduke Karl | +2.8 | +3.6 | +1.2 |
| Wittgenstein | +2.0 | +3.0 | +0.9 |
| Moreau | +1.8 | +3.9 | +0.9 |
| Suvorov | +1.6 | +3.2 | +0.9 |
| Gouvion Saint-Cyr | +1.4 | +3.3 | +0.8 |
| Melas | +1.2 | +1.7 | +0.5 |
| Schwarzenberg | +1.1 | +3.0 | +0.6 |
| Agreement of the whole order | 1 | 0.784 | 0.894 |

## Can the numbers be trusted if the model is right?

The method was tried on 36 worlds like v8's with invented winners, where the true number is known. The 95% range held it in 95% of 6,696 cases. The true numbers were 1.3 wins from average and the estimates 0.7 wins from the truth (both as a root mean square). So most numbers are rough, and so is the order (rank correlation with the true one `0.63`). The plain difference between a commander's wins and those of an average one would do worse: it missed by 0.8, because it takes luck for merit. The chains are long enough: a longer run would move no commander's number by much more than 0.07 wins.

## Limits

- **The same troops.** A commander gets no credit for bringing more men to the field, although that was often his work.
- **Every battle counts the same,** whatever its size or consequences. Campaigns and sieges are not counted.
- **Only battles in the list count.** A commander whom Bodart covers thinly has fewer wins to show.
- **Numbers below average are not confirmed.** In hidden years such men did no worse than average.
- **Part of what he did may be counted as his nation's,** most of all where he led a large share of its battles.
- **An average commander is not the average opponent.** Those who fought often are mostly above average, so the numbers do not add up to zero: the 186 ranked commanders together have +66.4.
- Several commanders on one side share its result equally, because Bodart does not say who did what.
- The limits of v8 remain: one source, his choice of battles, and ratings that also hold a good staff, a well-trained army or easy opponents.

## Provenance

- Design: [`docs/bodart-wins-above-average-v1.md`](../docs/bodart-wins-above-average-v1.md)
- Battles and ratings: [`data/bodart/ratings-v8/cohort.json`](../data/bodart/ratings-v8/cohort.json) and [`artifacts/bodart-ratings-v8.json`](../artifacts/bodart-ratings-v8.json); for the part worked out after the run also [`artifacts/bodart-final-test-v1.json`](../artifacts/bodart-final-test-v1.json)
- Invented worlds: [`data/bodart/wins-above-average-v1/simulation.json`](../data/bodart/wins-above-average-v1/simulation.json)
- All ranked commanders: [`artifacts/bodart-wins-above-average-v1.csv`](../artifacts/bodart-wins-above-average-v1.csv); full run, with both chances for every battle: [`artifacts/bodart-wins-above-average-v1.json`](../artifacts/bodart-wins-above-average-v1.json)
- Base Git commit before the run: `43e0b6c1c1918e94ae53e09691ad07cd7154703e`

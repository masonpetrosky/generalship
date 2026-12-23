# How much do the ratings depend on exact army sizes?

**The ratings hardly depend on exact army sizes.** If the armies in all battles differed from Bodart's numbers as much as another book's do, a typical rating would move by 0.13 points. Its own uncertainty, which comes from the small number of battles, is 1.1 points. The order changes less than with v7's assumptions. Napoleon stays first in 40 of 40 lists.

**What troop numbers count for depends on them strongly.** By v8, an army twice as large as the other wins 80% of battles that are otherwise even. With such differences it would be 61%.

[v8](bodart-ratings-v8.md) takes Bodart's army sizes as exact. In 97 of its battles Harbottle's *Dictionary of Battles* (1904) gives both armies too, and the ratio of the armies typically differs 1.28 times. For this test all 995 battles got other sizes, with invented errors that follow these differences. v8's model was fitted anew to 40 such lists. The [design](../docs/bodart-army-sizes-v1.md), with the rules and the sentences above, was fixed before. v8 does not change. Primary-verified and exploratory.

## The result

| Army sizes | A typical rating moves by | in units of its own uncertainty | Agreement of the order with v8's | v8's first ten that stay among the first ten | Napoleon first | What troop numbers count for (95% range) |
|---|---:|---:|---:|---:|---:|---|
| Bodart's sizes, fitted again | — | — | `0.998` | 9.7 | 16 of 16 | 1.95 (1.47 to 2.57) |
| a third of the difference between the books | 0.06 | 0.08 | `0.992` | 9.4 | 40 of 40 | 1.56 (1.05 to 2.20) |
| 0.7 of it: both books equally wrong | 0.10 | 0.14 | `0.978` | 8.9 | 40 of 40 | 1.00 (0.47 to 1.69) |
| **the whole difference** | 0.13 | 0.19 | `0.966` | 8.8 | 40 of 40 | 0.65 (0.01 to 1.35) |

A move is the distance from v8's rating, as a root mean square over the lists. The first number is that of the middle commander. The second takes all commanders together and counts in units of each rating's own uncertainty. Agreement is the rank correlation among the 90 ranked commanders of the largest network; v8's other choices give between `0.903` and `0.994`. An interval that also allows for the whole difference would typically be just as wide as v8's.

With the whole difference, the intervals of Eugene of Savoy, Napoleon, Suvorov and Wellington exclude zero, in v8 only that of Napoleon. The new ones only just do: they end 0.02 to 0.12 from zero. The reason is that less of a victory is then credited to troop numbers.

## The first commanders of v8

| Rank in v8 | Commander | v8 | Rating in 38 of 40 lists | Rank in 38 of 40 lists | Among the first ten | With the sizes of other books |
|---:|---|---:|---|:---:|---:|---|
| 1 | Napoleon | `+2.64` | +2.56 to +3.16 | 1–1 | 40 of 40 | +2.62, rank 1 |
| 2 | Wellington | `+2.10` | +1.92 to +2.46 | 2–4 | 40 of 40 | +2.07, rank 2 |
| 3 | Bianchi | `+1.97` | +1.50 to +2.08 | 4–8 | 40 of 40 | +1.95, rank 3 (none of his battles) |
| 4 | Suvorov | `+1.81` | +1.77 to +2.45 | 2–4 | 40 of 40 | +1.86, rank 4 |
| 5 | Wittgenstein | `+1.61` | +1.24 to +1.73 | 7–15 | 26 of 40 | +1.59, rank 6 (none of his battles) |
| 6 | Frederick the Great | `+1.49` | +1.41 to +1.85 | 5–9 | 40 of 40 | +1.73, rank 5 |
| 7 | Alvinczy | `+1.45` | +1.54 to +2.14 | 4–8 | 40 of 40 | +1.46, rank 7 (none of his battles) |
| 8 | Melas | `+1.32` | +1.58 to +2.24 | 3–7 | 40 of 40 | +1.37, rank 8 |
| 9 | Gouvion Saint-Cyr | `+1.29` | +1.29 to +1.76 | 7–10 | 39 of 40 | +1.29, rank 9 (none of his battles) |
| 10 | Abercromby | `+1.26` | +1.17 to +1.64 | 10–16 | 9 of 40 | +1.25, rank 10 (none of his battles) |
| 11 | Souham | `+1.22` | +1.02 to +1.46 | 11–19 | 0 of 40 | +1.22, rank 11 (none of his battles) |
| 12 | Hereditary Prince of Orange (1793–1794) | `+1.18` | +0.88 to +1.40 | 11–26 | 1 of 40 | +1.19, rank 12 (none of his battles) |
| 13 | Lannes | `+1.12` | +1.00 to +1.31 | 14–21 | 0 of 40 | +1.18, rank 14 |
| 14 | Richepanse | `+1.10` | +1.05 to +1.53 | 11–19 | 1 of 40 | +1.10, rank 16 (none of his battles) |
| 15 | Davout | `+1.10` | +1.01 to +1.54 | 11–18 | 1 of 40 | +1.10, rank 15 (none of his battles) |

By the average over the 40 lists, the first ten are Napoleon, Wellington, Suvorov, Melas, Alvinczy, Bianchi, Schwarzenberg, Frederick the Great, Gouvion Saint-Cyr and Wittgenstein. Schwarzenberg rises from rank 16 to 7. Abercromby falls from 10 to 11.

The lists are the 40 with the whole difference. The last column uses the [real sizes of other books](#the-real-sizes-of-other-books). All 186 ranked commanders are in the [table](../artifacts/bodart-army-sizes-v1.csv).

## Who depends most on exact sizes

| Commander | Network | Battles | His armies against the enemy's, typically | v8 | Average over the lists | Typical move |
|---|---:|---:|---:|---:|---:|---:|
| Schwarzenberg | 1 | 9 | 2.34 | `+1.03` | `+1.77` | 0.77 |
| Melas | 1 | 8 | 2.08 | `+1.32` | `+1.91` | 0.62 |
| Wurmser | 1 | 10 | 1.20 | `+0.49` | `+0.99` | 0.53 |
| Prince Henry of Prussia | 1 | 5 | 1.97 | `+0.63` | `+1.01` | 0.41 |
| Coburg | 1 | 13 | 1.08 | `+0.42` | `+0.82` | 0.41 |
| Blücher | 1 | 11 | 1.42 | `+0.18` | `+0.55` | 0.40 |
| Alvinczy | 1 | 4 | 1.22 | `+1.45` | `+1.81` | 0.39 |
| Hohenlohe (Prussian) | 1 | 4 | 1.91 | `-0.45` | `-0.10` | 0.37 |
| De la Rey | 24 | 3 | 0.20 | `-0.78` | `-1.13` | 0.37 |
| Bennigsen | 1 | 5 | 1.48 | `-0.15` | `+0.20` | 0.37 |

**Worked out after the run:** if troop numbers count for less, a commander with the larger army gets more credit for a victory and less blame for a defeat. In the largest network the ratings of the 28 commanders whose armies were typically more than 1.25 times the enemy's change by +0.24 on average, and those of the 19 with less than 0.8 times by -0.09 (correlation of the change with the size of the armies: 0.76).

## The real sizes of other books

In 125 battles Harbottle or our own [estimates for the Civil War](../docs/strength-estimates.md) give both armies. With these sizes instead of Bodart's, a typical rating moves by 0.07 of its own uncertainty, and the order agrees with v8's to `0.993`. Invented errors in the same 125 battles move it by 0.06 (0.01 to 0.11 in 20 lists). So the real differences change the ratings about as much as invented ones.

These ratings change most:

| Commander | Network | Battles | of them with other sizes | v8 | With the other sizes |
|---|---:|---:|---:|---|---|
| William T. Sherman | 5 | 8 | 7 | `+0.18`, rank 6 | `+0.60`, rank 3 |
| Braxton Bragg | 5 | 4 | 4 | `+0.11`, rank 7 | `+0.45`, rank 5 |
| Laudon | 1 | 4 | 2 | `+0.53`, rank 34 | `+0.23`, rank 45 |
| Frederick the Great | 1 | 15 | 7 | `+1.49`, rank 6 | `+1.73`, rank 5 |
| Sztáray | 1 | 4 | 1 | `+0.23`, rank 43 | `+0.00`, rank 59 |

## How wrong would the sizes of Napoleon's armies have to be?

Napoleon's is the only rating in v8 whose interval excludes zero. Here his armies are larger than Bodart says in all his battles at once, against the same enemies.

| His armies are | Rating (95% interval) | Rank |
|---|---|---:|
| as large as Bodart says | `+2.64` (+1.34 to +3.94) | 1 |
| 1.25 times as large | `+2.38` (+1.04 to +3.72) | 1 |
| 1.5 times as large | `+1.95` (+0.70 to +3.20) | 3 |
| 2 times as large | `+1.47` (+0.26 to +2.69) | 5 |

So he would no longer be first if they were 1.5 times as large, but his interval would exclude zero even at 2 times.

## What troop numbers count for

The whole difference lowers their slope from 1.97 to 0.65. Part of this comes from the lean against the winners, which is itself uncertain. Without it the slope would be about 1.18.

Bodart's own numbers have errors too, and this test does not take them out. Random ones hide a part of what troop numbers count for, so it could be more than v8 says. If his numbers make the winners look stronger than they were, it could be less.

## How far other sources differ from Bodart

| | Harbottle (1904) | Our own estimates for the Civil War |
|---|---:|---:|
| Battles of v8 with both sizes | 97 | 34 |
| The ratio of the armies typically differs | 1.28 times | 1.23 times |
| In one battle of ten it differs at least | 2.70 times | 2.12 times |
| Spread of the difference, as a logarithm | 0.52 | 0.48 |
| The winner's army against the loser's, compared with Bodart | 0.89 times (95% range 0.81 to 0.99) | 0.91 times (95% range 0.78 to 1.07) |
| Bodart's own error, if the two err independently | 0.18 (95% range 0.00 to 0.33) | 0.27 (95% range 0.00 to 0.46) |
| The other's own error | 0.48 (95% range 0.39 to 0.56) | 0.40 (95% range 0.20 to 0.56) |

In 6 of the 34 Civil War battles our estimate also uses Bodart's own number, so there it differs a little less than another book would. Errors that two sources took from the same older book do not show at all.

## What the test could show

The test was tried on 22 lists of winners invented by v8's rules before the design was fixed. There the true ratings are known. The table gives middle values, and for the last three columns the lowest and highest.

| Army sizes | Distance of a rating from the true one | True ratings within the 95% interval | Agreement with the true order | A rating moves, in units of its own uncertainty | Agreement with the order for exact sizes | Slope for troop numbers, against exact sizes |
|---|---:|---:|---:|---|---|---|
| exact | 1.15 | 95% | 0.53 | — | — | — |
| a third of the difference | 1.16 | 95% | 0.52 | 0.07 (0.00 to 0.18) | 0.99 (0.96 to 1.00) | 0.82 (0.64 to 1.00) |
| 0.7 of it | 1.16 | 94% | 0.52 | 0.12 (0.04 to 0.31) | 0.98 (0.96 to 0.99) | 0.59 (0.25 to 0.80) |
| the whole difference | 1.16 | 93% | 0.52 | 0.16 (0.08 to 0.27) | 0.97 (0.94 to 0.98) | 0.36 (0.01 to 0.68) |
| the same, all one-sided errors with the commanders | 1.17 | 94% | 0.53 | 0.17 (0.07 to 0.26) | 0.96 (0.94 to 0.98) | 0.31 (-0.06 to 0.60) |

## Limits

- The invented errors come on top of Bodart's own. The test shows how strongly the ratings react to errors of this size, not what they would be with exact sizes.
- Errors that all books share do not show, and nobody knows which book is right.
- Harbottle's 97 battles are a selection, probably of better known ones. Sizes in the others may be less certain.
- Only the ratio of the armies changes. Whether the men counted were present, available or engaged is a question of its own.
- [Wins above average](bodart-wins-above-average-v1.md) also rest on what troop numbers count for. How they would change was not tested.
- The [limits of v8](bodart-ratings-v8.md#limits) remain.

## Provenance

- Design: [`docs/bodart-army-sizes-v1.md`](../docs/bodart-army-sizes-v1.md)
- Battles and ratings: [`data/bodart/ratings-v8/cohort.json`](../data/bodart/ratings-v8/cohort.json), [`artifacts/bodart-ratings-v8.json`](../artifacts/bodart-ratings-v8.json)
- Other sizes: [`data/harbottle/v1/battles.json`](../data/harbottle/v1/battles.json), [`data/estimates/side-strength-v3.json`](../data/estimates/side-strength-v3.json)
- Measured differences and invented worlds: [`data/bodart/army-sizes-v1/simulation.json`](../data/bodart/army-sizes-v1/simulation.json)
- Every commander: [`artifacts/bodart-army-sizes-v1.csv`](../artifacts/bodart-army-sizes-v1.csv); full run: [`artifacts/bodart-army-sizes-v1.json`](../artifacts/bodart-army-sizes-v1.json)
- Base Git commit before the run: `121c357054df43ea390c20862eb209a3e08817dd`

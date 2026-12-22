# How much do the ratings depend on exact army sizes? (`bodart-army-sizes-v1`): fixed design

**Status:** fixed design, committed before the ratings were fitted to any list with other army sizes.

## 1. Questions

[v8](bodart-ratings-v8.md) takes Bodart's army sizes as exact. The [comparison with
Harbottle](../artifacts/harbottle-check-v1.md#how-far-the-two-books-agree) showed that another book often gives other sizes
for the same battle. On 2026-12-22 the owner chose to test how much this matters.

1. How far would the ratings move if army sizes were as uncertain as the difference between two books?
2. Would the order of the commanders hold?
3. Would troop numbers still count for as much?

v8 does not change. Its report will say what came out, whatever it is.

## 2. How far other sources differ from Bodart

v8 uses the size of the armies only as their ratio. Two comparisons show how uncertain it is: Harbottle's *Dictionary of
Battles* (1904), and the project's own [estimates for the Civil War](strength-estimates.md), which draw on 393 other sources.

| | Harbottle (1904) | Our own estimates for the Civil War |
|---|---:|---:|
| Battles of v8 with both sizes | 97 | 34 |
| The ratio of the armies typically differs | 1.28 times | 1.23 times |
| In one battle of ten it differs at least | 2.70 times | 2.12 times |
| Spread of the difference, as a logarithm | 0.52 | 0.48 |
| The winner's army against the loser's, compared with Bodart | 0.89 times (95% range 0.81 to 0.99) | 0.91 times (95% range 0.78 to 1.07) |
| Bodart's own error, if the two err independently | 0.18 (95% range 0.00 to 0.33) | 0.27 (95% range 0.00 to 0.46) |
| The other's own error | 0.48 (95% range 0.39 to 0.56) | 0.40 (95% range 0.20 to 0.56) |

- **The two comparisons agree.** The Civil War estimates come from many cited sources and not from one dictionary, and yet
  they differ from Bodart about as much. So such differences are not peculiar to Harbottle.
- **It is not known who is wrong.** If two sources err independently, what one of them varies beyond what both share is its
  own error. By this reckoning Bodart errs less than the other source, but the ranges are wide. Errors that both took from
  the same older book do not show.
- **In both, the winner's army is smaller than in Bodart,** on average. In the Civil War this could be chance.
- **Some errors lean to one side.** Compared with Bodart, Harbottle makes British (0.78 times, 24 battles) and Prussian
  armies (0.77, 16) smaller against their enemies, and Russian (1.49, 10) and Ottoman ones (1.41, 11) larger. Such errors do
  not average out over a commander's battles.

The differences were therefore split into a part for each nation (spread 0.18), one for each commander (0.09) and one for the
battle alone (0.44), and a lean of 0.09 ± 0.05 against the winner. This was done by restricted maximum likelihood on
Harbottle's 97 battles. All these numbers are natural logarithms of the ratio: 0.1 is about 10%. How the one-sided part
splits between nations and commanders is uncertain (section 5).

## 3. Method

**Other lists.** The 995 battles of v8 are kept, with their winners, commanders, nations and years. Only the ratio of the
armies changes, by invented errors. Their sizes follow the differences measured in Harbottle's 97 battles, large ones
included. They lean to one side for nations, commanders and winners as much as measured. How strongly they lean against the
winner differs from list to list, as far as the measured lean is uncertain. There are 40 sets of errors, each used at three
sizes:

| Errors | Spread | What it stands for |
|---|---:|---|
| a third of the difference | 0.17 | Bodart's own error by the comparison with Harbottle, if both err independently |
| 0.7 of it | 0.36 | Bodart's own error if both books are equally wrong |
| **the whole difference** | 0.52 | what the ratings would look like from a book that differs from Bodart as much as Harbottle does |

The whole difference decides, because it is what the owner asked for. The other two show what is more likely to be Bodart's
own error.

**Fits.** v8's model is fitted to each list, unchanged, with its own sampler. It estimates everything anew: ratings, nations,
the spreads, and what troop numbers count for. Each list gets one chain of 400 steps, 100 of them dropped. It starts from the
spreads v8 found. At every step a rating counts with the middle of its distribution instead of one random draw, which makes a
short chain steady enough. 16 fits to the unchanged list show how much noise remains, and it is taken out of all moves.

**Other fits.**

- **Real sizes from other books:** the 125 battles for which Harbottle or the Civil War estimates give both armies get these
  sizes. (6 have both; there the Civil War estimates count.) 16 fits.
- **The same battles with invented errors:** 20 lists in which only these 125 battles change. They show whether the invented
  errors move the ratings about as much as the real differences do.
- **Napoleon:** v8's only rating whose interval excludes zero. His armies are made 1.25, 1.5 and 2 times as large as Bodart
  says, in all his battles at once, against the same enemies. 4 fits each.

## 4. The rules

A rating's **move** is its distance from v8's rating, as a root mean square over the 40 lists. It is counted in units of the
rating's own uncertainty in v8, which comes from the small number of battles. All rules use the whole difference.

**Question 1.** The report opens with one of these sentences, by the root mean square of all moves:

| Moves, in units of the ratings' own uncertainty | The report says |
|---|---|
| up to 1/3 | The ratings hardly depend on exact army sizes. |
| up to 2/3 | The ratings depend somewhat on exact army sizes. |
| more | The ratings depend strongly on exact army sizes. |

At a third, an interval that also allows for the sizes would be 5% wider, at two thirds 20%.

**Question 2.** The order is that of the 90 ranked commanders in the largest network. Its agreement with v8's order is a rank
correlation, the middle one of the 40 lists. It is compared with v8's [other
choices](../artifacts/bodart-ratings-v8.md#does-the-order-depend-on-our-choices), of which v7's assumptions changed the order
to `0.940` and leaving out nations to `0.903`:

| Agreement with v8's order | The report says |
|---|---|
| at least `0.940` | The order changes less than with v7's assumptions. |
| at least `0.903` | The order changes about as much as with the other choices that were tried for v8. |
| less | The order changes more than with any other choice that was tried for v8. |

**Question 3.** The slope says how much the log-odds rise with the logarithm of the ratio. The rule takes the middle value of
all saved draws, divided by v8's:

| The slope, as a share of v8's | The report says |
|---|---|
| at least 0.9 | What troop numbers count for hardly depends on them. |
| at least 2/3 | What troop numbers count for depends on them somewhat. |
| less | What troop numbers count for depends on them strongly. |

## 5. What the test can show

Before this design was fixed, the test was tried on 22 invented worlds. In each of them v8's rules are right and Bodart's
sizes are exact. Every rating, every nation's strength and every winner is invented anew, so the true ratings are known. Each
world was rated with exact sizes and with errors. The table gives middle values, and for the last three columns the lowest
and highest:

| Army sizes | Distance of a rating from the true one | True ratings within the 95% interval | Agreement with the true order | A rating moves, in units of its own uncertainty | Agreement with the order for exact sizes | Slope for troop numbers, against exact sizes |
|---|---:|---:|---:|---|---|---|
| exact | 1.15 | 95% | 0.53 | — | — | — |
| a third of the difference | 1.16 | 95% | 0.52 | 0.07 (0.00 to 0.18) | 0.99 (0.96 to 1.00) | 0.82 (0.64 to 1.00) |
| 0.7 of it | 1.16 | 94% | 0.52 | 0.12 (0.04 to 0.31) | 0.98 (0.96 to 0.99) | 0.59 (0.25 to 0.80) |
| the whole difference | 1.16 | 93% | 0.52 | 0.16 (0.08 to 0.27) | 0.97 (0.94 to 0.98) | 0.36 (0.01 to 0.68) |
| the same, all one-sided errors with the commanders | 1.17 | 94% | 0.53 | 0.17 (0.07 to 0.26) | 0.96 (0.94 to 0.98) | 0.31 (-0.06 to 0.60) |

- **Wrong sizes hardly make the ratings worse.** With the whole difference they lie about as far from the true ones as with
  exact sizes, and the 95% intervals hold the true rating about as often. The small number of battles matters far more.
- **They hide much of what troop numbers count for.** The slope falls to about 0.4 of its value. That is to be expected:
  errors in a measured quantity always hide a part of its influence.
- **If v8 is right, all three answers are almost certain in advance.** For question 1 the report would have said "hardly" in
  22 of 22 worlds, for question 2 "less than with v7's assumptions" in 22, and for question 3 "strongly" in 21 and
  "somewhat" in 1. Open is whether the same holds for Bodart's real winners, for which commanders it holds least, and what
  the real sizes of other books change.
- **How the one-sided part splits matters little.** If all of it falls on the commanders and none on nations, a rating moves
  by 0.17 of its uncertainty instead of 0.16.
- **Short chains are steady enough.** Fitted again to the same list, a rating typically varies by 0.04 of its uncertainty. On
  Bodart's unchanged list the average of 11 short chains differs from v8's ratings by 0.03 of the uncertainty, and the order
  agrees to `0.9996`.

## 6. What the report gives

- **The result** by these rules, for all three sizes of errors.
- **The first 15 commanders of v8** and where they stand in the lists with other sizes.
- **Who depends most on exact sizes.**
- **The real sizes of other books,** against invented errors in the same battles.
- **How wrong the sizes of Napoleon's armies would have to be** before his rating is no longer clearly above average.

All 186 ranked commanders are in the table.

## 7. What was already seen

- v8's ratings, and all comparisons of section 2.
- Harbottle's sizes for single battles of well-known commanders, from the check of his book.
- The ratings had not been fitted to any list with other sizes when this design was pushed. Everything in section 5 used
  invented winners, except the fits to Bodart's unchanged list, which only repeat v8.

## 8. Limits

- **The invented errors come on top of Bodart's own.** The test shows how strongly the ratings react to errors of this size.
  It does not show what they would be with exact sizes.
- **Harbottle's 97 battles are a selection,** probably of better known ones. Sizes in the other battles may be less certain.
- **Errors common to all books do not show.** For ancient or legendary numbers this would matter most, but v8 begins in 1619.
- **Only the ratio changes.** Whether the armies counted were present, available or engaged is a question of its own.
- **The project's Napoleonic dossiers** hold strengths from other sources for 189 battles of v8. They are written as text,
  often for one side or a part of an army, and were not used.
- The limits of [v8](bodart-ratings-v8.md#8-limits) remain.
- The work is primary-verified.

## 9. Files

`data/bodart/army-sizes-v1/simulation.json` holds the measured differences, the pattern of the errors and the invented
worlds. The code is `generalship/bodart_army_sizes.py`: `--prepare` repeats the measurement and the trial, `--run` makes the
single run, and the default action checks it.

# Wins above an average commander (`bodart-wins-above-average-v1`): fixed design

**Status:** fixed design, committed before any of these numbers was computed for a real commander.

## 1. Questions

[v8](bodart-ratings-v8.md) rates commanders by how much they improve their side's chances of winning, in log-odds.
It does not say what that was worth over the battles a commander fought. On 2026-12-22 the owner chose to turn the
ratings into wins above an average commander, the WAR-style number this project set out to find.

1. How many more wins was each commander worth in his battles than an average commander in his place?
2. Do the ratings keep that worth in years they were not estimated from?

Nothing is fitted anew, and v8 does not change. v8 saved its ratings but not the chances in each battle. Its chains
of random draws are therefore repeated from their seeds and watched. Every repeated chain must give exactly the
numbers that v8 saved, or the run stops.

## 2. What is counted

For each battle of a ranked commander, the model gives two chances that his side wins:

- **with him:** with everything the model knows about the battle;
- **with an average commander in his place:** the same without his own part of the log-odds, which is his lasting
  rating and his good or bad year. An average commander has a rating of zero, from which the model starts for
  everyone, and an ordinary year.

Troops, nations and their strength at the time, the opponent and fellow commanders stay the same. The difference
between the two chances, added up over his battles, is his number of **wins above average**. It is worked out at
every step of the chains. The report gives the mean of all 20,000 steps kept, and a 95% range from 1,000 saved ones.
These chances are the model's reckoning. Nobody knows what would really have happened.

A commander's real wins then have three parts:

| Part | Meaning |
|---|---|
| Average commander | the wins an average commander should have in the same battles |
| Wins above average | what the commander himself adds |
| Rest | what is left: luck, and everything the model does not see |

**Shared commands.** As in v8, a side under several commanders counts as their average. One of two commanders holds
half of it, and only his half is replaced. The battle counts as one battle in each man's record.

**Few battles.** As in v8, only commanders with at least 3 battles get a number. The model pulls short records
toward the average, so three victories do not count as three wins.

**Order.** Commanders are ranked only within their network. The report also gives the places between which each
stands in 95% of the saved draws.

**Why not simply count his wins beyond those of an average commander?** That is wins above average plus the rest, so
it takes luck for merit. In invented worlds it was further from the truth (section 4). The report shows all three parts.

**Why good and bad years count.** v8 ranks only the lasting part, because it asks what a commander shows year after
year. Here the question is what he was worth in the battles he fought. The battles also say little about how much of
a record is lasting. Both definitions were compared in 20 invented worlds like v8's, before this design was fixed.
Without the years, the numbers were too small: 1.09 true wins came for each estimated one, against 1.04 with them.

**Not WAR.** Wins above *replacement* would need to know who would really have taken over. The
[methodology](methodology.md#research-question-and-units) keeps that name for a number that settles this.

## 3. The check on hidden years

v8 also has chains that were not told the winners of one of 20 groups of years, or of one decade. They are repeated
too. A commander's hidden battle counts if at least 3 of his battles lie in the other years. Nothing is known of his
form in a hidden year, so here only his rating is replaced.

- **Promised:** his chance minus the chance of an average commander in his place.
- **Came:** his result, 1 or 0, minus the same chance of an average commander.

If his rating is below average, both count the other way round. Both are added up over all these battles. The report
gives how many wins came for each one promised, with a 95% interval from resampling whole decades 2,000 times. If the
ratings are worth what they promise, the ratio is about 1. If they are worth nothing, it is about 0.

The second paragraph of the report follows from the ratio for other years, over all battles:

| 95% interval of the ratio | The report says |
|---|---|
| above 0, with 1 inside | The ratings keep their worth in years they were not estimated from. |
| above 0 and below 1 | In years they were not estimated from, the ratings are worth something, but less than they promise. |
| above 1 | In years they were not estimated from, the ratings are worth even more than they promise. |
| reaches 0 | Whether the ratings are worth anything in years they were not estimated from is not certain. |

The ratios for other decades and without Napoleon's battles are reported and decide nothing.

## 4. The method tried on invented winners

54 worlds were invented on v8's battle list, with its real names, nations, years and troop numbers but invented
winners. Each commander's true number is known there. In 36 worlds the spreads, slope and half-life are one saved draw
of v8 each. In 18 others they are drawn from what the model takes to be equally likely beforehand, and the slope from
0.5 to 2. The chains were shorter than the real ones: 500 steps, the first 100 dropped. Doubling them in ten worlds had
changed nothing.

| | 36 worlds like v8's | 18 other worlds |
|---|---:|---:|
| 95% range held the true number | 95% | 94% |
| Typical true number, in wins above or below average | `1.31` | `1.29` |
| Typical error of the estimate, in wins | `0.74` | `0.77` |
| Typical error of the plain difference in wins | `0.84` | `0.89` |
| True wins for each estimated one | `1.05` | `0.99` |
| Rank correlation with the true order, largest network (median) | `0.63` | `0.63` |

"Typical" is the root mean square over all commanders and worlds.

**What this means.** The ranges hold about what they promise. Most single numbers are rough, because the typical error
is more than half of the typical true number, and the order is found only roughly. Of the 186 commanders, 131 have only
three to five battles.

## 5. What the report gives

- **The list:** the first 20 of the largest network, the names at its other end, and one line for each smaller network.
  All 186 commanders are in the table and the interactive explorer.
- **The check on hidden years.**
- **Other choices:** the numbers in two other fits of v8, without nations and with v7's assumptions about how much
  commanders and nations differ.
- **Precision:** the standard error of each number, from the differences between the 8 chains. If it is above 0.1 wins
  for any commander, the report says that the chains are too short.

It opens with the commander who comes first in the largest network, his range and his three parts.

## 6. What was already seen

- v8's ratings, and how well the same hidden-year chains predict. Commander names lower the log loss for other years,
  so the direction of the check in section 3 is no surprise. Its size is new.
- No chance of a real battle with an average commander in someone's place, and no sum of such chances, had been
  computed when this design was pushed. All trials used invented winners.

## 7. Limits

- **The same troops.** A commander who brought more men to the field gets no credit for it, although that was often
  his work.
- **Every battle counts the same,** whatever its size or consequences. Campaigns, marches and sieges are not counted.
- **Only battles in the list count.** A commander whom Bodart covers thinly has fewer wins to show.
- **Part of what a commander did may count as his nation's.** The fit without nations shows the other extreme.
- **An average commander is not the average opponent.** Those who fought often are mostly above average. The numbers
  therefore need not add up to zero.
- The limits of [v8](bodart-ratings-v8.md#8-limits) remain. The numbers also hold a good staff, a well-trained army or
  easy opponents. They do not measure skill, and nothing here is a causal effect.
- The work is primary-verified.

## 8. Files

`data/bodart/wins-above-average-v1/simulation.json` holds the invented worlds. The code is
`generalship/bodart_wins_above_average.py`: `--prepare` repeats the trial, `--run` makes the single run, and the
default action checks it.

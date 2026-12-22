# May a nation's rating change over time? (`bodart-nation-drift-v1`): fixed design

**Status:** fixed design, committed before this model was fitted to any real winner.

## 1. Question

[v7](bodart-ratings-v7.md) gives each nation one rating for 1619–1905. Its largest misses across decades
come from one war: in 1877–78 the Ottomans won 9 of 23 battles against Russia, but going by their other
decades v7 gave them a 12% chance on average. A commander is judged against his nation's rating, so if
that rating is wrong for his time, his own is too.

This experiment asks whether a nation's rating should be allowed to change over time, and what that would
do to the commanders. It does not change v7. If drift is supported, the next version of the ratings
should use it.

An [earlier test](bodart-nation-era-v1.md) gave each nation a separate deviation in four fixed eras and
found no clear gain. Only 104 of its 611 battles were from after 1815; in v7's list it is 211 of 888.
Fixed eras also put a hard break between 1790 and 1791 and none between 1700 and 1790. Here the change is
gradual.

## 2. Model

v7's model and priors, with one change. A nation has a rating for every decade in which it fought. Each of
them has v7's prior (mean 0, SD 1.0). Two ratings of one nation are correlated, and the correlation
halves with every 200 years between them: it is 0.97 between neighbouring decades and 0.71 after a
century. A rating therefore typically moves by about 0.26 in a decade and 0.77 in a century. v7 is the
case in which the correlation never falls.

**Why 200 years.** Half-lives of 50, 100 and 200 years were compared on invented winners. The table gives
the average change in log loss against v7, over 48 draws from each kind of world. A half-life of 200 years
costs least where nations never change and gains nearly as much as the others where they do.

| Invented world | Decades: 50 | 100 | 200 | Years: 50 | 100 | 200 |
|---|---:|---:|---:|---:|---:|---:|
| v7 is right, nations never change | `+0.0124` | `+0.0077` | `+0.0044` | `+0.0106` | `+0.0065` | `+0.0036` |
| nations never change, commanders differ twice as much | `+0.0088` | `+0.0058` | `+0.0033` | `+0.0102` | `+0.0065` | `+0.0036` |
| drift, half-life 50 years | `-0.0342` | `-0.0327` | `-0.0297` | `-0.0357` | `-0.0343` | `-0.0311` |
| drift, half-life 100 years | `-0.0152` | `-0.0162` | `-0.0158` | `-0.0152` | `-0.0160` | `-0.0154` |
| drift, half-life 200 years | `-0.0042` | `-0.0066` | `-0.0076` | `-0.0047` | `-0.0071` | `-0.0081` |
| a quarter of the variance drifts, half-life 100 | `+0.0061` | `+0.0018` | `-0.0007` | `+0.0040` | `+0.0003` | `-0.0018` |

## 3. Battles

v7's list as it is: 888 battles. There is no new source, and nothing is taken from the 52 entries of
1814–1815 reserved for the final test.

## 4. Tests

**Does drift predict better?** Each battle is predicted from other decades, and again from other years, by
v7 and by the same model with drift. The measure is the change in log loss per battle.

**Is that more than chance?** 999 worlds were invented in which v7 is right and nations never change. In
each, the ratings are drawn from v7's estimates and their uncertainty, the winners are drawn from the
resulting chances, and the same comparison is made. Drift passes if it lowers the loss, and by more than
in at least 95% of these worlds. The real change must therefore be below `-0.0039` for other decades
and below `-0.0037` for other years.

**How strong is the test?** The same comparison was made in worlds where nations do change. How often it
passes:

| Invented world | Other decades | Other years | Both |
|---|---:|---:|---:|
| v7 is right, nations never change | 5% | 5% | 1% |
| nations never change, commanders differ twice as much | 8% | 5% | 4% |
| drift, half-life 50 years | 91% | 97% | 90% |
| drift, half-life 100 years | 85% | 92% | 83% |
| drift, half-life 200 years | 63% | 71% | 59% |
| a quarter of the variance drifts, half-life 100 | 33% | 30% | 24% |

The second row checks what a pass would mean. A commander's battles fall within a few years, so if
commanders differ more than v7 assumes, their results can look like a nation that changes.
In these worlds both tests pass in only 4% of the draws, so this alone would be an unlikely reason for a pass.

**Does it rest on the war that prompted it?** The comparison is repeated without the 23 battles of
1877–78 between Russia and the Ottomans, which are taken out of the fits as well. Only the direction
counts here.

**Do commander names still help?** v7's two shuffled-name tests are repeated with drifting nations, on the
same 840 battles without Napoleon and with the same 999 shuffles.

## 5. Rules fixed in advance

| Other decades | Other years | Without the war | The report says |
|---|---|---|---|
| pass | pass | both changes stay below zero | supported; the next version should use drift |
| pass | pass | a change is not below zero | mixed; one rating per nation stays |
| only one of the two passes | | any | mixed; one rating per nation stays |
| neither passes | | any | not supported; one rating per nation stays |

The shuffled-name tests are read by v7's rule. They do not affect this verdict.

## 6. Also reported, deciding nothing

- Log loss and Brier score of every model, per battle and with decades weighted equally, with intervals
  from resampling whole decades.
- The nations and decades that gain and lose most, so that a result resting on one war cannot hide.
- The same change with half-lives of 50 and 100 years.
- Every nation's rating in every decade it fought, with its interval.
- Each ranked commander's estimate with drift beside v7's. This is a preview, not a new ranking.

## 7. What was already seen

- All 888 results are known, and v7 was fitted to them. This tests a model on known data, not on new
  battles.
- The war of 1877–78 suggested the question, which is why section 4 repeats the comparison without it. The
  search for the cause of v7's misses also showed other pairings that one rating per nation predicts badly
  from other decades, such as Denmark against Prussia in the 1850s, France against Prussia in the 1800s and
  Austria against France in the 1790s.
- The result of the earlier test with four eras.
- No model with drift had been fitted to a real winner when this design was pushed. All trials used
  invented winners. The invented worlds use v7's published ratings, the names, the nations, the decades and
  the troop numbers.

## 8. Limits

- The speed of drift is an assumption. The half-life is the same for all nations and times.
- Nation and commander cannot be fully separated. A nation's rating in a decade also takes in what its
  commanders did then.
- Bodart is the only source, and he lists only battles he judged important.
- The work is primary-verified.

## 9. Files

`data/bodart/nation-drift-v1/simulation.json` holds the simulated changes and pass rates. The code is
`generalship/bodart_nation_drift.py`: `--prepare` repeats the simulation, `--run` makes the single run,
and the default action checks it.

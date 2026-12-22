# How much do commanders differ, and how much do nations? (`bodart-spreads-v1`): fixed design

**Status:** fixed design, committed before this model was fitted to any real winner.

## 1. Question

[v7](bodart-ratings-v7.md) assumes how far apart nations and commanders are: it takes their ratings to have
a standard deviation of 1.0 and 0.5 in log-odds. The second number decides how much a commander's record
counts. [Two values were compared](bodart-ratings-v6.md#2-model) before v6, and 0.5 was kept because it
was the tested setting. It was never estimated.

v7 also assumes that an army is equally strong in all its wars. The [drift test](bodart-nation-drift-v1.md)
suggests otherwise: letting a nation's rating drift helped where the battle's own war was partly known, and
not elsewhere. If a nation was strong for a few years, v7 gives part of the credit to the men who
led it then.

This experiment estimates the spreads from the results. It asks:

1. How much do commanders differ in a lasting way, beyond troop numbers, nation and time?
2. Should the next version of the ratings estimate its spreads, or keep v7's assumptions?

It does not change v7.

## 2. Model

The log-odds that side A wins are a sum of parts, each for A minus the same for B:

| Part | What it is | Spread | In v7 |
|---|---|---|---|
| Troop numbers | slope × log(troops of A / troops of B) | slope prior SD 10 | the same |
| Nation, lasting | one value per nation | estimated | 1.0 |
| Nation, at the time | one value per nation and year; the link between two years halves with every half-life | estimated, and so is the half-life | none |
| Commander, lasting | one value per commander | estimated | 0.5 |
| Commander, in one year | one value per commander and year, unrelated from year to year | estimated | none |

The last part is there because a commander's battles of one year share an army, a campaign and a good deal
of luck. Without it, one good campaign would look like lasting ability. In v7's list 205 of 885
commanders fought in two or more years, and only they can tell the two parts apart.

A spread is the standard deviation of a part. Beforehand, every spread from 0 to 2 is taken to be equally
likely, and so are half-lives of 1, 2, 4, 8, 16, 32 and 64 years. A spread of 2 would be huge: one step
above the average would turn even odds into 88%.

**How it is estimated.** All ratings, spreads and the half-life are estimated together by drawing from their
joint distribution given the results (a Gibbs sampler with the Pólya–Gamma method of Polson, Scott and Windle,
2013). The draws give each number with its uncertainty. For the main estimate there are 8 chains of 3,000
steps, of which the first 500 are dropped.

## 3. Battles

v7's list as it is: 888 battles. There is no new source, and nothing is taken from the 52 entries of
1814–1815 reserved for the final test.

## 4. The method tried on invented winners

The sampler was first checked for exactness: alternating its steps with newly invented winners must leave
every quantity at its starting distribution, and it does (a test in the code repeats this). Then 192 worlds were invented on v7's battle
list, with its real names, nations, years and troop numbers but invented winners.

**Do the ranges hold the truth?** In 64 worlds the spreads and the half-life were drawn from what
is taken to be equally likely beforehand, and the slope from 0.5 to 2.

| Differences between | 95% range held the truth | 50% range held the truth | Typical width of the 95% range | Typical error of the median |
|---|---:|---:|---:|---:|
| Nations, lasting | 94% | 50% | `1.23` | `0.37` |
| Nations, at the time | 95% | 66% | `0.97` | `0.25` |
| Commanders, lasting | 98% | 55% | `0.96` | `0.25` |
| Commanders, in one year | 95% | 48% | `1.21` | `0.36` |

**Would it show that commanders differ?** An estimated spread is never exactly zero, so this needs a test. A
spread below 0.1 counts as close to zero; one step is then worth less than about 10% more troops. The share of
draws below 0.1 is compared with the same share in 96 worlds in which commanders do not differ in a lasting way.
Lasting differences count as shown if the real share is smaller than in at least 95% of these worlds. It must
therefore be below 1.5%. How often other worlds pass:

| Invented world | Lasting differences shown |
|---|---:|
| v7's assumptions are right: spread 0.5 | 4 of 32 |
| other spreads at random, this one from 0 to 0.5 | 1 of 19 |
| other spreads at random, this one from 0.5 to 1 | 4 of 12 |
| other spreads at random, this one from 1 to 2 | 32 of 33 |

**What this means.** The ranges can be trusted, but they will be wide. If commanders differ about as much as v7
assumes, this experiment will most likely not show it. It would then say how large the differences are at most.
Large differences would be shown.

## 5. Results and rules fixed in advance

**How much commanders differ.** The report gives the median and the 95% range of the lasting spread between
commanders. It says that they differ in a lasting way if the test of section 4 is passed, and otherwise that
this is not shown. It also says whether v7's 0.5 lies inside the range.

**What the next version uses.** Each battle is predicted from other decades, and again from other years. The
spreads are estimated again each time without the battles to be predicted. The chance is the
average over all draws.

| Log loss against v7, per battle | The next version |
|---|---|
| lower for other decades and for other years | estimates its spreads, with all parts of section 2 |
| anything else | keeps v7's model and assumptions |

This rule picks the model that predicts better. It is not a test of significance, and how often it would be
wrong was not simulated, because one invented world would take about 47 minutes of computing. If v7's
assumptions are right, the two models should be much alike: in the 32 worlds of that kind the typical estimates
were 1.05, 0.19, 0.43 and 0.33, where v7 has 1.0, 0, 0.5 and 0.

## 6. Also reported, deciding nothing

- The spread and range of every part, the half-life, and what one step is worth in troops: a spread divided by
  the slope gives a log ratio of troop numbers.
- Each part's share of the variance of the log-odds between two sides drawn at random.
- The lasting spread between commanders without Napoleon's battles, and with a starting point that favours
  small spreads (half-normal with SD 0.5).
- Log loss and Brier score of every model, per battle and with decades weighted equally, with intervals from
  resampling whole decades. v7 predicts with its best estimates only, while the new model averages over what is
  uncertain. To keep the two effects apart, v7's spreads are also run through the new method.
- The nations and decades that gain and lose most.
- Each ranked commander's lasting estimate beside v7's. This is a preview, not a new ranking.

## 7. What was already seen

- All 888 results are known, and v7 was fitted to them. This tests a model on known data, not on new battles.
- The drift test suggested that strength changes from war to war. That is why the model has a part for a nation
  at the time. The result of this part is therefore no independent confirmation.
- v7's shuffled-name tests show that commander names help to predict other years. This experiment asks how much
  commanders differ. It does not repeat the question whether they do.
- No model with estimated spreads had been fitted to a real winner when this design was pushed. All trials used
  invented winners.

## 8. Limits

- What is called a commander's lasting part is all that stays with him after the other parts. It includes a good
  staff, a well-trained army or easy opponents. It is not a measure of skill, and nothing here is a causal effect.
- All commanders share one spread, and so do all nations, whatever their century.
- Most commanders have one or two battles. The range for their spread will be wide.
- Bodart is the only source, and he lists only battles he judged important.
- The work is primary-verified.

## 9. Files

`data/bodart/spreads-v1/simulation.json` holds the invented worlds. The code is `generalship/bodart_spreads.py`:
`--prepare` repeats the simulation, `--run` makes the single run, and the default action checks it.

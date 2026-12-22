# Bodart commander robustness test (`bodart-commander-robustness-v1`): fixed design

**Status:** fixed design, committed before any fit to the recorded outcomes.

## Question

[`bodart-nation-confounding-v1`](bodart-nation-confounding-v1.md) reported two held-out gains on the
611 battles with a nation on both sides:

- Adding commanders to force + nation lowers log loss per battle from 0.597146 to 0.577792.
- Adding nation to force + commander lowers log loss under both weightings.

This test asks whether the first gain holds for commanders other than Napoleon, and whether the
second holds without the Ottoman battles. The answers decide what to recommend for
`bodart-ratings-v6`.

## What was already seen

On 2026-12-21 the saved decade-fold predictions were broken down without refitting. The commander
gain is force + nation + commander minus force + nation. Intervals resample decades.

| Saved predictions scored on | Battles | Change per battle | Change, decades weighted equally |
|---|---:|---:|---:|
| All battles | 611 | -0.0194 [-0.0305, -0.0010] | -0.0009 [-0.0141, +0.0151] |
| Without Napoleon's battles | 573 | -0.0026 [-0.0069, +0.0038] | +0.0026 [-0.0095, +0.0180] |
| Testable battles only | 298 | -0.0417 [-0.0568, -0.0126] | -0.0724 [-0.1278, -0.0248] |
| Testable, without Napoleon's | 260 | -0.0079 [-0.0229, +0.0025] | -0.0658 [-0.1212, -0.0172] |

Napoleon's 38 battles carried 87.5% of the gain per battle. Changes by decade, commander and nation
were also seen. Without the 39 Ottoman battles, the nation gain shrank from -0.0426 to -0.0262 per
battle and from -0.1130 to -0.0387 with decades weighted equally; no interval was computed.

So both answers are partly known. Under decade folds, no clear commander gain is expected without
Napoleon, and a nation gain is likely to remain without the Ottomans. No refit without anyone has
been run, and no year-fold result with nation effects has been computed. The deciding commander test
uses year folds.

## Data

The parent is `data/bodart/nation-confounding-v1/cohort.json` (611 battles), unchanged. A version of
the test removes a commander's or nation's battles from both fitting and scoring. Removed battle IDs,
year groups and all counts are in `data/bodart/commander-robustness-v1/scenarios.json`, which is
built without reading any outcome.

A battle is *testable* when at least one of its commanders also fought in another fold. In the
others, the model knows nothing about either commander.

| Version | Battles | Testable, decade folds | Testable, year folds |
|---|---:|---:|---:|
| All battles | 611 | 298 | 402 |
| Without Napoleon | 573 | 259 | 363 |
| Without the Ottomans | 572 | 278 | 385 |

The earlier breakdown has one more testable battle without Napoleon (260) because it judged that
before removing his battles.

A *major commander* has at least 10 battles in the parent. Besides Napoleon (38) there are eight:
Masséna 23, Archduke Karl 22, Moreau 16, Soult 13, Suchet 11, and Kray, Gouvion Saint-Cyr and
Wellington with 10 each. Removal works on printed command labels, so a battle where Bodart names a
different commander stays in.

## Models, folds and measure

| Model | Adds to force | Prior SD |
|---|---|---|
| Force | nothing | 10 on the log force ratio |
| Force + nation | one effect per nation | 1.0 |
| Force + commander | one effect per commander | 1.0 |
| Both, as published | nation and commander | 1.0 and 1.0 |
| Both, tighter commander prior | nation and commander | 1.0 and 0.5 |

The commander test uses the tighter prior, the narrower width earlier experiments ran as a check.
Most names have only one or two battles, and a wide prior lets them add noise. An SD of 0.5 means a
commander one SD above average turns an even battle into a 62% one.

- **Decade folds** hold out one calendar decade at a time, as published.
- **Year folds** hold out 20 groups of years, with at least 20 years between the years in a group. A
  commander can then be judged on other years of the same war, but never on the same year.
- The deciding measure is the change in held-out log loss per battle. Negative means the added term
  helps. Changes with each decade weighted equally are reported but do not decide anything, because
  a decade with one battle then counts as much as the 1790s with 173.
- Reports give the observed change, with 95% intervals from 2,000 resamples of whole decades.

The run stops if the decade folds on all battles do not reproduce the published log losses.

## Why shuffled names

Zero is the wrong mark for these changes. Adding many names that carry no information raises
held-out loss, so a real but moderate effect can still look like no gain. The first draft of this
design asked for a 95% interval below zero. On invented outcomes that rule usually failed even when
commanders or nations did differ (table below), so it was replaced before anything was fitted. The
numbers under "What was already seen" were known when it was replaced.

The rules now compare the real names with shuffled ones, refitting the model each time:

- **Commanders:** names are shuffled among all the sides one nation fought in the same decade. This
  also keeps an army's strength in that decade out of the comparison. Without Napoleon, 117
  commanders fought in more than one year and led 500 sides; the shuffle can move 484 of those.
- **Nations:** each battle has an even chance of having its two nation names swapped.

Outcomes, force ratios and all other names stay put. The real names pass when their change beats at
least 95% of 999 shuffles, which happens by chance one time in twenty.

## Decision rules

**Commanders.** Without Napoleon, under year folds, with the tighter prior. It passes only if all
three hold:

1. The real names beat at least 95% of shuffles.
2. Adding commanders to force + nation lowers log loss per battle.
3. When any one of the eight other major commanders is also removed, at least half of the advantage
   over shuffled names remains (99 shuffles each).

If it passes, the same shuffle test under decade folds shows how far the ratings carry.

| Year folds | Decade-fold shuffles beaten | Recommendation for v6 |
|---|---|---|
| Pass | At least 95% | Rank commanders on top of force + nation, with prior SD 0.5 |
| Pass | Fewer | The same, and say the ratings are supported for other years but not across decades |
| Fail | Any | Do not rank commanders; keep their numbers as description only |

**Nation.** Without the Ottoman battles, under decade folds, with the published priors. It passes
only if both hold:

1. The real names beat at least 95% of shuffles.
2. Adding nation to force + commander lowers log loss per battle.

If it passes, nation is recommended for v6. If it fails, nation's place goes back to the owner.

These are recommendations. Admitting anything to v6 stays an owner decision.

## How often the rules would be right

`scripts/simulate_commander_robustness.py` keeps the real schedule of battles, forces, nations and
commanders, and invents the winners with known differences planted. It reads no recorded outcome.
Each row has 60 draws, saved in `data/bodart/commander-robustness-v1/simulation.json`. SD is the
spread of lasting commander skill in log odds. For commanders, a pass here means conditions 1 and 2.

| Invented world | These rules pass | First draft passes |
|---|---:|---:|
| Commanders do not differ | 4 of 60 | 0 of 60 |
| Commanders do not differ, but armies drift | 5 of 60 | 0 of 60 |
| Commanders do not differ, but campaigns run hot and cold | 3 of 60 | 0 of 60 |
| Commanders differ, SD 0.5 | 15 of 60 | 1 of 60 |
| Commanders differ, SD 0.75 | 47 of 60 | 12 of 60 |
| Commanders differ, SD 1.0 | 55 of 60 | 25 of 60 |
| Nations do not differ | 6 of 60 | 0 of 60 |
| Nations do not differ, but armies drift | 4 of 60 | 0 of 60 |
| Nations differ half as much as published | 23 of 60 | 0 of 60 |
| Nations differ as published | 59 of 60 | 7 of 60 |

- Five rows have no lasting difference to find, so the rules should pass about 15 of those 300 draws.
  They passed 22.
- Condition 3 rejects few real effects. It was checked on 40 passing draws where commanders did
  differ, and 37 met it.
- So a pass is good evidence that names matter. A fail is weaker evidence: when commanders differ by
  only SD 0.5, the rule misses it three times in four.

For speed, the simulation uses 20 shuffles per draw and looser fits than the real run.

## Reported but not decisive

- The commander shuffle test on all battles, and with names shuffled only within one year.
- The nation shuffle test on all battles.
- What commanders add under both priors and both kinds of fold, and what nation adds under both kinds
  of fold, with intervals.
- Each major commander's share of the published gain.

## Limits

- The test cannot separate a commander from the particular army they led for several years.
- Three decades (1790s to 1810s) hold 348 of the 611 battles, so intervals from resampling decades
  are approximate.
- A failed test means a gain is not shown on these battles. It does not show that commanders did not
  matter.
- The parent keeps `v5`'s labels and dates. The
  [Louis XIV comparison](../artifacts/bodart-louis-xiv-v1.md) found one label there that joins two
  dukes of Lorraine, one person under two labels, and three misread years (one dates Meade and Lee
  to 1803). They stay, so that this test uses the published battles.
- Bodart is the only compiler here. This is prediction, not a causal effect or wins above replacement.
- `bodart-ratings-v5`, earlier runs and the 52 reserved-final 1814–1815 entries do not change.

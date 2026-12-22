# How much do commanders differ, and how much do nations?

**Commanders differ in a lasting way.** The best estimate of their spread is `1.18` in log-odds, with a 95% range of 0.72 to 1.80. At this spread, a commander one step above the average is worth as much as 83% more troops (range 51% to 140%).

v7 assumed a spread of 0.5, which is too low for this model. But the two models do not measure on the same scale. The slope for troop numbers is `1.96` here and `1.11` in v7, and all ratings grow or shrink with it. Counted in troops, one step in v7 was worth 57%, which is inside the new range. (This comparison was worked out after the run.)

With estimated spreads the model predicts battles of other decades and of other years better than v7. This is not certain: both 95% intervals include zero. By the rule fixed in advance, the next version of the ratings estimates its spreads.

v7 decides in advance how far apart nations and commanders can be. Here the results of the same 888 battles decide. The model also gets two parts that v7 lacks: a nation can be stronger or weaker for a time, and a commander can have a good or bad year, for example because of the army he led. The [design](../docs/bodart-spreads-v1.md) was pushed before the model was fitted to any real winner. Primary-verified and exploratory. [v7](bodart-ratings-v7.md) stays the current ratings; this page does not change them.

## The estimated spreads

| Differences between | Spread, log-odds (95% range) | v7 assumed | One step is worth, in troops | v7, in troops | Share of the differences |
|---|---|---:|---|---:|---|
| Troop numbers | | | | | `15%` (9% to 22%) |
| Nations, lasting | `1.42` (0.29 to 1.97) | `1.00` | `105%` (16% to 205%) | `146%` | `32%` (2% to 55%) |
| Nations, at the time | `1.31` (0.72 to 1.95) | none | `95%` (46% to 187%) | none | `27%` (9% to 57%) |
| Commanders, lasting | `1.18` (0.72 to 1.80) | `0.50` | `83%` (51% to 140%) | `57%` | `23%` (10% to 40%) |
| Commanders, in one year | `0.27` (0.01 to 0.90) | none | `15%` (1% to 53%) | none | `1%` (0% to 10%) |

A spread is the standard deviation of the ratings, called one step here. About one in six is at least one step above the average. The last column takes two sides at random: it is each part's share of the variance of their log-odds. Ranges hold 95% of the draws. The shares are a summary of the model and not of causes.

A nation's strength at the time fades. The likeliest half-lives of its link to earlier years are 16 years (23%), 8 years (21%), 32 years (17%).

- **Could it be zero?** 0.0% of the draws put the lasting spread between commanders below 0.1. That is fewer than in 96 of 96 invented worlds without lasting differences. The mark set in advance is 95%.
- **Without Napoleon's battles** the lasting spread between commanders is `1.13` (0.52 to 1.86).
- **If small spreads are thought likelier beforehand** (half-normal with SD 0.5 instead of flat up to 2), it is `0.89` (0.52 to 1.28).
- **Do the chains agree?** The largest ratio of Gelman and Rubin is `1.024`; 1 means that the chains cannot be told apart.

### How far can the method be trusted?

The method was first tried on 192 invented worlds whose true spreads are known. In 64 of them the spreads were drawn at random. The table shows how often the ranges held the truth.

| Differences between | 95% range held the truth | 50% range held the truth | Typical width of the 95% range |
|---|---:|---:|---:|
| Nations, lasting | 94% | 50% | `1.23` |
| Nations, at the time | 95% | 66% | `0.97` |
| Commanders, lasting | 98% | 55% | `0.96` |
| Commanders, in one year | 95% | 48% | `1.21` |

Lasting differences between commanders count as shown if fewer draws put their spread below 0.1 than in 95% of the 96 worlds without such differences. How often other worlds passed:

| Invented world | Lasting differences shown |
|---|---:|
| v7's assumptions are right: spread 0.5 | 4 of 32 |
| other spreads at random, this one from 0 to 0.5 | 1 of 19 |
| other spreads at random, this one from 0.5 to 1 | 4 of 12 |
| other spreads at random, this one from 1 to 2 | 32 of 33 |

## Does it predict better?

Each battle is predicted by a model that never saw its decade, or its year. The spreads are estimated again each time, without the battles to be predicted. Lower is better; equal odds score `0.6931`.

| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---|---:|---:|---:|---:|
| other decades | Troop numbers only | `0.6693` | `0.2379` | `0.6917` | `0.2486` |
| other decades | + nation | `0.6132` | `0.2101` | `0.6266` | `0.2139` |
| other decades | + nation and commander (v7) | `0.6006` | `0.2052` | `0.6230` | `0.2129` |
| other decades | v7's spreads, averaged over what is uncertain | `0.6000` | `0.2050` | `0.6249` | `0.2139` |
| other decades | **Estimated spreads** | `0.5927` | `0.2034` | `0.6137` | `0.2107` |
| other years | Troop numbers only | `0.6698` | `0.2381` | `0.6916` | `0.2485` |
| other years | + nation | `0.5972` | `0.2026` | `0.6058` | `0.2049` |
| other years | + nation and commander (v7) | `0.5768` | `0.1942` | `0.5900` | `0.1986` |
| other years | v7's spreads, averaged over what is uncertain | `0.5766` | `0.1943` | `0.5933` | `0.2002` |
| other years | **Estimated spreads** | `0.5539` | `0.1863` | `0.5561` | `0.1864` |

| Change in log loss per battle | Other decades | Other years |
|---|---|---|
| **Estimated spreads against v7** | `-0.0079` (-0.0281 to +0.0078) | `-0.0229` (-0.0666 to +0.0070) |
| of which: v7's spreads, but averaged over what is uncertain | `-0.0006` (-0.0027 to +0.0015) | `-0.0002` (-0.0028 to +0.0031) |
| of which: estimating the spreads, with the two new parts | `-0.0073` (-0.0275 to +0.0085) | `-0.0227` (-0.0665 to +0.0084) |

The ranges in parentheses are 95% intervals from resampling whole decades. The rule for the next version looks only at the first row and asks whether both changes are below zero. It picks the model that predicts better. It is not a test of significance.

The chances are averages over random draws. Each half of the draws alone gives changes of `-0.0066` and `-0.0080` for other decades and `-0.0237` and `-0.0212` for other years.

### Where the difference comes from

The largest gains and losses against v7, by nations and decade.

| Predicted from | Decade | Nations | Battles | Change in log loss, summed |
|---|---|---|---:|---:|
| other decades | 1870s | Ottomans – Russia | 23 | `-3.63` |
| other decades | 1810s | Britain – France | 14 | `-1.93` |
| other decades | 1850s | Denmark – Prussia / Germany | 3 | `-1.53` |
| other decades | 1800s | Austria / Empire – France | 59 | `-1.27` |
| other decades | 1850s | Austria / Empire – France | 3 | `+1.13` |
| other decades | 1810s | Allies (nations not named) – France | 6 | `+1.30` |
| other decades | 1790s | France – Prussia / Germany | 6 | `+2.06` |
| other decades | 1810s | France – Prussia / Germany | 8 | `+2.96` |
| other years | 1870s | France – Prussia / Germany | 32 | `-8.90` |
| other years | 1870s | Ottomans – Russia | 23 | `-2.93` |
| other years | 1810s | Britain – France | 14 | `-1.84` |
| other years | 1850s | Denmark – Prussia / Germany | 3 | `-1.72` |
| other years | 1700s | Saxony – Sweden | 5 | `+1.33` |
| other years | 1700s | Russia – Sweden | 10 | `+1.37` |
| other years | 1790s | France – Spain | 12 | `+1.54` |
| other years | 1790s | Austria / Empire – France | 119 | `+2.24` |

Without the nations and decade that gain most, the change per battle would be `-0.0039` for other decades and `-0.0134` for other years.

## What it would do to the commanders

A preview, not a new ranking. The estimates are the lasting part only: what a commander shows year after year. In the largest network (71 ranked commanders) the rank correlation with v7 is `0.94`. Only Napoleon has an interval that excludes zero.

The new estimates are on the scale of this model and cannot be compared with v7's directly. Counted in troops, Napoleon is worth about 3.0 times his numbers here and 2.7 times in v7.

| New rank | Commander | Nation | Won–lost | New estimate (95% interval) | Estimate in v7 | v7 rank |
|---:|---|---|:---:|---|---:|---:|
| 1 | Napoleon | France | 42–6 | `+2.16` (+0.79 to +3.54) | `+1.12` | 1 |
| 2 | Suvorov | Russia; Austria / Empire | 7–0 | `+1.55` (-0.45 to +3.54) | `+0.52` | 3 |
| 3 | Wellington | Britain | 14–0 | `+1.51` (-0.55 to +3.58) | `+0.74` | 2 |
| 4 | Wittgenstein | Russia; Allies (nations not named) | 6–3 | `+1.30` (-0.47 to +3.06) | `+0.49` | 4 |
| 5 | Gouvion Saint-Cyr | France | 10–1 | `+1.11` (-0.65 to +2.86) | `+0.42` | 5 |
| 6 | Melas | Austria / Empire | 7–1 | `+1.10` (-0.73 to +2.92) | `+0.38` | 8 |
| 7 | Alvinczy | Austria / Empire | 2–2 | `+1.09` (-0.90 to +3.09) | `+0.22` | 19 |
| 8 | Souham | France | 3–0 | `+1.03` (-1.06 to +3.12) | `+0.29` | 11 |
| 9 | Hereditary Prince of Orange (1793–1794) | Austria / Empire; Netherlands | 2–1 | `+1.00` (-1.07 to +3.06) | `+0.28` | 13 |
| 10 | Abercromby | Britain | 4–0 | `+0.99` (-1.19 to +3.17) | `+0.25` | 17 |
| 11 | Davout | France | 6–1 | `+0.95` (-0.89 to +2.79) | `+0.38` | 6 |
| 12 | Lannes | France | 4–0 | `+0.94` (-1.12 to +3.00) | `+0.38` | 7 |
| 13 | Richepanse | France | 5–0 | `+0.91` (-1.18 to +3.00) | `+0.32` | 9 |
| 14 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 5–1 | `+0.79` (-1.14 to +2.73) | `+0.26` | 14 |
| 15 | Archduke Karl | Austria / Empire | 11–11 | `+0.78` (-0.50 to +2.06) | `+0.25` | 16 |

All 167 ranked commanders are in the [table](../artifacts/bodart-spreads-v1.csv).

## Limits

- A commander's lasting part is what stays after troop numbers, his nation, his nation's strength at the time and his single years. It still holds everything else that stayed with him, such as a good staff, a well-trained army or easy opponents. It is not a measure of skill.
- These are the battles v7 was fitted to, so the predictions test the model on known data, not on new battles.
- All commanders share one spread, whatever their nation or century, and so do all nations.
- Every spread from 0 to 2 was taken to be equally likely beforehand. With so few battles per commander, this choice still matters a little. Where a range ends close to this limit, the true value could be higher.
- Bodart (1908) is the only source, and he lists only battles he judged important.

## Provenance

- Design: [`docs/bodart-spreads-v1.md`](../docs/bodart-spreads-v1.md)
- Simulation made before the fit: [`data/bodart/spreads-v1/simulation.json`](../data/bodart/spreads-v1/simulation.json)
- Battle list and ratings compared: [`data/bodart/ratings-v7/cohort.json`](../data/bodart/ratings-v7/cohort.json), [`artifacts/bodart-ratings-v7.json`](../artifacts/bodart-ratings-v7.json)
- All ranked commanders: [`artifacts/bodart-spreads-v1.csv`](../artifacts/bodart-spreads-v1.csv); full run, with the saved draws: [`artifacts/bodart-spreads-v1.json`](../artifacts/bodart-spreads-v1.json)
- Base Git commit before the fit: `9074b6514f91ac400a3baf886c25855a96e96792`

# May a nation's rating change over time?

**Mixed: no clear case for letting a nation's rating drift over time.** Drift helps to predict other years, by more than chance would explain, but not other decades. By the rule fixed in advance, one rating per nation stays.

v7 gives each nation one rating for three centuries. Here the rating may drift from decade to decade, and nothing else changes: the same 888 battles, the same model, the same priors. Two ratings of one nation are linked, and the link halves with every 200 years between them. The [design](../docs/bodart-nation-drift-v1.md) was pushed before the model was fitted to any real winner. Primary-verified and exploratory. [v7](bodart-ratings-v7.md) stays the current ratings; this page does not change them.

## Does drift predict better?

Each battle is predicted by a model that never saw its decade, or its year. Lower is better; equal odds score `0.6931`.

| Predicted from | Model | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---|---:|---:|---:|---:|
| other decades | Troop numbers only | `0.6693` | `0.2379` | `0.6917` | `0.2486` |
| other decades | + one rating per nation | `0.6132` | `0.2101` | `0.6266` | `0.2139` |
| other decades | + one rating per nation, and commander (v7) | `0.6006` | `0.2052` | `0.6230` | `0.2129` |
| other decades | + drifting nation ratings | `0.6142` | `0.2107` | `0.6113` | `0.2077` |
| other decades | **+ drifting nation ratings, and commander** | `0.6013` | `0.2057` | `0.6091` | `0.2073` |
| other years | Troop numbers only | `0.6698` | `0.2381` | `0.6916` | `0.2485` |
| other years | + one rating per nation | `0.5972` | `0.2026` | `0.6058` | `0.2049` |
| other years | + one rating per nation, and commander (v7) | `0.5768` | `0.1942` | `0.5900` | `0.1986` |
| other years | + drifting nation ratings | `0.5761` | `0.1929` | `0.5817` | `0.1945` |
| other years | **+ drifting nation ratings, and commander** | `0.5596` | `0.1865` | `0.5719` | `0.1908` |

- **Other decades:** drift changes v7's log loss by `+0.0007` (-0.0208 to +0.0143) per battle, and by `-0.0138` (-0.0295 to +0.0005) with decades weighted equally.
- **Other years:** drift changes v7's log loss by `-0.0172` (-0.0525 to +0.0049) per battle, and by `-0.0181` (-0.0388 to -0.0009) with decades weighted equally.

Brackets are 95% intervals from resampling whole decades.

### Is that more than chance?

The rule was fixed in advance. We invented 999 worlds in which v7 is right and nations never change, and made the same comparison in each. Drift passes if it lowers the loss, and by more than in 95% of those worlds.

| Predicted from | Change, real battles | Average change, constant nations | Worlds beaten | Result |
|---|---:|---:|---:|---|
| other decades | `+0.0007` | `+0.0044` | 774 of 999 | not shown |
| other years | `-0.0172` | `+0.0035` | 999 of 999 | pass |

The same simulations show how strong the test is. If nations did drift, both parts would pass in 90% of invented worlds with a half-life of 50 years, 83% with 100 and 59% with 200. If only a quarter of the differences between nations drifted (half-life 100), it would be 24%. If nations never changed, it would be 1%, and 4% if commanders also differed 2 times as much as v7 assumes.

### Without the war that prompted the test

The idea came from one war, Russia against the Ottomans, 1877–78, in which v7 did badly. Without its 23 battles, drift changes log loss by `+0.0101` (-0.0065 to +0.0210) per battle for other decades and `-0.0100` (-0.0354 to +0.0071) for other years.

### Where the difference comes from

The five largest gains and the five largest losses, predicting from other decades. Over all battles the changes sum to `+0.66`.

| Decade | Nations | Battles | Change in log loss, summed |
|---|---|---:|---:|
| 1870s | Ottomans – Russia | 23 | `-5.04` |
| 1900s | Japan – Russia | 9 | `-1.30` |
| 1770s | Ottomans – Russia | 7 | `-1.04` |
| 1620s | Austria / Empire – Prussia / Germany | 4 | `-0.98` |
| 1760s | Austria / Empire – Prussia / Germany | 8 | `-0.77` |
| 1850s | Austria / Empire – France | 3 | `+1.11` |
| 1860s | Confederacy – United States | 42 | `+1.38` |
| 1860s | Austria / Empire – Denmark | 2 | `+1.51` |
| 1870s | France – Prussia / Germany | 32 | `+2.41` |
| 1790s | Austria / Empire – France | 119 | `+2.68` |

### Why the two answers differ

Drift gains where the model can still see the rest of the war. In 703 battles the same two nations also met in other years of that decade. Predicting these from other years, drift lowers log loss by `0.0273` per battle. In the other 185 battles it raises it by `0.0211`. Two wars supply 70% of the total gain for other years: France against Prussia in 1870–71 (`-6.37` over 32 battles) and Russia against the Ottomans in 1877–78 (`-4.39` over 23).

The invented worlds almost never look like this. A gain at least this large for other years, with none for other decades, came up in 1 of 1,494 draws. So one rating per nation does not describe these results well, and neither does a slow drift. It is more likely that the strength of a nation's army changes from war to war. That needs a test of its own. (This section was worked out after the run.)

### Faster drift

These were computed for comparison and decide nothing.

| Half-life of the link | Change, other decades | Change, other years |
|---|---|---|
| 50 years | `+0.0077` (-0.0170 to +0.0247) | `-0.0195` (-0.0683 to +0.0144) |
| 100 years | `+0.0035` (-0.0201 to +0.0189) | `-0.0196` (-0.0624 to +0.0085) |

## How the nations' ratings move

Nations with at least 30 battles. Zero is an average nation. A rating also takes in what the nation's commanders did, because the two cannot be fully separated. Every nation and decade, with intervals, is in the [table](../artifacts/bodart-nation-drift-v1.csv).

| Nation | Battles | One rating (v7) | Lowest with drift | Highest with drift |
|---|---:|---:|---|---|
| France | 505 | `+0.43` | `-0.25` (1870s: won 2 of 32) | `+1.01` (1690s: won 7 of 8) |
| Austria / Empire | 359 | `+0.15` | `-0.10` (1850s: won 0 of 4) | `+0.44` (1770s: won 2 of 2) |
| Russia | 156 | `+0.11` | `-0.57` (1900s: won 0 of 9) | `+0.51` (1750s: won 2 of 3) |
| Prussia / Germany | 122 | `+1.28` | `+0.65` (1620s: won 2 of 5) | `+1.67` (1870s: won 30 of 32) |
| Ottomans | 97 | `-1.28` | `-1.70` (1770s: won 0 of 7) | `-0.65` (1890s: won 1 of 1) |
| Britain | 89 | `+0.78` | `+0.28` (1900s: won 1 of 4) | `+1.21` (1800s: won 9 of 9) |
| Spain | 80 | `-0.82` | `-0.95` (1810s: won 1 of 12) | `-0.25` (1730s: won 1 of 1) |
| United States | 55 | `+0.35` | `+0.42` (1780s: won 0 of 2) | `+0.58` (1810s: won 2 of 3) |
| Sweden | 46 | `+1.22` | `+0.71` (1800s: won 0 of 1) | `+1.51` (1630s: won 10 of 12) |
| Confederacy | 42 | `+0.35` | `+0.47` (1860s: won 17 of 42) | `+0.47` (1860s: won 17 of 42) |

## What it would do to the commanders

A preview, not a new ranking. With drift, a commander is judged against his nation in his own time. In the largest network (71 ranked commanders) the rank correlation with v7 is `0.99`. Only Napoleon has an interval that excludes zero.

| Rank with drift | Commander | Nation | Won–lost | Estimate with drift (95% interval) | Estimate in v7 | v7 rank |
|---:|---|---|:---:|---|---:|---:|
| 1 | Napoleon | France | 42–6 | `+1.09` (+0.46 to +1.72) | `+1.12` | 1 |
| 2 | Wellington | Britain | 14–0 | `+0.62` (-0.23 to +1.47) | `+0.74` | 2 |
| 3 | Suvorov | Russia; Austria / Empire | 7–0 | `+0.46` (-0.40 to +1.33) | `+0.52` | 3 |
| 4 | Wittgenstein | Russia; Allies (nations not named) | 6–3 | `+0.44` (-0.39 to +1.27) | `+0.49` | 4 |
| 5 | Gouvion Saint-Cyr | France | 10–1 | `+0.40` (-0.43 to +1.23) | `+0.42` | 5 |
| 6 | Melas | Austria / Empire | 7–1 | `+0.38` (-0.47 to +1.23) | `+0.38` | 8 |
| 7 | Davout | France | 6–1 | `+0.32` (-0.54 to +1.19) | `+0.38` | 6 |
| 8 | Lannes | France | 4–0 | `+0.32` (-0.57 to +1.22) | `+0.38` | 7 |
| 9 | Souham | France | 3–0 | `+0.28` (-0.63 to +1.20) | `+0.29` | 11 |
| 10 | Richepanse | France | 5–0 | `+0.27` (-0.63 to +1.17) | `+0.32` | 9 |
| 11 | Moreau | France | 13–5 | `+0.26` (-0.47 to +1.00) | `+0.26` | 15 |
| 12 | Hereditary Prince of Orange (1793–1794) | Austria / Empire; Netherlands | 2–1 | `+0.26` (-0.66 to +1.18) | `+0.28` | 13 |
| 13 | Schwarzenberg | Austria / Empire; Allies (nations not named) | 5–1 | `+0.26` (-0.62 to +1.13) | `+0.26` | 14 |
| 14 | Archduke Karl | Austria / Empire | 11–11 | `+0.25` (-0.45 to +0.96) | `+0.25` | 16 |
| 15 | Bernadotte | France; Allies (nations not named) | 3–0 | `+0.25` (-0.67 to +1.16) | `+0.29` | 10 |

The estimates that change most, in any network:

| Commander | Nation | Won–lost | Estimate in v7 | With drift |
|---|---|:---:|---:|---:|
| Mukhtar Pasha | Ottomans | 3–2 | `+0.43` | `+0.22` |
| Osman Pasha (1877) | Ottomans | 3–2 | `+0.49` | `+0.30` |
| Tilly | Austria / Empire | 4–3 | `+0.36` | `+0.18` |
| Friedrich Karl of Prussia | Prussia / Germany | 9–0 | `+0.49` | `+0.31` |
| Frederick the Great | Prussia / Germany | 10–2 | `+0.24` | `+0.40` |
| Ducrot | France | 0–4 | `-0.35` | `-0.19` |
| Suleiman Pasha (1877) | Ottomans | 0–4 | `-0.18` | `-0.32` |
| Faidherbe | France | 0–4 | `-0.27` | `-0.14` |
| Bazaine | France | 0–5 | `-0.26` | `-0.14` |
| Wellington | Britain | 14–0 | `+0.74` | `+0.62` |

### Do commander names still beat shuffled ones?

v7's two tests, repeated with drifting nations on the 840 battles without Napoleon.

| Predicted from | Change, real names | Average change, shuffled | Shuffles beaten | Result |
|---|---:|---:|---:|---|
| other years | `-0.0078` | `+0.0021` | 999 of 999 | pass |
| other decades | `-0.0043` | `+0.0003` | 960 of 999 | pass |

With drifting nations, the names still pass both tests, as in v7.

## Limits

- The speed of drift is an assumption, chosen by simulation. It was not estimated from the results.
- These are the battles v7 was fitted to, so this is a test of the model on known data, not on new battles.
- A decade is the smallest step. A change inside a decade, such as a reform between two wars, is blurred.
- Some labels cover several states or change their meaning, such as "Austria / Empire" and "Prussia / Germany".
- Bodart (1908) is the only source, and he lists only battles he judged important.

## Provenance

- Design: [`docs/bodart-nation-drift-v1.md`](../docs/bodart-nation-drift-v1.md)
- Simulation made before the fit: [`data/bodart/nation-drift-v1/simulation.json`](../data/bodart/nation-drift-v1/simulation.json)
- Battle list and ratings compared: [`data/bodart/ratings-v7/cohort.json`](../data/bodart/ratings-v7/cohort.json), [`artifacts/bodart-ratings-v7.json`](../artifacts/bodart-ratings-v7.json)
- All nations by decade: [`artifacts/bodart-nation-drift-v1.csv`](../artifacts/bodart-nation-drift-v1.csv); full run, with every ranked commander: [`artifacts/bodart-nation-drift-v1.json`](../artifacts/bodart-nation-drift-v1.json)
- Base Git commit before the fit: `3d0784654241a5a3d7bce29c17652be23a551a83`

# Bodart commander robustness test (`bodart-commander-robustness-v1`)

Primary-verified test of two published gains from [`bodart-nation-confounding-v1`](bodart-nation-confounding-v1.md): whether commanders other than Napoleon improve held-out predictions, and whether nation does without the Ottoman battles. The [design](../docs/bodart-commander-robustness-v1.md) and its pass rules were committed before fitting.

## Verdict

- **Commanders pass, for other years but not across decades.** Without Napoleon, predicting each battle from other years, the real commander names did better than `97.9%` of shuffles (979 of 999), and adding commanders changed log loss by `-0.0064` per battle. At least half of the advantage remained whichever second commander was removed. Predicting from other decades, the real names beat `88.5%` of shuffles, so the ratings are not shown to carry across decades.
  - Recommendation for v6: rank commanders on top of force + nation, with prior SD 0.5, and say the ratings are supported for other years but not across decades.
- **Nation passes.** Without the Ottoman battles, predicting each battle from other decades, the real nation names did better than `100.0%` of shuffles (999 of 999), and adding nation changed log loss by `-0.0264` per battle.
  - Recommendation for v6: include nation.

Admission to v6 remains an owner decision. Changes are in held-out log loss, so negative means the added term helps.

## Do commander names matter?

Commander names are shuffled among the battles one nation fought in the same decade, and the model is refitted. If who commanded matters, the real names should predict better than almost every shuffle.

| Test | N | Change, real names | Average change, shuffled | Advantage of real names | Shuffles beaten |
|---|---:|---:|---:|---:|---:|
| **Without Napoleon, from other years (deciding)** | 573 | `-0.0064` | `+0.0018` | `+0.0083` | `97.9%` (979 of 999) |
| Without Napoleon, from other decades | 573 | `-0.0017` | `+0.0018` | `+0.0035` | `88.5%` (885 of 999) |
| Without Napoleon, from other years, shuffled only within one year | 573 | `-0.0064` | `-0.0018` | `+0.0046` | `88.9%` (355 of 399) |
| All battles, from other years | 611 | `-0.0209` | `+0.0017` | `+0.0226` | `100.0%` (399 of 399) |

Shuffling only within one year is a side check that decides nothing. It can move fewer names, so it is a weaker test, but its result leaves open that part of the gain reflects when a commander served rather than who they were.

## Does one other commander carry it?

The deciding test again, with a second major commander removed as well. The rule needs at least half of the advantage to remain each time.

| Also removed | N | Advantage of real names | Share kept | Shuffles beaten |
|---|---:|---:|---:|---:|
| Masséna | 550 | `+0.0068` | `83%` | `97.9%` (97 of 99) |
| Archduke Karl | 557 | `+0.0075` | `91%` | `95.9%` (95 of 99) |
| Moreau | 557 | `+0.0075` | `91%` | `97.9%` (97 of 99) |
| Soult | 560 | `+0.0086` | `104%` | `100.0%` (99 of 99) |
| Suchet | 562 | `+0.0093` | `113%` | `98.9%` (98 of 99) |
| Kray | 563 | `+0.0077` | `94%` | `97.9%` (97 of 99) |
| Gouvion Saint-Cyr | 563 | `+0.0078` | `94%` | `96.9%` (96 of 99) |
| Wellington | 563 | `+0.0062` | `75%` | `95.9%` (95 of 99) |

## What commanders add to force + nation

SD 1.0 is the published commander prior and SD 0.5 the tighter one used in the shuffle tests. Intervals resample whole decades. Zero is not a neutral mark: names that carry no information raise loss, as the shuffled averages above show.

| Battles scored | N | Per battle [95% interval] | Decades equal [95% interval] |
|---|---:|---|---|
| All battles, other decades, SD 1.0 (published) | 611 | `-0.0194` [`-0.0305`, `-0.0010`] | `-0.0009` [`-0.0141`, `+0.0151`] |
| All battles, other years, SD 1.0 | 611 | `-0.0289` [`-0.0521`, `-0.0055`] | `-0.0152` [`-0.0372`, `+0.0067`] |
| All battles, other years, SD 0.5 | 611 | `-0.0209` [`-0.0321`, `-0.0068`] | `-0.0095` [`-0.0182`, `-0.0001`] |
| Without Napoleon, other decades, SD 1.0 | 573 | `+0.0005` [`-0.0099`, `+0.0088`] | `+0.0036` [`-0.0076`, `+0.0170`] |
| Without Napoleon, other decades, SD 0.5 | 573 | `-0.0017` [`-0.0061`, `+0.0019`] | `-0.0006` [`-0.0054`, `+0.0044`] |
| Without Napoleon, other years, SD 1.0 | 573 | `-0.0096` [`-0.0327`, `+0.0077`] | `-0.0117` [`-0.0344`, `+0.0090`] |
| Without Napoleon, other years, SD 0.5 | 573 | `-0.0064` [`-0.0156`, `+0.0005`] | `-0.0067` [`-0.0153`, `+0.0012`] |

## Who carries the published gain

Share of the SD 1.0 commander gain on all battles that falls in battles involving each major commander (at least 10 battles). A battle between two of them counts for both, so shares do not add to 100%.

| Commander | Bodart label | Battles | Other decades | Other years |
|---|---|---:|---:|---:|
| Napoleon | `napoleon i` | 38 | `+87.5%` | `+59.9%` |
| Masséna | `masséna` | 23 | `+13.1%` | `+8.8%` |
| Archduke Karl | `erzhz karl v österreich` | 22 | `+12.2%` | `+10.9%` |
| Moreau | `moreau` | 16 | `+3.4%` | `+3.9%` |
| Soult | `soult` | 13 | `+3.1%` | `+2.4%` |
| Suchet | `suchet` | 11 | `-8.9%` | `-3.1%` |
| Kray | `fh v kray` | 10 | `-8.5%` | `-0.2%` |
| Gouvion Saint-Cyr | `gouvion st cyr` | 10 | `+5.9%` | `+5.6%` |
| Wellington | `lord wellington` | 10 | `+17.3%` | `+14.9%` |

## Do nation names matter?

In each shuffle, every battle has an even chance of having its two nation names swapped. If nations differ in a lasting way, the real names should predict other decades better than almost every shuffle.

| Test | N | Change, real names | Average change, swapped | Advantage of real names | Shuffles beaten |
|---|---:|---:|---:|---:|---:|
| **Without the Ottomans, from other decades (deciding)** | 572 | `-0.0264` | `+0.0130` | `+0.0394` | `100.0%` (999 of 999) |
| All battles, from other decades | 611 | `-0.0426` | `+0.0125` | `+0.0551` | `100.0%` (399 of 399) |

## What nation adds to force + commander

| Battles scored | N | Per battle [95% interval] | Decades equal [95% interval] |
|---|---:|---|---|
| All battles, other decades (published) | 611 | `-0.0426` [`-0.0882`, `-0.0101`] | `-0.1130` [`-0.2086`, `-0.0130`] |
| Without the Ottomans, other decades | 572 | `-0.0264` [`-0.0639`, `-0.0016`] | `-0.0400` [`-0.0796`, `+0.0024`] |
| All battles, other years | 611 | `-0.0425` [`-0.0895`, `-0.0097`] | `-0.1172` [`-0.2095`, `-0.0289`] |
| Without the Ottomans, other years | 572 | `-0.0239` [`-0.0576`, `+0.0028`] | `-0.0346` [`-0.0726`, `+0.0056`] |

## Held-out log loss by model

Per battle; equal odds score `0.6931`. A battle is testable when at least one of its commanders also fought in another fold. Years are held out in 20 groups of years at least 20 apart.

| Version | Predicted from | Testable | Force | + nation | + commander | + both, SD 1.0 | + both, SD 0.5 |
|---|---|---:|---:|---:|---:|---:|---:|
| All battles | other decades | 298/611 | `0.6643` | `0.5971` | `0.6204` | `0.5778` | `0.5822` |
| All battles | other years | 402/611 | `0.6613` | `0.5941` | `0.6078` | `0.5652` | `0.5732` |
| Without Napoleon | other decades | 259/573 | `0.6658` | `0.6004` | `0.6475` | `0.6009` | `0.5988` |
| Without Napoleon | other years | 363/573 | `0.6628` | `0.5970` | `0.6323` | `0.5874` | `0.5906` |
| Without the Ottomans | other decades | 278/572 | `0.6508` | `0.6011` | `0.6101` | `0.5837` | `0.5865` |
| Without the Ottomans | other years | 385/572 | `0.6489` | `0.5997` | `0.5960` | `0.5721` | `0.5785` |

## Limits

- The test cannot separate a commander from the particular army they led for several years.
- A failed test means a gain is not shown on these battles. The design gives the simulated chance of missing a real one.
- Shuffling and removal work on printed command labels. The parent leaves out 13 battles with no usable nation text.
- Three decades hold 348 of the 611 battles, so intervals from resampling decades are approximate.
- Part of both answers was known before the design was written; the design says which part.
- Bodart is the only compiler. This is prediction, not a causal effect or wins above replacement.

## Provenance

- Design: [`docs/bodart-commander-robustness-v1.md`](../docs/bodart-commander-robustness-v1.md); simulations behind its rule: [`data/bodart/commander-robustness-v1/simulation.json`](../data/bodart/commander-robustness-v1/simulation.json)
- Versions, year groups and removed battles: [`data/bodart/commander-robustness-v1/scenarios.json`](../data/bodart/commander-robustness-v1/scenarios.json)
- Parent cohort (`611` battles): [`data/bodart/nation-confounding-v1/cohort.json`](../data/bodart/nation-confounding-v1/cohort.json)
- Held-out predictions: [`artifacts/bodart-commander-robustness-v1.csv`](../artifacts/bodart-commander-robustness-v1.csv); full run: [`artifacts/bodart-commander-robustness-v1.json`](../artifacts/bodart-commander-robustness-v1.json)
- Seed `20261221`; `2000` decade resamples for each interval
- Base Git commit before fit: `0c5ab111099cccb4608193a954d7b6891901d07b`

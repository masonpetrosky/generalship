# One test on every battle the model had never seen

**Commander names help to predict battles the model had never seen, and not only because of Napoleon.** The whole model is clearly better here than troop numbers alone. The new model is clearly better than v7's.

The new model called 78 of the 107 new battles right. Troop numbers and nations called 71, troop numbers alone 74. A battle counts as called right if the winner had been given more than an even chance.

The model for the next ratings was chosen on v7's 888 battles. None of the battles here is in that list. The [design](../docs/bodart-final-test-v1.md), the [list of battles](../data/bodart/final-test-v1/battles.json) and [every prediction](../data/bodart/final-test-v1/predictions.json) were pushed before a single one was compared with a result. This was the one use of the battles of 1814–1815, which had been reserved for it. Primary-verified and exploratory.

## The three questions

| Question | Battles | Gain per battle | Invented worlds it beats | Needed | Result | Chance of a yes if the new model is right |
|---|---|---:|---:|---:|---|---:|
| Do commander names help? | 107, all | `+0.0904` | 100.0% | 95% | **yes** | 73% |
| Do commander names help? | 89, without Napoleon | `+0.0430` | 99.9% | 95% | **yes** | 46% |
| Is the whole model better than troop numbers alone? | 107, all | `+0.1395` | 100.0% | 95% | **yes** | 99% |
| Is the whole model better than troop numbers alone? | 89, without Napoleon | `+0.1173` | 100.0% | 95% | **yes** | 98% |
| Is the new model better than v7's? | 107, all | `+0.0572` | 100.0% | 95% | **yes** | 69% |
| Is the new model better than v7's? | 89, without Napoleon | `+0.0598` | 100.0% | 95% | **yes** | 68% |

The gain is how much the new model lowers log loss, a measure of how far the chances were from what happened. It counts only if it is above zero and beats the gains in 95% of 10,000 invented worlds in which the rival model is right: the one without commanders for the first question, the one with troop numbers alone for the second, and v7's for the third.

The last column was worked out before the winners were read. If commander names meant nothing, the first question would be answered with yes in 5% of cases. If the new model is right, the gains to expect over all battles were `+0.0369`, `+0.1020` and `+0.0230` per battle. The actual gains are all larger, so part of each is probably luck.

## How well each model predicted

| Model | Called right | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---:|---:|---:|---:|---:|
| Troop numbers only | 74 of 107 | `0.6481` | `0.2277` | `0.6939` | `0.2493` |
| + nations | 71 of 107 | `0.5989` | `0.2068` | `0.5394` | `0.1853` |
| v7's model | 76 of 107 | `0.5658` | `0.1928` | `0.6147` | `0.2137` |
| **+ commanders: the new model** | 78 of 107 | `0.5086` | `0.1701` | `0.5047` | `0.1710` |

For log loss and Brier score, lower is better. Equal odds have a log loss of `0.6931`. Giving side A, whose commander comes first in the alphabet, its share of wins in the old list has `0.6946`.

Without Napoleon's battles:

| Model | Called right | Log loss | Brier | Log loss, decades equal | Brier, decades equal |
|---|---:|---:|---:|---:|---:|
| Troop numbers only | 61 of 89 | `0.6564` | `0.2317` | `0.6954` | `0.2499` |
| + nations | 59 of 89 | `0.5821` | `0.1994` | `0.5401` | `0.1852` |
| v7's model | 60 of 89 | `0.5989` | `0.2070` | `0.6220` | `0.2168` |
| **+ commanders: the new model** | 62 of 89 | `0.5391` | `0.1831` | `0.5133` | `0.1745` |

### Group by group

Log loss, with the number of battles called right in parentheses. The groups are small, so none of these rows is a test. The other scores are in the [run file](../artifacts/bodart-final-test-v1.json).

| Battles | Number | Troop numbers | + nations | v7's model | New model |
|---|---:|---:|---:|---:|---:|
| Several commanders on one side | 31 | `0.6967` (19) | `0.5580` (19) | `0.5720` (20) | `0.5144` (21) |
| The last 30 pages | 38 | `0.6515` (25) | `0.6274` (23) | `0.6723` (23) | `0.5994` (25) |
| 1814, France and its neighbours | 28 | `0.5987` (22) | `0.6333` (21) | `0.4540` (24) | `0.4265` (23) |
| 1814, Spain and the south of France | 2 | `0.5516` (2) | `0.1766` (2) | `0.1846` (2) | `0.0639` (2) |
| 1815 | 8 | `0.6407` (6) | `0.6075` (6) | `0.5223` (7) | `0.4529` (7) |
| Commanders known on both sides | 46 | `0.6644` (32) | `0.6167` (28) | `0.5051` (36) | `0.4843` (35) |
| Commanders known on one side | 35 | `0.6075` (26) | `0.5021` (27) | `0.4943` (26) | `0.4233` (27) |
| Commanders known on neither side | 26 | `0.6738` (16) | `0.6977` (16) | `0.7695` (14) | `0.6663` (16) |

### Where the commander names helped and hurt most

The chance each model gave to the side that won.

| Battle | Winner | Loser | Troops, winner : loser | Troop numbers only | + nations | New model |
|---|---|---|---:|---:|---:|---:|
| Château-Thierry (1814) | Napoleon | Yorck | 20,000 : 30,000 | 43% | 19% | 49% |
| Vauchamps (Etoges) (1814) | Napoleon | Blücher | 11,000 : 16,000 | 43% | 20% | 47% |
| Ligny (Fleurus) (1815) | Napoleon | Blücher | 71,000 : 84,000 | 47% | 27% | 56% |
| Craonne (1814) | Napoleon | Blücher | 40,000 : 100,000 | 34% | 25% | 51% |
| Brienne (1814) | Napoleon | Blücher | 36,000 : 30,000 | 53% | 34% | 66% |
| Montmirail (1814) | Napoleon | Sacken & Yorck | 25,000 : 39,000 | 42% | 39% | 74% |
| Waterloo (Mont St. Jean, Belle-Alliance) (1815) | Wellington & Blücher | Napoleon | 120,000 : 72,000 | 59% | 74% | 59% |
| La Rothière (1814) | Blücher | Napoleon | 123,000 : 41,000 | 68% | 87% | 69% |
| Arcis-sur-Aube (1814) | Schwarzenberg | Napoleon | 100,000 : 30,000 | 70% | 79% | 61% |
| Kunersdorf (1759) | Soltykow & Laudon | Frederick the Great | 70,000 : 48,000 | 57% | 47% | 35% |
| Laon (1814) | Blücher | Napoleon | 100,000 : 50,000 | 62% | 80% | 57% |
| Reichenbach (1762) | Braunschweig-Bevern | Daun | 16,000 : 32,000 | 38% | 35% | 23% |

All battles are in the [table](../artifacts/bodart-final-test-v1.csv). Checks made after the result are in the [research log](../docs/research-log.md#one-test-on-every-battle-the-model-had-never-seen-bodart-final-test-v1-2026-12-22).

## A check with shuffled names

The new model was fitted again with the commander names of the old battles shuffled 999 times among one nation's sides in the same decade. The real names predict the new battles better than 100.0% of the shuffles, and without Napoleon's battles better than 97%. If the new model is right, this check reaches 95% in 71% of cases (38% without Napoleon); if names mean nothing, in 6%. It decides nothing.

## What this means for v8

The rule was fixed in advance: v8 uses the new model unless it does worse here than v7's, by more than in 95% of the worlds in which it is right. That would be a total gain below `-1.56`; it is `+6.13`. If v7's model were right, v8 would go back to it in 67% of cases.

## Limits

- A yes says that the names carry information. It does not say why. A name also stands for an army, a staff and the opponents a man met.
- 100 of the 107 new battles are from years that the old list also covers. The test is about battles the model has not seen, not about the future.
- The results of the battles of 1814–1815 are well known. The rules were fixed first for that reason, and because anyone can guess that a model with a high rating for Napoleon does well in 1814, every answer is also given without his battles.
- The groups of the reserved battles are too few to say anything by themselves, as the reservation's own rules note.
- Bodart (1908) is the only source, and he lists only battles he judged important.
- The chances are averages over random draws. The largest ratio of Gelman and Rubin is `1.011`; 1 means that the chains agree.

## Provenance

- Design: [`docs/bodart-final-test-v1.md`](../docs/bodart-final-test-v1.md)
- New battles: [`data/bodart/final-test-v1/battles.json`](../data/bodart/final-test-v1/battles.json); the reserved ones were read in [`data/bodart/final-test-v1/readings.json`](../data/bodart/final-test-v1/readings.json), with the names in [`data/bodart/final-test-v1/decisions.json`](../data/bodart/final-test-v1/decisions.json)
- Predictions: [`data/bodart/final-test-v1/predictions.json`](../data/bodart/final-test-v1/predictions.json), made from Git commit `bc723cb34e5f522a41365575d3edd0b310b13aa9`
- Compared with the winners at Git commit `06b2dbf542eda5d3e2e3c5adea94f21ef19df772`; full run: [`artifacts/bodart-final-test-v1.json`](../artifacts/bodart-final-test-v1.json)

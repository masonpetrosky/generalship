# Do commander names help when only earlier years are known?

**A commander's earlier battles help to predict his next ones, and not only in Napoleon's case.** The gain is about as large as expected if v8 is right: 5 of 20 lists with winners invented by v8's rules gained more.

The model went through 169 years in order of time and predicted every battle from the winners of earlier years alone. In 299 of 995 battles at least one commander was rated: he had 3 or more battles in earlier years. There the model named 224 winners with commander names, 214 with nations and troop numbers only, and 196 with troop numbers alone. Names change the log loss, a measure of how far the chances were from what happened, by `-0.0482` (-0.0790 to -0.0118) per battle. A minus sign is a gain. Nearly the whole gain comes from battles since 1789, and the 78 earlier ones are too few to tell ([closer look](#a-closer-look), worked out after the run).

**Ratings from earlier years alone keep their promise in later battles.** A rating promises how many more wins a commander brings than an average one in his place, or how many fewer. In the same battles these differences should add up to 36 wins, and they came to 36.

The tests of [v8](bodart-ratings-v8.md) hid some years and used all others, later ones too. That gave the names a [hint](bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests): a commander who loses a battle is often not given another, so one known from later years had probably won. Here nothing later is known. The model is v8's, and it estimates everything from the past, anew for each year. The [design](../docs/bodart-forward-test-v1.md), with the rule and these sentences, was fixed before any real battle was predicted in this way. Primary-verified and exploratory.

## The result

| Battles | Number | Gain from names | Largest gain in 20 worlds in which commanders do not matter | Largest gain with 19 shuffled lists | Passes |
|---|---:|---:|---:|---:|---|
| with a rated commander | 299 | **+14.3** | +3.4 | +2.4 | **yes** |
| the same without Napoleon's | 245 | **+6.0** | +2.6 | +2.4 | **yes** |
| all | 995 | **+22.5** | +7.1 | +4.2 | **yes** |
| all without Napoleon's | 929 | **+14.7** | +6.2 | +4.0 | **yes** |

The gain is the difference in log score, added up over the battles. At +3 the real winners are 20 times as probable with names as without. Names pass if they gain more than chance and the model's form can explain: more than in every one of 20 invented worlds in which commanders do not matter, and more than with each of 19 lists in which the names were dealt out at random among the sides of the same nation in the same decade.

## Where the gain comes from

| Battles | Number | Winners named without names | With names | Change from names, log loss per battle (95% interval) |
|---|---:|---:|---:|---|
| A commander with at least 3 earlier battles | 299 | 214 | 224 | `-0.0482` (-0.0790 to -0.0118) |
| Only commanders with one or two earlier battles | 249 | 185 | 176 | `-0.0076` (-0.0330 to +0.0120) |
| Nobody known yet | 447 | 274 | 280 | `-0.0137` (-0.0244 to -0.0049) |

Where nobody is known yet, names can only help indirectly: the model knows which earlier wins to credit to a commander and which to his nation. Therefore the first line decides. Intervals come from resampling whole decades. All battles by period:

| Battles | Number | Winners named without names | With names | Change from names, log loss per battle (95% interval) |
|---|---:|---:|---:|---|
| 1619–1700 | 132 | 88 | 91 | `-0.0054` (-0.0292 to +0.0121) |
| 1701–1788 | 188 | 121 | 119 | `-0.0148` (-0.0340 to +0.0132) |
| 1789–1815 | 461 | 326 | 332 | `-0.0276` (-0.0767 to +0.0016) |
| 1816–1905 | 214 | 138 | 138 | `-0.0290` (-0.0518 to -0.0117) |

## How well each model predicted

| Model | Winners named, of 299 with a rated commander | Log loss | Brier | Winners named, of all 995 | Log loss | Brier |
|---|---:|---:|---:|---:|---:|---:|
| Equal chances | — | `0.6931` | `0.2500` | — | `0.6931` | `0.2500` |
| Troop numbers only | 196 | `0.6551` | `0.2313` | 618 | `0.6690` | `0.2376` |
| + nations | 214 | `0.5666` | `0.1906` | 673 | `0.6137` | `0.2109` |
| **+ commanders: the whole model** | 224 | `0.5185` | `0.1717` | 680 | `0.5911` | `0.2025` |

A winner counts as named if he had been given more than an even chance. For log loss and Brier score, lower is better.

## Compared with v8's own tests

The change from names in the same battles, in log loss per battle, with 95% intervals. A minus sign is a gain.

| Battles | Number | Only earlier years known | All other years known (v8) | All other decades known (v8) |
|---|---:|---|---|---|
| with a rated commander | 299 | `-0.0482` (-0.0790 to -0.0118) | `-0.0764` (-0.1112 to -0.0142) | `-0.0398` (-0.0766 to +0.0119) |
| the same without Napoleon's | 245 | `-0.0249` (-0.0516 to -0.0025) | `-0.0411` (-0.0741 to +0.0008) | `-0.0122` (-0.0462 to +0.0209) |
| all | 995 | `-0.0226` (-0.0417 to -0.0075) | `-0.0357` (-0.0617 to -0.0152) | `-0.0198` (-0.0317 to -0.0047) |
| all without Napoleon's | 929 | `-0.0158` (-0.0295 to -0.0054) | `-0.0247` (-0.0453 to -0.0090) | `-0.0121` (-0.0244 to -0.0001) |

v8's own tests also knew later years. That gives names the hint, but it also tells both models more about everyone. So the columns differ for both reasons.

## Do ratings from earlier years hold?

Every battle of a rated commander counts. Promised is his chance minus that of an average commander in his place. Came is his result, 1 or 0, minus the same chance of an average commander. If he is rated below average, both count the other way round. If the ratings are worth what they promise, one win comes for each one promised. If they are worth nothing, none does.

| Battles | Number | Commanders | Promised | Came | Came for each promised (95% interval) |
|---|---:|---:|---:|---:|---|
| all | 299 | 88 | 35.9 | 35.6 | 0.99 (0.55 to 1.54) |
| without Napoleon's | 245 | 83 | 21.2 | 19.5 | 0.92 (0.16 to 1.75) |

The first line, split by how a commander was rated, in wins more or fewer than with average commanders in the same places:

| Rated by earlier years | Cases | Promised | Came |
|---|---:|---:|---:|
| above average | 317 | +33.3 | +39.5 |
| below average | 72 | -2.5 | +3.9 |

The commanders with at least 10 such battles:

| Commander | Battles once rated | Won | Expected with him | Expected with an average commander |
|---|---:|---:|---:|---:|
| Napoleon | 51 | 43 | 39.1 | 26.9 |
| Masséna | 20 | 11 | 11.7 | 11.7 |
| Soult | 18 | 7 | 7.3 | 7.2 |
| Archduke Karl | 14 | 6 | 5.2 | 4.0 |
| Wellington | 14 | 14 | 11.3 | 9.2 |
| Frederick the Great | 11 | 8 | 7.3 | 5.6 |
| Eugene of Savoy | 10 | 7 | 5.5 | 4.3 |
| Moreau | 10 | 7 | 6.6 | 5.8 |

## A closer look

This part was worked out after the run.

**Mostly since 1789.** The battles with a rated commander by period:

| Period | Number | Gain from names | Shuffled lists that did worse |
|---|---:|---:|---:|
| 1619–1700 | 33 | +0.4 | 13 of 19 |
| 1701–1788 | 45 | +0.4 | 16 of 19 |
| 1789–1815 | 202 | +11.4 | 19 of 19 |
| 1816–1905 | 19 | +2.1 | 19 of 19 |

In the 78 battles before 1789 the gain is only +0.8, and 2 of 19 shuffled lists gained more. That is no evidence against names, because so few battles could not show much. But for commanders such as Turenne, Eugene of Savoy or Frederick the Great the test leaves the question open.

**Not one man's work, but Napoleon counts most.** He commanded in 54 of the 299 battles, and they bring +8.3 of the +14.3. If one more commander is left out with him, whoever he is, the names still gain more than all 19 shuffled lists. The gain is then smallest without Wellington (+4.2).

**Ratings below average show nothing.** Earlier years put a commander below average in only 72 of 389 cases, and mostly by little. If results had no influence on who fights again, it would be about half, as in the invented worlds. So men with a poor record rarely got another battle, as the [check on hidden years](bodart-wins-above-average-v1.md#why-men-below-average-did-better-than-promised) had shown before. Those 72 cases should have brought 36.6 wins with these commanders and 39.1 with average ones. They won 43. Luck alone moves such a number by about 4, so this may be chance. It is no evidence that a rating below average means anything.

## Are the chances right?

| Favourite's chance | Battles | Favourites that should win | Favourites that won |
|---|---:|---:|---:|
| 50% to 60% | 337 | 185 | 181 |
| 60% to 70% | 260 | 169 | 179 |
| 70% to 80% | 213 | 159 | 164 |
| 80% to 90% | 139 | 117 | 115 |
| 90% to 100% | 46 | 43 | 42 |

## Where the names helped and hurt most

The chance given to the side that won.

| Battle | Winner | Loser | Troops, winner : loser | Earlier battles known, winner : loser | Without names | With names |
|---|---|---|---:|---:|---:|---:|
| Möckern (1813) | Wittgenstein | Eugène de Beauharnais | 24,000 : 50,000 | 5 : 5 | 19% | 48% |
| Vauchamps (Etoges) (1814) | Napoleon | Blücher | 11,000 : 16,000 | 49 : 4 | 25% | 59% |
| Château-Thierry (1814) | Napoleon | Yorck | 20,000 : 30,000 | 49 : 3 | 24% | 56% |
| Craonne (1814) | Napoleon | Blücher | 40,000 : 100,000 | 49 : 4 | 27% | 58% |
| Dresden (1813) | Napoleon | Schwarzenberg | 100,000 : 200,000 | 42 : 3 | 32% | 63% |
| Laon (1814) | Blücher | Napoleon | 100,000 : 50,000 | 4 : 49 | 81% | 49% |
| Leipzig (1813) | Schwarzenberg | Napoleon | 325,000 : 175,000 | 3 : 42 | 66% | 35% |
| Peterswalde (Pirna, Hellendorf, Arbesau, Nollendorf, Kninitz) (1813) | Schwarzenberg | Napoleon | 160,000 : 100,000 | 3 : 42 | 62% | 31% |
| Reichenbach (1762) | Duke of Brunswick-Bevern | Daun | 16,000 : 32,000 | 2 : 4 | 44% | 22% |
| Höchst (1795) | Clerfayt | Jourdan | 42,000 : 60,000 | 5 : 5 | 43% | 21% |

All battles are in the [table](../artifacts/bodart-forward-test-v1.csv).

## What the test could show

The test was tried on invented winners before the design was fixed. The table gives the middle gain, with the lowest and highest.

| Battles | Commanders do not matter (20 worlds): gain | v8 is right (20 worlds): gain | Above every world in which commanders do not matter | Shuffled lists that did worse than the real names |
|---|---|---|---:|---:|
| with a rated commander | -0.9 (-4.3 to +3.4) | +9.6 (-2.2 to +34.6) | 17 of 20 | 18 of 20 |
| the same without Napoleon's | -1.2 (-3.8 to +2.6) | +5.7 (-2.3 to +25.7) | 18 of 20 | 18 of 20 |
| all | -2.5 (-7.5 to +7.1) | +12.0 (+1.5 to +38.2) | 15 of 20 | 20 of 20 |
| all without Napoleon's | -2.6 (-7.7 to +6.2) | +8.0 (+0.8 to +29.3) | 15 of 20 | 20 of 20 |

In worlds in which v8 is right, 1.19 wins came for each one promised (-1.02 to 1.81). The real gains are averages over 10 passes for each model. More passes would move the first one by about 0.4.

## Limits

- A name also stands for an army, a staff and the opponents a man met. The test shows whether names carry information, not why.
- The form of the model was chosen with all battles in view. Only its numbers come from the past alone.
- In the early years the model knows little. One that knows all other years can do better.
- Battles of the same year are hidden together, because Bodart's dates have not all been checked. So the model does not use what happened a month earlier.
- Bodart (1908) is the only source. He chose his battles knowing how they had ended. If he listed small victories of famous commanders more readily than their small defeats, that favours names here too.

## Provenance

- Design: [`docs/bodart-forward-test-v1.md`](../docs/bodart-forward-test-v1.md)
- Battles: [`data/bodart/ratings-v8/cohort.json`](../data/bodart/ratings-v8/cohort.json); names: [`artifacts/bodart-ratings-v8.json`](../artifacts/bodart-ratings-v8.json)
- Invented worlds: [`data/bodart/forward-test-v1/simulation.json`](../data/bodart/forward-test-v1/simulation.json)
- Every battle: [`artifacts/bodart-forward-test-v1.csv`](../artifacts/bodart-forward-test-v1.csv); full run, with the chances of every pass: [`artifacts/bodart-forward-test-v1.json`](../artifacts/bodart-forward-test-v1.json)
- Base Git commit before the run: `e17530c37505aba19f1f8c7e4fedfabda316aee7`

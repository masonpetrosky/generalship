# One test on every battle the model has never seen (`bodart-final-test-v1`): fixed design

**Status:** fixed design, committed before the reserved battles were read for it and before any prediction for a new battle
was compared with its result.

## 1. Questions

[`bodart-spreads-v1`](bodart-spreads-v1.md) chose the model for the next ratings, v8, on v7's 888 battles. This test asks how
that model does on battles it has never seen:

1. Do commander names help to predict who won?
2. Is the whole model better than troop numbers alone?
3. Is it better than v7's model?

The first question is the main one. On 2026-12-22 the owner agreed to include the entries of 1814–1815 that were reserved for
one final test. They can serve only once. v8 is built afterwards, from all battles.

## 2. The new battles

| Battles | Number |
|---|---:|
| [Two or more commanders on one side](research-log.md#joint-commands-ready-for-v8-2026-12-22) | 31 |
| [On the last 30 pages](research-log.md#the-last-30-pages-2026-12-22) | 38 |
| Reserved, 1814–1815 | at most 40 |

The reserve has 52 entries. 40 of them are land battles by [v7's entry rule](bodart-ratings-v7.md#3-battle-list), which looks at
the heading only. The other 12 are sieges, stormings and blockades, which the ratings do not use.

**How the reserved battles enter.** All 40 are read from the scans of pp. 469–490, which are already here, and compared with the
older transcription. The rules are those of v7:

- A battle counts if Bodart names a winner, at least one commander for each side, and a troop total for each side or parts that
  add up to one. A side may have several commanders.
- A man is the index entry that lists the page and whose surname is in the printed name. What this does not settle is decided by
  hand, with the reason on record.
- A side takes the first nation Bodart names for it. If he prints only "Verbündete" (allies), it gets v7's code for that.
- Battles that cannot be used are listed with the reason.

**Two men kept apart.** One index entry may stand for two men named Leslie, at Marston Moor (1644) and at Dunbar (1650), and one
for two named Fairfax, at Marston Moor and at Naseby (1645). No source here settles it. As v7 did in such a case, the test treats
them as different men.

## 3. The old battles

v7's 888, with one troop number corrected: at Lutternberg (1762) the losers had 13,000 men, not 18,000.

## 4. Models

All four are fitted to the old battles only and then give every new battle a chance.

| Model | What it knows | Spreads |
|---|---|---|
| Troop numbers only | the ratio of the two sides | none |
| + nations | also each nation, lasting and at the time | estimated |
| **+ commanders: the new model** | also each commander, lasting and in one year | estimated |
| v7's model | troop numbers, nation and commander | assumed: 1.0 and 0.5 |

The first three are the model of [`bodart-spreads-v1`](bodart-spreads-v1.md#2-model) with fewer or more parts. Their chances are
averages over 1,000 draws from 8 chains. v7's model predicts with its best estimates, as published. A side with several
commanders counts as the average of their ratings.

## 5. The test

Each question compares the new model with one rival: the model with nations but no commanders, troop numbers only, and v7's. The
gain is how much lower the new model's log loss is, summed over the new battles.

**Yes** means that the gain is above zero and larger than in at least 95% of 10,000 worlds in which the rival is right. In such a
world the winners of the new battles are drawn from the rival model, with its uncertainty. If the rival is right, a yes comes up in
at most 5% of cases.

## 6. Rules fixed in advance

**What the report says about commanders:**

| All new battles | Without Napoleon's battles | The report says |
|---|---|---|
| yes | yes | Commander names help to predict battles the model had never seen, and not only because of Napoleon. |
| yes | no | Commander names help to predict battles the model had never seen. Without Napoleon's battles this is not shown. |
| no | no | This test does not show that commander names help to predict new battles. |
| no | yes | This test does not show that commander names help to predict new battles. They pass without Napoleon's battles, but the rule counts all. |

**About the other two questions,** all new battles count:

- The whole model is clearly better here than troop numbers alone. Or: The whole model is not clearly better here than troop
  numbers alone.
- The new model is clearly better than v7's. Or: Whether the new model is better than v7's stays open. Or, by the next rule: The
  new model is clearly worse than v7's, so v8 keeps v7's model.

**What v8 uses.** By the rule of `bodart-spreads-v1` it is the new model. One result changes that: the new model does worse here
than v7's, by more than in 95% of the worlds in which the new model is right. v8 then keeps v7's model.

**Whatever the result,** v8's report states it in its opening.

## 7. What the test can show

A rehearsal used the 69 new battles and, in place of the reserved ones, 40 battles of 1812–1813. The models were fitted to the old
battles of all other years, and the winners of the 109 were invented. How often each question was answered with yes:

| If this model is right | Commander names help | without Napoleon | Better than troop numbers | Better than v7's |
|---|---:|---:|---:|---:|
| Troop numbers only | 1% | 7% | 1% | 3% |
| + nations | 5% | 5% | 85% | 53% |
| v7's model | 16% | 15% | 79% | 5% |
| The new model | 49% | 45% | 97% | 75% |

- **The main question is close to a coin toss even if the new model is right.** A no would therefore say little.
- A yes to the second question says nothing about commanders: nations alone would bring it about.
- v8 would go back to v7's model in 5% of cases if the new model is right, and in 68% if v7's is.
- A sharper test was looked for. Predicting the battles in order of time, each also from the new ones before it, made no clear
  difference: 54% against 50% in a longer rehearsal, and 39% against 43% without Napoleon.

The same figures are worked out for the real list, and published, before the run.

## 8. Also reported, deciding nothing

- Log loss, Brier score and the number of battles called right for every model, per battle and with decades weighted equally;
  equal odds and the old list's share of wins as further comparisons.
- The same for each group: the 31, the 38 and the three campaigns the reserve is divided into. The reserve's
  [own rules](napoleonic-methods-v1.md) ask for this and warn against reading significance into three campaigns.
- The same for battles in which the old list knows a commander on both sides, one side or neither.
- The battles for which the names helped and hurt most.
- **Shuffled names.** The new model is fitted again with the commander names of the old battles shuffled 999 times among one
  nation's sides in the same decade, its spreads held at their estimates. The report says how many of the shuffles the real names
  beat. In the rehearsal they beat 95% of them in 40% of the worlds in which the new model is right (25% without Napoleon), and in
  3% (4%) of those in which names mean nothing.

## 9. Order of work

Each step is pushed before the next begins.

1. This design, the code and its tests.
2. The list of new battles, with the reserved ones read.
3. Every prediction, and what the test can show on the real list. This step does not use who won a new battle.
4. The single comparison with the winners.

After step 3 nothing changes any more. If a mistake in the list turns up later, the result stands and the mistake is reported
beside it.

## 10. What was already seen

- The winners of the 69 were seen while their pages were read. One count was displayed by mistake: the larger side won 25 of the 38
  battles on the last pages.
- Another slip: while the layout of the report was tested, sample tables with invented winners showed the chances that cut-down
  versions of the models give to 20 of the 69. The models, the test and the rules were final by then and have not been changed
  since. No score against real winners was worked out.
- No list since v6 contains any of the new battles. One of them, Melegnano (1859), was in v1 to v5 and three studies of that time,
  with another losing commander. Four of 1806–1811 were in two early studies of troop numbers alone.
- The battles of 1814–1815 are famous. Their entries were transcribed in October 2026, and the battles have been researched since.
  "Reserved" means that no model has used them, not that nobody knows them. Anyone can guess that a model with a high rating for
  Napoleon will do well in 1814. That is why the rules are fixed first, and why every answer is also given without his battles.

## 11. Limits

- A yes says that names carry information, not why. A name also stands for an army, a staff and the opponents a man met.
- 62 of the 69 are from years that the old list also covers. The test is about unseen battles, not about the future.
- Bodart is the only source, and he lists only battles he judged important.
- The work is primary-verified.

## 12. Files

In `data/bodart/final-test-v1/`: `readings.json` (the reserved battles), `decisions.json` (names and nations settled by hand,
men kept apart, battles left out), `battles.json` (the list) and `predictions.json`. The code is
`generalship/bodart_final_test.py`: `--prepare`, `--predict` and `--run` are steps 2 to 4, and the default action checks what
exists.

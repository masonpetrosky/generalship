# Forward test of commander names (`bodart-forward-test-v1`): fixed design

**Status:** fixed design, committed before any real battle was predicted in this way.

## 1. Questions

[v8](bodart-ratings-v8.md) was tested on years and decades hidden from the model. All other years were known to it, later
ones too. That gives commander names a [hint](../artifacts/bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests),
found only afterwards: a commander who loses a battle is often not given another, so one known from later years had
probably won. On 2026-12-22 the owner chose a test without this hint, in which every battle is predicted from earlier ones
only.

1. Do a commander's earlier battles help to predict his next ones?
2. Do ratings from earlier years alone keep their promise, counted in wins above an average commander?

v8 does not change. Its report and the interactive explorer will say what came out, whatever it is.

## 2. How the battles are predicted

The 995 battles of v8 are taken in order of time. For each of the 169 years with a battle, from 1619 to 1905, the model

1. knows the winners of all earlier years, and nothing that came later, not even which battles were fought;
2. predicts every battle of the year from its troop numbers, nations and commanders;
3. then learns who won them.

Battles of the same year are hidden together. Only about half of Bodart's dates have been checked against the scans, so
the order within a year is not certain.

| Model | What it knows |
|---|---|
| **With names** | v8's model: troop numbers, nations (lasting and at the time) and commanders (lasting and in one year) |
| **Without names** | the same without commanders |
| Troop numbers only | for comparison |

Each model estimates everything from the past, anew for every year: what troop numbers count for, how much nations and
commanders differ, how fast a nation's strength changes, and every rating. Its [assumptions](bodart-ratings-v8.md#2-model)
are v8's.

**Computation.** v8's sampler goes on from year to year. After each year it drops 10 steps (300 at the very start). Then it
keeps 365 steps times the root of the year's share of all battles so far, but at least 20. At every step kept, the chances
are averaged over all possible ratings instead of drawing one set, which makes them much less noisy. On a small invented
list this gave the same chance as v8's own way (0.735 ± 0.001, against 0.738 ± 0.004). The run makes 10 passes through all years
with names, 10 without, 2 with troop numbers only, and 19 with shuffled names (section 4).

## 3. Which battles decide

| Battles | Number | Without Napoleon's |
|---|---:|---:|
| **With a rated commander:** at least 3 of his battles lie in earlier years | 299 | 245 |
| Only commanders with one or two earlier battles | 249 | 245 |
| Nobody known yet | 447 | 439 |
| All | 995 | 929 |

The first group decides. v8 ranks commanders only from 3 battles on, too, and in the trial this group was the clearer test
(section 5). Two thirds of its battles were fought between 1790 and 1819. Where nobody is known, names can only help
indirectly: the model knows which earlier wins to credit to a commander and which to his nation. That says nothing about the
man. All 995 battles together get the same test, so that the report can tell these two ways apart.

## 4. The rule

The **gain** is the log score with names minus the log score without them, added up over the battles. At +3 the real winners
are 20 times as probable with names as without. Names pass on a set of battles if their gain is above zero and larger than

1. in each of 20 invented worlds in which commanders do not matter (section 5), and
2. with each of 19 shuffled lists, in which the commanders are dealt out at random among the sides of the same nation in the
   same decade.

The first condition asks whether chance can explain the gain. The second asks whether the form of the model can, whatever the
names. If names mean nothing, each is met in about 1 of 20 cases. The gain compared is that of one pass, averaged over all
passes, because every invented world and every shuffled list has one pass only. The marks of the first condition are fixed
now:

| Battles | The gain has to be above |
|---|---:|
| with a rated commander | +3.37 |
| the same without Napoleon's | +2.61 |
| all | +7.06 |
| all without Napoleon's | +6.23 |

**Question 1.** The report opens with one of these:

| Names pass | The report says |
|---|---|
| with a rated commander, also without Napoleon's battles | A commander's earlier battles help to predict his next ones, and not only in Napoleon's case. |
| with a rated commander, but not without Napoleon's battles | A commander's earlier battles help to predict his next ones. Without Napoleon's battles this is not shown. |
| only on all battles | This test does not show that a commander's earlier battles help to predict his next ones. Commander names do improve the predictions of all battles together. That can come from knowing better which wins to credit to a nation. |
| on neither | This test does not show that commander names help to predict a battle when only earlier years are known. |

Then it compares the gain in battles with a rated commander with the 20 invented worlds in which v8 is right (section 5). n is
the number of them that gained more:

| n | The report says |
|---|---|
| 3 to 17 | The gain is about as large as expected if v8 is right: n of 20 lists with winners invented by v8's rules gained more. |
| 18 or 19 | The gain is smaller than expected if v8 is right: n of 20 lists with winners invented by v8's rules gained more. |
| 20 | The gain is smaller than for all 20 lists with winners invented by v8's rules, so v8 probably makes too much of names. |
| 0 to 2 | The gain is larger than expected if v8 is right: n of 20 lists with winners invented by v8's rules gained more. |

**Question 2.** Every battle of a rated commander promises a difference: his chance minus that of an average commander in his
place, both from earlier years alone. What came is his result, 1 or 0, minus the same chance of an average commander. If he
is rated below average, both count the other way round. This is the check of
[wins above average](bodart-wins-above-average-v1.md#3-the-check-on-hidden-years), now without later years. The report gives how
many wins came for each one promised, with a 95% interval from resampling whole decades 2,000 times. If names pass on battles
with a rated commander, the interval decides what the report says:

| 95% interval of the ratio | The report says |
|---|---|
| above 0, with 1 inside | Ratings from earlier years alone keep their promise in later battles. |
| above 0 and below 1 | Ratings from earlier years alone are worth something in later battles, but less than they promise. |
| above 1 | Ratings from earlier years alone are worth even more in later battles than they promise. |
| reaches 0 | Whether ratings from earlier years alone keep their promise in later battles is not certain. |

If names do not pass there, the report uses the last sentence whatever the interval. The interval alone is not strict enough:
in 2 of the 20 worlds in which commanders do not matter it would have spoken for the ratings.

## 5. The test tried on invented winners

40 worlds were invented on v8's list, with its real names, nations, years and troop numbers but invented winners. The real
winners were taken out of the list first. In 20 worlds **v8 is right**: how much troop numbers count, how far commanders and
nations differ and how fast nations change are all taken from one saved draw of v8. In 20 others **commanders do not
matter**: the same, but with no differences between commanders. Each world had one pass with names and one without. Those in
which v8 is right also had one with shuffled names.

| Battles | Commanders do not matter (20 worlds): gain | v8 is right (20 worlds): gain | Above every world in which commanders do not matter | Shuffled lists that did worse than the real names |
|---|---|---|---:|---:|
| with a rated commander | -0.9 (-4.3 to +3.4) | +9.6 (-2.2 to +34.6) | 17 of 20 | 18 of 20 |
| the same without Napoleon's | -1.2 (-3.8 to +2.6) | +5.7 (-2.3 to +25.7) | 18 of 20 | 18 of 20 |
| all | -2.5 (-7.5 to +7.1) | +12.0 (+1.5 to +38.2) | 15 of 20 | 20 of 20 |
| all without Napoleon's | -2.6 (-7.7 to +6.2) | +8.0 (+0.8 to +29.3) | 15 of 20 | 20 of 20 |

Each cell of the second and third column holds the middle gain, with the lowest and highest.

- **If v8 is right, the test will probably show it.** By the full rule, with one shuffled list instead of 19, the report would
  have opened with its first sentence in 17 of 20 worlds and with its last in 3. So a "not shown" can also come out if v8 is
  right.
- **Battles with a rated commander are the clearer test.** Their gain was above the mark in 17 worlds, that of all battles
  in 15.
- **Promises:** if v8 is right, 1.19 wins came for each one promised (middle value; -1.02 to 1.81). The report would have
  said that ratings keep their promise in 12 worlds, that they are worth more in 2, and that it is not certain in 6.
- **What the trial changed.** At first all battles with a commander known from earlier years were to decide, and the interval
  alone was to answer the second question. Both were changed during the trial, on invented winners only.

## 6. What the report gives

- **The result** by the rule above, and where the gain comes from: by how well the commanders were known, and by period.
- **How well each model predicted,** and whether the chances were right.
- **The same battles in v8's own tests,** in which later years were known.
- **The promises of the ratings,** in all and for each commander with at least 10 battles once rated.
- **The battles** in which names helped and hurt most. All 995 are in the table.
- **Precision:** how far more passes would move the gain.

## 7. What was already seen

- v8's ratings, its tests on hidden years and decades, and what is left of them without the hint: a gain of 0.0206 per battle
  for other years and 0.0119 for other decades, both with intervals that include zero.
- The [one test on 107 unseen battles](../artifacts/bodart-final-test-v1.md), in which names gained 0.0904 per battle. An
  unpublished split shows that most of it came from the 46 battles in which the commanders of both sides were known. The model
  there also knew later years.
- An unpublished split of v8's test on other years. In the 149 battles whose commanders were known from earlier years only,
  names gained 0.007 per battle. In the 399 whose commanders were known from both earlier and later years, they gained 0.065.
  A small gain here would therefore be no surprise.
- No real battle had been predicted from earlier years alone when this design was pushed.

## 8. Limits

- **Names stand for more than the man:** also for an army, a staff and the opponents he met. The test shows whether names
  carry information, not why.
- **The form of the model was chosen with all battles in view.** Only its numbers come from the past alone.
- **The model knows little in the early years.** One that knows all other years can do better, so this test is harder for names
  than v8's, apart from the hint.
- **A "not shown" is no proof** that names are worthless (section 5).
- **Bodart chose his battles knowing how they had ended.** If he listed small victories of famous commanders more readily than
  their small defeats, that favours names here too. The other limits of [v8](bodart-ratings-v8.md#8-limits) also remain.
- The work is primary-verified.

## 9. Files

`data/bodart/forward-test-v1/simulation.json` holds the invented worlds. The code is `generalship/bodart_forward_test.py`:
`--prepare` repeats the trial, `--run` makes the single run, and the default action checks it.

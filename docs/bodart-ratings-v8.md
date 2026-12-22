# Bodart ratings v8 (`bodart-ratings-v8`): fixed design

**Status:** fixed design, committed before any model was fitted to this battle list.

## 1. Decision

On 2026-12-22 the owner chose to build v8 after the [final test](bodart-final-test-v1.md). Its rules decide
the model: v8 uses the new model of the [spreads study](bodart-spreads-v1.md), because that model did clearly
better than [v7](bodart-ratings-v7.md)'s on 107 battles neither had seen. The battle list now holds every
usable land battle of Bodart's book.

v8 replaces v7 as the current ratings, whatever its scores turn out to be. v7, its run and its documents do
not change.

## 2. Model

The model of the [spreads study](bodart-spreads-v1.md#2-model), unchanged. The log-odds that side A wins are a
sum of parts, each for A minus the same for B:

| Part | What it is | Spread |
|---|---|---|
| Troop numbers | slope × log(troops of A / troops of B) | slope prior SD 10 |
| Nation, lasting | one value per nation | estimated |
| Nation, at the time | one value per nation and year; the link between two years halves with every half-life | estimated, and so is the half-life |
| Commander, lasting | one value per commander | estimated |
| Commander, in one year | one value per commander and year, unrelated from year to year | estimated |

Beforehand, every spread from 0 to 2 is taken to be equally likely, and so are half-lives of 1, 2, 4, 8, 16,
32 and 64 years. All ratings, spreads and the half-life are estimated together by drawing from their joint
distribution given the results.

**Several commanders on one side.** Such a side counts as the average of its commanders, because Bodart does
not say who did what. The final test used the same rule.

**What is ranked.** The lasting part of a commander: what he shows year after year. As before, commanders need
at least 3 battles and are ranked only against others they are linked to. Everyone who commanded in one battle is
linked, against the others or beside them.

## 3. Battle list

### Entry rule

[v7's rule](bodart-ratings-v7.md#entry-rule) with two changes:

- a side may have several commanders, as long as Bodart names them;
- the 52 entries of 1814–1815 are no longer kept back, because the final test has used them.

### Every land battle found in the book

| Land battles | 1,042 |
|---|---:|
| In v8 | 995 |
| No troop number for one side | 24 |
| No commander named for one side | 18 |
| Undecided | 5 |

No battle is missing any more for want of a scan, because of a shared command or because it was kept back. The
total is v7's 1,041 and Malplaquet (1709), which the machine-read list of headings had missed. That list may
have missed others. `cohort.json` names every battle left out, with the reason.

### Changes from v7

- **107 new battles,** the ones of the final test: 38 of 1814–1815, 38 from the last 30 pages without a scan,
  and 31 with several commanders on one side. Counting those among the other new battles, 38 battles now
  have a shared command.
- **13 battles checked.** v7 held them from machine-read text. Their pages are now read. One troop number was
  wrong: at Lutternberg (1762) the losers had 13,000 and not 18,000.
- No commander, nation, year or result of v7's 888 battles changes.

All 995 battles have troop numbers checked against the page or an image-checked transcription. Losses are known
for both sides in 934.

## 4. Commanders and nations

Every man is matched to Bodart's printed index [as in v7](bodart-ratings-v7.md#4-commanders). The decisions made
by hand for the new battles were fixed before the final test and are kept. One of them: Leslie and Fairfax at
Marston Moor (1644) stay apart from the index entries with these names, because nothing shows that they are the
same men.

The list has 982 commanders in 196 networks. 186 have at least 3 battles; v7 had 167, and all of them are still
ranked. The largest network grows from 219 commanders to 293, 90 of them ranked. It now also includes the wars
of Frederick the Great.

Nations follow v7's codes. One is new, the Confederation of the Rhine, which makes 44.

## 5. What is fitted and reported

One run, after this design, the code and the battle list are pushed. Each fit is a set of chains of random draws:

| Fit | Battles | Chains | Steps (dropped at the start) |
|---|---:|---:|---:|
| **v8** | 995 | 8 | 3,000 (500) |
| Without nations: the spreads of both nation parts held at 0.01 | 995 | 4 | 2,400 (400) |
| Without shared commands | 957 | 4 | 2,400 (400) |
| Without Napoleon's battles | 929 | 4 | 2,400 (400) |
| v7's assumed spreads: nations 1.0, commanders 0.5, the parts for single years at 0.01 | 995 | 4 | 1,200 (200) |

The report gives:

- **the ranking:** each ranked commander's estimate (the mean of the draws), its 95% interval (the mean ± 1.96
  standard deviations), his rank by the estimate, and the places between which he stands in 95% of 1,000 saved
  draws;
- **what changed from v7:** the commanders v7 did not rank, and whose place changed most. The fit with v7's
  assumed spreads shows whether the new battles or the new model moved him;
- the estimated spreads, the lasting part of each nation with at least 10 battles, and how well the chains agree;
- **how well it predicts:** the result of the final test, and log loss and Brier score for battles of other
  decades and of other years. For these, the winners of one decade or one of 20 groups of years are hidden from the
  model. The models are those of the final test: troop numbers only, those plus nations, v7's model and the new one;
- how much the order changes in the four other fits;
- v5's graded model on the 900 battles with one commander on each side and both losses.

## 6. Rules fixed in advance

**The opening** repeats the sentences that the final test's design fixed for its result: "Commander names help to
predict battles the model had never seen, and not only because of Napoleon. The whole model is clearly better here
than troop numbers alone. The new model is clearly better than v7's."

Those battles were close in time to battles the model knew. The opening therefore adds a sentence about distant
years. It depends on how the log loss for battles of other decades changes when commanders are added to troop
numbers and nations:

| Change per battle | 95% interval (resampling decades) | The report says |
|---|---|---|
| below zero | below zero | They also help to predict decades the model was not told about. |
| below zero | includes zero | Whether they help to predict decades the model was not told about is not certain. |
| zero or above | any | They do not help to predict decades the model was not told about. |

**If the new model predicts worse than v7's** on this list, for other decades or for other years, the opening
says so.

**If the chains do not agree well enough,** the report says so beside the spreads. The mark is a ratio of Gelman
and Rubin above 1.05 for any spread, the slope or any commander's estimate.

## 7. What was already seen

- The winners of all 995 battles are known. The model was fitted to v7's 888 and compared once with the 107
  others. The scores for other decades and years are therefore no fresh evidence, and no unseen battle is left.
- No model was fitted to the 995 battles together before this design was pushed. The code was tried on
  invented winners.
- With v7's spreads, the new method gives v7's order on v7's list almost exactly: the rank correlation is
  0.998, and nobody moves by more than 4 places. The fit with v7's spreads can therefore stand for v7's model.

## 8. Limits

- One compiler, who chose the battles he thought important.
- A commander's lasting part is all that stays with him after the other parts. It includes a good staff, a
  well-trained army or easy opponents. It is not a measure of skill, and nothing here is a causal effect.
- All commanders share one spread, and so do all nations, whatever their century.
- Bodart's totals often include troops that did not fight.
- The work is primary-verified: the agent that read the pages also checked them.

## 9. Files

`data/bodart/ratings-v8/cohort.json` holds the battle list and the battles left out, `names.json` the reading
names of newly ranked commanders. The readings and decisions behind the new battles are in the same folder and in
`data/bodart/final-test-v1/`. The code is `generalship/bodart_ratings_v8.py`: `--prepare` builds the list, `--run`
makes the single fit, and the default action checks it.

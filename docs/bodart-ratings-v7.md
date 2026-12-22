# Bodart ratings v7 (`bodart-ratings-v7`): fixed design

**Status:** fixed design, committed before any model was fitted to this battle list.

## 1. Decision

On 2026-12-22 the owner chose to build v7 once the
[page readings](bodart-page-readings-v1.md) were finished. The model stays as it is in
[v6](bodart-ratings-v6.md). The battle list is completed and corrected, and every commander is
matched to Bodart's printed index.

v7 replaces v6 as the current ratings whatever its scores turn out to be, because the corrections
stand on their own. v6, its run and its documents do not change.

## 2. Model

Unchanged from [v6](bodart-ratings-v6.md#2-model): the log-odds of winning are the sum of troop
numbers (slope prior SD 10), nation (1.0) and commander (0.5). Commanders with at least 3 battles
are ranked, and only against others linked to them by a chain of opponents.

## 3. Battle list

### Entry rule

One rule now covers the whole book. A battle enters if:

- its heading says `SCHLACHT`, `TREFFEN` or `GEFECHT`, alone or beside another word, such as
  `ÜBERFALL und TREFFEN` (surprise attack and battle). Sieges, stormings, naval battles and
  `KÄMPFE` (fights) stay out;
- Bodart names a winner;
- he names exactly one commander for each side. An office without a name, such as "the Pasha of
  Erlau", counts only if his index lists it as a commander;
- he prints a troop total for each side, or parts that add up to one. The total is used even where he
  also prints how many fought;
- it is not one of the 52 entries of 1814–1815 reserved for the final test;
- it was read from a page scan or an image-checked transcription, unless v6 already had it.

**Mixed headings are the one new choice.** The first list, for 1792–1815, refused them, while the
lists for 1618–1697 took them. v6 has four, v7 has 38. One of the checks in section 6 leaves them
out.

### Every land battle found in the book

| Land battles | 1,041 |
|---|---:|
| In v7 | 888 |
| Reserved for the final test | 40 |
| On a page without a scan here | 40 |
| Two or more commanders on one side | 33 |
| No troop number for one side | 18 |
| No commander named for one side | 17 |
| Undecided | 5 |

The total comes from the machine-read list of headings, plus Francavilla (1719), which that list had
missed. It may have missed others. The other 12 reserved entries are not headed as land battles.
`cohort.json` names every battle left out, with the reason.

v6's report says that 66 battles are missing from it by mistake. That is too low. It counted only
battles whose troop numbers the machine had read, so it missed others such as Leipzig,
Malojaroslavets and Abukir.

### Changes from v6

- **215 new battles:** 145 from the page readings (1716–1905) and 70 read for v7 (1700–1813). Of these
  215, v6 knew both commanders in 59, one in 92 and neither in 64.
- **One battle leaves:** Mentana (1867), where two men commanded the winners.
- **133 shared battles** take their names, troop numbers and losses from the page. 21 of them had a
  wrong troop number in v6.
- **Losses:** 825 battles now have them for both sides, against 456 in v6. Most come from the pages.
  For 51 battles of 1792–1815 the transcription was right, but an earlier step had failed to take
  over the losses. One loss was wrong: at Wolkowisk (1812) v6 has the subtotal of 1,300 instead of
  the total of 1,800.
- **Still unchecked:** 13 battles whose pages have no scan here. They keep v6's machine-read numbers;
  11 garbled names and places were repaired by letter.

875 battles have troop numbers checked against the page or an image-checked transcription. As an extra
check, stored losses were compared with the percentages Bodart prints beside them. That is how
Wolkowisk was found. The other mismatches are his own: some percentages count only the troops that
fought, and some are slips.

## 4. Commanders

v6 joined names by hand where a duplicate was noticed. v7 uses Bodart's index of commanders,
pp. 917–956, for everyone. All 1,572 entries were read from the scans.

**Rule:** a side belongs to the index entry that lists its page and whose surname is in the printed
name. 57 spellings are treated as equal, such as Wellesley and Wellington. Exactly one entry must
fit. That settles 1,660 of 1,776 sides; the other 116 are settled by hand in `identities.json`:

| Reason | Sides |
|---|---:|
| The index has no entry for the man, for example Ney or Desaix | 62 |
| The entry leaves out the page or misprints it | 44 |
| One entry covers two men | 8 |
| Two entries fit | 2 |

The entries that cover two men are Kamenskoi (Sergius and Nikolaus), O'Donnell (Enrique and José) and
perhaps Königsegg: nothing shows whether the general of 1757 is the one of 1734–1738, so he is kept
apart, as in v6.

The list has 885 commanders in 191 networks; 167 have at least 3 battles.

## 5. Nations

Battles already in v6 keep its nation codes. On the new ones a side takes the first nation Bodart
names for it, by the same map as before. Nine sides are set by hand in `nations.json`, because the map
has no pattern for them. There are 43 nations, two of them new: the two sides of the Chilean civil
war.

## 6. What is fitted and reported

One run, after this design and the battle list are pushed:

- estimates, intervals and ranks for the 888 battles;
- held-out log loss and Brier score for troop numbers only, for those plus nation, and for v7, when
  predicting other decades and other years;
- the same scores for v7 and the published v6 on the 673 battles both rated, each predicted from other
  decades;
- v6's two shuffled-name tests, repeated on the 840 battles without Napoleon;
- the order with a commander prior SD of 1.0, with a troop-number prior SD of 2, without nation, with
  checked battles only, and without mixed headings;
- v5's graded model on the 825 battles with both losses;
- the fresh test in section 7.

## 7. A fresh test of v6

The 215 new battles were never seen by v6, so they can test it as published. Its model is fitted to
its own 674 battles and predicts the new ones. A commander it does not know counts as average. The
report gives log loss and Brier score for troop numbers only, for those plus nation, and for v6.

**Test:** Napoleon is left out on both sides, which leaves 636 battles to fit and 205 to predict.
Commander names in the 636 are shuffled 999 times among one nation's battles in the same decade. The
real names must give a lower log loss on the 205 than at least 95% of the shuffles.

**It is a weak test.** This was simulated beforehand with invented winners. If v6's estimates were
exactly right, the test would pass only 22% of the time. If commanders added nothing to nation, it
would pass 5% of the time. Two other statistics were simulated and reached 17% and 25%, so the limit
is the data, not the method. A pass would be modest support, and a miss would say almost nothing.

The new battles come from the same decades, and often the same campaigns, as the old ones. The test
says nothing about other decades.

## 8. Rules fixed in advance

The opening of the report states the standing of the ranking, by v6's rule:

| Shuffled names, other years | Shuffled names, other decades | The report says |
|---|---|---|
| pass | not shown | supported for other years, not shown across decades |
| pass | pass | supported for other years, unsettled across decades |
| not shown | either | not supported |

It adds the result of the fresh test: "supported" if it passes, "inconclusive" if not. If v7 predicts
other decades less well than v6 on the shared battles, the opening says that too.

## 9. What was already seen

- v6's results are known, and 673 of the 888 battles were in it. The repeated shuffled-name tests are
  therefore mostly not new evidence.
- The winners of the new battles were seen while the pages were read. No model was fitted to the new
  list, and no prediction was compared with a new winner, before this design was pushed.
- The simulation used v6's battles and the names, nations and troop numbers of the new ones, not
  their winners.

## 10. Limits

- One compiler, who chose the battles he thought important.
- 53 battles need 29 more page scans: the 40 missing ones and the 13 unchecked ones.
- Bodart's totals often include troops that did not fight.
- Joint commands stay out, so some famous battles are missing, such as Höchstädt (Blenheim),
  Oudenarde, Rossbach and Kunersdorf.
- The work is primary-verified: the agent that read the pages also checked them.

## 11. Files

In `data/bodart/ratings-v7/`: `index.json` (the printed index), `readings.json` (108 battles read for
v7, 31 of them unusable), `losses.json`, `identities.json`, `nations.json`, `sources.json` and
`cohort.json` (the battle list and the battles left out).

`sources.json` registers 14 new page scans, downloaded on 2026-12-22 with the owner's approval: battle
pages 123, 125, 131 and 245, eight pages of the index, and two lists of victories (pp. 735 and 757) that
confirm the years of Oltenitza (1853) and Homs (1832). All other pages were already in the repository.

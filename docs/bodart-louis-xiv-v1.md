# Wars of Louis XIV compact comparison (`bodart-louis-xiv-v1`): fixed design

**Status:** fixed before the historical fit. The design, code, tests and cohort are committed first;
the single fit and its results come in a later commit. 13 of these rows are already in
`bodart-ratings-v5` and its earlier fits. No model has been fitted to the other 50.

**Question:** in Bodart's 1649–1697 section, does adding commander effects to a force-ratio model
improve predictions for years left out of the fit?

## 1. Frame

- **Section:** *Periode der Kriege Ludwigs XIV.* (later *— Türkenkrieg*), printed pp. 77–122, from
  `BL077-017` Charenton 1649 to `BL122-017` Zenta 1697. Lens 1648 (`BL077-001`) closes the previous
  section, and p. 123 opens the next.
- **Entries:** 139, of which 37 are naval. **72** are land field engagements: 46 `SCHLACHT`, 25
  `TREFFEN` and one `ÜBERFALL und GEFECHT`, on 38 pages. The rest are sieges, capitulations and
  similar events.
- **OCR limits:** the bulk table has both force totals for only 31 of the 72. Every entry is therefore
  read from its page scan, not only the `SCHLACHT` pages. No OCR-only row is used.

## 2. Scans and readings

41 page scans are added under `data/raw/bodart-louis-xiv-v1/`: 32 battle pages, one errata page
(p. 914) and eight index pages. Six battle pages (77, 85, 94, 95, 115 and 122) and 15 index pages were
already pinned. `image-checks.json` holds the reading for all 72 entries, with a note wherever the
print is unusual.

| Entry | What the page shows | What is used |
| --- | --- | --- |
| Fehrbellin 1675 | The text gives the Swedes 6,400 cavalry. Bodart's errata (p. 914) correct this to 6,400 infantry and 4,200 cavalry, 10,600 in all | 10,600; both values are recorded |
| Worcester 1651 | The printed loss percentages do not fit 9,000 lost of 16,000 | The printed total, 9,000 |
| Waitzen 1684, Gran 1685 | The winner's loss is printed as "100 M. ?" | 100, marked as queried by Bodart |
| Aghrim 1691 | The loser's loss gives prisoners only | 4,400, typed `gefg_only`, as for Chur 1799 in v5; it understates the loss |
| Fleurus 1690, Steenkerke 1692 | OCR misreads 38,000 as 88,000 and 57,000 as 67,000 | The scan values |

**Nine entries are excluded:**

| Reason | Entries |
| --- | --- |
| Two named commanders on one side | Warschau 1656, Dunkerque 1658, Camaret 1694 |
| No commander named on one side | Párkány 1663, Bothwell 1679, Zenta 1686, Kastanovic 1689, Kačanik 1690 |
| No force printed for one side | Lippa 1658 |

This leaves **63 rows**, 46 of them with losses printed for both sides.

## 3. Commander identity

Names are joined only on the evidence of Bodart's own alphabetical index. `aliases.json` covers every
commander who appears in more than one row, under more than one printed name, or in a v5 row outside
this section: 29 groups, 10 of which join different printed names. `prepare` tests each group's index
pages against its rows.

**Links to v5.** Eight commanders also have v5 rows outside this section:

| Commander | v5 label | v5 rows |
| --- | --- | --- |
| Condé | `a k prinz conde` | Rocroi, Freiburg, Allersheim, Lens |
| Turenne | `m vicomte de turenne` | Mergentheim 1645 |
| Cromwell | `cromwell` | Preston 1648 |
| Du Plessis-Praslin | `m mqs du plessis` | Cremona 1648 |
| Caracenne | `gen lt mqs de caracenne` | Cremona 1648 |
| Ludwig v. Baden | `markgf ludwig v baden` | Friedlingen 1702 |
| Eugen v. Savoyen | `pz eugen v savoyen` | Six rows, Carpi 1701 to Belgrad 1717 |
| Ginckel | `gf ginckel` | Nimwegen 1702 |

**Gaps in the index.** It omits the page for four rows: Turenne at Saint Antoine, Sobieski at Choczim,
Sidi-Achmed at Zajkány and Eugen at Zenta. It has no entry for Christian V., whose two rows are joined
only because the printed name is identical. Each case is recorded.

**Kept apart.** The index separates eight similar v5 names from commanders here. One matters for v5
itself: its label `hz karl v lothringen` joins Karl IV. (Thann 1638) with Karl V. (Bisamberg 1683).
The others are two Mercys, Scheremetjew, Créquy, Rákóczi, Prinz Karl v. Lothringen and the Erbprinz v.
Oranien. The index also gives Sinsheim 1674 and Konz 1675 to Karl V.; no second source was checked.

## 4. Models and scores

The models and scoring are those of `bodart-tyw-v1`, called through the same functions.

1. **Win or loss.** Logistic paired comparison on `x = log(force_a / force_b)` plus a commander effect
   for each side. Commander effects have prior SD 1.0 and the force slope has prior SD 2.0.
   `docs/bodart-tyw-v1.md` states a slope SD of 10.0, but the code it ran uses 2.0. This design follows
   the code, and a test checks the value.
2. **Main scores.** Leave out one year at a time (36 folds). Report log loss and Brier score, weighted
   by battle and by year, for force + command, force only and equal odds.
3. **Sensitivities.** Commander prior SD 0.5 and 2.0. The usual image-checked-only run is dropped
   because every row is checked.
4. **Graded outcomes.** Ridge regression of `m_loss` and `g_comp` on the 46 rows with losses for both
   sides, with penalties 0.25 (force) and 1.0 (commander), scored by year with RMSE and MAE.

Three summaries are added. They use the same held-out predictions and change no model:

- a bootstrap of force + command minus force only that resamples whole years (2,000 draws, seed
  `20261221`);
- the main scores on rows where at least one commander also appears in another year, since only those
  rows can test commander skill;
- each commander's summed held-out gain, to show whether a few people drive the result.

**Reading the result.** An improvement means lower log loss and Brier score than force only, under both
weightings. All four are reported whichever way they fall. There is one fit, with no tuning after it.
No outcome here admits a feature or changes v5.

## 5. Counts with v5

The report also counts how many commanders would appear in more than one calendar decade if these rows
replaced and extended v5. Nothing is fitted to the combination.

Three frozen v5 rows have an OCR year that does not fit the entries printed around them: Homs
(`BL499-015`, 1882 among entries for 1831–1832), Gettysburg (`BL532-002`, 1803) and Cedar Creek
(`BL539-019`, 1804). Their pages are not pinned, so this is a doubt and not a checked correction. The
counts use v5 as frozen and name any commander who depends on those years.

## 6. Limits

- Bodart is one compiler. Reading the scan confirms what he printed, not what happened. Nearly all his
  totals here are round thousands.
- The rows form 21 separate groups of opponents, and ratings from different groups cannot be compared.
- Commander effects are not causal: they also absorb army quality, coalition and theatre.
- The work is primary-verified. It has had no separate review.
- `bodart-ratings-v5`, all earlier cohorts, runs and raw inputs, and the 52 reserved-final 1814–1815
  entries are unchanged. Merging these rows into a v6 is a later step.

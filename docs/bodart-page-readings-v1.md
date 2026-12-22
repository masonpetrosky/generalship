# How Bodart's pages for 1716–1748, 1764–1791 and 1816–1905 were read (`bodart-page-readings-v1`)

**Status:** complete, primary-verified. The results are in the [report](../artifacts/bodart-page-readings-v1.md).
No model was fitted, and `bodart-ratings-v6` is unchanged.

**Why these years:** the machine-read table is weakest here. It lists 268 land battles for the three
periods, and v6 has only 125 of them. Most of the others lost a troop number, a name or a year in the
machine text.

## 1. What was read

- **Pages:** printed pp. 172–212, 249–268 and 489–599, which cover all three periods.
- **Battles:** every land entry there whose heading has `SCHLACHT`, `TREFFEN` or `GEFECHT`, alone or beside
  another word, and the `KÄMPFE` (fights) at Dijon in 1871. That is 293 battles on 150 pages. Sieges,
  assaults, capitulations and sea battles were left out.
- **1905:** the two battles of that year on p. 599 were read too, because they end the Russo-Japanese War.
- **Not read:** seven battles on these pages from 1715, 1762, 1792 and 1815. The two from 1815, Belfort and
  Hausbergen, belong to the reserved test set. A search for missed battles (section 4) displayed the
  machine text of their headings and first lines. Nothing was recorded from it.

**Scans.** 137 page images were added under `data/raw/bodart-page-readings-v1/`: 135 battle pages and
pp. 915–916 of Bodart's errata. The other 15 battle pages (175, 187, 251, 262, 268, 493, 516, 521, 535,
552, 570, 576, 585, 595 and 597) were already in the repository.

## 2. What is recorded

[`image-checks.json`](../data/bodart/page-readings-v1/image-checks.json) holds one reading per battle: date,
kind, place, size class, and for each side the nation, commander, troop number, loss and kind of loss.
Its `field_notes` define every field. 123 readings have a note where the print is unusual.

- **Names and places** keep Bodart's spelling. Nobody was identified beyond what the page says.
- **Troop number:** the printed total. Where Bodart prints only the parts, as at Codogno 1746, their sum is
  used and noted. Troops that actually fought are recorded separately where he prints them. For Sandepu 1905
  he prints nothing else, so they stand as the total too.
- **Losses** keep their kind, because the numbers do not all count the same thing: a total with prisoners
  and missing, killed and wounded only, or a loss that Bodart does not define.
- **Errata:** where pp. 915–916 correct a recorded field, the reading holds the corrected value and keeps
  the original beside it.
- **Unknown stays unknown.** Nothing was filled in from other books or from memory.

## 3. Judgements

- **Two commanders on one side** means that Bodart names two people in command, on two lines or joined by
  "und". A prefix such as "russ.", a rank such as "M." (Marshal), brackets or wide letter spacing do not
  make a second commander. The entry rule of the first ratings list confused the two.
- **No commander** covers sides with no name at all. It also covers Culloden 1746, where Bodart calls the
  losers followers of Charles Edward Stuart but does not say that he commanded.
- **Named by office:** "Pascha von Travnik" and two others count as named, and are marked
  `office_only_side`.
- **Undecided:** Campo-Santo 1743 is the only battle here that Bodart prints without a winner.

## 4. How the readings were checked

1. **Numbers.** The readings hold about 2,200. Each was compared with the machine text of the same entry and
   with Bodart's own sums and percentages. Numbers that none of these confirmed, in 55 battles, were read
   again on enlarged crops.
2. **Corrected numbers.** The 49 troop numbers that the machine table misreads were all read again on
   enlarged crops.
3. **Sides.** A number can be right but attached to the wrong side. Each troop number was confirmed by the
   machine table, by a printed percentage or by a second look at the scan (35 battles). Each loss was
   confirmed by a percentage, by its position in the machine text or by a second look (39 battles).
4. **Names, places, dates and years.** Each was compared with the machine table, and the differences are
   listed in the [corrections file](../artifacts/bodart-page-readings-v1-corrections.csv). For 72 battles,
   most of them chosen because a number needed a second look, these were read again on the scan too.
5. **Earlier checks.** v6 already had checked troop numbers for 12 of these battles. All 12 agree.
6. **Missed battles.** Every dated heading in the machine text of all 172 pages was matched to an entry.
   Francavilla 1719 is the only battle the machine table lacks. The 22 pages without a reading hold no
   land battle of these years.

No troop number, loss, name, place or date changed in any of these second looks.

The code repeats what can be automated: scan hashes, sums, errata, the complete list of battles and the
absence of reserved ones. The tests also require a note wherever a printed percentage does not fit.

## 5. Which battles the ratings could use

The table marks each battle in its `use` column:

| Value | Meaning |
| --- | --- |
| `ready` | A winner, one commander and a troop number for each side, and a plain `SCHLACHT`, `TREFFEN`, `GEFECHT` or `REITERGEFECHT`: the entry rule of the first ratings list |
| `mixed_kind` | The same, but the heading adds another word, such as `ÜBERFALL` or `KAPITULATION`. The lists read from the pages for 1618–1697 took such battles |
| `not_usable` | Something is missing. The `reason` column says what |

For battles already in v6, a [separate list](../artifacts/bodart-page-readings-v1-v6-changes.csv) gives every
old and new place, commander, troop number and loss under v6's own field names. The code checks that
applying it to v6 gives exactly these readings.

Whether to let in mixed kinds is a choice for the next version. So is matching these names to commanders
already rated, which has not been done here.

## 6. Limits

- Bodart is one compiler. The scans show what he printed in 1908, not what happened.
- One reader did all the work. The checks catch wrong numbers better than a wrong letter in a name or place.
- Totals are not always the troops that fought. At Custozza 1848 and Perryville 1862 the larger side
  changes when only engaged troops are counted.
- This has had no separate review.

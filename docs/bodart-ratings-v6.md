# Bodart ratings v6 (`bodart-ratings-v6`): fixed design

**Status:** fixed design, committed before any model was fitted to this battle list.

## 1. Decision

On 2026-12-21 the owner chose to build v6 with troop numbers, nation and commanders, to add the
Louis XIV battles, and to correct the errors found in v5. This admits nation and commanders to the
rating model. It follows the
[robustness test](../artifacts/bodart-commander-robustness-v1.md), where nation passed for other
decades and commanders passed for other years, but not for other decades.

v6 replaces [v5](bodart-ratings-v5.md) as the current ratings whatever its scores turn out to be,
because the corrections stand on their own. v5, its run and its documents do not change.

## 2. Model

The log-odds that commander A beats commander B are the sum of three parts:

| Part | Prior SD | In v5 |
|---|---:|---|
| Slope × log(troops of A / troops of B) | 10 | 2 (its design says 10; see section 3) |
| Nation of A − nation of B | 1.0 | not in the model |
| Commander A − commander B | 0.5 | 1.0 |

A commander's estimate is what remains after troop numbers and his nation's overall record. Where
one man led most of a nation's battles, the model cannot tell the two apart and splits the credit.

These are the settings with which commander names passed the robustness test. They are not the ones
that scored best there: a commander SD of 1.0 did slightly better in five of six comparisons, and 0.5
did better only without Napoleon across decades. v6 keeps the tested setting and reports SD 1.0 as a
check.

Commanders with at least 3 battles are ranked, and only against others linked to them by a chain of
opponents, called a *network* here. Each estimate has a 95% interval from the curvature of the
penalised likelihood, as in v5, now with the nation terms included.

## 3. Corrections to v5

The data files in `data/bodart/ratings-v6/` give the source, page and quotation for every change:
`corrections.json`, `identities.json` and `nations.json`. All sources are parts of Bodart's own book
that are already pinned here. "Machine text" means the pinned OCR, used where no page image is
pinned.

### Years

Five years were misread by the machine. Bodart's index or his lists of victories give the right ones.

| Battle | v5 | v6 | Source |
|---|---:|---:|---|
| Homs | 1882 | 1832 | List of victories, p. 757 (machine text) |
| Oltenitza | 1858 | 1853 | List of victories, p. 735 (machine text) |
| Gettysburg | 1803 | 1863 | Index, p. 929 |
| Middletown (Cedar Creek) | 1804 | 1864 | Index, pp. 923 and 939 |
| Bentonville | 1866 | 1865 | Index, p. 920 |

Of the 142 machine-read battles that entered with v3, 85 match an index line with the same year and
page. The other 57 were compared with the entries printed around them.

### Bodart's errata

- **Melegnano 1859 leaves.** The errata (p. 916) replace its losing commander with two brigades. That
  makes it a joint command, which the list excludes.
- **Warburg 1760 enters.** The errata (p. 915) name the winner the page leaves out, Ferdinand of
  Brunswick. The page (p. 240) gives 19,000 men against 17,000 and losses of 1,300 against 3,700.

Both errata were read as machine text. No other erratum changes a battle in the list.

### Commanders

v5 treated most printed spellings as separate people, so 50 commanders were split over 108 labels.
v6 joins labels only when one entry of Bodart's index covers the pages of both:

Alexander of Bulgaria, Alvinczy, d'Aspre, Aurelle de Paladines, Marquis of Bay, Bernard of
Saxe-Weimar, Braxton Bragg, Chapuis, Cuesta, De la Rey, Diebitsch, Ducrot, Earl Van Dorn, Jubal
Early, Eroles, Eugen of Württemberg, Gages, Goeben, Gurko, Haynau, Hohenlohe (Prussian),
Hohenzollern, John Bell Hood, William Howe, Jellachich (1799–1809), Joseph E. Johnston, Lewenhaupt,
Menou, Methuen, Milan of Serbia, Murat, Oku, Paskevich, Quosdanovich, Radziwiłł, Reynier, Rumyantsev,
Saint-Julien, Schérer, Sebastiani, Serbelloni, Philip Sheridan, William T. Sherman, Souham,
Steinmetz, Suleiman Pasha (1877), Thomas of Savoy, Wrede, Wunsch and Yorck.

Six index pages (917, 925, 926, 931, 942 and 956) were read as machine text only. The index omits the
page of four joined battles (`B297b`, `B351a`, `BL061-031` and `BL063-020`); their printed names match.

Two v5 labels each covered two men, and are split:

- Charles IV of Lorraine (Thann 1638) and Charles V (Bisamberg 1683), index p. 933.
- Two Russian generals named Fermor (Zorndorf 1758 and Gülzow 1761), index p. 927.

A third such label, Baraguey d'Hilliers, is resolved because Melegnano leaves. The two battles under
Königsegg (1738 and 1757) stay apart: the index lists both pages together, but the printed ranks and
dates do not settle that they are one man.

The other commanders with two or more battles were checked against the index for the same mistake.
The index leaves out some pages, such as Melas at Marengo, but where this was looked into it gives
the missing page to nobody else. Six names could not be looked up, because their index page is not
pinned and the machine text misses them: Desaix, Desjardins, Hatzfeld, Alcaini, Ney and Omer Pascha.

One doubt remains. Bodart names the Duke of Burgundy as the loser at Turin 1706, on the page and in
three lists, but the index leaves that page out of Burgundy's entry. The battle is kept as printed.

### Nations

The robustness test's nation map covers 610 of the 674 battles. The other 64 are coded by the same
rule: a side takes the first nation Bodart names for it, among those the map knows. In a civil war the
king's or government's army keeps the country's code and the other side gets its own.

37 sides in 29 battles were set by hand from the page. For 31 of them the map had no code or the page
text defeated its patterns. For 6 sides the tested code was wrong:

| Battle | Side | Tested | v6 |
|---|---|---|---|
| Hessisch-Oldendorf 1633 | Merode | Prussia / Germany | Austria / Empire |
| Mergentheim 1645 | Turenne | Sweden | France |
| Allersheim 1645 | Mercy | Prussia / Germany | Austria / Empire |
| Boyne 1690 | James II | France | Ireland |
| Schellenberg 1704 | Marlborough | Austria / Empire | Britain |
| Temesvár 1849 | Haynau | Russia | Austria / Empire |

Two codes are new: the Polish rebels of 1666 and Monmouth's rebels of 1685.

### Settings

The designs of v5 and of the Thirty Years' War run give the troop-number prior SD as 10, but the code
used 2. v5's design also gives the graded model's troop-number penalty as 0.01, but the code used
0.25. The published numbers are what the code computed; only the documents are wrong. They are bound
by hash to frozen runs, so the correction is recorded here.

## 4. Battle list

v5 has 624 battles. The Louis XIV list adds 50 new battles, and its checked readings replace 13. One
battle leaves and one enters through the errata. The result is `data/bodart/ratings-v6/cohort.json`:

- 674 battles from 1619 to 1904, of which 540 have troop numbers checked against the page and 456
  have losses for both sides.
- 709 commanders, of whom 121 have at least 3 battles, in 168 networks. The largest has 191.
- 41 nations.
- 636 battles without Napoleon.

The 52 battles of 1814–1815 reserved for a final test stay out.

## 5. What is fitted and reported

There is one run, made after this design, the code, the tests and the battle list are pushed. It
reports:

- the ratings, with the reading names in `identities.json`;
- held-out log loss and Brier score for troop numbers only, for those plus nation, and for v6, when
  predicting other decades and other years (20 groups of years, as in the robustness test);
- v6 against v5's published predictions on the 623 battles both rated, across decades;
- how the order changes with commander SD 1.0, with troop-number SD 2, without nation, and on checked
  battles only;
- v5's graded model, which has no nation term, on the 456 battles with both losses;
- the robustness test's two commander tests, repeated on this list without Napoleon. Names are
  shuffled among the sides one nation fought in the same decade, 999 times each for other years and
  for other decades. The real names pass if they beat at least 95% of shuffles.

Intervals for held-out scores come from 2,000 resamples of whole decades.

## 6. Rules fixed in advance

1. The held-out scores describe v6 and do not decide what is in it. Most of the battles were already
   used to choose this model, so the scores are not fresh evidence.
2. If v6 predicts other decades less well than v5 on the battles both rated, the opening of the report
   says so.
3. If the commander test for other years fails, the report and explorer open by saying the ranking is
   not supported.
4. If it passes and the test for other decades fails, they say the ranking is supported for other
   years but not shown to hold across decades.
5. If both pass, they call the result across decades unsettled. This list shares most of its battles
   with the one that failed that test.
6. No setting changes after the run. An error found later is corrected in a new version.

## 7. What was already seen

No model has been fitted to this list, corrected or not. The code was tried on it only with invented
winners. But almost every battle has been fitted before: v5's 624, the 63 Louis XIV battles on their
own, and 611 with nations. The scores here will mostly repeat what those runs found.

## 8. Limits

- A nation has one estimate for nearly three centuries, though armies changed.
- An allied army counts for one nation only. Ferdinand of Brunswick's Anglo-German army is Prussia /
  Germany in some battles and Britain in others, because Bodart names them in either order.
- Intervals reflect the model and its priors. They leave out errors in Bodart, in labels and in the
  choice of nation.
- Troop numbers for 134 battles are machine-read and unchecked.
- An estimate also reflects the army, subordinates and opponents a commander had. This is prediction
  from one compiler, not a causal effect or wins above replacement.
- This work is primary-verified. No one else has reviewed it.

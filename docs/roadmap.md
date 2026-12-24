# Roadmap

This file holds the current priority, open owner decisions, and milestone status. Completed
batches, campaign first passes, and earlier Bodart runs are archived in the
[research log](research-log.md); registered sources are listed in
[source additions](source-additions.md).

## Current priority: independent, broader commander modelling

**Owner direction (2026-10-20):** test whether AI improves WAR-style ratings of generals using
source-linked structured battle tables, fast provisional comparisons, and selective research on
consequential exceptions. Develop independently from historical sources and our own model
definitions (do not import Arsht's dataset/code or treat his ranking as a target). Full
seven-dimension dossiers and unrelated interface features are not the default next task.

**Owner directions (2026-12-22):**

- Educated guesses about army sizes are fine. The project is a fun activity and need not be maximally rigorous.
- The full ranking list is the whole point. It should cover all of history, with the heavy hitters and everyone from the
  list that started this project (Arsht's), by name only.
- The audience is people on the internet who like generals, not academics, and the project may become a long YouTube
  video. So the public pages stay simple, compare no versions, and say who each general was.

### Current state (2026-12-23)

- **The greatest generals:** [list](../artifacts/greatest-generals.md), [how they are graded](greatest-generals-v1.md). 498 generals by battles (40%), wars (35%) and what changed (25%). Everybody was graded again on 2026-12-23 with clearer rules about odds, a general's own share and copied methods (`grades-v2.json`). First on the website
  since 2026-12-23. The first 25 have a longer story on their pages, checked sentence by sentence against saved passages. A newcomer to the first 25 needs one too. So do 25 famous
  generals who are not in the first 100, and the page "Where is Hannibal?" collects the reasons.
- **The great rivals:** a page since 2026-12-23 with 14 famous pairs and everybody among the greatest who met at least three times.
- **Compare two generals:** a page since 2026-12-23 that puts any two of the 2,645 side by side.
- **The ranking by battles (`world-ranking-v1`):** [list](../artifacts/ranking.md), [method](world-ranking-v1.md). `2,645` generals and
  admirals from `14,732` battles between 1457 BC and 2017, ordered by wins above an average general. The website shows
  the list and a page for each general with a description, the record and the battles.
  - Napoleon leads with `+49.4`, far ahead of Timur (`+14.7`) and Nader Shah (`+13.2`). Most others are close
    together: `2,232` are within one win of average.
  - `14,516` of the battles come from Wikipedia's summary tables, `985` from Bodart's lexicon (`769` are in both). Every
    side has an army size since 2026-12-23. For 40% of the battles at least one is our own estimate, and 299 old numbers were made smaller.
  - Since 2026-12-23 an army is judged only by what other generals did with it up to somebody's last battle. So nobody shares the credit with an army that won only under them, or loses it because the heirs won too.
  - Large battles count for more, up to double, compared with others of their time. Crushing victories count for up to three times as much as those barely won (owner, 2026-12-23). Both also count when the model works out how good somebody was. The public pages show no ranges (owner, 2026-12-23); they are in the CSV.
  - The leaders of `742` battles and the results of `22` were corrected on 2026-12-23, after reading only questionable cases. Then every article about a battle
    led by one of the first 200 of the greatest was read (`1,788` for the first time): `86` more leaders were corrected and `33` missing battles added. After that the battles of 25 famous generals
    further down were read (`248` with those of people near place 200), and the leaders of `59` more were corrected, and then `96` with `16` corrections. In the other battles more
    mistakes will turn up.
  - Since 2026-12-23 the model knows who was besieging in all but 14 of the 2,608 sieges, and the website ranks field battles, sieges and sea battles by themselves too.
  - On hidden battles the model names 67.3% of the winners with the generals' names and 65.5% without (log loss 0.6041 and 0.6200).
    In sieges it is 72.8%, up from 69.1% without the besieger.
  - Of the 708 names with at least three battles in Arsht's data, 668 are ranked. 34 fought only under somebody else,
    5 are rulers who never led a battle in person, and 1 was not found.
  - Wars with an article for each small siege weigh more. So Maurice of Nassau
    (34 of 36 battles are sieges) stands high.
- **The checked ratings behind it (`bodart-ratings-v8`):** [report](../artifacts/bodart-ratings-v8.md),
  [design](bodart-ratings-v8.md). `186` ranked commanders from `995` battles, all with checked troop numbers. The
  model is that of `bodart-spreads-v1`: it estimates how much commanders and nations differ, gives nations a part
  for their strength at the time, and counts a shared command as the average of its commanders. Of the `1,042` land
  battles found in Bodart's book, `47` cannot be used: he gives no troop number (24) or no commander (18) for one
  side, or calls the battle undecided (5).
  - Commander names help to predict other decades (`-0.0198` log loss per battle, 95% interval -0.0317 to -0.0047),
    which `v7` had left open, and other years (`-0.0357`, -0.0617 to -0.0152). If every decade counts the same, the
    gain for other decades is not clear (`-0.0035`, -0.0221 to +0.0153). Part of both gains comes from a hint found
    later (see the item on wins). The forward test in the next item has no such hint and confirms that names help.
  - Against `v7`'s model on the same list the new one gains `-0.0045` for other decades and `-0.0290` for other
    years. Both intervals include zero. On the 107 unseen battles it was clearly better.
  - Only Napoleon's interval excludes zero. The ranges of the spreads end close to 2, the most the model allows.
    With a limit of 4, tried after the fit, the order stays almost the same.
- **Commander names help when only earlier years are known (`bodart-forward-test-v1`):**
  [report](../artifacts/bodart-forward-test-v1.md), [design](bodart-forward-test-v1.md). `v8`'s model predicted each of
  the `995` battles from earlier years alone, so without the hint found in `v8`'s own tests. The `299` battles with a
  commander who had at least 3 earlier ones decide.
  - There names gain `+14.3` in log score (`-0.0482` log loss per battle, 95% interval -0.0790 to -0.0118), more than in
    each of 20 invented worlds in which commanders do not matter (at most +3.4) and more than each of 19 shuffled lists
    (at most +2.4). Without Napoleon's battles it is `+6.0`, against +2.6 and +2.4. The gain is about as large as
    expected if `v8` is right.
  - Ratings from earlier years promised 35.9 wins above average and 35.6 came: 0.99 for each one promised (0.55 to 1.54),
    without Napoleon's battles 0.92 (0.16 to 1.75).
  - Worked out after the run: `+13.5` of the `+14.3` comes from battles since 1789. The 78 earlier ones are too few to
    tell. Ratings below average again show nothing: they are rare (72 of 389 cases), because men with a poor record
    rarely got another battle, and these men did no worse than average ones.
- **The ratings hardly depend on exact army sizes (`bodart-army-sizes-v1`):**
  [report](../artifacts/bodart-army-sizes-v1.md), [design](bodart-army-sizes-v1.md). `v8` takes Bodart's troop numbers as
  exact. Its model was fitted again to 40 lists in which the sizes of all `995` battles differ from his as much as
  Harbottle's do, one-sided differences included.
  - A typical rating moves by 0.13 points, while its own uncertainty is 1.1. The order agrees with `v8`'s to `0.966`
    (with `v7`'s assumptions `0.940`). Napoleon stays first in all 40 lists, and nine of `v8`'s first ten stay among them on
    average. Commanders with large armies rise, most of all Schwarzenberg (from rank 16 to 7).
  - The real sizes of other books, known for 125 battles, change the ratings about as much as invented ones there.
  - Napoleon's interval would exclude zero even if his armies had been twice as large as Bodart says in all his battles.
    He would no longer be first if they had been 1.5 times as large.
  - What troop numbers count for does depend on exact sizes: their slope falls from 1.97 to 0.65, and to about 1.18 if the
    other sizes do not lean against the winners.
- **A second book is not enough for the time before 1789 (`harbottle-check-v1`):**
  [report](../artifacts/harbottle-check-v1.md). T. B. Harbottle's *Dictionary of Battles* (1904) has `31` usable
  battles from 1618 to 1788 that Bodart lacks, but only `2` have a commander with at least 3 earlier ones. That makes
  80 battles that would count instead of 78, and a clear answer needs about 300 (a rough estimate). From before 1618
  it has `86` usable battles, and none would count. Where both books name a winner, it is the same one in 101 of 103
  compared battles, but in 22 of 97 they disagree on which army was larger. In the new battles the larger army won only
  51 of 157 times, on Bodart's list 610 of 967, so they would distort what the model learns about army sizes. No rating
  changed.
- **Wins above an average commander (`bodart-wins-above-average-v1`):**
  [report](../artifacts/bodart-wins-above-average-v1.md), [design](bodart-wins-above-average-v1.md). `v8`'s ratings
  turned into wins, without a new fit: how many more wins each of the `186` ranked commanders was worth in his battles
  than an average commander in his place, with the same troops, nations, opponents and fellow commanders.
  - Napoleon comes first with `+20.8` (+12.3 to +29.0) in 66 battles. He won 56, and with an average commander
    in his place the model expects 33.7. `v8`'s two other views give `+14.9` and `+30.6`. Next come Frederick the
    Great `+3.4`, Wellington `+3.3`, Archduke Karl `+2.8`, Wittgenstein `+2.0` and Moreau `+1.8`. `169` commanders are
    within one win of average.
  - In years hidden from the model, the ratings promised 63.0 wins above average and 54.5 came: 0.86 (0.52 to 1.43)
    for each one promised, without Napoleon's battles 0.76 (0.27 to 1.55), and for hidden decades 0.65 (0.27 to
    1.56). This holds for commanders above average only. Those below did no worse than average, so the list does not
    show who was worse than average.
  - Worked out after the run: a commander who loses a battle is often not given another, so one known from later
    years had probably won. This hint also helps commander names in `v8`'s checks on hidden years and decades. In
    the battles without it their gain is smaller (`-0.0206` and `-0.0119` log loss per battle), and both intervals
    include zero. The final test does not rest on it, and the forward test has no such hint.
  - It is the model's reckoning, not wins above replacement. Most single numbers are rough: on invented winners the
    typical error was 0.7 wins, where the true numbers were 1.3 wins from average (both root mean squares).
- **The new model passed one test on unseen battles (`bodart-final-test-v1`):**
  [report](../artifacts/bodart-final-test-v1.md), [design](bodart-final-test-v1.md). Fitted to `v7`'s 888 battles,
  the model of `bodart-spreads-v1` predicted 107 others, 38 of them from the reserve of 1814–1815. All three
  questions fixed in advance are answered with yes, with and without Napoleon's battles: commander names help
  (`0.0904` less log loss per battle), the whole model beats troop numbers alone (`0.1395`), and it beats `v7`'s
  model (`0.0572`). The gains are larger than the model itself expected, so part of them is probably luck. The
  reserve is used up, and Bodart's book has no unseen battle left.
- **How much do commanders and nations differ? (`bodart-spreads-v1`):**
  [report](../artifacts/bodart-spreads-v1.md), [design](bodart-spreads-v1.md). `v7` assumed these spreads;
  this study estimated them. Commanders differ in a lasting way, with a spread of `1.18` (0.72 to 1.80) in
  log-odds where `v7` assumed 0.5. Part of that is a change of scale: counted in troops, one step is worth
  83% more troops (51% to 140%), and it was worth 57% in `v7`. Nations differ by about as much in a given period as
  in the long run. The model predicts other decades (`-0.0079` log loss per battle) and other years
  (`-0.0229`) better than `v7`, but both intervals include zero. By the rule fixed in advance, `v8`
  estimates its spreads.
- **May a nation's rating change over time? (`bodart-nation-drift-v1`):**
  [report](../artifacts/bodart-nation-drift-v1.md), [design](bodart-nation-drift-v1.md). Mixed. A
  rating that drifts slowly from decade to decade predicts other years better
  than `v7` (`-0.0172` log loss per battle, better than in all 999 invented worlds where nations never
  change), but not other decades (`+0.0007`, better than in 774 of 999). The gain comes from battles whose
  own war is partly known, which points to strength that changes from war to war. With drifting nations,
  commander names still pass both tests. `bodart-spreads-v1` followed this up.
- **Page readings for 1716–1905 (`bodart-page-readings-v1`):**
  [report](../artifacts/bodart-page-readings-v1.md), [method](bodart-page-readings-v1.md). All 293 land
  battles that Bodart prints for 1716–1748, 1764–1791 and 1816–1905, read from the page scans. `v7` and
  `v8` use them.
- **Earlier ratings, unchanged as published:** [v7](../artifacts/bodart-ratings-v7.md) (`888` battles,
  `0.6006` battle / `0.6230` decade log loss), [v6](../artifacts/bodart-ratings-v6.md) (`674` battles,
  `0.5741` / `0.6034`) and [v5](../artifacts/bodart-ratings-v5.md) (`624` battles, `0.621892` / `0.685216`). v5's design misstates two settings; see
  [section 3 of the v6 design](bodart-ratings-v6.md#3-corrections-to-v5).
- **Nation / army confounding (`bodart-nation-confounding-v1`):**
  [report](../artifacts/bodart-nation-confounding-v1.md) — **611 / 624 (`97.9%`)** mapped on both
  sides (`13` unmapped OCR rows excluded, `39` belligerents, `28` decade folds). **First feature
  to decisively beat `v5` under both weightings:** `force + nation + command` achieves
  **0.577792** battle / **0.569362** decade log loss vs `0.620371` / `0.682410` for `v5`
  (paired decade-cluster bootstrap 95% CIs strictly below zero on both). Commanders still add
  battle-level accuracy on top of nation (`-0.01935`, 95% CI `[-0.03023, -0.00142]`), and **86.9%**
  of RMS commander `theta` survives (`r = 0.9189`), while sovereign-built armies (Sweden, Prussia)
  illustrate the mediator caveat.
- **Robustness of both gains (`bodart-commander-robustness-v1`):**
  [report](../artifacts/bodart-commander-robustness-v1.md) — a test fixed in advance, comparing real
  names with shuffled ones. Napoleon's 38 battles supply 87.5% of the published commander gain, so
  commanders were tested without him (`573` battles), and nation without the Ottomans (`572`).
  - **Nation passes:** `-0.0264` log loss per battle, better than 999 of 999 shuffles.
  - **Commanders pass for other years** (`-0.0064`, better than 979 of 999), and no second commander
    carries the result. **Across decades their gain is not shown** (`-0.0017`, 885 of 999, below the
    95% mark).
- **Other completed diagnostics (2026-12-06 / 2026-12-07):**
  - [Time-varying army quality (`nation × era`) & era force slope](../artifacts/bodart-nation-era-v1.md)
    (`611` rows, `82` nation-era cells, `28` decades): neither adding era-varying force slope
    (`0.583290` / `0.569180`) nor hierarchical `nation × era` (`0.586807` / `0.565779` at
    `phi_sd=0.5`) beats simpler `static_joint` (`0.577792` / `0.569362`) significantly (all paired
    bootstrap CIs span zero), while commanders still beat era-specific army quality decisively
    (`-0.02040`, 95% CI `[-0.03210, -0.00156]`). **Conclusion:** the simpler static
    `force + nation + command` is enough, and `v6` and `v7` use it. The later drift and spreads
    studies found signs that a nation's strength changes over time, and `v8` allows for that.
  - [Head-to-head graded vs binary](../artifacts/bodart-graded-vs-binary-v1.md) (`409` rows):
    binary `1/0` (`0.592355`, `0.7498` AUC) beats nested-calibrated `g_comp` (`0.602918`, `0.7358`
    AUC); keep binary `1/0` as primary probability model and `g_comp` as victory-quality diagnostic.
  - [Era-varying force slope](../artifacts/bodart-era-slope-v1.md) (`624` rows): `delta_sd = 0.5`
    improves point decade log loss (`0.676997` vs `0.685216`, 3/4 eras) with CIs spanning zero;
    keep one slope for all eras.
  - Pre-Napoleonic compact comparisons complete for [Seven Years' War](../artifacts/bodart-syw-v1.md),
    [1701–1714](../artifacts/bodart-1701-1714-v1.md), [Thirty Years' War](../artifacts/bodart-tyw-v1.md),
    and [Wars of Louis XIV](../artifacts/bodart-louis-xiv-v1.md).
  - The [Wars of Louis XIV comparison](../artifacts/bodart-louis-xiv-v1.md) (2026-12-21; `63` rows, all
    image-checked; `36` year folds) scores `0.586583` battle / `0.584952` year-weighted log loss against
    `0.701953` / `0.708399` for force only. Two commanders' rows supply about 70% of the gain. The `50`
    rows new to `v5` are now in `v6`.
  - Full Napoleonic first-pass dossier coverage (`325/325` across `16/16` groups), measurement
    and outcome pilots, and Civil War coverage (`384` dossiers, `301` modelled battles) are
    archived in [research-log.md](research-log.md).

### Next queued options

1. **Read more of the leaders.** Done for the first 200 of the greatest generals: about 4 in 100 newly read battles of the first hundred had the wrong leader, and about 6 in 100 of the second. For everybody else only questionable battles
   were read, so the first name in the table may be the wrong one.
2. **More descriptions written by hand.** 1,931 of the 2,645 generals have one, 754 with a short story. Everybody in the first 200 of the greatest has a short or a longer story. The others have
   Wikipedia's short description.
3. **A fresh test of `v8` would be too weak** with the battles at hand. The project's own Civil War list has `64` that
   are new to `v8`, with troop numbers for both sides and a commander whom `v8` knows. If the model is right, names
   would show a clear gain on them in only 19% of cases, and Harbottle's new battles hardly change that.

## Open owner decisions

- **Graded outcomes:** the complete 22-entry [1805 pilot](research/napoleonic-1805-loss-feasibility-v1.md)
  does not support one common loss-based grade, and `bodart-graded-vs-binary-v1` confirmed binary
  `1/0` outperforms `g_comp` on win/loss prediction. A broader strategic-outcome scale remains
  undecided; see [owner ideas](#owner-ideas-to-design-later).

## Milestones

| Milestone | Status |
| --- | --- |
| 0. Working research foundation | Complete (infrastructure only) |
| 1. First reviewed campaign dossiers | Coverage complete (`384` ACW + `325` Napoleonic). Cross-engagement identities, replacement boundaries, and information sets remain |
| 2. Baseline audit and expanded coverage | `14,732` battles of all ages from Wikipedia and Bodart, read by a program with doubtful cases decided by hand. ACW coverage, Bodart bulk table (`1,682` entries), four pre-Napoleonic compact wars and page readings of `293` battles for 1716–1905 done, all `995` battles of `v8` checked; OCR/identity limits stay visible. Original-project reproduction retired |
| 3. Enriched prediction and command inference | One ranking for all of history (`world-ranking-v1`). Exploratory ratings with nation admitted (`v8`) and wins above an average commander, plus the nation, robustness, drift, spreads, army-size, era-slope and graded-vs-binary diagnostics. The test on unseen battles is passed. Mediator/confounder separation remains |
| 4. Inspectable research interface | Static site for everybody: the ranking with search, a page for each general and a plain explanation; reports and Napoleonic pilot views under research notes. The `v8` explorer is retired. Wider disputes views remain |

### Milestone acceptance criteria (summary)

- **Milestone 0 (complete):** offline reproducible CLI/tests, frozen Civil War baseline, pinned
  inputs, deterministic receipts.
- **Milestone 1:** traceable evidence per admitted fact, visible source alternatives/disputes,
  opening-profile boundaries excluding post-boundary information.
- **Milestone 2:** explicit cohorts, exclusion ledgers, and paired comparison rows defined before
  model selection; sparse evidence never silently converted into mediocre scores.
- **Milestone 3:** better out-of-sample prediction on comparable rows, robustness to source/coding
  sensitivities, clustered uncertainty, and a separately defended causal interpretation. A
  familiar-looking list of great generals is not evidence of correctness.
- **Milestone 4:** traceable `commander → campaign → engagement → passage → hash` explorer with
  coverage, uncertainty, and disputes kept separate and no unqualified cross-era rankings.

## Review policy

Owner policy since 2026-10-06 ([AGENTS.md](../AGENTS.md#review-policy)): no separate design or
evidence review step. The primary agent verifies its own work against sources and checks before
committing, labelled **primary-verified**. Earlier separate AI reviews (GPT-6 Astra `xhigh`
before 2026-09-24; Claude Opus 5.5 `high` from 2026-09-24 to 2026-10-06) remain valid records of
their own scope. A separate review runs only when explicitly requested.

## Deferred implementation choices

- **Research authoring and paid automation:** policies remain undecided.
- **External researchers:** evidence packets work with any external researcher of the user's choice.
- **Extraction libraries:** LangExtract or similar can be evaluated later against a measured need.
- **Frozen-ledger corrections:** handled under [ledger-replay.md](ledger-replay.md) without
  mutating archived bytes bound by frozen ledgers.

## Owner ideas to design later

- **Graded outcomes, not win/loss only** (owner, 2026-09-25): distinguish pyrrhic victories from
  decisive routs without conflating commander-created mediators or double-counting campaign
  outcomes. `g_comp` is currently available as a complementary victory-quality diagnostic on
  `409` checked Bodart engagements; any broader strategic scale requires a versioned design and
  owner authorization.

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

### Current state (2026-12-22)

- **Current ratings (`bodart-ratings-v7`):** [report](../artifacts/bodart-ratings-v7.md),
  [design](bodart-ratings-v7.md). v6's model on a completed battle list: `888` battles, `875`
  with checked troop numbers, and `167` ranked commanders, all matched to Bodart's printed index.
  Each of the `1,041` land battles in the machine-read table is listed, reserved or left out with a reason. One
  more, Malplaquet (1709), is missing from that table.
  - Predicting other decades, log loss is `0.6006` per battle and `0.6230` with decades weighted
    equally. On the 673 battles both rated, v7 and v6 tie (`0.5720` and `0.5727`). The new battles are
    harder to predict, above all those of 1877–78, when the Ottomans did far better than their record in
    other decades.
  - Commander names, without Napoleon, beat 998 of 999 shuffles for other years and 965 of 999 for
    other decades. v6 failed the second test (826), but most of the battles are the same, so by the rule
    fixed in advance the evidence across decades is unsettled.
  - Fresh test: on battles it had never seen (`205` without Napoleon), v6 predicts better with the real
    names than with 997 of 999 sets of shuffled ones.
  - Served by the interactive explorer (`bodart/explorer.html`).
- **How much do commanders and nations differ? (`bodart-spreads-v1`):**
  [report](../artifacts/bodart-spreads-v1.md), [design](bodart-spreads-v1.md). `v7` assumes these spreads;
  this study estimates them. Commanders differ in a lasting way, with a spread of `1.18` (0.72 to 1.80) in
  log-odds where `v7` assumed 0.5. Part of that is a change of scale: counted in troops, one step is worth
  83% more troops (51% to 140%), and it was worth 57% in `v7`. Nations differ by about as much in a given period as
  in the long run. The model predicts other decades (`-0.0079` log loss per battle) and other years
  (`-0.0229`) better than `v7`, but both intervals include zero. By the rule fixed in advance, the next
  version estimates its spreads.
- **May a nation's rating change over time? (`bodart-nation-drift-v1`):**
  [report](../artifacts/bodart-nation-drift-v1.md), [design](bodart-nation-drift-v1.md). Mixed. A
  rating that drifts slowly from decade to decade predicts other years better
  than `v7` (`-0.0172` log loss per battle, better than in all 999 invented worlds where nations never
  change), but not other decades (`+0.0007`, better than in 774 of 999). The gain comes from battles whose
  own war is partly known, which points to strength that changes from war to war. With drifting nations,
  commander names still pass both tests. `bodart-spreads-v1` followed this up.
- **Page readings for 1716–1905 (`bodart-page-readings-v1`):**
  [report](../artifacts/bodart-page-readings-v1.md), [method](bodart-page-readings-v1.md). All 293 land
  battles that Bodart prints for 1716–1748, 1764–1791 and 1816–1905, read from the page scans. `v7` uses
  them.
- **Earlier ratings, unchanged as published:** [v6](../artifacts/bodart-ratings-v6.md) (`674` battles,
  `0.5741` battle / `0.6034` decade log loss) and [v5](../artifacts/bodart-ratings-v5.md) (`624`
  battles, `0.621892` / `0.685216`). v5's design misstates two settings; see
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
    `force + nation + command` is enough, and `v6` and `v7` use it.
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

1. **Read the last 30 pages.** 41 land battles are missing because their pages have no scan here, among them
   Denain, Domstadtl, Maxen, Ticonderoga, Burkersdorf and Malplaquet, and 13 battles in `v7` still have
   machine-read numbers. The download (15 to 20 MB) needs the owner's approval. `v8` could then hold every
   usable land battle found in the book.
2. **Test the new model once on every battle it has never seen.** These are the 31 battles under joint command,
   about 38 on the 30 pages, and at most 40 among the 52 reserved entries of 1814–1815. If the model of
   `bodart-spreads-v1` is right, all of them together would clearly show that commander names carry information in
   about 52% of cases, and that the whole model is better than troop numbers in nearly all. The reserved battles
   alone would do so in about 30% and 87%
   ([how this was worked out](research-log.md#what-one-test-on-all-unseen-battles-could-show-2026-12-22)). The test
   has to come before these battles are added to the ratings, and the reserved entries can be used only once.
3. **Build `v8` from all of these battles.** By the rule of `bodart-spreads-v1` it estimates its spreads and gives
   nations a part for their strength at the time. It can also count joint commands. `v7` leaves out 33 battles
   because Bodart names two or more commanders for one side, among them Blenheim, Oudenarde, Naseby, Marston Moor,
   Rossbach, Kunersdorf, Valmy, Alma and Inkerman. 31 of them are ready, and the model can count such a side as the
   average of its commanders' ratings ([details](research-log.md#joint-commands-ready-for-v8-2026-12-22)). Stuhm is
   on one of the 30 pages, and Mentana lacks a full troop number.

## Open owner decisions

- **Downloading the last 30 page scans:** see option 1 above.
- **When to use the final test set:** see option 2 above.
- **Graded outcomes:** the complete 22-entry [1805 pilot](research/napoleonic-1805-loss-feasibility-v1.md)
  does not support one common loss-based grade, and `bodart-graded-vs-binary-v1` confirmed binary
  `1/0` outperforms `g_comp` on win/loss prediction. A broader strategic-outcome scale remains
  undecided; see [owner ideas](#owner-ideas-to-design-later).

## Milestones

| Milestone | Status |
| --- | --- |
| 0. Working research foundation | Complete (infrastructure only) |
| 1. First reviewed campaign dossiers | Coverage complete (`384` ACW + `325` Napoleonic). Cross-engagement identities, replacement boundaries, and information sets remain |
| 2. Baseline audit and expanded coverage | ACW coverage, Bodart bulk table (`1,682` entries), four pre-Napoleonic compact wars and page readings of `293` battles for 1716–1905 done, `875/888` checked in `v7`; OCR/identity limits stay visible. Original-project reproduction retired |
| 3. Enriched prediction and command inference | Exploratory ratings with nation admitted (`v7`), plus the nation, robustness, drift, spreads, era-slope and graded-vs-binary diagnostics. Mediator/confounder separation and the locked final-set test remain |
| 4. Inspectable research interface | Static site, `v7` interactive explorer (with and without nation, checked battles only, graded by losses), and Napoleonic pilot views live. Wider disputes views remain |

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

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

- **Current ratings (`bodart-ratings-v6`):** [report](../artifacts/bodart-ratings-v6.md),
  [design](bodart-ratings-v6.md). On 2026-12-21 the owner admitted nation and commanders to the rating
  model. v6 ranks 121 commanders from 674 battles (`540` with checked troop numbers), adds the wars of
  Louis XIV and corrects v5's errors. Predicting other decades, log loss is
  `0.5741` per battle and `0.6034` with decades weighted equally. On the 623 battles both rated it
  scores `0.5750` against v5's `0.6227`.
  - Commander names, without Napoleon, beat 966 of 999 shuffles for other years (pass) and 826 of
    999 for other decades (not shown). So the ranking is supported for other years only.
  - Served by the interactive explorer (`bodart/explorer.html`).
- **Page readings for 1716–1905 (`bodart-page-readings-v1`):**
  [report](../artifacts/bodart-page-readings-v1.md), [method](bodart-page-readings-v1.md). All 293 land
  battles that Bodart prints for 1716–1748, 1764–1791 and 1816–1905 are now read from the page scans. No
  model was fitted, and `v6` is unchanged.
  - 129 battles that `v6` lacks are ready to use, 41 of them on its list of battles missed by mistake.
    16 more could be used if mixed kinds of battle are let in, and 21 cannot be used.
  - 127 of the 293 are in `v6`, 115 of them with troop numbers nobody had checked. 21 of those are wrong,
    and Mentana 1867 should leave because Bodart names two commanders for the winners.
- **Previous ratings (`bodart-ratings-v5`):** [report](../artifacts/bodart-ratings-v5.md), unchanged as
  published (`624` battles, `0.621892` battle / `0.685216` decade log loss). Its design misstates two
  settings; see [section 3 of the v6 design](bodart-ratings-v6.md#3-corrections-to-v5).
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
    `force + nation + command` is enough, and `v6` uses it.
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

1. **Build `v7`.** The owner decided on 2026-12-22 to build it once, after the page readings. It can grow
   from 674 to as many as 827 battles:
   - the 129 ready battles from the page readings, among them Hohenfriedberg, Antietam, Chancellorsville
     and Königgrätz;
   - 25 others that `v6` [misses by mistake](../data/bodart/ratings-v6/left-out.json), among them Eylau,
     Groß-Görschen (Lützen 1813), Narwa and Novi. The first version's rule against joint commands also
     caught prefixes such as "russ." and "M." (Marshal), and two generals named Joubert share a label;
   - minus Mentana.

   It should also take the corrected troop numbers, names and places for the battles `v6` already has.
   Grant, Lee, Osman Pasha and Mukhtar Pasha would then have enough battles to be ranked. v7 needs its own
   design, nation codes and identity checks before one new fit, and a decision on the 16 mixed kinds.
2. **Final test on the 52 reserved battles of 1814–1815.** Do the ratings predict them better than troop
   numbers and nation alone? It can be done only once and, with 52 battles, only a large difference would
   show. It is better kept until the battle list is complete.

## Open owner decisions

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
| 2. Baseline audit and expanded coverage | ACW coverage, Bodart bulk table (`1,682` entries), four pre-Napoleonic compact wars (`540/674` checked in `v6`) and page readings of `293` battles for 1716–1905 done; OCR/identity limits stay visible. Original-project reproduction retired |
| 3. Enriched prediction and command inference | Exploratory ratings with nation admitted (`v6`), plus the nation, robustness, era-slope and graded-vs-binary diagnostics. Mediator/confounder separation and the locked final-set test remain |
| 4. Inspectable research interface | Static site, `v6` interactive explorer (with and without nation, checked battles only, graded by losses), and Napoleonic pilot views live. Wider disputes views remain |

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

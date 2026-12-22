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

### Current state (2026-12-21)

- **Broad multi-century baseline (`bodart-ratings-v5`):**
  [report](../artifacts/bodart-ratings-v5.md) — **624 binary engagements** (`480/624 = 76.9%`
  checked, `93` provisional orders across `201` components) + **409 checked graded (`g_comp`)
  rows** across `1619–1815`. Held-out 28-decade CV: **0.621892** battle / **0.685216**
  equal-decade log loss (beats equal odds `0.693147` under both weightings). Served by the
  interactive static explorer (`bodart/explorer.html`).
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
  - **Recommendation for `v6`:** force + nation + commander with commander prior SD 0.5, stating that
    the ratings are supported for other years but not across decades.
- **Other completed diagnostics (2026-12-06 / 2026-12-07):**
  - [Time-varying army quality (`nation × era`) & era force slope](../artifacts/bodart-nation-era-v1.md)
    (`611` rows, `82` nation-era cells, `28` decades): neither adding era-varying force slope
    (`0.583290` / `0.569180`) nor hierarchical `nation × era` (`0.586807` / `0.565779` at
    `phi_sd=0.5`) beats simpler `static_joint` (`0.577792` / `0.569362`) significantly (all paired
    bootstrap CIs span zero), while commanders still beat era-specific army quality decisively
    (`-0.02040`, 95% CI `[-0.03210, -0.00156]`). **Conclusion:** static `force + nation + command`
    is the parsimonious candidate for `bodart-ratings-v6`.
  - [Head-to-head graded vs binary](../artifacts/bodart-graded-vs-binary-v1.md) (`409` rows):
    binary `1/0` (`0.592355`, `0.7498` AUC) beats nested-calibrated `g_comp` (`0.602918`, `0.7358`
    AUC); keep binary `1/0` as primary probability model and `g_comp` as victory-quality diagnostic.
  - [Era-varying force slope](../artifacts/bodart-era-slope-v1.md) (`624` rows): `delta_sd = 0.5`
    improves point decade log loss (`0.676997` vs `0.685216`, 3/4 eras) with CIs spanning zero;
    keep pooled `v5` as simpler default.
  - Pre-Napoleonic compact comparisons complete for [Seven Years' War](../artifacts/bodart-syw-v1.md),
    [1701–1714](../artifacts/bodart-1701-1714-v1.md), [Thirty Years' War](../artifacts/bodart-tyw-v1.md),
    and [Wars of Louis XIV](../artifacts/bodart-louis-xiv-v1.md).
  - The [Wars of Louis XIV comparison](../artifacts/bodart-louis-xiv-v1.md) (2026-12-21; `63` rows, all
    image-checked; `36` year folds) scores `0.586583` battle / `0.584952` year-weighted log loss against
    `0.701953` / `0.708399` for force only. Two commanders' rows supply about 70% of the gain. `50` of the
    rows are new to `v5`; together they would raise the commanders with more than one calendar decade
    from `63` to `76`.
  - Full Napoleonic first-pass dossier coverage (`325/325` across `16/16` groups), measurement
    and outcome pilots, and Civil War coverage (`384` dossiers, `301` modelled battles) are
    archived in [research-log.md](research-log.md).

### Next queued options

1. **Feature-admission decision & `bodart-ratings-v6`:** decide whether to admit `nation`, and
   commanders at the tighter prior SD 0.5, as the
   [robustness test](../artifacts/bodart-commander-robustness-v1.md) recommends, with an explorer to
   match. The `52` reserved-final 1814–1815 entries stay protected.
2. **Merge the Wars of Louis XIV rows into a `v6` cohort:** `50` new rows, which lift `1650–1699` from
   `12` rows to `62`. The same migration should settle three `v5` rows with doubtful OCR years and two
   `v5` identity errors in this period (two dukes of Lorraine under one label; William III under two).
   See the [design](bodart-louis-xiv-v1.md#5-counts-with-v5) and the
   [report](../artifacts/bodart-louis-xiv-v1.md#combined-with-bodart-ratings-v5).

## Open owner decisions

- **Admitting nation and commanders into `v6`:** both passed `bodart-commander-robustness-v1`,
  commanders for other years only. Sovereign-built armies (Sweden, Prussia, Grande Armée) still mix
  confounding with mediation. Needs an explicit admission decision before replacing `v5` as the
  default model.
- **Graded outcomes:** the complete 22-entry [1805 pilot](research/napoleonic-1805-loss-feasibility-v1.md)
  does not support one common loss-based grade, and `bodart-graded-vs-binary-v1` confirmed binary
  `1/0` outperforms `g_comp` on win/loss prediction. A broader strategic-outcome scale remains
  undecided; see [owner ideas](#owner-ideas-to-design-later).

## Milestones

| Milestone | Status |
| --- | --- |
| 0. Working research foundation | Complete (infrastructure only) |
| 1. First reviewed campaign dossiers | Coverage complete (`384` ACW + `325` Napoleonic). Cross-engagement identities, replacement boundaries, and information sets remain |
| 2. Baseline audit and expanded coverage | ACW coverage, Bodart bulk table (`1,682` entries), and four pre-Napoleonic compact wars done (`480/624` checked in `v5`); OCR/identity limits stay visible. Original-project reproduction retired |
| 3. Enriched prediction and command inference | Exploratory ratings (`v5`) + nation confounding (`v1`), its robustness test, era-slope, and graded-vs-binary diagnostics done. Formal `v6` admission, mediator/confounder separation, and locked final-set test remain |
| 4. Inspectable research interface | Static site, `v5` interactive explorer (93 orders + 409-row `g_comp` toggle), and Napoleonic pilot views live. Nation-adjusted explorer toggle and wider disputes views remain |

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

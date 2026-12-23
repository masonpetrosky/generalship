# Working on Generalship

Read `README.md`, `docs/methodology.md`, and `docs/roadmap.md` before substantial work.
For evidence changes, also read `docs/evidence-contract.md` and `docs/sources.md`.
`docs/research-log.md` and `docs/source-additions.md` are history: read the entries
your task touches, not the whole log.

- Keep missing values, source disputes, and coverage denominators visible.
- Cite inspected passages and retain source IDs, locators, and SHA-256 hashes.
  Never substitute model recollection for a source.
- Preserve pinned raw inputs; add a versioned source and documented migration
  when changing evidence. Keep cohort changes explicit and reproducible.
- Do not invent morale/readiness scores, causal effects, win probabilities, or
  independent review records. A source-backed claim can still be historically wrong.
- Preserve the distinction between predictive residuals, tactical effects, and
  campaign contribution. Commander-created advantages may be mediators.
- No automatic attribution to every listed commander. No battle/campaign double counting.
- Draft dossiers do not modify model inputs. Implement a reviewed feature-admission
  contract before adding enriched predictors.
- Tests/builds run offline with Python 3.11+ and the standard library. Keep runtime
  dependencies minimal. Network fetching is explicit; model jobs are not part of tests.
- Run `make check` for logic/data-contract changes. Regenerate with `make reproduce`
  after code or input changes; update the prepared packet if its evidence changed.
- Inspect the generated report, preserve failing or unimproved results honestly,
  and report exact coverage and remaining limits. Never validate by reputation.
- Keep `README.md` a short public overview and `docs/roadmap.md` to the current
  priority, open owner decisions and milestone status. Record per-batch pass
  summaries in `docs/research-log.md` and new sources in `docs/source-additions.md`;
  update the README only when its status, results or instructions change.

## Research scope and stopping rule

- Owner direction, 2026-10-20: prioritize testing whether AI improves WAR-style general
  ratings, with quick, provisional comparisons and scalable structured battle tables.
  Reuse existing inputs before adding research. For new extensions, extract source-linked
  fields in bulk, preserve unknowns and investigate consequential exceptions selectively;
  a full seven-dimension dossier is not a prerequisite for an exploratory table.
  No new enriched predictor enters a frozen model without its admission contract.
- Owner direction, 2026-10-20: develop independently from historical sources and our
  own model definitions. Do not import Arsht's data or code or use his ranking as
  the target. Preserve the earlier comparison as a historical result.
- Owner direction, 2026-12-22: educated guesses about army sizes are fine. The project is
  a fun activity and need not be maximally rigorous. So a missing army size alone does not
  rule out a battle or a source in new work: guess it and mark it as a guess.
- Owner direction, 2026-12-22: a full ranking list of generals is the whole point of the project.
  `artifacts/ranking.md` was that list until 2026-12-23 (see below for the list that is now first). Keep both lists first in the README and on the website, and
  update it whenever its battles or its model change (`docs/world-ranking-v1.md`).
- Owner direction, 2026-12-22: the audience is people on the internet who like generals, not
  academics, and the project may become a long YouTube video. The public pages (home, ranking,
  generals, how it works) use plain words and stay uncluttered: no comparison of versions such as
  v7 and v8, no networks, draws or log loss. Those belong in the research notes.
- Owner direction, 2026-12-22: the list covers all of history and has the heavy hitters. Everyone in
  Arsht's data with at least three battles should be in it; use his names for that check only,
  never his battles, code or scores. Wikipedia's battle articles are a source for this list.
- Owner direction, 2026-12-22: every general in the list has a description of who that was, in our own
  words where possible, checked against a saved source like any other claim.
- Owner direction, 2026-12-23: the public pages do not present uncertainty (no ranges of places or scores). It is not an
  academic project. The CSV and the method keep them.
- Owner direction, 2026-12-23: judge the full impact of a general, not only the battles. `artifacts/greatest-generals.md` is now the first list in the README and on the
  website, and `artifacts/ranking.md` (battles only) is the second. Own judgement and subagents are allowed for its grades; follow `docs/greatest-generals-v1.md`, give new people a blind second
  grade, and never change a grade because of the place it leads to. Update it whenever the ranking by battles changes (`python3 -m generalship.greatest --write`).
- If a dossier first pass is explicitly needed, prioritize comparable coverage across
  its frozen cohort, grouped by complete source campaigns. Read `docs/roadmap.md`;
  an unresolved question in an old packet is not automatically the next task.
- Default first pass: inspect up to three source families per battle and make at
  most one targeted follow-up for its most consequential gap. Reuse relevant
  campaign sources; copies and reprints are not independent families. This is an
  effort ceiling, not a quota or a substitute for checking every cited passage.
- Address the existing evidence dimensions with supported claims or explicit
  unknowns, record what was checked and deferred, then move to the next battle.
  A draft need not resolve every clock, picket post or source lineage.
- Verify first-pass work by complete campaign before moving on. Fix extraction
  errors, but do not turn each unresolved historical question into another packet.
- Deeper work must identify the concrete admission or methodological decision it
  could change and have a bounded scope, or follow an explicit owner request.
  Shiloh's Agate/overnight provenance follow-ups are parked; retain all evidence
  and unknowns. Coverage, verification and feature admission stay distinct.
- New Napoleonic first passes follow brief v3's completion checklist and stopping rule.
  Keep campaign contribution, the outcome-unused methods checkpoint and historical rating
  runs distinct; see `docs/napoleonic-methods-v1.md`. `make reproduce` never runs the synthetic job.
- The owner discontinued second-opinion prompts on 2026-10-18. Do not prepare them unless asked.
  Calibration is preparation only; retain the no-subagents and primary-verification policies.

## Review policy

- Owner policy, 2026-10-06: there is no separate design or evidence review step.
  The primary agent designs, implements and verifies its own work, and does it
  correctly the first time. Before committing:
  - inspect every cited passage;
  - test new logic and run `make check`;
  - recheck counts, denominators and generated reports;
  - fix what you find.
- This replaces the separate Claude Opus 5.5 `high` reviewer policy of 2026-09-24
  and the earlier GPT-6 Astra `xhigh` policy. Completed reviews remain valid
  records of their own scope.
- Label work as primary-verified. Never describe it as separately or independently
  reviewed, and never create a review record for a review that did not happen.
- Run a separate review only when the owner explicitly asks for one. The
  `evidence-reviewer` agent in `.claude/agents/` remains available for that.
- Verification does not admit features or change frozen model inputs. Keep versioned
  data records, review bundles and source records immutable.
- Owner policy, 2026-12-06: `.py` code-file SHA-256 checks are relaxed across verification
  routines so Python code can be linted (`ruff`), type-checked (`pyrefly`), and refactored
  freely; Git commit history preserves exact historical code, while all data, source, cohort,
  design SHA-256 bindings and numerical result verifications remain strictly enforced.

## Commit and push cadence

- Push coherent, validated work promptly after a completed change or a small
  related batch of commits. The owner authorizes routine pushes to `origin/main`
  for this repository without another confirmation. Follow an explicit later
  override and retain the evidence and validation requirements above.
- Owner decision, 2026-12-23: the full checks run on the owner's Mac, not on GitHub, whose Macs were
  often not available. The hook `.githooks/pre-push` (switched on by `make hooks`) tests a clean copy of
  each pushed commit on Python 3.11 and 3.15 and stops the push if anything fails. It takes about three
  minutes, so run `make check-push` in the background after committing and push once it has passed.
  Never skip it with `--no-verify`. GitHub only lints, checks types and publishes the website; the full
  checks can be started there by hand (`gh workflow run check`).
- Use normal fast-forward pushes. Verify the remote commit after pushing and
  report any work that remains local.

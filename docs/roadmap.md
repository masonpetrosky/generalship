# Roadmap

This file holds the current priority, the decisions waiting on the owner and the status of each
milestone. Completed work is recorded in the [research log](research-log.md), which also keeps
everything this roadmap recorded up to 2026-10-06. Registered sources are listed in
[source additions](source-additions.md).

## Current priority: independent, broader commander modelling

**Owner direction, 2026-10-20:** the goal is to see whether AI can improve on WAR-style
ratings of generals. Prioritize useful provisional results and fast iteration. Use
source-linked structured tables for expansion, with unknowns visible and targeted
research on consequential exceptions. Full dossiers, further measurement audits and
unrelated interface features are not the default next task. The owner then chose independence
from Arsht's work: use historical sources and our own model definitions, without importing
his dataset/code or treating his ranking as the target. Exact reproduction of his project
is no longer a deliverable.

**Completed (2026-10-20):** the [Civil War comparison](../artifacts/commander-comparison-v1.md)
puts Arsht-style cumulative residual scores beside existing shrunk commander estimates
on 301 battles in 108 groups, with provisional within-side orders for 91 of 313 saved
commanders. A better ranking is not demonstrated: the full model is slightly worse under
equal campaign weighting; the simpler variant's campaign uncertainty spans no improvement.
Coverage, uncertainty, order changes and held-out prediction are visible. Saved forecasts
and rating run 4's unsuccessful verdict are unchanged; no model was fitted. This adapts
the scoring idea rather than reproducing Arsht's published rankings, and both score columns
already use our AI-researched inputs.

**Completed (2026-10-20 local / 2026-10-21 UTC):** the
[direct Bodart table](../artifacts/bodart-bulk-v1.md) processes all 552 battle-description
pages (49–600), producing 1,682 candidate entries. It reuses 708 checked transcription
entries and adds 974 OCR candidates, including 34 with scoped primary image checks.
There are 1,040 paired personnel readings and 70 unresolved years. The CSV keeps source
IDs/hashes, exact locators, raw readings and image-correction provenance. The OCR replay
retains errors; no historical outcome is fitted, cohort migrated or predictor admitted.

**Completed (2026-10-21):** the [broader provisional ratings](../artifacts/bodart-ratings-v1.md)
use a separately admitted descriptive model on 542 field engagements from the direct
table, with 669 printed command labels and 72 orders within connected opponent components.
The [fixed design](bodart-ratings-v1.md), implementation and cohort were pushed before the
fit. Command labels improve decade-held-out point log loss versus force-only under both
weightings; equal-decade performance still loses to equal odds. Unresolved aliases, 204
disconnected components, OCR errors and broad conditional intervals limit interpretation.
354/542 force pairs are checked; all 52 reserved-final entries are excluded. Earlier frozen
models and inputs are unchanged. The primary verifies the saved fit and forecasts;
ordinary reproduction verifies this saved run without refitting it.

**Completed (2026-10-21):** the [alias cleanup and rerun](../artifacts/bodart-ratings-v2.md)
consolidates eight source-backed name groups on the exact same 542 rows and 28 decade
folds. Eight Bodart index images support 22 original labels across 111 side appearances;
omitted index references and questionable printed titles stay visible. There are now
655 labels, 68 orders and 201 opponent components. Napoleon has one 38-engagement record,
Wellington one 10-engagement record. Point log loss improves from 0.638346 to 0.618308 per
battle and from 0.701488 to 0.696562 per decade, still worse than equal odds under decade
weighting. The fitting engine, settings, raw readings, v1 records and final reservation
are unchanged. This is scoped compiler identity, not independent historical adjudication.

**Completed (2026-12-06):** the [Seven Years' War compact comparison](../artifacts/bodart-syw-v1.md)
covers all 112 candidate entries (59 single-field engagements) in Bodart's *Siebenjähriger Krieg*
section (printed pp. 214–249). Selective primary image checks across all 20 `SCHLACHT` pages plus
p. 238 (36 field entries checked) and five Bodart alphabetic-index alias groups (pp. 921, 928,
933, 950; zero omissions) expand admitted rows from **19 unverified v2 rows to 40** (32 primary
image-checked, 8 unchanged OCR candidates; 57 labels across 20 components; 11 ordered labels
with `≥ 2` appearances, 6 with `≥ 3`). Image checking fixed major OCR force reversals (Breslau
90,000→30,000, Krefeld 81,000→31,000, Landeshut 88,700→38,700, Zorndorf 88,000→33,000, Torgau
68,000→66,000), doubling the fitted force slope (`beta` 1.105→2.182; 2.339 image-checked-only),
while keeping genuine joint commands (Rossbach, Kunersdorf, Vellinghausen) and Warburg's missing
winner commander excluded. Leave-one-year-out log loss (7 folds, 1756–1762) improves from
0.567333 (force-only) to 0.513290 (force + command) per battle and 0.591144 to 0.496896
year-weighted (equal odds 0.693147), with 19/40 held-out rows having zero seen labels and wide
conditional intervals spanning zero. Earlier frozen cohorts, runs and the 52 reserved-final
entries remain unchanged.

**Completed (2026-12-06):** the [Bodart v3 paired rerun](../artifacts/bodart-ratings-v3.md)
keeps the exact same 542 engagements and 28 calendar-decade folds as v1 and v2 while applying
(1) primary page-image checks to all 17 anomalous unchecked v2 rows plus Torgau (18 checked,
**9 OCR force errors corrected**, raising checked pairs from 354 to 372/542) and (2) **11
additional Bodart alphabetic-index alias groups** (19 total with v2; three index omissions
explicitly recorded). Labels consolidate from 655 to 637, provisional orders rise from 68 to 73,
and opponent components tighten from 201 to 189 (largest component 176→186). On the unchanged
solver, held-out performance improves monotonically from v1→v2→v3 and **beats equal odds
(0.693147) under both weightings for the first time**: **0.614992** per battle (0.214283 Brier)
and **0.688337** equal-decade (0.247158 Brier), versus 0.662347 / 0.718457 for v3 force-only
and 0.618308 / 0.696562 for v2. Earlier frozen cohorts, runs and the 52 reserved-final entries
remain unchanged.

**Completed (2026-12-06):** the [1701–1714 Spanish Succession & Great Northern War compact comparison](../artifacts/bodart-1701-1714-v1.md)
covers all 140 entries (55 single-field engagements) in Bodart's contiguous *Nordischer Krieg —
Spanischer Erbfolgekrieg* section (pp. 124–171). Primary image checks on all 24 `SCHLACHT` pages
(41 field entries checked) and six Bodart index alias groups (pp. 933, 944, 946, 949, 950, 953;
zero omissions) expand admitted rows from **16 v3 rows to 42** (38 primary image-checked, 4 OCR
candidates; 54 labels in 15 components; 18 ordered labels `≥ 2`, 7 `≥ 3`), fixing OCR force
errors at Ramillies (`80k → 60k`), Turin (`48k → 42k`), Propoisk (`18k → 13k`), and Schellenberg
(`26k → 25k`), while keeping genuine joint commands (Blenheim, Oudenarde) and printed-indecisive
Luzzara excluded. In sharp contrast to the Seven Years' War (`beta = 2.182`), outnumbered forces
won frequently in 1701–1714 so force size has near-zero slope (`beta = 0.019`) and force-only
loses to equal odds (0.714240 per battle / 0.730928 year-weighted). Adding command labels still
improves over force-only under both weightings (**0.688222** per battle, beating equal odds;
**0.710621** year-weighted, still behind equal odds), with Vendôme (`4–0`), Eugen (`3–1`), and
Marlborough (`2–0`) leading Component 1 and all conditional intervals spanning zero.

**Completed (2026-12-06):** the [graded-outcome exploratory pilot](../artifacts/bodart-graded-v1.md)
tests moving beyond binary `1/0` win/loss on our 32 already-inspected Seven Years' War engagements
(**31 paired-loss rows**, 18 with full `Gesamt-Verlust` on both sides, 13 mixed; Hilbersdorf
`BL246-013` excluded for missing winner loss). Pure net loss-share margin (`m_loss`) is too
outlier-driven for out-of-sample command prediction on 31 rows (leave-one-year-out RMSE `0.1918`
force+command vs `0.1850` force-only), whereas a bounded composite grade (`g_comp`, combining
tactical win/loss `±1` with clipped loss-share margin) beats both force-only and zero baseline
cleanly (**0.5726** vs **0.6277** battle RMSE; **0.4878** vs **0.5966** year-weighted RMSE) while
discounting Friedrich II's three pyrrhic victories (Lobositz `-2.2 pp`, Prag `-0.2 pp`, Torgau
1760 `-7.6 pp`). Earlier frozen cohorts, runs and the 52 reserved-final entries remain unchanged.

**Completed (2026-12-06):** the [Bodart v3 interactive static explorer](https://masonpetrosky.github.io/generalship/bodart/explorer.html)
(`generalship/bodart_explorer.py`, built by `python3 -m generalship site`) presents all **73
provisional within-component orders** (`≥ 3` appearances) from `bodart-ratings-v3` with commander/
opponent/battle search, component/century/minimum-battle filters, live sensitivity toggles
(`Main SD 1.0`, `Prior SD 0.5`, `Prior SD 2.0`, `Checked-only 372 rows`), visual 95% Laplace
interval bars, and expandable per-commander engagement tables linked to Bodart scans—working
without JavaScript as well. Read-only interface; no model is refitted.

**Completed (2026-12-06):** [Bodart ratings v4](../artifacts/bodart-ratings-v4.md) integrates
our already-verified Seven Years' War (+21 rows) and 1701–1714 (+26 rows) cohorts into `v3`,
expanding the multi-century model from **542 → 589 engagements** (**435/589 checked = 73.9%**,
691 labels, **82 provisional orders** across 200 components) with two index-backed cross-section
bridges (Karl von Lothringen and Karl Wilhelm von Braunschweig). Across all 589 rows and 28
decade folds, v4 still beats force-only and equal odds (`0.693147`) under both weightings
(**0.619021** battle / **0.692401** equal-decade vs `0.662247` / `0.715116` force-only), while
on the paired 542-row subset v3 remains slightly tighter (`0.614992` / `0.688337` vs v4's
`0.616504` / `0.697089`). The interactive explorer (`bodart/explorer.html`) now serves all 82
v4 orders. Earlier frozen cohorts, runs and the 52 reserved-final entries remain unchanged.

**Completed (2026-12-06):** the [1701–1714 graded-outcome replication](../artifacts/bodart-graded-1701-v1.md)
replicates `bodart-graded-v1` with zero new downloads on all **38/38** primary image-checked
Spanish Succession & Great Northern War engagements (10 full `Gesamt-Verlust` pairs, 28 mixed;
3 pyrrhic wins: Golowtschin `-18.3 pp`, Riga `-1.0 pp`, Kasaritsch `-0.8 pp`). Unlike the
Seven Years' War pilot, adding command labels improves over force-only on **both** targets across
12 leave-one-year-out folds: `m_loss` (**0.3006** vs **0.3081** battle RMSE; **0.2657** vs
**0.2877** year-weighted, also beating zero baseline) and `g_comp` (**0.8120** vs **0.8256**
battle RMSE; **0.8022** vs **0.8180** year-weighted; essentially tied with zero baseline `0.8111`
on battle RMSE). Peter I (`1–1`, decisive Poltava) overtakes Karl XII (`4–2`, two pyrrhic wins)
in Component 2, and Starhemberg moves from `#4` to `#2` in Component 1, while conditional 95%
intervals still overlap widely. Earlier frozen cohorts, runs and the 52 reserved-final entries
remain unchanged.

**Completed (2026-12-06):** the [multi-era graded-outcome comparison](../artifacts/bodart-graded-multi-v1.md)
scales `bodart-graded-v1` with zero new downloads across **364** checked Bodart engagements
(295 double-transcribed Napoleonic/1791–1815 rows from `frame-v1.json`, 31 Seven Years' War,
38 1701–1714; 100 full `Gesamt-Verlust` pairs, 264 mixed; 31 pyrrhic wins; 366 canonical `v4`
labels across 78 components, 66 with `≥ 3` appearances; 52 checked candidates excluded for
missing/unquantified losses; all 52 reserved-final 1814–1815 French-war entries excluded).
Across 41 leave-one-year-out folds, bounded `g_comp` decisively beats both force-only and zero
baseline under all four metrics (**0.6905** vs **0.7235** battle RMSE, **0.5868** vs **0.6721**
battle MAE; **0.6703** vs **0.7221** year-weighted RMSE, **0.6095** vs **0.6919** year-weighted
MAE), whereas unclipped `m_loss` remains noisy per battle (`0.2256` vs `0.2246` force-only;
`0.2227` vs `0.2257` year-weighted). Fourteen commanders have conditional 95% CIs strictly above
zero on `g_comp` (led in Component 1 by Suworow `+0.765`, Napoleon `+0.662`, Davoust `+0.643`,
Wittgenstein `+0.609`, and Wellington `+0.543`; Vendôme `+0.640` in Comp 2; Daun `+0.537` and
Friedrich II `+0.469` in Comp 3), though top pairwise intervals still overlap. Earlier frozen
cohorts, runs and the 52 reserved-final entries remain unchanged.

**Completed (2026-12-06):** upgraded the interactive static Bodart explorer
(`generalship/bodart_explorer.py`, `bodart/explorer.html`) with a **`Graded g_comp (364 rows)`**
sensitivity toggle, per-commander `g_comp` rank/estimate tags and 95% CIs, and per-battle
net loss-share margins (`m_loss`) with `Pyrrhic` win badges inside every commander's expandable
engagement table (progressive enhancement; works without JavaScript; read-only, zero refits).

**Completed (2026-12-06):** the [Thirty Years' War compact comparison](../artifacts/bodart-tyw-v1.md)
covers Bodart's contiguous *Periode des dreißigjährigen Krieges* section (pp. 49–77, 92 entries /
70 land field candidates; all 22 `SCHLACHT` pages / 53 field entries primary image-checked; 10
index-backed alias groups with zero omissions), expanding admitted rows from **19 unverified v4
rows to 54** (49 primary image-checked, 5 OCR candidates; 64 labels across 16 components, 21 with
`≥ 2` appearances, 12 with `≥ 3`). Fixed major OCR errors at Breitenfeld 1631 (Tilly `84k → 34k`,
Gustavus `missing → 36k`), Tuttlingen 1643 (Mercy `82k → 22k`), Nördlingen 1634 (`36k → 35k`),
Allersheim 1645 (`1646 → 1645`, loser `18k → 16k`, Condé restored), Rocroi, Lützen, and Lens,
while keeping genuine joint commands (Marston-Moor, Naseby, Zusmarshausen) and Wolfenbüttel's
missing forces excluded. Across 23 leave-one-year-out folds, binary `1/0` force + command beats
both force-only and equal odds (`0.693147`) under **both** weightings (**0.668575** battle /
**0.691812** year-weighted vs `0.710064` / `0.712960` force-only), and on the 45 checked
paired-loss rows `g_comp` again beats both force-only and zero baseline (**0.8221** vs **0.8681**
battle RMSE; **0.8032** vs **0.8638** year-weighted) while `m_loss` loses (`0.3342` vs `0.3206`).
Condé (`4–0`), Torstenson (`4–0`), and Banér (`3–0`) lead Component 1 and Gustav II. Adolf
(`4–1`) and Wallenstein (`2–1`) lead Component 2 across all sensitivities, with wide conditional
intervals spanning zero.

**Completed (2026-12-06):** [Bodart ratings v5](../artifacts/bodart-ratings-v5.md) integrates
`bodart-tyw-v1` (+35 rescued 17th-century rows and 10 index alias groups, plus the pinned
`p924.jpg` Condé bridge linking Seneffe 1674 to the Thirty Years' War) into `v4`, expanding the
multi-century model to **624 binary engagements** (**480/624 checked = 76.9%**, 721 labels,
**93 provisional orders** across 201 components) and **409 checked graded-outcome engagements**
spanning four centuries (1619–1815). Across 28 decade folds, v5 achieves our best equal-decade
log loss to date (**0.685216** vs v3's `0.688337`, v4's `0.692401`, force-only `0.709647`, equal
odds `0.693147`) alongside **0.621892** battle log loss (paired 542-row subset improves over v4:
`0.615285 / 0.691724` vs `0.616504 / 0.697089`). Across all 409 graded rows (63 leave-one-year-out
folds), bounded `g_comp` decisively beats force-only and zero baseline (**0.7046** vs **0.7392**
battle RMSE; **0.7120** vs **0.7635** year-weighted). Updated the interactive explorer
(`bodart/explorer.html`) to serve all 93 v5 orders and the 409-row `g_comp` graded toggle.

**Completed (2026-12-06):** the pre-registered [head-to-head graded vs binary test](../artifacts/bodart-graded-vs-binary-v1.md)
evaluates `g_comp` and `m_loss` training directly against binary `1/0` logistic training on
held-out binary win/loss prediction across all **409** checked engagements (63 leave-one-year-out
folds and 11 leave-one-decade-out folds, strictly in-fold nested calibration, zero test-loss
leakage). **Negative result on binary win prediction:** binary `1/0` outperforms nested-calibrated
`g_comp` on every metric (**0.592355** vs **0.602918** battle log loss; **0.202875** vs
**0.206713** Brier; **0.7498** vs **0.7358** AUC; paired year-cluster bootstrap Δ `+0.0104`,
95% CI `[-0.0019, +0.0243]`, and `0.614378` vs `0.624146` on decade-held-out CV). Naive in-fold
calibration blows up to `0.992475` log loss, confirming why nested OOF calibration is essential.
Both binary `1/0` and `g_comp_nested` decisively beat `force_only` (`0.659032`, `0.6683` AUC)
and `m_loss_nested` (`0.638127`, `0.6942` AUC). Disposition: retain binary `1/0` as the primary
win/loss probability model and `g_comp` as a complementary quality-of-victory diagnostic.

**Completed (2026-12-06):** the pre-registered [era-varying force-slope experiment](../artifacts/bodart-era-slope-v1.md)
tests hierarchical era-specific force slopes (`(beta_0 + delta_era) * x` across `17th c.`,
`18th c.`, `Napoleonic`, and `post-1815`) on all **624** `v5` engagements (28 decade folds, zero
new downloads). Fitted slopes differ substantially by era (`+0.37` in 17th c., `+0.82` in 18th c.,
`+1.15` Napoleonic, `+0.54` post-1815 at `delta_sd = 0.5`). Moderate shrinkage (`delta_sd = 0.5`)
improves point equal-decade log loss from **0.685216** to **0.676997** (and decade Brier `0.2461`
to `0.2421`, improving 3 of 4 eras: 17th c. `-0.020`, Napoleonic `-0.002`, post-1815 `-0.010`),
while battle-weighted log loss is essentially tied (`0.622718` vs `0.621892`) and paired
decade-cluster bootstrap 95% CIs span zero (`[-0.0257, +0.0087]` decade, `[-0.0081, +0.0138]`
battle). Disposition: retain as a promising diagnostic while keeping pooled `v5` as the simpler
default baseline.

**Completed (2026-12-06):** the pre-registered [nation / army confounding experiment](../artifacts/bodart-nation-confounding-v1.md)
extracts primary belligerents deterministically on **611 / 624** (`97.9%`) `v5` engagements
(`data/napoleonic/frame-v1.json` + `artifacts/bodart-bulk-v1.csv`; `13` unmapped OCR rows excluded,
zero invented labels; 39 nations/belligerents across 28 decade folds, zero new downloads) to test
how much of estimated commander skill (`theta_cmd`) is army/state quality (`gamma_nation`).
**First decisive improvement over `v5`:** `force + nation + command` (`gamma_sd = 1.0, theta_sd = 1.0`)
achieves **0.577792** battle / **0.569362** equal-decade log loss (`0.196369` / `0.191507` Brier)
versus `0.620371` / `0.682410` for `force + command` (`v5`), beating `v5` with paired decade-cluster
bootstrap 95% CIs strictly below zero under **both** weightings (battle Δ `-0.04572` [`-0.09294`,
`-0.00864`]; decade Δ `-0.11258` [`-0.20667`, `-0.00602`], `98.2%` improved). `force + nation` alone
(`0.597146` / `0.570264`) also beats `force_only` (`0.664345` / `0.708367`) and `force + command` on
equal-decade CV, while adding commanders on top of nation still improves battle-level log loss
decisively (`-0.01805`, 95% CI `[-0.03023, -0.00142]`). Across `92` commanders with `>= 3`
engagements, **86.9%** of RMS commander `theta` survives (`0.6221 → 0.5408`, Pearson `r = 0.9189`):
Napoleon (`+2.271 → +1.999`) and Wellington (`+1.558 → +1.337`) remain clearly on top, Wittgenstein
(`+1.136 → +1.257`) and Archduke Charles (`+0.620 → +0.639`) rise slightly, and Gustav II Adolf
(`+0.846 → +0.349`), Torstenson (`+0.873 → +0.530`), and Friedrich II (`+0.913 → +0.627`) shrink
most beside strong nation effects (`sweden +1.490`, `prussia_germany +1.025`, noting that army
quality built by a sovereign commander can act as a causal mediator). Remains a diagnostic until an
explicit feature-admission decision for a future `v6` model.

**Next:** add a fourth pre-Napoleonic compact war comparison — the Wars of Louis XIV (1650–1697,
Bodart pp. 78–123; Turenne, Condé, Luxembourg, Montecuccoli, Sobieski, William of Orange) — to
bridge 1648 directly to our 1701–1714 cohort. Further general audits and per-entry dossiers are
not queued. The 1814–1815 final reservation remains protected; historical causal identification
is a longer-term question.

## Napoleonic work already completed

The owner chose the Napoleonic Wars on 2026-09-25 and decided the seven scoping questions on
2026-10-06 ([scoping note](napoleonic-scoping.md),
[record](../data/napoleonic/owner-decision-scoping-2026-10-06.json)):

- **Frame:** Bodart's 1908 *Kriegs-Lexikon*, every entry for 1792–1815 in the wars France fought,
  frozen as printed.
- **First cohort:** the 1805–1815 campaigns.
- **Sides:** France and its allies against their opponents.
- **Outcome:** Bodart's recorded winner.
- **Sources:** each side's own public-domain sources.
- **Research:** strength and responsibility researched in full.

**Done (2026-10-06):** the frame is built and frozen ([design](napoleonic-frame.md)).

- Bodart's scan is pinned, and pp. 268–490 are transcribed twice from the page images, reconciled
  and audited.
- The frame holds **663 engagements** of 1792–1815 in France's wars, out of 708 entries.
- **Cohort v1** holds the **325 land engagements of 1805–1815** in 16 campaign groups.

**Done (2026-10-06 and 2026-10-16):** the evidence path. Napoleonic drafts have their own
directory and a validator bound to cohort v1, and a campaign group's packet is written from the
frame. Brief v2 adds the coded posture and fortification dimensions of decision 7, and the source
check now rebuilds every selection from its parent.

**Done (2026-10-18):** the bounded
[methods checkpoint](research/napoleonic-methods-checkpoint-v1.md). Its design/code were pushed
before execution. Five fixed synthetic scenarios ran with 100 recoveries and 20 validation
repetitions each; no historical outcome was fitted. The army-only scenario improves prediction
with zero commander effects. Planted commander effects are weakly recovered on conservative
printed labels. Actual commander–army identification is not assessed without a verified army
registry, and the worked campaign specification remains not estimable. All results and nulls
are retained. Compact packets, brief v3's checklist and reproducible research screens are in
use. Calibration is a prepared, unscored 47-task sample; no separate reviewer or subagent ran.

**First-pass research coverage complete (2026-10-19):** all 325 entries in all 16 complete groups, primary-verified. The dossiers hold 4,846 claims and 1,085 explicit unknowns; coverage is not reconciliation or feature admission:

| Group | Drafts | Recorded usage |
| --- | ---: | ---: |
| `third-coalition 1805` | 22 | about 14.6 million tokens |
| `third-coalition 1806` (Naples) | 4 | about 2.3 million tokens |
| `fourth-coalition 1806` | 23 | about 28.4 million tokens |
| `fourth-coalition 1807` | 19 | unavailable; no complete meter exposed |
| `peninsula 1808` | 17 | unavailable; no complete meter exposed |
| `peninsula 1809` | 19 | unavailable; no complete meter exposed |
| `fifth-coalition 1809` | 36 | unavailable; no complete meter exposed |
| `peninsula 1810` | 11 | unavailable; no complete meter exposed |
| `peninsula 1811` | 19 | unavailable; no complete meter exposed |
| `peninsula 1812` | 8 | unavailable; no complete meter exposed |
| `russia-1812 1812` | 31 | unavailable; no complete meter exposed |
| `liberation 1813` | 52 | unavailable; no complete meter exposed |
| `peninsula 1813` | 12 | unavailable; no complete meter exposed |
| `liberation 1814` | 34 | unavailable; no complete meter exposed |
| `peninsula 1814` | 3 | unavailable; no complete meter exposed |
| `hundred-days-1815 1815` | 15 | unavailable; no complete meter exposed |

The [research log](research-log.md) retains every batch, whole-group check and correction.
No first-cohort entry remains without a draft. The
[Hundred Days pass](research/hundred-days-1815-first-pass-v1.md) completes the group including
Italy, Belgian battles and frontier sieges, preserving strength, timing, command and closure
alternatives. Exact army identities, authority clocks and matched original local returns remain
unresolved. No additional first-pass or historical deep dive is queued merely because an old
packet retains an unknown.
This is source research; the final numerical evaluation reservation below remains unchanged.
The [1808 pass](research/peninsula-1808-first-pass-v1.md) records two source-family effort
overruns; its dossier screen does not erase them. Fix source-family assignments before substantive
reading in every new pass, as the [1809 pass](research/peninsula-1809-first-pass-v1.md) did.
Earlier usage rates describe the old workflow and are not a measured forecast for the new one.
There is no usage cap; the main session researches, drafts and verifies each group, as the
[2026-10-16 decision](../data/napoleonic/owner-decision-research-mode-2026-10-16.json) requires.

**Done (2026-10-19):** a bounded [strength/command ledger design](napoleonic-ledgers-v1.md),
worked on the smallest complete development group, `third-coalition 1806` (four entries/eight
sides). It indexes 31 strength/responsibility claims with 43 strength and 28 command-role
observations; 46 distinct cited passages were re-inspected on 26 pinned images. The
[result](../artifacts/napoleonic-ledger-design-v1.md) leaves all eight opening mappings blocked,
with null army identities and null force/person selections. No input was admitted or historical
outcome fitted.

**Done (2026-10-19):** the same entries' [boundary/membership specification](napoleonic-boundaries-v1.md),
with 40 adopted passages on 23 re-inspected pinned images, 29 events, 18 source-specific orderings,
seven scenarios and 30 membership cases. Six local component candidates, seven conditional
exclusions and 17 unresolved cases preserve the distinction between troops at contact, distant
posts, later departures and later presence. All eight complete opening/force mappings remain
unresolved; no force, person or army is selected. The old design and dossier bytes are unchanged.

**Done (2026-10-19):** the same entries' [person/authority and army-continuity mapping](napoleonic-authority-v1.md).
All 28 prior roles and two capitulation examples are mapped from 41 passages on 24 pinned images.
Four source-local co-references are supported; eight identity hypotheses and all 12 same-side
inter-engagement continuity pairs remain unresolved. Reported organization, troop command,
superior direction, acting government and delegated negotiation stay distinct. No complete
opening force/person/army pair is emitted. **Stop this four-entry measurement pilot here.**

**Done (2026-10-19):** the mechanical [development blocker inventory](../artifacts/napoleonic-blocker-inventory-v1.md)
covers all 273 entries/546 sides in 13 complete groups. Both dossier replacement boundaries are
null throughout and typed quantity arrays are absent; separate Naples packages cover eight
blocked sides. These are record-presence findings, not absent-evidence or admission judgments.
The 52 reserved-final dossiers are excluded. The fixed 12-entry batch cap and existing-page
comparison select `peninsula 1812`: eight entries with 24 directly linked non-Bodart strength
and command pages, versus 32 pages for 1810 and 56 for 1813.

**Done (2026-10-19):** the complete `peninsula 1812`
[combined population/time/authority pass](../artifacts/napoleonic-peninsula-1812-measurement-v1.md).
All 59 strength/responsibility claims are indexed from 56 passages on 28 re-inspected images.
There are 32 numerical strength observations, seven explicit strength unknowns, 43 authority
appearances and six local associations between troop totals and named roles. **All 16 opening mappings remain
blocked; zero complete opening pairs or model rows. Stop this campaign pass here.**

**Done (2026-10-20):** the [measurement-feasibility checkpoint](research/napoleonic-measurement-feasibility-v1.md)
assesses both completed groups (12 entries/24 sides). Substantive population, boundary and
authority gaps remain beyond the deliberately null selections. Seven of 16 Peninsular sides
explicitly lack a matched own-side local count; the six co-report associations never cover both
sides of an entry. These purposive groups do not estimate corpus-wide feasibility. The checkpoint
recommends pausing wider strict-opening extraction until the command unit and authority rules
are defined; the opening target, reservation and admission/run gates remain unchanged.

**Done (2026-10-20):** the [operational-unit and authority specification](napoleonic-command-units-v1.md)
defines the appointment/force comparison unit, organizational levels, continuity/containment
rules and use-specific authority evidence. Six existing cases distinguish council/local
direction, expedition scope, troop command/delegation, later columns, reserve/sector tasks
and succession. No new person/army identity, opening selection or model row is created.
The specification stops here; wider strict-opening extraction remains paused.

**Done (2026-10-20):** the bounded [1805 appointment/objective check](research/napoleonic-1805-appointment-check-v1.md)
retains nine passages in seven contexts from one existing Alombert–Colin family, with one
targeted appointment/mandate follow-up. Imperial preparation direction, public aims, Murat's
reported nomination/scope question and task orders, and an announced personal-command event
stay distinct. No new normalized date or comparison boundary is selected. The overall imperial
pilot remains not estimable; its original record and all model inputs remain unchanged.

**Done (2026-10-20):** the separately scoped [Murat delegation check](research/napoleonic-murat-delegation-v1.md)
retains 13 passages in ten contexts from one existing family. Specific delegated tasks,
conditional cross-corps coordination and prescribed relative time conditions are supported;
general-command scope and an effective appointment window remain unresolved. The Emperor's
superior authority is retained. No original pilot is revised, no replacement eligibility is
inferred and no resource/outcome extraction begins. The source check stops here.

**Done (2026-10-20):** the [Rastatt window go/no-go decision](research/napoleonic-rastatt-window-decision-v1.md)
re-inspects one existing passage/context. **No-go for the historical comparison on current
evidence; this candidate is closed at the window gate.** The prescribed stopping condition
governs headquarters residence, not every protection/observation/reporting duty. Source-relative
event rules are permissible, but the operative start, observed authority coverage and closure
are unestablished. Alternative conventions do not supply those observations. Retained superior
authority and earlier preparation are explicit; no analytical window, model row or feature is
selected. All earlier records remain unchanged.

**Research disposition:** retain the positive task observations and stop this pilot branch.
No new Rastatt/Murat tenure search or alternative-window packet is queued from its remaining
unknowns. Reopening needs a separately justified decision. Further resource/outcome extraction,
source fetching, wider strict-opening research and numerical runs remain unqueued.

**Done (2026-10-20):** the Napoleonic evidence explorer covers all 325 engagement dossiers
and 16 complete campaign groups. It presents the 4,846 claims, including 1,085 explicit
unknowns and 140 disputed claims, with source passages/hashes, original scope notes and
separate research/measurement/admission explanations. This is a read-only interface;
it does not select model inputs, resolve identities or reopen the stopped research branch.

**Done (2026-10-20):** the [measurement-comparison view](https://masonpetrosky.github.io/generalship/napoleonic/comparisons/index.html)
covers the existing 12 pilot engagements / 24 sides in Naples 1806 and Peninsula 1812.
It presents all 82 strength observations (including nine unknown counts and one gun count)
and 73 command-role observations with population/time/scope, recorded compatibility findings,
boundary and identity notes, and exact supporting passages/images/hashes. All 24 opening
mappings remain unresolved. The read-only view uses existing records; wider extraction stays paused.

**Done (2026-10-20):** the separate [compiler-strength benchmark preparation](napoleonic-benchmark-v1.md)
covers all 273 development entries / 546 sides. **194 pairs (71.1%)** have eligible
printed personnel totals; 82 side extracts are missing and 32 ambiguous. The
[report](../artifacts/napoleonic-benchmark-v1.md) retains every entry, population/time/units,
source passages and hashes. Its fixed sensitivities retain 194, 193 and 163 pairs;
the printed-indecisive exclusion removes none and cannot establish label independence.
The [run proposal](../data/napoleonic/benchmark-v1/run-proposal.json) binds the dataset,
design, protocol and executing code. No historical fit ran or run authorization was
created during that preparation. This compiler-description target does not relax the opening profile,
attribute command effects or use the 52 final-evaluation entries.

**Done (2026-10-20):** the owner authorized and the primary executed the exact
[compiler-strength benchmark run](research/napoleonic-benchmark-run-v1.md), preserving
the frozen proposal and every input. On 194 eligible pairs, campaign-held-out log loss
is 0.559365 for force size versus 0.680716 for the training prior; war-held-out scores
also improve. **The forward check is weak:** 37 entries in 1813 nearly tie equal odds
on log loss and are slightly worse on Brier. The unqualified-total sensitivity is
worse on both metrics in its 30-entry forward check; its separate 163-entry
campaign-weighted interval against the prior includes zero. All four fixed populations and three evaluations are published,
with calibration, uncertainty and error concentration. The 52 final entries remain
reserved. No commander model, feature admission, wider extraction or final evaluation
is queued by this descriptive result.

**Done (2026-10-20):** the bounded [1813 forward diagnostic](research/napoleonic-forward-diagnostic-v1.md)
retains all 64 entries, 37 saved forecasts and 27 exclusions. Mean predicted A-win probability
is 0.623880 versus recorded share 0.351351, while descriptive test AUC is 0.791667.
Coverage falls from 157/209 before 1813 to 37/64 in 1813. Same-row comparisons distinguish
case removal from differences between the two saved models. The five largest errors were
checked against existing full entries and five pinned images; their literal totals, side
assignments and recorded outcomes match. No refit, recalibration or historical correction ran.
All 52 final entries remain unused numerically. This motivated the fixed temporal comparison below.

**Done (2026-10-20):** the [temporal probability-correction design](napoleonic-temporal-calibration-v1.md)
and [executable proposal](../data/napoleonic/temporal-calibration-v1/run-proposal.json) are prepared,
primary-verified and bound to 16 input/code/plan files. One ridge-1 offset uses a disjoint,
completed calibration block while its base model stays fixed. Whole-group completion and
base-before-calibration guards prevent temporal overlap, including long operations whose
source-year labels precede their end dates. The primary decision region is **115/141 entries
in 1808–1812, five folds/seven groups**; 1813's 37/64 entries remain reused secondary diagnostics.
All four existing populations, five comparators and a fixed exploratory continuation rule
are retained. The proposal specifies 72 parameter fits across 24 population/year folds;
**none ran during preparation**. No final entry, feature admission or historical correction
is used. The [plan](../artifacts/napoleonic-temporal-calibration-plan-v1.md) retains all 273
development entries, warmup/exclusions and every role assignment. Its later authorized
execution is recorded below; the preparation and exact proposal remain immutable.

**Done (2026-10-20):** the owner authorized the exact
[temporal probability-correction run](research/napoleonic-temporal-calibration-run-v1.md).
It **fails the fixed exploratory continuation rule**. On 115/141 main entries in 1808–1812,
battle-weighted log loss is 0.663652 corrected versus 0.632991 for expanding force;
Brier is 0.234834 versus 0.223525. Equal-campaign scores and the unqualified-total
sensitivity also worsen, and only two of five decision years improve in log loss.
The reused 1813 scores improve but cannot enter or rescue the decision. All four
populations, six models, exclusions, parameters and scores are preserved and primary-verified
without refitting. All 52 final entries remain unused numerically.

**Research disposition:** close this correction branch and retain the uncorrected descriptive
baseline. No alternate calibration/window search, final evaluation, commander model or wider
evidence extraction is queued by the failed result. The earlier evidence and numerical records,
paused opening work, closed appointment branch and prepared extraction-review sample are unchanged.

**Done (2026-10-20):** the bounded [1805 loss-measurement pilot](research/napoleonic-1805-loss-feasibility-v1.md)
inspects all 22 entries / 44 sides in `third-coalition 1805`, using one existing Bodart family.
It retains 140 typed quantities from 72 entry/footnote passages plus seven source conventions,
checked on 11 pinned images. Numerical personnel-loss observations exist for 35/44 sides and
14/22 pairs, but paired killed/wounded counts cover only 6/22 entries and prisoner counts 1/22.
Only Verona has both printed killed/wounded-plus-prisoner totals with matching source-declared
composition. Categories, missingness, conditional surrender, subsets and printed percentage
discrepancies remain explicit. The three existing disputed outcome-claim pointers are retained,
without re-adjudicating their sources. **No-go for one common loss-based grade across this group.**

The source-local component table is retained and this pilot stops. It does not estimate feasibility
across the entire development cohort or strategic value. No model, new admitted input, source fetch,
frozen-input correction or final-set use follows. Broader extraction is not automatically queued.

**Done (2026-10-20):** the bounded [Naples objective/result pilot](research/napoleonic-naples-objective-pilot-v1.md)
retains all four `third-coalition 1806` entries/eight sides, including Amantea's 1806–1807 interval.
It separates 19 source-qualified propositions using 39 adopted passages, 26 inspected pinned
images and four existing author families. Seven sides have a source-reported intention before
the relevant action, with Gaëta's early refusal and later council kept distinct; one has only an
inferred disposition. No adopted objective has a supplied, dated pre-action document; that
does not rule out descriptive use of retrospective accounts. Eight success criteria stay null.
The reported captures of Gaëta and Amantea remain separate from speed, redeployment and
pacification; partial junction, directional retreat, conditional release and OCR limits remain
explicit. **Retain the descriptive components; no common numerical grade is supported here.**

This pilot stops with its table and feasibility decision. Prior records, model inputs and the
52-entry final reservation remain unchanged. No wider extraction, source search, historical
fit or reopening of the stopped appointment/opening branches is queued.

**Done (2026-10-20):** the [outcome evidence views](https://masonpetrosky.github.io/generalship/napoleonic/outcomes/index.html)
present the two completed pilots separately: all 22 loss entries / 44 sides and all four Naples
objective/result entries / eight sides. The 29 new pages retain 140 typed loss quantities,
19 objective propositions, coverage denominators, unknown criteria, conditional surrender,
arithmetic discrepancies and OCR-only limits, with exact passage/image/hash links. Campaigns
and dossiers link to their covered pilot. This primary-verified presentation uses existing
records; it supplies no common grade, new evidence, model input or commander credit.

**Done (2026-10-20):** the bounded [1805 context-code admission audit](research/napoleonic-1805-context-admission-v1.md)
retains all 22 entries / 44 fields and 51 source-specific claims. It tests the existing realized
posture and fortification codes for proposed retrospective prediction before first hostile contact.
All 22 posture fields are excluded for that use: actions cannot silently become prior intent.
Six fortification fields remain eligible candidates as source-qualified named-work categories;
sixteen remain blocked. `none_named` never becomes physical absence or two zero indicators.
**No-go for preparing the unchanged joint experiment: zero complete two-field rows.**

This complete-group audit stops. A fortification-only profile or a new planned-role variable
would require its own definition, coextensive force/target rows, reporting and source sensitivities,
and grouped evaluation before a separately authorized fit. No wider extraction, production
admission profile, historical fit, commander credit or final-set use follows. The report and
executed companion notebook retain the exact counts, alternatives, passages and image limits.

**Done (2026-10-20):** the [Napoleonic surprise explorer](https://masonpetrosky.github.io/generalship/napoleonic/surprises.html)
turns the saved benchmark predictions into a browsable page: 194 engagements, 54 recorded
outnumbered victories, battle/name search, campaign filters and a random battle picker.
Model surprises and outnumbered victories have separate orders, with troop totals and
evidence links on each card. This is a playful view of existing results; no model is refitted.

**Evaluation reserved before a historical outcome fit:** development is 1805–1813 (273 entries,
13 intact groups); 1814–1815 is reserved for final numerical evaluation (52 entries, three groups).
These events have already been transcribed and seen; this is not historical blinding. The
[versioned design](napoleonic-methods-v1.md#4-evaluation-decisions-fixed-before-a-napoleonic-outcome-fit)
keeps the frame unchanged, fixes comparator and sensitivity rules, and records the severe limit
of only three final groups. A complete rating design, resolved ledgers and exact owner
run authorization are still required for that original opening/causal specification.
The separately authorized broad printed-label experiment above does not claim to resolve it.

## Open owner decisions

- **Graded outcomes:** the complete 22-entry [1805 pilot](research/napoleonic-1805-loss-feasibility-v1.md)
  does not support one common loss-based grade. A broader strategic-outcome approach remains
  undecided. The [Naples objective/result pilot](research/napoleonic-naples-objective-pilot-v1.md)
  supports source-qualified descriptive components, with no defended common value scale;
  see [owner ideas](#owner-ideas-to-design-later).

## The American Civil War: where things stand

- **Frame.** [Cohort v2](cohort-v2.md): every engagement in the pinned CWSAC list, 384 in 119
  campaign groups. The 127-engagement 1862–1863 pilot (cohort v1) is kept as it was frozen.
- **Evidence.** All 384 engagements have a draft dossier. The dossiers hold 3,577 claims, 461
  explicit unknowns and 16,090 citations. Every dossier had a separate AI review before
  2026-10-06; see [review policy](#review-policy). An [extraction audit](extraction-audit.md) of
  150 random claims found no material error (Wilson 95% interval 0–2.5%) and 8 minor ones, all fixed.
- **Explorer.** A static site, built by `python3 -m generalship site` and published on
  [GitHub Pages](https://masonpetrosky.github.io/generalship/), traces each commander to their
  engagements, claims, quoted passages and pinned sources.
- **Ledgers.** The v1 ledgers cover the 91 decisive, non-aggregate pilot engagements and the v2
  ledgers the 305 in scope ([addendum](ledgers-v2.md)). Each names one responsible commander per
  side and gives a graded strength estimate. [Strength ledger v3](ledgers-v3.md) fills 99 of the
  262 sides that had no usable figure from upstream tables; the other 163 are modelled (grade E,
  [design](strength-imputation.md)).
- **Runs.** Rating runs 1–4 and two estimate evaluations; see the README's results table. Run 4
  ([memo](research/commander-ratings-v4.md)) was pre-registered with a context comparator,
  estimated τ, leakage handling and a bootstrap rule, and found no improvement under that rule.
  The runs are exploratory diagnostics outside the [admission contract](feature-admission.md), and
  the frozen baseline is unchanged.

## Milestones

| Milestone | Status |
| --- | --- |
| 0. Working research foundation | Complete (infrastructure only) |
| 1. First reviewed campaign dossiers | Coverage complete. Cross-engagement identities, replacement boundaries and information sets remain |
| 2. Baseline audit and expanded coverage | Civil War coverage and direct Bodart bulk table done; OCR/identity limits remain visible. Original-project reproduction retired by owner direction |
| 3. Enriched prediction and command inference | Exploratory historical ratings only. Napoleonic measurement specification, synthetic checkpoint and final-set reservation done; historical army/appointment identification and causal design remain |
| 4. Inspectable research interface | Static explorer, comparisons for the 12 measurement-pilot entries, and separate loss/objective views for the 26 outcome-pilot entries. Opportunity-adjusted estimates, wider disputes views and scenario toggles remain |

### Milestone 0: working research foundation (complete)

- A public repository, a Python package and CLI, and local test and reproduction commands.
- A frozen 127-engagement Civil War cohort of complete source campaign groups.
- Pinned inputs, attribution, integrity checks and exclusion accounting.
- A force-size logistic baseline with campaign-held-out evaluation and comparators.
- Deterministic coverage, predictions, research queue, report and hash receipt.

"Complete" applies to this infrastructure milestone only. Historical validation, AI extraction
quality, command attribution and better estimates of generalship have not been established.

### Milestone 1: first reviewed campaign dossiers

Deliverables:

- Campaign records and resolved commander and army identities. Command ledgers carry a commander
  registry; cross-engagement army identities remain unresolved.
- Source-dependent alternative estimates and a typed quantity schema. The schema (v3) is in use
  for Shiloh; historical reconciliation remains.
- Explicit replacement boundaries and contemporary information sets.
- Named review records and an extraction-error audit. Review records exist for every batch through
  2026-10-06, indexed in one disposition vocabulary. [Extraction audit v1](extraction-audit.md),
  done by the primary, found 0 material and 8 minor errors in 150 random claims; an independent
  extraction sample remains (Milestone 2).
- A feature-admission mapping tied to immutable sources and dossier versions.

Acceptance requires that:

- every admitted fact has traceable evidence;
- source alternatives remain visible;
- a population or timing disagreement is resolved or kept as a dispute;
- the v1 opening profile excludes post-boundary state and participation, including indirect use
  through transformations.

### Milestone 2: baseline audit and expanded coverage

- Expand directly from historical sources under our own data and model definitions.
  Preserve the earlier original-project audit as historical context; exact reproduction
  of Arsht's analysis is no longer queued.
- Enrich the frozen cohort by complete campaigns, adding credible troop estimates without
  selecting only famous or easily scored battles.
- Audit coverage by outcome, commander, campaign, engagement scale and evidence quality.

An actual model extension needs an explicit cohort, exclusion ledger and paired comparison
rows defined before model selection. Bulk OCR candidates retain their provisional status;
primary checks do not become an independent extraction sample. Sparse evidence must not
quietly become mediocre commander scores.

### Milestone 3: enriched prediction and command inference

- Predefine the campaign estimand and the causal graph.
- Add justified conditions and opponent and army context.
- Investigate whether commander assignment is confounded.
- Fit hierarchical partial-pooling alternatives only when coverage supports them.
- Evaluate on grouped held-out campaigns and a locked final test set, and check temporal
  generalization separately.
- Report calibration and clustered uncertainty.

Acceptance requires:

- better out-of-sample prediction on comparable rows;
- results robust to source and coding sensitivities;
- a separately defended causal interpretation.

A familiar-looking list of great generals is not evidence of correctness.

### Milestone 4: inspectable research interface

- An explorer that traces commander → campaign → engagement → assumption → passage. A static
  version exists (2026-10-06): commander, campaign, engagement, claim, passage, source and hash
  pages, rebuilt and published from each pushed commit. Since 2026-10-20 it also covers all
  325 Napoleonic dossiers and 16 groups, retaining unknowns, disputes and scope limits.
  The completed measurement and outcome pilots have dedicated source-linked views.
- Cumulative results, opportunity-adjusted estimates, coverage, uncertainty and source disputes,
  each shown separately.
- Scenario toggles that explain what changes.
- No double counting of battles and campaigns, and no unqualified cross-era rankings.

## Review policy

Owner policy since 2026-10-06 ([AGENTS.md](../AGENTS.md#review-policy)): there is no separate
design or evidence review step. The primary agent verifies its own work against the sources and
checks before committing, and that work is labelled primary-verified.

Earlier work had separate AI reviews:

- Claude Opus 5.5 `high`, from 2026-09-24 to 2026-10-06;
- GPT-6 Astra `xhigh`, before 2026-09-24.

Those reviews remain records of their own scope. A separate review runs only when the owner asks
for one.

## Deferred implementation choices

- **Research authoring and paid automation:** policies remain undecided.
- **External researchers:** evidence packets also work with an external researcher of the
  user's choice.
- **Extraction libraries:** LangExtract or another library can be evaluated later, against a
  measured need for source alignment.
- **Frozen-ledger corrections:** corrections to a dossier that a frozen ledger binds are installed
  under the [replay design](ledger-replay.md). Each frozen ledger replays in a temporary view that
  presents the archived bytes it binds.

## Owner ideas to design later

- **Graded outcomes, not win/loss only** (owner, 2026-09-25): "we should probably not reward the
  same reward for a pyrrhic victory as we would for Hannibal at Cannae. Both are wins, but one is
  much more beneficial."
  - **Now:** the ratings score every decisive result as 1 or 0.
  - **Possible design:** grade how much a result achieved, for example from loss ratios relative
    to force, each army's share of losses, pursuit or destruction of the beaten force, and
    strategic follow-through.
  - **Open questions:**
    - which margins are source-backed often enough to avoid omitting battles;
    - how to keep commander-created advantages (mediators) separate from the result;
    - how to avoid double counting a campaign's outcome in its battles;
    - how an ordinal or continuous outcome changes the held-out test.
  - **Before any run:** it needs a versioned design and owner authorization. It does not change
    existing runs.

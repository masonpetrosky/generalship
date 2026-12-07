# Generalship

**Can AI improve WAR-style ratings of historical generals?**

We use AI to assemble source-backed battle data and develop our own commander models.
Data comes directly from historical sources; we do not import Arsht’s dataset or code or
use his ranking as a target. This is an exploratory project for fun. Provisional estimates, uncertain
inputs and unsuccessful experiments stay visible; the estimates do not establish causal
wins above replacement.

**[Explore the broader provisional ratings (v5)](https://masonpetrosky.github.io/generalship/bodart/explorer.html)**
([full report](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-ratings-v5.html)):
624 field engagements from 1619–1904, 721 command labels, and **93 provisional orders**
within connected opponent groups, integrating our verified Thirty Years’ War (+35 rows),
Seven Years’ War (+21 rows), and 1701–1714 (+26 rows) sections into [v3](artifacts/bodart-ratings-v3.md)
(480/624 force pairs checked = **76.9%**), plus **409 checked engagements** with paired graded
`g_comp` loss outcomes spanning 1619–1815. Napoleon I (`36–2`) and Wellington (`10–0`) lead
Component 1; Condé (`6–0`) and Torstenson (`4–0`) lead Component 2; Vendôme (`4–0`) and Eugen
(`6–1`) lead Component 3; Friedrich II (`7–2`) leads Component 4; Gustav II. Adolf (`4–1`) and
Wallenstein (`2–1`) lead Component 5. Most conditional intervals overlap widely; other identities
remain unresolved. [Download estimates](artifacts/bodart-ratings-v5.csv).

Across all 624 rows and 28 decade folds, the unchanged solver achieves our best equal-decade
performance to date and beats both force-only and equal odds (`0.693147`) under **both**
weightings: **0.621892 versus 0.664921 per battle** and **0.685216 versus 0.709647 with equal
decade weights** (improving over [v4](artifacts/bodart-ratings-v4.md)’s 0.692401,
[v3](artifacts/bodart-ratings-v3.md)’s 0.688337, [v2](artifacts/bodart-ratings-v2.md)’s 0.696562,
and [v1](artifacts/bodart-ratings-v1.md)’s 0.701488). Across all 409 checked graded rows (63
leave-one-year-out folds), bounded `g_comp` beats force-only and zero baseline under all four
metrics (**0.7046** vs **0.7392** battle RMSE; **0.7120** vs **0.7635** year-weighted). This
remains a development diagnostic, not causal WAR; OCR and command-label uncertainty remain on
unchecked rows, and all 52 reserved-final entries stay excluded.

The [source table](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-bulk-v1.html)
retains all 1,682 candidate entries, source pages, commander strings, personnel readings and
unknowns. It combines 708 checked transcription entries with 974 OCR candidates, including
34 with scoped image checks. [Download the source CSV](artifacts/bodart-bulk-v1.csv).

A [compact Seven Years’ War comparison](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-syw-v1.html)
(Bodart pp. 214–249, 112 candidate entries / 59 field engagements) tests the same solver
outside the Napoleonic core using 21 inspected page images (36 checked field entries) and
five Bodart index alias groups. Admitted rows rise from **19 unverified v2 rows to 40**
(32 primary image-checked, 8 OCR candidates), fixing major OCR force reversals (Breslau
90k→30k, Krefeld 81k→31k, Landeshut 88.7k→38.7k, Zorndorf 88k→33k) while keeping genuine
joint commands (Rossbach, Kunersdorf, Vellinghausen) and Warburg’s missing commander excluded.
Leave-one-year-out log loss improves from **0.567333 (force-only) to 0.513290 (force +
command)** per battle and **0.591144 to 0.496896** year-weighted (equal odds: 0.693147),
with Friedrich II leading Component 1 across all sensitivities and wide conditional intervals
spanning zero. [Download estimates](artifacts/bodart-syw-v1.csv).

A second compact comparison covers Bodart’s contiguous
[1701–1714 Spanish Succession & Great Northern War section](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-1701-1714-v1.html)
(pp. 124–171, 140 entries / 55 field engagements; 24 `SCHLACHT` pages / 41 field entries
image-checked; 6 index alias groups), expanding admitted rows from **16 to 42** (38 checked)
while keeping joint commands (Blenheim, Oudenarde) and indecisive Luzzara excluded. Because
outnumbered armies won frequently in 1701–1714, force-only has near-zero slope (`0.019`) and
loses to equal odds (**0.714240** per battle / **0.730928** year-weighted), while adding
command labels improves both (**0.688222** per battle, beating equal odds; **0.710621**
year-weighted, still behind equal odds). [Download estimates](artifacts/bodart-1701-1714-v1.csv).

An exploratory [graded-outcome pilot](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-graded-v1.html)
tests moving beyond binary `1/0` win/loss on the 31/32 image-checked Seven Years’ War battles
with paired printed losses (Hilbersdorf excluded for missing winner loss). Pure loss-share
margin (`m_loss`) is too noisy/outlier-dominated for out-of-sample command prediction (force-only
RMSE `0.1850` beats force + command `0.1918`), whereas a bounded composite grade (`g_comp`,
combining tactical win/loss with clipped loss-share margin) preserves strong commander signal
(**0.5726** vs **0.6277** battle RMSE; **0.4878** vs **0.5966** year-weighted) while discounting
pyrrhic wins (Lobositz, Prag, Torgau 1760). [Download comparison](artifacts/bodart-graded-v1.csv).
A cross-era [1701–1714 graded replication](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-graded-1701-v1.html)
applies the exact same fixed `m_loss`/`g_comp` solver to all **38/38** image-checked Spanish
Succession & Great Northern War battles: force + command improves over force-only on **both**
`m_loss` (**0.3006** vs **0.3081** battle RMSE; **0.2657** vs **0.2877** year-weighted) and
`g_comp` (**0.8120** vs **0.8256** battle; **0.8022** vs **0.8180** year-weighted), lifting
Peter I above Karl XII (whose wins at Golowtschin and Riga were pyrrhic), though conditional
intervals still overlap widely. [Download comparison](artifacts/bodart-graded-1701-v1.csv).

A [multi-era graded-outcome comparison](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-graded-multi-v1.html)
scales the same fixed `m_loss`/`g_comp` solver to **364** checked Bodart engagements
(295 double-transcribed Napoleonic/1791–1815 rows from `frame-v1.json`, 31 Seven Years’ War,
38 1701–1714; 100 full `Gesamt-Verlust` pairs; all 52 reserved-final 1814–1815 French-war
entries excluded). Across 41 leave-one-year-out folds, bounded `g_comp` decisively beats
force-only and zero baseline under both weightings (**0.6905** vs **0.7235** battle RMSE;
**0.6703** vs **0.7221** year-weighted; MAE **0.5868** vs **0.6721**), while unclipped
`m_loss` remains outlier-dominated (`0.2256` vs `0.2246` battle RMSE). Fourteen commanders
separate strictly above zero on `g_comp` (led in Component 1 by Suworow, Napoleon, Davoust,
Wittgenstein, and Wellington), while pairwise intervals among top commanders still overlap.
[Download multi-era comparison](artifacts/bodart-graded-multi-v1.csv).

A third compact comparison covers Bodart’s contiguous
[Thirty Years’ War section (1619–1648)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-tyw-v1.html)
(pp. 49–77, 92 entries / 70 land field candidates; all 22 `SCHLACHT` pages / 53 entries
image-checked; 10 index alias groups), expanding admitted rows from **19 unverified v4 rows to
54** (49 checked) and fixing major OCR errors (Breitenfeld 84k→34k, Tuttlingen 82k→22k,
Allersheim 1646→1645, Rocroi Condé restored) while excluding joint commands (Marston-Moor,
Naseby, Zusmarshausen) and Wolfenbüttel’s missing forces. Force + command beats both force-only
and equal odds under **both** weightings (**0.668575** battle / **0.691812** year-weighted vs
`0.710064` / `0.712960` force-only), and on the 45 checked paired-loss rows `g_comp` again beats
force-only and zero baseline (**0.8221** vs **0.8681** battle RMSE), with Condé, Torstenson,
and Banér leading Component 1 and Gustav II. Adolf and Wallenstein leading Component 2.
[Download estimates](artifacts/bodart-tyw-v1.csv).

A pre-registered [head-to-head test (`bodart-graded-vs-binary-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-graded-vs-binary-v1.html)
directly compares graded `g_comp` training against binary `1/0` logistic training on held-out
binary win/loss prediction across all **409** checked engagements (63 leave-one-year-out folds,
strictly in-fold nested calibration, zero test-loss leakage). **Graded training does not beat
binary `1/0` at predicting win/loss:** binary `1/0` achieves **0.592355** battle log loss
(`0.7498` AUC) vs **0.602918** (`0.7358` AUC) for nested-calibrated `g_comp` (paired bootstrap
Δ `+0.0104`, 95% CI `[-0.0019, +0.0243]`), while both decisively beat force-only (`0.659032`,
`0.6683` AUC) and pure `m_loss` (`0.638127`, `0.6942` AUC). Binary `1/0` therefore remains the
primary win/loss probability model, while `g_comp` serves as a complementary quality-of-victory
diagnostic. [Download comparison](artifacts/bodart-graded-vs-binary-v1.csv).

A pre-registered [era-varying force-slope experiment (`bodart-era-slope-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-era-slope-v1.html)
tests hierarchical era-specific force slopes (`17th c.`, `18th c.`, `Napoleonic`, `post-1815`)
across all **624** `v5` engagements (28 decade folds). Moderate shrinkage (`delta_sd = 0.5`)
improves point equal-decade log loss from **0.685216** to **0.676997** (improving 3 of 4 eras,
notably 17th-century `0.7133 → 0.6935` and post-1815 `0.6746 → 0.6650`), while battle-weighted
log loss is essentially tied (`0.622718` vs `0.621892`) and paired decade-cluster bootstrap
95% intervals span zero (`[-0.0257, +0.0087]`), so the simpler pooled `v5` model remains the
default baseline. [Download results](artifacts/bodart-era-slope-v1.csv).

A pre-registered [nation / army confounding experiment (`bodart-nation-confounding-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-nation-confounding-v1.html)
maps primary belligerents deterministically on **611 / 624** (`97.9%`) `v5` engagements (`13`
unmapped OCR rows explicitly excluded, zero invented labels; 39 belligerents, 28 decade folds)
and compares `force_only`, `force + nation`, `force + command` (`v5`), and `force + nation + command`.
**Nation/army quality is a major predictor and the first feature to decisively beat `v5` with
paired decade-cluster bootstrap 95% CIs excluding zero under both weightings:** the joint model
achieves **0.577792** battle / **0.569362** equal-decade log loss versus `0.620371` / `0.682410`
for `force + command` (Δ `-0.04572` [`-0.09294`, `-0.00864`] battle; `-0.11258` [`-0.20667`,
`-0.00602`] decade) and `0.597146` / `0.570264` for `force + nation`. Commander skill still adds
significant battle-level accuracy after controlling for nation (Joint − Nation Δ `-0.01805`, 95%
CI `[-0.03023, -0.00142]`), and **86.9%** of RMS commander `theta` survives across commanders with
`>= 3` engagements (`r = 0.9189`; Napoleon `+2.271 → +1.999`, Wellington `+1.558 → +1.337`, while
Gustav II Adolf `+0.846 → +0.349` and Friedrich II `+0.913 → +0.627` shrink most beside Sweden
`+1.490` and Prussia/Germany `+1.025`). [Download results](artifacts/bodart-nation-confounding-v1.csv).

## Results so far

The [Civil War comparison](artifacts/commander-comparison-v1.md) covers **301 battles in 108 source campaign groups** and shows
provisional within-side orders for **91 commanders** with at least two credited battles.
The other 222 saved commanders retain their coverage records without an assigned order.
Both methods put Grant first among the 49 Union commanders and Forrest first among the
42 Confederates. Most model intervals overlap widely. Disconnected opponent networks
limit comparisons; the report marks the saved model’s connectivity flags.

**A better ranking is not demonstrated.** On the same held-out campaigns:

| Model | Battle log loss | Campaign log loss |
| --- | ---: | ---: |
| Strength-only baseline | 0.656313 | 0.667838 |
| Full commander model | 0.650044 | 0.668521 |
| Simpler commander variant, saved diagnostic | 0.644558 | 0.662931 |

Lower is better. The full model is slightly better per battle and slightly worse when each
campaign counts equally. The simpler variant has better point results, with campaign
uncertainty spanning no improvement. These are reused development results, not a new final
test. Both score columns already use our AI-researched data; this is an adaptation of
Arsht’s scoring idea, not a reproduction of his published rankings or a test isolating AI’s
benefit over his data. See the [comparison](artifacts/commander-comparison-v1.md) and the
[unchanged run-4 record](docs/research/commander-ratings-v4.md).

## Data and evidence

- **Bodart, 1618–1905:** all 552 battle-description pages processed; 1,682 candidate entries,
  1,040 paired personnel readings, 121 naval entries and 70 unresolved year readings.
  OCR errors are measured and retained; printed names are not resolved commander identities.
- **American Civil War:** 384 engagements in 119 source campaign groups, all with first-pass
  dossiers. Strength and command ledgers cover 305 in-scope engagements; four nested records
  are excluded from the 301-battle model. In 120 battles, at least one strength is modelled.
- **Napoleonic Wars:** 325 land engagements of 1805–1815 across 16 groups, all with first-pass
  dossiers. The existing compiler-strength benchmark scores 194 of 273 development entries;
  52 final entries remain reserved. Force size improves grouped prediction, while the 1813
  forward check is weak and sensitivity-dependent. The separate broad Bodart experiment
  above includes provisional command-label orders; the old frozen Napoleonic model is unchanged.
- **Sources:** preserved snapshots, exact passages, locators and SHA-256 hashes. Missing
  evidence, conflicting accounts and differences between people present and engaged remain
  explicit. AI verification checks extraction; it does not establish historical truth.

[Browse the evidence](https://masonpetrosky.github.io/generalship/), or explore
[Napoleonic battles that surprised the troop-count model](https://masonpetrosky.github.io/generalship/napoleonic/surprises.html).

## Working approach

Reuse existing data, compare results quickly, and expand through source-linked structured
battle tables. Research consequential exceptions selectively. A complete seven-dimension
dossier is not required for each exploratory table row. New predictors still need their
admission contract before entering a frozen model. Existing research and model records
remain intact. The [roadmap](docs/roadmap.md) holds the current priority; the
[research log](docs/research-log.md) retains completed batches and experiments.

## Run it

Python 3.11 or newer; standard library only. From the repository root:

```sh
make bodart-bulk                        # regenerate the broad source table; no fit or fetch
make bodart-ratings                     # regenerate the broad ratings report from its saved run
make bodart-ratings-v2                  # regenerate the alias-cleanup report; no historical fit
make bodart-syw                         # regenerate the Seven Years' War report; no fit
make bodart-ratings-v3                  # regenerate the v3 report; no historical fit
make bodart-1701-1714                   # regenerate the 1701–1714 report; no fit
make bodart-graded                      # regenerate the graded-outcome pilot; no fit
make bodart-ratings-v4                  # regenerate the v4 report; no historical fit
make bodart-graded-1701                 # regenerate the 1701–1714 graded replication; no fit
make bodart-graded-multi                # regenerate the 364-row multi-era graded report; no fit
make bodart-tyw                         # regenerate the Thirty Years' War report; no fit
make bodart-ratings-v5                  # regenerate the v5 report (624 binary + 409 graded); no fit
make bodart-graded-vs-binary            # regenerate the 409-row graded vs binary head-to-head report; no fit
make bodart-era-slope                   # regenerate the 624-row era-slope experiment report; no fit
make commander-comparison              # regenerate the comparison from saved results; no fit
make check                             # offline tests and data-contract checks
make reproduce                         # regenerate committed derived artifacts offline
python3 -m generalship site             # build the explorer in _site/
python3 -m generalship inspect TN003    # inspect one engagement (Shiloh)
```

Historical rating jobs remain explicit commands; ordinary tests and reproduction do not
rerun them. `python3 -m generalship fetch` explicitly restores missing pinned upstream CSVs.
Historical snapshots are restored from Git. To work from another directory, install with
`python3 -m pip install -e .` and use the CLI’s `--root` option.

## Documentation and attribution

- [Methodology and limits](docs/methodology.md)
- [Evidence contract](docs/evidence-contract.md) and [feature admission](docs/feature-admission.md)
- [Sources and original-project audit](docs/sources.md), [source registry](data/sources.json)
- [Full Civil War cohort](docs/cohort-v2.md), [Napoleonic frame](docs/napoleonic-frame.md)
- [Earlier commander experiments](docs/research/commander-ratings-v4.md)

Project code is MIT-licensed. Third-party sources retain their own terms; see [NOTICE](NOTICE.md).
The original inspiration was [Ethan Arsht’s military rankings](https://github.com/ethanarsht/military_rankings).
The Civil War frame comes from pinned CWSAC tables in Jeffrey B. Arnold’s
[American Civil War Battle Data](https://acw-battle-data.readthedocs.io/en/latest/).
GitHub Actions checks Python 3.11 and 3.15 and publishes the explorer from each pushed commit.

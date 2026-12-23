# Generalship

**Can AI improve WAR-style ratings of historical generals?**

We use AI to assemble source-backed battle data and develop our own commander models directly
from historical sources (independent of Arsht’s dataset, code, and ranking). This is an
exploratory project for fun: provisional estimates, uncertain inputs, and unsuccessful experiments
stay visible, and estimates do not establish causal wins above replacement.

## The ranking

**[All 186 commanders in one list](artifacts/ranking.md)**, 1619–1905
([website, sortable](https://masonpetrosky.github.io/generalship/ranking.html), [CSV](artifacts/ranking.csv)). The first 20:

| Place | Commander | Wins above average | Rating | Won–lost | Nation | Years |
|---:|---|---:|---:|:---:|---|---|
| 1 | Napoleon | +20.8 | +2.64 | 56–10 | France | 1796–1815 |
| 2 | Frederick the Great | +3.4 | +1.49 | 12–3 | Prussia / Germany | 1741–1762 |
| 3 | Wellington | +3.3 | +2.10 | 18–0 | Britain | 1808–1815 |
| 4 | Archduke Karl | +2.8 | +0.85 | 11–11 | Austria / Empire | 1793–1809 |
| 5 | Eugene of Savoy | +2.8 | +1.93 | 10–3 | Austria / Empire, Britain, Netherlands | 1697–1717 |
| 6 | Wittgenstein | +2.0 | +1.61 | 6–3 | Russia | 1812–1813 |
| 7 | Ulysses S. Grant | +1.8 | +1.35 | 7–1 | United States | 1862–1864 |
| 8 | Moreau | +1.8 | +0.65 | 13–5 | France | 1796–1800 |
| 9 | Condé | +1.7 | +1.64 | 7–3 | France, Spain, Fronde | 1643–1674 |
| 10 | Suvorov | +1.6 | +1.81 | 9–0 | Austria / Empire, Russia | 1773–1799 |
| 11 | Robert E. Lee | +1.4 | +0.85 | 5–5 | Confederacy | 1862–1864 |
| 12 | Gouvion Saint-Cyr | +1.4 | +1.29 | 10–1 | France | 1799–1812 |
| 13 | Melas | +1.2 | +1.32 | 7–1 | Austria / Empire | 1799–1800 |
| 14 | Schwarzenberg | +1.1 | +1.03 | 8–1 | Austria / Empire | 1805–1814 |
| 15 | Davout | +1.1 | +1.10 | 6–1 | France | 1805–1812 |
| 16 | Ferdinand of Brunswick | +1.0 | +1.00 | 5–2 | Britain, Prussia / Germany | 1758–1762 |
| 17 | Kutuzov | +1.0 | +0.96 | 4–4 | Russia | 1805–1812 |
| 18 | Ricardos | +1.0 | +1.27 | 3–1 | Spain | 1793 |
| 19 | Turenne | +1.0 | +0.63 | 8–3 | France, Sweden, Spain | 1645–1675 |
| 20 | Osman Pasha (1877) | +0.9 | +1.07 | 3–2 | Ottomans | 1877 |

*Wins above average* is how many more wins the model credits to a commander than to an average one in his place.
*Rating* is how good he looks per battle. Only Napoleon's place is certain, and places in the middle mean little.
Where no battles link two commanders, their order is a guess: that an average commander was equally good in every
war. The [list](artifacts/ranking.md) explains how to read it, and who is missing.

## Current headline results

- **[Commander ratings v8: interactive explorer](https://masonpetrosky.github.io/generalship/bodart/explorer.html)**
  ([report](artifacts/bodart-ratings-v8.md), [CSV](artifacts/bodart-ratings-v8.csv),
  [design](docs/bodart-ratings-v8.md)): **186 commanders ranked from 995 battles (1619–1905)** by how
  they did beyond their troop numbers, their nation and its strength at the time. These are all the usable
  land battles we found in Bodart's lexicon, and every troop number was checked against the page. Commanders can be
  compared only if battles link them. In the largest such network (1741–1828) Napoleon comes first, before
  Wellington, Bianchi, Suvorov, Wittgenstein and Frederick the Great. Among the commanders of 1688–1717,
  Marlborough is ranked for the first time and comes second to Eugene of Savoy. Commander names also help
  to predict decades the model was not told about (log loss `0.5910` instead of `0.6109`), which `v7` left
  open. If every decade counts the same, that gain is not clear, and part of it comes from
  [a hint](artifacts/bodart-wins-above-average-v1.md#the-same-hint-in-v8s-tests) found later. A test without the
  hint (next item) confirms that names help. Only Napoleon's 95% interval excludes zero, so nearby ranks mean
  little: Bianchi's third place rests on three battles. The ratings
  [hardly depend on exact army sizes](artifacts/bodart-army-sizes-v1.md): with sizes that differ from Bodart's as
  much as another book's do, a typical rating moves by 0.13 points, its own uncertainty being 1.1, and Napoleon
  stays first.
- **[Do a commander's earlier battles predict his next ones? (`bodart-forward-test-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-forward-test-v1.html)**
  ([report](artifacts/bodart-forward-test-v1.md), [CSV](artifacts/bodart-forward-test-v1.csv),
  [design](docs/bodart-forward-test-v1.md)): **Yes.** The model went through 169 years in order and predicted every
  battle from earlier years alone. In the 299 battles in which a commander already had three or more behind him, names
  improve the predictions (log loss `0.5185` instead of `0.5666`), also without Napoleon's battles (`0.5547`
  instead of `0.5795`), and about as much as expected if `v8` is right. Ratings from earlier years promised 35.9
  wins above average, and 35.6 came. Nearly the whole gain comes from battles since 1789. There are too few
  earlier ones to tell, and a second book, Harbottle's *Dictionary of Battles* (1904), would add only two
  ([check](artifacts/harbottle-check-v1.md)).
- **[How many wins was each commander worth? (`bodart-wins-above-average-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-wins-above-average-v1.html)**
  ([report](artifacts/bodart-wins-above-average-v1.md), [CSV](artifacts/bodart-wins-above-average-v1.csv),
  [design](docs/bodart-wins-above-average-v1.md)): **Napoleon was worth about 21 wins more than an average commander**
  in his 66 battles (95% range 12 to 29; 15 or 31 under other assumptions). He won 56, and with
  an average commander in his place the model expects 34. Next come Frederick the Great (`+3.4`),
  Wellington (`+3.3`) and Archduke Karl (`+2.8`), while 169 of the 186 are within one win of average. In
  years hidden from the model, 0.86 wins came for each one promised (95% interval 0.52 to 1.43). That
  holds for commanders above average, not for those below. This is one model's reckoning, not wins above replacement.
- **[Does it work on battles it has never seen? (`bodart-final-test-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-final-test-v1.html)**
  ([report](artifacts/bodart-final-test-v1.md), [CSV](artifacts/bodart-final-test-v1.csv),
  [design](docs/bodart-final-test-v1.md)): **Yes.** The model that `v8` uses predicted 107 battles that it
  had not learned from, among them Blenheim, Kunersdorf and Waterloo. Every prediction was published before it was
  compared with a result, and the comparison was made once. Commander names improve the predictions (log loss
  `0.5086` instead of `0.5989`), also without Napoleon's battles (`0.5391` instead of `0.5821`), and the model beats
  `v7`'s (`0.5658`). The gains are larger than the model itself expected, so part of them is probably luck.
- **[How much do commanders differ? (`bodart-spreads-v1`)](https://masonpetrosky.github.io/generalship/results/artifacts-bodart-spreads-v1.html)**
  ([report](artifacts/bodart-spreads-v1.md), [CSV](artifacts/bodart-spreads-v1.csv),
  [design](docs/bodart-spreads-v1.md)): `v7` assumed how far apart commanders and nations are. This study
  estimated it from the same 888 battles. Commanders differ in a lasting way: one who stands one standard
  deviation above the average is worth as much as **83% more troops** (95% range 51% to 140%). With
  shuffled commander names the estimate falls to about a fifth
  ([log](docs/research-log.md#how-much-do-commanders-differ-and-how-much-do-nations-bodart-spreads-v1-2026-12-22)).
  Between two sides drawn at random, lasting differences between commanders make up about 23% of the
  model's total (10% to 40%), troop numbers 15%, and nations most of the rest. These are shares in a
  model, not causes. By a rule fixed in advance, `v8` estimates its spreads.

## Bodart experiment summary

| Experiment | Scope | Key held-out result | Links |
| --- | --- | --- | --- |
| **Ratings `v8`** | 995 rows (all checked), 44 nations, 29 decades | `0.5910` battle / `0.5937` decade (nations without commanders: `0.6109` / `0.5972`; troop numbers only: `0.6667` / `0.6929`) | [Report](artifacts/bodart-ratings-v8.md), [CSV](artifacts/bodart-ratings-v8.csv) |
| **Forward in time `v1`** | 995 rows in 169 years, each predicted from earlier years only | On the 299 with a commander of 3 or more earlier battles `0.5185` (nations without commanders `0.5666`, troop numbers only `0.6551`), on all `0.5911` (`0.6137`, `0.6690`). Names pass, with and without Napoleon's battles | [Report](artifacts/bodart-forward-test-v1.md), [CSV](artifacts/bodart-forward-test-v1.csv) |
| **Exact army sizes `v1`** | 995 rows, 40 lists with other army sizes | No held-out test. The order agrees with `v8`'s to `0.966` (rank correlation), but what troop numbers count for falls to 33% | [Report](artifacts/bodart-army-sizes-v1.md), [CSV](artifacts/bodart-army-sizes-v1.csv) |
| **Wins above average `v1`** | The 186 ranked commanders of `v8` | For each win above average promised from other years, 0.86 (0.52 to 1.43) came; without Napoleon's battles 0.76 (0.27 to 1.55) | [Report](artifacts/bodart-wins-above-average-v1.md), [CSV](artifacts/bodart-wins-above-average-v1.csv) |
| Ratings `v7` (replaced by v8) | 888 rows (875 checked), 43 nations, 29 decades | `0.6006` battle / `0.6230` decade (troop numbers only: `0.6693` / `0.6917`); ties with `v6` on the 673 shared battles | [Report](artifacts/bodart-ratings-v7.md), [CSV](artifacts/bodart-ratings-v7.csv) |
| **One test on unseen battles `v1`** | 107 battles, models fitted to 888 others | New model `0.5086`, `v7`'s `0.5658`, nations without commanders `0.5989`, troop numbers only `0.6481`. All three questions fixed in advance: yes | [Report](artifacts/bodart-final-test-v1.md), [CSV](artifacts/bodart-final-test-v1.csv) |
| Ratings `v6` (replaced by v7) | 674 rows (540 checked), 41 nations, 29 decades | `0.5741` battle / `0.6034` decade (troop numbers only: `0.6712` / `0.7008`) | [Report](artifacts/bodart-ratings-v6.md), [CSV](artifacts/bodart-ratings-v6.csv) |
| Ratings `v5` (replaced by v6) | 624 rows (480 checked), 28 decades | `0.621892` battle / `0.685216` decade (beats equal odds `0.693147`) | [Report](artifacts/bodart-ratings-v5.md), [CSV](artifacts/bodart-ratings-v5.csv) |
| Nation confounding `v1` | 611/624 mapped, 39 nations, 28 decades | Joint `0.577792` / `0.569362` decisively beats `v5` (`0.620371` / `0.682410`) | [Report](artifacts/bodart-nation-confounding-v1.md), [CSV](artifacts/bodart-nation-confounding-v1.csv) |
| Commander & nation robustness | 573 rows without Napoleon, 572 without the Ottomans | Both pass against shuffled names; commanders for other years, not across decades | [Report](artifacts/bodart-commander-robustness-v1.md), [CSV](artifacts/bodart-commander-robustness-v1.csv) |
| Nation × era & era slope | 611 rows, 82 nation-era cells, 28 decades | Simpler static joint wins battle (`0.577792` vs `0.586807`); CIs span zero | [Report](artifacts/bodart-nation-era-v1.md), [CSV](artifacts/bodart-nation-era-v1.csv) |
| How far apart are commanders and nations? `v1` | 888 rows, 192 invented worlds | Commanders' spread `1.18` (0.72 to 1.80) in log-odds, where `v7` assumed 0.5. Change in log loss against `v7`: `-0.0079` for other decades, `-0.0229` for other years; both intervals include zero | [Report](artifacts/bodart-spreads-v1.md), [CSV](artifacts/bodart-spreads-v1.csv) |
| May a nation's rating drift? `v1` | 888 rows, 43 nations, 29 decades | Mixed: change in log loss `-0.0172` for other years (pass), `+0.0007` for other decades (not shown) | [Report](artifacts/bodart-nation-drift-v1.md), [CSV](artifacts/bodart-nation-drift-v1.csv) |
| Era-varying force slope | 624 rows, 4 eras, 28 decades | `0.622718` / `0.676997` (improves 3/4 eras; bootstrap CIs span zero) | [Report](artifacts/bodart-era-slope-v1.md), [CSV](artifacts/bodart-era-slope-v1.csv) |
| Graded `g_comp` vs binary `1/0` | 409 checked rows, 63 year folds | Binary `0.592355` (`0.7498` AUC) beats nested `g_comp` `0.602918` (`0.7358` AUC) | [Report](artifacts/bodart-graded-vs-binary-v1.md), [CSV](artifacts/bodart-graded-vs-binary-v1.csv) |
| Multi-era graded `g_comp` | 364 checked rows (1701–1815) | `g_comp` RMSE `0.6905` vs `0.7235` force-only (`m_loss` noisy) | [Report](artifacts/bodart-graded-multi-v1.md), [CSV](artifacts/bodart-graded-multi-v1.csv) |
| Compact wars (TYW / Louis XIV / 1701–14 / SYW) | 54 / 63 / 42 / 40 rows (49 / 63 / 38 / 32 image-checked) | Force + command beats force-only in all four pre-Napoleonic eras | [TYW](artifacts/bodart-tyw-v1.md), [Louis XIV](artifacts/bodart-louis-xiv-v1.md), [1701–14](artifacts/bodart-1701-1714-v1.md), [SYW](artifacts/bodart-syw-v1.md) |
| Page readings, 1716–1905 | 293 battles on 150 pages, all read from the scans | No fit: 145 battles new to the ratings, 21 wrong troop numbers found in `v6`; all in `v7` | [Report](artifacts/bodart-page-readings-v1.md), [CSV](artifacts/bodart-page-readings-v1.csv) |
| Direct Bodart bulk table | 1,682 entries, pp. 49–600 | 708 checked transcriptions + 974 OCR candidates; no fit | [Report](artifacts/bodart-bulk-v1.md), [CSV](artifacts/bodart-bulk-v1.csv) |

The 52 entries of 1814–1815 that were reserved for one final test stayed out of every other run. The test used
38 of them, and the rest have no troop numbers or are not land battles. Earlier runs ([v1](artifacts/bodart-ratings-v1.md), [v2](artifacts/bodart-ratings-v2.md),
[v3](artifacts/bodart-ratings-v3.md), [v4](artifacts/bodart-ratings-v4.md),
[graded-v1](artifacts/bodart-graded-v1.md), [graded-1701-v1](artifacts/bodart-graded-1701-v1.md))
remain preserved in [artifacts/](artifacts/) and [docs/research-log.md](docs/research-log.md).

## American Civil War comparison

The [Civil War comparison](artifacts/commander-comparison-v1.md) covers **301 battles in 108
campaign groups** (91/313 saved commanders ordered within-side; Grant #1 Union, Forrest #1
Confederate). **A better ranking is not demonstrated:**

| Model | Battle log loss | Campaign log loss |
| --- | ---: | ---: |
| Strength-only baseline | 0.656313 | 0.667838 |
| Full commander model | 0.650044 | 0.668521 |
| Simpler commander variant, saved diagnostic | 0.644558 | 0.662931 |

## Data and evidence

- **Bodart, 1618–1905:** 552 battle pages processed (`1,682` candidate entries, `1,040` paired
  personnel readings). OCR errors are measured and retained; printed labels are not full
  historical identities.
- **American Civil War:** 384 engagements in 119 source campaign groups with first-pass dossiers
  (`305` in-scope ledger rows, `301` modelled).
- **Napoleonic Wars:** 325 land engagements (1805–1815, 16 groups) with first-pass dossiers;
  `194/273` development entries scored in the frozen compiler-strength benchmark. The `52` entries
  reserved for one final test have served in it (`bodart-final-test-v1`).
- **Sources:** pinned snapshots, exact passages, locators, and SHA-256 hashes. AI verification
  checks extraction; it does not establish historical truth.

[Browse the static evidence site](https://masonpetrosky.github.io/generalship/), or explore
[Napoleonic battles that surprised the troop-count model](https://masonpetrosky.github.io/generalship/napoleonic/surprises.html).

## Run it

Python 3.11+ using only the standard library. From the repository root:

```sh
make check                             # offline unit tests and data-contract checks (parallel)
make reproduce                         # regenerate all committed derived artifacts offline
python3 -m generalship site            # build the static explorer in _site/
python3 -m generalship inspect TN003   # inspect one engagement (Shiloh)
```

Individual Bodart reports can be regenerated without refitting via `make bodart-ratings-v8`,
`make bodart-forward-test`, `make bodart-wins-above-average`, `make bodart-nation-confounding`, etc.
(see [Makefile](Makefile)). Historical fitting jobs are explicit commands; ordinary tests and
reproduction never rerun them.

## Documentation and attribution

- [Roadmap](docs/roadmap.md) (current priority, open decisions, milestones) and [research log](docs/research-log.md)
- [Methodology](docs/methodology.md), [evidence contract](docs/evidence-contract.md), [feature admission](docs/feature-admission.md)
- [Sources](docs/sources.md), [source registry](data/sources.json), [Civil War cohort](docs/cohort-v2.md), [Napoleonic frame](docs/napoleonic-frame.md)

Project code is MIT-licensed; third-party sources retain their own terms ([NOTICE](NOTICE.md)).
Inspired by [Ethan Arsht’s military rankings](https://github.com/ethanarsht/military_rankings)
and CWSAC tables in Jeffrey B. Arnold’s
[American Civil War Battle Data](https://acw-battle-data.readthedocs.io/en/latest/).
GitHub Actions verifies Python 3.11 and 3.15 and publishes the explorer from every pushed commit.

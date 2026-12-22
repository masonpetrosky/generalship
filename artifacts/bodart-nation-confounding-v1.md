# Bodart Nation / Army Confounding Experiment (`bodart-nation-confounding-v1`)

Primary-verified diagnostic experiment testing how much of estimated commander skill (`theta_cmd`) in `bodart-ratings-v5` is attributable to army/state quality (`gamma_nation`), and whether adding nation effects improves leave-one-decade-out predictive accuracy.

## Coverage & Setup

- Parent cohort: `bodart-ratings-v5` (`624` engagements)
- Mapped on both sides: **`611 / 624`** (`97.9%`; `13` unmapped rows explicitly excluded, zero invented labels)
- Calendar-decade folds: `28`; unique nations/belligerents: `39`; unique commanders: `705`
- Paired decade-cluster bootstrap: `2000` resamples (seed `20261206`)

## Held-Out Leave-One-Decade-Out Performance

| Model | Battle log loss | Decade log loss | Battle Brier | Decade Brier |
|---|---:|---:|---:|---:|
| Force only (`beta * x`) | `0.664345` | `0.708367` | `0.235440` | `0.256895` |
| Force + nation (`gamma_sd = 1.0`) | `0.597146` | `0.570264` | `0.203378` | `0.190898` |
| Force + command (`v5` baseline, `theta_sd = 1.0`) | `0.620371` | `0.682410` | `0.216604` | `0.244557` |
| Force + nation + command (`gamma_sd = 1.0, theta_sd = 1.0`) | `0.577792` | `0.569362` | `0.196369` | `0.191507` |
| Force + nation + command (`gamma_sd = 0.5, theta_sd = 1.0`) | `0.583864` | `0.592078` | `0.200045` | `0.202438` |
| Equal odds (`p = 0.5`) | `0.693147` | `0.693147` | `0.250000` | `0.250000` |

## Paired Decade-Cluster Bootstrap Contrasts (Δ < 0 favors first model)

Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.

| Contrast | Battle Δ log loss [95% CI] | Decade Δ log loss [95% CI] | P(Decade Δ < 0) |
|---|---|---|---:|
| Joint (`nat+cmd`) − Command only | `-0.04572` [`-0.09294`, `-0.00864`] | `-0.11258` [`-0.20667`, `-0.00602`] | `98.2%` |
| Joint (`nat+cmd`) − Nation only | `-0.01805` [`-0.03023`, `-0.00142`] | `-0.00094` [`-0.01451`, `+0.01431`] | `57.7%` |
| Nation only − Force only | `-0.07004` [`-0.11553`, `-0.03052`] | `-0.13764` [`-0.23282`, `-0.03039`] | `99.5%` |
| Command only − Nation only | `+0.02766` [`-0.01020`, `+0.08470`] | `+0.11164` [`+0.00302`, `+0.21118`] | `2.1%` |
| Joint (`nat_sd=0.5`) − Command only | `-0.03886` [`-0.06983`, `-0.01394`] | `-0.09021` [`-0.15613`, `-0.02111`] | `99.7%` |

## Commander Skill Shrinkage Summary (Commanders with >= 3 Engagements)

- Commanders with >= 3 engagements: `92`
- RMS `theta_cmd` (command-only): `0.6221`
- RMS `theta_joint` (`gamma_sd = 1.0`): `0.5408` (retention `86.9%`)
- RMS `theta_joint` (`gamma_sd = 0.5`): `0.5616` (retention `90.3%`)
- Pearson `r(theta_command_only, theta_joint)`: `0.9189`

## Top 20 Commanders: Before vs After Controlling for Nation

| Commander | Primary nation | N | W | `theta` (cmd only) | `theta` (joint) | Δ `theta` | `gamma` (nation) |
|---|---|---:|---:|---:|---:|---:|---:|
| napoleon i | `france` | 38 | 36 | `+2.271` | `+1.999` | `-0.272` | `+0.663` |
| lord wellington | `britain` | 10 | 10 | `+1.558` | `+1.337` | `-0.221` | `+0.925` |
| pz eugen v savoyen | `austria_imperial` | 6 | 6 | `+1.345` | `+1.045` | `-0.300` | `+0.428` |
| gouvion st cyr | `france` | 10 | 9 | `+1.229` | `+0.907` | `-0.321` | `+0.663` |
| a k prinz conde | `france` | 5 | 5 | `+1.211` | `+1.029` | `-0.181` | `+0.663` |
| gf suworow | `russia` | 5 | 5 | `+1.211` | `+1.012` | `-0.199` | `+0.241` |
| gf wittgenstein | `russia` | 7 | 5 | `+1.136` | `+1.257` | `+0.120` | `+0.241` |
| davoust | `france` | 7 | 6 | `+1.083` | `+0.981` | `-0.102` | `+0.663` |
| baron melas | `austria_imperial` | 8 | 7 | `+0.961` | `+0.845` | `-0.116` | `+0.428` |
| friedrich ii | `prussia_germany` | 8 | 6 | `+0.913` | `+0.627` | `-0.287` | `+1.025` |
| moreau | `france` | 16 | 12 | `+0.874` | `+0.680` | `-0.194` | `+0.663` |
| fm gf torstenson | `sweden` | 4 | 4 | `+0.873` | `+0.530` | `-0.343` | `+1.490` |
| sir abercrombie | `britain` | 4 | 4 | `+0.861` | `+0.743` | `-0.118` | `+0.925` |
| gustav ii adolf | `sweden` | 5 | 4 | `+0.846` | `+0.349` | `-0.496` | `+1.490` |
| gf radetzky | `austria_imperial` | 4 | 4 | `+0.844` | `+0.593` | `-0.250` | `+0.428` |
| richepanse | `france` | 4 | 4 | `+0.714` | `+0.568` | `-0.146` | `+0.663` |
| erzhz karl v österreich | `austria_imperial` | 22 | 11 | `+0.620` | `+0.639` | `+0.019` | `+0.428` |
| hz v braunschweig | `prussia_germany` | 6 | 4 | `+0.613` | `+0.427` | `-0.186` | `+1.025` |
| gf wurmser | `austria_imperial` | 7 | 4 | `+0.578` | `+0.563` | `-0.015` | `+0.428` |
| baron beaulieu | `austria_imperial` | 4 | 2 | `+0.511` | `+0.606` | `+0.095` | `+0.428` |

## Nation / Belligerent Effects (Nations with >= 5 Engagements)

| Nation / Belligerent | N | W | Win rate | `gamma` (nation only) | `gamma` (joint) | `gamma` (`sd=0.5`) |
|---|---:|---:|---:|---:|---:|---:|
| `sweden` | 37 | 27 | `73.0%` | `+1.488` | `+1.490` | `+0.838` |
| `japan` | 6 | 6 | `100.0%` | `+1.238` | `+1.090` | `+0.404` |
| `prussia_germany` | 74 | 44 | `59.5%` | `+1.039` | `+1.025` | `+0.651` |
| `boer` | 6 | 3 | `50.0%` | `+1.451` | `+0.986` | `+0.274` |
| `britain` | 55 | 38 | `69.1%` | `+1.213` | `+0.925` | `+0.530` |
| `france` | 381 | 228 | `59.8%` | `+0.711` | `+0.663` | `+0.494` |
| `austria_imperial` | 276 | 123 | `44.6%` | `+0.362` | `+0.428` | `+0.269` |
| `allied_coalition` | 11 | 6 | `54.5%` | `+0.765` | `+0.420` | `+0.140` |
| `france_vendee` | 12 | 8 | `66.7%` | `+0.682` | `+0.403` | `+0.156` |
| `usa_union` | 31 | 17 | `54.8%` | `+0.449` | `+0.294` | `+0.083` |
| `russia` | 96 | 49 | `51.0%` | `+0.126` | `+0.241` | `+0.179` |
| `usa_confederate` | 23 | 9 | `39.1%` | `+0.342` | `+0.202` | `+0.006` |
| `denmark` | 9 | 3 | `33.3%` | `-0.014` | `-0.010` | `-0.077` |
| `poland` | 17 | 6 | `35.3%` | `-0.324` | `-0.203` | `-0.122` |
| `saxony` | 12 | 2 | `16.7%` | `-0.351` | `-0.337` | `-0.235` |
| `bavaria` | 6 | 1 | `16.7%` | `-0.463` | `-0.340` | `-0.145` |
| `hungary_insurgents` | 15 | 4 | `26.7%` | `-0.724` | `-0.488` | `-0.258` |
| `italy_sardinia` | 15 | 4 | `26.7%` | `-0.657` | `-0.519` | `-0.269` |
| `spain` | 61 | 14 | `23.0%` | `-0.736` | `-0.814` | `-0.654` |
| `naples` | 5 | 0 | `0.0%` | `-1.420` | `-1.348` | `-0.492` |
| `ottoman` | 39 | 8 | `20.5%` | `-1.816` | `-1.674` | `-1.038` |

## Limits

- `13` of `624` v5 engagements had unmapped or missing belligerent text in the bulk OCR table and were excluded rather than guessed.
- Coalitions are represented by their lead belligerent (`coalition_a`/`coalition_b` recorded in cohort); secondary allies and sub-era army reforms (e.g., 1643 vs 1805 France) are pooled under one nation effect.
- Diagnostic comparison only; does not modify `bodart-ratings-v5` or admit nation effects into a frozen model.

## Provenance

- Design & admission: [`docs/bodart-nation-confounding-v1.md`](../docs/bodart-nation-confounding-v1.md)
- Prepared cohort (`611` rows): [`data/bodart/nation-confounding-v1/cohort.json`](../data/bodart/nation-confounding-v1/cohort.json)
- Machine-readable CSV: [`artifacts/bodart-nation-confounding-v1.csv`](../artifacts/bodart-nation-confounding-v1.csv)
- Full JSON run: [`artifacts/bodart-nation-confounding-v1.json`](../artifacts/bodart-nation-confounding-v1.json)
- Base Git commit before fit: `1450bd360ed4c3f767dc07fd9a4ed4b06181f943`

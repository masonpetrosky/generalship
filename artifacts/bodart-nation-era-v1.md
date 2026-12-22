# Bodart Time-Varying Army Quality (`nation × era`) & Era Force-Slope Experiment (`bodart-nation-era-v1`)

Primary-verified Milestone 3 specification test comparing static nation effects against hierarchical era-varying nation quality (`gamma_nat + phi_nat_era`) and era-varying force slopes across all **611 / 624** mapped `bodart-ratings-v5` engagements (`28` calendar-decade folds, `39` nations, `82` nation-era cells).

## Held-Out Leave-One-Decade-Out Performance

| Model | Battle log loss | Decade log loss | Battle Brier | Decade Brier |
|---|---:|---:|---:|---:|
| Force + command (`v5` baseline) | `0.620371` | `0.682410` | `0.216604` | `0.244557` |
| Static joint (`force + nation + command`) | `0.577792` | `0.569362` | `0.196369` | `0.191507` |
| Static joint + era force slope (`delta_sd=0.5`) | `0.583290` | `0.569180` | `0.197704` | `0.191637` |
| Hierarchical `nation + nation×era` (`phi_sd=0.5`) + command | `0.586807` | `0.565779` | `0.199764` | `0.190473` |
| Hierarchical `nation + nation×era` (`phi_sd=1.0`) + command | `0.596760` | `0.559014` | `0.202748` | `0.187148` |
| Full combined (`nation×era` + era slope + command) | `0.592302` | `0.564066` | `0.200844` | `0.190063` |
| Ablation: `nation + nation×era` only (no commanders) | `0.607209` | `0.566254` | `0.207484` | `0.190614` |

## Paired Decade-Cluster Bootstrap Contrasts (Δ < 0 favors first model)

Each Δ is the average over resamples, so it differs slightly from the gap between the held-out scores above.

| Contrast | Battle Δ log loss [95% CI] | Decade Δ log loss [95% CI] | P(Decade Δ < 0) |
|---|---|---|---:|
| Static joint + era slope − Static joint | `+0.00511` [`-0.00603`, `+0.01606`] | `-0.00022` [`-0.00994`, `+0.00940`] | `51.1%` |
| Hier `nation×era (0.5)` − Static joint | `+0.00818` [`-0.00268`, `+0.01729`] | `-0.00373` [`-0.01657`, `+0.00945`] | `71.9%` |
| Hier `nation×era (1.0)` − Static joint | `+0.01778` [`-0.00340`, `+0.03452`] | `-0.01083` [`-0.04297`, `+0.02003`] | `75.1%` |
| Full combined − Static joint | `+0.01305` [`-0.00631`, `+0.02876`] | `-0.00547` [`-0.01962`, `+0.00845`] | `77.2%` |
| Hier `nation×era (0.5)` − Nation×era only (no cmd) | `-0.01907` [`-0.03210`, `-0.00156`] | `-0.00029` [`-0.01331`, `+0.01459`] | `54.3%` |
| Full combined − `v5` (`force + command`) | `-0.03324` [`-0.08431`, `+0.01112`] | `-0.12024` [`-0.22156`, `-0.01891`] | `98.9%` |

## Major Powers Across Eras (Effective `gamma + phi` in `hier_nation_era_0.5`)

| Nation | N | Static `gamma` | 17th c. | 18th c. | Napoleonic | Post-1815 |
|---|---:|---:|---:|---:|---:|---:|
| `france` | 381 | `+0.66` | `+0.58` (15/23) | `+0.76` (17/30) | `+0.74` (193/316) | `+0.37` (3/12) |
| `austria_imperial` | 276 | `+0.43` | `+0.62` (19/35) | `+0.58` (27/47) | `+0.44` (64/167) | `+0.21` (13/27) |
| `russia` | 96 | `+0.24` | — | `+0.21` (7/14) | `+0.35` (27/58) | `+0.15` (15/24) |
| `prussia_germany` | 74 | `+1.03` | `+0.77` (2/7) | `+0.89` (16/30) | `+1.10` (10/17) | `+1.34` (16/20) |
| `spain` | 61 | `-0.81` | `-0.72` (4/16) | `-0.53` (2/4) | `-0.88` (8/41) | — |
| `britain` | 55 | `+0.93` | `+0.92` (1/1) | `+0.95` (12/19) | `+1.14` (22/29) | `+0.67` (3/6) |
| `ottoman` | 39 | `-1.67` | `-1.90` (0/7) | `-1.65` (1/6) | `-1.79` (1/7) | `-1.57` (6/19) |
| `sweden` | 37 | `+1.49` | `+1.62` (16/20) | `+1.56` (11/16) | `+1.24` (0/1) | — |
| `usa_union` | 31 | `+0.29` | — | `+0.16` (0/4) | `+0.62` (4/5) | `+0.32` (13/22) |
| `usa_confederate` | 23 | `+0.20` | — | — | `+0.05` (0/2) | `+0.30` (9/21) |
| `poland` | 17 | `-0.20` | `-0.11` (2/3) | `-0.30` (0/1) | `-0.21` (3/10) | `-0.22` (1/3) |
| `hungary_insurgents` | 15 | `-0.49` | `-0.33` (1/1) | `-0.58` (1/5) | — | `-0.58` (2/9) |
| `italy_sardinia` | 15 | `-0.52` | — | `-0.58` (0/1) | `-0.63` (0/3) | `-0.64` (4/11) |

## Commander Shrinkage Summary (`>= 3` Engagements)

- Commanders with >= 3 engagements: `92`
- RMS `theta`: `v5` `0.6221` → static joint `0.5408` (`86.9%`) → `nation×era (0.5)` `0.5360` (`86.2%`) → full combined `0.5344` (`85.9%`)
- Full-combined era force slopes: `17th_c_1619_1699` `+1.093`, `18th_c_1700_1790` `+1.321`, `napoleonic_1791_1815` `+1.423`, `post_1815_1816_1904` `+0.914`

## Top 20 Commanders Across Specifications (`>= 4` Engagements)

| Commander | Nation | N | W | `v5` | Static joint | `nation×era (0.5)` | Full combined |
|---|---|---:|---:|---:|---:|---:|---:|
| napoleon i | `france` | 38 | 36 | `+2.271` | `+1.999` | `+1.970` | `+1.960` |
| lord wellington | `britain` | 10 | 10 | `+1.558` | `+1.337` | `+1.263` | `+1.255` |
| pz eugen v savoyen | `austria_imperial` | 6 | 6 | `+1.345` | `+1.045` | `+1.004` | `+1.011` |
| gouvion st cyr | `france` | 10 | 9 | `+1.229` | `+0.907` | `+0.882` | `+0.873` |
| a k prinz conde | `france` | 5 | 5 | `+1.211` | `+1.029` | `+1.040` | `+1.034` |
| gf suworow | `russia` | 5 | 5 | `+1.211` | `+1.012` | `+1.006` | `+0.995` |
| gf wittgenstein | `russia` | 7 | 5 | `+1.136` | `+1.257` | `+1.228` | `+1.244` |
| davoust | `france` | 7 | 6 | `+1.083` | `+0.981` | `+0.973` | `+0.969` |
| baron melas | `austria_imperial` | 8 | 7 | `+0.961` | `+0.845` | `+0.860` | `+0.806` |
| friedrich ii | `prussia_germany` | 8 | 6 | `+0.913` | `+0.627` | `+0.756` | `+0.763` |
| moreau | `france` | 16 | 12 | `+0.874` | `+0.680` | `+0.647` | `+0.631` |
| fm gf torstenson | `sweden` | 4 | 4 | `+0.873` | `+0.530` | `+0.546` | `+0.553` |
| sir abercrombie | `britain` | 4 | 4 | `+0.861` | `+0.743` | `+0.704` | `+0.690` |
| gustav ii adolf | `sweden` | 5 | 4 | `+0.846` | `+0.349` | `+0.335` | `+0.329` |
| gf radetzky | `austria_imperial` | 4 | 4 | `+0.844` | `+0.593` | `+0.616` | `+0.646` |
| richepanse | `france` | 4 | 4 | `+0.714` | `+0.568` | `+0.546` | `+0.520` |
| erzhz karl v österreich | `austria_imperial` | 22 | 11 | `+0.620` | `+0.639` | `+0.671` | `+0.643` |
| hz v braunschweig | `prussia_germany` | 6 | 4 | `+0.613` | `+0.427` | `+0.441` | `+0.455` |
| gf wurmser | `austria_imperial` | 7 | 4 | `+0.578` | `+0.563` | `+0.583` | `+0.558` |
| baron beaulieu | `austria_imperial` | 4 | 2 | `+0.511` | `+0.606` | `+0.627` | `+0.641` |

## Provenance

- Design: [`docs/bodart-nation-era-v1.md`](../docs/bodart-nation-era-v1.md)
- Prepared cohort (`611` rows): [`data/bodart/nation-era-v1/cohort.json`](../data/bodart/nation-era-v1/cohort.json)
- Machine-readable CSV: [`artifacts/bodart-nation-era-v1.csv`](../artifacts/bodart-nation-era-v1.csv)
- Full JSON run: [`artifacts/bodart-nation-era-v1.json`](../artifacts/bodart-nation-era-v1.json)
- Base Git commit before fit: `a5234d8b3203387ff2857dd5e0d5b30e6d2ffe14`

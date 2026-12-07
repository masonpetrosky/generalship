# Bodart Nation / Army Confounding Experiment (`bodart-nation-confounding-v1`)

- Status: **pre-registered design**, committed before executing `--run`.
- Scope: Milestone 3 causal & specification check — testing how much of estimated commander skill (`theta_cmd`) in `bodart-ratings-v5` is confounded by army/state quality (`gamma_nation`), and whether adding nation effects improves held-out decade-CV accuracy.
- Inputs (immutable, zero new downloads):
  - `data/bodart/ratings-v5/cohort.json` (`624` binary engagements, `1619–1904`, `28` calendar-decade folds)
  - `data/napoleonic/frame-v1.json` (hand-checked `winner_nations` / `loser_nations` for `346` Napoleonic engagements)
  - `artifacts/bodart-bulk-v1.csv` (`winner_text` / `loser_text` for all `624` engagements)

## 1. Belligerent / Nation Extraction Contract

1. For each of the `624` rows in `bodart-ratings-v5`, determine `winner_nation` and `loser_nation` deterministically:
   - If the entry appears in `data/napoleonic/frame-v1.json`, drop the generic `'ALLIES'` prefix when a specific nation code is also present and map the first listed (lead) nation code via the explicit `FRAME_MAP` table (`FR -> france`, `AT`/`HRE`/`CRO -> austria_imperial`, `VEN -> france_vendee`, `SA`/`IT -> italy_sardinia`, `ALLIES` alone -> `allied_coalition`, etc.).
   - Otherwise, parse `winner_text` / `loser_text` from `artifacts/bodart-bulk-v1.csv` using the explicit ordered regex table `BULK_PATTERNS` (matching the earliest-occurring belligerent token in the pre-parenthetical header, falling back to the full side text when a coalition header like `Verbündeten (Kaiserliche, ...)` lists the lead nation inside parentheses).
2. Align sides to the canonical `bodart-ratings-v5` ordering `(a, b)` using the outcome `y`:
   - If `y == 1` (`a` won, `b` lost): `nation_a = winner_nation`, `nation_b = loser_nation`.
   - If `y == 0` (`b` won, `a` lost): `nation_a = loser_nation`, `nation_b = winner_nation`.
3. Never invent nations from model recollection. Rows whose OCR side text is empty, strength-only, commander-only, or severely garbled remain excluded and are recorded verbatim in `cohort['excluded']` with the exact coverage denominator (`N_mapped / 624`).

## 2. Models Compared (Paired Leave-One-Decade-Out CV)

All models are evaluated on the **exact same mapped subset** (`N_mapped` rows) using identical calendar-decade folds (`decade = (year // 10) * 10`). For battle $i$ with log force ratio $x_i = \log(\text{personnel}_a / \text{personnel}_b)$:

1. `force_only`:
   $$\eta_i = \beta x_i, \quad \beta \sim \mathcal{N}(0, 10^2)$$
2. `force_plus_nation`:
   $$\eta_i = \beta x_i + (\gamma_{\text{nat}(a)} - \gamma_{\text{nat}(b)}), \quad \gamma_n \sim \mathcal{N}(0, 1^2)$$
3. `force_plus_command` (`bodart-ratings-v5` baseline on the matched rows):
   $$\eta_i = \beta x_i + (\theta_a - \theta_b), \quad \theta_c \sim \mathcal{N}(0, 1^2)$$
4. `force_plus_nation_plus_command` (primary joint model):
   $$\eta_i = \beta x_i + (\gamma_{\text{nat}(a)} - \gamma_{\text{nat}(b)}) + (\theta_a - \theta_b), \quad \gamma_n \sim \mathcal{N}(0, 1^2), \; \theta_c \sim \mathcal{N}(0, 1^2)$$
5. `joint_nation_sd_0.5` (sensitivity check with tighter nation prior):
   $$\eta_i = \beta x_i + (\gamma_{\text{nat}(a)} - \gamma_{\text{nat}(b)}) + (\theta_a - \theta_b), \quad \gamma_n \sim \mathcal{N}(0, 0.5^2), \; \theta_c \sim \mathcal{N}(0, 1^2)$$
6. `equal_odds`: $p_i = 0.5$ ($\log 2 = 0.693147$).

## 3. Primary Metrics & Diagnostics

- **Held-out scoring:** battle-weighted and equal-decade-weighted `log_loss` and `brier`.
- **Uncertainty:** paired decade-cluster bootstrap (`2,000` resamples, seed `20261206`) for:
  - `force_plus_nation_plus_command - force_plus_command` (incremental value of nation effects given commanders)
  - `force_plus_nation_plus_command - force_plus_nation` (incremental value of commander effects given nations)
  - `force_plus_nation - force_only` (nation effects alone vs force-only)
  - `force_plus_command - force_plus_nation` (commander-only vs nation-only)
  - `joint_nation_sd_0.5 - force_plus_command` (tighter nation prior vs commander-only)
- **Confounding / shrinkage diagnostic (full-sample fit):**
  - Compare full-sample $\theta_c$ before (`force_plus_command`) vs after (`force_plus_nation_plus_command` and `joint_nation_sd_0.5`) controlling for nation.
  - Report commander-level shifts $\Delta\theta_c = \theta_{c,\text{joint}} - \theta_{c,\text{cmd}}$ and variance/RMS retention across commanders with $\ge 3$ engagements, plus full-sample nation effects $\gamma_n$ for nations with $\ge 5$ engagements.

## 4. Non-Goals and Guardrails

- This experiment is a diagnostic comparison on the `bodart-ratings-v5` cohort. It does **not** overwrite `bodart-ratings-v5`, touch the `52` reserved-final 1814–1815 entries, or admit a new feature into a frozen model without an explicit decision.
- Coalitions are represented by their lead belligerent (`is_coalition` flag recorded in the cohort); secondary coalition partners and sub-era army reforms (e.g., 1643 vs 1805 France) are noted as remaining limits.

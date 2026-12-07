# Seven Years' War compact comparison (bodart-syw-v1): fixed design and admission

Prepared and primary-verified on 2026-12-06, before fitting. The owner's “Sounds good,
go ahead” accepts the queued compact comparison outside the Napoleonic core using our
existing Bodart bulk table. This authorizes this standalone exploratory comparison only;
it does not alter `bodart-bulk-v1`, `bodart-ratings-v1`, `bodart-ratings-v2`, Civil War
or Napoleonic frozen models, or the 52 reserved-final entries.

## Scope and parent denominator

Start from all **112 candidate entries** in Bodart's *Siebenjähriger Krieg* section
(printed pp. 214–249) in `artifacts/bodart-bulk-v1.csv`. None of the 52 reserved-final
1814–1815 IDs falls in this section; the code still enforces the reservation guard.
This section is a single compiler's tabulation, not an exhaustive historical register of
the Seven Years' War.

Single-field engagement types remain exactly `SCHLACHT`, `TREFFEN`, `GEFECHT` and
`REITERGEFECHT` (59 of 112 entries). Naval actions, sieges, capitulations, stormings,
and combined `ÜBERFALL / TREFFEN` or `TREFFEN / KAPITULATION` entries stay excluded
in the ledger rather than mixing siege/campaign outcomes with field battles.

## Selective primary image checks

To test how much OCR errors distort the 19 unverified `bodart-ratings-v2` rows in
1756–1763 without doing full dossiers, apply one fixed page-selection rule:

1. Inspect the retained Internet Archive page image for all **20 printed pages**
   containing any `SCHLACHT` entry in pp. 214–249, plus **p. 238** for the anomalous
   OCR personnel reading at Landeshut (`88700`).
2. Check every single-field engagement (`SCHLACHT`, `TREFFEN`, `GEFECHT`) on those
   **21 pages** (**36 entries** total) for printed year, place, commander strings,
   and personnel totals. Record every checked reading alongside the original OCR
   snapshot in `data/bodart/syw-v1/image-checks.json` and bind every page image in
   `data/bodart/syw-v1/sources.json`.

Genuine printed joint commands (`BL220-016` Rossbach: Soubise und Sachsen-Hildburghausen;
`BL232-001` Kunersdorf: Soltykow, Laudon; `BL244-014` Vellinghausen: Broglie und Soubise)
and genuine printed missing commanders (`BL240-002` Warburg) remain **excluded** from the
single-command-label model and stay visible in the exclusion ledger. Unchecked OCR rows on
the remaining 13 pages retain their `ocr_candidate` status and stay distinguishable from
primary image-checked rows.

## Command-label normalization and scoped aliases

Extend the v1 leading-rank stripper only for attested 18th-century military rank/nationality
prefixes in Bodart's Seven Years' War entries (`Gen. d. Inft.`, `M. d. C.`, `M.`, `engl.`,
`hessischen`, `A.-K.`, `GWM.`, `Oberstlt.`, `Oberst`, `Brigadier`), while keeping the
strict rejection of joint commands (`und`, commas, semicolons, slashes, embedded ranks),
Arabic digits, parentheses, and prose. Non-alphanumeric symbols such as `†` (killed in
action) strip during key normalization.

Apply five passage-backed Bodart alphabetic-index alias groups from
`data/bodart/syw-v1/aliases.json` (printed pp. 921, 928, 933, 950):
- Friedrich II. (`friedrich ii`, `könig friedrich ii`)
- Prinz Karl von Lothringen (`prinz karl v lothringen`, `pz karl v lothringen`)
- Hz. Ferdinand von Braunschweig (`hz ferdinand v braunschweig`, `hz ferd v braunschweig`)
- Erbprinz Karl Wilhelm von Braunschweig (`erbprinz v braunschweig`, `erbpz v braunschweig`)
- Prinz zu Stolberg (`prinz zu stolberg`, `pz zu stolberg`)

Every alias group cites inspected page images and manual transcriptions with zero index
omissions across the admitted cohort. This is compiler-level co-reference, not independent
historical adjudication.

## Fixed model, evaluation, and sensitivities

Reuse the frozen `generalship/bodart_ratings.py` solver unchanged:
- Symmetric force-adjusted Bradley-Terry model with no intercept:
  `logit(p_A) = beta * log(personnel_A / personnel_B) + theta_A - theta_B`,
  oriented alphabetically by canonical unit key (`A < B`).
- Fixed independent Gaussian priors: `beta` SD `2.0`, `theta` SD `1.0`.
- Marginal 95% Laplace intervals from inverse-Hessian solves. Because this is a compact
  single-war table, report provisional within-component orders for labels with at least
  **2 appearances** (marking which labels also meet the broader `≥ 3` threshold).
  Disconnected opponent components have no common historical scale.
- **Held-out evaluation:** leave out each calendar year in turn (1756–1762) and compare
  `commander` (force + command labels), `force_only`, and `equal_odds` (0.5) on log loss
  and Brier score, both per battle and equally weighted across years, plus cold-label
  coverage. This is a small-sample development diagnostic, not prospective validation or
  causal WAR.
- **Fixed sensitivities:**
  1. `prior_sd_0.5` (`theta` prior SD 0.5 on the full admitted SYW rows)
  2. `prior_sd_2` (`theta` prior SD 2.0 on the full admitted SYW rows)
  3. `image_checked_only` (`theta` prior SD 1.0 restricted to primary image-checked rows)
  4. `v2_baseline_19` (`theta` prior SD 1.0 on the 19 unverified `bodart-ratings-v2` rows
     in pp. 214–249, showing directly what image checking and alias cleanup changed)

## Execution and stopping rule

Commit this protocol, companion sources, image checks, alias manifest, prepared cohort,
implementation and unit tests before running the historical fit. Run once with
`python3 -m generalship.bodart_syw --run`, verify all solver/metric/hash invariants, and
retain any unimproved or noisy result honestly. `--write` regenerates the report and CSV
without refitting; default mode verifies saved outputs. Ordinary tests and `make reproduce`
never execute the historical fit.

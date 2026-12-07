# Bodart Thirty Years' War compact comparison (`bodart-tyw-v1`): fixed design and admission

**Status:** Pre-registered fixed design, committed before executing the historical fit.

## 1. Frame and selective primary image checks

- **Contiguous Bodart section:** *Periode des dreißigjährigen Krieges* (Bodart 1908, printed pp. 49–77, `BL049-001` Groß-Zablat 1619 through `BL077-001` Lens 1648; `BL077-017` Charenton 1649 and `BL077-028` Dunbar 1650 belong to the next section, *Periode der Kriege Ludwigs XIV.*, and are excluded).
- **Primary image inspection:** All **22** land `SCHLACHT` pages (`p049` reused from `bodart-bulk-v1`; `p050..p077` newly pinned in `data/raw/bodart-tyw-v1/` and registered in `data/bodart/tyw-v1/sources.json`), covering **53** land field entries (`SCHLACHT`, `TREFFEN`, `GEFECHT`, `ÜBERFALL / TREFFEN`), plus **5** new alphabetic-index pages (`p922`, `p930`, `p936`, `p937`, `p939`) and **3** reused index pages (`p919`, `p924`, `p954`).
- **OCR corrections captured on scan inspection:** Major force reversals fixed at Breitenfeld 1631 (Tilly `84,000 → 34,000`, Gustavus `missing → 36,000`), Tuttlingen 1643 (Mercy `82,000 → 22,000`), Nördlingen 1634 (`36,000 → 35,000`), and Allersheim 1645 (year `1646 → 1645`, loser `18,000 → 16,000`, dropped Condé restored), plus rescued component sums and years at Wimpfen, Höchst, Stadtlohn, Wallhof, Nürnberg, Lützen (`1633 → 1632`), Avein, Buffalora (`UM → 1636`), Wittstock, Leucate, Thionville, Casale, La Marfée, Kempen, Schweidnitz, Honnecourt, Lerida, Rocroi, Jüterbogk, Jankau, Mergentheim, Cremona, Preston, and Lens (`1048 → 1648`).
- **Transparent exclusions:** Genuine printed joint commands (`BL071-030` Marston-Moor `Fairfax & Leslie`, `BL073-029` Naseby `Cromwell & Fairfax`, `BL076-010` Zusmarshausen `Wrangel und Turenne`) and confirmed missing personnel (`BL067-009` Wolfenbüttel) remain excluded. Non-inspected `TREFFEN`/`GEFECHT` rows on pp. 53–64 with complete OCR forces and single printed commanders are retained as unchecked OCR candidates (and excluded in the checked-only sensitivity).
- **Bodart index alias groups (`aliases.json`):** Ten index-backed groups within pp. 49–77 (zero index omissions): Gustav II. Adolf, Wallenstein, Condé, Mercy, Harcourt, Lleganez, Banér, Don Francesco de Mello, Erzhz. Leopold v. Österreich, and Buquoy.

## 2. Models and evaluation

1. **Binary `1/0` logistic paired-comparison model (unchanged from `bodart-ratings-v1` / `bodart-syw-v1` / `bodart-1701-1714-v1`):**
   - Force predictor `x = log(personnel_a / personnel_b)`, `theta_sd = 1.0`, `beta_sd = 10.0`.
   - Leave-one-year-out cross-validation across all distinct years, reporting battle-weighted and equal-year-weighted log loss and Brier score vs `Force only` and `Equal odds` (`0.693147`).
   - Fixed sensitivities: `Prior SD 0.5`, `Prior SD 2.0`, and `Image-checked only`.
2. **Paired graded-outcome diagnostic (`m_loss` and `g_comp`, unchanged from `bodart-graded-v1`):**
   - Evaluated on all primary image-checked admitted engagements with paired printed losses (`winner_loss` and `loser_loss` both present), reporting leave-one-year-out RMSE/MAE and highlighting pyrrhic wins (e.g., Freiburg 1644, Allersheim 1645).

## 3. Limits

- Single-compiler descriptive diagnostic (Bodart 1908); not causal WAR.
- Disconnected opponent components have no common scale; conditional 95% intervals overlap widely on small war-level samples.
- All earlier frozen cohorts, runs, raw inputs, and the 52 reserved-final 1814–1815 entries remain unchanged.

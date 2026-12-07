"""Interactive static explorer for saved Bodart v4 ratings; read-only, no fitting."""

from collections import defaultdict

from . import bodart_graded_multi as gm
from . import bodart_ratings_v4 as v4
from .sources import read_json

CSS = """
.bx-shell { max-width: 1080px; margin: 0 auto; }
.bx-kicker { text-transform: uppercase; letter-spacing: .08em; font-size: .78rem; color: var(--muted); margin: 0 0 .35rem; }
.bx-title { margin: 0 0 .6rem; font-size: clamp(1.7rem, 3vw, 2.3rem); line-height: 1.15; }
.bx-intro { max-width: 68ch; margin: 0 0 .6rem; }
.bx-caution { max-width: 72ch; font-size: .92rem; color: var(--muted); border-left: 3px solid var(--border); padding-left: .85rem; margin: 0 0 1.2rem; }
.bx-stats { display: flex; flex-wrap: wrap; gap: .6rem 1.2rem; padding: .75rem 1rem; border: 1px solid var(--border); border-radius: 6px; margin: 0 0 1.2rem; font-size: .92rem; background: var(--surface, transparent); }
.bx-controls { border: 1px solid var(--border); border-radius: 6px; padding: .9rem 1rem; margin: 0 0 1.2rem; display: grid; gap: .75rem; }
.bx-fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: .65rem; }
.bx-fields label { display: flex; flex-direction: column; gap: .25rem; font-size: .84rem; color: var(--muted); }
.bx-fields input, .bx-fields select { font: inherit; font-size: .92rem; padding: .42rem .55rem; border: 1px solid var(--border); border-radius: 4px; background: var(--bg); color: var(--fg); }
.bx-modes { display: flex; flex-wrap: wrap; gap: .45rem; align-items: center; }
.bx-modes button, .bx-reset { font: inherit; font-size: .85rem; padding: .38rem .7rem; border: 1px solid var(--border); border-radius: 4px; background: var(--bg); color: var(--fg); cursor: pointer; }
.bx-modes button[aria-pressed="true"] { background: var(--fg); color: var(--bg); border-color: var(--fg); }
.bx-bar-head { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: .5rem; margin: 0 0 .6rem; }
.bx-list { display: grid; gap: .75rem; }
.bx-card { border: 1px solid var(--border); border-radius: 6px; padding: .85rem 1rem; }
.bx-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; flex-wrap: wrap; }
.bx-rank { font-size: .82rem; color: var(--muted); margin: 0 0 .2rem; }
.bx-name { margin: 0; font-size: 1.12rem; }
.bx-sub { margin: .2rem 0 0; font-size: .86rem; color: var(--muted); }
.bx-score { text-align: right; min-width: 110px; }
.bx-theta { font-size: 1.25rem; font-weight: 700; display: block; font-variant-numeric: tabular-nums; }
.bx-ci { font-size: .8rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.bx-axis-wrap { margin: .65rem 0 .45rem; }
.bx-axis { position: relative; height: 18px; background: color-mix(in srgb, var(--border) 35%, transparent); border-radius: 3px; overflow: hidden; }
.bx-zero { position: absolute; top: 0; bottom: 0; left: 50%; width: 1.5px; background: var(--muted); opacity: .7; }
.bx-span { position: absolute; top: 5px; height: 8px; background: color-mix(in srgb, var(--link, #2563eb) 45%, transparent); border-radius: 3px; }
.bx-dot { position: absolute; top: 3px; width: 12px; height: 12px; margin-left: -6px; border-radius: 50%; background: var(--link, #2563eb); }
.bx-axis-labels { display: flex; justify-content: space-between; font-size: .72rem; color: var(--muted); margin-top: .15rem; font-variant-numeric: tabular-nums; }
.bx-tags { display: flex; flex-wrap: wrap; gap: .35rem; margin: .45rem 0 .3rem; font-size: .78rem; }
.bx-tag { padding: .15rem .45rem; border: 1px solid var(--border); border-radius: 999px; color: var(--muted); }
.bx-tag-graded { border-color: var(--link, #2563eb); color: var(--fg); }
.bx-pyrrhic { display: inline-block; font-size: .72rem; padding: .05rem .35rem; margin-left: .25rem; border: 1px solid #b45309; border-radius: 999px; color: #b45309; }
.bx-details summary { cursor: pointer; font-size: .86rem; color: var(--link, #2563eb); margin-top: .35rem; }
.bx-table-wrap { overflow-x: auto; margin-top: .5rem; }
.bx-battles { width: 100%; border-collapse: collapse; font-size: .84rem; }
.bx-battles th, .bx-battles td { text-align: left; padding: .3rem .45rem; border-bottom: 1px solid var(--border); white-space: nowrap; }
.bx-battles td.num, .bx-battles th.num { text-align: right; font-variant-numeric: tabular-nums; }
"""

JS = """
(() => {
  const form = document.getElementById('bx-controls');
  if (!form) return;
  form.hidden = false;
  const search = document.getElementById('bx-search');
  const comp = document.getElementById('bx-comp');
  const era = document.getElementById('bx-era');
  const minApp = document.getElementById('bx-min');
  const countEl = document.getElementById('bx-count');
  const emptyEl = document.getElementById('bx-empty');
  const list = document.getElementById('bx-list');
  const modeBtns = Array.from(form.querySelectorAll('button[data-mode]'));
  const cards = Array.from(list.querySelectorAll('.bx-card'));
  let mode = 'main';

  const modeAttr = {
    main: ['data-rank-main', 'data-theta-main', 'data-ci-main', 'data-comp'],
    sd05: ['data-rank-sd05', 'data-theta-sd05', 'data-ci-main', 'data-comp'],
    sd2: ['data-rank-sd2', 'data-theta-sd2', 'data-ci-main', 'data-comp'],
    checked: ['data-rank-chk', 'data-theta-chk', 'data-ci-main', 'data-comp'],
    gcomp: ['data-rank-gcomp', 'data-theta-gcomp', 'data-ci-gcomp', 'data-comp-gcomp'],
  };

  function render() {
    const q = search.value.trim().toLowerCase();
    const cVal = comp.value;
    const eVal = era.value;
    const mVal = parseInt(minApp.value, 10) || 3;
    const [rAttr, tAttr, ciAttr, compAttr] = modeAttr[mode];

    const visible = [];
    for (const card of cards) {
      const rank = card.getAttribute(rAttr);
      const okMode = (mode !== 'checked' && mode !== 'gcomp') || rank !== '';
      const okQ = !q || card.dataset.search.includes(q);
      const okC = !cVal || card.dataset.comp === cVal;
      const okE = !eVal || card.dataset.centuries.split(',').includes(eVal);
      const okM = parseInt(card.dataset.battles, 10) >= mVal;
      const show = okMode && okQ && okC && okE && okM;
      card.hidden = !show;
      if (show) {
        const rankSpan = card.querySelector('.bx-rank-num');
        const thetaSpan = card.querySelector('.bx-theta');
        const ciSpan = card.querySelector('.bx-ci');
        if (rankSpan) rankSpan.textContent = rank ? '#' + rank : '—';
        if (thetaSpan) {
          const tv = parseFloat(card.getAttribute(tAttr));
          thetaSpan.textContent = Number.isFinite(tv) ? (tv >= 0 ? '+' : '') + tv.toFixed(3) : '—';
        }
        if (ciSpan) {
          const ci = card.getAttribute(ciAttr);
          ciSpan.textContent = ci || '—';
        }
        visible.push(card);
      }
    }

    visible.sort((a, b) => {
      const ca = parseInt(a.getAttribute(compAttr) || '9999', 10);
      const cb = parseInt(b.getAttribute(compAttr) || '9999', 10);
      if (ca !== cb) return ca - cb;
      const ra = parseInt(a.getAttribute(rAttr) || '9999', 10);
      const rb = parseInt(b.getAttribute(rAttr) || '9999', 10);
      if (ra !== rb) return ra - rb;
      return a.dataset.unit.localeCompare(b.dataset.unit);
    });
    for (const card of visible) list.appendChild(card);

    countEl.textContent = `${visible.length} of ${cards.length} provisional orders`;
    emptyEl.hidden = visible.length > 0;
  }

  for (const btn of modeBtns) {
    btn.addEventListener('click', () => {
      mode = btn.dataset.mode;
      for (const b of modeBtns) b.setAttribute('aria-pressed', String(b === btn));
      render();
    });
  }
  search.addEventListener('input', render);
  comp.addEventListener('change', render);
  era.addEventListener('change', render);
  minApp.addEventListener('change', render);
  form.addEventListener('reset', () => {
    mode = 'main';
    for (const b of modeBtns) b.setAttribute('aria-pressed', String(b.dataset.mode === 'main'));
    setTimeout(render, 0);
  });
  render();
})();
"""


def _pct(val, lo=-3.5, hi=3.5):
    clamped = max(lo, min(hi, val))
    return 100.0 * (clamped - lo) / (hi - lo)


class BodartExplorer:
    def __init__(self, site):
        self.site = site
        self.available = (site.root / v4.RUN).is_file() and (site.root / v4.COHORT).is_file()

    def build(self):
        if not self.available:
            return
        from .site import esc

        cohort = read_json(self.site.root / v4.COHORT)
        run = read_json(self.site.root / v4.RUN)
        by_id = {r['id']: r for r in cohort['rows']}
        ordered = sorted(
            [e for e in run['estimates'] if e['rank'] is not None],
            key=lambda e: (e['component'], e['rank'], e['unit']),
        )
        s05 = {e['unit']: e for e in run['sensitivities']['prior_sd_0.5']['estimates']}
        s2 = {e['unit']: e for e in run['sensitivities']['prior_sd_2']['estimates']}
        schk = {e['unit']: e for e in run['sensitivities']['checked_personnel_only']['estimates']}
        gm_ok = (self.site.root / gm.RUN).is_file() and (self.site.root / gm.COHORT).is_file()
        gm_run = read_json(self.site.root / gm.RUN) if gm_ok else None
        gm_cohort = read_json(self.site.root / gm.COHORT) if gm_ok else None
        sgc = ({e['unit']: e for e in gm_run['targets']['g_comp']['estimates'] if e['appearances'] >= 3}
               if gm_run else {})
        gm_rows = ({r['id']: r for r in gm_cohort['rows']} if gm_cohort else {})

        comp_counts = defaultdict(int)
        for e in ordered:
            comp_counts[e['component']] += 1

        comp_options = ''.join(
            f'<option value="{c}">Component {c} ({comp_counts[c]} ordered)</option>'
            for c in sorted(comp_counts)
        )

        cards = []
        for e in ordered:
            u = e['unit']
            lo, hi = e['interval_95']
            e05, e2, ec, eg = s05.get(u, {}), s2.get(u, {}), schk.get(u, {}), sgc.get(u, {})
            r05 = e05.get('rank') or ''
            r2 = e2.get('rank') or ''
            rc = ec.get('rank') or ''
            rg = eg.get('component_rank') or ''
            cg = eg.get('component') or ''
            t05 = e05.get('theta')
            t2 = e2.get('theta')
            tc = ec.get('theta')
            tg = eg.get('theta')
            ci_main = f'95% CI [{lo:+.2f}, {hi:+.2f}]'
            ci_gcomp = (f'g_comp CI [{eg["ci95_low"]:+.2f}, {eg["ci95_high"]:+.2f}]'
                        if eg.get('ci95_low') is not None else '')

            centuries = sorted({str(by_id[bid]['year'] // 100 + 1) for bid in e['battle_ids']})
            battle_rows_html = []
            search_bits = [u, *e['raw_labels'], str(e['years'][0]), str(e['years'][1])]
            for bid in sorted(e['battle_ids'], key=lambda i: (by_id[i]['year'], i)):
                r = by_id[bid]
                is_a = (r['a'] == u)
                won = (r['y'] == 1) if is_a else (r['y'] == 0)
                opp = r['b'] if is_a else r['a']
                own_p = r['personnel_a'] if is_a else r['personnel_b']
                opp_p = r['personnel_b'] if is_a else r['personnel_a']
                search_bits.extend([r['place'], opp, str(r['year'])])
                status = 'Checked' if r['personnel_checked'] else 'OCR'
                scan = f'<a href="{esc(r["scan_url"])}">scan</a>' if r.get('scan_url') else '—'
                gr = gm_rows.get(bid)
                if gr:
                    margin = gr['m_loss'] if is_a else -gr['m_loss']
                    pyrrhic = '<span class="bx-pyrrhic">Pyrrhic</span>' if (won and margin < 0) else ''
                    loss_cell = f'{margin * 100:+.1f} pp{pyrrhic}'
                else:
                    loss_cell = '—'
                battle_rows_html.append(
                    f'<tr><td>{r["year"]}</td><td>{esc(r["place"])}</td>'
                    f'<td><strong>{"W" if won else "L"}</strong></td>'
                    f'<td><code>{esc(opp)}</code></td>'
                    f'<td class="num">{own_p:,} vs {opp_p:,}</td>'
                    f'<td class="num">{loss_cell}</td>'
                    f'<td>{status}</td><td>{scan}</td></tr>'
                )

            left_pct = _pct(lo)
            width_pct = max(0.8, _pct(hi) - left_pct)
            dot_pct = _pct(e['theta'])
            data_attrs = (
                f'data-unit="{esc(u)}" data-comp="{e["component"]}" data-battles="{e["battles"]}" '
                f'data-centuries="{",".join(centuries)}" data-search="{esc(" ".join(search_bits).lower())}" '
                f'data-rank-main="{e["rank"]}" data-theta-main="{e["theta"]:.6f}" data-ci-main="{ci_main}" '
                f'data-rank-sd05="{r05}" data-theta-sd05="{"" if t05 is None else f"{t05:.6f}"}" '
                f'data-rank-sd2="{r2}" data-theta-sd2="{"" if t2 is None else f"{t2:.6f}"}" '
                f'data-rank-chk="{rc}" data-theta-chk="{"" if tc is None else f"{tc:.6f}"}" '
                f'data-rank-gcomp="{rg}" data-comp-gcomp="{cg}" '
                f'data-theta-gcomp="{"" if tg is None else f"{tg:.6f}"}" data-ci-gcomp="{ci_gcomp}"'
            )
            graded_tag = (f'<span class="bx-tag bx-tag-graded">Graded g_comp: #{rg} ({tg:+.3f})</span>'
                          if rg else '<span class="bx-tag">Graded g_comp: —</span>')
            cards.append(
                f'<article class="bx-card" id="unit-{esc(u.replace(" ", "-"))}" {data_attrs}>'
                '<div class="bx-top"><div>'
                f'<p class="bx-rank">Component {e["component"]} · Rank <strong class="bx-rank-num">#{e["rank"]}</strong></p>'
                f'<h2 class="bx-name"><code>{esc(u)}</code></h2>'
                f'<p class="bx-sub">{e["wins"]}–{e["battles"] - e["wins"]} ({e["battles"]} battles, '
                f'{e["years"][0]}–{e["years"][1]}) · {e["checked_personnel_battles"]}/{e["battles"]} force-checked</p>'
                '</div><div class="bx-score">'
                f'<span class="bx-theta">{e["theta"]:+.3f}</span>'
                f'<span class="bx-ci">{ci_main}</span>'
                '</div></div>'
                '<div class="bx-axis-wrap" aria-hidden="true">'
                '<div class="bx-axis"><span class="bx-zero"></span>'
                f'<span class="bx-span" style="left:{left_pct:.2f}%;width:{width_pct:.2f}%"></span>'
                f'<span class="bx-dot" style="left:{dot_pct:.2f}%"></span></div>'
                '<div class="bx-axis-labels"><span>-3.5</span><span>0.0</span><span>+3.5</span></div></div>'
                '<div class="bx-tags">'
                f'<span class="bx-tag">SD 0.5 rank: {r05 or "—"}</span>'
                f'<span class="bx-tag">SD 2.0 rank: {r2 or "—"}</span>'
                f'<span class="bx-tag">Checked-only rank: {rc or "—"}</span>'
                f'{graded_tag}</div>'
                f'<details class="bx-details"><summary>Inspect {e["battles"]} engagements &amp; Bodart scans</summary>'
                '<div class="bx-table-wrap"><table class="bx-battles">'
                '<thead><tr><th>Year</th><th>Place</th><th>Res</th><th>Opponent</th>'
                '<th class="num">Forces</th><th class="num">Loss margin</th><th>Status</th><th>Scan</th></tr></thead>'
                f'<tbody>{"".join(battle_rows_html)}</tbody></table></div></details>'
                '</article>'
            )

        m4 = run['metrics']
        chk_n = run['sensitivities']['checked_personnel_only']['rows']
        gm_n = len(gm_rows)
        gm_stat = (
            f'<span><strong>{gm_run["targets"]["g_comp"]["metrics"]["battle_weighted"]["commander"]["rmse"]:.4f}</strong> '
            f'graded <code>g_comp</code> RMSE (<a href="../results/artifacts-bodart-graded-multi-v1.html">{gm_n} rows</a>)</span>'
            if gm_run else ''
        )
        gm_btn = (
            f'<button type="button" data-mode="gcomp" aria-pressed="false">Graded g_comp ({gm_n} rows)</button>'
            if gm_run else ''
        )
        body = (
            '<div class="bx-shell">'
            '<p class="bx-kicker">Bodart v4 interactive explorer · 1619–1904</p>'
            '<h1 class="bx-title">Provisional commander estimates across three centuries.</h1>'
            f'<p class="bx-intro">Browse all {len(ordered)} provisional within-component orders (≥ 3 appearances) from '
            '<a href="../results/artifacts-bodart-ratings-v4.html">Bodart ratings v4</a>: '
            f'{len(cohort["rows"])} field engagements, {cohort["after_v4"]["labels"]} command labels, '
            f'and {chk_n}/{len(cohort["rows"])} checked force pairs (integrating verified Seven Years’ War '
            'and 1701–1714 cohorts).</p>'
            '<p class="bx-caution">Development diagnostic only—not causal WAR or a ranking of record. '
            'Disconnected opponent components have no common historical scale, conditional 95% intervals '
            'overlap widely, OCR uncertainty remains on unchecked rows, and all 52 reserved-final 1814–1815 '
            'entries remain excluded.</p>'
            '<div class="bx-stats">'
            f'<span><strong>{m4["battle_weighted"]["commander"]["log_loss"]:.4f}</strong> battle log loss (force-only {m4["battle_weighted"]["force_only"]["log_loss"]:.4f})</span>'
            f'<span><strong>{m4["decade_weighted"]["commander"]["log_loss"]:.4f}</strong> decade log loss (equal odds 0.6931)</span>'
            f'{gm_stat}'
            f'<span><strong>{len(ordered)}</strong> provisional orders</span>'
            '<span><a href="../downloads/bodart-ratings-v4.csv">Download CSV</a></span>'
            '</div>'
            '<form id="bx-controls" class="bx-controls" hidden role="search" aria-label="Filter commanders">'
            '<div class="bx-modes" role="group" aria-label="Sensitivity mode">'
            '<span class="muted">Sensitivity:</span>'
            '<button type="button" data-mode="main" aria-pressed="true">Main (SD 1.0)</button>'
            '<button type="button" data-mode="sd05" aria-pressed="false">Prior SD 0.5</button>'
            '<button type="button" data-mode="sd2" aria-pressed="false">Prior SD 2.0</button>'
            f'<button type="button" data-mode="checked" aria-pressed="false">Checked-only ({chk_n} rows)</button>'
            f'{gm_btn}'
            '<button type="reset" class="bx-reset">Clear</button>'
            '</div>'
            '<div class="bx-fields">'
            '<label>Search commander, opponent, or battle<input id="bx-search" type="search" placeholder="Try napoleon, wellington, friedrich, eugen, leuthen…" autocomplete="off"></label>'
            f'<label>Opponent component<select id="bx-comp"><option value="">All components</option>{comp_options}</select></label>'
            '<label>Century<select id="bx-era"><option value="">All eras</option>'
            '<option value="17">17th c. (1619–1699)</option>'
            '<option value="18">18th c. (1700–1799)</option>'
            '<option value="19">19th c. (1800–1899)</option>'
            '<option value="20">20th c. (1900–1904)</option></select></label>'
            '<label>Minimum battles<select id="bx-min"><option value="3">≥ 3 battles</option>'
            '<option value="5">≥ 5 battles</option><option value="10">≥ 10 battles</option></select></label>'
            '</div></form>'
            '<div class="bx-bar-head"><h2>Provisional orders by opponent component</h2>'
            f'<p id="bx-count" role="status" aria-live="polite">{len(ordered)} of {len(ordered)} provisional orders</p></div>'
            f'<noscript><p>JavaScript is off: all {len(ordered)} provisional orders are shown below in main-model order. '
            'Engagement tables and Bodart scan links work without JavaScript.</p></noscript>'
            '<div id="bx-empty" class="card" hidden><h3>No matching commanders</h3>'
            '<p>Try another search term or clear the filters.</p></div>'
            f'<div id="bx-list" class="bx-list">{"".join(cards)}</div>'
            '</div>'
        )
        (self.site.out / 'bodart').mkdir(parents=True, exist_ok=True)
        (self.site.out / 'bodart/explorer.css').write_text(CSS.lstrip(), encoding='utf-8')
        (self.site.out / 'bodart/explorer.js').write_text(JS.lstrip(), encoding='utf-8')
        self.site.write(
            'bodart/explorer.html',
            'Bodart v4 interactive explorer',
            body,
            1,
            styles=('bodart/explorer.css',),
            scripts=('bodart/explorer.js',),
        )

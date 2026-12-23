"""Interactive static explorer for the saved Bodart v8 ratings; read-only, no fitting."""

import json
import math
import re
from collections import Counter

from . import bodart_common as bc
from . import bodart_ratings_v6 as v6
from . import bodart_ratings_v8 as v8
from . import bodart_spreads as sp
from . import bodart_wins_above_average as waa
from .sources import read_json

CSS = """
.bx-shell { max-width: 1080px; margin: 0 auto; }
.bx-kicker { text-transform: uppercase; letter-spacing: .08em; font-size: .78rem; color: var(--muted); margin: 0 0 .35rem; }
.bx-title { margin: 0 0 .6rem; font-size: clamp(1.7rem, 3vw, 2.3rem); line-height: 1.15; }
.bx-intro { max-width: 68ch; margin: 0 0 .6rem; }
.bx-caution { max-width: 72ch; font-size: .92rem; color: var(--muted); border-left: 3px solid var(--line); padding-left: .85rem; margin: 0 0 1.2rem; }
.bx-stats { display: flex; flex-wrap: wrap; gap: .6rem 1.2rem; padding: .75rem 1rem; border: 1px solid var(--line); border-radius: 6px; margin: 0 0 1.2rem; font-size: .92rem; background: var(--card); }
.bx-controls { border: 1px solid var(--line); border-radius: 6px; padding: .9rem 1rem; margin: 0 0 1.2rem; display: grid; gap: .75rem; }
.bx-fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: .65rem; }
.bx-fields label { display: flex; flex-direction: column; gap: .25rem; font-size: .84rem; color: var(--muted); }
.bx-fields input, .bx-fields select { font: inherit; font-size: .92rem; padding: .42rem .55rem; border: 1px solid var(--line); border-radius: 4px; background: var(--bg); color: var(--fg); }
.bx-modes { display: flex; flex-wrap: wrap; gap: .45rem; align-items: center; }
.bx-modes button, .bx-reset { font: inherit; font-size: .85rem; padding: .38rem .7rem; border: 1px solid var(--line); border-radius: 4px; background: var(--bg); color: var(--fg); cursor: pointer; }
.bx-modes button[aria-pressed="true"] { background: var(--fg); color: var(--bg); border-color: var(--fg); }
.bx-bar-head { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: .5rem; margin: 0 0 .6rem; }
.bx-list { display: grid; grid-template-columns: minmax(0, 1fr); gap: .75rem; }
.bx-card { border: 1px solid var(--line); border-radius: 6px; padding: .85rem 1rem; }
.bx-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
.bx-top > :first-child { flex: 1 1 0; min-width: 0; }
.bx-top > :last-child { flex: none; }
.bx-rank { font-size: .82rem; color: var(--muted); margin: 0 0 .2rem; }
.bx-name { margin: 0; font-size: 1.12rem; }
.bx-sub { margin: .2rem 0 0; font-size: .86rem; color: var(--muted); }
.bx-score { text-align: right; min-width: 110px; }
.bx-theta { font-size: 1.25rem; font-weight: 700; display: block; font-variant-numeric: tabular-nums; }
.bx-ci { font-size: .8rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.bx-axis-wrap { margin: .65rem 0 .45rem; }
.bx-axis { position: relative; height: 18px; background: color-mix(in srgb, var(--line) 35%, transparent); border-radius: 3px; overflow: hidden; }
.bx-zero { position: absolute; top: 0; bottom: 0; left: 50%; width: 1.5px; background: var(--muted); opacity: .7; }
.bx-span { position: absolute; top: 5px; height: 8px; background: color-mix(in srgb, var(--accent) 45%, transparent); border-radius: 3px; }
.bx-dot { position: absolute; top: 3px; width: 12px; height: 12px; margin-left: -6px; border-radius: 50%; background: var(--accent); }
.bx-axis-labels { display: flex; justify-content: space-between; font-size: .72rem; color: var(--muted); margin-top: .15rem; font-variant-numeric: tabular-nums; }
.bx-tags { display: flex; flex-wrap: wrap; gap: .35rem; margin: .45rem 0 .3rem; font-size: .78rem; }
.bx-tag { padding: .15rem .45rem; border: 1px solid var(--line); border-radius: 999px; color: var(--muted); }
.bx-tag-graded { border-color: var(--accent); color: var(--fg); }
.bx-pyrrhic { display: inline-block; white-space: nowrap; font-size: .72rem; padding: .05rem .35rem; margin-left: .25rem; border: 1px solid #b45309; border-radius: 999px; color: var(--fg); }
.bx-details summary { cursor: pointer; font-size: .86rem; color: var(--accent); margin-top: .35rem; }
.bx-table-wrap { overflow-x: auto; margin-top: .5rem; }
.bx-battles { width: 100%; border-collapse: collapse; font-size: .84rem; }
.bx-battles th, .bx-battles td { text-align: left; padding: .3rem .45rem; border-bottom: 1px solid var(--line); white-space: nowrap; }
.bx-battles th { white-space: normal; vertical-align: bottom; }
.bx-battles td.wrap { white-space: normal; min-width: 6.5rem; }
.bx-battles td.opponent { min-width: 17rem; }
.bx-battles td.num, .bx-battles th.num { text-align: right; font-variant-numeric: tabular-nums; }
"""

JS = """
(() => {
  const form = document.getElementById('bx-controls');
  if (!form) return;
  form.hidden = false;
  const el = id => document.getElementById('bx-' + id);
  const [search, network, nation, century, least] = ['search', 'network', 'nation', 'century', 'min'].map(el);
  const list = el('list'), limits = JSON.parse(list.dataset.limits);
  const buttons = Array.from(form.querySelectorAll('button[data-mode]'));
  const cards = Array.from(list.querySelectorAll('.bx-card'));
  for (const card of cards) card.modes = JSON.parse(card.dataset.modes);
  let mode = 'main';
  const signed = x => (x < 0 ? '−' : '+') + Math.abs(x).toFixed(mode === 'wins' ? 1 : 2);
  const limit = () => limits[mode] || limits.main;
  const place = x => 50 + 50 * Math.max(-1, Math.min(1, x / limit()));

  function show(card, m) {
    const span = card.querySelector('.bx-span');
    card.querySelector('.bx-network').textContent = m.network;
    card.querySelector('.bx-rank-num').textContent = '#' + m.rank;
    card.querySelector('.bx-range').textContent = m.ranks ? ` · 95% of draws: #${m.ranks[0]} to #${m.ranks[1]}` : '';
    card.querySelector('.bx-theta').textContent = signed(m.estimate);
    card.querySelector('.bx-ci').textContent = m.interval ? `95%: ${signed(m.interval[0])} to ${signed(m.interval[1])}` : 'no interval in this view';
    const [low, , high] = card.querySelectorAll('.bx-axis-labels span');
    low.textContent = '−' + limit().toFixed(1);
    high.textContent = '+' + limit().toFixed(1);
    card.querySelector('.bx-dot').style.left = place(m.estimate) + '%';
    span.hidden = !m.interval;
    if (m.interval) {
      span.style.left = place(m.interval[0]) + '%';
      span.style.width = place(m.interval[1]) - place(m.interval[0]) + '%';
    }
  }

  function render() {
    const words = search.value.trim().toLowerCase();
    const visible = cards.filter(card => {
      const d = card.dataset;
      card.hidden = !(card.modes[mode] && d.search.includes(words) && (!network.value || d.network === network.value)
        && (!nation.value || d.nations.split(',').includes(nation.value))
        && (!century.value || d.centuries.split(',').includes(century.value)) && Number(d.battles) >= Number(least.value));
      return !card.hidden;
    });
    visible.sort((a, b) => a.modes[mode].network - b.modes[mode].network || a.modes[mode].rank - b.modes[mode].rank);
    for (const card of visible) { show(card, card.modes[mode]); list.appendChild(card); }
    el('count').textContent = `${visible.length} of ${cards.length} ranked commanders`;
    el('empty').hidden = visible.length > 0;
    for (const note of form.querySelectorAll('[data-note]')) note.hidden = note.dataset.note !== mode;
  }

  function choose(next) {
    mode = next;
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.mode === mode));
    render();
  }

  for (const b of buttons) b.addEventListener('click', () => choose(b.dataset.mode));
  search.addEventListener('input', render);
  for (const box of [network, nation, century, least]) box.addEventListener('change', render);
  form.addEventListener('reset', () => setTimeout(() => choose('main'), 0));
  choose('main');

  function open() {  // a link to one commander shows his battles at once
    const card = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!card || !card.matches('.bx-card')) return;
    if (card.hidden) form.reset();
    card.querySelector('details').open = true;
    card.scrollIntoView();
  }
  window.addEventListener('hashchange', open);
  open();
})();
"""

LATER_LOOK_LINK = f'<a href="../results/artifacts-{v8.LATER_LOOK_AT.replace(".md", ".html")}">a hint</a>'
LATER_SIZES_LINK = f'<a href="../results/artifacts-{v8.LATER_SIZES_AT.replace(".md", ".html")}">A later test</a>'
LATER_TEST_LINK = f'<a href="../results/artifacts-{v8.LATER_TEST_AT.replace(".md", ".html")}">A test without this hint</a>'

VIEWS = {
    'main': ('v8 ratings', 'Troop numbers, nation and commander together. The battles decide how much each counts.'),
    'wins': ('Wins above average', 'How many more wins each commander was worth than an average commander in his place, as the model reckons it. Troops, nations, opponents and '
             'fellow commanders stay the same. The number grows with the number of battles, so it measures a career. The v8 rating measures how good a commander looks per battle. '
             'In a check on hidden years the numbers above average held up, but not those below average.'),
    'v7_model': ("v7's assumptions", "The same battles, but with v7's assumptions about how much commanders and nations differ. They pull every commander harder toward zero."),
    'without_nation': ('Without nations', "Troop numbers and commander only, so a strong army's record goes to its commanders."),
    'graded': ('Graded by losses', 'Each result graded by both sides’ losses as well as the winner, without nations, where each side had one commander. With fewer battles, the networks differ. '
                                   'A different scale: '
                                   'from −1 for a crushing defeat to +1 for a crushing victory.'),
}


def anchor(unit):
    """The id of a commander's card, for links from other pages."""
    return 'unit-' + unit.replace(' ', '-')


def _signed(x, digits=2):
    return f"{'−' if x < 0 else '+'}{abs(x):.{digits}f}"


def _bold(text, esc):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(text))


def _ranked(run):
    return [e for n in range(1, run['summary']['networks'] + 1) for e in v6.ranking(run, n)]


def _place(m, others):
    """A place among the ranked commanders of his network there. The graded view and v7 use fewer battles, so their networks are not those of v8."""
    return f'#{m["rank"]} of {sum(o["network"] == m["network"] for o in others)}' if m else 'not ranked'


def _in_v7(e):
    return e['v7'] if e['v7'] and e['v7']['rank'] is not None else None


class BodartExplorer:
    def __init__(self, site):
        self.site = site
        self.available = all((site.root / path).is_file() for path in (v8.RUN, v8.COHORT, waa.RUN))

    def views(self, run, wins):
        """{unit: {view: network, rank, estimate, interval and range of ranks}} for every view that ranks the commander."""
        out = {e['unit']: {'main': {'network': e['network'], 'rank': e['rank'], 'estimate': e['theta'], 'interval': e['interval_95'], 'ranks': e['ranks_95']}}
               for e in _ranked(run)}
        for e in wins['commanders']:
            out[e['unit']]['wins'] = {'network': e['network'], 'rank': e['rank'], 'estimate': e['above'], 'interval': e['range_95'], 'ranks': e['ranks_95']}
        for name, others in (('v7_model', run['sensitivities']['v7_model']), ('without_nation', run['sensitivities']['without_nation']), ('graded', run['graded'])):
            for e in others['estimates']:
                out[e['unit']][name] = {'network': e['network'], 'rank': e['rank'], 'estimate': e['theta'], 'interval': e.get('interval_95'), 'ranks': None}
        return {u: {view: {k: _rounded(x) for k, x in m.items()} for view, m in by_view.items()} for u, by_view in out.items()}

    def battle(self, r, unit, average, names, nations, esc):
        own, other = ('a', 'b') if unit in sp.team(r, 'a') else ('b', 'a')
        won, margin = (r['y'] == 1) == (own == 'a'), r['m_loss']
        friends = [names[u] for u in sp.team(r, own) if u != unit]
        shared = f' <span class="muted">with {esc(" and ".join(friends))}</span>' if friends else ''
        loss = '—'
        if margin is not None:
            margin = margin if own == 'a' else -margin
            costly = ' <span class="bx-pyrrhic">costlier for the winner</span>' if won and margin < 0 else ''
            loss = f'{_signed(100 * margin, 1)}{costly}'
        return (
            f'<tr><td>{r["year"]}</td><td class="wrap">{esc(r["place"])}</td><td class="wrap"><strong>{"Won" if won else "Lost"}</strong>{shared}</td>'
            f'<td class="wrap opponent">{esc(" and ".join(names[u] for u in sp.team(r, other)))} <span class="muted">({esc(nations[r["nation_" + other]])})</span></td>'
            f'<td class="num">{r["personnel_" + own]:,} v {r["personnel_" + other]:,}</td><td class="num">{average:.0%}</td><td class="num wrap">{loss}</td>'
            f'<td><a href="{esc(r["scan_url"])}">scan</a></td></tr>'
        )

    def card(self, run, e, modes, worth, average, rows, names, nations, limit, esc):
        battles = [rows[i] for i in e['battle_ids']]
        lo, hi = e['interval_95']
        left, dot, right = (50 + 50 * max(-1.0, min(1.0, x / limit)) for x in (lo, e['theta'], hi))
        labels = {r[s + '_raw'] for r in battles for s in v8.SIDES if sp.team(r, s) == [e['unit']]} or e['printed_labels']  # his own name where he led alone
        words = {e['unit'], e['name'], *e['printed_labels'], *(nations[n] for n in e['nations'])}
        for r in battles:
            words |= {r['place'], str(r['year']), *v8.everyone(r), *(names[u] for u in v8.everyone(r))}
        tags = [f'{label}: #{modes[k]["rank"]}' for label, k in (('v8 rating', 'main'), ('Wins above average', 'wins'), ("v7's assumptions", 'v7_model'), ('Without nations', 'without_nation'))]
        tags += [f'Graded: {_place(modes.get("graded"), run["graded"]["estimates"])}', f'v7: {_place(_in_v7(e), filter(None, map(_in_v7, run["estimates"])))}']
        return (
            f'<article class="bx-card" id="{esc(anchor(e["unit"]))}" data-network="{e["network"]}" '
            f'data-battles="{e["battles"]}" data-nations="{esc(",".join(e["nations"]))}" '
            f'data-centuries="{",".join(sorted({str(r["year"] // 100 + 1) for r in battles}))}" '
            f'data-search="{esc(" ".join(sorted(words)).lower())}" data-modes="{esc(json.dumps(modes, separators=(",", ":")))}">'
            '<div class="bx-top"><div>'
            f'<p class="bx-rank">Network <span class="bx-network">{e["network"]}</span> · Rank <strong class="bx-rank-num">#{e["rank"]}</strong>'
            f'<span class="bx-range"> · 95% of draws: #{e["ranks_95"][0]} to #{e["ranks_95"][1]}</span></p>'
            f'<h2 class="bx-name">{esc(e["name"])}</h2>'
            f'<p class="bx-sub">{esc(", ".join(nations[n] for n in e["nations"]))} · won {e["wins"]}, lost {e["battles"] - e["wins"]} · '
            f'{e["years"][0]}–{e["years"][1]} · Bodart: {esc("; ".join(sorted(labels)))}</p>'
            f'<p class="bx-sub">With an average commander in his place, the model expects {worth["average"]:.1f} wins. Wins above average: <strong>{_signed(worth["above"], 1)}</strong></p>'
            f'</div><div class="bx-score"><span class="bx-theta">{_signed(e["theta"])}</span>'
            f'<span class="bx-ci">95%: {_signed(lo)} to {_signed(hi)}</span></div></div>'
            '<div class="bx-axis-wrap" aria-hidden="true"><div class="bx-axis"><span class="bx-zero"></span>'
            f'<span class="bx-span" style="left:{left:.2f}%;width:{right - left:.2f}%"></span>'
            f'<span class="bx-dot" style="left:{dot:.2f}%"></span></div>'
            f'<div class="bx-axis-labels"><span>{_signed(-limit, 1)}</span><span>0</span><span>{_signed(limit, 1)}</span></div></div>'
            f'<div class="bx-tags">{"".join(f"""<span class="bx-tag">{t}</span>""" for t in tags)}</div>'
            f'<details class="bx-details"><summary>See the {e["battles"]} battles and Bodart’s pages</summary>'
            '<div class="bx-table-wrap"><table class="bx-battles"><thead><tr><th>Year</th><th>Place</th><th>Result</th><th>Opponent</th>'
            '<th class="num">Troops</th><th class="num">Average commander</th><th class="num">Loss margin</th><th>Page</th></tr></thead>'
            f'<tbody>{"".join(self.battle(r, e["unit"], average[r["id"], e["unit"]], names, nations, esc) for r in battles)}</tbody></table></div></details></article>'
        )

    def build(self):
        if not self.available:
            return
        from .site import esc

        run, wins = read_json(self.site.root / v8.RUN), read_json(self.site.root / waa.RUN)
        worth, average = {e['unit']: e for e in wins['commanders']}, {(i, u): chance for i, u, _, chance in wins['chances']}
        rows = {r['id']: r for r in read_json(self.site.root / v8.COHORT)['rows']}
        order, views, nations = _ranked(run), self.views(run, wins), run['nation_names']
        names = {e['unit']: e['name'] for e in run['estimates']}
        limits = {name: math.ceil(max(abs(x) for by_view in views.values() for view, m in by_view.items() if (view == 'wins') == (name == 'wins') for x in (m['estimate'], *(m['interval'] or ()))))
                  for name in ('main', 'wins')}
        cards = ''.join(self.card(run, e, views[e['unit']], worth[e['unit']], average, rows, names, nations, limits['main'], esc) for e in order)
        sizes = Counter(e['network'] for e in order)
        per_nation = Counter(n for e in order for n in e['nations'])
        s, test = run['summary'], run['final_test']['scores']['all']

        def options(pairs):
            return ''.join(f'<option value="{esc(str(value))}">{esc(text)}</option>' for value, text in pairs)

        buttons = ''.join(f'<button type="button" data-mode="{k}" aria-pressed="{str(k == "main").lower()}">{esc(label)}</button>'
                          for k, (label, _) in VIEWS.items())
        notes = ''.join(f'<p class="muted" data-note="{k}"{"" if k == "main" else " hidden"}>{esc(note)}</p>' for k, (_, note) in VIEWS.items())
        body = (
            f'<div class="bx-shell"><p class="bx-kicker">Bodart ratings v8 · {s["years"][0]}–{s["years"][1]}</p>'
            '<h1 class="bx-title">Which commanders did better than their numbers and nation would predict?</h1>'
            f'<p class="bx-intro">{len(order)} commanders with at least {v6.MIN_BATTLES} battles, from {s["battles"]} battles: all in Gaston Bodart’s 1908 lexicon '
            'that name the winner, the commanders and the troops of both sides. Read the <a href="../results/artifacts-bodart-ratings-v8.html">report on the ratings</a> '
            'and the <a href="../results/artifacts-bodart-wins-above-average-v1.html">report on wins above average</a> for method and limits.</p>'
            f'<p class="bx-caution">{_bold(run["final_test"]["verdict"], esc)} {esc(v8.test_line(run))} {esc(v8.far_line(run))} '
            f'{esc(v8.LATER_LOOK).replace("a hint", LATER_LOOK_LINK)} {esc(v8.LATER_TEST).replace("A test without this hint", LATER_TEST_LINK)}</p>'
            '<p class="bx-caution">The v8 rating is in log-odds of winning. Zero is an average commander, '
            f'given his nation and time; +1 turns an even battle into a {bc.sigmoid(1):.0%} chance of winning, +2 into {bc.sigmoid(2):.0%}. <strong>Nearby ranks mean little:</strong> '
            f'{esc(v6.interval_note(run))}. No battle links commanders in different networks, so comparing them would be a guess. <a href="../ranking.html">The full ranking</a> makes this guess and puts all of them '
            f'into one list. This is prediction from one source, not a causal effect or wins above replacement. {esc(v8.LATER_SIZES).replace("A later test", LATER_SIZES_LINK)}</p>'
            '<div class="bx-stats">'
            f'<span>Log loss on {test["battles"]} battles the model had never seen: <strong>{test["models"]["new"]["battle_log_loss"]:.4f}</strong> '
            f'(troop numbers only {test["models"]["troops"]["battle_log_loss"]:.4f}; equal odds 0.6931)</span>'
            '<span>All troop numbers checked against the page</span>'
            '<span>Download: <a href="../downloads/bodart-ratings-v8.csv">ratings</a>, <a href="../downloads/bodart-wins-above-average-v1.csv">wins above average</a> (CSV)</span></div>'
            '<form id="bx-controls" class="bx-controls" hidden role="search" aria-label="Filter commanders">'
            f'<div class="bx-modes" role="group" aria-label="View"><span class="muted">View:</span>{buttons}'
            f'<button type="reset" class="bx-reset">Clear</button></div>{notes}<div class="bx-fields">'
            '<label>Search name, battle or year<input id="bx-search" type="search" placeholder="Blenheim, 1796 …" autocomplete="off"></label>'
            f'<label>Network<select id="bx-network"><option value="">All networks</option>'
            f'{options((n, f"Network {n} ({k} ranked)") for n, k in sorted(sizes.items()))}</select></label>'
            f'<label>Nation<select id="bx-nation"><option value="">All nations</option>'
            f'{options((n, f"{nations[n]} ({k})") for n, k in sorted(per_nation.items(), key=lambda t: nations[t[0]]))}</select></label>'
            f'<label>Century<select id="bx-century"><option value="">All</option>'
            f'{options((c, f"{c}th century") for c in range(17, 21))}</select></label>'
            f'<label>Minimum battles<select id="bx-min">{options((n, f"{n} or more") for n in (3, 5, 10, 20))}</select></label></div></form>'
            '<div class="bx-bar-head"><h2>Ranked within each network</h2>'
            f'<p id="bx-count" role="status" aria-live="polite">{len(order)} of {len(order)} ranked commanders</p></div>'
            '<p class="muted">Open a commander to see each battle. “Average commander” is the chance the model gives his side with an average commander in his place. '
            'Loss margin is the opponent’s losses as a share of their troops minus the commander’s own, in percentage points.</p>'
            f'<noscript><p>JavaScript is off, so all {len(order)} commanders are listed with their v8 rating. The battle tables and links to '
            'Bodart’s pages still work.</p></noscript>'
            '<div id="bx-empty" class="card" hidden><h3>No matching commanders</h3><p>Try another search or clear the filters.</p></div>'
            f'<div id="bx-list" class="bx-list" data-limits="{esc(json.dumps(limits))}">{cards}</div></div>'
        )
        (self.site.out / 'bodart').mkdir(parents=True, exist_ok=True)
        (self.site.out / 'bodart/explorer.css').write_text(CSS.lstrip(), encoding='utf-8')
        (self.site.out / 'bodart/explorer.js').write_text(JS.lstrip(), encoding='utf-8')
        self.site.write('bodart/explorer.html', 'Bodart ratings v8: interactive explorer', body, 1,
                        styles=('bodart/explorer.css',), scripts=('bodart/explorer.js',))


def _rounded(x):
    return [round(v, 4) for v in x] if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x

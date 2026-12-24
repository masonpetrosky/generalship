"""Two generals side by side: the data and the script of compare.html.

The page has the same numbers as the pages of the two generals. Python writes them as finished text, so nothing is
worked out twice; the script only picks two generals and puts them next to each other.
"""

import json

from . import greatest as gg
from . import world_ranking as wr

CODES = {'won': 'w', 'lost': 'l', 'undecided': 'd'}
FIRST = ('napoleon', 'alexander-the-great')  # who is there before anybody is chosen
IDEAS = (('napoleon', 'alexander-the-great'), ('hannibal', 'scipio-africanus'), ('julius-caesar', 'genghis-khan'), ('ulysses-s-grant', 'robert-e-lee'), ('horatio-nelson', 'yi-sun-sin'))


def data(world, graded, words):
    """`g`: one row for each general. `met` and `side`: the battles of two people against and beside each other, by their numbers."""
    ordinal, year, years, listed, odds, search_words = words
    order = sorted(world.generals, key=lambda g: (graded[g.key].place if g.key in graded else 10 ** 6, g.place))
    number, met, side = {g.key: i for i, g in enumerate(order)}, {}, {}
    for b in sorted(world.battles, key=lambda b: (b.year, wr.battles_order(b))):
        here = [[number[p] for p in s.people if p in number] for s in (b.a, b.b)]
        name, when = wr.battle_name(b), year(b.year)
        for i in here[0]:
            for j in here[1]:
                if i != j:
                    result = 'd' if b.result == 'draw' else 'w' if (b.result == 'a') == (i < j) else 'l'  # for the one with the smaller number
                    met.setdefault(f'{min(i, j)}-{max(i, j)}', []).append([name, when, result])
        for own, letter in zip(here, 'ab', strict=True):
            for n, i in enumerate(own):
                for j in own[n + 1:]:
                    side.setdefault(f'{min(i, j)}-{max(i, j)}', []).append([name, when, 'd' if b.result == 'draw' else 'w' if b.result == letter else 'l'])

    def line(f):
        return [f.name, year(f.year), f.own_text, f.enemy_text, listed([n for _, n in f.foes if n != 'unknown']), odds(f.chance)]

    def row(g):
        x = graded.get(g.key)
        won = sorted((f for f in g.fights if f.result == 'won'), key=lambda f: -f.worth * (1 - f.chance))[:3]
        lost = sorted((f for f in g.fights if f.result == 'lost'), key=lambda f: -f.worth * f.chance)[:2]
        great = [ordinal(x.place), f'{x.total:.0f}', *(gg.points(v) for v in (x.battles, x.wars, x.change))] if x else 0
        return {'n': g.name, 's': g.slug, 'w': x.reason if x else g.who, 'y': ', '.join(filter(None, (years(g.first, g.last), g.nation))), 'q': search_words(g), 'g': great,
                'p': g.place, 'v': wr.signed(g.score), 'f': ''.join(CODES[f.result] for f in g.fights), 'e': round(g.expected),
                'k': [sum(f.kind == k for f in g.fights) for k in ('land', 'siege', 'sea')], 'b': list(map(line, won)), 'l': list(map(line, lost))}
    return {'g': list(map(row, order)), 'met': met, 'side': side}


def script(found):
    return 'const GENERALS = ' + json.dumps(found, ensure_ascii=False, separators=(',', ':')) + ';\n'


CSS = """
.pick { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 14px; align-items: end; margin: 26px 0 12px; } .pick[hidden] { display: none; }
.pick label { display: block; font-size: 1rem; color: var(--soft); } .box { position: relative; }
.box input { font: inherit; color: inherit; width: 100%; height: 48px; padding: 8px 10px; background: var(--sheet); border: 1px solid var(--soft); border-radius: 3px; }
.box ul { position: absolute; z-index: 5; left: 0; right: 0; top: 100%; margin: 2px 0 0; padding: 0; list-style: none; background: var(--sheet); border: 1px solid var(--soft); max-height: 340px; overflow-y: auto; }
.box li { padding: 9px 10px; line-height: 1.25; cursor: pointer; } .box li[aria-selected=true], .box li:hover { background: var(--hover); } .box li span { display: block; color: var(--soft); font-size: 1rem; }
.pick button, .ideas button { font: inherit; font-size: 1rem; color: inherit; background: var(--sheet); border: 1px solid var(--soft); border-radius: 3px; min-height: 48px; padding: 0 14px; cursor: pointer; } .pick button:hover, .ideas button:hover { background: var(--hover); }
.ideas { display: flex; flex-wrap: wrap; gap: 4px 20px; align-items: center; margin: 0; padding: 0; list-style: none; } .ideas button { min-height: 40px; } .ideas a { display: inline-block; padding: 6px 0; }
.versus { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 40px; } .versus > :first-child { text-align: right; } .versus > :first-child .strip { justify-content: flex-end; } .plain .versus p { max-width: none; }
.versus h2 { margin: 34px 0 2px; font-size: clamp(1.35rem, 4.4vw, 2.3rem); line-height: 1.1; overflow-wrap: anywhere; } .versus h2 a { color: var(--ink); text-decoration: none; } .versus h2 a:hover { text-decoration: underline; } .versus p { margin: 4px 0; line-height: 1.4; }
.versus .total { font-size: 3rem; font-weight: 700; line-height: 1.1; font-variant-numeric: lining-nums tabular-nums; } .versus .total.lead { color: var(--win); }
.answer2 { font-size: 1.4rem; line-height: 1.4; margin: 26px 0 8px; }
.facts { margin: 14px 0; } .facts > div { display: grid; grid-template-columns: minmax(0, 1fr) 11rem minmax(0, 1fr); gap: 0 18px; align-items: center; padding: 8px 0; border-bottom: 1px solid var(--line); }
.facts dt { grid-area: 1 / 2; text-align: center; color: var(--soft); font-size: 1rem; line-height: 1.2; } .facts dd { margin: 0; grid-area: 1 / 3; font-size: 1.3rem; font-weight: 700; } .facts dd:first-of-type { grid-area: 1 / 1; text-align: right; }
.facts dd small { font-weight: 400; font-size: 1rem; } .facts dd.bar { display: flex; align-items: center; gap: 10px; } .facts dd.bar:first-of-type { flex-direction: row-reverse; }
.facts dd.bar b { min-width: 1.6em; } .facts dd.bar:first-of-type b { text-align: right; } .facts dd.bar i { flex: 1; height: 12px; background: var(--hover); display: flex; } .facts dd.bar:first-of-type i { justify-content: flex-end; }
.facts dd.bar i::before { content: ""; width: var(--w); background: var(--win); } .facts dd.bar.l i::before { background: var(--loss); }
.two { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 40px; } .two h3 { margin: 10px 0 0; } .two .feats li { line-height: 1.4; } .two .feats b { display: block; }
@media (max-width: 760px) {
  .pick { grid-template-columns: minmax(0, 1fr); gap: 10px; } #swap { display: none; } .versus { gap: 0 18px; } .versus .total { font-size: 2.3rem; } .versus p { font-size: 1rem; }
  .facts > div { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } .facts dt { grid-area: 1 / 1 / 2 / 3; } .facts dd { grid-area: 2 / 2; } .facts dd:first-of-type { grid-area: 2 / 1; }
  .two { grid-template-columns: minmax(0, 1fr); } .answer2 { font-size: 1.2rem; }
}
"""

JS = """
(() => {
  const {g: G, met, side} = GENERALS, FIRST = @FIRST@, $ = id => document.getElementById(id), out = $('out'), copy = $('copy'), field = $('link');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const plain = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
  const names = G.map(r => plain(r.n)), all = G.map((r, i) => names[i] + ' ' + plain(r.q)), slugs = new Map(G.map((r, i) => [r.s, i]));
  const ordinal = n => n.toLocaleString('en') + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
  const value = s => +s.replace('−', '-'), count = (s, c) => s.split(c).length - 1, and = a => a.length > 1 ? a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1] : a.join('');
  const record = s => [`${count(s, 'w')} won`, count(s, 'l') && `${count(s, 'l')} lost`, count(s, 'd') && `${count(s, 'd')} undecided`].filter(Boolean).join(', ');
  const strip = s => `<span class="strip" role="img" aria-label="${record(s)}">${Array.from(s, c => c === 'w' ? '<i></i>' : `<i class=${c}></i>`).join('')}</span>`;
  let pair = [0, 1];

  function verdict(i, j) {
    if (!G[i].g || !G[j].g) {
      const [x, y] = G[i].p < G[j].p ? [G[i], G[j]] : [G[j], G[i]];
      return `<b>${esc(x.n)}</b> did better in battle and is ${ordinal(x.p)} there, ${esc(y.n)} ${ordinal(y.p)}.`;
    }
    const [x, y] = i < j ? [G[i], G[j]] : [G[j], G[i]], up = [], down = [], gap = x.g[1] - y.g[1]; // the order of G is the order of the greatest
    ['battles', 'wars', 'change'].forEach((n, k) => { const d = value(x.g[k + 2]) - value(y.g[k + 2]); if (d > 0) up.push(n); if (d < 0) down.push(n); });
    const head = gap ? `<b>${esc(x.n)}</b> is ahead by ${gap} point${gap > 1 ? 's' : ''}` : `They are nearly level, with <b>${esc(x.n)}</b> just ahead`;
    if (up.length === 3) return head + ' and better in all three parts.';
    return `${head}${up.length ? `, doing better on ${and(up)}` : ''}.${down.length ? ` ${esc(y.n)} does better on ${and(down)}.` : ''}`;
  }
  function meetings(i, j) {
    const key = Math.min(i, j) + '-' + Math.max(i, j), found = met[key], together = side[key], a = G[i].n, b = G[j].n;
    let text = '';
    if (found) {
      const res = found.map(([n, y, r]) => [n, y, i < j || r === 'd' ? r : r === 'w' ? 'l' : 'w']), of = c => res.filter(r => r[2] === c).length, w = of('w'), l = of('l'), d = of('d');
      const score = [w && `${esc(a)} won ${w}`, l && `${esc(b)} won ${l}`, d && `${d} ${d > 1 ? 'were' : 'was'} undecided`].filter(Boolean);
      const said = res.length === 1 ? (d ? 'Once, and it was undecided.' : `Once, and ${esc(w ? a : b)} won.`) : `${res.length === 2 ? 'Twice' : res.length + ' times'}: ${and(score)}.`;
      text += `<h2>They fought each other</h2><p>${said}</p><ul class="met">${res.map(([n, y, r]) => `<li>${esc(n)} <span>(${y}), ${r === 'd' ? 'undecided' : 'won by ' + esc(r === 'w' ? a : b)}</span></li>`).join('')}</ul>`;
    }
    if (together) text += `<h2>They fought side by side</h2><ul class="met">${together.map(([n, y, r]) => `<li>${esc(n)} <span>(${y}), ${{w: 'won', l: 'lost', d: 'undecided'}[r]}</span></li>`).join('')}</ul>`;
    return text;
  }
  const feats = (r, list, none) => `<div><h3>${esc(r.n)}</h3>${list.length ? `<ul class="feats">${list.map(([n, y, own, foe, who, odds]) => `<li><b>${esc(n)} (${y})</b>${own && foe ? `With ${esc(own)} against ${esc(foe)}${who ? ' under ' + esc(who) : ''}. ` : who ? `Against ${esc(who)}. ` : ''}An average general would have won this ${odds}.</li>`).join('')}</ul>` : `<p>${none}</p>`}</div>`;
  const where = r => ['field battle', 'siege', 'sea battle'].map((w, k) => r.k[k] && `${r.k[k]} ${w}${r.k[k] > 1 ? 's' : ''}`).filter(Boolean).join(', ');

  function show() {
    const [i, j] = pair, a = G[i], b = G[j];
    $('a').value = a.n; $('b').value = b.n; field.hidden = true; copy.textContent = 'Copy link';
    if (i === j) { out.innerHTML = '<p>Pick two different generals.</p>'; return; }
    document.title = `${a.n} or ${b.n}? Two generals compared`;
    const both = a.g && b.g;
    const top = (r, lead) => `<section><h2><a href="generals/${r.s}.html">${esc(r.n)}</a></h2><p class="soft">${esc(r.y)}</p>${both ? `<div class="total${lead ? ' lead' : ''}">${r.g[1]}</div>` : ''}${r.g ? `<p>${r.g[0]} of the greatest</p>` : ''}<p>${esc(r.w)}</p></section>`;
    const row = (label, f, cls = () => '') => `<div><dt>${label}</dt><dd${cls(a)}>${f(a)}</dd><dd${cls(b)}>${f(b)}</dd></div>`;
    const part = (label, k) => row(label, r => `<b>${r.g[k]}</b><i style="--w:${Math.min(100, Math.abs(value(r.g[k])) * 10)}%"></i>`, r => ` class="bar${value(r.g[k]) < 0 ? ' l' : ''}"`);
    const never = 'Lost none of these battles.';
    out.innerHTML = `<div class="versus">${top(a, i < j)}${top(b, j < i)}</div><p class="answer2">${verdict(i, j)}</p>`
      + (both ? `<dl class="facts">${part('Battles', 2)}${part('Wars', 3)}${part('What changed', 4)}</dl>` : '') + meetings(i, j)
      + `<h2>In battle</h2><div class="versus"><div>${strip(a.f)}</div><div>${strip(b.f)}</div></div><dl class="facts">${row('Place in battle', r => ordinal(r.p))}${row('Score', r => r.v)}${row('Battles', r => `${r.f.length}<br><small>${where(r)}</small>`)}`
      + `${row('Won', r => count(r.f, 'w'))}${row('An average general would have won', r => 'about ' + r.e)}${row('Lost', r => count(r.f, 'l'))}${row('Undecided', r => count(r.f, 'd'))}</dl>`
      + `<h2>Best wins</h2><div class="two">${feats(a, a.b, 'Won none of these battles.')}${feats(b, b.b, 'Won none of these battles.')}</div><h2>Worst defeats</h2><div class="two">${feats(a, a.l, never)}${feats(b, b.l, never)}</div>`;
  }
  const address = () => location.href.split(/[?#]/)[0] + '?' + new URLSearchParams({a: G[pair[0]].s, b: G[pair[1]].s});
  function go(i, j) { pair = [i, j]; try { history.pushState(null, '', address()); } catch { /* some browsers refuse this for files */ } show(); }
  function read() {
    const q = new URLSearchParams(location.search), first = slugs.get(q.get('a')) ?? slugs.get(FIRST[0]), second = slugs.get(q.get('b'));
    pair = [first, second ?? slugs.get(FIRST[first === slugs.get(FIRST[1]) ? 0 : first === slugs.get(FIRST[0]) ? 1 : 0])]; show();
  }
  ['a', 'b'].forEach((id, which) => {
    const box = $(id), list = $('list-' + id);
    let found = [], at = -1;
    const close = () => { list.hidden = true; box.setAttribute('aria-expanded', 'false'); box.removeAttribute('aria-activedescendant'); };
    const mark = n => { at = n; Array.from(list.children).forEach((li, k) => { li.setAttribute('aria-selected', k === n); if (k === n) { li.scrollIntoView({block: 'nearest'}); box.setAttribute('aria-activedescendant', li.id); } }); };
    const look = () => {
      const words = plain(box.value).split(/\\s+/).filter(Boolean), rank = i => words.every(w => all[i].split(' ').includes(w)) ? 0 : words.every(w => names[i].includes(w)) ? 1 : 2;
      found = G.map((_, i) => i).filter(i => words.every(w => all[i].includes(w))).sort((x, y) => rank(x) - rank(y) || x - y).slice(0, 12);
      list.innerHTML = found.map((i, k) => `<li role="option" id="${id}-${k}" aria-selected="false">${esc(G[i].n)}<span>${esc(G[i].y)}</span></li>`).join('') || '<li role="option" aria-disabled="true">Nobody fits. Try a shorter name or a country.</li>';
      list.hidden = false; box.setAttribute('aria-expanded', 'true');
      if (found.length) mark(0);
    };
    const pick = k => { if (found[k] === undefined) return; const p = [...pair]; p[which] = found[k]; close(); go(...p); };
    box.addEventListener('focus', () => box.select());
    box.addEventListener('input', look);
    box.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (list.hidden) look(); else if (found.length) mark((at + (e.key === 'ArrowDown' ? 1 : found.length - 1)) % found.length); }
      else if (e.key === 'Enter' && !list.hidden) { e.preventDefault(); pick(at); }
      else if (e.key === 'Escape') { close(); box.value = G[pair[which]].n; }
    });
    list.addEventListener('mousedown', e => e.preventDefault());
    list.addEventListener('click', e => { const li = e.target.closest('li'); if (li && found.length) { pick(Array.from(list.children).indexOf(li)); box.blur(); } });
    box.addEventListener('blur', () => { close(); box.value = G[pair[which]].n; });
  });
  $('swap').addEventListener('click', () => go(pair[1], pair[0]));
  const good = Object.keys(met).filter(k => met[k].length > 1 && k.split('-').every(i => G[i].g));
  $('met').addEventListener('click', () => go(...good[Math.floor(Math.random() * good.length)].split('-').map(Number)));
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(address()); copy.textContent = 'Link copied'; }
    catch { field.hidden = false; field.value = address(); field.focus(); field.select(); }
  });
  addEventListener('popstate', read);
  document.querySelectorAll('.pick, .extra').forEach(x => { x.hidden = false; });
  read();
})();
"""

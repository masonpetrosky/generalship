"""The pages for everyone: the ranking, one page per general and how it works.

They are for people who like generals, not for researchers, so they use plain words and leave out everything about
versions, networks and checks. The research pages (site.py) keep those details. The signature of the pages is the row
of battle blocks, drawn like the units on a campaign map: filled for a battle won, hollow for one lost.
"""

import html
import math
import random
import re
import shutil
from pathlib import Path
from urllib.parse import quote

from . import greatest as gg
from . import rivals as rv
from . import world_compare as cp
from . import world_ranking as wr

# Alegreya for titles and names, Alegreya Sans for the rest. The files are our own copies, so every reader sees the same
# letters and nobody's visit is sent to a font service. NOTICE.md says how they were made.
FONTS = Path(__file__).parent / 'fonts'
TITLE = '"Alegreya", Georgia, serif'
FONT = '"Alegreya Sans", "Gill Sans Nova", "Gill Sans", "Gill Sans MT", Seravek, Calibri, "Noto Sans", sans-serif'
CSS = """
@font-face { font-family: "Alegreya"; font-weight: 700 800; font-display: swap; src: url("fonts/alegreya.woff2") format("woff2"); }
@font-face { font-family: "Alegreya Sans"; font-weight: 400; font-display: swap; src: url("fonts/alegreya-sans-regular.woff2") format("woff2"); }
@font-face { font-family: "Alegreya Sans"; font-weight: 700; font-display: swap; src: url("fonts/alegreya-sans-bold.woff2") format("woff2"); }
:root { --paper: #eef2ec; --sheet: #f9fbf7; --ink: #14283a; --soft: #4e606c; --line: #cbd5ce; --win: #1f4f8a; --loss: #b23a2e;
        --hill: #8d6b3a; --hover: #e1e9e6; color-scheme: light dark; }
@media (prefers-color-scheme: dark) {
  :root { --paper: #10202d; --sheet: #162a39; --ink: #e8eff1; --soft: #a6b7c0; --line: #2d4454; --win: #86b6e6; --loss: #ee8f81;
          --hill: #c4a36a; --hover: #1c3445; } }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 1.2rem/1.55 FONT; word-spacing: .09em; font-variant-numeric: lining-nums; }
h1, h2, h3, .top .brand, .list .name { font-family: TITLE; font-weight: 700; }
a { color: var(--win); text-underline-offset: .18em; text-decoration-thickness: 1px; }
a:hover { text-decoration-thickness: 2px; }
:focus-visible { outline: 3px solid var(--hill); outline-offset: 2px; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 24px; }
.top { background: var(--sheet); border-bottom: 1px solid var(--line); }
.top .wrap { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 28px; padding-top: 14px; padding-bottom: 14px; }
.top a { color: var(--ink); text-decoration: none; } .top a:hover { text-decoration: underline; }
.top .brand { font-size: 1.45rem; margin-right: auto; }
.foot { border-top: 1px solid var(--line); margin-top: 72px; padding: 24px 0 48px; color: var(--soft); font-size: 1rem; }
h1 { font-size: clamp(2.2rem, 5.4vw, 3.7rem); line-height: 1.05; margin: 0; font-weight: 800; letter-spacing: -.015em; text-wrap: balance; }
h2 { font-size: 1.8rem; line-height: 1.2; margin: 56px 0 12px; } h3 { font-size: 1.35rem; margin: 28px 0 4px; }
p { max-width: 68ch; } .soft { color: var(--soft); }

.hero { position: relative; background: var(--sheet); border-bottom: 1px solid var(--line); overflow: hidden; }
.hero .hills { position: absolute; inset: 0; width: 100%; height: 100%; color: var(--hill); opacity: .45; -webkit-mask-image: linear-gradient(90deg, #0000 34%, #000 66%); mask-image: linear-gradient(90deg, #0000 34%, #000 66%); }
.hero .wrap { position: relative; padding-top: 64px; padding-bottom: 48px; }
.hero h1 { max-width: 15ch; }
.hero .answer { font-size: clamp(1.25rem, 2.4vw, 1.55rem); line-height: 1.4; max-width: 44ch; margin: 20px 0 28px; }
.hero .note { margin: 12px 0 0; color: var(--soft); font-size: 1rem; }

.strip { display: flex; flex-wrap: wrap; gap: 3px 2px; align-content: center; }
.strip i { width: 11px; height: 7px; background: var(--win); } .strip i[hidden] { display: none; }
.strip i.l { background: none; box-shadow: inset 0 0 0 1.5px var(--loss); }
.strip i.d { background: linear-gradient(90deg, var(--win) 50%, transparent 50%); box-shadow: inset 0 0 0 1.5px var(--win); }
.strip.big { gap: 6px 4px; } .strip.big i { width: 24px; height: 15px; }

.list { list-style: none; margin: 0; padding: 0; }
.list li { display: grid; grid-template-columns: 3.4rem minmax(0, 1fr) 250px 5.6rem; gap: 2px 20px; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--line); }
.list li[hidden] { display: none; }
.list .place { font-size: 1.35rem; color: var(--soft); text-align: right; font-variant-numeric: lining-nums tabular-nums; }
.list .name { font-size: 1.5rem; line-height: 1.15; }
.list .name a { color: var(--ink); text-decoration: none; } .list .name a:hover { text-decoration: underline; }
.list .who { display: block; line-height: 1.4; }
.list .when { display: block; color: var(--soft); font-size: 1rem; }
.list .score { font-size: 1.5rem; font-weight: 700; text-align: right; font-variant-numeric: lining-nums tabular-nums; }
.head { display: grid; grid-template-columns: 3.4rem minmax(0, 1fr) 250px 5.6rem; gap: 20px; color: var(--soft); font-size: 1rem; line-height: 1.25; border-bottom: 2px solid var(--ink); padding: 0 0 8px; align-items: end; }
.head span:first-child, .head span:last-child { text-align: right; }

.tools { display: flex; flex-wrap: wrap; gap: 14px 20px; align-items: end; margin: 28px 0 24px; }
.tools label { display: block; font-size: 1rem; color: var(--soft); }
.tools input, .tools select { font: inherit; color: inherit; background: var(--sheet); border: 1px solid var(--soft); border-radius: 3px; padding: 8px 10px; height: 46px; max-width: 100%; }
.tools input { width: 21rem; }
.count { margin: 0 0 8px; }

.record { display: flex; flex-wrap: wrap; gap: 12px 44px; margin: 28px 0 8px; padding: 0; }
.record div { margin: 0; } .record dt { color: var(--soft); font-size: 1rem; } .record dd { margin: 0; font-size: 2rem; font-weight: 700; line-height: 1.15; font-variant-numeric: lining-nums tabular-nums; }
.story { font-size: 1.3rem; line-height: 1.5; max-width: 60ch; margin: 18px 0 0; }
.why { padding: 26px 0; border-bottom: 1px solid var(--line); } .why h2 { margin: 0; } .why .role { margin: 2px 0 0; } .why .bars { max-width: 420px; margin: 14px 0 0; }
.tale p { max-width: 62ch; line-height: 1.6; }
.wars { margin: 12px 0 0; max-width: 66ch; } .person { padding-top: 44px; } .person .role { font-size: 1.3rem; color: var(--soft); margin: 8px 0 0; } .life { white-space: nowrap; }
.years { display: flex; flex-wrap: wrap; gap: 14px 18px; margin: 20px 0 8px; padding: 0; list-style: none; }
.years li { display: flex; flex-direction: column; gap: 4px; } .years b { font-weight: 400; color: var(--soft); font-size: .95rem; font-variant-numeric: lining-nums tabular-nums; }
.years .strip.big { gap: 4px; }
.great li, .head.great { grid-template-columns: 3.4rem minmax(0, 1fr) 230px 4.4rem; }
.bars { display: grid; grid-template-columns: auto minmax(0, 1fr) 1.9rem; gap: 3px 10px; align-items: center; font-size: 1rem; line-height: 1.3; } .bars span { color: var(--soft); }
.bars i { height: 8px; background: linear-gradient(var(--win), var(--win)) no-repeat 0 / var(--w) 100%, var(--hover); } .bars i.l { background: linear-gradient(var(--loss), var(--loss)) no-repeat 0 / var(--w) 100%, var(--hover); }
.bars b { text-align: right; font-weight: 400; font-variant-numeric: lining-nums tabular-nums; }
.impact .bars { max-width: 420px; margin: 18px 0 0; }
.feats { padding: 0; margin: 8px 0 0; list-style: none; max-width: 70ch; } .feats li { padding: 10px 0; border-bottom: 1px solid var(--line); }
.scroll { overflow-x: auto; } table { border-collapse: collapse; width: 100%; font-size: 1.05rem; } th { font-weight: 400; color: var(--soft); font-size: 1rem; }
th, td { text-align: left; vertical-align: top; padding: 9px 18px 9px 0; border-bottom: 1px solid var(--line); } thead th { border-bottom: 2px solid var(--ink); vertical-align: bottom; line-height: 1.25; }
td.n, th.n { text-align: right; font-variant-numeric: lining-nums tabular-nums; white-space: nowrap; } td.r { white-space: nowrap; }
td.r i { display: inline-block; width: 18px; height: 11px; margin-right: 8px; background: var(--win); } td.r.l i { background: none; box-shadow: inset 0 0 0 1.5px var(--loss); }
td.r.d i { background: linear-gradient(90deg, var(--win) 50%, transparent 50%); box-shadow: inset 0 0 0 1.5px var(--win); }
.next { display: flex; justify-content: space-between; gap: 20px; margin-top: 56px; }
.ages { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 28px 32px; margin-top: 20px; }
.ages h3 { margin: 0 0 6px; } .ages ol { margin: 0; padding: 0; list-style: none; } .ages li { display: flex; justify-content: space-between; gap: 12px; padding: 4px 0; }
.ages li span { font-variant-numeric: lining-nums tabular-nums; }
.few { list-style: none; margin: 0; padding: 0; columns: 320px; column-gap: 40px; } .few li { break-inside: avoid; padding: 5px 0; line-height: 1.35; } .few li[hidden] { display: none; } .few span { display: block; color: var(--soft); font-size: 1rem; } .few .role { color: var(--ink); }
.plain { padding-top: 44px; } .plain p, .plain > ul:not([class]) li { max-width: 66ch; } .plain > ul:not([class]) li { margin: 6px 0; }
.under { margin: 0; padding: 0; list-style: none; columns: 340px; column-gap: 40px; } .under li { break-inside: avoid; padding: 5px 0; }

@media (max-width: 760px) {
  body { font-size: 1.125rem; } .top .brand { flex: 1 0 100%; } .list .name { font-size: 1.35rem; } .wrap { padding-left: 18px; padding-right: 18px; } .top .wrap { gap: 4px 18px; } .top .wrap a:not(.brand) { font-size: 1rem; } .hero .wrap { padding-top: 40px; padding-bottom: 36px; }
  .list li { grid-template-columns: 2.3rem minmax(0, 1fr) auto; gap: 4px 12px; align-items: start; }
  .list .place { font-size: 1.1rem; padding-top: .15rem; } .list .score { font-size: 1.3rem; grid-area: 1 / 3; } .list .strip { grid-column: 2 / 4; margin-top: 4px; }
  .head { grid-template-columns: 2.3rem minmax(0, 1fr) auto; gap: 12px; } .head span:nth-child(3) { display: none; }
  .great li, .head.great { grid-template-columns: 2.3rem minmax(0, 1fr) auto; } .great .bars { grid-column: 2 / 4; margin-top: 4px; }
  .strip.big i { width: 16px; height: 10px; } .record dd { font-size: 1.6rem; } .record { gap: 12px 28px; }
  .tools input { width: 100%; } .tools > div { flex: 1 1 100%; } .tools > div.half { flex: 1 1 40%; } .tools select { width: 100%; }
  .story, .person .role { font-size: 1.15rem; } .hero .hills { opacity: .3; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
.weigh { position: sticky; top: 0; z-index: 2; background: var(--paper); border-bottom: 2px solid var(--ink); padding: 10px 0 12px; margin: 24px 0 0; }
.weigh[hidden], .quick[hidden] { display: none; }
.weigh .one { display: grid; grid-template-columns: 9.5rem minmax(0, 1fr) 3.4rem; gap: 14px; align-items: center; }
.weigh output { text-align: right; font-weight: 700; font-variant-numeric: lining-nums tabular-nums; }
.weigh input { width: 100%; height: 36px; margin: 0; accent-color: var(--win); cursor: pointer; }
.weigh .top3 { margin: 6px 0 0; max-width: none; line-height: 1.35; }
.quick { display: flex; flex-wrap: wrap; gap: 8px; margin: 16px 0 0; align-items: center; }
.quick button { font: inherit; font-size: 1rem; color: inherit; background: var(--sheet); border: 1px solid var(--soft); border-radius: 3px; padding: 6px 12px; min-height: 44px; cursor: pointer; }
.quick button:hover { background: var(--hover); } .quick button[aria-pressed=true] { background: var(--win); border-color: var(--win); color: var(--paper); }
.quick .link { width: 100%; font: inherit; font-size: 1rem; padding: 8px 10px; color: inherit; background: var(--sheet); border: 1px solid var(--soft); }
.moved { display: block; font-size: 1rem; color: var(--soft); } .moved:empty { display: none; }
.great li { scroll-margin-top: 220px; }
@media (max-width: 760px) { .weigh { margin-left: -18px; margin-right: -18px; padding: 6px 18px 8px; } .weigh .one { grid-template-columns: 6.6rem minmax(0, 1fr) 2.9rem; gap: 10px; } .weigh .top3 { font-size: 1rem; margin-top: 2px; } }
@media (max-height: 520px) { .weigh { position: static; } }
.jump { margin: 24px 0 0; } .duel .strip { margin: 14px 0 4px; } .duel { scroll-margin-top: 12px; }
.met { margin: 8px 0 0; padding: 0; list-style: none; columns: 330px; column-gap: 40px; } .met li { break-inside: avoid; padding: 3px 0; line-height: 1.35; } .met span { color: var(--soft); }
.pairs li { grid-template-columns: minmax(0, 1fr) 160px 8rem; } .pairs details { font-size: 1rem; } .pairs details[open] { grid-column: 1 / -1; } .pairs summary { cursor: pointer; min-height: 32px; }
.pairs .met li { display: block; border: 0; padding: 3px 0; } .pairs .name { font-size: 1.3rem; }
@media (max-width: 760px) { .pairs li { grid-template-columns: minmax(0, 1fr); } .pairs .strip { grid-column: 1; } .pairs .name { font-size: 1.2rem; } }
.said { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); margin: 0; }
""".replace('FONT', FONT).replace('TITLE', TITLE)
LIST_JS = """
(() => {
  const list = document.querySelector('.list'), items = Array.from(list.children), count = document.querySelector('.count');
  const find = document.getElementById('find'), age = document.getElementById('age'), order = document.getElementById('order'), kind = document.getElementById('kind');
  const plain = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
  const text = items.map(li => plain(li.textContent + ' ' + li.dataset.s)), more = document.getElementById('more');
  const kinds = {land: 'field battles', siege: 'sieges', sea: 'battles at sea'}, letters = {land: 'f', siege: 's', sea: 'w'};
  const parts = items.map(li => {
    const blocks = Array.from(li.querySelectorAll('.strip i')), k = li.dataset.k.length === 1 ? li.dataset.k.repeat(blocks.length) : li.dataset.k;
    const own = {}, all = {place: li.dataset.p, score: li.querySelector('.score').textContent, record: li.querySelector('.rec').textContent, n: +li.dataset.n};
    li.dataset.v.split(' ').filter(Boolean).forEach(v => { const [name, place, score] = v.split(':'); own[name] = {place, score}; });
    return {li, blocks, k, own, all};
  });
  const at = new Map(parts.map(p => [p.li, p])), now = li => kind.value ? at.get(li).own[kind.value] : at.get(li).all;
  const by = {
    score: (a, b) => now(a).place - now(b).place, battles: (a, b) => now(b).n - now(a).n || now(a).place - now(b).place,
    first: (a, b) => a.dataset.y - b.dataset.y, name: (a, b) => a.querySelector('a').textContent.localeCompare(b.querySelector('a').textContent)
  };
  function choose() {
    parts.forEach(p => {
      const letter = letters[kind.value];
      p.blocks.forEach((b, i) => { b.hidden = !!letter && p.k[i] !== letter; });
      if (letter && p.own[kind.value]) {
        const seen = p.blocks.filter(b => !b.hidden), count = c => seen.filter(b => b.className === c).length, lost = count('l'), open = count('d');
        Object.assign(p.own[kind.value], {n: seen.length, record: [`${count('')} won`, lost && `${lost} lost`, open && `${open} undecided`].filter(Boolean).join(', ')});
      }
      const own = letter ? p.own[kind.value] : p.all;
      if (!own) return;
      p.li.querySelector('.place').textContent = (+own.place).toLocaleString('en');
      p.li.querySelector('.score').textContent = own.score;
      p.li.querySelector('.rec').textContent = own.record;
      p.li.querySelector('.strip').setAttribute('aria-label', own.record);
    });
    sort();
  }
  function show() {
    const words = plain(find.value).split(/\\s+/).filter(Boolean), pool = items.filter(now).length;
    let n = 0;
    items.forEach((li, i) => {
      const ok = !!now(li) && (!age.value || li.dataset.a === age.value) && words.every(w => text[i].includes(w));
      li.hidden = !ok;
      n += ok;
    });
    const who = kind.value ? `generals with at least 3 ${kinds[kind.value]}` : 'generals';
    count.textContent = n === pool ? `All ${n.toLocaleString('en')} ${who}` : n === 0 ? 'Nobody in the ranking fits. Try a shorter name, a country or another age.' : `${n.toLocaleString('en')} of ${pool.toLocaleString('en')} ${who}`;
    more.href = 'others.html' + (find.value ? '?' + new URLSearchParams({find: find.value}) : '');
    const q = new URLSearchParams();
    if (find.value) q.set('find', find.value);
    if (age.value) q.set('age', age.value);
    if (kind.value) q.set('kind', kind.value);
    if (order.value !== 'score') q.set('order', order.value);
    history.replaceState(null, '', q.toString() ? '?' + q : location.pathname);
  }
  function sort() { list.append(...items.filter(now).sort(by[order.value])); show(); }
  const q = new URLSearchParams(location.search);
  find.value = q.get('find') || '';
  age.value = q.get('age') || '';
  order.value = by[q.get('order')] ? q.get('order') : 'score';
  kind.value = kinds[q.get('kind')] ? q.get('kind') : '';
  find.addEventListener('input', show);
  kind.addEventListener('change', choose);
  age.addEventListener('change', show);
  order.addEventListener('change', sort);
  document.querySelector('.tools').hidden = false;
  choose();
})();
"""
GREAT_JS = """
(() => {
  const OURS = @OURS@, list = document.querySelector('.list'), items = Array.from(list.children), $ = id => document.getElementById(id);
  const sliders = ['w-battles', 'w-wars', 'w-change'].map($), find = $('find'), age = $('age'), count = document.querySelector('.count');
  const top3 = document.querySelector('.top3'), said = $('said'), quick = document.querySelector('.quick'), copy = $('copy'), field = $('link');
  const plain = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
  const people = items.map(li => ({li, v: li.dataset.v.split(' ').map(Number), battle: +li.dataset.r, ours: +li.dataset.p, name: li.querySelector('a').textContent,
    text: plain(li.textContent + ' ' + li.dataset.s), place: li.querySelector('.place'), score: li.querySelector('.score'), moved: li.querySelector('.moved')}));
  // Every part gets the same average and spread, as in greatest.py.
  [0, 1, 2].forEach(k => {
    const mean = people.reduce((s, p) => s + p.v[k], 0) / people.length, spread = Math.sqrt(people.reduce((s, p) => s + (p.v[k] - mean) ** 2, 0) / people.length);
    people.forEach(p => { p.v[k] = (p.v[k] - mean) / spread; });
  });
  const ordinal = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : {1: 'st', 2: 'nd', 3: 'rd'}[n % 10] || 'th');
  const values = () => sliders.map(s => +s.value), same = (a, b) => { const x = a[0] + a[1] + a[2], y = b[0] + b[1] + b[2]; return a.every((v, i) => Math.abs(v / x - b[i] / y) < 1e-9); };
  const shares = w => w.map(v => Math.round(100 * v / (w[0] + w[1] + w[2])));
  function address() {
    const q = new URLSearchParams();
    if (!same(values(), OURS)) q.set('w', values().join('-'));
    if (find.value) q.set('find', find.value);
    if (age.value) q.set('age', age.value);
    return location.href.split(/[?#]/)[0] + (q.toString() ? '?' + q : '');
  }
  let timer;
  function later() { // the address bar and screen readers hear only where it ends, not every step of a drag
    clearTimeout(timer);
    timer = setTimeout(() => { try { history.replaceState(null, '', address()); } catch { /* some browsers refuse this for files */ } said.textContent = top3.textContent + ' ' + count.textContent; }, 400);
    field.hidden = true; copy.textContent = 'Copy link to this list';
  }
  function filter() {
    const words = plain(find.value).split(/\\s+/).filter(Boolean);
    let n = 0;
    people.forEach(p => { const ok = (!age.value || p.li.dataset.a === age.value) && words.every(w => p.text.includes(w)); p.li.hidden = !ok; n += ok; });
    count.textContent = n === people.length ? `All ${n}` : n === 0 ? 'Nobody fits. Try a shorter name or a country.' : `${n} of ${people.length}`;
    later();
  }
  function weigh() {
    const w = values(), sum = w[0] + w[1] + w[2], ours = same(w, OURS);
    shares(w).forEach((s, i) => { sliders[i].nextElementSibling.textContent = s + '%'; sliders[i].setAttribute('aria-valuetext', s + ' percent of the total'); });
    people.forEach(p => { p.total = Math.round(100 * (50 + 15 * (w[0] * p.v[0] + w[1] * p.v[1] + w[2] * p.v[2]) / sum)) / 100; });
    const order = [...people].sort((a, b) => b.total - a.total || a.battle - b.battle);
    order.forEach((p, i) => { p.now = i + 1; p.place.textContent = i + 1; p.score.textContent = Math.round(p.total); p.moved.textContent = p.now === p.ours ? '' : `${ordinal(p.ours)} with our weights`; });
    if (order.some((p, i) => list.children[i] !== p.li)) list.append(...order.map(p => p.li));
    top3.textContent = `First: ${order[0].name}, then ${order[1].name} and ${order[2].name}.`;
    quick.querySelectorAll('[data-w]').forEach(b => b.setAttribute('aria-pressed', same(w, b.dataset.w.split('-').map(Number))));
    later();
  }
  let waiting = false;
  sliders.forEach(s => s.addEventListener('input', () => {
    if (!values().some(Boolean)) s.value = s.step; // something has to count
    if (!waiting) { waiting = true; requestAnimationFrame(() => { waiting = false; weigh(); }); }
  }));
  const set = w => sliders.forEach((s, i) => { s.value = w[i]; });
  quick.addEventListener('click', e => { if (e.target.dataset.w) { set(e.target.dataset.w.split('-')); weigh(); } });
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(address()); copy.textContent = 'Link copied'; said.textContent = 'Link copied'; }
    catch { field.hidden = false; field.value = address(); field.focus(); field.select(); }
  });
  const q = new URLSearchParams(location.search), sent = /^(\\d{1,3})-(\\d{1,3})-(\\d{1,3})$/.exec(q.get('w') || ''), w = sent && sent.slice(1).map(Number);
  set(w && w.every(v => v <= 100) && w.some(Boolean) ? w : OURS);
  find.value = q.get('find') || '';
  if (Array.from(age.options).some(o => o.value === q.get('age'))) age.value = q.get('age');
  find.addEventListener('input', filter);
  age.addEventListener('change', filter);
  document.querySelectorAll('.ask, .weigh, .quick, .tools').forEach(x => { x.hidden = false; });
  weigh(); filter();
})();
"""
FEW_JS = """
(() => {
  const items = Array.from(document.querySelectorAll('[data-find] > li')), count = document.querySelector('.count'), find = document.getElementById('find'), age = document.getElementById('age');
  const plain = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase(), text = items.map(li => plain(li.textContent + ' ' + (li.dataset.s || '')));
  function show() {
    const words = plain(find.value).split(/\\s+/).filter(Boolean);
    let n = 0;
    items.forEach((li, i) => { li.hidden = !(words.every(w => text[i].includes(w)) && (!age || !age.value || li.dataset.a === age.value)); n += !li.hidden; });
    count.textContent = n === items.length ? `All ${n.toLocaleString('en')}` : n === 0 ? 'Nobody fits. Try a shorter name or a country.' : `${n.toLocaleString('en')} of ${items.length.toLocaleString('en')}`;
    history.replaceState(null, '', find.value ? '?' + new URLSearchParams({find: find.value}) : location.pathname);
  }
  find.value = new URLSearchParams(location.search).get('find') || '';
  find.addEventListener('input', show);
  if (age) age.addEventListener('change', show);
  document.querySelector('.tools').hidden = false;
  show();
})();
"""
ICON = "data:image/svg+xml," + quote("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><path fill='#1f4f8a' d='M2 7h28v18H2z'/><path stroke='#fff' stroke-width='2.4' d='M2 7l28 18M30 7L2 25'/></svg>")
HOME = 25  # generals on the first page
FURTHER = 100  # famous names below this place have a page that says why
KINDS = {'land': ('In field battles', 'field battles', 'f'), 'siege': ('In sieges', 'sieges', 's'), 'sea': ('At sea', 'battles at sea', 'w')}


def esc(x):
    return html.escape('' if x is None else str(x))


def hills(width=1200, height=460, seed=7, count=9, step=10):
    """Contour lines of a few invented hills, as on a campaign map (marching squares over a sum of bell curves)."""
    rng = random.Random(seed)
    peaks = [(rng.uniform(0, width), rng.uniform(0, height), rng.uniform(.5, 1.1), rng.uniform(60, 170), rng.uniform(40, 110), rng.uniform(0, math.pi)) for _ in range(count)]

    def z(x, y):
        total = 0.0
        for px, py, tall, long, wide, turn in peaks:
            dx, dy = x - px, y - py
            u, v = dx * math.cos(turn) + dy * math.sin(turn), dy * math.cos(turn) - dx * math.sin(turn)
            total += tall * math.exp(-(u / long) ** 2 - (v / wide) ** 2)
        return total
    grid = [[z(i * step, j * step) for i in range(width // step + 1)] for j in range(height // step + 1)]
    ends = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 2), (1, 0)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)],
            10: [(0, 3), (2, 1)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    paths = []
    for n, level in enumerate((.18, .3, .42, .54, .66, .78, .9, 1.02, 1.14)):
        links = {}
        for j in range(len(grid) - 1):
            for i in range(len(grid[0]) - 1):
                corner = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
                sides = (((i, j), (i + 1, j), 0, 1), ((i + 1, j), (i + 1, j + 1), 1, 2), ((i, j + 1), (i + 1, j + 1), 3, 2), ((i, j), (i, j + 1), 0, 3))
                for pair in ends.get(sum((v > level) << k for k, v in enumerate(corner)), ()):
                    spots = []
                    for side in pair:
                        (x0, y0), (x1, y1), p, q = sides[side]
                        t = (level - corner[p]) / (corner[q] - corner[p])
                        spots.append((round((x0 + t * (x1 - x0)) * step, 1), round((y0 + t * (y1 - y0)) * step, 1)))
                    links.setdefault(spots[0], []).append(spots[1])
                    links.setdefault(spots[1], []).append(spots[0])
        used = set()
        for start in sorted(links, key=lambda p: (len(links[p]), p)):
            if start in used:
                continue
            line = [start]
            used.add(start)
            while (to := next((q for q in links[line[-1]] if q not in used), None)) is not None:
                used.add(to)
                line.append(to)
            if len(line) < 6:
                continue
            closed = len(line) > 3 and start in links[line[-1]]
            points = line[::2] if len(line) > 14 else line
            follow = [*points[1:], points[0] if closed else points[-1]]
            d = f'M{points[0][0]:g} {points[0][1]:g}' + ''.join(
                f'Q{a[0]:g} {a[1]:g} {(a[0] + b[0]) / 2:g} {(a[1] + b[1]) / 2:g}' for a, b in zip(follow, follow[1:]))
            paths.append(f'<path d="{d}{"Z" if closed else ""}" stroke-width="{1.7 if n % 4 == 3 else .9}"/>')
    return (f'<svg class="hills" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid slice" fill="none" stroke="currentColor" aria-hidden="true">'
            + ''.join(paths) + '</svg>')


def ordinal(n):
    return f'{n:,}' + ('th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def year(y):
    return f'{-y} BC' if y < 0 else f'AD {y}' if y < 100 else str(y)


def years(first, last):
    if first == last:
        return year(first)
    if first < 0 and last < 0:
        return f'{-first}–{-last} BC'
    return f'{year(first)}–{last}' if first > 0 else f'{year(first)}–{year(last)}'


def counted(n, one, many=None):
    return f'{n:,} {one if n == 1 else many or one + "s"}'


def record(g):
    """'56 won, 10 lost, 2 undecided', without the parts that are zero (but always with the wins)."""
    return ', '.join([f'{g.won} won'] + [f'{n} {word}' for n, word in ((g.lost, 'lost'), (g.drawn, 'undecided')) if n])


def blocks(fights, big=False, title=True):
    label = ', '.join(f'{sum(f.result == r for f in fights)} {r}' for r in ('won', 'lost', 'undecided') if any(f.result == r for f in fights))
    marks = {'won': '', 'lost': ' class=l', 'undecided': ' class=d'}
    return (f'<span class="strip{" big" if big else ""}" role="img" aria-label="{label}">'
            + ''.join(f'<i{marks[f.result]}{f""" title="{esc(f.name)}, {year(f.year)}: {f.result}" """.rstrip() if title else ""}></i>' for f in fights) + '</span>')


def about(x):
    """A number of battles in words that do not promise more than the model knows."""
    return f'about {round(x)}' if x >= 1.5 else 'about 1' if x >= .5 else 'hardly any'


def listed(names):
    """'a, b and c'"""
    return ', '.join(names[:-1]) + ' and ' + names[-1] if len(names) > 1 else ''.join(names)


def in_wars(wars, most=4):
    """'Fought in the Peninsular War and the War of the Fifth Coalition.'"""
    if not wars:
        return ''
    names = [w if re.match(r"World War|Operation\b|[\w-]+(?: [\w-]+)?['’]s?\b|(?:King|Queen)\b", w) else 'the ' + w for w in wars[:most]]
    return f'Fought in {listed([*names, "other wars"] if len(wars) > most else names)}.'


def odds(p):
    """A chance in plain words."""
    if p < .125:
        return f'about 1 time in {round(1 / p)}'
    for top, words in ((.225, 'about 1 time in 5'), (.29, 'about 1 time in 4'), (.37, 'about 1 time in 3'), (.45, 'about 4 times in 10'), (.55, 'about half the time'),
                       (.63, 'about 6 times in 10'), (.71, 'about 2 times in 3'), (.775, 'about 3 times in 4'), (.875, 'about 4 times in 5')):
        if p < top:
            return words
    return 'about 9 times in 10'


def search_words(g):
    """Countries and other names under which a general should be found, each word once."""
    return ' '.join(dict.fromkeys(' '.join([g.nation, *g.nations, g.key.lstrip('~'), *g.aliases]).split()))


class WorldPages:
    def __init__(self, site):
        self.site = site
        self.available = (site.root / wr.RESULT).is_file()
        if self.available:
            self.world = wr.load(site.root)
            self.generals = self.world.generals
            self.by_key = {g.key: g for g in self.generals}
            self.greatest = gg.load(site.root, self.world)
            self.graded = {x.key: x for x in self.greatest}
            self.duels, self.pairs = rv.told(site.root, self.world), rv.often(self.greatest)

    def write(self, rel, title, summary, body, depth=0, scripts=()):
        up = '../' * depth
        page = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{esc(title)}</title><meta name="description" content="{esc(summary)}"><meta property="og:title" content="{esc(title)}">'
                f'<meta property="og:description" content="{esc(summary)}"><link rel="icon" href="{ICON}">'
                + ''.join(f'<link rel="preload" href="{up}fonts/{name}.woff2" as="font" type="font/woff2" crossorigin>' for name in ('alegreya', 'alegreya-sans-regular'))
                + f'<link rel="stylesheet" href="{up}generals.css">'
                + ''.join(f'<script src="{up}{s}" defer></script>' for s in scripts)
                + f'</head><body><header class="top"><div class="wrap"><a class="brand" href="{up}index.html">Generalship</a>'
                f'<a href="{up}greatest.html">The greatest</a><a href="{up}ranking.html">Best in battle</a><a href="{up}rivals.html">Rivals</a><a href="{up}how-it-works.html">How it works</a></div></header>{body}'
                f'<footer class="foot"><div class="wrap">A hobby project, made for fun. Battles from <a href="https://en.wikipedia.org/wiki/Lists_of_battles">Wikipedia</a> '
                f'and from Gaston Bodart’s war lexicon of 1908. <a href="{up}how-it-works.html">How it works</a>, <a href="{up}research.html">research notes</a>, '
                f'<a href="{self.site.repository}">code and data</a>.</div></footer></body></html>\n')
        path = self.site.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding='utf-8')
        self.site.pages += 1

    def link(self, g, up=''):
        return f'<a href="{up}generals/{g.slug}.html">{esc(g.name)}</a>'

    def row(self, g, strip_titles=False):
        words = search_words(g)
        letters = ''.join(KINDS[f.kind][2] for f in g.fights)
        values = ' '.join(f'{k}:{own.place}:{wr.signed(own.score)}' for k, own in g.kinds.items())
        return (f'<li data-p={g.place} data-n={g.battles} data-y={g.first} data-a={g.age} data-k={letters if len(set(letters)) > 1 else letters[0]} data-v="{values}" data-s="{esc(words)}"><span class="place">{g.place:,}</span><div><span class="name">{self.link(g)}</span>'
                f'<span class="who">{esc(g.who)}</span><span class="when">{years(g.first, g.last)}, <span class="rec">{record(g)}</span></span></div>{blocks(g.fights, title=strip_titles)}'
                f'<span class="score">{wr.signed(g.score)}</span></li>')

    HEAD = '<div class="head"><span>Place</span><span>General</span><span>Battles, in order</span><span>Score</span></div>'

    def build(self):
        shutil.copytree(FONTS, self.site.out / 'fonts')
        (self.site.out / 'generals.css').write_text(CSS.lstrip() + cp.CSS.lstrip(), encoding='utf-8')
        (self.site.out / 'generals.js').write_text(LIST_JS.lstrip(), encoding='utf-8')
        (self.site.out / 'greatest.js').write_text(GREAT_JS.lstrip().replace('@OURS@', str([round(100 * w) for w in gg.WEIGHTS.values()])), encoding='utf-8')
        (self.site.out / 'others.js').write_text(FEW_JS.lstrip(), encoding='utf-8')
        self.home()
        self.great()
        self.further_down()
        self.rivals()
        self.compare()
        self.everyone()
        self.others()
        for g in self.generals:
            self.general(g)
        self.how()

    def home(self):
        first, world = self.greatest[0], self.world
        g = first.general
        ages = ''.join(
            f'<section><h3>{esc(label)}</h3><ol>'
            + ''.join(f'<li>{self.link(x.general)}<span>{x.total:.0f}</span></li>' for x in [x for x in self.greatest if x.general.age == key][:5]) + '</ol></section>'
            for key, label, _ in wr.AGES if any(x.general.age == key for x in self.greatest))
        kinds = '<section><h3><a href="ranking.html">In all battles</a></h3><ol>' + ''.join(f'<li>{self.link(g)}<span>{wr.signed(g.score)}</span></li>' for g in self.generals[:5]) + '</ol></section>' + ''.join(
            f'<section><h3><a href="ranking.html?kind={kind}">{label}</a></h3><ol>' + ''.join(f'<li>{self.link(g)}<span>{wr.signed(g.kinds[kind].score)}</span></li>' for g in world.ranked[kind][:5]) + '</ol></section>'
            for kind, (label, *_) in KINDS.items())
        body = (
            f'<section class="hero">{hills()}<div class="wrap"><h1>Who was the greatest general in history?</h1>'
            f'<p class="answer">By our count, {self.link(g)}. He {esc(first.reason[0].lower() + first.reason[1:])}</p>{blocks(g.fights, big=True)}'
            f'<p class="note">Every battle {esc(g.name)} commanded, in order. Filled: won.{" Hollow: lost." if g.lost else ""}{" Half: undecided." if g.drawn else ""}</p></div></section>'
            f'<main class="wrap"><h2>The top {HOME}</h2><p>{self.THREE}</p>{self.GREAT_HEAD}<ol class="list great">' + ''.join(map(self.great_row, self.greatest[:HOME])) + '</ol>'
            f'<p><a href="greatest.html">See all {len(self.greatest)}</a></p>'
            f'{self.where()}'
            f'<h2>The great rivals</h2><p>Caesar against Pompey, Grant against Lee, Montgomery against Rommel: <a href="rivals.html">who came out ahead when they met?</a></p><p>Or <a href="compare.html">pick any two generals</a> and see them side by side.</p>'
            f'<h2>The greatest of each age</h2><div class="ages">{ages}</div>'
            f'<h2>The best in battle</h2><p>Forget the wars and the empires: who won more battles than anybody would have expected? This ranking covers {len(self.generals):,} generals and '
            f'{counted(world.battle_count, "battle")} from {year(world.first_year)} to {world.last_year}.</p><div class="ages">{kinds}</div></main>')
        self.write('index.html', 'Who was the greatest general in history?', f'The {len(self.greatest)} greatest generals from {year(world.first_year)} to {world.last_year}, ranked by their battles, their wars and what they changed.', body)

    THREE = ('Three things count: how much better a general did in battle than expected, whether the wars were won, and what they changed in the world. '
             'The total puts them together. <a href="how-it-works.html">How it works</a>')
    GREAT_HEAD = '<div class="head great"><span>Place</span><span>General</span><span>What counts</span><span>Total</span></div>'

    @staticmethod
    def parts(x):
        """The three parts as bars, from -10 to 10."""
        def bar(label, value):
            width = min(100, round(abs(value) * 10))
            return f'<span>{label}</span><i{" class=l" if value < 0 else ""} style="--w:{width}%"></i><b>{gg.points(value)}</b>'
        return '<div class="bars">' + bar('Battles', x.battles) + bar('Wars', x.wars) + bar('Change', x.change) + '</div>'

    def great_row(self, x):
        g = x.general
        words = search_words(g)
        values = f'{x.battles:.9g} {x.wars:g} {x.change:g}'
        return (f'<li data-p={x.place} data-r={g.place} data-a={g.age} data-v="{values}" data-s="{esc(words)}"><span class="place">{x.place}</span><div><span class="name">{self.link(g)}</span>'
                f'<span class="who">{esc(x.reason)}</span><span class="when">{years(g.first, g.last)}, {esc(g.nation)}</span><span class="moved"></span></div>{self.parts(x)}<span class="score">{x.total:.0f}</span></li>')

    def great(self):
        ages = ''.join(f'<option value="{key}">{esc(label)}</option>' for key, label, _ in wr.AGES if any(x.general.age == key for x in self.greatest))
        ours = [round(100 * w) for w in gg.WEIGHTS.values()]
        quick = ''.join(f'<button type="button" data-w="{"-".join(map(str, w))}" aria-pressed="false">{label}</button>' for label, w in (
            ('Our weights', ours), ('All equal', (50, 50, 50)), ('Only battles', (100, 0, 0)), ('Only wars', (0, 100, 0)), ('Only what changed', (0, 0, 100))))
        sliders = ''.join(
            f'<div class="one"><label for="w-{part}">{label}</label><input id="w-{part}" type="range" min="0" max="100" step="5" value="{w}"><output for="w-{part}">{w}%</output></div>'
            for (part, label), w in zip((('battles', 'Battles'), ('wars', 'Wars'), ('change', 'What changed')), ours, strict=True))
        body = (
            f'<main class="wrap plain"><h1>The greatest generals</h1><p>{self.THREE}</p>'
            f'{self.where()}<p>Somebody is missing? <a href="ranking.html">The ranking by battles alone</a> has {len(self.generals):,} generals.</p><p>Who of two was better? <a href="compare.html">Compare them</a>.</p>'
            '<div class="ask" hidden><h2 id="yours">What counts most for you?</h2><p>Move the sliders and the list follows.</p></div>'
            f'<div class="quick" hidden>{quick}<button type="button" id="copy">Copy link to this list</button><input class="link" id="link" readonly hidden aria-label="Link to this list"></div>'
            f'<div class="weigh" role="group" aria-labelledby="yours" hidden>{sliders}<p class="top3"></p></div>'
            '<div class="tools" hidden><div><label for="find">Find a general or a country</label><input id="find" type="search" autocomplete="off"></div>'
            f'<div class="half"><label for="age">Age</label><select id="age"><option value="">All of history</option>{ages}</select></div></div>'
            f'<p class="count">All {len(self.greatest)}</p><p id="said" class="said" aria-live="polite"></p>{self.GREAT_HEAD}<ol class="list great">' + ''.join(map(self.great_row, self.greatest)) + '</ol></main>')
        self.write('greatest.html', 'The greatest generals in history', 'The greatest generals in history, ranked by their battles, their wars and what they changed.', body, scripts=('greatest.js',))

    def where(self):
        """The way to the famous names further down."""
        return f'<p>Looking for Hannibal, Nelson or Rommel? <a href="where-is-hannibal.html">Why {sum(self.graded[key].place > FURTHER for key in self.world.surprises)} famous generals are not higher</a></p>'

    def further_down(self):
        """Famous generals outside the first hundred, each with the last paragraph of the story, which says why."""
        found = [x for key in self.world.surprises if (x := self.graded[key]).place > FURTHER]
        items = ''.join(
            f'<section class="why"><h2>{self.link(x.general)}</h2><p class="role">{ordinal(x.place)} of the greatest, {ordinal(x.general.place)} in battle</p>'
            f'<p>{esc(x.general.long[-1])}</p>{self.parts(x)}</section>' for x in found)
        body = (
            f'<main class="wrap plain"><h1>Where is Hannibal?</h1><p>Some of the most famous generals in history are not among our first {FURTHER}. Here are {len(found)} of them, and why. '
            f'Follow a name for the whole story and all battles.</p><p>{self.THREE}</p>{items}<p><a href="greatest.html">See all {len(self.greatest)} of the greatest generals</a></p></main>')
        self.write('where-is-hannibal.html', 'Where is Hannibal? Famous generals who are not higher', f'Why {len(found)} famous generals, from Hannibal to Rommel, are not among our first {FURTHER}.', body)

    @staticmethod
    def spot(p):
        """The place of a rivalry on its page."""
        return '-'.join(sorted((p.first.slug, p.second.slug)))

    @staticmethod
    def outcome(p):
        """'Ulysses S. Grant won 4 and lost 1, 4 undecided'"""
        if len(p.fights) == 1:
            return f'{esc(p.first.name)} won their only battle' if p.won else 'their only battle was undecided'
        undecided = f', {p.drawn} undecided' if p.drawn else ''
        if p.won == p.lost:
            return f'{p.won} each{undecided}' if p.won else f'{p.drawn} undecided'
        return f'{esc(p.first.name)} won {p.won if p.lost or p.drawn else f"all {p.won}"}' + (f' and lost {p.lost}' if p.lost else '') + undecided

    def met(self, p):
        """The battles of a rivalry, each with its year and the winner."""
        winner = {'won': f'won by {p.first.name}', 'lost': f'won by {p.second.name}', 'undecided': 'undecided'}
        return ''.join(f'<li>{self.battle(f)} <span>({year(f.year)}), {esc(winner[f.result])}</span></li>' for f in p.fights)

    def rivals(self):
        """Generals who fought each other: the famous duels with a story, then everybody who met often."""
        def duel(p):
            chance = (f'<p class="soft">An average general in the place of {esc(p.first.name)}, with the same armies and the same enemy, would have won {about(p.expected)} of these {len(p.fights)}.</p>'
                      if len(p.fights) >= rv.OFTEN and p.won > p.lost else '')
            note = f'<p class="soft">{esc(p.note)}</p>' if p.note else ''
            return (f'<section class="why duel" id="{self.spot(p)}"><h2>{self.link(p.first)} against {self.link(p.second)}</h2><p class="role">{years(p.fights[0].year, p.fights[-1].year)}: {self.outcome(p)}</p>'
                    f'{blocks(p.fights, big=True)}' + ''.join(f'<p>{esc(text)}</p>' for text in p.text) + f'<ul class="met">{self.met(p)}</ul>{note}{chance}</section>')

        def line(p):
            return (f'<li><div><span class="name">{self.link(p.first)} against {self.link(p.second)}</span><span class="when">{years(p.fights[0].year, p.fights[-1].year)}: {self.outcome(p)}</span></div>'
                    f'{blocks(p.fights)}<details><summary>{counted(len(p.fights), "battle")}</summary><ul class="met">{self.met(p)}</ul></details></li>')
        body = (
            '<main class="wrap plain"><h1>The great rivals</h1><p>Some generals met again and again, others only once, with everything at stake. '
            'Each block is a battle between the two. Filled: the first one won. Hollow: the second one won. Half: undecided.</p>'
            '<ul class="met jump">' + ''.join(f'<li><a href="#{self.spot(p)}">{esc(p.first.name)} against {esc(p.second.name)}</a></li>' for p in self.duels) + '<li><a href="#often">Who met most often?</a></li></ul>'
            + ''.join(map(duel, self.duels))
            + f'<h2 id="often">Who met most often?</h2><p>These are all {len(self.pairs)} pairs among <a href="greatest.html">the greatest generals</a> who fought each other at least three times, each in charge of one side. '
            'We count only battles, not whole wars, so whoever won most of them did not always win in the end. Where allies shared the command, a battle counts for each of them, but two who never met alone are left out.</p>'
            '<ol class="list pairs">' + ''.join(map(line, self.pairs)) + '</ol></main>')
        self.write('rivals.html', 'The great rivals: generals who fought each other', f'From {self.duels[0].first.name} and {self.duels[0].second.name} to {self.duels[-1].first.name} and {self.duels[-1].second.name}: who came out ahead?', body)

    def compare(self):
        """Any two generals next to each other."""
        found = cp.data(self.world, self.graded, (ordinal, year, years, listed, odds, search_words))
        (self.site.out / 'compare-data.js').write_text(cp.script(found), encoding='utf-8')
        (self.site.out / 'compare.js').write_text(cp.JS.lstrip().replace('@FIRST@', str(list(cp.FIRST))), encoding='utf-8')
        names = {g.slug: g.name for g in self.generals}
        ideas = ''.join(f'<li><a href="compare.html?a={a}&amp;b={b}">{esc(names[a])} or {esc(names[b])}?</a></li>' for a, b in cp.IDEAS)

        def box(which, label):
            return (f'<div class="box"><label for="{which}">{label}</label><input id="{which}" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="list-{which}" autocomplete="off" spellcheck="false">'
                    f'<ul id="list-{which}" role="listbox" aria-label="{label}" hidden></ul></div>')
        body = (
            f'<main class="wrap plain"><h1>Compare two generals</h1><p>Pick any two of our {len(self.generals):,} generals. Type a name or a country.</p>'
            '<noscript><p>This page needs JavaScript. Without it, <a href="ranking.html">the ranking</a> leads to a page for every general.</p></noscript>'
            f'<div class="pick" hidden>{box("a", "First general")}<button id="swap" type="button">Swap</button>{box("b", "Second general")}</div>'
            '<ul class="ideas"><li class="extra" hidden><button id="met" type="button">Surprise me: two who fought each other</button></li><li class="extra" hidden><button id="copy" type="button">Copy link</button></li></ul>'
            '<div class="quick"><input class="link" id="link" readonly hidden aria-label="Link to this comparison"></div><div id="out"></div>'
            f'<h2>Or try these</h2><ul class="ideas">{ideas}</ul></main>')
        self.write('compare.html', 'Compare two generals', f'Any two of {len(self.generals):,} generals side by side: their battles, their wars, what they changed, and who won when they met.', body, scripts=('compare-data.js', 'compare.js'))

    def rival(self, g):
        """The way from a general to the rivals."""
        own = [(p.second if p.first is g else p.first, self.spot(p)) for p in self.duels if g in (p.first, p.second)]
        return f'<p>Great {"rivals" if len(own) > 1 else "rival"}: {listed([f"""<a href="../rivals.html#{spot}">{esc(foe.name)}</a>""" for foe, spot in own])}.</p>' if own else ''

    def impact(self, g):
        """What the list of the greatest says about somebody."""
        x = self.graded.get(g.key)
        return f'<section class="impact"><p class="story"><b><a href="../greatest.html">{ordinal(x.place)} in our ranking of the greatest generals</a>.</b> {esc(x.reason)}</p>{self.parts(x)}</section>' if x else ''

    def everyone(self):
        ages = ''.join(f'<option value="{key}">{esc(label)}</option>' for key, label, _ in wr.AGES if any(g.age == key for g in self.generals))
        body = (
            f'<main class="wrap plain"><h1>The best in battle</h1><p>Here only battles count, not wars won or empires built. For those, see <a href="greatest.html">the greatest generals</a>.</p><p>The score says how many battles a general won beyond what an average general would have won in the same place. Large battles count for more, and a share for luck is taken off. '
            f'<a href="how-it-works.html">How it works</a></p><p>Somebody is missing? <a id="more" href="others.html">{len(self.world.others):,} more generals</a> led in only one or two battles, which is too few to rank them.</p>'
            '<div class="tools" hidden><div><label for="find">Find a general or a country</label><input id="find" type="search" autocomplete="off"></div>'
            f'<div class="half"><label for="age">Age</label><select id="age"><option value="">All of history</option>{ages}</select></div>'
            '<div class="half"><label for="kind">Kind of battle</label><select id="kind"><option value="">All battles</option><option value="land">Field battles</option>'
            '<option value="siege">Sieges</option><option value="sea">At sea</option></select></div>'
            '<div class="half"><label for="order">Order</label><select id="order"><option value="score">Best first</option><option value="battles">Most battles first</option>'
            '<option value="first">Oldest first</option><option value="name">By name</option></select></div></div>'
            f'<p class="count" aria-live="polite">All {len(self.generals):,} generals</p>{self.HEAD}<ol class="list">' + ''.join(self.row(g) for g in self.generals) + '</ol></main>')
        self.write('ranking.html', f'The best in battle: {len(self.generals):,} generals, ranked', 'Every general in one list, with a short description of who each one was. Search by name or country.', body, scripts=('generals.js',))

    def others(self):
        def item(g):
            name = f'<a href="{esc(wr.article(g.key))}">{esc(g.name)}</a>' if g.linked else esc(g.name)
            who = f'<span class="role">{esc(g.who)}</span>' if g.who else ''
            if g.first is None:
                return f'<li>{name}{who}<span>gave orders from afar, led no battle in person</span></li>'
            what = record(g) if g.battles else f'{counted(g.below, "battle")} under somebody else'
            return f'<li>{name}{who}<span>{esc(g.nation) + ", " if g.nation else ""}{years(g.first, g.last)}, {what}</span></li>'
        body = (
            f'<main class="wrap plain"><h1>{len(self.world.others):,} more generals</h1><p>In our battles they were in charge only once or twice, or always fought under somebody else. That says too little about them for a place in <a href="ranking.html">the ranking</a>. '
            f'{self.world.summary["unlisted"]:,} others are left out here, because Wikipedia has no article about them.</p>'
            '<div class="tools" hidden><div><label for="find">Find a general or a country</label><input id="find" type="search" autocomplete="off"></div></div>'
            f'<p class="count" aria-live="polite">All {len(self.world.others):,}</p><ul class="few" data-find>' + ''.join(map(item, self.world.others)) + '</ul></main>')
        self.write('others.html', f'{len(self.world.others):,} more generals', 'Generals with too few battles of their own for a place in the ranking.', body, scripts=('others.js',))

    def below(self, g):
        """Battles in which somebody else was in charge."""
        if not g.below:
            return ''
        items = ''.join(f'<li>{self.battle(f)} ({year(f.year)}), {f.result}, under {self.names(f.leaders, "../")}</li>' for f in g.below)
        return f'<h2>Fought under somebody else</h2><p>These battles do not count here, because somebody else was in charge.</p><ul class="under">{items}</ul>'

    def feats(self, g):
        """The wins an average general would most likely have missed, and the defeats he would most likely have avoided."""
        def line(f):
            armies = f' with {f.own_text} against {f.enemy_text}' if f.own and f.enemy else ''
            foe = '' if all(name == 'unknown' for _, name in f.foes) else f' ({self.names(f.foes, "../")})' if armies else f' against {self.names(f.foes, "../")}'
            return f'<li>{self.battle(f)} ({year(f.year)}){", as the besieged," if f.besieged else ""}{armies}{foe}. An average general would have won this {odds(f.chance)}.</li>'
        wins = sorted((f for f in g.fights if f.result == 'won' and f.chance < .5), key=lambda f: f.chance)[:3]
        losses = sorted((f for f in g.fights if f.result == 'lost' and f.chance > .5), key=lambda f: -f.chance)[:2]
        return ((f'<h2>{"Hardest wins" if len(wins) > 1 else "Hardest win"}</h2><ul class="feats">{"".join(map(line, wins))}</ul>' if wins else '')
                + (f'<h2>{"Defeats an average general might have avoided" if len(losses) > 1 else "A defeat an average general might have avoided"}</h2><ul class="feats">{"".join(map(line, losses))}</ul>' if losses else ''))

    @staticmethod
    def battle(f):
        return f'<a href="{esc(f.url)}">{esc(f.name)}</a>' if f.url else esc(f.name)

    def names(self, people, up):
        return ', '.join(self.link(self.by_key[k], up) if k in self.by_key else esc(name) for k, name in people)

    def general(self, g):
        world, groups = self.world, {}
        for f in g.fights:
            groups.setdefault(f.year, []).append(f)
        timeline = ''.join(f'<li>{blocks(own, big=True)}<b>{year(y)}</b></li>' for y, own in groups.items())
        guessed = any(f.own_text.startswith('about') or f.enemy_text.startswith('about') for f in g.fights)
        rows = ''.join(
            f'<tr><td class="n">{year(f.year)}</td><td>{self.battle(f)}</td><td class="r{ {"won": "", "lost": " l", "undecided": " d"}[f.result]}"><i></i>{f.result.capitalize()}</td><td>{self.names(f.foes, "../")}</td>'
            f'<td class="n">{f.own_text}</td><td class="n">{f.enemy_text}</td></tr>' for f in g.fights)
        i = g.place - 1
        before, after = (self.generals[i - 1] if i else None), (self.generals[i + 1] if i + 1 < len(self.generals) else None)
        life = f' <span class="life">({esc(g.life)})</span>' if g.life else ''
        body = (
            f'<main class="wrap person"><h1>{esc(g.name)}</h1><p class="role">{esc(g.who)}{life}</p>'
            + (f'<p class="story">{esc(g.story)}</p>' if g.story and not g.long else '') + (f'<p class="wars">{esc(in_wars(g.wars))}</p>' if g.wars else '')
            + self.impact(g) + ('<section class="tale"><h2>The story</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in g.long) + '</section>' if g.long else '') + '<h2>In battle</h2>'
            + f'<dl class="record"><div><dt>Place</dt><dd>{ordinal(g.place)}</dd></div><div><dt>Score</dt><dd>{wr.signed(g.score)}</dd></div>'
            f'<div><dt>Battles</dt><dd>{g.battles}</dd></div><div><dt>Won</dt><dd>{g.won}</dd></div><div><dt>Lost</dt><dd>{g.lost}</dd></div>'
            + (f'<div><dt>Undecided</dt><dd>{g.drawn}</dd></div>' if g.drawn else '') + '</dl>'
            f'<p>{self.verdict(g)}</p>{self.apart(g)}'
            f'<ul class="years">{timeline}</ul>{self.rival(g)}{self.feats(g)}'
            f'<h2>All battles</h2><div class="scroll"><table><thead><tr><th class="n">Year</th><th>Battle</th><th>Result</th><th>Opponent</th><th class="n">Own side</th><th class="n">Enemy</th></tr></thead><tbody>{rows}</tbody></table></div>'
            + ('<p class="soft">“About” means that we found no number, so this is our own estimate.</p>' if guessed else '') + self.below(g)
            + f'<p><a href="../compare.html?a={g.slug}">Compare {esc(g.name)} with somebody else</a></p>'
            + (f'<p><a href="{esc(wr.article(g.key))}">Read more about {esc(g.name)} on Wikipedia</a></p>' if g.linked else '')
            + '<nav class="next" aria-label="Neighbours in the ranking">'
            + (f'<span>{ordinal(before.place)}: {self.link(before, "../")}</span>' if before else '<span></span>')
            + (f'<span>{ordinal(after.place)}: {self.link(after, "../")}</span>' if after else '<span></span>') + '</nav></main>')
        great = self.graded.get(g.key)
        title = f'{ordinal(great.place)} of the greatest generals' if great else f'{ordinal(g.place)} of {len(world.generals):,} generals in battle'
        self.write(f'generals/{g.slug}.html', f'{g.name}: {title}', f'{g.who}. {record(g)}.', body, 1)

    def apart(self, g):
        """The places for field battles, sieges and sea battles, if there was more than one kind."""
        if not g.kinds or len({f.kind for f in g.fights}) < 2:
            return ''
        places = [f'<a href="../ranking.html?kind={k}">{ordinal(own.place)} of {len(self.world.ranked[k]):,}</a> {KINDS[k][0].lower()} ({wr.signed(own.score)})' for k, own in g.kinds.items()]
        return f'<p>Each kind of battle by itself: {listed(places)}.</p>'

    def verdict(self, g):
        """What the score means for this general, in a few sentences."""
        more = g.more
        same = (f'With the same armies and the same enemies, an average general would have won {about(g.expected)} of these {counted(g.battles, "battle")}.'
                + (' Most of them were large for their time or ended in a crushing victory for one side, so they count for more.' if g.worth > 1.2 else ' Most of them were small for their time or barely won, so they count for less.' if g.worth < .8 else ''))
        if g.battles == 1:
            return f'With the same armies and the same enemy, an average general would have won this battle {odds(g.expected)}. One battle says little about anybody, so the score stays close to average.'
        if g.battles < wr.NEEDED:
            both = 'With the same armies and the same enemies, an average general would most likely have lost both battles too.'
            return f'{both if g.expected < .5 else same} Two battles say little about anybody, so the score stays close to average.'
        if abs(g.score) < .05:
            return f'{same} That makes this record an average one.'
        if more * g.score < 0:  # the record looks better or worse than the score, which leans on the other battles of the time
            return f'{same} Judging by all the other battles of the time, the score is still slightly {"above" if g.score > 0 else "below"} average.'
        text = same if g.score > 0 else same.replace('battles.', 'battles. That is more than were won here.', 1) if g.expected > g.won + g.drawn / 2 else same
        if g.score > more + .05 and g.score > 0:
            return f'{text} Judging by all the other battles of the time, the record is worth more than it looks: the score is {wr.signed(g.score)}.'
        return f'{text} After taking off a share for {"luck" if g.score > 0 else "bad luck"}{", which is larger with so few battles," if g.battles < 12 else ""} the score is {wr.signed(g.score)}.'

    @staticmethod
    def missing(names):
        if not names:
            return 'Nobody is missing.'
        if len(names) > 40:
            return f'{len(names):,} are missing, because our battles do not name them.'
        return f'Missing {"is" if len(names) == 1 else "are"} only {esc(listed(names))}, because none of our battles names {"this person" if len(names) == 1 else "them"}.'

    def surprises(self):
        """Three famous names that many readers will look for further up."""
        nelson, alexander, genghis = (self.by_key.get(k) for k in ('Horatio Nelson, 1st Viscount Nelson', 'Alexander the Great', 'Genghis Khan'))
        if not (nelson and alexander and genghis):
            return ''
        return ('<h2>Why is my favourite so low in battle?</h2><p>Three names that may surprise you. All of them do better in the list of the greatest.</p><ul>'
                f'<li><b>{self.link(alexander)}</b> won all {alexander.won} of his battles and is {ordinal(alexander.place)}. An average general would have won {about(alexander.expected)} of them too, and nobody can win more than all. '
                'A long career with a few defeats can bring more than a short one without any.</li>'
                f'<li><b>{self.link(genghis)}</b> is {ordinal(genghis.place)}. He won {genghis.won} of {genghis.battles}, but the Mongols won most of their battles under other leaders too.</li>'
                f'<li><b>{self.link(nelson)}</b> is {ordinal(nelson.place)}. British ships won most sea battles of his time, whoever was in command, and he won {nelson.won} of {nelson.battles}. '
                'The Nile and Trafalgar were crushing victories and count for much more than his other fights. But he also failed on Tenerife, at Cádiz and at Boulogne.</li></ul>')

    def besieging(self):
        """How much it helps to be the one outside the walls."""
        known = [b for b in self.world.battles if b.besieger and b.result != 'draw']
        took = sum(b.besieger == b.result for b in known) / len(known)
        unknown = sum(b.kind == 'siege' and not b.besieger for b in self.world.battles)
        return (f'Whoever laid siege to a place won {took:.0%} of the sieges. Nobody starts a siege without a good chance, and history remembers the places that fell. '
                'So taking a city earns a general less than holding one, and an army that came to the rescue counts with the besieged.'
                + (f' For {unknown} sieges we could not tell who was outside, so both sides count the same.' if unknown else ''))

    def how(self):
        world, first = self.world, self.generals[0]
        s = world.summary
        taker = max(self.generals[:10], key=lambda g: sum(f.kind == 'siege' for f in g.fights))
        sieges = sum(f.kind == 'siege' for f in taker.fights)
        body = (
            '<main class="wrap plain"><h1>How it works</h1>'
            f'<h2>The greatest generals</h2><p>A great general is more than a list of battles. So <a href="greatest.html">the list of the {len(self.greatest)} greatest</a> counts three things:</p><ul>'
            '<li><b>Battles (40%).</b> How much better somebody did in battle than expected. This comes from the ranking by battles, which is explained below.</li>'
            '<li><b>Wars (35%).</b> Did the wars this person ran end well, and how hard were they to win? The one in charge also gets credit for what others won on their orders. Losing a war counts against them, but less if hardly anybody could have won it or if others lost it.</li>'
            '<li><b>What changed (25%).</b> Lands won or lost, states founded, saved or destroyed, ways of fighting that others copied, and whether any of it lasted. This is about how large the effect was, not whether it was good.</li></ul>'
            '<p>The last two are judgements, not calculations. Two AI graders gave everybody grades from −10 to 10 on a fixed scale, without seeing each other’s grades or the places, and where the two disagreed the case was looked at once more. '
            'The scale was written before anybody was graded. You may well see some of them differently, and that is half the fun. You can also <a href="greatest.html#yours">decide yourself how much each part counts</a>.</p>'
            '<p>The list has the best 200 from the ranking by battles, and others who are famous for leading armies. A total of 50 is the middle of this group.</p>'
            f'<h2>The ranking by battles</h2><p>A general’s score is the number of battles won beyond what an average general would have won in the same place. {esc(first.name)} won {first.won} of {first.battles}. '
            f'With the same armies and the same enemies, an average general would have won {about(first.expected)}. Large battles and crushing victories count for more, and some of the difference was probably luck, which we take off. That leaves a score of {wr.signed(first.score)}.</p>'
            '<p>Large means large for its time. The biggest battles of an age count about double, one in the middle counts once, and the smallest hardly count. So Cannae counts almost as much as Borodino, although fewer men fought there.</p>'
            '<p>A crushing victory counts for up to three times as much as one that was barely won, and a crushing defeat costs that much more. We compare what both sides lost: where one army was destroyed and the other hardly hurt, the victory was crushing. '
            'Where nobody wrote down the losses, we go by how the battle is described, or count it as an ordinary victory. At sea, a gunboat counts for much less than a battleship.</p>'
            '<p>If you know baseball, this is the idea behind wins above replacement, except that we compare with an average general and not with a substitute.</p>'
            f'<h2>What goes in</h2><p>We use {counted(world.battle_count, "battle")} from {year(world.first_year)} to {world.last_year}: field battles, sieges and sea battles. For each we need to know who won and who was in charge, at least on one side. '
            f'{s["from_wikipedia"]:,} come from Wikipedia’s articles on battles, {s["from_bodart"]:,} from a war lexicon that Gaston Bodart published in 1908.</p>'
            '<h2>What an average general would have done</h2><p>A computer model works out each side’s chances from four things:</p><ul>'
            f'<li><b>The size of the armies.</b> They matter less than you might think. With everything else equal, an army twice as large won about {wr.twice(world.weights["lexicon"]):.0%} of the battles in the lexicon and only {wr.twice(world.weights["land"]):.0%} of the field battles on Wikipedia, '
            f'where many numbers are guesses and the small army that beat the big one is a favourite story. '
            f'Before {wr.army_sizes.OLD} the winners liked to make the beaten army enormous. So for those battles we use the sizes only to say how big the battle was, not who should have won it.</li>'
            f'<li><b>Who was besieging.</b> {self.besieging()}</li>'
            f'<li><b>The country.</b> Some countries had better armies than others, whoever led them. The model works that out from all their battles, also for each stretch of {wr.SPAN} years.</li>'
            '<li><b>The opponent.</b> Beating a great general counts for more than beating a poor one.</li></ul>'
            '<p>What is left goes to the general. The model is careful with short records: three wins in three battles can be luck, so they do not lift anyone to the top. '
            'And an army counts as good only if it did well under others before the general took over, or in the same years. So nobody loses credit for making an army great or for what the heirs did with it. Winning with an army that was already winning counts for less.</p>'
            f'<h2>Do generals matter at all?</h2><p>A little. We hid every fifth battle and let the model guess the winner from all the others. Knowing only the armies and the countries, it got {world.test["all"]["without_names"]["right"]:.0%} right. '
            f'Knowing the generals too, it got {world.test["all"]["with_names"]["right"]:.0%} right. Where both generals had at least five battles, names raised it from {world.test["experienced"]["without_names"]["right"]:.0%} to {world.test["experienced"]["with_names"]["right"]:.0%}. '
            'The rest is luck and everything the model does not know.</p>'
            + self.surprises() + '<h2>What the ranking by battles cannot tell you</h2><ul>'
            '<li>Only the general in charge gets the credit. Allies who commanded side by side share it. Brilliant subordinates score only in the battles they led themselves.</li>'
            '<li>Many articles list several commanders for one side. We count the first one, unless the text says that somebody else led. We read the texts for all battles of the 200 greatest generals and of 25 famous ones further down, and elsewhere only where something looked odd. So now and then the wrong one gets the credit.</li>'
            '<li>It measures battles won beyond what was to be expected, and nothing else. Conquests, planning, supply, politics and the art of avoiding a battle do not show up here. A high place does not make somebody a better general in every sense, let alone a good person.</li>'
            f'<li>For {s["size_guessed_share"]:.0%} of the battles we found no number for at least one of the armies. There we made our best guess, from what is known about the campaign or from similar battles of the same war and time. '
            'Such a guess can easily be twice too large or too small. Very large armies from before 1500 were made smaller, because the chroniclers exaggerated. The pages mark our guesses with “about”.</li>'
            '<li>An average general counts as equally good in every age. Whether that is true, nobody knows.</li>'
            f'<li>Wikipedia covers some wars far better than others. {sieges} of the {taker.battles} battles of {esc(taker.name)} are sieges, because one small siege after another of his war has its own article. '
            'That helps him against generals whose sieges nobody has written about.</li>'
            '<li>Wikipedia contains mistakes, and so does our reading of it: an AI read the articles, built the model and wrote most of the descriptions. If you find a mistake, <a href="'
            f'{self.site.repository}/issues">please tell us</a>.</li>'
            '</ul>'
            '<h2>Who is in the ranking by battles</h2>'
            f'<p>Everyone who was in charge in at least {wr.NEEDED} of these battles, admirals included. {s["few"]:,} well-known people with fewer are in as well: those with a Wikipedia article in at least {wr.FAMOUS} languages, and the names from the list in the next paragraph. '
            'Kings and presidents count only where they led the army themselves.</p>'
            f'<p>The idea for this project came from <a href="https://github.com/ethanarsht/military_rankings">Ethan Arsht’s ranking</a> of 2017. We wanted all of his well-known generals here too. '
            f'His data name {s["asked"]:,} people with at least three battles. {s["asked_ranked"]:,} of them are in our ranking. '
            f'{counted(s["asked_never_in_charge"], "more", "more")} fought only under somebody else and are on <a href="others.html">the page with the short records</a>. '
            + (f'So are {esc(listed(s["asked_away"]))}, who gave orders from afar and never led a battle in person. ' if s['asked_away'] else '') + f'{self.missing(s["asked_missing"])}</p>'
            '<h2>Where to find the details</h2><p>The <a href="research.html">research notes</a> hold the tests, the earlier versions and the sources. All code and data are <a href="'
            f'{self.site.repository}">on GitHub</a>. The texts and tables from Wikipedia, and what we made from them, are under the licence <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.</p></main>')
        self.write('how-it-works.html', 'How the rankings of generals work', 'How we count the battles a general won beyond what an average general would have won.', body)

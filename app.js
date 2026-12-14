/* Empire Revival: add up what a past state's territory holds today, and held back then. */
'use strict';
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SERIES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)'];
const RELIGION = { chr: 'Christian', mus: 'Muslim', rel: 'No religion', hin: 'Hindu', bud: 'Buddhist', jew: 'Jewish', oth: 'Other religions' };

let topo, provObj, feats, P, atlas, stats, units, presets, flagIdx, N;
let cur = null;        // { title, when, desc, year, snap, groups: [{name, prov, plus, minus, on}], flag }
let landPath, borderPath;

// ---------------------------------------------------------------- formatting
function fmtNum(n, unit = '') {
  if (n === null || n === undefined || !isFinite(n)) return '–';
  const a = Math.abs(n);
  const f = (x, d) => x.toFixed(x >= 100 ? 0 : d);
  if (a >= 1e12) return f(n / 1e12, 1) + ' trillion' + unit;
  if (a >= 1e9) return f(n / 1e9, 1) + ' billion' + unit;
  if (a >= 1e6) return f(n / 1e6, 1) + ' million' + unit;
  if (a >= 1e4) return Math.round(n / 1e3) + 'K' + unit;
  return Math.round(n).toLocaleString() + unit;
}
const money = n => (n ? '$' + fmtNum(n) : '–');
const yearLabel = y => (y < 0 ? `${-y} BC` : y < 1000 ? `AD ${Math.max(1, y)}` : String(y));
const ord = n => n + (['th', 'st', 'nd', 'rd'][(n % 100 - 20) % 10] || ['th', 'st', 'nd', 'rd'][n % 100] || 'th');

// ---------------------------------------------------------------- loading
function fixWinding(t, obj) { // simplified rings can flip and fill the globe; turn them back
  const flip = ring => ring.reverse().map(i => ~i);
  for (const g of obj.geometries) {
    const polys = g.type === 'Polygon' ? [g.arcs] : g.type === 'MultiPolygon' ? g.arcs : [];
    for (const rings of polys) {
      if (d3.geoArea(topojson.feature(t, { type: 'Polygon', arcs: [rings[0]] }).geometry) > 2 * Math.PI) rings[0] = flip(rings[0]);
      for (let r = 1; r < rings.length; r++)
        if (d3.geoArea(topojson.feature(t, { type: 'Polygon', arcs: [rings[r]] }).geometry) < 2 * Math.PI) rings[r] = flip(rings[r]);
    }
  }
}

async function init() {
  const get = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json(); });
  try {
    [topo, atlas, stats, units, presets, flagIdx] = await Promise.all(
      ['data/provinces.topo.json', 'data/atlas.json', 'data/stats.json', 'data/units.json', 'data/presets.json', 'data/flags/index.json'].map(get));
  } catch (e) {
    $('title').textContent = 'Could not load the data';
    $('desc').textContent = 'Open this page through a web server (see the README); opening the file directly does not work.';
    throw e;
  }
  provObj = topo.objects.provinces;
  fixWinding(topo, provObj);
  feats = topojson.feature(topo, provObj).features;
  P = provObj.geometries.map(g => g.properties);
  N = atlas.nations;
  buildSearch();
  renderFeatured();
  window.addEventListener('hashchange', route);
  route();
}

// ---------------------------------------------------------------- territories
const dId = (lay, num) => `${lay}-${String(num).padStart(4, '0')}`;
function fromAtlas(si, nation, deps) {
  const s = atlas.snapshots[si], name = N[nation - 1].name;
  const par = {};
  for (const k in s.parents) par[+k] = s.parents[k];
  const core = o => o === nation;
  const dep = o => o && o !== nation && (par[o] === name || N[o - 1].name.endsWith(`(${name})`));
  const group = (label, ok) => {
    const prov = [], plus = [], minus = [], names = new Set();
    s.owners.forEach((o, i) => { if (ok(o)) { prov.push(i); names.add(N[o - 1].name); } });
    for (const [lay, arr] of Object.entries(s.detail || {}))
      for (let k = 0; k < arr.length; k += 2) {
        const d = dId(lay, arr[k]), u = units.districts[d];
        if (!u) continue;
        const inside = ok(arr[k + 1]), parentIn = ok(s.owners[u[2]]);
        if (inside && !parentIn) plus.push(d); else if (parentIn && !inside) minus.push(d);
      }
    return { name: label, prov, plus, minus, names: [...names], on: true };
  };
  const groups = [group(name, core)];
  if (deps) {
    const g = group('Colonies and dependencies', dep);
    if (g.prov.length || g.plus.length) { g.on = false; groups.push(g); }
  }
  const flag = s.flags && s.flags[nation] ? 'data/flags/' + s.flags[nation] : '';
  return { title: name, when: yearLabel(s.year), year: s.year, snap: s.key, groups, flag,
    desc: `${name} as it stood on the ${yearLabel(s.year)} map of the Alt History Atlas${s.label ? ` (${s.label})` : ''}.` };
}
function fromPreset(p) {
  const s = p.snap && atlas.snapshots.find(x => x.key === p.snap);
  let flag = p.emblem || '';
  if (!flag && s && s.flags) {
    const n = p.groups[0].names[0], i = N.findIndex(x => x.name === n) + 1;
    if (i && s.flags[i]) flag = 'data/flags/' + s.flags[i];
  }
  return { id: p.id, title: p.title, when: p.when, year: p.year, snap: p.snap, desc: p.desc, flag, credit: p.credit,
    groups: p.groups.map((g, k) => ({ ...g, on: k === 0 })) };
}

// ---------------------------------------------------------------- the sums
function compute(t) {
  const yi = stats.years.indexOf(t.year);
  const pieces = new Map(); // a3 -> people of ours in the territory
  const held = new Set(), partial = new Set();
  let km2 = 0;
  const add = (a3, pop) => pieces.set(a3, (pieces.get(a3) || 0) + pop);
  for (const g of t.groups) {
    if (!g.on) continue;
    for (const i of g.prov) if (!held.has(i)) { held.add(i); add(P[i].a3, P[i].pop || 0); km2 += units.km2[i]; }
    for (const d of g.minus) { const [pop, k, i] = units.districts[d]; add(P[i].a3, -pop); km2 -= k; }
    for (const d of g.plus) { const [pop, k, i] = units.districts[d]; add(P[i].a3, pop); km2 += k; if (!held.has(i)) partial.add(i); }
  }
  const o = { km2, pop: 0, gdp: 0, ppp: 0, mil: 0, troops: 0, energy: 0, popThen: 0, gdpThen: 0, nukes: 0,
    rel: {}, life: 0, lifeW: 0, missing: { gdp: 0, mil: 0, troops: 0 }, countries: [], held, partial };
  for (const [a3, p] of pieces) {
    if (p <= 0) continue;
    const c = stats.countries[a3];
    if (!c) continue;
    const people = p * c.pop;
    o.pop += people;
    for (const k of ['gdp', 'ppp', 'mil', 'troops', 'energy']) {
      if (c[k] !== undefined) o[k] += p * c[k]; else if (k in o.missing) o.missing[k] += people;
    }
    if (c.life) { o.life += c.life * people; o.lifeW += people; }
    if (c.rel) for (const r in c.rel) o.rel[r] = (o.rel[r] || 0) + c.rel[r] / 100 * people;
    if (yi >= 0 && c.popThen) { const pt = p * c.popThen[yi]; o.popThen += pt; o.gdpThen += pt * c.gdppcThen[yi]; }
    const total = countryPeople(c.code);
    o.countries.push({ name: c.name, code: c.code, people, share: total ? p / total : 1 });
  }
  // merge Natural Earth parts of one country (e.g. Kazakhstan and Baikonur)
  const byCode = new Map();
  for (const x of o.countries) {
    const y = byCode.get(x.code);
    if (y) { y.people += x.people; y.share += x.share; } else byCode.set(x.code, { ...x });
  }
  o.countries = [...byCode.values()].sort((a, b) => b.people - a.people);
  o.life = o.lifeW ? o.life / o.lifeW : null;
  for (const [code, n] of Object.entries(stats.nukes)) if (held.has(units.capitals[code])) o.nukes += n;
  const W = stats.world;
  o.power = ['pop', 'ppp', 'mil', 'troops', 'energy'].reduce((s, k) => s + (k === 'pop' ? o.pop : o[k]) / W[k], 0) / 5;
  if (yi >= 0) { o.worldPopThen = stats.worldThen.pop[yi]; o.worldGdpThen = stats.worldThen.pop[yi] * stats.worldThen.gdppc[yi]; }
  o.cities = units.cities.filter(c => held.has(c[2])).slice(0, 12);
  return o;
}
const peopleByCode = {};
function countryPeople(code) {
  if (peopleByCode[code] === undefined) {
    let s = 0;
    for (const p of P) if (stats.countries[p.a3] && stats.countries[p.a3].code === code) s += p.pop || 0;
    peopleByCode[code] = s;
  }
  return peopleByCode[code];
}
function rank(key, v) {
  let r = 1;
  for (const c of Object.values(stats.real)) if ((c[key] || 0) > v) r++;
  return r;
}
function nearest(key, v) {
  let best = null, bd = Infinity;
  for (const c of Object.values(stats.real)) {
    if (!c[key]) continue;
    const d = Math.abs(Math.log(c[key] / v));
    if (d < bd) { bd = d; best = c; }
  }
  return best && bd < 0.35 ? best.name : null;
}

// ---------------------------------------------------------------- rendering
function tile(label, value, sub) {
  return `<div class="tile"><div class="lab">${esc(label)}</div><div class="val">${value}</div><div class="sub">${sub || '&nbsp;'}</div></div>`;
}
function rankSub(key, v, extra) {
  if (!v) return extra || '';
  const r = rank(key, v), near = nearest(key, v);
  const total = Object.keys(stats.real).length;
  const head = r === 1 ? '<b>Bigger than any country today</b>' : `<b>${ord(r)}</b> of ${total} countries`;
  return head + (near && r > 1 ? ` · about ${esc(near)}` : '') + (extra ? ` · ${extra}` : '');
}
function render() {
  const t = cur;
  document.title = `${t.title} (${t.when}) · Empire Revival`;
  $('title').textContent = t.title;
  $('when').textContent = t.when;
  $('desc').textContent = t.desc || '';
  $('flag').hidden = !t.flag;
  if (t.flag) { $('flag').src = t.flag; $('flag').alt = `Flag or emblem: ${t.title}`; }
  const cr = t.credit;
  const by = cr && cr.author && cr.author.length <= 40 && !/^(see|attribut|unknown|drawing|own work|this file|derivative)/i.test(cr.author) ? ' by ' + esc(cr.author) : '';
  $('credit').innerHTML = cr ? `Image: <a href="${esc(cr.page)}" target="_blank" rel="noopener">${esc(cr.file.replace(/\.(svg|png|jpe?g)$/i, ''))}</a>` +
    `${by}, ${esc(cr.license)}, via Wikimedia Commons` : '';
  $('groups').innerHTML = t.groups.length > 1 ? t.groups.map((g, k) =>
    `<label><input type="checkbox" data-k="${k}"${g.on ? ' checked' : ''}${k === 0 ? ' disabled' : ''}><span class="sw" style="background:${SERIES[k % 3]}"></span>${esc(g.name)}</label>`).join('') : '';
  const o = compute(t);
  drawMap(t, o);

  const share = (a, b) => (b ? ` · ${(100 * a / b).toFixed(a / b < 0.01 ? 2 : 1)}% of the world` : '');
  const miss = k => (o.missing[k] > 0.05 * o.pop ? ` · no data for ${Math.round(100 * o.missing[k] / o.pop)}% of people` : '');
  $('today').innerHTML = [
    tile('Population', fmtNum(o.pop), rankSub('pop', o.pop)),
    tile('Area', fmtNum(o.km2, ' km²'), (o.km2 / 134e6 < 0.001 ? 'under 0.1' : (100 * o.km2 / 134e6).toFixed(1)) + "% of the world's land"),
    tile('GDP', money(o.gdp), rankSub('gdp', o.gdp, 'constant 2015 US$') + miss('gdp')),
    tile('GDP at purchasing power', money(o.ppp), rankSub('ppp', o.ppp, '2021 int. $')),
    tile('GDP per person', o.pop && o.ppp ? '$' + Math.round(o.ppp / o.pop).toLocaleString() : '–', 'at purchasing power'),
    tile('Military spending', money(o.mil), rankSub('mil', o.mil) + miss('mil')),
    tile('Armed forces', fmtNum(o.troops), rankSub('troops', o.troops, 'active personnel') + miss('troops')),
    tile('Nuclear warheads', o.nukes ? o.nukes.toLocaleString() : 'None', o.nukes ? 'arsenals of the capitals it holds' : 'holds no nuclear power\'s capital'),
    tile('Power score', (100 * o.power).toFixed(1) + '%', rankSub('power', o.power, 'of world capability')),
    tile('Life expectancy', o.life ? o.life.toFixed(1) + ' years' : '–', 'at birth'),
  ].join('');

  $('thenTitle').textContent = `Back then, in ${t.when}`;
  $('then').innerHTML = o.popThen ? [
    tile('Population', fmtNum(o.popThen), share(o.popThen, o.worldPopThen).replace(' · ', '')),
    tile('GDP', '$' + fmtNum(o.gdpThen), '2011 int. $' + share(o.gdpThen, o.worldGdpThen)),
    tile('GDP per person', '$' + Math.round(o.gdpThen / o.popThen).toLocaleString(), `world: $${stats.worldThen.gdppc[stats.years.indexOf(t.year)].toLocaleString()}`),
    tile('Growth since', `×${(o.pop / o.popThen).toFixed(o.pop / o.popThen >= 10 ? 0 : 1)}`, 'people on the same land today'),
  ].join('') : '<p class="note">No historical estimate for this year.</p>';

  const rel = Object.entries(o.rel).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const relTotal = rel.reduce((s, [, v]) => s + v, 0) || 1;
  $('religion').innerHTML = rel.map(([k, v]) => bar(RELIGION[k] || k, v / relTotal, `${(100 * v / relTotal).toFixed(1)}%`, `${fmtNum(v)} people`)).join('');

  const top = o.countries.slice(0, 12), maxP = top[0] ? top[0].people : 1;
  $('countries').innerHTML = top.map(c => bar(c.name, c.people / maxP, fmtNum(c.people).replace(' million', 'M').replace(' billion', 'B'),
    `${fmtNum(c.people)} people · ${Math.min(100, Math.round(100 * c.share))}% of ${c.name}`)).join('') +
    (o.countries.length > 12 ? `<p class="note">and ${o.countries.length - 12} more</p>` : '');

  $('cities').innerHTML = o.cities.length ? o.cities.map(c => `<li>${esc(c[0])}<span class="num">${fmtNum(c[1])}</span></li>`).join('')
    : '<li class="note">No city of over 250,000 people.</li>';
  document.querySelectorAll('.featured button').forEach(b => b.classList.toggle('active', b.dataset.id === t.id));
}
function bar(name, frac, num, tip) {
  return `<div class="bar" data-tip="${esc(name + ': ' + tip)}"><span class="name">${esc(name)}</span><span class="track"><span class="fill" style="width:${(100 * Math.max(0, Math.min(1, frac))).toFixed(1)}%"></span></span><span class="num">${esc(num)}</span></div>`;
}

// ---------------------------------------------------------------- map
const W = 960;
let proj, path, H;
function drawMap(t, o) {
  const svg = d3.select('#map');
  if (!proj) {
    proj = d3.geoEqualEarth().fitWidth(W, { type: 'Sphere' });
    path = d3.geoPath(proj);
    H = Math.ceil(path.bounds({ type: 'Sphere' })[1][1]);
    landPath = path(topojson.merge(topo, provObj.geometries.filter(g => g.properties.a3 !== 'ATA')));
    borderPath = path(topojson.mesh(topo, provObj, (a, b) => a !== b && a.properties.a3 !== b.properties.a3));
    svg.append('path').attr('class', 'sea').attr('d', path({ type: 'Sphere' }));
    svg.append('path').attr('class', 'land').attr('d', landPath);
    svg.append('g').attr('class', 'groups');
    svg.append('path').attr('class', 'borders').attr('d', borderPath);
  }
  const g = svg.select('g.groups');
  g.selectAll('*').remove();
  let bounds = null;
  const seen = new Set();
  t.groups.forEach((grp, k) => {
    if (!grp.on) return;
    const geoms = grp.prov.filter(i => !seen.has(i)).map(i => { seen.add(i); return provObj.geometries[i]; });
    if (geoms.length) {
      const m = topojson.merge(topo, geoms);
      g.append('path').attr('class', 'held').attr('fill', SERIES[k % 3]).attr('d', path(m))
        .attr('data-tip', `${grp.name}: ${geoms.length} provinces`);
      const b = path.bounds(m);
      bounds = bounds ? [[Math.min(bounds[0][0], b[0][0]), Math.min(bounds[0][1], b[0][1])], [Math.max(bounds[1][0], b[1][0]), Math.max(bounds[1][1], b[1][1])]] : b;
    }
    const parts = [...new Set(grp.plus.map(d => units.districts[d][2]))].filter(i => !seen.has(i));
    if (parts.length) g.append('path').attr('class', 'held partial').attr('fill', SERIES[k % 3])
      .attr('d', path(topojson.merge(topo, parts.map(i => provObj.geometries[i]))))
      .attr('data-tip', `${grp.name}: part of ${parts.length} provinces`);
  });
  // frame the territory, keeping the map's shape
  let [[x0, y0], [x1, y1]] = bounds || [[0, 0], [W, H]];
  const pad = Math.max(20, 0.08 * Math.max(x1 - x0, y1 - y0));
  x0 -= pad; y0 -= pad; x1 += pad; y1 += pad;
  const ar = W / H;
  let w = x1 - x0, h = y1 - y0;
  if (w / h < ar) { const nw = h * ar; x0 -= (nw - w) / 2; w = nw; } else { const nh = w / ar; y0 -= (nh - h) / 2; h = nh; }
  if (w > W) { x0 = 0; y0 = 0; w = W; h = H; }
  x0 = Math.max(Math.min(x0, W - w), 0); y0 = Math.max(Math.min(y0, H - h), 0);
  svg.attr('viewBox', `${x0.toFixed(1)} ${y0.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`);
  $('mapnote').textContent = (o.partial.size ? 'Lighter shading: provinces only partly held. ' : '') +
    `Borders follow modern provinces and districts, so they are approximate.`;
}

// ---------------------------------------------------------------- side panel
const ERAS = [[500, 'Ancient'], [1500, 'Medieval'], [1800, 'Early modern'], [1900, '19th century'], [1e9, '20th century']];
const eraOf = y => ERAS.find(([end]) => y < end)[1];
function renderFeatured() {
  let last = '';
  $('featured').innerHTML = presets.map(p => {
    const t = fromPreset(p), era = eraOf(p.year);
    const head = era !== last ? `<div class="era">${era}</div>` : '';
    last = era;
    return head + `<button data-id="${p.id}">${t.flag ? `<img class="mini" src="${esc(t.flag)}" alt="">` : '<span class="mini blank"></span>'}<span>${esc(p.title)}</span><span class="yr">${esc(p.when)}</span></button>`;
  }).join('');
  $('featured').onclick = e => { const b = e.target.closest('button'); if (b) location.hash = b.dataset.id; };
}
let index = [];
function buildSearch() {
  const seen = new Map();
  atlas.snapshots.forEach((s, si) => {
    if (s.key === 'cw1980') return;
    const c = new Map();
    for (const o of s.owners) if (o) c.set(o, (c.get(o) || 0) + 1);
    for (const [o, n] of c) {
      if (n < 2) continue;
      const key = N[o - 1].name + '|' + s.year;
      if (seen.has(key)) continue;
      seen.set(key, 1);
      index.push({ name: N[o - 1].name, low: N[o - 1].name.toLowerCase(), year: s.year, si, o, n });
    }
  });
  $('search').oninput = () => {
    const q = $('search').value.trim().toLowerCase();
    const box = $('results');
    if (q.length < 2) { box.hidden = true; return; }
    const hits = index.filter(x => x.low.includes(q))
      .sort((a, b) => (b.low.startsWith(q) - a.low.startsWith(q)) || a.name.localeCompare(b.name) || a.year - b.year).slice(0, 60);
    box.hidden = false;
    box.innerHTML = hits.length ? hits.map(x => `<button data-h="atlas/${atlas.snapshots[x.si].key}/${x.o}"><span>${esc(x.name)}</span><span class="yr">${esc(yearLabel(x.year))}</span></button>`).join('')
      : '<div class="empty">No state by that name in the atlas.</div>';
  };
  $('results').onclick = e => { const b = e.target.closest('button'); if (b) { location.hash = b.dataset.h; $('results').hidden = true; $('search').value = ''; } };
}
$('groups').onchange = e => {
  const k = e.target.dataset.k;
  if (k === undefined) return;
  cur.groups[+k].on = e.target.checked;
  render();
};
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  const m = /^atlas\/([^/]+)\/(\d+)$/.exec(h);
  if (m) {
    const si = atlas.snapshots.findIndex(s => s.key === m[1]);
    if (si >= 0 && N[+m[2] - 1]) { cur = fromAtlas(si, +m[2], true); render(); window.scrollTo(0, 0); return; }
  }
  const p = presets.find(x => x.id === h) || presets[0];
  cur = fromPreset(p);
  render();
  if (h) window.scrollTo(0, 0);
}

// ---------------------------------------------------------------- hover
document.addEventListener('mousemove', e => {
  const el = e.target.closest && e.target.closest('[data-tip]');
  const tip = $('tip');
  if (!el) { tip.hidden = true; return; }
  tip.textContent = el.dataset.tip;
  tip.hidden = false;
  const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8), y = Math.min(e.clientY + 14, innerHeight - tip.offsetHeight - 8);
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
});

init();

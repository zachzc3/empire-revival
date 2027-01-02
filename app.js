/* Empire Revival: add up what a past state's territory holds today, and held back then. */
'use strict';
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SERIES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)'];
const RELIGION = { chr: 'Christian', mus: 'Muslim', rel: 'No religion', hin: 'Hindu', bud: 'Buddhist', jew: 'Jewish', oth: 'Other religions' };

let topo, provObj, feats, P, atlas, stats, units, presets, flagIdx, N;
let cur = null;        // { title, when, desc, year, snap, groups: [{name, prov, plus, minus, on}], flag }
let landPath, borderPath;
// own shapes (tools/build_shapes.py): what each covers; the outlines load when a map needs them
let shapeIdx = { presets: {}, maps: {} };
const shaped = (cov, file, i) => ({ cov, file, i, prov: cov.p.filter(x => x[2] >= 0.5).map(x => x[0]), plus: [], minus: [] });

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

const CLEAN_COUNTRY = {
  ATF: 'French Southern Territories',
  FSM: 'Micronesia',
  IOT: 'British Indian Ocean Territory',
  NFK: 'Norfolk Island',
  PCN: 'Pitcairn Islands',
  SGS: 'South Georgia and the South Sandwich Islands',
  UMI: 'U.S. Minor Outlying Islands',
  WSB: 'Akrotiri Sovereign Base Area',
};
const SIDEBAR_NOTE = {
  roman: 'Augustus',
  rome117: 'Trajan',
  rome284: 'Diocletian',
  rome395: 'Two courts',
  rome476: 'Fall of West',
  byzantine: 'Anastasius',
  rome565: 'Justinian',
};

async function init() {
  const get = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json(); });
  try {
    [topo, atlas, stats, units, presets, flagIdx] = await Promise.all(
      ['data/provinces.topo.json', 'data/atlas.json', 'data/stats.json', 'data/units.json', 'data/presets.json', 'data/flags/index.json'].map(get));
  } catch (e) {
    $('discover').innerHTML = '<section><h1>Could not load the data</h1><p>Open this page through a web server (see the README); opening the file directly does not work.</p></section>';
    $('title').textContent = 'Could not load the data';
    $('desc').textContent = 'Open this page through a web server (see the README); opening the file directly does not work.';
    throw e;
  }
  for (const [k, c] of Object.entries(stats.countries)) {
    if (CLEAN_COUNTRY[k]) c.name = CLEAN_COUNTRY[k];
    else if (CLEAN_COUNTRY[c.code]) c.name = CLEAN_COUNTRY[c.code];
  }
  for (const [k, c] of Object.entries(stats.real || {})) {
    if (CLEAN_COUNTRY[k]) c.name = CLEAN_COUNTRY[k];
  }
  for (const p of presets) {
    if (/^\d+$/.test(p.when) && p.year < 1000) p.when = yearLabel(p.year);
  }
  trueKeys = new Set(await get('data/true/index.json').catch(() => []));
  shapeIdx = await get('data/shapes/index.json').catch(() => shapeIdx);
  provObj = topo.objects.provinces;
  fixWinding(topo, provObj);
  feats = topojson.feature(topo, provObj).features;
  P = provObj.geometries.map(g => g.properties);
  N = atlas.nations;
  [extras,continents] = await Promise.all(['data/extras.json','data/continents.json'].map(get));
  initAtlas();
  buildSearch();
  renderFeatured();
  window.addEventListener('hashchange', () => route());
  route();
}

// ---------------------------------------------------------------- territories
const dId = (lay, num) => `${lay}-${String(num).padStart(4, '0')}`;
// Britain's self-governing dominions, from the year each became one. The atlas lists most of them as states of their own.
const DOMINIONS = { 'Canada': 1867, 'Australia': 1901, 'New Zealand': 1907, 'Dominion of Newfoundland': 1907, 'South Africa': 1910, 'Union of South Africa': 1910 };
const isDominion = (name, year) => year >= DOMINIONS[name] && year < 1950;
// British possessions the atlas leaves without a parent on some maps
const BRITISH = new Set(['Canada', "Rupert's Land", 'British Guiana', 'Cape Colony', 'Natal', 'British East India Company']);
function fromAtlas(si, nation, deps) {
  const s = atlas.snapshots[si], name = N[nation - 1].name;
  const par = {};
  for (const k in s.parents) par[+k] = s.parents[k];
  const core = o => o === nation;
  const uk = name === 'United Kingdom';
  const dominion = o => uk && !!o && isDominion(N[o - 1].name, s.year);
  const missed = o => uk && s.year < 1910 && (par[o] ? par[o] === 'British East India Company' : BRITISH.has(N[o - 1].name));
  const dep = o => o && o !== nation && !dominion(o) && (par[o] === name || N[o - 1].name.endsWith(`(${name})`) || missed(o));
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
  const own = (shapeIdx.maps[s.key] || {})[nation];
  if (own) Object.assign(groups[0], shaped(own, 'map-' + s.key, nation));
  if (deps) {
    for (const g of [group('Colonies and dependencies', dep), group('Dominions', dominion)])
      if (g.prov.length || g.plus.length) { g.on = false; groups.push(g); }
  }
  const flag = s.flags && s.flags[nation] ? 'data/flags/' + s.flags[nation] : '';
  const gone = !own && !groups[0].prov.length && !groups[0].plus.length;
  return { title: name, when: yearLabel(s.year), year: s.year, snap: s.key, groups, flag, gone,
    desc: gone ? `${name} is not on the ${yearLabel(s.year)} map: its land was held by other states.`
      : `${name} as it stood on the ${yearLabel(s.year)} map of the Alt History Atlas${s.label ? ` (${s.label})` : ''}.${offDate(name, s.year)}` };
}
function fromPreset(p) {
  const s = p.snap && atlas.snapshots.find(x => x.key === p.snap);
  let flag = p.emblem || '';
  if (!flag && s && s.flags) {
    const n = p.groups[0].names[0], i = N.findIndex(x => x.name === n) + 1;
    if (i && s.flags[i]) flag = 'data/flags/' + s.flags[i];
  }
  const own = shapeIdx.presets[p.id];   // its first layer keeps the atlas's names, which the timeline follows
  const groups = own ? own.map((c, i) => ({ name: c.name, names: i ? [] : p.groups[0].names, ...shaped(c, p.id, i) })) : p.groups;
  return { id: p.id, title: p.title, when: p.when, year: p.year, snap: p.snap, desc: p.desc, flag, credit: p.credit,
    groups: groups.map((g, k) => ({ ...g, on: k === 0 || DEFAULT_ON.has(g.name) })) };
}

// ---------------------------------------------------------------- the sums
function compute(t) {
  const yi = stats.years.indexOf(t.year);
  const pieces = new Map(); // a3 -> people of ours in the territory
  const held = new Set(), partial = new Set();
  const got = new Map();   // province -> share of its area inside
  const cityIn = new Set(), capIn = new Set(), whole = new Set();
  let km2 = 0;
  const add = (a3, pop) => pieces.set(a3, (pieces.get(a3) || 0) + pop);
  for (const g of t.groups) {
    if (!g.on) continue;
    if (g.cov) {   // drawn from its own outline: count the exact share of every province
      for (const [i, pop, area] of g.cov.p) {
        const was = got.get(i) || 0, k = area ? Math.min(1, (1 - was) / area) : 0;
        add(P[i].a3, k * pop * (P[i].pop || 0)); km2 += k * area * units.km2[i];
        got.set(i, Math.min(1, was + area));
        if (got.get(i) >= 0.5) held.add(i);
      }
      g.cov.c.forEach(c => cityIn.add(c)); g.cov.k.forEach(c => capIn.add(c));
      continue;
    }
    for (const i of g.prov) if ((got.get(i) || 0) < 1) {
      const k = 1 - (got.get(i) || 0);
      held.add(i); got.set(i, 1); whole.add(i); add(P[i].a3, k * (P[i].pop || 0)); km2 += k * units.km2[i];
    }
    for (const d of g.minus) { const [pop, k, i] = units.districts[d]; add(P[i].a3, -pop); km2 -= k; }
    for (const d of g.plus) { const [pop, k, i] = units.districts[d]; add(P[i].a3, pop); km2 += k; if (!held.has(i)) partial.add(i); }
  }
  // where the real border cuts a district or province, count the part inside rather than all or nothing
  const T = t.snap && trueData[t.snap] && trueData[t.snap].adj ? trueData[t.snap] : null;
  if (T) {
    const done = new Set();
    for (const g of t.groups) {
      if (!g.on || g.cov) continue;
      for (const n of g.names) {
        const i = nIdx(n);
        if (!i || done.has(i) || !T.adj[i]) continue;
        done.add(i);
        for (const [u, d] of T.adj[i]) {
          if (typeof u === 'number') { add(P[u].a3, d * (P[u].pop || 0)); km2 += d * units.km2[u]; }
          else { const x = units.districts[u]; if (x) { add(P[x[2]].a3, d * x[0]); km2 += d * x[1]; } }
        }
      }
    }
  }
  const o = { km2, pop: 0, gdp: 0, ppp: 0, mil: 0, troops: 0, energy: 0, popThen: 0, gdpThen: 0, nukes: 0,
    rel: {}, life: 0, lifeW: 0, missing: { gdp: 0, mil: 0, troops: 0 }, countries: [], held, partial, got };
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
    o.countries.push({ gdp:p*(c.gdp||0), name: c.name, code: c.code, people, share: total ? p / total : 1 });
  }
  // merge Natural Earth parts of one country (e.g. Kazakhstan and Baikonur)
  const byCode = new Map();
  for (const x of o.countries) {
    const y = byCode.get(x.code);
    if (y) { y.gdp += x.gdp; y.people += x.people; y.share += x.share; } else byCode.set(x.code, { ...x });
  }
  o.countries = [...byCode.values()].sort((a, b) => b.people - a.people);
  o.life = o.lifeW ? o.life / o.lifeW : null;
  for (const [code, n] of Object.entries(stats.nukes)) if (capIn.has(code) || whole.has(units.capitals[code])) o.nukes += n;
  const W = stats.world;
  o.power = ['pop', 'ppp', 'mil', 'troops', 'energy'].reduce((s, k) => s + (k === 'pop' ? o.pop : o[k]) / W[k], 0) / 5;
  if (yi >= 0) { o.worldPopThen = stats.worldThen.pop[yi]; o.worldGdpThen = stats.worldThen.pop[yi] * stats.worldThen.gdppc[yi]; }
  o.cities = units.cities.filter((c, k) => cityIn.has(k) || whole.has(c[2])).slice(0, 12);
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
function creditHTML(t) {
  const cr = t.credit;
  if (!cr) return '';
  const by = cr.author && cr.author.length <= 40 && !/^(see|attribut|unknown|drawing|own work|this file|derivative)/i.test(cr.author) ? ' by ' + esc(cr.author) : '';
  return `Image: <a href="${esc(cr.page)}" target="_blank" rel="noopener">${esc(cr.file.replace(/\.(svg|png|jpe?g)$/i, ''))}</a>${by}, ${esc(cr.license)}, via Wikimedia Commons`;
}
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
let countriesExpanded = false;
let cmpCountriesExpanded = { a: false, b: false };
let lastCountries = [];
function countryBar(c, maxP) {
  return bar(c.name, c.people / maxP, fmtNum(c.people).replace(' million', 'M').replace(' billion', 'B'),
    `${fmtNum(c.people)} people · ${Math.min(100, Math.round(100 * c.share))}% of ${c.name}`);
}
function renderCountriesList(list, expanded, limit, btnAttr) {
  const shown = expanded ? list : list.slice(0, limit);
  const maxP = list[0] ? list[0].people : 1;
  const more = list.length > limit
    ? `<button type="button" class="more-btn" ${btnAttr}>${expanded ? 'Show fewer' : `Show all ${list.length} countries`}</button>`
    : '';
  return shown.map(c => countryBar(c, maxP)).join('') + more;
}
function render() {
  const t = cur;
  theme(t);
  document.title = `${t.title} (${t.when}) · Empire Revival`;
  $('title').textContent = t.title;
  $('when').textContent = t.when;
  $('desc').textContent = t.desc || '';
  $('flag').hidden = !t.flag;
  if (t.flag) { $('flag').src = t.flag; $('flag').alt = `Flag or emblem: ${t.title}`; }
  $('credit').innerHTML = creditHTML(t);
  $('groups').innerHTML = t.groups.length > 1 ? t.groups.map((g, k) =>
    `<label><input type="checkbox" data-k="${k}"${g.on ? ' checked' : ''}${k === 0 ? ' disabled' : ''}><span class="sw" style="background:${SERIES[k % 3]}"></span>${esc(g.name)}</label>`).join('') : '';
  const o = compute(t);
  const line = lineageFor(t);
  // while the timeline plays, hold one frame that fits every year so the map stays still; otherwise fit this year
  t.frame = line && tlTimer ? line.bounds : null;
  drawMap(t, o);
  renderTimeline(line, t);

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

  const isCustom = !t.year || (t.tok || '').startsWith('custom-');
  $('thenTitle').textContent = isCustom ? 'Back then' : `Back then, in ${t.when}`;
  $('then').innerHTML = o.popThen ? [
    tile('Population', fmtNum(o.popThen), share(o.popThen, o.worldPopThen).replace(' · ', '')),
    tile('GDP', '$' + fmtNum(o.gdpThen), '2011 int. $' + share(o.gdpThen, o.worldGdpThen)),
    tile('GDP per person', '$' + Math.round(o.gdpThen / o.popThen).toLocaleString(), `world: $${stats.worldThen.gdppc[stats.years.indexOf(t.year)].toLocaleString()}`),
    tile('Growth since', `×${(o.pop / o.popThen).toFixed(o.pop / o.popThen >= 10 ? 0 : 1)}`, 'people on the same land today'),
  ].join('') : `<p class="note">${isCustom ? 'Historical estimates are not available for custom country selections.' : 'No historical estimate for this year.'}</p>`;

  const rel = Object.entries(o.rel).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const relTotal = rel.reduce((s, [, v]) => s + v, 0) || 1;
  $('religion').innerHTML = rel.map(([k, v]) => bar(RELIGION[k] || k, v / relTotal, `${(100 * v / relTotal).toFixed(1)}%`, `${fmtNum(v)} people`)).join('');

  overview(t, o, rel, relTotal);
  lastCountries = o.countries;
  $('countries').innerHTML = renderCountriesList(o.countries, countriesExpanded, 12, 'data-act="more-countries"');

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
let lastO = null;
function drawMap(t, o) {
  lastO = o;
  const svg = d3.select('#map');
  setFrame(svg, unionBounds(drawTerritory(svg, t, k => SERIES[k % 3]), t.frame));
  decorateMap(svg, o, t);
  const precise = $('map').dataset.precise;
  $('mapnote').textContent = (t.gone ? `Not on the ${t.when} map. ` : '') + (LOOSE.has(t.title) ? 'This is the atlas\'s loose label for several states or peoples, not one country. ' : '') + (precise === 'own' && t.groups[0].cov.by === 'm'
    ? (t.tok === SONGHAI_1600 ? 'After Morocco took the empire in 1591 only Dendi, in the south, held out. ' : '')
      + 'The border datasets checked (Cliopatria and OpenHistoricalMap) have no reliable outline for this map, so this one is a rough estimate, put together by hand from modern provinces and districts.'
    : precise === 'own' && t.groups[0].cov.by === 'o'
    ? `Borders from OpenHistoricalMap${t.groups[0].cov.s ? ', based on ' + t.groups[0].cov.s : ''}, fitted to today's coastline.${t.groups[0].cov.y ? ` They show it around ${t.groups[0].cov.y}, the closest found to ${t.when}.` : ''} Before modern surveys every border is a best estimate. Where they cut a province, the figures count the part inside.`
    : precise === 'own' && t.groups[0].cov.by === 'x'
    ? 'Drawn from today\'s coastlines and borders, which match the land it held.'
    : precise === 'own' && t.id !== 'texas'
    ? (FROM_MODERN.has(t.id) ? 'Borders follow modern provinces and districts, chosen to match the borders of the time.'
      : 'Borders from Cliopatria (Seshat Global History Databank), fitted to today\'s coastline. ' + (t.groups[0].cov.y ? `It has none for ${t.when}, so these are from ${t.groups[0].cov.y}. ` : '') + 'Before modern surveys every border is a best estimate.')
      + ' Where they cut a province, the figures count the part inside.'
    : precise && t.snap === '1836'
    ? 'Borders composed for 1836 from the historical-basemaps of 1815 and 1871 and known changes, so they are approximate. Where they cut a district, the figures count the part inside.'
    : precise
    ? 'Borders as drawn in historical-basemaps, clipped to today\'s coastline. ' + (+t.snap < 1880 || t.snap === 'ad1' ? 'That source is coarse for this period, so treat them as rough. ' : '') + 'Where they cut a district, the figures count the part inside.'
    : MODERN_MAPS.has(t.snap) ? 'This map is built from today\'s countries and provinces, whose borders match the ones of the time, so the outline is the real one.'
    : (o.partial.size ? 'Where a border cuts through a province, its districts are drawn. ' : '') + 'Borders follow modern provinces and districts, so they are approximate.');
}
// a polygon whose rings run the wrong way covers the rest of the globe instead; turn such rings round
function unglobe(m) {
  const fix = rings => { if (rings.length && d3.geoArea({ type: 'Polygon', coordinates: [rings[0]] }) > 2 * Math.PI) rings.forEach(r => r.reverse()); };
  if (m.type === 'Polygon') fix(m.coordinates); else if (m.type === 'MultiPolygon') m.coordinates.forEach(fix);
  return m;
}
const unionBounds = (a, b) => (!a ? b || null : !b ? a : [[Math.min(a[0][0], b[0][0]), Math.min(a[0][1], b[0][1])], [Math.max(a[1][0], b[1][0]), Math.max(a[1][1], b[1][1])]]);
// district shapes (data/admin/<ISO>-3.topo.json), loaded the first time a border cuts through that country
const layers = {};
let distByProv = null;
function districtsOf(i) {
  if (!distByProv) {
    distByProv = new Map();
    for (const d in units.districts) { const p = units.districts[d][2]; if (!distByProv.has(p)) distByProv.set(p, []); distByProv.get(p).push(d); }
  }
  return distByProv.get(i) || [];
}
const layerOf = d => d.slice(0, d.lastIndexOf('-'));
function needLayer(lay) {
  if (layers[lay]) return layers[lay].t ? layers[lay] : null;
  layers[lay] = { loading: true };
  fetch(`data/admin/${lay}.topo.json`).then(r => { if (!r.ok) throw new Error(lay); return r.json(); }).then(t => {
    fixWinding(t, t.objects.u);
    layers[lay] = { t, byId: new Map(t.objects.u.geometries.map(g => [g.properties.id, g])) };
    clearTimeout(needLayer.timer);
    needLayer.timer = setTimeout(redrawMaps, 40);
  }).catch(() => { layers[lay] = { failed: true }; });
  return null;
}
function redrawMaps() { if (cmp) renderCompare(); else if (cur && lastO) drawMap(cur, lastO); }
// draws a territory's groups into an svg (adding the base map the first time); returns their bounds
function initProj() {
  if (!proj) {
    proj = d3.geoEqualEarth().fitWidth(W, { type: 'Sphere' });
    path = d3.geoPath(proj);
    H = Math.ceil(path.bounds({ type: 'Sphere' })[1][1]);
    landPath = path(topojson.merge(topo, provObj.geometries.filter(g => g.properties.a3 !== 'ATA')));
    borderPath = path(topojson.mesh(topo, provObj, (a, b) => a !== b && a.properties.a3 !== b.properties.a3));
  }
}
function drawTerritory(svg, t, color) {
  initProj();
  if (svg.select('.sea').empty()) {
    svg.append('path').attr('class', 'sea').attr('d', path({ type: 'Sphere' }));
    svg.append('path').attr('class', 'land').attr('d', landPath);
    svg.append('path').attr('class', 'borders').attr('d', borderPath);   // today's borders, under the territory
    svg.append('g').attr('class', 'groups');
  }
  const on = t.groups.filter(x => x.on);
  const g = svg.select('g.groups');
  const tok = t.tok || t.id || t.title;
  if (svg.node().drawnTok !== tok) {
    g.selectAll('*').remove();
    svg.node().drawnBounds = null;
    svg.node().dataset.precise = '';
    svg.node().drawnTok = tok;
  }
  // an outline still on its way: keep the current territory if unchanged, otherwise frame the new one cleanly while loading
  if (on.map(x => x.cov && needShape(x.file)).includes(null)) {
    if (svg.node().drawnBounds) return svg.node().drawnBounds;
    let pendingBounds = null;
    if (!provB) provB = [];
    for (const grp of on) {
      for (const i of grp.prov || []) {
        pendingBounds = unionBounds(pendingBounds, provB[i] || (provB[i] = path.bounds(feats[i])));
      }
    }
    return pendingBounds;
  }
  g.selectAll('*').remove();
  let bounds = null;
  const seen = new Set();
  const grow = b => { bounds = unionBounds(bounds, b); };
  const T = t.snap && on.some(x => !x.cov) ? needTrue(t.snap) : null;
  let anyTrue = false;
  t.groups.forEach((grp0, k) => {
    if (!grp0.on) return;
    let grp = grp0;
    const S = grp0.cov && needShape(grp0.file);
    if (S && S.geo.has(grp0.i)) {
      const m = unglobe(topojson.feature(S.t, S.geo.get(grp0.i)).geometry);
      g.append('path').attr('class', 'held' + (k ? ' extra' : '')).attr('fill', color(k)).attr('stroke', color(k)).attr('d', path(m)).attr('data-tip', grp0.name);
      grow(path.bounds(m));
      return;
    }
    // the real historical shape, where the source has one; the mosaic below covers the rest
    if (T) {
      const ids = new Set(grp0.names.map(nIdx).filter(i => i && T.geo.has(i)));
      if (ids.size) {
        const m = unglobe(topojson.merge(T.t, [...ids].map(i => T.geo.get(i))));
        g.append('path').attr('class', 'held' + (k ? ' extra' : '')).attr('fill', color(k)).attr('stroke', color(k)).attr('d', path(m))
          .attr('data-tip', `${grp0.name}: real border, clipped to today's coastline`);
        grow(path.bounds(m));
        anyTrue = true;
        const s = atlas.snapshots.find(x => x.key === t.snap), det = detailOf(s);
        grp = { ...grp0, prov: grp0.prov.filter(i => !ids.has(s.owners[i])),
          plus: grp0.plus.filter(d => !ids.has(det.get(d))), minus: grp0.minus };
      }
    }
    // provinces a border cuts through are drawn district by district once their layer has loaded
    const provSet = new Set(grp.prov), plusSet = new Set(grp.plus), minusSet = new Set(grp.minus);
    const exact = new Map();   // layer -> district geometries
    const exactProv = new Set();
    for (const i of new Set([...grp.plus, ...grp.minus].map(d => units.districts[d][2]))) {
      if (seen.has(i)) continue;
      const ds = districtsOf(i);
      const L = ds.length && needLayer(layerOf(ds[0]));
      if (!L) continue;
      exactProv.add(i);
      for (const d of ds) {
        if (!(provSet.has(i) ? !minusSet.has(d) : plusSet.has(d))) continue;
        const geo = L.byId.get(d);
        if (!geo) continue;
        const lay = layerOf(d);
        if (!exact.has(lay)) exact.set(lay, []);
        exact.get(lay).push(geo);
      }
    }
    for (const [lay, geos] of exact) {
      const m = unglobe(topojson.merge(layers[lay].t, geos));
      g.append('path').attr('class', 'held' + (k ? ' extra' : '')).attr('fill', color(k)).attr('stroke', color(k)).attr('d', path(m))
        .attr('data-tip', `${grp.name}: ${geos.length} districts`);
      grow(path.bounds(m));
    }
    exactProv.forEach(i => seen.add(i));
    const geoms = grp.prov.filter(i => !seen.has(i)).map(i => { seen.add(i); return provObj.geometries[i]; });
    if (geoms.length) {
      const m = unglobe(topojson.merge(topo, geoms));
      g.append('path').attr('class', 'held' + (k ? ' extra' : '')).attr('fill', color(k)).attr('stroke', color(k)).attr('d', path(m))
        .attr('data-tip', `${grp.name}: ${geoms.length} provinces`);
      grow(path.bounds(m));
    }
    const parts = [...new Set(grp.plus.map(d => units.districts[d][2]))].filter(i => !seen.has(i));
    if (parts.length) g.append('path').attr('class', 'held partial').attr('fill', color(k)).attr('stroke', color(k))
      .attr('d', path(unglobe(topojson.merge(topo, parts.map(i => provObj.geometries[i])))))
      .attr('data-tip', `${grp.name}: part of ${parts.length} provinces`);
  });
  svg.node().dataset.precise = on[0] && on[0].cov ? 'own' : anyTrue ? '1' : '';
  svg.node().drawnBounds = bounds;
  return bounds;
}
// ---- real historical shapes and the corrections they bring (data/true/<map>.json, from tools/build_true.py)
const trueData = {};
// maps made of whole present-day countries and provinces: their borders are the real ones already
const MODERN_MAPS = new Set(['1980', 'cw1980', '1989', '2000', 'now']);
let trueKeys = new Set();   // maps that have precise borders (data/true/index.json)
const hasTrue = key => trueKeys.has(key);
function needTrue(key) {
  if (!hasTrue(key)) return null;
  const d = trueData[key];
  if (d) return d.t ? d : null;
  trueData[key] = { loading: true };
  fetch(`data/true/${key}.json`).then(r => { if (!r.ok) throw new Error(key); return r.json(); }).then(j => {
    fixWinding(j.t, j.t.objects.s);   // a ring wound the wrong way would fill the whole globe
    const geo = new Map(j.t.objects.s.geometries.map(g => [g.properties.i, g]));
    trueData[key] = { t: j.t, geo, adj: j.adj };
    rerenderAll();
  }).catch(() => { trueData[key] = { failed: true }; });
  return null;
}
function rerenderAll() { if (cmp) renderCompare(); else if (cur) { const y = scrollY; render(); scrollTo(0, y); } }
// ---- the featured empires' own outlines (data/shapes/, from tools/build_shapes.py)
const shapeData = {};
function needShape(file) {   // { t, geo }, null while loading, false if it cannot be had (the provinces are drawn instead)
  const d = shapeData[file];
  if (d) return d.t ? d : d.failed ? false : null;
  shapeData[file] = { loading: true };
  fetch(`data/shapes/${file}.json`).then(r => { if (!r.ok) throw new Error(file); return r.json(); }).then(j => {
    fixWinding(j, j.objects.s);
    shapeData[file] = { t: j, geo: new Map(j.objects.s.geometries.map(g => [g.properties.i, g])) };
  }).catch(() => { shapeData[file] = { failed: true }; }).then(redrawMaps);
  return null;
}
// states the atlas shows before they existed or after they fell: [first map, last map, what a visitor should know]
const OFF_DATE = {
  'Ahmadnagar': [[1648, 1648, 'the Mughals had already annexed it in 1636']],
  'Arakan': [[1800, 1815, 'Burma had already conquered it in 1785']],
  'Austrian Netherlands': [[1800, 1800, 'France had already annexed it in 1795']],
  'Benin': [[1900, 1900, 'Britain had already conquered it in 1897']],
  'Bulgar Khanate': [[1066, 1066, 'the First Bulgarian Empire had already fallen to Byzantium in 1018']],
  'Ceylon (Dutch)': [[1800, 1800, 'Britain had already taken it in 1796']],
  'Dahomey': [[1900, 1900, 'France had already conquered it by 1894']],
  'Dutch Brazil': [[1700, 1700, 'Portugal had already retaken it in 1654']],
  'Dutch Formosa': [[1700, 1700, 'the Dutch had already lost it in 1662, and Qing China took it in 1683']],
  'First Samori Empire': [[1900, 1900, 'France had already ended it by capturing Samori in 1898']],
  'Franche-Comté': [[1700, 1700, 'it had already passed from Spain to France in 1678']],
  'Funj': [[1492, 1500, 'the sultanate was founded only in 1504']],
  'Golconda': [[1783, 1783, 'the Mughals had already conquered it in 1687']],
  'Golkonda': [[1492, 1500, 'it broke away as a sultanate only in 1518']],
  'Harer (Egypt)': [[1861, 1870, 'Egypt took it only in 1875'], [1900, 1900, 'Egypt had already left by 1885, and Ethiopia took it in 1887']],
  'Hong Kong': [[1648, 1836, 'it was part of China, and became a territory of its own only under Britain in 1841']],
  'Huari Empire': [[1066, 1066, 'it had already faded by about 1000']],
  'Imerina': [[1900, 1900, 'France had already abolished the monarchy in 1897']],
  'Jin Empire': [[500, 500, 'it had already fallen in 420']],
  'Kingdom of Hawaii': [[1900, 1900, 'the monarchy had already been overthrown in 1893, and the United States annexed the islands in 1898']],
  'Kingdom of Sukhotai': [[1066, 1066, 'it was founded only in 1238']],
  'Kong': [[1900, 1900, 'Samori had already destroyed it by 1898']],
  'Lunda': [[1530, 1600, 'the kingdom took shape only in the mid-1600s']],
  'Luxembourg': [[1800, 1800, 'France had already annexed it in 1795']],
  'Malacca': [[1530, 1600, 'the sultanate had already fallen to Portugal in 1511']],
  'Merina Kingdom': [[1066, 1492, 'it was founded only around 1540']],
  'Mirambo Unyanyembe Ukimbu': [[1900, 1900, 'Mirambo died in 1884 and his state had already broken up']],
  'Ndebele': [[1900, 1900, 'the British South Africa Company had already conquered it in 1893-94']],
  'New Amsterdam': [[1700, 1700, 'England had already taken it in 1664']],
  'Opobo': [[1861, 1861, 'it was founded only in 1870']],
  'Post-Ming Warlords': [[1700, 1700, 'Qing China had already defeated the last of them in 1681']],
  'Quebec': [[1800, 1800, 'it had already been split into Upper and Lower Canada in 1791']],
  'Rabih az-Zubayr': [[1861, 1878, 'he began his own conquests only in 1879']],
  'Second Samori Empire': [[1900, 1900, 'France had already ended it by capturing Samori in 1898']],
  'Tukular Caliphate': [[1900, 1900, 'France had already conquered it by 1893']],
  'Vallabhi': [[800, 800, 'the kingdom had already fallen by about 780']],
  'Vijayanagara': [[1648, 1648, 'it had already collapsed in 1646']],
  'Wadai': [[1530, 1600, 'the sultanate took shape only in the 1600s']],
  'Wari': [[1492, 1492, 'the Wari state had already ended by about 1000']],
  'Wassoulou Empire': [[1861, 1870, 'Samori founded it only in 1878']],
  'Yeke': [[1900, 1900, 'it had already lost its independence when its king, Msiri, was killed in 1891']],
  'Zulu': [[1783, 1815, 'it was still a small chiefdom, and became a kingdom under Shaka only in 1816']],
};
function offDate(name, year) {
  const hit = (OFF_DATE[name] || []).find(r => r[0] <= year && year <= r[1]);
  return hit ? ` The atlas's date is off here: ${hit[2]}.` : '';
}
const LOOSE = new Set(['Hindu kingdoms', 'Hindu states', 'minor Hindu kingdoms', 'minor Hindu and Buddhist states', 'Malaysian Islamic states', 'Islamic states', 'Islamic and Hindu states', 'Islamic city-states',
  'Mesoamerican city-states and chiefdoms', 'Andean states and chiefdoms', 'Aymara kingdoms', 'Rajput Clans and Small States', 'Rift Valley States', 'Somalia', 'Malay', 'Malaya', 'Arabia', 'Turan', 'central Asian khanates',
  'Celtic kingdoms', 'Hausa States', 'Mossi States', 'Burmese kingdoms', 'Shan states', 'Laotian states', 'Mongols', 'Mahratta states', 'Kushan Principalities', 'Sinhalese kingdoms', 'Africa', 'Akan', 'Madagascar']);
const SONGHAI_1600 = 'atlas.1600.383';
const FROM_MODERN = new Set(['napoleon', 'mexico1822', 'hre', 'prussia']);   // built mostly from modern provinces and districts
const detailCache = new Map();
function detailOf(s) {
  if (!detailCache.has(s.key)) {
    const m = new Map();
    for (const [lay, arr] of Object.entries(s.detail || {})) for (let k = 0; k < arr.length; k += 2) m.set(dId(lay, arr[k]), arr[k + 1]);
    detailCache.set(s.key, m);
  }
  return detailCache.get(s.key);
}
let nameIdxMap = null;
const nIdx = name => { if (!nameIdxMap) nameIdxMap = new Map(N.map((n, i) => [n.name, i + 1])); return nameIdxMap.get(name) || 0; };
// frames the territory, keeping the map's shape; minW widens the frame (one scale for two maps). Returns the frame width.
function setFrame(svg, bounds, minW = 0) {
  let [[x0, y0], [x1, y1]] = bounds || [[0, 0], [W, H]];
  const pad = Math.max(20, 0.08 * Math.max(x1 - x0, y1 - y0));
  x0 -= pad; y0 -= pad; x1 += pad; y1 += pad;
  const ar = W / H;
  let w = x1 - x0, h = y1 - y0;
  if (w / h < ar) { const nw = h * ar; x0 -= (nw - w) / 2; w = nw; } else { const nh = w / ar; y0 -= (nh - h) / 2; h = nh; }
  if (w < minW) { const nh = minW / ar; x0 -= (minW - w) / 2; y0 -= (nh - h) / 2; w = minW; h = nh; }
  if (w > W) { x0 = 0; y0 = 0; w = W; h = H; }
  x0 = Math.max(Math.min(x0, W - w), 0); y0 = Math.max(Math.min(y0, H - h), 0);
  svg.attr('viewBox', `${x0.toFixed(1)} ${y0.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`);
  return w;
}

// ---------------------------------------------------------------- side panel
const ERAS = [[500, 'Ancient'], [1500, 'Medieval'], [1800, 'Early modern'], [1900, '19th century'], [1e9, '20th century']];
const eraOf = y => ERAS.find(([end]) => y < end)[1];
function setFeatOpen(open) {
  const side = document.querySelector('.side');
  if (side) side.classList.toggle('open', open);
  const btn = $('featToggle');
  if (btn) btn.setAttribute('aria-expanded', String(open));
  const hint = $('featToggleHint');
  if (hint) hint.textContent = open ? 'Hide' : `Show (${presets.length})`;
}
function renderFeatured() {
  let last = '';
  $('featured').innerHTML = presets.map(p => {
    const t = fromPreset(p), era = eraOf(p.year);
    const head = era !== last ? `<div class="era">${era}</div>` : '';
    last = era;
    const note = SIDEBAR_NOTE[p.id] || '';
    return head + `<button data-id="${p.id}">${t.flag ? `<img class="mini" src="${esc(t.flag)}" alt="">` : '<span class="mini blank"></span>'}<span class="feat-name"><span>${esc(p.title)}</span>${note ? `<small class="feat-sub">${esc(note)}</small>` : ''}</span><span class="yr">${esc(p.when)}</span></button>`;
  }).join('');
  if ($('featToggleHint')) $('featToggleHint').textContent = `Show (${presets.length})`;
  $('featToggle').onclick = () => openSearch(false);   // phones: the whole list in a sheet
  $('featured').onclick = e => {
    const b = e.target.closest('button');
    if (!b) return;
    if (window.matchMedia('(max-width: 860px)').matches) setFeatOpen(false);
    if (cmp) pick(b.dataset.id); else location.hash = b.dataset.id;
  };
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
    box.innerHTML = hits.length ? hits.map(x => `<button data-h="${x.id || `atlas/${atlas.snapshots[x.si].key}/${x.o}`}"><span>${esc(x.name)}</span><span class="yr">${esc(yearLabel(x.year))}</span></button>`).join('')
      : '<div class="empty">No state by that name in the atlas.</div>';
  };
  $('results').onclick = e => {
    const b = e.target.closest('button');
    if (!b) return;
    if (cmp) pick(b.dataset.h.replace(/\//g, '.')); else location.hash = b.dataset.h;
    $('results').hidden = true; $('search').value = '';
  };
}
$('countries').addEventListener('click', e => {
  if (!e.target.closest('[data-act="more-countries"]')) return;
  countriesExpanded = !countriesExpanded;
  $('countries').innerHTML = renderCountriesList(lastCountries, countriesExpanded, 12, 'data-act="more-countries"');
});
$('groups').onchange = e => {
  const k = e.target.dataset.k;
  if (k === undefined) return;
  cur.groups[+k].on = e.target.checked;
  render();
};
// a token names a territory in a link: a featured id, or atlas.<map key>.<nation number>
function fromToken(tok) {
  const m = /^atlas\.([^.]+)\.(\d+)$/.exec(tok || '');
  if (m) {
    const si = atlas.snapshots.findIndex(s => s.key === m[1]);
    if (si < 0 || !N[+m[2] - 1]) return null;
    return { ...fromAtlas(si, +m[2], true), tok };
  }
  if (tok.startsWith("custom-")) return customState(tok);
  const p = presets.find(x => x.id === tok);
  return p ? { ...fromPreset(p), tok: p.id } : null;
}
function route(stay) {
  const h = location.hash.slice(1).split('?')[0];
  if (!stay) selectedTab='Overview';
  if (!stay && tlTimer) stopPlay();
  if (showPage(h)) return;
  const c = /^compare\/([^/]*)\/?([^/]*)$/.exec(h);
  $('main').hidden = !!c; $('cmp').hidden = !c;
  if (c) {
    const keep = tok => (cmp && cmp.a && cmp.a.tok === tok ? cmp.a : cmp && cmp.b && cmp.b.tok === tok ? cmp.b : fromToken(tok));
    const A = keep(c[1]), B = keep(c[2]);
    cmp = { a: A, b: B, slot: cmp && cmp.slot && (cmp.slot === 'a' || !A) ? (A ? cmp.slot : 'a') : (A ? 'b' : 'a') };
    if (!A && B) cmp.slot = 'a';
    restoreGroups([A,B]);
    renderCompare();
    window.scrollTo(0, 0);
    return;
  }
  cmp = null;
  const m = /^atlas\/([^/]+)\/(\d+)$/.exec(h);
  const next = (m && fromToken(`atlas.${m[1]}.${m[2]}`)) || fromToken(h) || fromToken(presets[0].id);
  if (!cur || next.tok !== cur.tok) countriesExpanded = false;
  cur = next;
  restoreGroups([cur]);
  render();
  if (h && !stay) window.scrollTo(0, 0);
}
$('cmpBtn').onclick = () => { location.hash = `compare/${cur.tok}/`; };

// ---------------------------------------------------------------- timeline
// States that renamed or changed form are followed as one line; each map shows the name it had then.
const LINEAGES = [
  ['Roman Empire', 'Eastern Roman Empire', 'Byzantine Empire'],
  ['Ottoman Empire', 'Ottoman Sultanate', 'Republic of Turkey', 'Turkey'],
  ['Kievan Rus', 'Grand Duchy of Moscow', 'Tsardom of Muscovy', 'Russian Empire', 'USSR', 'Soviet Union', 'Russia'],
  ['Tang Empire', 'Song Empire', 'Ming Empire', 'Ming Chinese Empire', 'Manchu Empire', 'Qing Empire', 'China', "People's Republic of China"],
  ['Poland', 'Poland-Lithuania', 'Polish–Lithuanian Commonwealth'],
  ['England', 'England and Ireland', 'United Kingdom'],
  ['Kingdom of France', 'France'],
  ['Castile', 'Castille', 'Spain', 'Spanish Habsburg'],
  ['Austrian Empire', 'Austria-Hungary', 'Austria'],
  ['Prussia', 'North German Confederation', 'German Empire', 'Germany', 'West Germany'],
  ['Swedes and Goths', 'Sweden', 'Sweden–Norway'],
  ['Denmark', 'Denmark-Norway'],
  ['Dutch Republic', 'Netherlands'],
  ['Safavid Empire', 'Persia', 'Iran'],
  ['Hungary', 'Imperial Hungary'],
  ['Portuguese Brazil', 'Viceroyalty of Brazil', 'Empire of Brazil', 'Kingdom of Brazil', 'Brazil'],
  ['Viceroyalty of New Spain', 'Mexico'],
  ['Viceroyalty of New Granada', 'Republic of New Granada', 'Colombia'],
  ['Japan', 'Imperial Japan (Fujiwara)', 'Shogun Japan (Kamakura)', 'Japan (Warring States)', 'Imperial Japan', 'Empire of Japan'],
  ['Mongols', 'Great Khanate', 'Mongolia'],
  ['Golden Horde', 'Khanate of the Golden Horde'],
  ['Kanem', 'Kanem-Bornu'],
  ['Kingdom of Sardinia', 'Italy'],
];
// featured empires built from modern provinces follow the atlas state they grew from
// extra groups a featured empire's own description counts in, so they start switched on
const DEFAULT_ON = new Set(['Thirteen Colonies', 'Dominions']);
const PRESET_LINE = { grancolombia: 'Colombia', prussia: 'Prussia', mexico1822: 'Mexico', napoleon: 'France' };
let nameIdx = null;
const lineCache = new Map();
let provB = null;
function lineageFor(t) {
  if (!nameIdx) nameIdx = new Map(N.map((n, i) => [n.name, i + 1]));
  let name = null;
  const m = /^atlas\.([^.]+)\.(\d+)$/.exec(t.tok || '');
  if (m) name = N[+m[2] - 1].name;
  else if (PRESET_LINE[t.id]) name = PRESET_LINE[t.id];
  else if (t.snap) {   // the biggest of the featured view's states on its map
    const s = atlas.snapshots.find(x => x.key === t.snap), ids = new Set(t.groups[0].names.map(n => nameIdx.get(n)));
    const c = new Map();
    for (const o of s.owners) if (ids.has(o)) c.set(o, (c.get(o) || 0) + 1);
    let best = 0;
    for (const [o, n] of c) if (n > best) { best = n; name = N[o - 1].name; }
  }
  if (t.coverage || extras.rome.some(r => r.id === t.id)) name = 'Roman Empire';
  if (!name) return null;
  const names = LINEAGES.find(l => l.includes(name)) || [name];
  const key = names.join('|');
  if (lineCache.has(key)) return lineCache.get(key);
  const ids = new Set(names.map(n => nameIdx.get(n)).filter(Boolean));
  const snaps = atlas.snapshots.map((s, si) => ({ s, si })).filter(x => x.s.key !== 'cw1980');
  const pts = snaps.map(({ s, si }) => {
    const c = new Map();
    for (const o of s.owners) if (ids.has(o)) c.set(o, (c.get(o) || 0) + 1);
    let o = 0, best = 0;
    for (const [x, n] of c) if (n > best) { best = n; o = x; }
    return { si, key: s.key, year: s.year, o };
  });
  const first = pts.findIndex(p => p.o), last = pts.length - 1 - [...pts].reverse().findIndex(p => p.o);
  if (first < 0 || last - first < 1) { lineCache.set(key, null); return null; }
  const span = pts.slice(first, last + 1);
  let ref = span[0].o;
  if (!provB) provB = [];
  initProj();
  let bounds = null;
  for (const p of span) {
    if (p.o) {
      ref = p.o;
      const t2 = fromAtlas(p.si, p.o, false), o2 = compute(t2);
      Object.assign(p, { name: N[p.o - 1].name, km2: o2.km2, pop: o2.pop, popThen: o2.popThen });
      const own = atlas.snapshots[p.si].owners;
      for (let i = 0; i < own.length; i++) if (own[i] === p.o) bounds = unionBounds(bounds, provB[i] || (provB[i] = path.bounds(feats[i])));
      for (const i of t2.groups[0].prov) bounds = unionBounds(bounds, provB[i] || (provB[i] = path.bounds(feats[i])));
    } else Object.assign(p, { name: null, km2: 0, pop: 0, popThen: 0 });
    p.ref = ref;
  }
  if (names.includes('Roman Empire')) {
    for (const r of extras.rome) {
      const t2 = fromToken(r.id), o2 = compute(t2);
      span.push({ key:r.id, tok:r.id, year:r.year, o:true, name:r.title, km2:o2.km2, pop:o2.pop, popThen:null });
      for (const i of t2.groups[0].prov) bounds = unionBounds(bounds, path.bounds(feats[i]));
    }
    span.sort((a,b) => a.year-b.year);
  }
  const line = { key, names, pts: span, bounds };
  lineCache.set(key, line);
  return line;
}
let tlMetric = 'km2', tlTimer = null;
const TL_METRIC = { km2: ['Land', v => fmtNum(v, ' km²')], popThen: ['People then', fmtNum], pop: ['People today', v => fmtNum(v)] };
function tlIndex(line, t) {
  const m = /^atlas\.([^.]+)\./.exec(t.tok || '');
  if (m) { const i = line.pts.findIndex(p => p.key === m[1]); if (i >= 0) return i; }   // a map outside its span: the nearest one
  if (t.snap) { const i = line.pts.findIndex(p => p.key === t.snap); if (i >= 0) return i; }
  let best = 0;   // built from modern provinces: the nearest map in time
  line.pts.forEach((p, i) => { if (Math.abs(p.year - t.year) < Math.abs(line.pts[best].year - t.year)) best = i; });
  return best;
}
function renderTimeline(line, t) {
  $('timeline').hidden = !line;
  if (!line) { stopPlay(); return; }
  const pts = line.pts, at = tlIndex(line, t);
  const featured = !(t.tok || '').startsWith('atlas.');
  const present = pts.filter(p => p.o).length;
  $('tlSpan').textContent = `${present} maps, ${yearLabel(pts[0].year)} to ${yearLabel(pts[pts.length - 1].year)}` +
    (line.names.length > 1 ? ` · followed through ${line.names.filter(n => pts.some(p => p.name === n)).length} names` : '') + (tlMetric==='popThen' && pts.some(q=>q.popThen==null) ? ' · Gaps indicate missing estimates' : '');
  const sl = $('tlSlider');
  sl.max = pts.length - 1; sl.value = at;
  const p = pts[at];
  $('tlNow').innerHTML = featured ? `<b>Featured view</b> · ${esc(t.when)}` :
    `<b>${esc(yearLabel(p.year))}</b> · ${p.o ? esc(p.name) : 'not on the map'}`;
  document.querySelectorAll('#tlMetric button').forEach(b => b.classList.toggle('on', b.dataset.m === tlMetric));
  // chart: one series, evenly spaced like the slider's steps
  const svg = d3.select('#tlChart'), Wc = 960, Hc = 160, ml = 68, mr = 36, mt = 22, mb = 24;
  svg.attr('viewBox', `0 0 ${Wc} ${Hc}`).selectAll('*').remove();
  const vals = pts.map(q => q[tlMetric]), max = d3.max(vals) || 1;
  const x = i => ml + (pts.length === 1 ? 0 : i * (Wc - ml - mr) / (pts.length - 1));
  const y = d3.scaleLinear().domain([0, max]).nice(3).range([Hc - mb, mt]);
  svg.append('text').attr('class', 'ax').attr('x', ml - 8).attr('y', 12).attr('text-anchor', 'end').text(tlMetric === 'km2' ? 'km²' : 'people');
  y.ticks(3).forEach(v => {
    svg.append('line').attr('class', 'grid').attr('x1', ml).attr('x2', Wc - mr).attr('y1', y(v)).attr('y2', y(v));
    svg.append('text').attr('class', 'ax').attr('x', ml - 8).attr('y', y(v) + 4).attr('text-anchor', 'end').text(v ? fmtNum(v).replace(' million', 'M').replace(' billion', 'B') : '0');
  });
  const step = Math.ceil(pts.length / (innerWidth<600?4:8));
  pts.forEach((q, i) => { if ((i % step === 0 && i <= pts.length-1-step) || i === pts.length - 1) svg.append('text').attr('class', 'ax').attr('x', x(i)).attr('y', Hc - 6).attr('text-anchor', 'middle').text(yearLabel(q.year)); });
  svg.append('path').attr('class', 'tl-area').attr('d', d3.area().defined(v=>v!=null).x((d, i) => x(i)).y0(y(0)).y1(d => y(d))(vals));
  svg.append('path').attr('class', 'tl-line').attr('d', d3.line().defined(v=>v!=null).x((d, i) => x(i)).y(d => y(d))(vals));
  svg.append('line').attr('class', 'tl-now').attr('x1', x(at)).attr('x2', x(at)).attr('y1', mt).attr('y2', Hc - mb);
  pts.forEach((q, i) => {
    if(vals[i]!=null) svg.append('circle').attr('class', 'tl-dot' + (i === at ? ' cur' : '') + (q.o ? '' : ' gone')).attr('cx', x(i)).attr('cy', y(vals[i])).attr('r', i === at ? 6 : 4);
    const w = (Wc - ml - mr) / Math.max(1, pts.length - 1);
    svg.append('rect').attr('class', 'hit').attr('x', x(i) - w / 2).attr('y', 0).attr('width', w).attr('height', Hc).attr('data-i', i)
      .attr('data-tip', `${yearLabel(q.year)} · ${q.o ? q.name + ': ' + (vals[i]==null ? 'unavailable' : TL_METRIC[tlMetric][1](vals[i])) : 'not on the map'}`);
  });
}
function tlGo(i) {
  const line = lineageFor(cur);
  if (!line) return;
  const p = line.pts[Math.max(0, Math.min(line.pts.length - 1, i))];
  history.replaceState(null, '', p.tok ? "#"+p.tok : `#atlas/${p.key}/${p.o || p.ref}`);
  route(true);
}
function stopPlay() { clearInterval(tlTimer); tlTimer = null; $('tlPlay').textContent = '▶ Play'; }
$('tlSlider').oninput = e => { stopPlay(); tlGo(+e.target.value); };
$('tlChart').onclick = e => { const r = e.target.closest('.hit'); if (r) { stopPlay(); tlGo(+r.dataset.i); } };
$('tlMetric').onclick = e => { const b = e.target.closest('button'); if (b) { tlMetric = b.dataset.m; renderTimeline(lineageFor(cur), cur); } };
$('tlPlay').onclick = () => {
  if (tlTimer) return stopPlay();
  const line = lineageFor(cur);
  if (!line) return;
  let i = +$('tlSlider').value;
  if (i >= line.pts.length - 1) i = -1;
  $('tlPlay').textContent = '❚❚ Pause';
  tlTimer = setInterval(() => { if (i >= line.pts.length - 1) return stopPlay(); tlGo(++i); }, 1200);
  tlGo(++i);
};

// ---------------------------------------------------------------- compare
let cmp = null;   // { a, b, slot }: two territories (or null) and which side the list fills next
const SIDE = { a: 'var(--series-1)', b: 'var(--series-2)' };
const cmpHash = () => `compare/${cmp.a ? cmp.a.tok : ''}/${cmp.b ? cmp.b.tok : ''}`;
function pick(tok) {
  const t = fromToken(tok);
  if (!t) return;
  cmp[cmp.slot] = t;
  cmpCountriesExpanded[cmp.slot] = false;
  if (!cmp.a) cmp.slot = 'a'; else if (!cmp.b) cmp.slot = 'b';
  location.hash = cmpHash();
}
function presetOptions() {
  let html = '', era = '';
  for (const p of presets) {
    const e = eraOf(p.year);
    if (e !== era) { html += (era ? '</optgroup>' : '') + `<optgroup label="${e}">`; era = e; }
    html += `<option value="${p.id}">${esc(p.title)} (${esc(p.when)})</option>`;
  }
  return html + '</optgroup>';
}
function cmpCard(t, side) {
  const active = cmp.slot === side ? ' active' : '';
  const choose = `<select class="cselect" data-side="${side}" aria-label="Choose a featured empire"><option value="">${t ? 'Swap for a featured empire…' : 'Choose a featured empire…'}</option>${presetOptions()}</select>`;
  if (!t) return `<div class="ccard empty${active}" data-side="${side}" style="--side:${SIDE[side]}">
    <p><b>Pick a ${side === 'a' ? 'first' : 'second'} empire</b></p>
    <p class="note"><span class="cpick-desktop">Click one in the empire list, search for any state, or choose here:</span><span class="cpick-mobile">Choose a featured empire below, or <button class="linkish" data-act="search-slot">search any state</button>:</span></p>${choose}</div>`;
  const groups = `<div class="groups">${t.groups.length > 1 ? t.groups.map((g, k) =>
    `<label><input type="checkbox" data-side="${side}" data-k="${k}"${g.on ? ' checked' : ''}${k === 0 ? ' disabled' : ''}><span class="sw" style="background:${SIDE[side]};opacity:${k ? .55 : 1}"></span>${esc(g.name)}</label>`).join('') : ''}</div>`;
  return `<div class="ccard${active}" data-side="${side}" style="--side:${SIDE[side]}">
    <div class="hero-head">${t.flag ? `<img class="flag" src="${esc(t.flag)}" alt="Flag or emblem: ${esc(t.title)}">` : ''}
      <div><h2>${esc(t.title)}</h2><p class="when">${esc(t.when)}</p></div></div>
    ${groups}
    <svg class="cmap" role="img" aria-label="Map of ${esc(t.title)}"></svg>
    <div class="cfoot">${choose}<a href="#${t.tok.startsWith('atlas.') ? t.tok.replace(/\./g, '/') : t.tok}">Full page →</a></div>
    <div class="ccard-meta">
      <p class="cpick"><span class="cpick-desktop">${active ? 'Picks from the empire list fill this side' : '<button class="linkish" data-act="slot">Fill this side from the list</button>'}</span><span class="cpick-mobile"><button class="linkish" data-act="search-slot">Search any state in the atlas…</button></span></p>
      <p class="credit">${creditHTML(t)}</p>
    </div>
  </div>`;
}
function renderCompare() {
  const { a, b } = cmp;
  document.title = `${a ? a.title : '…'} vs ${b ? b.title : '…'} · Empire Revival`;
  const oa = a && compute(a), ob = b && compute(b);
  let html = `<div class="cbar"><h1>Compare</h1>
    <button class="btn" data-act="swap"${a && b ? '' : ' disabled'}>⇄ Swap sides</button>
    <button class="btn" data-act="close">Close</button></div>
    <div class="cgrid">${cmpCard(a, 'a')}${cmpCard(b, 'b')}</div>`;
  if (oa && ob) {
    let shared = 0;
    for (const [i, x] of oa.got) if (ob.got.has(i)) shared += Math.min(x, ob.got.get(i)) * units.km2[i];
    const ovl = shared > 0.01 * Math.min(oa.km2, ob.km2)
      ? `They overlap on about ${fmtNum(shared, ' km²')}: ${Math.round(100 * shared / oa.km2)}% of ${esc(a.title)}'s land and ${Math.round(100 * shared / ob.km2)}% of ${esc(b.title)}'s.` : '';
    html += `<p class="note cnote">Both maps are drawn at the same scale.${ovl ? ' ' + ovl : ''}</p>`;
    const per = o => (o.pop && o.ppp ? o.ppp / o.pop : null);
    const pct = v => (100 * v).toFixed(1) + '%';
    const rows = [
      ['Population', oa.pop, ob.pop, fmtNum, 'pop'],
      ['Area', oa.km2, ob.km2, v => fmtNum(v, ' km²')],
      ['GDP', oa.gdp, ob.gdp, money, 'gdp'],
      ['GDP at purchasing power', oa.ppp, ob.ppp, money, 'ppp'],
      ['GDP per person', per(oa), per(ob), v => '$' + Math.round(v).toLocaleString()],
      ['Military spending', oa.mil, ob.mil, money, 'mil'],
      ['Armed forces', oa.troops, ob.troops, fmtNum, 'troops'],
      ['Nuclear warheads', oa.nukes, ob.nukes, v => (v ? v.toLocaleString() : 'None')],
      ['Power score', oa.power, ob.power, pct, 'power'],
      ['Life expectancy', oa.life, ob.life, v => v.toFixed(1) + ' years', null, true],
    ];
    html += `<section><h2>If they existed today</h2><div class="ctable">${rows.map(r => crow(...r)).join('')}</div></section>`;
    const then = [
      ['Population', oa.popThen, ob.popThen, fmtNum],
      ['GDP (2011 int. $)', oa.gdpThen, ob.gdpThen, v => '$' + fmtNum(v)],
      ['GDP per person', oa.popThen ? oa.gdpThen / oa.popThen : null, ob.popThen ? ob.gdpThen / ob.popThen : null, v => '$' + Math.round(v).toLocaleString()],
    ];
    html += `<section><h2>Back then: ${esc(a.when)} and ${esc(b.when)}</h2><div class="ctable">${then.map(r => crow(...r)).join('')}</div>
      <p class="note">Each side in its own year${a.year < 1800 || b.year < 1800 ? '; before 1800 these are broad guesses' : ''}.</p></section>`;
    // religion as a butterfly: each side's share of its own people
    const share = o => { const tot = Object.values(o.rel).reduce((s, v) => s + Math.max(0, v), 0) || 1; return k => Math.max(0, o.rel[k] || 0) / tot; };
    const sa = share(oa), sb = share(ob);
    const rel = Object.keys(RELIGION).filter(k => sa(k) > 0.005 || sb(k) > 0.005).sort((x, y) => (sa(y) + sb(y)) - (sa(x) + sb(x)));
    html += `<section><h2>Religion today</h2><div class="bfly-wrap">${rel.map(k =>
      `<div class="bfly" data-tip="${esc(RELIGION[k])}: ${pct(sa(k))} of ${esc(a.title)}, ${pct(sb(k))} of ${esc(b.title)}">
        <span class="num">${pct(sa(k))}</span><span class="track a"><i style="width:${(100 * sa(k)).toFixed(1)}%"></i></span>
        <span class="lab">${esc(RELIGION[k])}</span>
        <span class="track b"><i style="width:${(100 * sb(k)).toFixed(1)}%"></i></span><span class="num">${pct(sb(k))}</span></div>`).join('')}</div>
      <p class="note">Share of each territory's own people (Pew Research Center, 2020).</p></section>`;
    const list = (o, side) => `<div class="bars side-${side}">${renderCountriesList(o.countries, cmpCountriesExpanded[side], 8, `data-act="more-cmp" data-side="${side}"`)}</div>`;
    html += `<section><h2>Modern countries they cover</h2><div class="two">${list(oa, 'a')}${list(ob, 'b')}</div></section>`;
  }
  $('cmp').innerHTML = html + suggestions();
  addShare($('cmp').querySelector('.cbar'));
  // maps, both at the scale of the larger territory
  const sides = [['a', a], ['b', b]].filter(([, t]) => t).map(([s, t]) => {
    const svg = d3.select(`#cmp .ccard[data-side="${s}"] .cmap`);
    return [svg, drawTerritory(svg, t, () => SIDE[s])];
  });
  if (sides.length === 2) overlapMap(sides);
  const widest = Math.max(0, ...sides.map(([svg, bd]) => setFrame(svg, bd)));
  if (sides.length === 2) sides.forEach(([svg, bd]) => setFrame(svg, bd, widest));
  document.querySelectorAll('.featured button').forEach(x => x.classList.remove('active'));
}
function crow(label, va, vb, fmt, rankKey, noRatio) {
  const ok = v => v !== null && v !== undefined && !Number.isNaN(v);
  const show = v => (ok(v) && (v || label === 'Nuclear warheads') ? fmt(v) : '–');
  const both = ok(va) && ok(vb) && va + vb > 0;
  const win = both && va !== vb ? (va > vb ? 'a' : 'b') : '';
  const ratio = win ? Math.max(va, vb) / Math.max(Math.min(va, vb), 1e-12) : 0;
  const rtxt = !win || noRatio ? '' : Math.min(va, vb) <= 0 ? '' : ratio >= 1.05 ? (ratio<10 ? '+'+Math.round((ratio-1)*100)+'%' : '×'+ratio.toFixed(0)) : 'about even';
  const rk = (v) => (rankKey && ok(v) && v > 0 ? `<small>${ord(rank(rankKey, v))} today</small>` : '');
  const fa = both ? va / (va + vb) : 0.5;
  return `<div class="crow">
    <div class="cv a${win === 'a' ? ' win' : ''}">${show(va)}${win === 'a' && rtxt ? ` <em>${rtxt}</em>` : ''}${rk(va)}</div>
    <div class="cmid"><div class="clab">${esc(label)}</div>${both ? `<div class="split" data-tip="${esc(label)}: ${(100 * fa).toFixed(0)}% / ${(100 - 100 * fa).toFixed(0)}% of the two combined"><span class="sa" style="flex:${fa.toFixed(4)}"></span><span class="sb" style="flex:${(1 - fa).toFixed(4)}"></span></div>` : ''}</div>
    <div class="cv b${win === 'b' ? ' win' : ''}">${show(vb)}${win === 'b' && rtxt ? ` <em>${rtxt}</em>` : ''}${rk(vb)}</div></div>`;
}
$('cmp').addEventListener('change', e => {
  const el = e.target;
  if (el.matches('select.cselect') && el.value) { cmp.slot = el.dataset.side; pick(el.value); return; }
  if (el.dataset.k !== undefined && el.dataset.side) { cmp[el.dataset.side].groups[+el.dataset.k].on = el.checked; renderCompare(); }
});
$('cmp').addEventListener('click', e => {
  const act = e.target.closest('[data-act]');
  if (!act) return;
  const what = act.dataset.act;
  if (what === 'swap') { [cmp.a, cmp.b] = [cmp.b, cmp.a]; cmpCountriesExpanded = { a: cmpCountriesExpanded.b, b: cmpCountriesExpanded.a }; location.hash = cmpHash(); }
  else if (what === 'close') { const t = cmp.a || cmp.b; location.hash = t ? (t.tok.startsWith('atlas.') ? t.tok.replace(/\./g, '/') : t.tok) : ''; }
  else if (what === 'slot') { cmp.slot = act.closest('.ccard').dataset.side; renderCompare(); }
  else if (what === 'search-slot') { cmp.slot = act.closest('.ccard').dataset.side; openSearch(); }
  else if (what === 'more-cmp') { const s = act.dataset.side; cmpCountriesExpanded[s] = !cmpCountriesExpanded[s]; renderCompare(); }
});

// ---------------------------------------------------------------- keyboard shortcut
document.addEventListener('keydown', e => {
  if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {
    const tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    e.preventDefault();
    openSearch();
  } else if (e.key === 'Escape' && !$('results').hidden) {
    $('results').hidden = true;
    $('search').blur();
  }
});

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

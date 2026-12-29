'use strict';
let continents,
  terrain,
  extras,
  countryShapes,
  featuredRows,
  selectedTab = 'Overview';
const palette = ['#a13737', '#306269', '#714677', '#815821', '#275783', '#42705b'];
const compact = (n) =>
  n ? new Intl.NumberFormat('en', { notation: 'compact', maximumSignificantDigits: 3 }).format(n) : '–';
const summaryFields = [
  ['pop', 'Population'],
  ['gdp', 'GDP'],
  ['mil', 'Military spending'],
  ['km2', 'Land area'],
];
const formatValue = (k, v) =>
  !v
    ? '–'
    : (['gdp', 'mil', 'per'].includes(k) ? '$' : '') +
      compact(v) +
      (k === 'km2' ? ' km²' : k === 'share' ? '%' : '');
const qs = (s) => document.querySelector(s);
function theme(t) {
  const key = t?.id || t?.title || '';
  const color =
    {
      roman: '#a83238',
      byzantine: '#744880',
      mongol: '#305f9b',
      qing: '#986413',
      british1920: '#812641',
      british1776: '#812641',
      ottoman: '#992c26',
      ottoman1914: '#992c26',
    }[key] ||
    (t?.title === 'Roman Empire'
      ? palette[0]
      : palette[[...key].reduce((n, c) => n + c.charCodeAt(0), 0) % palette.length]);
  document.documentElement.style.setProperty('--series-1', color);
}
function openSearch() {
  document.body.classList.remove('collapsed');
  document.body.classList.add('searching');
  setFeatOpen(true);
  $('search').focus();
}
function initAtlas() {
  for (const r of extras.rome) {
    shapeIdx.presets[r.id] = [r.coverage];
    const { emblem, credit } = presets.find((p) => p.id === (r.year > 395 ? 'byzantine' : 'roman'));
    presets.push({ ...r, emblem, credit, groups: [{ names: [r.title] }] });
    index.push({ id: r.id, name: r.title, year: r.year, low: r.title.toLowerCase() });
  }
  presets.sort((a, b) => a.year - b.year);
  const byCountry = d3.group(
    provObj.geometries.filter((g) => stats.countries[g.properties.a3]),
    (g) => stats.countries[g.properties.a3].code,
  );
  initProj();
  countryShapes = [...byCountry]
    .map(([code, parts]) => {
      const geo = topojson.merge(topo, parts);
      const c = stats.countries[parts[0].properties.a3];
      return { code, name: c.name, d: path(geo), c };
    })
    .sort((a, b) => a.name.localeCompare(b.name));
  featuredRows = presets.map((p) => {
    const t = fromToken(p.id),
      o = compute(t);
    return {
      t,
      o: { ...o, per: o.ppp / o.pop, count: o.countries.length, share: (o.popThen / o.worldPopThen) * 100 },
    };
  });
  $('browse').onclick = () => {
    if (!qs('.layout').hidden && innerWidth > 860) document.body.classList.toggle('collapsed');
    else openSearch();
  };
  $('dismiss').onclick = () => document.body.classList.remove('searching');
  const setFullUI = (on) => $('full').setAttribute('aria-pressed', String(on));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      $('dismiss').click();
      if ($('viewer').classList.contains('is-fullscreen')) {
        $('viewer').classList.remove('is-fullscreen');
        setFullUI(false);
      }
    }
  });
  document.addEventListener('fullscreenchange', () => setFullUI(!!document.fullscreenElement));
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-random]'))
      location.hash = d3.shuffle(presets.filter((p) => p.id !== cur?.id))[0].id;
    if (e.target.closest('.featured button,.results button')) $('dismiss').click();
    const id = e.target.dataset.go;
    if (id) ['browse', 'cmpBtn'].includes(id) ? $(id).click() : $(id).scrollIntoView();
  });
  for (const id of ['borders', 'markers', 'layer']) $(id).onchange = () => drawMap(cur, lastO);
  $('full').onclick = () => {
    const viewer = $('viewer');
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
      return;
    }
    if (viewer.classList.contains('is-fullscreen')) {
      viewer.classList.remove('is-fullscreen');
      setFullUI(false);
      return;
    }
    const fallback = () => {
      viewer.classList.add('is-fullscreen');
      setFullUI(true);
    };
    if (document.fullscreenEnabled && viewer.requestFullscreen) {
      Promise.resolve(viewer.requestFullscreen()).catch(fallback);
    } else {
      fallback();
    }
  };
  addShare(qs('.hero-head'));
  $('tabs').innerHTML = ['Overview', 'Economy', 'Population', 'Military', 'History']
    .map((x) => '<button>' + x + '</button>')
    .join('');
  $('tabs').onclick = (e) => {
    if (e.target.matches('button')) {
      selectedTab = e.target.textContent;
      applyTabs();
    }
  };
}
function updateNav(h) {
  const isHome = !h || h === 'home';
  const nav = qs('.top nav');
  if (!nav) return;
  nav.querySelectorAll('a, button').forEach((el) => {
    const href = el.getAttribute('href');
    const on =
      (href && href === '#' + h) ||
      (el.id === 'browse' && !isHome && !['rankings', 'build', 'places'].includes(h));
    el.classList.toggle('active', on);
    if (on) el.setAttribute('aria-current', 'page');
    else el.removeAttribute('aria-current');
  });
}
function showPage(h) {
  const page = $('discover'),
    active = ['', 'home', 'rankings', 'build', 'places'].includes(h);
  $('dismiss').click();
  if ($('viewer')?.classList.contains('is-fullscreen')) {
    $('viewer').classList.remove('is-fullscreen');
    $('full')?.setAttribute('aria-pressed', 'false');
  }
  qs('.layout').hidden = active;
  page.hidden = !active;
  document.body.classList.toggle('detail', !active && !h.startsWith('compare/'));
  updateNav(h);
  if (!active) {
    if (h.startsWith('compare/')) theme(null);
    return false;
  }
  $('main').hidden = true;
  $('cmp').hidden = true;
  cmp = cur = null;
  theme(null);
  window.scrollTo(0, 0);
  document.title =
    {
      rankings: 'Empire Rankings · Empire Revival',
      build: 'Build an Empire · Empire Revival',
      places: 'Who Ruled Your City? · Empire Revival',
    }[h] || 'Empire Revival · The Historical Atlas';
  if (h === 'rankings') rankings(page);
  else if (h === 'build') builder(page);
  else if (h === 'places') places(page);
  else home(page);
  return true;
}
function suggestions() {
  return '<section class="pairs"><h2>Compare empires</h2><a href="#compare/roman/parthian">Rome & Parthia ↗</a><a href="#compare/british1920/mongol">Britain & Mongolia ↗</a><a href="#compare/byzantine/ottoman">Byzantium & the Ottomans ↗</a><a href="#compare/ussr/russia1914">Soviet Union & Imperial Russia ↗</a></section>';
}
function home(page) {
  page.innerHTML = `<div class="cover"><div><small>THE HISTORICAL ATLAS</small><h1>What if the great empires still existed?</h1><p>Trace their borders and see who lives there today. Compare economies, populations and military power.</p><a href="#roman">Explore Rome →</a><button data-random>Surprise me</button></div>
  <svg id="world" viewBox="0 0 ${W} ${H}" aria-label="Choose a featured empire"></svg></div>
  <section><h2>Explore by era</h2><div class="eraLinks">${ERAS.map(([, era]) => `<a href="#rankings?${encodeURIComponent(era)}"><small>${era}</small>${presets.filter((p) => eraOf(p.year) === era).length} maps →</a>`).join('')}</div></section>${suggestions()}`;
  const world = d3.select('#world');
  world.append('path').attr('d', path(d3.geoGraticule10())).attr('stroke', '#42606c').attr('fill', 'none');
  world.append('path').attr('d', landPath).attr('fill', '#56717a');
  for (const [id, x, y] of [
    ['roman', 12, 42],
    ['mongol', 103, 47],
    ['inca', -72, -13],
    ['mali', -8, 13],
    ['aztec', -99, 19],
    ['mughal', 77, 28],
    ['qing', 116, 40],
    ['ottoman', 29, 41],
    ['british1920', 0, 51],
    ['brazil1880', -43, -23],
  ]) {
    const name = presets.find((p) => p.id === id).title;
    const a = world
      .append('a')
      .attr('href', '#' + id)
      .attr('aria-label', name)
      .attr('transform', 'translate(' + proj([x, y]) + ')');
    a.append('circle')
      .attr('r', 11)
      .attr('fill', '#f3cb81')
      .attr('stroke', '#142f40')
      .attr('stroke-width', 4);
    a.append('title').text(name);
  }
}
function rankings(page) {
  const metrics = [
    ...summaryFields,
    ['per', 'GDP per person (PPP)'],
    ['popThen', 'Historical population'],
    ['share', 'Historical world share'],
    ['count', 'Countries covered'],
    ['troops', 'Active personnel'],
  ];
  page.innerHTML = `<section><h1>Empire rankings</h1><p>Featured borders with default territories included. Filter by any continent covered. Missing estimates are omitted.</p>
    <select id="metric" aria-label="Rank by">${metrics.map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
    <select id="era" aria-label="Era"><option>All eras</option>${ERAS.map(([, x]) => '<option>' + x + '</option>').join('')}</select>
    <select id="continent" aria-label="Continent"><option>All continents</option>${[
      ...new Set(Object.values(continents)),
    ]
      .filter((x) => x !== 'Other')
      .sort()
      .map((x) => '<option>' + x + '</option>')
      .join('')}</select>
    <select id="year" aria-label="Year"><option value="">All years</option>${[...new Set(presets.map((p) => p.year))].map((y) => `<option value="${y}">${yearLabel(y)}</option>`).join('')}</select>
    <div id="ranking"></div></section>`;
  const era = ERAS.find(([, e]) => location.hash.endsWith('?' + encodeURIComponent(e)));
  if (era) $('era').value = era[1];
  function update() {
    const k = $('metric').value;
    const rows = featuredRows
      .filter(
        ({ t, o }) =>
          o[k] > 0 &&
          (!$('continent').selectedIndex ||
            o.countries.some((c) => continents[c.code] === $('continent').value)) &&
          (!$('era').selectedIndex || eraOf(t.year) === $('era').value) &&
          (!$('year').value || t.year === +$('year').value),
      )
      .sort((a, b) => b.o[k] - a.o[k]);
    $('ranking').innerHTML =
      rows
        .map(
          ({ t, o }, i) =>
            `<a href="#${t.id}"><small>${i + 1}</small><b>${esc(t.title)} <small>${t.when}</small></b><span><i style="width:${(100 * o[k]) / rows[0].o[k]}%"></i></span>${formatValue(k, o[k])}</a>`,
        )
        .join('') || '<p>No available estimates for this selection.</p>';
  }
  page.querySelectorAll('select').forEach((el) => (el.onchange = update));
  update();
}
function customState(tok) {
  const codes = new Set(tok.slice(7).split('-'));
  const prov = P.flatMap((p, i) => (codes.has(stats.countries[p.a3]?.code) ? [i] : []));
  if (!prov.length) return null;
  return {
    tok,
    title: 'Custom empire',
    when: 'Modern borders',
    desc: countryShapes
      .filter((c) => codes.has(c.code))
      .map((c) => c.name)
      .join(', '),
    groups: [{ on: true, name: 'Selected countries', prov, names: [], plus: [], minus: [] }],
  };
}
function builder(page) {
  page.innerHTML =
    '<section><h1>Build an empire</h1><p>Choose modern countries to combine their territories.</p><div class="buildbar"><input type="search" placeholder="Filter countries" aria-label="Filter countries"><button class="btn" disabled>Explore selection →</button></div><div id="choices">' +
    countryShapes
      .map((c) => `<label><input type="checkbox" value="${esc(c.code)}"> ${esc(c.name)}</label>`)
      .join('') +
    '</div></section>';
  const btn = page.querySelector('button');
  page.querySelector('input').oninput = (e) =>
    page
      .querySelectorAll('label')
      .forEach((l) => (l.hidden = !l.textContent.toLowerCase().includes(e.target.value.toLowerCase())));
  $('choices').onchange = () => {
    const ids = [...page.querySelectorAll(':checked')].map((el) => el.value);
    btn.disabled = !ids.length;
    btn.textContent = 'Explore selection (' + ids.length + ') →';
    btn.onclick = () => (location.hash = 'custom-' + ids.join('-'));
  };
}
function places(page) {
  const examples = ['Rome', 'Istanbul', 'Cairo', 'Samarkand', 'Beijing', 'Cusco'];
  page.innerHTML = `<section><h1>Who ruled your city?</h1><p>Search modern city locations across featured maps. Province-based borders and early dates are approximate.</p><input type="search" placeholder="Try Rome or Cairo" aria-label="City name"><div class="city-chips"><span>Try:</span>${examples.map((c) => `<button type="button" data-city="${esc(c)}">${esc(c)}</button>`).join('')}</div><div id="matches"></div></section>`;
  const input = page.querySelector('input');
  const run = () => {
    const q = input.value.toLowerCase().trim();
    $('matches').innerHTML = q
      ? units.cities
          .flatMap(([name, , i], k) => {
            if (!name.toLowerCase().includes(q)) return [];
            const hits = featuredRows.filter(({ t }) =>
              t.groups.some((g) => g.on && (g.cov ? g.cov.c.includes(k) : g.prov.includes(i))),
            );
            return [
              `<h2>${esc(name)}, ${esc(P[i].c)}</h2>${hits.map(({ t }) => `<a href="#${t.id}">${esc(t.title)} · ${t.when}</a>`).join('') || 'No featured maps found.'}`,
            ];
          })
          .slice(0, 20)
          .join('') || 'No matching city.'
      : '';
  };
  input.oninput = run;
  page.querySelector('.city-chips').onclick = (e) => {
    const b = e.target.closest('button[data-city]');
    if (!b) return;
    input.value = b.dataset.city;
    run();
    input.focus();
  };
}
function overview(t, o, rel, total) {
  $('summary').innerHTML = summaryFields
    .map(([k, name]) =>
      tile(
        name,
        formatValue(k, o[k]),
        k === 'km2'
          ? ((100 * o.km2) / 134e6).toPrecision(2) + '% of world land'
          : o[k]
            ? ord(rank(k, o[k])) + ' globally'
            : 'Unavailable',
      ),
    )
    .join('');
  const lead = o.countries[0];
  if (!$('insight')) $('today').before(Object.assign(document.createElement('p'), { id: 'insight' }));
  $('insight').textContent = lead
    ? lead.name +
      ' accounts for ' +
      ((100 * lead.people) / o.pop).toFixed(1) +
      '% of the population inside these borders today.'
    : '';
  const colors = d3.schemeTableau10;
  let start = 0;
  const arcs = rel.map(([, v], i) => {
    const old = start;
    start += (100 * v) / total;
    return colors[i] + ' ' + old + '% ' + start + '%';
  });
  if (arcs.length) {
    $('religion').insertAdjacentHTML('afterbegin', '<div class="donut" aria-hidden="true"></div>');
    qs('.donut').style.background = 'conic-gradient(' + arcs.join(',') + ')';
    $('religion')
      .querySelectorAll('.fill')
      .forEach((el, i) => (el.style.background = colors[i]));
  }
  if (!$('economy')) $('today').after(Object.assign(document.createElement('div'), { id: 'economy' }));
  const values = o.countries.filter((c) => c.gdp > 0).sort((a, b) => b.gdp - a.gdp);
  $('economy').innerHTML =
    '<h2>GDP by modern country</h2><p class="note">Estimated from population shares · constant 2015 US dollars</p><div class="bars">' +
    values
      .slice(0, 12)
      .map((c) =>
        bar(
          c.name,
          c.gdp / values[0].gdp,
          '$' + compact(c.gdp),
          ((100 * c.gdp) / o.gdp).toFixed(1) + '% of total',
        ),
      )
      .join('') +
    '</div>';
  applyTabs();
}
function applyTabs() {
  const all = selectedTab === 'Overview',
    pop = selectedTab === 'Population';
  const groups = { Economy: [2, 3, 4], Population: [0, 9], Military: [5, 6, 7, 8], History: [] };
  [...$('tabs').children].forEach((b) => b.setAttribute('aria-pressed', b.textContent === selectedTab));
  [...$('today').children].forEach((el, i) => (el.hidden = !all && !groups[selectedTab].includes(i)));
  $('today').parentElement.hidden = selectedTab === 'History';
  $('economy').hidden = selectedTab !== 'Economy';
  $('insight').hidden = !all && !pop;
  $('then').parentElement.hidden = !all && selectedTab !== 'History';
  $('countries').closest('.two').hidden = $('cities').parentElement.hidden = !all && !pop;
}
const capitals = {
  roman: ['Rome', 12.496, 41.903],
  byzantine: ['Constantinople', 28.98, 41.01],
  ottoman: ['Constantinople', 28.98, 41.01],
  ottoman1914: ['Constantinople', 28.98, 41.01],
  british1776: ['London', -0.12, 51.5],
  british1920: ['London', -0.12, 51.5],
  qing: ['Beijing', 116.4, 39.9],
  ming: ['Beijing', 116.4, 39.9],
  inca: ['Cusco', -71.97, -13.52],
  aztec: ['Tenochtitlan', -99.13, 19.43],
  ussr: ['Moscow', 37.62, 55.75],
  rome117: ['Rome', 12.496, 41.903],
  rome565: ['Constantinople', 28.98, 41.01],
  rome476: ['Constantinople', 28.98, 41.01],
};
function decorateMap(svg, o, t) {
  svg.selectAll('.overlay').remove();
  svg.select('.borders').style('display', $('borders').checked ? null : 'none');
  const g = svg.append('g').attr('class', 'overlay');
  const physical = $('layer').value === 'terrain';
  const layer = physical ? '' : $('layer').value;
  const info = new Map(o.countries.map((c) => [c.code, c]));
  const countries = countryShapes.filter((c) => info.has(c.code));
  const colors = d3.scaleOrdinal(Object.keys(RELIGION), d3.schemeTableau10);
  const value = ({ c, code }) =>
    layer === 'rel'
      ? d3.greatest(Object.keys(c.rel || {}), (k) => c.rel[k])
      : layer === 'gdp'
        ? c.gdp / c.pop
        : countryPeople(code) /
          d3.sum(P, (p, i) => (stats.countries[p.a3]?.code === code ? units.km2[i] : 0));
  const scale = d3
    .scaleSequentialLog(d3.interpolateYlGnBu)
    .domain(layer === 'gdp' ? [300, 120000] : [1, 1000])
    .clamp(true);
  const tip = (d) => {
    const c = info.get(d.code);
    const v = layer && value(d);
    return (
      c.name +
      ' · ' +
      compact(c.people) +
      ' people inside · ' +
      ((100 * c.people) / o.pop).toFixed(1) +
      '% of total' +
      (!layer
        ? ''
        : layer === 'rel'
          ? ' · ' + (RELIGION[v] || 'Unknown')
          : v > 0
            ? ' · ' + (layer === 'gdp' ? '$' + compact(v) : compact(v) + '/km²')
            : ' · Unavailable')
    );
  };
  const defs = g.append('clipPath').attr('id', 'extent');
  svg.selectAll('g.groups path').each(function () {
    defs.append('path').attr('d', this.getAttribute('d'));
  });
  g.append('g')
    .attr('clip-path', 'url(#extent)')
    .selectAll('path')
    .data(countries)
    .join('path')
    .attr('d', (d) => d.d)
    .attr('data-tip', tip)
    .attr('fill', (d) =>
      !layer
        ? 'transparent'
        : layer === 'rel'
          ? value(d)
            ? colors(value(d))
            : '#aaa'
          : value(d) > 0
            ? scale(value(d))
            : '#aaa',
    )
    .attr('stroke', $('borders').checked ? '#fff8' : 'none')
    .attr('stroke-width', 0.65)
    .attr('vector-effect', 'non-scaling-stroke')
    .on('click', (_, d) => ($('readout').textContent = tip(d)));
  $('legend').innerHTML = !layer
    ? ''
    : layer === 'rel'
      ? 'Largest religious group by modern country · ' +
        [...new Set(countries.map(value).filter(Boolean))]
          .map((k) => `<b style="border-color:${colors(k)}">${RELIGION[k]}</b>`)
          .join(' ')
      : 'Modern country averages · ' +
        (layer === 'gdp' ? '$300' : '1/km²') +
        ' <i></i> ' +
        (layer === 'gdp' ? '$120K' : '1,000/km²');
  if (physical) showTerrain(g);
  $('readout').textContent = 'Select a country inside the territory for its population share.';
  if (!$('markers').checked) return;
  const w = svg.node().viewBox.baseVal.width;
  const cap = capitals[t.id];
  function marker(point, label, size, star) {
    const [x, y] = proj(point);
    const dot = g
      .append('g')
      .attr('transform', `translate(${x} ${y}) scale(${w / 960})`)
      .attr('data-tip', label)
      .on('click', () => ($('readout').textContent = label));
    dot
      .append('circle')
      .attr('r', size)
      .attr('fill', star ? '#f6ca74' : '#fffcf2')
      .attr('stroke', '#152d3b')
      .attr('stroke-width', 1.6);
    if (star) dot.append('text').attr('x', 12).attr('y', 5).attr('class', 'capital').text(cap[0]);
  }
  for (const c of o.cities) {
    const pt = extras.points[units.cities.indexOf(c)];
    if (!cap || d3.geoDistance(pt, cap.slice(1)) > 0.012)
      marker(pt, c[0] + ' · ' + fmtNum(c[1]), 3 + Math.sqrt(c[1] / 1e6), false);
  }
  if (cap) marker(cap.slice(1), cap[0] + ' · historical capital', 8, true);
}
function overlapMap(sides) {
  qs('.cgrid').insertAdjacentHTML(
    'afterend',
    '<details class="overlap"><summary>Overlay territories · shared land appears darker</summary><svg class="cmap"></svg></details>',
  );
  const svg = d3.select('.overlap svg');
  svg.append('path').attr('class', 'land').attr('d', landPath);
  for (const [s] of sides) svg.node().append(s.select('g.groups').node().cloneNode(true));
  setFrame(svg, unionBounds(sides[0][1], sides[1][1]));
}
function restoreGroups(states) {
  const bits = new URLSearchParams(location.hash.split('?')[1]).get('groups')?.split(',');
  states.forEach((t, i) =>
    t?.groups.forEach((g, j) => {
      if (j && bits?.[i]?.[j]) g.on = bits[i][j] === '1';
    }),
  );
}
function addShare(parent) {
  const b = document.createElement('button');
  b.className = 'btn';
  b.textContent = 'Share';
  parent.append(b);
  b.onclick = () => {
    if (tlTimer) stopPlay();
    const states = cmp ? [cmp.a, cmp.b] : [cur];
    const field = qs('#share input');
    field.value =
      location.href.split('?groups=')[0] +
      '?groups=' +
      states.map((t) => t?.groups.map((g) => +g.on).join('')).join(',');
    $('copy').textContent = 'Copy link';
    $('copy').onclick = async () => {
      field.select();
      try {
        await navigator.clipboard.writeText(field.value);
        $('copy').textContent = 'Copied';
      } catch {
        $('copy').textContent = 'Select and copy';
      }
    };
    $('save').hidden = !!cmp;
    $('save').onclick = saveCard;
    $('share').showModal();
  };
}
async function saveCard() {
  if (tlTimer) stopPlay();
  const canvas = document.createElement('canvas');
  canvas.width = 1200;
  canvas.height = 840;
  const ctx = canvas.getContext('2d'),
    map = $('map').cloneNode(true);
  map.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  map.setAttribute('width', 1120);
  map.setAttribute('height', 520);
  map.querySelector('.overlay')?.remove();
  map.querySelectorAll('path').forEach((p, i) => {
    const styles = getComputedStyle($('map').querySelectorAll('path')[i]);
    for (const prop of ['fill', 'stroke', 'stroke-width', 'display', 'opacity'])
      p.style.setProperty(prop, styles.getPropertyValue(prop));
  });
  const img = new Image();
  img.src =
    'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(map));
  await img.decode();
  ctx.fillStyle = '#142d3c';
  ctx.fillRect(0, 0, 1200, 840);
  ctx.fillStyle = '#efcf96';
  ctx.font = '24px sans-serif';
  ctx.fillText('EMPIRE REVIVAL    /    ' + cur.when, 40, 46);
  ctx.fillStyle = 'white';
  ctx.font = '52px Georgia';
  ctx.fillText(cur.title, 40, 111, 990);
  ctx.drawImage(img, 40, 135);
  if (cur.flag && $('flag').naturalWidth) {
    const flag = $('flag'),
      w = Math.min(100, (76 * flag.naturalWidth) / flag.naturalHeight);
    ctx.drawImage(flag, 1160 - w, 34, w, 76);
    ctx.font = '14px sans-serif';
    ctx.fillText($('credit').textContent, 40, 782, 1100);
  }
  summaryFields.forEach(([k, name], i) => {
    ctx.font = '23px sans-serif';
    ctx.fillText(name, 40 + 290 * i, 702);
    ctx.font = '38px Georgia';
    ctx.fillText(formatValue(k, lastO[k]), 40 + 290 * i, 753);
  });
  ctx.font = '17px sans-serif';
  ctx.fillText(
    'Modern estimates · OWID / Cliopatria (CC BY 4.0) · Adapted borders & sources at zachzc3.github.io/empire-revival/',
    40,
    812,
    1120,
  );
  const a = document.createElement('a');
  a.download = 'empire-revival.png';
  a.href = canvas.toDataURL();
  a.click();
}
async function showTerrain(g) {
  const colors = {
    'Range/mtn': '#69482f',
    Desert: '#ebb54e',
    Plateau: '#b88051',
    Plain: '#7b9f60',
    Basin: '#629b92',
    Tundra: '#a8b5cf',
  };
  $('legend').textContent = 'Loading physical regions…';
  try {
    terrain ??= await fetch('data/terrain.json').then((r) => r.json());
    if (!g.node().isConnected) return;
    $('legend').innerHTML = Object.entries(colors)
      .map(([k, v]) => `<b style="border-color:${v}">${k === 'Range/mtn' ? 'Mountains' : k}</b>`)
      .join(' ');
    g.append('g')
      .attr('opacity', 0.78)
      .selectAll('path')
      .data(terrain)
      .join('path')
      .attr('d', (d) => path(d[2]))
      .attr('fill', (d) => colors[d[0]])
      .attr('data-tip', (d) => d[1])
      .on('click', (_, d) => ($('readout').textContent = d[1] + ' · ' + d[0]));
  } catch {
    if (g.node().isConnected) $('legend').textContent = 'Physical regions unavailable.';
  }
}

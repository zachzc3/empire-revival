"""Build the data for Empire Revival: what a past state's territory adds up to today, and back then.

Map data comes from the Alt History Atlas (https://github.com/zachzc3/alt-history-atlas): its provinces
(with population), history atlas, district layers and flags. They are copied into data/.

Writes data/:
  stats.json    per modern country (Natural Earth code): figures per person of our province
                population (so any set of provinces can be summed), religion shares, then-figures
                per snapshot year, nuclear warheads, plus the real countries for rankings
  units.json    province areas, district populations used by the history atlas, capitals, big cities
  presets.json  featured empires resolved to provinces and districts

Usage:
  python tools/build_empires.py <natural-earth folder> <alt-history-atlas folder>
     needs ne_10m_admin_1_states_provinces.geojson, and ne_10m_populated_places_simple.geojson in
     tools/cache/; Our World in Data CSVs are downloaded into
     tools/cache/owid/ (CC BY 4.0; sources: World Bank, SIPRI, Pew Research Center 2025, Maddison
     Project Database 2023, HYDE/Gapminder/UN population, FAS nuclear estimates, Energy Institute).
"""
from collections import defaultdict
import csv, glob, json, math, os, re, shutil, sys, urllib.request
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

NE, ATLAS = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
DATA = os.path.join(ATLAS, 'data')        # read from the atlas
OUT = os.path.join(ROOT, 'data')          # write here
shutil.copy(os.path.join(DATA, 'provinces.topo.json'), OUT)
shutil.copy(os.path.join(DATA, 'history', 'atlas.json'), OUT)
shutil.copytree(os.path.join(DATA, 'flags'), os.path.join(OUT, 'flags'), dirs_exist_ok=True)
shutil.copytree(os.path.join(DATA, 'admin'), os.path.join(OUT, 'admin'), dirs_exist_ok=True)  # district shapes, drawn where a border cuts a province
OWID = os.path.join(HERE, 'cache', 'owid')
os.makedirs(OUT, exist_ok=True)
os.makedirs(OWID, exist_ok=True)
load = lambda p: json.load(open(p, encoding='utf-8'))

# ---------------------------------------------------------------- Our World in Data
CHARTS = {
    'population': 'population', 'maddison': 'gdp-per-capita-maddison-project-database',
    'gdp': 'gross-domestic-product', 'gdp_ppp': 'gdp-worldbank', 'mil': 'military-expenditure-total',
    'troops': 'armed-forces-personnel', 'energy': 'primary-energy-cons', 'life': 'life-expectancy',
    'nukes': 'nuclear-warhead-stockpiles',
}
RELIGIONS = ['christians', 'muslims', 'religiously_unaffiliated', 'hindus', 'buddhists', 'jews', 'other_religions']


def owid(name, slug, extra=''):
    path = os.path.join(OWID, name + '.csv')
    if not os.path.exists(path):
        url = f'https://ourworldindata.org/grapher/{slug}.csv?v=1&csvType=full&useColumnShortNames=true{extra}'
        data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
        open(path, 'wb').write(data)
    rows = list(csv.reader(open(path, encoding='utf-8')))
    out = {}  # code -> {year: value}
    for r in rows[1:]:
        if len(r) < 4 or not r[3]:
            continue
        out.setdefault(r[1] or r[0], {})[int(r[2])] = float(r[3])
    return out, {r[1]: r[0] for r in rows[1:] if r[1]}


series, names = {}, {}
for k, slug in CHARTS.items():
    series[k], nm = owid(k, slug)
    names.update(nm)
for r in RELIGIONS:
    series['rel_' + r], _ = owid('rel_' + r, 'religious-composition', '&religion=' + r)


def latest(k, code, since=2010):
    s = series[k].get(code)
    if not s:
        return None
    y = max(s)
    return s[y] if y >= since else None


def interp(s, year, log=True):
    ys = sorted(s)
    if year <= ys[0]:
        return s[ys[0]]
    if year >= ys[-1]:
        return s[ys[-1]]
    for a, b in zip(ys, ys[1:]):
        if a <= year <= b:
            t = (year - a) / (b - a)
            va, vb = s[a], s[b]
            if log and va > 0 and vb > 0:
                return math.exp(math.log(va) + t * (math.log(vb) - math.log(va)))
            return va + t * (vb - va)


def gdppc_then(code, year):
    """Maddison GDP per person (2011 int. $). Before a country's first figure, the world figure for
    that year times the country's lead over the world, fading out further back in time."""
    world = series['maddison']['OWID_WRL']
    s = series['maddison'].get(code)
    if not s:
        return interp(world, year)
    first = min(s)
    if year >= first:
        return interp(s, year)
    ratio = s[first] / interp(world, first)
    return interp(world, year) * ratio ** math.exp(-(first - year) / 250)


# Natural Earth country codes that differ from ISO / OWID
CODE = {'KOS': 'OWID_KOS', 'SDS': 'SSD', 'PSX': 'PSE', 'SAH': 'ESH', 'KAB': 'KAZ', 'ALD': 'FIN', 'CYN': 'CYP', 'SOL': 'SOM',
        'KAS': 'IND', 'ESB': 'GBR', 'CNM': 'CYP', 'USG': 'CUB', 'BJN': 'COL', 'SER': 'COL', 'SCR': 'CHN', 'IOA': 'AUS',
        'ATC': 'AUS', 'CSI': 'AUS', 'CLP': 'FRA', 'PGA': None, 'ATA': None, 'SPI': None, 'BRT': 'IND', 'SAU': 'SAU'}

# ---------------------------------------------------------------- provinces
def decode(t, name):
    tf = t['transform']
    arcs = []
    for arc in t['arcs']:
        x = y = 0
        pts = []
        for a in arc:
            x += a[0]; y += a[1]
            pts.append((x * tf['scale'][0] + tf['translate'][0], y * tf['scale'][1] + tf['translate'][1]))
        arcs.append(pts)

    def ring(idxs):
        pts = []
        for i in idxs:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a if not pts else a[1:])
        return pts
    out = []
    for g in t['objects'][name]['geometries']:
        polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
        parts = []
        for rings in polys:
            try:
                parts.append(Polygon(ring(rings[0]), [ring(r) for r in rings[1:]]).buffer(0))
            except Exception:
                pass
        out.append((g['properties'], unary_union(parts) if parts else Polygon()))
    return out


def km2(g):
    """Approximate area of a lon/lat geometry in km²."""
    if g.is_empty:
        return 0.0
    tot = 0.0
    for p in getattr(g, 'geoms', [g]):
        lat = p.centroid.y
        tot += p.area * 111.32 * 111.32 * math.cos(math.radians(lat))
    return tot


provs = decode(load(os.path.join(DATA, 'provinces.topo.json')), 'provinces')
prov_ids = [p['id'] for p, _ in provs]
pidx = {k: i for i, k in enumerate(prov_ids)}
ours = {}  # NE a3 -> our population
for p, _ in provs:
    ours[p['a3']] = ours.get(p['a3'], 0) + p.get('pop', 0)
code_of = lambda a3: CODE.get(a3, a3)
by_code = {}  # OWID code -> our population over all NE codes mapping to it
for a3, v in ours.items():
    c = code_of(a3)
    if c:
        by_code[c] = by_code.get(c, 0) + v

atlas = load(os.path.join(DATA, 'history', 'atlas.json'))
assert atlas['provIds'] == prov_ids, 'atlas and provinces out of step'
YEARS = sorted({s['year'] for s in atlas['snapshots']} | {1776, 1812, 1822, 1823, 1825, 1836, 1871, 1958})

# ---------------------------------------------------------------- per-country figures
stats = {}
for a3 in sorted(ours):
    c = code_of(a3)
    if not c or not by_code.get(c):
        continue
    base = by_code[c]  # our people in this country
    per = lambda k: (lambda v: v / base if v is not None else None)(latest(k, c))
    rel = {r[:3]: round(latest('rel_' + r, c, 2010) or 0, 2) for r in RELIGIONS}
    pop_now = latest('population', c, 2015)
    e = {
        'name': names.get(c, a3), 'code': c,
        'pop': round(pop_now / base, 4) if pop_now else 1,   # today's people per person of ours
        'gdp': per('gdp'), 'ppp': per('gdp_ppp'), 'mil': per('mil'), 'troops': per('troops'),
        'energy': per('energy'), 'life': latest('life', c),
        'rel': rel if sum(rel.values()) > 50 else None,
    }
    for k in ('gdp', 'ppp', 'mil', 'troops', 'energy'):
        if e[k] is not None:
            e[k] = float(f'{e[k]:.5g}')
    ph = series['population'].get(c)
    e['popThen'] = [float(f'{interp(ph, y) / base:.4g}') for y in YEARS] if ph else None
    e['gdppcThen'] = [round(gdppc_then(c, y)) for y in YEARS]
    stats[a3] = {k: v for k, v in e.items() if v is not None}

# real countries, for rankings (OWID codes of three letters are countries)
real = {}
for c, nm in names.items():
    if len(c) != 3 and c != 'OWID_KOS':
        continue
    pop = latest('population', c, 2015)
    if not pop:
        continue
    real[c] = {'name': nm, 'pop': pop, 'gdp': latest('gdp', c), 'ppp': latest('gdp_ppp', c), 'mil': latest('mil', c),
               'troops': latest('troops', c), 'energy': latest('energy', c), 'nukes': latest('nukes', c, 2020) or 0}
WORLD = {k: sum(v[k] or 0 for v in real.values()) for k in ('pop', 'gdp', 'ppp', 'mil', 'troops', 'energy')}
for v in real.values():  # power score: mean share of the world, CINC-style
    v['power'] = sum((v[k] or 0) / WORLD[k] for k in ('pop', 'ppp', 'mil', 'troops', 'energy')) / 5
nukes = {c: v['nukes'] for c, v in real.items() if v['nukes']}

# ---------------------------------------------------------------- capitals, cities, districts
ptree = STRtree([g for _, g in provs])


def prov_at(lon, lat):
    pt = Point(lon, lat)
    for i in ptree.query(pt):
        if provs[i][1].contains(pt):
            return int(i)
    i = ptree.nearest(pt)
    return int(i) if i is not None and provs[i][1].distance(pt) < 0.3 else None


capitals, cities = {}, []
for f in load(os.path.join(HERE, 'cache', 'ne_10m_populated_places_simple.geojson'))['features']:
    p = f['properties']
    lon, lat = p['longitude'], p['latitude']
    if 'Admin-0 capital' in (p.get('featurecla') or '') and p.get('adm0cap'):
        c = code_of(p['adm0_a3'])
        if c and c not in capitals:
            i = prov_at(lon, lat)
            if i is not None:
                capitals[c] = i
    if p.get('pop_max', 0) >= 250000:
        i = prov_at(lon, lat)
        if i is not None:
            cities.append([p['name'], int(p['pop_max']), i])
cities.sort(key=lambda x: -x[1])
for c in nukes:
    assert c in capitals, ('no capital for', c)

used = set()
for s in atlas['snapshots']:
    for lay, arr in (s.get('detail') or {}).items():
        used.update(f'{lay}-{arr[k]:04d}' for k in range(0, len(arr), 2))
districts, dname, dgeom = {}, {}, {}
for path in sorted(glob.glob(os.path.join(DATA, 'admin', '*-3.topo.json'))):
    for p, g in decode(load(path), 'u'):
        districts[p['id']] = [p.get('pop', 0), round(km2(g)), pidx[p['p']]]
        dname[p['id']] = p['n']
        dgeom[p['id']] = g
units = {
    'km2': [round(km2(g)) for _, g in provs],
    'districts': {d: districts[d] for d in sorted(used) if d in districts},
    'capitals': {c: i for c, i in capitals.items()},
    'cities': cities[:1500],
}

# ---------------------------------------------------------------- featured empires
N = [n['name'] for n in atlas['nations']]
snap = {s['key']: s for s in atlas['snapshots']}
ne_region = {f['properties']['adm1_code']: f['properties'].get('region') or ''
             for f in load(os.path.join(NE, 'ne_10m_admin_1_states_provinces.geojson'))['features']}


def from_atlas(key, test):
    """Group of the territory held in snapshot `key` by nations whose name passes `test`."""
    s = snap[key]
    par = {N[int(k) - 1]: v for k, v in s['parents'].items()}
    ok = lambda o: bool(o) and test(N[o - 1], par.get(N[o - 1]))
    prov = [i for i, o in enumerate(s['owners']) if ok(o)]
    plus, minus = [], []
    for lay, arr in (s.get('detail') or {}).items():
        for k in range(0, len(arr), 2):
            d = f'{lay}-{arr[k]:04d}'
            if d not in districts:
                continue
            inside = ok(arr[k + 1])
            parent_in = ok(s['owners'][districts[d][2]])
            if inside and not parent_in:
                plus.append(d)
            elif parent_in and not inside:
                minus.append(d)
    names_ = sorted({N[o - 1] for o in s['owners'] if ok(o)})
    return {'prov': prov, 'plus': plus, 'minus': minus, 'names': names_}


def modern(test):
    """Group of modern provinces: test(a3, province name, region)."""
    prov = [i for i, p in enumerate(provs) if test(p[0]['a3'], p[0]['n'], ne_region.get(p[0]['id'], ''))]
    return {'prov': prov, 'plus': [], 'minus': [], 'names': []}


def modern_d(test, dtest):
    """Modern provinces passing test(a3, name, region), refined district by district: dtest(a3, province, district)
    says whether a district is in (None: follow its province)."""
    g = modern(test)
    inprov = set(g['prov'])
    for d, (_, _, i) in districts.items():
        a3, pn = provs[i][0]['a3'], provs[i][0]['n']
        v = dtest(a3, pn, dname[d])
        if v is None:
            continue
        if v and i not in inprov:
            g['plus'].append(d)
        elif not v and i in inprov:
            g['minus'].append(d)
    return g


# Napoleon's French Empire in 1812, department by department
NAP_DEU_IN = {
    # left bank of the Rhine (Rhin-et-Moselle, Roer, Sarre, Mont-Tonnerre)
    'Rheinland-Pfalz': lambda d: d not in ('Altenkirchen (Westerwald)', 'Neuwied', 'Rhein-Lahn-Kreis', 'Westerwaldkreis'),
    'Nordrhein-Westfalen': lambda d: d.split(',')[0] in ('Städteregion Aachen', 'Düren', 'Euskirchen', 'Heinsberg', 'Rhein-Erft-Kreis', 'Köln',
                                                         'Rhein-Kreis Neuss', 'Mönchengladbach', 'Krefeld', 'Viersen', 'Kleve', 'Bonn', 'Wesel',
                                                         # Lippe department (1811)
                                                         'Münster', 'Steinfurt', 'Coesfeld', 'Borken'),
    # Ems-Oriental, Ems-Supérieur, Bouches-du-Weser, Bouches-de-l'Elbe (1811)
    'Niedersachsen': lambda d: d.split(',')[0].split(' (')[0] in ('Aurich', 'Leer', 'Emden', 'Wittmund', 'Friesland', 'Wilhelmshaven', 'Ammerland', 'Oldenburg',
                                                                   'Wesermarsch', 'Delmenhorst', 'Cloppenburg', 'Vechta', 'Emsland', 'Grafschaft Bentheim',
                                                                   'Osnabrück', 'Diepholz', 'Nienburg', 'Verden', 'Osterholz', 'Rotenburg', 'Cuxhaven',
                                                                   'Stade', 'Bremerhaven', 'Harburg', 'Lüneburg'),
    'Schleswig-Holstein': lambda d: d.split(',')[0] in ('Lübeck', 'Herzogtum Lauenburg'),
}
NAP_AUT_IN = ('Villach Land', 'Villach(Stadt)', 'Hermagor', 'Spittal an der Drau', 'Lienz')   # Illyrian Provinces


def nap_core(a3, n, r):
    if n in ('Guadeloupe', 'Guyane française', 'La Réunion', 'Martinique', 'Mayotte', 'Bonaire', 'Saba', 'St. Eustatius'):
        return False   # held by Britain or Portugal in 1812, or not yet French
    return (a3 in ('FRA', 'BEL', 'LUX', 'NLD', 'MCO', 'SVN') or (a3 == 'DEU' and n in ('Saarland', 'Bremen', 'Hamburg')) or
            (a3 == 'ITA' and (r in ("Valle d'Aosta", 'Liguria', 'Toscana', 'Lazio', 'Umbria') or (r == 'Piemonte' and n not in ('Novara', 'Verbano-Cusio-Ossola'))
                              or n in ('Parma', 'Piacenza', 'Trieste', 'Gorizia'))) or
            (a3 == 'CHE' and n in ('Genève', 'Valais', 'Jura')) or
            (a3 == 'HRV' and n in ('Istarska', 'Primorsko-Goranska', 'Licko-Senjska', 'Zadarska', 'Šibensko-Kninska', 'Splitsko-Dalmatinska',
                                   'Dubrovacko-Neretvanska', 'Karlovacka', 'Sisacko-Moslavacka')) or
            (a3 == 'ESP' and r == 'Cataluña'))


def nap_core_d(a3, pn, d):
    if a3 == 'DEU' and pn in NAP_DEU_IN:
        return NAP_DEU_IN[pn](d)
    if a3 == 'AUT' and pn in ('Kärnten', 'Tirol'):
        return d in NAP_AUT_IN
    return None


def nap_client(a3, n, r):
    return ((a3 == 'ITA' and (r in ('Lombardia', 'Veneto', 'Emilia-Romagna', 'Marche', 'Trentino-Alto Adige', 'Friuli-Venezia Giulia',
                                    'Abruzzo', 'Molise', 'Campania', 'Apulia', 'Basilicata', 'Calabria') or n in ('Novara', 'Verbano-Cusio-Ossola'))
             and n not in ('Parma', 'Piacenza', 'Trieste', 'Gorizia')) or
            (a3 == 'DEU' and n not in ('Saarland', 'Bremen', 'Hamburg', 'Brandenburg', 'Berlin', 'Schleswig-Holstein')) or
            (a3 == 'POL' and n in ('Masovian', 'Łódź', 'Greater Poland', 'Kuyavian-Pomeranian', 'Lublin', 'Świętokrzyskie', 'Lesser Poland', 'Podlachian')) or
            (a3 == 'CHE' and n not in ('Genève', 'Valais', 'Jura')) or (a3 == 'ESP' and r != 'Cataluña' and r not in ('Canary Is.', 'Ceuta', 'Melilla')))


def nap_client_d(a3, pn, d):
    if a3 == 'DEU' and pn in NAP_DEU_IN and pn != 'Schleswig-Holstein':   # the rest: Berg, Westphalia, the Rhine Confederation
        return not NAP_DEU_IN[pn](d)
    return None


def claim(coords, a3s, base=lambda a3, n, r: False):
    """A border drawn as a lon/lat outline: the provinces it covers (base() adds whole ones), and where it cuts a
    province with districts, the districts with most of their area inside."""
    from shapely.geometry import Polygon as _P
    zone = _P(coords).buffer(0)
    g = modern(base)
    inprov = set(g['prov'])
    by_prov = defaultdict(list)
    for d, (_, _, i) in districts.items():
        by_prov[i].append(d)
    for i, (pp, pg) in enumerate(provs):
        if pp['a3'] not in a3s or i in inprov or not pg.intersects(zone):
            continue
        ds = by_prov.get(i)
        if not ds:
            if pg.intersection(zone).area > 0.5 * pg.area:
                g['prov'].append(i)
            continue
        inside = [d for d in ds if dgeom[d].intersection(zone).area > 0.5 * dgeom[d].area]
        if len(inside) == len(ds):
            g['prov'].append(i)
        else:
            g['plus'] += inside
    return g


# The Republic of Texas as it claimed itself (1836-45): today's Texas, and from El Paso up the Rio Grande to its
# source, north to the 42nd parallel, back down to the source of the Arkansas, along the Arkansas to the 100th
# meridian and south to the Red River (the Adams-Onis line). The rivers are traced through their main towns.
TEXAS_CLAIM = [(-106.53, 31.78), (-106.75, 34.0), (-106.65, 35.1), (-106.15, 35.9), (-105.85, 36.4), (-105.75, 37.0),
               (-105.95, 37.5), (-106.6, 37.7), (-107.3, 37.8), (-107.3, 42.0), (-106.3, 42.0), (-106.3, 39.25),
               (-106.0, 38.53), (-105.24, 38.44), (-104.6, 38.27), (-103.54, 38.0), (-102.62, 38.09), (-101.5, 38.0),
               (-100.87, 37.97), (-100.0, 37.75), (-100.0, 34.56), (-100.0, 32.0), (-104.0, 31.0), (-106.53, 31.78)]


def isn(*xs):
    return lambda n, par: n in xs


def under(*xs, also=()):
    """The named states, anything the atlas lists under them, names ending in (X), and `also`."""
    sfx = tuple(f'({x})' for x in xs)
    return lambda n, par: n in xs or par in xs or n.endswith(sfx) or n in also


UK_COLONIES = ('Canada', 'Australia', 'New Zealand', 'Union of South Africa', 'Dominion of Newfoundland', 'British Raj', 'Nigeria',
               'Kenya', 'Sudan', 'Malaysia', 'Egypt', 'British Somaliland', 'Bahamas', 'Hong Kong', 'Gold Coast', 'Uganda',
               'Northern Rhodesia', 'Southern Rhodesia', 'Nyasaland', 'Bechuanaland', 'Basutoland', 'Swaziland', 'Sierra Leone',
               'Gambia', 'Burma', 'Ceylon', 'Jamaica', 'British Guiana', 'British Honduras', 'Cyprus', 'Malta', 'Aden', 'Fiji',
               'Tanganyika Territory', 'Zanzibar', 'Transjordan', 'Kuwait', 'Bahrain', 'Qatar', 'Trucial Oman', 'Muscat and Oman',
               'Papua', 'Trinidad and Tobago', 'Brunei', 'Sarawak', 'North Borneo')

PRESETS = [
    ('roman', 'Roman Empire', 'AD 1', 1, 'ad1', 'Rome under Augustus, the Mediterranean as an inner sea.',
     [('Roman Empire', from_atlas('ad1', isn('Roman Empire'))), ('Client kingdoms', from_atlas('ad1', lambda n, p: p == 'Roman Empire'))]),
    ('byzantine', 'Eastern Roman Empire', '500', 500, '500', 'The Roman Empire in the east, a generation before Justinian.',
     [('Eastern Roman Empire', from_atlas('500', isn('Eastern Roman Empire')))]),
    ('abbasid', 'Abbasid Caliphate', '800', 800, '800', 'The caliphate of Harun al-Rashid, from Tunisia to Central Asia.',
     [('Abbasid Caliphate', from_atlas('800', isn('Abbasid Caliphate')))]),
    ('carolingian', 'Carolingian Empire', '800', 800, '800', 'Charlemagne, crowned emperor in Rome on Christmas Day 800.',
     [('Carolingian Empire', from_atlas('800', isn('Carolingian Empire')))]),
    ('mongol', 'Mongol Empire', '1279', 1279, '1279', 'The four khanates of the Mongol Empire at its greatest extent.',
     [('The four khanates', from_atlas('1279', isn('Great Khanate', 'Chagatai Khanate', 'Ilkhanate', 'Khanate of the Golden Horde'))),
      ('Vassals', from_atlas('1279', lambda n, p: p == 'Mongol Empire' and n not in ('Great Khanate', 'Chagatai Khanate', 'Ilkhanate', 'Khanate of the Golden Horde')))]),
    ('hre', 'Holy Roman Empire', '1500', 1500, '1500', 'The empire of Maximilian I, from the Low Countries to northern Italy.',
     [('Holy Roman Empire', from_atlas('1500', isn('Holy Roman Empire')))]),
    ('inca', 'Inca Empire', '1500', 1500, '1500', 'Tawantinsuyu along the Andes, a generation before Pizarro.',
     [('Inca Empire', from_atlas('1500', isn('Inca Empire')))]),
    ('spanish', 'Spanish Empire', '1600', 1600, '1600', 'Philip III: Spain, its American viceroyalties and, through the Iberian Union, Portugal.',
     [('Spain and its colonies', from_atlas('1600', lambda n, p: n == 'Spain' or p == 'Spanish Habsburg' or n.endswith('(Spain)'))),
      ('Portugal and its colonies (Iberian Union)', from_atlas('1600', under('Portugal')))]),
    ('ottoman', 'Ottoman Empire', '1600', 1600, '1600', 'The Ottomans near their height, from Hungary to the Persian Gulf.',
     [('Ottoman Empire', from_atlas('1600', isn('Ottoman Empire')))]),
    ('mughal', 'Mughal Empire', '1700', 1700, '1700', 'Aurangzeb\'s empire, the richest state on Earth by some estimates.',
     [('Mughal Empire', from_atlas('1700', isn('Mughal Empire')))]),
    ('british1776', 'British Empire', '1776', 1776, '1783', 'Britain on the eve of American independence, with the Thirteen Colonies (map from 1783 data).',
     [('British Empire', from_atlas('1783', under('United Kingdom', also=('British East India Company', 'Quebec', "Rupert's Land", 'Bengal')))),
      ('Thirteen Colonies', from_atlas('1783', isn('United States')))]),
    ('qing', 'Qing Empire', '1800', 1800, '1800', 'China under the Qianlong and Jiaqing emperors.',
     [('Qing Empire', from_atlas('1800', isn('Qing Empire')))]),
    ('napoleon', 'Napoleonic Empire', '1812', 1812, None, 'The French Empire at its peak, before the invasion of Russia, department by department: from Hamburg and Lübeck to Rome and Dalmatia.',
     [('French Empire', modern_d(nap_core, nap_core_d)), ('Client states', modern_d(nap_client, nap_client_d))]),
    ('mexico1822', 'Mexican Empire', '1822', 1822, None, 'Agustín I\'s empire: New Spain from Oregon to Costa Rica. Built from modern provinces.',
     [('Mexican Empire', modern(lambda a3, n, r: a3 in ('MEX', 'GTM', 'SLV', 'HND', 'NIC', 'CRI') or
                                    (a3 == 'USA' and n in ('California', 'Nevada', 'Utah', 'Arizona', 'New Mexico', 'Texas', 'Colorado'))))]),
    ('csa', 'Confederate States', '1861', 1861, '1861', 'The eleven seceded states (and West Virginia, which split from Virginia in 1863).',
     [('Confederate States', from_atlas('1861', isn('Confederate States')))]),
    ('russia1914', 'Russian Empire', '1914', 1914, '1914', 'The empire of Nicholas II on the eve of the First World War.',
     [('Russian Empire', from_atlas('1914', under('Russian Empire', also=('Grand Duchy of Finland',))))]),
    ('austria1914', 'Austria-Hungary', '1914', 1914, '1914', 'The Dual Monarchy of Franz Joseph.',
     [('Austria-Hungary', from_atlas('1914', isn('Austria-Hungary')))]),
    ('german1914', 'German Empire', '1914', 1914, '1914', 'The Kaiserreich and its colonies in Africa and the Pacific.',
     [('German Empire', from_atlas('1914', isn('German Empire'))), ('Colonies', from_atlas('1914', lambda n, p: p == 'German Empire'))]),
    ('ottoman1914', 'Ottoman Empire', '1914', 1914, '1914', 'The last years of the Ottoman Empire.',
     [('Ottoman Empire', from_atlas('1914', isn('Ottoman Empire')))]),
    ('british1920', 'British Empire', '1920', 1920, '1920', 'The largest empire in history, after the First World War.',
     [('United Kingdom and colonies', from_atlas('1920', lambda n, p: n == 'United Kingdom' or p == 'United Kingdom' or n.endswith(('(UK)', '(GB)')) or n in UK_COLONIES and n not in ('Canada', 'Australia', 'New Zealand', 'Union of South Africa', 'Dominion of Newfoundland'))),
      ('Dominions', from_atlas('1920', isn('Canada', 'Australia', 'New Zealand', 'Union of South Africa', 'Dominion of Newfoundland')))]),
    ('france1930', 'French colonial empire', '1930', 1930, '1930', 'France and its empire between the wars.',
     [('France', from_atlas('1930', isn('France'))), ('Colonies and mandates', from_atlas('1930', lambda n, p: p == 'France' or n.endswith('(France)') or n.startswith('French ')))]),
    ('japan1939', 'Empire of Japan', '1939', 1939, '1939', 'Japan with Korea, Taiwan and its Pacific mandate, at war in China.',
     [('Empire of Japan', from_atlas('1939', under('Empire of Japan', also=('Manchukuo', 'Japan'))))]),
    ('ussr', 'Soviet Union', '1989', 1989, '1989', 'The USSR in its last years. Add the Warsaw Pact to see the whole Eastern Bloc.',
     [('Soviet Union', from_atlas('1989', isn('Soviet Union'))),
      ('Warsaw Pact', from_atlas('1989', isn('Poland', 'East Germany', 'Czechoslovakia', 'Hungary', 'Romania', 'Bulgaria')))]),
    ('yugoslavia', 'Yugoslavia', '1989', 1989, '1989', 'Tito\'s federation, two years before it broke apart.',
     [('Yugoslavia', from_atlas('1989', isn('Yugoslavia')))]),

    ('parthian', 'Parthian Empire', 'AD 1', 1, 'ad1', 'Rome\'s great rival in the east, from the Euphrates to the Indus.',
     [('Parthian Empire', from_atlas('ad1', isn('Parthian Empire')))]),
    ('gupta', 'Gupta Empire', '500', 500, '500', 'The golden age of classical India, in its last decades.',
     [('Gupta Empire', from_atlas('500', isn('Gupta Empire')))]),
    ('tang', 'Tang Empire', '800', 800, '800', 'China under the Tang, after the An Lushan rebellion.',
     [('Tang Empire', from_atlas('800', isn('Tang Empire')))]),
    ('kievan', 'Kievan Rus\'', '1066', 1066, '1066', 'The Rus\' principalities ruled from Kyiv.',
     [('Kievan Rus\'', from_atlas('1066', isn('Kievan Rus')))]),
    ('seljuk', 'Seljuk Empire', '1066', 1066, '1066', 'The Great Seljuks, five years before Manzikert.',
     [('Seljuk Empire', from_atlas('1066', isn('Seljuk Empire')))]),
    ('khmer', 'Khmer Empire', '1066', 1066, '1066', 'The empire of Angkor across mainland Southeast Asia.',
     [('Khmer Empire', from_atlas('1066', isn('Khmer Empire')))]),
    ('mali', 'Mali Empire', '1279', 1279, '1279', 'The empire of Sundiata\'s heirs, a generation before Mansa Musa.',
     [('Mali Empire', from_atlas('1279', isn('Mali')))]),
    ('timurid', 'Timurid Empire', '1492', 1492, '1492', 'Tamerlane\'s successors in Persia and Central Asia.',
     [('Timurid Emirates', from_atlas('1492', isn('Timurid Emirates')))]),
    ('ming', 'Ming Empire', '1500', 1500, '1500', 'China under the Hongzhi Emperor.',
     [('Ming Empire', from_atlas('1500', isn('Ming Chinese Empire')))]),
    ('aztec', 'Aztec Empire', '1500', 1500, '1500', 'The Triple Alliance of Tenochtitlan, two decades before Cortés.',
     [('Aztec Empire', from_atlas('1500', isn('Aztec Empire')))]),
    ('kalmar', 'Kalmar Union', '1500', 1500, '1500', 'Denmark, Norway and Sweden under one crown.',
     [('Kalmar Union', from_atlas('1500', isn('Kalmar Union')))]),
    ('venice', 'Republic of Venice', '1500', 1500, '1500', 'The Serenissima, from the Veneto down the Adriatic.',
     [('Republic of Venice', from_atlas('1500', isn('Venice')))]),
    ('songhai', 'Songhai Empire', '1530', 1530, '1530', 'The largest state in West African history, under the Askia dynasty.',
     [('Songhai Empire', from_atlas('1530', isn('Songhai')))]),
    ('polandlithuania', 'Poland-Lithuania', '1600', 1600, '1600', 'The Commonwealth of Both Nations, from the Baltic to the Black Sea steppe.',
     [('Poland-Lithuania', from_atlas('1600', isn('Poland-Lithuania')))]),
    ('safavid', 'Safavid Empire', '1600', 1600, '1600', 'Persia under Shah Abbas the Great.',
     [('Safavid Empire', from_atlas('1600', isn('Safavid Empire')))]),
    ('sweden', 'Swedish Empire', '1650', 1648, '1650', 'Sweden as a great power after the Thirty Years\' War.',
     [('Swedish Empire', from_atlas('1650', isn('Sweden')))]),
    ('dutch', 'Dutch Empire', '1700', 1700, '1700', 'The Dutch Republic and the trading empire of the VOC.',
     [('Dutch Republic', from_atlas('1700', isn('Dutch Republic'))),
      ('Colonies', from_atlas('1700', lambda n, p: n not in ('Dutch Brazil', 'New Amsterdam') and (p == 'Netherlands' or n.startswith('Dutch ') or n.endswith(('(Dutch)', '(Netherlands)')))))]),
    ('austria1815', 'Austrian Empire', '1815', 1815, '1815', 'The Habsburg empire of Metternich after the Congress of Vienna.',
     [('Austrian Empire', from_atlas('1815', isn('Austrian Empire')))]),
    ('persia1815', 'Qajar Persia', '1815', 1815, '1815', 'Persia before it lost the Caucasus to Russia in 1828.',
     [('Persia', from_atlas('1815', isn('Persia')))]),
    ('centralamerica', 'Federal Republic of Central America', '1823', 1823, None, 'The union of the five Central American states after independence. Built from modern provinces.',
     [('Central America', modern(lambda a3, n, r: a3 in ('GTM', 'SLV', 'HND', 'NIC', 'CRI')))]),
    ('grancolombia', 'Gran Colombia', '1825', 1825, None, 'Bolívar\'s republic: Colombia, Venezuela, Ecuador and Panama. Built from modern provinces.',
     [('Gran Colombia', modern(lambda a3, n, r: a3 in ('COL', 'VEN', 'ECU', 'PAN')))]),
    ('texas', 'Republic of Texas', '1836', 1836, None, 'The Lone Star Republic within the borders it claimed: today\'s Texas, and up the Rio Grande to its source and north to Wyoming. It held only the eastern part. Built from modern counties.',
     [('Republic of Texas', claim(TEXAS_CLAIM, ('USA',), lambda a3, n, r: a3 == 'USA' and n == 'Texas'))]),
    ('sokoto', 'Sokoto Caliphate', '1861', 1861, '1861', 'The largest state in 19th-century West Africa, founded by Usman dan Fodio.',
     [('Sokoto Caliphate', from_atlas('1861', isn('Sokoto Caliphate')))]),
    ('prussia', 'Kingdom of Prussia', '1871', 1871, None, 'Prussia within the new German Empire, after taking Hanover, Hesse-Kassel and Schleswig-Holstein. Built from modern provinces.',
     [('Kingdom of Prussia', modern(lambda a3, n, r: (a3 == 'DEU' and n in ('Brandenburg', 'Berlin', 'Sachsen-Anhalt', 'Niedersachsen', 'Schleswig-Holstein',
                                                                            'Nordrhein-Westfalen', 'Hessen', 'Rheinland-Pfalz', 'Saarland')) or
                                        (a3 == 'POL' and n in ('West Pomeranian', 'Pomeranian', 'Kuyavian-Pomeranian', 'Greater Poland', 'Lubusz',
                                                               'Lower Silesian', 'Opole', 'Silesian', 'Warmian-Masurian')) or
                                        (a3 == 'RUS' and n == 'Kaliningrad')))]),
    ('brazil1880', 'Empire of Brazil', '1880', 1880, '1880', 'The empire of Pedro II, the last monarchy in the Americas.',
     [('Empire of Brazil', from_atlas('1880', isn('Kingdom of Brazil')))]),
    ('uar', 'United Arab Republic', '1958', 1958, None, 'Egypt and Syria united under Nasser, 1958 to 1961. Built from modern provinces.',
     [('United Arab Republic', modern(lambda a3, n, r: a3 in ('EGY', 'SYR')))]),
]
presets = []
for pid_, title, when, year, key, desc, groups in PRESETS:
    gs, seen, seen_d = [], set(), set()
    for gname, g in groups:  # a later group leaves out what an earlier one already holds
        g = dict(g, prov=[i for i in g['prov'] if i not in seen], plus=[d for d in g['plus'] if d not in seen_d])
        seen.update(g['prov']); seen_d.update(g['plus'])
        if not g['prov'] and not g['plus']:
            print('  EMPTY group', title, gname)
            continue
        gs.append({'name': gname, **g})
    presets.append({'id': pid_, 'title': title, 'when': when, 'year': year, 'snap': key, 'desc': desc, 'groups': gs})
    print(f'{title} {when}:', ' | '.join(f"{g['name']}: {len(g['prov'])} prov +{len(g['plus'])}/-{len(g['minus'])} d ({', '.join(g['names'][:6])}{'…' if len(g['names']) > 6 else ''})" for g in gs))

write = lambda name, obj: json.dump(obj, open(os.path.join(OUT, name), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
wpop = series['population']['OWID_WRL']
write('stats.json', {
    'years': YEARS, 'countries': stats, 'nukes': nukes, 'world': WORLD,
    'worldThen': {'pop': [round(interp(wpop, y)) for y in YEARS], 'gdppc': [round(gdppc_then('OWID_WRL', y)) for y in YEARS]},
    'real': {c: {k: (float(f'{v:.5g}') if isinstance(v, float) else v) for k, v in r.items()} for c, r in real.items()},
    'sources': 'Our World in Data (CC BY 4.0): World Bank (population, GDP, GDP PPP, armed forces), SIPRI (military spending), '
               'Pew Research Center 2025 (religion, 2020), Energy Institute (energy), UN (life expectancy), FAS (nuclear warheads), '
               'Maddison Project Database 2023 (historical GDP per person), HYDE / Gapminder / UN (historical population).',
})
# districts the featured empires draw on, besides those the atlas uses
for p in PRESETS:
    for g in p[6]:
        for d in g[1]['plus'] + g[1]['minus']:
            units['districts'].setdefault(d, districts[d])
write('units.json', units)
presets.sort(key=lambda p: p['year'])
credits_path = os.path.join(OUT, 'emblems', 'credits.json')
credits = load(credits_path) if os.path.exists(credits_path) else {}
for p in presets:  # flags and emblems from tools/fetch_emblems.py
    img = credits.get(p['id'], {}).get('img', p['id'] + '.png')
    if p['id'] in credits and os.path.exists(os.path.join(OUT, 'emblems', img)):
        p['emblem'] = f"data/emblems/{img}"
        p['credit'] = credits[p['id']]
write('presets.json', presets)
for f in ('stats.json', 'units.json', 'presets.json'):
    print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')

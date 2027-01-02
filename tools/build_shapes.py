"""Shapes of the featured empires (and of the same states on the atlas maps), drawn from better sources than the atlas's maps.

The atlas's old maps (historical-basemaps) are coarse before about 1800, so the featured empires take their borders from
Cliopatria (Seshat Global History Databank, CC BY 4.0), as corrected in the Alt History Atlas's data/every-year.json, and
from modern districts where Cliopatria is weaker. Every shape is clipped to today's coastline.

Writes data/shapes/:
  <empire>.json    topology, one shape per layer (property i: the layer's number)
  map-<key>.json   topology of the states on atlas map <key> that Cliopatria draws better (property i: the atlas's nation)
  index.json       per layer: name, [[province, share of its people, share of its area], ...], cities and capitals inside

Usage: python tools/build_shapes.py <alt-history-atlas folder> [presets|maps] [id ...]
Run it after build_empires.py. Needs data/presets.json, data/units.json, data/admin/ and tools/cache/.
"""
import json, math, os, sys
from collections import defaultdict
from multiprocessing import Pool
import shapely
import shapely.prepared
from shapely.geometry import MultiPolygon, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
import topojson as tp
from shape_defs import presets_defs, map_defs
from shape_rest import TRIM
from shape_ohm import find as ohm_find
from shape_rest import EXACT

ATLAS = sys.argv[1]
WHAT = sys.argv[2] if len(sys.argv) > 2 else 'all'
ONLY = set(sys.argv[3:])
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
OUT = os.path.join(DATA, 'shapes')
os.makedirs(OUT, exist_ok=True)
load = lambda *p: json.load(open(os.path.join(*p), encoding='utf-8'))


def polys(g):
    """Only the areas of a geometry."""
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        return g
    return unary_union([q for q in getattr(g, 'geoms', []) if q.geom_type in ('Polygon', 'MultiPolygon')])


fix = lambda g: g if g.is_valid else polys(shapely.make_valid(g))


# ---------------------------------------------------------------- modern units
def decode(t, obj):
    (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
    arcs = []
    for arc in t['arcs']:
        x = y = 0
        pts = []
        for d in arc:
            x += d[0]; y += d[1]
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idxs):
        pts = []
        for i in idxs:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a if not pts else a[1:])
        return pts
    for g in t['objects'][obj]['geometries']:
        ps = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
        out = []
        for rs in ps:
            rs = [ring(r) for r in rs]
            if len(rs[0]) > 3:
                out.append(fix(Polygon(rs[0], [r for r in rs[1:] if len(r) > 3])))
        yield g['properties'], unary_union(out) if out else Polygon()


provs = list(decode(load(DATA, 'provinces.topo.json'), 'provinces'))
pidx = {p['id']: i for i, (p, _) in enumerate(provs)}
units_json = load(DATA, 'units.json')
snaps = {s['key']: s for s in load(DATA, 'atlas.json')['snapshots']}
nations = [n['name'] for n in load(DATA, 'atlas.json')['nations']]
presets = {p['id']: p for p in load(DATA, 'presets.json')}
by_a3 = defaultdict(list)
for i, (p, _) in enumerate(provs):
    by_a3[p['a3']].append(i)
ptree = STRtree([g for _, g in provs])
_admin = {}


def admin(a3):
    """Districts of a country: province index -> [(id, name, people, shape)]."""
    if a3 not in _admin:
        _admin[a3] = defaultdict(list)
        path = os.path.join(DATA, 'admin', f'{a3}-3.topo.json')
        if os.path.exists(path):
            for p, g in decode(load(path), 'u'):
                if p['p'] in pidx and not g.is_empty:
                    _admin[a3][pidx[p['p']]].append((p['id'], p['n'], p.get('pop', 0), g))
    return _admin[a3]


_country = {}


def units_of(a3):
    return [provs[i][1] for i in by_a3[a3]]


def country(*codes):
    for c in codes:
        if c not in _country:
            _country[c] = unary_union([provs[i][1] for i in by_a3[c]]).buffer(0)
    return unary_union([_country[c] for c in codes])


def provinces(a3, *names, but=()):
    """Provinces of a country by name (all of them if no name is given)."""
    have = {provs[i][0]['n'] for i in by_a3[a3]}
    assert set(names) | set(but) <= have, (a3, (set(names) | set(but)) - have, sorted(have))
    return unary_union([provs[i][1] for i in by_a3[a3] if (not names or provs[i][0]['n'] in names) and provs[i][0]['n'] not in but])


def districts(a3, province, *names, but=()):
    i = next(i for i in by_a3[a3] if provs[i][0]['n'] == province)
    rows = admin(a3)[i]
    hit = lambda n, q: n == q or n.split(',')[0] == q or n.split(' (')[0] == q
    for q in (*names, *but):
        assert any(hit(r[1], q) for r in rows), (province, q, sorted(r[1] for r in rows))
    return unary_union([r[3] for r in rows if (not names or any(hit(r[1], q) for q in names)) and not any(hit(r[1], q) for q in but)])


# ---------------------------------------------------------------- Cliopatria
clio = load(ATLAS, 'data', 'every-year.json')
Q = clio['q']
_ring, _row = {}, {}
TRANSOXIANA = Polygon([(60, 36.5), (72, 36.5), (72, 39.6), (69.6, 40.2), (68.7, 40.9), (67.9, 41.2), (66, 42), (64, 43.3), (61, 43.7), (60, 43.7)])


def cring(r):
    if r not in _ring:
        pts = []
        for s in clio['rings'][r]:
            a = clio['arcs'][s if s >= 0 else ~s]
            x = y = 0
            q = []
            for i in range(0, len(a), 2):
                x += a[i]; y += a[i + 1]
                q.append((x / Q, y / Q))
            q = q[::-1] if s < 0 else q
            pts.extend(q if not pts else q[1:])
        _ring[r] = fix(Polygon(pts)) if len(pts) > 3 else Polygon()
    return _ring[r]


def raw(k):
    g = Polygon()
    for r in sorted((cring(r) for r in clio['rows'][k][6]), key=lambda q: -q.area):   # a ring inside another is a hole
        g = g.symmetric_difference(r)
    return polys(g).buffer(0)


def rowshape(k):
    if k not in _row:
        _row[k] = mend(k, raw(k))
    return _row[k]


def mend(k, g):
    """Cliopatria files Samarkand and Bukhara under the Kazakh Khanate from 1475, but Timur's heirs held them until the Uzbeks
    came in 1500: the land south of the Syr Darya goes back to the Timurids. (Tashkent had passed to the Moghuls by 1485.)"""
    name, a, z = clio['states'][clio['rows'][k][0]][0], *clio['rows'][k][1:3]
    if z < 1475 or a >= 1500:
        return g
    if name == 'Kazakh Khanate':
        return polys(g.difference(TRANSOXIANA)).buffer(0)
    if name == 'Timurid Empire':
        lost = [raw(j) for j, n, _ in rows_at(max(a, 1475)) if n == 'Kazakh Khanate']
        return polys(unary_union([g] + [q.intersection(TRANSOXIANA) for q in lost])).buffer(0)
    return g


def rows_at(year):
    return [(k, clio['states'][r[0]][0], r) for k, r in enumerate(clio['rows']) if r[1] <= year <= r[2]]


def C(year, *names):
    """Land of the named Cliopatria states in a year."""
    rows = rows_at(year)
    have = {n for _, n, _ in rows}
    assert set(names) <= have, (year, set(names) - have)
    return unary_union([rowshape(k) for k, n, _ in rows if n in names])


def realm(year, empire):
    """All states Cliopatria files under an empire in a year."""
    k = [e[0] for e in clio['empires']].index(empire)
    return unary_union([rowshape(i) for i, _, r in rows_at(year) if r[3] == k])


_cover = {}


def cover(year):
    """Everything any state holds that year."""
    if year not in _cover:
        _cover[year] = unary_union([rowshape(k) for k, _, _ in rows_at(year)])
    return _cover[year]


# ---------------------------------------------------------------- the atlas's own shapes
def before(pid, layer=None):
    """A featured empire as the atlas has it, by provinces and districts."""
    out = []
    for g in presets[pid]['groups']:
        if layer in (None, g['name']):
            out.append(unary_union([provs[i][1] for i in g['prov']] + [district(d) for d in g['plus']])
                       .difference(unary_union([district(d) for d in g['minus']])))
    assert out, (pid, layer)
    return unary_union(out)


_true = {}


def on_map(key, *names):
    """States as the atlas's map draws them: real shape where it has one."""
    if key not in _true:
        t = load(DATA, 'true', f'{key}.json')['t']
        _true[key] = {nations[p['i'] - 1]: g for p, g in decode(t, 's')}
    out = []
    for n in names:   # a state made of whole provinces has no shape of its own there
        out.append(_true[key][n] if n in _true[key] else unary_union([provs[i][1] for i, o in enumerate(snaps[key]['owners']) if o and nations[o - 1] == n]))
        assert not out[-1].is_empty, (key, n)
    return unary_union(out)


_dist = {}


def district(d):
    a3 = d.split('-')[0]
    if a3 not in _dist:
        _dist[a3] = {r[0]: r[3] for rows in admin(a3).values() for r in rows}
    return _dist[a3][d]


# ---------------------------------------------------------------- finishing a shape
def local(g, near, pad=0.3):
    """The part of a big shape around a small one: cutting against that is far quicker."""
    x0, y0, x1, y1 = near.bounds
    b = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    try:
        return fix(polys(shapely.clip_by_rect(g, *b)))
    except shapely.errors.GEOSException:   # it can trip over a sliver at the edge
        return polys(g.intersection(shapely.box(*b)))


def parts(g):
    return [q for q in getattr(g, 'geoms', [g]) if not q.is_empty]


def solid(g):
    """Without the slivers a cut leaves behind."""
    return unary_union([q for q in parts(polys(g)) if not q.buffer(-0.01, quad_segs=1).is_empty])


def coastal(q):
    """Whether a piece of land touches the sea."""
    ring = q.buffer(0.02, quad_segs=1)
    return ring.difference(unary_union([local(provs[k][1], ring, 0.01) for k in ptree.query(ring)])).area > 0.15 * (ring.area - q.area)


_pieces = {}


def pieces(i):
    """A province's districts, and whatever land of it the district files leave out (most of Aswan, for one), so that none is lost."""
    if i not in _pieces:
        pg, ds = provs[i][1], [r[3] for r in admin(provs[i][0]['a3']).get(i, [])]
        rest = polys(pg.difference(unary_union(ds).buffer(0.01, quad_segs=1))) if ds else pg
        _pieces[i] = ds + [q.buffer(0.01, quad_segs=1).intersection(pg) for q in parts(rest) if q.area > 0.004 and not q.buffer(-0.03, quad_segs=1).is_empty] if ds else [pg]
    return _pieces[i]


def finish(g, year=None, never=None):
    """Clip to the land, and square it with modern units: a border within a hair of a modern one follows it, coasts and
    islands follow the real shore. `year`: a Cliopatria year; the shore and small islands its coarse coastline leaves
    out then go to the shape beside them. `never`: land to keep out."""
    g = polys(g).buffer(0)
    out, near = [], g.simplify(0.02).buffer(0.25, quad_segs=2)
    pn, pin = shapely.prepared.prep(near), shapely.prepared.prep(g)
    others = cover(year) if year else None
    for i in ptree.query(near):
        p, pg = provs[i]
        if p['a3'] == 'ATA' or not pn.intersects(pg):
            continue
        if pin.contains(pg):
            out.append(pg); continue
        gl = local(g, pg)
        if pg.intersection(gl).area > 0.985 * pg.area:
            out.append(pg); continue
        pgl = shapely.prepared.prep(gl)
        free = polys(pg.difference(local(others, pg))) if year else Polygon()
        for ug in pieces(i):
            if not ug.area or not pn.intersects(ug):
                continue
            if pgl.contains(ug):
                out.append(ug); continue
            part = polys(ug.intersection(gl)) if pgl.intersects(ug) else Polygon()
            s = part.area / ug.area
            if s > 0.97:
                out.append(ug); continue
            part = solid(part) if s > 0.02 else Polygon()
            if not free.is_empty and not gl.is_empty and ug.intersects(free):
                for q in parts(polys(ug.intersection(free))):
                    if q.distance(gl) < 0.12 and (q.area < 0.12 or q.buffer(-0.1, quad_segs=1).is_empty) and coastal(q) and (
                            q.length < 4 or not q.buffer(-0.1, quad_segs=1).is_empty or q.intersection(local(g, q, 0.5).buffer(0.25, quad_segs=1)).area > 0.5 * q.area):   # not a long strip that only starts beside it
                        part = unary_union([part, q])
            if not part.is_empty:
                out.append(part)
    o = polys(unary_union(out).buffer(0.012, quad_segs=1).buffer(-0.012, quad_segs=1).buffer(0))   # close hairline gaps between units
    # gaps between districts, and small lakes, inside the shape
    keep = []
    for q in parts(o):
        if q.area > 0.0004:
            keep.append(Polygon(q.exterior, [r for r in q.interiors if Polygon(r).area > 1.4 or
                                             (Polygon(r).area > 0.004 and Polygon(r).intersection(local(g, Polygon(r))).area < 0.5 * Polygon(r).area)]))
    o = unary_union(keep)
    slits = o.buffer(0.04, quad_segs=1).buffer(-0.04, quad_segs=1).difference(o)
    o = unary_union([o] + [q for q in parts(polys(slits)) if q.area > 0.0004 and not coastal(q) and pin.contains(q.representative_point())])
    if never is not None:
        o = polys(o.difference(never.buffer(0.01, quad_segs=1)))
    return polys(o.buffer(0))


cities = units_json['cities']
places = load(HERE, 'cache', 'ne_10m_populated_places_simple.geojson')['features']
spot = {}
for f in places:
    p = f['properties']
    spot[(p['name'], int(p['pop_max']))] = Point(p['longitude'], p['latitude'])
cap_spot = {}
for f in places:
    p = f['properties']
    if 'Admin-0 capital' in (p.get('featurecla') or ''):
        cap_spot.setdefault(p['adm0_a3'], Point(p['longitude'], p['latitude']))


def tally(g):
    """Shares of each province's people and area, and the cities and capitals inside."""
    rows, box = [], shapely.prepared.prep(g)
    for i in sorted(ptree.query(g)):
        p, pg = provs[i]
        if not box.intersects(pg):
            continue
        if box.contains(pg):
            rows.append([int(i), 1, 1]); continue
        gl = local(g, pg)
        a = pg.intersection(gl).area / pg.area if pg.area else 0
        if a < 0.003:
            continue
        if a > 0.995:
            rows.append([int(i), 1, 1]); continue
        w = a
        ds = admin(p['a3']).get(i, [])
        if sum(r[2] for r in ds) > 0:
            w = sum(r[2] * r[3].intersection(gl).area / r[3].area for r in ds if box.intersects(r[3]) and r[3].area) / sum(r[2] for r in ds)
        rows.append([int(i), round(min(1, w), 3), round(a, 3)])
    grown = shapely.prepared.prep(g.simplify(0.01).buffer(0.04, quad_segs=2))
    return {'p': rows, 'c': [k for k, c in enumerate(cities) if grown.contains(spot[(c[0], c[1])])],
            'k': [c for c in units_json['capitals'] if c in cap_spot and grown.contains(cap_spot[c])]}


def write(name, shapes):
    feats = []
    for i, g in shapes.items():
        g = g.simplify(0.008)
        g = polys(g.buffer(0))
        g = MultiPolygon([orient(q, -1.0) for q in getattr(g, 'geoms', [g])])
        feats.append({'type': 'Feature', 'properties': {'i': i}, 'geometry': g.__geo_interface__})
    t = tp.Topology({'type': 'FeatureCollection', 'features': feats}, object_name='s', prequantize=1e5, toposimplify=0.006)
    with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(json.loads(t.to_json()), separators=(',', ':')))


km2 = lambda g: sum(q.area * 111.32 ** 2 * math.cos(math.radians(q.centroid.y)) for q in getattr(g, 'geoms', [g]))
def map_states():
    """The atlas's maps: key -> (year, {state: km2 it holds there})."""
    out = {}
    for key, s in snaps.items():
        held = defaultdict(int)
        for i, o in enumerate(s['owners']):
            if o:
                held[nations[o - 1]] += units_json['km2'][i]
        out[key] = (s['year'], held)
    return out


def nearest(year, names):
    """The year closest to this one in which Cliopatria has any of the states."""
    spans = [(r[1], r[2]) for r in clio['rows'] if clio['states'][r[0]][0] in names]
    return min((min(max(year, a), z) for a, z in spans), key=lambda y: abs(y - year))


def clio_states(year):
    return {n: r[4] for _, n, r in rows_at(year)}


ENV = {k: v for k, v in globals().items() if callable(v)}


def do_preset(pid):
    taken, shapes, rows = Polygon(), {}, []
    for i, (name, g, year, *never) in enumerate(presets_defs(ENV)[pid]()):
        g = finish(g, year, *never)
        g = polys(g.difference(taken)) if i else g
        taken = unary_union([taken, g])
        shapes[i] = g
        rows.append({'name': name, **tally(g)})
    write(pid, shapes)
    return pid, rows, ' | '.join(f"{r['name']}: {km2(shapes[i]) / 1000:,.0f}k km2, {len(r['p'])} prov" for i, r in enumerate(rows))


def do_map(key):
    shapes, rows = {}, {}
    for name, year, who, *clip in map_defs(ENV)[key]:
        i = nations.index(name) + 1
        g, never = who() if callable(who) else C(year, *who), None
        if clip:
            keep = shapely.box(*clip[0]) if isinstance(clip[0][0], (int, float)) else Polygon(clip[0]) if isinstance(clip[0][0], tuple) else country(*clip[0]).buffer(0.03, quad_segs=1)
            g = polys(g.intersection(keep))
            if g.is_empty:
                print(key, name, 'nothing inside the cut', flush=True); continue
            never = shapely.box(*g.buffer(0.5, quad_segs=1).bounds).difference(keep)
        if name == 'Austrian Empire' and year and year > 1737:   # Tuscany had a Habsburg duke but was never part of it
            never = shapely.box(9.5, 42, 12.9, 44.45)
            g = g.difference(never)
        shapes[i] = finish(g, year, never)
        rows[i] = tally(shapes[i])
        if year and name != 'Kievan Rus' and abs(year - snaps[key]['year']) > 20:   # borders borrowed from another time: the page says which
            rows[i]['y'] = year
        if callable(who):   # built from modern units: 'x' where that is exact (islands and the like), 'm' where it is a rough guess
            o = ohm_find(name, snaps[key]['year'])
            rows[i]['by'] = 'o' if o else 'x' if name in EXACT else 'm'   # 'o': OpenHistoricalMap, s = what it is based on
            if o and o[1]:
                rows[i]['y'] = o[1]
            if o and o[2]:
                rows[i]['s'] = o[2]
    year, before = snaps[key]['year'], dict(shapes)
    for name, trims in TRIM.items():   # land two states claim but only one held
        i = nations.index(name) + 1
        for a, z, whose in trims:
            js = [nations.index(n) + 1 for n in whose if not callable(n)]
            cuts = [before[j] for j in js if j in before] + [n(ENV) for n in whose if callable(n)]   # a neighbour, or land put together from districts
            if i not in before or not a <= year <= z or not cuts:
                continue
            g = polys(shapes[i].difference(unary_union(cuts).buffer(0.002, quad_segs=1)))
            g = unary_union([q for q in parts(g) if not q.buffer(-0.02, quad_segs=1).is_empty or q.area > 0.98 * min((o.area for o in parts(before[i]) if o.intersects(q)), default=9)])   # no slivers along the cut
            assert not g.is_empty, (key, name)
            shapes[i] = g
            rows[i].update(tally(g))
    write('map-' + key, shapes)
    return key, rows, f'{len(rows)} states'


if __name__ == '__main__':
    path = os.path.join(OUT, 'index.json')
    index = load(path) if os.path.exists(path) else {'presets': {}, 'maps': {}}
    with Pool(min(6, os.cpu_count() or 1)) as pool:   # one empire or map per process at a time
        for part, defs, fn in (('presets', presets_defs(ENV), do_preset), ('maps', map_defs(ENV), do_map)):
            if WHAT not in ('all', part):
                continue
            todo = [k for k in defs if not ONLY or k in ONLY]
            index[part] = {k: v for k, v in index[part].items() if k in defs}
            for key, rows, note in pool.imap_unordered(fn, todo):
                index[part][key] = rows
                print(key, '·', note, flush=True)
                with open(path, 'w', encoding='utf-8') as fh:   # saved as it goes, so a stopped run can be picked up by id
                    json.dump(index, fh, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print('index', os.path.getsize(path) // 1024, 'KB')

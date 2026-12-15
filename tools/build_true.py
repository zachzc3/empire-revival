"""Precise borders: each state's real historical shape, and how it cuts the modern units.

The atlas gives every province (or district) to one state, so a border can only follow those units.
This script goes back to the historical-basemaps polygons the atlas was built from and, for every
map taken straight from them (and the maps the atlas derives from them by rules), writes data/true/<map key>.json with
  t:   a topology of each state's real shape, clipped to today's coastline (drawn instead of the mosaic)
  adj: per state, the units its real border cuts: [[unit, share inside minus share the atlas gives it], ...]
       where unit is a province index or a district id. The page adds these corrections to its sums.

Usage: python tools/build_true.py <natural-earth folder> <historical-basemaps folder> [alt-history-atlas folder]
Needs data/atlas.json, data/provinces.topo.json and data/admin/ (run build_empires.py first).
"""
import glob, json, os, sys
from collections import Counter, defaultdict
import shapely
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
import topojson as tp

NE, HIST = sys.argv[1], sys.argv[2]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'data')
OUT = os.path.join(DATA, 'true')
os.makedirs(OUT, exist_ok=True)
load = lambda p: json.load(open(p, encoding='utf-8'))
def orient_all(g):
    # clockwise outer rings, as d3's spherical maps expect; the page checks again after simplification
    if g.geom_type == 'Polygon':
        return orient(g, -1.0)
    if g.geom_type == 'MultiPolygon':
        return MultiPolygon([orient(p, -1.0) for p in g.geoms])
    return g


fix = lambda g: g if g.is_valid else shapely.make_valid(g).buffer(0)

atlas = load(os.path.join(DATA, 'atlas.json'))
order = [g['properties']['id'] for g in load(os.path.join(DATA, 'provinces.topo.json'))['objects']['provinces']['geometries']]

# provinces (Natural Earth admin-1, as the atlas used) and the land they cover
src = {}
for f in load(os.path.join(NE, 'ne_10m_admin_1_states_provinces.geojson'))['features']:
    if f.get('geometry'):
        src[f['properties']['adm1_code']] = (fix(shape(f['geometry'])).simplify(0.005), f['properties']['adm0_a3'])
prov = [src[i][0] for i in order]
prov_a3 = [src[i][1] for i in order]
prov_name = [g['properties']['n'] for g in load(os.path.join(DATA, 'provinces.topo.json'))['objects']['provinces']['geometries']]
land = unary_union([g for g, a3 in zip(prov, prov_a3) if a3 != 'ATA']).buffer(0)
print('land ready', flush=True)


def decode(path, obj):
    t = load(path)
    sc_, tr = t['transform']['scale'], t['transform']['translate']
    arcs = []
    for arc in t['arcs']:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx; y += dy
            pts.append((x * sc_[0] + tr[0], y * sc_[1] + tr[1]))
        arcs.append(pts)

    def ring(idxs):
        pts = []
        for i in idxs:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a if not pts else a[1:])
        return pts
    for g in t['objects'][obj]['geometries']:
        polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
        parts = []
        for rings in polys:
            try:
                parts.append(Polygon(ring(rings[0]), [ring(r) for r in rings[1:]]).buffer(0))
            except Exception:
                pass
        if parts:
            yield g['properties'], unary_union(parts)


# measuring units: districts where a country has them, provinces elsewhere
pidx = {pid: i for i, pid in enumerate(order)}
dist_of = defaultdict(list)
for path in sorted(glob.glob(os.path.join(DATA, 'admin', '*-3.topo.json'))):
    for props, g in decode(path, 'u'):
        if props['p'] in pidx:
            dist_of[pidx[props['p']]].append((props['id'], g))
units = []   # (ref, province index, geometry)
for i, g in enumerate(prov):
    if prov_a3[i] == 'ATA':
        continue
    if dist_of.get(i):
        units += [(d, i, dg) for d, dg in dist_of[i]]
    else:
        units.append((i, i, g))
utree = STRtree([u[2] for u in units])
uarea = [u[2].area for u in units]
print(len(units), 'units', flush=True)

# maps the atlas derives by rules from neighbouring source maps; their states are matched against these
DERIVED = {'1836': ['1836'], '1861': ['1871', '1815'], '1939': ['1938'], '1949': ['1945'], '1962': ['1960']}
files = {}


def trim(g, cut, w=0.06):
    """Drop the narrow slivers a fix leaves along `cut`, where the source's border and today's differ slightly."""
    rest = g.difference(g.buffer(-w).buffer(w * 1.1))
    thin = [q for q in getattr(rest, 'geoms', [rest]) if not q.is_empty and q.distance(cut) < 1e-6]
    return g.difference(unary_union(thin)) if thin else g


def named_from(fname, *names_):
    gs = [fix(shapely.force_2d(shape(f['geometry']))) for f in load(os.path.join(HIST, f'world_{fname}.geojson'))['features']
          if f.get('geometry') and (f['properties'].get('NAME') or '').strip() in names_]
    return unary_union(gs).buffer(0)


def province(a3, name):
    return unary_union([g for g, a, n in zip(prov, prov_a3, prov_name) if a == a3 and n == name])


def held(key, a3, name):
    """The provinces of country a3 that the atlas gives `name` on map `key`."""
    sn = next(x for x in atlas['snapshots'] if x['key'] == key)
    i_ = [n['name'] for n in atlas['nations']].index(name) + 1
    return unary_union([g for g, a, o in zip(prov, prov_a3, sn['owners']) if a == a3 and o == i_])


# known errors in the source maps: (state that should hold it, the land)
SOURCE_FIXES = {
    # world_1938 gives southern East Prussia to Poland; the border had not moved since 1922. Memel: Germany, March 1939
    '1938': [('Germany', lambda: unary_union([named_from('1930', 'East Prussia'), province('LTU', 'Klaipedos')]).buffer(0)),
             # by 1 September 1939 Slovakia was its own state and Ruthenia was Hungarian
             ('Slovakia', lambda: unary_union([g for g, a in zip(prov, prov_a3) if a == 'SVK']).buffer(0)),
             ('Hungary', lambda: held('1939', 'UKR', 'Hungary'))],
}


def source(fname):
    """A historical-basemaps map: its polygons, the land it covers, and how much of each unit each polygon covers."""
    if fname not in files:
        feats, names = [], []
        for f in load(os.path.join(HIST, f'world_{fname}.geojson'))['features']:
            n = (f['properties'].get('NAME') or '').strip()
            if f.get('geometry') and n:
                g = fix(shapely.force_2d(shape(f['geometry'])))
                if not g.is_empty:
                    feats.append(g); names.append(n)
        for target, add in SOURCE_FIXES.get(fname, []):
            extra = add()
            feats = [trim(g.difference(extra), extra) if g.intersects(extra) else g for g in feats]
            if target not in names:   # a state the source does not draw yet
                feats.append(extra); names.append(target); continue
            j = names.index(target)
            feats[j] = unary_union([feats[j], extra]).buffer(0)
        fcov = []
        for g in feats:
            c = {}
            for k in utree.query(g):
                if units[k][2].intersects(g):
                    a = units[k][2].intersection(g).area
                    if a:
                        c[int(k)] = a
            fcov.append(c)
        allsrc = unary_union(feats).buffer(0)
        files[fname] = {'feats': feats, 'names': names, 'fcov': fcov, 'allsrc': allsrc, 'uncovered': land.difference(allsrc)}
        print('  read', fname, flush=True)
    return files[fname]


ONLY = set(os.environ.get('BUILD_ONLY', '').split(',')) - {''}   # e.g. BUILD_ONLY=1939 rebuilds just that map
for s in atlas['snapshots']:
    if ONLY and s['key'] not in ONLY:
        continue
    src_ = s.get('source', '')
    if src_.startswith('historical-basemaps'):
        fnames = [src_.split('world_')[1]]
    elif s['key'] in DERIVED:
        fnames = DERIVED[s['key']]
    else:
        continue
    owners = s['owners']
    over = {}
    for lay, arr in (s.get('detail') or {}).items():
        for k in range(0, len(arr), 2):
            over[f'{lay}-{arr[k]:04d}'] = arr[k + 1]
    uown = [over.get(u[0], owners[u[1]]) if isinstance(u[0], str) else owners[u[1]] for u in units]
    marea = Counter()
    for k, o in enumerate(uown):
        if o:
            marea[o] += uarea[k]

    # For each state, the source polygons that best match the land the atlas gives it (intersection over union):
    # the polygons that mostly fall on its land, or all polygons of one source name. Below 0.7, keep the mosaic.
    best = {}   # owner -> (iou, fname, feature indices)
    for fname in fnames:
        F = source(fname)
        groups = defaultdict(set)
        for j, c in enumerate(F['fcov']):
            votes = Counter()
            for k, a in c.items():
                if uown[k]:
                    votes[uown[k]] += a
            if votes:
                o, a = votes.most_common(1)[0]
                if a >= 0.5 * sum(votes.values()):
                    groups[('v', o)].add(j)
            groups[('n', F['names'][j])].add(j)
        for (kind, key), J in groups.items():
            inter, gland = Counter(), 0.0
            for j in J:
                for k, a in F['fcov'][j].items():
                    gland += a
                    if uown[k]:
                        inter[uown[k]] += a
            cands = [key] if kind == 'v' else [o for o, _ in inter.most_common(3)]
            for o in cands:
                if not marea[o]:
                    continue
                iou = inter[o] / (gland + marea[o] - inter[o]) if gland else 0
                if iou > best.get(o, (0,))[0]:
                    best[o] = (iou, fname, J)

    geo, adj = {}, {}
    fillers = {}
    for o, (iou, fname, J) in best.items():
        if iou < 0.7:
            continue
        F = source(fname)
        if fname not in fillers:   # land beyond the source's coarse coastline keeps the atlas owner
            fl = defaultdict(list)
            for k in utree.query(F['uncovered']):
                if uown[k] and units[k][2].intersects(F['uncovered']):
                    part = units[k][2].intersection(F['uncovered'])
                    if not part.is_empty:
                        fl[uown[k]].append(part)
            fillers[fname] = fl
        S = unary_union([F['feats'][j] for j in J]).buffer(0)
        rows = []
        for k in utree.query(S):
            u = units[k]
            if not u[2].intersects(S):
                continue
            covered = u[2].intersection(F['allsrc']).area
            if covered < 0.3 * uarea[k]:
                continue  # mostly beyond the source's coastline: keep the atlas owner
            share = min(1.0, u[2].intersection(S).area / covered)
            held = 1 if uown[k] == o else 0
            if (share > 0.97 and held) or (share < 0.03 and not held):
                continue
            d = round(share - held, 3)
            if abs(d) >= 0.03:
                rows.append([u[0], d])
        if rows:
            adj[o] = rows
        clipped = S.intersection(land)
        if fillers[fname].get(o):
            clipped = unary_union([clipped] + fillers[fname][o]).buffer(0)
        if clipped.geom_type == 'GeometryCollection':
            clipped = unary_union([g for g in clipped.geoms if g.geom_type in ('Polygon', 'MultiPolygon')])
        clipped = orient_all(clipped.simplify(0.01))
        if not clipped.is_empty and clipped.geom_type in ('Polygon', 'MultiPolygon'):
            geo[o] = clipped
    fc = {'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'i': o}, 'geometry': g.__geo_interface__}
                                                    for o, g in geo.items()]}
    t = tp.Topology(fc, object_name='s', prequantize=1e5, toposimplify=0.01)
    out = {'t': json.loads(t.to_json()), 'adj': adj}
    path = os.path.join(OUT, s['key'] + '.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
    weak = sum(1 for v in best.values() if v[0] < 0.7)
    print(s['key'], len(geo), 'states precise,', weak, 'left as mosaic,', sum(len(v) for v in adj.values()), 'cut units,', os.path.getsize(path) // 1024, 'KB', flush=True)
MIRROR = sys.argv[3] if len(sys.argv) > 3 else None   # an Alt History Atlas checkout to copy the files into
with open(os.path.join(OUT, 'index.json'), 'w') as fh:
    json.dump(sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f != 'index.json'), fh)
if MIRROR:
    import shutil
    dst = os.path.join(MIRROR, 'data', 'history', 'true')
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(OUT):
        shutil.copy(os.path.join(OUT, f), dst)
    print('copied to', dst)

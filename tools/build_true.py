"""Precise borders: each state's real historical shape, and how it cuts the modern units.

The atlas gives every province (or district) to one state, so a border can only follow those units.
This script goes back to the historical-basemaps polygons the atlas was built from and, for every
map taken straight from them, writes data/true/<map key>.json with
  t:   a topology of each state's real shape, clipped to today's coastline (drawn instead of the mosaic)
  adj: per state, the units its real border cuts: [[unit, share inside minus share the atlas gives it], ...]
       where unit is a province index or a district id. The page adds these corrections to its sums.

Usage: python tools/build_true.py <natural-earth folder> <historical-basemaps folder>
Needs data/atlas.json, data/provinces.topo.json and data/admin/ (run build_empires.py first).
"""
import glob, json, os, sys
from collections import Counter, defaultdict
import shapely
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
import topojson as tp

NE, HIST = sys.argv[1], sys.argv[2]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'data')
OUT = os.path.join(DATA, 'true')
os.makedirs(OUT, exist_ok=True)
load = lambda p: json.load(open(p, encoding='utf-8'))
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

for s in atlas['snapshots']:
    if not s.get('source', '').startswith('historical-basemaps'):
        continue
    fname = s['source'].split('world_')[1]
    owners = s['owners']
    over = {}
    for lay, arr in (s.get('detail') or {}).items():
        for k in range(0, len(arr), 2):
            over[f'{lay}-{arr[k]:04d}'] = arr[k + 1]
    owner_of = lambda u: over.get(u[0], owners[u[1]]) if isinstance(u[0], str) else owners[u[1]]

    # which atlas state each source polygon belongs to: the owner of most of the land it covers
    feats = []
    for f in load(os.path.join(HIST, f'world_{fname}.geojson'))['features']:
        if f.get('geometry') and f['properties'].get('NAME'):
            g = fix(shapely.force_2d(shape(f['geometry'])))
            if not g.is_empty:
                feats.append(g)
    shapes = defaultdict(list)
    for g in feats:
        votes = Counter()
        for k in utree.query(g):
            if units[k][2].intersects(g):
                a = units[k][2].intersection(g).area
                o = owner_of(units[k])
                if o:
                    votes[o] += a
        if votes:
            o, a = votes.most_common(1)[0]
            if a >= 0.5 * sum(votes.values()):
                shapes[o].append(g)

    # the source's coastlines are coarse: shares are measured against the land it covers at all, and the
    # land it misses keeps the atlas owner of the unit it lies in
    allsrc = unary_union(feats).buffer(0)
    uncovered = land.difference(allsrc)
    filler = defaultdict(list)
    for k in utree.query(uncovered):
        u = units[k]
        o = owner_of(u)
        if o and u[2].intersects(uncovered):
            part = u[2].intersection(uncovered)
            if not part.is_empty:
                filler[o].append(part)
    geo, adj = {}, {}
    for o in set(shapes) | set(filler):
        gs = shapes.get(o, [])
        S = unary_union(gs).buffer(0) if gs else Polygon()
        # units this state's real border cuts, with the share inside
        rows = []
        for k in (utree.query(S) if gs else []):
            u = units[k]
            if not u[2].intersects(S):
                continue
            covered = u[2].intersection(allsrc).area
            if covered < 0.3 * uarea[k]:
                continue  # mostly beyond the source's coastline: keep the atlas owner
            share = min(1.0, u[2].intersection(S).area / covered)
            held = 1 if owner_of(u) == o else 0
            if share > 0.97 and held:
                continue
            if share < 0.03 and not held:
                continue
            d = round(share - held, 3)
            if abs(d) >= 0.03:
                rows.append([u[0], d])
        if rows:
            adj[o] = rows
        clipped = S.intersection(land)
        if filler.get(o):
            clipped = unary_union([clipped] + filler[o]).buffer(0)
        if clipped.geom_type == 'GeometryCollection':
            clipped = unary_union([g for g in clipped.geoms if g.geom_type in ('Polygon', 'MultiPolygon')])
        clipped = clipped.simplify(0.01)
        if not clipped.is_empty and clipped.geom_type in ('Polygon', 'MultiPolygon'):
            geo[o] = clipped
    fc = {'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'i': o}, 'geometry': g.__geo_interface__}
                                                    for o, g in geo.items()]}
    t = tp.Topology(fc, object_name='s', prequantize=1e5, toposimplify=0.01)
    out = {'t': json.loads(t.to_json()), 'adj': adj}
    path = os.path.join(OUT, s['key'] + '.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
    print(s['key'], len(geo), 'states,', sum(len(v) for v in adj.values()), 'cut units,', os.path.getsize(path) // 1024, 'KB', flush=True)

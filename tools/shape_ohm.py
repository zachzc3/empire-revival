"""States drawn from OpenHistoricalMap (https://www.openhistoricalmap.org, CC0) where Cliopatria has nothing usable.

Used only where the outline there cites the map it was traced from, or where it is a well-documented European or colonial border;
Joppen's Golconda of 1525 reaches a coast it did not hold in 1492-1500; others there are far too big (Lagos, Imerina), a placeholder circle (Rozvi), or today's
province under an old name (Rajputana, Sind), and are left out: look at an outline before adding it.
Rows are atlas state: [(first atlas year, last, relation, year to name on the page or None, what it was traced from)].
Usage: python tools/shape_ohm.py   fetches the relations into tools/cache/ohm.json (not committed).
"""
import json, os
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache', 'ohm.json')
JOPPEN = "Joppen's map of India in 1525"
MILAN = 'maps of the Duchy of Milan'
HUFFMAN = "T. N. Huffman's work on the Zambezian states"
OHM = {
    'Assam': [(1783, 1815, 2987271, None, None)],
    'Baden': [(1783, 1783, 2683539, None, None), (1800, 1800, 2830880, None, None)],
    'Buganda': [(1900, 1900, 2987142, None, 'a 1911 map')],
    'Futa Toro': [(1861, 1900, 2869648, None, 'a map of the Fula jihad states')],
    'Gondwana': [(1492, 1492, 2847880, 1525, JOPPEN)],
    'Great Zimbabwe': [(1279, 1279, 2914617, None, HUFFMAN)],
    'Gujarat': [(1492, 1492, 2847901, 1525, JOPPEN)],
    'Kandy': [(1783, 1800, 2987092, None, 'an 1805 map')],
    'Lombardy': [(1648, 1715, 2751406, None, 'a 1720 map of the Duchy of Mantua')],
    'Luba': [(1530, 1648, 2959844, 1700, "J. K. Thornton's and T. Q. Reefe's histories"), (1700, 1783, 2959844, None, "J. K. Thornton's and T. Q. Reefe's histories")],
    'Luxembourg': [(1648, 1648, 2831237, None, None), (1700, 1715, 2815497, None, None), (1783, 1783, 2748501, None, None)],
    'Mahra': [(1530, 1700, 2920979, None, 'a map of the Mahra Sultanate')],
    'Massachusetts Bay': [(1648, 1648, 2847776, None, None)],
    'Mecklenburg-Strelitz': [(1783, 1800, 2694809, None, None)],
    'Milan': [(1530, 1600, 2848874, None, MILAN), (1648, 1700, 2848873, None, MILAN), (1715, 1715, 2832183, None, MILAN)],
    'Milano (Austria)': [(1783, 1783, 2830845, None, MILAN)],
    'Modena': [(1648, 1648, 2751112, None, None), (1700, 1800, 2852273, None, None), (1815, 1815, 2747005, None, "Mitchell's 1853 map of northern Italy"), (1836, 1836, 2800111, None, "Mitchell's 1853 map of northern Italy")],
    'Mwenemutapa': [(1492, 1600, 2914587, None, HUFFMAN)],
    'Navarre': [(1066, 1066, 2740064, None, None), (1492, 1500, 2974114, None, None)],
    'Tekrur': [(1715, 1715, 2869648, 1776, 'a map of the Fula jihad states')],
    'Parma': [(1648, 1715, 2750993, None, None), (1783, 1800, 2800011, None, None), (1815, 1836, 2696938, None, None)],
    'Rajastan': [(1492, 1500, 2847898, 1525, JOPPEN)],
}


def shape(rel):
    """The relation's outline as a polygon."""
    global _rels
    if '_rels' not in globals():
        _rels = {e['id']: e for e in json.load(open(CACHE, encoding='utf-8'))['elements']}

    def area(inner):
        ls = [LineString([(p['lon'], p['lat']) for p in m['geometry']]) for m in _rels[rel]['members']
              if m['type'] == 'way' and (m.get('role') == 'inner') == inner and len(m.get('geometry') or []) > 1]
        return unary_union(list(polygonize(unary_union(ls)))) if ls else Polygon()
    g = area(False).difference(area(True))
    assert not g.is_empty, rel
    return g


def find(name, year):
    """(shape, year to name or None, what it was traced from) for an atlas state on a map, or None."""
    for a, z, rel, y, src in OHM.get(name, []):
        if a <= year <= z:
            return rel, y, src


if __name__ == '__main__':
    import urllib.parse, urllib.request
    ids = ','.join(str(i) for i in sorted({r[2] for v in OHM.values() for r in v}))
    q = urllib.parse.urlencode({'data': f'[out:json][timeout:50];relation(id:{ids});out geom;'}).encode()
    req = urllib.request.Request('https://overpass-api.openhistoricalmap.org/api/interpreter', q, {'User-Agent': 'historical-map-build'})
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    data = json.load(urllib.request.urlopen(req, timeout=60))
    json.dump(data, open(CACHE, 'w', encoding='utf-8'))
    print(len(data['elements']), 'outlines')

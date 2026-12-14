"""Download a flag or emblem for every featured empire from Wikimedia Commons.

Writes data/emblems/<preset id>.png or .jpg (160 px wide) and data/emblems/credits.json (file, licence,
author, link). Only freely licensed files are used (public domain or Creative Commons).

Usage: python tools/fetch_emblems.py              (skips presets that already have an emblem)
       python tools/fetch_emblems.py id id ...     (fetch just these again)
       python tools/fetch_emblems.py --force
"""
import json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data', 'emblems')
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'EmpireRevival-build/1.0 (static history site emblem fetcher)'}
API = 'https://commons.wikimedia.org/w/api.php?'

# preset id -> Commons file titles to try in order; 'search:' entries search the File namespace
EMBLEMS = {
    'roman': ['Vexilloid of the Roman Empire.svg'],
    'parthian': ['Flag of Parthian Empire.svg'],
    'byzantine': ['Labarum of Constantine I.svg', 'search:Labarum svg'],
    'gupta': ['Narasimhagupta Baladitya Circa 495-530 CE.jpg'],
    'abbasid': ['Flag of the Abbasid Caliphate.svg', 'search:Abbasid flag svg'],
    'carolingian': ['search:Karolus monogram Charlemagne', 'search:Charlemagne monogram'],
    'tang': ['search:Tang dynasty flag svg', 'search:Tang dynasty banner'],
    'kievan': ['Emblem of Kievan Rus.svg'],
    'seljuk': ['Double-headed eagle of the Sultanate of Rum.svg'],
    'khmer': ['Flag of Cambodia.svg'],
    'mongol': ['search:Mongol Empire flag svg', 'search:Sulde Mongol banner'],
    'mali': ['Catalan Atlas BNF Sheet 6 Mansa Musa (cropped).jpg'],
    'timurid': ['Three annulets symbol of the Timurid Empire.png'],
    'hre': ['Banner of the Holy Roman Emperor (after 1400).svg'],
    'inca': ['Mascaipacha of the Inca Empire.svg', 'Brooklyn Museum - Atahualpa, Fourteenth Inca, 1 of 14 Portraits of Inca Kings - overall.jpg'],
    'ming': ['search:Hongzhi Emperor portrait', 'search:Hongzhi Emperor'],
    'aztec': ['Tenochtitlan Glyph ZP.svg'],
    'kalmar': ['Flag of the Kalmar Union.svg', 'search:Kalmar Union flag'],
    'venice': ['Flag of Most Serene Republic of Venice.svg', 'Flag of the Republic of Venice.svg'],
    'songhai': ['search:Tomb of Askia Gao', 'search:Tomb of Askia'],
    'spanish': ['Flag of Cross of Burgundy.svg'],
    'polandlithuania': ['search:Polish-Lithuanian Commonwealth coat of arms svg', 'search:Herb Rzeczypospolitej Obojga Narodow svg'],
    'safavid': ['search:Safavid flag svg', 'search:Safavid dynasty flag'],
    'ottoman': ['Flag of the Ottoman Empire (1453-1844).svg'],
    'sweden': ['Flag of Sweden.svg'],
    'mughal': ['Alam of the Mughal Empire.svg'],
    'dutch': ['Statenvlag.svg', 'search:Flag of the Dutch Republic svg'],
    'british1776': ['Flag of Great Britain (1707–1800).svg'],
    'qing': ['search:Qing dynasty yellow dragon flag svg', 'Flag of China (1889–1912).svg'],
    'napoleon': ['search:Imperial Standard of Napoleon svg', 'Flag of France (1794–1815, 1830–1958).svg'],
    'austria1815': ['Flag of the Habsburg Monarchy.svg'],
    'persia1815': ['Portraet-af-Fath-Ali-Shah-Qajar.jpg'],
    'mexico1822': ['Flag of Mexico (1821-1823).svg', 'Flag of the Three Guarantees.svg'],
    'centralamerica': ['Flag of the Federal Republic of Central America.svg', 'search:Federal Republic of Central America flag'],
    'grancolombia': ['Flag of Gran Colombia.svg', 'search:Gran Colombia flag svg'],
    'texas': ['Flag of Texas.svg'],
    'csa': ['search:Flag of the Confederate States of America (1861–1863) svg'],
    'sokoto': ['search:Sokoto Caliphate flag svg', 'search:Flag of the Sokoto Caliphate'],
    'prussia': ['Flag of the Kingdom of Prussia (1803-1892).svg'],
    'brazil1880': ['Flag of Brazil (1870–1889).svg', 'Flag of Brazil (1853-1889).svg'],
    'russia1914': ['Flag of Russia.svg'],
    'austria1914': ['Flag of Austria-Hungary (1869-1918).svg'],
    'german1914': ['Flag of Germany (1867–1918).svg'],
    'ottoman1914': ['Flag of the Ottoman Empire (1844–1922).svg'],
    'british1920': ['Flag of the United Kingdom.svg'],
    'france1930': ['Flag of France (1794–1815, 1830–1958).svg'],
    'japan1939': ['Flag of Japan (1870–1999).svg', 'Flag of Japan.svg'],
    'uar': ['Flag of the United Arab Republic (1958–1971).svg', 'Flag of Syria.svg'],
    'ussr': ['Flag of the Soviet Union.svg'],
    'yugoslavia': ['Flag of Yugoslavia (1946-1992).svg', 'search:Flag of SFR Yugoslavia svg'],
}
FREE = re.compile(r'public domain|^pd|cc[- ]?by|cc0|cc[- ]?zero|^attribution', re.I)


def api(**q):
    q.update(format='json', formatversion=2)
    time.sleep(1.0)  # be gentle with the API
    for attempt in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode(q), headers=UA), timeout=60).read())
        except Exception as e:
            print('   waiting:', e, flush=True)
            time.sleep(15 * (attempt + 1))
    raise RuntimeError('Commons API unreachable')


def info(title):
    r = api(action='query', titles='File:' + title, prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=160)
    pages = r.get('query', {}).get('pages', [])
    if not pages or pages[0].get('missing') or not pages[0].get('imageinfo'):
        return None
    ii = pages[0]['imageinfo'][0]
    meta = ii.get('extmetadata', {})
    lic = (meta.get('LicenseShortName', {}).get('value') or '').strip()
    artist = re.sub('<[^>]+>', '', meta.get('Artist', {}).get('value') or '').strip()
    return {'file': title, 'thumb': ii.get('thumburl'), 'page': ii.get('descriptionurl'), 'license': lic, 'author': artist[:120]}


def search(q):
    r = api(action='query', list='search', srnamespace=6, srsearch=q, srlimit=8)
    return [h['title'][5:] for h in r.get('query', {}).get('search', []) if re.search(r'\.(svg|png|jpe?g)$', h['title'], re.I)]


def resolve(cands):
    for c in cands:
        titles = search(c[7:]) if c.startswith('search:') else [c]
        for t in titles:
            i = info(t)
            if i and i['thumb'] and FREE.search(i['license']):
                return i
            print('   skipped', t, '-', i and i['license'] or 'missing', flush=True)
    return None


def main():
    force = '--force' in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    credits_path = os.path.join(OUT, 'credits.json')
    credits = json.load(open(credits_path, encoding='utf-8')) if os.path.exists(credits_path) else {}
    for pid, cands in EMBLEMS.items():
        if only and pid not in only:
            continue
        if pid in credits and not force and not only:
            continue
        i = resolve(cands)
        if not i:
            print(f'{pid:16} NOT FOUND')
            continue
        data = urllib.request.urlopen(urllib.request.Request(i['thumb'], headers=UA), timeout=60).read()
        ext = '.jpg' if re.search(r'\.jpe?g$', i['thumb'], re.I) else '.png'
        for old in ('.png', '.jpg'):
            if os.path.exists(os.path.join(OUT, pid + old)):
                os.remove(os.path.join(OUT, pid + old))
        open(os.path.join(OUT, pid + ext), 'wb').write(data)
        credits[pid] = {'img': pid + ext, **{k: i[k] for k in ('file', 'license', 'author', 'page')}}
        print(f"{pid:16} {i['file']}  [{i['license']}]", flush=True)
        json.dump(credits, open(credits_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        time.sleep(2)


main()

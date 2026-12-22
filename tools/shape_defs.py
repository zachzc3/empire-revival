"""What build_shapes.py draws. C(year, states…) is land from Cliopatria; country/provinces/districts are modern units;
before(empire, layer) is the empire as the atlas has it; on_map(key, states…) is the atlas map's own drawing.
Each empire is a function giving its layers: (name, land, Cliopatria year used to square the coast, or None)."""
import re
from shapely.geometry import Polygon

# Rupert's Land, the Hudson's Bay Company's claim: roughly the land draining to Hudson Bay
RUPERT = Polygon([(-64.5, 60.4), (-65, 58.5), (-67, 55.2), (-68, 53.6), (-70.5, 52.4), (-73, 51.2), (-75.5, 49.2), (-79, 48.2), (-82, 48.2), (-84.5, 48.9),
                  (-86.5, 50), (-89, 50.3), (-90.2, 49.2), (-91, 48.2), (-93, 47.6), (-95.2, 47.2), (-96.6, 45.7), (-98, 46.5), (-99.5, 47.8), (-102, 48.6),
                  (-106, 49.4), (-111, 49.2), (-113.6, 49), (-114.6, 50.4), (-116.6, 51.9), (-116, 53), (-112.5, 54.4), (-109.5, 55), (-106, 56.2),
                  (-103.5, 58), (-103, 60), (-101, 62.5), (-98, 64.5), (-94, 66), (-88, 66.5), (-84, 66), (-80, 63.5), (-74, 62.8)])
# Spanish and then Mexican land under the Adams-Onís Treaty of 1819: the 42nd parallel, the Arkansas and the Red River
ADAMS_ONIS = Polygon([(-125, 42), (-106.35, 42), (-106.35, 39.2), (-106.0, 38.53), (-105.24, 38.44), (-104.6, 38.25), (-103.54, 37.99), (-102.62, 38.09),
                      (-101.75, 37.96), (-100.87, 37.97), (-100.02, 37.75), (-100, 34.56), (-99.2, 34.3), (-98, 34.1), (-97, 33.8), (-95.5, 33.9), (-94.4, 33.6), (-94.04, 33.5),
                      (-94.04, 32), (-93.5, 31), (-93.7, 29.6), (-97, 25.5), (-107, 31), (-118, 32), (-125, 32)])


def presets_defs(env):
    C, realm, country, provinces, districts, before, on_map = (env[k] for k in ('C', 'realm', 'country', 'provinces', 'districts', 'before', 'on_map'))
    union = env['unary_union']
    around = lambda g, d: g.simplify(0.02).buffer(d, quad_segs=1)

    def prussia():
        ger = C(1871, 'German Empire')
        # Germany's other states: districts that were wholly or mostly outside Prussia
        other = union([
            country('LUX', 'FRA'), provinces('DEU', 'Bayern', 'Baden-Württemberg', 'Hamburg', 'Bremen'),
            provinces('DEU', 'Mecklenburg-Vorpommern').difference(districts('DEU', 'Mecklenburg-Vorpommern', 'Vorpommern-Greifswald', 'Vorpommern-Rügen')),
            provinces('DEU', 'Thüringen').difference(districts('DEU', 'Thüringen', 'Eichsfeld', 'Nordhausen', 'Erfurt', 'Unstrut-Hainich-Kreis', 'Suhl')),
            provinces('DEU', 'Sachsen').difference(districts('DEU', 'Sachsen', 'Görlitz')),
            districts('DEU', 'Sachsen-Anhalt', 'Anhalt-Bitterfeld', 'Dessau-Roßlau'),                                   # Anhalt
            districts('DEU', 'Niedersachsen', 'Braunschweig', 'Wolfenbüttel', 'Helmstedt', 'Holzminden',               # Brunswick
                      'Ammerland', 'Cloppenburg', 'Delmenhorst', 'Friesland', 'Oldenburg', 'Oldenburg (Oldenburg)', 'Vechta', 'Wesermarsch',   # Oldenburg
                      'Schaumburg', 'Bremerhaven'),
            districts('DEU', 'Nordrhein-Westfalen', 'Lippe'),
            districts('DEU', 'Hessen', 'Bergstraße', 'Darmstadt', 'Darmstadt-Dieburg', 'Gießen', 'Groß-Gerau', 'Odenwaldkreis', 'Offenbach am Main', 'Offenbach',
                      'Vogelsbergkreis', 'Wetteraukreis', 'Waldeck-Frankenberg'),                                       # Hesse-Darmstadt, Waldeck
            districts('DEU', 'Rheinland-Pfalz', 'Alzey-Worms', 'Mainz', 'Mainz-Bingen', 'Worms',                        # Rhenish Hesse
                      'Bad Dürkheim', 'Donnersbergkreis', 'Frankenthal (Pfalz)', 'Germersheim', 'Kaiserslautern', 'Kusel', 'Landau in der Pfalz',
                      'Ludwigshafen am Rhein', 'Neustadt an der Weinstraße', 'Pirmasens', 'Rhein-Pfalz-Kreis', 'Speyer', 'Südliche Weinstraße',
                      'Südwestpfalz', 'Zweibrücken', 'Birkenfeld'),                                                      # the Bavarian Palatinate, Birkenfeld
            districts('DEU', 'Saarland', 'Saarpfalz-Kreis')])
        east = ger.intersection(around(country('POL', 'RUS', 'LTU'), 0.02)).buffer(-0.03).buffer(0.03)
        return [('Kingdom of Prussia', union([country('DEU'), east, districts('DNK', 'Syddanmark', 'Haderslev', 'Aabenraa', 'Sønderborg', 'Tønder')]).difference(other), None, union([other, country('NLD', 'FRA', 'LUX')]))]

    def spanish():
        # Portugal and its colonies, ruled by the same king from 1580 to 1640
        por = around(country('PRT', 'BRA', 'LKA', 'GNB', 'CPV', 'STP', 'MAC', 'TLS', 'BHR', 'IND', 'AGO', 'MOZ', 'GNQ', 'MYS', 'OMN', 'MAR', 'IDN', 'KEN', 'TZA', 'GHA', 'SEN', 'IRN'), 0.1)
        everything = union([realm(1600, 'Spanish Empire'), realm(1600, 'Portuguese Empire')])
        spain = union([country('ESP'), country('ARG', 'BOL', 'PRY', 'PER', 'COL', 'VEN')])
        por = por.difference(spain)
        return [('Spain and its possessions', everything.difference(por), 1600),
                ('Portugal and its colonies (Iberian Union)', everything.intersection(por), 1600)]

    def mongol():
        all_ = C(1279, 'Mongol Empire')
        vassal = union([all_.intersection(country('KOR')), all_.intersection(on_map('1279', 'Seljuk Caliphate')), on_map('1279', 'Novgorod', 'Ryazan').difference(C(1279, 'Grand Duchy of Lithuania', 'Teutonic Order', 'Principality of Minsk'))]).intersection(Polygon([(0, 20), (180, 20), (180, 70.5), (0, 70.5)]))
        return [('The four khanates', all_.difference(vassal), 1279), ('Vassals', vassal, 1279)]

    def british1920():
        dom = country('CAN', 'AUS', 'NZL', 'ZAF', 'NAM', 'PNG', 'WSM')
        rest = union([realm(1920, 'British Empire'), before('british1920')]).difference(country('LBY', 'IRN', 'TUR', 'GNQ', 'NPL', 'BTN', 'ERI', 'BDI', 'RWA', 'CHN', 'LBN', 'SYR', 'SAU', 'FRA', 'USA'))
        return [('United Kingdom and colonies', rest.difference(around(dom, 0.05)), 1920), ('Dominions', dom, None)]

    def france1930():
        home = provinces('FRA', but=('Guyane française', 'Martinique', 'Guadeloupe', 'La Réunion', 'Mayotte'))
        land = union([realm(1930, 'French Third Republic'), before('france1930'), country('PYF', 'NCL', 'WLF', 'SPM', 'DJI', 'COM'),
                      provinces('FRA', 'Guyane française', 'Martinique', 'Guadeloupe', 'La Réunion', 'Mayotte')])
        return [('France', home, None),
                ('Colonies and mandates', land.difference(union([around(home, 0.05), country('LUX', 'BEL', 'AND', 'DEU', 'GNB', 'GMB', 'GNQ', 'AIA')])), 1930)]

    def german1914():
        ger = C(1914, 'German Empire')

        home = ger.intersection(around(country('DEU', 'POL', 'FRA', 'DNK', 'LTU', 'RUS', 'BEL', 'CZE'), 0.03))

        return [('German Empire', home, 1914), ('Colonies', union([ger.intersection(country('PNG')), country('FSM', 'PLW', 'MHL', 'NRU', 'MNP', 'WSM'), C(1914, 'German Africa')]), 1914)]

    def japan1939():
        core = before('japan1939')
        return [('Empire of Japan', core, None), ('Occupied China', C(1939, 'Empire of Japan').intersection(country('CHN', 'HKG')).difference(around(core, 0.05)), None)]

    def napoleon():
        return [('French Empire', before('napoleon', 'French Empire'), None),
                ('Client states', union([before('napoleon', 'Client states').difference(country('POL')), C(1812, 'Duchy of Warsaw').intersection(country('POL', 'LTU', 'BLR'))]), None)]

    def dutch():
        home = C(1700, 'Dutch Republic').intersection(country('NLD', 'BEL', 'DEU')).intersection(Polygon([(2, 50), (8, 50), (8, 54), (2, 54)]))
        return [('Dutch Republic', home, 1700), ('Colonies', realm(1700, 'Dutch Republic').difference(union([around(home, 0.05), country('FRA')])), 1700)]

    def one(name, year, *who, less=None):
        def f():
            g, out = C(year, *(who or (name,))), less() if less else None
            return [(name, g.difference(out) if less else g, year, out)]
        return f

    def two(name, year, who, name2, who2):
        return lambda: [(name, C(year, *who), year), (name2, C(year, *who2), year)]

    return {
        'roman': two('Roman Empire', 1, ['Roman Empire'], 'Client kingdoms', ['Mauretania', 'Thracian Kingdom', 'Kingdom of Cappadocia', 'Kingdom of Pontus', 'Judea',
                                                                            'Nabataeans', 'Kingdom of Commagene', 'Cimmerian Bosporus']),
        'parthian': two('Parthian Empire', 1, ['Parthian Empire'], 'Vassal kingdoms', ['Kingdom of Osroene', 'Kingdom of Adiabene', 'Kingdom of Gordyene']),
        'byzantine': one('Eastern Roman Empire', 500),
        'gupta': one('Gupta Empire', 500),
        'abbasid': two('Abbasid Caliphate', 800, ['Abbasid Caliphate'], 'Aghlabid Ifriqiya (vassal from 800)', ['Aghlabid Dynasty']),
        'carolingian': two('Carolingian Empire', 800, ['Kingdom of the Franks', 'Papal States'], 'Duchy of Benevento (tributary)', ['Duchy of Benevento']),
        'tang': one('Tang Empire', 800, 'Tang Dynasty'),
        'kievan': one('Kievan Rus\'', 1054, "Kievan Rus'"),
        'seljuk': one('Seljuk Empire', 1066, 'Great Seljuk Empire'),
        'khmer': one('Khmer Empire', 1066),
        'mongol': mongol,
        'mali': one('Mali Empire', 1279),
        'timurid': one('Timurid Emirates', 1492, 'Timurid Empire'),
        'hre': lambda: [('Holy Roman Empire', before('hre').difference(provinces('FRA', 'Haute-Corse', 'Corse-du-Sud')), None)],
        'inca': one('Inca Empire', 1500),
        'ming': one('Ming Empire', 1500, 'Ming Dynasty'),
        'aztec': one('Aztec Empire', 1519, 'Aztec Triple Alliance'),
        'kalmar': one('Kalmar Union', 1500, less=lambda: country('IRL', 'IMN')),
        'venice': one('Republic of Venice', 1500),
        'songhai': one('Songhai Empire', 1530),
        'spanish': spanish,
        'ottoman': two('Ottoman Empire', 1600, ['Ottoman Empire'], 'Vassals (Crimea, the Danubian principalities, Ragusa)', ['Crimean Khanate', 'Principality of Moldavia', 'Republic of Ragusa']),
        'polandlithuania': two('Poland-Lithuania', 1600, ['Polish-Lithuanian Commonwealth'], 'Duchy of Prussia (vassal)', ['Duchy of Prussia']),
        'safavid': one('Safavid Empire', 1600, 'Safavid Dynasty'),
        'sweden': two('Swedish Empire', 1650, ['Swedish Empire'], 'New Sweden', ['New Sweden']),
        'mughal': one('Mughal Empire', 1700),
        'dutch': dutch,
        'british1776': lambda: [('British Empire', union([realm(1776, 'British Empire'), RUPERT, provinces('CAN', 'Québec', 'Ontario', 'New Brunswick', 'Nova Scotia', 'Prince Edward Island', 'Newfoundland and Labrador'),
                                                           # Quebec as the Act of 1774 drew it, and the land west of the colonies closed to settlers in 1763
                                                           provinces('USA', 'Ohio', 'Indiana', 'Illinois', 'Michigan', 'Wisconsin', 'Kentucky', 'Tennessee', 'Alabama', 'Mississippi', 'Florida', 'West Virginia', 'Pennsylvania', 'New York', 'Georgia', 'North Carolina', 'Virginia')
                                                           ]).difference(C(1776, 'United States of America')), None),
                                ('Thirteen Colonies', C(1776, 'United States of America'), 1776)],
        'qing': one('Qing Empire', 1800, 'Qing Dynasty'),
        'napoleon': napoleon,
        'austria1815': one('Austrian Empire', 1816, less=lambda: country('ITA').difference(country('ITA').intersection(Polygon([(8, 47.5), (8, 45), (10.8, 44.95), (12.6, 44.95), (14.5, 44.9), (14.5, 47.5)])))),
        'persia1815': one('Persia', 1815, 'Qajar Dynasty'),
        'mexico1822': lambda: [('Mexican Empire', union([country('MEX', 'GTM', 'SLV', 'HND', 'NIC', 'CRI'), provinces('USA', 'Texas', 'New Mexico', 'Arizona', 'California', 'Nevada', 'Utah'),
                                                       country('USA').intersection(ADAMS_ONIS)]), None)],
        'grancolombia': one('Gran Colombia', 1825),
        'texas': lambda: [('Republic of Texas', on_map('1836', 'Republic of Texas').buffer(0.03).buffer(-0.03), None)],
        'sokoto': one('Sokoto Caliphate', 1861),
        'prussia': prussia,
        'brazil1880': one('Empire of Brazil', 1880),
        'russia1914': lambda: [('Russian Empire', union([C(1914, 'Russian Empire'), provinces('RUS', 'Chukchi Autonomous Okrug')]), 1914, country('CHN'))],
        'austria1914': one('Austria-Hungary', 1914, less=lambda: country('CHN')),
        'german1914': german1914,
        'ottoman1914': one('Ottoman Empire', 1914),
        'british1920': british1920,
        'france1930': france1930,
        'japan1939': japan1939,
    }


# atlas state -> the Cliopatria states that are the same power (whichever exist that year), used on maps up to 1880
SAME = {
    'Carolingian Empire': ['Kingdom of the Franks', 'Papal States'], 'Franks': ['Salian Franks'], 'Seljuk Empire': ['Great Seljuk Empire'], 'Song Empire': ['Northern Song'],
    'Ming Chinese Empire': ['Ming Dynasty'], 'Manchu Empire': ['Qing Dynasty'], 'Qing Empire': ['Qing Dynasty'], 'Han': ['Han Dynasty'],
    'Timurid Emirates': ['Timurid Empire'], 'Emirate of the White Sheep Turks': ['Aq Qoyunlu'], 'Aztec Empire': ['Aztec Triple Alliance'],
    'Poland-Lithuania': ['Polish-Lithuanian Commonwealth'], 'Tsardom of Muscovy': ['Grand Principality of Moscow', 'Tsardom of Russia'],
    'Khazars': ['Khazaria'], 'Uyghurs': ['Uyghur Khaganate'], 'Avars': ['Avar Khaganate'], 'Mamluke Sultanate': ['Mamluk Sultanate'],
    'Sultanate of Delhi': ['Mamluk Dynasty', 'Lodi Dynasty'], 'Sweden': ['Kingdom of Sweden', 'Swedish Empire'], 'Austrian Empire': ['Habsburg Monarchy', 'Austrian Empire'],
    'Persia': ['Qajar Dynasty', 'Zand Dynasty'], 'Saka Kingdom': ['Indo-Scythians'], 'Satavahanihara': ['Satavahana Dynasty'], 'Ruanruan': ['Rouran Khaganate'],
    'Toba Wei': ['Northern Wei'], 'Visigoths': ['Visigothic Kingdom'], 'Ostrogoths': ['Ostrogothic Kingdom'], 'Vandals': ['Vandal Kingdom'],
    'Castile': ['Crown of Castile'], 'Castille': ['Crown of Castile'], 'Imperial Hungary': ['Kingdom of Hungary'], 'Ethiopia': ['Ethiopian Empire'], 'Meroe': ['Kingdom of Kush'],
    'Quazaq Khanate': ['Kazakh Khanate'], 'Palas': ['Pala Empire'], 'Gurjara Pratihara': ['Gurjara-Pratihara Dynasty'], 'Xixia': ['Western Xia'],
    'Western Chalukyas': ['Western Chalukya Empire'], 'Idrisid Caliphate': ['Idrisids'], 'Karkhanids': ['Eastern Kara-Khanids', 'Western Karakhanid Khanate'],
    'Songhai': ['Songhai Empire'], 'Sokoto Caliphate': ['Sokoto Caliphate'], 'Kingdom of Brazil': ['Empire of Brazil'], 'Ottoman Empire': ['Ottoman Empire'],
    'Gupta Empire': ['Gupta Empire'], 'Teotihuacan': ['Teotihuacan'],
}
SKIP = {('1600', 'Songhai'), ('1815', 'Ottoman Empire'), ('1836', 'Ottoman Empire'), ('1861', 'Ottoman Empire'), ('1871', 'Ottoman Empire'), ('1878', 'Ottoman Empire'), ('1880', 'Ottoman Empire')}
FILLER = r"\b(empire|kingdom|of|the|dynasty|sultanate|republic|duchy|grand|principality|khanate|caliphate|emirate|state|confederation|confederacy)\b|[^a-z ]"


def map_defs(env):
    """key -> [(atlas state, Cliopatria year, its states there)]: the pairs in SAME, and up to 1700 any state both sources
    give the same name, unless they disagree more than threefold about its size."""
    plain = lambda n: ' '.join(re.sub(FILLER, '', n.lower()).split())
    out = {}
    for key, (year, held) in env['map_states']().items():
        if year > 1880:
            continue
        have = env['clio_states'](year)
        byname = {}
        for n in have:
            byname.setdefault(plain(n), n)
        rows = []
        for name, km in held.items():
            if (key, name) in SKIP:
                continue
            if name == 'Kievan Rus':   # Cliopatria splits it into principalities after Yaroslav's death in 1054
                rows.append((name, 1054, ["Kievan Rus'"])); continue
            who = [n for n in SAME.get(name, []) if n in have]
            if not who and year <= 1700 and plain(name):
                n = byname.get(plain(name))
                who = [n] if n and 0.33 < have[n] / max(km, 1) < 3 else []
            if who:
                rows.append((name, year, who))
        if rows:
            out[key] = rows
    return out

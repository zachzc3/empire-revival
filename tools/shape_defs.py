"""What build_shapes.py draws. C(year, states…) is land from Cliopatria; country/provinces/districts are modern units;
before(empire, layer) is the empire as the atlas has it; on_map(key, states…) is the atlas map's own drawing.
Each empire is a function giving its layers: (name, land, Cliopatria year used to square the coast, or None)."""
import re
from shape_ohm import find as ohm_find, shape as ohm_shape
from shape_rest import FOUND, built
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


CALABAR = Polygon([(8, 4.2), (8.48, 4.2), (8.48, 5), (8, 5)])   # British, though a coarse Kamerun reaches it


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
        return [('Spain and its possessions', everything.difference(por), 1600, union([por, country('CHN', 'URY'), provinces('ITA', 'Genova')])),
                ('Portugal and its colonies (Iberian Union)', everything.intersection(por), 1600)]

    def mongol():
        # Cliopatria's Mongol Empire of 1279 already takes in the Rus' principalities and the Sultanate of Rum. Its own outlines of
        # those, from the years around, fit inside it exactly; another map's would leave scraps of the khanates along the seams.
        all_ = C(1279, 'Mongol Empire')
        rus = union([C(1240, 'Novgorod Republic', 'Principality of Chernigov', 'Principality of Kiev', 'Principality of Pereyaslavl', 'Principality of Ryazan',
                       'Principality of Galicia-Volhynia', 'Principality of Smolensk', 'Principality of Turov and Pinsk', 'Principality of Rostov-Suzdal'),
                     C(1294, 'Kingdom of Galicia-Volhynia', 'Principality of Smolensk', 'Principality of Vladimir-Suzdal', 'Principality of Pinsk', 'Principality of Turov',
                       'Grand Principality of Moscow', 'Principality of Beloozero', 'Principality of Tver', 'Nizhny Novgorod'), C(1285, 'Novgorod Republic', 'Pskov Republic')])
        rum = union([C(1249, 'Sultanate of Rum'), C(1206, 'Empire of Trebizond').intersection(Polygon([(35, 39), (43, 39), (43, 43), (35, 43)]))]).intersection(all_)
        # the rest of Novgorod's land reaches north of the empire's outline; its neighbours in the west keep theirs
        rus = union([rus.intersection(all_), C(1285, 'Novgorod Republic').difference(env['cover'](1279))]).buffer(0.05, quad_segs=1).buffer(-0.05, quad_segs=1)
        vassal = union([all_.intersection(country('KOR')), rum, rus])
        khans = all_.difference(vassal)
        # thin fingers reaching into Anatolia between Rum's outline and its neighbours' go with Rum
        east = khans.intersection(Polygon([(30, 34), (48, 34), (48, 43), (30, 43)]))
        fingers = east.difference(east.buffer(-0.7).buffer(0.75)).intersection(Polygon([(30, 36), (41.6, 36), (41.6, 41.6), (30, 41.6)])).intersection(country('TUR'))
        vassal = union([vassal, fingers]).buffer(0.01, quad_segs=1)
        khans = all_.difference(vassal)
        main = max(env['parts'](khans), key=lambda q: q.area)
        cut_off = [q for q in env['parts'](khans) if q is not main and q.distance(main) > 0.01 and q.distance(vassal) < 0.05]   # what only touches a vassal is the vassal's
        vassal = union([vassal] + cut_off)
        scraps = union([q for q in env['parts'](vassal) if q.area < 0.15 and not q.intersects(country('KOR'))])   # shreds between two outlines
        vassal, all_ = vassal.difference(scraps), all_.difference(scraps)
        return [('The four khanates', all_.difference(vassal), 1279, union([vassal, country('KOR')])), ('Vassals', vassal, 1279)]

    def british1920():
        dom = country('CAN', 'AUS', 'NZL', 'ZAF', 'NAM', 'PNG', 'WSM')
        rest = union([realm(1920, 'British Empire'), before('british1920')]).difference(country('LBY', 'IRN', 'TUR', 'GNQ', 'NPL', 'BTN', 'ERI', 'BDI', 'RWA', 'CHN', 'LBN', 'SYR', 'SAU', 'FRA', 'USA', 'DEU', 'ESP'))
        # out: occupied Constantinople and Cologne, and the strip of Spain a coarse Gibraltar takes in
        return [('United Kingdom and colonies', union([rest.difference(around(dom, 0.05)), country('GIB')]), 1920, union([dom, country('TUR', 'DEU', 'ESP', 'SAU')])), ('Dominions', dom, None)]

    def france1930():
        home = provinces('FRA', but=('Guyane française', 'Martinique', 'Guadeloupe', 'La Réunion', 'Mayotte'))
        land = union([realm(1930, 'French Third Republic'), before('france1930'), country('PYF', 'NCL', 'WLF', 'SPM', 'DJI', 'COM'),
                      provinces('FRA', 'Guyane française', 'Martinique', 'Guadeloupe', 'La Réunion', 'Mayotte')])
        return [('France', home, None),
                ('Colonies and mandates', land.difference(union([around(home, 0.05), country('LUX', 'BEL', 'AND', 'DEU', 'GNB', 'GMB', 'GNQ', 'AIA', 'ESP'), provinces('TUR', but=('Hatay',)), provinces('CHN', 'Tianjin', 'Hebei')])), 1930)]

    def german1914():
        ger = C(1914, 'German Empire')

        home = ger.intersection(around(country('DEU', 'POL', 'FRA', 'DNK', 'LTU', 'RUS', 'BEL', 'CZE'), 0.03))

        return [('German Empire', home, 1914), ('Colonies', union([ger.intersection(country('PNG')), country('FSM', 'PLW', 'MHL', 'NRU', 'MNP', 'WSM'), C(1914, 'German Africa')]), 1914, CALABAR)]

    def japan1939():
        core = before('japan1939').difference(Polygon([(140, 50.1), (146, 50.1), (146, 55), (140, 55)]))   # north Sakhalin was Soviet
        china = C(1939, 'Empire of Japan').intersection(country('CHN', 'HKG')).difference(around(core, 0.05))
        china = union([q for q in env['parts'](china) if q.area > 0.05 or q.distance(core) > 0.3])   # no shreds along Manchukuo's border
        return [('Empire of Japan', core, None), ('Occupied China', china, None)]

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
SKIP = {('1815', 'Ottoman Empire'), ('1836', 'Ottoman Empire'), ('1861', 'Ottoman Empire'), ('1871', 'Ottoman Empire'), ('1878', 'Ottoman Empire'), ('1880', 'Ottoman Empire')}

# More pairs, checked by hand, for the maps up to 1900: atlas state -> Cliopatria states (those that exist that year), and
# where to cut them when Cliopatria files a colony or a home country under one empire: country codes, or a (w, s, e, n) box.
EUROPE = (-12, 35, 32, 72)
SOUTH_AMERICA = (-82, -56, -34, 13)
NEW_SPAIN = ('MEX', 'USA', 'GTM', 'HND', 'SLV', 'NIC', 'CRI', 'BLZ')
PERU = ('PER', 'BOL', 'CHL', 'ECU', 'COL', 'ARG', 'PRY', 'URY', 'VEN', 'PAN')
IRELAND = ((-10.8, 51.2), (-5.9, 51.2), (-5.3, 54.6), (-5.95, 55.2), (-6.1, 55.5), (-10.8, 55.5))   # outlines of islands
GREAT_BRITAIN = ((-9, 49.8), (-6.5, 49.8), (-5.6, 52), (-5.3, 54.6), (-5.95, 55.2), (-6.1, 55.5), (-9, 56), (-9, 61), (2, 61), (2, 51.3), (1.4, 50.6), (-1, 49.8))
MORE = {
    # Europe
    'Anglo-Saxons': (['Anglo-Saxon England'], None), 'Burgundians': (['Burgundian Kingdom'], None), 'Bulgars': (['First Bulgarian Empire'], None),
    'Turingians': (['Kingdom of Thuringia'], None), 'Lombard duchies': (['Duchy of Benevento'], None), 'Volga Bulgars': (['Volga Bulgaria'], None),
    'Castilla': (['Kingdom of Castile'], None), 'Aragón': (['Crown of Aragon'], None), 'Norway': (['Old Kingdom of Norway'], None),
    'Principality of Polotsk': (['Principality of Polotsky'], None), 'English territory': (['Kingdom of England'], None),
    'Teutonic Knights': (['Teutonic Order', 'Livonian Conference', 'Livonian Confederation'], None), 'Bavaria': (['Duchy of Bavaria', 'Kingdom of Bavaria'], None),
    'Bulgar Khanate': (['Second Bulgarian Empire'], None), 'Bulgaria': (['Principality of Bulgaria'], None),
    'Hanover': (['Electorate of Hanover', 'Kingdom of Hanover'], ('DEU',)), 'Austria-Hungary': (['Austria-Hungary'], None),
    'France': (['Kingdom of France', 'French Consulate', 'Bourbon Kingdom of France', 'Second French Empire', 'French Third Republic'], EUROPE),
    'Germany': (['German Empire'], EUROPE), 'North German Confederation': (['North German Confederation'], None),
    'Greece': (['Kingdom of Greece'], None), 'Italy': (['Kingdom of Italy'], EUROPE), 'Venice': (['Republic of Venice'], None),
    'Papal States': (['Papal States'], None), 'Kingdom of Sardinia': (['Kingdom of Sardinia'], None), 'Sardinia-Piedmont': (['House of Savoy'], None),
    'Kingdom of the Two Sicilies': (['Kingdom of Naples', 'Kingdom of the Two Sicilies'], None),
    'Netherlands': (['Netherlands'], EUROPE), 'Switzerland': (['Swiss Confederation'], None), 'Serbia': (['Kingdom of Serbia'], None),
    'Romania': (['Kingdom of Romania'], None), 'Prussia': (['Kingdom of Prussia'], None), 'Portugal': (['Kingdom of Portugal', 'Iberian Union'], ('PRT',)),
    'Spain': (['Kingdom of Spain', 'Iberian Union'], ('ESP',)), 'Spanish Habsburg': (['Kingdom of Spain'], ('ESP',)),
    'Sweden–Norway': (['United Kingdoms of Sweden and Norway'], None), 'Denmark-Norway': (['Denmark-Norway', 'Greenland'], None),
    'Denmark': (['Denmark', 'Greenland'], None), 'Polish–Lithuanian Commonwealth': (['Polish-Lithuanian Commonwealth'], None),
    'Poland': (['Duchies of Poland', 'Duchy of Masovia', 'Grand Duchy of Kraków', 'Duchy of Greater Poland', 'Duchy of Silesia', 'Polish-Lithuanian Commonwealth'], None), 'Russian Empire': (['Russian Empire'], None),
    'United Kingdom': (['Kingdom of Great Britain', 'United Kingdom'], 'by year'), 'Kingdom of Ireland': (['Kingdom of Great Britain'], IRELAND),
    # Asia
    'Mughal Empire': (['Mughal Empire'], None), 'Safavid Empire': (['Safavid Dynasty'], None), 'Afghanistan': (['Durrani Empire', 'Emirate of Afghanistan'], None),
    'Ahmadnagar': (['Ahmadnagar Sultanate'], None), 'Berar': (['Berar Sultanate'], None), 'Golkonda': (['Golconda Sultanate'], None),
    'Golconda': (['Hyderabad State'], None), 'Carnatic': (['Carnatic Sultanate'], None), 'Mysore': (['Kingdom of Mysore'], None),
    'Maratha Confederacy': (['Maratha Empire'], None), 'Sikh Empire': (['Sikh Empire'], None), 'British East India Company': (['British East India Company'], None),
    'British Raj': (['British Raj'], None), 'Chandellas': (['Chandela Kingdom'], None), 'Cholas': (['Chola Empire'], None), 'Solankis': (['Chaulukya Dynasty'], None),
    'Orissa': (['Eastern Ganga Kingdom'], None), 'Pallava state': (['Late Pallava Empire'], None), 'Sind': (['Sind-Samma Dynasty'], None),
    'Bhutan': (['Kingdom of Bhutan'], None), 'Nepal': (['Gorkha Kingdom', 'Kingdom of Nepal'], None), 'Tibet': (['Tibetans', 'Tibet'], None),
    'Annam': (['Nguyễn Dynasty'], None), 'Đại Việt': (['Lê Dynasty', 'Mạc Dynasty', 'Đại Việt', 'Trịnh lords', 'Nguyễn lords', 'Tây Sơn Dynasty'], None), 'Champa': (['Chámpa'], None),
    'Chen-La': (['Water Chenla', 'Land Chenla'], None), 'Cambodia': (['Cambodia'], None), 'Laos': (['Lan Xang'], None), 'Laotian states': (['Lan Xang'], None),
    'Ayutthaya': (['Ayutthaya Kingdom'], None), 'Rattanakosin Kingdom': (['Rattanakosin Kingdom'], None), 'Burma': (['Konbaung Dynasty', 'Burma'], None),
    'Ava': (['Toungoo Dynasty'], None), 'Pegu': (['Hanthawaddy Kingdom'], None), 'Nan Chao': (['Nanzhao', 'Kingdom of Dali'], None),
    'French Indo-China': (['French Indochina'], None), 'Aceh': (['Sultanate of Aceh'], None), 'Dutch East Indies': (['Dutch East India Company', 'Dutch East Indies'], ('IDN',)),
    'Liao': (['Liao Dynasty'], None), 'Korea': (['Goryeo', 'Joseon'], None), 'Koguryo': (['Goguryeo'], None), 'Silla': (['Silla'], None),
    'Silia': (['Unified Silla'], None), 'Parhae': (['Balhae'], None), 'Chagatai Khanate': (['Moghulistan'], None), 'Nogai Horde': (['Nogai Horde'], None),
    'Bukara Khanate': (['Khanate of Bukhara'], None), 'Khiva Khanate': (['Khanate of Khiva'], None), 'Japan': (['Heian Japan', 'Warring States Japan', 'Ashikaga Shogunate', 'Tokugawa Shogunate'], None),
    'Imperial Japan (Fujiwara)': (['Heian Japan'], None), 'Shogun Japan (Kamakura)': (['Kamakura Shogunate'], None), 'Tokugawa shogunate': (['Tokugawa Shogunate'], None),
    'Japan (Warring States)': (['Warring States Japan', 'Ashikaga Shogunate', 'Tokugawa Shogunate'], None), 'Imperial Japan': (['Tokugawa Shogunate', 'Empire of Japan'], None),
    'Hadramaut': (['Hadhramaut'], None), 'Nabatean Kingdom': (['Nabataeans'], None), 'Yemen': (['Najahid Dynasty', 'Rasulid Dynasty', 'Tahirid Sultanate', 'Qasimids'], None),
    'Muscat': (['Nabhani Dynasty'], None), 'Oman': (['Yarubid Dynasty', 'Sultanate of Oman'], ('OMN', 'ARE')), 'Trucial Oman': (['Trucial States'], None),
    'Nejd': (['Emirate of Diriyah', 'Emirate of Nejd'], None),
    # Africa
    'Songhai': (['Songhai Empire'], None), 'Adal': (['Adal Sultanate'], None), 'Alwa': (['Alodia'], None), 'Makkura': (['Makuria'], None), 'Axum': (['Kingdom of Axum'], None),
    'Funj': (['Funj Sultanate'], None), 'Darfur': (['Sultanate of Darfur'], None), 'Wadai': (['Wadai Empire'], None), 'Wadai Empire': (['Wadai Empire'], None),
    'Kanem-Bornu': (['Bornu Empire'], None), 'Fulani Empire': (['Sokoto Caliphate'], None), 'Sokoto Caliphate': (['Sokoto Caliphate'], None), 'Asante': (['Ashanti Empire'], None),
    'Congo': (['Kingdom of Kongo'], None), 'Egypt': (['Muhammad Ali Dynasty', 'Khedivate of Egypt'], None), 'Hafsid Caliphate': (['Hafsid Dynasty'], None),
    'Merinides': (['Marinid Sultanate'], None), 'Abdelouadides': (['Zayyanid Dynasty'], None), 'Watassid Morocco': (['Wattasid Dynasty', 'Saadi Sultanate'], None),
    'Morocco': (['Saadi Sultanate', 'Sharifian Empire'], None), 'Algiers': (['Regency of Algiers'], None), 'Tunis': (['Beylik of Tunis'], None),
    'Tripolitania': (['Karamanli Dynasty'], None), 'Algeria (France)': (['French Algeria', 'French Africa'], ('DZA',)), 'Liberia': (['Republic of Liberia'], None),
    'Cape Colony': (['Dutch Cape Colony', 'British Cape Colony'], ('ZAF',)), 'Orange Free State': (['Free Orange State'], None), 'Transvaal': (['South African Republic'], None), 'Natal': (['Colony of Natal'], None), 'Zulu': (['Zululand'], None),
    'Imerina': (['Merina Kingdom'], None), 'Merina Kingdom': (['Merina Kingdom'], None), 'Sultanate of Zanzibar': (['Sultanate of Zanzibar'], None),
    'Sultinate of Zanzibar': (['Sultanate of Zanzibar'], None), 'Angola': (['Kingdom of Portugal', 'Portuguese Empire'], ('AGO',)),
    'Angola (Portugal)': (['Kingdom of Portugal'], ('AGO',)), 'Mozambique': (['Kingdom of Portugal'], ('MOZ',)),
    # Americas
    'Monte Albán': (['Zapotec Civilization'], None), 'Maya chiefdoms and states': (['Mayan City-States'], None), 'Maya states': (['Mayan City-States'], None),
    'Maya city-states': (['Mayan City-States', 'Later Mayan City-States'], None), 'Mayas': (['Later Mayan City-States'], None), 'P’urhépecha': (['Michoacán'], None),
    'Argentina': (['Argentine Confederation', 'Argentine Republic'], None), 'Bolivia': (['Bolivia'], None), 'Chile': (['Republic of Chile'], None),
    'Colombia': (['Granadine Confederation', 'Republic of Colombia'], None), 'Republic of New Granada': (['Republic of New Granada'], None),
    'Ecuador': (['Republic of Ecuador'], None), 'Peru': (['Republic of Peru'], None), 'Venezuela': (['Venezuela'], None), 'Paraguay': (['Paraguay'], None),
    'Uruguay': (['Oriental Republic of Uruguay'], None), 'Peru–Bolivian Confederation': (['Peru-Bolivian Confederation'], None),
    'United Provinces of the Río de la Plata': (['Río de la Plata'], None), 'Empire of Brazil': (['Empire of Brazil'], None),
    'Portuguese Brazil': (['Portuguese Empire'], SOUTH_AMERICA), 'Viceroyalty of Brazil': (['Portuguese Empire'], SOUTH_AMERICA),
    'Federal Republic of Central America': (['United Provinces of Central America'], None), 'Guatemala': (['Guatemala'], None), 'Honduras': (['Honduras'], None),
    'Nicaragua': (['Republic of Nicaragua'], None), 'Costa Rica': (['Republic of Costa Rica'], None), 'Haiti': (['Republic of Haiti'], None),
    'Dutch Guiana': (['Netherlands Antilles'], ('SUR',)), 'British American colonies': (['British Colonial Empire'], ('USA',)),
    'Viceroyalty of New Spain': (['Spanish Empire'], NEW_SPAIN), 'Viceroyalty of Peru': (['Spanish Empire'], PERU),
    'Viceroyalty of New Granada': (['Spanish Empire'], ('COL', 'VEN', 'ECU', 'PAN')),
    'Viceroyalty of the Río de la Plata': (['Spanish Empire'], ('ARG', 'BOL', 'PRY', 'URY')),
}
# (map, state): pairs above that don't hold on one map. Prussia sits inside Cliopatria's German Confederation; the Cape there takes in other colonies.
MORE_SKIP = {('1492', 'Muscat'), ('1500', 'Muscat'), ('1600', 'Nogai Horde'), ('1815', 'Prussia'), ('1836', 'Prussia'),
             ('1836', 'Cape Colony'), ('1878', 'Cape Colony'), ('1880', 'Cape Colony'), ('1900', 'Cape Colony')}


FILLER = r"\b(empire|kingdom|of|the|dynasty|sultanate|republic|duchy|grand|principality|khanate|caliphate|emirate|state|confederation|confederacy)\b|[^a-z ]"


def map_defs(env):
    """key -> [(atlas state, Cliopatria year, its states there[, where to cut them])]: the pairs in SAME and MORE, and up to 1700 any state both sources
    give the same name, unless they disagree more than threefold about its size."""
    rest = built({**env, 'presets_defs': presets_defs, 'RUPERT': RUPERT})
    plain = lambda n: ' '.join(re.sub(FILLER, '', n.lower()).split())
    out = {}
    for key, (year, held) in env['map_states']().items():
        if year > 1900:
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
            if (key, name) == ('1600', 'Songhai'):   # Morocco took the empire in 1591: only Dendi, in the south, held out
                rows.append((name, None, lambda: env['on_map']('1650', 'Songhai'))); continue
            who = [n for n in SAME.get(name, []) if n in have] if year <= 1880 else []
            if not who and year <= 1700 and plain(name):
                n = byname.get(plain(name))
                who = [n] if n and 0.33 < have[n] / max(km, 1) < 3 else []
            if not who and name in MORE and (key, name) not in MORE_SKIP:
                more, clip = MORE[name]
                who = [n for n in more if n in have]
                if name == 'Portuguese Brazil' and not who and 'Spanish Empire' in have:   # under one crown with Spain, 1580-1640
                    who, clip = ['Spanish Empire'], ('BRA',)
                if clip == 'by year':   # Ireland is a kingdom of its own on the maps before the union of 1801
                    clip = GREAT_BRITAIN if year < 1801 else EUROPE
                if name == 'Denmark' and year > 1836:   # Iceland and Greenland are separate states on these maps
                    who, clip = ['Denmark'], ('DNK', 'DEU')
                if who and clip:
                    rows.append((name, year, who, clip)); continue
            if who:
                rows.append((name, year, who))
        done = {r[0] for r in rows}
        for name in held:   # the rest: see shape_rest.py
            if name in done:
                continue
            if ohm_find(name, year):
                rows.append((name, None, lambda rel=ohm_find(name, year)[0]: ohm_shape(rel))); continue
            for a, z, y, who, clip in FOUND.get(name, []):
                if a <= year <= z:
                    y = env['nearest'](y or year, who)
                    now = [n for n in who if n in env['clio_states'](y)]
                    rows.append((name, y, now, clip) if clip else (name, y, now)); break
            else:
                for a, z, shape in rest.get(name, []):
                    if a <= year <= z:
                        rows.append((name, None, shape)); break
        if rows:
            out[key] = rows
    return out

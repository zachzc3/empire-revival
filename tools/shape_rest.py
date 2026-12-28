"""The states on the maps up to 1900 that shape_defs.py does not pair with Cliopatria by name.

FOUND: states Cliopatria has under another name, or only in a nearby year (the closest year is used, or the one given).
BUILT: states it lacks, put together by hand from today's provinces and districts. These are rough on purpose: the page says so.
The African ones were checked in Dec 2026 against Martha Wilfahrt's Atlas of 19th c. African States (no shapes copied: it has no licence).
Rows are (first year, last year, ...); a state may have several.
"""
ALL = (0, 1900)
SCOT = ('Aberdeen', 'Aberdeenshire', 'Angus', 'Argyll and Bute', 'Clackmannanshire', 'Dumfries and Galloway', 'Dundee', 'East Ayrshire', 'East Dunbartonshire', 'East Lothian',
        'East Renfrewshire', 'Edinburgh', 'Eilean Siar', 'Falkirk', 'Fife', 'Glasgow', 'Highland', 'Inverclyde', 'Midlothian', 'Moray', 'North Ayshire', 'North Lanarkshire', 'Orkney',
        'Perthshire and Kinross', 'Renfrewshire', 'Scottish Borders', 'Shetland Islands', 'South Ayrshire', 'South Lanarkshire', 'Stirling', 'West Dunbartonshire', 'West Lothian')
WALES = ('Anglesey', 'Blaenau Gwent', 'Bridgend', 'Caerphilly', 'Cardiff', 'Carmarthenshire', 'Ceredigion', 'Conwy', 'Denbighshire', 'Flintshire', 'Gwynedd', 'Merthyr Tydfil',
         'Monmouthshire', 'Neath Port Talbot', 'Newport', 'Pembrokeshire', 'Powys', 'Rhondda, Cynon, Taff', 'Swansea', 'Torfaen', 'Vale of Glamorgan', 'Wrexham')
ULSTER = ('Antrim', 'Ards', 'Armagh', 'Ballymena', 'Ballymoney', 'Banbridge', 'Belfast', 'Carrickfergus', 'Castlereagh', 'Coleraine', 'Craigavon', 'Derry', 'Down', 'Dungannon', 'Fermanagh',
          'Larne', 'Limavady', 'Lisburn', 'Magherafelt', 'Mid Ulster', 'Moyle', 'Newry and Mourne', 'Newtownabbey', 'North Down', 'Omagh', 'Strabane')

# name: rows of (from, to, Cliopatria year or None for the map's own, states, cut)
FOUND = {
    'Congo': [(1700, 1800, 1669, ['Kingdom of Kongo'], None)],
    'Oyo': [(1648, 1648, 1670, ['Oyo Empire'], None), (1700, 1836, None, ['Oyo Empire'], None)],
    'Brunei': [(*ALL, None, ['Sultanate of Brunei'], None)],
    'Ceylon': [(1648, 1648, None, ['Portuguese Ceylon'], None), (1700, 1715, None, ['Dutch Ceylon'], None)],
    'Ceylon (Dutch)': [(1700, 1800, None, ['Dutch Ceylon'], None)],
    'central Asian khanates': [(1600, 1870, None, ['Khanate of Bukhara', 'Emirate of Bukhara', 'Khanate of Khiva', 'Khanate of Kokand', 'Eastern Moghulistan', 'Western Moghulistan'], None),
                               (1871, 1900, None, ['Khanate of Khiva'], None)],
    'Turan': [(*ALL, None, ['Emirate of Bukhara', 'Khanate of Khiva', 'Khanate of Kokand'], None)],
    'Bokhara Khanate': [(*ALL, None, ['Emirate of Bukhara'], None)],
    'Ottoman Empire': [(1815, 1900, None, ['Ottoman Empire', 'Ottoman Tripolitania'], None)],
    'Mexico': [(*ALL, None, ['Centralist Republic of Mexico', 'Second Federal Republic of Mexico', 'Mexico'], None)],
    'Arabia': [(*ALL, None, ['Emirate of Nejd', 'Emirate of Jabal Shammar'], None)],
    'Greenland': [(*ALL, None, ['Greenland'], None)],
    'Transvaal': [(1871, 1885, 1876, ['South African Republic'], None), (1886, 1900, 1899, ['South African Republic'], None)],
    'Orange Free State': [(1900, 1900, 1899, ['Free Orange State'], None)],
    'Cape Colony': [(1836, 1836, 1820, ['British Cape Colony'], ('ZAF',))],
    'Zulu': [(1815, 1815, 1820, ['Zululand'], None)],
    'Zanzibar': [(1815, 1836, None, ['Omani Slave Coast'], None)],
    'Segu': [(1715, 1715, None, ['Bamana Empire'], None), (1783, 1800, 1803, ['Bamana Empire'], None)],
    'Adal': [(1600, 1600, 1578, ['Adal Sultanate'], None)],
    'Empire of Ghana': [(*ALL, 793, ['Ghana Empire'], None)],
    'Makkura': [(*ALL, None, ['Makuria'], None)],
    'Kanem-Bornu': [(1900, 1900, 1894, ['Bornu Empire'], None)],
    'Egypt': [(1715, 1715, None, ['Ottoman Empire'], ('EGY',))],
    'Ethiopia': [(*ALL, None, ['Ethiopian Empire'], None)],
    'Algeria': [(1900, 1900, None, ['French Africa'], ('DZA',))],
    # Europe
    'Prussia': [(1648, 1700, None, ['Brandenburg-Prussia'], (17.8, 50, 24, 56))],
    'Brandenburg': [(*ALL, 1701, ['Brandenburg-Prussia'], (5, 50, 17.8, 56))],
    'Saxony': [(1783, 1800, None, ['Electorate of Saxony'], None), (1815, 1861, 1830, ['Kingdom of Saxony'], None)],
    'Württemberg': [(*ALL, None, ['Kingdom of Württemberg'], None)], 'Electoral Hesse': [(*ALL, None, ['Electorate of Hesse'], None)],
    'Mecklenburg-Schwerin': [(1783, 1861, None, ['Duchy of Mecklenburg'], None)], 'Hanover': [(1815, 1836, 1840, ['Kingdom of Hanover'], None)],
    'Holstein': [(*ALL, 1848, ['Duchy of Holstein'], None)], 'Lübeck': [(*ALL, 1806, ['Free City of Lübeck'], None)],
    'Tuscany': [(1715, 1800, 1737, ['Grand Duchy of Tuscany'], None), (1815, 1836, 1848, ['Grand Duchy of Tuscany'], None)], 'Florence': [(*ALL, None, ['Grand Duchy of Tuscany'], None)],
    'Genoa': [(*ALL, None, ['Republic of Genoa'], None)], 'Savoy': [(*ALL, None, ['House of Savoy'], None)], 'Naples': [(*ALL, 1490, ['Kingdom of Naples'], (12, 37.8, 19, 43.5))],
    'Ionian Islands (UK)': [(*ALL, 1815, ['Septinsular Republic'], None)],
    'Britany': [(800, 800, None, ['Breton Kingdoms'], None), (1066, 1530, None, ['Duchy of Brittany'], None)],
    'Swiss Confederation': [(*ALL, None, ['Swiss Confederation'], None)], 'Helvetic Republic': [(*ALL, None, ['Helvetic Republic'], None)],
    'Netherlands': [(1715, 1783, None, ['Dutch Republic'], ('NLD',))], 'Dutch Republic': [(*ALL, None, ['Dutch Republic'], ('NLD',))],
    'Batavian Republic': [(*ALL, None, ['Batavian Republic'], ('NLD',))],
    'Northumbria': [(*ALL, None, ['Kingdom of Northumbria'], None)], 'Wessex': [(*ALL, None, ['Kingdom of Wessex'], None)], 'Kent': [(*ALL, 760, ['Kingdom of Kent'], None)],
    'Essex': [(*ALL, 660, ['Kingdom of Essex'], None)], 'Western Roman Empire': [(500, 500, None, ['Brythons'], None)],
    'Kingdom of France': [(1066, 1066, 985, ['West Franks'], None)], 'Burgandy': [(*ALL, 1033, ['Kingdom of Arles'], None)], 'Aragón': [(1066, 1066, None, ['Kingdom of Aragon'], None)],
    'Croatia': [(*ALL, None, ['Kingdom of Croatia'], None)], 'Serbia': [(1066, 1066, None, ['Great Principality of Duklja'], None)],
    'Duchy of Benevento': [(*ALL, None, ['Duchy of Benevento'], None)],
    'Magyars': [(*ALL, 840, ['Magyars'], None)], 'Odrysian Kingdom': [(*ALL, None, ['Thracian Kingdom'], None)], 'Bosporian Kingdom': [(*ALL, None, ['Cimmerian Bosporus'], None)],
    'Poland-Lithuania': [(1492, 1530, None, ['House of Jagiellon'], ('POL', 'LTU', 'BLR', 'UKR', 'LVA', 'RUS', 'MDA', 'EST'))],
    'Ryazan': [(1279, 1279, 1240, ['Principality of Ryazan'], None), (1492, 1492, None, ['Ryazan'], None)], 'Novgorod': [(*ALL, None, ['Novgorod Republic'], None)],
    'Pskov': [(*ALL, None, ['Pskov Republic'], None)], 'Crimean Khanate': [(1600, 1600, 1572, ['Crimean Khanate'], None)],
    'Sweden': [(1492, 1492, None, ['Kalmar Union'], ('SWE', 'FIN'))], 'Denmark-Norway': [(1492, 1500, None, ['Kalmar Union'], ('NOR', 'DNK', 'ISL'))],
    'Georgia': [(1279, 1279, None, ['Kingdom of Georgia'], None), (1492, 1500, None, ['Kingdom of Imereti', 'Kingdom of Kartli', 'Kingdom of Kakheti', 'Principality of Mingrelia', 'Principality of Guria',
                                                                                  'Samtskhe-Saatabago', 'Principality of Abkhazia'], None)],
    'Armenia': [(1066, 1066, 1045, ['Bagratid Armenia'], None)],
    # Asia
    'Great Khanate': [(*ALL, 1294, ['Yuan Dynasty'], None)], 'Ilkhanate': [(*ALL, 1294, ['Ilkhanate'], None)], 'Khanate of the Golden Horde': [(*ALL, 1294, ['Golden Horde'], None)],
    'Chagatai Khanate': [(1279, 1279, 1294, ['Chagatai Khanate'], None)], 'Seljuk Caliphate': [(*ALL, None, ['Sultanate of Rum'], None)], 'Tibet': [(1279, 1279, 1249, ['Tibetans'], None)],
    'Oirat Confederation': [(*ALL, 1474, ['Four Oirats'], None)], 'White Horde': [(*ALL, None, ['Kazakh Khanate'], None)], 'Cuman-Kipchak confederation': [(*ALL, None, ['Kimek-Kipchak confederation'], None)],
    'Oghuz': [(*ALL, None, ['Oghuz Turks'], None)], 'Suren Kingdom': [(*ALL, None, ['Indo-Parthians'], None)],
    'Arakan': [(1492, 1783, None, ['Kingdom of Mrauk U'], None)], 'Arakan (Indian princely state)': [(*ALL, None, ['Kingdom of Mrauk U'], None)],
    'Burmese kingdoms': [(1492, 1500, None, ['Ava Kingdom', 'Shan States', 'Prome Kingdom'], None), (1530, 1600, None, ['Toungoo Dynasty', 'Shan States'], None)],
    'Pyu state': [(*ALL, None, ['Pyu City-States'], None)], 'Lan Na': [(*ALL, None, ['Lan Na'], None)], 'Dvaravati': [(*ALL, None, ['Lavo Kingdom'], None)], 'Lavo': [(*ALL, 638, ['Lavo Kingdom'], None)],
    'Lopburi Kingdom': [(*ALL, None, ['Lavo Kingdom'], None)], 'Laotian states': [(1715, 1715, None, ['Kingdom of Luang Phrabang', 'Kingdom of Vientiane', 'Kingdom of Champasak'], None)],
    'Kashmir and Ladakh': [(*ALL, None, ['Kashmir'], None)], 'Lahore': [(*ALL, None, ['Sikh Confederacy'], None)], 'Sikhs': [(*ALL, 1799, ['Sikh Confederacy'], None)],
    'Chauhans': [(*ALL, None, ['Chauhan Dynasty'], None)], 'Pratiharas': [(*ALL, 959, ['Gurjara-Pratihara Dynasty'], None)], 'Senas': [(*ALL, None, ['Sena Dynasty'], None)],
    'Vallabhi': [(*ALL, 731, ['Maitraka Dynasty'], None)], 'Pallavas': [(*ALL, None, ['Late Pallava Empire'], None)], 'Soomra Emirate': [(*ALL, None, ['Sind-Habbari Dynasty'], None)],
    'Maratha': [(*ALL, None, ['Maratha Empire'], None)], 'Nizam\'s Dominions': [(*ALL, None, ['Hyderabad State'], None)], 'Chola Empire': [(1279, 1279, 1259, ['Chola Empire'], None)],
    'Kediri': [(*ALL, None, ['Singhasari'], None)], 'East Java': [(*ALL, None, ['Kediri Kingdom', 'Kingdom of Janggala'], None)], 'Aceh': [(1279, 1279, None, ['Samudera Pasai Sultanate'], None)],
    'Oman': [(1900, 1900, None, ['Sultanate of Muscat and Oman'], None)], 'Yemen': [(1815, 1836, None, ['Imamate of Yemen'], None)],
    'Jin Empire': [(500, 500, None, ['Southern Qi'], None)], 'Funj': [(1492, 1500, 1507, ['Funj Sultanate'], None)], 'Bulgar Khanate': [(1066, 1066, 1010, ['First Bulgarian Empire'], None)], 'Post-Ming Warlords': [(1648, 1648, None, ['Southern Ming'], None)], 'Manchu Empire': [(1900, 1900, None, ['Qing Dynasty'], None)],
    'Korea': [(1900, 1900, None, ['Korean Empire'], None)], 'Persia': [(1900, 1900, None, ['Qajar Dynasty'], None)], 'Silla': [(1, 1, None, ['Jinhan'], None)], 'Paekche': [(*ALL, None, ['Baekje'], None)],
    'Yamato': [(*ALL, 540, ['Asuka Japan'], None)],
    'Kingdom of Sukhotai': [(*ALL, 1241, ['Sukhothai Kingdom'], None)], 'Luva': [(*ALL, None, ['Lavo Kingdom'], None)],
    'Montenegro': [(1878, 1900, None, ['Principality of Montenegro'], None)],
    # loose labels: the states Cliopatria has there
    'Hindu kingdoms': [(1066, 1066, None, ['Chauhan Dynasty', 'Paramara Dynasty', 'Lohara Dynasty'], None)],
    'minor Hindu kingdoms': [(*ALL, None, ['Yadava Dynasty', 'Kakatiya Dynasty', 'Hoysala Kingdom'], None)],
    'Malaysian Islamic states': [(*ALL, None, ['Sultanate of Brunei', 'Sultanate of Palembang', 'Demak Sultanate', 'Sultanate of Johor', 'Sultanate of Kedah', 'Sultanate of Banten', 'Sultanate of Banjar',
                                               'Sultanate of Gowa', 'Sultanate of Sulu', 'Sultanate of Maguindanao', 'Sultanate of Perak', 'Sultanate of Aceh', 'Samudera Pasai Sultanate'], None)],
    'Islamic and Hindu states': [(1530, 1600, None, ['Sultanate of Bengal', 'Bijapur Sultanate', 'Bidar Sultanate', 'Berar Sultanate', 'Kashmiri Sultanate', 'Nayaks of Madurai', 'Nayaks of Thanjavur', 'Kingdom of Mysore'], None)],
    # Americas
    'New Amsterdam': [(1648, 1648, None, ['New Netherland'], (-80, 38, -69, 46)), (1700, 1700, 1660, ['New Netherland'], (-80, 38, -69, 46))],
    'Brazil': [(1900, 1900, None, ['Brazilian Republic'], None)], 'Paraguay': [(1870, 1871, 1877, ['Paraguay'], None)], 'Chimú': [(1492, 1492, 1460, ['Chimu Empire'], None)],
    'Mexihcah (Triple Alliance)': [(*ALL, None, ['Aztec Triple Alliance'], None)], 'Mayas': [(1600, 1648, None, ['Itza Mayans'], None)],
}

WHOLE = {   # today's country, or countries, whose land it was
    'Anguilla': 'AIA', 'Dominica': 'DMA', 'Antigua and Barbuda': 'ATG', 'Saint Kitts and Nevis': 'KNA', 'Saint Kitts and Nevis (UK)': 'KNA', 'Montserrat': 'MSR', 'Grenada': 'GRD', 'Saint Lucia': 'LCA',
    'Saint Vincent and the Grenadines': 'VCT', 'Barbados': 'BRB', 'Barbados (UK)': 'BRB', 'Bahamas': 'BHS', 'Bahamas (UK)': 'BHS', 'Turks and Caicos Islands': 'TCA', 'Trinidad': 'TTO', 'Malta': 'MLT',
    'Hong Kong': 'HKG', 'Saint Martin': 'MAF', 'Saint Barthelemy': 'BLM', 'San Marino': 'SMR', 'Basutoland': 'LSO', 'Swaziland': 'SWZ', 'Fiji': 'FJI', 'Samoa': 'WSM', 'Tonga': 'TON', 'Niue': 'NIU', 'Wallis and Futuna Islands': 'WLF', 'American Samoa': 'ASM', 'Iceland': 'ISL', 'Taiwan': 'TWN', 'Philippines': 'PHL',
    'Qatar': 'QAT', 'Cyprus': 'CYP CYN ESB WSB', 'Belize': 'BLZ', 'Papua New Guinea': 'PNG', 'Jamaica (UK)': 'JAM', 'Cuba (Spain)': 'CUB', 'Dominican Republic': 'DOM', 'El Salvador': 'SLV',
    'Saint-Domingue': 'HTI', 'Belgium': 'BEL', 'Portuguese Timor': 'TLS', 'Virgin Islands (Danemark)': 'VIR', 'Virgin Islands (UK)': 'VGB', 'United States Virgin Islands': 'VIR', 'Tunisia': 'TUN',
    'Burundi': 'BDI', 'Rwanda': 'RWA', 'Bosnia-Herzegovina': 'BIH', 'Canada': 'CAN', 'British North America (UK)': 'CAN', 'Nepal': 'NPL', 'Saylan': 'LKA', 'Sinhalese kingdoms': 'LKA', 'Sinhalese kingdom': 'LKA',
    'Simhala': 'LKA', 'Czechs': 'CZE', 'Boihaenum': 'CZE', 'Danes': 'DNK', 'Northmen': 'NOR', 'Tuʻi Tonga Empire': 'TON WLF NIU WSM',
}
EXACT = set(WHOLE) - {'Danes', 'Northmen', 'Czechs', 'Boihaenum', 'Tuʻi Tonga Empire', 'Burundi', 'Rwanda', 'Bosnia-Herzegovina', 'Nepal', 'Canada', 'British North America (UK)'} | {
    'Franche-Comté', 'Lucca', 'Geneva', 'Netherlands Antilles', 'Sikkim (Indian princely state)', 'Kingdom of Hawaii', 'Thuringia', 'Confederate States',
    'United States', 'Florida', 'Florida (Spain)', 'Oregon Country', 'Guadeloupe', 'Martinique', 'French Guiana', 'Bali', 'Sakhalin', 'Hainan', 'Corsica', 'Sardinia', 'Sicily', 'Hispaniola (Spain)', 'Ceylon',
    'New South Wales', 'New South Wales (UK)', 'South Australia (UK)', 'Western Australia (UK)', 'Northern Territory (UK)', 'Queensland (UK)', 'Victoria (UK)', "Van Diemen's Land (UK)"}   # islands and the like: nothing to guess

NORTH_ITALY = ('Como', 'Cremona', 'Lecco', 'Lodi', 'Milano', 'Monza e Brianza', 'Pavia', 'Varese')
OLD_USA = ('Maine', 'New Hampshire', 'Vermont', 'Massachusetts', 'Rhode Island', 'Connecticut', 'New York', 'New Jersey', 'Pennsylvania', 'Delaware', 'Maryland', 'District of Columbia', 'Virginia',
           'West Virginia', 'North Carolina', 'South Carolina', 'Georgia', 'Kentucky', 'Tennessee', 'Ohio', 'Indiana', 'Illinois', 'Michigan', 'Wisconsin', 'Alabama', 'Mississippi')
PURCHASE = ('Louisiana', 'Arkansas', 'Missouri', 'Iowa', 'Minnesota', 'North Dakota', 'South Dakota', 'Nebraska', 'Kansas', 'Oklahoma', 'Montana')

# Where two states on one map claim the same land and only one can have held it: name: rows of (from, to, the states whose land is taken out of it).
# Not here: members of the Holy Roman Empire, colonies, vassals, unions and loose labels, which overlap for a reason.
TRIM = {
    # drawn with a neighbour's land inside
    'Viceroyalty of Peru': [(1783, 1815, ['Viceroyalty of New Granada', 'Viceroyalty of the Río de la Plata', 'United Provinces of the Río de la Plata', 'Paraguay'])],
    'Transvaal': [(*ALL, ['Swaziland'])], 'Natal': [(*ALL, ['Basutoland'])], 'Cape Colony': [(*ALL, ['Basutoland', 'Orange Free State'])],
    'Kingdom of Brazil': [(1870, 1871, ['Paraguay'])], 'Cambodia': [(1783, 1800, ['Cochin China'])], 'Greece': [(1836, 1836, ['Ionian Islands (UK)'])],
    'Portuguese Brazil': [(1648, 1648, ['Dutch Brazil'])], 'Prussia': [(1783, 1800, ['Mecklenburg-Strelitz']), (1815, 1861, ['Denmark', 'Holstein', 'Thuringia', 'Saxony', 'Electoral Hesse', 'Hanover', 'Mecklenburg-Schwerin'])],
    'Holy Roman Empire': [(1279, 1600, ['Poland', 'Hungary', 'Imperial Hungary', 'Denmark', 'France', 'Venice', 'Papal States']),
                          (1648, 1715, ['France', 'Venice', 'Papal States', 'Swiss Confederation', 'Republic of the Seven Zenden'])],
    'Western Roman Empire': [(500, 500, ['Armorica'])],
    # Telangana was Bahmani, and the coast from the Krishna south to Udayagiri was the Gajapatis' until 1514 (The Suryavamsi Gajapatis of Orissa, ch. 5, on wisdomlib.org)
    'Golkonda': [(1492, 1492, ['Berar', 'Gondwana'])],
    'Vijayanagara': [(1492, 1500, ['Golkonda', lambda e: e['districts']('IND', 'Andhra Pradesh', 'Krishna', 'West Godavari', 'East Godavari', 'Guntur', 'Prakasam')
                                   .union(e['districts']('IND', 'Andhra Pradesh', 'Sri Potti Sriramulu Nellore').intersection(e['Polygon']([(79, 14.5), (81, 14.5), (81, 16), (79, 16)]))).union(e['Polygon']([(80, 16.8), (83, 16.8), (83, 19.5), (80, 19.5)]))]),
                     (1648, 1648, ['Golkonda'])],
    # rough estimates give way to better outlines
    'Armorica': [(500, 500, ['Franks'])], 'Picts': [(800, 800, ['Scots'])], 'Welsh': [(800, 800, ['Mercia'])], 'Basques': [(500, 500, ['Visigoths'])], 'Scotland': [(1066, 1066, ['Norway'])],
    'England and Ireland': [(1600, 1600, ['Scotland'])], 'Habsburg Netherlands': [(1530, 1600, ['France'])], 'Lombardy': [(1783, 1836, ['Kingdom of Sardinia'])], 'Swabia': [(1800, 1800, ['Baden'])],
    'Buganda': [(1815, 1836, ['Nkore'])], 'Bunyoro': [(1900, 1900, ['Buganda'])], 'Bagirmi': [(*ALL, ['Wadai'])], 'First Samori Empire': [(*ALL, ['Tukular Caliphate'])], 'Dahomey': [(1861, 1900, ['Cotonou'])],
    'Ivory Coast': [(1861, 1880, ['Asante'])], 'Senegal': [(1530, 1530, ['Songhai'])], 'Senegal (FR)': [(1861, 1880, ['Futa Toro'])], 'Xhosa': [(*ALL, ['Cape Colony'])], 'Ibadan': [(*ALL, ['Sokoto Caliphate'])],
    'Blemmyes': [(500, 500, ['Makkura'])], 'Beylik of Constantine': [(*ALL, ['Algeria (France)'])], 'Emirate of Abdelkader': [(*ALL, ['Algeria (France)'])],
    'Hadramaut': [(1530, 1700, ['Ottoman Empire', 'Mahra'])], 'Oman': [(1530, 1530, ['Portugal'])], 'Shirvan': [(1066, 1066, ['Arran', 'Artsakh'])],   # the Kura was the border: Arran on its right bank, Shirvan on its left
    'Quazaq Khanate': [(1600, 1600, ['Nogai Horde'])], 'Mongols': [(1066, 1066, ['Liao'])], 'Shan states': [(1600, 1648, ['Ming Chinese Empire', 'Post-Ming Warlords'])], 'Mon state': [(*ALL, ['Pyu state'])],
    'Klachuris': [(1066, 1066, ['Western Chalukyas', 'Chandellas'])], 'Rajputs': [(1800, 1800, ['Maratha Confederacy', 'Afghanistan'])],
    'Sindh': [(1836, 1836, ['Sikh Empire'])], 'Malabar': [(1783, 1783, ['Mysore'])],
    'Quebec': [(*ALL, ['Acadian Peninsula (UK)'])], 'Mixtec Empire': [(1500, 1500, ['Aztec Empire'])],
    "Ben 'Zaa/Binnizá/Mén Diiste/Bene Xhon (Zapoteco)": [(1492, 1492, ['Mexihcah (Triple Alliance)'])],
    'Nahua ( Morelos, Puebla, Tlaxcala, Veracruz, Hidalgo, San Luis Potosi)': [(1492, 1492, ["Ben 'Zaa/Binnizá/Mén Diiste/Bene Xhon (Zapoteco)"])],
}


def built(env):
    """name: rows of (from, to, function giving the shape)."""
    P, K, C = env['provinces'], env['country'], env['C']
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    def U(*g):
        return unary_union(g)

    def D(codes, *outline):
        """The districts whose middle lies in a rough outline."""
        o, out = Polygon(outline), []
        for a3 in codes.split():
            units = [r[3] for rows in env['admin'](a3).values() for r in rows] or env['units_of'](a3)   # no districts: provinces
            out += [g for g in units if o.contains(g.representative_point())]
        assert out, codes
        return unary_union(out)

    T = {n: [(*ALL, lambda v=v: K(*v.split()))] for n, v in WHOLE.items()}

    def add(name, *rows):
        T.setdefault(name, []).extend(r if len(r) == 3 else (*ALL, r[0]) for r in rows)

    merina = lambda: D('MDG', (46.7, -19.7), (48.2, -19.7), (48.2, -18.2), (46.7, -18.2))
    # Africa
    add('Merina Kingdom', (merina,))
    add('Madagascar', (0, 1783, lambda: K('MDG').difference(merina())), (1800, 1880, lambda: K('MDG').difference(C(1800, 'Merina Kingdom'))), (1881, 1900, lambda: K('MDG')))
    T['Madagascar'][1:2] = [(1800, 1800, T['Madagascar'][1][2]), (1861, 1880, lambda: K('MDG').difference(C(1861, 'Merina Kingdom')))]
    add('Mossi States', (lambda: P('BFA', 'Bam', 'Bazéga', 'Boulgou', 'Boulkiemdé', 'Ganzourgou', 'Kadiogo', 'Koulpélogo', 'Kouritenga', 'Kourwéogo', 'Loroum', 'Namentenga', 'Oubritenga', 'Passoré',
                                 'Sanmatenga', 'Yatenga', 'Zondoma', 'Zoundwéogo'),))
    add('Benin', (0, 1300, lambda: P('NGA', 'Edo')), (1301, 1700, lambda: P('NGA', 'Edo', 'Delta', 'Ondo', 'Ekiti')))
    add('Portuguese Guinea', (0, 1880, lambda: P('GNB', 'Cacheu', 'Biombo', 'Bissau', 'Bolama')), (1881, 1900, lambda: K('GNB')))
    add('Congo', (1815, 1900, lambda: P('AGO', 'Zaire', 'Uíge')))
    add('Oyo', (0, 1600, lambda: P('NGA', 'Oyo')))
    add('Senegal', (1530, 1600, lambda: P('SEN', but=('Ziguinchor', 'Sédhiou', 'Kolda', 'Kédougou'))), (1900, 1900, lambda: K('SEN')))
    add('Senegal (FR)', (lambda: P('SEN', 'Saint-Louis', 'Louga', 'Thiès', 'Dakar', 'Matam'),))
    add('Hausa States', (lambda: U(P('NGA', 'Kano', 'Katsina', 'Zamfara', 'Sokoto', 'Kebbi', 'Kaduna', 'Jigawa'), P('NER', 'Maradi')),))
    add('Lozi', (lambda: P('ZMB', 'Western'),))
    add('Spanish Guinea', (1783, 1836, lambda: P('GNQ', 'Annobón', 'Bioko Norte', 'Bioko Sur')))
    add('Portuguese East Africa', (1815, 1836, lambda: P('MOZ', 'Sofala', 'Zambezia')), (1900, 1900, lambda: K('MOZ')))
    add('Buganda', (1815, 1880, lambda: D('UGA', (30.6, -1.1), (33.4, -1.1), (33.4, .95), (32.2, .95), (31, .55))))   # before the counties taken from Bunyoro in the 1890s
    add('Bunyoro', (lambda: D('UGA', (29.9, .7), (31.2, .5), (32.2, 1.3), (32.2, 2.3), (30.8, 2.4)),))
    add('Nkore', (lambda: D('UGA', (29.9, -1.1), (31.5, -1.05), (31.5, .2), (30, .2)),))
    add('Dahomey', (lambda: P('BEN', 'Zou', 'Atlantique', 'Littoral', 'Kouffo'),))
    add('Cotonou', (lambda: P('BEN', 'Littoral'),))
    add('Luba', (1800, 1800, lambda: D('COD', (24.2, -8.6), (27.4, -8.2), (28, -6.4), (26, -5.6), (24.2, -6.6))))
    add('Kuba', (lambda: D('COD', (21, -4.2), (22, -4.2), (22, -5.3), (21, -5.3)),))
    add('Yeke', (lambda: D('COD', (25.8, -9), (28.6, -9), (28.6, -11.3), (25.8, -11.3)),))
    add('Kazembe', (lambda: P('ZMB', 'Luapula'),))
    add('Sultanate of Utetera', (lambda: D('COD', (23.8, -.8), (27.8, -.8), (28.6, -5.6), (24.3, -5.6)),))
    add('Teke', (lambda: P('COG', 'Plateaux', 'Pool', 'Brazzaville'),))
    add('Yaka', (lambda: D('COD', (16, -4.6), (18.8, -4.6), (18.8, -8.2), (16, -8.2)),))
    add('Mbailundu', (lambda: P('AGO', 'Huambo'),))
    add('Mirambo Unyanyembe Ukimbu', (lambda: D('TZA', (31, -3.7), (33.6, -3.7), (34.6, -6), (34.6, -6.7), (33.8, -8), (32.4, -8), (31, -5.4)),))
    add('Ndebele', (lambda: D('ZWE', (27.2, -18.8), (28.9, -18.8), (29.6, -19.4), (29.7, -20.5), (29.1, -21.2), (27.2, -21.2)),))
    add('Rozwi', (lambda: P('ZWE', 'Matabeleland North', 'Matabeleland South', 'Bulawayo', 'Midlands', 'Masvingo'),))
    add('Mwenemutapa', (lambda: U(P('ZWE', 'Mashonaland Central', 'Mashonaland East', 'Mashonaland West', 'Harare'), D('MOZ', (30.4, -17.8), (35.3, -18), (34.8, -16), (30.4, -15.6))),))
    add('Great Zimbabwe', (lambda: P('ZWE', 'Masvingo', 'Midlands', 'Matabeleland South'),))
    add('Sotho', (0, 1800, lambda: U(K('LSO'), P('ZAF', 'Free State'))), (1801, 1900, lambda: U(K('LSO'), D('ZAF', (27, -29.6), (28.5, -28), (28.8, -28.6), (27.4, -29.6)))))   # with the west bank of the Caledon
    add('Xhosa', (lambda: P('ZAF', 'Eastern Cape'),))
    add('Zulu', (1783, 1800, lambda: D('ZAF', (30.8, -29), (32.6, -29), (32.6, -27.8), (30.8, -27.8))))
    add('Cape Colony', (1871, 1900, lambda: P('ZAF', 'Western Cape', 'Eastern Cape', 'Northern Cape')))
    islands = lambda: P('TZA', 'Kaskazini-Pemba', 'Kaskazini-Unguja', 'Kusini-Pemba', 'Zanzibar South and Central', 'Zanzibar West')
    add('Zanzibar', (0, 1800, islands))
    add('Sultanate of Zanzibar', (1900, 1900, islands))
    add('Islamic city-states', (lambda: U(islands(), P('TZA', 'Tanga', 'Pwani', 'Dar-Es-Salaam', 'Lindi', 'Mtwara'), P('KEN', 'Coast'), P('SOM', 'Jubbada Hoose', 'Shabeellaha Hoose', 'Banaadir')),))
    add('Gold Coast', (lambda: P('GHA', 'Central', 'Western', 'Greater Accra'),))
    add('Fante', (lambda: P('GHA', 'Central'),))
    add('Akan', (lambda: P('GHA', 'Ashanti', 'Western', 'Central', 'Eastern', 'Brong Ahafo'),))
    add('Asante', (1900, 1900, lambda: P('GHA', 'Ashanti', 'Brong Ahafo')))
    add('Kong Empire', (0, 1800, lambda: U(P('CIV', 'Savanes', 'Vallée du Bandama'), P('BFA', 'Komoé', 'Léraba', 'Kénédougou', 'Houet'))), (1861, 1880, lambda: D('CIV', (-5.4, 8.4), (-3.5, 8.4), (-3.5, 10), (-5.4, 10))))   # it had shrunk by then
    add('Kaarta', (lambda: D('MLI', (-11.6, 14.1), (-8.6, 14.1), (-8.6, 15.6), (-11.6, 15.6)),))
    add('Dendi Kingdom', (lambda: P('NER', 'Dosso'),))
    add('Mali', (lambda: P('GIN', 'Siguiri', 'Kankan', 'Kouroussa', 'Mandiana'),))
    add('Futa Jalon', (lambda: P('GIN', 'Labé', 'Pita', 'Dalaba', 'Mamou', 'Tougué', 'Mali', 'Lélouma', 'Koubia', 'Télimélé', 'Gaoual'),))
    add('Tukular Caliphate', (lambda: U(P('MLI', 'Ségou', 'Kayes', 'Koulikoro', 'Mopti', 'Bamako'), P('GIN', 'Dinguiraye')),))
    samori = lambda: P('GIN', 'Kankan', 'Kérouané', 'Mandiana', 'Siguiri', 'Kouroussa', 'Beyla')
    add('Wassoulou Empire', (samori,))
    add('First Samori Empire', (lambda: U(samori(), P('GIN', 'Kissidougou', 'Faranah'), P('CIV', 'Denguélé'), D('MLI', (-9, 10), (-6.6, 10), (-6.6, 12.4), (-9, 12.4))),))
    add('Ibadan', (lambda: P('NGA', 'Oyo', 'Osun'),))
    add('Borgu States', (lambda: U(P('BEN', 'Alibori', 'Borgou'), D('NGA', (2.6, 9), (4.5, 9), (4.7, 10.9), (3.5, 11.6), (2.6, 11.3))),))
    add('Lunda', (lambda: D('COD AGO', (21.3, -11.2), (23.8, -11.2), (23.8, -7.6), (21.3, -7.6)),))   # Cliopatria draws it on top of Kongo, 800 km too far west
    add('Air', (lambda: D('NER', (7.6, 16), (10.5, 16), (10.5, 21), (7.6, 21)).intersection(Polygon([(6, 15), (11, 15), (11, 19.8), (6, 19.8)])),))
    kanem = lambda: P('TCD', 'Kanem', 'Lac', 'Barh El Gazel')
    add('Kanem', (kanem,))
    add('Kanem-Bornu', (1279, 1279, lambda: U(kanem(), P('NER', 'Diffa'), P('NGA', 'Borno', 'Yobe'))))
    add('Bagirmi', (lambda: P('TCD', 'Chari-Baguirmi', 'Mayo-Kebbi Est', 'Hadjer-Lamis', "Ville de N'Djamena"),))
    add('Awsa', (lambda: D('ETH', (40.2, 10.9), (42.5, 10.9), (42.5, 12.8), (40.2, 12.8)),))
    add('Sierra Leone', (1815, 1880, lambda: P('SLE', 'Western')), (1900, 1900, lambda: K('SLE')))
    add('Egypt', (1900, 1900, lambda: K('EGY')))
    add('Imerina', (1900, 1900, merina))
    add('Beylik of Constantine', (lambda: P('DZA', 'Annaba', 'Batna', 'Biskra', 'Bordj Bou Arréridj', 'Béjaïa', 'Constantine', 'El Tarf', 'Guelma', 'Jijel', 'Khenchela', "M'Sila", 'Mila', 'Oum el Bouaghi',
                                          'Skikda', 'Souk Ahras', 'Sétif', 'Tébessa'),))
    add('Emirate of Abdelkader', (lambda: P('DZA', 'Aïn Defla', 'Aïn Témouchent', 'Chlef', 'Mascara', 'Médéa', 'Relizane', 'Saïda', 'Sidi Bel Abbès', 'Tiaret', 'Tissemsilt', 'Tlemcen', 'Mostaganem', 'Djelfa', 'Laghouat'),))
    add('Cyrenaica', (lambda: P('LBY', 'Al Butnan', 'Al Jabal al Akhdar', 'Al Marj', 'Al Qubbah', 'Benghazi'),))
    # Europe
    add('Luxembourg', (0, 1836, lambda: U(K('LUX'), P('BEL', 'Luxembourg'))), (1837, 1900, lambda: K('LUX')))
    add('Prussia', (1815, 1861, lambda: env['presets_defs'](env)['prussia']()[0][1].difference(P('DEU', 'Niedersachsen', 'Schleswig-Holstein', 'Hessen'))))
    empire = lambda: env['presets_defs'](env)['hre']()[0][1]
    add('Holy Roman Empire', (0, 1600, empire), (1601, 1900, lambda: empire().difference(K('NLD', 'CHE'))))   # both left in 1648
    add('Swabia', (lambda: P('DEU', 'Baden-Württemberg'),))
    add('Baden', (lambda: D('DEU', (7.4, 47.4), (8.3, 47.4), (8.4, 48.6), (9.6, 49.8), (8.4, 49.8), (7.6, 48.6)),))
    add('Mecklenburg-Strelitz', (lambda: D('DEU', (12.5, 53.1), (13.9, 53.2), (13.9, 53.8), (12.8, 53.8)),))
    add('Saxons', (lambda: P('DEU', 'Niedersachsen', 'Schleswig-Holstein', 'Bremen', 'Hamburg'),))
    lomb = lambda: P('ITA', *NORTH_ITALY, 'Bergamo', 'Brescia', 'Mantova', 'Sondrio')
    add('Lombardy', (1783, 1783, lambda: P('ITA', *NORTH_ITALY, 'Mantova')), (1800, 1836, lomb))
    add('Milano (Austria)', (lambda: P('ITA', *NORTH_ITALY),))
    add('Milan', (lambda: P('ITA', *NORTH_ITALY, 'Novara', 'Alessandria', 'Verbano-Cusio-Ossola'),))
    add('Venetia', (lambda: P('ITA', 'Belluno', 'Padova', 'Rovigo', 'Treviso', 'Venezia', 'Verona', 'Vicenza', 'Udine', 'Pordenone'),))
    add('Modena', (lambda: P('ITA', 'Modena', 'Reggio Emilia'),))
    add('Parma', (lambda: P('ITA', 'Parma', 'Piacenza'),))
    add('Sicily', (lambda: P('ITA', 'Agrigento', 'Caltanissetta', 'Catania', 'Enna', 'Messina', 'Palermo', 'Ragusa', 'Siracusa', 'Trapani'),))
    add('Sardinia', (lambda: P('ITA', 'Cagliari', 'Carbonia-Iglesias', 'Medio Campidano', 'Nuoro', 'Ogliastra', 'Olbia-Tempio', 'Oristrano', 'Sassari'),))
    add('Corsica', (lambda: P('FRA', 'Haute-Corse', 'Corse-du-Sud'),))
    add('Armorica', (lambda: P('FRA', 'Finistère', 'Morbihan', "Côtes-d'Armor", 'Ille-et-Vilaine'),))
    add('Republic of the Seven Zenden', (lambda: P('CHE', 'Valais'),))
    south = lambda: U(K('LUX'), P('BEL', but=('Liege',)))
    add('Habsburg Netherlands', (1530, 1530, lambda: U(south(), P('FRA', 'Nord', 'Pas-de-Calais'), P('NLD', 'Zeeland', 'Zuid-Holland', 'Noord-Holland', 'Utrecht', 'Noord-Brabant', 'Friesland', 'Overijssel'))),
        (1600, 1600, lambda: U(south(), P('FRA', 'Nord', 'Pas-de-Calais'))))
    add('Austrian Netherlands', (south,))
    add('Scotland', (lambda: P('GBR', *SCOT),))
    add('England and Ireland', (lambda: U(P('GBR', but=SCOT), K('IRL')),))
    ireland = lambda: U(K('IRL'), P('GBR', *ULSTER))
    add('Irlanda', (ireland,))
    add('Celtic kingdoms', (lambda: U(ireland(), P('GBR', *WALES)),))
    add('Welsh', (lambda: P('GBR', *WALES),))
    add('Scots', (lambda: U(P('GBR', 'Argyll and Bute'), D('GBR', (-6.3, 56.5), (-5, 56.5), (-5, 57), (-6.3, 57))),))   # Cliopatria's Dál Riata covers all of Scotland by 800
    add('Picts', (lambda: P('GBR', 'Highland', 'Moray', 'Aberdeenshire', 'Aberdeen', 'Angus', 'Perthshire and Kinross', 'Fife', 'Dundee', 'Orkney', 'Shetland Islands'),))
    add('Dumonii', (lambda: P('GBR', 'Devon', 'Cornwall', 'Plymouth', 'Torbay'),))
    add('Navarre', (lambda: P('ESP', 'Navarra'),))
    add('Basques', (lambda: P('ESP', 'Navarra', 'Gipuzkoa', 'Bizkaia', 'Álava'),))
    swedes = lambda: D('SWE', (11.5, 57), (19.5, 57), (19.5, 61), (12, 61))
    add('Swedes', (swedes,))
    add('Swedes and Goths', (swedes,))
    add('Dacia', (lambda: D('ROU', (21, 44.2), (26.8, 44.2), (26.8, 47.8), (22, 47.8)),))
    # Asia
    add('Kandy', (1648, 1648, lambda: K('LKA').difference(C(1648, 'Portuguese Ceylon'))), (1700, 1800, lambda: K('LKA').difference(C(1700, 'Dutch Ceylon'))))
    add('Ceylon', (1815, 1900, lambda: K('LKA')))
    add('Malaya', (lambda: P('MYS', but=('Sabah', 'Sarawak', 'Labuan')),))
    add('Malacca', (lambda: P('MYS', 'Melaka'),))
    add('Bali', (lambda: P('IDN', 'Bali'),))
    add('Hadramaut', (lambda: P('YEM', 'Hadramawt', 'Shabwah'),))
    add('Mahra', (lambda: P('YEM', 'Al Mahrah'),))
    oman = lambda: P('OMN', 'Muscat', 'Al Batnah North', 'Al Batnah South', 'Ad Dakhliyah', 'Ash Sharqiyah North', 'Ash Sharqiyah South')
    add('Muscat', (oman,))
    add('Oman', (1530, 1600, oman))
    add('Hainan', (lambda: P('CHN', 'Hainan'),))
    add('Sakhalin', (lambda: D('RUS', (141, 45.5), (145.2, 45.5), (145.2, 55), (141, 55)),))
    add('Arakan', (1800, 1815, lambda: P('MMR', 'Rakhine')))
    add('Shan states', (lambda: P('MMR', 'Shan', 'Kayah'),))
    add('Pegu', (lambda: P('MMR', 'Bago', 'Yangon', 'Mon', 'Ayeyarwady'),))
    add('Mon state', (lambda: P('MMR', 'Mon', 'Kayin', 'Bago', 'Yangon'),))
    add('Assam', (lambda: P('IND', 'Assam'),))
    add('Bengal', (0, 1600, lambda: U(K('BGD'), P('IND', 'West Bengal'))), (1601, 1900, lambda: U(K('BGD'), P('IND', 'West Bengal', 'Bihar'))))
    add('Khanate of Kalat', (lambda: P('PAK', 'Baluchistan'),))
    add('Punjab', (lambda: U(P('PAK', 'Punjab'), P('IND', 'Punjab')),))
    add('Multan', (lambda: D('PAK', (70, 28.4), (72.6, 28.4), (72.6, 31.2), (70, 31.2)),))
    raj = lambda: P('IND', 'Rajasthan')
    add('Rajastan', (raj,))
    add('Rajputana', (raj,))
    add('Rajputs', (raj,))
    add('Gujarat', (lambda: P('IND', 'Gujarat'),))
    add('Gondwana', (lambda: D('IND', (78, 21), (82, 21), (82.5, 24), (78, 24)),))
    add('Kalinga', (lambda: P('IND', 'Odisha'),))
    add('Western Gangas', (lambda: D('IND', (75.3, 11.8), (78.2, 11.8), (78.2, 14), (75.3, 14)),))
    add('Bundelkhand', (lambda: D('IND', (78, 23.8), (81.6, 23.8), (81.6, 26.1), (78, 26.1)),))
    add('Vijayanagara', (lambda: D('IND', (76.5, 12), (80.4, 12), (80.4, 16), (76.5, 16)),))
    add('Golkonda', (lambda: P('IND', 'Telangana'),))
    sind = lambda: P('PAK', 'Sind')
    add('Sind', (sind,))
    add('Sindh', (sind,))
    add('Cochin China', (lambda: D('VNM', (104.3, 8.3), (107.8, 10), (107.2, 12), (104.3, 11.2)),))
    # Americas
    add('United States', (1783, 1800, lambda: P('USA', *OLD_USA)), (1815, 1815, lambda: P('USA', *OLD_USA, *PURCHASE)), (1836, 1836, lambda: P('USA', *OLD_USA, *PURCHASE, 'Florida')),
        (1870, 1900, lambda: P('USA', but=('Hawaii',))))
    florida = lambda: P('USA', 'Florida')
    add('Florida', (florida,))
    add('Florida (Spain)', (florida,))
    add('Luisiana', (lambda: P('USA', 'Louisiana', 'Arkansas', 'Missouri'),))
    add('Oregon Country', (lambda: P('USA', 'Oregon', 'Washington', 'Idaho'),))
    add("Rupert's Land", (lambda: env['RUPERT'].intersection(K('CAN', 'USA')),))
    add('Quebec', (lambda: D('CAN', (-79.5, 45), (-71, 44.9), (-69, 47), (-64, 48.2), (-64, 49.5), (-68, 50), (-76, 48.5), (-79.5, 47)),))
    add('Acadian Peninsula (UK)', (lambda: P('CAN', 'Nova Scotia', 'New Brunswick', 'Prince Edward Island'),))
    add('Hispaniola (Spain)', (0, 1648, lambda: K('HTI', 'DOM', 'PRI')), (1649, 1900, lambda: K('DOM', 'PRI')))
    add('Guadeloupe', (lambda: P('FRA', 'Guadeloupe'),))
    add('Martinique', (lambda: P('FRA', 'Martinique'),))
    guyane = lambda: P('FRA', 'Guyane française')
    add('French Guiana', (guyane,))
    add('Cayenne', (guyane,))
    west, east = ('Essequibo Islands-West Demerara', 'Pomeroon-Supenaam'), ('Demerara-Mahaica', 'Mahaica-Berbice', 'East Berbice-Corentyne')
    add('Essequibo', (lambda: P('GUY', *west, 'Cuyuni-Mazaruni'),))
    add('British Guiana', (0, 1800, lambda: P('GUY', *west, *east, 'Upper Demerara-Berbice')), (1801, 1900, lambda: K('GUY')))
    add('Guiana', (lambda: P('GUY', *west, *east, 'Upper Demerara-Berbice'),))
    add('Guyana (Netherlands)', (lambda: U(P('GUY', *west, *east), P('SUR', but=('Sipaliwini',))),))
    add('Dutch Brazil', (lambda: P('BRA', 'Pernambuco', 'Paraíba', 'Rio Grande do Norte', 'Alagoas', 'Ceará'),))
    add('Chimú Empire', (lambda: P('PER', 'La Libertad'),))
    add('Moche', (lambda: P('PER', 'La Libertad', 'Lambayeque'),))
    add('Nazca', (lambda: P('PER', 'Ica'),))
    add('Huari Empire', (lambda: P('PER', 'Ayacucho', 'Huancavelica', 'Apurímac', 'Junín', 'Lima', 'Lima Province', 'Callao', 'Ica', 'Áncash', 'Arequipa', 'Cusco', 'Huánuco', 'Pasco'),))
    add('Tiahuanaco Empire', (lambda: U(P('BOL', 'La Paz', 'Oruro', 'Cochabamba'), P('PER', 'Puno', 'Moquegua', 'Tacna'), P('CHL', 'Arica y Parinacota')),))
    add('Aymara kingdoms', (lambda: U(P('BOL', 'La Paz', 'Oruro', 'Potosí'), P('PER', 'Puno')),))
    add('Muisca', (lambda: P('COL', 'Cundinamarca', 'Boyacá', 'Bogota'),))
    add('Kaqchikel', (lambda: P('GTM', 'Chimaltenango', 'Sacatepéquez', 'Sololá'),))
    mixtec = lambda: D('MEX', (-98.7, 15.9), (-97, 15.9), (-97, 18.4), (-98.7, 18.4))
    zapotec = lambda: D('MEX', (-97, 15.6), (-94.3, 15.9), (-94.6, 17.8), (-97, 17.8))
    add('Toltec Empire', (lambda: P('MEX', 'Hidalgo'),))
    add('Veracruz civilization', (lambda: P('MEX', 'Veracruz'),))
    add('Mixtec Empire', (mixtec,))
    add('Mixtecs', (mixtec,))
    add('Zapotec Empire', (zapotec,))
    add("Ben 'Zaa/Binnizá/Mén Diiste/Bene Xhon (Zapoteco)", (zapotec,))
    aus = lambda *n: (lambda: P('AUS', *n))
    add('New South Wales', (aus('New South Wales', 'Victoria', 'Queensland', 'Tasmania', 'Australian Capital Territory'),))
    add('New South Wales (UK)', (0, 1836, aus('New South Wales', 'Victoria', 'Queensland', 'Australian Capital Territory')), (1837, 1900, aus('New South Wales', 'Australian Capital Territory')))
    for n, q in (('South Australia (UK)', 'South Australia'), ('Western Australia (UK)', 'Western Australia'), ('Northern Territory (UK)', 'Northern Territory'), ('Queensland (UK)', 'Queensland'),
                 ('Victoria (UK)', 'Victoria'), ("Van Diemen's Land (UK)", 'Tasmania')):
        add(n, (aus(q),))

    # ---- the last of them: places the atlas put in the wrong spot, peoples without borders, posts on a coast
    # Africa
    add('Blemmyes', (lambda: P('SDN', 'Red Sea'),))
    add('Shoa', (lambda: D('ETH', (38.3, 8.5), (40.6, 8.5), (40.6, 10.6), (38.3, 10.6)),))
    add('Darfur', (0, 1600, lambda: P('SDN', 'North Darfur', 'Western Darfur', 'Central Darfur').intersection(D('SDN', (21, 8), (27.6, 8), (27.6, 15.2), (21, 15.2)))))
    add('Wadai', (0, 1600, lambda: P('TCD', 'Ouaddaï', 'Wadi Fira')))
    dendi = lambda: P('NER', 'Tillabéri', 'Niamey')
    add('Songhai', (1648, 1700, lambda: U(dendi(), P('BFA', 'Oudalan', 'Séno', 'Yagha', 'Komondjari'))), (1701, 1800, lambda: U(dendi(), P('BFA', 'Yagha'))))
    add('Portuguese East Africa', (1648, 1800, lambda: P('MOZ', 'Sofala', 'Zambezia')))
    add('Delagoa Bay', (lambda: P('MOZ', 'Maputo'),))
    add('Senegal', (1648, 1836, lambda: U(P('SEN', 'Dakar'), D('SEN', (-16.8, 15.6), (-15.9, 15.6), (-15.9, 16.5), (-16.8, 16.5)))))
    toro = lambda: U(P('SEN', 'Matam'), D('SEN', (-15.7, 15.7), (-13.5, 15.7), (-13.5, 16.9), (-15.7, 16.9)))
    add('Futa Toro', (toro,))
    add('Tekrur', (toro,))
    add('Kali', (lambda: P('MLI', 'Kayes'),))
    add('Africa', (lambda: P('NGA', 'Osun', 'Ondo'),))
    add('Rift Valley States', (lambda: U(K('RWA', 'BDI'), D('UGA', (29.4, -1.6), (31.1, -1.1), (31.2, 1), (29.6, .9))),))
    add('Somalia', (lambda: K('SOM', 'SOL'),))
    add('Liberia', (1836, 1836, lambda: P('LBR', 'Montserrado', 'Margibi', 'Grand Bassa')))
    add('Gambia', (0, 1880, lambda: P('GMB', 'Banjul', 'West Coast')), (1881, 1900, lambda: K('GMB')))
    add('Harer (Egypt)', (lambda: U(P('ETH', 'Harari People', 'Dire Dawa'), D('ETH', (41.3, 8.7), (43.4, 8.9), (43.4, 11), (41.3, 10))),))
    add('Rabih az-Zubayr', (lambda: P('CAF', 'Vakaga', 'Bamingui-Bangoran', 'Haute-Kotto'),))
    add('Lagos', (lambda: P('NGA', 'Lagos'),))
    add('Calabar', (lambda: D('NGA', (8.05, 4.4), (8.8, 4.4), (8.8, 5.45), (8.15, 5.45)).intersection(P('NGA', 'Cross River')),))
    add('Ivory Coast', (lambda: P('CIV', 'Sud-Comoé', 'Lagunes', 'Agnéby'),))
    add('Spanish Guinea', (1861, 1880, lambda: P('GNQ', 'Annobón', 'Bioko Norte', 'Bioko Sur', 'Litoral')), (1881, 1900, lambda: K('GNQ')))
    add('Gabon', (0, 1880, lambda: P('GAB', 'Estuaire', 'Ogooué-Maritime')), (1881, 1900, lambda: K('GAB')))
    add('Barotse', (lambda: P('ZMB', 'Western'),))
    add('Benin', (1861, 1900, lambda: P('NGA', 'Edo')))
    add('Opobo', (lambda: D('NGA', (7.2, 4.2), (7.95, 4.2), (7.95, 4.9), (7.2, 4.9)),))
    add('Ato trading confederacy', (lambda: P('NGA', 'Abia', 'Imo', 'Ebonyi'),))
    add('Accra', (lambda: P('GHA', 'Greater Accra'),))
    add('Second Samori Empire', (lambda: P('CIV', 'Savanes', 'Worodougou', 'Vallée du Bandama', 'Zanzan'),))
    add('Kong', (lambda: D('CIV', (-5.4, 8.4), (-3.5, 8.4), (-3.5, 10), (-5.4, 10)),))
    # Europe and the Caucasus
    for n, a3, q in (('Lucca', 'ITA', ['Lucca']), ('Geneva', 'CHE', ['Genève']), ('Thuringia', 'DEU', ['Thüringen']), ('Franche-Comté', 'FRA', ['Doubs', 'Jura', 'Haute-Saône']),
                     ("Rus' Khaganate", 'RUS', ['Leningrad', 'City of St. Petersburg', 'Novgorod']), ('Tashir', 'ARM', ['Lori', 'Tavush']), ('Emirate of Tiflis', 'GEO', ['Tbilisi']),
                     ('Syunik', 'ARM', ['Syunik', 'Vayots Dzor']), ('Artsakh', 'AZE', ['Kəlbəcər', 'Xocalı', 'Xocavənd', 'Şuşa', 'Stepanakert', 'Tərtər', 'Ağdam']), ('Goghtn', 'AZE', ['Ordubad', 'Culfa']),
                     ('Maskat', 'AZE', ['Xaçmaz', 'Qusar', 'Quba', 'Dəvəçi']),
                     ('Arran', 'AZE', ['Gəncə', 'Goranboy', 'Bərdə', 'Yevlakh', 'Yevlakh Rayon', 'Şəmkir', 'Xanlar', 'Samux', 'Naftalan', 'Ağcabədi', 'Beyləqan', 'Mingəçevir', 'Daşkəsən', 'İmişli', 'Saatlı', 'Füzuli'])):
        add(n, (lambda a3=a3, q=q: P(a3, *q),))
    add('Kakheti-Hereti', (lambda: U(P('GEO', 'Kakheti'), P('AZE', 'Balakən', 'Zaqatala', 'Qax', 'Şəki')),))
    add('Lombardy', (1648, 1715, lambda: P('ITA', 'Mantova')))
    add('Montenegro', (0, 1836, lambda: P('MNE', 'Cetinje', 'Danilovgrad')))
    # Asia
    add('Mascat', (lambda: U(oman(), P('OMN', 'Musandam', 'Al Buraymi', 'Al Dhahira'), K('ARE')),))
    add('Gharra', (lambda: P('OMN', 'Al Wusta'),))
    add('Hindu kingdoms', (1, 1, lambda: U(P('IND', 'Uttar Pradesh', 'Bihar', 'Jharkhand', 'West Bengal'), K('BGD'))), (1700, 1715, lambda: U(C(1700, 'Nayaks of Madurai', 'Thanjavur Maratha Kingdom'), P('IND', 'Kerala'))))
    add('Kushan Principalities', (lambda: P('PAK', 'K.P.', 'Northern Areas', 'Azad Kashmir', 'F.C.T.', 'F.A.T.A.'),))
    add('Hindu states', (lambda: U(C(800, 'Karkota Dynasty'), P('IND', 'Odisha', 'Chhattisgarh')),))
    add('Rajput Clans and Small States', (raj,))
    add('Mahratta states', (lambda: P('IND', 'Rajasthan', 'Haryana', 'Delhi'),))
    add('Klachuris', (lambda: D('IND', (79, 21), (83.5, 21), (83.5, 24.2), (79, 24.2)),))
    add('Islamic states', (lambda: U(P('PAK', 'Sind'), P('IND', 'Gujarat'), D('IND', (74, 21.3), (78.5, 21.3), (78.5, 25), (74, 25))),))
    add('Islamic and Hindu states', (1648, 1648, lambda: P('IND', 'Odisha', 'Chhattisgarh')))
    add('Malabar', (lambda: P('IND', 'Kerala'),))
    add('Sikkim (Indian princely state)', (lambda: P('IND', 'Sikkim'),))
    borneo = lambda: U(P('IDN', 'Kalimantan Barat', 'Kalimantan Selatan', 'Kalimantan Tengah', 'Kalimantan Timur'), P('MYS', 'Sabah', 'Sarawak', 'Labuan'), K('BRN'))
    isthmus = lambda: U(P('MYS', but=('Sabah', 'Sarawak', 'Labuan')), P('THA', 'Chumphon', 'Krabi', 'Nakhon Si Thammarat', 'Narathiwat', 'Pattani', 'Phangnga', 'Phatthalung', 'Phuket', 'Prachuap Khiri Khan', 'Ranong',
                                                                       'Satun', 'Songkhla', 'Surat Thani', 'Trang', 'Yala'))
    add('Malay', (lambda: U(borneo(), K('PHL'), P('IDN', 'Sulawesi Barat', 'Sulawesi Selatan', 'Sulawesi Tengah', 'Sulawesi Tenggara', 'Sulawesi Utara', 'Gorontalo', 'Nusa Tenggara Barat')),))
    add('minor Hindu and Buddhist states', (0, 1000, isthmus), (1001, 1900, lambda: U(isthmus(), borneo())))
    add('Mongols', (lambda: U(P('MNG', 'Hentiy', 'Dornod', 'Selenge', 'Töv', 'Sühbaatar', 'Ulaanbaatar', 'Darhan-Uul'), D('RUS', (104, 49), (119, 49), (119, 53), (104, 53))),))
    add('Khanate of Sibir', (lambda: P('RUS', "Tyumen'", 'Omsk'),))
    # Between the Volga and the Yaik, south of the Samara, plus the lower Emba, where the Altyuly branch stayed; the steppe beyond was all but empty
    # (V. V. Trepavlov, Eastern and northern limits of the Nogai Horde, 2003, pp. 162-165). Moscow counted them as subjects, so its land overlaps.
    add('Nogai Horde', (1600, 1600, lambda: U(P('KAZ', 'Atyrau', 'West Kazakhstan'), D('RUS', (47.5, 46.9), (46.5, 47.9), (45.2, 48.7), (44.6, 48.7), (44.7, 49), (45.35, 49.2), (45.35, 49.6), (45.9, 49.95), (46.1, 50.6), (46.1, 51.4),
                                                                                       (46.85, 51.55), (46.95, 51.8), (47.8, 52), (48.25, 52.45), (48.9, 52.8), (49.8, 52.95), (51.2, 52.9), (52, 52.5), (52.4, 51.7), (52, 51), (49.5, 49), (48.8, 46.8)))))
    add('Post-Ming Warlords', (1700, 1700, lambda: P('CHN', 'Yunnan', 'Guizhou', 'Guangxi', 'Guangdong', 'Fujian')))   # the Three Feudatories' provinces
    add('Middag Kingdom', (lambda: P('TWN', 'Taichung City'),))
    add('Dutch Formosa', (lambda: P('TWN', 'Tainan City', 'Chiayi', 'Chiayi City', 'Kaohsiung City', 'Pingtung', 'Yunlin'),))
    add('Ceylon (Dutch)', (1648, 1648, lambda: P('LKA', 'Gālla', 'Mātara', 'Gampaha')))
    # Americas
    add('Miller', (lambda: D('USA', (-89.8, 32.6), (-87.5, 32.6), (-87.5, 35), (-89.8, 35)),))
    add('Coqs', (lambda: D('USA', (-125, 42.8), (-123.8, 42.8), (-123.8, 43.7), (-125, 43.7)),))
    add('Knucati', (lambda: D('USA', (-87.2, 33.9), (-85.4, 33.9), (-85.4, 35.2), (-87.2, 35.2)),))
    add('Obiwa', (lambda: D('CAN USA', (-92.5, 45.7), (-80, 45.7), (-80, 48), (-88, 50.5), (-92.5, 48.5)),))
    add('Virginia', (lambda: D('USA', (-78.8, 36.4), (-75.5, 36.6), (-75.4, 38), (-76.4, 38), (-77.2, 38.5), (-77.2, 39), (-78.3, 38.7)),))
    add('Massachusetts Bay', (0, 1690, lambda: P('USA', 'Massachusetts', 'New Hampshire')), (1691, 1900, lambda: P('USA', 'Massachusetts', 'Maine')))
    add('Louisiana', (lambda: P('USA', 'Louisiana', 'Mississippi'),))
    add('Kingdom of Hawaii', (lambda: P('USA', 'Hawaii'),))
    add('Confederate States', (lambda: env['on_map']('1861', 'Confederate States'),))
    add('United States', (1861, 1861, lambda: env['on_map']('1861', 'United States')))
    add('Mesoamerican city-states and chiefdoms', (lambda: P('MEX', 'Colima', 'Jalisco', 'Michoacán', 'Guerrero', 'Guanajuato', 'Puebla', 'Morelos', 'Tlaxcala', 'Veracruz'),))
    add('Nahua ( Morelos, Puebla, Tlaxcala, Veracruz, Hidalgo, San Luis Potosi)', (lambda: P('MEX', 'Morelos', 'Puebla', 'Tlaxcala', 'Veracruz', 'Hidalgo', 'San Luis Potosí'),))
    add('Mayas', (1700, 1900, lambda: P('MEX', 'Quintana Roo')))
    add("K'iche'", (lambda: P('GTM', 'Quiché', 'Totonicapán', 'Quezaltenango', 'Retalhuleu', 'Suchitepéquez'),))
    add('Nahua', (lambda: P('SLV', 'Ahuachapán', 'Santa Ana', 'Sonsonate', 'La Libertad', 'San Salvador', 'Cuscatlán', 'La Paz', 'San Vicente'),))
    add('Miskito', (lambda: U(P('NIC', 'Atlántico Norte'), P('HND', 'Gracias a Dios')),))
    add('Bostos', (lambda: D('CRI', (-85.2, 10.2), (-83.8, 10.2), (-83.8, 11.3), (-85.2, 11.3)),))
    add('Yazne', (lambda: P('ECU', 'El Oro'),))
    add('Andean states and chiefdoms', (lambda: P('PER', 'Cajamarca', 'Piura', 'Lambayeque', 'Áncash', 'Lima', 'Lima Province', 'Callao', 'Ica', 'Huánuco', 'Pasco', 'Junín', 'Huancavelica', 'Ayacucho', 'Apurímac', 'Cusco', 'Arequipa'),))
    add('Wari', (lambda: P('PER', 'Ayacucho', 'Huancavelica', 'Apurímac'),))
    add('Boe', (lambda: D('BRA', (-58, -18.5), (-52, -18.5), (-52, -14.5), (-58, -14.5)),))
    add('Surinam', (lambda: P('SUR', 'Marowijne', 'Saramacca', 'Wanica', 'Paramaribo', 'Commewijne', 'Para'),))
    add('Netherlands Antilles', (lambda: U(K('CUW', 'ABW'), P('NLD', 'Bonaire', 'Saba', 'St. Eustatius')),))
    return T

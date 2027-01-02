# Empire Revival

Bring back a state from the past and see what its land adds up to today: population, GDP, religion, military power and more, from real-world data. Also estimates its population and economy back then.

Live: https://zachzc3.github.io/empire-revival/

Companion to the [Alt History Atlas](https://zachzc3.github.io/alt-history-atlas/), which supplies the maps.

## What you can do

- **Through time**: a slider and play button under the map step through every atlas map from AD 1 to today, so you can watch a state grow, shrink and vanish (Poland from 1795 to 1918). States that renamed are followed as one line: Kievan Rus' → Muscovy → Russian Empire → USSR → Russia, Ottoman Empire → Turkey, Prussia → German Empire → Germany. The chart shows land, people then or people today at each map.
- **Napoleon and the USSR**: Napoleon's 1812 empire is built from its departments, district by district (the left bank of the Rhine, the Hanseatic coast to Lübeck, Rome, the Illyrian Provinces, Catalonia). Maps from 1980 on, the USSR's included, are made of whole present-day countries and provinces, so their outlines are already the real ones.
- **Real borders**: on every map taken from historical-basemaps (and on 1836, 1861, 1939, 1949 and 1962, which the atlas derives from the maps beside them), the territory is drawn with its real historical outline, clipped to today's coastline, rather than as a mosaic of modern units. Where that border cuts a district (or a province with no districts), the figures count the share of it inside, by area. A state gets its real shape only where the source shape closely matches the land the atlas gives it; otherwise it stays a mosaic of modern units.
- **District borders**: where a border cuts through a province, the map draws the districts (counties, powiats, raions) on each side. About 150 countries have district shapes, Poland and the UK included (UK wards: Office for National Statistics, Open Government Licence v3.0); the rest are drawn by province.
- **Compare mode**: press ⇄ Compare on any page to put two empires side by side: both maps at the same scale, every figure head to head with who leads and by how much, how much land they share, religion and the modern countries each covers. Links work too, e.g. `#compare/prussia/grancolombia`.
- **55 featured maps**, grouped by era: from Rome and Parthia in AD 1 through the Tang, Khmer, Mali, Aztec, Inca, Songhai and Safavid empires, Poland-Lithuania, the Swedish and Dutch empires, the British Empire of 1776 and 1920, Napoleon's empire, Gran Colombia, the Republic of Texas, the Kingdom of Prussia, the Empire of Brazil, Austria-Hungary, the United Arab Republic and the Soviet Union in 1989. Each shows a flag or emblem of its time. Many have a second layer to switch on: client kingdoms, colonies, dominions, the Warsaw Pact.
- **Any state in history**: search about 1,800 states across the atlas's 34 maps, such as Venice, Prussia or the Mali Empire, with their colonies and dependencies as an option.
- **Today's figures**: population, area, GDP (market and purchasing power), GDP per person, military spending, armed forces, nuclear warheads, a power score and life expectancy, each ranked against the countries of today, with the real country closest in size.
- **Back then**: population and GDP in the empire's own year, and its share of the world.
- **Religion** today, the **modern countries** it covers, and its **largest cities**.
- Every page has its own link, such as `#roman`, `#ussr` or `#atlas/1914/…`.

## How the numbers are made

- **Territory**: most featured empires, and about 1,228 state entries on the maps up to 1900 (a state counts once per map), use borders from Cliopatria (as corrected in the atlas's Every Year map), fitted to today's coastline. The Holy Roman, Napoleonic and Mexican empires and Prussia are put together from modern provinces and districts; Texas uses historical-basemaps (GPL-3.0). Where a border cuts a province, the figures count the share of its people and land inside. Songhai in 1600 is only Dendi, the part that outlived the Moroccan conquest of 1591. 64 more entries use OpenHistoricalMap (`tools/shape_ohm.py`), only where its outline names a source or is a well-documented border. The rest are put together from modern provinces and districts in `tools/shape_rest.py`: islands and the like, where that is exact (366), and 679 (mostly African kingdoms, small peoples and loose labels) where it is a hand-made estimate, which the page says. Where Cliopatria has nothing within 20 years of a map, the state borrows the closest year it does have, and the page names that year. Labels that cover several states or peoples ("Hindu kingdoms", "Islamic states") say so on the page. States the atlas shows before they existed or after they fell (Dutch Formosa in 1700, for example) carry a note with the date; the list is `OFF_DATE` in `app.js`. Where two states on one map claimed the same land and only one can have held it, it is taken out of the other (`TRIM` in `tools/shape_rest.py`); overlaps that were real, such as members of the Holy Roman Empire, colonies and vassals, are kept. Borders before 1800 are best estimates.
- **Today**: each modern country's latest figures, shared out by the people who live in the part the territory covers (province populations from Wikidata censuses). Population is solid; GDP, armed forces and religion are rougher, since they are not spread evenly within a country.
- **Nuclear warheads** follow a country's capital: the territory gets an arsenal if it holds that capital today.
- **Power score**: the average of the territory's shares of world population, GDP (PPP), military spending, armed forces and energy use, in the spirit of the Correlates of War index of national capability.
- **Back then**: each modern country's historical population (HYDE / Gapminder / UN) times the share the territory covers; GDP uses Maddison Project GDP per person (2011 dollars). Before a country's first Maddison figure, the world figure stands in, adjusted for how far ahead the country was later. Anything before 1800 is a broad guess.

## Data sources

- Our World in Data (CC BY 4.0), which republishes: World Bank (population, GDP, armed forces), SIPRI (military spending), Pew Research Center 2025 (religion), Energy Institute (energy), UN (life expectancy), Federation of American Scientists (nuclear warheads), Maddison Project Database 2023, HYDE.
- Borders: [Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria), Seshat Global History Databank (CC BY 4.0; [paper](https://doi.org/10.1038/s41597-025-04516-9)). Changes: fitted to modern coastlines, some states merged or trimmed. Samarkand and Bukhara, which it gives the Kazakh Khanate from 1475, stay with the Timurids until 1500.
- More borders: [OpenHistoricalMap](https://www.openhistoricalmap.org) contributors (CC0), for states Cliopatria lacks.
- Borders the sources above disagree on: the Nogai Horde in 1600 follows V. V. Trepavlov, [Eastern and northern limits of the Nogai Horde](https://elar.urfu.ru/handle/10995/2822) (2003, in Russian); Vijayanagara and Golkonda in 1492-1500 follow [The Suryavamsi Gajapatis of Orissa](https://www.wisdomlib.org/history/book/the-suryavamsi-gajapatis-of-orissa/d/doc1602977.html), ch. 5; Arran and Shirvan in 1066 are divided at the Kura, as in medieval geographers ([Arran](https://en.wikipedia.org/wiki/Arran_(Caucasus))).
- Check on the African estimates: Martha Wilfahrt, [Atlas of 19th c. African States](https://github.com/martha-wilfahrt/atlas-precolonial-african-states) (APSR 120(2), 2026, 419-438). It has no licence, so none of its shapes are used here; about a dozen of the site's own estimates were redrawn after comparing them with it.
- Maps from the Alt History Atlas: Natural Earth (public domain), geoBoundaries, historical-basemaps by A. Ourednik (GPL-3.0), Wikidata (CC0).
- Flags and emblems: Wikimedia Commons, each one credited by file, author and licence under its image (public domain or Creative Commons), and flag-icons (MIT). Where a state had no flag in the modern sense, the image is an emblem, coin, glyph or portrait from its era.

## Run locally

The page loads its data with `fetch`, so it needs a web server:

```
python -m http.server 8000
```

## Rebuilding the data

```
python tools/build_empires.py <natural-earth folder> <alt-history-atlas folder>
```

It copies the atlas's provinces, history maps and flags into `data/`, downloads the Our World in Data tables into `tools/cache/owid/`, and copies the district shapes (`data/admin/`), and writes `data/stats.json`, `data/units.json` and `data/presets.json`. Featured empires are defined in `PRESETS` in the script.

Precise borders come from another step, run after the build:

```
python tools/build_true.py <natural-earth folder> <historical-basemaps folder> [alt-history-atlas folder]
```

Given the atlas folder, it also copies the files to the atlas's `data/history/true`.

It writes `data/true/<map>.json`: each state's real shape clipped to the coastline, and the share of every unit its border cuts.

Better shapes come last:

```
python tools/shape_ohm.py                                                # fetch the OpenHistoricalMap outlines first
python tools/build_shapes.py <alt-history-atlas folder>                 # everything
python tools/build_shapes.py <alt-history-atlas folder> presets roman   # one featured empire
python tools/build_shapes.py <alt-history-atlas folder> maps 800        # one atlas map
```

It writes `data/shapes/`: an outline file per empire, one per atlas map, and `index.json` with what each covers. What each empire is made of, and which atlas states match which Cliopatria states, is set in `tools/shape_defs.py`. Where a state has a shape here, the page uses it instead of `data/true/`. Run it again after `build_empires.py` if the atlas's provinces change.

Flags and emblems come from a separate step, run before the build:

```
python tools/fetch_emblems.py            # fetch any that are missing
python tools/fetch_emblems.py prussia    # fetch one again
```

It writes `data/emblems/` and `data/emblems/credits.json`; the choices are in `EMBLEMS` at the top of the script. Commons rate-limits, so it is slow on purpose.

## Atlas navigation

The default page lists every featured empire from earliest to latest, with the first one (Rome in AD 1) open: its figures, then its map. Existing links such as `#roman` and `#atlas/ad1/4` still work. Use `#rankings` for the featured maps, `#places` for modern city lookup, and `#build` to combine countries. Custom selections can be shared, for example `#custom-FRA-ITA`. The Share button includes optional group selections in the fragment. PNG cards summarize the base territory and headline estimates.

The Roman timeline adds five Cliopatria snapshots, including `#rome117`. Run `python tools/atlas_extras.py /path/to/alt-history-atlas` after the regular shape build with the same cache and dependencies. It generates the five rome*.json shapes and extras.json with coverage and Natural Earth city coordinates in units.json order. The historical demographic series has no values for the five added years. Timeline charts leave those observations blank. The 395 view combines both courts and the 476 and 565 views follow the eastern empire.

Country layers use national averages. Physical regions in data/terrain.json are simplified Natural Earth 1:50m geography regions polygons (public domain), not elevations. data/continents.json comes from the companion Alt History Atlas. The continent filter counts a featured map if it includes population in a country on that continent. City lookup uses default group coverage and falls back to province membership where detailed point coverage is unavailable.

D3 7.9.0 and topojson-client 3.1.0 are bundled in vendor/ with their licenses. To check the user flows and both screen sizes, install Python Playwright and Chromium, start a static server, then run `python tools/test_atlas.py http://localhost:4173/` with the server URL. Set CHROMIUM to use a system browser.

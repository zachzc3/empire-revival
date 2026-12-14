# Empire Revival

Bring back a state from the past and see what its land adds up to today: population, GDP, religion, military power and more, from real-world data. Also estimates its population and economy back then.

Live: https://zachzc3.github.io/empire-revival/

Companion to the [Alt History Atlas](https://zachzc3.github.io/alt-history-atlas/), which supplies the maps.

## What you can do

- **24 featured empires**, from the Roman Empire in AD 1 through the British Empire of 1776 and 1920, the Napoleonic Empire of 1812, the Mexican Empire of 1822, Austria-Hungary in 1914 and the Soviet Union in 1989. Many have a second layer to switch on: client kingdoms, colonies, dominions, the Warsaw Pact.
- **Any state in history**: search about 1,800 states across the atlas's 33 maps, such as Venice, Prussia or the Mali Empire, with their colonies and dependencies as an option.
- **Today's figures**: population, area, GDP (market and purchasing power), GDP per person, military spending, armed forces, nuclear warheads, a power score and life expectancy, each ranked against the countries of today, with the real country closest in size.
- **Back then**: population and GDP in the empire's own year, and its share of the world.
- **Religion** today, the **modern countries** it covers, and its **largest cities**.
- Every page has its own link, such as `#roman`, `#ussr` or `#atlas/1914/…`.

## How the numbers are made

- **Territory**: real historical borders (historical-basemaps, GPL-3.0) laid over today's provinces, and over districts where a border cuts through one. The Napoleonic and Mexican empires are drawn from modern provinces.
- **Today**: each modern country's latest figures, shared out by the people who live in the part the territory covers (province populations from Wikidata censuses). Population is solid; GDP, armed forces and religion are rougher, since they are not spread evenly within a country.
- **Nuclear warheads** follow a country's capital: the territory gets an arsenal if it holds that capital today.
- **Power score**: the average of the territory's shares of world population, GDP (PPP), military spending, armed forces and energy use, in the spirit of the Correlates of War index of national capability.
- **Back then**: each modern country's historical population (HYDE / Gapminder / UN) times the share the territory covers; GDP uses Maddison Project GDP per person (2011 dollars). Before a country's first Maddison figure, the world figure stands in, adjusted for how far ahead the country was later. Anything before 1800 is a broad guess.

## Data sources

- Our World in Data (CC BY 4.0), which republishes: World Bank (population, GDP, armed forces), SIPRI (military spending), Pew Research Center 2025 (religion), Energy Institute (energy), UN (life expectancy), Federation of American Scientists (nuclear warheads), Maddison Project Database 2023, HYDE.
- Maps from the Alt History Atlas: Natural Earth (public domain), geoBoundaries, historical-basemaps by A. Ourednik (GPL-3.0), Wikidata (CC0).
- Flags: Wikimedia Commons (public domain) and flag-icons (MIT).

## Run locally

The page loads its data with `fetch`, so it needs a web server:

```
python -m http.server 8000
```

## Rebuilding the data

```
python tools/build_empires.py <natural-earth folder> <alt-history-atlas folder>
```

It copies the atlas's provinces, history maps and flags into `data/`, downloads the Our World in Data tables into `tools/cache/owid/`, and writes `data/stats.json`, `data/units.json` and `data/presets.json`. Featured empires are defined in `PRESETS` in the script.

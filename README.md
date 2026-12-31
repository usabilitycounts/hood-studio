# Hood Studio

A page that matches neighborhoods in Seattle, San Francisco, Portland and Edinburgh by feel, with who lives there and how many rent.

[See the public page](https://claude.ai/artifact/GKnCM94ijVhn8poSNHFkFK)

## Run it

There is no build step. Serve the folder and open the address it prints:

```bash
python3 -m http.server 5500
```

## What is here

- `index.html`: the page, with its styles and script
- `data.js`: one record per Seattle neighborhood, with its matches and renter figures, then the San Francisco places beyond those matches
- `about.js`: the longer text for each neighborhood
- `maps.js`: the map outlines, made by `map-source/make_maps.py`. Do not edit it by hand
- `walk.js`: the walkability index, made by `map-source/make_walk.py`, which reads it from the EPA
- `people.js`: 2020 census population and Trader Joe's stores, made by `map-source/make_people.py`, which holds the store list
- `income.js`: estimated median household income, made by `map-source/make_income.py` from census tract income bands
- `race.js`: race and ethnicity shares from the 2020 census, made by `map-source/make_race.py`
- `feel.js`: the longer "The feel" text for every neighborhood
- `who.js`: the "Who lives there" text for every neighborhood, written from the figures `map-source/make_who.py` prints
- `pros.js`: three pros and three cons for every place, written by hand
- `places.js`: about six recommended third places for every place, picked by hand from OpenStreetMap on 12/29/26
- `bars.js`: five bars for every place, made by `map-source/make_bars.py` from OpenStreetMap, with the hand picks listed in the script
- `buses.js`: the bus lines that stop in every place, with their official pages, made by `map-source/make_buses.py`. Run it again after a service change, and update the King County list address at the top first
- `edinburgh.js`: everything written by hand for Edinburgh: the text for its 60 places and its matches with Seattle
- `edinburgh-data.js`: Edinburgh's map, population, renters, ethnic groups and buses, made by `map-source/make_edinburgh.py`
- `edinburgh-spots.js`: Edinburgh's third places and bars, made by `map-source/make_edinburgh_spots.py` from the names in `map-source/edinburgh-picks.txt`
- `skyline-day.webp` and `skyline-night.webp`: the header picture, generated with AI (Edinburgh was made separately and joined onto the right end)
- `old-drawing/`: the earlier drawn skyline, no longer used

## Rebuild the maps, walkability and population

`map-source/portland.geojson` is not included, because the city does not state a license for it. Get the neighborhood boundaries from [City of Portland open data](https://gis-pdx.opendata.arcgis.com/datasets/1e95d9b9076742ed9a71de0535ac255c_3) as GeoJSON, save them under that name, then run:

```bash
cd map-source && python3 make_maps.py && python3 make_walk.py && python3 make_people.py
```

## Edinburgh

The three Edinburgh files load after the others and add to their lists. Outlines are the City of Edinburgh Council's Natural Neighbourhoods, and figures are from Scotland's Census 2022 (National Records of Scotland), both under the Open Government Licence v3.0. A renter is any home that is not owned. There is no walkability or income line, because the US sources do not cover Scotland.

## White Center

White Center is in unincorporated King County, not Seattle. Its outline is the census designated place, from the [Census Bureau's map server](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/5), and is kept in `map-source/seattle.geojson` with the rest. `map-source/seattle-water.json` holds the census water areas that shape the land around Seattle.

## Where the figures come from

All renter figures are from the American Community Survey, in different years: Seattle 2020 to 2024 (White Center 2019 to 2023), San Francisco 2012 to 2016, Portland 2017 to 2021. Walkability is the EPA National Walkability Index from 2021, on a scale of 1 to 20. The footer of the page links to each source.

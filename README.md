# Hood Studio

A page that matches neighborhoods in Seattle, San Francisco and Portland by feel, with who lives there and how many rent.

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
- `buses.js`: the bus lines that stop in every place, with their official pages, made by `map-source/make_buses.py`. Run it again after a service change, and update the King County list address at the top first
- `skyline-day.webp` and `skyline-night.webp`: the header picture, generated with AI
- `old-drawing/`: the earlier drawn skyline, no longer used

## Rebuild the maps, walkability and population

`map-source/portland.geojson` is not included, because the city does not state a license for it. Get the neighborhood boundaries from [City of Portland open data](https://gis-pdx.opendata.arcgis.com/datasets/1e95d9b9076742ed9a71de0535ac255c_3) as GeoJSON, save them under that name, then run:

```bash
cd map-source && python3 make_maps.py && python3 make_walk.py && python3 make_people.py
```

## Southcenter

Southcenter is in the city of Tukwila, not Seattle. Its outline is the Tukwila Urban Center, from the [city's map server](https://gisportal.tukwilawa.gov/server/rest/services/Tukwila_iMap/iMap_Community/MapServer), and is kept in `map-source/seattle.geojson` with the rest. `map-source/seattle-water.json` holds the census water areas that shape the land around Seattle.

## Where the figures come from

All renter figures are from the American Community Survey, in different years: Seattle 2020 to 2024 (Southcenter 2019 to 2023), San Francisco 2012 to 2016, Portland 2017 to 2021. Walkability is the EPA National Walkability Index from 2021, on a scale of 1 to 20. The footer of the page links to each source.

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
- `data.js`: one record per Seattle neighborhood, with its matches and renter figures
- `about.js`: the longer text for each neighborhood
- `maps.js`: the map outlines, made by `map-source/make_maps.py`. Do not edit it by hand
- `skyline-day.webp` and `skyline-night.webp`: the header picture, generated with AI
- `old-drawing/`: the earlier drawn skyline, no longer used

## Rebuild the maps

`map-source/portland.geojson` is not included, because the city does not state a license for it. Get the neighborhood boundaries from [City of Portland open data](https://gis-pdx.opendata.arcgis.com/datasets/1e95d9b9076742ed9a71de0535ac255c_3) as GeoJSON, save them under that name, then run:

```bash
cd map-source && python3 make_maps.py
```

## Where the figures come from

All renter figures are from the American Community Survey, in different years: Seattle 2020 to 2024, San Francisco 2012 to 2016, Portland 2017 to 2021. The footer of the page links to each source.

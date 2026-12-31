#!/usr/bin/env python3
"""Writes ../race.js: race and ethnicity in every place. Run: python3 make_race.py
From the 2020 census redistricting file (table P2, by block, as republished by Esri), added up over the same blocks as the
population in people.js: those whose center is inside the outline, or within 400 meters of a dot. Table P2 counts
everyone once: people who are Hispanic or Latino are one group, of any race, and the other groups leave them out.
Under 100 people there is no figure, because the census blurs small counts to protect privacy."""
import json
from concurrent.futures import ThreadPoolExecutor
from make_income import H, BLOCKS, CITIES, ask, inside, away
URL = 'https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/%s_Census_2020_Redistricting_Blocks/FeatureServer/0/query?'
STATE = {'53': 'Washington', '06': 'California', '41': 'Oregon'}
GROUPS = ['P0020005', 'P0020006', 'P0020008', 'P0020002', 'P0020007', 'P0020009', 'P0020010', 'P0020011']  # the order the page expects

def blocks(c):
    out = []; l, more = ask(BLOCKS, where=f"STATE='{c[:2]}' AND COUNTY='{c[2:]}'", outFields='GEOID,INTPTLAT,INTPTLON'); assert l and not more, c
    at = {a['GEOID']: (float(a['INTPTLON']), float(a['INTPTLAT'])) for a in l}  # the same block centers as people.js
    while True:
        l, more = ask(URL % STATE[c[:2]], where=f"STATE='{c[:2]}' AND COUNTY='{c[2:]}' AND P0010001>0", outFields='GEOID,P0010001,'+','.join(GROUPS), orderByFields='GEOID', resultOffset=len(out), resultRecordCount=2000)
        out += [(*at[a['GEOID'][-15:]], int(a['P0010001']), [int(a[g]) for g in GROUPS]) for a in l]
        if not more or not l: return out
if __name__ == '__main__':
    counties = [c for a in CITIES for c in a[4]]; B = dict(zip(counties, ThreadPoolExecutor(4).map(blocks, counties)))
    race, thin, total = {}, {}, {}
    for prefix, file, key, places, cs in CITIES:
        named = {}; every = [b for c in cs for b in B[c]]
        for f in json.load(open(H/f'{file}.geojson'))['features']:
            g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
        for i, v in places.items():
            if isinstance(v, str):
                R = [r for n in v.split(',') for r in named[n]]; xs, ys = zip(*(p for r in R for p in r)); W, E, S, N = min(xs), max(xs), min(ys), max(ys)
                mine = [b for b in every if W <= b[0] <= E and S <= b[1] <= N and inside(b[0], b[1], R)]
            else: mine = [b for b in every if away(b[0], b[1], v) <= 400]
            n = total[prefix+i] = sum(b[2] for b in mine); parts = [sum(b[3][k] for b in mine) for k in range(len(GROUPS))]
            assert sum(parts) == n, i
            if n < 100: thin[prefix+i] = n
            else: race[prefix+i] = [round(100*p/n, 1) for p in parts]
    (H.parent/'race.js').write_text('// Made by map-source/make_race.py from the 2020 census: percent of people who are White, Black or African American, Asian, Hispanic or Latino of any race,\n// American Indian or Alaska Native, Native Hawaiian or Pacific Islander, another race, two or more races. Everyone counts once.\nconst RACE = ' + json.dumps(race, separators=(',', ':')).replace(',"', ',\n"') + ';\n')
    people = json.loads((H.parent/'people.js').read_text().split('const PEOPLE = ')[1].split(';')[0])
    print(len(race), 'places; no figure:', thin); print('population differs from people.js:', {k: (v, total[k]) for k, v in people.items() if v != total[k]})
    for c in counties: n = sum(b[2] for b in B[c]); print(c, len(B[c]), n, [round(100*sum(b[3][k] for b in B[c])/n, 1) for k in range(len(GROUPS))])
    for k in ('chinatown-international-district', 'central-district', 'south-park', 'laurelhurst', 'rainier-beach', 'white-center', 'sf-chinatown', 'sf-bayview', 'pdx-cully', 'pdx-albina'): print(k, race.get(k))

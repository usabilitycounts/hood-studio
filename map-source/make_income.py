#!/usr/bin/env python3
"""Writes ../income.js: an estimated median household income for every place. Run: python3 make_income.py
Medians cannot be averaged, so this adds up households. For each census tract, the American Community Survey (2019 to
2023, table B19001, as republished by Esri) counts the households in 16 income bands. A place gets each tract's counts
in proportion to the share of the tract's homes inside its outline (2020 census blocks), and its median is where the
middle household falls, read evenly within that band, to the nearest $5,000. The top band is open, so a median there is only "over $200,000".
A place drawn as a dot uses the blocks within a quarter mile (400 meters). Under 100 households, there is no figure."""
import json, math, pathlib, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).parent
BLOCKS = 'https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer/10/query?'
TRACTS = 'https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/ACS_Household_Income_Distribution_Boundaries/FeatureServer/2/query?'
EDGES = [0, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 75, 100, 125, 150, 200]  # thousands of dollars, where each band starts
src = (H/'make_maps.py').read_text(); ns = {}; exec(src[src.index('SEA = {'):src.index('def rings')], ns)
CITIES = [('', 'seattle', 'S_HOOD', ns['SEA'], ['53033']), ('sf-', 'sf', 'name', {**ns['SF'], 'berkeley-s-telegraph-ave': (-122.2590, 37.8655)}, ['06075', '06001']),
          ('pdx-', 'portland', 'NAME', ns['PDX'], ['41051', '41005', '41067'])]
def ask(url, **q):
    for left in (2, 1, 0):
        try:
            d = json.load(urllib.request.urlopen(url + urllib.parse.urlencode({**q, 'returnGeometry': 'false', 'f': 'json'}), timeout=45))
            if 'features' in d: return [f['attributes'] for f in d['features']], d.get('exceededTransferLimit')
            raise OSError(str(d)[:200])
        except OSError:
            if not left: raise
def blocks(c):
    l, more = ask(BLOCKS, where=f"STATE='{c[:2]}' AND COUNTY='{c[2:]}'", outFields='GEOID,HU100,INTPTLAT,INTPTLON'); assert l and not more, c
    return [(float(a['INTPTLON']), float(a['INTPTLAT']), int(a['HU100']), a['GEOID'][:11]) for a in l]
def tracts(c):
    out, at = {}, 0
    while True:
        l, more = ask(TRACTS, where=f"GEOID LIKE '{c}%'", outFields='GEOID,'+','.join(f'B19001_{i:03}E' for i in range(1, 18)), orderByFields='GEOID', resultOffset=at, resultRecordCount=1000)
        for a in l: out[a['GEOID']] = [a[f'B19001_{i:03}E'] or 0 for i in range(2, 18)]
        at += len(l)
        if not more or not l: return out
def inside(x, y, R):
    odd = False
    for r in R:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: odd = not odd
    return odd
away = lambda x, y, d: math.hypot((x-d[0])*math.cos(math.radians(y)), y-d[1])*111320
def median(bands):  # in dollars; 200001 stands for the open top band
    half, run = sum(bands)/2, 0
    for i, n in enumerate(bands):
        if run+n >= half and n: return 200001 if i == 15 else 5000*round((EDGES[i]+(EDGES[i+1]-EDGES[i])*(half-run)/n)/5)
        run += n
if __name__ == '__main__':
    counties = [c for a in CITIES for c in a[4]]
    with ThreadPoolExecutor(12) as pool:
        b, t = pool.map(blocks, counties), pool.map(tracts, counties); B, T = dict(zip(counties, b)), dict(zip(counties, t))
    income, thin, whole = {}, {}, {}
    for prefix, file, key, places, cs in CITIES:
        every = [x for c in cs for x in B[c]]; bands = {k: v for c in cs for k, v in T[c].items()}; homes = defaultdict(int); named = {}
        for x, y, n, g in every: homes[g] += n
        for f in json.load(open(H/f'{file}.geojson'))['features']:
            g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
        for i, v in places.items():
            if isinstance(v, str):
                R = [r for n in v.split(',') for r in named[n]]; xs, ys = zip(*(p for r in R for p in r)); W, E, S, N = min(xs), max(xs), min(ys), max(ys)
                mine = [(n, g) for x, y, n, g in every if n and W <= x <= E and S <= y <= N and inside(x, y, R)]
            else: mine = [(n, g) for x, y, n, g in every if n and away(x, y, v) <= 400]
            part = defaultdict(int)
            for n, g in mine: part[g] += n
            tot = [sum(bands[g][k]*n/homes[g] for g, n in part.items() if g in bands) for k in range(16)]
            if sum(tot) < 100: thin[prefix+i] = round(sum(tot)); continue
            income[prefix+i] = median(tot)
            whole[prefix+i] = round(sum(n for g, n in part.items() if n >= .8*homes[g])/sum(part.values()), 2)
    (H.parent/'income.js').write_text('// Made by map-source/make_income.py: estimated median household income in dollars, American Community Survey 2019 to 2023, to the nearest $5,000.\n// 200001 means over $200,000, the top of the survey\'s range.\nconst INCOME = ' + json.dumps(income, separators=(',', ':')).replace(',"', ',\n"') + ';\n')
    print(len(income), 'places; no figure:', thin)
    print('counties', {c: (len(T[c]), median([sum(v[k] for v in T[c].values()) for k in range(16)])) for c in counties})
    s = sorted(income.items(), key=lambda p: p[1]); print('low', s[:16]); print('high', s[-34:])
    print('least aligned', sorted(whole.items(), key=lambda p: p[1])[:20], 'median share', sorted(whole.values())[len(whole)//2])

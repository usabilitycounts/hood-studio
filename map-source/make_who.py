#!/usr/bin/env python3
"""Prints the figures behind the "Who lives there" text in ../who.js. Run: python3 make_who.py
Same source and method as make_income.py: American Community Survey 2019 to 2023 counts by census tract, as republished by
Esri, shared out by the 2020 census blocks inside each outline. People are shared out by population and households by homes.
The text itself is written by hand from these, rounded to words such as "about half"."""
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from make_income import H, BLOCKS, CITIES, ask, inside, away
ESRI = 'https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/ACS_%s_Boundaries/FeatureServer/2/query?'
def span(t, l): return [f'{t}_{i:03}E' for i in l]
AGE = lambda a, b: span('B01001', [*range(a, b), *range(a+24, b+24)])
SETS = {  # name: (layer, share out by people or homes, fields to add up)
  'all': ('Total_Population', 0, ['B01001_001E']), 'kids': ('Total_Population', 0, AGE(3, 7)), '18-24': ('Total_Population', 0, AGE(7, 11)),
  '25-34': ('Total_Population', 0, AGE(11, 13)), '35-64': ('Total_Population', 0, AGE(13, 20)), '65+': ('Total_Population', 0, AGE(20, 26)),
  'homes': ('Household_Size', 1, ['B25009_001E']), 'solo': ('Household_Size', 1, span('B25009', [3, 11])), 'two': ('Household_Size', 1, span('B25009', [4, 12])),
  'adults': ('Living_Arrangements', 0, ['B09021_001E']), 'spouse': ('Living_Arrangements', 0, ['B09021_003E']), 'mates': ('Living_Arrangements', 0, ['B09021_007E']),
  'college': ('School_Enrollment', 0, span('B14002', [19, 22, 43, 46])), 'abroad': ('Nativity_Citizenship', 0, ['B05011_001E'])}
def layer(name, county):
    f = sorted({x for l, _, fs in SETS.values() if l == name for x in fs}); out, at = {}, 0
    while True:
        l, more = ask(ESRI % name, where=f"GEOID LIKE '{county}%'", outFields='GEOID,'+','.join(f), orderByFields='GEOID', resultOffset=at, resultRecordCount=1000)
        for a in l: out[a['GEOID']] = a
        at += len(l)
        if not more or not l: return out
def blocks(c):
    l, more = ask(BLOCKS, where=f"STATE='{c[:2]}' AND COUNTY='{c[2:]}'", outFields='GEOID,HU100,POP100,INTPTLAT,INTPTLON'); assert l and not more, c
    return [(float(a['INTPTLON']), float(a['INTPTLAT']), (int(a['POP100']), int(a['HU100'])), a['GEOID'][:11]) for a in l]
if __name__ == '__main__':
    names = sorted({v[0] for v in SETS.values()}); cols = ['kids', '18-24', '25-34', '35-64', '65+', 'college', 'abroad', 'spouse', 'mates', 'solo', 'two']
    for prefix, file, key, places, counties in CITIES:
        with ThreadPoolExecutor(6) as pool:
            every = [b for l in pool.map(blocks, counties) for b in l]; L = {n: {} for n in names}
            for (n, _), d in zip(jobs := [(n, c) for n in names for c in counties], pool.map(lambda j: layer(*j), jobs)): L[n] |= d
        whole = defaultdict(lambda: [0, 0]); named = {}
        for *_, n, g in every: whole[g][0] += n[0]; whole[g][1] += n[1]
        for f in json.load(open(H/f'{file}.geojson'))['features']:
            g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
        print(f"{'':32}{'people':>8}", *(f'{c:>7}' for c in cols), '   size')
        def show(i, mine):
            part = defaultdict(lambda: [0, 0])
            for n, g in mine: part[g][0] += n[0]; part[g][1] += n[1]
            t = {k: sum(sum(L[l][g][f] or 0 for f in fs)*n[w]/whole[g][w] for g, n in part.items() if g in L[l] and whole[g][w]) for k, (l, w, fs) in SETS.items()}
            base = lambda c: t['homes' if c in ('solo', 'two') else 'adults' if c in ('spouse', 'mates') else 'all'] or 1
            print(f"{i:32}{t['all']:8.0f}", *(f'{100*t[c]/base(c):7.0f}' for c in cols), f"{t['adults']/(t['homes'] or 1):7.1f}")
        for i, v in places.items():
            if isinstance(v, str):
                R = [r for n in v.split(',') for r in named[n]]
                xs, ys = zip(*(p for r in R for p in r)); W, E, S, N = min(xs), max(xs), min(ys), max(ys)
                show(prefix+i, [(n, g) for x, y, n, g in every if any(n) and W <= x <= E and S <= y <= N and inside(x, y, R)])
            else: show(prefix+i, [(n, g) for x, y, n, g in every if any(n) and away(x, y, v) <= 400])
        show('WHOLE CITY', [(n, g) for x, y, n, g in every if any(n) and any(inside(x, y, r) for k, r in named.items() if k != 'White Center')])

#!/usr/bin/env python3
"""Writes ../people.js: who lives in every place, and which places have a Trader Joe's. Run: python3 make_people.py
People: 2020 census blocks whose center falls inside the place's outline, added up. A place drawn as a dot has no
outline, so it counts the blocks within a quarter mile (400 meters) of the dot, rounded to the nearest hundred.
Trader Joe's: the store list below, from locations.traderjoes.com on 12/28/26. A place gets a store that is inside its
outline, or just outside it (150 meters, a block or two). A dot gets a store within 500 meters.
Stores in SOON are announced but not open yet: check them again now and then."""
import json, math, pathlib, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).parent
API = 'https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer/10/query?'
src = (H/'make_maps.py').read_text(); ns = {}; exec(src[src.index('SEA = {'):src.index('def rings')], ns)
CITIES = [('', 'seattle', 'S_HOOD', ns['SEA'], [('53', '033')]), ('sf-', 'sf', 'name', {**ns['SF'], 'berkeley-s-telegraph-ave': (-122.2590, 37.8655)}, [('06', '075'), ('06', '001')]),
          ('pdx-', 'portland', 'NAME', ns['PDX'], [('41', '051'), ('41', '005'), ('41', '067')])]
STORES = [('1700 Madison St', 47.61601, -122.3097), ('1916 Queen Anne Ave N', 47.63698, -122.35667), ('4555 Roosevelt Way NE', 47.66269, -122.31774), ('4609 14th Ave NW', 47.66261, -122.37425),
          ('4545 Fauntleroy Way SW', 47.56193, -122.38103), ('8726 Greenwood Ave N', 47.69313, -122.35535), ('401 NE Northgate Way', 47.70575, -122.32584), ('1885 University Ave', 37.87193, -122.27331),
          ('3 Masonic Ave', 37.78337, -122.44787), ('401 Bay St', 37.80552, -122.41374), ('1095 Hyde St', 37.79065, -122.41799), ('10 4th St', 37.78533, -122.40567), ('788 Laguna St', 37.77811, -122.42626),
          ('265 Winston Dr', 37.72665, -122.47631), ('555 9th St', 37.77111, -122.40738), ('4715 SE Cesar E. Chavez Blvd', 45.48882, -122.62355), ('4121 NE Halsey St', 45.53472, -122.62082),
          ('2122 NW Glisan St', 45.5261, -122.69516), ('7215 SW Garden Home Rd', 45.46617, -122.75088)]
SOON = {'401 NE Northgate Way'}

def blocks(c):
    q = dict(where=f"STATE='{c[0]}' AND COUNTY='{c[1]}'", outFields='POP100,INTPTLAT,INTPTLON', returnGeometry='false', f='json')
    d = json.load(urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=90)); assert d.get('features') and not d.get('exceededTransferLimit'), c
    return [(float(a['INTPTLON']), float(a['INTPTLAT']), int(a['POP100'])) for a in (f['attributes'] for f in d['features'])]
def inside(x, y, R):
    odd = False
    for r in R:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: odd = not odd
    return odd
def meters(x, y, R):  # to the nearest edge
    k = math.cos(math.radians(y)); m = 9
    for r in R:
        for a, b in zip(r, r[1:]):
            ax, ay, dx, dy = (a[0]-x)*k, a[1]-y, (b[0]-a[0])*k, b[1]-a[1]; L = dx*dx+dy*dy; t = max(0, min(1, -(ax*dx+ay*dy)/L)) if L else 0
            m = min(m, math.hypot(ax+t*dx, ay+t*dy))
    return m*111320
away = lambda x, y, d: math.hypot((x-d[0])*math.cos(math.radians(y)), y-d[1])*111320
people, near, shops = {}, {}, {}
B = dict(zip([c for a in CITIES for c in a[4]], ThreadPoolExecutor(6).map(blocks, [c for a in CITIES for c in a[4]])))
for prefix, file, key, places, counties in CITIES:
    named = {}; every = [b for c in counties for b in B[c]]
    for f in json.load(open(H/f'{file}.geojson'))['features']:
        g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
    for i, v in places.items():
        if isinstance(v, str):
            R = [r for n in v.split(',') for r in named[n]]; xs, ys = zip(*(p for r in R for p in r)); W, E, S, N = min(xs), max(xs), min(ys), max(ys)
            people[prefix+i] = sum(p for x, y, p in every if W <= x <= E and S <= y <= N and inside(x, y, R))
            hits = [(a, 0 if inside(x, y, R) else 1) for a, y, x in STORES if inside(x, y, R) or meters(x, y, R) <= 150]
        else:
            near[prefix+i] = round(sum(p for x, y, p in every if away(x, y, v) <= 400), -2); hits = [(a, 0) for a, y, x in STORES if away(x, y, v) <= 500]
        hits = [(a, 2 if a in SOON else o) for a, o in hits]
        if hits: shops[prefix+i] = sorted(hits, key=lambda h: h[1])
out = lambda n, d: f'const {n} = ' + json.dumps(d, separators=(',', ':')).replace(',"', ',\n"') + ';\n'
(H.parent/'people.js').write_text('// Made by map-source/make_people.py. PEOPLE: 2020 census count inside the outline. NEAR: people within a quarter mile, for places drawn as a dot.\n// SHOPS: Trader Joe\'s stores, [address, 0 inside the neighborhood, 1 just outside it, 2 not open yet].\n' + out('PEOPLE', people) + out('NEAR', near) + out('SHOPS', {k: v for k, v in shops.items()}))
print(len(people)+len(near), 'places,', len(shops), 'with a store'); print(near); print(shops); print(sorted(people.items(), key=lambda p: p[1])[:14]); print(sorted(people.items(), key=lambda p: -p[1])[:8]); print({k: people[k] for k in ('capitol-hill', 'pdx-buckman', 'pdx-st-johns', 'sf-castro', 'sf-chinatown', 'sf-noe-valley', 'pdx-pearl-district')})

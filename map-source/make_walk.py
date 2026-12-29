#!/usr/bin/env python3
"""Works out the EPA National Walkability Index for every place and writes ../walk.js. Run: python3 make_walk.py
The index covers census block groups. A place gets the average of the block groups inside its outline, counting each
by how many people live in the shared part. A place drawn as a dot uses everything within 400 meters of it."""
import json, math, pathlib, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).parent
API = 'https://geodata.epa.gov/arcgis/rest/services/OA/WalkabilityIndex/MapServer/0/query?'
src = (H/'make_maps.py').read_text(); ns = {}; exec(src[src.index('SEA = {'):src.index('def rings')], ns)
SF = {**ns['SF'], 'berkeley-s-telegraph-ave': (-122.2590, 37.8655)}
CITIES = [('', 'seattle', 'S_HOOD', ns['SEA'], "STATEFP='53' AND COUNTYFP='033'"), ('sf-', 'sf', 'name', SF, "STATEFP='06' AND COUNTYFP IN ('075','001')"),
          ('pdx-', 'portland', 'NAME', ns['PDX'], "STATEFP='41' AND COUNTYFP='051'")]

def groups(where):
    out = []
    while True:
        q = dict(where=where, outFields='NatWalkInd,TotPop,Ac_Land', outSR=4326, maxAllowableOffset=.0002, f='json', resultOffset=len(out), resultRecordCount=500, orderByFields='OBJECTID')
        d = json.load(urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=60)); assert 'features' in d, d
        out += d['features']
        if not d.get('exceededTransferLimit'): return out
def box(R): xs, ys = zip(*(p for r in R for p in r)); return min(xs), min(ys), max(xs), max(ys)
def inside(x, y, R, b):
    if not (b[0] <= x <= b[2] and b[1] <= y <= b[3]): return False
    odd = False
    for r in R:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: odd = not odd
    return odd
def city(a):
    prefix, file, key, places, where = a; named = {}; out = {}
    for f in json.load(open(H/f'{file}.geojson'))['features']:
        g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
    G = [(g['attributes'], g['geometry']['rings'], box(g['geometry']['rings'])) for g in groups(where) if g.get('geometry')]
    for i, v in places.items():
        if isinstance(v, str): R = [r for n in v.split(',') for r in named[n]]; b = box(R); ok = lambda x, y: inside(x, y, R, b)
        else:
            m = 400/111320; k = math.cos(math.radians(v[1])); b = (v[0]-m/k, v[1]-m, v[0]+m/k, v[1]+m); ok = lambda x, y: math.hypot((x-v[0])*k, y-v[1]) <= m
        near = [g for g in G if g[2][0] <= b[2] and g[2][2] >= b[0] and g[2][1] <= b[3] and g[2][3] >= b[1]]; total = weight = 0; N = 45
        for s in range(N):
            for t in range(N):
                x, y = b[0]+(s+.5)*(b[2]-b[0])/N, b[1]+(t+.5)*(b[3]-b[1])/N
                if not ok(x, y): continue
                g = next((g[0] for g in near if inside(x, y, g[1], g[2])), None)
                if g and g['NatWalkInd']: w = max(g['TotPop'], 1)/max(g['Ac_Land'], .1); total += w*g['NatWalkInd']; weight += w
        assert weight, i
        out[prefix+i] = round(total/weight, 1)
    return out
W = {}
for r in ThreadPoolExecutor(3).map(city, CITIES): W |= r
(H.parent/'walk.js').write_text('// Made by map-source/make_walk.py from the EPA National Walkability Index (2021), which runs from 1 to 20.\nconst WALK = ' + json.dumps(W, separators=(',', ':')).replace(',"', ',\n"') + ';\n')
print(len(W), 'places,', min(W.values()), 'to', max(W.values()))

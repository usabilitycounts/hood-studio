#!/usr/bin/env python3
"""Writes ../edinburgh-spots.js: third places and bars for Edinburgh, from OpenStreetMap. Run: python3 make_edinburgh_spots.py [saved Overpass file]
edinburgh-picks.txt holds the names, picked by hand. This looks up the kind, street and distance of each, taking the nearest place of that name."""
import json, pathlib, sys, urllib.parse, urllib.request
from make_edinburgh import EDI, SHAPE, away, inside, meters
H = pathlib.Path(__file__).parent; BOX = '(55.86,-3.40,55.995,-3.03)'
KIND = {'cafe': ('Cafe', 'coffee'), 'coffee': ('Coffee roaster', 'coffee'), 'bakery': ('Bakery', 'coffee'), 'deli': ('Deli', 'coffee'), 'ice_cream': ('Ice cream shop', 'coffee'), 'restaurant': ('Cafe and restaurant', 'coffee'), 'library': ('Library', 'book'), 'books': ('Bookstore', 'book'),
 'music': ('Record store', 'disc'), 'games': ('Game store', 'dice'), 'community_centre': ('Community center', 'users'), 'social_centre': ('Community center', 'users'), 'arts_centre': ('Arts center', 'users'), 'theatre': ('Theater', 'users'), 'cinema': ('Cinema', 'users'), 'marketplace': ('Market', 'users'),
 'museum': ('Museum', 'users'), 'gallery': ('Art gallery', 'users'), 'pub': ('Pub', 'beer'), 'bar': ('Bar', 'beer'), 'biergarten': ('Beer garden', 'beer'), 'brewery': ('Brewery', 'beer')}
if len(sys.argv) > 1: E = json.load(open(sys.argv[1]))['elements']
else:
    q = f'[out:json][timeout:150];(nwr["amenity"~"^({"|".join(k for k in KIND if k not in ("coffee","bakery","deli","books","music","games","museum","gallery","brewery"))})$"]["name"]{BOX};nwr["shop"~"^(books|bakery|coffee|music|games|deli)$"]["name"]{BOX};nwr["craft"="brewery"]["name"]{BOX};nwr["tourism"~"^(museum|gallery)$"]["name"]{BOX};);out center tags;'
    E = json.load(urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'hood-map-check/1.0'}), timeout=170))['elements']
P = {}
for e in E:
    t = e['tags']; kinds = [k for k in (t.get('amenity'), t.get('tourism'), t.get('shop'), t.get('craft')) if k in KIND]
    if kinds: c = e.get('center', e); P.setdefault(t['name'], []).append((c['lon'], c['lat'], kinds, t.get('addr:street', '')))
def far(i, x, y): v = SHAPE[i]; return max(0, away(x, y, v)-400) if isinstance(v, tuple) else 0 if inside(x, y, v) else meters(x, y, v)
third, bars, bad = {}, {}, []
for l in (H/'edinburgh-picks.txt').read_text().splitlines():
    if not l or l[0] == '#': continue
    i, a, b = l.split('|'); got = []
    for names, want, drink in ((a, 6, False), (b, 5, True)):
        out = []
        for n in names.split(';'):
            n, _, shown = n.partition('=')
            c = [(far(i, x, y), k, s) for x, y, ks, s in P.get(n, []) for k in [next((k for k in ks if (KIND[k][1] == 'beer') == drink), None)] if k]
            if not c: bad.append((i, n, [p[2] for p in P.get(n, [])])); continue
            d, k, s = min(c, key=lambda q: q[0]); miles = round(d/1609, 1) if d > 100 else .1 if d > 25 else 0
            if d > (1300 if not drink else 2400): bad.append((i, n, f'{d:.0f} meters'))
            n = shown or n; out.append([n, KIND[k][0], s, miles or .1 if d > 25 else 0] if drink else [n, *KIND[k], s, int(d > 25)])
        if len(out) != want: bad.append((i, 'has', len(out)))
        got.append(out)
    third['edi-'+i], bars['edi-'+i] = got
assert set(third) == {'edi-'+i for i in EDI}, {'edi-'+i for i in EDI} ^ set(third)
j = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace(',"edi-', ',\n"edi-')
(H.parent/'edinburgh-spots.js').write_text(f"// Made by map-source/make_edinburgh_spots.py from OpenStreetMap, under the Open Database License. The names are picked by hand in\n// map-source/edinburgh-picks.txt. It adds Edinburgh to the lists in places.js and bars.js.\nObject.assign(THIRD, {j(third)});\nObject.assign(BARS, {j(bars)});\n")
print(len(third), 'places'); print(*bad, sep='\n'); print('no street:', sum(not x[3] for v in third.values() for x in v), sum(not x[2] for v in bars.values() for x in v))

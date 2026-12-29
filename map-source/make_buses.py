#!/usr/bin/env python3
"""Writes ../buses.js: the bus lines that stop in every place, each with its official page. Run: python3 make_buses.py
A place gets a line that has a stop inside its outline, or up to 100 meters (about a block) outside it, since many
borders run down the middle of a street. A dot gets lines that stop within a quarter mile (400 meters).
Stops and lines: King County Metro (stops list their lines), TriMet by way of Oregon Metro, SFMTA route pages with the
city's stop list, and AC Transit by way of Caltrans for Telegraph Avenue in Berkeley.
Left out: suspended lines, rail, streetcars and cable cars, school buses, and lines that run only overnight or in the early morning."""
import datetime, html, json, math, pathlib, re, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).parent
UA = {'User-Agent': 'Mozilla/5.0 (compatible; hood-map-check/1.0)'}
KC = 'https://kingcounty.gov/en/dept/metro/routes-and-service/schedules-and-maps/'
KC_LIST = 'https://kingcounty.gov/-/media/king-county/depts/metro/fe-apps/routes/data/route_list_08292026_gen-6.json'  # changes with each service change
KC_STOPS = 'https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services/TRANSITSTOP_POINT_2648/FeatureServer/0'
TM_STOPS = 'https://services2.arcgis.com/McQ0OlIABe29rJJy/arcgis/rest/services/TriMet_Bus_System_stops/FeatureServer/0'
CA_STOPS = 'https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHrailroad/CA_Transit_Stops/FeatureServer/0'
src = (H/'make_maps.py').read_text(); ns = {}; exec(src[src.index('SEA = {'):src.index('def rings')], ns)
CITIES = [('', 'seattle', 'S_HOOD', ns['SEA']), ('sf-', 'sf', 'name', {**ns['SF'], 'berkeley-s-telegraph-ave': (-122.2590, 37.8655)}), ('pdx-', 'portland', 'NAME', ns['PDX'])]

def get(u):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return r.geturl(), r.read().decode('utf8', 'ignore')
        except Exception as e: err = e
    raise SystemExit(f'{u}: {err}')
def stops(url, box):
    out = []
    while True:
        q = dict(where='1=1', outFields='*', outSR=4326, f='geojson', resultOffset=len(out), resultRecordCount=1000, geometry=box, geometryType='esriGeometryEnvelope', inSR=4326)
        f = json.loads(get(url+'/query?'+urllib.parse.urlencode(q))[1])['features']; out += f
        if len(f) < 1000: return [(*x['geometry']['coordinates'][:2], x['properties']) for x in out]
text = lambda h: html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
order = lambda k: (0, int(re.match(r'\d+', k).group()), k) if k[0].isdigit() else (-1, 0, k)

def seattle():
    lines, known = {}, {}
    for r in json.loads(get(KC_LIST)[1]):
        if r['is_school'] or r['is_streetcar'] or r['is_water_taxi'] or r['is_metro_flex'] or not r['in_service']: continue
        n = r['route_short_name']; u = r['route_url']; known[n.replace(' Line', '')] = n
        lines[n] = [re.sub(r'\s+', ' ', r['route_desc']), u if u.startswith('http') else KC+u.lstrip('/')]
    pts = []
    for x, y, p in stops(KC_STOPS, '-122.46,47.42,-122.20,47.76'):
        if p['STOP_STATUS'] != 'ACT' or p['IN_SERVICE_FLAG'] != 'Y': continue
        # A letter after the number marks an express (E) or a trip with no pickup at that stop (N)
        for r in (p['ROUTE_LIST'] or '').split():
            k = r if r in known else r[:-1] if r[-1] == 'E' and r[:-1] in known else None
            if k: pts.append((x, y, known[k]))
    return lines, pts
def portland():
    listed = set(re.findall(r'schedules/r(\d{3})\.htm', get('https://trimet.org/bus/index.htm')[1])) | {'002'}
    lines, pts = {}, []
    for x, y, p in stops(TM_STOPS, '-122.86,45.42,-122.44,45.67'):
        if p['TYPE'] != 'BUS' or p['RTE'] not in listed or p['RTE'] in ('287', '288', '291', '292', '293'): continue
        n, name = p['RTE_DESC'].split('-', 1); lines[n] = [name, 'https://trimet.org/fx/index.htm' if n == 'FX2' else f"https://trimet.org/schedules/r{p['RTE']}.htm"]; pts.append((x, y, n))
    return lines, pts
def sanfrancisco():
    slugs = sorted(set(re.findall(r'href="/routes/(\d+[a-z]*-[a-z0-9-]+)"', get('https://www.sfmta.com/routes')[1])) | {'5r-fulton-rapid', '8ax-bayshore-express'})
    slugs = [s for s in slugs if not s.endswith('-owl') and not s.startswith('714')]
    where = {str(10000+int(s['stopid'])): (float(s['longitude']), float(s['latitude'])) for s in json.loads(get('https://data.sf.gov/resource/i28k-bkz6.json?$limit=20000&$select=stopid,latitude,longitude')[1])}
    lines, pts, lost = {}, [], 0
    for s, (u, h) in zip(slugs, ThreadPoolExecutor(8).map(lambda s: get('https://www.sfmta.com/routes/'+s), slugs)):
        ids = set(re.findall(r'/stops/[^"\']*?-(\d{5})["\']', h)); full = text(re.search(r'<title[^>]*>(.*?)</title>', h, re.S).group(1)).split(' | ')[0]
        if not ids or not u.endswith(s) or 'has been suspended' in h: print('left out:', s, u, full); continue
        n, name = full.split(' ', 1); lines[n] = [name, u]; lost += len(ids-where.keys()); pts += [(*where[i], n) for i in ids if i in where]
    print('San Francisco stops with no position:', lost)
    return lines, pts
def berkeley():
    lines, pts = {}, []
    for x, y, p in stops(CA_STOPS, '-122.27,37.858,-122.248,37.873'):
        if not p['agency'].startswith('Alameda-Contra'): continue
        pts += [(x, y, r) for r in p['route_ids_served'].split(', ') if not re.match(r'[68]\d\d$', r)]
    for r in {p[2] for p in pts}:
        u, h = get('https://www.actransit.org/bus-lines-schedules/'+r); t = re.search(r'Line \w+: ([^|<]+)', h)
        if t: lines[r] = [text(t.group(1)), u]
        else: print('no AC Transit page:', r)
    return lines, [p for p in pts if p[2] in lines]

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

with ThreadPoolExecutor(4) as T: got = [f.result() for f in [T.submit(f) for f in (seattle, sanfrancisco, portland, berkeley)]]
LINES, BUSES = {'sea': got[0][0], 'sf': got[1][0], 'pdx': got[2][0], 'brk': got[3][0]}, {}
for (prefix, file, key, places), (_, pts) in zip(CITIES, got[:3]):
    named = {}
    for f in json.load(open(H/f'{file}.geojson'))['features']:
        g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
    pts = sorted(set(pts))
    for i, v in places.items():
        if isinstance(v, str):
            R = [r for n in v.split(',') for r in named[n]]; xs, ys = zip(*(p for r in R for p in r)); W, E, S, N = min(xs)-.012, max(xs)+.012, min(ys)-.012, max(ys)+.012
            def near(m): return {n for x, y, n in pts if W <= x <= E and S <= y <= N and (inside(x, y, R) or meters(x, y, R) <= m)}
            hits = near(100)
        else:
            def near(m): return {n for x, y, n in (got[3][1] if i.startswith('berkeley') else pts) if away(x, y, v) <= m}
            hits = near(400)
        assert hits, f'no bus line stops near {prefix+i}'
        BUSES[prefix+i] = sorted(hits, key=order)
used = {c: {n for i, l in BUSES.items() for n in l if ('brk' if 'berkeley' in i else 'sf' if i[:3] == 'sf-' else 'pdx' if i[:4] == 'pdx-' else 'sea') == c} for c in LINES}
LINES = {c: {n: l[n] for n in sorted(used[c], key=order)} for c, l in LINES.items()}
out = lambda n, d: f'const {n} = ' + json.dumps(d, separators=(',', ':'), ensure_ascii=False).replace('],"', '],\n"') + ';\n'
(H.parent/'buses.js').write_text(f'// Made by map-source/make_buses.py on {datetime.date.today():%m/%d/%y}. BUSES: the lines that stop in each place.\n// LINES: what each line is called or where it goes, and its official page.\n' + f'const BUSES_ON = "{datetime.date.today():%m/%d/%y}";\n' + out('LINES', LINES) + out('BUSES', BUSES))
print(len(BUSES), 'places;', {c: len(l) for c, l in LINES.items()}, 'lines')

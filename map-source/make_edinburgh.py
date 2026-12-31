#!/usr/bin/env python3
"""Writes ../edinburgh-data.js: Edinburgh's map, figures and buses. Run: python3 make_edinburgh.py [OpenStreetMap bus file]
Outlines: edinburgh.geojson, the City of Edinburgh Council's Natural Neighbourhoods (Open Government Licence v3.0).
Figures: edinburgh-census.json, one row per census output area, taken from Scotland's Census 2022 (National Records of
Scotland, Open Government Licence v3.0): lon, lat, people in households, homes, ethnic groups, tenure, household types,
people and people born in the UK. Tables MV206, MV409 and MV101. The census shifts small counts a little to protect privacy.
An area belongs to the neighborhood its center falls in. A place drawn as a dot counts the areas within a quarter mile.
Renters: every home that is not owned. Under 100 homes there is no renter figure.
Buses: OpenStreetMap routes and stops, kept only if lothianbuses.com lists the service. Without a bus file, the lines already written are kept."""
import datetime, json, math, pathlib, re, sys
from collections import defaultdict
H = pathlib.Path(__file__).parent; W, T = 400, 480
src = (H/'make_maps.py').read_text(); ns = {'json': json, 'math': math, 'W': W, 'T': T}; exec(src[src.index('def rings'):src.index('sea, ps, _')].replace('open(H/file)', 'file'), ns)
dp, path, f = ns['dp'], ns['path'], ns['f']
EDI = {'old-town': 'Old Town;Canongate', 'grassmarket-cowgate': (-3.1925, 55.9476), 'new-town': 'New Town', 'west-end': 'West End', 'broughton': 'Bellevue/Broughton;Gayfield/Broughton St',
 'tollcross': 'Tollcross', 'fountainbridge': 'Fountainbridge', 'quartermile': 'Lauriston/Quartermile', 'haymarket': 'Haymarket;Wester Coates', 'dean-village': 'Dean Village/West End', 'southside': 'Southside;St Leonards;Dumbiedykes',
 'stockbridge': 'Stockbridge', 'canonmills': 'Canonmills;Warriston', 'comely-bank': 'Comely Bank;Orchard Brae', 'inverleith': 'Inverleith;Fettes;Goldenacre', 'leith-walk': 'Pilrig;Hillside/Easter Rd', 'easter-road': 'Leith/Easter Rd',
 'abbeyhill': 'Abbeyhill;Meadowbank', 'leith': 'Leith;Leith Links;Western Harbour', 'bonnington': 'Bonnington;Broughton Rd/Powderhall', 'newhaven': 'Newhaven', 'trinity': 'Trinity', 'granton': 'Granton/Waterfront;Wardie Bay',
 'muirhouse': 'Muirhouse', 'davidson-s-mains': "Davidson's Mains;Silverknowes", 'cramond': 'Cramond', 'barnton': 'Barnton;Cammo/Strathalmond', 'blackhall': 'Blackhall;Craigleith',
 'bruntsfield': 'Bruntsfield;Viewforth', 'merchiston': 'Merchiston and Myreside;Churchill and Greenhill', 'polwarth': 'Polwarth;Fountainbridge/Polwarth', 'marchmont': 'Marchmont;Sciennes', 'morningside': 'Morningside', 'grange': 'Grange',
 'blackford': 'Blackford', 'newington': 'Newington', 'liberton': 'Liberton;Alnwickhill', 'gilmerton': 'Gilmerton;The Murrays', 'little-france': 'Little France/The Royal Infirmary of Edinburgh', 'fairmilehead': 'Fairmilehead/Swanston;Buckstone',
 'oxgangs': 'Oxgangs/Colinton Mains/Firrhill', 'colinton': 'Colinton/Bonaly', 'craiglockhart': 'Craiglockhart',
 'dalry': 'Dalry', 'gorgie': 'Gorgie', 'shandon': 'Shandon', 'stenhouse': 'Stenhouse/Saughton', 'longstone': 'Longstone;Redhall/Inglis Green', 'murrayfield': 'Ravelston/Murrayfield;Roseburn', 'corstorphine': 'Corstorphine;Corstorphine/North Gyle;Corstorphine/Craigmount',
 'clermiston': 'Clermiston/Drumbrae;Corstorphine/Clerwood', 'edinburgh-park': 'South Gyle/Edinburgh Park;The Gyle;Maybury', 'sighthill': 'Sighthill;Calders;Bankhead;North Sighthill', 'wester-hailes': 'Wester Hailes;Clovenstone',
 'portobello': 'Portobello;The Christians/Portobello', 'joppa': 'Joppa', 'duddingston': 'Duddingston Village and Golf Course;Duddingston/The Durhams', 'craigmillar': 'Craigmillar/Niddrie;Niddrie House;Greendykes;Peffermill',
 'restalrig': 'Restalrig;Lochend;Marionville', 'seafield': 'Seafield'}
def inside(x, y, R):
    odd = False
    for r in R:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: odd = not odd
    return odd
def meters(x, y, R):
    k = math.cos(math.radians(y)); m = 9
    for r in R:
        for a, b in zip(r, r[1:]):
            ax, ay, dx, dy = (a[0]-x)*k, a[1]-y, (b[0]-a[0])*k, b[1]-a[1]; L = dx*dx+dy*dy; t = max(0, min(1, -(ax*dx+ay*dy)/L)) if L else 0
            m = min(m, math.hypot(ax+t*dx, ay+t*dy))
    return m*111320
away = lambda x, y, d: math.hypot((x-d[0])*math.cos(math.radians(y)), y-d[1])*111320
G = json.load(open(H/'edinburgh.geojson')); OUT = {g['properties']['name']: g['geometry']['coordinates'] for g in G['features']}
SHAPE = {i: v if isinstance(v, tuple) else [r for n in v.split(';') for r in OUT[n]] for i, v in EDI.items()}
def hit(i, x, y, far=0): v = SHAPE[i]; return away(x, y, v) <= 400 if isinstance(v, tuple) else inside(x, y, v) or far and meters(x, y, v) <= far

if __name__ == '__main__':
    OA = json.load(open(H/'edinburgh-census.json')); people, near, rent, race, who = {}, {}, {}, {}, {}
    def tally(m): return [sum(o[7][0] for o in m)] + [[sum(o[k][j] for o in m) for j in range(len(OA[0][k]))] for k in (4, 5, 6, 7)]
    for i in [*EDI, 'WHOLE']:
        m = OA if i == 'WHOLE' else [o for o in OA if hit(i, o[0], o[1])]; n, eth, ten, hh, born = tally(m); k = 'edi-'+i
        if i != 'WHOLE':
            if isinstance(EDI[i], tuple): near[k] = round(n, -2)
            else: people[k] = n
            rent[k] = round(100-100*ten[1]/ten[0]) if ten[0] >= 100 else None
            if n >= 100: race[k] = [round(100*e/sum(eth), 1) for e in eth]
        h = sum(hh[:4]) or 1; who[k] = [n, round(100-100*ten[1]/ten[0]), round(100*ten[2]/ten[0]), round(100*ten[3]/ten[0]), *(round(100*v/h) for v in (hh[0], hh[1], hh[2]+hh[3], *hh[4:8])), round(100-100*born[1]/born[0])]
    print(f"{'':26}people rent% social private solo two three+ couple lonepar other flat abroad"); [print(f'{k[4:] if k.startswith("edi-") else k:26}', *(f'{x:6}' for x in v)) for k, v in who.items()]
    # Map: the coast beyond the council's area is drawn by hand, and only roughly
    esri = {'features': [{'properties': {'name': g['properties']['name']}, 'geometry': g['geometry']} for g in G['features']]}
    class J: load = staticmethod(lambda d: d)
    ns['json'] = J; ns['file'] = esri; m, pr, _ = ns['build'](esri, 'name', {i: v if isinstance(v, tuple) else v.replace(',', '') .replace(';', ',') for i, v in EDI.items()}, 'edi-', 8, frame=(-3.334, 55.885, -3.078, 55.995))
    land = [(-3.75, 56.0), (-3.55, 56.0), (-3.46, 55.993), (-3.405, 55.9895), (-3.36, 55.992), (-3.33, 55.985), (-3.30, 55.976), (-3.27, 55.978), (-3.23, 55.980), (-3.19, 55.978), (-3.15, 55.968), (-3.11, 55.953), (-3.085, 55.946), (-3.05, 55.946), (-3.01, 55.952), (-2.97, 55.968), (-2.92, 55.984), (-2.87, 56.005), (-2.75, 56.05), (-2.75, 55.75), (-3.75, 55.75)]
    fife = [(-3.75, 56.02), (-3.46, 56.022), (-3.40, 56.008), (-3.375, 56.02), (-3.33, 56.035), (-3.27, 56.052), (-3.23, 56.056), (-3.17, 56.07), (-3.14, 56.11), (-3.75, 56.11)]
    m['land'] = ''.join('M'+'L'.join('%s %s' % tuple(f(t) for t in pr(p)) for p in L)+'Z' for L in (land, fife)); m['water'] = ''
    m['words'] = [['Firth of Forth', *(round(t) for t in pr((-3.17, 56.008)))]]
    js = (H.parent/'edinburgh-data.js'); old = js.read_text() if js.exists() else ''
    if len(sys.argv) > 1:
        import urllib.request
        page = urllib.request.urlopen(urllib.request.Request('https://www.lothianbuses.com/timetables/', headers={'User-Agent': 'Mozilla/5.0 (compatible; hood-map-check/1.0)'}), timeout=60).read().decode()
        live = set(re.findall(r'service_name=([\w-]+)', page)); E = json.load(open(sys.argv[1]))['elements']; at = {e['id']: (e['lon'], e['lat']) for e in E if e['type'] == 'node'}
        ends, stops = defaultdict(list), defaultdict(set)
        for e in E:
            t = e.get('tags', {}); n = t.get('ref')
            if e['type'] != 'relation' or t.get('route') != 'bus' or n not in live or n[0] == 'N': continue
            for p in (t.get('from'), *(t.get('via') or '').split(';')[:0], t.get('to')):
                if p and p.strip() not in ends[n]: ends[n].append(p.strip())
            stops[n] |= {at[x['ref']] for x in e['members'] if x['type'] == 'node' and x['ref'] in at}
        order = lambda n: (int(re.match(r'\d+', n).group()) if n[0].isdigit() else 999, n)
        lines = {n: [' to '.join(ends[n][:2]) if len(ends[n]) < 3 else ', '.join(ends[n]), f'https://www.lothianbuses.com/timetable/?service_name={n}'] for n in sorted(stops, key=order)}
        buses = {'edi-'+i: [n for n in lines if any(hit(i, x, y, 100) for x, y in stops[n])] for i in EDI}
        print('live but not mapped:', sorted(live-set(lines), key=order)); print('no line:', [k for k, v in buses.items() if not v]); print(lines)
        bus = f'const EDI_BUSES_ON = "{datetime.date.today():%m/%d/%y}";\nLINES.edi = {json.dumps(lines, ensure_ascii=False)};\nObject.assign(BUSES, {json.dumps(buses)});\n'
    else: bus = old[old.index('const EDI_BUSES_ON'):] if old else 'const EDI_BUSES_ON = "";\nLINES.edi = {};\n'
    j = lambda d: json.dumps(d, separators=(',', ':')).replace(',"', ',\n"')
    js.write_text("// Made by map-source/make_edinburgh.py. Do not edit it by hand. It adds Edinburgh to the lists in the other data files.\n// Figures: Scotland's Census 2022. EDI_RENT is the percent of homes that are not owned. EDI_RACE is the percent of people who are\n// White Scottish, other White British, other White, Asian, African Caribbean or Black, of mixed or multiple groups, of another group.\n"
      + f'Object.assign(PEOPLE, {j(people)});\nObject.assign(NEAR, {j(near)});\nconst EDI_RENT = {j(rent)};\nconst EDI_RACE = {j(race)};\nMAPS.edi = {json.dumps(m, separators=(",", ":"))};\n' + bus)
    print(js.stat().st_size//1024, 'KB', len(EDI), 'places')

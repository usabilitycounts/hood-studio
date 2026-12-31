#!/usr/bin/env python3
"""Turns the three city boundary files into ../maps.js. Run: python3 make_maps.py
seattle.geojson also holds White Center, which is just outside the city (its census designated place outline, from tigerweb.geo.census.gov).
A place is drawn from the named areas below, or as a dot (lon, lat) where the city has no matching area."""
import json, math, pathlib
H = pathlib.Path(__file__).parent; W, T = 400, 480      # every map frame, in its own units
SEA = {'capitol-hill': 'Broadway,Stevens', 'downtown': 'Central Business District,Denny Triangle', 'pike-place-waterfront': 'Pike-Market', 'belltown': 'Belltown',
 'pioneer-square': 'Pioneer Square', 'chinatown-international-district': 'International District', 'south-lake-union': 'South Lake Union', 'first-hill': 'First Hill',
 'central-district': 'Minor,Mann,Atlantic', 'lower-queen-anne': 'Lower Queen Anne', 'upper-queen-anne': 'East Queen Anne,North Queen Anne,West Queen Anne',
 'magnolia': 'Briarcliff,Lawton Park,Southeast Magnolia', 'ballard': 'Ballard,Loyal Heights,Sunset Hill,West Woodland,Whittier Heights', 'fremont': 'Fremont',
 'wallingford': 'Wallingford', 'green-lake': 'Green Lake', 'phinney-greenwood': 'Phinney Ridge,Greenwood', 'roosevelt': 'Roosevelt', 'ravenna': 'Ravenna',
 'u-district': 'University District,University Heights,University of Washington', 'laurelhurst': 'Laurelhurst', 'northgate': (-122.3281, 47.7066), 'lake-city': (-122.2957, 47.7190),
 'madison-park': 'Madison Park', 'madrona-leschi': 'Madrona,Leschi', 'eastlake': 'Eastlake', 'beacon-hill': 'North Beacon Hill,Mid-Beacon Hill,South Beacon Hill',
 'columbia-city': 'Columbia City', 'rainier-beach': 'Rainier Beach', 'georgetown': 'Georgetown', 'sodo': 'SODO,Industrial District', 'south-park': 'South Park',
 'west-seattle-junction': (-122.3868, 47.5613), 'alki': 'Alki',
 'montlake': 'Montlake', 'wedgwood-view-ridge': 'Wedgwood,View Ridge', 'maple-leaf': 'Maple Leaf', 'crown-hill': 'Crown Hill', 'bitter-lake': 'Bitter Lake', 'mount-baker': 'Mount Baker',
 'seward-park': 'Seward Park', 'othello': (-122.2813, 47.5379), 'fauntleroy': 'Fauntleroy', 'high-point': 'High Point', 'delridge': 'North Delridge',
 'white-center': 'White Center'}
SF = {'castro': 'Castro', 'mission-valencia': 'Mission', 'fidi-union-square': 'Financial District,Downtown / Union Square', 'ferry-building-fisherman-s-wharf': 'Fishermans Wharf,Northern Waterfront',
 'soma': 'South of Market', 'polk': 'Polk Gulch', 'jackson-square': (-122.4028, 37.7966), 'chinatown': 'Chinatown', 'japantown': 'Japantown', 'mission-bay': 'Mission Bay',
 'lower-nob-hill': 'Lower Nob Hill', 'fillmore': 'Western Addition', 'civic-center-hayes-valley': 'Civic Center,Hayes Valley', 'pacific-heights': 'Pacific Heights', 'sea-cliff': 'Seacliff',
 'north-beach': 'North Beach', 'dogpatch': 'Dogpatch', 'haight': 'Haight Ashbury', 'noe-valley': 'Noe Valley', 'marina': 'Marina', 'inner-richmond': 'Inner Richmond', 'inner-sunset': 'Inner Sunset',
 'st-francis-wood': 'St. Francis Wood', 'stonestown': 'Stonestown', 'outer-mission': 'Outer Mission', 'cole-valley': 'Cole Valley', 'potrero-hill': 'Potrero Hill', 'excelsior': 'Excelsior',
 'glen-park': 'Glen Park', 'bernal-heights': 'Bernal Heights', 'visitacion-valley': 'Visitacion Valley', 'bayview': 'Bayview', 'west-portal': 'West Portal',
 'ocean-beach-outer-richmond': 'Outer Richmond', 'ocean-beach-sunset': 'Outer Sunset',
 'ashbury-heights': 'Ashbury Heights', 'miraloma-park': 'Miraloma Park', 'sunnyside': 'Sunnyside', 'parkside': 'Parkside', 'parkmerced': 'Parkmerced', 'ingleside-terraces': 'Ingleside Terraces',
 'forest-hill': 'Forest Hill', 'sutro-heights': 'Sutro Heights', 'hunters-point': 'Hunters Point', 'portola': 'Portola', 'oceanview': 'Oceanview', 'russian-hill': 'Russian Hill', 'tenderloin': 'Tenderloin',
 'presidio-heights': 'Presidio Heights',
 'nob-hill': 'Nob Hill', 'south-beach': 'South Beach', 'rincon-hill': 'Rincon Hill', 'telegraph-hill': 'Telegraph Hill', 'showplace-square': 'Showplace Square', 'duboce-triangle': 'Duboce Triangle',
 'alamo-square': 'Alamo Square', 'mission-dolores': 'Mission Dolores', 'lower-haight': 'Lower Haight', 'cow-hollow': 'Cow Hollow', 'lone-mountain': 'Lone Mountain', 'parnassus-heights': 'Parnassus Heights',
 'buena-vista': 'Buena Vista', 'laurel-heights': 'Laurel Heights / Jordan Park', 'lake-street': 'Lake Street', 'crocker-amazon': 'Crocker Amazon', 'golden-gate-heights': 'Golden Gate Heights', 'diamond-heights': 'Diamond Heights',
 'mission-terrace': 'Mission Terrace', 'ingleside': 'Ingleside', 'silver-terrace': 'Silver Terrace', 'little-hollywood': 'Little Hollywood', 'westwood-park': 'Westwood Park', 'forest-knolls': 'Forest Knolls',
 'merced-heights': 'Merced Heights', 'treasure-island': 'Treasure Island', 'presidio': 'Presidio National Park',
 'presidio-terrace': 'Presidio Terrace', 'anza-vista': 'Anza Vista', 'union-street': 'Union Street', 'panhandle': 'Panhandle', 'mint-hill': 'Mint Hill', 'yerba-buena-island': 'Yerba Buena Island',
 'lakeshore': 'Lakeshore', 'clarendon-heights': 'Clarendon Heights', 'midtown-terrace': 'Midtown Terrace', 'laguna-honda': 'Laguna Honda', 'upper-market': 'Upper Market', 'dolores-heights': 'Dolores Heights',
 'central-waterfront': 'Central Waterfront', 'fairmount': 'Fairmount', 'peralta-heights': 'Peralta Heights', 'holly-park': 'Holly Park', 'merced-manor': 'Merced Manor', 'balboa-terrace': 'Balboa Terrace',
 'mount-davidson-manor': 'Mt. Davidson Manor', 'monterey-heights': 'Monterey Heights', 'westwood-highlands': 'Westwood Highlands', 'sunnydale': 'Sunnydale', 'india-basin': 'India Basin', 'candlestick-point': 'Candlestick Point SRA',
 'cayuga': 'Cayuga', 'bret-harte': 'Bret Harte', 'university-mound': 'University Mound', 'st-mary-s-park': 'St. Marys Park', 'aquatic-park-fort-mason': 'Aquatic Park / Ft. Mason', 'cathedral-hill': 'Cathedral Hill',
 'lower-pacific-heights': 'Lower Pacific Heights', 'corona-heights': 'Corona Heights', 'eureka-valley': 'Eureka Valley', 'sherwood-forest': 'Sherwood Forest'}
PDX = {'buckman': 'BUCKMAN', 'nob-hill': 'NORTHWEST DISTRICT', 'downtown-portland': 'PORTLAND DOWNTOWN', 'saturday-market-waterfront-park': (-122.6702, 45.5226), 'pearl-district': 'PEARL DISTRICT',
 'old-town': 'OLD TOWN', 'old-town-chinatown': (-122.6735, 45.5262), 'jade-district': (-122.5787, 45.5046), 'south-waterfront': (-122.6714, 45.4985), 'marquam-hill': 'HOMESTEAD', 'goose-hollow': 'GOOSE HOLLOW',
 'albina': 'ELIOT', 'lloyd-district': 'LLOYD', 'southwest-hills': 'SOUTHWEST HILLS', 'mississippi': 'BOISE', 'st-johns': 'ST. JOHNS', 'hawthorne': 'SUNNYSIDE', 'richmond': 'RICHMOND', 'mount-tabor': 'MT. TABOR',
 'sellwood-moreland': 'SELLWOOD-MORELAND', 'hollywood': 'HOLLYWOOD', 'eastmoreland': 'EASTMORELAND', 'portland-state-campus': (-122.6835, 45.5115), 'alameda': 'ALAMEDA', 'laurelhurst': 'LAURELHURST',
 'gateway': (-122.5650, 45.5300), 'powellhurst-gilbert': 'POWELLHURST-GILBERT', 'johns-landing': (-122.6755, 45.4800), 'irvington': 'IRVINGTON', 'lair-hill': (-122.6805, 45.5015), 'bridgeton': 'BRIDGETON',
 'montavilla': 'MONTAVILLA', 'kenton': 'KENTON', 'lents': 'LENTS', 'central-eastside': (-122.6625, 45.5130), 'northwest-industrial': (-122.7300, 45.5530), 'cully': 'CULLY',
 'multnomah-village': 'MULTNOMAH', 'hayden-island': 'HAYDEN ISLAND',
 'grant-park': 'GRANT PARK', 'beaumont-wilshire': 'BEAUMONT-WILSHIRE', 'rose-city-park': 'ROSE CITY PARK', 'arbor-lodge': 'ARBOR LODGE', 'parkrose': 'PARKROSE', 'overlook': 'OVERLOOK',
 'arlington-heights': 'ARLINGTON HEIGHTS', 'foster-powell': 'FOSTER-POWELL', 'south-burlingame': 'SOUTH BURLINGAME', 'portsmouth': 'PORTSMOUTH', 'brentwood-darlington': 'BRENTWOOD-DARLINGTON',
 'hosford-abernethy': 'HOSFORD-ABERNETHY', 'king': 'KING', 'kerns': 'KERNS', 'woodstock': 'WOODSTOCK'}

def rings(g): return [r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p]
def dp(p, tol):                                        # Douglas-Peucker, iterative
    keep = {0, len(p)-1}; st = [(0, len(p)-1)]
    while st:
        a, b = st.pop(); (x1, y1), (x2, y2) = p[a], p[b]; L = math.hypot(x2-x1, y2-y1); m, k = 0, 0
        for i in range(a+1, b):
            x, y = p[i]; d = abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/L if L else math.hypot(x-x1, y-y1)
            if d > m: m, k = d, i
        if m > tol: keep.add(k); st += [(a, k), (k, b)]
    return [p[i] for i in sorted(keep)]
f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
def path(q, end='Z'):                                  # a start point, then steps in tenths: about half the size of full coordinates
    t = [(round(float('%.1f' % x)*10), round(float('%.1f' % y)*10)) for x, y in q]; o = f'M{f(t[0][0]/10)} {f(t[0][1]/10)}l'
    for (a, b), (c, d) in zip(t, t[1:]):
        for v in (c-a, d-b):
            n = f(v/10).replace('0.', '.') if abs(v) < 10 else f(v/10)
            o += n if o[-1] == 'l' or n[0] == '-' else ' '+n
    return o + end
def build(file, key, places, prefix, pad, tol=.35, frame=None):
    F = [(x['properties'][key], rings(x['geometry'])) for x in json.load(open(H/file))['features'] if 'UNCLAIMED' not in x['properties'][key]]
    names = {n for n, _ in F}; used = {}
    for i, v in places.items():
        if isinstance(v, str):
            for n in v.split(','): assert n in names, n; assert n not in used, n; used[n] = i
    for n in names:                                    # areas two Portland associations share go to the first one listed
        if n not in used and key == 'NAME' and '/' in n:
            for part in n.split('/'):
                if part in used: used[n] = used[part]; break
    P = [p for n, R in F if frame is None and n in used for r in R for p in r] + [v for v in places.values() if not isinstance(v, str)] if frame is None else [(frame[0], frame[1]), (frame[2], frame[3])]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    c = math.cos(math.radians((y0+y1)/2)); s = min((W-2*pad)/((x1-x0)*c), (T-2*pad)/(y1-y0)); cx, cy = (x0+x1)/2, (y0+y1)/2
    pr = lambda p: (W/2+(p[0]-cx)*c*s, T/2-(p[1]-cy)*s)
    def d(R):
        o = ''
        for r in R:
            q = [pr(p) for p in r]
            if all(x < -40 for x, _ in q) or all(x > W+40 for x, _ in q) or all(y < -40 for _, y in q) or all(y > T+40 for _, y in q): continue
            h = len(q)//2; q = dp(q[:h+1], tol)[:-1] + dp(q[h:], tol)
            if len(q) > 3: o += path(q[:-1])
        return o
    at = {}
    for i, v in places.items():
        at[prefix+i] = d([r for n, R in F if used.get(n) == i for r in R]) if isinstance(v, str) else [round(t, 1) for t in pr(v)]
        assert at[prefix+i], i
    return dict(rest=d([r for n, R in F if n not in used for r in R]), at=at), pr, F
sea, ps, _ = build('seattle.geojson', 'S_HOOD', SEA, '', 6, frame=(-122.436, 47.4900, -122.236, 47.734))
sf, pf, _ = build('sf.geojson', 'name', SF, 'sf-', 10, frame=(-122.516, 37.708, -122.357, 37.812))
pdx, pp, PF = build('portland.geojson', 'NAME', PDX, 'pdx-', 12)
land = lambda pr, L: 'M' + 'L'.join('%s %s' % tuple(f(t) for t in pr(p)) for p in L) + 'Z'
# Around Seattle, land fills the frame and the census water areas are drawn over it. Both run past the sides, which the expanded map shows
def clip(q, axis, edge, side):                         # Sutherland-Hodgman, one side of the frame at a time
    o = []
    for a, b in zip(q, q[1:]+q[:1]):
        i, j = (a[axis]-edge)*side >= 0, (b[axis]-edge)*side >= 0
        if i: o.append(a)
        if i != j: t = (edge-a[axis])/(b[axis]-a[axis]); o.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
    return o
sea['land'] = path([(-300, -60), (W+300, -60), (W+300, T+60), (-300, T+60)]); sea['water'] = ''
for r in json.load(open(H/'seattle-water.json'))['rings']:
    q = [ps(p) for p in r[:-1]]
    for side in ((0, -300, 1), (0, W+300, -1), (1, -60, 1), (1, T+60, -1)): q = clip(q, *side) if q else q
    if len(q) < 3: continue
    h = len(q)//2; q = dp(q[:h+1], .6)[:-1] + dp(q[h:]+q[:1], .6)[:-1]
    if len(q) > 2 and abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1]))) > 12: sea['water'] += path(q)
sf['land'] = land(pf, [(-122.5015, 37.712), (-122.394, 37.712), (-122.385, 37.60), (-122.497, 37.60)])
sea['words'] = [['Puget Sound', *ps((-122.436, 47.625))], ['Lake Washington', *ps((-122.226, 47.668))]]
sf['words'] = [['Pacific Ocean', 48, 96], ['San Francisco Bay', 190, 48]]
# The Willamette: Portland's areas meet at mid-river, so the river is the line that west and east bank areas share
west = {'LINNTON', 'NORTHWEST DISTRICT', 'NORTHWEST INDUSTRIAL', 'PEARL DISTRICT', 'OLD TOWN', 'PORTLAND DOWNTOWN', 'SOUTH PORTLAND', 'FOREST PARK'}
east = {'ST. JOHNS', 'CATHEDRAL PARK', 'UNIVERSITY PARK', 'OVERLOOK', 'ELIOT', 'LLOYD', 'KERNS', 'BUCKMAN', 'HOSFORD-ABERNETHY', 'BROOKLYN', 'SELLWOOD-MORELAND'}
key = lambda p: (round(p[0], 5), round(p[1], 5))
wp = {key(p) for n, R in PF if n in west for r in R for p in r}
runs = []
for n, R in PF:
    if n in east:
        for r in R:
            run = []
            for p in r + [None]:
                if p and key(p) in wp: run.append(pp(p))
                else:
                    if len(run) > 1: runs.append(run)
                    run = []
# No area covers the northwest industrial bank, so there the river follows Overlook's own edge
o = max((r for n, R in PF if n == 'OVERLOOK' for r in R), key=len); q = [pp(p) for p in o[:-1]]
ends = [r[-1] for r in runs] + [r[0] for r in runs]; near = lambda t: min(range(len(q)), key=lambda i: math.dist(q[i], t))
a, b = near(min(ends, key=lambda e: math.dist(e, (98, 219)))), near(min(ends, key=lambda e: math.dist(e, (148, 256))))
ways = [[q[(a+k) % len(q)] for k in range((b-a) % len(q)+1)], [q[(a-k) % len(q)] for k in range((a-b) % len(q)+1)]]
runs.append(min(ways, key=lambda w: sum(math.dist(u, v) for u, v in zip(w, w[1:]))))
pdx['river'] = ''.join(path(dp(r, .3), '') for r in runs)
pdx['words'] = []
for m in (sea, sf, pdx): m['words'] = [[w, round(x), round(y)] for w, x, y in m['words']]
o = '// Made by map-source/make_maps.py from city boundary data. Each place is an outline, or [x, y] for a dot.\nconst MAPS = ' + json.dumps(dict(sea=sea, sf=sf, pdx=pdx), separators=(',', ':')).replace('"at":', '\n"at":') + ';\n'
(H.parent/'maps.js').write_text(o); print(len(o)//1024, 'KB', {k: len(v['at']) for k, v in (('sea', sea), ('sf', sf), ('pdx', pdx))})

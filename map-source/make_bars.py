#!/usr/bin/env python3
"""Writes ../bars.js: five bars for every place, from OpenStreetMap. Run: python3 make_bars.py
Where a place has more than five, PICKS names the ones chosen by hand. Everywhere else it takes what is inside the outline
(or within 400 meters of a dot), then the nearest ones outside it, with how far they are in a straight line.
Places already listed as third places are left out, and so are private clubs, hookah and kava lounges, and airport bars.
If a pick has left the map since, the script says so and fills the gap."""
import json, math, pathlib, re, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).parent
src = (H/'make_maps.py').read_text(); ns = {}; exec(src[src.index('SEA = {'):src.index('def rings')], ns)
CITIES = [('', 'seattle', 'S_HOOD', ns['SEA'], '47.47,-122.46,47.76,-122.21'), ('sf-', 'sf', 'name', {**ns['SF'], 'berkeley-s-telegraph-ave': (-122.2590, 37.8655)}, '37.68,-122.53,37.90,-122.23'),
          ('pdx-', 'portland', 'NAME', ns['PDX'], '45.42,-122.85,45.66,-122.46')]
THIRD = json.loads(re.search(r'const THIRD = (\{.*\});', (H.parent/'places.js').read_text(), re.S).group(1))
SKIP = re.compile(r"\b(VFW|V\.F\.W|Eagles|American Legion|Elks|Moose Lodge|Lodge #|Casino|Yacht Club|Post \d|Aerie|Masonic|closed|Lottery|Hookah|Kava|Juice|Member's Cellar|Pub Bus|Beer Bus)\b", re.I)
NOT_BARS = {"Rachel's Ginger Beer - Pike Place Market", "Rachel's Ginger Beer - University Village", 'Fat Beli Deli', 'Restaurante-Pupusería Ilobasco', "Philadelphia's Steaks & Hoagies", '?', 'Nari', 'International Sports Club'}
PICKS = """
capitol-hill|Comet Tavern;Unicorn Bar;Hopvine Pub;Tavern Law;Wildrose
downtown|Oliver's Lounge;Fog Room;Pike Brewing Taproom;The Diller Room;Deep Dive
pike-place-waterfront|Alibi Room;White Horse Trading Co.;The Tap Room at Pike Place;The Nest at Thompson Seattle;Seattle Beer Company
belltown|Rob Roy;Navy Strength;Cloudburst Brewing;Rendezvous;Cyclops
pioneer-square|Damn the Weather;Good Bar;Doc Maynard's Public House;Baba Yaga;Temple Billiards
south-lake-union|TeKu Tavern;Art Marble 21;Lowlander Brewing;Thomas Street Warehouse;SLU BRU
first-hill|The Hideout;The Runaway;The Last Drop;Paper Fan Cocktail Bar;Bitter/Raw
central-district|Canon;Rhein Haus Seattle;Twilight Exit;Standard Public House;23rd Ave Brewery
lower-queen-anne|Tin Lizzie Lounge;Ozzie's Bar;Queen Anne Beerhall;The Sitting Room;Streamline Tavern
ballard|The Sunset Tavern;Fair Isle Brewing;King's Hardware;Stoup Brewing;Ocho
fremont|The George & Dragon Pub;Fremont Brewing Urban Beer Garden;LTD;Pacific Inn Pub;Stampede Cocktail Club
wallingford|Sea Monster Lounge;Korochka Tavern;The Octopus Bar;Al's Tavern;Union Saloon
phinney-greenwood|Prost!;The Angry Beaver;74th Street Alehouse;Holy Mountain Brewing Taproom;Cozy Nut Tavern
u-district|College Inn Pub;The Monkey Pub;Earl's on the Ave;The Mountaineering Club;Ladd & Lass Brewing
columbia-city|Lottie's Lounge;Rumba Notes Lounge;Hill City Tap House & Bottle Shop;Rookies Sports Bar;Rough & Tumble
georgetown|9 Pound Hammer;Smarty Pants;Star Brass Works Lounge;Slim's Last Chance;Great Notion Brewing
sodo|Hooverville;Siren Tavern;Seapine Brewing;Schooner Brewing;A&J's Bar and Grill
west-seattle-junction|Elliott Bay Brewery and Pub;Shadowland;Poggie Tavern;The Alley;Corner Pocket
white-center|The Lumber Yard Bar;Lariat Bar;Boombox;Tim’s Tavern;Triangle Pub
sf-castro|Moby Dick;Midnight Sun;QBar;Toad Hall;Blush! Wine Bar
sf-mission-valencia|Trick Dog;Doc's Clock;Shotwell's;Latin American Club;Southern Pacific Brewing
sf-fidi-union-square|House of Shields;Pagan Idol;Tunnel Top;Rickhouse;Royal Exchange
sf-soma|Zeitgeist;Bloodhound;Hotel Utah Saloon;The Stud;Local Edition
sf-polk|Hi-Lo Club;Kozy Kar;The Royal Oak;Amélie;Shanghai Kelly's
sf-jackson-square|Comstock Saloon;15 Romolo;Specs Bar;Old Ship Saloon;The Devil's Acre
sf-chinatown|Li Po Cocktail Lounge;Buddha;Mr. Bing's;Moongate Lounge;EZ5 Cocktails;Red's Place
sf-japantown|Festa Wine & Cocktail Lounge;Fillmore Billiards;Club Mari's / Mogura;Dimples;Pagoda
sf-lower-nob-hill|Stookey's Club Moderne;The Royale;Peacekeeper;Rye;El Lopo
sf-civic-center-hayes-valley|Smuggler's Cove;Hôtel Biron;Brass Tacks;Mr. Tipple's Recording Studio;Fermentation Lab
sf-north-beach|The Saloon;Tony Nik's Cafe;Gino and Carlo;Cafe Tosca;Specs Bar
sf-haight|Aub Zam Zam;Magnolia SF;The Gold Cane;Murio's Trophy Room;The Mad Dog in the Fog
sf-marina|The Horseshoe;Nectar Wine Lounge;Marina Lounge;Black Magic Voodoo Lounge;Campus - San Francisco
sf-inner-richmond|The Plough and the Stars;540 Club;High Treason;Ireland's 32;Neck of the Woods
sf-inner-sunset|Fireside Bar;Yancy's Saloon;Mucky Duck;Foghorn Taproom;The Temple Bar
sf-bernal-heights|Holy Water;Wild Side West;The Knockout;Royal Cuckoo;Barebottle Brewing;Lucky Horseshoe
sf-ocean-beach-sunset|The Riptide;White Cap;Pittsburgh's Pub;Tiki Haven;Woods Outbound
sf-tenderloin|Bourbon and Branch;Whitechapel;Aunt Charlies Lounge;Emperor Norton's Boozeland;Zombie Village
sf-nob-hill|Top of the Mark;Tonga Room & Hurricane Bar;Zeki's Bar;Wreck Room;Liquid Gold
sf-south-beach|21st Amendment Brewery;Kaiyō Rooftop;Woodbury;Bar VIA;58 Social
sf-mission-dolores|Elixir;ABV;Kilowatt;500 Club;Dalva
sf-lower-haight|Molotov's;Noc Noc;Danny Coyle's;Woods Lowside;The Page
sf-union-street|The Brixton;Mauna Loa Cocktails;Bar None;The Comet Club;Cellar Door
pdx-buckman|Rum Club;Slow Bar;Holocene;Loyal Legion;Wayfinder Beer
pdx-nob-hill|Joe's Cellar Bar;The Solo Club;Jerry's Tavern;Bar Diane;Brujos Brewing
pdx-downtown-portland|Multnomah Whiskey Library;Kelly's Olympian;Pépé le Moko;Yamhill Pub;Rialto Poolroom
pdx-saturday-market-waterfront-park|Shanghai Tunnel;Tube;Dixie Tavern;Barrel Room;Raven's Manor
pdx-pearl-district|Teardrop Lounge;River Pig Saloon;Low Brow Lounge;Pink Rabbit;10 Barrel Brewing
pdx-old-town|Shanghai Tunnel;Silverado;Raven's Manor;Pints Brewing Company;Tube
pdx-old-town-chinatown|Dixie Tavern;Silverado;Barrel Room;Hallway PDX;Pints Brewing Company
pdx-goose-hollow|Commodore Lounge;Driftwood Room;Kingston Bar and Grill;The Civic Taproom and Bottle Shop;The Leaky Roof
pdx-mississippi|Prost!;Bar Bar;Interurban Publican's Table;Stormbreaker Brewing;Crow Bar;Moloko
pdx-st-johns|The Fixin' To;Slim's Restaurant & Lounge;Ranger Tavern;St. Johns Pub;Marie's
pdx-hawthorne|Gold Dust Meridian;Bar of the Gods;Aalto Lounge;Belmont Station Biercafe;Sugar Hill
pdx-richmond|Landmark Saloon;The Richmond Club;Bazi;Little Beast Brewing Beer Garden;Imperial Bottle Shop & Taproom
pdx-sellwood-moreland|Muddy Rudder;Yukon Tavern;Limelight;Sellwood Public House;Corkscrew
pdx-powellhurst-gilbert|Platinum Pub;Lucky Corner;Golden Horse;The Main Attraction;Shun Chang Lounge
pdx-montavilla|Beer Bunker;Vino Veritas;Roscoe's;Thatcher's;Replicant
pdx-lents|Bliss Lounge;Springwater Station;Double Up Bar;The Zephyr Lounge;82nd Street Bar & Grill
pdx-cully|Spirits;The Mule;Hi-Top Tavern;Wonderly;Cracker Box Tavern
pdx-multnomah-village|Lucky Labrador;The Ship;Renner's Grill;Bar 3;Moonshrimp Brewing
pdx-overlook|George's;Greeley Avenue Bar and Grill;Haymaker;Advice Booth;Double Mountain Overlook Taproom
pdx-foster-powell|Starday Tavern;Bar Maven;Thunderbird Bar;Foster Gardens Tavern;Red's
pdx-hosford-abernethy|Dots Cafe;Clinton Street Pub;The Beer Mongers;Reel M Inn;Baby Ketten Klub
pdx-king|Old Town Brewing;Donny Vegas;Local Lounge;Scandals East;The Beer Shack
pdx-kerns|Beulahland;LaurelThirst Public House;Migration Brewing;Angelface;Sandy Hut
"""
def kind(t):
    n=t['name']
    if re.search(r'\bwine|vino|enoteca|vin\b|winery',n,re.I) or t.get('cuisine')=='wine_bar': return 'Wine bar'
    if t.get('lgbtq') in('primary','only') or t.get('gay')=='yes' and t.get('lgbtq')!='welcome': return 'LGBTQ bar'
    if t.get('karaoke')=='yes' or 'karaoke' in n.lower(): return 'Karaoke bar'
    if t.get('craft')=='cider' or 'cider' in n.lower(): return 'Cider bar'
    if t.get('craft')=='distillery' or 'distill' in n.lower(): return 'Distillery bar'
    if t.get('microbrewery')=='yes' or t.get('craft')=='brewery' or re.search(r'\bbrew(ing|ery|pub)|Beer Co',n,re.I): return 'Brewery'
    if re.search(r'sports? (bar|pub)',n,re.I) or 'sport' in t and t.get('sport') not in('billiards','darts','pool'): return 'Sports bar'
    if t.get('cocktails')=='yes' or t.get('bar')=='cocktail' or 'cocktail' in n.lower() or t.get('drink:cocktail')in('yes','served'): return 'Cocktail bar'
    if t['amenity']=='biergarten' or re.search('beer garden|biergarten',n,re.I): return 'Beer garden'
    if t.get('amenity')=='pub': return 'Pub'
    return 'Bar'
def fetch(box):
    q = f'[out:json][timeout:50];(nwr["amenity"~"^(bar|pub|biergarten)$"]["name"]({box});nwr["microbrewery"="yes"]["name"]["amenity"]({box});nwr["craft"~"^(brewery|cider|distillery)$"]["name"]({box}););out center tags;'
    for left in (3, 2, 1, 0):
        try:
            h = ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter')[left % 2 == 0]
            d = json.load(urllib.request.urlopen(urllib.request.Request(h, urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'hood-map-check/1.0'}), timeout=60))
            if len(d['elements']) > 200: return d['elements']
        except OSError:
            if not left: raise
    raise SystemExit('OpenStreetMap sent too few places')
def pool(c, found):
    out = {}
    for e in found:
        t=e['tags'];p=e.get('center',e);x,y=p['lon'],p['lat'];a=t.get('amenity')
        if a not in('bar','pub','biergarten') and not(a=='restaurant' and t.get('microbrewery')=='yes') and not(a is None and t.get('craft') and t.get('opening_hours')): continue
        t.setdefault('amenity','')
        if SKIP.search(t['name']) or t['name'] in NOT_BARS or t.get('access') in('private','customers','members','no') or t.get('opening_hours') in('closed','off') or re.search(r'permanently|closed',t.get('note','')+t.get('fixme','')+t.get('description',''),re.I): continue
        if any(k.startswith(('disused','abandoned','was:amenity')) for k in t): continue
        if c=='seattle' and (x>-122.243 or t.get('addr:city') in('Kirkland','Bellevue','Mercer Island')): continue
        if c=='portland' and (t.get('addr:state')=='WA' or t.get('addr:city')=='Vancouver' or y>45.619 and x>-122.72 or 45.58<y<45.597 and -122.612<x<-122.58): continue
        d=t.get('check_date') or t.get('check_date:opening_hours') or t.get('checked_exists:date') or ''
        sc=(3 if d>='2026' else 2 if d>='2025' else 1 if d>='2023' else 0)+(2 if t.get('wikidata') and not t.get('brand') else 0)+(1.5 if t.get('opening_hours') else 0)+(1 if t.get('website') or t.get('contact:website') else 0)+min(len(t),30)/30-(3 if t.get('brand') or t.get('brand:wikidata') else 0)+(.5 if t.get('contact:instagram') else 0)
        k=(re.sub(r'\W','',t['name'].lower()));v=(x,y,t['name'].strip(),kind(t),t.get('addr:street',''),round(sc,1),d)
        o=[q for q in out.values() if re.sub(r'\W','',q[2].lower())==k and math.hypot((q[0]-x)*.7,q[1]-y)*111320<120]
        if o: continue
        out[(k,x)]=v
    return list(out.values())
# Names as the site writes them: "and" for an ampersand, and no abbreviation of San Francisco
FULL = {'The PUB@SFSU': 'The Pub at San Francisco State University', 'Campus - San Francisco': 'Campus', "Club Mari's / Mogura": "Club Mari's"}
shown = lambda n: FULL.get(n) or re.sub(r'\s+', ' ', re.sub(r'\s+SF$', '', re.sub(r'\s*&\s*', ' and ', n))).replace('‘', '’')
norm = lambda s: re.sub(r'\W|^the', '', s.lower().replace('&', 'and'))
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
picks = {k: v.split(';') for k, v in (l.split('|') for l in PICKS.strip().split('\n'))}
bars, far, missing = {}, {}, []
for (prefix, file, key, places, _), found in zip(CITIES, ThreadPoolExecutor(2).map(fetch, [c[4] for c in CITIES])):
    B = pool(file, found); named = {}; print(file, len(B), 'bars')
    for f in json.load(open(H/f'{file}.geojson'))['features']:
        g = f['geometry']; named.setdefault(f['properties'][key], []).extend(r for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in p)
    for i, v in places.items():
        i = prefix+i; third = {norm(q[0]) for q in THIRD[i]}; R = [r for n in v.split(',') for r in named[n]] if isinstance(v, str) else None; l = []
        for b in B:
            if norm(b[2]) in third: continue
            if R: m = 0 if inside(b[0], b[1], R) else meters(b[0], b[1], R)
            else: m = max(0, math.hypot((b[0]-v[0])*math.cos(math.radians(b[1])), b[1]-v[1])*111320-400)
            l.append((m, b))
        l.sort(key=lambda q: (q[0] > 0, q[0] or -q[1][5])); mine = []
        for n in picks.get(i, []):
            q = next((q for q in l if q[1][2] == n and q[0] < 200), None)
            if q and len(mine) < 5: mine.append(q)
            elif not q: missing.append((i, n))
        for q in l:
            if len(mine) < 5 and norm(q[1][2]) not in {norm(x[1][2]) for x in mine}: mine.append(q)
        bars[i] = [[shown(b[2]), b[3], b[4], max(.1, round(m/1609, 1)) if m else 0] for m, b in mine]; far[i] = max(q[3] for q in bars[i])
(H.parent/'bars.js').write_text("// Made by map-source/make_bars.py from OpenStreetMap, under the Open Database License. Five bars for every place:\n// [name, kind, street, 0 inside the place or how many miles outside it].\nconst BARS = " + json.dumps(bars, ensure_ascii=False, separators=(',', ':')).replace('],"', '],\n"') + ';\n')
print(len(bars), 'places', set(map(len, bars.values())), 'picks not found:', missing); print('farthest', sorted(far.items(), key=lambda p: -p[1])[:14])
from collections import Counter; print(Counter(b[1] for l in bars.values() for b in l), 'no street:', sum(not b[2] for l in bars.values() for b in l))

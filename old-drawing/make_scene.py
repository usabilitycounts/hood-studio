#!/usr/bin/env python3
"""Draws the skyline illustration and writes it into index.html (the svg.scene element).
Run: python3 make_scene.py. Day colors are written here; night colors are derived by night()."""
import random, re, math, pathlib
R = random.Random(7)
HOR = 318                      # water horizon
WIDE, SHIFT = 1660, 220        # canvas width; San Francisco is drawn at its own x and moved right by SHIFT
def sf_on(): out.append(f'<g transform="translate({SHIFT} 0)">')
def sf_off(): out.append('</g>')
out, css = [], {}
f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')

# ---------- color: one class per day/night pair ----------
def rgb(h): return [int(h[i:i+2], 16) for i in (1, 3, 5)]
def hx(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)
def mix(a, b, t): return hx([x + (y - x) * t for x, y in zip(rgb(a), rgb(b))])
def night(h): return mix(hx([v * .5 for v in rgb(h)]), '#0b2a3a', .42)
def ld(c): 
    d, n = c if isinstance(c, tuple) else (c, night(c))
    return f'light-dark({d},{n})'
def k(c, prop='fill'):
    key = f'{prop}:{ld(c)}'
    return css.setdefault(key, f'z{len(css)}')
def P(d, c, o=None): out.append(f'<path class="{k(c)}" d="{d}"' + (f' opacity="{o}"' if o else '') + '/>')
def L(d, c, w, o=None, x=''): out.append(f'<path class="n {k(c,"stroke")}" stroke-width="{w}" d="{d}"' + (f' opacity="{o}"' if o else '') + x + '/>')
def pts(p): return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in p) + 'Z'
def line(p): return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in p)
def poly(p, c, o=None): P(pts(p), c, o)
def box(x, y, w, h): return f'M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}z'
def rect(x, y, w, h, c, o=None): P(box(x, y, w, h), c, o)
defs = []
def grad(i, y1, y2, stops):
    defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{y1}" y2="{y2}">' +
        ''.join(f'<stop offset="{o}" style="stop-color:{ld(c)}"' + (f' stop-opacity="{a}"' if a < 1 else '') + '/>' for o, c, a in stops) + '</linearGradient>')
def G(d, i, o=None): out.append(f'<path fill="url(#{i})" d="{d}"' + (f' opacity="{o}"' if o else '') + '/>')

# ---------- palette ----------
HAZE = ('#fbd9c0', '#36606b')
GLASS = ('#c9e4e6', '#1b4352'); LIT = ('#fff2dc', '#ffdf9e')
WHITE = ('#fffaf3', '#b9ccd2'); ORANGE = ('#d9502f', '#b8452b'); ORANGE_D = ('#a93a20', '#7c2f22'); ORANGE_L = ('#ef7a55', '#d05a3a')

# ---------- sky ----------
grad('zs', -40, HOR, [(0, ('#6db4c8', '#071a2b'), 1), (.42, ('#b5dcdc', '#103547'), 1), (.75, ('#fbe3cd', '#2a5564'), 1), (1, ('#fbc4a0', '#5b7c80'), 1)])
G(box(0, -40, WIDE, 370), 'zs')
defs.append(f'<radialGradient id="zg" gradientUnits="userSpaceOnUse" cx="640" cy="258" r="250"><stop offset="0" style="stop-color:{ld(("#fff3d6","#dfeef0"))}" stop-opacity=".95"/><stop offset=".3" style="stop-color:{ld(("#ffe2b8","#8fb4bb"))}" stop-opacity=".45"/><stop offset="1" style="stop-color:{ld(("#ffd9b0","#4c7682"))}" stop-opacity="0"/></radialGradient>')
stars = ''.join(f'M{f(R.uniform(0,WIDE))} {f(R.uniform(-34,170))}h.01' for _ in range(140))
out.append(f'<path class="n {k(("#ffffff00","#ffffff"),"stroke")}" stroke-width="1.5" stroke-linecap="round" opacity=".75" d="{stars}"/>')
out.append('<circle cx="640" cy="258" r="250" fill="url(#zg)"/>')
out.append(f'<circle cx="640" cy="258" r="27" class="{k(("#fffaf0","#eef3ee"))}"/>')
def lens(x, y, w, h, c, o): P(f'M{f(x-w)} {f(y)}C{f(x-w*.5)} {f(y-h)} {f(x+w*.4)} {f(y-h*1.1)} {f(x+w)} {f(y)}C{f(x+w*.4)} {f(y+h*.45)} {f(x-w*.4)} {f(y+h*.4)} {f(x-w)} {f(y)}Z', c, o)
CL = ('#fff6ec', '#6d8f9b')
for x, y, w, h, o in [(700,60,120,7,.65),(770,72,90,5,.5),(620,150,95,5,.55),(710,162,120,6,.6),(590,205,70,4,.5),(930,28,140,8,.6),(1010,44,90,5,.5),(1400,30,160,8,.6),(1510,48,110,6,.5),(1345,86,80,5,.5),(240,-8,110,6,.45),(120,70,120,7,.55),(60,86,80,5,.45),(560,2,90,5,.4)]:
    lens(x, y, w, h, CL, o)

# ---------- Mount Rainier ----------
PX, PY = 352, 58
W = lambda d: 15 + .42*d + .0034*d*d
def M(u, d): return (PX + u*W(d)*(1 if u > 0 else 1.06), PY + d)
grad('zr', PY+60, HOR, [(0, ('#6f9fb0', '#214555'), 1), (.65, ('#b9cbc8', '#2f5764'), 1), (1, HAZE, 1)])
ds = [0,3,8,16,26,38,52,66,80,96,112,130,150,172,196,222,248]
jag = [0,0,.02,-.03,.03,-.04,.03,-.03,.04,-.03,.03,-.03,.02,-.02,.02,0,0]
left = [M(-1-j, d) for d, j in zip(ds, jag)]; right = [M(1+j*.9, d) for d, j in zip(ds, jag[1:]+[0])]
G(pts(left[::-1] + [M(-.45,-3.5), M(.25,-4)] + right + [(800, HOR), (0, HOR)]), 'zr')
us = [-1+2*j/22 for j in range(23)]
snow = [M(u, (96 if j % 2 else 150) + R.uniform(-15, 17) - 24*abs(u)) for j, u in enumerate(us)]
sl = [M(-1, d) for d in (75, 52, 38, 26, 16, 8, 3, 0)]; sr = [M(1, d) for d in (0, 3, 8, 16, 26, 38, 52, 75)]
grad('zw', PY, PY+150, [(0, ('#fffdf8', '#d5e3e6'), 1), (1, ('#ffeede', '#86a4ad'), 1)])
G(pts(sl + [M(-.45,-3.5), M(.25,-4)] + sr + snow[::-1]), 'zw')
ridge = [M(.05,-3.5), M(-.1, 14), M(.1, 30), M(-.04, 48), M(.13, 66), M(.02, 88), M(.12, 108)]
P(pts(sl + [M(-.45,-3.5)] + ridge + snow[:13][::-1]), ('#a9ccd8', '#5c808d'), .82)
for u, d0, d1, w in [(.38,34,120,.05),(.62,26,112,.05),(.2,62,135,.035),(.8,48,104,.05),(-.3,40,128,.05),(-.55,30,115,.055),(-.78,46,112,.05),(-.14,70,140,.03),(.5,72,130,.03)]:
    poly([M(u, d0), M(u+w*.7, d0+(d1-d0)*.45), M(u+w*1.3, d1), M(u-w*.4, d1-5), M(u-w*.5, d0+(d1-d0)*.5)], ('#6f9fb0', '#24495a') if u > 0 else ('#5c8ea2', '#1d4050'), .8)
for x, y, w, h, o in [(352,40,64,9,.95),(362,29,44,7,.8),(345,22,24,4,.6)]: lens(x, y, w, h, ('#fffaf2', '#8ea9b2'), o)

def ridgeline(x0, x1, y, amp, step, base, col, seed, shape=None, fade=''):
    # fade 'l' or 'r' brings that end down to the waterline
    r = random.Random(seed); p = []; x = x0; j = 0
    while x < x1:
        e = shape((x-x0)/(x1-x0)) if shape else 0
        q = (x-x0)/(x1-x0); m = min(1, q/.28 if fade == 'l' else (1-q)/.28 if fade == 'r' else 1)
        p.append((x, base - (base - (y - e + (amp if j % 2 else -amp)*r.uniform(.2, 1)))*m)); x += step*r.uniform(.6, 1.4); j += 1
    p.append((x1, base if fade == 'r' else y - (shape(1) if shape else 0))); poly(p + [(x1, base), (x0, base)], col); return p
ridgeline(0, 850, 282, 7, 26, HOR, ('#a5c0c1', '#2c5360'), 3, lambda t: 14*math.sin(t*3.1), 'r')
ridgeline(0, 700, 298, 4, 14, HOR, ('#80a8a8', '#234957'), 5, lambda t: 8*math.sin(t*6), 'r')
grad('zh', 215, HOR, [(0, HAZE, 0), (1, HAZE, .75)])
G(box(0, 215, WIDE, 105), 'zh')
# ---------- Mount Hood ----------
hood = [(628,318),(668,292),(700,262),(722,232),(738,200),(750,172),(760,146),(768,130),(774,122),(781,126),(790,142),(800,164),(814,190),(832,220),(856,250),(890,282),(938,318)]
grad('zm', 170, HOR, [(0, ('#7fa9b6', '#24495a'), 1), (.7, ('#c3cdc6', '#31596a'), 1), (1, HAZE, 1)])
wide = lambda p: [(774+(x-774)*1.28, y) for x, y in p]
G(pts(wide(hood)), 'zm')
hs_ = [(722,232),(738,200),(750,172),(760,146),(768,130),(774,122),(781,126),(790,142),(800,164),(814,190),(832,220)]
low = [(818,212),(812,234),(800,206),(794,240),(784,212),(774,254),(764,214),(752,240),(746,212),(736,232)]
G(pts(wide(hs_ + low)), 'zw')
P(pts(wide([(781,126),(790,142),(800,164),(814,190),(832,220),(818,212),(812,234),(800,206),(794,240),(784,212),(780,226),(786,190),(777,168),(783,146),(776,134)])), ('#a9ccd8', '#5c808d'), .82)
for a in ([(762,150),(757,184),(762,206),(766,180)], [(748,184),(738,212),(742,222),(752,200)], [(797,170),(801,194),(808,204),(804,182)], [(774,170),(770,204),(776,226),(778,196)]): poly(wide(a), ('#6f9fb0', '#24495a'), .75)
G(box(560, 215, 420, 105), 'zh', .55)


# ---------- Marin headlands ----------
sf_on()
ridgeline(790, 1440, 262, 4, 24, HOR, ('#b3c6c3', '#33596a'), 8, lambda t: 52*math.exp(-((t-.55)/.18)**2) + 28*t, 'l')
ridgeline(860, 1440, 292, 3, 18, HOR, ('#8fb0a9', '#284e5a'), 9, lambda t: 62*max(0, t-.35)**.8, 'l')
G(box(700, 215, 740, 105), 'zh', .45)
head = [(1218, 324), (1250, 306), (1276, 286), (1298, 272), (1318, 250), (1342, 240), (1362, 222), (1392, 214), (1418, 200), (1440, 196), (1440, 330)]
poly(head, ('#6b9a80', '#1d4549'))
for p in ([(1318,250),(1342,240),(1350,262),(1332,290),(1322,324),(1290,324),(1306,284)], [(1392,214),(1418,200),(1412,238),(1424,280),(1410,324),(1366,324),(1384,270)]): poly(p, ('#4f8270', '#153a41'), .8)
for p in ([(1276,286),(1298,272),(1294,298),(1270,324),(1250,324)], [(1342,240),(1362,222),(1372,258),(1352,300),(1348,324),(1334,324),(1346,280)]): poly(p, ('#a3bd8c', '#2f5a57'), .65)
sf_off()

# ---------- water ----------
grad('zq', HOR, 400, [(0, ('#f3cdb2', '#4b737b'), 1), (.12, ('#9cc4c4', '#28525f'), 1), (.45, ('#3f8792', '#123c4b'), 1), (1, ('#1a5a69', '#0a2633'), 1)])
G(box(0, HOR, WIDE, 84), 'zq')
def dashes(n, fx, fy, wmin, wmax, c, o, sw=1.4):
    d = ''
    for _ in range(n):
        y = fy(); t = (y-HOR)/82; w = R.uniform(wmin, wmax)*(.35+t); d += f'M{f(fx(y)-w/2)} {f(y)}h{f(w)}'
    L(d, c, sw, o, ' stroke-linecap="round"')
dashes(175, lambda y: R.uniform(0, WIDE), lambda: HOR+4+76*R.random(), 14, 60, ('#d8eeea', '#7fa6ad'), .32, 1.1)
dashes(105, lambda y: R.uniform(0, WIDE), lambda: HOR+18+62*R.random(), 20, 80, ('#0f4a59', '#061c27'), .3, 1.6)

# ---------- buildings ----------
FAR = (('#b4c7c6', '#2a5060'), ('#d3d9cf', '#37606d'))
def building(x, w, top, base, c, lit, side, kind='grid', roof=None, seed=0):
    """Front face plus a narrow lit face turned to the low sun in the middle of the picture."""
    r = random.Random(seed or int(x*7+w)); s = w*.26
    fx = x if side == 'r' else x+s; fw = w-s; lx = x+fw if side == 'r' else x
    rect(x, top, w, base-top, c); rect(lx, top, s, base-top, lit)
    if roof: roof(x, w, top, c, lit, fx, fw, lx, s)
    y0, y1 = top+6, base-4
    if kind == 'grid':
        n = max(2, int(fw//5)); g = fw/n
        L(''.join(f'M{f(fx+g*(j+.5))} {f(y0)}V{f(y1)}' for j in range(n)), GLASS, f(g*.46), .5, ' stroke-dasharray="3 2.6"')
        L(''.join(f'M{f(lx+s*(j+.5)/2)} {f(y0)}V{f(y1)}' for j in range(2)), GLASS, f(s*.24), .8, ' stroke-dasharray="3 2.6"')
        d = ''.join(box(fx+g*(r.randrange(n)+.27), y0+5.6*r.randrange(max(1, int((y1-y0)//5.6))), g*.46, 3) for _ in range(int((y1-y0)*n/26)))
        P(d, LIT, .95)
    elif kind == 'bands':
        L(''.join(f'M{f(x)} {f(y)}h{f(w)}' for y in frange(y0, y1, 5)), GLASS, 1.8, .5)
        P(''.join(box(fx+r.uniform(1, fw*.6), y0-0.9+5*r.randrange(max(1, int((y1-y0)//5))), r.uniform(3, fw*.35), 1.8) for _ in range(int((y1-y0)/9))), LIT, .9)
    elif kind == 'fins':
        n = max(3, int(fw//3.2)); L(''.join(f'M{f(fx+fw*(j+.5)/n)} {f(y0)}V{f(y1)}' for j in range(n)), GLASS, 1, .55)
        P(''.join(box(fx+fw*(r.randrange(n)+.5)/n-.8, r.uniform(y0, y1-8), 1.6, r.uniform(3, 7)) for _ in range(int((y1-y0)/8))), LIT, .9)
def frange(a, b, s):
    while a < b: yield a; a += s

# Seattle: hazy back row
r = random.Random(21); x = 96
while x < 452:
    w = r.uniform(17, 30); t = 218 + r.uniform(-34, 34) + abs(x-240)*.16
    rect(x, t, w, 320-t, FAR[0]); rect(x+w*.74, t, w*.26, 320-t, FAR[1])
    if r.random() < .4: L(f'M{f(x+w*.4)} {f(t)}v-{f(r.uniform(6,14))}', FAR[0], 1.2)
    x += w + r.uniform(-3, 5)
A, AL = ('#3d7484', '#17394a'), ('#8fbabd', '#2d5a69')
B, BL = ('#5d929c', '#1f4757'), ('#bcd6cf', '#3a6874')
C, CLt = ('#d6cdbd', '#4a6a74'), ('#fbeeda', '#7a979c')
D, DL = ('#24505f', '#0d2937'), ('#5f929b', '#22485a')
def smith(x, w, t, c, l, fx, fw, lx, s):
    poly([(x-1, t), (x+w/2, t-30), (x+w+1, t)], c); poly([(x+w/2, t-30), (x+w+1, t), (x+w*.62, t)], l); L(f'M{f(x+w/2)} {f(t-28)}v-9', l, 1.3)
def arch(x, w, t, c, l, fx, fw, lx, s):
    P(f'M{f(x)} {f(t+.5)}C{f(x+2)} {f(t-15)} {f(x+w-2)} {f(t-15)} {f(x+w)} {f(t+.5)}Z', c); P(f'M{f(lx)} {f(t+.5)}V{f(t-7.5)}C{f(x+w-3)} {f(t-6)} {f(x+w)} {f(t-3)} {f(x+w)} {f(t+.5)}Z', l)
def crown(x, w, t, c, l, fx, fw, lx, s):
    rect(x+3, t-8, w-6, 8.5, c); rect(lx, t-8, s-3, 8.5, l); arch(x+6, w-12, t-8, c, l, 0, 0, lx-3, 0); L(f'M{f(x+w/2)} {f(t-18)}v-10', l, 1.2)
def slope(x, w, t, c, l, fx, fw, lx, s):
    poly([(x, t+.5), (x+w*.35, t-20), (x+w, t-20), (x+w, t+.5)], c); rect(lx, t-20, s, 20.5, l)
building(112, 27, 226, 322, B, BL, 'r', 'bands')
building(144, 24, 196, 322, A, AL, 'r', 'grid')
# Columbia Center: three stepped dark slabs
building(172, 16, 128, 322, D, DL, 'r', 'fins'); building(186, 17, 108, 322, D, DL, 'r', 'fins'); building(201, 15, 146, 322, D, DL, 'r', 'fins')
L('M193 108V92M197 108V97', D, 1.3)
building(222, 22, 186, 322, B, BL, 'r', 'grid', crown)
building(249, 25, 176, 322, A, AL, 'r', 'bands', slope)
building(262, 24, 226, 322, B, BL, 'r', 'grid')
building(290, 26, 196, 322, B, BL, 'r', 'fins', arch)
building(320, 17, 232, 322, C, CLt, 'r', 'grid', smith)
building(341, 28, 216, 322, A, AL, 'r', 'grid')
building(373, 21, 244, 322, B, BL, 'r', 'bands')
building(396, 27, 258, 322, C, CLt, 'r', 'grid')
building(130, 22, 256, 322, C, CLt, 'r', 'grid'); building(206, 26, 252, 322, A, AL, 'r', 'bands'); building(236, 20, 268, 322, C, CLt, 'r', 'grid'); building(300, 22, 268, 322, B, BL, 'r', 'grid'); building(352, 20, 272, 322, C, CLt, 'r', 'bands')

# ---------- trees ----------
FIR, FIR_L = ('#1d5a4c', '#0a2a2c'), ('#4a8b66', '#1c4a45')
def fir(x, base, h, seed, c=FIR, l=FIR_L):
    r = random.Random(seed); n = max(5, int(h/8)); lf, rt = [], []
    for j in range(1, n+1):
        y = base - h + h*.93*j/n; w = h*.23*(j/n)**.8*r.uniform(.82, 1.12); u = h/n
        lf += [(x-w, y+u*.18), (x-w*.5, y-u*.08)]; w *= r.uniform(.88, 1.1); rt += [(x+w, y+u*.18), (x+w*.5, y-u*.08)]
    rect(x-h*.014, base-h*.1, h*.028, h*.1, ('#2b4238', '#0a1f22'))
    poly([(x, base-h)] + rt + lf[::-1], c)
    hl = ''
    for j in range(0, len(rt), 2):
        (a, b), (a2, b2) = rt[j], rt[j+1]; hl += pts([(x+(a-x)*.3, b-h/n*.75), (a, b), (x+(a2-x)*.55, b2+.4)])
    P(hl, l, .9)

# Seattle shore, piers and the Great Wheel
P('M0 326V300C60 292 96 302 150 306 240 312 380 308 470 311 540 306 600 314 640 326Z', ('#3f7f68', '#123a3b'))
P('M120 326v-7H474v7Z', ('#8b7a68', '#26373c'))
for x, w in [(150,34),(192,28),(228,38),(274,30),(312,36),(356,30)]:
    P(f'M{x} 321v-9l{w/2} -7 {w/2} 7v9Z', ('#e8d9c4', '#4d676d')); P(f'M{x+w/2} 305l{w/2} 7v9h-{f(w*.3)}v-12Z', ('#fff1dd', '#6f8a8e')); P(''.join(box(x+4+j*6, 314, 3, 4) for j in range(int((w-6)//6))), ('#4a7f88', '#ffdf9e'))
cx, cy, rr = 440, 289, 26
L(f'M{cx} {cy}l-13 33M{cx} {cy}l13 33', WHITE, 2.2)
L(''.join(f'M{cx} {cy}L{f(cx+rr*math.cos(a*math.pi/10))} {f(cy+rr*math.sin(a*math.pi/10))}' for a in range(20)), WHITE, .7, .85)
out.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" class="n {k(WHITE,"stroke")}" stroke-width="1.8"/><circle cx="{cx}" cy="{cy}" r="{rr-4}" class="n {k(WHITE,"stroke")}" stroke-width=".8"/>')
P(''.join(box(cx+(rr+2)*math.cos(a*math.pi/10)-1.7, cy+(rr+2)*math.sin(a*math.pi/10)-1.5, 3.4, 3.8) for a in range(20)), ('#3d7484', '#ffdf9e'))

# ---------- Space Needle ----------
def needle(X, base, H):
    Y = lambda p: base - H*p
    e = lambda p: ' '.join(f'{f(X+a)} {f(b)}' for a, b in p)
    y0, yw, yt = base, Y(.62), Y(.845)
    rect(X-2.6, yt, 5.2, base-yt, ('#7fa9ad', '#48707c')); rect(X+.4, yt, 2.2, base-yt, ('#dbe7e0', '#7b9aa2'))
    for s, c, c2 in ((-1, ('#cfdedb', '#6b8c96'), ('#8fb4b8', '#486e7a')), (1, WHITE, ('#e9d9c6', '#93adb4'))):
        q = lambda a, b: f'{f(X+s*a)} {f(b)}'
        P(f'M{q(27,y0)}C{q(16,Y(.25))} {q(8.5,Y(.45))} {q(7.5,yw)}C{q(7,Y(.72))} {q(10,Y(.79))} {q(17,yt)}L{q(11.5,yt)}C{q(6,Y(.79))} {q(3.4,Y(.72))} {q(3.6,yw)}C{q(4,Y(.45))} {q(9,Y(.25))} {q(18,y0)}Z', c)
        P(f'M{q(20.5,y0)}C{q(10.6,Y(.25))} {q(5.2,Y(.45))} {q(4.7,yw)}C{q(4.5,Y(.72))} {q(7.2,Y(.79))} {q(13,yt)}L{q(11.5,yt)}C{q(6,Y(.79))} {q(3.4,Y(.72))} {q(3.6,yw)}C{q(4,Y(.45))} {q(9,Y(.25))} {q(18,y0)}Z', c2)
    L(''.join(f'M{f(X-a)} {f(Y(p))}h{f(2*a)}' for p, a in ((.08,20),(.3,11),(.4,8.5),(.5,6.5),(.62,6.5),(.72,7))), ('#a9c4c4', '#58808b'), 1.8)
    ys = Y(.165); P(f'M{e([(-21,ys)])}L{e([(21,ys),(17,ys+5),(-17,ys+5)])}Z', ('#6e9ba2', '#3a6270')); rect(X-22, ys-3, 44, 3.2, WHITE); rect(X-16, ys-7, 32, 4, ('#3f7280', '#ffdf9e'))
    y = yt
    poly([(X-12, y+3), (X+12, y+3), (X+25, y-4), (X-25, y-4)], ('#6e9ba2', '#365c6a')); poly([(X+3, y+3), (X+12, y+3), (X+25, y-4), (X+8, y-4)], ('#a9c6c4', '#58808c'))
    P(f'M{f(X-37)} {f(y-6)}C{f(X-30)} {f(y-10)} {f(X+30)} {f(y-10)} {f(X+37)} {f(y-6)}C{f(X+30)} {f(y-1.5)} {f(X-30)} {f(y-1.5)} {f(X-37)} {f(y-6)}Z', WHITE)
    P(f'M{f(X-37)} {f(y-6)}C{f(X-30)} {f(y-1.5)} {f(X+30)} {f(y-1.5)} {f(X+37)} {f(y-6)}C{f(X+28)} {f(y-4)} {f(X-28)} {f(y-4)} {f(X-37)} {f(y-6)}Z', ('#93b7ba', '#5a818c'))
    poly([(X-27, y-8.5), (X+27, y-8.5), (X+24, y-15), (X-24, y-15)], ('#2b5b69', '#f4cf8d')); L(''.join(f'M{f(X+j*5.2)} {f(y-8.5)}l{f(-j*.55)} -6.5' for j in range(-4, 5)), WHITE, .9)
    P(f'M{f(X-29)} {f(y-14.5)}C{f(X-22)} {f(y-19)} {f(X-9)} {f(y-21)} {f(X-6)} {f(y-28)}H{f(X+6)}C{f(X+9)} {f(y-21)} {f(X+22)} {f(y-19)} {f(X+29)} {f(y-14.5)}Z', ORANGE)
    P(f'M{f(X+1)} {f(y-28)}H{f(X+6)}C{f(X+9)} {f(y-21)} {f(X+22)} {f(y-19)} {f(X+29)} {f(y-14.5)}H{f(X+9)}C{f(X+7)} {f(y-20)} {f(X+2)} {f(y-22)} {f(X+1)} {f(y-28)}Z', ORANGE_L)
    rect(X-4.5, y-32, 9, 4.2, WHITE); poly([(X-2.4, y-32), (X+2.4, y-32), (X, Y(1))], WHITE); poly([(X+.3, y-32), (X+2.4, y-32), (X, Y(1))], ('#f1c9a6', '#dfe9ea'))
needle(520, 322, 290)
for j, (x, h) in enumerate([(476,22),(486,30),(497,20),(546,26),(556,34),(567,24),(579,30),(592,20),(604,14),(100,26),(88,34),(74,28),(410,18),(464,17)]): fir(x, 324, h, 40+j)

# ---------- Portland ----------
P('M640 324C664 306 700 300 760 302 820 300 866 304 900 324Z', ('#5a9073', '#163f41'))
r = random.Random(14); x = 684
while x < 862:
    w = r.uniform(13, 22); t = 262 + r.uniform(-16, 16) + abs(x-770)*.2
    rect(x, t, w, 318-t, FAR[0]); rect(x, t, w*.26, 318-t, FAR[1]); x += w + r.uniform(-2, 3)
PK, PKL = ('#c98f86', '#4a4149'), ('#efc3b3', '#7c6a6c'); BK, BKL = ('#a5604a', '#4a3231'), ('#cf8b6c', '#74524a')
def koin(x, w, t, c, l, fx, fw, lx, s):
    rect(x+3, t-9, w-6, 9.5, c); rect(x+3, t-9, s, 9.5, l); rect(x+6, t-16, w-12, 7.5, c); rect(x+6, t-16, s-1, 7.5, l)
    poly([(x+6, t-16), (x+w/2, t-36), (x+w-6, t-16)], ('#5f9c94', '#2f5f62')); poly([(x+6, t-16), (x+w/2, t-36), (x+w*.5, t-16)], ('#9cc9ba', '#5b8b87'))
def flat(x, w, t, c, l, fx, fw, lx, s): rect(x+w*.3, t-5, w*.4, 5.5, c)
building(706, 21, 238, 318, B, BL, 'l', 'bands', flat); building(836, 20, 250, 318, C, CLt, 'l', 'grid')
building(726, 28, 206, 318, PK, PKL, 'l', 'grid', None, 91)      # US Bancorp Tower, "Big Pink"
building(764, 19, 196, 318, C, CLt, 'l', 'fins', None, 92)       # Wells Fargo Center
building(788, 17, 240, 318, A, AL, 'l', 'grid', flat); building(806, 25, 228, 318, BK, BKL, 'l', 'grid', koin, 93)   # KOIN Center
building(750, 18, 262, 318, BK, BKL, 'l', 'grid'); building(692, 18, 272, 318, C, CLt, 'l', 'grid'); building(782, 22, 272, 318, B, BL, 'l', 'bands'); building(826, 16, 274, 318, PK, PKL, 'l', 'grid')
# rooftop sign: the outline of Oregon in lights with a leaping stag
rect(664, 284, 34, 34, BK); rect(664, 284, 8, 34, BKL); P(''.join(box(674+j*5.6, 290+i*7, 3, 4) for j in range(4) for i in range(3)), ('#4a7f88', '#ffd98f'))
L('M668 284v-4M680 284v-4M693 284v-4', ('#5b5148', '#6d7f84'), 1)
poly([(664,262),(668,260),(674,262.5),(681,261),(690,261),(697,262),(695,267),(697,271),(697,280),(664,280),(662.500,270)], ('#2c5a66', '#12303c')); L('M664 262 668 260 674 262.500 681 261 690 261 697 262 695 267 697 271V280H664L662.500 270Z', ('#ffe9b0', '#ffe08a'), 1.1, None, ' stroke-linejoin="round"')
P('M671 276l2.500-4.500 7-1.200 3-3.800 1.500-2.500.6 2.300 2.600.8-2.300 1.900-1.300 3.400 3.300 3.200-1 .5-3.900-2.700-5 .3-3.600 3.300-1.200-.3 2-3.300z', ('#fffdf6', '#ffffff'))
for j, (x, h) in enumerate([(646,24),(656,32),(858,34),(870,26),(882,30),(893,20),(842,22)]): fir(x, 324, h, 120+j)
P('M690 326v-5H872v5Z', ('#8f8374', '#24363c'))
# Hawthorne Bridge: green trusses and a lift span between two towers
HG, HGD = ('#3f7f6a', '#2f6a5c'), ('#245645', '#17433b')
def truss(x, w, h, n):
    y = 312; top = [(x+w*j/n, y - h*(1-.45*(2*j/n-1)**2)) for j in range(1, n)]; low = [(x+w*j/n, y) for j in range(n+1)]
    L(line([low[0]] + top + [low[-1]]), HG, 1.9, None, ' stroke-linejoin="round"')
    L(''.join(f'M{f(a[0])} {f(a[1])}V{y}' for a in top) + ''.join(f'M{f(a[0])} {f(a[1])}L{f(low[j+2][0] if j < n/2-1 else low[j][0])} {y}' for j, a in enumerate(top)), HG, .9)
for x in (686, 726, 816, 856): truss(x, 40 if x != 856 else 34, 13, 6)
truss(770, 42, 13, 6)
for x in (766, 812):
    L(f'M{x-3} 314V254M{x+3} 314V254', HGD, 2); L(''.join(f'M{x-3} {f(y)}L{x+3} {f(y+7)}M{x+3} {f(y)}L{x-3} {f(y+7)}' for y in frange(257, 296, 7)), HG, .8); rect(x-5, 250, 10, 5, HGD); rect(x-3, 262, 6, 9, ('#c3b5a2', '#5b6f73'))
L('M766 252H812', HGD, 1.2); rect(682, 311, 212, 3.4, HGD); L('M682 311h212', ('#c9523a', '#93402f'), 1)
P(''.join(f'M{x-3} 314h6l1.500 16h-9z' for x in (688, 726, 766, 812, 856, 888)), ('#cdbfac', '#40565c')); P(''.join(f'M{x+1} 314h2l1.500 16h-3z' for x in (688, 726, 766, 812, 856, 888)), ('#9c9184', '#2c4148'))

# ---------- San Francisco ----------
sf_on()
r = random.Random(4); x = 738
while x < 905:
    w = r.uniform(14, 24); t = 226 + r.uniform(-26, 26) + abs(x-830)*.25
    rect(x, t, w, 320-t, FAR[0]); rect(x, t, w*.26, 320-t, FAR[1]); x += w + r.uniform(-3, 3)
# Sutro Tower on Twin Peaks
P('M868 322C890 268 912 250 930 247 952 250 966 280 1002 322Z', ('#8fb0a5', '#25505a'))
L('M921 250 924 214 922 190M937 250 934 214 936 190M929 249V188', ('#c9684c', '#8a4a3d'), 1.5); L('M922 232h15M924 214h10M922.500 200h13', ('#f6e6d8', '#8fa9ad'), 1.5)
E1, E1L = ('#6c5a55', '#23343d'), ('#b08f7c', '#4c5c60')
building(752, 20, 214, 322, B, BL, 'l', 'grid'); building(774, 18, 196, 322, C, CLt, 'l', 'grid')
building(838, 23, 152, 322, E1, E1L, 'l', 'fins')
building(894, 21, 206, 322, B, BL, 'l', 'bands'); building(824, 18, 222, 322, A, AL, 'l', 'bands'); building(884, 16, 238, 322, C, CLt, 'l', 'grid')
# Salesforce Tower
def sales(X, w, t):
    P(f'M{X} 322V{t+62}C{X} {t+26} {X+4} {t} {X+w*.36} {t}H{X+w*.64}C{X+w-4} {t} {X+w} {t+26} {X+w} {t+62}V322Z', B)
    P(f'M{X} 322V{t+62}C{X} {t+26} {X+4} {t} {X+w*.36} {t}H{X+w*.42}C{X+w*.3} {t+6} {X+w*.3} {t+30} {X+w*.3} {t+62}V322Z', BL)
    L(''.join(f'M{f(X+j)} {f(t+9+max(0,abs(j-w/2)-7)*3.2)}V318' for j in frange(3, w-1, 3.1)), GLASS, .9, .6)
    L(''.join(f'M{f(X+1+max(0,24-(y-t))*.22)} {f(y)}h{f(w-2-max(0,24-(y-t))*.44)}' for y in frange(t+6, 300, 9)), GLASS, .7, .5)
    P(f'M{X+4.5} {t+17}C{X+6} {t+5} {X+9} {t+2} {X+w*.38} {t+2}H{X+w*.62}C{X+w-9} {t+2} {X+w-6} {t+5} {X+w-4.5} {t+17}Z', ('#e6f1ec', '#ffe3ab'), .75)
    rr2 = random.Random(3); P(''.join(box(X+3+3.1*rr2.randrange(9), rr2.uniform(t+40, 300), 2.2, 4) for _ in range(26)), LIT, .9)
sales(862, 32, 104)
# Transamerica Pyramid
def pyramid(X, top, base, hw):
    a = lambda y, k=1: (y-top)/(base-top)*hw*k
    poly([(X, top), (X-hw, base), (X+hw*.45, base)], ('#fff6ea', '#a9c0c7')); poly([(X, top), (X+hw*.45, base), (X+hw, base)], ('#b9ccca', '#4f7480'))
    ys = list(frange(top+58, base-3, 5.2))
    L(''.join(f'M{f(X-a(y)+1.3)} {f(y)}L{f(X+a(y,.45)-.8)} {f(y)}' for y in ys), ('#5f95a1', '#23495a'), 2, .75, ' stroke-dasharray="2.300 1.100"')
    L(''.join(f'M{f(X+a(y,.45)+.8)} {f(y)}L{f(X+a(y)-.9)} {f(y)}' for y in ys), ('#477c8a', '#173a49'), 2, .7, ' stroke-dasharray="1.800 1"')
    for s, c in ((-1, ('#ffffff', '#c4d5d9')), (1, ('#94b1b2', '#3d6370'))):
        y1, y2 = top+(base-top)*.36, top+(base-top)*.62; poly([(X+s*a(y1), y1), (X+s*(a(y1)+4.2), y1+3), (X+s*(a(y1)+4.2), y2+16), (X+s*a(y2+16), y2+16)], c)
    rr2 = random.Random(5); d = ''
    for _ in range(24): y = rr2.choice(ys[4:]); d += box(X+rr2.uniform(-a(y)+2, a(y,.45)-4), y-1, 2.3, 2)
    P(d, LIT, .95); poly([(X, top), (X-a(top+34), top+34), (X+a(top+34,.45), top+34)], ('#ffffff', '#dfe9ea')); L(f'M{X} {top+2}v-8', WHITE, 1)
pyramid(806, 76, 322, 27)
# Telegraph Hill with Coit Tower
P('M716 326C726 292 742 268 760 264 782 266 800 292 826 326Z', ('#5f9374', '#173f41'))
rect(754.5, 226, 11, 40, ('#fff3e2', '#9fb6bc')); rect(761.5, 226, 4, 40, ('#d5cbbb', '#5e7d86')); rect(753.5, 224, 13, 3, WHITE); P(''.join(box(755.6+j*2.6, 228.5, 1.4, 5) for j in range(4)), ('#5a808a', '#ffdf9e')); L('M757.300 236v29M760 236v29', ('#e3d2bd', '#7d989f'), .7)
P(''.join(f'M{f(x)} {f(y)}a{f(q)} {f(q)} 0 1 1 {f(q*2)} 0z' for x, y, q in [(733,284,6),(740,276,6),(746,270,5),(766,270,6),(775,276,6),(783,284,6),(727,296,6)]), ('#3f7a5e', '#0f3336'))
# hillside houses
PASTEL = ['#f4d5b8', '#e9b39a', '#a9d0c6', '#f8ead6', '#d99379', '#c5d9cf', '#f0c9a4', '#8fbdb9']
r = random.Random(12)
def hill(x): return 326 - 44*math.exp(-((x-868)/48)**2)
P('M790 328C816 300 838 280 868 280 902 280 930 300 962 328Z', ('#6f9d80', '#1a4344'))
for row, dy in enumerate((0, 11, 22)):
    x = 806 - row*8
    while x < 936 + row*6:
        w = r.uniform(8, 13); h = r.uniform(11, 17); b = hill(x+w/2) + 6 + dy
        if b < 332:
            c = r.choice(PASTEL); rect(x, b-h, w, h+4, c); rect(x+w*.68, b-h, w*.32, h+4, mix(c, '#2f5f70', .3))
            if r.random() < .5: poly([(x-.8, b-h), (x+w*.5, b-h-4.5), (x+w+.8, b-h)], ('#8d5b4d', '#33434a'))
            P(''.join(box(x+1.6+j*3.1, b-h+3, 1.7, 2.6) for j in range(int((w-2)//3.1))) + ''.join(box(x+1.6+j*3.1, b-h+8, 1.7, 2.6) for j in range(int((w-2)//3.1))), ('#4a7f8b', '#ffd98f' if r.random() < .5 else '#1c4352'))
        x += w + r.uniform(-.4, 1.2)
    P(''.join(f'M{f(x)} {f(hill(x)+dy+6)}a3.500 3.500 0 1 1 7 0z' for x in [r.uniform(810, 925) for _ in range(5)]), ('#3f7a5e', '#0f3336'))
# Painted ladies
def lady(x, b, c):
    w, h = 24, 40; sh = mix(c, '#35606f', .28); tr = WHITE; gl = ('#3e7280', '#ffd98f'); y = b-h
    rect(x, y, w, h, c); rect(x+w-5, y, 5, h, sh)
    poly([(x-1, y+.5), (x+w/2, y-17), (x+w+1, y+.5)], c); poly([(x+w/2, y-17), (x+w+1, y+.5), (x+w-5, y+.5)], sh)
    L(f'M{f(x-1.500)} {f(y+1)}L{f(x+w/2)} {f(y-17)}L{f(x+w+1.500)} {f(y+1)}', tr, 1.8, None, ' stroke-linejoin="round"'); L(f'M{f(x)} {f(y+1.500)}h{w}M{f(x)} {f(y+19)}h{w}', tr, 1.3)
    P(f'M{f(x+w/2-2.500)} {f(y-3)}v-4a2.500 2.500 0 0 1 5 0v4z', gl)
    P(f'M{f(x+2)} {f(y+17)}v-12h2.500l1 -1.500h6l1 1.500h2.500v12zM{f(x+2)} {f(b-3)}v-14h2.500l1 -1.500h6l1 1.500h2.500v14z', tr)
    P(''.join(box(x+a, q, z, 8) for q in (y+6.5, y+23.5) for a, z in ((3, 1.8), (6, 2.2), (9, 2.2), (12.4, 1.8))), gl)
    rect(x+17, y+6.5, 3.4, 8, gl); rect(x+16.6, b-13, 4.6, 13, ('#7b3f31', '#2c2a30')); rect(x+17.5, b-11.8, 2.8, 3, gl)
    poly([(x+15, b+1), (x+23, b+1), (x+21.6, b-3), (x+16.4, b-3)], ('#efe0cc', '#768e94'))
P('M700 332C716 322 760 320 850 321 920 320 964 312 1000 334Z', ('#477f66', '#113839'))
for j, c in enumerate(['#8fc2bd', '#f2cfa6', '#e59a80', '#f7e8cf', '#a5c9a8']): lady(757+j*24.6, 330, c)
# Ferry Building
rect(716, 314, 40, 14, ('#efe3d0', '#5d777d')); P(''.join(f'M{718+j*5} 326v-6a1.500 1.500 0 0 1 3 0v6z' for j in range(8)), ('#4a7f8b', '#ffd98f'))
rect(731, 284, 9, 31, ('#fff3e2', '#8fa8ae')); rect(737, 284, 3, 31, ('#d8cab5', '#587680')); rect(730, 282, 11, 2.4, WHITE); rect(732.5, 275, 6, 7, ('#efe3d0', '#7b969d')); poly([(732, 275), (735.5, 266), (739, 275)], ('#6a9c9c', '#38606b'))
out.append(f'<circle cx="735.500" cy="291" r="3" class="{k(("#ffffff","#fff0c9"))}"/>'); L('M735.500 289.300v1.700l1.300 .8', ('#33606d', '#33606d'), .7)
P('M698 334v-5H996l8 5Z', ('#8f8374', '#24363c'))

# ---------- Golden Gate Bridge, in perspective from the SF side ----------
K, X0, SP = .724, 1034, 262
S = lambda t: 1/(1+K*t)
BX = lambda t: X0 + SP*t*(1+K)/(1+K*t)
HY = lambda t, h: HOR - S(t)*h
TOP, DECK = 226, 47
def cab(t): return DECK+7+(TOP-DECK-9)*(2*t-1)**2 if 0 <= t <= 1 else TOP - (TOP-DECK)*min(1, (abs(t)/.23 if t < 0 else (t-1)/.36))*.97
def cable(ts, dx, c, w, o=None): L(line([(BX(t)+dx*S(t), HY(t, cab(t))) for t in ts]), c, w, o)
def hangers(ts, dx, c, w, o=None): L(''.join(f'M{f(BX(t)+dx*S(t))} {f(HY(t,cab(t)))}V{f(HY(t,DECK))}' for t in ts), c, w, o)
main_t = [j/40 for j in range(41)]; left_t = [-.23+.23*j/10 for j in range(11)]; right_t = [1+.36*j/10 for j in range(11)]
OFF = 20
def leg(t, dx, shade):
    s = S(t); x = BX(t)+dx*s; tiers = [(-34, 47, 12), (47, 95, 10.4), (95, 142, 9), (142, 186, 7.8), (186, TOP+2, 6.8)]
    for a, b, w in tiers:
        w *= s; y1, y2 = HOR-s*a, HOR-s*b
        rect(x-w/2, y2, w, y1-y2, ORANGE_D if shade else ORANGE); rect(x-w/2, y2, w*.34, y1-y2, ORANGE if shade else ORANGE_L); rect(x+w*.24, y2, w*.26, y1-y2, ORANGE_D)
        rect(x-w/2-.8*s, y2, w+1.6*s, 1.8*s, ORANGE_L if not shade else ORANGE)
def struts(t):
    s = S(t); x = BX(t)
    for h, th in ((214, 15), (170, 12), (124, 12), (78, 12)):
        y = HOR-s*h; w = OFF*s
        P(f'M{f(x)} {f(y-th*s)}h{f(w)}v{f(th*s+4*s)}l{f(-3*s)} {f(-4*s)}h{f(-(w-6*s))}l{f(-3*s)} {f(4*s)}z', ORANGE_D); L(''.join(f'M{f(x+w*q)} {f(y-th*s+2*s)}v{f((th-4)*s)}' for q in (.35, .5, .65)), ORANGE, f(1.1*s), .9)
    a, b, c = HOR-s*40, HOR-s*6, HOR+s*26; w = OFF*s
    L(f'M{f(x)} {f(a)}l{f(w)} {f(b-a)}M{f(x+w)} {f(a)}l{f(-w)} {f(b-a)}M{f(x)} {f(b)}l{f(w)} {f(c-b)}M{f(x+w)} {f(b)}l{f(-w)} {f(c-b)}M{f(x)} {f(b)}h{f(w)}', ORANGE_D, f(3*s))
def pier(t):
    s = S(t); x = BX(t)-12*s; y = HOR+30*s; P(f'M{f(x)} {f(y)}h{f(46*s)}l{f(4*s)} {f(9*s)}h{f(-54*s)}z', ('#c9b9a6', '#3d5358')); P(f'M{f(x+30*s)} {f(y)}h{f(16*s)}l{f(4*s)} {f(9*s)}h{f(-18*s)}z', ('#94908a', '#2a3f46'))
def deck():
    ts = left_t + main_t[1:] + right_t[1:]
    top = [(BX(t), HY(t, DECK)) for t in ts]; bot = [(BX(t), HY(t, DECK-8)) for t in ts]
    poly([(x, y-1.6) for x, y in top] + bot[::-1], ORANGE_D, .35)
    fine = [-.23+j*.0215 for j in range(76)]; d = ''
    for a, b in zip(fine, fine[1:]):
        if b <= 1.36: m = (a+b)/2; d += f'M{f(BX(a))} {f(HY(a,DECK-8))}L{f(BX(m))} {f(HY(m,DECK))}L{f(BX(b))} {f(HY(b,DECK-8))}'
    L(d, ORANGE_D, .9); L(line(bot), ORANGE_D, 1.5); L(line(top), ORANGE, 3); L(line([(x, y-1.7) for x, y in top]), ORANGE_L, .9)
hang = [j/46 for j in range(1, 46)]; hs = [-.23+.23*j/11 for j in range(1, 11)] + [1+.36*j/14 for j in range(1, 13)]
cable(main_t, OFF, ORANGE_D, 1.4, .8); cable(left_t, OFF, ORANGE_D, 1.6, .8); cable(right_t, OFF, ORANGE_D, 1, .8); hangers(hang+hs, OFF, ORANGE_D, .5, .5)
def fogbank(x, y, w, h, seed, o=.95):
    r = random.Random(seed); i = f'zf{seed}'; grad(i, y-h, y+h*.42, [(0, ('#fffaf3', '#a7bec5'), o), (.55, ('#fff0e2', '#7d9ba5'), o*.85), (1, ('#fde6d4', '#5f838f'), 0)])
    d = f'M{f(x)} {f(y+h*.42)}'; cx = x; prev = y+h*.42
    n = max(5, int(w/(h*1.15)))
    cut = [0]
    for _ in range(n): cut.append(cut[-1]+r.uniform(.45, 1.7))
    for j in range(n):
        u = cut[j+1]/cut[-1]; ny = y + h*.42 - h*(math.sin(math.pi*min(.94, u))**.6)*r.uniform(.72, 1.15) if j < n-1 else y+h*.42
        nx = x + w*u; rad = math.hypot(nx-cx, ny-prev)*r.uniform(.54, .72); d += f'A{f(rad)} {f(rad)} 0 0 1 {f(nx)} {f(ny)}'; cx, prev = nx, ny
    G(d+'Z', i)
fogbank(1090, 300, 270, 24, 31, .8); fogbank(1310, 262, 170, 24, 32, .85)
leg(1, OFF, True); struts(1); pier(1)
leg(0, OFF, True); struts(0)
deck(); leg(1, 0, False)
hangers(hang+hs, 0, ORANGE, .8, .85); cable(main_t, 0, ORANGE, 2.4); cable(left_t, 0, ORANGE, 2.8); cable(right_t, 0, ORANGE, 1.6)
fogbank(1168, 322, 300, 26, 33, .95); fogbank(1080, 324, 130, 14, 34, .8)
pier(0); leg(0, 0, False); rect(BX(0)-3, HOR-TOP-5, 6, 4, ORANGE_L); L(f'M{X0} {HOR-TOP-5}v-7', ORANGE, 1.2)
# Presidio bluff where the south end lands
P('M872 336C880 306 890 276 904 264L944 262C968 278 988 306 1004 336Z', ('#4f8769', '#143d3e')); P('M916 263 944 262C968 278 988 306 1004 336H958C956 306 940 280 916 263Z', ('#326853', '#0d2f33'))
rect(926, 250, 10, 34, ('#e6d6c1', '#68828a')); rect(932, 250, 4, 34, ('#b9ab99', '#415d67')); rect(924.5, 249, 13, 2.6, WHITE)
for x, y, q in [(886,322,8),(894,304,7),(903,286,6),(912,274,5),(958,292,6),(970,312,7),(986,326,8),(946,324,8),(924,306,7),(908,326,7)]: P(f'M{x-q} {y+4}a{q} {q} 0 1 1 {2*q} 0z', ('#2f6a52', '#0b2b2e')); P(f'M{x-q} {y+4}a{q} {q} 0 0 1 {q} {-q}a{q*1.3:.1f} {q*1.3:.1f} 0 0 0 {-q*.5:.1f} {q}z', ('#7fae7a', '#2a5a53'), .8)

sf_off()

# ---------- light and reflections on the water ----------
dashes(120, lambda y: 640 + R.gauss(0, 8+(y-HOR)*.55), lambda: HOR+3+77*R.random(), 8, 40, ('#fff0d0', '#d6e6e6'), .75, 1.5)
def reflect(cx, spread, y0, y1, c, n, o, w=14):
    d = ''
    for _ in range(n): y = R.uniform(y0, y1); z = R.uniform(.4, 1)*w; d += f'M{f(cx+R.gauss(0,spread)-z/2)} {f(y)}h{f(z)}'
    L(d, c, 1.6, o, ' stroke-linecap="round"')
reflect(1046+SHIFT, 7, 360, 398, ORANGE, 34, .5, 22); reflect(1300+SHIFT, 5, 341, 362, ORANGE, 12, .4, 12)
reflect(300, 95, 327, 346, ('#2f6673', '#f0c886'), 60, .4, 20); reflect(835+SHIFT, 55, 335, 352, ('#f6dcc0', '#f0c886'), 46, .45, 18); reflect(765, 60, 330, 350, ('#7c5a4c', '#f0c886'), 34, .35, 16); reflect(520, 9, 327, 350, WHITE, 16, .45, 14)

# ---------- boats ----------
def sail(x, y, h, c=WHITE):
    P(f'M{f(x+h*.05)} {f(y-h)}C{f(x+h*.42)} {f(y-h*.6)} {f(x+h*.5)} {f(y-h*.3)} {f(x+h*.52)} {f(y-h*.1)}H{f(x+h*.05)}Z', c); P(f'M{f(x)} {f(y-h*.9)}C{f(x-h*.1)} {f(y-h*.5)} {f(x-h*.25)} {f(y-h*.25)} {f(x-h*.36)} {f(y-h*.1)}H{f(x)}Z', ('#f3c4a5', '#8aa5ad'))
    L(f'M{f(x+h*.025)} {f(y-h*1.040)}V{f(y)}', ('#6b5a4c', '#8fa5aa'), f(h*.035)); P(f'M{f(x-h*.42)} {f(y-h*.05)}H{f(x+h*.6)}C{f(x+h*.52)} {f(y+h*.09)} {f(x-h*.25)} {f(y+h*.1)} {f(x-h*.42)} {f(y-h*.05)}Z', ('#a93a20', '#5e2c24')); L(f'M{f(x-h*.5)} {f(y+h*.1)}h{f(h*1.3)}', WHITE, 1, .6)
sail(1372, 372, 40); sail(1440, 350, 21); sail(462, 356, 26); sail(1100, 368, 30); sail(930, 350, 17); sail(806, 372, 24)
def ferry(X, Y):
    g, gd = ('#1f7a5c', '#1a5a49'), ('#12543f', '#103c34'); w, sh, gl = WHITE, ('#dcd3c4', '#7f98a0'), ('#33606d', '#ffd98f')
    P(f'M{X-18} {Y+9}C{X+20} {Y+4} {X+110} {Y+4} {X+160} {Y+10}C{X+110} {Y+12} {X+20} {Y+12} {X-18} {Y+9}Z', WHITE, .55)
    P(f'M{X} {Y-7}H{X+132}C{X+130} {Y} {X+126} {Y+6} {X+120} {Y+8}H{X+12}C{X+6} {Y+6} {X+2} {Y} {X} {Y-7}Z', g); P(f'M{X+2} {Y}H{X+130}C{X+128} {Y+4} {X+125} {Y+6.500} {X+120} {Y+8}H{X+12}C{X+7} {Y+6.500} {X+4} {Y+4} {X+2} {Y}Z', gd); L(f'M{X+1} {Y-5.500}h130', w, 1.4)
    P(f'M{X+5} {Y-7}V{Y-14}C{X+6} {Y-18} {X+9} {Y-19} {X+13} {Y-19}H{X+119}C{X+123} {Y-19} {X+126} {Y-18} {X+127} {Y-14}V{Y-7}Z', w); P(''.join(f'M{X+17+j*9} {Y-9.500}v-4a2 2 0 0 1 2 -2h2.500a2 2 0 0 1 2 2v4z' for j in range(11)), gl)
    P(f'M{X+14} {Y-19}l3 -9.500H{X+115}l3 9.500Z', w); rect(X+16, Y-19.6, 100, 1.4, sh); P(''.join(box(X+21+j*4.6, Y-26, 3, 4) for j in range(20)), gl)
    rect(X+15, Y-29.5, 102, 1.4, g); rect(X+36, Y-34, 60, 4.6, w); rect(X+36, Y-31, 60, 1.2, sh)
    for a in (22, 98): rect(X+a, Y-37, 12, 8, w); rect(X+a+1.2, Y-35.6, 9.6, 3, gl); rect(X+a-1, Y-38, 14, 1.4, g)
    for a in (52, 72): P(f'M{X+a} {Y-34}l1.500 -11h7l1.500 11z', g); rect(X+a+1, Y-43.5, 8, 2.2, w)
    L(f'M{X+28} {Y-38}v-9M{X+104} {Y-38}v-9M{X+7} {Y-19}v-3h8M{X+125} {Y-19}v-3h-8', ('#7b8f90', '#8fa5aa'), 1)
ferry(560, 368)
reflect(626, 34, 377, 394, WHITE, 26, .3, 26); reflect(626, 38, 376, 390, ('#12543f', '#0a2b2b'), 24, .45, 26)

# ---------- foreground: firs on the left, poppies on the right ----------
P('M0 400V366C50 352 110 360 160 374 200 384 232 392 250 400Z', ('#1f5a4a', '#08262a')); P('M0 400V374C44 364 96 372 140 386L170 400Z', ('#174a3e', '#061f23'))
for j, (x, h) in enumerate([(206,42),(182,62),(150,92),(116,74),(84,126),(48,104),(14,152)]): fir(x, 396-(206-x)*.06, h, 70+j, ('#154a40', '#061f24'), ('#3a7a5c', '#133c3b'))
sf_on()
P('M1236 400C1290 374 1350 362 1440 352V400Z', ('#5f9268', '#133c39')); P('M1290 400C1340 384 1390 376 1440 372V400Z', ('#477c56', '#0d302f'))
r = random.Random(9); g = ''; pop = ''; pd = ''; st = ''
for _ in range(120): x = r.uniform(1262, 1440); y = 400-(x-1240)*.2*r.uniform(0, 1); h = r.uniform(5, 11); g += f'M{f(x)} {f(y)}q{f(r.uniform(-2,2))} {f(-h*.6)} {f(r.uniform(-3,4))} {f(-h)}'
L(g, ('#9dc07f', '#2b5b4c'), 1, .8)
for _ in range(46):
    x = r.uniform(1275, 1436); y = 397-(x-1240)*.2*r.uniform(0, .98); q = 1.7+2.3*(y-350)/50; st += f'M{f(x)} {f(y)}v{f(q*2.6)}'
    pop += f'M{f(x-q)} {f(y-q*.9)}q{f(q)} {f(-q*.5)} {f(2*q)} 0q{f(-q*.1)} {f(q*1.6)} {f(-q)} {f(q*1.6)}q{f(-q*.9)} 0 {f(-q)} {f(-q*1.6)}z'; pd += f'M{f(x)} {f(y-q*1.100)}q{f(q*.6)} 0 {f(q)} {f(q*.2)}q{f(-q*.1)} {f(q*1.6)} {f(-q)} {f(q*1.6)}z'
L(st, ('#3d7250', '#1c4a40'), .9); P(pop, ('#ff9a4d', '#c4633a')); P(pd, ('#ee6a2c', '#93452d'))
sf_off()
# gulls
L(''.join(f'M{x-q} {y}q{q*.5} {-q*.55} {q} 0q{q*.5} {-q*.55} {q} 0' for x, y, q in [(610,112,8),(634,126,6),(588,130,5),(1328,112,7),(1352,102,5),(690,190,5),(880,96,6),(898,88,5)]), ('#3f6f7c', '#9db6bc'), 1.3, None, ' stroke-linecap="round"')

style = '.scene .n{fill:none}' + ''.join(f'.scene .{c}{{{p}}}' for p, c in css.items())
svg = ('<svg class="scene" viewBox="0 -40 1660 440" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Illustration: Mount Rainier, the Seattle skyline, the Space Needle and a ferry on the left; Mount Hood, downtown Portland and the Hawthorne Bridge in the middle; Coit Tower, the Transamerica Pyramid, painted row houses and the Golden Gate Bridge in fog on the right">'
       f'<style>{style}</style><defs>{"".join(defs)}</defs>\n' + '\n'.join(out) + '\n</svg>')
page = pathlib.Path(__file__).with_name('index.html'); s = page.read_text()
s, n = re.subn(r'<svg class="scene".*?</svg>', lambda m: svg, s, count=1, flags=re.S); assert n == 1
page.write_text(s); print(len(svg)//1024, 'KB', len(css), 'colors')

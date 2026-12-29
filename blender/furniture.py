"""Reusable objects. Everything faces -y with its back (or the wall) on y = 0, stands on z = 0 and is centred on x = 0."""
from hkit import *
from shell import boxes


def on(side, face, u, z=0):
    """Placement against a wall: which wall of the room, where its face is, and how far along it."""
    x, y, r = {'rear': (u, face, 0), 'front': (u, face, pi), 'left': (face, u, pi / 2), 'right': (face, u, -pi / 2)}[side]; return dict(x=x, y=y, z=z, rz=r)


# ---------------------------------------------------------------- windows and walls
def pole(w, m='brushed'):
    tube('curtain pole', [(-w / 2, -.09, 0), (w / 2, -.09, 0)], .013, m); [ball('finial', .031, m, s * (w / 2 + .02), -.09, 0) for s in (-1, 1)]; boxes('pole bracket', [(x - .008, x + .008, -.09, 0, -.012, .012) for x in (-w / 2 + .09, w / 2 - .09)], m)


def curtains(w, drop, m, cw=.34, waves=5, seed=1):
    pole(w)
    for s in (-1, 1):
        with at(s * (w / 2 - .08 - cw / 2), -.095, -.035, 0 if s < 0 else pi): curtain(cw, drop, m, waves, seed + s, 1.22)
        if HI: [tube('ring', arc(-.09, -.006, .024, 0, 2 * pi, 12, s * (w / 2 - .08 - cw * (k + .5) / waves), 'yz')[:-1], .0025, 'brushed', 5, closed=True) for k in range(waves)]


def roman(w, drop, m, folds=3):
    v, f = [], []; n = folds; P_ = [(0, 0)]                    # soft stacked folds, front face only plus sides
    for k in range(n): z = -drop * (k + 1) / n; o = .035 + .012 * k; P_ += [(-o * .5, z + drop / n * .55), (-o - .018, z + .02), (-o, z), (-o * .55, z + .012)]
    P_ += [(0, -drop + .012)]
    for y, z in P_: v += [(-w / 2, y - .02, z), (w / 2, y - .02, z)]
    k = len(P_); f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k - 1)]; L = [0]
    for i in range(k - 1): L.append(L[-1] + math.dist(P_[i], P_[i + 1]))
    mesh('roman blind', v, f, m, [(x * w, -L[i]) for i in range(k) for x in (0, 1)], True, sharp=60); boxes('blind head', [(-w / 2, w / 2, -.05, 0, -.03, .02)], m); boxes('blind sides', [(-w / 2, -w / 2 + .002, -.05, -.005, -drop + .02, 0), (w / 2 - .002, w / 2, -.05, -.005, -drop + .02, 0)], m)


def venetian(w, drop, h=0, m='gloss'):
    """Slatted blind; h > 0 leaves the bottom part gathered."""
    n = max(3, int(drop / lod(.042, .07))); a = .5; boxes('blind head', [(-w / 2, w / 2, -.055, -.005, -.04, 0)], m); v, f = [], []
    for k in range(n): z = -.06 - (drop - .08) * k / n; b = len(v); dy, dz = .024 * cos(a), .024 * sin(a); v += [(-w / 2 + .005, -.03 - dy, z - dz), (w / 2 - .005, -.03 - dy, z - dz), (w / 2 - .005, -.03 + dy, z + dz), (-w / 2 + .005, -.03 + dy, z + dz)]; f += [(b, b + 1, b + 2, b + 3)]
    mesh('blind slats', v, f, m); boxes('blind rail', [(-w / 2, w / 2, -.052, -.008, -drop, -drop + .025)], m); boxes('blind tapes', [(x - .015, x + .015, -.057, -.055, -drop, 0) for x in (-w * .33, w * .33)], m)


def radiator(w, h=.45, v0=.15):
    n = int(w / .034); y0, d = -.105, .012; v, f = [], []; X = []
    for i in range(n): x = -w / 2 + w * i / n; q = w / n; X += [(x, 0), (x + q * .28, -d), (x + q * .72, -d)]
    X += [(w / 2, 0)]
    for x, y in X: v += [(x, y0 + y, v0), (x, y0 + y, v0 + h)]
    mesh('radiator face', v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(X) - 1)], 'gloss'); boxes('radiator', [(-w / 2, w / 2, y0, y0 + .06, v0, v0 + h), (-w / 2 - .004, w / 2 + .004, y0 - .014, y0 + .066, v0 + h - .012, v0 + h + .006)], 'gloss', .004); boxes('radiator bracket', [(x, x + .03, y0 + .05, 0, v0 + .1, v0 + h - .1) for x in (-w * .35, w * .35)], 'gloss')
    for s in (-1, 1): x = s * (w / 2 + .035); tube('radiator pipe', [(x, y0 + .02, 0), (x, y0 + .02, v0 + .04), (s * w / 2, y0 + .02, v0 + .04)], .0075, 'chrome', 6)
    cyl('radiator valve', .017, .075, 'plastic_white', w / 2 + .035, y0 + .02, v0 + .05)


def picture(w, h, art, frame='frame_silver', fw=.055, mount=.09, ribs=0, d=.03):
    a, b = w / 2, h / 2; L = lambda i, o, y0, y1: [(-a + o, -a + i, y0, y1, -b + o, b - o), (a - i, a - o, y0, y1, -b + o, b - o), (-a + i, a - i, y0, y1, b - i, b - o), (-a + i, a - i, y0, y1, -b + o, -b + i)]
    if ribs and HI:
        for k in range(ribs): boxes('frame', L(fw * (k + 1) / ribs, fw * k / ribs, -d + .006 * k, 0), frame, .004)
    else: boxes('frame', L(fw, 0, -d, 0), frame, .004)
    if mount: quad('mount', [(-a + fw, -.012, -b + fw), (a - fw, -.012, -b + fw), (a - fw, -.012, b - fw), (-a + fw, -.012, b - fw)], 'art_white')
    q = fw + mount; quad('print', [(-a + q, -.014, -b + q), (a - q, -.014, -b + q), (a - q, -.014, b - q), (-a + q, -.014, b - q)], art); quad('back', [(a, -.002, -b), (-a, -.002, -b), (-a, -.002, b), (a, -.002, b)], 'black')


def canvas(w, h, art, d=.03): boxes('canvas', [(-w / 2, w / 2, -d, 0, -h / 2, h / 2)], 'art_white'); quad('print', [(-w / 2, -d - .001, -h / 2), (w / 2, -d - .001, -h / 2), (w / 2, -d - .001, h / 2), (-w / 2, -d - .001, h / 2)], art)


def bevel_mirror(w, h, b=.05, m='mirror', d=.022, frame=None):
    a, c = w / 2, h / 2; o = [(-a, -c), (a, -c), (a, c), (-a, c)]; i = [(-a + b, -c + b), (a - b, -c + b), (a - b, c - b), (-a + b, c - b)]; v = [(x, -d * .45, z) for x, z in o] + [(x, -d, z) for x, z in i]
    mesh('mirror', v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); boxes('mirror edge', [(-a, a, -d * .45, 0, -c, c)], frame or 'black')


def plate(kind='switch', m='brushed'):
    w = .146 if kind == 'socket' else .086; boxes('plate', [(-w / 2, w / 2, -.006, 0, -.043, .043)], m, .002)
    if kind == 'socket': boxes('socket face', [(s * .036 - .024, s * .036 + .024, -.0075, -.005, -.028, .022) for s in (-1, 1)], 'black'); boxes('rockers', [(s * .036 - .006, s * .036 + .006, -.010, -.006, .026, .038) for s in (-1, 1)], m)
    else: boxes('rockers', [(-.02, -.004, -.011, -.005, -.016, .016), (.004, .02, -.011, -.005, -.016, .016)], 'plastic_white')


def plug(): boxes('plug', [(-.022, .022, -.04, 0, -.022, .022)], 'black', .005); tube('cable', [(0, -.035, -.02), (.02, -.05, -.12), (.05, -.05, -.24), (.02, -.04, -.33)], .003, 'black', 5)


# ---------------------------------------------------------------- lights
def downlight(day=1.1, dusk=2.6): lathe('downlight ring', [(.045, 0), (.043, -.006), (.032, -.004), (.030, .0)], 'chrome', lod(24, 10)); lathe('downlight lamp', [(.0001, -.003), (.030, -.003)], 'downlight', lod(16, 8)); light('SPOT', 0, 0, -.02, day, dusk, (1, .84, .66), .03, spread=118, blend=.9)


def ball_lamp(shade='box', sm='shade', base='silver', glow=(2.2, 5.0)):
    """Table lamp of stacked silver balls."""
    pr = [(.075, 0), (.075, .025), (.06, .035), (.028, .055), (.018, .08), (.014, .11), (.02, .135), (.034, .15), (.02, .17), (.012, .185), (.018, .20), (.027, .215), (.016, .235), (.012, .255), (.02, .275), (.046, .315), (.05, .335), (.04, .36), (.014, .375), (.010, .40), (.008, .47)]; lathe('lamp base', pr, base); lathe('lamp foot', [(.078, 0), (.078, .022), (.06, .026)], 'black'); z0, z1 = .47, .71
    if shade == 'box':
        w0, w1, d0, d1 = .20, .185, .105, .095; v = [(x, y, z) for z, w, d in ((z0, w0, d0), (z1, w1, d1)) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))]; mesh('lamp shade', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], sm); mesh('shade inside', v, [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], sm)
    else: drum(.155, .13, z0, z1, sm)
    glow and shade_light(z0, z1, *glow)


def drum(r0, r1, z0, z1, m, inner=None): lathe('lamp shade', [(r0, z0), (r1, z1)], m, lod(40, 14)).data.polygons[0]; o = lathe('shade inside', [(r1 - .003, z1), (r0 - .003, z0)], inner or m, lod(40, 14)); [strip_caps(q) for q in [o]]


def strip_caps(o):
    import bmesh
    for ob in S['rec'][-2:] if S['rec'] else []:
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(ob.data); bm.free()


def shade_light(z0, z1, day, dusk, r=.05):
    light('AREA', 0, 0, z1 - .03, day * .5, dusk * .5, size=r * 1.6, aim=(0, 0, 1), spread=125); light('AREA', 0, 0, z0 + .03, day * .5, dusk * .5, size=r * 1.6, aim=(0, 0, -1), spread=125); light('POINT', 0, 0, (z0 + z1) / 2, day * .15, dusk * .15, size=.19)


def floor_lamp():
    lathe('floor lamp', [(.15, 0), (.15, .012), (.06, .022), (.03, .04), (.045, .065), (.03, .09), (.013, .11), (.011, .60), (.011, .93), (.03, .95), (.055, .98), (.09, 1.02), (.03, 1.05), (.055, 1.09), (.06, 1.115), (.03, 1.14), (.05, 1.17), (.04, 1.20), (.02, 1.22), (.01, 1.30)], 'silver'); drum(.155, .105, 1.30, 1.74, 'silver'); shade_light(1.30, 1.74, 2.6, 5.0)


def chandelier():
    r = random.Random(2); cyl('ceiling rose', .06, .03, 'chrome', 0, 0, -.03); b = Bits(); bulbs = []; n = 9
    for k in range(n):
        a = 2 * pi * k / n + r.uniform(-.1, .1); R_ = r.uniform(.24, .40); dz = r.uniform(-.17, -.09); p = [(0, 0, -.03), (R_ * .35 * cos(a - .2), R_ * .35 * sin(a - .2), -.05), (R_ * .75 * cos(a), R_ * .75 * sin(a), dz + .03), (R_ * cos(a + .08), R_ * sin(a + .08), dz)]; tube('chandelier arm', p, .0035, 'chrome', lod(6, 4)); bulbs.append(p[-1])
        for q in range(lod(7, 3)): t = r.uniform(.35, 1); x, y = R_ * t * cos(a + r.uniform(-.3, .3)), R_ * t * sin(a + r.uniform(-.3, .3)); z = -.07 - .10 * t - r.uniform(0, .06); s = r.uniform(.012, .02); i = len(b.v); b.v += [V((x, y, z + s * .8)), V((x + s * .7, y, z)), V((x, y + s * .7, z)), V((x - s * .7, y, z)), V((x, y - s * .7, z)), V((x, y, z - s * 2.2))]; b.f += [(i, i + 1, i + 2), (i, i + 2, i + 3), (i, i + 3, i + 4), (i, i + 4, i + 1), (i + 5, i + 2, i + 1), (i + 5, i + 3, i + 2), (i + 5, i + 4, i + 3), (i + 5, i + 1, i + 4)]; b.i += [0] * 8
    b.done('crystals', ['clear' if HI else 'plastic_white'])
    for x, y, z in bulbs: ball('bulb', .013, 'bulb', x, y, z + .012, 6)
    light('POINT', 0, 0, -.22, 6.5, 15, (1, .84, .64), .16)


def globes(n=5):
    cyl('ceiling rose', .06, .03, 'chrome', 0, 0, -.03); tube('drop', [(0, 0, -.03), (0, 0, -.18)], .006, 'chrome')
    for k in range(n): a = 2 * pi * k / n; tube('arm', [(0, 0, -.18), (.12 * cos(a), .12 * sin(a), -.15), (.2 * cos(a), .2 * sin(a), -.20)], .005, 'chrome', 6); ball('globe', .05, 'pleat', .2 * cos(a), .2 * sin(a), -.25)
    light('POINT', 0, 0, -.30, 5, 12, (1, .84, .64), .2)


def spider4():
    cyl('ceiling rose', .06, .035, 'bronze', 0, 0, -.035)
    for k in range(4): a = pi / 4 + k * pi / 2; tube('arm', [(0, 0, -.04), (.11 * cos(a), .11 * sin(a), -.03), (.21 * cos(a), .21 * sin(a), -.08)], .007, 'bronze', 6); lathe('bell', [(.022, -.09), (.03, -.10), (.062, -.165)], 'pleat', lod(20, 8), .22 * cos(a), .22 * sin(a))
    light('POINT', 0, 0, -.24, 5.5, 13, (1, .82, .60), .18)


def pleat_pendant():
    n = lod(90, 24); tube('flex', [(0, 0, 0), (0, 0, -.14)], .004, 'plastic_white', 6); r = .225; v = []
    for z in (-.13, -.36): v += [((r - (.006 if i % 2 else 0)) * cos(2 * pi * i / n), (r - (.006 if i % 2 else 0)) * sin(2 * pi * i / n), z) for i in range(n)]
    mesh('pleated shade', v, [(n + i, n + (i + 1) % n, (i + 1) % n, i) for i in range(n)], 'pleat'); lathe('diffuser', [(.0001, -.345), (r - .01, -.345)], 'pleat'); light('POINT', 0, 0, -.42, 5, 12, (1, .84, .64), .2); light('AREA', 0, 0, -.12, 1.5, 4, (1, .84, .64), .3, aim=(0, 0, 1))


# ---------------------------------------------------------------- living room
def console(w=1.25, d=.30, h=.777, m='espresso'):
    boxes('console', [(-w / 2, w / 2, -d, 0, h - .035, h), (-w / 2 + .02, w / 2 - .02, -d + .02, -.02, h - .13, h - .035)], m, .003); v, f = [], []
    for sx in (-1, 1):
        for y in (-d + .045, -.045):
            b = len(v); x = sx * (w / 2 - .045)
            for z, q in ((0, .013), (h - .03, .024)): v += [(x - q, y - q, z), (x + q, y - q, z), (x + q, y + q, z), (x - q, y + q, z)]
            f += [tuple(b + i for i in k) for k in FACES]
    mesh('console legs', v, f, m, bevel=.002)


def vase_silver(h=.20): lathe('vase', [(.03, 0), (.032, .012), (.018, .035), (.036, .07), (.038, .085), (.020, .12), (.011, .17), (.016, h), (.013, h), (.008, .17)], 'silver')


def posy():
    """Glass vase with white and yellow flowers and long leaves."""
    r = random.Random(4); lathe('glass vase', [(.05, 0), (.065, .02), (.055, .14), (.05, .16)], 'clear'); b = Bits(); n = lod(46, 16)
    for k in range(n): a = r.uniform(0, 2 * pi); e = r.uniform(.15, 1.45); q = r.uniform(.13, .20); p = V((cos(a) * cos(e), sin(a) * cos(e), sin(e) * .9)) * q + V((0, 0, .16)); c = 1 if (a < 2.2 and k % 3) else 0; b.flower(p, p - V((0, 0, .12)), r.uniform(.028, .045), c, 6); HI and b.flower(p, p - V((0, 0, .12)) + V((.3, .2, .1)), r.uniform(.02, .03), c, 6)
    for k in range(lod(60, 26)): a = r.uniform(0, 2 * pi); e = r.uniform(-.5, .9); d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); b.leaf(V((0, 0, .17)) + d * r.uniform(.08, .17), d + V((0, 0, r.uniform(-.7, .2))), r.uniform(.08, .16), .025, 2)
    b.done('flowers', ['petal_white', 'petal_yellow', 'leaf_dark'])


def lantern(w=.20, h=.40):
    a = w / 2; q = .0038; z0, z1 = .02, h * .62; B = [(-a, a, -a, a, 0, .012)] + [(sx * a - q, sx * a + q, sy * a - q, sy * a + q, 0, z1) for sx in (-1, 1) for sy in (-1, 1)] + [(-a, a, s * a - q, s * a + q, z1 - q, z1 + q) for s in (-1, 1)] + [(s * a - q, s * a + q, -a, a, z1 - q, z1 + q) for s in (-1, 1)]; boxes('lantern', B, 'rail'); t = .035; zt = h * .86
    for sx in (-1, 1):
        for sy in (-1, 1): tube('lantern rib', [(sx * a, sy * a, z1), (sx * t, sy * t, zt)], .0034, 'rail', 4)
    boxes('lantern cap', [(-t, t, -t, t, zt - .005, zt + .06)], 'rail', .003); tube('lantern ring', arc(0, zt + .115, .045, 0, 2 * pi, lod(20, 10), 0, 'xz')[:-1], .003, 'rail', 5, closed=True); cyl('candle', .040, .19, 'candle', 0, 0, .012, bevel=.004)


def trumpet(h=.46): lathe('trumpet vase', [(.045, .10), (.040, .11), (.030, .13), (.042, .145), (.030, .16), (.026, .22), (.030, .32), (.044, .42), (.062, h), (.058, h), (.040, .42), (.02, .30)], 'brushed'); lathe('vase foot', [(.048, 0), (.05, .02), (.046, .04), (.032, .05), (.046, .065), (.044, .10)], 'rustic')


def sofa(w=1.88, d=.86, seats=2, m='sofa', arm=.17, ah=.60, bh=.86):
    iw = w - 2 * arm; sw = iw / seats; boxes('sofa feet', [(sx * (w / 2 - .07) - .025, sx * (w / 2 - .07) + .025, y - .025, y + .025, 0, .09) for sx in (-1, 1) for y in (-d + .09, -.09)], 'beech', .004); soft('sofa base', w - .02, d - .04, .22, m, 0, -d / 2, .085, .02)
    for s in (-1, 1): soft('sofa arm', arm, d, ah - .09, m, s * (w / 2 - arm / 2), -d / 2, .09, .055, .012)
    soft('sofa back', w - .10, .20, bh - .12, m, 0, -.11, .09, .06, .015)
    for k in range(seats):
        x = -iw / 2 + sw * (k + .5); soft('seat cushion', sw - .008, d - .27, .17, m, x, -d / 2 - .09, .29, .05, .028, .004)
        with at(x, -.215, .43, 0, -.20): soft('back cushion', sw - .01, .19, bh - .43 + .02, m, 0, 0, 0, .075, .03, .02)


def woven_chair(w=.95, d=.83):
    boxes('chair feet', [(sx * (w / 2 - .05) - .018, sx * (w / 2 - .05) + .018, y - .018, y + .018, 0, .10) for sx in (-1, 1) for y in (-d + .05, -.05)], 'champagne', .003); a = .13
    boxes('woven shell', [(-w / 2, -w / 2 + .03, -d, 0, .10, .60), (w / 2 - .03, w / 2, -d, 0, .10, .60), (-w / 2 + .03, w / 2 - .03, -.03, 0, .10, .60), (-w / 2 + .03, w / 2 - .03, -d, -d + .03, .10, .28), (-w / 2, w / 2, -d, 0, .09, .12)], 'wicker', .006)
    for s in (-1, 1): soft('chair arm pad', a, d - .02, .36, 'taupe', s * (w / 2 - .03 - a / 2), -d / 2, .27, .045, .01)
    iw = w - .06 - 2 * a; soft('chair seat', iw - .01, d - .14, .20, 'taupe', 0, -d / 2 - .04, .26, .05, .03)
    with at(0, -.13, .42, 0, -.14): soft('chair back', iw - .01, .17, .43, 'taupe', 0, 0, 0, .07, .03, .015)


def coffee_table(): boxes('coffee table', [(-.51, .51, -.225, .225, .31, .39)], 'espresso', .003); boxes('coffee table base', [(-.43, .43, -.16, .16, 0, .31)], 'espresso', .003)
def bowl(r=.17): lathe('silver bowl', [(.045, 0), (.05, .008), (r * .6, .025), (r * .9, .06), (r, .095), (r - .006, .095), (r * .86, .062), (r * .55, .033), (.0001, .022)], 'leaf_silver')


def side_table(w=.41, d=.41, h=.50):
    boxes('side table', [(-w / 2, w / 2, -d, 0, h - .02, h - .004), (-w / 2, w / 2, -d, 0, .14, .155)], 'black_gloss'); q = .012; boxes('side table frame', [(sx * (w / 2 - q) - q, sx * (w / 2 - q) + q, y - q, y + q, 0, h) for sx in (-1, 1) for y in (-d + q, -q)] + [(-w / 2, w / 2, y - q, y + q, h - .022, h) for y in (-d + q, -q)] + [(sx * (w / 2 - q) - q, sx * (w / 2 - q) + q, -d, 0, h - .022, h) for sx in (-1, 1)], 'chrome', .002)


def cloche(): lathe('cloche stand', [(.045, 0), (.05, .01), (.016, .02), (.016, .04), (.10, .052), (.10, .058)], 'silver'); lathe('cloche', [(.078, .058), (.080, .16), (.066, .215), (.03, .25), (.0001, .258)], 'clear'); ball('cloche knob', .014, 'clear', 0, 0, .27); cyl('candle', .034, .12, 'silver', 0, 0, .058)


def lounge_cushion(m, s=.45, pipe='black', chop=.05, seed=0): pillow(s, s, .15, m, pipe, chop, seed)


# ---------------------------------------------------------------- kitchen
def bar(x0, x1, y, z, m='chrome'): tube('unit handle', [(x0, y, z), (x0 + .012, y - .028, z), (x1 - .012, y - .028, z), (x1, y, z)], .006, m, lod(8, 5))
def vbar(x, y, z0, z1, m='chrome'): tube('unit handle', [(x, y, z0), (x, y - .028, z0 + .012), (x, y - .028, z1 - .012), (x, y, z1)], .006, m, lod(8, 5))


def base_unit(w, drawer=True, hinge=1, m='cream', d=.58, h=.87, doors=1):
    boxes('unit body', [(-w / 2, w / 2, -d, 0, .15, h)], m); boxes('plinth', [(-w / 2, w / 2, -d + .05, -d + .07, 0, .15)], m); g = .002; z = h - .165 if drawer else h - .008; F_ = [(-w / 2 + g + (w / doors) * k, -w / 2 + (w / doors) * (k + 1) - g, -d - .02, -d, .155, z - .004) for k in range(doors)]
    if drawer: F_.append((-w / 2 + g, w / 2 - g, -d - .02, -d, z, h - .008)); bar(-.08, .08, -d - .02, h - .07)
    boxes('unit doors', F_, m, .002); vbar(hinge * (w / 2 - .05), -d - .02, z - .20, z - .04); doors == 2 and vbar(-hinge * (w / 2 - .05), -d - .02, z - .20, z - .04)


def wall_unit(w, h=.72, d=.30, doors=2, m='cream'):
    boxes('wall unit', [(-w / 2, w / 2, -d, 0, 0, h)], m); q = w / doors; boxes('wall unit doors', [(-w / 2 + q * k + .002, -w / 2 + q * (k + 1) - .002, -d - .02, -d, .002, h - .002) for k in range(doors)], m, .002); boxes('pelmet', [(-w / 2, w / 2, -d - .02, -d, -.035, 0)], m); [vbar(-w / 2 + q * k + (q - .05 if k % 2 == 0 else .05), -d - .02, .05, .21) for k in range(doors)]; light('AREA', 0, -d / 2, -.012, .35, .9, (1, .86, .68), .3, sy=.02, shape='RECTANGLE')


def tall_unit(w=.60, h=2.17, m='cream'): boxes('tall unit', [(-w / 2, w / 2, -.58, 0, .15, h)], m); boxes('plinth', [(-w / 2, w / 2, -.53, -.51, 0, .15)], m); boxes('tall doors', [(-w / 2 + .002, w / 2 - .002, -.60, -.58, .155, 1.05), (-w / 2 + .002, w / 2 - .002, -.60, -.58, 1.055, h - .002)], m, .002); vbar(w / 2 - .05, -.60, .82, 1.0); vbar(w / 2 - .05, -.60, 1.10, 1.28)


def oven(): boxes('oven', [(-.297, .297, -.60, -.02, .155, .862)], 'black_gloss', .003); boxes('oven panel', [(-.297, .297, -.606, -.60, .76, .862)], 'steel', .002); boxes('oven window', [(-.24, .24, -.606, -.60, .30, .66)], 'hob'); boxes('plinth', [(-.3, .3, -.53, -.51, 0, .15)], 'cream'); bar(-.24, .24, -.606, .72, 'steel'); [cyl('oven knob', .018, .018, 'black', x, 0, 0) for x in ()]


def hob():
    boxes('hob', [(-.29, .29, -.51, 0, 0, .006)], 'hob', .002)
    for x, y, r in ((-.14, -.36, .09), (.14, -.36, .075), (-.14, -.14, .075), (.14, -.14, .09)): lathe('hob ring', [(r - .003, .0066), (r, .0066)], 'slate_grey', lod(36, 14), x, y).data
    for k in range(4): cyl('hob knob', .017, .022, 'chrome', .245, -.10 - k * .055, .006, lod(16, 8))


def hood():
    v = [(-.30, -.48, 0), (.30, -.48, 0), (.30, 0, 0), (-.30, 0, 0), (-.30, -.48, .05), (.30, -.48, .05), (.30, 0, .05), (-.30, 0, .05), (-.11, -.25, .27), (.11, -.25, .27), (.11, 0, .27), (-.11, 0, .27)]
    mesh('cooker hood', v, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (7, 4, 8, 11)], 'steel', bevel=.004); boxes('hood chimney', [(-.11, .11, -.25, 0, .27, .82)], 'steel', .002); light('AREA', 0, -.24, -.01, .5, 1.3, (1, .84, .64), .3, sy=.05, shape='RECTANGLE')


def sink():
    """1.5 bowls and drainer, set in a hole x -.47..+.47, y -.52..-.10 of the worktop."""
    rim = [(-.48, .48, -.53, -.09)]; B = [(-.45, -.05, -.50, -.13, .17), (-.02, .14, -.47, -.16, .12)]; f = lambda a, b, c, d, dep: [(a, b, c, c + .004, -dep, 0), (a, b, d - .004, d, -dep, 0), (a, a + .004, c, d, -dep, 0), (b - .004, b, c, d, -dep, 0), (a, b, c, d, -dep - .004, -dep)]
    boxes('sink bowls', [q for b in B for q in f(*b)], 'steel'); boxes('sink top', [(-.48, .48, -.53, -.50, 0, .004), (-.48, .48, -.13, -.09, 0, .004), (-.48, -.45, -.50, -.13, 0, .004), (-.05, -.02, -.50, -.13, 0, .004), (.14, .48, -.50, -.13, 0, .004), (-.02, .14, -.50, -.47, 0, .004), (-.02, .14, -.16, -.13, 0, .004)], 'steel', .001); boxes('drainer ribs', [(.18 + .035 * k, .185 + .035 * k, -.46, -.17, .004, .007) for k in range(8)], 'steel')
    cyl('tap base', .022, .05, 'chrome', -.03, -.11, .004); tube('tap', [(-.03, -.11, .05), (-.03, -.11, .16), (-.03, -.14, .20), (-.03, -.24, .205), (-.03, -.27, .19)], .011, 'chrome'); tube('tap lever', [(-.03, -.11, .06), (.04, -.12, .09)], .006, 'chrome')


def chrome_lantern(h=.34): a = .055; boxes('chrome lantern', [(-a, a, -a, a, 0, .012), (-a, a, -a, a, h - .07, h - .055)] + [(sx * a - .004, sx * a + .004, sy * a - .004, sy * a + .004, 0, h - .06) for sx in (-1, 1) for sy in (-1, 1)], 'chrome', .001); lathe('lantern top', [(.05, h - .055), (.03, h - .03), (.012, h - .02)], 'chrome'); tube('lantern ring', arc(0, h + .005, .03, 0, 2 * pi, lod(16, 8), 0, 'xz')[:-1], .003, 'chrome', 5, closed=True); cyl('candle', .028, .11, 'candle', 0, 0, .012)
def tagine(): lathe('tagine', [(.09, 0), (.15, .02), (.165, .045), (.165, .06), (.15, .065), (.10, .12), (.045, .21), (.03, .24), (.045, .26), (.045, .275), (.0001, .285)], 'ceramic')
def jar(fill='pasta', h=.22): lathe('jar', [(.042, 0), (.046, .01), (.046, h - .04), (.04, h - .02)], 'clear'); cyl('jar fill', .041, h - .06, fill, 0, 0, .006); cyl('jar lid', .045, .025, 'steel', 0, 0, h - .02, bevel=.004)


def fruit_basket(m='lemon', n=12):
    r = random.Random(6); [tube('wire basket', [(q * cos(t), q * sin(t), z) for t in (2 * pi * k / lod(28, 12) for k in range(lod(28, 12)))], .0025, 'bronze', 4, closed=True) for q, z in ((.07, .004), (.10, .04), (.125, .085), (.14, .13))]; [tube('wire', [(.07 * cos(a), .07 * sin(a), .004), (.125 * cos(a), .125 * sin(a), .085), (.14 * cos(a), .14 * sin(a), .13)], .002, 'bronze', 4) for a in (2 * pi * k / lod(16, 8) for k in range(lod(16, 8)))]
    for k in range(n): a = k * 2.4; q = .075 * math.sqrt((k % 7) / 7); ball('fruit', .036, m if k % 3 else 'orange', q * cos(a), q * sin(a), .045 + .05 * (k // 5), 8, 1.1)


def bottle(m='petal_pale', h=.30): lathe('bottle', [(.034, 0), (.036, .01), (.036, h * .58), (.014, h * .74), (.013, h * .95), (.016, h * .96), (.016, h)], m); cyl('label', .0368, .09, 'petal_yellow', 0, 0, .05)
def tumbler(h=.09, r=.034): lathe('glass', [(r * .8, 0), (r, h), (r - .003, h), (r * .8 - .003, .006), (.0001, .006)], 'clear', lod(20, 10))
def kettle(): lathe('kettle', [(.075, 0), (.08, .01), (.08, .02), (.072, .17), (.06, .205), (.02, .215), (.02, .225), (.0001, .23)], 'black_gloss'); tube('kettle handle', [(.06, 0, .19), (.12, 0, .18), (.125, 0, .08), (.078, 0, .04)], .011, 'black_gloss')
def boards(): boxes('chopping board', [(-.15, .05, -.02, 0, 0, .33), (-.075, -.025, -.02, 0, .33, .42)], 'marble', .004); boxes('chopping board', [(.02, .13, -.04, -.022, 0, .28)], 'black', .004)
def herbs():
    lathe('pot', [(.04, 0), (.055, .09), (.05, .09), (.045, .07)], 'ceramic', lod(20, 10)); r = random.Random(8); b = Bits()
    for k in range(lod(60, 24)): a = r.uniform(0, 6.28); e = r.uniform(.2, 1.5); d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); b.leaf(V((0, 0, .08)) + d * r.uniform(.03, .16), d, .06, .04, 0)
    b.done('herbs', ['leaf'])


def cookbook():
    for s in (-1, 1):
        with at(0, 0, .02, 0, -.35, s * .10): boxes('cookbook', [(min(0, s * .16), max(0, s * .16), -.02, 0, 0, .24)], 'art_white', .002); quad('page', [(min(.01 * s, s * .15), -.021, .015), (max(.01 * s, s * .15), -.021, .015), (max(.01 * s, s * .15), -.021, .225), (min(.01 * s, s * .15), -.021, .225)], 'orange' if s > 0 else 'art_white')
    boxes('book stand', [(-.14, .14, -.05, .08, 0, .012)], 'steel', .002)


def wine_stand(): cyl('stand foot', .07, .015, 'steel'); tube('corkscrew stand', [(0, 0, .015), (0, 0, .34), (0, -.05, .37), (0, -.09, .33)], .009, 'steel'); tube('lever', [(-.05, -.05, .2), (0, 0, .30), (.06, .02, .36)], .008, 'steel')


def dining_table(w=.85, l=1.5, h=.75): boxes('dining table', [(-w / 2, w / 2, -l / 2, l / 2, h - .04, h)], 'black_gloss', .003); q = .035; boxes('table legs', [(sx * (w / 2 - q) - q, sx * (w / 2 - q) + q, sy * (l / 2 - q) - q, sy * (l / 2 - q) + q, 0, h - .04) for sx in (-1, 1) for sy in (-1, 1)] + [(-w / 2 + .07, w / 2 - .07, sy * (l / 2 - .05) - .012, sy * (l / 2 - .05) + .012, h - .11, h - .04) for sy in (-1, 1)] + [(sx * (w / 2 - .05) - .012, sx * (w / 2 - .05) + .012, -l / 2 + .07, l / 2 - .07, h - .11, h - .04) for sx in (-1, 1)], 'black_gloss', .003)


def dining_chair():
    """Faces -y, seat centre on the origin."""
    m = 'beech'; boxes('chair seat', [(-.21, .21, -.20, .20, .43, .455)], m, .006); boxes('chair legs', [(-.205, -.17, -.20, -.165, 0, .43), (.17, .205, -.20, -.165, 0, .43)] + [(-.19, .19, -.19, -.17, .36, .42), (-.19, .19, .17, .19, .36, .42), (-.195, -.175, -.18, .18, .36, .42), (.175, .195, -.18, .18, .36, .42), (-.19, -.18, -.17, .17, .18, .20), (.18, .19, -.17, .17, .18, .20)], m, .003)
    for s in (-1, 1): tube('chair post', [(s * .188, .19, 0), (s * .188, .185, .45), (s * .188, .23, .88)], .016, m, lod(8, 5))
    for z, y in ((.60, .20), (.72, .21), (.84, .225)): n = lod(8, 3); v = [(-.19 + .38 * i / n, y + .035 * sin(pi * i / n) + dy, z + dz) for i in range(n + 1) for dy, dz in ((-.008, -.03), (-.008, .03), (.008, .03), (.008, -.03))]; mesh('chair slat', v, [(4 * i + a, 4 * i + 4 + a, 4 * i + 4 + (a + 1) % 4, 4 * i + (a + 1) % 4) for i in range(n) for a in range(4)], m, bevel=.003)


def setting():
    """Place setting, diner sits at -y."""
    quad('place mat', [(-.21, -.15, .002), (.21, -.15, .002), (.21, .15, .002), (-.21, .15, .002)], 'placemat'); [lathe('plate', [(r * .55, z), (r * .62, z + .004), (r, z + .016), (r - .002, z + .018), (r * .6, z + .008), (.0001, z + .007)], 'ceramic', lod(40, 16)) for r, z in ((.135, .003), (.105, .014))]
    with at(0, 0, .036, .5): soft('napkin', .20, .06, .022, 'charcoal', 0, 0, 0, .01, .004); lathe('napkin ring', [(.022, -.012), (.024, 0), (.022, .012)], 'silver', lod(16, 8), 0, 0, .012)
    b = Bits(); [b.leaf((.0, .01, .062), (cos(a), sin(a) * .8, .25), .055, .03, 0) for a in (.3, 1.4, 2.5, 3.6, 4.7, 5.6)]; b.done('sprig', ['leaf']); boxes('cutlery', [(-.172, -.162, -.10, .06, .004, .007), (-.180, -.154, .055, .10, .004, .007), (.162, .174, -.10, .10, .004, .007), (.186, .194, -.10, .04, .004, .007), (.180, .200, .04, .085, .004, .007)], 'chrome', .001); put(tumbler, .12, .036, x=.19, y=.17)


def big_flowers():
    r = random.Random(11); lathe('large glass vase', [(.075, 0), (.10, .03), (.105, .09), (.08, .17), (.065, .22), (.075, .245)], 'clear'); b = Bits(); N_ = lod(22, 11)
    for k in range(N_):
        a = 2 * pi * k / N_ + r.uniform(-.2, .2); q = r.uniform(.14, .56); h = .74 - q * .62 + r.uniform(-.05, .08); p = lambda t: V((q * cos(a) * t ** 1.4, q * sin(a) * t ** 1.4, .05 + h * t)); pts = [p(t / 6) for t in range(7)]; b.stem(pts, .0025, 3); n = lod(24, 9)
        for i in range(n): t = .42 + .58 * i / n; s = (.034 if t < .85 else .022) * r.uniform(.8, 1.15) * lod(1, 1.5); j = r.uniform(0, 6.28); d = V((cos(j), sin(j), r.uniform(-.2, .6))); b.flower(p(t) + d * .028, d, s, 1 if k % 3 == 0 else 2 if k % 3 == 1 and i % 2 else 0, 5)
        for i in range(lod(5, 2)): t = r.uniform(.2, .45); j = r.uniform(0, 6.28); b.leaf(p(t), (cos(j), sin(j), .3), .09, .035, 3)
    b.done('table flowers', ['petal_yellow', 'petal_white', 'petal_pale', 'leaf_dark'])


def wall_clock(R_=.57):
    m = 'gloss'; n = lod(72, 32); ring = lambda a, b, y0, y1: (lambda P_: mesh('clock ring', [(x, y, z) for r, y in ((a, y0), (b, y0), (b, y1), (a, y1)) for x, z in ((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n))], [(k * n + i, ((k + 1) % 4) * n + i, ((k + 1) % 4) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(4) for i in range(n)], m, smooth=True, sharp=30))(0); ring(R_ - .035, R_, -.03, -.005); ring(R_ * .60 - .022, R_ * .60, -.03, -.005); r0, r1 = R_ * .62, R_ - .045
    ROM = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']; v, f = [], []
    def stroke(a, u0, w0, u1, w1, t=.013):                       # u: radius, w: sideways, in the numeral's own frame
        d = V((u1 - u0, w1 - w0)); L_ = d.length; d /= L_; s = V((-d.y, d.x)) * t; b = len(v); c = [(u0 + s.x, w0 + s.y), (u1 + s.x, w1 + s.y), (u1 - s.x, w1 - s.y), (u0 - s.x, w0 - s.y)]
        for y in (-.026, -.010): v.extend([(u * sin(a) + w * cos(a), y, u * cos(a) - w * sin(a)) for u, w in c])
        f.extend([tuple(b + i for i in q) for q in FACES])
    for k, t in enumerate(ROM):
        a = 2 * pi * k / 12; W_ = {'I': .034, 'V': .085, 'X': .085}; tot = sum(W_[c] for c in t); x = -tot / 2
        for c in t:
            w = W_[c]; m0, m1 = x + .013, x + w - .013
            if c == 'I': stroke(a, r0, x + w / 2, r1, x + w / 2)
            elif c == 'V': stroke(a, r1, m0, r0, x + w / 2, .010); stroke(a, r1, m1, r0, x + w / 2, .010)
            else: stroke(a, r0, m0, r1, m1, .010); stroke(a, r0, m1, r1, m0, .010)
            x += w
    mesh('numerals', v, f, m); v2, f2 = v, f; v, f = [], []; b = len(v)
    def hand(a, l, t): vs = [(p[0] * cos(a) + p[1] * sin(a), y, -p[0] * sin(a) + p[1] * cos(a)) for y in (-.042, -.036) for p in ((-t, -.07), (t, -.07), (t * .5, l), (-t * .5, l))]; mesh('clock hand', vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'black' if False else 'slate_grey')
    hand(rad(305), .25, .012); hand(rad(48), .36, .009); 
    with at(0, -.02, 0, 0, pi / 2): cyl('clock hub', .035, .02, 'gloss'); 


def patterned_vase(h=.24): lathe('patterned vase', [(.05, 0), (.085, .05), (.10, .11), (.085, .165), (.04, .20), (.035, .215), (.05, h), (.044, h), (.03, .215)], 'vase_pattern')


# ---------------------------------------------------------------- bathrooms
def toilet():
    m = 'ceramic'; soft('cistern', .37, .17, .35, m, 0, -.09, .42, .035, .0); soft('cistern lid', .39, .19, .035, m, 0, -.095, .765, .014, .004); lathe('flush', [(.022, 0), (.022, .004), (.0001, .005)], 'chrome', lod(16, 8), 0, -.095, .803)
    loft('toilet pan', [(0, 0, -.31, .105, .22, 2.6), (.05, 0, -.31, .10, .21, 2.6), (.20, 0, -.33, .10, .19, 2.4), (.30, 0, -.38, .15, .235, 2.3), (.38, 0, -.41, .178, .255, 2.3), (.40, 0, -.41, .180, .257, 2.3)], m); loft('toilet seat', [(.40, 0, -.41, .184, .262, 2.35), (.415, 0, -.41, .187, .265, 2.35), (.438, 0, -.41, .183, .260, 2.35), (.446, 0, -.41, .165, .24, 2.35)], m); boxes('pan back', [(-.11, .11, -.22, -.005, .20, .42)], m, .02)


def basin(w=.53, d=.43):
    m = 'ceramic'; y = -d / 2; a, b = w / 2, d / 2; loft('basin', [(.70, 0, y + .05, .11, .10, 2.4), (.74, 0, y + .03, a * .72, b * .72, 2.6), (.80, 0, y, a * .97, b * .96, 3.4), (.835, 0, y, a, b, 4), (.852, 0, y, a, b, 4), (.857, 0, y, a - .008, b - .008, 4), (.856, 0, y - .03, a - .045, b - .075, 3.2), (.83, 0, y - .03, a - .06, b - .09, 3.0), (.75, 0, y - .03, a * .62, b * .5, 2.4), (.725, 0, y - .03, .05, .04, 2)], m, cap0=False)
    loft('pedestal', [(0, 0, -.16, .095, .10, 3), (.03, 0, -.16, .09, .095, 3), (.35, 0, -.155, .075, .08, 3), (.72, 0, -.16, .10, .10, 3)], m); lathe('waste', [(.022, .726), (.0001, .728)], 'chrome', lod(14, 8), 0, y - .03)
    for s in (-1, 1): cyl('tap', .017, .045, 'chrome', s * .10, -.055, .855, lod(16, 8)); tube('tap spout', [(s * .10, -.055, .885), (s * .10, -.09, .893), (s * .10, -.135, .880)], .010, 'chrome', lod(8, 5)); cyl('tap head', .021, .028, 'chrome', s * .10, -.055, .905, lod(16, 8), bevel=.004)


def bath(w=.70, l=1.70, h=.54):
    """Long side along x, tap end at +x, panel on the -y side."""
    m = 'acrylic'; y = -w / 2; loft('bath', [(h - .04, 0, y, l / 2, w / 2, 24), (h - .005, 0, y, l / 2, w / 2, 24), (h, 0, y, l / 2 - .006, w / 2 - .006, 20), (h, 0, y, l / 2 - .055, w / 2 - .055, 7), (h - .02, 0, y, l / 2 - .07, w / 2 - .065, 6), (.22, .02, y, l / 2 - .15, w / 2 - .11, 5), (.15, .03, y, l / 2 - .21, w / 2 - .15, 4), (.145, .03, y, .1, .05, 3)], m, lod(72, 32), cap0=False); boxes('bath panel', [(-l / 2, l / 2, -w + .02, -w + .035, 0, h - .03)], 'gloss', .003)
    for s in (-1, 1): cyl('bath tap', .02, .07, 'chrome', l / 2 - .035, y + s * .09, h); tube('bath spout', [(l / 2 - .035, y + s * .09, h + .05), (l / 2 - .10, y + s * .05, h + .06), (l / 2 - .13, y + s * .02, h + .04)], .012, 'chrome')
    tube('shower hose', [(l / 2 - .03, y, h + .08), (l / 2 - .20, y + .12, h + .02), (l / 2 - .30, y + .05, h - .08), (l / 2 - .12, y - .08, h + .02), (l / 2 - .03, y - .05, h + .30)], .006, 'chrome')


def towel_rail(w=.50, h=.95, towels=('towel_yellow', 'towel_grey')):
    [tube('towel rail', [(s * w / 2, -.05, 0), (s * w / 2, -.05, h)], .015, 'chrome') for s in (-1, 1)]; Z = [.03 + (h - .06) * k / 13 for k in range(14) if k not in (4, 9)]
    for z in Z: tube('towel bar', [(-w / 2, -.05, z), (-w / 4, -.085, z), (w / 4, -.085, z), (w / 2, -.05, z)], .009, 'chrome', lod(8, 5))
    boxes('rail fixings', [(s * w / 2 - .01, s * w / 2 + .01, -.05, 0, z, z + .02) for s in (-1, 1) for z in (.08, h - .1)], 'chrome')
    for i, t in enumerate(towels):
        with at(-.06 + .10 * i, -.095 - .012 * i, h * (.80 - .32 * i)): towel(.30, .30, t)


def towel(w, drop, m, back=.18):
    """Folded over a rail at the origin."""
    n = lod(16, 5); v, uv = [], []; prof = [(.018, -back * k / 5) for k in range(5, 0, -1)] + [(.016 * cos(a), .016 * sin(a)) for a in (pi * k / 5 for k in range(6))] + [(-.018, -drop * k / 7) for k in range(1, 8)]; L_ = 0
    for j, (y, z) in enumerate(prof):
        L_ += math.dist(prof[j - 1], (y, z)) if j else 0
        for i in range(n + 1): u = i / n; v.append(((u - .5) * w, y + (.006 * sin(u * 9 + 1) * min(1, abs(z) / .1)), z)); uv.append((u * w, L_))
    k = n + 1; o = mesh('towel', v, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(prof) - 1) for i in range(n)], m, uv, True)
    if HI: s = o.modifiers.new('Solid', 'SOLIDIFY'); s.thickness = .010


def towel_stack(ms=('towel_yellow', 'towel_grey', 'herringbone')): [soft('folded towel', .27 - .02 * k, .21 - .01 * k, .035, m, .01 * (k % 2), 0, .034 * k, .015, .006, .004, seed=k) for k, m in enumerate(ms)]; soft('soap', .07, .045, .025, 'petal_yellow', .01, 0, .034 * len(ms) + .004, .008)
def pump(m='soap', h=.15): lathe('soap bottle', [(.026, 0), (.028, .006), (.028, h * .72), (.012, h * .82), (.012, h * .9)], m, lod(20, 10)); tube('pump', [(0, 0, h * .9), (0, 0, h * 1.06), (0, -.03, h * 1.06)], .005, 'chrome', 6)


def shower_set():
    tube('riser rail', [(0, -.045, 1.0), (0, -.045, 1.85)], .010, 'chrome'); boxes('shower valve', [(-.13, .13, -.06, 0, .98, 1.03)], 'chrome', .008); tube('shower arm', [(0, -.045, 1.80), (0, -.12, 1.84)], .010, 'chrome')
    with at(0, -.15, 1.83, 0, -.5): cyl('shower head', .05, .02, 'chrome')
    tube('shower hose', [(.06, -.05, 1.0), (.14, -.10, .75), (.16, -.09, 1.2), (.03, -.11, 1.78)], .007, 'chrome')


def twist(h=.42): boxes('sculpture foot', [(-.045, .045, -.03, .03, 0, .06)], 'rustic', .004); [tube('sculpture', [(s * .008, 0, .05), (s * .035, 0, .12), (s * .02, 0, .22), (-s * .02, 0, .30), (-s * (.05 if s > 0 else .02), 0, .36 if s > 0 else h)], .009, 'silver') for s in (-1, 1)]
def ribbed_holder(h=.12): n = 24; lathe('candle holder', [(.045, 0), (.048, .006), (.048, h), (.044, h), (.044, .01), (.0001, .01)], 'silver'); [boxes('ribs', [(.046, .054, -.003, .003, .005, h - .005)], 'gloss') for _ in ()]


# ---------------------------------------------------------------- bedrooms
def headboard_plain(w, h, m, d=.09): soft('headboard', w, d, h, m, 0, -d / 2, 0, .035, .01, .006)


def headboard_button(w, h, m, rows=4, cols=8, z0=.35, d=.13):
    nx, nz = cols * lod(10, 4), rows * lod(8, 3); v, uv, B = [], [], [((c + (.5 if r % 2 else 0)) * w / cols - w / 2, z0 + (r + .5) * (h - z0) / rows) for r in range(rows) for c in range(cols + (0 if r % 2 else 1))]; q = .30 * w / cols
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, z = -w / 2 + w * i / nx, z0 + (h - z0) * j / nz; D_ = sorted(math.hypot(x - a, (z - b)) for a, b in B)[:2]; k = 1 - math.exp(-(D_[0] / q) ** 1.5) ; k2 = min(1, (D_[1] - D_[0]) / (w / cols) * 1.2); e = min(1, min(w / 2 - abs(x), h - z, z - z0 + .03) / .03) ** .5; v.append((x, -d * e * (.45 + .55 * k * (.72 + .28 * k2)) , z)); uv.append((x, z))
    n = nx + 1; mesh('buttoned headboard', v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)], m, uv, True); boxes('headboard back', [(-w / 2, w / 2, -.02, 0, 0, h)], m); [ball('button', .013, m, a, -d * .47, b, 5) for a, b in B if abs(a) < w / 2 - .02 and HI]


def divan(w, l, h=.32, mt=.24, m='sofa'): boxes('divan', [(-w / 2, w / 2, -l, -.02, .04, h)], m, .015); soft('mattress', w, l, mt, 'white', 0, -l / 2 - .01, h, .06, .01)


def bed_pillow(m='white', w=.70, h=.46, t=.17, seed=0, pipe=None): pillow(w, h, t, m, pipe, 0, seed)


def crystal_lamp(shade='shade_black', glow=(1.6, 3.8), h0=.36, h1=.58): lathe('lamp base', [(.07, 0), (.07, .015), (.03, .03), (.02, .05), (.045, .10), (.05, .15), (.03, .20), (.045, .24), (.03, .28), (.01, .30), (.008, .37)], 'silver', lod(12, 8), sharp=20); drum(.16, .145, h0, h1, shade, 'gold' if shade == 'shade_black' else None); shade_light(h0, h1, *glow)
def slim_lamp(shade='shade_plum', glow=(1.5, 3.6)): lathe('lamp base', [(.065, 0), (.065, .012), (.02, .025), (.012, .05), (.026, .09), (.03, .13), (.015, .19), (.008, .24), (.007, .46)], 'bronze'); drum(.14, .115, .44, .66, shade); shade_light(.44, .66, *glow)
def tripod_lamp(glow=(1.5, 3.4)): [tube('lamp leg', [(.11 * cos(a), .11 * sin(a), 0), (.012 * cos(a), .012 * sin(a), .33)], .009, 'beech', lod(8, 5)) for a in (.5, 2.6, 4.7)]; drum(.135, .11, .33, .57, 'shade_white'); shade_light(.33, .57, *glow)
def bedside(w=.45, d=.38, h=.55): boxes('bedside table', [(-w / 2, w / 2, -d, 0, .10, h)], 'espresso', .004); boxes('bedside drawers', [(-w / 2 + .01, w / 2 - .01, -d - .012, -d, .11 + k * .22, .32 + k * .21) for k in (0, 1)], 'espresso', .003); boxes('feet', [(sx * (w / 2 - .03) - .015, sx * (w / 2 - .03) + .015, y - .015, y + .015, 0, .1) for sx in (-1, 1) for y in (-d + .03, -.03)], 'espresso'); [ball('knob', .012, 'silver', 0, -d - .022, z, 6) for z in (.215, .43)]
def tub_table(): [cyl('drum drawer', .165, .185, 'plastic_white', 0, -.17, .01 + .19 * k, bevel=.006) for k in range(3)]; [boxes('finger hole', [(-.022, .022, -.337, -.33, .10 + .19 * k - .012, .10 + .19 * k + .012)], 'black', .005) for k in range(3)]
def industrial(): w, d, h = .55, .40, .56; boxes('bedside frame', [(sx * (w / 2 - .02) - .02, sx * (w / 2 - .02) + .02, y - .02, y + .02, 0, h - .03) for sx in (-1, 1) for y in (-d + .02, -.02)] + [(-w / 2, w / 2, -d, 0, .17, .20), (-w / 2, -w / 2 + .02, -d, 0, .2, h - .03), (w / 2 - .02, w / 2, -d, 0, .2, h - .03)], 'black', .003); boxes('bedside drawers', [(-w / 2 + .045, w / 2 - .045, -d - .005, -d + .3, .205 + k * .162, .36 + k * .162) for k in (0, 1)], 'rustic', .003); boxes('bedside top', [(-w / 2, w / 2, -d - .01, 0, h - .03, h)], 'rustic', .004); [ball('knob', .016, 'pale_wood', 0, -d - .02, .28 + k * .162, 6) for k in (0, 1)]


def fretwork_desk(w=1.20, d=.36, h=.76):
    m = 'champagne'; q = .035; boxes('desk', [(-w / 2, w / 2, -d, 0, h - .04, h)] + [(sx * (w / 2 - q / 2) - q / 2, sx * (w / 2 - q / 2) + q / 2, y, y + q, 0, h - .04) for sx in (-1, 1) for y in (-d, -q)] + [(sx * (w / 2 - q / 2) - q / 2, sx * (w / 2 - q / 2) + q / 2, -d, 0, .0, .03) for sx in (-1, 1)] + [(-w / 2, w / 2, -q, 0, .0, .03)], m, .003); quad('desk glass', [(-w / 2 + .02, -d + .02, h + .002), (w / 2 - .02, -d + .02, h + .002), (w / 2 - .02, -.02, h + .002), (-w / 2 + .02, -.02, h + .002)], 'mirror')
    ring = lambda cx, cz, r, pl: tube('fretwork', [((cx + (r + .02 * cos(4 * t)) * cos(t), pl[1], cz + (r + .02 * cos(4 * t)) * sin(t)) if pl[0] == 'b' else (pl[1], cx + (r + .02 * cos(4 * t)) * cos(t), cz + (r + .02 * cos(4 * t)) * sin(t))) for t in (2 * pi * k / lod(28, 10) for k in range(lod(28, 10)))], .008, m, lod(6, 3), closed=True)
    for i in range(6):
        for j in range(3): ring(-w / 2 + .14 + i * .184, .15 + j * .23, .10, ('b', -.018))
    for sx in (-1, 1):
        for j in range(3): ring(-d / 2, .15 + j * .23, .115, ('s', sx * (w / 2 - .018)))


def button_chair():
    m = 'chair_dark'; [tube('chair leg', [(x, y, .02 * 0), (x * .86, y * .9, .33)], [.012, .020], 'beech', lod(8, 5)) for x, y in ((-.22, -.24), (.22, -.24), (-.21, .24), (.21, .24))]; soft('chair seat', .52, .52, .13, m, 0, -.02, .32, .05, .03, .01); n, k = lod(22, 9), lod(14, 6); v = []
    for s in (0, 1):
        for j in range(k + 1):
            for i in range(n + 1): t = i / n; z = j / k; a = rad(200 + 140 * t); r = .27; w = 1 - .10 * z + .04 * sin(pi * z); top = .97 - .16 * abs(2 * t - 1) ** 3; q = r + (.035 if s else -.03) * (1 if 0 < z < 1 and 0 < t < 1 else .25); v.append((-q * cos(a) * w, .02 - q * sin(a) * .85 + .10 * z ** 1.5, .36 + (top - .36) * z))
    u = n + 1; M_ = u * (k + 1); f = [(j * u + i, j * u + i + 1, (j + 1) * u + i + 1, (j + 1) * u + i) for j in range(k) for i in range(n)]; f += [tuple(M_ + a for a in q[::-1]) for q in f]; e = [(i, 0) for i in range(n)] + [(n, j) for j in range(k)] + [(n - i, k) for i in range(n)] + [(0, k - j) for j in range(k)]; ids = [j * u + i for i, j in e]; f += [(ids[a], M_ + ids[a], M_ + ids[(a + 1) % len(ids)], ids[(a + 1) % len(ids)]) for a in range(len(ids))]; mesh('chair back', v, f, m, [(p[0], p[2]) for p in v], True)
    HI and [ball('stud', .005, 'silver', -.262 + .0349 * i, -.285, .365, 4) for i in range(16)]


def framed_leaf(h=.17): 
    with at(0, 0, 0, 0, -.2): boxes('glass frame', [(-h * .4, h * .4, -.008, 0, 0, h)], 'clear'); b = Bits(); [b.leaf((0, -.010, h * (.25 + .15 * k)), (s, 0, .8), h * .28, h * .09, 0, V((0, -1, 0))) for k in range(4) for s in (-1, 1)]; b.done('pressed leaf', ['leaf_dark'])
def candlestick(h=.22): lathe('candlestick', [(.045, 0), (.04, .015), (.012, .03), (.018, .05), (.01, .07), (.018, .10), (.01, .13), (.018, .16), (.012, .19), (.032, .21), (.032, h)], 'bronze'); cyl('candle', .028, .07, 'candle', 0, 0, h)
def gold_jar(h=.22): lathe('gold jar', [(.05, 0), (.06, .02), (.06, h * .65), (.045, h * .82), (.025, h * .88), (.025, h * .95), (.018, h)], 'bronze')
def terrarium():
    t = .09; P0 = [(t, 0), (0, t), (-t, 0), (0, -t)]; top, bot = (0, 0, .30), .06; E_ = [((x, y, bot + .06), top) for x, y in P0] + [((P0[k][0], P0[k][1], bot + .06), (P0[(k + 1) % 4][0], P0[(k + 1) % 4][1], bot + .06)) for k in range(4)] + [((x, y, bot + .06), (x * .5, y * .5, 0)) for x, y in P0] + [((P0[k][0] * .5, P0[k][1] * .5, 0), (P0[(k + 1) % 4][0] * .5, P0[(k + 1) % 4][1] * .5, 0)) for k in range(4)]; [tube('terrarium', [a, b], .0035, 'rail', 4) for a, b in E_]; cyl('tealight', .02, .03, 'candle', 0, 0, .0)


def disc_ornament(): boxes('ornament foot', [(-.06, .06, -.03, .03, 0, .035)], 'pale_wood', .003); tube('ornament pin', [(0, 0, .03), (0, 0, .12)], .004, 'silver', 5); n = lod(64, 24); v = [(0, -.006, .22), (0, .006, .22)] + [((.11 - .004 * (i % 2)) * cos(2 * pi * i / n), (.007 if i % 2 else -.007), .22 + .11 * sin(2 * pi * i / n)) for i in range(n)]; mesh('disc', v, [(0, 2 + i, 2 + (i + 1) % n) for i in range(n)] + [(1, 2 + (i + 1) % n, 2 + i) for i in range(n)], 'stone')
def spire(h=.34): boxes('spire base', [(-.035, .035, -.035, .035, 0, .13)], 'slate_grey', .004); lathe('spire', [(.03, .13), (.038, .14), (.02, .16), (.034, .19), (.02, .215), (.028, .23), (.012, .25), (.008, .29), (.0005, h)], 'slate_grey', lod(20, 8))
def ridged_vase(m, h=.26, r=.09, n=10, tw=.5):
    k = 5; v = []; pr = [(.55, 0), (1, .38), (.86, .62), (.46, .9), (.44, 1.0)]
    for j, (q, z) in enumerate(pr): v += [(r * q * (1 - .06 * (i % 2)) * cos(2 * pi * (i + tw * j) / (2 * n)), r * q * (1 - .06 * (i % 2)) * sin(2 * pi * (i + tw * j) / (2 * n)), z * h) for i in range(2 * n)]
    mesh('ridged vase', v, [(j * 2 * n + i, j * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + i) for j in range(k - 1) for i in range(2 * n)] + [tuple(range(2 * n))[::-1]], m)


def willow():
    r = random.Random(12); lathe('silver vase', [(.05, 0), (.075, .03), (.08, .09), (.055, .20), (.05, .26), (.055, .27), (.045, .26)], 'leaf_silver'); 
    for k in range(6):
        a = k * 1.05 + r.uniform(-.2, .2); q = r.uniform(.10, .24); pts = [V((q * cos(a) * t ** 1.3, q * sin(a) * t ** 1.3 * .6, .24 + .46 * t)) for t in (0, .33, .66, 1)]; tube('twig', pts, [.0035, .003, .0022, .0012], 'twig', 4)
        for t in (r.uniform(.25, 1) for _ in range(lod(8, 4))): i = min(2, int(t * 3)); p = pts[i].lerp(pts[i + 1], t * 3 - i); ball('catkin', .008, 'bear', p.x + r.uniform(-.006, .006), p.y, p.z, 5, 1.6)


def paned_mirror(R_=.33):
    n = 12; lathe_y = lambda a, b, y: mesh('mirror ring', [((r) * cos(2 * pi * i / 48), yy, r * sin(2 * pi * i / 48)) for r, yy in ((a, y), (b, y), (b, 0), (a, 0)) for i in range(48)], [(k * 48 + i, ((k + 1) % 4) * 48 + i, ((k + 1) % 4) * 48 + (i + 1) % 48, k * 48 + (i + 1) % 48) for k in range(4) for i in range(48)], 'gloss', smooth=True, sharp=30); lathe_y(R_ - .018, R_, -.03); lathe_y(R_ * .52, R_ * .52 + .012, -.028); mesh('mirror glass', [((R_ - .01) * cos(2 * pi * i / 48), -.012, (R_ - .01) * sin(2 * pi * i / 48)) for i in range(48)], [tuple(range(48))[::-1]], 'mirror')
    for k in range(n): a = 2 * pi * k / n; tube('mirror bar', [(R_ * .53 * cos(a), -.02, R_ * .53 * sin(a)), ((R_ - .01) * cos(a), -.02, (R_ - .01) * sin(a))], .006, 'gloss', 4)


def bear():
    m = 'bear'; b = lambda x, z, y, r, s=1: ball('bear', r, m, x, y, z, None, s); b(0, .12, 0, .062); b(.065, .125, 0, .055); b(-.075, .15, 0, .040); b(-.115, .142, 0, .02); [cyl('bear leg', .020, .10, m, x, y, 0, None, .026) for x in (-.03, .07) for y in (-.03, .03)]; [b(-.065, .188, y, .010) for y in (-.024, .024)]; ball('nose', .007, 'black', -.134, 0, .147, 5)


def soft_toy():
    m = 'bear'; ball('toy', .075, m, 0, 0, .07, None, 1.05); ball('toy head', .055, m, 0, -.01, .175); [ball('toy ear', .02, m, s * .035, -.02, .15, None, 2.6) for s in (-1, 1)]; [ball('toy paw', .03, m, s * .05, -.06, .03) for s in (-1, 1)]; ball('toy nose', .007, 'black', 0, -.065, .172, 5)


def gable_pod(m='pale_wood'): boxes('reeds pot', [(-.03, .03, -.03, .03, 0, .06)], 'ceramic', .01); [tube('reed', [(0, 0, .05), (dx, .01, .15)], .0018, 'black', 4) for dx in (-.03, -.01, .015, .035)]


# ---------------------------------------------------------------- utility and hall
def boiler():
    boxes('boiler', [(-.20, .20, -.30, 0, 0, .70)], 'plastic_white', .012); boxes('boiler panel', [(-.19, .19, -.304, -.30, .16, .165), (-.05, .02, -.305, -.30, .19, .24)], 'slate_grey'); tube('flue', [(0, -.15, .70), (0, -.15, .80), (.12, -.15, .82)], .05, 'plastic_white')
    for x in (-.12, .10):
        with at(x, -.30, .215, 0, pi / 2): cyl('boiler dial', .018, .012, 'plastic_white')
    tube('boiler pipes', [(-.08, -.10, 0), (-.08, -.10, -.18)], .009, 'bronze', 6); tube('boiler pipes', [(.06, -.10, 0), (.06, -.10, -.18)], .009, 'bronze', 6)


def microwave():
    boxes('microwave', [(-.225, .225, -.33, 0, .01, .27)], 'plastic_white', .008); boxes('microwave window', [(-.205, .10, -.334, -.33, .04, .245)], 'black_gloss', .003)
    for z in (.20, .11):
        with at(.165, -.33, z, 0, pi / 2): cyl('dial', .024, .014, 'brushed')


def garlic_basket():
    r = random.Random(3); loft('wicker basket', [(0, 0, 0, .15, .10, 3), (.09, 0, 0, .19, .13, 3), (.095, 0, 0, .185, .125, 3), (.02, 0, 0, .14, .09, 3)], 'basket')
    for k in range(9): x, y = r.uniform(-.13, .03), r.uniform(-.07, .07); lathe('garlic', [(.012, 0), (.03, .012), (.032, .025), (.016, .042), (.006, .058), (.003, .066)], 'garlic', lod(14, 8), x, y, .065 + .012 * (k % 3))
    b = Bits(); [b.leaf((r.uniform(.03, .15), r.uniform(-.07, .07), .08), (r.uniform(-1, 1), r.uniform(-1, 1), .5), .07, .05, 0) for _ in range(26)]; b.done('greens', ['leaf_dark'])


def round_sink(): lathe('round sink', [(.215, .0), (.22, .008), (.20, .010), (.192, .004), (.185, -.10), (.12, -.135), (.0001, -.137)], 'steel'); tube('sink tap', [(.0, .25, 0), (0, .25, .20), (0, .22, .24), (0, .10, .23)], .011, 'chrome')
def crock(h=.17, m='plastic_white'): lathe('crock', [(.06, 0), (.068, .01), (.075, h), (.07, h), (.062, .015), (.0001, .015)], m); tube('crock handle', arc(0, h, .072, .15, pi - .15, 8, 0, 'xz'), .004, 'rustic', 5)
def peg_tin(): boxes('peg tin', [(-.065, .065, -.045, .045, 0, .12)], 'plastic_white', .005); [boxes('peg', [(x, x + .01, -.01, .0, .10, .165)], 'pale_wood') for x in (-.03, -.01, .015)]
def consumer_unit(): boxes('consumer unit', [(-.20, .20, -.09, 0, 0, .24)], 'plastic_white', .008); boxes('breaker cover', [(-.17, .17, -.094, -.09, .08, .17)], 'slate_grey', .003); boxes('breakers', [(-.15 + .034 * k, -.124 + .034 * k, -.10, -.094, .095, .155) for k in range(9)], 'plastic_white')
def alarm_panel(): boxes('alarm panel', [(-.075, .075, -.03, 0, 0, .12)], 'plastic_white', .008); boxes('alarm window', [(-.055, .055, -.032, -.03, .075, .105)], 'screen')
def chime(): boxes('door chime', [(-.045, .045, -.035, 0, 0, .13)], 'plastic_white', .008)
def speaker(): lathe('ceiling speaker', [(.09, 0), (.088, -.006), (.078, -.007), (.0001, -.005)], 'art_white')
def extractor(): boxes('extractor', [(-.08, .08, -.03, 0, -.08, .08)], 'plastic_white', .008); [boxes('extractor slots', [(-.045, .045, -.032, -.03, z, z + .008)], 'slate_grey') for z in (-.03, -.01, .01, .03)]
def smoke_alarm(): cyl('smoke alarm', .055, .035, 'plastic_white', 0, 0, -.035, bevel=.008)
def toilet_brush(): cyl('brush pot', .045, .13, 'ceramic', bevel=.006); tube('brush handle', [(0, 0, .12), (0, 0, .36)], .007, 'rustic', 6)
def leaning_mirror(): 
    with at(0, -.10, 0, 0, -.18): boxes('leaning mirror', [(-.15, .15, -.02, 0, 0, .46)], 'silver', .004); quad('mirror glass', [(-.12, -.0205, .03), (.12, -.0205, .03), (.12, -.0205, .43), (-.12, -.0205, .43)], 'mirror')

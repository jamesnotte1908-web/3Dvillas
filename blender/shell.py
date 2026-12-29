"""Walls, floors, ceilings, openings, stairs, roof and plot. x = left to right seen from the street, y = street to garden, z = 0 on the ground-floor finish.
Sizes come from the 1:100 drawing. Where the filmed house differs, the filmed house wins (see PROGRESS.md)."""
from hkit import *

W, D, T, XI, YI = 8.765, 6.290, .339, 8.440, 5.962        # outside size, wall thickness, inside right and rear faces
H, F = 2.32, 2.54                                         # ceiling height, first-floor level
G = -.15                                                  # outside ground

# name: (floor, [x0, x1, y0, y1] rectangles, label)
ROOMS = {
    'living-room': (0, [(T, 3.45, T, YI)], 'Living room'), 'hall': (0, [(3.60, 5.49, T, 2.02)], 'Hall'), 'kitchen': (0, [(5.57, XI, T, YI)], 'Kitchen and dining'), 'cloakroom': (0, [(4.51, 5.49, 2.09, 4.29)], 'Cloakroom'), 'utility': (0, [(3.60, 5.49, 4.37, YI)], 'Utility room'),
    'landing': (1, [(4.58, 5.56, 2.30, YI), (3.59, 4.58, 4.97, YI)], 'Landing'), 'bedroom-one': (1, [(T, 3.52, 1.62, YI)], 'Main bedroom'), 'en-suite': (1, [(T, 3.52, T, 1.54)], 'En-suite'), 'bedroom-two': (1, [(5.87, XI, T, 3.58)], 'Bedroom two'), 'bedroom-three': (1, [(5.63, XI, 3.66, YI)], 'Bedroom three'), 'bathroom': (1, [(3.59, 5.80, T, 2.23)], 'Bathroom')}


def wall(name, ax, f0, f1, a0, a1, z0, z1, holes=(), m0='paint', m1='paint', out=None, end=None, room=''):
    """ax 'x': runs along x between the faces y = f0 and y = f1. out: which face (0 or 1) is the street side; it goes to the outside group."""
    pt = (lambda a, f, z: (a, f, z)) if ax == 'x' else (lambda a, f, z: (f, a, z)); fl = ax == 'y'
    A = sorted({a0, a1, *[q for h in holes for q in h[:2]]}); Z = sorted({z0, z1, *[q for h in holes for q in h[2:]]}); A = [a for a in A if a0 <= a <= a1]; Z = [z for z in Z if z0 <= z <= z1]
    solid = lambda i, j: 0 <= i < len(A) - 1 and 0 <= j < len(Z) - 1 and not any(h[0] <= (A[i] + A[i + 1]) / 2 <= h[1] and h[2] <= (Z[j] + Z[j + 1]) / 2 <= h[3] for h in holes)
    part = {}                                             # (group, material) -> vertices, faces
    def q(key, *p):
        v, f = part.setdefault(key, ([], [])); b = len(v); v += p; f.append((b, b + 1, b + 2, b + 3))
    g = S['grp']; ext = g.replace('int', 'ext'); fm = (f0 + f1) / 2 if out is None else (f0 + .16 if out == 0 else f1 - .16); K0, K1 = (ext if out == 0 else g, m0), (ext if out == 1 else g, m1); r0, r1 = (K0, (g, 'gloss')) if out == 0 else ((g, 'gloss'), K1) if out == 1 else ((g, 'gloss'), (g, 'gloss'))
    for i in range(len(A) - 1):
        for j in range(len(Z) - 1):
            a, b, z, y = A[i], A[i + 1], Z[j], Z[j + 1]
            if not solid(i, j): continue
            s0, s1 = [pt(a, f0, z), pt(b, f0, z), pt(b, f0, y), pt(a, f0, y)], [pt(b, f1, z), pt(a, f1, z), pt(a, f1, y), pt(b, f1, y)]
            q(K0, *(s0[::-1] if fl else s0)); q(K1, *(s1[::-1] if fl else s1))
            for ni, nj, e in ((i - 1, j, ((a, z), (a, y))), (i + 1, j, ((b, y), (b, z))), (i, j - 1, ((b, z), (a, z))), (i, j + 1, ((a, y), (b, y)))):
                if solid(ni, nj): continue
                (u, v), (s, t) = e; edge = ni < 0 or ni >= len(A) - 1; top = nj >= len(Z) - 1; bot = nj < 0
                if bot: continue
                for (fa, fb), key in ([((f0, f1), (g, 'cut'))] if top else [((f0, f1), end or (g, m0))] if edge else [((f0, fm), r0), ((fm, f1), r1)]): c = [pt(u, fa, v), pt(u, fb, v), pt(s, fb, t), pt(s, fa, t)]; q(key, *(c if fl else c[::-1]))
    for (gg, m), (v, f) in part.items():
        with group(gg, room): mesh(name, v, f, m)


def boxes(name, L, m, bevel=0):
    v, f = [], []
    for x0, x1, y0, y1, z0, z1 in L: b = len(v); v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; f += [tuple(b + i for i in q) for q in FACES]
    return mesh(name, v, f, m, bevel=bevel)


@contextmanager
def opening(side, a0, a1, z):
    """Local frame of an opening seen from outside: x to the right, y into the house, z up from its bottom edge."""
    x, y, r = {'front': (a0, 0, 0), 'rear': (a1, D, pi), 'left': (0, a1, -pi / 2), 'right': (W, a0, pi / 2)}[side]
    with at(x, y, z, r): yield a1 - a0


def window(side, a0, a1, z0, z1, cols=2, low=.36, sill=.03, depth=.10, frosted=False, room='', glassy=True, sill_m='gloss', inner=T):
    """Casement window: grey outside, white inside, lower fixed lights below a rail at height `low`."""
    h = z1 - z0; fw, sw = .05, .045
    with opening(side, a0, a1, z0) as w:
        cw = (w - 2 * fw + .06) / cols; rows = [(fw, low - .03), (low + .03, h - fw)] if low else [(fw, h - fw)]; bars, panes = [], []
        bars += [(0, fw, 0, 1, 0, h), (w - fw, w, 0, 1, 0, h), (fw, w - fw, 0, 1, 0, fw), (fw, w - fw, 0, 1, h - fw, h)] + [(fw + cw * k - .06, fw + cw * k, 0, 1, fw, h - fw) for k in range(1, cols)]
        for k in range(cols):
            x0, x1 = fw + cw * k, fw + cw * (k + 1) - .06
            if low: bars.append((x0, x1, 0, 1, low - .03, low + .03))
            for i, (za, zb) in enumerate(rows): bars += [(x0, x0 + sw, .1, .9, za, zb), (x1 - sw, x1, .1, .9, za, zb), (x0 + sw, x1 - sw, .1, .9, za, za + sw), (x0 + sw, x1 - sw, .1, .9, zb - sw, zb)]; panes.append((x0 + sw, x1 - sw, za + sw, zb - sw))
        sc = lambda L, y0, y1: [(a, b, y0 + (y1 - y0) * c, y0 + (y1 - y0) * d, e, f) for a, b, c, d, e, f in L]; g = S['grp']
        with group(g.replace('int', 'ext'), room): boxes('window frame outside', sc(bars, depth, depth + .035), 'anthracite'); boxes('window sill outside', [(-.03, w + .03, -.03, depth, -.045, 0)], 'anthracite')
        with group(g, room):
            boxes('window frame inside', sc([(a, b, 1 - d, 1 - c, e, f) for a, b, c, d, e, f in bars], depth + .035, depth + .07), 'upvc')
            if sill: boxes('window board', [(-.04, w + .04, depth + .07, inner + sill, -.022, .004)], sill_m, .003)
            boxes('window handle', [(fw + cw * k + .012, fw + cw * k + .03, depth + .07, depth + .10, h * .52, h * .52 + .11) for k in range(cols)], 'plastic_white' if False else 'chrome', .002)
        with group(g.replace('int', 'glass'), room): mesh('window glass', [p for a, b, c, d in panes for p in ((a, depth + .03, c), (b, depth + .03, c), (b, depth + .03, d), (a, depth + .03, d))], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(panes))], 'frosted' if frosted else 'glass')
    ITEMS.append((room, f'Window {a1 - a0:.2f} x {h:.2f} m', 'measured' if room in ('living-room',) else 'estimated', 'size from solved frames' if room == 'living-room' else 'width from the drawing, height from the elevation and video', None, None, None))


def lever(x, y, z, s=1, m='chrome'):
    """Door handle on both faces of a leaf."""
    boxes('handle plate', [(x - .018, x + .018, y - .026, y + .026, z - .07, z + .07)], m, .002); tube('handle', [(x, y - .055, z), (x + s * .11, y - .055, z)], .008, m); tube('handle', [(x, y + .055, z), (x + s * .11, y + .055, z)], .008, m); boxes('handle neck', [(x - .008, x + .008, y - .055, y + .055, z - .008, z + .008)], m)


def leaf6(w, h, t=.04, m='gloss'):
    """White moulded six-panel leaf, hinge on x = 0, closed along +x."""
    boxes('door leaf', [(0, w, -t / 2, t / 2, .008, h)], m, .002); L = []; c = [(.10, w / 2 - .045), (w / 2 + .045, w - .10)]
    for za, zb in ((.20, .74), (.86, 1.56), (1.68, h - .12)):
        for x0, x1 in c: L += [(x0, x1, -t / 2 - .008, t / 2 + .008, za, zb)]
    boxes('door panels', L, m, .007); boxes('door panel fields', [(a + .035, b - .035, c_ - .005, d + .005, e + .035, f - .035) for a, b, c_, d, e, f in L], m, .006); lever(w - .06, 0, 1.0, -1); boxes('hinges', [(-.012, .012, -t / 2 - .004, t / 2 + .004, z, z + .09) for z in (.2, 1.0, h - .3)], 'chrome')


def door(ax, a0, a1, f0, f1, h=2.0, hinge=0, into=1, ang=90, z=0, room='', leaf=True):
    """Lining, architraves and a leaf. hinge 0/1: at a0 or a1; into +1/-1: swings to the f1 or f0 side."""
    w = a1 - a0; r = 0 if ax == 'x' else pi / 2                  # local x along the wall, y across it
    with group(S['grp'], room), (at(a0, f0, z) if ax == 'x' else at(f1, a0, z, pi / 2)):
        t = f1 - f0; q = .022; e = .065; L = [(0, q, -.002, t + .002, 0, h), (w - q, w, -.002, t + .002, 0, h), (q, w - q, -.002, t + .002, h - q, h)]
        for y0, y1 in ((-.016, 0), (t, t + .016)): L += [(-e + .01, .01, y0, y1, 0, h + e - .01), (w - .01, w + e - .01, y0, y1, 0, h + e - .01), (.01, w - .01, y0, y1, h - .01, h + e - .01)]
        boxes('door frame', L, 'gloss', .003)
        if leaf:
            s = into if ax == 'x' else -into; lw = w - 2 * q - .004; y = t - .02 if s > 0 else .02
            with at(q + .002 if hinge == 0 else w - q - .002, y, 0, rad(ang) * s if hinge == 0 else pi - rad(ang) * s): put(leaf6, round(lw, 3), h - q - .004)


def skirting(room, rect, gaps=(), z=0, h=.10, d=.015):
    x0, x1, y0, y1 = rect; L = []
    for side, a, b in (('f', x0, x1), ('r', x0, x1), ('l', y0, y1), ('g', y0, y1)):
        cuts = sorted([(max(a, g[1]), min(b, g[2])) for g in gaps if g[0] == side]); p = a
        for c0, c1 in cuts + [(b, b)]:
            if c0 - p > .02: L.append({'f': (p, c0, y0, y0 + d, z, z + h), 'r': (p, c0, y1 - d, y1, z, z + h), 'l': (x0, x0 + d, p, c0, z, z + h), 'g': (x1 - d, x1, p, c0, z, z + h)}[side])
            p = max(p, c1)
    with group(S['grp'], room): boxes('skirting', L, 'gloss', .003)


def floor(room, x0, x1, y0, y1, z, m): 
    with group(S['grp'], room): mesh('floor', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)


def tiles(room, x0, x1, y0, y1, z, p=.6, m='tile_floor', gap=.006, ox=0, oy=0):
    """Real tiles over a grout bed, so the joints catch the light."""
    floor(room, x0, x1, y0, y1, z, 'grout'); L = []; i0, j0 = math.floor((x0 - ox) / p), math.floor((y0 - oy) / p)
    for i in range(i0, math.ceil((x1 - ox) / p)):
        for j in range(j0, math.ceil((y1 - oy) / p)):
            a, b, c, d = max(x0, ox + i * p + gap / 2), min(x1, ox + (i + 1) * p - gap / 2), max(y0, oy + j * p + gap / 2), min(y1, oy + (j + 1) * p - gap / 2)
            if b - a > .01 and d - c > .01: L.append((a, b, c, d))
    with group(S['grp'], room): mesh('floor tiles', [q for a, b, c, d in L for q in ((a, c, z + .002), (b, c, z + .002), (b, d, z + .002), (a, d, z + .002))], [tuple(range(4 * k, 4 * k + 4)) for k in range(len(L))], m)


def wall_tiles(room, side, u0, u1, z0, z1, f, tw, th, m, holes=(), gap=.004, bond=0, t=.008):
    """Tiled panel on a wall face. side 'x+': on a wall facing +x at x = f, u runs along y; likewise 'x-', 'y+', 'y-'."""
    A = lambda u, z, o: {'x+': (f + o, u, z), 'x-': (f - o, u, z), 'y+': (u, f + o, z), 'y-': (u, f - o, z)}[side]; flip = side in ('x-', 'y+'); v, fs, vg, fg = [], [], [], []
    def rect(V_, F_, a, b, c, d, o): k = len(V_); p = [A(a, c, o), A(b, c, o), A(b, d, o), A(a, d, o)]; V_ += p[::-1] if flip else p; F_.append((k, k + 1, k + 2, k + 3))
    def cut(a, b, c, d):                                    # rectangle minus the holes
        R = [(a, b, c, d)]
        for h0, h1, k0, k1 in holes:
            N = []
            for a_, b_, c_, d_ in R:
                if b_ <= h0 or a_ >= h1 or d_ <= k0 or c_ >= k1: N.append((a_, b_, c_, d_)); continue
                if a_ < h0: N.append((a_, h0, c_, d_))
                if b_ > h1: N.append((h1, b_, c_, d_))
                l, r = max(a_, h0), min(b_, h1)
                if c_ < k0: N.append((l, r, c_, k0))
                if d_ > k1: N.append((l, r, k1, d_))
            R = N
        return R
    for r in cut(u0, u1, z0, z1): rect(vg, fg, *r, t - .002)
    if tw:
        for j in range(math.ceil((z1 - z0) / th)):
            for i in range(-1, math.ceil((u1 - u0) / tw) + 1):
                a = u0 + i * tw + (bond * tw if j % 2 else 0); b = a + tw - gap; c = z0 + j * th; d = min(z1, c + th - gap); a, b = max(u0, a), min(u1, b)
                if b - a > .008 and d - c > .008:
                    for r in cut(a, b, c, d): rect(v, fs, *r, t)
    with group(S['grp'], room):
        mesh('tile bed', vg, fg, 'grout' if tw else m)
        if tw: mesh('wall tiles', v, fs, m)


def ceiling(rects, z, grp):
    with group(grp): mesh('ceiling', [q for x0, x1, y0, y1 in rects for q in ((x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z))], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(rects))], 'ceiling')


N, GO, Y0S = 13, .2265, 2.25                               # risers, going, first nosing


def stairs():
    x0, x1 = 3.60, 4.42; r = F / N
    with group('gf_int', 'landing'):
        for i in range(N): y = Y0S + GO * i; last = i == N - 1; boxes('stair', [(x0, x1, y - .018, y + (GO if not last else .10), r * (i + 1) - .035, r * (i + 1))] if not last else [(x0, x1, y - .018, y + .06, F - .035, F - .001)], 'carpet', .012); boxes('stair riser', [(x0, x1, y, y + .02, r * i, r * (i + 1) - .03)], 'carpet')
        s = r / GO; ya, yb = Y0S - .02, Y0S + GO * (N - 1) + .02
        for a, b in ((x0, x0 + .03), (x1 - .03, x1)): zt = lambda y: (y - Y0S) * s + r + .07; mesh('stair string', [(a, ya, 0), (a, yb, zt(yb) - .5), (a, yb, zt(yb)), (a, ya, zt(ya)), (b, ya, 0), (b, yb, zt(yb) - .5), (b, yb, zt(yb)), (b, ya, zt(ya))], [(3, 2, 1, 0), (4, 5, 6, 7), (2, 3, 7, 6), (0, 3, 7, 4)[::-1], (1, 2, 6, 5)], 'gloss')
        ys, yo = 4.37, Y0S + GO * (N - 1) + .06; zs = lambda y: (y - Y0S) * s - .10
        mesh('under-stair slope', [(x0, ys, zs(ys)), (x1 + .09, ys, zs(ys)), (x1 + .09, yo, min(H, zs(yo))), (x0, yo, min(H, zs(yo)))], [(3, 2, 1, 0)], 'ceiling'); mesh('under-stair side', [(x1 + .092, ys, zs(ys)), (x1 + .092, yo, min(H, zs(yo))), (x1 + .092, yo, H), (x1 + .092, ys, H)], [(0, 1, 2, 3)], 'paint'); mesh('under-stair front', [(x0, 4.37, 0), (x1, 4.37, 0), (x1, 4.37, zs(ys)), (x0, 4.37, zs(ys))], [(3, 2, 1, 0)], 'paint')
        zt2 = lambda y: (y - Y0S) * s + r + .07; a, b, ya2, yb2 = x1, 4.51, 4.29, 4.99; mesh('stair side', [(a, ya2, zs(ya2)), (a, yb2, zs(yb2)), (a, yb2, min(F, zt2(yb2))), (a, ya2, zt2(ya2)), (b, ya2, zs(ya2)), (b, yb2, zs(yb2)), (b, yb2, min(F, zt2(yb2))), (b, ya2, zt2(ya2))], [(0, 3, 2, 1), (4, 5, 6, 7), (2, 3, 7, 6), (0, 1, 5, 4), (1, 2, 6, 5), (0, 4, 7, 3)], 'paint')
        tube('stair handrail', [(x0 + .07, ya + .15, .95 + r), (x0 + .07, yb, .95 + F)], .022, 'gloss'); boxes('rail bracket', [(x0, x0 + .07, y, y + .02, (y - Y0S) * s + r + .92 - .02, (y - Y0S) * s + r + .92) for y in (2.6, 3.6, 4.6)], 'chrome')
    with group('ff_int', 'landing'):
        zc = 1.02; mesh('over-stair slope', [(x0, 2.75, H), (4.51, 2.75, H), (4.51, 3.48, F + zc - .05), (x0, 3.48, F + zc - .05)], [(3, 2, 1, 0)], 'paint')
        x = 4.545; mesh('stair well', [(4.51, 2.75, H), (4.51, 4.99, H), (4.51, 4.99, F), (4.51, 2.75, F), (3.60, 4.99, H), (3.60, 4.99, F)], [(3, 2, 1, 0), (1, 4, 5, 2)], 'paint'); boxes('well fascia', [(3.585, 3.602, 2.70, 5.0, H - .01, F + H)], 'paint'); boxes('landing apron', [(4.51, 4.58, 3.55, 4.99, F - .02, F + .10)], 'gloss', .003)
        boxes('newel', [(x - .045, x + .045, y - .045, y + .045, F - .1, F + 1.10) for y in (4.94, 3.60)], 'gloss', .004); boxes('newel cap', [(x - .06, x + .06, y - .06, y + .06, F + 1.10, F + 1.13) for y in (4.94, 3.60)], 'gloss', .008); boxes('handrail', [(x - .03, x + .03, 3.60, 4.94, F + .93, F + .98)], 'gloss', .012); boxes('spindles', [(x - .016, x + .016, 3.72 + k * .108 - .016, 3.72 + k * .108 + .016, F + .1, F + .94) for k in range(11)], 'gloss', .003)
    ITEMS.append(('landing', f'Staircase, {N} risers of {r * 1000:.0f} mm', 'measured', 'position from the drawing, risers counted in the video', None, None, None))


def front_door():
    a0, a1 = 4.04, 5.34
    with opening('front', a0, a1, 0) as w:
        h = 2.20; y0, y1 = .13, .20; g = [(0, .05, y0, y1, 0, h), (w - .05, w, y0, y1, 0, h), (.05, w - .05, y0, y1, h - .05, h), (.05, w - .05, y0, y1, 2.0, 2.06), (.22, .28, y0, y1, 0, 2.0), (w - .19, w - .13, y0, y1, 0, 2.0), (.05, .22, y0, y1, 0, .05), (w - .13, w - .05, y0, y1, 0, .05)]
        with group('gf_ext', 'hall'): boxes('front door frame', g, 'upvc', .003); boxes('threshold', [(0, w, -.02, y1, -.03, .0)], 'brushed')
        with group('gf_glass', 'hall'): mesh('front door glass', [(.05, .165, 2.06), (w - .05, .165, 2.06), (w - .05, .165, h - .05), (.05, .165, h - .05), (.05, .165, .05), (.22, .165, .05), (.22, .165, 2.0), (.05, .165, 2.0), (w - .13, .165, .05), (w - .05, .165, .05), (w - .05, .165, 2.0), (w - .13, .165, 2.0)], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], 'frosted')
        L, R = .285, w - .195; c = (L + R) / 2 
        for grp, m, ya, yb in (('gf_ext', 'black', .135, .165), ('gf_int', 'gloss', .165, .195)):
            with group(grp, 'hall'):
                zz = [(1.06 + .24 * k, 1.06 + .24 * k + .13) for k in range(4)]; bars = [(L, c - .085, ya, yb, .01, 1.995), (c + .085, R, ya, yb, .01, 1.995), (c - .085, c + .085, ya, yb, .01, zz[0][0]), (c - .085, c + .085, ya, yb, zz[3][1], 1.995)] + [(c - .085, c + .085, ya, yb, zz[k][1], zz[k + 1][0]) for k in range(3)]; boxes('front door leaf', bars, m, .002)
                s = -1 if ya < .16 else 1; yy = ya if s < 0 else yb; boxes('door trim', [(c - .10, c + .10, yy - .006, yy + .006, a - .02, a) for a, b in zz] + [(c - .10, c + .10, yy - .006, yy + .006, b, b + .02) for a, b in zz], 'chrome' if s < 0 else 'gloss', .002); boxes('letter plate', [(c - .15, c + .15, yy - .008, yy + .008, .78, .85)], 'chrome', .003); boxes('front door handle', [(R - .075, R - .045, yy - .01, yy + .01, .92, 1.16)], 'chrome', .003); tube('front door lever', [(R - .06, yy + s * .045, 1.08), (R - .18, yy + s * .045, 1.08)], .009, 'chrome')
        with group('gf_glass', 'hall'): mesh('door panes', [q for a, b in zz for q in ((c - .085, .165, a), (c + .085, .165, a), (c + .085, .165, b), (c - .085, .165, b))], [tuple(range(4 * k, 4 * k + 4)) for k in range(4)], 'frosted')
    ITEMS.append(('hall', 'Front door with side lights', 'estimated', 'style and width from video 33 s and 78.5 s; the drawing shows a narrower door', None, None, None))


def glazed_door(w, h, m='upvc', low=.09, half=False):
    """Hinge on x = 0. Full-height glass (garden doors) or half-glazed (utility)."""
    s = .095; z = .98 if half else low + .06; boxes('glazed door', [(0, s, -.03, .03, .01, h), (w - s, w, -.03, .03, .01, h), (s, w - s, -.03, .03, h - s, h), (s, w - s, -.03, .03, .01, z)], m, .004)
    if half: boxes('door panels', [(.17, w / 2 - .04, -.036, .036, .16, .80), (w / 2 + .04, w - .17, -.036, .036, .16, .80)], m, .006)
    boxes('glazing bead', [(s, s + .014, -.02, .02, z, h - s), (w - s - .014, w - s, -.02, .02, z, h - s), (s, w - s, -.02, .02, z, z + .014), (s, w - s, -.02, .02, h - s - .014, h - s)], 'black'); quad('door glass', [(s, 0, z), (w - s, 0, z), (w - s, 0, h - s), (s, 0, h - s)], 'glass'); lever(w - .05, 0, 1.02, -1)


def roof():
    e, k, zr = .26, 7.17, None; tan = (7.17 - 4.92) / (D / 2); ze = 4.92 - e * tan; v = .07; th = .10; L = math.hypot(D / 2 + e, k - ze)
    with group('roof'):
        for s, y0 in ((1, -e), (-1, D + e)):
            p = [(-v, y0, ze), (W + v, y0, ze), (W + v, D / 2, k), (-v, D / 2, k)]; uv = [(0, 0), (W + 2 * v, 0), (W + 2 * v, L), (0, L)]
            if s < 0: p, uv = p[::-1], uv[::-1]
            mesh('roof slope', [(x, y, z + th) for x, y, z in p], [(0, 1, 2, 3)], 'slate', uv); mesh('roof underside', p, [(3, 2, 1, 0)], 'anthracite')
        for x in (-v, W + v): c = [(x, -e, ze), (x, D / 2, k), (x, D + e, ze), (x, D + e, ze + th), (x, D / 2, k + th), (x, -e, ze + th)]; mesh('verge', c + [(x + (.03 if x < 0 else -.03), b, z) for _, b, z in c], [(0, 1, 4, 5), (1, 2, 3, 4)] if x > 0 else [(5, 4, 1, 0), (4, 3, 2, 1)], 'anthracite')
        boxes('ridge', [(-v, W + v, D / 2 - .09, D / 2 + .09, k + th - .03, k + th + .02)], 'anthracite', .01)
        zw = 4.86
        for x, m in ((0, 'brick'), (W, 'brick')): f = [(x, 0, zw), (x, D, zw), (x, D, 4.92), (x, D / 2, k), (x, 0, 4.92)]; mesh('gable', f, [(4, 3, 2, 1, 0) if x == 0 else (0, 1, 2, 3, 4)], m)
        for y, s in ((-e, -1), (D + e, 1)): boxes('fascia', [(-v, W + v, min(y, y - s * .025), max(y, y - s * .025), ze - .10, ze + th)], 'black'); boxes('soffit', [(-v, W + v, min(y, 0 if s < 0 else D), max(y, 0 if s < 0 else D), ze - .10, ze - .08)], 'black'); tube('gutter', [(-v, y + s * .05, ze + .03), (W + v, y + s * .05, ze + .03)], .055, 'black', 8)
        boxes('wall head', [(0, W, 0, .11, 4.86, 4.93), (0, W, D - .11, D, 4.86, 4.93)], 'brick')
        boxes('chimney', [(2.62, 3.14, 2.86, 3.42, 6.8, 8.05)], 'grey_box', .01); boxes('chimney cap', [(2.58, 3.18, 2.82, 3.46, 8.05, 8.12)], 'grey_box', .01); boxes('chimney joints', [(2.875, 2.885, 2.855, 3.425, 7.2, 8.05)], 'anthracite')
        a = math.atan(tan)
        for i in range(3):
            with at(3.46 + i * .99, D / 2 - 1.62 * cos(a) - .28 * cos(a), k + th - 1.90 * sin(a) + .02, 0, a): boxes('solar panel', [(0, .97, 0, 1.55, .02, .06)], 'solar', .004); boxes('solar frame', [(-.01, .98, -.02, 0, .0, .065), (-.01, .98, 1.55, 1.57, .0, .065), (-.012, 0, 0, 1.55, 0, .065), (.97, .982, 0, 1.55, 0, .065)], 'anthracite')
    ITEMS.append(('outside', 'Roof, chimney, 3 solar panels', 'estimated', 'roof height and pitch from the elevation; chimney and panels placed from video 33 s and 78.5 s', None, None, None))


def outside():
    with group('gf_ext', 'outside'):
        boxes('porch post', [(3.72, 4.04, -.42, .02, G, 2.28), (5.34, 5.70, -.42, .02, G, 2.28)], 'anthracite', .006); boxes('porch canopy', [(3.64, 5.78, -.50, .02, 2.28, 2.315)], 'anthracite', .006); boxes('porch step', [(4.04, 5.34, -.42, 0, G, -.03)], 'paving')
        boxes('post box', [(5.80, 6.02, -.13, 0, .75, 1.62)], 'black_gloss', .01); boxes('meter box', [(2.72, 3.10, -.22, 0, G, .32)], 'anthracite', .01); tube('downpipe', [(8.50, -.05, G), (8.50, -.05, 2.32)], .035, 'black')
        boxes('bay box', [(-.32, 0, 2.38, 2.51, G, 2.30), (-.32, 0, 3.73, 3.86, G, 2.30), (-.32, 0, 2.51, 3.73, G, .60), (-.36, 0, 2.34, 3.90, 2.10, 2.31)], 'anthracite', .005)
        boxes('wall light', [(3.83, 3.93, -.47, -.42, 1.62, 1.72)], 'brushed', .004); cyl('wall light lens', .045, .16, 'porch_glow', 3.88, -.50, 1.72); cyl('wall light cap', .06, .05, 'brushed', 3.88, -.50, 1.88)
    with group('ff_ext', 'outside'):
        boxes('porch canopy upper', [(3.64, 5.78, -.50, .02, 2.32, 2.60)], 'anthracite', .006); b0, b1, zb0, zb1 = 4.12, 5.28, F + 1.33, F + 2.08; L = []; z = 2.60
        while z < 4.86:
            z1 = min(z + .155, 4.86)
            for x0, x1 in ((3.85, b0), (b1, 5.60)) if (z1 > zb0 and z < zb1) else ((3.85, 5.60),): L.append((x0, x1, -.035, 0, z + .008, z1))
            z += .155
        boxes('cladding', L, 'cladding', .004); boxes('cladding edge', [(3.82, 3.85, -.04, 0, 2.60, 4.86), (5.60, 5.63, -.04, 0, 2.60, 4.86)], 'render'); boxes('cladding gap', [(3.85, b0, -.02, 0, 2.6, 4.86), (b1, 5.60, -.02, 0, 2.6, 4.86), (b0, b1, -.02, 0, 2.6, zb0), (b0, b1, -.02, 0, zb1, 4.86)], 'black')
        for x0, x1 in ((1.18, 2.38), (6.34, 7.54)): boxes('render surround', [(x0 - .22, x0, -.02, 0, F + .42, 4.86), (x1, x1 + .22, -.02, 0, F + .42, 4.86), (x0, x1, -.02, 0, F + .42, F + .75), (x0, x1, -.02, 0, F + 2.10, 4.86)], 'render')
        y0, y1 = 2.52, 3.72; boxes('render surround', [(-.02, 0, y0 - .2, y0, F + .42, 4.80), (-.02, 0, y1, y1 + .2, F + .42, 4.80), (-.02, 0, y0, y1, F + .42, F + .75), (-.02, 0, y0, y1, F + 2.10, 4.80)], 'render'); boxes('alarm box', [(.40, .70, -.07, 0, 4.35, 4.58)], 'plastic_white', .02); tube('downpipe', [(8.50, -.05, 2.32), (8.50, -.05, 4.55), (8.50, -.24, 4.72)], .035, 'black'); boxes('vent', [(2.72, 2.90, -.01, 0, 4.60, 4.78), (5.36, 5.52, -.05, -.03, 4.60, 4.76)], 'stone')


def bush(kind, seed):
    """A leafy ball about 1 m across; scaled when placed."""
    b, r = Bits(), random.Random(seed); n = lod(520, 90); s = lod(.13, .30)
    for _ in range(n): a, q = r.uniform(0, 2 * pi), r.uniform(.0, 1); el = math.asin(q); rr = .5 * (.72 + .32 * r.random()); p = V((cos(a) * cos(el), sin(a) * cos(el), sin(el))); b.leaf(p * rr, p + V((r.gauss(0, .6), r.gauss(0, .6), r.gauss(.2, .5))), s * r.uniform(.7, 1.3), s * .5, r.randrange(3) if kind == 'mix' else 0)
    b.done('shrub', {'mix': ['leaf', 'leaf_dark', 'leaf_gold'], 'red': ['leaf_red'], 'dark': ['leaf_dark'], 'lav': ['lavender'], 'gold': ['leaf_gold']}[kind])
    if not HI: ball('shrub core', .40, {'mix': 'leaf_dark', 'red': 'leaf_red', 'dark': 'leaf_dark', 'lav': 'lavender', 'gold': 'leaf_gold'}[kind], 0, 0, .06, 5)


def railing(n):
    """Bow-top railing, n bars at 110 mm."""
    p = .11; hoop = lambda x: [(x, 0, .05), (x, 0, .80)] + [(x + p - p * cos(t), 0, .80 + p * sin(t)) for t in (pi * k / lod(8, 4) for k in range(1, lod(8, 4)))] + [(x + 2 * p, 0, .80), (x + 2 * p, 0, .05)]
    for k in range(0, n - 1, 3): tube('railing hoop', hoop(k * p), .008, 'rail', lod(6, 3))
    for k in range(2, n, 3): tube('railing bar', [(k * p + 0, 0, .05), (k * p, 0, .74)], .008, 'rail', lod(6, 3))
    boxes('railing rail', [(0, n * p, -.006, .006, .14, .18), (0, n * p, -.006, .006, .72, .76)], 'rail'); boxes('railing post', [(-.02, .02, -.02, .02, 0, 1.0)], 'rail')


def trellis(w, h): boxes('trellis', [(i * .15, i * .15 + .02, -.012, 0, 0, h) for i in range(int(w / .15) + 1)] + [(0, w, 0, .012, j * .15, j * .15 + .02) for j in range(int(h / .15) + 1)], 'trellis')


PLOT = (-3.3, 11.6, -5.0, 14.0)


def site():
    X0, X1, Y0, Y1 = PLOT
    with group('site', 'outside'):
        def flat(n, x0, x1, y0, y1, z, m): mesh(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
        fy, fx = -3.4, -1.9                                   # railing lines
        flat('road', X0, X1, Y0, fy - .12, G - .02, 'tarmac'); flat('road', X0, fx - .12, fy - .12, Y1, G - .02, 'tarmac'); boxes('kerb', [(fx - .12, X1, fy - .12, fy - .02, G - .06, G + .01), (fx - .12, fx - .02, fy - .02, Y1, G - .06, G + .01)], 'kerb')
        flat('lawn front', fx - .02, X1, fy - .02, 6.3, G, 'lawn'); flat('lawn rear', fx - .02, X1, 6.3, Y1, G, 'lawn'); boxes('plinth', [(X0, X1, Y0, Y1, G - .42, G - .06)], 'stone')
        flat('path', 4.0, 5.38, fy - .02, -.42, G + .012, 'paving'); flat('path side', 5.38, X1, -3.0, -2.2, G + .012, 'paving'); flat('patio', .75, 5.75, 6.3, 7.75, G + .012, 'paving'); boxes('patio edge', [(.65, 5.85, 7.75, 7.86, G - .02, G + .02), (.65, .75, 6.3, 7.75, G - .02, G + .02), (5.75, 5.85, 6.3, 7.75, G - .02, G + .02)], 'brick_red'); flat('path right', 8.9, 9.7, -2.2, 7.4, G + .012, 'paving')
        for b in ((-.05, 3.70, -.85, 0), (5.72, 8.8, -.85, 0), (-1.75, -.36, .1, 6.3), (-.55, .55, 7.2, 12.6), (.55, 7.0, 12.4, 13.2)): flat('bed soil', *b, G + .008, 'soil')
        r = random.Random(5); 
        def bushes(x0, x1, y0, y1, n, kinds, s=(.4, .75)):
            for i in range(n): k = r.choice(kinds); q = r.uniform(*s); T_ = S['T']; put(bush, k, r.randrange(2), x=r.uniform(x0, x1), y=r.uniform(y0, y1), z=G, rz=r.uniform(0, 6)); [setattr(o, 'matrix_world', o.matrix_world @ Mx.Diagonal((q, q, q * r.uniform(.8, 1.2), 1))) for o in LAST()]
        bushes(.1, 3.5, -.65, -.25, 9, ['lav', 'gold', 'dark', 'mix', 'dark'], (.35, .55)); bushes(5.95, 8.6, -.65, -.25, 8, ['lav', 'gold', 'dark', 'mix', 'dark'], (.35, .55)); bushes(-1.6, -.75, .3, 6.0, 16, ['red', 'mix', 'red'], (.6, .85)); bushes(-.35, .4, 7.4, 12.4, 13, ['mix', 'dark', 'gold', 'red'], (.45, .8)); bushes(.8, 6.8, 12.6, 13.0, 12, ['mix', 'dark', 'red', 'gold'], (.45, .8))
        for x in (3.45, 5.95): put(topiary, x=x, y=-.62, z=G)
        for x in (fx + i * 1.98 for i in range(3)): put(railing, 18 if x < 2 else 17, x=x, y=fy)
        for o_ in range(3): put(railing, 18, x=5.45 + 1.98 * o_, y=fy, z=G)
        for i in range(4): put(railing, 18, x=fx, y=fy + 1.98 * i, z=G, rz=pi / 2)
        wt = G + 1.85; boxes('garden wall', [(-1.02, -.80, 6.0, 13.75, G, wt), (-.80, 1.4, 13.53, 13.75, G, wt)], 'brick_red'); boxes('wall coping', [(-1.05, -.77, 5.98, 13.78, wt, wt + .06), (-.80, 1.42, 13.50, 13.78, wt, wt + .06)], 'brick_red')
        put(trellis, 2.4, 1.35, x=-.79, y=9.3, z=G + .35, rz=pi / 2); put(trellis, 1.5, 1.35, x=-.3, y=13.51, z=G + .35, rz=0)
        P_ = [(1.4 + .125 * i, 1.4 + .125 * i + .122, 13.60 + (.012 if i % 2 else 0), 13.62 + (.012 if i % 2 else 0), G, G + 1.8) for i in range(int((X1 - 1.4) / .125))]; boxes('fence', P_, 'fence'); boxes('fence posts', [(x, x + .09, 13.53, 13.62, G, G + 1.9) for x in (1.45 + 1.83 * k for k in range(6))], 'fence')
        boxes('fence', [(X1 - .02, X1, 6.3 + .125 * i, 6.3 + .125 * i + .122, G, G + 1.8) for i in range(58)], 'fence')
        gx0, gx1, gy0, gy1, gz = 7.3, 10.6, 8.4, 13.3, 2.25      # neighbour's garage seen from the garden doors
        boxes('garage', [(gx0, gx1, gy0, gy1, G, gz)], 'brick'); xm = (gx0 + gx1) / 2; zt = gz + 1.15
        for y, f in ((gy0, (0, 1, 2)), (gy1, (2, 1, 0))): mesh('garage gable', [(gx0, y, gz), (gx1, y, gz), (xm, y, zt)], [f], 'brick')
        for s, x in ((1, gx0), (-1, gx1)): xo = x - s * .15; zo = gz - .1; p = [(xo, gy0 - .1, zo), (xm, gy0 - .1, zt + .05), (xm, gy1 + .1, zt + .05), (xo, gy1 + .1, zo)]; mesh('garage roof', p, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3), (0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'slate', [(0, 0), (0, 2.1), (5.1, 2.1), (5.1, 0)])
        put(trellis, 1.8, 1.65, x=gx0 - .01, y=11.4, z=G + .3, rz=-pi / 2)
        put(cloud_tree, x=.3, y=11.9, z=G)
    ITEMS.append(('outside', 'Garden, walls, fence, railings, paths', 'estimated', 'arrangement from video 33, 82.5, 351.5, 566 and 578 s; distances judged by eye', None, None, None)); ITEMS.append(('outside', 'Right-hand side of the plot', 'guessed', 'never filmed', None, None, None))


def LAST(): k = list(bpy.data.objects)[-1]; return [k] if HI else list(bpy.data.objects)[-2:]


def topiary():
    n = lod(26, 9); tube('topiary', [(.09 * (1 - i / n) * cos(i * 1.1 * 26 / n), .09 * (1 - i / n) * sin(i * 1.1 * 26 / n), .1 + .75 * i / n) for i in range(n)], [.13 * (1 - .75 * i / n) for i in range(n)], 'leaf_dark', lod(10, 6))


def cloud_tree():
    r = random.Random(3); tube('trunk', [(0, 0, 0), (.05, 0, .6), (-.05, .03, 1.2), (.03, 0, 1.8)], .022, 'twig')
    for k in range(13): a = k * 2.4; z = .55 + k * .105; q = .33 * (1 - k / 18); x, y = q * cos(a), q * sin(a); tube('branch', [(0, 0, z - .12), (x, y, z)], .009, 'twig', 5); ball('pom', .115, 'leaf', x, y, z + .05)


def build():
    # outside walls. Hole = (from, to, bottom, top)
    front = [(.90, 2.66, .45, 2.09), (4.04, 5.34, G, 2.20), (6.10, 7.86, .45, 2.09)]; rear = [(1.15, 2.61, 0, 2.06), (4.47, 5.37, 0, 2.08), (6.40, 7.60, 1.07, 2.09)]; left = [(2.51, 3.73, .62, 2.08)]
    with group('gf_int'):
        e = ('gf_ext', 'brick'); wall('front wall', 'x', 0, T, 0, W, G, H, front, 'brick', 'paint', 0, e); wall('rear wall', 'x', YI, D, 0, W, G, H, rear, 'paint', 'brick', 1, e); wall('left wall', 'y', 0, T, T, YI, G, H, left, 'brick', 'paint', 0); wall('right wall', 'y', XI, W, T, YI, G, H, (), 'paint', 'brick', 1)
        wall('living hall wall', 'y', 3.45, 3.60, T, YI, 0, H, [(1.33, 2.13, 0, 2.03)]); wall('hall kitchen wall', 'y', 5.49, 5.57, T, YI, 0, H, [(1.16, 1.96, 0, 2.03), (4.46, 5.26, 0, 2.03)]); wall('kitchen wall step', 'y', 5.57, 5.69, 2.08, 4.36, 0, H); wall('hall cloakroom wall', 'x', 2.02, 2.09, 4.42, 5.49, 0, H, [(4.64, 5.40, 0, 2.03)]); wall('stair wall', 'y', 4.42, 4.51, 2.09, 4.99, 0, H, [(4.37, 4.99, 0, H)]); wall('cloakroom utility wall', 'x', 4.29, 4.37, 4.42, 5.49, 0, H)
        with group('gf_int', 'living-room'):
            pass
        window('front', .90, 2.66, .45, 2.09, 3, .52, room='living-room'); window('front', 6.10, 7.86, .45, 2.09, 3, .52, room='kitchen'); window('rear', 6.40, 7.60, 1.07, 2.09, 2, 0, room='kitchen', sill_m='worktop')
        with at(-.17, 0, 0): window('left', 2.51, 3.73, .62, 2.08, 2, .46, room='living-room', depth=.06, inner=T + .17)
        boxes('bay lining', [(-.075, T + .002, 2.51, 2.518, .62, 2.08), (-.075, T + .002, 3.722, 3.73, .62, 2.08), (-.075, T + .002, 2.51, 3.73, 2.072, 2.08), (-.075, T, 2.51, 3.73, .612, .622)], 'gloss')
        front_door()
        with opening('rear', 1.15, 2.61, 0) as w, group('gf_int', 'living-room'):
            boxes('garden door frame', [(0, .06, .10, .17, 0, 2.06), (w - .06, w, .10, .17, 0, 2.06), (.06, w - .06, .10, .17, 2.0, 2.06), (.06, w - .06, .10, .17, 0, .04)], 'upvc', .003); lw = (w - .12) / 2 - .002
            with at(.06, .135, .04): put(glazed_door, round(lw, 3), 1.95)
            with at(w - .06, .135, .04, pi): put(glazed_door, round(lw, 3), 1.95)
        note('Garden doors, one pair', 'measured', 'solved from three views, 1.46 m wide')
        with opening('rear', 4.47, 5.37, 0) as w, group('gf_int', 'utility'):
            boxes('back door frame', [(0, .06, .10, .17, 0, 2.08), (w - .06, w, .10, .17, 0, 2.08), (.06, w - .06, .10, .17, 2.02, 2.08), (.06, w - .06, .10, .17, 0, .03)], 'upvc', .003)
            with at(w - .06, .135, .03, pi): put(glazed_door, round(w - .125, 3), 1.98, half=True)
        door('y', 1.33, 2.13, 3.45, 3.60, 2.03, 0, -1, 172, room='living-room'); door('y', 1.16, 1.96, 5.49, 5.57, 2.03, 0, 1, 88, room='kitchen'); door('y', 4.46, 5.26, 5.49, 5.57, 2.03, 0, -1, 90, room='utility'); door('x', 4.64, 5.40, 2.02, 2.09, 2.03, 1, 1, 84, room='cloakroom')
        floor('living-room', T - .35, 3.52, T - .05, YI + .25, 0, 'carpet'); tiles('hall', 3.52, 5.53, .15, 2.055, 0, ox=5.57, oy=T); tiles('kitchen', 5.53, XI + .05, T - .05, YI + .05, 0, ox=5.57, oy=T); floor('cloakroom', 4.47, 5.53, 2.055, 4.33, 0, 'vinyl_oak'); tiles('utility', 3.60, 5.53, 4.33, YI + .25, 0, ox=5.57, oy=T); floor('landing', 3.52, 4.47, 2.055, 4.33, 0, 'carpet')
        skirting('living-room', (T, 3.45, T, YI), [('r', 1.09, 2.67), ('g', 1.27, 2.19)]); skirting('hall', (3.60, 5.49, T, 2.02), [('f', 4.0, 5.38), ('l', 1.27, 2.19), ('g', 1.10, 2.02), ('r', 3.5, 4.42), ('r', 4.58, 5.46)]); skirting('kitchen', (5.57, XI, T, YI), [('l', 1.10, 4.36), ('l', 4.40, 5.40), ('r', 5.57, 8.5), ('g', 3.4, 6)]); skirting('kitchen', (5.69, 6.2, 2.08, 4.36), [('f', 5, 7), ('r', 5, 7), ('g', 2, 5)]); skirting('cloakroom', (4.51, 5.49, 2.09, 4.29), [('f', 4.58, 5.46)]); skirting('utility', (3.60, 5.49, 4.37, YI), [('r', 4.4, 5.44), ('g', 4.40, 5.32), ('l', 4.3, 6), ('f', 3.5, 4.42)])
    with group('ff_int'):
        z0 = H; e = ('ff_ext', 'brick'); z = lambda *q: tuple((a, b, F + c, F + d) for a, b, c, d in q); t = F + H
        wall('front wall', 'x', 0, T, 0, W, z0, t, z((1.18, 2.38, .75, 2.10), (4.12, 5.28, 1.33, 2.08), (6.34, 7.54, .75, 2.10)), 'brick', 'paint', 0, e); wall('rear wall', 'x', YI, D, 0, W, z0, t, z((1.19, 2.39, .80, 2.10), (4.02, 5.10, .80, 2.10), (6.73, 7.93, .80, 2.10)), 'paint', 'brick', 1, e); wall('left wall', 'y', 0, T, T, YI, z0, t, z((2.52, 3.72, .75, 2.10)), 'brick', 'paint', 0); wall('right wall', 'y', XI, W, T, YI, z0, t, (), 'paint', 'brick', 1)
        wall('bed1 wall', 'y', 3.52, 3.59, T, YI, F, t, z((5.10, 5.86, 0, 2.03))); wall('en-suite wall', 'x', 1.54, 1.62, T, 3.52, F, t, z((1.72, 2.46, 0, 2.03))); wall('wardrobe side', 'y', 1.47, 1.53, 1.62, 2.34, F, t); wall('wardrobe front', 'x', 2.34, 2.40, T, 1.53, F, t, z((.45, 1.41, 0, 2.03))); wall('bathroom wall', 'x', 2.23, 2.30, 3.59, 5.87, F, t, z((4.78, 5.54, 0, 2.03))); wall('bathroom bed2 wall', 'y', 5.80, 5.87, T, 2.23, F, t); wall('bed2 door wall', 'y', 5.56, 5.63, 2.30, 5.962, F, t, z((2.42, 3.18, 0, 2.03), (5.10, 5.86, 0, 2.03))); wall('bed3 bed2 wall', 'x', 3.58, 3.66, 5.63, XI, F, t); wall('cupboard side', 'y', 4.51, 4.58, 2.30, 3.55, F, t, z((2.42, 3.04, 0, 2.03))); wall('cupboard rear', 'x', 3.48, 3.55, 3.59, 4.51, F, t)
        kw = dict(cols=2, low=.36); window('front', 1.18, 2.38, F + .75, F + 2.10, room='en-suite', frosted=True, **kw); window('front', 4.12, 5.28, F + 1.33, F + 2.08, 2, 0, room='bathroom', frosted=True); window('front', 6.34, 7.54, F + .75, F + 2.10, room='bedroom-two', **kw); window('left', 2.52, 3.72, F + .75, F + 2.10, room='bedroom-one', **kw); window('rear', 1.19, 2.39, F + .80, F + 2.10, 2, 0, room='bedroom-one'); window('rear', 4.02, 5.10, F + .80, F + 2.10, 2, 0, room='landing'); window('rear', 6.73, 7.93, F + .80, F + 2.10, 2, 0, room='bedroom-three')
        door('y', 5.10, 5.86, 3.52, 3.59, 2.03, 1, -1, 86, F, 'bedroom-one'); door('y', 5.10, 5.86, 5.56, 5.63, 2.03, 1, 1, 86, F, 'bedroom-three'); door('y', 2.42, 3.18, 5.56, 5.63, 2.03, 1, 1, 86, F, 'bedroom-two'); door('x', 4.78, 5.54, 2.23, 2.30, 2.03, 0, -1, 0, F, 'bathroom', leaf=False); door('x', 1.72, 2.46, 1.54, 1.62, 2.03, 0, -1, 92, F, 'en-suite'); door('y', 2.42, 3.04, 4.51, 4.58, 2.03, 0, 1, 0, F, 'landing')
        with group('ff_int', 'bathroom'), at(5.518, 2.25, F, rad(-91)): put(leaf6, .714, 2.004)
        with group('ff_int', 'bedroom-one'):
            boxes('wardrobe frame', [(.40, .46, 2.40, 2.415, F, F + 2.08), (1.40, 1.46, 2.40, 2.415, F, F + 2.08), (.46, 1.40, 2.40, 2.415, F + 2.02, F + 2.08)], 'gloss', .003)
            with at(.455, 2.375, F): put(leaf6, .474, 2.02)
            with at(1.405, 2.375, F, pi): put(leaf6, .474, 2.02)
            note('Built-in wardrobe, double doors', 'estimated', 'seen at 772 s; not on the drawing')
        for r, *q in (('bedroom-one', T, 3.55, 1.58, YI + .05), ('landing', 4.51, 5.60, 2.27, YI + .05), ('landing', 3.55, 4.51, 4.97, YI + .05), ('bedroom-two', 5.60, XI, T, 3.62), ('bedroom-three', 5.60, XI, 3.62, YI + .05)): floor(r, *q, F, 'carpet')
        floor('en-suite', T, 3.52, T, 1.58, F + .001, 'vinyl_grey'); floor('bathroom', 3.55, 5.84, T, 2.265, F + .001, 'vinyl_oak')
        skirting('bedroom-one', (T, 3.52, 2.40, YI), [('g', 5.04, 5.92), ('f', .3, 1.53), ('f', 1.53, 3.6)], F); skirting('bedroom-one', (1.53, 3.52, 1.62, 2.40), [('f', 1.66, 2.52), ('r', 1, 4)], F); skirting('landing', (4.58, 5.56, 2.30, YI), [('l', 2.36, 3.10), ('l', 3.5, 6), ('g', 2.36, 3.24), ('g', 5.04, 5.92), ('f', 4.72, 5.60)], F); skirting('landing', (3.59, 4.58, 5.0, YI), [('l', 5.04, 5.92), ('f', 3, 5), ('g', 4, 6)], F); skirting('bedroom-two', (5.63, XI, 2.30, 3.58), [('l', 2.36, 3.24), ('f', 5, 9)], F); skirting('bedroom-two', (5.87, XI, T, 2.30), [('r', 5, 9)], F); skirting('bedroom-three', (5.63, XI, 3.66, YI), [('l', 5.04, 5.92)], F)
    ceiling([(T, 3.60, T, YI), (3.60, 4.51, T, 2.75), (3.60, 4.51, 4.99, YI), (4.51, XI, T, YI)], H, 'ff_int'); ceiling([(T, XI, T, YI)], F + H, 'roof')
    stairs(); outside(); roof(); site()

"""Building blocks for the house: materials, meshes, reusable objects, evidence tags. Metres everywhere."""
import bpy, math, os, random
from contextlib import contextmanager
from mathutils import Matrix as Mx, Vector as V, noise

HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'textures')
HI = os.environ.get('DETAIL', 'hi') == 'hi'                 # 'lo' makes the light copy for the web page
lod = lambda hi, lo: hi if HI else lo
S = {'T': Mx.Identity(4), 'grp': 'gf_int', 'room': '', 'rec': None}
MATS, CACHE, ITEMS = {}, {}, []
pi, sin, cos, rad = math.pi, math.sin, math.cos, math.radians


def lin(c): return tuple((x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c) + (1,)


# ------------------------------------------------------------------ materials: name -> settings
def mat(name, c=(200, 200, 200), rough=.6, metal=0, tex=None, size=(1, 1), bump=0, emit=None, spec=.5, sheen=0, coat=0, glass=0, noise_bump=0, noise_scale=60, tint=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    I['Base Color'].default_value = lin(c); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Specular IOR Level'].default_value = spec; I['Sheen Weight'].default_value = sheen; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08
    m.diffuse_color = lin(c); out = None
    if tex:
        u = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size[0], 1 / size[1], 1); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{tex}.jpg', check_existing=True)
        L.new(u.outputs['UV'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); out = t.outputs[0]
        if tint: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; q = [i for i in x.inputs if i.type == 'RGBA']; L.new(out, q[0]); q[1].default_value = (*tint, 1); out = next(o for o in x.outputs if o.type == 'RGBA')
        L.new(out, I['Base Color'])
        if bump: p = N.new('ShaderNodeBump'); p.inputs['Strength'].default_value = bump; p.inputs['Distance'].default_value = .004; L.new(t.outputs[0], p.inputs['Height']); L.new(p.outputs[0], I['Normal'])
    if noise_bump:
        u = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = noise_scale; L.new(u.outputs['Object'], n.inputs['Vector']); p = N.new('ShaderNodeBump'); p.inputs['Strength'].default_value = noise_bump; p.inputs['Distance'].default_value = .003; L.new(n.outputs[0], p.inputs['Height']); L.new(p.outputs[0], I['Normal'])
    if emit:                                                  # (day, dusk) strengths, switched by lights.py
        if out: L.new(out, I['Emission Color'])
        else: I['Emission Color'].default_value = lin(emit[2] if len(emit) > 2 else c)
        I['Emission Strength'].default_value = emit[0]; m['emit_day'], m['emit_dusk'] = emit[0], emit[1]
    if glass:                                                 # thin window glass: mostly clear, reflects at an angle
        N.remove(b); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = lin(c); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough; f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.45; lp = N.new('ShaderNodeLightPath'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(f.outputs[0], mu.inputs[0]); L.new(lp.outputs['Is Camera Ray'], mu.inputs[1]); ms = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(gl.outputs[0], ms.inputs[2])
        if glass < 1: df = N.new('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value = lin(c); m2 = N.new('ShaderNodeMixShader'); m2.inputs[0].default_value = glass; L.new(df.outputs[0], m2.inputs[1]); L.new(ms.outputs[0], m2.inputs[2]); ms = m2
        L.new(ms.outputs[0], o.inputs[0])
    MATS[name] = m; return m


def P(name):
    """The palette. Colours read from sharp frames, corrected for the camera's warm and cool swings."""
    if name in MATS: return MATS[name]
    p = dict(
        paint=dict(c=(214, 203, 188), rough=.75, noise_bump=.08, noise_scale=90), paint_hall=dict(c=(214, 202, 186), rough=.75), ceiling=dict(c=(243, 241, 236), rough=.85), gloss=dict(c=(240, 239, 235), rough=.32), cut=dict(c=(226, 222, 215), rough=.9),
        upvc=dict(c=(240, 241, 242), rough=.3), anthracite=dict(c=(56, 63, 74), rough=.42), black=dict(c=(24, 23, 24), rough=.38), black_gloss=dict(c=(14, 14, 15), rough=.12, coat=.6), espresso=dict(c=(34, 28, 27), rough=.33, coat=.25), render=dict(c=(222, 212, 188), rough=.9, noise_bump=.25, noise_scale=120),
        chrome=dict(c=(224, 226, 228), rough=.1, metal=1), brushed=dict(c=(178, 178, 176), rough=.32, metal=1), silver=dict(c=(206, 202, 196), rough=.18, metal=1), leaf_silver=dict(c=(204, 198, 188), rough=.3, metal=1, noise_bump=.5, noise_scale=30), bronze=dict(c=(132, 114, 88), rough=.32, metal=1), gold=dict(c=(206, 170, 96), rough=.25, metal=1), mirror=dict(c=(232, 235, 234), rough=.012, metal=1),
        frame_silver=dict(c=(150, 142, 132), rough=.26, metal=1), frame_gold=dict(c=(186, 160, 118), rough=.35, metal=1), champagne=dict(c=(176, 166, 150), rough=.4, metal=.55),
        glass=dict(c=(246, 250, 249), rough=.0, glass=1), frosted=dict(c=(226, 236, 240), rough=.2, glass=.35), clear=dict(c=(236, 242, 240), rough=.02, glass=1),
        carpet=dict(tex='carpet', size=(1.4, 1.4), rough=.96, noise_bump=.9, noise_scale=240, sheen=.2, spec=.1), tile_floor=dict(c=(214, 208, 198), rough=.13, coat=.3), vinyl_oak=dict(tex='vinyl_oak', size=(1.2, 1.2), rough=.42, bump=.12), vinyl_grey=dict(tex='vinyl_grey', size=(1.2, 1.2), rough=.42, bump=.12), mat=dict(c=(52, 46, 42), rough=.98, noise_bump=.8, noise_scale=200),
        tile_grey=dict(c=(150, 144, 136), rough=.3), tile_white=dict(c=(240, 240, 238), rough=.22, noise_bump=.7, noise_scale=26), grout=dict(c=(176, 170, 162), rough=.9), mosaic=dict(tex='mosaic', size=(.6, .6), rough=.25), mosaic_pale=dict(c=(206, 202, 198), rough=.2),
        cream=dict(c=(232, 226, 208), rough=.24, coat=.25), worktop=dict(tex='worktop', size=(.6, .6), rough=.1, coat=.5), laminate=dict(tex='laminate', size=(.7, .7), rough=.35), steel=dict(c=(176, 176, 174), rough=.24, metal=1), hob=dict(c=(12, 12, 13), rough=.05, coat=1), ceramic=dict(c=(246, 246, 244), rough=.08, coat=.4), acrylic=dict(c=(247, 247, 246), rough=.12, coat=.3),
        oak=dict(tex='oak', size=(.9, .9), rough=.45), rustic=dict(tex='vinyl_oak', size=(.7, .7), rough=.55, bump=.3), beech=dict(c=(190, 128, 66), rough=.4), pale_wood=dict(c=(214, 190, 156), rough=.5), wicker=dict(tex='wicker', size=(.30, .30), rough=.8, bump=.6), basket=dict(tex='wicker', size=(.12, .12), rough=.85, bump=.8, tint=(1.0, .8, .55)),
        sofa=dict(tex='linen_cream', size=(.35, .35), rough=.92, sheen=.3, spec=.2, bump=.15), taupe=dict(tex='linen_taupe', size=(.35, .35), rough=.92, sheen=.3, spec=.2, bump=.15), yellow=dict(tex='linen_yellow', size=(.4, .4), rough=.6, sheen=.3, bump=.1), charcoal=dict(tex='linen_charcoal', size=(.4, .4), rough=.85, sheen=.3, bump=.15), white=dict(tex='linen_white', size=(.5, .5), rough=.85, sheen=.2, bump=.08), plum=dict(tex='linen_plum', size=(.4, .4), rough=.7, sheen=.3, bump=.12), lilac=dict(c=(178, 158, 186), rough=.45, sheen=.4), navy=dict(c=(46, 50, 82), rough=.7, sheen=.3), grey_leather=dict(c=(142, 134, 126), rough=.32, coat=.25), blush=dict(c=(204, 194, 182), rough=.85),
        tweed=dict(tex='tweed', size=(.48, .48), rough=.95, sheen=.2, spec=.1, bump=.3), swirl=dict(tex='swirl', rough=.55, sheen=.3), gold_hex=dict(tex='gold_hex', rough=.6), quilt=dict(tex='quilt_grey', size=(1.0, 1.0), rough=.7, sheen=.3, bump=.9), quilt_white=dict(tex='quilt_white', size=(1.0, 1.0), rough=.85, bump=.3), throw=dict(tex='throw_zigzag', size=(1.1, 1.1), rough=.95, bump=.3), tri_teal=dict(tex='tri_teal', size=(.8, .8), rough=.85), tri_pink=dict(tex='tri_pink', size=(.8, .8), rough=.85), check=dict(tex='check_cream', size=(.3, .3), rough=.9), blind_blocks=dict(tex='blind_blocks', size=(.8, .8), rough=.9), blind_taupe=dict(tex='linen_taupe', size=(.3, .3), rough=.9, tint=(.8, .76, .7)), blind_dark=dict(c=(48, 40, 44), rough=.9), herringbone=dict(tex='herringbone', size=(.3, .3), rough=.95), towel_yellow=dict(tex='linen_yellow', size=(.1, .1), rough=.98, bump=.8), towel_grey=dict(tex='linen_charcoal', size=(.1, .1), rough=.98, bump=.8), towel_white=dict(tex='linen_white', size=(.1, .1), rough=.98, bump=.8),
        shade=dict(c=(240, 224, 196), rough=.9, emit=(1.0, 2.4, (255, 220, 172))), shade_white=dict(c=(238, 236, 230), rough=.9, emit=(.35, 1.6, (255, 226, 190))), shade_plum=dict(c=(74, 48, 62), rough=.45, sheen=.4, emit=(.05, .22, (170, 96, 104))), chair_dark=dict(c=(40, 40, 50), rough=.85, sheen=.25), shade_black=dict(c=(26, 25, 27), rough=.7), pleat=dict(c=(244, 236, 220), rough=.9, emit=(1.0, 2.6, (255, 224, 180))), bulb=dict(c=(255, 236, 205), emit=(9, 16, (255, 224, 180))), downlight=dict(c=(255, 240, 220), emit=(6, 14, (255, 232, 200))), porch_glow=dict(c=(250, 240, 220), emit=(.1, 9, (255, 222, 170))), candle=dict(c=(246, 243, 234), rough=.5), screen=dict(c=(70, 90, 96), rough=.2),
        brick=dict(tex='brick_buff', size=(1.8, 1.2), rough=.92, bump=.5), brick_red=dict(tex='brick_red', size=(1.8, 1.2), rough=.92, bump=.5), slate=dict(tex='slate', size=(2.4, 2.4), rough=.7, bump=.5), cladding=dict(tex='cladding_grain', size=(1.2, 1.2), rough=.75), grey_box=dict(c=(150, 156, 162), rough=.7), solar=dict(c=(26, 32, 58), rough=.12, coat=.8), lawn=dict(tex='lawn', size=(3, 3), rough=1, noise_bump=1, noise_scale=70, spec=.05), paving=dict(tex='paving', size=(1.2, 1.2), rough=.9), tarmac=dict(tex='tarmac', size=(2, 2), rough=.95), soil=dict(c=(74, 56, 44), rough=1, noise_bump=1, noise_scale=25), fence=dict(tex='oak', size=(1.2, 1.2), rough=.9, tint=(.92, .82, .74)), trellis=dict(c=(186, 146, 100), rough=.9), kerb=dict(c=(176, 172, 164), rough=.95), rail=dict(c=(22, 23, 25), rough=.45),
        leaf=dict(c=(70, 104, 46), rough=.7), leaf_dark=dict(c=(44, 72, 40), rough=.7), leaf_red=dict(c=(150, 96, 62), rough=.7), leaf_gold=dict(c=(176, 170, 74), rough=.7), lavender=dict(c=(126, 108, 168), rough=.8), twig=dict(c=(74, 58, 46), rough=.9), petal_white=dict(c=(248, 247, 240), rough=.6), petal_yellow=dict(c=(246, 214, 46), rough=.6), petal_pale=dict(c=(246, 236, 150), rough=.6), pasta=dict(c=(222, 188, 120), rough=.7), lemon=dict(c=(248, 196, 40), rough=.4), orange=dict(c=(238, 168, 44), rough=.45), garlic=dict(c=(238, 230, 214), rough=.6), soap=dict(c=(222, 176, 74), rough=.15), slate_grey=dict(c=(108, 110, 114), rough=.6), pink=dict(c=(214, 150, 142), rough=.6), sage=dict(c=(150, 176, 168), rough=.55), bear=dict(c=(238, 234, 224), rough=.95, noise_bump=.6, noise_scale=80), plastic_white=dict(c=(242, 242, 240), rough=.35), red=dict(c=(170, 40, 34), rough=.5), stone=dict(c=(168, 158, 146), rough=.7), art_white=dict(c=(246, 245, 241), rough=.8), placemat=dict(tex='placemat', rough=.7), vase_pattern=dict(tex='vase_pattern', rough=.35), marble=dict(c=(228, 224, 218), rough=.2))
    if name.startswith('art_') and name not in p: return mat(name, tex=name, rough=.6)
    return mat(name, **p[name])


# ------------------------------------------------------------------ objects
def collection(n):
    c = bpy.data.collections.get(n)
    if not c: c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c


def add(o):
    o['grp'], o['room'] = S['grp'], S['room']; o.matrix_world = S['T'] @ o.matrix_world; collection(S['grp']).objects.link(o)
    if S['rec'] is not None: S['rec'].append(o)
    return o


@contextmanager
def at(x=0, y=0, z=0, rz=0, rx=0, ry=0):
    k = S['T']; S['T'] = k @ Mx.Translation((x, y, z)) @ Mx.Rotation(rz, 4, 'Z') @ Mx.Rotation(ry, 4, 'Y') @ Mx.Rotation(rx, 4, 'X')
    try: yield
    finally: S['T'] = k


@contextmanager
def group(grp, room=''):
    k = S['grp'], S['room']; S['grp'], S['room'] = grp, room or S['room']
    try: yield
    finally: S['grp'], S['room'] = k


def put(fn, *a, x=0, y=0, z=0, rz=0, rx=0, ry=0, item=None, ev='estimated', why='', **kw):
    """Place a reusable object. The first call builds it, later calls share its meshes."""
    key = (fn.__name__, repr(a), repr(sorted(kw.items()))); T = S['T'] @ Mx.Translation((x, y, z)) @ Mx.Rotation(rz, 4, 'Z') @ Mx.Rotation(ry, 4, 'Y') @ Mx.Rotation(rx, 4, 'X'); made = []
    if key not in CACHE:
        keep, S['T'], old, S['rec'] = S['T'], Mx.Identity(4), S['rec'], []
        fn(*a, **kw); made, S['rec'], S['T'] = S['rec'], old, keep; CACHE[key] = [(o, o.matrix_world.copy()) for o in made]
        for o in made: o.matrix_world = T @ o.matrix_world
    else:
        for src, m in CACHE[key]:
            o = src.copy(); o.matrix_world = T @ m; o['grp'], o['room'] = S['grp'], S['room']; collection(S['grp']).objects.link(o); made.append(o)
    if S['rec'] is not None: S['rec'] += made
    p = T.translation
    if item:
        ITEMS.append((S['room'], item, ev, why, round(p.x, 2), round(p.y, 2), round(p.z, 2)))
        for o in made: o['item'], o['evidence'] = item, ev
    return made


def note(item, ev, why): ITEMS.append((S['room'], item, ev, why, None, None, None))


def mesh(name, vs, fs, m, uv=None, smooth=False, bevel=0, mi=None, sharp=0):
    """uv: list per vertex, or function(face index, vertex index, co) -> (u, v)."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); ms = m if isinstance(m, (list, tuple)) else [m]
    for k in ms: me.materials.append(P(k) if isinstance(k, str) else k)
    if mi: me.polygons.foreach_set('material_index', mi)
    me.update(); u = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            if uv is None: c, n = me.vertices[vi].co, p.normal; a = max(range(3), key=lambda i: abs(n[i])); u.data[li].uv = (c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.x, c.y)
            elif callable(uv): u.data[li].uv = uv(p.index, vi, me.vertices[vi].co)
            else: u.data[li].uv = uv[vi]
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if sharp: me.set_sharp_from_angle(angle=rad(sharp))
    o = add(bpy.data.objects.new(name, me))
    if bevel and HI: b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.modifiers.new('Normals', 'WEIGHTED_NORMAL').keep_sharp = True
    return o


FACES = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]      # front(-y) right back left top bottom


def box(name, x0, x1, y0, y1, z0, z1, m, bevel=.003, skip=()):
    vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return mesh(name, vs, [f for i, f in enumerate(FACES) if i not in skip], m, bevel=0 if skip else bevel)


def cbox(name, w, d, h, m, x=0, y=0, z=0, bevel=.003, **k): return box(name, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, m, bevel, **k)


def quad(name, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))): return mesh(name, p, [(0, 1, 2, 3)], m, list(uv))


def lathe(name, prof, m, n=None, x=0, y=0, z=0, sx=1, sy=1, smooth=True, sharp=42):
    n = n or lod(40, 14); k = len(prof); vs = [(x + sx * r * cos(2 * pi * i / n), y + sy * r * sin(2 * pi * i / n), z + h) for r, h in prof for i in range(n + 1)]; w = n + 1
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(k - 1) for i in range(n)]; uv = [(i / n, j / max(1, k - 1)) for j in range(k) for i in range(n + 1)]
    if prof[0][0] > 1e-4: fs.append(tuple(range(n))[::-1])
    if prof[-1][0] > 1e-4: fs.append(tuple((k - 1) * w + i for i in range(n)))
    return mesh(name, vs, fs, m, uv, smooth, sharp=sharp)


def ball(name, r, m, x=0, y=0, z=0, n=None, sz=1): n = n or lod(12, 6); return lathe(name, [(r * sin(pi * j / n) + 1e-5, -r * sz * cos(pi * j / n)) for j in range(n + 1)], m, lod(24, 10), x, y, z, sharp=0)


def cyl(name, r, h, m, x=0, y=0, z=0, n=None, r2=None, bevel=0): b = min(bevel, r * .5, h * .4); r2 = r if r2 is None else r2; return lathe(name, [(r - b, 0), (r, b), (r2, h - b), (r2 - b, h)] if b else [(r, 0), (r2, h)], m, n, x, y, z)


def tube(name, pts, r, m, n=None, closed=False, caps=True):
    """Round bar along a line of points. r may be a list."""
    n = n or lod(10, 6); pts = [V(p) for p in pts]; k = len(pts); R = r if isinstance(r, (list, tuple)) else [r] * k; vs, fs = [], []; up = None
    for i, p in enumerate(pts):
        a, b = (pts[(i - 1) % k], pts[(i + 1) % k]) if closed else (pts[max(0, i - 1)], pts[min(k - 1, i + 1)]); t = (b - a).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up); vs += [p + (up * cos(2 * pi * j / n) + s * sin(2 * pi * j / n)) * R[i] for j in range(n)]
    for i in range(k if closed else k - 1): q = (i + 1) % k; fs += [(i * n + j, i * n + (j + 1) % n, q * n + (j + 1) % n, q * n + j) for j in range(n)]
    if caps and not closed: fs += [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    return mesh(name, vs, fs, m, smooth=True, sharp=50)


def arc(cx, cy, r, a0, a1, n=8, z=0, plane='xy'):
    f = {'xy': lambda c, s: (cx + c, cy + s, z), 'xz': lambda c, s: (cx + c, z, cy + s), 'yz': lambda c, s: (z, cx + c, cy + s)}[plane]
    return [f(r * cos(a0 + (a1 - a0) * i / n), r * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def loft(name, rings, m, n=None, cap0=True, cap1=True, sharp=45):
    """Skin over superellipse rings (z, x, y, rx, ry, power): sanitary ware, bowls, padded shapes."""
    n = n or lod(48, 20); vs = []
    for z, x, y, rx, ry, p in rings:
        for i in range(n): a = 2 * pi * i / n; c, s = cos(a), sin(a); k = (abs(c) ** p + abs(s) ** p) ** (-1 / p); vs.append((x + rx * c * k, y + ry * s * k, z))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    if cap0: fs.append(tuple(range(n))[::-1])
    if cap1: fs.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    return mesh(name, vs, fs, m, smooth=True, sharp=sharp)


def soft(name, w, d, h, m, x=0, y=0, z=0, r=.05, puff=0, side=0, n=None, seed=0):
    """Upholstered block: rounded edges, crowned top, slightly bellied sides. Sits on z."""
    n = n or lod(12, 5); H = (w / 2, d / 2, h / 2); r = min(r, *H); vs, fs, uv = [], [], []
    t = [-1 + 2 * i / n for i in range(n + 1)]; t = [math.copysign(abs(q) ** .72, q) for q in t]
    for ax in range(3):
        for sg in (-1, 1):
            a, b = (ax + 1) % 3, (ax + 2) % 3; base = len(vs)
            for i in range(n + 1):
                for j in range(n + 1):
                    q = [0, 0, 0]; q[ax] = sg * H[ax]; q[a] = t[i] * H[a]; q[b] = t[j] * H[b]; c = [max(-(H[k] - r), min(H[k] - r, q[k])) for k in range(3)]; e = [q[k] - c[k] for k in range(3)]; l = math.sqrt(sum(v * v for v in e)) or 1; q = [c[k] + e[k] / l * r for k in range(3)]
                    fx, fy, fz = (1 - (q[k] / H[k]) ** 2 for k in range(3)); q[2] += math.copysign(1, q[2]) * (puff if q[2] > 0 else puff * .2) * max(0, fx * fy) ** .6 * (abs(q[2]) / H[2]); q[0] += math.copysign(side, q[0]) * max(0, fy * fz) * abs(q[0]) / H[0]; q[1] += math.copysign(side, q[1]) * max(0, fx * fz) * abs(q[1]) / H[1]
                    vs.append((x + q[0], y + q[1], z + H[2] + q[2])); uv.append((q[a], q[b]) if ax == 2 else (q[0] if ax == 1 else q[1], q[2]))
            for i in range(n):
                for j in range(n): f = [base + i * (n + 1) + j, base + (i + 1) * (n + 1) + j, base + (i + 1) * (n + 1) + j + 1, base + i * (n + 1) + j + 1]; fs.append(f if sg > 0 else f[::-1])
    o = mesh(name, vs, fs, m, uv, True); weld(o); return o


def weld(o, d=.0004):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bm.to_mesh(o.data); bm.free()


def pillow(w, h, t, m, pipe=None, chop=0, seed=0, back=None, ear=.055):
    """Scatter cushion, width along x, height along z, front towards -y, bottom edge on z = 0."""
    n = lod(22, 9); vs, uv, ix, fs, mi = [], [], {}, [], []
    def pos(u, v, s):
        k = (max(0, 1 - abs(u) ** 2.6) * max(0, 1 - abs(v) ** 2.6)) ** .55; d = chop * math.exp(-(abs(u) / .44) ** 1.6) * max(0, (v + .2) / 1.2) ** 1.6
        wr = .006 * noise.noise(V((u * 3 + seed, v * 3, s * 2 + seed))) * k
        return (w / 2 * u * (1 - ear * (1 - v * v) * abs(u) ** 3), s * (t / 2 * k * (1 - .55 * d / max(chop, 1e-6) * (chop > 0)) + wr), h / 2 + h / 2 * v * (1 - ear * (1 - u * u) * abs(v) ** 3) - d)
    for s in (-1, 1):
        for j in range(n + 1):
            for i in range(n + 1):
                e = i in (0, n) or j in (0, n)
                if e and s > 0: ix[s, i, j] = ix[-1, i, j]; continue
                u, v = -1 + 2 * i / n, -1 + 2 * j / n; ix[s, i, j] = len(vs); vs.append(pos(u, v, s)); uv.append(((u + 1) / 2 * (1 if pipe != 'm' else w), (v + 1) / 2))
        for j in range(n):
            for i in range(n): f = (ix[s, i, j], ix[s, i + 1, j], ix[s, i + 1, j + 1], ix[s, i, j + 1]); fs.append(f if s < 0 else f[::-1]); mi.append(1 if s > 0 and back else 0)
    mesh('cushion', vs, fs, [m, back] if back else m, uv, True, mi=mi)
    if pipe and pipe != 'm':
        q = [(i, 0) for i in range(n)] + [(n, i) for i in range(n)] + [(n - i, n) for i in range(n)] + [(0, n - i) for i in range(n)]; tube('piping', [vs[ix[-1, i, j]] for i, j in q], .0028, pipe, lod(6, 3), closed=True)


def drape(name, w, l, m, side=.45, foot=.45, r=.045, amp=.022, seed=0, uv0=(0, 0), crown=.02, head=0, zmin=None):
    """Cloth over a bed: w along x (centred), l along y from the head (y = 0) to the foot. Hangs down on both sides and at the foot. Top at z = 0."""
    st = lod(.028, .075); nx, ny = max(6, int((w + 2 * side) / st)), max(6, int((l + foot + head) / st)); vs, uv = [], []
    out = lambda e: r * sin(min(e / r, pi / 2)) if e > 0 else 0
    down = lambda e: (r * (1 - cos(min(e / r, pi / 2))) + max(0, e - r * pi / 2)) if e > 0 else 0
    for j in range(ny + 1):
        for i in range(nx + 1):
            p, q = -(w / 2 + side) + (w + 2 * side) * i / nx, -head + (l + foot + head) * j / ny; ex, ey = max(0, abs(p) - (w / 2 - r)), max(0, q - (l - r)); e = math.hypot(ex, ey); sg = 1 if p >= 0 else -1; cx, cy = (ex / e, ey / e) if e else (0, 0)
            al = (q if ey == 0 else l + math.atan2(ey, ex + 1e-9) * .3) if ex > 0 else 7 + p; f = amp * min(1, max(0, e - r) / .22) * (sin(2 * pi * al / .27 + sg + seed + 2.2 * noise.noise(V((al * 2, sg, seed)))) + .35 * sin(2 * pi * al / .11 + seed)); o = out(e) + (f + amp * .9 * min(1, max(0, e - r) / .22) if e > r else 0)
            z = -down(e) + (crown * (1 - (p / (w / 2)) ** 2) if e == 0 else 0) + .006 * noise.noise(V((p * 4, q * 4, seed + 3)))
            if zmin is not None and z < zmin: o += (zmin - z) * .6; z = zmin + .004 * noise.noise(V((p * 9, q * 9, 1)))
            vs.append((sg * (min(abs(p), w / 2 - r) + o * cx) if ex else p, min(q, l - r) + o * cy if ey else q, z)); uv.append((p + uv0[0], q + uv0[1]))
    k = nx + 1; fs = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(ny) for i in range(nx)]
    o = mesh(name, vs, fs, m, uv, True)
    if HI: s = o.modifiers.new('Solid', 'SOLIDIFY'); s.thickness = .008; s.offset = 1
    return o


def curtain(w, h, m, waves=6, seed=0, flare=1.25, depth=.045):
    """One pinch-pleated curtain, hanging from z = 0 down to -h, w wide at the top, in the x-z plane."""
    nu, nv = waves * lod(16, 7), lod(30, 7); r = random.Random(seed); n = waves + 2; ph, am, dr = [[r.uniform(a, b) for _ in range(n)] for a, b in ((-.16, .16), (.65, 1.3), (-.25, .25))]; vs, uv = [], []
    for j in range(nv + 1):
        t = (j / nv) ** 1.5; d = h * t; z = -d; pin = math.exp(-((d - .105) / .035) ** 2); hd = max(0, 1 - d / .20); k = (.62 * hd + (1 - hd) * min(1, .40 + d / .60)) * (1 - .62 * pin)       # a fanned heading, pinched at 10 cm, opening into soft folds
        for i in range(nu + 1):
            u = i / nu; x = u * waves; c = min(int(x), waves - 1); f = x - c; e = f * f * (3 - 2 * f); mix = lambda q: q[c] * (1 - e) + q[c + 1] * e; ww = w * (1 + (flare - 1) * t ** 1.1) * (1 - .07 * pin); s = cos(2 * pi * (x + mix(ph) + mix(dr) * t)); s = s * (1 - .55 * hd) + max(hd * .5, pin) * .9 * (abs(s) ** 6) * (1 if s > 0 else -.25)
            vs.append(((u - .5) * ww + .012 * sin(2.4 * t + seed + u * 5) * t, -depth * mix(am) * k * s, z)); uv.append((u * w * 2.1, h - d))
    q = nu + 1; mesh('curtain', vs, [(j * q + i, (j + 1) * q + i, (j + 1) * q + i + 1, j * q + i + 1) for j in range(nv) for i in range(nu)], m, uv, True)


# ------------------------------------------------------------------ leaves and flowers as one mesh each
class Bits:
    def __init__(s): s.v, s.f, s.i = [], [], []
    def leaf(s, p, d, l, w, k=0, up=V((0, 0, 1)), cup=.15):
        d = V(d).normalized(); sd = d.cross(up); sd = (sd if sd.length > .01 else d.orthogonal()).normalized(); n = sd.cross(d); b = len(s.v); p = V(p)
        s.v += [p, p + d * l * .5 + sd * w / 2 - n * l * cup, p + d * l, p + d * l * .5 - sd * w / 2 - n * l * cup, p + d * l * .5]; s.f += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]; s.i += [k] * 4
    def flower(s, p, d, r, k, n=5):
        d = V(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
        for i in range(n): t = 2 * pi * i / n; s.leaf(p, (a * cos(t) + b * sin(t)) + d * .35, r, r * 1.25, k, d, -.10)
    def stem(s, pts, r, k):
        for a, b in zip(pts, pts[1:]):
            a, b = V(a), V(b); t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); n = len(s.v)
            for q in (a, b): s.v += [q + (u * cos(2 * pi * i / 3) + w * sin(2 * pi * i / 3)) * r for i in range(3)]
            s.f += [(n + i, n + (i + 1) % 3, n + 3 + (i + 1) % 3, n + 3 + i) for i in range(3)]; s.i += [k] * 3
    def done(s, name, mats): return mesh(name, s.v, s.f, mats, smooth=False, mi=s.i)


# ------------------------------------------------------------------ lights
def light(kind, x, y, z, day, dusk, color=(1, .80, .56), size=.05, aim=(0, 0, -1), spread=180, blend=.6, shape='DISK', sy=None, name='light'):
    d = bpy.data.lights.new(name, kind); day *= .5; d.color = color; d.energy = day
    if kind == 'AREA': d.shape = shape; d.size = size; d.spread = rad(spread); d.size_y = sy or size
    elif kind == 'SPOT': d.spot_size = rad(spread); d.spot_blend = blend; d.shadow_soft_size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); o.matrix_world = Mx.Translation((x, y, z)) @ V(aim).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); o['day'], o['dusk'] = day, dusk; o.visible_camera = o.visible_glossy = False; return add(o)

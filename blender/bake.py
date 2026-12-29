"""blender -b house_lo.blend -P bake.py -- OUT
Joins each part of the house (outside, ground floor, first floor), throws away faces nobody can see, unwraps it, and writes the mesh
as small binary files for the page. light.py then bakes day and dusk light into one picture per part."""
import bpy, bmesh, sys, os, json, math, time, random, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; only = a[1:]; os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *q: print(f'[{time.time() - T0:5.0f}s]', *q, flush=True)
SETS = {'site': (['site'], []), 'ext': (['gf_ext', 'ff_ext', 'roof'], []), 'gf': (['gf_int'], ['ff_int', 'ff_ext', 'ff_glass', 'roof']), 'ff': (['ff_int'], ['roof'])}; GLASS = ['gf_glass', 'ff_glass']
s = bpy.context.scene; C = bpy.data.collections; dg = bpy.context.evaluated_depsgraph_get()
UP = ('downlight', 'ceiling speaker', 'smoke alarm', 'chandelier', 'crystals', 'bulb', 'ceiling rose', 'globe', 'arm', 'drop', 'bell', 'pleated shade', 'diffuser', 'flex')
for g, up, z in (('gf_int', 'ff_int', 1.6), ('ff_int', 'roof', 4.2)):  # whatever hangs from a ceiling lifts with that ceiling
    for o in [o for o in C[g].objects if o.type == 'MESH' and o.name.split('.')[0] in UP + ('downlight ring', 'downlight lamp', 'chandelier arm') and o.matrix_world.translation.z > z]: C[g].objects.unlink(o); C[up].objects.link(o)
for o in [o for o in C['ff_ext'].objects if o.name.startswith('porch')]: C['ff_ext'].objects.unlink(o); C['gf_ext'].objects.link(o)
objs = lambda g: [o for o in C[g].objects if o.type == 'MESH' and not o.hide_render]


def join(name, groups):
    bm = bmesh.new(); mats = []; uvl = bm.loops.layers.uv.new('UVMap'); part = bm.faces.layers.int.new('part')
    for gi, g in enumerate(groups):
        for o in objs(g):
            e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world; flip = M.determinant() < 0; vs = [bm.verts.new(M @ v.co) for v in me.vertices]; src = me.uv_layers.active; ms = [sl.material for sl in o.material_slots] or [None]; ids = []
            for m in ms:
                if m not in mats: mats.append(m)
                ids.append(mats.index(m))
            for p in me.polygons:
                li = list(p.loop_indices); li = li[::-1] if flip else li
                try: f = bm.faces.new([vs[me.loops[i].vertex_index] for i in li])
                except ValueError: continue
                f.material_index = ids[min(p.material_index, len(ids) - 1)]; f.smooth = p.use_smooth; f[part] = gi
                if src:
                    for l, i in zip(f.loops, li): l[uvl].uv = src.data[i].uv
            e.to_mesh_clear()
    # one piece per flat surface: no hairline gaps where small wall panels meet
    v = [q for q in bm.verts if q.link_faces and not any(f.smooth for f in q.link_faces)]; bmesh.ops.remove_doubles(bm, verts=v, dist=2e-5); f = [f for f in bm.faces if not f.smooth]; bmesh.ops.dissolve_limit(bm, angle_limit=.002, use_dissolve_boundaries=False, verts=list({q for g in f for q in g.verts}), edges=[e for e in {q for g in f for q in g.edges} if len(e.link_faces) == 2 and not any(g.smooth for g in e.link_faces) and e.link_faces[0][part] == e.link_faces[1][part]], delimit={'MATERIAL', 'UV'})
    return bm, mats


def cull(bm, name, mats, blockers):
    """Drop faces that no camera above the ground could see with the lid off, and turn round the ones seen only from behind."""
    vs, ps = [], []
    for b in blockers:
        n = len(vs); b.verts.index_update(); vs += [v.co.copy() for v in b.verts]; ps += [[n + v.index for v in f.verts] for f in b.faces]
    tree = BVHTree.FromPolygons(vs, ps); r = random.Random(1); D = [V((math.cos(t) * math.cos(e), math.sin(t) * math.cos(e), math.sin(e))) for e in map(math.radians, (6, 18, 32, 48, 66, 85)) for t in (2 * math.pi * (k + r.random()) / 10 for k in range(10))]; kill = []; back = []
    bm.normal_update()
    for f in bm.faces:
        if mats[f.material_index] and mats[f.material_index].name.startswith('ceiling'): continue
        c = f.calc_center_median(); n = f.normal; pts = [c] + ([c.lerp(v.co, .85) for v in f.verts] if f.calc_area() > .02 else [])
        seen = lambda s: any(n.dot(d) * s > .03 and tree.ray_cast(p + n * (.0015 * s), d, 60)[0] is None for p in pts for d in D)
        if seen(1): continue
        (back if seen(-1) else kill).append(f)
    bmesh.ops.reverse_faces(bm, faces=back)
    t = len(bm.faces); bmesh.ops.delete(bm, geom=kill, context='FACES'); log(name, 'faces', t, '->', len(bm.faces), 'turned', len(back))


bms = {}
for n, (g, h) in SETS.items(): bms[n] = join(n, g)
glass = join('glass', GLASS); log('joined', {k: len(b[0].faces) for k, b in bms.items()})
if not only or 'nocull' not in only:
    keep = {'gf': ['gf', 'out_gf'], 'ff': ['ff', 'out_ff'], 'out': ['out']}
    sub = lambda gs: join('x', gs)[0]
    cull(bms['gf'][0], 'gf', bms['gf'][1], [bms['gf'][0], sub(['gf_ext'])]); cull(bms['ff'][0], 'ff', bms['ff'][1], [bms['ff'][0], sub(['ff_ext'])]); cull(bms['ext'][0], 'ext', bms['ext'][1], [bms['ext'][0], bms['site'][0]]); cull(bms['site'][0], 'site', bms['site'][1], [bms['site'][0], bms['ext'][0]])

obs = {}; BIG = {'lawn': .45, 'grass': .4, 'tarmac': .4, 'soil': .6, 'ceiling': .35, 'paving': .8}
def getuv(me): u = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['bake'].data.foreach_get('uv', u); return u.reshape(-1, 2)      # look the layer up each time: edit mode moves it
def setuv(me, u): me.uv_layers['bake'].data.foreach_set('uv', u.astype('f').ravel()); me.update()
def edit(*ops):
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); r = [f() for f in ops]; bpy.ops.object.mode_set(mode='OBJECT'); return r
for n, (bm, mats) in bms.items():
    me = bpy.data.meshes.new('bake_' + n); bm.to_mesh(me); o = bpy.data.objects.new('bake_' + n, me); s.collection.objects.link(o); [me.materials.append(m) for m in mats]; obs[n] = o; me.uv_layers.new(name='bake'); me.uv_layers.active = me.uv_layers['bake']; me.uv_layers['UVMap'].active_render = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    edit(lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False), lambda: bpy.ops.uv.average_islands_scale())
    k = np.array([next((v for q, v in BIG.items() if m and m.name.startswith(q)), 1.) for m in mats]); mi = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi); lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt); setuv(me, getuv(me) * np.repeat(k[mi], lt)[:, None])      # some surfaces need fewer pixels
    edit(lambda: bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=1.0 / 2048, shape_method='CONCAVE' if n == 'ext' else 'AABB'))
    u = getuv(me); lo, hi = u.min(0), u.max(0); u = (u - lo) / (hi - lo).max() * .998 + .001; setuv(me, u); me.calc_loop_triangles(); ti = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', ti); q = u[ti].reshape(-1, 3, 2); A = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() / 2; ar = sum(f.area for f in me.polygons); log(n, 'unwrapped, box', (hi - lo).round(3), f'filled {A:.0%}, area {ar:.0f} m2, {math.sqrt(A * 4096 ** 2 / ar):.0f} px per m at 4096')


def export(name, me, uvname=None):
    me.calc_loop_triangles(); L = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', L); vi = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); uv = np.zeros((len(me.loops), 2), 'f')
    if uvname: b = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[uvname].data.foreach_get('uv', b); uv = b.reshape(-1, 2)
    p = co[vi[L]]; u = uv[L]; lo = np.floor(p.min(0) * 10) / 10; sc = float((p.max(0) - lo).max()) / 65535; q = np.round((p - lo) / sc).astype('u2'); w = np.round(u * 65535).astype('u2'); key = np.concatenate([q, w], 1); un, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); inv = inv[(inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2])]
    first = np.full(len(un), 1 << 30); np.minimum.at(first, inv.ravel(), np.arange(inv.size)); o = np.argsort(first); r = np.empty(len(o), 'i'); r[o] = np.arange(len(o)); un = un[o]; inv = r[inv]; nv = int((first < (1 << 30)).sum()); un = un[:nv]
    with open(f'{OUT}/{name}.bin', 'wb') as f: f.write(np.pad(un[:, :3], ((0, 0), (0, 1))).astype('<u2').tobytes()); f.write(un[:, 3:].astype('<u2').tobytes()); f.write(inv.astype('<u4').tobytes())
    log(name, nv, 'vertices', len(inv), 'triangles'); return dict(v=nv, t=len(inv), lo=[float(x) for x in lo], s=sc)


info = {n: export(n, o.data, 'bake') for n, o in obs.items() if n != 'ext'}
for gi, g in enumerate(SETS['ext'][0]):                        # one picture, but separate meshes so the lid can lift
    me = obs['ext'].data.copy(); bm = bmesh.new(); bm.from_mesh(me); p = bm.faces.layers.int['part']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[p] != gi], context='FACES'); bm.to_mesh(me); info[g] = export(g, me, 'bake')
for g in GLASS: bm, _ = join(g, [g]); me = bpy.data.meshes.new(g); bm.to_mesh(me); info[g] = export(g, me)
json.dump(info, open(f'{OUT}/mesh.json', 'w')); log('bytes', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if f.endswith('.bin')))
for n, o in obs.items(): o['shows'] = SETS[n][0]; o['hides'] = SETS[n][1]
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bake.blend', compress=True); log('saved')

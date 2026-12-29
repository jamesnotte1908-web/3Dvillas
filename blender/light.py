"""blender -b OUT/bake.blend -P light.py -- OUT SIZE SPP set-mode ...      e.g. gf-day ff-dusk gf-albedo gf-normal. Writes OUT/<set>-<mode>.npy, linear light in the unwrapped layout."""
import bpy, sys, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lights
a = sys.argv[sys.argv.index('--') + 1:]; OUT, SIZE, SPP = a[0], int(a[1]), int(a[2]); s = bpy.context.scene; c = s.cycles; s.render.engine = 'CYCLES'; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = False; c.max_bounces = 6; c.diffuse_bounces = 4; c.glossy_bounces = 2; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False; c.use_denoising = False; c.use_light_tree = True
bpy.context.view_layer.cycles.use_denoising = False; b = s.render.bake; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = True; b.target = 'IMAGE_TEXTURES'
for j in a[3:]:
    n, mode = j.split('-'); t = time.time(); o = bpy.data.objects['bake_' + n]; lights.setup(mode if mode in lights.MODES else 'day'); c.samples = SPP if mode in lights.MODES else 2; off = set(o['shows']) | set(o['hides'])
    for k in bpy.data.collections: k.hide_render = k.name in off
    for k in bpy.data.objects:
        if k.name.startswith('bake_'): k.hide_render = k.hide_viewport = k is not o
    # lamps belong to the hidden part's collection: put them back while it is being lit
    lamps = [k for g in o['shows'] for k in bpy.data.collections[g].objects if k.type == 'LIGHT'] if n in ('gf', 'ff') else []; tmp = bpy.data.collections.new('lamps'); s.collection.children.link(tmp); [tmp.objects.link(k) for k in lamps]
    im = bpy.data.images.new(j, SIZE, SIZE, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'
    for m in o.data.materials:
        if not m: continue
        N = m.node_tree.nodes; q = N.get('BAKE') or N.new('ShaderNodeTexImage'); q.name = 'BAKE'; q.image = im
        for x in N: x.select = False
        q.select = True; N.active = q
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}) if mode == 'albedo' else bpy.ops.object.bake(type='NORMAL', normal_space='OBJECT') if mode == 'normal' else bpy.ops.object.bake(type='COMBINED'); x = np.empty(SIZE * SIZE * 4, 'f'); im.pixels.foreach_get(x); np.save(f'{OUT}/{j}.npy', x.reshape(SIZE, SIZE, 4)[::-1].astype('f2')); bpy.data.images.remove(im); s.collection.children.unlink(tmp); bpy.data.collections.remove(tmp); print(f'BAKED {j} {time.time() - t:.0f} s', flush=True)

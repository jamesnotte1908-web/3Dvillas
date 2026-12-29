"""Day and dusk: sky, sun, lamps, window portals."""
import bpy, math
from mathutils import Vector as V
import os
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures')
MODES = {'day': dict(sky='sky_day', seen=1.15, light=2.8, sun=6.0, sun_dir=(-.50, -.66, .56), sun_col=(1, .94, .85), angle=1.6), 'dusk': dict(sky='sky_dusk', seen=.55, light=.42, sun=0, sun_dir=(-.8, .4, .2), sun_col=(1, .6, .4), angle=6)}


def setup(mode, portals=None):
    m = MODES[mode]; s = bpy.context.scene; w = bpy.data.worlds.get('Sky') or bpy.data.worlds.new('Sky'); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f"{TEX}/{m['sky']}.jpg", check_existing=True); lp = N.new('ShaderNodeLightPath'); mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = m['light']; mr.inputs['To Max'].default_value = m['seen']
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(lp.outputs['Is Glossy Ray'], mx.inputs[1]); L.new(mx.outputs[0], mr.inputs['Value']); L.new(e.outputs[0], b.inputs[0]); L.new(mr.outputs[0], b.inputs[1]); L.new(b.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    for k in [o for o in bpy.data.objects if o.name.startswith(('Sun', 'Portal'))]: bpy.data.objects.remove(k)
    if m['sun']: d = bpy.data.lights.new('Sun', 'SUN'); d.energy = m['sun']; d.color = m['sun_col']; d.angle = math.radians(m['angle']); q = bpy.data.objects.new('Sun', d); q.rotation_euler = V(m['sun_dir']).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(q)
    for k in bpy.data.materials:
        if 'emit_day' in k: next(n for n in k.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = k[f'emit_{mode}']
    for k in bpy.data.objects:
        if k.type == 'LIGHT' and mode in k.keys(): k.data.energy = k[mode]
    for x, y, z, sx, sy, n in portals or (): d = bpy.data.lights.new('Portal', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = sx, sy; d.cycles.is_portal = True; q = bpy.data.objects.new('Portal', d); q.matrix_world = q.matrix_world.Translation((x, y, z)) @ V(n).to_track_quat('-Z', 'Z').to_matrix().to_4x4(); s.collection.objects.link(q)


# window openings used as portals: room -> (centre, width, height, inward direction)
def _f(a, b, z0, z1, side):
    c, w, h, z = (a + b) / 2, b - a, z1 - z0, (z0 + z1) / 2
    return {'front': (c, .02, z, w, h, (0, 1, 0)), 'rear': (c, 6.27, z, w, h, (0, -1, 0)), 'left': (-.40, c, z, w, h, (1, 0, 0))}[side]
F = 2.54
PORTALS = {'living-room': [_f(.9, 2.66, .45, 2.09, 'front'), _f(1.15, 2.61, 0, 2.06, 'rear'), _f(2.51, 3.73, .62, 2.08, 'left')], 'kitchen': [_f(6.1, 7.86, .45, 2.09, 'front'), _f(6.4, 7.6, 1.07, 2.09, 'rear'), _f(4.04, 5.34, 0, 2.2, 'front')], 'hall': [_f(4.04, 5.34, 0, 2.2, 'front'), _f(6.1, 7.86, .45, 2.09, 'front'), _f(.9, 2.66, .45, 2.09, 'front')], 'cloakroom': [_f(4.04, 5.34, 0, 2.2, 'front')], 'utility': [_f(4.47, 5.37, 0, 2.08, 'rear'), _f(6.4, 7.6, 1.07, 2.09, 'rear')],
           'landing': [_f(4.02, 5.10, F + .8, F + 2.1, 'rear')], 'bedroom-one': [_f(1.19, 2.39, F + .8, F + 2.1, 'rear'), _f(2.52, 3.72, F + .75, F + 2.1, 'left'), _f(1.18, 2.38, F + .75, F + 2.1, 'front')], 'en-suite': [_f(1.18, 2.38, F + .75, F + 2.1, 'front'), _f(2.52, 3.72, F + .75, F + 2.1, 'left')], 'bathroom': [_f(4.12, 5.28, F + 1.33, F + 2.08, 'front')], 'bedroom-two': [_f(6.34, 7.54, F + .75, F + 2.1, 'front')], 'bedroom-three': [_f(6.73, 7.93, F + .8, F + 2.1, 'rear')]}

"""blender -b house.blend -P render.py -- OUT JOB [JOB ...]      each job is JSON:
 {"name":..., "mode":"day|dusk", "kind":"pano|persp|ortho|video", "pos":[x,y,z], ... , "w":, "h":, "spp":, "hide":[groups], "room":...}
Writes linear light as OUT/name.npy (half floats); tone.py turns it into a picture."""
import bpy, sys, os, json, math, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lights
from mathutils import Matrix as M, Vector as V
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; os.makedirs(OUT, exist_ok=True); s = bpy.context.scene; r = s.render; c = s.cycles; r.engine = 'CYCLES'; c.device = 'CPU'; r.threads_mode = 'AUTO'; r.use_persistent_data = True
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 4; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 0; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; c.blur_glossy = 1
s.view_settings.view_transform = 'Raw' if 'Raw' in [i.name for i in type(s.view_settings).bl_rna.properties['view_transform'].enum_items] else 'Standard'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'
jobs = [json.loads(j) for j in a[1:]] if not a[1].endswith('.json') else json.load(open(a[1])); cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam; d = cam.data; d.clip_start = .03; d.clip_end = 300
for j in jobs:
    path = f"{OUT}/{j['name']}.npy"
    if os.path.exists(path) and not j.get('force'): print('HAVE', j['name'], flush=True); continue
    t = time.time(); lights.setup(j['mode'], lights.PORTALS.get(j.get('room')) if j['kind'] in ('pano', 'video') and j.get('room') in lights.PORTALS and j.get('portals', 1) else None)
    hide = set(j.get('hide', []))
    for k in bpy.data.collections: k.hide_render = k.name in hide
    for k in bpy.data.objects:
        if k.name.startswith(('ceiling',)) and 'no_ceiling' in j: k.hide_render = True
    for k in bpy.data.objects:
        if k.type == 'LIGHT' and 'day' in k.keys(): z = k.matrix_world.translation.z; k.hide_render = bool(j.get('lz')) and not j['lz'][0] <= z <= j['lz'][1]
    for k in bpy.data.objects:
        if k.type == 'MESH' and k.matrix_world.translation.z > 1.6: k.hide_render = k.name.split('.')[0] in j.get('hide_names', ())
    r.resolution_x, r.resolution_y, r.resolution_percentage = j['w'], j['h'], 100; c.samples = j.get('spp', 48); c.adaptive_threshold = j.get('noise', .03); c.adaptive_min_samples = j.get('min', 12); c.max_bounces, c.diffuse_bounces, c.glossy_bounces = j.get('b', (8, 5, 4)); k = j['kind']
    if k == 'pano': d.type = 'PANO'; d.panorama_type = 'EQUIRECTANGULAR'; cam.matrix_world = M.Translation(j['pos']) @ M.Rotation(math.radians(j.get('yaw', 0)), 4, 'Z') @ M.Rotation(math.pi / 2, 4, 'X')
    elif k == 'ortho': d.type = 'ORTHO'; d.ortho_scale = j['scale']; cam.matrix_world = M.Translation(j['pos'])
    elif k == 'persp': d.type = 'PERSP'; d.sensor_fit = 'HORIZONTAL'; d.angle = math.radians(j.get('fov', 50)); cam.matrix_world = M.Translation(j['pos']) @ (V(j['look']) - V(j['pos'])).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    elif k == 'video':                                       # solved phone camera: pixel radius = f (th + k1 th^3 + k2 th^5)
        f, k1, k2, asp = j['K']; W, H = j['w'], j['h']; sc = W / j['size'][0]; f *= sc; mm = 36 / W; d.type = 'PANO'; d.panorama_type = 'FISHEYE_LENS_POLYNOMIAL'; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; th = np.linspace(0, 1.35, 200); rr = f * (th + k1 * th ** 3 + k2 * th ** 5) * mm; A = np.stack([rr, rr ** 2, rr ** 3, rr ** 4], 1); q = np.linalg.lstsq(A, th, rcond=None)[0]; d.fisheye_fov = math.radians(170); d.fisheye_polynomial_k0 = 0
        for i in range(4): setattr(d, f'fisheye_polynomial_k{i + 1}', -q[i])
        y, p, ro = (math.radians(v) for v in j['pose'][3:]); fw = V((math.cos(y) * math.cos(p), math.sin(y) * math.cos(p), math.sin(p))); rt = V((math.sin(y), -math.cos(y), 0)); up = rt.cross(fw); R = math.cos(ro) * rt + math.sin(ro) * up; U = -math.sin(ro) * rt + math.cos(ro) * up; cam.matrix_world = M.Translation(j['pose'][:3]) @ M((R, U, -fw)).transposed().to_4x4()
    r.film_transparent = k == 'ortho'; r.filepath = path[:-4] + '.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath); x = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(x); np.save(path, x.reshape(im.size[1], im.size[0], -1)[::-1].astype(np.float16)); bpy.data.images.remove(im); os.remove(r.filepath); print(f"DONE {j['name']} {time.time() - t:.0f} s", flush=True)

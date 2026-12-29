"""blender -b -P build.py -- out.blend     (DETAIL=lo for the web copy, ONLY=shell to skip the furniture)"""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t = time.time()
import bpy; bpy.ops.wm.read_homefile(use_empty=True)
from hkit import *; import shell
shell.build()
if os.environ.get('ONLY') != 'shell': import rooms; rooms.build()
bpy.context.scene.unit_settings.system = 'METRIC'; out = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); json.dump(ITEMS, open(out.replace('.blend', '.items.json'), 'w'))
tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH': tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print(f'SAVED {out} {len(bpy.data.objects)} objects, {len(bpy.data.meshes)} meshes, {tris} triangles before modifiers, {time.time() - t:.0f} s')

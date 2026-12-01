import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tusko, twitch, controls as C
from common import hexcol
out = sys.argv[1]; which = sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig = tusko.build() if which == 'TU' else twitch.build()
objs = bpy.data.objects
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.light = 'STUDIO'
sc.display.shading.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y = 400, 300
w = bpy.data.worlds.new('w'); sc.world = w
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
k = 1.0 if which == 'TU' else 0.25
cam.location = Vector((2.0, -2.2, 0.9)) * k; cam.data.lens = 40
cam.rotation_euler = (Vector((0.1 * k, 0, 0.3 * k)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
if which == 'TU':
    tests = [('lie', {}), ('sit', {'chest': 40}), ('rear', {'bodyp': 80, 'pivot': 'tail'}),
             ('anchor', {'bodyp': -70, 'pivot': 'tusks'}), ('spin', {}), ('flop', {'ss': 55}),
             ('lie', {'head': (25, 30, 10), 'jaw': 35, 'pop': 1.8, 'brow': 25, 'lids': 1.0}),
             ('lie', {'head': (-10, -20, 0), 'brow': -25, 'lids': 0.45, 'ss': 120})]
else:
    tests = [(p, {}) for p in ('stand', 'skate', 'push', 'kungfu', 'kick', 'nap-back', 'flat', 'seated')]
    tests += [('stand', {'puff': 2.0, 'brow': -25}), ('stand', {'head': (20, 30, 0), 'jaw': 30, 'pop': 2.0, 'mouth_bend': 40})]
from PIL import Image
tiles = []
for i, (pose, extra) in enumerate(tests):
    st = {'pos': (0, 0, 0), 'face': 0}
    P = (C.TU_POSES if which == 'TU' else C.TW_POSES)[pose]
    st['bones'] = {k2: v for k2, v in P.items() if '.' in k2 or k2 == 'tail'}
    if which == 'TU':
        if 'chest' in P: st['chest'] = P['chest']
        if 'flipL_stretch' in P: st['flipL_stretch'] = P['flipL_stretch']
    else:
        if 'body' in P: st['bodyrot'] = P['body']
        if 'drop' in P: st['pos'] = (0, 0, -P['drop'])
    st.update(extra)
    (C.tu_apply if which == 'TU' else C.tw_apply)(rig, st)
    (C.tu_lids if which == 'TU' else C.tw_lids)(objs, st)
    bpy.context.view_layer.update()
    sc.render.filepath = f'{out}.{i}.png'
    bpy.ops.render.render(write_still=True)
    tiles.append(sc.render.filepath)
ims = [Image.open(t) for t in tiles]
cols = 4; rows = (len(ims) + cols - 1) // cols
W = Image.new('RGB', (400 * cols, 300 * rows), 'white')
for i, im in enumerate(ims):
    W.paste(im, ((i % cols) * 400, (i // cols) * 300))
W.save(out)
for t in tiles: os.remove(t)

"""Render a character look sheet: front, 3/4, side, back. Usage: python3 lookdev.py tusko|twitch out.png [res_x]"""
import math, sys, os
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import hexcol

which, out = sys.argv[1], sys.argv[2]
resx = int(sys.argv[3]) if len(sys.argv) > 3 else 800
bpy.ops.wm.read_factory_settings(use_empty=True)
if which == 'tusko':
    import tusko as mod; target, dist, h = Vector((0.15, 0, 0.32)), 2.3, 0.35
else:
    import twitch as mod; target, dist, h = Vector((0, 0, 0.13)), 0.75, 0.16
rig = mod.build()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x = resx
sc.render.resolution_y = int(resx * 0.75)
w = bpy.data.worlds.new('w'); sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = hexcol('#DDE3EA')
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.0; sun.data.angle = math.radians(6)
sun.rotation_euler = (math.radians(50), 0, math.radians(-40))
sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=20)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.lens = 50
sc.collection.objects.link(cam); sc.camera = cam
tiles = []
for i, az in enumerate((0, 35, 90, 180)):
    a = math.radians(az)
    cam.location = target + Vector((dist * math.cos(a), -dist * math.sin(a) if az not in (0, 180) else 0, h))
    if az == 0:
        cam.location = target + Vector((dist, 0, h))
    if az == 180:
        cam.location = target + Vector((-dist, 0, h))
    if az == 90:
        cam.location = target + Vector((0, -dist, h))
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}.{i}.png'
    bpy.ops.render.render(write_still=True)
    tiles.append(sc.render.filepath)
from PIL import Image
ims = [Image.open(t) for t in tiles]
W = Image.new('RGB', (ims[0].width * 2, ims[0].height * 2))
for i, im in enumerate(ims):
    W.paste(im, ((i % 2) * im.width, (i // 2) * im.height))
W.save(out)
for t in tiles:
    os.remove(t)
print('saved', out)

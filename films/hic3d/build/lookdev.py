"""Giffy look sheet: front, 3/4, side + expressions. Usage: python3 lookdev.py OUT.png [ENGINE] [RES]"""
import math, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from common import hexcol
import giffy

out = sys.argv[1]; engine = sys.argv[2] if len(sys.argv) > 2 else 'BLENDER_EEVEE'; res = int(sys.argv[3]) if len(sys.argv) > 3 else 600
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
g = giffy.build()
sc.render.engine = engine
if engine == 'CYCLES':
    sc.cycles.samples = 32; sc.cycles.use_denoising = True
else:
    sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.35
sc.render.resolution_x = res; sc.render.resolution_y = int(res * 16 / 9)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = hexcol('#9AD6FA')
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.2; sun.data.angle = math.radians(8)
sun.rotation_euler = (math.radians(48), 0, math.radians(-30)); sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=40)
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexcol('#C8E03A')
bpy.context.object.data.materials.append(gm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 50
sc.collection.objects.link(cam); sc.camera = cam
target = Vector((0.25, 0, 1.25))
views = [('front34', -35, 0.2, {}), ('side', -90, 0.0, {}), ('front', 0, 0.0, {}),
         ('worry', -25, 0.0, dict(brows='sad', mouth='wobble', look=(0.3, 0.2))),
         ('puff', -25, 0.0, dict(cheeks=1.0, mouth='puff', eyes='wide')),
         ('hic', -25, 0.0, dict(mouth='o', mouthK=0.6, eyes='wide', brows='up')),
         ('sleepy', -25, 0.0, dict(eyes='closed', mouth='smile')),
         ('dizzy', -25, 0.0, dict(eyes='dizzy', mouth='wobble'))]
tiles = []
for name, az, el, face in views:
    giffy.rest(g); giffy.set_face(g, **face)
    a = math.radians(az)
    d = 4.6 if name in ('front34', 'side', 'front') else 2.4
    tg = target if d > 3 else Vector((0.25, -0.1, 2.45))
    if az == -90:
        cam.location = tg + Vector((0, -d, 0.2))
    else:
        cam.location = tg + Vector((d * math.sin(-a) * (1 if az else 0), -d * math.cos(a), 0.3))
        if az:
            cam.location = tg + Vector((-d * math.sin(a), -d * math.cos(a), 0.3))
    if name == 'side':
        cam.location = tg + Vector((0, -d, 0.2))
        # side: rotate Giffy's head away so we see his profile neck; keep head facing camera
    dv = tg - cam.location
    cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}.{name}.png'
    t = time.time(); bpy.ops.render.render(write_still=True); print(name, round(time.time() - t, 1), 's', flush=True)
    tiles.append(sc.render.filepath)
from PIL import Image
ims = [Image.open(t) for t in tiles]
W = Image.new('RGB', (ims[0].width * 4, ims[0].height * 2), 'white')
for i, im in enumerate(ims):
    W.paste(im, ((i % 4) * im.width, (i // 4) * im.height))
W.save(out)
for t in tiles: os.remove(t)
print('saved', out)

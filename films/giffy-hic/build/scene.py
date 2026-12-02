"""Assemble the HIC! 3D scene. As a script: render a test still.
Usage: python3 scene.py OUT.png CX CY CZ TX TY TZ LENS [RESX] [ENGINE] [SAMPLES]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import giffy, savanna


def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -0.35
    S = savanna.build(sc)
    g = giffy.build()
    cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM'))
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0
    cam.data.clip_start = 0.05; cam.data.clip_end = 300
    sc.collection.objects.link(cam); sc.camera = cam
    return sc, S, g, cam


def aim(cam, loc, target, lens=35.0, roll=0.0):
    cam.location = Vector(loc)
    d = Vector(target) - cam.location
    q = d.to_track_quat('-Z', 'Y')
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis('Z', roll)
    cam.data.lens = lens


def setup_render(sc, engine='BLENDER_EEVEE', resx=540, samples=16):
    sc.render.engine = engine
    sc.render.resolution_x = resx
    sc.render.resolution_y = int(round(resx * 16 / 9))
    sc.render.film_transparent = False
    if engine == 'CYCLES':
        sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    else:
        ee = sc.eevee
        ee.taa_render_samples = samples
        sc.render.use_persistent_data = True
        for attr, val in (('use_shadows', True), ('use_raytracing', False)):
            if hasattr(ee, attr):
                setattr(ee, attr, val)


if __name__ == '__main__':
    out = sys.argv[1]
    cx, cy, cz, tx, ty, tz, lens = (float(v) for v in sys.argv[2:9])
    resx = int(sys.argv[9]) if len(sys.argv) > 9 else 540
    engine = sys.argv[10] if len(sys.argv) > 10 else 'BLENDER_EEVEE'
    samples = int(sys.argv[11]) if len(sys.argv) > 11 else 16
    sc, S, g, cam = assemble()
    aim(cam, (cx, cy, cz), (tx, ty, tz), lens)
    setup_render(sc, engine, resx, samples)
    sc.render.filepath = out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')

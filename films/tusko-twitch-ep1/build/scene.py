"""Assemble set + characters. As a script: render a still from a named camera.
Usage: python3 scene.py OUT.png CAM [ENGINE] [RESX] [SAMPLES]"""
import math, os, sys, time
import bpy
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iceset, tusko, twitch


def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 60
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    s = iceset.build(sc)
    tu = tusko.build()
    tw = twitch.build()
    return sc, s, tu, tw


def setup_render(sc, engine='CYCLES', resx=960, samples=32):
    sc.render.engine = engine
    sc.render.resolution_x = resx
    sc.render.resolution_y = int(resx * 9 / 16)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.motion_blur_position = 'START'      # shutter opens on the frame, so no blur smears across a cut
    if engine == 'CYCLES':
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.device = 'CPU'
        sc.cycles.max_bounces = 6
    else:
        ee = sc.eevee
        ee.taa_render_samples = samples
        for attr, val in (('use_shadows', True), ('use_raytracing', True)):
            if hasattr(ee, attr):
                setattr(ee, attr, val)


if __name__ == '__main__':
    out, cam = sys.argv[1], sys.argv[2]
    engine = sys.argv[3] if len(sys.argv) > 3 else 'CYCLES'
    resx = int(sys.argv[4]) if len(sys.argv) > 4 else 960
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 32
    sc, s, tu, tw = assemble()
    tu.location = (-2.6, 0, 0)
    tw.location = (2.4, 0, 0); tw.rotation_euler = (0, 0, math.radians(180))
    sc.camera = s['cams'][cam]
    setup_render(sc, engine, resx, samples)
    sc.render.filepath = out
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('render', engine, round(time.time() - t, 1), 's')

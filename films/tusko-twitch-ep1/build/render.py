"""Render a baked episode with Cycles (preview) or Eevee (final on Kaggle).
Usage: python3 render.py BAKED.blend OUTDIR F0 F1 STEP RESX SAMPLES [ENGINE] [SHARD/NSHARDS]
Frames already in OUTDIR are skipped, so a stopped render resumes."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import scene

blend, outdir = sys.argv[1], sys.argv[2]
f0, f1, step, resx, samples = (int(x) for x in sys.argv[3:8])
engine = sys.argv[8] if len(sys.argv) > 8 else 'CYCLES'
shard = sys.argv[9] if len(sys.argv) > 9 else '0/1'
k, n = (int(x) for x in shard.split('/'))
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.camera = bpy.data.objects['CAM_SHOT']
scene.setup_render(sc, engine, resx, samples)
if engine == 'CYCLES':
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.use_auto_tile = False
    sc.render.use_persistent_data = True
sc.render.image_settings.file_format = 'PNG'
os.makedirs(outdir, exist_ok=True)
frames = [f for f in range(f0, f1, step)][k::n]
t0 = time.time(); done = 0
for f in frames:
    path = os.path.join(outdir, f'f{f:05d}.png')
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    done += 1
    if done % 20 == 0:
        el = time.time() - t0
        print(f'{done} frames, {el / done:.1f} s/frame, at f{f}', flush=True)
print('render done', done, 'frames', round(time.time() - t0), 's', flush=True)

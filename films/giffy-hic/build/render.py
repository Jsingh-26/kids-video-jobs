"""Render frames of HIC! 3D. Usage: python3 render.py OUTDIR F0 F1 STEP RESX SAMPLES [SHARD/NSHARDS]
Frame numbers are 60 fps frames; frames already in OUTDIR are skipped (a stopped render resumes).
Each process renders at most --max frames, then exits (bpy leaks over very long runs)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
mx = 10 ** 9
if '--max' in args:
    i = args.index('--max'); mx = int(args[i + 1]); del args[i:i + 2]
out = args[0]
f0, f1, step, resx, samples = (int(a) for a in args[1:6])
k, n = (int(x) for x in (args[6] if len(args) > 6 else '0/1').split('/'))
import bpy
import film3d, scene
os.makedirs(out, exist_ok=True)
frames = [f for f in range(f0, f1, step)][k::n]
todo = [f for f in frames if not os.path.exists(os.path.join(out, f'f{f:05d}.png'))][:mx]
if not todo:
    print('nothing to do', flush=True); sys.exit(0)
F = film3d.build()
scene.setup_render(F.sc, 'BLENDER_EEVEE', resx, samples)
F.sc.render.image_settings.file_format = 'PNG'
F.sc.render.image_settings.compression = 15
t0 = time.time()
for i, f in enumerate(todo):
    film3d.apply(F, f / 60)
    path = os.path.join(out, f'f{f:05d}.png')
    F.sc.render.filepath = path + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.png', path)
    if (i + 1) % 10 == 0:
        print(f'{i + 1}/{len(todo)} frames, {(time.time() - t0) / (i + 1):.1f} s/frame, at f{f}', flush=True)
print('done', len(todo), round(time.time() - t0), 's', flush=True)

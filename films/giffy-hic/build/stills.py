"""Render stills of given frames (60 fps numbering) and a labelled contact sheet.
Usage: python3 stills.py OUTDIR RESX f1 f2 ... [--engine CYCLES|BLENDER_EEVEE] [--samples N]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
eng = 'BLENDER_EEVEE'; samples = 12
if '--engine' in args:
    i = args.index('--engine'); eng = args[i + 1]; del args[i:i + 2]
if '--samples' in args:
    i = args.index('--samples'); samples = int(args[i + 1]); del args[i:i + 2]
out, resx = args[0], int(args[1]); frames = [int(a) for a in args[2:]]
import bpy
import film3d, scene
F = film3d.build()
scene.setup_render(F.sc, eng, resx, samples)
os.makedirs(out, exist_ok=True)
paths = []
for f in frames:
    t0 = time.time()
    film3d.apply(F, f / 60)
    F.sc.render.filepath = os.path.join(out, f's{f:05d}.png')
    bpy.ops.render.render(write_still=True)
    paths.append(F.sc.render.filepath)
    print('frame', f, round(time.time() - t0, 1), 's', flush=True)
from PIL import Image, ImageDraw
ims = [Image.open(p) for p in paths]
w, h = ims[0].size
cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), 'white')
d = ImageDraw.Draw(S)
for i, (im, f) in enumerate(zip(ims, frames)):
    x, y = (i % cols) * w, (i // cols) * h
    S.paste(im, (x, y))
    d.line([(x, y + h * 0.12), (x + w, y + h * 0.12)], fill=(255, 0, 0), width=1)
    d.line([(x, y + h * 0.78), (x + w, y + h * 0.78)], fill=(255, 0, 0), width=1)
    d.rectangle([x, y, x + 64, y + 14], fill='black'); d.text((x + 3, y + 2), f'f{f} {f/60:.2f}s', fill='white')
S.save(os.path.join(out, 'sheet.png'))
print('sheet', os.path.join(out, 'sheet.png'))

# Strip the faint grey wings and specks from Beam's cutout, keep only the connected body.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src = '/mnt/project-files/pip-glim-ep2/thumbnail/src/beam_0010_cutout.png'
out = '/mnt/project-files/pip-glim-ep2/thumbnail/src/beam_0010_body.png'
im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(np.float32)
rgb, al = a[..., :3], a[..., 3] / 255
mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / np.maximum(mx, 1)
wing = (sat < 0.22) & (mx > 90) & (al < 0.8)
solid = (al > 0.45) & ~wing
m = Image.fromarray((solid * 255).astype(np.uint8)).copy()
h, w = solid.shape
for seed in [(w // 2, h // 2), (148, 21), (265, 16)]:
    if np.asarray(m)[seed[1], seed[0]] == 255:
        ImageDraw.floodfill(m, seed, 128)
body = np.asarray(m) == 128
bm = Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
keep = np.asarray(bm).astype(np.float32) / 255
keep = keep.copy(); keep[:, :102] = 0; keep[:170, 318:] = 0
newa = np.clip(np.minimum(al, keep) * 255, 0, 255).astype(np.uint8)
o = np.dstack([rgb.astype(np.uint8), newa]); Image.fromarray(o, 'RGBA').save(out); print(out, im.size)

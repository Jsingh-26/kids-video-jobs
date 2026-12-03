#!/usr/bin/env python3
"""Key a FLUX character render made on flat magenta into an RGBA cutout.
  python3 key.py in.jpg out.png [xmin]   (pixels left of xmin are dropped)"""
import sys, numpy as np
from PIL import Image, ImageFilter
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
h, w, _ = im.shape
corners = np.concatenate([im[:40, :40].reshape(-1, 3), im[:40, -40:].reshape(-1, 3), im[-40:, -40:].reshape(-1, 3)])
bg = np.median(corners, 0)
# magenta-ness: how much green is suppressed relative to red and blue, measured against the bg sample
r, g, b = im[..., 0], im[..., 1], im[..., 2]
m = np.minimum(r, b) - g                       # high on magenta (incl. its shadows), low on characters
mb = min(bg[0], bg[2]) - bg[1]
a = 1 - np.clip((m - mb * 0.35) / (mb * 0.35), 0, 1)
dist = np.linalg.norm(im - bg, axis=2)
a = np.maximum(a, np.clip((dist - 60) / 40, 0, 1) * (m < mb * 0.5))
if len(sys.argv) > 3:
    a[:, :int(sys.argv[3])] = 0
alpha = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
# despill: pull magenta cast out of edge pixels
out = im.copy()
spill = np.clip(np.minimum(r, b) - g - 40, 0, None) * (1 - a)
out[..., 0] -= spill * 0.6; out[..., 2] -= spill * 0.6
rgba = np.dstack([np.clip(out, 0, 255).astype(np.uint8), np.asarray(alpha)])
Image.fromarray(rgba, 'RGBA').save(sys.argv[2])
print('bg', bg.round(), 'opaque share', round(float((np.asarray(alpha) > 128).mean()), 3))

#!/usr/bin/env python3
"""EGG! 'the egg hatches' (film 15.5-19.25 s) from FLUX.2 klein paintings, animated in code on the beat.
  python3 build.py WORKDIR OUT.mp4   (WORKDIR has egg-bg-klein9.jpg, p2.png, p3.png; audio from the 2D cut)"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = 1920, 1080, 24
T0, T1 = 15.5, 19.25
wd, out = sys.argv[1], sys.argv[2]
S = 1.25                                  # paintings are 1536x864
bg = Image.open(f'{wd}/egg-bg-klein9.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
p2 = Image.open(f'{wd}/p2.png').resize((W, H), Image.LANCZOS)
p3 = Image.open(f'{wd}/p3.png').resize((W, H), Image.LANCZOS)
CX, CY, R = 731 * S, 597 * S, 165 * S     # Bola's ball in p2
A2 = np.asarray(p2)[..., 3].astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]
inside = (xx - CX) ** 2 + (yy - CY) ** 2 <= (R + 6) ** 2
legzone = (~inside) & (yy >= CY) & (A2 > 0.05)
# split the legs into 4 by column gaps
cols = legzone.sum(0) > 0
runs, x = [], 0
while x < W:
    if cols[x]:
        s = x
        while x < W and cols[x]: x += 1
        if x - s > 15: runs.append((s, x))
    x += 1
cnt = legzone.sum(0)
split = []
for s0, e0 in runs:                      # two legs that touch: split at the thinnest column in the middle
    if e0 - s0 > 150:
        a0, a1 = s0 + int((e0 - s0) * 0.3), s0 + int((e0 - s0) * 0.7)
        cut = a0 + int(np.argmin(cnt[a0:a1])); split += [(s0, cut), (cut, e0)]
    else:
        split.append((s0, e0))
runs = split
print('leg runs', runs)
legs = []
for s, e in runs:
    m = np.zeros((H, W), bool); m[:, s:e] = True; m &= legzone
    ys, xs = np.nonzero(m)
    legs.append((m, (xs.mean(), ys.min())))          # mask, pivot (top centre, where it joins the ball)
order = sorted(range(len(legs)), key=lambda i: [1, 2, 0, 3][i] if len(legs) == 4 else i)
body_mask = ~legzone
def masked(img, m):
    a = np.asarray(img).copy(); a[..., 3] = (a[..., 3] * m).astype(np.uint8); return Image.fromarray(a)
body = masked(p2, body_mask)
leg_imgs = [masked(p2, legs[i][0]) for i in range(len(legs))]
def ease_pop(t):            # 0..1 over 6 frames: overshoot then settle
    if t <= 0: return 0.0
    if t >= 1: return 1.0
    return 1.18 * math.sin(t / 0.5 * math.pi / 2) if t < 0.5 else 1.18 - 0.18 * math.sin((t - 0.5) / 0.5 * math.pi / 2)
def scaled_about(img, sx, sy, px, py, ang=0):
    # affine transform: scale (sx,sy) and rotate ang deg about pivot (px,py)
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    # inverse map for PIL: out(x,y) <- in(...)
    ia, ib, ic, id_ = c / sx, s / sx, -s / sy, c / sy
    tx = px - ia * px - ib * py; ty = py - ic * px - id_ * py
    return img.transform(img.size, Image.AFFINE, (ia, ib, tx, ic, id_, ty), resample=Image.BICUBIC)
def shadow_layer(rx):
    sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
    d.ellipse([CX - rx, 757 * S - 22, CX + rx, 757 * S + 22], fill=95)
    lay = Image.new('RGBA', (W, H), (70, 40, 20, 0)); lay.putalpha(sh.filter(ImageFilter.GaussianBlur(16))); return lay
LEG_T = [16.0, 16.5, 17.0, 17.5]
POP = 18.0
frames = int(round((T1 - T0) * FPS))
os.makedirs(f'{wd}/frames', exist_ok=True)
for f in range(frames):
    t = T0 + f / FPS
    canvas = bg.copy()
    if t < POP:
        nlegs = sum(1 for lt in LEG_T if t >= lt)
        canvas.alpha_composite(shadow_layer(175 * S + 8 * nlegs))
        # wiggle before the legs (15.5-16.0): small rocks about the ball's base
        ang = 2.2 * math.sin((t - T0) * 2 * math.pi * 4) if t < 16.0 else 0
        # squash on each leg landing (2 frames after its pop)
        sq = 1.0
        for lt in LEG_T:
            k = (t - lt) * FPS
            if 2 <= k < 4: sq = 0.965
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for j, li in enumerate(order[:nlegs]):
            k = (t - LEG_T[j]) * FPS / 6
            sc = ease_pop(k)
            px, py = legs[li][1]
            layer.alpha_composite(scaled_about(leg_imgs[li], max(sc, 0.01), max(sc, 0.01), px, py))
        layer.alpha_composite(body)
        base_y = 757 * S
        layer = scaled_about(layer, 1 / sq ** 0.5, sq, CX, base_y, ang)
        canvas.alpha_composite(layer)
    else:
        k = (t - POP) * FPS
        canvas.alpha_composite(shadow_layer(175 * S + 32))
        sc = 1.10 - 0.10 * min(k / 4, 1) if k < 4 else 1.0
        canvas.alpha_composite(scaled_about(p3, sc, sc, CX, 757 * S))
        if k < 3:                                   # 3-frame camera shake on the pop
            dx = [-10, 8, -4][int(k)]; canvas = canvas.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, 0), resample=Image.BICUBIC)
    # slow push in, centred on Bola
    z = 1.02 + 0.06 * (t - T0) / (T1 - T0)
    cw, ch = W / z, H / z
    cx = W / 2 + (CX - W / 2) * 0.35; cy = H / 2 + (CY - H / 2) * 0.35
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    canvas = canvas.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    canvas.convert('RGB').save(f'{wd}/frames/{f:04d}.png')
src = '/mnt/project-files/glow-films-new-series/egg-2d-v2/egg-2d-v2.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{wd}/frames/%04d.png', '-ss', str(T0), '-t', str(T1 - T0), '-i', src,
                '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
print('wrote', out, frames, 'frames')

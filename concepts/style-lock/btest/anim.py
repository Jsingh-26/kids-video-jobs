import math, os
from PIL import Image, ImageDraw, ImageFilter
FPS, N = 24, 84
bg = Image.open('temple.png').convert('RGBA')
P = {k: Image.open(f'pico-{k}-cut.png') for k in ('p1', 'p2', 'p3b')}
B = {k: Image.open(f'bola-{k}-cut.png').transpose(Image.FLIP_LEFT_RIGHT) for k in ('b1', 'b2b')}
PS, BS = 270 / 484, 0.486
GROUND = 468
def pico_state(f):
    pose, dx, dy, sx, sy = 'p1', 0, 0, 1, 1
    if 14 <= f < 18 or 22 <= f < 26: pose = 'p2'
    if f >= 38:
        pose = 'p3b'
        t = min(1, (f - 38) / 8)
        dx = -70 * t; dy = -46 * math.sin(math.pi * t) if f < 46 else 0
        if 38 <= f < 46: sx, sy = 0.95, 1.08
        elif 46 <= f < 48: sx, sy = 1.09, 0.91
        elif 48 <= f < 50: sx, sy = 0.98, 1.03
    return pose, dx, dy, sx, sy
def bola_state(f):
    pose, dx, dy, sx, sy = 'b1', 0, 0, 1, 1
    br = 0.012 * math.sin(2 * math.pi * (f // 2 * 2) / 40)
    sx, sy = 1 - br / 2, 1 + br
    if 14 <= f < 16 or 22 <= f < 24: sx, sy, dx = 1.04, 0.95, 3
    if f >= 36:
        pose = 'b2b'
        seq = {36: (0.9, 1.18, -14), 37: (0.9, 1.18, -14), 38: (1.08, 0.92, 0), 39: (1.08, 0.92, 0), 40: (0.97, 1.04, -3), 41: (0.97, 1.04, -3)}
        sx, sy, dy = seq.get(f, (1, 1, 0))
    return pose, dx, dy, sx, sy
import numpy as np
def feet_x(spr):
    a = np.asarray(spr)[..., 3] > 128; rows = np.where(a.any(1))[0]; bot = a[rows[-1] - max(3, len(rows) // 25):rows[-1] + 1]
    xs = np.where(bot.any(0))[0]; return (xs.min() + xs.max()) / 2 / spr.width
FX = {}
def put(frame, spr, scale, cx, foot, dx, dy, sx, sy, shadow_w):
    w, h = int(spr.width * scale * sx), int(spr.height * scale * sy)
    s = spr.resize((w, h), Image.LANCZOS)
    k = id(spr)
    if k not in FX: FX[k] = feet_x(spr)
    off = FX[k] * w
    air = max(0, -dy)
    sh = Image.new('RGBA', frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    sw = shadow_w * (1 - min(air, 60) / 120)
    d.ellipse((cx + dx - sw / 2, foot - 9, cx + dx + sw / 2, foot + 9), fill=(60, 35, 15, int(120 * (1 - min(air, 60) / 120))))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    frame.alpha_composite(s, (int(cx + dx - off), int(foot + dy - h)))
os.makedirs('frames', exist_ok=True)
for f in range(N):
    g = f // 2 * 2                                   # on twos
    fr = bg.copy()
    pose, dx, dy, sx, sy = bola_state(g)
    put(fr, B[pose], BS, 615, GROUND + 6, dx, dy, sx, sy, 170)
    pose, dx, dy, sx, sy = pico_state(g)
    put(fr, P[pose], PS * (0.9 if pose == 'p2' else 1), 365, GROUND, dx, dy, sx, sy, 90)
    fr.convert('RGB').resize((1920, 1080), Image.LANCZOS).save(f'frames/{f:03d}.png')
print('frames', N)

#!/usr/bin/env python3
"""GIFFY end card for ACHOO! (3 s, 24 fps, 1080x1920): the last story frame softened behind, the letters
G, I, F in Giffy's spotted yellow fur (bouncing in one by one), then "FY" in bold orange, then
"Subscribe for more". Writes PNG frames to OUTDIR.
  python3 endcard.py BACKGROUND.jpg OUTDIR
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SECS = 1080, 1920, 24, 3.0
HERE = os.path.dirname(os.path.abspath(__file__))
bg_path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
bg = Image.open(bg_path).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(14))
bg = Image.blend(bg, Image.new('RGB', (W, H), (40, 25, 10)), 0.35)
big = ImageFont.truetype(os.path.join(HERE, 'Bungee-Regular.ttf'), 250)
sub = ImageFont.truetype(os.path.join(HERE, 'Caveat-Bold.ttf'), 112)

# giraffe-spot fill for G, I, F
rng = random.Random(7)
spots = Image.new('RGB', (W, 400), (255, 211, 90))
d = ImageDraw.Draw(spots)
for _ in range(70):
    x, y, r = rng.randint(0, W), rng.randint(0, 400), rng.randint(18, 38)
    d.rounded_rectangle([x - r, y - r * 0.8, x + r, y + r * 0.8], radius=r // 2, fill=(214, 120, 40))

letters = ['G', 'I', 'F', 'F', 'Y']
widths = [big.getbbox(c)[2] - big.getbbox(c)[0] for c in letters]
gap = 8
total = sum(widths) + gap * (len(letters) - 1)
x0, y0 = (W - total) // 2, 760


def ease_back(t):
    t = max(0.0, min(1.0, t))
    c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


for f in range(int(SECS * FPS)):
    t = f / FPS
    im = bg.copy()
    x = x0
    for i, (c, w) in enumerate(zip(letters, widths)):
        start = 0.08 + i * 0.14
        k = ease_back((t - start) / 0.35)
        if t >= start:
            dy = int((1 - k) * 260)
            mask = Image.new('L', (W, 400), 0)
            ImageDraw.Draw(mask).text((x - big.getbbox(c)[0], 60), c, font=big, fill=255)
            outline = mask.filter(ImageFilter.MaxFilter(17))
            im.paste((34, 21, 15), (0, y0 - 60 + dy), outline)
            fill = spots if i < 3 else Image.new('RGB', (W, 400), (255, 140, 40))
            im.paste(fill, (0, y0 - 60 + dy), mask)
        x += w + gap
    if t > 1.0:
        a = min(1.0, (t - 1.0) / 0.4)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        s = 'Subscribe for more'
        bw = dl.textbbox((0, 0), s, font=sub)[2]
        dl.text(((W - bw) // 2, 1110), s, font=sub, fill=(255, 255, 255, int(255 * a)),
                stroke_width=5, stroke_fill=(34, 21, 15, int(255 * a)))
        im = Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB')
    im.save(os.path.join(out, f'end_{f:03d}.png'))
print('end card frames:', int(SECS * FPS))

"""Thumbnail for One Breath Apart -> cover.png (1920x1080) and cover.jpg (1280x720).
The samurai large at the left, sword raised up and away, the paper around him washed vermilion; the small master at
the right leaning on his broom, looking up, on clean paper with a soft gold glow. "Heaven? Hell?" over the red."""
import os
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import film_hh as F


def thick(items, k=1.3, wk=1.15):
    out = []
    for it in items:
        if it[0] == 's':
            out.append(('s', it[1], it[2] * k, min(1.0, it[3] * 1.1), it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], min(1.0, it[3] * wk), it[4]))
        else:
            out.append(it)
    return out


ink2.BOIL = None
sk = Sketch(6, speed=1e9)
F.garden(sk, -50)
items = at_time(sk.items, 1e9)
u = 1e5
red = F.mix(F.INDIGO_G, F.VERM, 0.65)
items += F.dynfig(u, None, F.samurai(arms='raise', brow='angry', mouth='frown', col=red, arm_col=red, flush=1.0, glint=0.8),
                  F.SX, F.GY, layer=40, seed=21, s=F.SS, f=1)
items += F.dynfig(u, None, F.master('still', eyes='open', brow='soft', mouth='flat'), F.MX, F.GY, layer=30, seed=23, s=F.MS,
                  f=-1, tilt=-0.2, neck=F.MASTER_NECK)
cam = (1.62, 980, 560)
D, WF = render_items(thick(items), cam)
out = compose(D, WF)
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
mx, my = F.to_screen((F.MX, F.GY - 120), cam)
d = np.sqrt((xx - mx) ** 2 + ((yy - my) / 1.25) ** 2)
hole = np.clip((d - 260) / 160, 0, 1)
m = np.clip((1250 - xx) / 300, 0, 1) * hole
c = 1 - np.array(F.VERM, np.float32) / 255.0
out = out * (1 - 0.55 * m[..., None] * c[None, None, :])
g = np.exp(-((xx - mx) ** 2 + (yy - my) ** 2) / (420.0 ** 2)) * (1 - m)
warm = 1 - 0.3 * (1 - np.array(F.HGOLD, np.float32) / 255.0)
out = out * (1 - g[..., None]) + out * warm[None, None, :] * g[..., None]
im = to_image(out)
dr = ImageDraw.Draw(im)
paper = tuple(int(x) for x in ink2.PAPER)
ink = tuple(int(x) for x in ink2.INK)
for txt, size, bold, x, y in (('Heaven?', 170, True, 330, 760), ('Hell?', 170, True, 330, 925)):
    f = F.font(size, bold)
    l, t, r, b = dr.textbbox((0, 0), txt, font=f, stroke_width=14)
    dr.text((x - (r - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=ink, stroke_width=14, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

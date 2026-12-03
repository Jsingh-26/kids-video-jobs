"""Thumbnail for You Are My World -> cover.png (1920x1080) and cover.jpg (1280x720).
Left: Kartikeya on his peacock, racing off round a great teal loop. Right: Ganesha, palms together, on the small yellow
ring round his seated parents. The golden mango glows between them. "Who won?" in hand lettering."""
import os, math
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly
import film_gk as F
import figs_gk as G


def thick(items, k=1.4, wk=1.2):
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
u = 1e5
items = []
th = np.radians(np.linspace(-20, 250, 150))
loop = np.stack([560 + 470 * np.cos(th), 520 + 300 * np.sin(th)], 1)
items += F.dotted(loop, 1.0, col=(40, 150, 150), L=8, r=8, gap=34)
items += F.rider(u, 250, 470, 1.45, 0.8, f=-1, layer=40)
items += F.speedlines(400, 380, -1, 1.0, L=39, length=200)
th2 = np.radians(np.linspace(0, -360, 130))
ring = np.stack([1360 + 360 * np.cos(th2), 900 + 46 * np.sin(th2)], 1)
items += [('w', np.vstack([np.stack([1360 + 380 * np.cos(th2), 900 + 60 * np.sin(th2)], 1),
                           np.stack([1360 + 340 * np.cos(th2), 900 + 32 * np.sin(th2)], 1)[::-1]]), (250, 210, 110), 0.4, 9)]
items += F.dotted(ring, 1.0, col=(240, 196, 60), L=10, r=7, gap=26)
items += F.dynfig(u, None, G.shiva(eyes='open', mouth='smile'), 1180, 880, layer=20, seed=7, s=0.62, f=1)
items += F.dynfig(u, None, G.parvati(), 1440, 880, layer=24, seed=9, s=0.58, f=-1)
items += F.dynfig(u, None, G.ganesha(pose='stand', hands='namaste', mouth='smile', trunk=0.3), 1700, 940, layer=60, seed=21,
                  s=1.25, f=-1)
items += G.mango_items(960, 250, 2.6, L=70, glow=1.0)
D, WF = render_items(thick(items), (1.0, 960, 540))
im = to_image(compose(D, WF))
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, bold, x, y in (('Who won?', 190, True, 520, 905), ('Wisdom Tales', 62, False, 520, 1030)):
    f = F.font(size, bold)
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=14 if bold else 9)
    d.text((x - (r - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=ink, stroke_width=14 if bold else 9, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

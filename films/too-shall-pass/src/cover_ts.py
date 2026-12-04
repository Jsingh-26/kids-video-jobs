"""Thumbnail for This Too Shall Pass -> cover.png (1920x1080) and cover.jpg (1280x720).
Left: the city burning at night, small, under smoke. Right: the king in saffron light, his hand raised, the plain iron
ring catching the sun. "Four words" in hand lettering."""
import os, math
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly
import film_ts as F
import figs_ts as K


def thick(items, k=1.4, wk=1.15):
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
sk = Sketch(3, speed=1e9)
sk.on(0)
for k in range(7):
    sk.wash(np.array([(-200, -200), (420 + 70 * k, -200), (420 + 70 * k, 1300), (-200, 1300)], float), F.NIGHTC, 0.17)
    sk.wash(np.array([(620 + 70 * k, -200), (2200, -200), (2200, 1300), (620 + 70 * k, 1300)], float), F.SAFF, 0.16)
F.city(sk, 330, 760, 0.42, t0=-50)
items = at_time(sk.items, 1e9)
items += F.gap_items(330, 760, 0.42, [(330 - 520 * 0.42, 330 - 430 * 0.42), (330 + 400 * 0.42, 330 + 500 * 0.42)])
items += F.smoke_items(1e3, 0, (330, 770), 0.5, n=7)
for k in range(4):
    items.append(('w', ellpoly(330, 790, 200 + 70 * k, 50 + 18 * k, 40), F.EMBER, 0.16, 3))
items += F.petals_items(9.0, 700, 1920, 0, 1080, n=40, t0=0, seed=4, speed=30)
X, Y, S = 1180, 1500, 3.0
items += F.dynfig(u, None, K.king(arm='raise', eyes='open', mouth='flat', ring=True), X, Y, layer=60, seed=21, s=S, f=1, tilt=0.1)
hx, hy = X + 74 * S, Y - 288 * S
r = 64
items.append(('w', ellpoly(hx, hy, r * 2.6, r * 2.6, 30), (252, 242, 205), 0.7, 90))
items += [('s', np.array([(hx - r, hy), (hx + r, hy)]), 4.0, 1.0, 91), ('s', np.array([(hx, hy - r), (hx, hy + r)]), 4.0, 1.0, 91)]
D, WF = render_items(thick(items), (1.0, 960, 540))
im = to_image(compose(D, WF))
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, bold, x, y in (('Four', 190, True, 330, 210), ('words', 190, True, 360, 400)):
    f = F.font(size, bold)
    l, t, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((340 - (r_ - l) / 2 - l, 1000 - (b - t) / 2 - t), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

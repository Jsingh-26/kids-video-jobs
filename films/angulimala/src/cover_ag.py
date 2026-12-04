"""Thumbnail for This Too Shall Pass -> cover.png (1920x1080) and cover.jpg (1280x720).
Left: the city burning at night, small, under smoke. Right: the king in saffron light, his hand raised, the plain iron
ring catching the sun. "Four words" in hand lettering."""
import os, math
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly
import film_ag as F
import figs_ag as K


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
for k in range(6):
    sk.wash(np.array([(880 + 60 * k, -200), (2200, -200), (2200, 1300), (880 + 60 * k, 1300)], float), F.SAFF, 0.15)
CX, WY, CS = 430, 930, 0.5
F.city(sk, CX, WY, CS, t0=-50)
items = at_time(sk.items, 1e9)
items += F.gap_items(CX, WY, CS, [(CX - 520 * CS, CX - 430 * CS), (CX + 400 * CS, CX + 500 * CS)])
items += F.smoke_items(1e3, 0, (CX, WY + 10), 0.55, n=8)
items += F.sun_items(1640, 250, 90, k=1.0, L=20)
items += F.petals_items(9.0, 1000, 1920, 0, 1080, n=36, t0=0, seed=4, speed=30)
# the ring, big, on the seam between the two halves
items += K.ring_items(900, 520, 5.2, k=1.0, ticks=1.0, glint=0.0, tilt=0.6, L=60)
items.append(("w", F.ellpoly(1010, 455, 70, 70, 24), (252, 236, 190), 0.45, 63))
# the king, close, looking at it
X, Y, S = 1480, 1790, 3.5
items += F.dynfig(u, None, K.king(arm='side', eyes='open', mouth='flat', ring=False), X, Y, layer=40, seed=21, s=S, f=-1, tilt=0.0)
D, WF = render_items(thick(items), (1.0, 960, 540))
out = compose(D, WF)
yy, xx = F.grid()
m = np.clip((900 - xx) / 160.0, 0, 1)[..., None]
warm = F.tint(out.copy(), 0.28, F.SAFF)
night = F.ember(F.tint(out.copy(), 0.62, F.NIGHTC), 0.7, (1, 960, 540), WY + 40)
out = warm * (1 - m) + night * m
im = to_image(out)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, bold, x, y in (('Four', 170, True, 330, 150), ('words', 170, True, 360, 320)):
    f = F.font(size, bold)
    l, t, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((330 - (r_ - l) / 2 - l, 1030 - (b - t) / 2 - t), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

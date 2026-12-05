"""Thumbnail for The Empty Boat -> cover.png (1920x1080) and cover.jpg (1280x720).
The moment before the answer: a long water line; at the left, large, the old boatman standing in his brown boat,
leaning in, one arm out low and forward, mouth open, the jars beside him (one on its side, its oil on the water); at the
right, bow to his hull, the weathered grey boat, plainly empty, its broken rope trailing, the last of the mist round its
far end. "Who was rowing?" handwritten in the pale sky above the empty boat. Nothing in the bottom fifth."""
import os
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import render_items, compose, to_image, smooth, ellpoly
import film_eb as F


def thick(items, k=1.35, wk=1.15):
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
WY = F.WY
items = [('w', np.array([(-100, -100), (2100, -100), (2100, WY), (-100, WY)]), F.MISTC, 0.28, 0),
         ('s', smooth((-100, WY), (960, WY + 1), (2100, WY)), 2.4, 0.9, 10),
         ('w', np.array([(-100, WY), (2100, WY), (2100, 1200), (-100, 1200)]), F.MISTC, 0.45, 70)]
rng = np.random.default_rng(5)
for k in range(16):
    xx = -100 + 2200 * (k + rng.uniform(0, 0.6)) / 16
    yy = WY + 40 + rng.uniform(0, 110)
    ln = rng.uniform(50, 120)
    items.append(('s', smooth((xx, yy), (xx + ln / 2, yy - 2), (xx + ln, yy)), 1.4, 0.45, 10))
# the far bank, faint, only toward the left where the mist has gone
items.append(('s', smooth((-100, F.BANK_Y + 4), (400, F.BANK_Y - 4), (900, F.BANK_Y + 3), (1400, F.BANK_Y), (2100, F.BANK_Y + 2)), 1.6, 0.35, 3))
items += F.boat_man(u, 640, 1, 1.35, pose='stand', arm='shout', mouth='open', brow='angry', jar_state='tipped', oil=1.0)
items += F.other_boat(u, 1220, -1, 1.25, rope=True, rope_sway=6)
items += F.mist(1640, 540, 520, 380, 1.0)
D, WF = render_items(thick(items), (1.45, 930, 480))
im = to_image(compose(D, WF))
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, x, y in (('Who was', 150, 1420, 140), ('rowing?', 150, 1480, 290)):
    f = F.font(size, True)
    l, t, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1640 - (r_ - l) / 2 - l, 960 - (b - t) / 2 - t), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

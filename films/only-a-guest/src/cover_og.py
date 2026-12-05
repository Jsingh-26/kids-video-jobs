"""Thumbnail for Angulimala -> cover.png (1920x1080) and cover.jpg (1280x720).
The chase in one frame: the ochre road between dark forest trunks; at the left, large and cut at the knees, the bandit
running, sword low, dust behind him; far down the road at the right, small, the saffron monk walking on. A dotted line
across the long gap. "Stop, monk!" in hand lettering over the dark trees."""
import os
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import render_items, compose, to_image
import film_og as F
import figs_am as A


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
items = [('w', np.array([(-100, -100), (2100, -100), (2100, F.GROUND_Y), (-100, F.GROUND_Y)]), F.FGREEN, 0.18, 0)]
items += [('w', np.array([(-100, F.GROUND_Y), (2100, F.GROUND_Y), (2100, F.ROAD_B), (-100, F.ROAD_B)]), F.OCHRE, 0.5, 1),
          ('s', np.array([(-100, F.GROUND_Y), (2100, F.GROUND_Y)]), 2.4, 0.8, 1),
          ('w', np.array([(-100, F.ROAD_B), (2100, F.ROAD_B), (2100, 1200), (-100, 1200)]), (172, 160, 118), 0.3, 1)]
items += F.trunks_dyn(300.0, 150.0, seed=21, L=10)
# far down the road, small: the monk walking on
items += F.dynfig(u, None, A.buddha(stride=0.5, lift=(0, 6), arm='bowl', eyes='down', mouth='flat'), 1560, F.GROUND_Y + 40,
                  layer=40, seed=71, s=0.7, f=1)
# the bandit, big, cut at the knees, mid-stride
X, Y, S = 470, 1330, 2.5
fig = A.bandit(stride=1.9, lift=(30, 0), arm='side', sword=True, mouth='open', brow='stern', sword_ang=150, far_arm='run_f')
items += F.dynfig(u, None, fig, X, Y, layer=60, seed=81, s=S, f=1, bow=0.3)
items += F.dust(X - 60, F.GROUND_Y + 60, 2.0, L=62)
items += F.dotted(np.array([(860, 560), (1500, 560)]), 1.0, col=(90, 90, 96), a=0.9, L=70, r=6.0, gap=36.0)
D, WF = render_items(thick(items), (1.0, 960, 540))
out = compose(D, WF)
im = to_image(out)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, x, y in (('Stop,', 170, 1390, 170), ('monk!', 170, 1450, 340)):
    f = F.font(size, True)
    l, t, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1560 - (r_ - l) / 2 - l, 1010 - (b - t) / 2 - t), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

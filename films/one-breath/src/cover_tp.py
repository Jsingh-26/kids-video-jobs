"""Thumbnail for You Get How You See -> cover.png (1920x1080) and cover.jpg (1280x720).
The same stall twice: on the left, cold and grey, the scowling traveller; on the right, warm and gold, the smiling one,
and the baker smiling back. "Same town?" across the top."""
import os
import numpy as np
from PIL import Image
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import film_tp as F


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


def side(c, which):
    sk = Sketch(7, speed=1e9)
    F.half_stall(sk, c, -10)
    items = at_time(sk.items, 1e9)
    z = F.HALF
    u = 1e5
    if which == 1:
        items += F.posed(u, [(-100, dict(eyes='down', mouth='flat', arm='lift'))], F.baker, c[0] + 30, c[1] - 4, z, -1, layer=8,
                         seed=21, bow=0.14)
        items += F.half_counter(c)
        items += F.trav_at(u, 1, [(-100, dict(eyes='open', mouth='frown', brow='angry', arm='reach'))], c[0] - 300 * z - 70,
                           y=c[1] + 30, s=z, f=1, layer=30, bow=-0.04)
    else:
        items += F.posed(u, [(-100, dict(eyes='open', mouth='smile', arm='lift'))], F.baker, c[0] + 30, c[1] - 4, z, -1, layer=8,
                         seed=21)
        items += F.half_counter(c)
        items += F.trav_at(u, 2, [(-100, dict(eyes='open', mouth='smile', brow='soft', arm='chest'))], c[0] - 300 * z - 70,
                           y=c[1] + 30, s=z, f=1, layer=30)
    return thick(items)


ink2.BOIL = None
halves = []
for c, which in ((F.LC, 1), (F.RC, 2)):
    cam = (1.75, c[0] - 150, 700)
    D, WF = render_items(side(c, which), cam)
    out = compose(D, WF)
    if which == 1:
        out = F.drain(out, 0.85)
        out = F.multiply(out, np.ones(out.shape[:2], np.float32), F.COLD, 0.25)
    else:
        out = F.multiply(out, np.ones(out.shape[:2], np.float32), F.WARMG, 0.3)
    halves.append(out[:, 480:1440])
img = np.concatenate(halves, axis=1)
# the divide down the middle
img[:, 957:963] = img[:, 957:963] * 0.3 + ink2.INK[None, None, :] * 0.7
im = to_image(img)
from PIL import ImageDraw
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, bold, y in (('Same town?', 196, True, 140), ('Wisdom Tales', 66, False, 1010)):
    f = F.font(size, bold)
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=14 if bold else 9)
    d.text((960 - (r - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=ink, stroke_width=14 if bold else 9, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

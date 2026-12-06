"""Thumbnail for The Old Man Who Moved Mountains -> cover.png (1920x1080) and cover.jpg (1280x720).
The size of the job in one frame (plan section 6), drawn with the film's own pieces: the slate slope of the mountain fills
the right two thirds from bottom to top, a doorway-sized notch and loose stones at its foot; at the lower left the old man
in indigo with his straw hat and white beard, a round basket in both hands, looking up at it, and beside him the little
boy in red with his own small basket, looking up too. Winter-morning light with a little warm gold on the high edge.
"One basket at a time." handwritten top left. Figures and text clear of the bottom fifth."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_mm as F
import figs_mm as M


def dyn(u, S):
    out = []
    out += F.P_(u, M.oldman, 1020, F.GB, F.S_B * 1.05, f=1, bow=0.08, tilt=-0.42, arm='carry', far_arm='carry',
                basket=2, layer=44, seed=11)
    out += F.P_(u, M.child, 900, F.GB, F.S_B * 0.65, f=1, tilt=-0.45, arm='carry', far_arm='carry', basket=1,
                layer=46, seed=12)
    # a little warm gold along the high edge of the slope
    P = F.smooth(*F.FB, n=120)
    hi = P[P[:, 1] < 300]
    for k in range(3):
        out.append(('w', np.vstack([hi, (hi + (6 + 6 * k, 8 + 6 * k))[::-1]]), M.GOLDH, 0.25, 30))
    return out


S = F.Scene('cover', 0.0, build=F.b_B(stage=2, pile=False, props=False), dyn=dyn, cam=(1.32, 1230, 470), seed=7, speed=99999)
S.post = F.WINTER
ink2.BOIL = None
fr = np.clip(S.frame(1.0), 0, 255).astype(np.uint8)
im = Image.fromarray(fr)
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(124, True)
txt = 'One basket at a time.'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=10)
d.text((64 - l, 112 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=10, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((70 - l, 226 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

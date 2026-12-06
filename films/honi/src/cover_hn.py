"""Thumbnail for Honi and the Carob Tree -> cover.png (1920x1080) and cover.jpg (1280x720).
The question in one frame, from shot 7: the dry road and the marker stone; at lower left the old planter on his knees,
both hands round the hand-high sapling; at right Honi in his indigo cloak, head back in a laugh, one open hand tipped
toward the sapling; far behind, the dark crowns of the two old carob trees. "Seventy years?" handwritten top left on the
pale sky. Nothing in the bottom fifth but road."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_hn as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['laugh']
s._cam = lambda u: (1.9, 1000, 545)


def dyn(u, S_):
    out = F.planter_kneel(u, mouth='smile')
    out += F.hfig(u, 'honi', F.HX, f=-1, layer=34, seed=11, near=F.M.H['palm_tip'], far=(-4, -124), staff='far',
                  tilt=-0.28, bow=-0.04, mouth='open', brow='up')
    return out


s._dyn = dyn
t = s.start + 1.0
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr)
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(150, True)
txt = 'Seventy years?'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((64 - l, 128 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1860 - (r_ - l) - l, 96 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

"""Thumbnail for Eat, My Coat! -> cover.png (1920x1080) and cover.jpg (1280x720).
The dip in one frame, from the film's own two-shot at the head of the table: at the centre left Nasruddin in the indigo coat
with its cream fur collar and his big white turban, bending his head kindly toward his own wide sleeve, its fur cuff in
a steaming bowl of orange soup; at the right the host in saffron gold, eyes wide open circles, brows high, mouth a small
O, his spoon stopped in the air. Warm lantern gold behind. "Eat, my coat!" handwritten top right. Nothing in the bottom
fifth but the tablecloth."""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_nc as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['stared']


def dyn(u, S_):
    out = F.nas_cushion(u, near=F.DIP, far=(104, -132), wet=0.7, tilt=0.3, eyes='down', brow='kind')
    out += F.host_seated(u, near=(120, -150), eyes='wide', brow='up', mouth='O')
    out += F.spoon_items(F.H_X - 152, F.SEAT - 160, ang=math.pi + 0.35, L=52)
    out += F.table_dressing(u, nbowl=0.9)
    return out


s._dyn = dyn
s._cam = lambda u: (2.3, 3560, 455)
t = s.start + 0.6
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr)
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(150, True)
txt = 'Eat, my coat!'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((1880 - (r_ - l) - l, 128 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((64 - l, 96 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

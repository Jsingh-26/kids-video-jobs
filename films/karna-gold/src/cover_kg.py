"""Thumbnail for Karna's Gold -> cover.png (1920x1080) and cover.jpg (1280x720).
The gift in one frame, from the film's own valley at sunset: the two gold hills across the right, Karna in white with
the red sash at the centre, one arm open up toward the gold, the other hand open low toward the two farmers at the
right (indigo with a hoe, olive with a basket), who look up at it; small at the left under the tree, Arjuna in
red-brown with the balance, watching, and Krishna beside him. "They are yours." handwritten top left over the sky.
Nothing in the bottom fifth but ground."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_kg as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['those']


def dyn(u, S_):
    out = F.man(u, 'karna', F.KA_X + 60, f=1, arm='up', far_arm='giftlow', light='sunset', tilt=-0.1)
    out += F.man(u, 'farmer1', F.F1_X, f=-1, arm='hoe', hoe='shoulder', light='sunset', layer=46, tilt=-0.3)
    out += F.man(u, 'farmer2', F.F1_X + 130, f=-1, arm='basket', basket=True, light='sunset', layer=48, tilt=-0.3)
    out += F.man(u, 'arjuna', F.ROCK_X + 20, f=1, arm='balance', prop=False, wrap=True, brow='stern', light='sunset')
    hx, hy = F.hand_world(F.ROCK_X + 20, F.RY, F.S_V, 1, 'balance')
    out += F.balance_items(hx, hy, s=0.66, tilt=0.12, left=['g', 'g'], right=[], L=70)
    out += F.man(u, 'krishna', F.KR_X, f=1, arm='clasp', light='sunset')
    return out


s._dyn0 = s._dyn
_d = s._dyn


def dyn_all(u, S_):
    full = _d(u, S_)
    n_base = len(_d.__closure__ and [] or [])
    return full


# the valley scene's own sky, hills and sun, with this frame's figures
def d_cover(u, S_):
    out = F.sky_items('sunset') + F.hills_items(1.0, 'sunset') + F.sun_disc(*F.SUN_SET)
    return out + dyn(u, S_)


s._dyn = d_cover
s._cam = lambda u: F.cam_ground(0.82, 1620, frac=0.74)
t = s.start + 3.0
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr)
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(150, True)
txt = 'They are yours.'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((64 - l, 128 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1860 - (r_ - l) - l, 96 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

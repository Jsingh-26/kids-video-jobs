"""Thumbnail for Where Love Is -> cover.png (1920x1080) and cover.jpg (1280x720).
The wait in one frame, from the film's own shot 8 (no new drawing): the small high window from inside, turned to dusk,
snow falling through a band of street-lamp gold; outside on the snow line the patched felt boots and the shovel's
blade; at the lower right Martin in his rust apron, face lifted to the glass, his hand already up at the pane, lit warm
by the lamp beside him. "He waited all day." handwritten top left in paper colour over the dark wall. No Christmas or
religious symbol anywhere."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_wl as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['soldier']
F.BOOTS_S = 1.75
dyn0 = s._dyn


def dyn(u, S_):
    out = dyn0(u, S_)
    band = np.array([(700, 200), (1100, 200), (1320, 640), (820, 640)], float)
    out.append(('w', band, F.LAMPG, 0.55, 1))
    out += F.snow_dots(u, 520, 1400, 180, 460, n=30, L=2, seed=9, speed=0)
    return out


s._dyn = dyn
s.post = lambda out, u, cam, S_=None: F.tint(out, 0.42, (96, 106, 150), glows=[(1800, F.BENCHB - 40, 560), (1100, 420, 300)],
                                            cam=cam)
t = s.start + s.L(F.T('tapped')) + 0.62          # the hand up at the pane
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr).crop((0, 0, 1920, 1080))
im = ImageEnhance.Contrast(im).enhance(1.1)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(132, True)
txt = 'He waited all day.'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((60 - l, 104 - (b - t_) / 2 - t_), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1860 - (r_ - l) - l, 96 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

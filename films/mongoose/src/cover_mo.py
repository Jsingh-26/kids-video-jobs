"""Thumbnail for The Loyal Mongoose -> cover.png (1920x1080) and cover.jpg (1280x720).
The moment before, in one frame, from the film's own gate drawing (shot 17's place, no new drawing): the path at the
gate in pale morning light; at the right, large, the mother in indigo with the full terracotta pot on her head, both
hands on it, looking down; in front of her, sitting up and looking up at her with its head tilted, the grey-brown
mongoose with the small dark umber smudge on its muzzle; behind it at the left the cream house wall and the open, dark
doorway. "She did not look." handwritten top left in dark ink over the sky. Nothing broken, no snake, no baby, no red."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_mo as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['callout']


def dyn(u, S_):
    out = F.mg(u, 'look', 1545, F.GY, f=1, tilt=-0.36, stain=True, s=F.MS * 1.3)
    out += F.mom(u, 1730, F.GY, f=-1, arm='m_pot', far_arm='m_potb', pot='head', tilt=0.24, eyes='down')
    return out


s._dyn = dyn
s._cam = lambda u: (1.75, 1330, 528)
s.post = F.post_light('morning')
t = s.start + 0.5
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr).crop((0, 0, 1920, 1080))
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(138, True)
txt = 'She did not look.'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((64 - l, 120 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((68 - l, 236 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

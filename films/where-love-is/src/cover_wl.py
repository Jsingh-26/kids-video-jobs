"""Thumbnail for Only a Guest -> cover.png (1920x1080) and cover.jpg (1280x720).
The night on the roof in one frame, taken from the film's own shot 6 (no new drawing): the indigo sky and the crescent
moon, the flat palace roof with its parapet teeth and the traveller on it with his staff and small lamp, searching;
below, cut open, the king sitting up in his golden bed, looking up. "A camel? On a roof?" handwritten top right over
the empty sky. No camel is drawn."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_wl as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['god']
t = s.start + s.L(F.T('stranger')) + 0.6        # the walker stopped above the bed, the king looking up
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr).crop((0, 0, 1920, 1080))
im = ImageEnhance.Contrast(im).enhance(1.12)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, x, y in (('A camel?', 150, 1560, 130), ('On a roof?', 150, 1560, 290)):
    f = F.font(size, True)
    l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t_) / 2 - t_), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1640 - (r_ - l) / 2 - l, 980 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

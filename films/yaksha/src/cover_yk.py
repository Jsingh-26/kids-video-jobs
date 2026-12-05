"""Thumbnail for Which Brother Would You Save? -> cover.png (1920x1080) and cover.jpg (1280x720).
The choice in one frame, from the film's own shot 15 (no new drawing): the lake in warm afternoon light, the cool water
across the right; on the bank the four brothers lying in a row as if asleep (two green, red-brown with his bow, rust
with his mace); Yudhishthira in ochre standing over them with his staff, head bowed toward them; the white crane on its
stone at the right. "Choose one." handwritten top right over the sky."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_yk as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['needed']
s._cam = lambda u: (1.45, 1360, 640)
t = s.start + s.L(F.T('needed')) - 0.2        # standing over the row, the palace not yet drawn
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr).crop((0, 0, 1920, 1080))
im = ImageEnhance.Contrast(im).enhance(1.12)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, x, y in (('Choose one.', 170, 1430, 150),):
    f = F.font(size, True)
    l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t_) / 2 - t_), txt, font=f, fill=paper, stroke_width=12, stroke_fill=ink)
f = F.font(58, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1430 - (r_ - l) / 2 - l, 280 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=paper, stroke_width=8, stroke_fill=ink)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

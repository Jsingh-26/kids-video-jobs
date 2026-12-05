"""Thumbnail for Is That So? -> cover.png (1920x1080) and cover.jpg (1280x720).
The handover in one frame (plan section 6), drawn from the film's own yard and figures: at the right, large, the small
straw-robed master seated on the temple step, calm, looking down at the persimmon bundle just put into his arms; at
the left the two parents standing over him, brows hard down, the mother's arms still held out and empty, a few sound
ticks in the air between them. Behind, faint, the far cone mountain. "Is that so?" handwritten top right. Every arm low
and forward; nothing pointed at his face; the bundle and the text clear of the bottom fifth."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
from ink2 import at_time, render_items, compose, to_image
import film_is as F
import figs_is as I

S = {s.name: s for s in F.SCENES}['take']
u = 0.0
items = at_time(S.items(), 1e9)
dyn = F.hk_seat(u, F.HX, F.STEP_Y, near='cradle', baby='small', eyes='down', tilt=0.2)
dyn += F.seat_props(u)
dyn += F.jfig(u, 'mother', F.MX, F.PATH_Y, f=1, seed=32, near='offer', far='offer', brow='angry', layer=42, bow=0.12)
dyn += F.jfig(u, 'father', F.FX, F.PATH_Y, f=1, seed=31, near='side', brow='angry', layer=40, bow=0.22, mouth='open')
dyn += I.ticks(F.FX + 92, F.PATH_Y - 262, 1, 3, s=1.0, L=60, k=0.7)
ink2.BOIL = None
cam = (1.75, 1205, 590)
D, WF = render_items(items + dyn, cam)
im = to_image(compose(D, WF)).convert('RGB')
im = ImageEnhance.Contrast(im).enhance(1.1)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
for txt, size, x, y in (('Is that so?', 150, 1420, 140),):
    f = F.font(size, True)
    l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
    d.text((x - (r_ - l) / 2 - l, y - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(58, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((250 - (r_ - l) / 2 - l, 120 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

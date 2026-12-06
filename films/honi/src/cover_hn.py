"""Thumbnail for Honi and the Carob Tree -> cover.png (1920x1080) and cover.jpg (1280x720).
The question in one frame, from the film's own home two-shot (shot 15) in the dawn light: large at the right the golden
deer with the wide antlers resting on folded legs, his chin on the clean pale stone; at the left the king in crimson, no
bow, one hand open toward the deer, his head bent to look. (The plan's small far doe is
left out: at thumbnail size it read as standing beside the king.) "Not his turn." handwritten top left over the sky. Nothing in the bottom fifth but ground."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import ink2
import film_hn as F
from stt import frame_at

for sc in F.SCENES:
    sc.texts = []
S = {s.name: s for s in F.SCENES}
s = S['kingof']
dyn0 = s._dyn


def dyn(u, S_):
    out = F.banyan_at_block(u)
    out += F.king_at(u, F.KING15, arm='offer', f=1, layer=44, bow=0.06)
    return out


s._dyn = dyn
s._cam = lambda u: (1.6, 4400, 455)
t = s.start + s.L(F.T('gave')) + 0.9          # the hand open toward the deer
ink2.BOIL = None
fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
im = Image.fromarray(fr)
im = ImageEnhance.Contrast(im).enhance(1.08)
d = ImageDraw.Draw(im)
paper = tuple(int(c) for c in ink2.PAPER)
ink = tuple(int(c) for c in ink2.INK)
f = F.font(150, True)
txt = 'Not his turn.'
l, t_, r_, b = d.textbbox((0, 0), txt, font=f, stroke_width=12)
d.text((64 - l, 128 - (b - t_) / 2 - t_), txt, font=f, fill=ink, stroke_width=12, stroke_fill=paper)
f = F.font(54, False)
l, t_, r_, b = d.textbbox((0, 0), 'Wisdom Tales', font=f, stroke_width=8)
d.text((1860 - (r_ - l) - l, 96 - (b - t_) / 2 - t_), 'Wisdom Tales', font=f, fill=ink, stroke_width=8, stroke_fill=paper)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

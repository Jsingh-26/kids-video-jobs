"""Thumbnail for Myths in Ink film 3 (Osiris), plan section 8 (the in-film fallback; the upload thumbnail is made in
ChatGPT from plan/package.md's prompt): cream paper; the ornamented chest on the right, its lid a hand open on an umber
gap; above it one large Eye of Horus in the accent Egyptian blue (the only colour); EGYPT'S / GREATEST / MYTH in heavy ink
capitals on the left, cap height ~1/7 of the frame. No faces, blood, arrows or circles.

    python3 thumb.py OUT.jpg [check.png]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
import ink2
import props_eg as PE
from ink2 import Sketch, at_time, render_items, compose, to_image
from pal import SAND

W, H = 1920, 1080
sk = Sketch(5, speed=99999)
sk.at(-50).on(0)
sk.wash(np.array([(-40, 880), (W + 40, 880), (W + 40, H + 40), (-40, H + 40)]), SAND, 0.30)
sk.on(10).at(-50)
sk.add(ink2.seg((880.0, 882.0), (1890.0, 882.0)), w=2.4)
PE.chest(sk, 1390, 880, s=1.75, f=1, t0=-50, dur=0.1, layer=20, state='open', lid=0.12)
PE.wedjat(sk, 1440, 250, s=2.0, f=1, t0=-50, dur=0.1, layer=60)

ink2.BOIL = None
D, WF, R, LT = render_items(at_time(sk.items, 1e9), (1.0, 960, 540))
arr = compose(D, WF, R, LT, night=0.0)

# ---- the lettering: heavy ink capitals, cap height ~1/7 of the frame
fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf')
fnt = ImageFont.truetype(fp, 176)
fnt.set_variation_by_name('ExtraBold')
mask = Image.new('L', (W, H), 0)
dm = ImageDraw.Draw(mask)
x0 = 64
for txt, y in (("EGYPT'S", 40), ('GREATEST', 236), ('MYTH', 432)):
    xx = x0
    for ch in txt:
        dm.text((xx, y), ch, font=fnt, fill=255)
        xx += fnt.getlength(ch) - 4
M = np.asarray(mask, np.float32)[..., None] / 255.0
_, G = ink2.paper()
M = M * np.clip(0.9 + 0.1 * G[..., None], 0, 1)
arr = arr * (1 - M) + ink2.INK[None, None, :] * 0.82 * M

im = to_image(arr)
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/thumb.jpg'
im.save(out.rsplit('.', 1)[0] + '.png')
im.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
print('wrote', out)
if len(sys.argv) > 2:
    im.resize((320, 180), Image.LANCZOS).resize((640, 360), Image.NEAREST).save(sys.argv[2])
    print('wrote', sys.argv[2])

"""Thumbnail for Lost Worlds film 1, 'Pompeii: The Last Day, Hour by Hour' (script.md section 8): warm cream paper,
dark ink. The pine-shaped column fills the right two thirds, rising from a small mountain on the far shore of the bay;
ember orange at the base of the column only, ash grey in its crown. Lower left foreground, small: one figure seen from
behind at a parapet (the boy), no face. Words, left, in heavy ink capitals on two lines: THE LAST DAY; under them,
smaller, in ember orange: HOUR BY HOUR. No casts, no bodies, no faces, no arrows.

    python3 thumb.py OUT.jpg [check.png]

Writes OUT (1280x720 JPEG, the upload size), OUT's .png at full size, and with a second path a phone-size check
(160 px wide and 320 px wide, shown 2x) - the column must still read at 160 px."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2, fx, cast
import sets as S
from ink2 import Sketch, at_time, render_items, compose, to_image

W, H = 1920, 1080
sk = Sketch(5, speed=99999)
sk.at(-50)
an = S.set_mountain(sk, 'long', pre=True, tod='noon', seed=21, x0=-200, width=3450)
# the parapet and the boy, lower left
sk.on(30).at(-50)
par = S._parapet(sk, S._Run(sk, -50, True, 30, None, None), -40, 1960, 950, 1030, 1030, balusters=False)
B = cast.figure('boy', 'stand', view='back', held=None)
cast.put(sk, B, 330, 1090, s=1.05, mode='wash', layer=22)
items = at_time(sk.items, 1e9)
base = an['summit']
items += fx.column_items(3.0, base, h=500, k=1.0, wind=1, spread=0.4, dark=0.55, glow=1.0, seed=11, L=40, scale=1.0)
ink2.BOIL = None
D, WF, R, LT = render_items(items, (1.0, 960, 540))
arr = compose(D, WF, R, LT, night=0.0)

fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf')


def letter(arr, lines, x0, col, size, weight, track=-4):
    fnt = ImageFont.truetype(fp, size)
    fnt.set_variation_by_name(weight)
    mask = Image.new('L', (W, H), 0)
    dm = ImageDraw.Draw(mask)
    halo = Image.new('L', (W, H), 0)
    dh = ImageDraw.Draw(halo)
    for txt, y in lines:
        xx = x0
        for ch in txt:
            dm.text((xx, y), ch, font=fnt, fill=255)
            dh.text((xx, y), ch, font=fnt, fill=255, stroke_width=10, stroke_fill=255)
            xx += fnt.getlength(ch) + track
    from PIL import ImageFilter
    Hm = np.asarray(halo.filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255.0
    arr = arr * (1 - 0.55 * Hm) + ink2.PAPER[None, None, :] * 0.55 * Hm      # a paper halo keeps the words readable
    M = np.asarray(mask, np.float32)[..., None] / 255.0
    _, G = ink2.paper()
    M = M * np.clip(0.9 + 0.1 * G[..., None], 0, 1)
    return arr * (1 - M) + np.asarray(col, np.float32)[None, None, :] * M


arr = letter(arr, [('THE LAST', 40), ('DAY', 232)], 70, ink2.INK * 0.98, 214, 'ExtraBold')
arr = letter(arr, [('HOUR BY HOUR', 470)], 78, ink2.RED, 92, 'Bold', track=4)
im = to_image(arr)
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/thumb.jpg'
im.save(out.rsplit('.', 1)[0] + '.png')
im.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
print('wrote', out)
if len(sys.argv) > 2:
    a = im.resize((160, 90), Image.LANCZOS).resize((320, 180), Image.NEAREST)
    b = im.resize((320, 180), Image.LANCZOS).resize((640, 360), Image.NEAREST)
    c = Image.new('RGB', (980, 380), 'white')
    c.paste(a, (10, 10)); c.paste(b, (340, 10))
    c.save(sys.argv[2])
    print('wrote', sys.argv[2])

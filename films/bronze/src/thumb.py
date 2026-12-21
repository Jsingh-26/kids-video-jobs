"""Thumbnail (drawn stand-in) for Lost Worlds film 2, 'The Bronze Age Collapse: Who Were the Sea Peoples?' (script.md
section 8). The owner's chosen ChatGPT version replaces it (review/thumbnail-final.jpg) when he has made one.
A Sea Peoples warship with a bird-head prow, large on the left, on a sea with a verdigris wash; a palace on a far hill
with one thin smoke column; words right: WHO WERE / THEY?

    python3 thumb.py OUT.jpg [check.png]
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
import props_ba as PB
import sets as S
from ink2 import Sketch, at_time, render_items, compose, to_image

W, H = 1920, 1080
sk = Sketch(5, speed=99999)
sk.at(-50)
# sea with a verdigris wash
sk.on(2)
S.sea(sk, -50, 1970, 600, 1100, a=0.7, wa=0.0)
sea = np.array([(-50, 600), (1970, 600), (1970, 1100), (-50, 1100)], float)
S.wash(sk, sea, (62, 138, 120), a=0.42)
an = PB.ship(sk, 520, 800, kind='sea', s=1.45, pre=True, layer=40, water=False)
items = at_time(sk.items, 1e9)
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


arr = letter(arr, [('WHO WERE', 190), ('THEY?', 350)], 990, ink2.INK * 0.98, 140, 'ExtraBold')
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

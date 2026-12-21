"""Thumbnail for Myths in Ink film 2 (Ragnarok), plan section 8: umber-washed paper; a wolf's open jaw in brown-black
ink filling the right two thirds, about to close on a small ochre sun-disc (the only warm thing); one small green leaf
at the lower left edge (the accent ink); THE GODS / LOSE upper left in heavy ink capitals, cap height ~1/7 of the
frame. No faces, arrows or circles.

    python3 thumb.py OUT.jpg [check.png]

Drawn at 1920x1080 with the film's engine (ink, washes, paper); the lettering is set in EB Garamond ExtraBold over
the finished drawing in the film's ink colour, roughened by the paper grain. Writes OUT (1280x720 JPEG, the upload
size) and OUT's .png at full size; with a second path also a phone-size check (320x180, shown 2x)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
import ink2
import beasts
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly, rot
from pal import UMBERW, IRON

W, H = 1920, 1080
SUN = (850.0, 822.0)
SUN_R = 70.0

sk = Sketch(5, speed=99999)
# ---- umber-washed paper
sk.at(-50).on(0)
sk.wash(np.array([(-40, -40), (W + 40, -40), (W + 40, H + 40), (-40, H + 40)]), UMBERW, 0.42)

# ---- the jaw: the close-up wolf head (brown-black), facing left, the gape opening toward the sun
S = 16.0
F = beasts.wolf_head(jaw=0.6, kind='fenrir', head=-0.04, detail=1, tone=2.0, ruff=True, big=True, s_big=S,
                     col=(92, 74, 62), glaze=0.25, eye=IRON)
HINGE = (1500.0, 612.0)
J = np.array(F.anchors['jaw_hinge'])
HX, HY = HINGE[0] + J[0] * S, HINGE[1] - J[1] * S       # f=-1: frame x = HX - local_x * S
sk.on(20).at(-50)
beasts.put(sk, F, HX, HY, s=S, f=-1, lw=2.8)
tip_u = beasts.anchor(F, 'upper_jaw_tip', HX, HY, S, -1)
tip_l = beasts.anchor(F, 'jaw_tip', HX, HY, S, -1)
print('upper tip', np.round(tip_u), 'lower tip', np.round(tip_l))

# ---- the sun, small and warm, between the jaws' tips (the only warm thing in the picture)
sk.on(21).at(-50)     # lo 1 of the head: inside the gape, under both jaws
beasts.sun_disc(sk, SUN[0], SUN[1], r=SUN_R, spiral=True, seed=3)

# ---- one small green leaf at the lower left edge (mistletoe: a blunt, narrow leaf) in the accent ink
sk.on(60).at(-50)
c = np.array([118.0, 1000.0])
ang = -0.55
t = np.linspace(0, 1, 24)
half = 15 * np.sin(np.pi * t) ** 0.75 * (1 - 0.25 * t)
mid = np.stack([t * 96, 3 * np.sin(np.pi * t)], 1)
leaf = np.vstack([mid + np.stack([0 * t, -half], 1), (mid + np.stack([0 * t, half], 1))[::-1]])
leaf = rot(leaf, (0, 0), ang) + c
sk.redfill(leaf, a=0.8)
sk.red(rot(np.stack([np.linspace(-26, 80, 20), 2.5 * np.sin(np.linspace(0, np.pi, 20))], 1), (0, 0), ang) + c,
       w=2.2)
sk.red(np.vstack([leaf, leaf[:1]]), w=1.8)

ink2.BOIL = None
D, WF, R, LT = render_items(at_time(sk.items, 1e9), (1.0, 960, 540))
arr = compose(D, WF, R, LT, night=0.32)

# ---- the lettering: heavy ink capitals, cap height ~1/7 of the frame
fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf')
fnt = ImageFont.truetype(fp, 232)
fnt.set_variation_by_name('ExtraBold')
mask = Image.new('L', (W, H), 0)
dm = ImageDraw.Draw(mask)
x0 = 64
for txt, y in (('THE GODS', 34), ('LOSE', 230)):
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

"""Thumbnail for Myths in Ink film 2 (Ragnarok), plan section 8: umber-washed paper; a wolf's open jaw in brown-black
ink filling the right two thirds, about to close on a small ochre sun-disc (the only warm thing); one small green leaf
at the lower left edge; THE GODS / LOSE in heavy ink capitals upper left. No faces, arrows or circles.
python3 thumb.py OUT.jpg  (drawn at 1920x1080, saved 1280x720 JPEG and OUT.png full size)"""
import sys
import numpy as np
from PIL import Image
import ink2, beasts, sets
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly

SUNX, SUNY = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (760.0, 560.0)
NIGHT = float(sys.argv[2]) if len(sys.argv) > 2 else 0.55
sk = Sketch(5, speed=99999)
sk.at(-50); sk.on(1)
F = beasts.wolf_head(jaw=0.75, kind='fenrir', head=-0.12, detail=1, ruff=True)
beasts.put(sk, F, 1500, 560, s=10.5, f=-1, lw=2.6)
sk.on(12); sk.at(-50)
beasts.sun_disc(sk, SUNX, SUNY, r=70, drain=0.0)
sk.on(40); sk.at(-50)
try:
    sets.green_tufts  # the risen-earth grass helper, if present
except AttributeError:
    pass
# one small green leaf, lower left (accent ink: the only green)
leaf = np.array([(70, 1000), (100, 968), (140, 952), (168, 958), (150, 984), (112, 1004), (70, 1000)], float)
sk.redfill(leaf, a=0.85)
sk.red(np.array([(58, 1012), (90, 990), (128, 972), (160, 960)], float), w=2.4)
sk.on(60); sk.at(-50)
sk.text('THE GODS', 70, 70, size=190, font='serif_b', anchor='lt', track=4)
sk.text('LOSE', 70, 280, size=190, font='serif_b', anchor='lt', track=4)
ink2.BOIL = None
D, WF, R, LT = render_items(at_time(sk.items, 1e9), (1.0, 960, 540))
im = to_image(compose(D, WF, R, LT, night=NIGHT))
out = sys.argv[1]
im.save(out.rsplit('.', 1)[0] + '.png')
im.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
print('wrote', out)

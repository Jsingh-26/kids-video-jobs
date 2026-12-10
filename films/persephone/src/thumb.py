"""Thumbnail for Myths in Ink film 1: the split pomegranate of the opening on the dark desk (umber, lit by one soft light),
one large seed set apart in front of it, and two lines of heavy ink capitals: ONE SEED / NOT SIX.
python3 thumb.py OUT.jpg  (drawn at 1920x1080, saved 1280x720 JPEG and OUT.png full size)"""
import sys
import numpy as np
from PIL import Image
import ink2, cards, cast
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly

sk = Sketch(5, speed=99999)
sk.at(-50)
sk.on(1)
sk.glow(ellpoly(1330, 600, 600, 470), 0.95)
cards.pomegranate_split(sk, 1420, 760, s=1.7, t0=-50, dur=1.0, loose=0, glow=0.0)
sk.glow(ellpoly(420, 840, 200, 150), 0.9)
cast.seed(sk, 420, 830, s=13.0, ang=-0.4, layer=40)
sk.at(-50)
sk.on(60)
sk.text('ONE SEED', 70, 110, size=200, font='serif_b', anchor='lt', track=4)
sk.text('NOT SIX', 70, 340, size=200, font='serif_b', anchor='lt', track=4)
sk.red(np.array([(80, 585), (520, 585)]), w=10)
ink2.BOIL = None
D, WF, R, LT = render_items(at_time(sk.items, 1e9), (1.0, 960, 540))
im = to_image(compose(D, WF, R, LT, night=0.66))
out = sys.argv[1]
im.save(out.rsplit('.', 1)[0] + '.png')
im.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
print('wrote', out)

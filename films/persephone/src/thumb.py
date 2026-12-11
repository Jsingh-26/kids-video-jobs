"""Thumbnail for Myths in Ink film 1, on the warm paper of the film: ONE SEED (ink) / NOT SIX (red), one red seed beside
five pale outlines (the cold open's image), and the split pomegranate. No spotlight. (Second critique: the dark version
was muddy and used the oval vignette.)
python3 thumb.py OUT.jpg  (drawn at 1920x1080, saved 1280x720 JPEG and OUT.png full size)"""
import sys
import numpy as np
from PIL import Image
import ink2, cards, cast
from ink2 import Sketch, at_time, render_items, compose, to_image, ellpoly
sk = Sketch(5, speed=99999)
sk.at(-50); sk.on(1)
cards.pomegranate_split(sk, 1400, 720, s=1.85, t0=-50, dur=1.0, loose=0, glow=0.0)
cast.seed(sk, 190, 800, s=15.0, ang=-0.4, layer=40)
for k in range(5):
    cast.seed(sk, 370 + k * 125, 805, s=11.0, ang=-0.4, ghost=True, layer=40)
sk.on(60); sk.at(-50)
sk.text('ONE SEED', 70, 90, size=200, font='serif_b', anchor='lt', track=4)
sk.text('NOT SIX', 70, 320, size=200, font='serif_b', anchor='lt', track=4, red=True)
ink2.BOIL = None
D, WF, R, LT = render_items(at_time(sk.items, 1e9), (1.0, 960, 540))
im = to_image(compose(D, WF, R, LT, night=0.0))
out = sys.argv[1]
im.save(out.rsplit('.', 1)[0] + '.png')
im.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
print('wrote', out)

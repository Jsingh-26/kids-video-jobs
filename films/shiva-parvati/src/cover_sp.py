"""cover still for What Do You See? -> cover.png (1920x1080) and cover.jpg (1280x720)
left half bare ink (Shiva's seeing), right half in colour (Parvati's)"""
import os
import numpy as np
from PIL import Image
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import film_sp as F


def thick(items, k=1.45, wk=1.2):
    out = []
    for it in items:
        if it[0] == 's':
            out.append(('s', it[1], it[2] * k, min(1.0, it[3] * 1.1), it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], min(1.0, it[3] * wk), it[4]))
        else:
            out.append(it)
    return out


sk = Sketch(3, speed=1e9)
F.kailash(sk, t0=-10, trident=False)
items = at_time(sk.items, 1e9)
items += F.sh(1e9 - 1, [(-100, dict(eyes='open', mouth='faint'))])
items += F.pv(1e9 - 1, [(-100, dict(eyes='open', mouth='smile', hand='flower'))])
items = thick(items)
ink2.BOIL = None
cam = (1.75, F.MID2[0] - 10, 585)
D, WF = render_items(items, cam)
F.draw_text(D, dict(txt='What Do You See?', size=150, bold=True, x=960, y=140, t0=-10, dur=0.1), 0)
F.draw_text(D, dict(txt='Wisdom Tales', size=58, x=960, y=258, t0=-10, dur=0.1, a=0.85), 0)
out = compose(D, WF)
yy, xx = F.grid()
keep = np.clip((xx - 930) / 120.0, 0, 1)
out = F.drain(out, 1.0, keep=keep)
im = to_image(out)
im.save(os.environ.get('COVER_PNG', 'cover.png'))
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save(os.environ.get('COVER_JPG', 'cover.jpg'), quality=92)
print('ok')

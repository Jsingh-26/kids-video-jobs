"""cover still for The Last Journey to Maghar -> mix/cover.png (1920x1080) and mix/cover.jpg (1280x720)"""
import numpy as np
from PIL import Image
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, smooth
import film_mg as F


def thick(items, k=1.6, wk=1.3):
    out = []
    for it in items:
        if it[0] == 's':
            out.append(('s', it[1], it[2] * k, min(1.0, it[3] * 1.1), it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], min(1.0, it[3] * wk) if it[2] != ink2.HIC else it[3], it[4]))
        else:
            out.append(it)
    return out


sk = Sketch(5, speed=1e9)
sk.on(0).at(-10)
F.sky_wash(sk, 900, 0.5)
sk.on(1)
sk.add(smooth((-100, 905), (900, 900), (2100, 910)), w=2.0, a=0.7)
F.soft_wash(sk, -200, 2200, 905, 1200, F.DUST, 0.45, n=4, ramp=10)
sk.on(2)
F.kashi(sk, 40, 520, 840, s=0.62, gold=0.6, boats=1, people=5, spires=4, seed=4)
sk.on(3)
for x, y, s in ((700, 935, 2.0), (880, 965, 2.2), (1060, 930, 1.9)):
    F.marigold(sk, x, y, s)
items = at_time(sk.items, 1e9)
items += F.walkfig(0.3, F.kabir, 1380, 1000, 2.0, period=1.5, amp=0.45, layer=20, seed=7, bow=0.16, sheet=True,
                   arm='stick', eyes='open', mouth='smile')
items = thick(items)
ink2.BOIL = None
D, WF = render_items(items, (1.0, 960, 540))
F.draw_text(D, dict(txt='The Last Journey', size=150, bold=True, x=640, y=140, t0=-10, dur=0.1), 0)
F.draw_text(D, dict(txt='to Maghar', size=150, bold=True, x=640, y=300, t0=-10, dur=0.1), 0)
F.draw_text(D, dict(txt='Wisdom Tales', size=60, x=640, y=430, t0=-10, dur=0.1), 0)
im = to_image(compose(D, WF))
im.save('mix/cover.png')
im.resize((1280, 720), Image.LANCZOS).convert('RGB').save('mix/cover.jpg', quality=92)
print('ok')

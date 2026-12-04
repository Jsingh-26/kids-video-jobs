"""python3 stt.py out.png t1 t2 ... -> contact sheet (3 per row, 640x360 each) at global video times"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import ink2, film_gk as F
from ink2 import to_image


def frame_at(t):
    k = max(i for i, s in enumerate(F.SCENES) if s.start <= t)
    cur = F.SCENES[k].frame(t - F.SCENES[k].start)
    xf = getattr(F.SCENES[k], 'xf_in', F.XF)
    if k > 0 and xf > 0 and t < F.SCENES[k].start + xf:
        prev = F.SCENES[k - 1].frame(t - F.SCENES[k - 1].start)
        w = F.ss((t - F.SCENES[k].start) / xf)
        cur = prev * (1 - w) + cur * w
    return cur


if __name__ == '__main__':
    out = sys.argv[1]
    ts = [float(a) for a in sys.argv[2:]]
    cols = 3 if len(ts) > 1 else 1
    sz = (640, 360) if len(ts) > 1 else (1920, 1080)
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new('RGB', (sz[0] * cols, sz[1] * rows), 'white')
    for i, t in enumerate(ts):
        ink2.BOIL = int(t * F.FPS) // 2
        im = to_image(frame_at(t)).resize(sz)
        ImageDraw.Draw(im).text((8, 6), f'{t:.1f}', fill=(200, 0, 0))
        sheet.paste(im, ((i % cols) * sz[0], (i // cols) * sz[1]))
    sheet.save(out)

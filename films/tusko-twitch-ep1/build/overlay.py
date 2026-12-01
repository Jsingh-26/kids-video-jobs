"""2D layer over the rendered frames (plan B00, flashes, B09d grade, iris, B11 end card).
Usage: python3 overlay.py RENDER_DIR OUT_DIR PLATE.png [IRIS_NX IRIS_NY] [STEP]
RENDER_DIR holds f00000.png ... for 0-6359 at the render frame rate; OUT_DIR gets frames 0-6659."""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter
import titles

GOLD = (255, 248, 230)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Overlay:
    def __init__(self, W, H, plate=None, iris=(0.5, 0.55)):
        self.W, self.H = W, H
        s = H / 1080.0
        self.glow_title = titles.Writer([('Glow Films', (255, 248, 230))], titles.caveat(int(150 * s)), W, H,
                                        W / 2, H * 0.64, outline=(176, 112, 40), ow=max(1, int(3 * s)), glow=(255, 196, 90))
        self.series = titles.Writer([('Tusko', (181, 103, 58)), (' and ', (255, 255, 255)), ('Twitch', (242, 180, 90))],
                                    titles.caveat(int(170 * s)), W, H, W / 2, H * 0.44, outline=(255, 255, 255),
                                    ow=max(1, int(7 * s)))
        self.sub = titles.Writer([('Subscribe for more', (31, 111, 120))], titles.caveat(int(84 * s), 600), W, H,
                                 W / 2, H * 0.64, outline=(255, 244, 230), ow=max(1, int(2 * s)))
        self.plate = None
        if plate and os.path.exists(plate):
            self.plate = Image.open(plate).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18 * s))
        self.iris = iris

    def frame(self, f, im):
        W, H = self.W, self.H
        if f >= 6360:
            return self.end_card(f)
        a = np.asarray(im.convert('RGB')).astype(np.float32)
        # B00 glare resolving to the sun disc
        if f < 40:
            k = 1 - ease(f / 40.0)
            a = a * (1 - k) + np.array(GOLD, np.float32) * k
        # flashes
        if f == 3164 or f == 5267:
            a[:] = 255
        if f in (4908, 4909):
            a = a * 0.25 + np.array((221, 243, 255), np.float32) * 0.75
        # B09d: cold, lavender, -0.3 stop until the second beam arrives
        if 5760 <= f < 6040:
            k = ease((f - 5760) / 30.0) * (1 - ease((f - 5970) / 70.0))
            lav = np.array((217, 210, 242), np.float32) / 255
            a = a * (1 - 0.35 * k + 0.35 * k * lav) * (1 - 0.19 * k)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        # 'Glow Films' writes itself on 44-130, fades 165-195
        if 44 <= f < 195:
            p = (f - 44) / 86.0
            op = 1 - ease((f - 165) / 30.0)
            im = self.glow_title.draw(im, p, op)
        # iris: 6296-6346 closes to 6% of frame height on the contact point, holds, closed at 6356
        if f >= 6296:
            full = math.hypot(W, H)
            if f < 6346:
                r = full * (1 - ease((f - 6296) / 50.0)) + 0.06 * H * ease((f - 6296) / 50.0)
            elif f < 6350:
                r = 0.06 * H
            else:
                r = 0.06 * H * max(0.0, 1 - (f - 6350) / 6.0)
            yy, xx = np.mgrid[0:H, 0:W]
            cx, cy = self.iris[0] * W, self.iris[1] * H
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            m = np.clip((r - d) / 2.0 + 0.5, 0, 1)[..., None]
            im = Image.fromarray((np.asarray(im).astype(np.float32) * m).astype(np.uint8))
        return im

    def end_card(self, f):
        W, H = self.W, self.H
        cream = np.array((255, 244, 230), np.float32)
        base = np.asarray(self.plate).astype(np.float32) if self.plate is not None else np.tile(cream, (H, W, 1))
        up = ease((f - 6360) / 20.0)
        to_cream = ease((f - 6480) / 80.0)
        a = base * (1 - to_cream) + cream * to_cream
        a = a * up
        im = Image.fromarray(a.astype(np.uint8))
        if f >= 6380:
            im = self.series.draw(im, (f - 6380) / 110.0, 1.0, pen=True)
        if f >= 6550:
            im = self.sub.draw(im, 1.0, ease((f - 6550) / 30.0), pen=False)
        return im


if __name__ == '__main__':
    src, dst, plate = sys.argv[1], sys.argv[2], sys.argv[3]
    ix = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    iy = float(sys.argv[5]) if len(sys.argv) > 5 else 0.55
    step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    os.makedirs(dst, exist_ok=True)
    first = sorted(x for x in os.listdir(src) if x.endswith('.png'))[0]
    W, H = Image.open(os.path.join(src, first)).size
    ov = Overlay(W, H, plate, (ix, iy))
    last = None
    for f in range(0, 6660, step):
        p = os.path.join(src, f'f{f:05d}.png')
        if f < 6360:
            if os.path.exists(p):
                last = Image.open(p)
            elif last is None:
                continue
            out = ov.frame(f, last)
        else:
            out = ov.end_card(f)
        out.save(os.path.join(dst, f'f{f:05d}.png'))

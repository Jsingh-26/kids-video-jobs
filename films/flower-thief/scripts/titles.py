"""Hand-written title layer for Little Glow Films: text that writes itself on, letter by letter, with a glowing pen tip.
Used by animatic.py (opening ident and the ending). In the final film the same timing drives the Blender titles."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')


def caveat(size, wght=700):
    f = ImageFont.truetype(os.path.join(FONTS, 'Caveat.ttf'), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Writer:
    """Pre-renders one line of text (runs of (text, fill) pairs) and reveals it with a pen sweep."""

    def __init__(self, runs, font, W, H, cx, cy, outline=(70, 38, 12), ow=6, glow=None):
        self.W, self.H = W, H
        d = ImageDraw.Draw(Image.new('L', (1, 1)))
        full = ''.join(t for t, _ in runs)
        tw = d.textlength(full, font=font)
        asc, desc = font.getmetrics()
        x0, y0 = int(cx - tw / 2), int(cy - (asc + desc) / 2)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        x = x0
        for t, fill in runs:
            dl.text((x, y0), t, font=font, fill=fill + (255,), stroke_width=ow, stroke_fill=outline + (255,))
            x += d.textlength(t, font=font)
        if glow:
            a = layer.split()[3].filter(ImageFilter.GaussianBlur(22))
            g = Image.new('RGBA', (W, H), glow + (0,)); g.putalpha(a.point(lambda v: int(v * 0.75)))
            base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); base.alpha_composite(g); base.alpha_composite(layer); layer = base
        self.layer = layer
        al = np.asarray(layer.split()[3]).astype(np.float32) / 255
        cols = np.where(al.max(axis=0) > 0.05)[0]
        self.xa, self.xb = (int(cols.min()), int(cols.max())) if len(cols) else (x0, x0 + 1)
        # pen pacing: time follows ink, so wide letters take longer and spaces are quick
        ink = al.sum(axis=0)[self.xa:self.xb + 1] + 0.6
        self.cum = np.concatenate([[0.0], np.cumsum(ink)]) / ink.sum()
        self.alpha = al
        self.ink_rows = [np.where(al[:, c] > 0.5)[0] for c in range(W)]

    def reveal_x(self, p):
        p = min(max(p, 0.0), 1.0)
        i = int(np.searchsorted(self.cum, p))
        return self.xa + min(i, self.xb - self.xa + 1)

    def draw(self, frame, p, opacity=1.0, pen=True):
        """Composite onto an RGB PIL frame: p = 0..1 written, opacity fades the whole line."""
        if p <= 0 or opacity <= 0:
            return frame
        rx = self.reveal_x(p) if p < 1 else self.W
        m = np.zeros((self.H, self.W), np.float32)
        m[:, :max(0, rx - 8)] = 1.0
        if p < 1:
            ramp = np.linspace(1, 0, 16)
            lo = max(0, rx - 8); hi = min(self.W, rx + 8)
            m[:, lo:hi] = ramp[:hi - lo]
        a = np.asarray(self.layer.split()[3]).astype(np.float32) * m * opacity
        lay = self.layer.copy(); lay.putalpha(Image.fromarray(a.astype(np.uint8)))
        out = frame.convert('RGBA'); out.alpha_composite(lay)
        if pen and 0 < p < 1:
            rows = self.ink_rows[min(max(rx - 4, 0), self.W - 1)]
            cy = int(rows.mean()) if len(rows) else self.H // 2
            dot = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dot)
            for r_, al_ in ((26, 50), (14, 110), (6, 255)):
                dd.ellipse((rx - r_, cy - r_, rx + r_, cy + r_), fill=(255, 250, 220, int(al_ * opacity)))
            out.alpha_composite(dot.filter(ImageFilter.GaussianBlur(3)))
        return out.convert('RGB')


def sun(frame, cx, cy, r, t, strength=1.0):
    """A warm sun with soft bloom and slowly turning rays, painted over a sky frame (animatic only)."""
    W, H = frame.size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - cx, yy - cy)
    ang = np.arctan2(yy - cy, xx - cx)
    rays = (0.5 + 0.5 * np.cos(12 * ang + t * 0.6)) * np.exp(-np.maximum(d - r, 0) / (r * 3.2)) * 0.35
    bloom = np.exp(-np.maximum(d - r, 0) / (r * 1.4)) * 0.85
    core = np.clip((r - d) / 4 + 1, 0, 1)
    a = np.clip((core + bloom + rays) * strength, 0, 1)[..., None]
    col = np.array([255, 244, 205], np.float32)
    f = np.asarray(frame.convert('RGB')).astype(np.float32)
    f = f * (1 - a) + col * a
    return Image.fromarray(f.clip(0, 255).astype(np.uint8))

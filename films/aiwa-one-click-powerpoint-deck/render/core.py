"""Drawing kit for the AI Workflows Academy pilot. Pillow only. Every frame is drawn from time alone."""
import math, os, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
W, H, FPS = 1920, 1080, 30

NAVY, NAVY2 = (13, 27, 51), (8, 17, 34)
TEAL, AMBER, GREY = (45, 212, 191), (255, 181, 71), (178, 194, 214)
CARD, CARDLINE, WHITE = (22, 41, 72), (50, 78, 118), (255, 255, 255)
INK, MUTED, RULE = (31, 41, 55), (107, 114, 128), (226, 232, 240)
QGREEN, QAMBER, GOOD, BAD = (31, 78, 70), (232, 163, 61), (46, 139, 87), (192, 57, 43)
HL = (255, 181, 71)


@functools.lru_cache(maxsize=None)
def F(name, size):
    p = {'r': 'Inter-Regular.otf', 'm': 'Inter-Medium.otf', 's': 'Inter-SemiBold.otf', 'b': 'Inter-Bold.otf',
         'db': 'InterDisplay-Bold.otf', 'dm': 'InterDisplay-Medium.otf', 'ds': 'InterDisplay-SemiBold.otf',
         'dk': 'InterDisplay-Black.otf', 'mono': 'JetBrainsMonoNL-Regular.ttf', 'monom': 'JetBrainsMonoNL-Medium.ttf',
         'monob': 'JetBrainsMonoNL-Bold.ttf'}[name]
    return ImageFont.truetype(os.path.join(A, 'fonts', p), int(size))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def eout(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else (1.0 if t >= start else 0.0)


def lerp(a, b, x):
    return a + (b - a) * x


def lerpc(c1, c2, x):
    return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))


def mix(c, bg, a):
    return lerpc(bg, c, a)


@functools.lru_cache(maxsize=None)
def background():
    g = Image.new('RGB', (1, H))
    for y in range(H):
        g.putpixel((0, y), lerpc(NAVY, NAVY2, y / H))
    im = g.resize((W, H))
    glow = Image.new('L', (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.2, H * 0.05, W * 0.8, H * 0.95], fill=46)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    teal = Image.new('RGB', (W, H), (20, 70, 80))
    im = Image.composite(teal, im, glow)
    d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 9))
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 9))
    return im


def canvas():
    return background().copy()


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([int(v) for v in box], radius=int(r), fill=fill, outline=outline, width=width)


def shadow(im, box, r=18, blur=28, alpha=110, off=(0, 14)):
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = blur * 3
    sh = Image.new('L', (x1 - x0 + pad * 2, y1 - y0 + pad * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + x1 - x0, pad + y1 - y0], radius=r, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    black = Image.new('RGB', sh.size, (0, 0, 0))
    im.paste(black, (x0 - pad + off[0], y0 - pad + off[1]), sh)


def text(d, xy, s, font, fill, anchor='la'):
    if len(fill) == 4 and fill[3] < 8:
        return
    d.text((int(xy[0]), int(xy[1])), s, font=font, fill=fill, anchor=anchor)


def tw(font, s):
    return font.getlength(s)


def wrap(s, font, width):
    """Greedy wrap that keeps paragraphs; returns [(line, start_index_in_s)]."""
    out, pos = [], 0
    for para in s.split('\n'):
        words, line, lstart, i = para.split(' '), '', pos, pos
        for w in words:
            cand = (line + ' ' + w) if line else w
            if line and tw(font, cand) > width:
                out.append((line, lstart))
                line, lstart = w, i
            else:
                if not line:
                    lstart = i
                line = cand
            i += len(w) + 1
        out.append((line, lstart))
        pos += len(para) + 1
    return out


def pill(d, x, y, s, font, fg, bg, pad=(18, 9), anchor='l', outline=None):
    w = tw(font, s) + pad[0] * 2
    h = font.size + pad[1] * 2
    if anchor == 'c':
        x -= w / 2
    elif anchor == 'r':
        x -= w
    if len(bg) == 4 and bg[3] < 8:
        return (x, y, x + w, y + h)
    rr(d, (x, y, x + w, y + h), h / 2, fill=bg, outline=outline, width=2)
    text(d, (x + pad[0], y + h / 2), s, font, fg, 'lm')
    return (x, y, x + w, y + h)


DECK_HL = (13, 148, 136)


def hl_box(d, box, a=1.0, color=HL, width=5, pad=8, r=12):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    c = color + (int(255 * a),)
    d.rounded_rectangle([x0 - pad, y0 - pad, x1 + pad, y1 + pad], radius=r, outline=c, width=width)


def callout(d, x, y, s, a=1.0, size=30, anchor='l', fg=NAVY, bg=AMBER, leader=None):
    if a <= 0:
        return None
    f = F('s', size)
    fgc = fg + (int(255 * a),)
    bgc = bg + (int(255 * a),)
    box = pill(d, x, y, s, f, fgc, bgc, anchor=anchor)
    if leader:
        sx = clamp(leader[0], box[0] + 14, box[2] - 14)
        sy = clamp(leader[1], box[1], box[3])
        if box[1] <= leader[1] <= box[3]:
            sx = box[0] if leader[0] < box[0] else box[2]
        d.line([(sx, sy), leader], fill=bg + (int(255 * a),), width=4)
        d.ellipse([leader[0] - 7, leader[1] - 7, leader[0] + 7, leader[1] + 7], fill=bg + (int(255 * a),))
    return box


def cursor(im, x, y, press=0.0):
    d = ImageDraw.Draw(im, 'RGBA')
    if press > 0:
        r = 18 + 26 * press
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 181, 71, int(220 * (1 - press))), width=4)
    s = 1.25
    pts = [(0, 0), (0, 26), (7, 20), (12, 31), (16, 29), (11, 18), (20, 18)]
    pts = [(x + px * s, y + py * s) for px, py in pts]
    d.polygon([(px + 2, py + 2) for px, py in pts], fill=(0, 0, 0, 90))
    d.polygon(pts, fill=(20, 20, 20), outline=(255, 255, 255))
    d.line(pts + [pts[0]], fill=(255, 255, 255), width=2)


class Cursor:
    """A cursor path: list of (time, x, y, click). Moves with ease between points."""

    def __init__(self, pts):
        self.pts = pts

    def at(self, t):
        p = self.pts
        if t <= p[0][0]:
            return p[0][1], p[0][2], 0.0
        for a, b in zip(p, p[1:]):
            if a[0] <= t < b[0]:
                k = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
                press = 0.0
                if a[3] and t - a[0] < 0.4:
                    press = (t - a[0]) / 0.4
                return lerp(a[1], b[1], k), lerp(a[2], b[2], k), press
        last = p[-1]
        press = (t - last[0]) / 0.4 if last[3] and t - last[0] < 0.4 else 0.0
        return last[1], last[2], press

    def clicks(self):
        return [q[0] for q in self.pts if q[3]]


def app_window(im, box, title, light=True, bar=46):
    shadow(im, box, r=16)
    d = ImageDraw.Draw(im, 'RGBA')
    x0, y0, x1, y1 = box
    rr(d, box, 16, fill=(255, 255, 255) if light else (30, 34, 42))
    d.rounded_rectangle([x0, y0, x1, y0 + bar + 16], radius=16, fill=(236, 240, 245))
    d.rectangle([x0, y0 + bar - 2, x1, y0 + bar], fill=(236, 240, 245))
    d.line([(x0, y0 + bar), (x1, y0 + bar)], fill=(214, 220, 228), width=2)
    for i, c in enumerate([(244, 105, 96), (247, 190, 68), (88, 196, 99)]):
        cx = x0 + 28 + i * 26
        d.ellipse([cx - 8, y0 + bar / 2 - 8, cx + 8, y0 + bar / 2 + 8], fill=c)
    text(d, ((x0 + x1) / 2, y0 + bar / 2), title, F('m', 20), (75, 85, 99), 'mm')
    return (x0, y0 + bar, x1, y1)


def camera(im, rect, k):
    """Zoom into rect (x0,y0,x1,y1) by amount k in 0..1 keeping 16:9."""
    if k <= 0.001:
        return im
    x0, y0, x1, y1 = rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = max(x1 - x0, (y1 - y0) * W / H)
    w = min(W, w * 1.0)
    h = w * H / W
    tw_ = lerp(W, w, k)
    th = lerp(H, h, k)
    tcx = lerp(W / 2, cx, k)
    tcy = lerp(H / 2, cy, k)
    left = clamp(tcx - tw_ / 2, 0, W - tw_)
    top = clamp(tcy - th / 2, 0, H - th)
    return im.resize((W, H), Image.LANCZOS, box=(left, top, left + tw_, top + th))


def zoom_k(t, dur, start=0.3, ramp=0.9, out=True):
    k = ease(prog(t, start, ramp))
    if out:
        k *= 1 - ease(prog(t, dur - 0.55, 0.5))
    return k


def draw_mark(d, cx, cy, s, ink=WHITE, accent=TEAL, spark=AMBER, hole=NAVY):
    lw = s * 0.085
    apex = (cx, cy - s * 0.42)
    bl = (cx - s * 0.36, cy + s * 0.40)
    br = (cx + s * 0.36, cy + s * 0.40)

    def L(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    for p in (bl, br):
        d.line([apex, p], fill=accent, width=int(lw))
    a, b = L(apex, bl, 0.6), L(apex, br, 0.6)
    head = s * 0.12
    tip = (b[0] - lw * 0.55, b[1])
    d.line([(a[0] + lw * 0.3, a[1]), (tip[0] - head * 0.8, tip[1])], fill=ink, width=int(lw * 0.95))
    d.polygon([tip, (tip[0] - head, tip[1] - head * 0.72), (tip[0] - head, tip[1] + head * 0.72)], fill=ink)
    r = s * 0.11
    for p in (bl, br):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=accent)
        ri = r * 0.45
        d.ellipse([p[0] - ri, p[1] - ri, p[0] + ri, p[1] + ri], fill=hole)
    ra = s * 0.14
    d.ellipse([apex[0] - ra, apex[1] - ra, apex[0] + ra, apex[1] + ra], fill=spark)
    star(d, apex[0], apex[1], ra * 0.62, hole)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rr_ = r if i % 2 == 0 else r * 0.3
        pts.append((cx + rr_ * math.cos(ang), cy + rr_ * math.sin(ang)))
    d.polygon(pts, fill=fill)


def tick(d, cx, cy, s, color, k=1.0, width=6):
    p1, p2, p3 = (cx - s * 0.45, cy), (cx - s * 0.12, cy + s * 0.33), (cx + s * 0.5, cy - s * 0.38)
    if k <= 0:
        return
    if k < 0.4:
        q = k / 0.4
        d.line([p1, (lerp(p1[0], p2[0], q), lerp(p1[1], p2[1], q))], fill=color, width=width)
    else:
        q = (k - 0.4) / 0.6
        d.line([p1, p2, (lerp(p2[0], p3[0], q), lerp(p2[1], p3[1], q))], fill=color, width=width, joint='curve')


def cross(d, cx, cy, s, color, width=6):
    d.line([(cx - s / 2, cy - s / 2), (cx + s / 2, cy + s / 2)], fill=color, width=width)
    d.line([(cx + s / 2, cy - s / 2), (cx - s / 2, cy + s / 2)], fill=color, width=width)


@functools.lru_cache(maxsize=None)
def slide(name):
    return Image.open(os.path.join(A, 'slides', name + '.png')).convert('RGB')


def fade_in(t, start=0.0, dur=0.35):
    return eout(prog(t, start, dur))


def key_time(narration, key, dur, lead=0.15, default=None):
    """When a word is said, as a share of the beat, from its character position (no word timings)."""
    i = narration.lower().find(key.lower())
    if i < 0:
        return default if default is not None else 0.0
    speech = max(0.1, dur - 0.5)
    return lead + speech * i / max(1, len(narration))

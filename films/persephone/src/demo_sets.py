"""Contact sheets of every set and variant in sets.py (S1-S13) -> /mnt/project-files/myths-in-ink/persephone/kit/sets/

    python3 demo_sets.py            all sheets
    python3 demo_sets.py one S3 hall   one full-size frame to /tmp/set_S3_hall.png (for checking)
    python3 demo_sets.py time        render time of the busiest frame
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, W, H
import sets as S

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/persephone/kit/sets')

# (code, label, builder(sk) -> anchors, width, extra) ; width = world width used for the full-set view
ITEMS = [
    ('S1', 'spring', lambda sk: S.set_meadow(sk, 'spring', pre=True, width=2600), 2600),
    ('S1', 'empty', lambda sk: S.set_meadow(sk, 'empty', pre=True), 1920),
    ('S1', 'split', lambda sk: S.set_meadow(sk, 'split', pre=True), 1920),
    ('S1', 'cutaway', lambda sk: S.set_meadow(sk, 'cutaway', pre=True), 1920),
    ('S1', 'book', lambda sk: S.set_meadow(sk, 'spring', pre=True, book=True), 1920),
    ('S2', 'open', lambda sk: S.set_chasm(sk, 'open', pre=True), 1920),
    ('S2', 'sealed', lambda sk: S.set_chasm(sk, 'sealed', pre=True), 1920),
    ('S2', 'way_up', lambda sk: S.set_chasm(sk, 'way_up', pre=True), 1920),
    ('S3', 'hall', lambda sk: S.set_underworld(sk, 'hall', pre=True, width=2400), 2400),
    ('S3', 'stair', lambda sk: S.set_underworld(sk, 'stair', pre=True), 1920),
    ('S3', 'gloom', lambda sk: S.set_underworld(sk, 'gloom', pre=True), 1920),
    ('S4', 'temple', lambda sk: S.set_olympus(sk, 'temple', pre=True), 1920),
    ('S4', 'far', lambda sk: S.set_olympus(sk, 'far', pre=True), 1920),
    ('S5', 'night', lambda sk: S.set_night_road(sk, 'night', pre=True, width=3400), 3400),
    ('S6', 'night', lambda sk: S.set_cave(sk, 'night', pre=True), 1920),
    ('S6', 'close', lambda sk: S.set_cave(sk, 'close', pre=True), 1920),
    ('S7', 'high', lambda sk: S.set_sun_sky(sk, 'high', pre=True), 1920),
    ('S7', 'low', lambda sk: S.set_sun_sky(sk, 'low', pre=True), 1920),
    ('S8', 'day', lambda sk: S.set_well(sk, 'day', pre=True), 1920),
    ('S9', 'day', lambda sk: S.set_house(sk, 'day', pre=True), 1920),
    ('S9', 'night', lambda sk: S.set_house(sk, 'night', pre=True), 1920),
    ('S9', 'table', lambda sk: S.set_house(sk, 'table', pre=True), 1920),
    ('S10', 'bare', lambda sk: S.set_temple(sk, 'bare', pre=True), 1920),
    ('S10', 'plan', lambda sk: S.set_temple(sk, 'plan', pre=True), 1920),
    ('S10', 'built', lambda sk: S.set_temple(sk, 'built', pre=True), 1920),
    ('S10', 'interior', lambda sk: S.set_temple(sk, 'interior', pre=True), 1920),
    ('S10', 'hillside', lambda sk: S.set_temple(sk, 'hillside', pre=True), 1920),
    ('S10', 'front', lambda sk: S.set_temple(sk, 'front', pre=True), 1920),
    ('S11', 'wheat', lambda sk: S.set_fields(sk, 'wheat', pre=True), 1920),
    ('S11', 'barren', lambda sk: S.set_fields(sk, 'barren', pre=True, temple=True), 1920),
    ('S11', 'blooming', lambda sk: S.set_fields(sk, 'blooming', pre=True), 1920),
    ('S11', 'cutaway', lambda sk: S.set_fields(sk, 'cutaway', pre=True), 1920),
    ('S11', 'jars', lambda sk: S.set_fields(sk, 'jars', pre=True), 1920),
    ('S12', 'road', lambda sk: S.set_sacred_way(sk, 'road', pre=True, width=3400), 3400),
    ('S12', 'exterior', lambda sk: S.set_sacred_way(sk, 'exterior', pre=True), 1920),
    ('S12', 'interior', lambda sk: S.set_sacred_way(sk, 'interior', pre=True), 1920),
    ('S12', 'ruin', lambda sk: S.set_sacred_way(sk, 'ruin', pre=True), 1920),
    ('S13', 'band', lambda sk: frieze_demo(sk, 'a'), 1920),
    ('S13', 'band2', lambda sk: frieze_demo(sk, 'b'), 1920),
    ('S13', 'garden', lambda sk: frieze_demo(sk, 'c'), 1920),
]


def frieze_demo(sk, which):
    """the frieze band with every silhouette kind composed into three demo scenes"""
    if which == 'c':
        fr = S.set_frieze(sk, 'garden', pre=True)
        S.frieze_figure(sk, 'proserpina_pick', 760, fr=fr)
        S.frieze_figure(sk, 'ascalaphus', 1320, fr=fr, f=-1)
        S.frieze_figure(sk, 'ascalaphus', 1560, fr=fr, f=-1, k=0.35)
        S.frieze_figure(sk, 'owl', 1760, fr=fr, f=-1)
        S.frieze_figure(sk, 'dis_consoling', 230, fr=fr)
        return fr
    fr = S.set_frieze(sk, 'band', pre=True)
    if which == 'a':
        S.frieze_figure(sk, 'venus', 200, fr=fr)
        S.frieze_figure(sk, 'cupid', 420, fr=fr)
        S.frieze_figure(sk, 'dis_chariot', 900, fr=fr)
        S.frieze_figure(sk, 'proserpina', 1500, fr=fr, f=-1)
        S.frieze_figure(sk, 'ceres', 1760, fr=fr, f=-1)
    else:
        S.frieze_figure(sk, 'jupiter', 300, fr=fr)
        S.frieze_figure(sk, 'torchbearer', 620, fr=fr)
        S.frieze_figure(sk, 'wedding', 1100, fr=fr)
        S.frieze_figure(sk, 'ceres', 1650, fr=fr, f=-1)
    return fr


def label_font(size=26):
    try:
        return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf'), size)
    except Exception:
        return ImageFont.load_default()


def build(fn, seed=7):
    sk = Sketch(seed)
    an = fn(sk)
    return sk, an


def bounds_cam(an, full=True):
    x0, x1, y0, y1 = an['bounds']
    if not full:
        return (1.0, (x0 + x1) / 2, 540.0)
    z = min(W / (x1 - x0), H / (y1 - y0))
    return (z, (x0 + x1) / 2, (y0 + y1) / 2)


def frame(sk, an, cam, u=1e6, dyn=True, night=None):
    its = at_time(sk.items, u)
    if dyn:
        for name, f in an.get('dyn', {}).items():
            if name not in ('wind', 'smoke', 'flames', 'fire', 'sea', 'leaves', 'lamp', 'clouds', 'mist', 'stars_twinkle', 'torches'):
                continue
            try:
                its += list(f(3.0))
            except TypeError:
                pass
    D, WF, R, LT = render_items(its, cam)
    n = an.get('night', 0.0) if night is None else night
    return to_image(compose(D, WF, R, LT, night=n))


def one(code, var, path=None, full=False, night=None):
    for c, v, fn, w in ITEMS:
        if c == code and v == var:
            sk, an = build(fn)
            cam = bounds_cam(an, full)
            im = frame(sk, an, cam, night=night)
            path = path or '/tmp/set_%s_%s%s.png' % (code, var, '_full' if full else '')
            im.save(path)
            print(path, len(sk.items), 'items')
            return im


def sheet(entries, name, cols=3, tw=640):
    th = tw * 9 // 16
    rows = (len(entries) + cols - 1) // cols
    pad, lab = 6, 34
    out = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = label_font(24)
    for i, (im, text) in enumerate(entries):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + lab + pad)
        out.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 4), text, fill=(60, 40, 30), font=f)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    out = out.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.NONE).convert('RGB') if False else out
    out.save(p, quality=88) if p.endswith('.jpg') else out.save(p, optimize=True)
    print(p, os.path.getsize(p) // 1024, 'KB')


def main():
    groups = {}
    for code, var, fn, w in ITEMS:
        sk, an = build(fn)
        full = frame(sk, an, bounds_cam(an, True))
        groups.setdefault(code, []).append((full, '%s %s (whole set)' % (code, var)))
        x0, x1, y0, y1 = an['bounds']
        if x1 - x0 > W + 10 or y1 - y0 > H + 10:
            groups[code].append((frame(sk, an, (1.0, x0 + W / 2 if x1 - x0 > W + 10 else (x0 + x1) / 2,
                                                   540.0 if y1 - y0 <= H + 10 else y1 - H / 2)), '%s %s (1:1 frame)' % (code, var)))
    for code, ents in groups.items():
        sheet(ents, 'sets_%s.jpg' % code)
    night_sheet()
    progress_strip()


def night_sheet():
    """night sets at full size (1:1 crops), lit by their own glows and flames"""
    ents = []
    for code, var, fn in [('S3', 'hall', lambda sk: S.set_underworld(sk, 'hall', pre=True, width=2400)),
                          ('S9', 'night', lambda sk: S.set_house(sk, 'night', pre=True)),
                          ('S12', 'exterior', lambda sk: S.set_sacred_way(sk, 'exterior', pre=True)),
                          ('S12', 'interior', lambda sk: S.set_sacred_way(sk, 'interior', pre=True))]:
        sk, an = build(fn)
        x0, x1, y0, y1 = an['bounds']
        im = frame(sk, an, (1.0, x0 + W / 2 + (300 if code == 'S3' else 0), 540.0))
        ents.append((im, '%s %s at night %.2f, glows and flames' % (code, var, an['night'])))
    sheet(ents, 'sets_night.jpg', cols=2, tw=960)


def progress_strip():
    """S8 the well being drawn: five moments of the same shot"""
    sk = Sketch(7)
    an = S.set_well(sk, 'day', t0=0.0)
    T = an['t_end']
    ents = []
    for k, f in enumerate((0.12, 0.3, 0.5, 0.75, 1.02)):
        u = T * f
        its = at_time(sk.items, u)
        D, WF, R, LT = render_items(its, (1.0, 960, 540))
        ents.append((to_image(compose(D, WF, R, LT, night=0.0)), 'S8 well drawing in: t = %.1f s of %.1f' % (u, T)))
    sheet(ents, 'sets_progress.jpg', cols=3, tw=640)


def timing():
    import time
    rows = []
    for code, var, fn, w in ITEMS:
        sk, an = build(fn)
        x0, x1, y0, y1 = an['bounds']
        cam = (1.0, x0 + W / 2, 540.0 if y1 - y0 <= H + 10 else y1 - H / 2)
        best = 9
        for _ in range(2):
            t = time.time()
            its = at_time(sk.items, 1e6)
            for name, f in an.get('dyn', {}).items():
                if name in ('wind', 'smoke', 'flames', 'fire', 'torches'):
                    its += list(f(2.0))
            D, WF, R, LT = render_items(its, cam)
            to_image(compose(D, WF, R, LT, night=an.get('night', 0.0)))
            best = min(best, time.time() - t)
        rows.append((best, code, var, len(sk.items)))
    for r in sorted(rows, reverse=True):
        print('%.2fs  %s %s  (%d items)' % r)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'time':
        timing()
    elif len(sys.argv) > 1 and sys.argv[1] == 'one':
        one(sys.argv[2], sys.argv[3], full=len(sys.argv) > 4 and sys.argv[4] == 'full')
    else:
        main()

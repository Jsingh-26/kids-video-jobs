"""Contact sheets of film 2's Norse sets (sets.py: S1-S12 and S14) -> /mnt/project-files/myths-in-ink/ragnarok/kit/sets/

Each variant gets one row of three frames: (1) the set caught mid-draw, (2) the finished set (a whole-set strip for wide
sets), (3) its moving part (dyn) or, where it has none, a 2x push-in on a detail (or the right end of a wide set at 1:1).

    python3 demo_sets.py            all sheets (JPEG)
    python3 demo_sets.py one S5 bridge     one full-size finished frame to /tmp/set_S5_bridge.png
    python3 demo_sets.py time       render time of every finished 1:1 frame (with its dyn), busiest first
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ink2 import Sketch, at_time, render_items, compose, to_image, W, H
import sets as S

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/ragnarok/kit/sets')


def B(fn, variant, **k0):
    return lambda sk, **k: fn(sk, variant, **dict(k0, **k))


# (code, variant label, builder(sk, **kw) -> anchors, dyn(an, u) -> items | None, zoom(an) -> (x, y) | None)
ITEMS = [
    ('S1', 'night', B(S.set_grave, 'night'), lambda an, u: an['dyn']['turf'](u, 0.8), None),
    ('S1', 'close', B(S.set_grave, 'close'), lambda an, u: an['dyn']['turf'](u, 1.0), None),
    ('S2', 'ring', B(S.set_field, 'ring', width=2400), None, lambda an: an['posts'][2]),
    ('S2', 'wide', B(S.set_field, 'wide'), None, lambda an: an['oak']),
    ('S2', 'edge (mistletoe)', B(S.set_field, 'edge'), None, lambda an: an['sprig']),
    ('S3', 'bed', B(S.set_hall, 'bed'), lambda an, u: an['dyn']['flames'](u), lambda an: an['pillow']),
    ('S3', 'frigg', B(S.set_hall, 'frigg'), None, lambda an: an['loom']),
    ('S3', 'hel (width 2600)', B(S.set_hall, 'hel', width=2600), None, None),
    ('S3', 'hel, bars', B(S.set_hall, 'hel', bars=True), None, lambda an: an['vat']),
    ('S3', 'thrones (vanishing)', B(S.set_hall, 'thrones', vanish=(30.0, 4.0)), 'vanish', None),
    ('S4', 'day', B(S.set_shore, 'day'), lambda an, u: an['dyn']['sea'](u), lambda an: an['ship']),
    ('S4', 'awash', B(S.set_shore, 'awash'), lambda an, u: an['dyn']['sea'](u), None),
    ('S5', 'ridges (width 3200, light)', B(S.set_helroad, 'ridges', width=3200, light=True), lambda an, u: an['dyn']['ticks'](9), None),
    ('S5', 'bridge', B(S.set_helroad, 'bridge'), None, lambda an: an['deck'][4]),
    ('S5', 'gate', B(S.set_helroad, 'gate'), None, lambda an: an['seat']),
    ('S5', 'cave (Garm)', B(S.set_helroad, 'cave'), None, lambda an: an['hound']),
    ('S6', 'mouth (Thokk)', B(S.set_cavern, 'mouth'), None, lambda an: an['seat']),
    ('S6', 'bound', B(S.set_cavern, 'bound'), lambda an, u: an['dyn']['drip'](u)(an['snake'], an['face'][1]), lambda an: an['hips']),
    ('S6', 'wide', B(S.set_cavern, 'wide'), None, None),
    ('S7', 'fall (width 2600)', B(S.set_river, 'fall', width=2600), lambda an, u: an['dyn']['water'](u), None),
    ('S7', 'new (green banks)', B(S.set_river, 'new'), lambda an, u: an['dyn']['water'](u), lambda an: an['pool'][:2]),
    ('S8', 'thaw', B(S.set_farm, 'thaw'), lambda an, u: an['dyn']['drips'](u) + an['dyn']['crack'](u, 0.8), lambda an: an['door']),
    ('S8', 'eave', B(S.set_farm, 'eave'), lambda an, u: an['dyn']['drips'](u), None),
    ('S8', 'winter', B(S.set_farm, 'winter'), lambda an, u: an['dyn']['snow'](u, 1.0, True), lambda an: an['door']),
    ('S8', 'yard', B(S.set_farm, 'yard'), lambda an, u: an['dyn']['snow'](u, 1.0, False), None),
    ('S8', 'flooded', B(S.set_farm, 'flooded'), None, lambda an: an['door']),
    ('S8', 'hall (summer)', B(S.set_farm, 'hall'), lambda an, u: an['dyn']['fire'](u), lambda an: an['fire']),
    ('S9', 'chase (width 2600)', B(S.set_sky, 'chase', width=2600), None, None),
    ('S9', 'dark (stars going out)', B(S.set_sky, 'dark'), lambda an, u: an['dyn']['stars'](u, 0.55), None),
    ('S9', 'split', B(S.set_sky, 'split'), None, lambda an: an['gap']),
    ('S9', 'bifrost (breaking)', B(S.set_sky, 'bifrost'), lambda an, u: an['dyn']['bridge'](u, 0.45), None),
    ('S9', 'daughter', B(S.set_sky, 'daughter'), None, None),
    ('S9', 'dim (536)', B(S.set_sky, 'dim'), lambda an, u: an['dyn']['veil'](0.9), lambda an: an['sun'][:2]),
    ('S10', 'roots', B(S.set_tree, 'roots'), None, lambda an: an['seat']),
    ('S10', 'well', B(S.set_tree, 'well'), lambda an, u: an['dyn']['head'](1.0), lambda an: an['water'][:2]),
    ('S10', 'whole (tree goes here)', B(S.set_tree, 'whole'), None, None),
    ('S10', 'wood (Hoddmimir)', B(S.set_tree, 'wood'), lambda an, u: an['dyn']['outside'](u), lambda an: an['pair']),
    ('S11', 'empty', B(S.set_sea, 'empty'), None, None),
    ('S11', 'dark', B(S.set_sea, 'dark'), lambda an, u: an['dyn']['swell'](u), None),
    ('S11', 'sinking', B(S.set_sea, 'sinking'), lambda an, u: an['dyn']['land'](u, 0.35), None),
    ('S11', 'rising (green arriving)', B(S.set_sea, 'rising'), lambda an, u: an['dyn']['rise'](u, 1.0, 0.65), None),
    ('S11', 'cliffs', B(S.set_sea, 'cliffs'), None, lambda an: an['fall']),
    ('S11', 'meadow, pieces', B(S.set_sea, 'meadow', pieces=True), None, lambda an: an['pieces'][2]),
    ('S11', 'slope', B(S.set_sea, 'slope'), None, None),
    ('S11', 'dusk', B(S.set_sea, 'dusk'), None, None),
    ('S12', 'empty (measured)', B(S.set_vigrid, 'empty'), None, None),
    ('S12', 'armies', B(S.set_vigrid, 'armies'), None, lambda an: (an['centre'][0] - 600, 700)),
    ('S12', 'duel', B(S.set_vigrid, 'duel'), None, None),
    ('S12', 'burning (spreading)', B(S.set_vigrid, 'burning'), lambda an, u: an['dyn']['fire'](u, 0.55), None),
] + [('S14', v, B(S.set_desk, v), None, None) for v in
     ('books', 'leaf', 'codex_open', 'knife', 'shoe', 'stitched', 'ruler', 'copy', 'two', 'divide', 'wide', 'scribe')]


def label_font(size=22):
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf'), size)


def render(sk, an, cam, u, extra=None, night=None):
    its = at_time(sk.items, u)
    if extra:
        its += list(extra)
    D, WF, R, LT = render_items(its, cam)
    return to_image(compose(D, WF, R, LT, night=an.get('night', 0.0) if night is None else night))


def whole(sk, an, u, extra=None):
    """the whole world span of a wide set, cropped to its own height (a strip)"""
    x0, x1, y0, y1 = an['bounds']
    z = W / (x1 - x0)
    im = render(sk, an, (z, (x0 + x1) / 2, 540.0), u, extra)
    hh = int(1080 * z)
    top = (H - hh) // 2
    strip_ = im.crop((0, top, W, top + hh))
    out = Image.new('RGB', (W, H), (250, 246, 238))
    out.paste(strip_, (0, (H - hh) // 2))
    return out


def row(code, var, fn, dynf, zoomf):
    sk = Sketch(7)
    an = fn(sk, t0=0.0)
    T = an['t_end']
    x0, x1, y0, y1 = an['bounds']
    wide = x1 - x0 > W + 10
    cam1 = (1.0, x0 + W / 2, 540.0)
    mid = render(sk, an, cam1, T * 0.45)
    if dynf == 'vanish':
        h = an['dyn']['hall']
        return [(render(sk, an, cam1, T * 0.45, h(T * 0.45)), '%s %s: mid-draw' % (code, var)),
                (render(sk, an, cam1, T + 1, h(T + 1)), '%s %s: drawn' % (code, var)),
                (render(sk, an, cam1, 31.6, h(31.6)), 'vanish=(30, 4): thinning to dotted line at t=31.6')]
    fin = whole(sk, an, T + 1) if wide else render(sk, an, cam1, T + 1)
    ents = [(mid, '%s %s: mid-draw (t = %.1f s of %.1f)' % (code, var, T * 0.45, T)),
            (fin, '%s %s: finished%s' % (code, var, ' (whole set)' if wide else ''))]
    if dynf:
        cam3 = (1.0, x1 - W / 2, 540.0) if wide else cam1
        ents.append((render(sk, an, cam3, T + 1, dynf(an, 2.0)), 'with its moving part (dyn)%s' % (', right end 1:1' if wide else '')))
    elif zoomf:
        zx, zy = zoomf(an)
        ents.append((render(sk, an, (2.0, zx, min(max(zy, 270), 810)), T + 1), 'push-in x2 (detail)'))
    elif wide:
        ents.append((render(sk, an, (1.0, x1 - W / 2, 540.0), T + 1), 'right end at 1:1'))
    return ents


def sheet(ents, name, cols=3, tw=636):
    th = tw * 9 // 16
    rows = (len(ents) + cols - 1) // cols
    pad, lab = 6, 30
    out = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = label_font(21)
    for i, (im, text) in enumerate(ents):
        if im is None:
            continue
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + lab + pad)
        out.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 4), text, fill=(60, 40, 30), font=f)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    out.save(p, quality=80, optimize=True)
    print(p, os.path.getsize(p) // 1024, 'KB')


def inset_sheet():
    """the pale 'memory' insets (shots 071, 097, 154): three sets shrunk into boxes with pale line"""
    sk = Sketch(7)
    a1 = S.set_grave(sk, 'night', pre=True, pale=True, layer=0)
    S.inset(sk, a1, (90, 330, 570, 600))
    a2 = S.set_hall(sk, 'thrones', pre=True, pale=True, layer=20)
    S.inset(sk, a2, (720, 330, 1200, 600))
    a3 = S.set_tree(sk, 'well', pre=True, pale=True, layer=40)
    S.inset(sk, a3, (1350, 330, 1830, 600))
    im = render(sk, {'night': 0.0}, (1.0, 960, 540), 1e6)
    sk2 = Sketch(7)
    a4 = S.set_field(sk2, 'ring', pre=True, pale=0.5)
    im2 = render(sk2, a4, (1.0, 960, 540), 1e6)
    sheet([(im, 'inset(): three pale insets (grave, hall, well)'), (im2, 'pale=0.5: S2 ring in pale line (Tyr inset)')],
          'sets_insets.jpg', cols=2, tw=954)


def main(only=None):
    groups = {}
    for code, var, fn, dynf, zoomf in ITEMS:
        if only and code != only:
            continue
        t = time.time()
        groups.setdefault(code, []).extend(row(code, var, fn, dynf, zoomf))
        print(code, var, '%.1fs' % (time.time() - t))
    for code, ents in groups.items():
        if code == 'S14':
            sheet(ents[:18], 'sets_S14a.jpg')
            sheet(ents[18:], 'sets_S14b.jpg')
        else:
            sheet(ents, 'sets_%s.jpg' % code)
    if not only:
        inset_sheet()


def timing():
    rows = []
    for code, var, fn, dynf, zoomf in ITEMS:
        sk = Sketch(7)
        an = fn(sk, pre=True)
        x0, x1, y0, y1 = an['bounds']
        best = 9
        for cx in sorted(set([x0 + W / 2, x1 - W / 2])):
            for _ in range(2):
                t = time.time()
                its = at_time(sk.items, 1e6)
                if callable(dynf):
                    its += list(dynf(an, 2.0))
                elif dynf == 'vanish':
                    its += an['dyn']['hall'](31.0)
                D, WF, R, LT = render_items(its, (1.0, cx, 540.0))
                to_image(compose(D, WF, R, LT, night=an.get('night', 0.0)))
                dt = time.time() - t
            best = min(best, dt) if False else max(best if best < 9 else 0, dt)
        rows.append((best, code, var, len(sk.items)))
    for r in sorted(rows, reverse=True):
        print('%.2fs  %s %s  (%d items)' % r)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'time':
        timing()
    elif len(sys.argv) > 1 and sys.argv[1] == 'one':
        for code, var, fn, dynf, zoomf in ITEMS:
            if code == sys.argv[2] and var.split(' ')[0] == sys.argv[3]:
                sk = Sketch(7)
                an = fn(sk, pre=True)
                ex = dynf(an, 2.0) if callable(dynf) else None
                x0 = an['bounds'][0]
                render(sk, an, (1.0, x0 + W / 2, 540.0), 1e6, ex).save('/tmp/set_%s_%s.png' % (code, sys.argv[3]))
                print('/tmp/set_%s_%s.png' % (code, sys.argv[3]))
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else None)

"""Contact sheets of film 3's Egyptian sets (sets_eg.py: S2-S8, S10, S12, S13) -> KIT_OUT_DIR (default /tmp/kit/sets_eg).

Each variant gets one row of four frames: two mid-draw times (30 % and 65 % of its inking), the finished set with its
moving part (dyn) applied, and the finished set with its anchors marked (ground(x) as a dotted line with ticks, named
points as small circles with their names) so chapter builders can see where figures stand.

    python3 demo_sets_eg.py              all sheets (JPEG, quality 85) + the render-time table
    python3 demo_sets_eg.py S4           one set's sheet
    python3 demo_sets_eg.py time         render time of every finished frame (with its dyn), busiest first
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ink2 import Sketch, at_time, render_items, compose, to_image, W, H
import sets_eg as E

OUT = os.environ.get('KIT_OUT_DIR', '/tmp/kit/sets_eg')


def B(fn, variant, **k0):
    return lambda sk, **k: fn(sk, variant, **dict(k0, **k))


def D(name, *args, **kw):
    """dyn caller: an['dyn'][name](u, *args)"""
    return lambda an, u: an['dyn'][name](u, *args, **kw)


def both(*fs):
    return lambda an, u: sum((f(an, u) for f in fs), [])


# (code, variant label, builder, dyn(an, u) -> items | None)
ITEMS = [
    ('S2', 'day', B(E.set_lands, 'day'), D('ripples')),
    ('S2', 'flood (the blue band)', B(E.set_lands, 'flood'), None),
    ('S2', 'day + dyn flood(u, k=0.6) rising', B(E.set_lands, 'day'), D('flood', 0.6)),
    ('S2', 'dusk', B(E.set_lands, 'dusk'), None),
    ('S3', 'throne', B(E.set_palace, 'throne'), None),
    ('S3', 'banquet', B(E.set_palace, 'banquet'), D('flames')),
    ('S3', 'night (lamps ink first)', B(E.set_palace, 'night'), D('flames')),
    ('S3', 'night_empty (chest place)', B(E.set_palace, 'night_empty'), D('flames')),
    ('S4', 'river', B(E.set_nile, 'river'), D('water')),
    ('S4', 'river + dyn blue_line under float', B(E.set_nile, 'river'),
     lambda an, u: an['dyn']['blue_line'](u, an['float'][0] - 240, an['float'][0] + 240)),
    ('S4', 'mouth (Tanitic)', B(E.set_nile, 'mouth'), D('water')),
    ('S4', 'sea', B(E.set_nile, 'sea'), D('water')),
    ('S5', 'shore (young tree)', B(E.set_byblos, 'shore'), D('sea')),
    ('S5', 'spring', B(E.set_byblos, 'spring'), None),
    ('S5', 'hall (pillar)', B(E.set_byblos, 'hall'), None),
    ('S5', 'nursery (night hearth)', B(E.set_byblos, 'nursery'), D('fire')),
    ('S6', 'thicket', B(E.set_marsh, 'thicket'), both(D('reeds'), D('water'))),
    ('S6', 'channel', B(E.set_marsh, 'channel'), D('water')),
    ('S6', 'island (Chemmis)', B(E.set_marsh, 'island'), D('water')),
    ('S6', 'night', B(E.set_marsh, 'night'), D('reeds')),
    ('S7', 'day', B(E.set_embalm, 'day'), None),
    ('S7', 'night', B(E.set_embalm, 'night'), D('flames')),
    ('S8', 'dunes', B(E.set_desert, 'dunes'), None),
    ('S8', 'river (hippo pool)', B(E.set_desert, 'river'), D('ripples')),
    ('S8', 'dunes_night', B(E.set_desert, 'dunes_night'), None),
    ('S10', 'stars', B(E.set_skyboat, 'stars'), D('twinkle')),
    ('S10', 'thunder', B(E.set_skyboat, 'thunder'), D('storm')),
    ('S12', 'desk', B(E.set_desk_eg, 'desk'), D('flame')),
    ('S12', 'insets (Delphi, Sais)', B(E.set_desk_eg, 'insets'), None),
    ('S12', 'delphi', B(E.set_desk_eg, 'delphi'), None),
    ('S12', 'sais', B(E.set_desk_eg, 'sais'), None),
    ('S12', 'book (close)', B(E.set_desk_eg, 'book'), None),
    ('S12', 'stela (close)', B(E.set_desk_eg, 'stela'), None),
    ('S12', 'roll (close)', B(E.set_desk_eg, 'roll'), None),
    ('S13', 'sais (night lake)', B(E.set_sais, 'sais'), D('water')),
    ('S13', 'philae', B(E.set_sais, 'philae'), D('water')),
    ('S13', 'philae_dusk', B(E.set_sais, 'philae_dusk'), None),
]


def label_font(size=22):
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf'), size)


def render(sk, an, u, extra=None):
    its = at_time(sk.items, u)
    if extra:
        its += list(extra)
    D_, WF, R, LT = render_items(its, (1.0, 960.0, 540.0))
    return to_image(compose(D_, WF, R, LT, night=an.get('night', 0.0)))


def mark_anchors(im, an):
    im = im.copy()
    d = ImageDraw.Draw(im)
    f = label_font(26)
    g = an.get('ground')
    if g:
        for x in range(0, W, 12):
            y = g(x)
            if 0 <= y < H:
                d.point((x, y), fill=(200, 30, 30))
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(200, 30, 30))
        for x in range(120, W, 240):
            y = g(x)
            d.line((x, y - 30, x, y), fill=(200, 30, 30), width=3)
    for k, v in an.items():
        if k in ('bounds', 'glows', 'items', 'layers', 'dyn', 'ground', 't_end', 'insets'):
            continue
        pts = []
        if isinstance(v, tuple) and len(v) >= 2 and all(isinstance(q, (int, float, np.floating)) for q in v[:2]) and len(v) <= 3:
            pts = [v[:2]]
        elif isinstance(v, list) and v and isinstance(v[0], tuple) and len(v[0]) == 2:
            pts = v[:6]
        elif isinstance(v, list) and v and isinstance(v[0], dict) and 'top' in v[0]:
            pts = [q['top'] for q in v]
        for p in pts:
            x, y = float(p[0]), float(p[1])
            if 0 <= x < W and 0 <= y < H:
                d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(200, 30, 30), width=3)
                d.text((x + 12, y - 14), k, fill=(200, 30, 30), font=f)
    for nm, bx in an.get('insets', {}).items():
        d.rectangle(bx, outline=(200, 30, 30), width=3)
        d.text((bx[0] + 8, bx[1] + 8), nm, fill=(200, 30, 30), font=f)
    return im


def row(code, var, fn, dynf):
    sk = Sketch(7)
    an = fn(sk, t0=0.0)
    T = an['t_end']
    ents = [(render(sk, an, T * 0.3), '%s %s: t=%.1f of %.1f s' % (code, var, T * 0.3, T)),
            (render(sk, an, T * 0.65), 't=%.1f' % (T * 0.65))]
    t = time.time()
    fin = render(sk, an, T + 1, dynf(an, 2.0) if dynf else None)
    dt = time.time() - t
    ents.append((fin, 'finished%s  (%.2f s/frame)' % (' + dyn' if dynf else '', dt)))
    ents.append((mark_anchors(fin, an), 'anchors: ground(x) dotted, named points'))
    return ents, dt


def sheet(ents, name, cols=4, tw=636):
    th = tw * 9 // 16
    rows = (len(ents) + cols - 1) // cols
    pad, lab = 6, 30
    out = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = label_font(21)
    for i, (im, text) in enumerate(ents):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + lab + pad)
        out.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 4), text, fill=(60, 40, 30), font=f)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    out.save(p, quality=85, optimize=True)
    print(p, os.path.getsize(p) // 1024, 'KB')


def main(only=None):
    groups, times = {}, []
    for code, var, fn, dynf in ITEMS:
        if only and code != only:
            continue
        ents, dt = row(code, var, fn, dynf)
        groups.setdefault(code, []).extend(ents)
        times.append((dt, code, var))
        print(code, var, '%.2f s/frame' % dt)
    for code, ents in groups.items():
        n = 16
        if len(ents) > n:
            for i in range(0, len(ents), n):
                sheet(ents[i:i + n], 'sets_eg_%s%s.jpg' % (code, 'abcd'[i // n]))
        else:
            sheet(ents, 'sets_eg_%s.jpg' % code)
    print('slowest finished frames:')
    for r in sorted(times, reverse=True)[:6]:
        print('  %.2f s  %s %s' % r)


def timing():
    rows = []
    for code, var, fn, dynf in ITEMS:
        sk = Sketch(7)
        an = fn(sk, pre=True)
        best = 9.0
        for _ in range(2):
            t = time.time()
            render(sk, an, 1e6, dynf(an, 2.0) if dynf else None)
            best = min(best, time.time() - t)
        rows.append((best, code, var, len(sk.items)))
    for r in sorted(rows, reverse=True):
        print('%.2fs  %s %s  (%d items)' % r)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'time':
        timing()
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else None)

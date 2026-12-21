"""Contact sheets of the film 2 sets (sets_ba.py) -> films/bronze/kit/sets_*.jpg (KIT_OUT_DIR overrides).

Each tile is one finished 1920x1080 frame shrunk to 636x358 and labelled with the call that makes it. Every sheet has
one mid-draw frame (the set at 45 % of its inking) and one 'scale' tile: the set with adult figures (cast.py, side
silhouettes) standing at its anchors, so the size of the place reads.
    python3 demo_sets_ba.py              all sheets
    python3 demo_sets_ba.py wall ugarit  some sheets
"""
import os, sys, io, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, W, H
import sets_ba as B

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('KIT_OUT_DIR', os.path.join(HERE, '..', 'kit'))
TW, TH = 636, 358


def label_font(size=20):
    return ImageFont.truetype(os.path.join(HERE, '..', 'fonts', 'EBGaramond[wght].ttf'), size)


def render(build, u=1e6, cam=(1.0, 960, 540), extra=None, frac=None):
    """build(sk) -> anchors; frac: render at that share of the set's inking (mid-draw frame)"""
    sk = Sketch(7)
    an = build(sk) or {}
    if frac is not None:
        u = an.get('t_end', 10) * frac
    its = at_time(sk.items, u)
    if extra:
        its += list(extra(an))
    ink2.BOIL = None
    t = time.time()
    D, WF, R, LT = render_items(its, cam)
    im = to_image(compose(D, WF, R, LT, night=an.get('night', 0.0)))
    return im, time.time() - t


def sheet(ents, name, cols=3):
    rows = (len(ents) + cols - 1) // cols
    pad, lab = 6, 28
    out = Image.new('RGB', (cols * (TW + pad) + pad, rows * (TH + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = label_font(19)
    for i, (im, text) in enumerate(ents):
        r, c = divmod(i, cols)
        x, y = pad + c * (TW + pad), pad + r * (TH + lab + pad)
        out.paste(im.resize((TW, TH), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 4), text, fill=(60, 40, 30), font=f)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    q = 85
    while True:
        buf = io.BytesIO()
        out.save(buf, 'JPEG', quality=q, optimize=True)
        if buf.tell() <= 400 * 1024 or q <= 55:
            break
        q -= 5
    open(p, 'wb').write(buf.getvalue())
    print(p, buf.tell() // 1024, 'KB', 'q', q, flush=True)
    return p


def figures_at(points, who='townsman'):
    """extra(an): adult side silhouettes at named anchor points (x from the anchor, feet on an['ground'](x))"""
    import cast

    def ex(an):
        sk = Sketch(3)
        sk.at(-10)
        for i, p in enumerate(points):
            x = an[p][0] if isinstance(p, str) else p
            y = an['ground'](x)
            s = an['fig_s'](x)
            F = cast.figure(who=('townsman', 'townswoman', 'child')[i % 2], pose='stand', view='side')
            cast.put(sk, F, x, y, s=s, f=1 if i % 2 == 0 else -1, mode='sil', layer=an['behind_layer'])
        return at_time(sk.items, 0)
    return ex


def tiles(entries):
    """entries: [(label, fn, kw, mode)] mode: None | 'mid' | ('figs', [x...]) | ('cam', key) | ('dyn', f)"""
    out = []
    for label, fn, kw, mode in entries:
        b = lambda sk, fn=fn, kw=kw: fn(sk, pre=False, **kw)
        if mode == 'mid':
            im, dt = render(b, frac=0.45)
            label += '  (mid-draw)'
        elif isinstance(mode, tuple) and mode[0] == 'figs':
            im, dt = render(b, extra=figures_at(mode[1]))
            label += '  + figures'
        elif isinstance(mode, tuple) and mode[0] == 'cam':
            sk = Sketch(7)
            an = b(sk)
            im, dt = render(b, cam=an[mode[1]])
            label += '  cam=' + mode[1]
        elif isinstance(mode, tuple) and mode[0] == 'dyn':
            im, dt = render(b, extra=mode[1])
        else:
            im, dt = render(b)
        print('  %-50s %.2fs' % (label, dt), flush=True)
        out.append((im, label))
    return out


def _lift(an):
    """the five names lifting off the wall toward a row of cards (frame at 60 % of the move)"""
    its = []
    for k, (x, y, s) in enumerate(an['cartouches']):
        tx, ty = 330 + k * 315, 250
        f = 0.6
        its += B.cartouche_items(0, k, x + (tx - x) * f, y + (ty - y) * f, s * (1 + 0.5 * f), L=60)
    return its


SHEETS = {
    'wall': lambda: [
        ('thebes_wall text', B.set_thebes_wall, dict(variant='text'), None),
        ('text (mid-draw)', B.set_thebes_wall, dict(variant='text'), 'mid'),
        ('text_close', B.set_thebes_wall, dict(variant='text_close'), None),
        ('text + names lifting (cartouche_items)', B.set_thebes_wall, dict(variant='text', lifted=(0, 1, 2, 3, 4)),
         ('dyn', _lift)),
        ('reliefs', B.set_thebes_wall, dict(variant='reliefs'), None),
        ('reliefs wall_pre=True (mid-draw)', B.set_thebes_wall, dict(variant='reliefs', wall_pre=True), 'mid'),
        ('reliefs', B.set_thebes_wall, dict(variant='reliefs'), ('cam', 'cam_oxcart')),
        ('oxcarts', B.set_thebes_wall, dict(variant='oxcarts'), None),
        ('ships', B.set_thebes_wall, dict(variant='ships'), None),
        ('land', B.set_thebes_wall, dict(variant='land'), None),
        ('text', B.set_thebes_wall, dict(variant='text'), ('figs', [700, 1250])),
    ],
    'citadel': lambda: [
        ('citadel wide lived', B.set_citadel, dict(variant='wide', state='lived'), None),
        ('citadel wide burned', B.set_citadel, dict(variant='wide', state='burned', tod='dusk'), None),
        ('citadel wide after', B.set_citadel, dict(variant='wide', state='after'), None),
        ('citadel gate lived', B.set_citadel, dict(variant='gate', state='lived'), None),
        ('citadel gate burned', B.set_citadel, dict(variant='gate', state='burned'), None),
        ('citadel gate after', B.set_citadel, dict(variant='gate', state='after'), None),
        ('citadel megaron lived', B.set_citadel, dict(variant='megaron', state='lived'), None),
        ('citadel megaron burned', B.set_citadel, dict(variant='megaron', state='burned'), None),
        ('citadel megaron after', B.set_citadel, dict(variant='megaron', state='after'), None),
        ('citadel gate (mid-draw)', B.set_citadel, dict(variant='gate', state='lived'), 'mid'),
        ('citadel gate', B.set_citadel, dict(variant='gate', state='lived'), ('figs', [760, 960, 1300])),
        ('citadel megaron', B.set_citadel, dict(variant='megaron', state='lived'), ('figs', [500, 1500])),
    ],
    'archive': lambda: [
        ('archive room kept', B.set_archive, dict(variant='room'), None),
        ('archive room burned', B.set_archive, dict(variant='room', state='burned'), None),
        ('archive room (mid-draw)', B.set_archive, dict(variant='room'), 'mid'),
        ('archive shelf kept', B.set_archive, dict(variant='shelf'), None),
        ('archive shelf burned', B.set_archive, dict(variant='shelf', state='burned'), None),
        ('archive room', B.set_archive, dict(variant='room'), ('figs', [560, 1200])),
    ],
    'ugarit': lambda: [
        ('ugarit harbour', B.set_ugarit, dict(variant='harbour'), None),
        ('ugarit empty', B.set_ugarit, dict(variant='empty'), None),
        ('ugarit harbour (mid-draw)', B.set_ugarit, dict(variant='harbour'), 'mid'),
        ('ugarit courtyard', B.set_ugarit, dict(variant='courtyard'), None),
        ('ugarit harbour', B.set_ugarit, dict(variant='harbour'), ('figs', [300, 900])),
        ('ugarit courtyard', B.set_ugarit, dict(variant='courtyard'), ('figs', [700, 1250])),
    ],
    'hattusa': lambda: [
        ('hattusa gate', B.set_hattusa, dict(variant='gate'), None),
        ('hattusa leaving', B.set_hattusa, dict(variant='leaving'), None),
        ('hattusa gate (mid-draw)', B.set_hattusa, dict(variant='gate'), 'mid'),
        ('hattusa hall', B.set_hattusa, dict(variant='hall'), None),
        ('hattusa hall_burned', B.set_hattusa, dict(variant='hall_burned'), None),
        ('hattusa gate', B.set_hattusa, dict(variant='gate'), ('figs', [800, 1100])),
        ('hattusa hall', B.set_hattusa, dict(variant='hall'), ('figs', [700, 1300])),
    ],
    'store': lambda: [
        ('storeroom_ba wide', B.set_storeroom_ba, dict(variant='wide'), None),
        ('storeroom_ba wide empty', B.set_storeroom_ba, dict(variant='wide', state='empty'), None),
        ('storeroom_ba scribe', B.set_storeroom_ba, dict(variant='scribe'), None),
        ('storeroom_ba scribe (mid-draw)', B.set_storeroom_ba, dict(variant='scribe'), 'mid'),
        ('storeroom_ba wide', B.set_storeroom_ba, dict(variant='wide'), ('figs', [860, 1100])),
        ('storeroom_ba scribe', B.set_storeroom_ba, dict(variant='scribe'), ('figs', [300, 1500])),
    ],
    'ashkelon_wreck': lambda: [
        ('ashkelon plan', B.set_ashkelon, dict(variant='plan'), None),
        ('ashkelon marks', B.set_ashkelon, dict(variant='marks'), None),
        ('ashkelon plan (mid-draw)', B.set_ashkelon, dict(variant='plan'), 'mid'),
        ('wreck cutaway', B.set_wreck, dict(variant='cutaway'), None),
        ('wreck seabed', B.set_wreck, dict(variant='seabed'), None),
        ('wreck cutaway (mid-draw)', B.set_wreck, dict(variant='cutaway'), 'mid'),
        ('wreck cutaway', B.set_wreck, dict(variant='cutaway'), ('figs', [900, 1100])),
    ],
    'grounds': lambda: [
        ('ground paper', B.set_ground, dict(variant='paper'), None),
        ('ground stone', B.set_ground, dict(variant='stone'), None),
        ('ground earth', B.set_ground, dict(variant='earth'), None),
        ('ground straw', B.set_ground, dict(variant='straw'), None),
        ('ground clay', B.set_ground, dict(variant='clay'), None),
        ('ground earth (mid-draw, pre=False)', B.set_ground, dict(variant='earth'), 'mid'),
    ],
}


if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        print(n, flush=True)
        sheet(tiles(SHEETS[n]()), 'sets_%s.jpg' % n)

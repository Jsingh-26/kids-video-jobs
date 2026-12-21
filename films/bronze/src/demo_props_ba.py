"""Contact sheets of the Bronze Age props and ships (props_ba.py) -> films/bronze/kit/props_*.jpg

    python3 demo_props_ba.py          all sheets
Also the helpers render(), sheet() used by demo_cast_ba.py. ink2.RED is set to verdigris here (this film's accent)."""
import os, io, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import props_ba as P

ink2.RED = np.array([62, 138, 120], np.float32)       # this film's accent ink: verdigris
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('KIT_OUT_DIR', os.path.join(HERE, '..', 'kit'))
TW, TH = 640, 360


def label_font(size=20):
    return ImageFont.truetype(os.path.join(HERE, '..', 'fonts', 'EBGaramond[wght].ttf'), size)


def render(build, u=1e6, extra=None, cam=(1.0, 960, 540)):
    """build(sk) -> anchors; extra(an) -> dynamic items. A 1920x1080 frame (PIL)"""
    sk = Sketch(7)
    an = build(sk) or {}
    its = at_time(sk.items, u)
    if extra:
        its += list(extra(an))
    ink2.BOIL = None
    D, WF, R, LT = render_items(its, cam)
    return to_image(compose(D, WF, R, LT, night=0.0))


def dyn(fn):
    """a frame of dynamic items only"""
    return render(lambda sk: {}, extra=lambda an: fn())


def sheet(ents, name, cols=3):
    rows = (len(ents) + cols - 1) // cols
    pad, lab = 6, 26
    out = Image.new('RGB', (cols * (TW + pad) + pad, rows * (TH + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = label_font(18)
    for i, (im, text) in enumerate(ents):
        r, c = divmod(i, cols)
        x, y = pad + c * (TW + pad), pad + r * (TH + lab + pad)
        out.paste(im.resize((TW, TH), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 3), text, fill=(60, 40, 30), font=f)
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
    print(p, buf.tell() // 1024, 'KB')
    return p


def _tagdot(sk, an):
    x, y = an['tag']
    sk.on(99)
    sk.items.append(('r', P._closed(P._ellp(x, y, 9, 9, 14)), 3.0, 1.0, 99, -900.0, 0.0))


def still(name, s=1.6, label=None, y=540, **kw):
    def b(sk):
        an = P.draw(sk, name, 960, y, s, pre=True, **kw)
        _tagdot(sk, an)
        return an
    return (render(b), label or '%s(...)  (verdigris dot = tag anchor)' % name)


def sheet_exhibits():
    ents = [still('ingot_copper', 2.6), still('ingot_tin', 3.0), still('ingot_glass', 3.2), still('scarab', 2.8),
            still('tablet_linearb', 2.4, burnt=False), still('tablet_linearb', 2.4, 'tablet_linearb(burnt=True)', burnt=True),
            still('tablet_cuneiform', 2.6), still('bronze_blade', 2.0, x=None) if False else still('bronze_blade', 2.0),
            still('arrowheads', 2.6)]
    sheet(ents, 'props_exhibits.jpg')
    ents = [still('feathered_crown', 2.2, y=600), still('horned_helmet', 2.2, y=640), still('grain_sack', 2.6, y=900, spill=True),
            still('grain_jar', 2.4, y=960), still('juniper_beam', 1.8, y=640), still('oxcart', 1.6, y=800)]
    sheet(ents, 'props_exhibits2.jpg')


def sheet_evidence():
    def core(mark):
        def b(sk):
            an = P.sediment_core(sk, 960, 1010, 1.45, pre=True)
            if mark:
                P.core_mark(sk, an, t0=-900, dur=0.0, label='dry', s=1.4)
            return an
        return b

    def rings(grow, mark):
        def b(sk):
            an = P.tree_rings(sk, 960, 540, 2.3, pre=True, grow=grow)
            if mark:
                P.rings_mark(sk, an, t0=-900, dur=0.0, s=2.0)
            return an
        return b
    ents = [(render(core(False)), 'sediment_core(band=(0.42, 0.55))'), (render(core(True)), 'core_mark(sk, an, label=...)'),
            (render(rings(0.35, False)), 'tree_rings(grow=0.35)  rings draw out'),
            (render(rings(1.0, False)), 'tree_rings()'), (render(rings(1.0, True)), 'rings_mark(): the three hairline rings')]
    for tl in (0, 4, 9):
        ents.append((dyn(lambda tl=tl: P.plumb_wall_items(820, 900, 1.6, tilt=tl)), 'plumb_wall_items(tilt=%d)' % tl))
    ents.append((dyn(lambda: P.machine_items(1.0, 960, 520, 1.6)), 'machine_items(u): turning'))
    sheet(ents, 'props_evidence.jpg')


def sheet_anim():
    ents = []
    for k in (0.0, 0.25, 0.42, 0.6, 0.8, 1.0):
        ents.append((dyn(lambda k=k: P.bronze_items(k, 960, 540, 2.0, labels=True)), 'bronze_items(k=%.2f)' % k))
    for u in (0.0, 0.5, 1.0):
        ents.append((dyn(lambda u=u: P.oxcart_items(900, 820, 1.6, 1, u, speed=60)[0]), 'oxcart_items(u=%.1f)' % u))
    for u in (2.0, 3.6, 4.6):
        ents.append((dyn(lambda u=u: P.machine_items(u, 960, 520, 1.6, run=(0, 3.0), break_at=3.5)),
                     'machine_items(u=%.1f, run=(0,3), break_at=3.5)' % u))
    sheet(ents, 'props_anim.jpg')


def _sea(sk, y=700):
    import sets as S
    sk.at(-900)
    S.sea(sk, 0, 1920, y - 120, 1080, a=0.5, wa=0.25)


def sheet_ships():
    ents = []
    for kind in P.ship_sketch_kinds():
        def b(sk, kind=kind):
            _sea(sk)
            an = P.ship(sk, 960, 760, kind, 1.25, pre=True, layer=40)
            _tagdot(sk, an)
            return an
        ents.append((render(b), "ship(sk, x, y, '%s')" % kind))
    for kind in ('merchant', 'sea'):
        def b(sk, kind=kind):
            _sea(sk)
            return {}
        ents.append((render(b, extra=lambda an, kind=kind: P.ship_items(kind, 960, 760, 1.25, 1, 1.3, L=40, sail=1.0)[0]),
                     "ship_items('%s', sail=1.0)" % kind))
    sheet(ents, 'props_ships.jpg', cols=3)
    ents = []
    for u in (0.0, 0.8, 1.6, 2.4):
        def b(sk):
            _sea(sk)
            return {}
        ents.append((render(b, extra=lambda an, u=u: P.ship_items('egypt', 960, 760, 1.2, 1, u, L=40)[0]), "ship_items('egypt', u=%.1f)" % u))
    for u in (0.5, 1.6, 2.2, 2.8, 3.6):
        def b(sk):
            _sea(sk, 760)
            return {}
        ents.append((render(b, extra=lambda an, u=u: P.collision_items(u, 960, 800, 0.8, L=40)), 'collision_items(u=%.1f)' % u))
    sheet(ents, 'props_ships_strips.jpg', cols=3)


if __name__ == '__main__':
    which = sys.argv[1:] or ['exhibits', 'evidence', 'anim', 'ships']
    for w in which:
        globals()['sheet_' + w]()

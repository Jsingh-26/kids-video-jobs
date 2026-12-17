"""Contact sheets of the Pompeii sets (sets.py) -> /mnt/project-files/lost-worlds-in-ink/pompeii/kit/ (KIT_OUT_DIR).

Each tile is one finished 1920x1080 frame shrunk to 636x358 and labelled with the call that makes it.
    python3 demo_sets.py            all set sheets
    python3 demo_sets.py S3         one sheet
Also the shared helpers render(), tile(), sheet() used by demo_fx / demo_cast / demo_cards."""
import os, sys, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image, W, H

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/lost-worlds-in-ink/pompeii/kit')
TW, TH = 636, 358


def label_font(size=20):
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'EBGaramond[wght].ttf'), size)


def render(build, u=1e6, cam=(1.0, 960, 540), extra=None, night=None):
    """build(sk) -> anchors; extra(an) -> dynamic items; returns a PIL image"""
    sk = Sketch(7)
    an = build(sk) or {}
    its = at_time(sk.items, u)
    if extra:
        its += list(extra(an))
    ink2.BOIL = None
    D, WF, R, LT = render_items(its, cam)
    return to_image(compose(D, WF, R, LT, night=an.get('night', 0.0) if night is None else night))


def sheet(ents, name, cols=3):
    """ents: [(image, label)] -> a JPEG (quality 85, stepped down until under ~400 KB)"""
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
    print(p, buf.tell() // 1024, 'KB', 'q', q)
    return p


def strip(frames, name, cols=4):
    return sheet(frames, name, cols=cols)


def _sets():
    import sets as S
    G = {}
    G['S1'] = [(S.set_misenum, v, dict(tod=t)) for v, t in (('terrace', 'noon'), ('terrace', 'grey'), ('table', 'noon'),
               ('steps', 'noon'), ('colonnade', 'noon'), ('upper', 'noon'), ('door', 'noon'), ('harbour', 'dusk'), ('harbour', 'noon'))]
    G['S3a'] = [(S.set_street, v, dict(tod=t, ash=a)) for v, t, a in (('wide', 'noon', 0), ('wide', 'grey', 0.3),
                ('wide', 'lamp', 1.2), ('wide', 'dawn', 2.6), ('bakery', 'noon', 0), ('bar', 'noon', 0), ('bar', 'lamp', 1.1),
                ('fuller', 'noon', 0), ('temple', 'noon', 0))]
    G['S3b'] = [(S.set_street, v, dict(tod=t, ash=a)) for v, t, a in (('stable', 'noon', 0), ('shop', 'lamp', 1.0),
                ('house', 'noon', 0), ('stones', 'noon', 0), ('trench', 'noon', 0), ('doorstep', 'noon', 0.03),
                ('upper', 'lamp', 1.2), ('roofline', 'grey', 0.3), ('cup', 'noon', 0))]
    G['S4'] = [(S.set_wall, v, dict(tod=t)) for v, t in (('notice', 'noon'), ('graffiti', 'noon'), ('charcoal', 'modern'), ('test', 'modern'))]
    G['S5'] = [(S.set_mountain, v, dict(tod=t)) for v, t in (('long', 'noon'), ('long', 'dusk'), ('ridges', 'grey'),
               ('green', 'noon'), ('street_end', 'noon'), ('vines', 'noon'), ('summit', 'noon'), ('slope', 'night'))] + \
              [(S.set_section, 'chamber', {}), (S.set_section, 'scale', dict(column_km=29))]
    G['S6a'] = [(S.set_house, v, dict(tod=t, ash=a, **kw)) for v, t, a, kw in (('section', 'noon', 0, {}), ('section', 'grey', 0.6, {}),
                ('section', 'lamp', 1.3, dict(roof_fall=1.0)), ('section', 'dawn', 1.4, dict(surge_fill=1.0)), ('ext', 'grey', 0.55, {}),
                ('roof', 'grey', 0.4, {}), ('beam', 'lamp', 0, dict(crack=0.8)), ('door', 'lamp', 0.9, {}), ('threshold', 'grey', 0.3, {}))]
    G['S6b'] = [(S.set_house, v, dict(tod=t, ash=a)) for v, t, a in (('atrium', 'lamp', 0), ('atrium', 'grey', 0.4),
                ('kitchen', 'noon', 0), ('brazier', 'noon', 0), ('strongbox', 'grey', 0), ('bedroom', 'lamp', 0),
                ('service', 'lamp', 0), ('layers', 'modern', 0))]
    G['S7'] = [(S.set_gate, v, dict(tod=t, ash=a)) for v, t, a in (('gate', 'grey', 0.3), ('gate', 'lamp', 1.2), ('gate', 'dawn', 1.5),
               ('tombs', 'grey', 0.2), ('tombs', 'lamp', 0.9), ('tombs', 'dawn', 1.6))]
    G['S8'] = [(S.set_sea, v, dict(tod=t)) for v, t in (('side', 'dusk'), ('bay', 'dusk'), ('deck', 'dusk'), ('bow', 'dusk'), ('stern', 'dusk'))]
    G['S9'] = [(S.set_stabiae, v, dict(tod=t, ash=a)) for v, t, a in (('shore', 'dusk', 0), ('shore', 'dawn', 0.6), ('bath', 'dusk', 0),
               ('dining', 'lamp', 0), ('window', 'night', 0), ('courtyard', 'lamp', 0.8), ('colonnade', 'lamp', 0), ('hall', 'lamp', 0),
               ('door', 'lamp', 0))]
    G['S10'] = [(S.set_herculaneum, v, dict(tod=t)) for v, t in (('bluff', 'night'), ('sheds', 'night'), ('sea', 'night'), ('section', 'modern'))]
    G['S11'] = [(S.set_plan, 'town', kw) for kw in (dict(dots=300), dict(excavated=True), dict(buried=True))]
    G['S12'] = [(S.set_misenum_night, v, dict(tod=t, **kw)) for v, t, kw in (('house', 'lamp', {}), ('courtyard', 'lamp', {}),
                ('street', 'dawn', {}), ('road', 'dawn', {}), ('road', 'black', {}), ('shore', 'dawn', {}), ('roadside', 'greyday', dict(ash=0.25)),
                ('landscape', 'greyday', {}), ('sky', 'greyday', {}))]
    G['S13'] = [(S.set_desk, v, dict(tod='modern' if v in ('journals', 'book') else 'noon')) for v in
                ('tablet', 'letter', 'shelves', 'scroll', 'title_page', 'two_letters', 'journals', 'inscriptions', 'manuscripts', 'book', 'chest')]
    G['S14_S15'] = [(S.set_horizon, 'ships', {}), (S.set_horizon, 'empty', {})] + \
                   [(S.set_after, v, kw) for v, kw in (('hollow', {}), ('hollow', dict(fill=0.6)), ('cast', dict(cut=0.5)), ('cast', dict(cut=1.0)),
                    ('case', {}), ('fields', {}), ('shaft', {}), ('trench', {}))]
    G['oneoffs'] = [(S.set_hillside, 'sheep', {}), (S.set_hillside, 'pine', {}), (S.set_landing, 'boats_gone', {}),
                    (S.set_storeroom, 'jars', {}), (S.set_rome_hall, 'canopy', {}), (S.set_darkness, 'black', dict(room_=True))]
    return G


def _lab(fn, v, kw):
    k = ', '.join('%s=%s' % (a, b) for a, b in kw.items())
    return '%s(%r%s)' % (fn.__name__, v, (', ' + k) if k else '')


def main(only=None):
    G = _sets()
    for name, specs in G.items():
        if only and not name.startswith(only):
            continue
        ents = []
        for fn, v, kw in specs:
            extra = None
            if fn.__name__ == 'set_darkness':
                extra = lambda an: an['dyn']['ash'](2.0)
            if fn.__name__ == 'set_plan' and kw.get('dots'):
                pass
            im = render(lambda sk: fn(sk, v, pre=True, **kw), extra=extra)
            ents.append((im, _lab(fn, v, kw)))
        sheet(ents, 'sets_%s.jpg' % name)
    if not only or only == 'mid':
        # drawing order: three sets caught mid-draw
        import sets as S
        ents = []
        for fn, v, kw in ((S.set_misenum, 'terrace', {}), (S.set_street, 'bakery', {}), (S.set_house, 'section', {})):
            sk_t = Sketch(7)
            an = fn(sk_t, v, t0=0.0, dur=6.0, **kw)
            for u in (1.5, 3.5):
                ents.append((render(lambda sk: fn(sk, v, t0=0.0, dur=6.0, **kw), u=u), '%s: mid-draw at %.1f of 6 s' % (_lab(fn, v, kw), u)))
        sheet(ents, 'sets_drawing_order.jpg')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)

"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER III "The Pillar at Byblos", voice parts p30-p43.

Plutarch on paper (tag PLUTARCH, Greek key strip): Isis cuts a lock of her hair by the river, walks asking everyone,
children point the way (p30). The Egyptian voice on the wall (tag HYMN TO OSIRIS): a kite cut over the marsh, the
Louvre stela named, Budge's lines on a slip (p31); the Pyramid Texts: two kites at the bier, Isis with the throne sign,
Nephthys with the house-and-basket sign, then the two women mourners of a funeral (p32). The chest reaches Byblos on the
map, then on the shore with the BLUE LINE under it, set down by a clump of heather (p33); the bush becomes a trunk
round the chest, the king's pillar, Isis at the spring and the queen's baby (p34); the night nursery fire (ochre),
the swallow round the pillar, the queen's scream (p35); the snatch and the cross-link card to the Persephone film
(p36); the pillar cut open and the chest freed, the wrapped wood honoured, the trade route, the djed with its '?'
(p37); the open chest in the marsh (linen only), Set by moonlight, fourteen marks spreading on the map (p38); the
versions table and the tombs up the river (p39); the papyrus skiff, the three fish card (ad-safe: three fish and
their names, nothing else) and the body whole on the wall (p40); the gathering, Anubis, Thoth, the first mummy and
its copies (p41); the kite over the bier at night, then the same on the wall (p42, ad-safe: the kite and the bier,
nothing else); the EMPTY REGISTER again, Osiris down in the dark, Isis into the papyrus, Set on the throne (p43, REV).

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers made here (prefixed ch3_): ch3_hud / ch3_hud_dyn (screen-fixed overlay: source tag, key strip, quote slips),
ch3_slip, ch3_static / ch3_move, ch3_baby (a swaddled infant), ch3_sign (the throne / house-and-basket signs as wall
parts), ch3_tomb (a small tomb mark for the map), ch3_wall_bier (bier + lying Osiris for the wall), ch3_card_paper
(a plain paper ground for a card that carries a tag).
"""
import math
import numpy as np
import ink2
from ink2 import seg, arc, ellpoly, smooth, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets as S2
import sets_eg as SE
import cast_eg as CA
import props_eg as PR
import wall as WL
from pal import (OCHRE, SAND, SIENNA, UMBERW, DARK, LIMESTONE, OSIRISW, LINENW, STONE, SKIN, CREAMW)

TAU = 2 * math.pi
HUD_L = 400


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def _pre(sk, i0):
    myth.predrawn(sk, i0)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def ch3_static(fn, seed=5):
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch3_move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1]); p['x'] += dx; p['y'] += dy
            out.append(('t', p) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def _txt(sk, txt, x, y, t, size=44, font='serif_i', anchor='mm', L=None, a=1.0):
    pay = dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, red=False, track=0)
    sk.items.append(('t', pay, a, sk.layer if L is None else L, t, 0.3))


# ======================================================================= the overlay (tag, key strip, slips)
def ch3_hud(tag=None, key=False, night=False, slips=(), seed=3):
    sk = Sketch(seed)
    sk.on(HUD_L)
    if tag:
        if night:
            sk.at(-1.0)
            sk.glow(ellpoly(300, 992, 250, 62, 28), a=0.75, dur=0.01)
        sk.at(0.0)
        CE.ink_tag(sk, tag, t0=0.0)
    if key:
        sk.at(-5.0)
        i0 = len(sk.items)
        if night:
            sk.glow(_rect(40, 1030, 1880, 1076), a=0.55, dur=0.01)
        S2.meander(sk, 60, 1860, 1040, h=18, w=1.6, a=0.85)
        _pre(sk, i0)
    for sl in slips:
        ch3_slip(sk, **sl, night=night)
    return myth.soften_fades(sk.items)


def ch3_hud_dyn(items, cam):
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        out = []
        for it in at_time(items, u):
            if it[0] == 't':
                pay = dict(it[1])
                pay['x'] = cx + (pay['x'] - 960) / z
                pay['y'] = cy + (pay['y'] - 540) / z
                pay['size'] = pay['size'] / z
                pay['track'] = pay.get('track', 0) / z
                out.append(('t', pay) + tuple(it[2:]))
                continue
            P = (np.asarray(it[1], float) - o) / z + c
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] / z) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return out
    return dyn


def ch3_slip(sk, lines, ref, times, translator=CE.TR_PLU, y0=58, size=60, t_on=None, night=False, quotes=True):
    """a quotation on a small paper slip (screen coords), each line whole and fast at its time; reference lower
    right with the blue rule under it"""
    lines = list(lines)
    if quotes:
        lines[0] = '\u2018' + lines[0]
        lines[-1] = lines[-1] + '\u2019'
    t_on = times[0] - 0.15 if t_on is None else t_on
    ws = [C.tw(l, size, 'serif_i') for l in lines]
    rs = 34
    rtxt = ref + ', ' + translator
    rw = C.tw(rtxt, rs, 'serif_i')
    W_ = max(max(ws), rw) + 110
    lh = size * 1.22
    Hh = len(lines) * lh + 34 + rs + 34
    x0, x1 = 960 - W_ / 2, 960 + W_ / 2
    y1 = y0 + Hh
    L = sk.layer
    sk.at(t_on)
    if night:
        sk.glow(_rect(x0 - 30, y0 - 24, x1 + 30, y1 + 24), a=0.92, dur=0.3)
    sk.items.append(('f', _rect(x0, y0, x1, y1), 1.0, L, t_on, 0.3))
    sk.items.append(('w', _rect(x0, y0, x1, y1), tuple(LINENW), 0.35, L, t_on, 0.3))
    for a, w in ((0, 1.6), (7, 0.9)):
        sk.items.append(('s', _closed(_rect(x0 + a, y0 + a, x1 - a, y1 - a)), w, 0.9, L + 0.2, t_on, 0.25))
    for k, (l, t) in enumerate(zip(lines, times)):
        y = y0 + 30 + lh * (k + 0.5)
        pay = dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', red=False, track=0)
        sk.items.append(('t', pay, 1.0, L + 0.5, t, 0.3))
    yr = y1 - 34 - rs / 2
    tr = times[-1] + 0.2
    pay = dict(txt=rtxt, x=x1 - 40, y=yr, size=rs, font='serif_i', anchor='rm', red=False, track=0)
    sk.items.append(('t', pay, 0.95, L + 0.5, tr, 0.3))
    sk.at(tr + 0.2)
    CE.blue_rule(sk, x1 - 40 - rw / 2, yr + 26, w=min(160, rw * 0.5), t0=tr + 0.2, dur=0.3)
    sk.on(L)
    return (x0, y0, x1, y1)


def _finish(S, hud, *dyns):
    hd = ch3_hud_dyn(hud, S.cam)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            if d is not None:
                out = out + list(d(u))
        return out
    S.dyn = dyn


def _setdyn(an, name, *args):
    f = an.get('dyn', {}).get(name)
    return (lambda u: f(u, *args)) if f else None


# ======================================================================= small drawings of this chapter
def ch3_baby(sk, x, y, s, t0, L, f=1):
    """a swaddled infant lying on its back: linen bundle with binding bands, a round head; (x, y) = under the middle"""
    body = ellpoly(x - 8 * s * f, y - 15 * s, 46 * s, 15 * s, 24)
    hx = x + 46 * s * f
    head = ellpoly(hx, y - 19 * s, 15 * s, 14 * s, 18)
    sk.items.append(('f', body, 1.0, L, t0, 0.2))
    sk.items.append(('w', body, tuple(LINENW), 0.7, L, t0, 0.3))
    sk.items.append(('s', _closed(body), 1.6, 0.95, L + 0.2, t0, 0.3))
    sk.items.append(('f', head, 1.0, L + 0.1, t0 + 0.1, 0.2))
    sk.items.append(('w', head, tuple(SKIN), 0.6, L + 0.1, t0 + 0.1, 0.3))
    sk.items.append(('s', _closed(head), 1.6, 0.95, L + 0.3, t0 + 0.1, 0.3))
    for k in (-26, -6, 14):
        xx = x + k * s * f
        sk.items.append(('s', seg((xx, y - 29 * s), (xx + 4 * s * f, y - 2 * s)), 1.1, 0.8, L + 0.25, t0 + 0.2, 0.2))


def ch3_sign(kind, x, yb, h, z=0):
    """a hieroglyph-like object sign as wall parts (drawn as an OBJECT over a goddess's head, not as writing):
    'throne' = Isis's seat sign (a block seat with a low back); 'nephthys' = house enclosure with a basket on top"""
    if kind == 'throne':
        P = np.array([(x - 0.5 * h, yb), (x - 0.5 * h, yb - 0.45 * h), (x + 0.12 * h, yb - 0.45 * h),
                      (x + 0.12 * h, yb - 1.0 * h), (x + 0.5 * h, yb - 1.0 * h), (x + 0.5 * h, yb)])
        parts = [WL._part(P, z, 'wood', 'body')]
    else:
        house = np.array([(x - 0.5 * h, yb), (x - 0.5 * h, yb - 0.55 * h), (x + 0.5 * h, yb - 0.55 * h),
                          (x + 0.5 * h, yb)])
        bas = np.vstack([np.array([(x - 0.42 * h, yb - 0.6 * h), (x + 0.42 * h, yb - 0.6 * h)]),
                         arc(x, yb - 0.6 * h, 0.42 * h, 0.4 * h, 0, 180)])
        parts = [WL._part(house, z, 'wood', 'body'), WL._part(bas, z + 1, 'wood', 'body')]
    return dict(parts=parts, details=[])


def ch3_wall_bier(x, base, Lb, z=0, face=1):
    bi = WL.bier(x, base, Lb, face, z=z)
    mu = WL.mummy(x, bi['top'] - 1, Lb * 0.8, face, lying=True, crown=None, z=z + 5)
    return bi, mu


def ch3_tomb(sk, x, y, t, L, s=1.0):
    """a small tomb mark on the map: a round-topped stela outline with a dot"""
    P = np.vstack([arc(x, y - 16 * s, 9 * s, 8 * s, 180, 360), np.array([(x + 9 * s, y), (x - 9 * s, y)])])
    sk.items.append(('f', P, 1.0, L, t, 0.15))
    sk.items.append(('w', P, tuple(SAND), 0.7, L, t, 0.2))
    sk.items.append(('s', _closed(P), 1.8, 1.0, L + 0.2, t, 0.25))


def ch3_card_paper(sk, t0=-5.0, L=0):
    """plain paper ground for a card that carries a tag: a faint sand wash and a thin ruled frame, no lotus border"""
    sk.items.append(('w', _rect(-200, -200, 2120, 1280), tuple(CREAMW), 0.35, L, t0, 0.1))
    sk.items.append(('s', _closed(_rect(70, 50, 1850, 1010)), 1.2, 0.5, L + 0.2, t0, 0.1))


def _wall_world(sk, rect, t0, dur, seed, n=1):
    WL.wall_slab(sk, rect, t0, dur * 0.6, seed=seed)
    return WL.registers(sk, rect, n, t0 + dur * 0.5, dur * 0.4)


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, draw, name=name, seed=seed))

    out.append(CE.chapter_shot(T.card_start(30), None, 'III', 'The Pillar at Byblos'))

    # ------------------------------------------------------------------ p30 the lock of hair
    def d301(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True, x0=0, width=1920)
        g = an['ground']
        x = 700
        y = g(x)
        tl = S.t(W_(30, 'she cuts off'))
        CA.place(sk, 'isis', 'kneel_mourn', x=x, y=y, s=1.05, face=1, t0=-30, layer=40, dress='mourning')
        sk.on(60)
        PR.hair_lock(sk, x + 120, y - 8, s=0.9, ang=0.4, t0=tl + 0.5, dur=0.5, layer=60)
        S.cam = _cam([(0.0, (1.5, 780, y - 230)), (tl, (1.6, 790, y - 220)), (S.dur, (1.8, 800, y - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'ripples'))
    add(T.card_end(30), d301, '301 Isis cuts a lock of her hair', 31)

    # ------------------------------------------------------------------ p30 she wanders, questioning everyone
    def d302(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True, x0=0, width=3400)
        g = an['ground']
        CA.place(sk, 'man', 'stand', x=1350, y=g(1350), s=0.95, face=-1, t0=-30, layer=40)
        CA.place(sk, 'maid', 'stand', x=2500, y=g(2500), s=0.92, face=-1, t0=-30, layer=50, variant=1)
        sk.on(60)
        SE.jar(sk, 2420, g(2420), h=70)
        _pre(sk, 0)
        xk = lambda u: 500 + 1850 * (u / max(1.0, S.dur))
        walk = lambda u: CA.place_dyn(u, 'isis', 'walk', xk(u), g(xk(u)), s=1.0, face=1, layer=80, dress='mourning')
        S.cam = lambda u: (1.15, min(2700, max(900, xk(u) + 250)), 600)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, walk, _setdyn(an, 'ripples'))
    add(W_(30, 'She wanders everywhere') - 0.25, d302, '302 she wanders, questioning everyone', 32)

    # ------------------------------------------------------------------ p30 the children point
    def d303(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True)
        g = an['ground']
        tc = S.t(W_(30, 'some little children'))
        CA.place(sk, 'isis', 'speak', x=560, y=g(560), s=1.05, face=1, t0=-30, layer=40, dress='mourning')
        for k, x in enumerate((860, 1010, 1160)):
            CA.place(sk, 'child', 'point', x=x, y=g(x), s=0.62 + 0.03 * k, face=1, t0=tc - 0.2 + 0.25 * k, dur=0.7,
                     layer=60 + 12 * k, variant=k)
        y0 = g(860)
        S.cam = _cam([(0.0, (1.3, 860, y0 - 230)), (tc + 0.6, (1.35, 880, y0 - 220)), (S.dur, (1.6, 980, y0 - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'ripples'))
    add(W_(30, 'In the end') - 0.25, d303, '303 the children point downstream', 33)

    # ------------------------------------------------------------------ p31 the hymn: a kite over the marsh
    HY_RECT = (40, 140, 1880, 960)

    def hymn_wall(sk, t0, dur):
        regs = _wall_world(sk, HY_RECT, t0, dur * 0.3, seed=21)
        top, base = regs[0]
        H = base - top
        figs = []
        for k, x in enumerate((240, 480, 1400, 1640)):
            figs.append(WL.papyrus_clump(x, base, H * 0.5, z=10 + k, seed=k + 3))
        wl = dict(parts=[], details=WL.water(700, 1220, base - H * 0.1, base - 6, amp=6, per=26))
        kite = WL.kite(960, top + H * 0.38, H * 0.48, 1, 'spread', z=40)
        WL.sink(sk, figs + [wl], t0 + dur * 0.3, dur * 0.35)
        WL.sink(sk, kite, t0 + dur * 0.6, dur * 0.4)
        return top, base

    def d311(S):
        sk = S.sk
        tk = S.t(W_(31, 'tells the same'))
        top, base = hymn_wall(sk, 0.0, max(2.0, min(4.0, tk)))
        sk.on(30)
        _txt(sk, 'Stela of Amenmose, Louvre C 286', 960, 1020, S.t(W_(31, 'now in the')), size=40, L=30)
        S.cam = drift(1.0, (960, 560), 1.12, (960, 520), S.dur)
        S.night = 0.0
        hud = ch3_hud('HYMN')
        _finish(S, hud)
    add(T.ps(31) - 0.25, d311, '311 the hymn: a kite cut over the marsh', 34)

    def d312(S):
        sk = S.sk
        i0 = len(sk.items)
        top, base = hymn_wall(sk, -8, 3)
        _txt(sk, 'Stela of Amenmose, Louvre C 286', 960, 1020, -4, size=40, L=30)
        _pre(sk, i0)
        t1 = S.t(W_(31, 'she went about'))
        t2 = S.t(W_(31, 'She flew round'))
        S.cam = _cam([(0.0, (1.05, 960, 560)), (S.dur, (1.4, 960, 600))])
        S.night = 0.0
        hud = ch3_hud('HYMN', slips=[dict(
            lines=['She went about seeking for him untiringly.',
                   'She flew round and round over this earth', 'uttering wailing cries of grief,'],
            ref='Hymn to Osiris', translator=CE.TR_HY, times=[t1, t2, t2 + 1.6], size=56, y0=40)])
        _finish(S, hud)
    add(W_(31, "In Budge's translation") - 0.25, d312, "312 Budge's lines over the kite", 35)

    # ------------------------------------------------------------------ p32 two kites at the bier (PT)
    def d321(S):
        sk = S.sk
        rect = (40, 300, 1880, 1050)
        regs = _wall_world(sk, rect, -6, 1.5, seed=22)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.0, z=0)
        tn = S.t(W_(32, 'Her sister Nephthys'))
        ti = S.t(W_(32, 'Isis comes'))
        ky = top + H * 0.42
        ks = H * 0.4
        neph = WL.kite(420, ky, ks, 1, 'spread', z=20)
        isis = WL.kite(1500, ky, ks, -1, 'spread', z=30)
        sn = ch3_sign('nephthys', 420 - ks * 0.06, ky - ks * 0.16, H * 0.12, z=24)
        si = ch3_sign('throne', 1500 + ks * 0.06, ky - ks * 0.16, H * 0.12, z=34)
        WL.sink(sk, [bi, mu], -4.0, 1.2)
        _pre(sk, 0)
        WL.sink(sk, [neph, sn], tn + 0.2, 1.2)
        WL.sink(sk, [isis, si], max(tn + 1.6, ti - 1.4), 1.2)
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.06, 960, 600))])
        S.night = 0.0
        hud = ch3_hud('PT', slips=[dict(lines=['Isis comes, Nephthys comes,',
                                               'one of them on the right, one of them on the left'],
                                        ref='Pyramid Texts \u00a7\u00a71255\u20136', translator=CE.TR_BR,
                                        times=[ti, S.t(W_(32, 'one of them'))], size=54, y0=24)])
        _finish(S, hud)
    add(T.ps(32) - 0.25, d321, '321 the wall: two kites at the bier', 36)

    def d322(S):
        sk = S.sk
        rect = (-300, 160, 2220, 960)
        regs = _wall_world(sk, rect, -6, 1.5, seed=23)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.05, z=0)
        ml = WL.eg_figure(960 - H * 0.82, base, H * 0.86, 1, 'human', None, 'f', 'mourn', z=20)
        mr = WL.eg_figure(960 + H * 0.82, base, H * 0.86, -1, 'human', None, 'f', 'mourn', z=30)
        tm = S.t(W_(32, 'two women mourners'))
        WL.sink(sk, [bi, mu], -4.0, 1.0)
        _pre(sk, 0)
        WL.sink(sk, [ml, mr], tm - 0.3, 1.2)
        S.cam = lambda u: (1.12, 860 + 200 * ss(u / max(1.0, S.dur)), 560)
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(W_(32, 'Egyptian funerals cast') - 0.25, d322, '322 the wall: two women mourners at a bier', 37)

    # ------------------------------------------------------------------ p33 the map: the chest reaches Byblos
    def d331(S):
        sk = S.sk
        A = CE.map_card(sk, 'emed', t0=-6, dur=3.0, labels=True, drift=False, border=False)
        _pre(sk, 0)
        sk.on(70)
        tb = S.t(W_(33, 'to Byblos'))
        P = CE.drift_line(sk, -0.2, max(1.0, tb - 0.2), A['proj'])
        bx, by = A['pts']['byblos']
        PR.chest(sk, bx - 34, by + 4, s=0.12, f=1, t0=tb, dur=0.4, layer=80, state='closed')
        sk.items.append(('r', ink2.wave(bx - 62, bx - 4, by + 5, 1.4, 30), 2.2, 1.0, 85, tb + 0.2, 0.4))
        _txt(sk, '(Lebanon today)', bx + 22, by + 46, S.t(W_(33, 'what is now')), size=40, anchor='lm', L=90)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (tb, (1.25, 1180, 470)), (S.dur, (1.6, bx - 170, by - 10))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(T.ps(33) - 0.25, d331, '331 the map: the chest reaches Byblos', 38)

    # ------------------------------------------------------------------ p33 the shore: set down in the heather
    def d332(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'shore', pre=True, tree=False)
        tx, ty = an['tree']
        tq = S.t(W_(33, 'the waves had'))
        A = PR.tree_pillar(sk, 'bush', tx, ty, s=0.9, t0=-30, layer=40)
        cy = A['chest'][1] + 18
        line = lambda u: PR.flood_line_dyn(u, tx - 260, tx + 120, cy, layer=38)
        tt = S.t(W_(33, 'a tamarisk'))
        sk.on(90)
        S.cam = _cam([(0.0, (1.15, tx - 200, 640)), (tq, (1.3, tx - 60, 700)), (S.dur, (1.4, tx - 20, 700))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, slips=[dict(
            lines=['the waves had gently set it down', 'in the midst of a clump of heather'],
            ref='Plutarch, Isis and Osiris 15', times=[tq, tq + 1.6], size=58)])
        sk2 = Sketch(4)
        sk2.on(HUD_L)
        _txt(sk2, 'or, in other retellings, a tamarisk', 1420, 960, tt - 0.1, size=44, L=HUD_L)
        hud = hud + sk2.items
        _finish(S, hud, line, _setdyn(an, 'sea'))
    add(W_(33, 'There, Plutarch says') - 0.25, d332, '332 the shore: the chest in the heather (blue line)', 39)

    # ------------------------------------------------------------------ p33-34 it grows into a great trunk
    def d341(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'shore', pre=True, tree=False)
        tx, ty = an['tree']
        tg = 0.3
        dg = max(2.5, S.t(W_(34, 'with the chest')) - 0.2)
        A = PR.tree_pillar(sk, 'trunk', tx, ty, s=1.0, t0=tg, dur=dg, layer=40)
        bush = ch3_static(lambda s_: PR.tree_pillar(s_, 'bush', tx, ty, s=0.9, t0=-40, layer=30))
        t_sw = tg + 0.35 * dg
        bushd = lambda u: bush if u < t_sw else []
        S.cam = _cam([(0.0, (1.3, tx, 700)), (S.t(W_(34, 'with the chest')), (1.05, tx - 40, 520)),
                      (S.dur, (1.25, tx, A['chest'][1]))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, bushd, _setdyn(an, 'sea'))
    add(W_(33, 'And it grows') - 0.25, d341, '341 the bush grows into a trunk round the chest', 40)

    # ------------------------------------------------------------------ p34 the king's pillar
    def d342(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        px, py = an['pillar']
        top = an['pillar_top'][1]
        s = (py - top) / 630.0
        A = PR.tree_pillar(sk, 'pillar', px, py, s=s, t0=-30, layer=30)
        tk = S.t(W_(34, 'The king of'))
        CA.place(sk, 'king_byblos', 'point', x=px + 330, y=py, s=1.0, face=-1, t0=tk, dur=1.2, layer=60)
        S.cam = _cam([(0.0, (1.35, px + 120, 330)), (tk + 0.3, (1.3, px + 140, 480)), (S.dur, (1.1, px + 220, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(W_(34, 'The king of') - 0.25, d342, "342 the king's pillar holds the roof", 41)

    # ------------------------------------------------------------------ p34 Isis at the spring; the queen's baby
    def d343(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'spring', pre=True)
        sx, sy = an['seat']
        CA.place(sk, 'isis', 'seated', x=sx, y=sy, s=1.0, face=1, t0=-30, layer=40, dress='mourning')
        tq = S.t(W_(34, 'nurse to the'))
        tm = S.t(W_(34, 'and soon she'))
        xm = lambda u: 1650 - 600 * ss(min(1.0, max(0.0, (u - tm + 1.4) / 2.2)))
        maid = lambda u: CA.place_dyn(u, 'maid', 'walk' if 0 < u - tm + 1.4 < 2.2 else 'stand', xm(u), an['ground'](
            xm(u)), s=0.95, face=-1, layer=60, variant=2) if u > tm - 1.4 else []
        sk.on(80)
        CA.place(sk, 'queen_byblos', 'hold_child', x=1300, y=an['ground'](1300), s=1.0, face=-1, t0=tq, dur=1.0,
                 layer=80)
        S.cam = _cam([(0.0, (1.3, sx + 120, 640)), (tm - 1.0, (1.3, sx + 150, 640)), (tq + 0.5, (1.02, 960, 560)),
                      (S.dur, (1.05, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, maid)
    add(W_(34, 'Isis arrives, sits') - 0.25, d343, '343 Isis at the spring; the queen and her baby', 42)

    # ------------------------------------------------------------------ p35 the nursery fire
    def d351(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        tb = S.t(W_(35, 'lays the child'))
        ch3_baby(sk, hx, hy - 14, 1.0, tb + 0.2, 70)
        CA.place(sk, 'isis', 'arm_out', x=hx - 300, y=an['floor'], s=1.0, face=1, t0=-30, layer=40, dress='mourning')
        S.cam = _cam([(0.0, (1.15, hx - 160, 700)), (S.dur, (1.4, hx - 80, 760))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(T.ps(35) - 0.25, d351, '351 the nursery fire: the child on the embers', 43)

    # ------------------------------------------------------------------ p35 the swallow round the pillar
    def d352(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        px, py = an['pillar']
        cy = an['pillar_top'][1] + 170
        sw = lambda u: PR.swallow_circle_dyn(u, px, cy, rx=170, ry=46, period=2.6, s=1.5, layer=60,
                                             behind_layer=an.get('behind_layer', 2) - 0.5)
        tq = S.t(W_(35, 'turn into a swallow'))
        S.cam = _cam([(0.0, (1.5, max(px + 120, 645), cy + 120)), (S.dur, (1.4, max(px + 160, 690), cy + 150))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True, slips=[dict(
            lines=['she herself would turn into a swallow', 'and flit about the pillar with a wailing lament'],
            ref='Plutarch, Isis and Osiris 16', times=[tq - 0.6, S.t(W_(35, 'and flit about'))], size=50,
            y0=700)])
        _finish(S, hud, sw, _setdyn(an, 'fire'))
    add(W_(35, 'she herself would') - 0.25, d352, '352 the swallow round the pillar', 44)

    # ------------------------------------------------------------------ p35 the queen sees, and screams
    def d353(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        ch3_baby(sk, hx, hy - 14, 1.0, -30, 70)
        dx = an['door'][0]
        tq = S.t(W_(35, 'the queen sees'))
        CA.place(sk, 'queen_byblos', 'mourn', x=dx, y=an['floor'], s=1.0, face=-1, t0=tq - 0.1, dur=1.0, layer=50)
        S.cam = _cam([(0.0, (1.2, (hx + dx) / 2, 700)), (S.dur, (1.4, (hx + dx) / 2 + 60, 680))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(W_(35, 'One night the') - 0.25, d353, '353 the queen sees her baby in the flames', 45)

    # ------------------------------------------------------------------ p36 the snatch; the child stays mortal
    def d361(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        fl = an['floor']
        CA.place(sk, 'queen_byblos', 'hold_child', x=hx + 260, y=fl, s=1.0, face=-1, t0=-30, layer=50)
        CA.place(sk, 'isis', 'stand', x=hx - 330, y=fl, s=1.02, face=1, t0=-30, layer=40, dress='mourning')
        S.cam = drift(1.2, (hx - 30, 640), 1.3, (hx - 10, 650), S.dur)
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(T.ps(36) - 0.25, d361, '361 the queen snatches the child; Isis stands', 46)

    # ------------------------------------------------------------------ p36 the cross-link card
    def d362(S):
        sk = S.sk
        CE.crosslink_card(sk, t0=0.0, dur=2.2)
        tq = S.t(W_(36, 'it is Demeter'))
        # a small inset: a veiled nurse holding a baby over a little fire (the scene of film 1, in miniature)
        sk.on(50)
        bx0, by0, bx1, by1 = 690, 660, 1230, 935
        fr = _rect(bx0, by0, bx1, by1)
        sk.items.append(('f', fr, 1.0, 48, tq - 0.4, 0.2))
        sk.items.append(('s', _closed(fr), 1.6, 0.9, 48.3, tq - 0.4, 0.3))
        sk.items.append(('w', _rect(bx0 + 150, by1 - 62, bx1 - 70, by1 - 30), tuple(SAND), 0.6, 49, tq, 0.2))
        fx, fy = bx1 - 170, by1 - 60
        for k, (dx, h) in enumerate(((-26, 46), (0, 70), (24, 40))):
            fl = smooth((fx + dx - 16, fy), (fx + dx - 12, fy - h * 0.5), (fx + dx, fy - h), (fx + dx + 12, fy - h * 0.5),
                        (fx + dx + 16, fy))
            sk.items.append(('f', fl, 1.0, 49.1, tq, 0.2))
            sk.items.append(('w', fl, tuple(OCHRE), 0.8, 49.2, tq, 0.3))
            sk.items.append(('s', fl, 1.4, 0.9, 49.3, tq, 0.3))
        CA.place(sk, 'isis', 'hold_child', x=bx0 + 200, y=by1 - 16, s=0.8, face=1,
                 t0=tq - 0.2, dur=1.0, layer=52, dress='old')
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(36, 'If you saw') - 0.25, d362, '362 cross-link: Demeter at Eleusis', 47)

    # ------------------------------------------------------------------ p37 the pillar cut open, the chest freed
    def d371(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        px, py = an['pillar']
        top = an['pillar_top'][1]
        s = (py - top) / 630.0
        A = PR.tree_pillar(sk, 'pillar', px, py, s=s, t0=-30, layer=30)
        tr = S.t(W_(37, 'Isis reveals herself'))
        tc = S.t(W_(37, 'cuts the chest'))
        CA.place(sk, 'isis', 'stand', x=px + 290, y=py, s=1.15, face=-1, t0=-30, layer=70)
        for k, (who, x) in enumerate((('king_byblos', 1380), ('maid', 1580), ('man', 1760))):
            CA.place(sk, who, 'bow', x=x, y=py, s=0.95, face=-1, t0=tr + 0.4 + 0.3 * k, dur=0.8, layer=90 + 12 * k,
                     variant=k)
        cx, cyc = A['chest']
        slot = smooth((cx - 30 * s, cyc - 120 * s), (cx, cyc - 140 * s), (cx + 30 * s, cyc - 120 * s),
                      (cx + 32 * s, cyc + 130 * s), (cx - 32 * s, cyc + 130 * s), (cx - 30 * s, cyc - 120 * s))
        sk.items.append(('w', slot, tuple(OSIRISW), 0.8, 36, tc, 0.4))
        sk.items.append(('s', slot, 1.8, 1.0, 36.3, tc, 0.4))
        PR.chest(sk, px + 40, py + 40, s=0.5, f=1, t0=tc + 0.5, dur=0.8, layer=120, state='sealed')
        S.cam = _cam([(0.0, (1.05, 1000, 560)), (tc, (1.1, 900, 600)), (S.dur, (1.3, px + 60, 720))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(T.ps(37) - 0.25, d371, '371 Isis revealed; the pillar cut open, the chest freed', 48)

    # ------------------------------------------------------------------ p37 the wood wrapped in linen, honoured
    def d372(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        fl = an['floor']
        x = 1060
        sk.on(20)
        pl = _rect(x - 140, fl - 70, x + 140, fl)
        sk.items.append(('f', pl, 1.0, 20, 0.0, 0.2))
        sk.items.append(('w', pl, tuple(STONE), 0.45, 20, 0.0, 0.4))
        sk.items.append(('s', _closed(pl), 2.0, 1.0, 20.3, 0.0, 0.5))
        PR.tree_pillar(sk, 'wrapped', x, fl - 70, s=0.95, t0=0.4, dur=1.8, layer=30)
        sk.on(60)
        sk.at(1.5)
        SE.lamp_stand(sk, x - 330, fl, h=210)
        sk.at(1.9)
        SE.lamp_stand(sk, x + 330, fl, h=210)
        S.cam = drift(1.15, (x, 560), 1.25, (x, 520), S.dur)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(W_(37, 'The wood stays') - 0.25, d372, '372 the wood wrapped in linen and honoured', 49)

    # ------------------------------------------------------------------ p37 the trade route (film's voice)
    def d373(S):
        sk = S.sk
        A = CE.map_card(sk, 'emed', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        P = np.array(A['pts']['tanitic'], float)
        Q = np.array(A['pts']['byblos'], float)
        sk.on(70)
        for k in range(14):
            a = P + (Q - P) * (k / 14.0 + 0.02)
            b = P + (Q - P) * (k / 14.0 + 0.045)
            sk.items.append(('s', seg(a + (30, 0), b + (30, 0)), 2.0, 0.75, 70, 0.2 + 0.08 * k, 0.1))

        def ships(u):
            o = []
            for k, ph in enumerate((0.0, 0.5)):
                q = ((u / 9.0) + ph) % 1.0
                p = P + (Q - P) * (0.08 + 0.84 * q) + (60 if k else 10, 0)
                o += PR.ship_dyn(u, p[0], p[1], s=0.2, f=1 if k == 0 else -1, layer=80 + 10 * k, heave=1.5)
            return o
        S.cam = drift(1.15, ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2 + 30), 1.3, ((P[0] + Q[0]) / 2 + 20,
                      (P[1] + Q[1]) / 2 + 20), S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud, ships)
    add(W_(37, 'No Egyptian version') - 0.25, d373, '373 Egypt traded with Byblos', 50)

    # ------------------------------------------------------------------ p37 the djed, with a question mark
    def d374(S):
        sk = S.sk
        CE.lotus_border(sk, t0=0.0, dur=0.8)
        sk.on(20)
        PR.djed(sk, 960, 800, s=2.2, t0=0.3, dur=1.4, layer=20, label=True, size=110)
        _txt(sk, 'djed pillar?  (a modern suggestion)', 960, 900, 1.6, size=46, L=30)
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(37, 'Some see an') - 0.25, d374, '374 the djed pillar, with a question mark', 51)

    # ------------------------------------------------------------------ p38 home: the open chest in the marsh
    def d381(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'thicket', pre=True)
        bx, by = an['bank']
        g = an['ground']
        PR.skiff(sk, 1250, an['waterline'], s=0.9, f=-1, t0=-30, layer=30)
        x = 820
        PR.chest(sk, x, g(x), s=0.85, f=1, t0=-30, layer=50, state='opened', contents='linen')
        to = S.t(W_(38, 'lays her face'))
        CA.place(sk, 'isis', 'kneel_mourn', x=x - 240, y=g(x), s=1.0, face=1, t0=-30, layer=70)
        S.cam = _cam([(0.0, (1.15, 960, g(x) - 260)), (to, (1.35, 800, g(x) - 220)), (S.dur, (1.45, 760, g(x) - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'water'), _setdyn(an, 'reeds'))
    add(T.ps(38) - 0.25, d381, '381 home in the marsh: the opened chest', 52)

    # ------------------------------------------------------------------ p38 Set, hunting by moonlight
    def d382(S):
        sk = S.sk
        an = SE.set_nile(sk, 'river', pre=True)
        g = an['ground']
        bx = an['bank'][0]
        cx = bx + 520
        PR.chest(sk, cx, g(cx) - 6, s=0.6, f=-1, t0=-30, layer=40, state='closed')
        sk.on(48)
        SE.reeds(sk, cx - 190, cx + 220, g(cx) + 4, n=26, h=70, seed=5)
        _pre(sk, 0)
        tf = S.t(W_(38, 'finds it'))
        x_stop = cx - 280
        xs = lambda u: x_stop - 900 * (1 - ss(min(1.0, u / max(0.5, tf - 0.3))))
        walking = lambda u: u < tf - 0.3
        setf = lambda u: CA.place_dyn(u, 'set', 'walk' if walking(u) else 'stand', xs(u), g(xs(u)), s=0.95, face=1,
                                      layer=70)
        S.cam = lambda u: (1.45, max(700, xs(u) + 260), g(cx) - 190)
        S.night = an.get('night', 0.72)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, setf, _setdyn(an, 'water'))
    add(W_(38, 'But Set, hunting') - 0.25, d382, '382 Set, hunting by moonlight, finds the chest', 53)

    # ------------------------------------------------------------------ p38 fourteen marks spread on the map
    def d383(S):
        sk = S.sk
        A = CE.map_card(sk, 'egypt', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        tq = S.t(W_(38, 'recognizing the body'))
        tm = S.t(W_(38, 'fourteen parts'))
        sk.on(80)
        CE.fourteen_marks(sk, tm - 0.6, 2.4, view='egypt', proj=A['proj'])
        S.cam = _cam([(0.0, (1.5, 930, 440)), (tm - 0.6, (1.4, 940, 460)), (S.dur, (1.0, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, slips=[dict(lines=['Recognizing the body he divided it into fourteen parts'],
                                                   ref='Plutarch, Isis and Osiris 18', times=[tq], size=54, y0=30)])
        _finish(S, hud)
    add(W_(38, "In Plutarch's flat") - 0.25, d383, '383 the map: fourteen marks spreading', 54)

    # ------------------------------------------------------------------ p39 the versions table
    def d391(S):
        sk = S.sk
        rows = [('Plutarch', 'c. 100 CE', '14'), ('Diodorus', 'c. 50 BCE', '26'), ('some Egyptian lists', '', '42')]
        rt = [W_(39, 'fourteen pieces'), W_(39, 'twenty-six'), W_(39, 'forty-two')]
        CE.versions_table(sk, 'pieces', t0=0.0, dur=2.0, rows=rows, row_times=[S.t(t) - 0.1 for t in rt])
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(T.ps(39) - 0.25, d391, '391 versions: how many pieces', 55)

    # ------------------------------------------------------------------ p39 a tomb of Osiris in many towns
    def d392(S):
        sk = S.sk
        A = CE.map_card(sk, 'egypt', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        pts = A['pts']
        keys = ['buto', 'sais', 'heliopolis', 'memphis', 'abydos', 'thebes', 'philae']
        sk.on(90)
        t0 = 0.3
        for k, kk in enumerate(keys):
            x, y = pts[kk]
            ch3_tomb(sk, x + 22, y - 4, t0 + 0.45 * k, 90, s=1.2)
        ax, ay = pts['abydos']
        _txt(sk, '\u2018a tomb of Osiris\u2019', ax + 60, ay - 50, S.t(W_(39, 'a tomb of')), size=44, anchor='lm',
             L=95)
        S.cam = _cam([(0.0, (1.45, 930, 330)), (t0 + 2.0, (1.4, 980, 560)), (S.dur, (1.35, 1060, 720))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(39, 'That is why') - 0.25, d392, '392 the map: a tomb of Osiris in many towns', 56)

    # ------------------------------------------------------------------ p40 the papyrus boat in the marsh
    def d401(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'channel', pre=True, x0=0, width=3200)
        wl = an['waterline']
        PR.crocodile(sk, 2350, wl + 40, s=0.8, f=-1, t0=-30, layer=40)
        _pre(sk, 0)
        sk_f = PR._afloat(PR.skiff_fig(), 12, -190, 190, True)
        xk = lambda u: 500 + 1300 * (u / max(1.0, S.dur))
        boat = lambda u: PR.dyn(sk_f, xk(u), wl, s=0.95, f=1, layer=60, u=u)
        isis = lambda u: CA.place_dyn(u, 'isis', 'paddle', xk(u), wl, s=0.95, face=1, layer=70)
        S.cam = lambda u: (1.2, xk(u) + 200, 640)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, boat, isis, _setdyn(an, 'water'), _setdyn(an, 'reeds'))
    add(T.ps(40) - 0.25, d401, '401 Isis searches the marsh in a papyrus boat', 57)

    # ------------------------------------------------------------------ p40 the three fish (ad-safe)
    def d402(S):
        sk = S.sk
        ch3_card_paper(sk)
        tf = S.t(W_(40, 'three kinds of'))
        sk.on(20)
        A = PR.fish_row(sk, 960, 560, s=2.0, gap=280, t0=tf - 0.3, dur=1.4, layer=20)
        for k, lab in (('lepidotus', 'the lepidotus'), ('oxyrhynchus', 'the pike'), ('phagrus', 'the sea-bream')):
            lx, ly = A['label_' + k]
            _txt(sk, lab, lx, ly + 60, tf + 1.2, size=50, L=30)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.dur, (1.08, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, slips=[dict(lines=['the lepidotus, the sea-bream, and the pike had fed upon it'],
                                                   ref='Plutarch, Isis and Osiris 18', times=[tf + 1.6], size=54,
                                                   y0=40)])
        _finish(S, hud)
    add(W_(40, 'Plutarch says three') - 0.25, d402, '402 the three fish (card)', 58)

    # ------------------------------------------------------------------ p40 on the wall the body is whole
    def d403(S):
        sk = S.sk
        rect = (40, 200, 1880, 960)
        regs = _wall_world(sk, rect, 0.0, 1.0, seed=24)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.3, z=0)
        WL.text_columns(sk, 120, top + 20, 330, base - 20, 4, 'empty', 0.6, 0.6)
        WL.sink(sk, [bi, mu], S.t(W_(40, 'the body is')) - 0.6, 1.2)
        S.cam = drift(1.0, (960, 560), 1.15, (960, 600), S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(40, 'Egyptian texts know') - 0.25, d403, '403 the wall: the body whole', 59)

    # ------------------------------------------------------------------ p41 the gathering (PT)
    def d411(S):
        sk = S.sk
        rect = (-200, 150, 2600, 1000)
        regs = _wall_world(sk, rect, -6, 1.5, seed=25)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(1250, base, H * 0.85, z=0)
        ti = S.t(W_(41, 'Isis and Nephthys'))
        ta = S.t(W_(41, 'the jackal god'))
        tt = S.t(W_(41, 'the ibis god'))
        isis = WL.eg_figure(380, base, H * 0.86, 1, 'human', 'isis', 'f', 'mourn', seat='kneel', z=20)
        neph = WL.eg_figure(660, base, H * 0.86, 1, 'human', 'nephthys', 'f', 'mourn', seat='kneel', z=30)
        anub = WL.eg_figure(1250 + H * 0.58, base, H * 0.86, -1, 'jackal', None, 'm', 'offer', z=50)
        thot = WL.eg_figure(2250, base, H * 0.86, -1, 'ibis', None, 'm', 'write', hold='palette', z=60)
        WL.sink(sk, [bi, mu], -4.0, 1.0)
        _pre(sk, 0)
        WL.sink(sk, [isis, neph], ti - 0.2, 1.2)
        WL.sink(sk, anub, ta - 0.2, 1.2)
        WL.sink(sk, thot, tt - 0.2, 1.2)
        S.cam = _cam([(0.0, (1.15, 1150, 600)), (ti, (1.15, 840, 600)), (ta + 0.5, (1.15, 1450, 600)),
                      (tt + 0.5, (1.15, 1700, 600)), (S.dur, (1.1, 1600, 590))])
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(T.ps(41) - 0.25, d411, '411 the wall: the gathering, Anubis, Thoth', 60)

    # ------------------------------------------------------------------ p41 the first mummy, and every copy
    def d412(S):
        sk = S.sk
        rect = (40, 120, 1880, 1000)
        regs = _wall_world(sk, rect, -6, 1.5, seed=26)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        tf = S.t(W_(41, 'This is the'))
        tc = S.t(W_(41, 'Every mummy after'))
        first = WL.mummy(330, base, H * 0.9, 1, crown='atef', plinth=True, z=0)
        WL.sink(sk, first, max(0.0, tf), 1.2)
        n = 8
        for k in range(n):
            x = 620 + 160 * k
            m = WL.mummy(x, base, H * 0.62, 1, crown=None, plinth=True, z=10 + 5 * k)
            WL.sink(sk, m, tc + 0.15 * k, 0.6)
        S.cam = _cam([(0.0, (1.25, 790, 560)), (tc, (1.25, 800, 570)), (S.dur, (1.0, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(W_(41, 'This is the') - 0.25, d412, '412 the wall: the first mummy and its copies', 61)

    # ------------------------------------------------------------------ p42 the kite over the bier (ad-safe)
    def d421(S):
        sk = S.sk
        an = SE.set_embalm(sk, 'night', pre=True)
        bx, by = an['bier']
        CA.place(sk, 'osiris_dead', 'lie', x=bx, y=by, s=0.85, face=-1, t0=-30, layer=40)
        kx, ky = an['kite']
        kite = lambda u: PR.kite_dyn(u, kx, ky + 20, s=0.95, f=1, pose='hover', rate=0.35, layer=80)
        tq = S.t(W_(42, 'she made air'))
        S.cam = _cam([(0.0, (1.05, 960, 520)), (S.dur, (1.18, 960, 500))])
        S.night = an.get('night', 0.72)
        hud = ch3_hud('HYMN', night=True, slips=[dict(
            lines=['she made air to come into being', 'by means of her two wings,'], ref='Hymn to Osiris',
            translator=CE.TR_HY, times=[tq, S.t(W_(42, 'by means of'))], size=54, y0=24, quotes=True)])
        _finish(S, hud, kite, _setdyn(an, 'flames'))
    add(T.ps(42) - 0.25, d421, '421 the kite hovers over the bier', 62)

    def d422(S):
        sk = S.sk
        rect = (40, 300, 1880, 1050)
        regs = _wall_world(sk, rect, -6, 1.5, seed=27)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.15, z=0)
        k = WL.kite(960, top + H * 0.37, H * 0.4, 1, 'spread', z=30)
        WL.sink(sk, [bi, mu], -4, 1.0)
        WL.sink(sk, k, 0.0, 1.0)
        tq = S.t(W_(42, 'She drew from'))
        S.cam = drift(1.0, (960, 530), 1.05, (960, 540), S.dur)
        S.night = 0.0
        hud = ch3_hud('HYMN', slips=[dict(lines=['she drew from him his essence,', 'and she made therefrom an heir.'],
                                          ref='Hymn to Osiris', translator=CE.TR_HY,
                                          times=[tq, S.t(W_(42, 'and she made'))], size=54, y0=24)])
        _finish(S, hud)
    add(W_(42, 'She drew from') - 0.25, d422, '422 the wall: the kite over the bier', 63)

    # ------------------------------------------------------------------ p43 THE EMPTY REGISTER returns
    def d431(S):
        sk = S.sk
        rect = (40, 30, 1880, 1050)
        A = WL.empty_register(sk, t0=-12.0, dur=3.4, rect=rect, seed=1)
        _pre(sk, 0)
        regs = A['registers']
        yk = (regs[0][0] + regs[0][1]) / 2
        e = A['empty']
        ye = (e[1] + e[3]) / 2
        yb = (regs[-1][0] + regs[-1][1]) / 2
        tk = S.t(W_(43, 'the glorious king'))
        ts = S.t(W_(43, 'his sister searching'))
        td = S.t(W_(43, 'The death falls'))
        S.cam = _cam([(0.0, (1.6, 960, yk)), (tk + 0.6, (1.6, 960, yk)), (ts + 0.2, (1.6, 960, yb)),
                      (td, (1.6, 960, ye)), (S.dur - 0.5, (1.3, 960, ye)), (S.dur, (1.28, 960, ye))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(T.ps(43) - 0.25, d431, '431 THE EMPTY REGISTER returns', 64)

    # ------------------------------------------------------------------ p43 he goes down to rule the dead
    def d432(S):
        sk = S.sk
        sk.on(0)
        bg = _rect(-200, -200, 2120, 1400)
        sk.items.append(('w', bg, tuple(UMBERW), 0.8, 0, -5, 0.1))
        sk.at(-5)
        sk.glow(ellpoly(960, 700, 330, 420, 40), a=0.55, dur=0.01)
        _pre(sk, 0)
        sk.on(20)
        CA.place(sk, 'osiris_dead', 'stand', x=960, y=1010, s=2.1, face=1, t0=0.0, dur=1.6, layer=20)
        S.cam = _cam([(0.0, (1.25, 960, 380)), (S.dur, (1.0, 960, 560))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(43, 'Osiris does not') - 0.25, d432, '432 Osiris goes down to rule the dead', 65)

    # ------------------------------------------------------------------ p43 Isis carries his child; Set is king
    def d433(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'thicket', pre=True)
        g = an['ground']
        bx, by = an['bank']
        tsk = S.t(W_(43, 'And Set is'))
        CA.place(sk, 'set', 'enthroned', x=330, y=g(330), s=0.8, face=1, t0=tsk - 0.1, dur=0.8, layer=30)
        xk = lambda u: 1760 - 320 * (u / max(1.0, S.dur))
        walk = lambda u: CA.place_dyn(u, 'isis', 'walk', xk(u), g(xk(u)), s=0.9, face=-1,
                                      layer=an.get('behind_layer', 2) + 0.5)
        S.cam = _cam([(0.0, (1.5, 1280, 560)), (tsk - 0.3, (1.45, 1260, 560)), (tsk + 1.2, (1.08, 900, 560)),
                      (S.dur, (1.1, 890, 560))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud, walk, _setdyn(an, 'reeds'))
    add(W_(43, 'Isis carries his') - 0.25, d433, '433 Isis carries his child; far off, Set is king (REV)', 66)

    return out

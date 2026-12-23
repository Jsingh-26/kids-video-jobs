"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER IV "The Child in the Marsh", voice parts p44-p52.

The chapter card, then the Delta marsh of Chemmis: Isis walks into the papyrus (p44), nurses the child with a kite
circling (the hymn's words on a slip, tag HYMN TO OSIRIS), and far off on the desert edge Set is looking. Herodotus at
the island that is said to float and does not (p45, tag HERODOTUS). The film's own voice: the scorpion, the cry that
stops the sun's boat, Thoth come down (no harm shown: the child lies still, eyes shut), the healing statue with water
running over it (p46); the child with side-lock and finger to his lips, then a Roman bronze read as "hush" (p47).
Plutarch (paper, Greek key strip): grown Horus and Osiris come back SOLID (umber-black, standing on drawn ground)
with Babbitt's question and answer (p48). The wall (tag PYRAMID TEXTS): Horus and Set face each other and a BLUE
WEDJAT is lifted away from Horus's face (p49, the accent); two fragments slide together on the desk; Thoth holds up
the eye made whole, Horus gives it to his seated father, the offering table under the eye (p50). Plutarch again: the
war of many days, Set in chains set free, the diadem taken (no blow) and the cow-horn helmet (p51); Set accuses Horus,
Plutarch's page with what he left out, the roll beside it unrolling by itself (p52, the reveal into chapter V).

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers made here (prefixed ch4_): ch4_hud / ch4_hud_dyn (screen-fixed source tag, key strip and quote slips),
ch4_slip, ch4_static / ch4_move, ch4_fragment (a limestone fragment with a small relief cut in it), ch4_bank (a near
bank strip for the lake), ch4_roll_dyn (a papyrus roll unrolling), ch4_label (a small label with a leader line).
"""
import math
import numpy as np
import ink2
from ink2 import seg, ellpoly, smooth, at_time, Sketch
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets as S2
import sets_eg as SE
import cast_eg as CA
import props_eg as PR
import wall as WL
from pal import (OCHRE, SAND, SIENNA, UMBERW, LIMESTONE, LINENW, STONE, OLIVE)

TAU = 2 * math.pi
HUD_L = 400


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def ch4_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws, as dynamic items"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch4_move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1]); p['x'] += dx; p['y'] += dy
            out.append(('t', p) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def _pre(sk, i0):
    myth.predrawn(sk, i0)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def _when(t, items):
    """dynamic items shown only from local time t on"""
    return lambda u: items if u >= t else []


# ======================================================================= the overlay (tag, key strip, slips)
def ch4_hud(tag=None, key=False, night=False, slips=(), extra=None, seed=3):
    """timed items in SCREEN coordinates: the source tag (whole from the first frame), the Greek key strip along the
    bottom while Plutarch is the teller, quote slips"""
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
        S2.meander(sk, 60, 1860, 1040, h=18, w=1.6, a=0.85)
        _pre(sk, i0)
    for sl in slips:
        ch4_slip(sk, **sl)
    if extra:
        extra(sk)
    return myth.soften_fades(sk.items)


def ch4_hud_dyn(items, cam):
    """u -> the overlay items at u mapped into the world for the camera at u (fixed on the screen)"""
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


def ch4_slip(sk, lines, ref, times, translator=CE.TR_PLU, y0=58, size=60, t_on=None, quotes=True, cx=960):
    """a quotation on a small paper slip (screen coords): each line appears whole and fast at its time; reference and
    translator lower right with the blue rule under them"""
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
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    y1 = y0 + Hh
    L = sk.layer
    sk.at(t_on)
    sk.items.append(('f', _rect(x0, y0, x1, y1), 1.0, L, t_on, 0.3))
    sk.items.append(('w', _rect(x0, y0, x1, y1), tuple(LINENW), 0.35, L, t_on, 0.3))
    for a, w in ((0, 1.6), (7, 0.9)):
        sk.items.append(('s', _closed(_rect(x0 + a, y0 + a, x1 - a, y1 - a)), w, 0.9, L + 0.2, t_on, 0.25))
    for k, (l, t) in enumerate(zip(lines, times)):
        y = y0 + 30 + lh * (k + 0.5)
        pay = dict(txt=l, x=cx, y=y, size=size, font='serif_i', anchor='mm', red=False, track=0)
        sk.items.append(('t', pay, 1.0, L + 0.5, t, 0.3))
    yr = y1 - 34 - rs / 2
    tr = times[-1] + 0.2
    pay = dict(txt=rtxt, x=x1 - 40, y=yr, size=rs, font='serif_i', anchor='rm', red=False, track=0)
    sk.items.append(('t', pay, 0.95, L + 0.5, tr, 0.3))
    sk.at(tr + 0.2)
    CE.blue_rule(sk, x1 - 40 - rw / 2, yr + 26, w=min(160, rw * 0.5), t0=tr + 0.2, dur=0.3)
    sk.on(L)
    return (x0, y0, x1, y1)


def ch4_ref(sk, txt, t, x=1830, y=1010, size=36):
    """a small reference / caption lower right (screen coords), whole and fast"""
    sk.items.append(('t', dict(txt=txt, x=x, y=y, size=size, font='serif_i', anchor='rm', red=False, track=0),
                     0.95, HUD_L + 0.5, t, 0.3))


def ch4_safe(cam):
    """keep the camera inside the 1920 x 1080 drawing (no paper edge ever shows)"""
    def f(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        z = max(1.0, z)
        hw, hh = 960 / z, 540 / z
        return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))
    return f


def _finish(S, hud, *dyns):
    S.cam = ch4_safe(S.cam)
    hd = ch4_hud_dyn(hud, S.cam)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            out = out + list(d(u))
        return out
    S.dyn = dyn


# ======================================================================= small drawings of this chapter
def ch4_label(sk, txt, x, y, tx, ty, t0, size=44, layer=90, anchor='lm'):
    """a small italic label at (tx, ty) with a thin leader line to the point (x, y): whole and fast"""
    sk.items.append(('s', sk.wobble(seg((tx - (8 if anchor == 'rm' else -8) * 0 , ty), (x, y)), 0.6), 1.3, 0.85,
                     layer, t0, 0.25))
    sk.items.append(('k', ellpoly(x, y, 4, 4, 10), 0.9, layer, t0 + 0.2, 0.05))
    dx = -12 if anchor == 'rm' else 12
    pay = dict(txt=txt, x=tx + dx, y=ty, size=size, font='serif_i', anchor=anchor, red=False, track=0)
    x0, y0, x1, y1 = ink2.text_box(pay)       # Astra fix (Dec 23): a paper halo, so reeds never run through a label
    sk.items.append(('f', ellpoly((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + size * 0.3, (y1 - y0) / 2 + size * 0.22,
                                  28), 0.8, layer + 0.4, t0, 0.3))
    sk.items.append(('t', pay, 1.0, layer + 0.5, t0, 0.3))


def ch4_fragment(sk, cx, cy, r, t0, dur=0.8, seed=4, carve=None):
    """a broken limestone fragment; carve(sk) cuts a small relief into it after the stone is down"""
    rng = np.random.default_rng(seed)
    n = 11
    ang = np.linspace(0, TAU, n, endpoint=False) + rng.uniform(-0.15, 0.15, n)
    rr = r * rng.uniform(0.82, 1.06, n)
    P = np.stack([cx + rr * np.cos(ang) * 1.2, cy + rr * np.sin(ang)], 1)
    L = sk.layer
    sk.items.append(('f', P, 1.0, L, t0, 0.3))
    sk.items.append(('w', P, tuple(LIMESTONE), 0.95, L, t0, dur * 0.5))
    sk.items.append(('w', P, tuple(SAND), 0.35, L + 0.1, t0 + dur * 0.3, dur * 0.5))
    sk.items.append(('s', _closed(P), 2.0, 0.95, L + 0.3, t0, dur * 0.6))
    Q = np.vstack([P[2:6], (P[5:1:-1] + (10, 12))])
    sk.items.append(('w', Q, tuple(UMBERW), 0.45, L + 0.2, t0 + dur * 0.5, dur * 0.4))
    if carve:
        sk.on(L + 0.5)
        carve(sk)
        sk.on(L)
    return P


def ch4_bank(sk, x0, x1, y, t0, dur=0.6, h=200):
    """a near bank of sand and mud in the foreground, with reeds"""
    L = sk.layer
    P = np.vstack([smooth((x0, y + 20), (x0 + (x1 - x0) * 0.35, y), (x0 + (x1 - x0) * 0.7, y + 12), (x1, y + 40)),
                   [(x1, y + h), (x0, y + h)]])
    sk.items.append(('f', P, 1.0, L, t0, 0.2))
    sk.items.append(('w', P, tuple(SAND), 0.7, L, t0, dur * 0.5))
    sk.items.append(('w', P[:len(P) // 2 + 2], tuple(UMBERW), 0.18, L + 0.1, t0 + dur * 0.3, dur * 0.4))
    top = smooth((x0, y + 20), (x0 + (x1 - x0) * 0.35, y), (x0 + (x1 - x0) * 0.7, y + 12), (x1, y + 40))
    sk.items.append(('s', top, 2.0, 0.9, L + 0.3, t0, dur * 0.5))
    return top


def ch4_roll_items(q, x0, y0, x1, y1, L=60):
    """dynamic items of a papyrus roll on the desk opened to share q (0..1) of x0..x1: the flat sheet with ruled
    EMPTY columns and short dashes, and the rolled cylinder at its right end"""
    xe = x0 + 60 + (x1 - x0 - 60) * q
    out = []
    sh = _rect(x0, y0 + 8, xe, y1 - 8)
    out.append(('f', sh, 1.0, L))
    out.append(('w', sh, tuple(SAND), 0.55, L))
    out.append(('s', _closed(sh), 1.6, 0.85, L + 0.2))
    k = 0
    x = x0 + 70
    while x + 90 < xe:
        out.append(('s', np.array([(x, y0 + 40), (x, y1 - 40)]), 1.0, 0.45, L + 0.2))
        for j in range(7):
            yy = y0 + 62 + j * (y1 - y0 - 110) / 7
            if (j + k) % 5 != 3:
                out.append(('s', np.array([(x + 14, yy), (x + 70 - 9 * ((j * 3 + k) % 4), yy)]), 1.6, 0.6,
                            L + 0.2))
        x += 105
        k += 1
    cyl = _rect(xe - 14, y0, xe + 34, y1)
    out.append(('f', cyl, 1.0, L + 1))
    out.append(('w', cyl, tuple(OCHRE), 0.4, L + 1))
    out.append(('s', _closed(cyl), 2.0, 0.95, L + 1.2))
    for j in range(3):
        xx = xe - 2 + 12 * j
        out.append(('s', np.array([(xx, y0 + 4), (xx, y1 - 4)]), 0.9, 0.5, L + 1.2))
    return out


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, draw, name=name, seed=seed))

    # ------------------------------------------------------------------ card
    out.append(CE.chapter_shot(T.card_start(44), None, 'IV', 'The Child in the Marsh'))

    MARSH_SEED = 4401

    # ------------------------------------------------------------------ p44 s1 Isis walks into the papyrus
    def d401(S):
        sk = S.sk
        A = SE.set_marsh(sk, 'thicket', t0=-0.6, dur=3.2, seed=MARSH_SEED)
        gx = lambda x: A['ground'](x)
        t_go = S.t(W_(44, 'at a place'))
        xa, xb = 1300, 1560
        xk = lambda u: xa + (xb - xa) * ss(min(1.0, max(0.0, (u - 0.6) / max(1.0, S.dur - 1.2))))
        walk = lambda u: CA.place_dyn(u, 'isis', 'walk', xk(u), gx(xk(u)), s=0.78, face=1, layer=40,
                                      t_rev=0.6)
        ch = S.t(W_(44, 'Chemmis'))
        sk.items.append(('t', dict(txt='Chemmis', x=1500, y=330, size=56, font='serif_i', anchor='mm', red=False,
                                   track=0), 1.0, 90, ch, 0.3))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (t_go, (1.12, 1260, 560)), (S.dur, (1.3, 1420, 600))])
        S.night = 0.0
        reeds = A['dyn'].get('reeds')
        hud = ch4_hud('HYMN')
        _finish(S, hud, walk, (lambda u: reeds(u)) if reeds else (lambda u: []))
    add(T.card_end(44), d401, '401 Isis walks into the papyrus of Chemmis', 4401)

    # ------------------------------------------------------------------ p44 s2 she suckled the child in solitariness
    def d402(S):
        sk = S.sk
        A = SE.set_marsh(sk, 'thicket', pre=True, seed=MARSH_SEED)
        x = 1500
        y = A['ground'](x)
        CA.place(sk, 'isis', 'nurse', x, y, s=1.1, face=-1, t0=-30, layer=40)
        sk.on(55); sk.at(-30)
        i0 = len(sk.items)
        SE.papyrus_clump(sk, x + 170, y + 6, n=6, h=300, seed=3)
        SE.papyrus_clump(sk, x - 260, y + 8, n=5, h=260, seed=5)
        _pre(sk, i0)
        tq = S.t(W_(44, 'she suckled'))

        def kite(u):
            a = 0.35 * u
            kx = x - 40 + 240 * math.cos(a)
            ky = 300 + 40 * math.sin(a)
            f = -1 if math.sin(a) > 0 else 1
            return PR.kite_dyn(u, kx, ky, s=0.5, f=f, pose='fly', rate=0.9, layer=80)
        S.cam = _cam([(0.0, (1.3, 1380, 560)), (S.dur, (1.7, 1460, 600))])
        S.night = 0.0
        hud = ch4_hud('HYMN', slips=[dict(lines=['She suckled the child in solitariness'],
                                          ref='Hymn to Osiris', translator=CE.TR_HY, times=[tq], size=60)])
        _finish(S, hud, kite)
    add(W_(44, 'The hymn says') - 0.25, d402, '402 HERO: Isis nursing the child in the thicket; the kite', 4402)

    # ------------------------------------------------------------------ p44 s3 And Set is looking
    def d403(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', pre=True, seed=1401)
        cx, cy = A['cliff']
        CA.place(sk, 'set', 'stand', cx + 70, cy, s=0.75, face=-1, t0=0.1, dur=0.9, layer=40)
        S.cam = drift(1.7, (cx - 20, cy + 20), 2.1, (cx + 40, cy - 10), S.dur)
        S.night = 0.0
        hud = ch4_hud('HYMN')
        _finish(S, hud)
    add(W_(44, 'And Set is') - 0.25, d403, '403 on the desert cliff, Set is looking', 4403)

    # ------------------------------------------------------------------ p45 Herodotus and the island that floats
    ISL_SEED = 4501

    def lake(sk, pre, t0=-0.4, dur=3.0):
        i0 = len(sk.items)
        A = SE.set_marsh(sk, 'island', t0=t0, dur=dur, seed=ISL_SEED)
        sk.on(30)
        top = ch4_bank(sk, -200, 820, 900, t0 + dur * 0.5, 0.6)
        sk.at(t0 + dur * 0.7)
        SE.reeds(sk, -150, 760, 915, n=14, h=70, seed=2)
        if pre:
            _pre(sk, i0)
        return A

    def herodotus(sk, x, y, f, t0=-30, dur=1.0):
        # as in chapter I: a bearded Greek in a long mantle
        return CA.place(sk, 'king_byblos', 'stand', x, y, 1.05, f, t0=t0, dur=dur, layer=60)

    def d404(S):
        sk = S.sk
        A = lake(sk, False)
        th = S.t(W_(45, 'Herodotus was'))
        herodotus(sk, 300, 960, 1, t0=max(0.6, th + 0.2), dur=1.1)
        ix, iy = A['island']
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.t(W_(45, 'told that')), (1.0, 960, 560)),
                      (S.dur, (1.18, 1000, 600))])
        S.night = 0.0
        wd = A['dyn'].get('water')
        hud = ch4_hud('HDT')
        _finish(S, hud, (lambda u: wd(u)) if wd else (lambda u: []))
    add(T.ps(45) - 0.25, d404, '404 Herodotus at the island in the lake', 4501)

    def d405(S):
        sk = S.sk
        A = lake(sk, True)
        herodotus(sk, 300, 960, 1)
        ix, iy = A['island']
        # the post on the near bank, lined up with a reed marker on the island: neither moves
        sk.on(70); sk.at(S.t(W_(45, 'never saw')) - 0.2)
        post = _rect(700, 700, 716, 930)
        sk.items.append(('f', post, 1.0, 70, sk.t, 0.2))
        sk.items.append(('w', post, tuple(SIENNA), 0.5, 70, sk.t, 0.3))
        sk.items.append(('s', _closed(post), 1.8, 0.95, 70.2, sk.t, 0.3))
        S.cam = _cam([(0.0, (1.25, 700, 640)), (S.dur, (1.42, 760, 640))])
        S.night = 0.0
        wd = A['dyn'].get('water')
        hud = ch4_hud('HDT', extra=lambda k: ch4_ref(k, 'Herodotus 2.156', S.t(W_(45, 'He notes'))))
        _finish(S, hud, (lambda u: wd(u)) if wd else (lambda u: []))
    add(W_(45, 'He notes') - 0.25, d405, '405 Herodotus: it never moved from its place', 4502)

    # ------------------------------------------------------------------ p46 s1-2 the scorpion, the cry, the boat, Thoth
    def d406(S):
        sk = S.sk
        A = SE.set_marsh(sk, 'thicket', pre=True, seed=MARSH_SEED)
        x = 1480
        y = A['ground'](x)
        CA.place(sk, 'horus_child', 'lie', x, y, s=1.3, face=1, t0=-30, layer=40)
        ts = S.t(W_(46, 'stung by'))
        tc = S.t(W_(46, "his mother's cry"))
        tb = S.t(W_(46, 'stops the'))
        tt = S.t(W_(46, 'and Thoth'))
        CA.place(sk, 'isis', 'kneel_mourn', x - 300, y, s=1.15, face=1, t0=tc - 0.3, dur=0.9, layer=60)
        CA.place(sk, 'thoth', 'stand', x + 330, y, s=1.15, face=-1, t0=tt + 0.2, dur=1.0, layer=70)

        def scorp(u):
            if u < ts:
                q = ss(min(1.0, u / max(0.5, ts)))
                sx = x + 420 - 250 * q
                return PR.dyn(PR.scorpion_fig(), sx, y + 30, 0.8, -1, 0.0, 80)
            q = ss(min(1.0, (u - ts - 0.3) / 2.5)) if u > ts + 0.3 else 0.0
            if q >= 1:
                return []
            return PR.dyn(PR.scorpion_fig(), x + 170 + 300 * q, y + 30 + 40 * q, 0.8, 1, 0.0, 80)

        def boat(u):
            bx = 420 + 120 * min(u, tb) / max(1.0, tb)
            return PR.dyn(PR.sun_boat_fig(serpent=False), bx, 230, 0.5, 1, 0.0, 100)
        S.cam = _cam([(0.0, (1.8, x + 120, y - 80)), (ts + 0.6, (1.8, x + 40, y - 90)), (tc + 0.4, (1.0, 960, 540)),
                      (tt - 0.2, (1.0, 960, 540)), (tt + 1.0, (1.45, x + 20, y - 170)), (S.dur, (1.5, x + 20, y - 170))])
        S.night = 0.0
        hud = ch4_hud(None)
        _finish(S, hud, scorp, boat)
    add(T.ps(46) - 0.25, d406, '406 the scorpion, the cry that stops the sun boat, Thoth', 4601)

    # ------------------------------------------------------------------ p46 s3 the healing statue
    def d407(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        tp = S.t(W_(46, 'Parents poured'))
        sk.on(80)
        sx, sy = 1420, 960
        sk.at(-30)
        i0 = len(sk.items)
        sk.glow(ellpoly(sx, sy - 200, 300, 300, 36), a=0.6, dur=0.01)
        _pre(sk, i0)

        def statue(u):
            q = min(1.0, max(0.0, (u - tp - 0.2) / 2.0))
            return PR.dyn(PR.healing_statue_fig(pour=q), sx, sy, 1.6, 1, 0.0, 90)
        S.cam = _cam([(0.0, (1.2, 1250, 640)), (S.dur, (1.55, 1420, 720))])
        S.night = 0.0
        hud = ch4_hud(None, extra=lambda k: ch4_ref(k, 'Metternich Stela, c. 360 BCE (Metropolitan Museum)', 0.4))
        _finish(S, hud, statue)
    add(W_(46, 'Parents poured') - 0.25, d407, '407 the healing statue, water poured over it', 4602)

    # ------------------------------------------------------------------ p47 s1 side-lock and finger to the lips
    def d408(S):
        sk = S.sk
        A = SE.set_marsh(sk, 'island', pre=True, seed=ISL_SEED)
        x, y = A['seat']
        CS = 2.0     # Astra fix (Dec 23): the child larger, so his face and finger read at phone size
        CA.place(sk, 'horus_child', 'seated', x, y, s=CS, face=1, t0=-30, layer=40)
        F = CA.figure('horus_child', 'seated')
        hx, hy = CA.anchor(F, 'head', x, y, CS, 1) if 'head' in getattr(F, 'anchors', {}) else (x + 14, y - 260)
        fx, fy = hx + 24, hy + 13          # the lips (the hand anchor keeps the old rest pose)
        sk.on(90)
        # short labels beside the face, on paper halos, no pointers: whole in the film and in the vertical Short
        def lab(txt, lx, ly, anchor, t_):
            pay = dict(txt=txt, x=lx, y=ly, size=20, font='serif_i', anchor=anchor, red=False, track=0)
            q0, r0, q1, r1 = ink2.text_box(pay)
            sk.items.append(('f', ellpoly((q0 + q1) / 2, (r0 + r1) / 2, (q1 - q0) / 2 + 6, (r1 - r0) / 2 + 4, 28), 0.8,
                             90.4, t_, 0.3))
            sk.items.append(('t', pay, 1.0, 90.5, t_, 0.3))
        lab('side-lock', hx - 30, hy + 8, 'rm', S.t(W_(47, 'side-lock')))
        lab('finger', hx + 44, hy - 2, 'lm', S.t(W_(47, 'a finger')))
        lab('= \u2018child\u2019', hx + 44, hy + 24, 'lm', S.t(W_(47, 'the Egyptian sign')))
        S.cam = _cam([(0.0, (2.8, hx + 10, hy + 70)), (S.dur, (3.3, hx + 10, hy + 50))])
        S.night = 0.0
        wd = A['dyn'].get('water')
        hud = ch4_hud(None)
        _finish(S, hud, (lambda u: wd(u)) if wd else (lambda u: []))
    add(T.ps(47) - 0.25, d408, '408 the child on Chemmis: side-lock, finger to the mouth', 4701)

    # ------------------------------------------------------------------ p47 s2-3 a Roman bronze: hush
    def d409(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        sk.on(80)
        bx, by = 1500, 860
        sk.at(-30)
        i0 = len(sk.items)
        sk.glow(ellpoly(bx, by - 200, 330, 300, 36), a=0.65, dur=0.01)
        base = _rect(bx - 110, by - 40, bx + 110, by + 20)
        sk.items.append(('f', base, 1.0, 80, -30, 0.1))
        sk.items.append(('w', base, tuple(STONE), 0.6, 80, -30, 0.1))
        sk.items.append(('s', _closed(base), 2.0, 0.95, 80.2, -30, 0.1))
        _pre(sk, i0)
        tr = S.t(W_(47, 'Greeks and Romans'))
        CA.place(sk, 'horus_child', 'finger_lips', bx, by - 40, s=1.9, face=-1, t0=tr - 0.1, dur=1.1, layer=90)
        # Astra fix (Dec 23): the label above the statue, whole in the film and in the vertical Short
        sk.items.append(('t', dict(txt='Roman bronze', x=bx, y=by - 400, size=34, font='serif_i', anchor='mm',
                                   red=False, track=0), 1.0, 95, tr + 0.8, 0.3))
        th = S.t(W_(47, 'meant hush'))
        sk.items.append(('t', dict(txt='\u2018hush\u2019', x=bx + 95, y=by - 300, size=60, font='serif_i',
                                   anchor='mm', red=False, track=0), 1.0, 95, th + 0.1, 0.3))
        S.cam = _cam([(0.0, (1.9, bx, by - 190)), (S.dur, (2.2, bx, by - 205))])   # close on the bronze (Astra)
        S.night = 0.0
        hud = ch4_hud(None)
        _finish(S, hud)
    add(W_(47, 'Greeks and Romans') - 0.25, d409, '409 a Roman bronze of the child: hush', 4702)

    # ------------------------------------------------------------------ p48 Osiris comes back to train Horus
    DES_SEED = 1401

    def d410(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', pre=True, seed=DES_SEED)
        g = A['ground']
        xh, xo = 1150, 790
        CA.place(sk, 'horus', 'crowned', xh, g(xh), s=1.0, face=-1, t0=0.3, dur=1.2, layer=40)
        to = S.t(W_(48, 'Osiris comes back'))
        CA.place(sk, 'osiris', 'teach', xo, g(xo), s=1.02, face=1, skin='dark', t0=to, dur=1.3, layer=50)
        tq = S.t(W_(48, 'asked Horus'))
        S.cam = _cam([(0.0, (1.3, xh, 640)), (to - 0.2, (1.25, xh - 60, 640)), (to + 1.4, (1.3, 970, 640)),
                      (S.dur, (1.36, 970, 650))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True, slips=[dict(
            lines=['asked Horus what he held to be the most noble of all things.'],
            ref='Plutarch, Isis and Osiris 19', times=[tq], size=56, quotes=False)])
        _finish(S, hud)
    add(T.ps(48) - 0.25, d410, '410 Osiris, solid and dark, comes back to his grown son', 4801)

    def d411(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', pre=True, seed=DES_SEED)
        g = A['ground']
        xh, xo = 1150, 790
        CA.place(sk, 'osiris', 'stand', xo, g(xo), s=1.02, face=1, skin='dark', t0=-30, layer=50)
        argue = lambda u: CA.place_dyn(u, 'horus', 'argue', xh, g(xh), s=1.0, face=-1, layer=40, period=2.6)
        ta = S.t(W_(48, 'to avenge'))
        S.cam = drift(1.5, (xh - 80, 600), 1.62, (xh - 40, 590), S.dur)
        S.night = 0.0
        hud = ch4_hud('PLU', key=True, slips=[dict(
            lines=["To avenge one's father and mother for evil done to them,"],
            ref='Plutarch, Isis and Osiris 19', times=[ta], size=58)])
        _finish(S, hud, argue)
    add(W_(48, 'Horus answers') - 0.25, d411, '411 Horus answers: to avenge', 4802)

    # ------------------------------------------------------------------ p49 the wall: the eye torn out (blue)
    RIV_RECT = (40, 230, 1880, 1010)

    def rivals_wall(sk, t0, dur, pre=False):
        i0 = len(sk.items)
        WL.wall_slab(sk, RIV_RECT, t0, dur * 0.25, seed=49)
        regs = WL.registers(sk, RIV_RECT, 1, t0 + dur * 0.2, dur * 0.1)
        top, base = regs[0]
        H = (base - top) * 0.82
        ho = WL.eg_figure(640, base, H, 1, 'falcon', 'double', 'm', 'argue', z=10)
        se = WL.eg_figure(1300, base, H, -1, 'set', None, 'm', 'argue', z=20)
        WL.text_columns(sk, 120, top + 14, 120 + 60 * 3, base - 14, 3, 'empty', t0 + dur * 0.3, dur * 0.2)
        WL.text_columns(sk, 1600, top + 14, 1600 + 60 * 3, base - 14, 3, 'empty', t0 + dur * 0.3, dur * 0.2)
        WL.sink(sk, [ho, se], t0 + dur * 0.45, dur * 0.55)
        if pre:
            _pre(sk, i0)
        return dict(top=top, base=base, horus=ho, set=se, H=H)

    def d412(S):
        sk = S.sk
        A = rivals_wall(sk, 0.0, 3.6)
        hx, hy = A['horus']['head']
        te = S.t(W_(49, 'tears out'))
        x1, y1 = 1480, 380
        eye = lambda u: (PR.wedjat_dyn(u, hx + 6, hy + 4, x1, y1, s0=0.16, s1=0.7, t0=te + 0.3, dur=2.6, layer=90,
                                       arc_h=120) if u >= te + 0.1 else [])
        S.cam = _cam([(0.0, (1.0, 960, 560)), (te, (1.3, hx + 80, hy + 60)), (te + 1.0, (1.3, hx + 80, hy + 60)),
                      (te + 3.0, (1.12, 1150, 520)), (S.dur, (1.1, 1120, 540))])
        S.night = 0.0
        hud = ch4_hud('PT')
        _finish(S, hud, eye)
    add(T.ps(49) - 0.25, d412, '412 the wall: Set and Horus; the blue eye lifted away', 4901)

    # ------------------------------------------------------------------ p49 s3 two fragments slide together
    def d413(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        tj = S.t(W_(49, 'later tied'))

        def carve_rivals(k):
            figs = [WL.eg_figure(-60, 60, 150, 1, 'falcon', 'double', 'm', 'argue', z=10),
                    WL.eg_figure(60, 60, 150, -1, 'set', None, 'm', 'argue', z=20)]
            WL.sink(k, figs, -40, 0.1)

        def carve_bier(k):
            bi = WL.bier(0, 50, 200, 1, z=0)
            mu = WL.mummy(0, bi['top'] - 1, 160, 1, lying=True, crown=None, z=5)
            WL.sink(k, [bi, mu], -40, 0.1)

        def frag(cr, seed):
            return ch4_static(lambda k: (k.on(70), ch4_fragment(k, 0, 0, 160, -50, 0.5, seed=seed, carve=cr)), seed)
        FA = frag(carve_rivals, 9)
        FB = frag(carve_bier, 13)

        def dyn(u):
            q = ss(min(1.0, max(0.0, (u - tj + 1.6) / 2.2)))
            xa = 560 + 205 * q
            xb = 1360 - 205 * q
            return ch4_move(FA, xa, 560) + ch4_move(FB, xb, 580)
        sk.on(95)
        sk.items.append(('s', sk.wobble(seg((958, 430), (962, 720)), 1.2), 2.6, 0.9, 95, tj + 0.8, 0.4))
        for yy in (470, 580, 680):
            sk.items.append(('s', seg((930, yy), (990, yy)), 3.0, 0.9, 95, tj + 1.1, 0.15))
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.25, 960, 580))])
        S.night = 0.0
        hud = ch4_hud(None)
        _finish(S, hud, dyn)
    add(W_(49, 'Some scholars') - 0.25, d413, '413 the desk: two fragments slide together', 4902)

    # ------------------------------------------------------------------ p50 s1 Thoth and the eye made whole
    EYE_RECT = (40, 230, 1880, 1010)

    def d414(S):
        sk = S.sk
        WL.wall_slab(sk, EYE_RECT, -0.2, 0.9, seed=50)
        top, base = WL.registers(sk, EYE_RECT, 1, 0.5, 0.4)[0]
        H = (base - top) * 0.82
        th = WL.eg_figure(820, base, H, 1, 'ibis', None, 'm', 'offer', z=10)
        WL.text_columns(sk, 1580, top + 14, 1580 + 60 * 3, base - 14, 3, 'empty', 0.8, 0.6)
        WL.sink(sk, [th], 0.9, 1.5)
        fx, fy = th['hand_f']
        tw = S.t(W_(50, 'made whole'))
        sk.on(90)
        PR.wedjat(sk, fx + 90, fy - 70, s=0.7, t0=max(1.0, tw - 0.4), dur=1.2, layer=90)
        ta = S.t(W_(50, 'commonest amulet'))
        for k in range(4):
            PR.wedjat(sk, 1180 + 130 * k, base - 70, s=0.42, t0=ta - 0.3 + 0.18 * k, dur=0.4, layer=90)
        S.cam = _cam([(0.0, (1.0, 960, 590)), (tw + 0.8, (1.25, fx + 120, fy - 40)), (ta - 0.4, (1.2, fx + 160, fy)),
                      (S.dur, (1.05, 1150, 600))])
        S.night = 0.0
        hud = ch4_hud('PT')
        _finish(S, hud)
    add(T.ps(50) - 0.25, d414, '414 the wall: Thoth holds up the eye made whole', 5001)

    # ------------------------------------------------------------------ p50 s2 Horus gives the eye to his father
    def d415(S):
        sk = S.sk
        WL.wall_slab(sk, EYE_RECT, -6, 0.5, seed=51)
        top, base = WL.registers(sk, EYE_RECT, 1, -5.5, 0.3)[0]
        H = (base - top) * 0.82
        ho = WL.eg_figure(700, base, H, 1, 'falcon', 'double', 'm', 'offer', z=10)
        os_ = WL.mummy(1180, base, H * 0.95, -1, seated=True, z=20)
        WL.sink(sk, [ho, os_], 0.0, 1.4)
        fx, fy = ho['hand_f']
        tg = S.t(W_(50, 'Horus gives'))
        ox, oy = os_.get('head', (1180, base - H * 0.6))
        eye = lambda u: PR.wedjat_dyn(u, fx + 70, fy - 70, ox - 150, oy + 30, s0=0.5, s1=0.5, t0=tg + 0.4, dur=2.2,
                                      layer=90, arc_h=60) if u >= 0.9 else []
        tq = S.t(W_(50, 'he hath taken'))
        S.cam = _cam([(0.0, (1.0, 960, 600)), (S.dur, (1.18, 960, 640))])
        S.night = 0.0
        hud = ch4_hud('PT', slips=[dict(lines=['He hath taken away his eye from him;', 'he hath given it to thee,'],
                                        ref='Pyramid Texts \u00a7\u00a7575\u2013582', translator=CE.TR_BR,
                                        times=[tq, S.t(W_(50, 'he hath given'))], size=56, y0=40)])
        _finish(S, hud, eye)
    add(W_(50, 'Horus gives') - 0.25, d415, '415 the wall: Horus gives the eye to his father', 5002)

    # ------------------------------------------------------------------ p50 s3 offerings called the Eye of Horus
    def d416(S):
        sk = S.sk
        WL.wall_slab(sk, EYE_RECT, -6, 0.5, seed=52)
        top, base = WL.registers(sk, EYE_RECT, 1, -5.5, 0.3)[0]
        H = (base - top) * 0.82
        ot = WL.offering_table(960, base, H * 0.42, z=10)
        pr = WL.eg_figure(620, base, H, 1, 'human', None, 'm', 'offer', z=20)
        WL.text_columns(sk, 1350, top + 14, 1350 + 60 * 4, base - 14, 4, 'empty', 0.2, 0.6)
        WL.sink(sk, [ot, pr], 0.0, 1.3)
        te = S.t(W_(50, 'the Eye of Horus'))
        PR.wedjat(sk, 960, base - H * 0.62, s=0.7, t0=te - 0.1, dur=0.9, layer=90)
        S.cam = _cam([(0.0, (1.05, 860, 620)), (S.dur, (1.3, 940, 600))])
        S.night = 0.0
        hud = ch4_hud('PT')
        _finish(S, hud)
    add(W_(50, 'Temple offerings') - 0.25, d416, '416 the wall: the offering table under the eye', 5003)

    # ------------------------------------------------------------------ p51 s1 the war of many days
    def d417(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', pre=True, seed=DES_SEED)
        g = A['ground']
        for k in range(7):
            x = 160 + 95 * k
            CA.place(sk, 'man', 'stand', x, g(x) - 40 + 6 * (k % 2), s=0.55, face=1, mode='ink', t0=0.1 + 0.12 * k,
                     dur=0.5, layer=30 + 2 * k)
            x2 = 1760 - 95 * k
            CA.place(sk, 'man', 'stand', x2, g(x2) - 40 + 6 * (k % 2), s=0.55, face=-1, mode='ink',
                     t0=0.2 + 0.12 * k, dur=0.5, layer=30 + 2 * k)
        tw = S.t(W_(51, 'and Horus wins'))
        CA.place(sk, 'horus', 'crowned', 960, g(960) + 120, s=1.25, face=1, t0=tw - 0.2, dur=1.0, layer=80)
        S.cam = _cam([(0.0, (1.3, 700, 640)), (tw - 0.4, (1.25, 1200, 640)), (S.dur, (1.3, 960, 660))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True)
        _finish(S, hud)
    add(T.ps(51) - 0.25, d417, "417 Plutarch's war: Horus wins", 5101)

    # ------------------------------------------------------------------ p51 s2 Set in chains; Isis lets him go
    def d418(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', pre=True, seed=DES_SEED)
        g = A['ground']
        xi, xs = 700, 1120
        tg = S.t(W_(51, 'lets him go'))
        bound = ch4_static(lambda k: CA.place(k, 'set', 'bound', xs, g(xs), s=1.0, face=-1, layer=40), 31)
        isis_a = ch4_static(lambda k: CA.place(k, 'isis', 'stand', xi, g(xi), s=0.95, face=1, layer=60), 32)
        isis_b = ch4_static(lambda k: CA.place(k, 'isis', 'arm_out', xi, g(xi), s=0.95, face=1, layer=60), 32)
        rope = ch4_static(lambda k: (k.on(35), k.add(smooth((xs - 70, g(xs) - 4), (xs - 30, g(xs) - 16),
                                                           (xs + 10, g(xs) - 2), (xs + 40, g(xs) - 12)), w=2.4)), 33)

        def dyn(u):
            if u < tg:
                return bound + isis_a
            q = u - tg
            xw = xs + 40 + 150 * q
            return isis_b + rope + CA.place_dyn(u, 'set', 'walk', xw, g(xw), s=1.0, face=1, layer=40)
        S.cam = _cam([(0.0, (1.2, 920, 620)), (tg, (1.15, 960, 620)), (S.dur, (1.05, 1050, 600))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True)
        _finish(S, hud, dyn)
    add(W_(51, 'Isis is given') - 0.25, d418, '418 Set in chains; Isis lets him go', 5102)

    # ------------------------------------------------------------------ p51 s3-4 the crown taken; the cow helmet
    def d419(S):
        sk = S.sk
        A = SE.set_palace(sk, 'throne', pre=True)
        fl = A['floor']
        xi, xh = 820, 1160
        ti = CA.place(sk, 'isis', 'stand', xi, fl, s=1.0, face=1, t0=-30, layer=60, headgear=None)
        hx, hy = ti['head']
        tt = S.t(W_(51, 'tears the crown'))
        th = S.t(W_(51, 'Thoth gives'))
        reach = ch4_static(lambda k: CA.place(k, 'horus', 'point', xh, fl, s=1.02, face=-1, layer=80), 41)
        stand = ch4_static(lambda k: CA.place(k, 'horus', 'stand', xh + 40, fl, s=1.02, face=-1, layer=80), 41)
        RF = CA.figure('horus', 'point')
        rx, ry = CA.anchor(RF, 'hand_n', xh, fl, 1.02, -1) if 'hand_n' in RF.anchors else (xh - 260, hy + 70)
        top = hy - 62
        CA.place(sk, 'thoth', 'stand', xi - 300, fl, s=1.0, face=1, t0=th - 0.1, dur=1.0, layer=40)
        PR.place(sk, PR.cow_helmet_fig(), hx - 6, top + 26, s=0.42, t0=th + 0.9, dur=0.7, layer=100)

        def dyn(u):
            outl = stand if u < tt - 0.6 else reach
            if u < tt:
                d = PR.dyn(PR.diadem_fig(), hx, top + 30, 0.36, 1, 0.0, 100)
            else:
                q = ss(min(1.0, (u - tt) / 0.8))
                d = PR.dyn(PR.diadem_fig(), hx + (rx - hx) * q, top + 30 + (ry - top - 30) * q, 0.36, 1, 0.0, 100)
            return outl + d
        S.cam = _cam([(0.0, (1.25, 990, 620)), (tt + 1.0, (1.3, 960, 600)), (th - 0.2, (1.25, 860, 600)),
                      (S.dur, (1.4, xi - 60, hy + 60))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True, slips=[dict(
            lines=['wrested the royal diadem from her head; but Hermes put', 'upon her a helmet like unto the head of a cow'],
            ref='Plutarch, Isis and Osiris 19', times=[tt, th + 0.4], size=50, quotes=True, y0=40)])
        _finish(S, hud, dyn)
    add(W_(51, 'Furious') - 0.25, d419, '419 the diadem taken; the cow-horn helmet', 5103)

    # ------------------------------------------------------------------ p52 s1 Set sues; the gods rule for Horus
    def d420(S):
        sk = S.sk
        sk.on(0); sk.at(-30)
        i0 = len(sk.items)
        sk.items.append(('s', seg((60, 900), (1860, 900)), 2.0, 0.9, 1, -30, 0.1))
        _pre(sk, i0)
        fl = _rect(0, 900, 1920, 1080)
        sk.items.append(('w', fl, tuple(SAND), 0.45, 0, -30, 0.1))
        _pre(sk, i0)
        E = CA.ennead(sk, 880, 900, s=0.6, face=-1, t0=-30, layer=20)
        tr = S.t(W_(52, 'the gods rule'))
        CA.place(sk, 'horus', 'stand', 560, 900, s=1.0, face=1, t0=-30, layer=60)
        sp = ch4_static(lambda k: CA.place(k, 'set', 'point', 330, 900, s=1.0, face=1, layer=70), 44)
        sd = ch4_static(lambda k: CA.place(k, 'set', 'look_down', 330, 900, s=1.0, face=1, layer=70), 44)
        S.cam = _cam([(0.0, (1.2, 1000, 680)), (S.dur, (1.28, 960, 700))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True, slips=[dict(lines=['Typhon formally accused Horus of being an illegitimate child'],
                                                   ref='Plutarch, Isis and Osiris 19', times=[0.4], size=52)])
        _finish(S, hud, lambda u: sp if u < tr else sd)
    add(T.ps(52) - 0.25, d420, '420 Set accuses Horus before the gods', 5201)

    # ------------------------------------------------------------------ p52 s2 what Plutarch left out
    def d421(S):
        sk = S.sk
        A = SE.set_desk_eg(sk, 'book', pre=True)
        gx, gy = A['gap']
        t1 = S.t(W_(52, 'leaving out'))
        t2 = S.t(W_(52, 'such as that'))
        t3 = S.t(W_(52, 'and the decapitation'))
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.2, gx, gy + 60))])
        S.night = 0.0
        hud = ch4_hud('PLU', key=True, slips=[dict(
            lines=['with the omission of the most infamous of the tales,', 'such as that about the dismemberment of Horus',
                   'and the decapitation of Isis.'],
            ref='Plutarch, Isis and Osiris 20', times=[t1, t2, t3], size=54, y0=40)])
        _finish(S, hud)
    add(W_(52, 'There Plutarch') - 0.25, d421, "421 HERO: Plutarch's page, what he left out", 5202)

    # ------------------------------------------------------------------ p52 s3 the roll begins to unroll
    def d422(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        tq = S.t(W_(52, 'An Egyptian scribe'))
        y0, y1 = 760, 1000
        roll = lambda u: ch4_roll_items(ss(min(1.0, max(0.0, (u - 0.3) / max(1.0, S.dur - 0.5)))), 300, y0, 1700, y1,
                                        L=60)
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.2, 1000, 760))])
        S.night = 0.0
        hud = ch4_hud(None)
        _finish(S, hud, roll)
    add(W_(52, 'An Egyptian scribe') - 0.25, d422, '422 the desk: a papyrus roll unrolls by itself', 5203)

    return out

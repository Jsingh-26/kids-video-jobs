"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER I "The King of the Black Land", voice parts p7-p17.

The two lands and the flood (p7), the four children of sky and earth paired off (p8), Osiris made king and what he
taught (p9, quote Q2 lettered over the field as it is read), his travels and Isis at home with Set in the shadows
(p10), who is speaking: Plutarch at the desk, Typhon and Hermes (p11), the long timeline from Unas to Plutarch to us
(p12), the Pyramid Texts chamber and the wall of mourners (p13), Set the desert god and Set at the prow of the sun
boat (p14), Plutarch's scissors and the page that empties (p15, quote card Q1), Herodotus at the night lake of Sais
(p16, quote card from Q26; Q27 is read over the night rites), and Set measuring the sleeping king, then the chest made (p17).

Every time is taken from the voice with TM.ps / TM.w / TM.we / sentence ends (never fixed seconds), so the chapter
follows the real narration. Names the voice may respell (Geb, Nut, Nephthys, Thoth, Typhon, Hermes, Sais ...) are
never used as timing keys.

Source tag (cards_eg.ink_tag) and the Greek key strip (while Plutarch tells) are drawn in SCREEN space (ch1_hud /
ch1_hud_dyn), so they stay still while the camera moves; the tag changes only on a cut.

Helpers made here (the kit lacks them; all prefixed ch1_): ch1_hud / ch1_hud_dyn (screen-fixed items),
ch1_frame_items (source tag + Greek key strip for a shot), ch1_dais (the throne steps without a set throne),
ch1_lyre (a small lyre mark), ch1_cord (the knotted measuring cord), ch1_scissors, ch1_chamber (the burial chamber
of Unas: star gable and dash columns, sunk relief), ch1_bolt (storm strokes), ch1_lamp_boat (a small boat with a
lamp on the night lake).
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, quad, bez, rot, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss, lerp
import cards as C
import cards_eg as CE
import sets as S0
import sets_eg as SE
import cast_eg as CG
import props_eg as PE
import wall as WL
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, LINENW, FIRE, EMBER,
                 SAND, SIENNA, LIMESTONE, OSIRISW, TERRA)

TAU = 2 * math.pi
HUD_L = 400          # layer of screen-fixed items


# ======================================================================= timing helpers
def ch1_sent_start(TM, k, n):
    """film time of the first word of sentence n (1-based) of part k"""
    if n <= 1:
        return TM.ps(k)
    a, b = TM.idx[k]
    c = 0
    for i in range(a, b):
        w = TM.W[i][0]
        if w[-1] in '.?!' or w.endswith('."') or w.endswith('?"'):
            c += 1
            if c == n - 1 and i + 1 < b:
                return TM.v(TM.W[i + 1][1])
    return TM.pe(k)


# ======================================================================= small helpers
def _cam_keys(keys):
    def cam(u):
        return env(u, keys)
    return cam


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def _move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            pay = dict(it[1]); pay['x'] += dx; pay['y'] += dy
            out.append(('t', pay) + tuple(it[2:]))
            continue
        out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def ch1_hud(fn, seed=3):
    """timed items drawn by fn(sk) in SCREEN coordinates for ch1_hud_dyn"""
    sk = Sketch(seed)
    sk.at(0.0)
    sk.on(HUD_L)
    fn(sk)
    return myth.soften_fades(sk.items)


def ch1_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u, mapped into the world for the camera at u (they stay put on the
    screen while the camera moves under them)"""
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


def ch1_frame_items(tag=None, key=False, night=False, extra=None):
    """screen items of a shot: the source tag (whole at the first frame), the Greek key strip along the bottom
    margin while Plutarch is the teller, and any extra screen lettering drawn by extra(sk)"""
    def fn(sk):
        if night and tag:
            sk.at(-50)
            sk.glow(ellpoly(300, 985, 260, 70), a=0.85, dur=0.01)
        elif tag:
            sk.at(-50)
            sk.wash(ellpoly(290, 990, 270, 64), ink2.HIC, a=0.32, dur=0.01)
        if key:
            sk.at(-50)
            i0 = len(sk.items)
            S0.meander(sk, 96, 1824, 1047, h=14, w=1.5, a=0.75)
            for i in range(i0, len(sk.items)):
                sk.items[i] = sk.items[i][:-2] + (-50.0, 0.0)
        if tag:
            CE.ink_tag(sk, tag, t0=0.0)
        if extra is not None:
            extra(sk)
    return ch1_hud(fn)


def _finish(S, tag=None, key=False, extra=None, dyn=None):
    """set S.dyn: the shot's own moving items plus the screen-fixed tag / key strip / lettering"""
    night = S.night if not callable(S.night) else S.night(0.0)
    H = ch1_frame_items(tag, key, night=night > 0.3, extra=extra)
    hd = ch1_hud_dyn(H, S.cam)
    if dyn is None:
        S.dyn = hd
    else:
        S.dyn = lambda u: list(dyn(u)) + hd(u)


def _place(sk, who, pose, x, y, s, face=1, t0=-50.0, dur=1.0, layer=20, **kw):
    return CG.place(sk, who, pose, x, y, s, face, t0=t0, dur=dur, layer=layer, **kw)


# ======================================================================= ch1 drawing helpers
def ch1_dais(sk, x0, x1, floor, steps=3, rise=26, inset=30):
    """the stepped throne dais (stone), drawn before the figure that sits on it; returns the top y"""
    for k in range(steps):
        st = _rect(x0 + k * inset, floor - (k + 1) * rise, x1, floor - k * rise)
        sk.occ(st)
        sk.add(np.vstack([(x0 + k * inset, floor - k * rise), (x0 + k * inset, floor - (k + 1) * rise),
                          (x1, floor - (k + 1) * rise)]), w=2.2)
        sk.wash(st, STONE, a=0.4)
    return floor - steps * rise


def ch1_lyre(sk, x, y, s=1.0, a=0.95):
    """a small lyre (y = its foot)"""
    P = lambda *pts: np.array([(x + px * s, y + py * s) for px, py in pts], float)
    sk.add(smooth(*P((-6, 0), (-22, -20), (-24, -50), (-14, -72), (-20, -86))), w=2.2, a=a, wob=0.2)
    sk.add(smooth(*P((6, 0), (22, -20), (24, -50), (14, -72), (20, -86))), w=2.2, a=a, wob=0.2)
    sk.add(seg(P((-17, -66))[0], P((17, -66))[0]), w=2.2, a=a, wob=0.1)
    sk.add(_closed_arc(x, y - 6 * s, 12 * s, 7 * s), w=1.8, a=a, wob=0.1)
    for dx in (-8, 0, 8):
        sk.add(seg(P((dx, -6))[0], P((dx * 1.2, -66))[0]), w=0.9, a=a * 0.8, wob=0.05, dur=0.05)


def _closed_arc(cx, cy, rx, ry):
    return arc(cx, cy, rx, ry, 0, 360, 24)


def ch1_cord(sk, P0, P1, t0, dur, sag=6.0, knots=9, a=0.95, w=2.0):
    """the knotted measuring cord, laid from P0 to P1 (inked from P0), knots at equal steps"""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    n = 40
    t = np.linspace(0, 1, n)[:, None]
    L = P0 + (P1 - P0) * t
    L[:, 1] += sag * np.sin(t[:, 0] * math.pi) + 1.4 * np.sin(t[:, 0] * 23)
    sk.items.append(('s', L, w, a, sk.layer, t0, dur))
    for i in range(1, knots):
        q = L[int(i * (n - 1) / knots)]
        sk.items.append(('k', ellpoly(q[0], q[1], 4.2, 3.4, 10), a, sk.layer, t0 + dur * i / knots, 0.12))
    return L


def ch1_scissors(sk, x, y, s=1.0, ang=0.0, a=1.0):
    """a pair of closed scissors lying on the page, (x, y) = the pivot"""
    def T(pts):
        P = np.array(pts, float) * s
        return rot(P, (0, 0), ang) + (x, y)
    blade1 = T([(0, 0), (60, -6), (130, -3), (180, 2), (130, 6), (60, 6), (0, 4)])
    blade2 = T([(0, 4), (60, 10), (130, 10), (176, 6), (130, 1), (60, -1), (0, 0)])
    for B in (blade1, blade2):
        sk.occ(B)
        sk.add(np.vstack([B, B[:1]]), w=2.0, a=a, wob=0.1)
        sk.wash(B, STONE, a=0.5)
    for cy, ry in ((-26, 20), (30, 20)):
        R = T(arc(-46, cy, 34, ry, 0, 360, 30))
        sk.add(R, w=3.2, a=a, wob=0.15)
        sk.add(np.vstack([T([(0, 2)]), T([(-18, cy * 0.5)])]), w=3.0, a=a, wob=0.1)
    sk.inkfill(T(arc(0, 2, 4, 4, 0, 360, 10)), a=a)


def ch1_bolt(sk, x, y, h, seed=1, w=2.4, a=0.9):
    rng = np.random.default_rng(seed)
    pts = [(x, y)]
    for k in range(5):
        px, py = pts[-1]
        pts.append((px + rng.uniform(-28, 28), py + h / 5))
    sk.add(np.array(pts, float), w=w, a=a, wob=0.1)


def ch1_chamber(sk, t0, dur, seed=7):
    """the burial chamber of Unas: a limestone wall of text columns (plain dashes: nothing written) under a gabled
    ceiling of five-pointed stars, the centre left clear for a figure. World y from -420 to 1080."""
    L = sk.layer
    WL.wall_slab(sk, (-60, -480, 1980, 1200), t0, dur * 0.2, seed=seed, joints=True)
    sk.on(L + 0.4)
    sk.at(t0 + dur * 0.15)
    G = np.array([(-80, 230), (960, -330), (2000, 230), (2000, -460), (-80, -460)], float)
    sk.wash(G, UMBERW, a=0.55, dur=0.6)
    sk.add(poly((-80, 230), (960, -330), (2000, 230)), w=3.0, a=0.95)
    sk.add(poly((-80, 252), (960, -306), (2000, 252)), w=1.6, a=0.7)
    rng = np.random.default_rng(seed)
    sk.at(t0 + dur * 0.25)
    for row in range(7):
        yy = -250 + row * 68
        half = (yy + 330) * 1040 / 560 - 70
        for k in range(max(0, int(half / 70))):
            for sgn in (-1, 1):
                xx = 960 + sgn * (40 + k * 70 + (35 if row % 2 else 0))
                if yy > -330 + abs(xx - 960) * 560 / 1040 + 40:
                    SE.egypt_star(sk, xx, yy + rng.uniform(-4, 4), r=11, a=0.75)
    sk.on(L)
    WL.text_columns(sk, 40, 290, 700, 905, 10, mode='dash', t0=t0 + dur * 0.35, dur=dur * 0.35, seed=seed)
    WL.text_columns(sk, 1220, 290, 1880, 905, 10, mode='dash', t0=t0 + dur * 0.5, dur=dur * 0.35, seed=seed + 1)
    sk.on(L + 0.5)
    sk.at(t0 + dur * 0.4)
    for yy in (918, 928):     # the dado: a plain band under the columns
        sk.add(seg((-60, yy), (1980, yy)), w=1.6, a=0.7, dur=0.4)
    sk.on(L)


def ch1_lamp_boat(sk, x, y, s=0.42, f=1, glow=True):
    """a little papyrus skiff with a lamp burning in it, on the night lake (y = its waterline)"""
    PE.skiff(sk, x, y, s, f, t0=-50, dur=0.01)
    lx, ly = x, y - 34 * s / 0.42
    sk.add(seg((lx, y - 8), (lx, ly)), w=2.0)
    sk.add(arc(lx, ly, 12, 6, 0, 180, 10), w=2.0)
    sk.wash(ellpoly(lx, ly - 8, 7, 11), OCHRE, a=0.9, dur=0.01)
    if glow:
        sk.glow(ellpoly(lx, ly, 70, 50), a=0.9, dur=0.01)


# ======================================================================= p7: the two lands
LANDS_SEED = 701


def _lands(sk, pre, t0=0.0, dur=None, variant='day'):
    return SE.set_lands(sk, variant, t0=t0, pre=pre, layer=0, dur=dur, seed=LANDS_SEED)


def _lbl(sk, txt, x, y, t, size=46, sub=None):
    sk.on(60)
    sk.at(t)
    C._mlabel(sk, txt, x, y, size=size, caps=True, anchor='mm', a=0.95)
    if sub:
        C._text(sk, sub, x, y + size * 1.1, size=max(36, size * 0.75), font='serif_i', a=0.9)


def d101_black_land(TM):
    """p7 sentences 1-2: the valley inks; close on the river and the left field; the flood comes up over the black
    field and draws back, leaving the mud; BLACK LAND is named"""
    def draw(S):
        sk = S.sk
        A = _lands(sk, False, t0=-1.2, dur=5.0)
        g = A['ground']
        x0f, x1f = A['field_l']
        xr0, xr1, yr = A['river']
        gy = g((x0f + x1f) / 2)
        t_bl = S.t(TM.w(7, 'the black land'))
        t_fl = S.t(TM.w(7, 'yearly flood'))
        t_lb = S.t(TM.we(7, 'leaves behind,'))
        t_gr = S.t(TM.w(7, 'everything grows.'))
        _lbl(sk, 'black land', 700, gy - 250, t_bl)
        # the flood: an olive-grey sheet rising over the field and drawing back (no blue: not the god's flood)
        X0, X1 = x0f - 20, xr1 + 20

        def flood(u):
            k = env(u, [(t_fl - 0.6, 0.0), (t_fl + 1.4, 1.0), (t_lb + 0.3, 1.0), (t_lb + 2.6, 0.0)])
            if k <= 0.01:
                return []
            top = gy - 6 - 30 * k
            band = np.array([(X0, gy + 8), (X0, top), (X1, top), (X1, gy + 8)], float)
            out = [('w', band, tuple(OLIVE), 0.55 * k, 40)]
            for j in range(3):
                xx = X0 + 40 + ((u * 30 + j * 230) % (X1 - X0 - 120))
                out.append(('s', ink2.wave(xx, xx + 90, top + 9 + j * 5, 2.5, 60, u * 2), 1.4, 0.6 * k, 41))
            return out
        # where everything grows: a row of new shoots on the black field after the water goes
        sk.on(30)
        rng = np.random.default_rng(3)
        for i, x in enumerate(np.linspace(x0f + 30, x1f - 30, 14)):
            h = rng.uniform(18, 30)
            sk.items.append(('s', smooth((x, gy), (x + 2, gy - h * 0.6), (x + 6, gy - h)), 1.6, 0.85, 30,
                             t_gr + 0.06 * i, 0.3))
            sk.items.append(('s', smooth((x, gy - h * 0.4), (x - 8, gy - h * 0.7)), 1.2, 0.8, 30,
                             t_gr + 0.06 * i + 0.15, 0.2))
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.5, 760, 625)), (t_fl, (1.45, 720, 625)), (S.dur, (1.36, 650, 625))])
        _finish(S, dyn=flood)
    return draw


def d102_red_land(TM):
    """p7 sentences 3-4: the camera crosses the river to the desert edge (RED LAND), then pulls back to the whole
    valley: who owns which"""
    def draw(S):
        sk = S.sk
        A = _lands(sk, True)
        g = A['ground']
        x0f, x1f = A['field_l']
        dx, dy = A['desert_r']
        gy = g((x0f + x1f) / 2)
        _lbl(sk, 'black land', 700, gy - 250, -50)
        t_rl = S.t(TM.w(7, 'the red land'))
        t_wh = S.t(ch1_sent_start(TM, 7, 4))
        _lbl(sk, 'red land', 1640, dy - 150, t_rl)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.3, 1000, 625)), (t_rl + 0.3, (1.4, 1200, 500)), (t_wh, (1.3, 1180, 520)),
                           (S.dur, (1.0, 960, 540))])
        _finish(S)
    return draw


# ======================================================================= p8: the family
def d103_tree(TM):
    """p8 sentence 1: sky and earth and their four children, inked as named; the pairs bracketed at 'pair off'"""
    def draw(S):
        sk = S.sk
        sk.on(10)
        t_nut = S.t(TM.w(8, 'sky goddess'))
        t_geb = S.t(TM.w(8, 'earth god'))
        t_four = S.t(TM.w(8, 'four children,'))
        t_ext = S.t(TM.w(8, 'extra days'))
        t_pair = S.t(TM.w(8, 'pair off.'))
        sz = 56
        sk.at(t_nut)
        C.label(sk, 'Nut', 1020, 250, size=sz, anchor='lm')
        sk.at(t_geb)
        C.label(sk, 'Geb', 900, 250, size=sz, anchor='rm')
        C._text(sk, '+', 960, 247, size=50)
        yb = 400
        sk.at(t_four)
        sk.add(seg((960, 292), (960, yb)), w=1.9, dur=0.25)
        sk.add(seg((440, yb), (1480, yb)), w=1.9, dur=0.4)
        pos = {'osiris': 440, 'isis': 800, 'set': 1140, 'nephthys': 1480}
        for i, (k, x) in enumerate(pos.items()):
            sk.at(t_four + 0.5 + 0.3 * i)
            sk.add(seg((x, yb), (x, 476)), w=1.9, dur=0.12)
            C.label(sk, k, x, 520, size=sz)
        sk.at(t_ext)
        C._text(sk, 'born on the extra days at the end of the year', 960, 650, size=44, font='serif_i', a=0.9)
        sk.at(t_pair)
        yj = 600
        for xa, xb in ((440, 800), (1140, 1480)):
            sk.add(poly((xa, 566), (xa, yj), (xb, yj), (xb, 566)), w=1.9, dur=0.3)
        sk.at(t_pair + 0.4)
        # the note moves aside: the brackets meet the '+' signs (the note sits below at 650: keep it clear)
        C._text(sk, '+', 620, yj - 26, size=44)
        C._text(sk, '+', 1310, yj - 26, size=44)
        S.night = 0.0
        S.cam = drift(1.0, (960, 470), 1.06, (960, 480), S.dur)
        _finish(S, tag='PLU', key=True)
    return draw


HALL_SEED = 801
FLOOR = 880.0


def _hall(sk, pre, t0=0.0, dur=None):
    return SE.set_palace(sk, 'hall', t0=t0, pre=pre, layer=0, dur=dur, seed=HALL_SEED)


DAIS = (1240, 1780)       # the throne dais (x0, x1) in the day hall
THRONE_X = 1520


def _dais(sk, pre=True, t0=0.0, dur=0.6):
    sk.on(8)
    i0 = len(sk.items)
    sk.at(t0)
    top = ch1_dais(sk, DAIS[0], DAIS[1], FLOOR)
    if pre:
        myth.predrawn(sk, i0)
    else:
        C._fit(sk, i0, t0, dur, stretch=False)
    return top


def d104_four(TM):
    """p8 sentences 2-3: the four on one baseline in the hall, each inked on their cue: the eldest and his sister
    turn to each other, the brother and the youngest likewise"""
    def draw(S):
        sk = S.sk
        _hall(sk, False, t0=-1.2, dur=2.2)
        t_o = S.t(TM.w(8, 'the eldest,'))
        t_i = S.t(TM.w(8, 'his sister'))
        t_s = S.t(TM.w(8, 'Their brother'))
        t_n = S.t(TM.w(8, 'the youngest,'))
        s = 1.32
        _place(sk, 'osiris', 'stand', 480, FLOOR, s, 1, t0=max(1.0, t_o - 0.3), dur=1.0, layer=20)
        _place(sk, 'isis', 'stand', 760, FLOOR, s, -1, t0=t_i - 0.2, dur=1.0, layer=32)
        _place(sk, 'set', 'stand', 1170, FLOOR, s, 1, t0=t_s - 0.2, dur=1.0, layer=44)
        _place(sk, 'nephthys', 'stand', 1440, FLOOR, s, -1, t0=t_n - 0.2, dur=1.0, layer=56)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.3, 650, 600)), (t_i + 0.6, (1.28, 680, 600)), (t_s + 0.4, (1.04, 960, 560)),
                           (S.dur, (1.1, 960, 580))])
        _finish(S, tag='PLU', key=True)
    return draw


# ======================================================================= p9: the king and what he taught
def d105_king(TM):
    """p9 to the colon: the hall again, Osiris on his throne on the dais, crook and flail; the camera closes in while
    the narrator names the translator"""
    def draw(S):
        sk = S.sk
        _hall(sk, True)
        _dais(sk, pre=True)
        top = FLOOR - 3 * 26
        t_k = S.t(TM.w(9, 'becomes king,'))
        _place(sk, 'osiris', 'enthroned', THRONE_X, top, 1.35, -1, t0=max(0.2, t_k - 0.5), dur=1.4, layer=20)
        t_b = S.t(TM.w(9, 'translation,')) - 0.5
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_k + 1.0, (1.05, 1060, 540)), (t_b, (1.3, 1240, 560)),
                           (S.dur, (1.42, 1300, 540))])
        _finish(S, tag='PLU', key=True)
    return draw


def d106_teach(TM):
    """p9 the quotation [Q2]: Osiris teaching on the black field; the quote is lettered over the sky clause by
    clause as the narrator reads it, and a mark inks beside the people for each clause (a sheaf, a tablet, an
    incense bowl)"""
    def draw(S):
        sk = S.sk
        A = _lands(sk, True)
        g = A['ground']
        x0f, x1f = A['field_l']
        t1 = S.t(TM.w(9, 'this he did'))
        t_fr = S.t(TM.w(9, 'the fruits'))
        t2 = S.t(TM.w(9, 'by giving'))
        t_lw = S.t(TM.w(9, 'them laws,'))
        t3 = S.t(TM.w(9, 'and by teaching'))
        t_hg = S.t(TM.w(9, 'honour the'))
        s = 0.62
        xo = x0f + 95
        _place(sk, 'osiris', 'teach', xo, g(xo), s, 1, t0=-50, layer=40)
        xm = [x0f + 240, x0f + 300, x0f + 360]
        _place(sk, 'man', 'stand', xm[0], g(xm[0]), s * 0.95, -1, layer=52, variant=1)
        _place(sk, 'man', 'bow', xm[1], g(xm[1]), s * 0.95, -1, layer=64, variant=2)
        _place(sk, 'maid', 'stand', xm[2], g(xm[2]), s * 0.95, -1, layer=76)
        # the three marks, each as its clause is read
        sk.on(90)
        gy = g(xm[1])
        # a sheaf
        sk.at(t_fr)
        bx, by = x0f + 405, g(x0f + 405) - 2
        for j in range(7):
            ang = (j - 3) * 0.11
            sk.add(np.array([(bx, by), (bx + math.sin(ang) * 70, by - math.cos(ang) * 70)]), w=1.6, dur=0.06)
            sk.add(ell(bx + math.sin(ang) * 74, by - math.cos(ang) * 76, 3.5, 8), w=1.2, dur=0.04)
        sk.add(seg((bx - 8, by - 26), (bx + 8, by - 26)), w=2.4, dur=0.1)
        # a tablet (a stela with empty ruled lines: nothing written)
        sk.at(t_lw)
        tx, ty = x0f + 22, g(x0f + 22)
        T = np.vstack([seg((tx - 26, ty), (tx - 26, ty - 70)), arc(tx, ty - 70, 26, 22, 180, 360, 12),
                       seg((tx + 26, ty - 70), (tx + 26, ty))])
        sk.occ(np.vstack([T, [(tx - 26, ty)]]))
        sk.add(np.vstack([T, [(tx - 26, ty)]]), w=2.0, dur=0.3)
        sk.wash(np.vstack([T, [(tx - 26, ty)]]), STONE, a=0.5, dur=0.3)
        for yy in (ty - 60, ty - 46, ty - 32, ty - 18):
            sk.add(seg((tx - 16, yy), (tx + 16, yy)), w=1.0, a=0.6, dur=0.05)
        # an incense bowl on a stand, smoke rising
        sk.at(t_hg)
        ix, iy = xo + 82, g(xo + 82)
        sk.add(seg((ix, iy), (ix, iy - 46)), w=2.0, dur=0.15)
        sk.add(seg((ix - 12, iy), (ix + 12, iy)), w=2.0, dur=0.08)
        B = np.vstack([arc(ix, iy - 50, 20, 10, 0, 180, 12)])
        sk.add(np.vstack([[(ix - 20, iy - 50)], B[::-1], [(ix + 20, iy - 50)]]), w=2.0, dur=0.2)
        sk.wash(ellpoly(ix, iy - 46, 20, 6), OCHRE, a=0.6, dur=0.3)
        sk.add(smooth((ix, iy - 56), (ix - 8, iy - 80), (ix + 6, iy - 104), (ix - 4, iy - 130)), w=1.2, a=0.6,
               dur=0.6)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.75, x0f + 205, 470)), (S.dur, (1.82, x0f + 205, 475))])
        lines = ['\u201cThis he did by showing them the fruits of cultivation,',
                 'by giving them laws,', 'and by teaching them to honour the gods.\u201d']
        times = [t1, t2, t3]

        def extra(hk):
            for l, y, tq in zip(lines, (152, 217, 282), times):
                hk.at(tq)
                C._text(hk, l + '\u2002', 960, y, size=58, font='serif_i', dur=0.6)
            hk.at(t1 + 0.3)
            C._text(hk, 'Plutarch, Isis and Osiris 13, ' + CE.TR_PLU + '\u2002', 150, 345, size=38, font='serif_i',
                    anchor='lm', a=0.95)
        _finish(S, tag='PLU', key=True, extra=extra)
    return draw


# ======================================================================= p10: travels; Isis at home
def d107_travels(TM):
    """p10 sentences 1-2: the eastern Mediterranean; a dotted ink road leaves Egypt both ways; at each stop a small
    lyre (song and music, not arms)"""
    def draw(S):
        sk = S.sk
        sk.on(10)
        M = CE.map_card(sk, 'emed', t0=-1.0, dur=2.6, labels=('egypt', 'med', 'cyprus'), border=False, seed=5)
        pr = M['proj']
        t_go = S.t(TM.w(10, 'sets out'))
        t_ar = S.t(TM.w(10, 'without an'))
        t_ta = S.t(TM.w(10, 'persuasive talk,'))
        t_mu = S.t(TM.w(10, 'with music.'))
        routes = [[(31.6, 30.9), (33.0, 31.2), (34.4, 31.9), (35.3, 33.0), (36.6, 33.9), (37.6, 35.0)],
                  [(30.6, 30.8), (29.0, 30.95), (27.2, 31.3), (25.6, 31.4), (24.2, 31.9)],
                  [(32.6, 31.3), (32.8, 32.4), (32.7, 33.6)]]
        sk.on(20)
        dur_r = max(2.0, t_ta - t_go)
        stops = []
        for j, R in enumerate(routes):
            P = smooth(*pr.P(R))
            d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
            n = int(d[-1] / 19)
            for i in range(n):
                a_, b_ = i * 19, i * 19 + 11
                Q = np.stack([np.interp(np.linspace(a_, b_, 4), d, P[:, 0]), np.interp(np.linspace(a_, b_, 4), d, P[:, 1])], 1)
                sk.items.append(('s', Q, 3.0, 0.9, 20, t_go + j * 0.5 + dur_r * i / n, 0.08))
            stops.append(P[-1])
        # lyres at the far ends of the roads and at one stop on the way, as talk, song and music are named
        sk.on(30)
        mid = smooth(*pr.P(routes[0]))[len(smooth(*pr.P(routes[0]))) // 2]
        for (x, y), tq in zip([mid, stops[1], stops[2], stops[0]], [t_ta, t_ta + 1.0, t_mu - 0.6, t_mu]):
            sk.at(tq)
            sk.occ(ellpoly(x, y - 40, 34, 52))
            ch1_lyre(sk, x, y - 4, s=0.9)
        S.night = 0.0
        S.cam = drift(1.0, (960, 560), 1.06, (1000, 590), S.dur)
        _finish(S, tag='PLU', key=True)
    return draw


def d108_isis_rules(TM):
    """p10 sentence 3: the hall again: Isis seated on the dais in the king's place; at the far end Set stands by a
    column in its shadow, watching, and does nothing"""
    def draw(S):
        sk = S.sk
        _hall(sk, True)
        _dais(sk, pre=True)
        top = FLOOR - 3 * 26
        t_i = S.t(TM.w(10, 'rules in'))
        t_b = S.t(TM.w(10, 'her brother'))
        _place(sk, 'isis', 'seated', THRONE_X, top, 1.35, -1, t0=0.0, dur=1.0, layer=20)
        _place(sk, 'set', 'stand', 500, FLOOR, 1.3, 1, t0=t_b - 0.6, dur=1.0, layer=30)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.22, 1170, 560)), (t_b - 1.2, (1.24, 1170, 560)), (t_b + 0.8, (1.32, 700, 560)),
                           (S.dur, (1.36, 660, 560))])
        _finish(S, tag='PLU', key=True)
    return draw


# ======================================================================= p11: who is speaking
def d109_plutarch(TM):
    """p11 sentences 1-2: the desk (the film's own voice, no tag): the inset of Delphi; Plutarch's bust on the desk
    as he is named; a caption: priest at Delphi, writing to Clea"""
    def draw(S):
        sk = S.sk
        A = SE.set_desk_eg(sk, 'delphi', t0=-0.6, dur=4.5, layer=0, seed=1101)
        t_p = S.t(TM.w(11, 'It is'))
        t_wr = S.t(TM.w(11, 'writing around'))
        _place(sk, 'plutarch', 'bust', 190, 960, 0.56, 1, t0=t_p + 0.1, dur=1.3, layer=30)
        sk.on(40)
        sk.at(t_p + 0.9)
        C.label(sk, 'Plutarch', 180, 540, size=42)
        sk.at(t_wr)
        C._text(sk, 'c. 100 CE', 180, 590, size=40, font='serif_i', a=0.95)
        x0, y0, x1, y1 = A['insets']['delphi']
        t_d = S.t(TM.w(11, 'priest at'))
        sk.at(t_d + 0.4)
        C._mlabel(sk, 'Delphi', x0 + 140, y1 - 60, size=46, caps=True, anchor='mm', a=0.95)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_p, (1.02, 930, 545)), (S.dur, (1.1, 820, 560))])
        _finish(S)
    return draw


def d110_names(TM):
    """p11 sentence 3: close on the open Loeb volume: two words underlined, and in the margin what they mean"""
    def draw(S):
        sk = S.sk
        A = SE.set_desk_eg(sk, 'book', t0=-50, pre=True, layer=0, seed=1102)
        (lx0, ly0, lx1, ly1), (rx0, ry0, rx1, ry1) = A['pages']
        t_ty = S.t(TM.we(11, "monster's name,"))
        t_he = S.t(TM.pe(11)) - 0.9
        sk.on(20)
        y1, y2 = 433, 655
        for (yy, xa, xb), tq, lab in (((y1, rx0 + 40, rx0 + 150), t_ty - 0.5, 'Typhon = Set'),
                                       ((y2, rx0 + 120, rx0 + 230), t_he, 'Hermes = Thoth')):
            sk.at(tq)
            sk.add(seg((xa, yy), (xb, yy + 2)), w=3.0, dur=0.3, wob=0.3)
            sk.add(smooth((xb + 8, yy - 6), ((xb + rx1) / 2 + 40, yy - 30), (rx1 + 80, yy - 10)), w=1.4, a=0.8,
                   dur=0.25)
            C.label(sk, lab, rx1 + 95, yy - 10, size=46, anchor='lm')
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.3, 1330, 470)), (t_ty + 0.6, (1.32, 1340, 450)), (t_he - 0.3, (1.3, 1340, 640)),
                           (S.dur, (1.28, 1330, 620))])
        _finish(S)
    return draw


# ======================================================================= p12: the distance
TLY = 560


def _tlx(year):
    return CE.TL_X(year)


def d111_distance(TM):
    """p12: the history line: Plutarch's mark, then the camera travels back to the Pyramid Texts (a small pyramid
    beside the mark), then pulls back to the whole line: two brackets, Unas to Plutarch, Plutarch to us"""
    def draw(S):
        sk = S.sk
        sk.on(10)
        X0, X1 = 160, _tlx(2026) + 260
        sk.items.append(('s', sk.wobble(seg((X0, TLY), (X1, TLY)), 0.3), 5.0, 1.0, 10, -50.0, 0.0))
        xe = _tlx(0)
        sk.items.append(('s', seg((xe, TLY - 26), (xe, TLY + 26)), 1.6, 0.8, 10, -50.0, 0.0))
        sk.at(-50)
        C._text(sk, 'BCE', xe - 24, TLY + 76, size=66, font='serif_i', anchor='rm', a=0.8)
        C._text(sk, 'CE', xe + 24, TLY + 76, size=66, font='serif_i', anchor='lm', a=0.8)
        t_old = S.t(TM.w(12, 'The oldest'))
        t_pt = S.t(TM.w(12, 'about twenty-three'))
        t_fr = S.t(ch1_sent_start(TM, 12, 3))
        t_us = S.t(TM.w(12, 'further than'))

        def mark(x, name, date, tq, up=True, size=124):
            sk.at(tq)
            sk.add(seg((x, TLY - 30), (x, TLY + 30)), w=5.0, dur=0.1)
            C._dot(sk, x, TLY, r=11, ring=False)
            yy = TLY - 250 if up else TLY + 150
            sk.add(seg((x, TLY - 30 if up else TLY + 30), (x, yy + (60 if up else -60))), w=1.4, a=0.7, dur=0.15)
            C._text(sk, name, x, yy - 24, size=size, dur=0.3)
            if date:
                C._text(sk, date, x, yy + size * 0.95, size=int(size * 0.72), font='serif_i', a=0.9)
        mark(_tlx(100), 'Plutarch', 'c. 100 CE', 0.3)
        mark(_tlx(-2350), 'Pyramid Texts', 'c. 2350 BCE', t_pt - 0.3)
        # a small pyramid under the oldest mark
        sk.on(12)
        px = _tlx(-2350)
        sk.at(t_pt - 1.0)
        Pyr = np.array([(px - 160, TLY + 300), (px, TLY + 90), (px + 160, TLY + 300)], float)
        sk.occ(np.vstack([Pyr, Pyr[:1]]))
        sk.add(np.vstack([Pyr, Pyr[:1]]), w=2.4, dur=0.5)
        sk.wash(Pyr, SAND, a=0.6, dur=0.5)
        sk.add(seg((px, TLY + 90), (px + 44, TLY + 300)), w=1.6, a=0.6, dur=0.2)
        sk.on(10)
        C._text(sk, 'Unas, Saqqara', px, TLY + 380, size=84, font='serif_i', a=0.9)
        mark(_tlx(2026), 'today', '', t_us + 0.2)
        # brackets below the line
        sk.on(14)
        for xa, xb, txt, tq in ((_tlx(-2350) + 200, _tlx(100) - 20, 'some 24 centuries', t_fr + 0.4),
                                (_tlx(100) + 20, _tlx(2026) - 20, 'some 19 centuries', t_us + 0.6)):
            yb = TLY + 330
            sk.at(tq)
            sk.add(poly((xa, yb - 70), (xa, yb), (xb, yb), (xb, yb - 70)), w=5.0, dur=0.6)
            C._text(sk, txt, (xa + xb) / 2, yb + 150, size=190, font='serif_i', dur=0.5)
        S.night = 0.0
        zo = 1920 / (X1 - X0 + 1000)
        S.cam = _cam_keys([(0.0, (0.62, _tlx(100), 600)), (t_old, (0.62, _tlx(100) - 100, 600)),
                           (t_pt + 0.4, (0.62, _tlx(-2350) + 900, 620)), (t_fr, (0.55, _tlx(-1100), 650)),
                           (t_us + 0.2, (zo, (X0 + X1) / 2 - 120, 680)), (S.dur, (zo * 1.02, (X0 + X1) / 2 - 120, 680))])
        _finish(S)
    return draw


# ======================================================================= p13: the Pyramid Texts
def d112_chamber(TM):
    """p13 sentences 1-2: inside the burial chamber: columns of spells (plain dashes: nothing false written); the
    camera tilts up to the star ceiling on 'to the sky', and back down as the dead king is cut, crowned as Osiris"""
    def draw(S):
        sk = S.sk
        sk.on(0)
        ch1_chamber(sk, -1.6, 3.4)
        t_sky = S.t(TM.w(13, 'to the sky,'))
        t_os = S.t(TM.w(13, 'spoken to'))
        sk.on(6)
        M = WL.mummy(960, 912, 620, face=1, crown='atef', plinth=True)
        WL.sink(sk, M, t0=t_os - 0.5, dur=1.8)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.25, 760, 700)), (t_sky - 1.2, (1.15, 860, 560)), (t_sky + 0.8, (1.0, 960, 120)),
                           (t_os - 0.4, (1.0, 960, 300)), (t_os + 1.5, (1.0, 960, 540)), (S.dur, (1.06, 960, 560))])
        _finish(S, tag='PT')
    return draw


def d113_mourning(TM):
    """p13 sentence 3: a wall of the mourning (two kites over the bier): the murder is never carved"""
    def draw(S):
        sk = S.sk
        sk.on(0)
        WL.wall(sk, 'kites', t0=-1.4, dur=3.6, seed=13)
        S.night = 0.0
        S.cam = drift(1.0, (960, 540), 1.16, (960, 650), S.dur)
        _finish(S, tag='PT')
    return draw


# ======================================================================= p14: Set
def d114_set_desert(TM):
    """p14 to 'the desert,': Set stands in his desert; storm strokes break over the cliff on 'storms'"""
    def draw(S):
        sk = S.sk
        A = SE.set_desert(sk, 'dunes', t0=-1.2, dur=3.0, layer=0, seed=1401)
        g = A['ground']
        t_v = S.t(TM.w(14, 'Set is'))
        t_st = S.t(TM.w(14, 'of storms,'))
        xs = 980
        _place(sk, 'set', 'stand', xs, g(xs), 1.55, 1, t0=max(0.3, t_v - 0.6), dur=1.2, layer=30)
        sk.on(12)
        sk.at(t_st)
        for j, (bx, by) in enumerate(((1300, 260), (1580, 300), (1450, 220))):
            sk.at(t_st + 0.25 * j)
            sk.wash(ellpoly(bx + 40, by, 170, 44), UMBERW, a=0.55, dur=0.4)
            ch1_bolt(sk, bx, by + 30, 260, seed=j + 2)

        def flick(u):
            out = []
            if u > t_st + 0.6 and int(u * 3.1) % 5 == 0:
                out.append(('s', np.array([(1540, 340), (1520, 400), (1550, 440), (1525, 520)], float), 2.6, 0.9, 13))
            return out
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.1, 960, 520)), (t_st, (1.2, 1060, 500)), (S.dur, (1.3, 1100, 520))])
        _finish(S, dyn=flick)
    return draw


def d115_prow(TM):
    """p14 from 'and every night': the sun god's boat on the night sky; Set at the prow spears the serpent line;
    'Pharaohs were named after him': a caption names Seti I"""
    def draw(S):
        sk = S.sk
        A = SE.set_skyboat(sk, 'stars', t0=-50, pre=True, layer=0, width=2400, x0=-240, seed=1402)
        bx, by = A['boat']
        sk.on(20)
        B = PE.sun_boat(sk, bx - 60, by, 1.15, 1, t0=-50, dur=0.01, layer=20)
        t_sp = S.t(TM.w(14, 'and spears'))
        t_ph = S.t(TM.w(14, 'Pharaohs were'))
        px, py = B['prow'][0], B['deck'][1]   # Astra fix (Dec 23): his feet on the deck, not above it
        _place(sk, 'set', 'spear', px - 40, py, 1.0, 1, t0=0.25, dur=1.2, layer=40)
        sk.on(30)
        sk.at(0.0)
        sk.at(-50)
        sk.glow(ellpoly(bx - 60, by - 120, 760, 360), a=0.48, dur=0.01)
        tw = A['dyn'].get('twinkle')

        def strike(u):
            out = list(tw(u)) if tw else []
            k = env(u, [(t_sp - 0.2, 0.0), (t_sp + 0.3, 1.0), (t_sp + 1.6, 0.0)])
            if k > 0.02:
                tx, ty = B['spear_tip']
                out.append(('w', ellpoly(tx, ty, 60 * k + 20, 30 * k + 10), GLOW, 0.8 * k, 31))
            return out
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.08, 900, 600)), (t_sp, (1.2, 1080, 620)), (S.dur, (1.12, 1000, 590))])

        def extra(hk):
            hk.at(t_ph)
            C.caption(hk, 'Seti I: \u2018man of Set\u2019', x=110, y=985, size=46, lift=0.9)
        _finish(S, dyn=strike, extra=extra)
    return draw


# ======================================================================= p15: Plutarch cuts
BOOK_SEED = 1501


def _book(sk, pre):
    return SE.set_desk_eg(sk, 'book', t0=-1.0 if not pre else -50, pre=pre, layer=0, dur=None if pre else 2.4,
                          seed=BOOK_SEED)


def _scissors(sk, t0):
    sk.on(30)
    sk.at(t0)
    i0 = len(sk.items)
    ch1_scissors(sk, 1150, 700, s=1.25, ang=-0.42)
    C._fit(sk, i0, t0, 0.9, stretch=False)


# the strike-through rows on the right page (fractions of the page height: the same text rows that p15 empties)
QUILL_ROWS = (0.23, 0.34, 0.45)
QUILL_ANG = -1.05          # the feather runs up and to the right of the nib


def ch1_quill_items(x, y, s=0.62, ang=QUILL_ANG):
    """a goose quill (sets.set_desk_quill) as finished items with its nib at (x, y); for S.dyn"""
    sk = Sketch(116)
    sk.on(30)
    sk.at(-50)
    S0.set_desk_quill(sk, 0.0, 0.0, s=s, ang=ang)
    out = []
    for it in at_time(sk.items, 1e9):
        out.append((it[0], np.asarray(it[1], float) + (x, y)) + tuple(it[2:]))
    return out


def ch1_quill_strikes(A, t0, per=0.55, gap=0.3):
    """the nib's path: short strike-through lines across three rows of the right-hand page.
    Returns ([(x0, x1, y, t_start, t_end)], rest point)"""
    (rx0, ry0, rx1, ry1) = A['pages'][1]
    rng = np.random.default_rng(116)
    out = []
    t = t0
    for k, f in enumerate(QUILL_ROWS):
        y = ry0 + f * (ry1 - ry0) + rng.uniform(-2, 2)
        x0 = rx0 + 14 + rng.uniform(0, 20)
        x1 = rx0 + (rx1 - rx0) * (0.62 + 0.12 * (k % 2))
        out.append((x0, x1, y, t, t + per))
        t += per + gap
    return out


def _strike_items(sk, strikes, L=15, pre=False):
    for (x0, x1, y, ta, tb) in strikes:
        P = np.array([(x0, y + 1.5), ((x0 + x1) / 2, y - 1.0), (x1, y + 0.5)])
        P = smooth(*[tuple(q) for q in P])
        sk.items.append(('s', P, 2.6, 0.92, L, -50 if pre else ta, 0.1 if pre else (tb - ta)))


def d116_scissors(TM):
    """p15 to 'He begins:': the open book; a quill draws short strike-through lines across a few lines of the right
    hand page as 'is cutting' is said (quieter than the scissors of build 2)"""
    def draw(S):
        sk = S.sk
        A = _book(sk, False)
        t_c = S.t(TM.w(15, 'is cutting,'))
        t_on = max(1.0, t_c - 1.0)                  # the quill comes in once the book has inked
        strikes = ch1_quill_strikes(A, max(t_on + 0.45, t_c - 0.2))
        _strike_items(sk, strikes)
        x_in, y_in = strikes[0][0] - 30, strikes[0][2] - 40

        def nib(u):
            if u < strikes[0][3]:
                k = ss(min(1.0, max(0.0, (u - t_on) / 0.45)))
                return x_in + 10 * (1 - k), y_in + 40 * k - 30 * (1 - k)
            for i, (x0, x1, y, ta, tb) in enumerate(strikes):
                if u <= tb:
                    if u < ta:      # lifted, travelling back to the next row's start
                        pa = strikes[i - 1]
                        k = ss((u - pa[4]) / max(0.01, ta - pa[4]))
                        return pa[1] + (x0 - pa[1]) * k, pa[2] + (y - pa[2]) * k - 14 * math.sin(math.pi * k)
                    k = (u - ta) / max(0.01, tb - ta)
                    return x0 + (x1 - x0) * k, y
            x1, y = strikes[-1][1], strikes[-1][2]
            k = ss(min(1.0, (u - strikes[-1][4]) / 0.5))
            return x1 + 30 * k, y - 26 * k

        def quill(u):
            if u < t_on:
                return []
            a = min(1.0, (u - t_on) / 0.3)
            x, y = nib(u)
            items = ch1_quill_items(x, y)
            if a < 1.0:
                items = [(it[0], it[1]) + ((it[2] * a,) + tuple(it[3:]) if it[0] == 'f' else
                                           (it[2], it[3] * a) + tuple(it[4:])) for it in items]
            return items
        S.night = 0.0
        (rx0, ry0, rx1, ry1) = A['pages'][1]
        S.cam = drift(1.05, (960, 560), 1.2, ((rx0 + rx1) / 2 - 60, ry0 + 0.36 * (ry1 - ry0)), S.dur)
        _finish(S, tag='PLU', key=True, dyn=quill)
    return draw


def d117_q1(TM):
    """p15 [Q1] quote card (the film's own card: no tag)"""
    def draw(S):
        sk = S.sk
        CE.quote_from_key(sk, 'Q1', t0=0.0, dur=min(3.6, S.dur * 0.8))
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        _finish(S)
    return draw


def d118_emptying(TM):
    """p15 sentences 3-4: back on the page with the quill: lines go blank as he drops what he thinks useless,
    then a great deal more"""
    def draw(S):
        sk = S.sk
        A = _book(sk, True)
        # the quill of shot 116 at rest on the page, its strike-throughs already there (the rows then go blank)
        strikes = ch1_quill_strikes(A, 0.0)
        _strike_items(sk, strikes, pre=True)
        sk.on(30)
        x1q, yq = strikes[-1][1] + 30, strikes[-1][2] - 26
        for it in ch1_quill_items(x1q, yq):
            sk.items.append(tuple(it) + (-50.0, 0.01))
        (lx0, ly0, lx1, ly1), (rx0, ry0, rx1, ry1) = A['pages']
        t_d = S.t(TM.w(15, 'has dropped'))
        t_m = S.t(TM.w(15, 'a good deal'))
        rng = np.random.default_rng(15)
        sk.on(20)
        first = [(rx0, ry0 + 0.30 * (ry1 - ry0)), (lx0, ly0 + 0.62 * (ly1 - ly0)), (rx0, ry0 + 0.74 * (ry1 - ry0))]
        more = []
        for (x0, y0, x1, y1) in ((lx0, ly0, lx1, ly1), (rx0, ry0, rx1, ry1)):
            for k in range(7):
                more.append((x0, y0 + (0.12 + 0.11 * k) * (y1 - y0) + rng.uniform(-6, 6)))
        for i, (x, y) in enumerate(first):
            sk.at(t_d + 0.35 * i)
            sk.occ(_rect(x + 4, y - 24, x + (rx1 - rx0) - 4, y + 24), dur=0.35)
        for i, (x, y) in enumerate(more):
            sk.at(t_m + 0.12 * i)
            sk.occ(_rect(x + 4, y - 20, x + (rx1 - rx0) - 4, y + 20), dur=0.3)
        sk.on(21)
        for i, (x, y) in enumerate(first + more):
            tq = (t_d + 0.35 * i) if i < len(first) else (t_m + 0.12 * (i - len(first)))
            sk.at(tq)
            sk.wash(_rect(x + 4, y - 24, x + (rx1 - rx0) - 4, y + 24), LINENW, a=0.25, dur=0.35)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.12, 1000, 570)), (t_m, (1.05, 960, 560)), (S.dur, (1.0, 960, 550))])
        _finish(S, tag='PLU', key=True)
    return draw


# ======================================================================= p16: Herodotus at Sais
SAIS_SEED = 1601


def _sais(sk, pre):
    if pre:
        return SE.set_sais(sk, 'sais', t0=-50, pre=True, layer=0, seed=SAIS_SEED)
    return SE.set_sais(sk, 'sais', t0=-3.0, pre=False, layer=0, dur=4.2, seed=SAIS_SEED)


def _herodotus(sk, A, f=1, t0=-50.0, dur=1.0):
    x, y = A['steps']
    x = x + 120
    return _place(sk, 'king_byblos', 'stand', x, A['ground'](x), 1.25, f, t0=t0, dur=dur, layer=40)


def d119_sais(TM):
    """p16 sentence 1: the temple at Sais by night; Herodotus (a bearded Greek in a long mantle) on the lake steps,
    looking at the gate; the camera moves in over his shoulder"""
    def draw(S):
        sk = S.sk
        A = _sais(sk, False)
        t_h = S.t(TM.w(16, 'visited'))
        _herodotus(sk, A, 1, t0=max(0.4, t_h - 1.4), dur=1.2)
        sk.on(36)
        x, y = A['steps']
        sk.at(max(0.4, t_h - 1.4))
        sk.glow(ellpoly(x + 120, y - 160, 170, 220), a=0.6, dur=0.6)
        S.night = A['night']
        wd = A['dyn'].get('water')
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_h, (1.05, 860, 560)), (S.dur, (1.22, 700, 600))])
        _finish(S, tag='HDT', dyn=(lambda u: wd(u)) if wd else None)
    return draw


def d120_unnamed(TM):
    """p16 sentence 2: the quote card from [Q26], exactly the words the narrator reads"""
    def draw(S):
        sk = S.sk
        CE.quote_card(sk, 'him whom I account it not pious to name', 'Herodotus 2.170', CE.TR_HDT, t0=0.0,
                      dur=min(3.4, S.dur * 0.7))
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        _finish(S)
    return draw


def d121_rites(TM):
    """p16 sentences 3-4: on the lake small boats with lamps drift out as the night rites are named (the narrator
    reads [Q27]); Herodotus turns away as he falls silent"""
    def draw(S):
        sk = S.sk
        A = _sais(sk, True)
        x0, y0, x1, y1 = A['lake']
        t_l = S.t(TM.w(16, 'on this lake'))
        t_s = S.t(TM.w(16, 'falls silent.'))
        boats = [(_static(lambda k: ch1_lamp_boat(k, 0, 0, 0.62, f), seed=3 + i), x, y, sp)
                 for i, (x, y, f, sp) in enumerate(((700, 900, 1, 14), (1150, 940, -1, -10), (1480, 905, 1, 8)))]
        P1 = _static(lambda k: _herodotus(k, A, 1))
        P2 = _static(lambda k: _herodotus(k, A, -1))
        wd = A['dyn'].get('water')

        def dyn(u):
            out = list(wd(u)) if wd else []
            k = env(u, [(t_l - 0.4, 0.0), (t_l + 0.8, 1.0)])
            if k > 0.01:
                for its, x, y, sp in boats:
                    bob = 3 * math.sin(u * 1.3 + x)
                    out += _move([it[:-1] + (60,) for it in its], x + sp * u, y + bob)
            out += P1 if u < t_s - 0.1 else P2
            return out
        sk.on(36)
        x, y = A['steps']
        sk.at(-50)
        sk.glow(ellpoly(x + 120, y - 160, 170, 220), a=0.6, dur=0.01)
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.15, 900, 640)), (t_l + 0.4, (1.05, 960, 640)), (S.dur, (1.0, 960, 560))])

        _finish(S, tag='HDT', dyn=dyn)
    return draw


# ======================================================================= p17: the measure and the chest
NIGHT_SEED = 1701


def d122_measure(TM):
    """p17 to the comma: the hall at night; the king asleep on a couch; Set comes in from the dark, kneels and lays a
    knotted cord along him, end to end"""
    def draw(S):
        sk = S.sk
        A = SE.set_palace(sk, 'night', t0=-2.0, pre=False, layer=0, dur=3.2, seed=NIGHT_SEED)
        c = A['couches'][2]
        (hx, hy), (fx, fy), (tx, ty) = c['head'], c['foot'], c['top']
        t_b = S.t(TM.w(17, 'his brother'))
        t_m = S.t(TM.w(17, 'takes the'))
        t_bd = S.t(TM.we(17, "king's body,"))
        sk.on(30)
        sk.at(0.0)
        sk.glow(ellpoly(tx - 40, ty - 60, 330, 190), a=0.7, dur=0.6)
        _place(sk, 'osiris', 'lie', tx, ty, 1.0, -1, t0=0.4, dur=1.4, layer=40, rest=0.0)
        xk = fx - 150
        yk = A['floor']
        # Set walks in from the left and kneels at the king's feet
        x_w0 = 260

        def sx(u):
            return x_w0 + (xk - x_w0) * ss((u - t_b) / max(0.6, t_m - 0.3 - t_b))
        K = _static(lambda k: _place(k, 'set', 'kneel', xk, yk, 1.0, 1, layer=70))
        sk.on(80)
        P0 = (fx + 10, ty - 6)
        P1 = (hx - 4, hy - 4)
        ch1_cord(sk, P0, P1, t_m + 0.4, max(1.2, t_bd - t_m - 0.2), sag=-4)
        fl = A['dyn']['flames']

        def dyn(u):
            out = list(fl(u))
            if u < t_b - 0.1:
                return out
            if u < t_m - 0.3:
                return out + CG.place_dyn(u, 'set', 'walk', sx(u), yk, 1.0, 1, layer=70)
            return out + K
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_b, (1.1, 1050, 560)), (t_m, (1.4, 1240, 640)),
                           (S.dur, (1.5, 1280, 650))])
        _finish(S, tag='PLU', key=True, dyn=dyn)
    return draw


def d123_chest(TM):
    """p17 from 'and has a chest made': two craftsmen in the lamp-lit hall; the chest inks as it is described,
    ornament and all; on 'exactly one man long' the same knotted cord lies along its lid, end to end"""
    def draw(S):
        sk = S.sk
        A = SE.set_palace(sk, 'night_empty', t0=-50, pre=True, layer=0, seed=NIGHT_SEED + 1)
        cx, cy = A['chest']
        fl_ = A['floor']
        t_c = S.t(TM.w(17, 'a chest made'))
        t_bt = S.t(TM.w(17, 'a beautiful'))
        t_ml = S.t(TM.w(17, 'one man long.'))
        sk.on(20)
        sk.at(0.0)
        sk.glow(ellpoly(cx, cy - 140, 760, 300), a=0.5, dur=0.6)
        _place(sk, 'man', 'teach', cx - 400, fl_ + 20, 1.05, 1, t0=0.2, dur=1.0, layer=30, variant=1)  # fix: open gesture, not the stiff bow
        _place(sk, 'man', 'stand', cx + 400, fl_ + 20, 1.05, -1, t0=0.5, dur=1.0, layer=32, variant=2)
        B = PE.chest(sk, cx, cy + 30, 1.0, 1, t0=max(1.0, t_c), dur=1.6, layer=50,
                     state='closed')
        sk.on(70)
        fx, fy = B['foot_end']
        hx, hy = B['head_end']
        top = B['top']
        ch1_cord(sk, (fx + 6, top[1] - 6 - (hx - fx) * 0.0), (hx - 30, top[1] - 34), t_ml - 0.2, 1.0, sag=-3,
                 knots=9)
        fl = A['dyn']['flames']
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.0, 960, 560)), (t_c, (1.08, 960, 600)), (S.dur, (1.3, 970, 650))])
        _finish(S, tag='PLU', key=True, dyn=fl)
    return draw


# ======================================================================= the shot list
def shots(TM):
    W_ = lambda k, ph, d=0.25: TM.w(k, ph) - d
    SS_ = lambda k, n, d=0.25: ch1_sent_start(TM, k, n) - d
    return [
        CE.chapter_shot(TM.card_start(7), None, 'I'),
        Shot(TM.card_end(7), d101_black_land(TM), name='101 the black land and the flood', seed=1011),
        Shot(SS_(7, 3), d102_red_land(TM), name='102 the red land; who owns which', seed=1021),
        Shot(TM.ps(8) - 0.25, d103_tree(TM), name='103 sky and earth and four children', seed=1031),
        Shot(SS_(8, 2), d104_four(TM), name='104 the four, paired off', seed=1041),
        Shot(TM.ps(9) - 0.25, d105_king(TM), name='105 Osiris becomes king', seed=1051),
        Shot(W_(9, 'this he did'), d106_teach(TM), name='106 Q2: what he taught', seed=1061),
        Shot(TM.ps(10) - 0.25, d107_travels(TM), name='107 the world won by song', seed=1071),
        Shot(SS_(10, 3), d108_isis_rules(TM), name='108 Isis rules; Set watches', seed=1081),
        Shot(TM.ps(11) - 0.25, d109_plutarch(TM), name='109 who is speaking: Plutarch', seed=1091),
        Shot(SS_(11, 3), d110_names(TM), name='110 Typhon and Hermes', seed=1101),
        Shot(TM.ps(12) - 0.25, d111_distance(TM), name='111 Unas to Plutarch to us', seed=1111),
        Shot(TM.ps(13) - 0.25, d112_chamber(TM), name='112 the chamber of Unas', seed=1121),
        Shot(SS_(13, 3), d113_mourning(TM), name='113 the mourning, not the murder', seed=1131),
        Shot(TM.ps(14) - 0.25, d114_set_desert(TM), name='114 Set, god of the desert', seed=1141),
        Shot(W_(14, 'and every night'), d115_prow(TM), name='115 Set at the prow of the sun boat', seed=1151),
        Shot(TM.ps(15) - 0.25, d116_scissors(TM), name='116 Plutarch is cutting', seed=1161),
        Shot(W_(15, 'here follows'), d117_q1(TM), name='117 Q1 the briefest possible words', seed=1171),
        Shot(SS_(15, 3), d118_emptying(TM), name='118 the page empties', seed=1181),
        Shot(TM.ps(16) - 0.25, d119_sais(TM), name='119 Herodotus at Sais', seed=1191),
        Shot(SS_(16, 2), d120_unnamed(TM), name='120 Q26 not pious to name', seed=1201),
        Shot(SS_(16, 3), d121_rites(TM), name='121 the night rites on the lake', seed=1211),
        Shot(TM.ps(17) - 0.25, d122_measure(TM), name='122 Set measures the king', seed=1221),
        Shot(W_(17, 'and has a'), d123_chest(TM), name='123 the chest made to fit', seed=1231),
    ]

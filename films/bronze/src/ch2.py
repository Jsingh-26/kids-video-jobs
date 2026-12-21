"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 2 "The Scenes", voice parts p16-p30.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds; every shot starts at a part or
sentence start (0.25 s before its first word) so the cuts fall in the breaths between sentences.

Shots (plan/shots.py p16-p30; the board alternates with the places so the chapter keeps moving)
  F2    p16  file card FILE 2 (board.file_shot)
  1601  p16  the board under the lamp: the map on the cork, the four suspect cards; 'Eastern Mediterranean' letters
             itself into the sea as it is named. Slow push-in.
  1602  p16  ('Six pins') six pencil rings mark the six places, one after another; 'c. 1200 BCE' pencilled on the map
  1701  p17  close on Greece: pin one goes in at PYLOS, its burn mark spreads
  1702  p17  ('Its scribes') a leaf tablet of sun-dried clay on the bench: signs pressed in; on 'wiped' a thumb of wet
             clay smooths them away and new signs go in ('wiped, used again')
  1801  p18  the Pylos archive room: fire floods in from the doorway, the tablets bake hard and dark
  1802  p18  ('So the only year') one baked tablet, tag C tied on; the earlier years only as dotted outlines
  1901  p19  the coast of Pylos from a height: watchers on the headlands, a line of rowed ships below;
             'the tablets list (our paraphrase)'
  1902  p19  ('Some scholars') the rower tablet; two readings pinned either side: EMERGENCY? / ROUTINE?
  2001  p20  the board: pins two and three at MYCENAE and TIRYNS; two picture cards pinned beside them (the
             citadels, smoke on their walls); 'about 1200 BCE'
  2002  p20  ('Their palaces') the citadel afterwards: broken walls, huts with smoke where the palace was; a ruled
             strip: 'about 400 years: no writing in Greece'
  2101  p21  the board: the camera sweeps east along the map; pin four at UGARIT
  2102  p21  ('Its last letters') from the walls of Ugarit: a clay letter on the parapet (tag D); sails on the
             horizon on 'ships'; inland towns smoke on 'set on fire' (our paraphrase)
  2201  p22  the harbour with EMPTY moorings at dusk; the city on its mound burning far off; 'about 1190 BCE'
  2202  p22  ('Arrowheads') bronze arrowheads in the rubble, each with a BLANK tag; pull back over the ruin
  2301  p23  the board: pin five at HATTUSA, far inland ('capital of the Hittite empire')
  2302  p23  ('It burned') the great gate of Hattusa at dusk: a ring of fire glow along the walls; push into the gate
  2401  p24  the hall inside: bare floors, dotted outlines where chests and jars stood, empty shelves; tag E
  2402  p24  ('The city appears') the same empty hall as the firelight reaches its doors: nothing inside
  2501  p25  the board: a question card beside Hattusa ('Who empties a capital before it burns?'), then the four
             suspect cards; the lamp's shadows lengthen, the grain card's longest
  2601  p26  the board: pin six at TROY; a pencil arrow up the straits 'to the Black Sea'; a picture card of the
             walled hill above the strait
  2602  p26  ('We will pin it') a pencil loop round the Troy pin: 'later'
  2701  p27  the board: the lapis survivor pin goes in at EGYPT: 'attacked / survived'
  2702  p27  ('Six scenes') the whole board: '6 scenes / 1 survivor'; a pencil line from Egypt to a sketch of the
             temple wall: 'the only witness'
  2801  p28  the whole board; the shadow of the rubber stamp passes over it and lifts away
  2802  p28  ('In twenty twenty-three') J. Millek's notebook pinned on; small pins for the 153 claimed destructions
             crowd the map, the count running up to 153
  2901  p29  ('He concluded') 94 of the extra pins lift away: '94 of 153 / misdated, weak, or never happened';
             'about 6 in 10'
  2902  p29  ('So our board') the AUDITED stamp comes down; the remaining extras go; the six scenes stay
  3001  p30  the prow card: a pencil arrow from it toward Egypt
  3002  p30  ('Let us go back') the wall at Medinet Habu in low gold light; a ruler starts down a column of text

Helpers added here (prefixed ch2_): ch2_cam (eased board camera), ch2_fcam (camera kept inside a full-frame set),
ch2_board (the board in this chapter's state: map, cards, notes, the pins so far), ch2_notes, ch2_pencil,
ch2_hand (pencil handwriting), ch2_inset (a set drawn small on a pinned picture card, clipped), ch2_strip (a ruled
paper strip), ch2_blank_tag, ch2_fire (ember light flickering in), ch2_tablet (a wipeable leaf tablet),
ch2_argolid / ch2_tiryns / ch2_troy (vignettes for the picture cards), ch2_coast (the Pylos coast), ch2_walls
(the view from Ugarit's walls), ch2_rubble, ch2_claims (the 153 claimed destructions as small pins).
Every shot renders through board.BoardShot (non-board shots set sk.cork = False).
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as sbox
import ink2
from ink2 import Sketch, seg, poly, arc, ell, ellpoly, smooth, quad, rot
import myth
from myth import env, ss
import board as B
import cards as K
import sets_ba as SB
import props_ba as PB
import cast as C
from sets import pen, ln, wash, rect, closed, soft_band, ridge, sea as sea_, dashed, hatch, PRE_T, bush, cypress
from pal import (OCHRE, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WOOD, BRONZE, DUSK,
                 DAWNW, SMOKE, EMBERW, PLASTER, ASH, GOLDW)

TM = None
PIN_ORDER = ('pylos', 'mycenae', 'tiryns', 'ugarit', 'hattusa', 'troy')
FIRE_W = (226, 128, 60)       # ember-orange wash (fire light; never the accent)
CLAYW = (204, 170, 128)
CLAYF = (150, 98, 70)
SOOTW = (70, 60, 54)


# =================================================================== cameras
def ch2_cam(keys):
    """board camera from keys [(u, (zoom, cx, cy))], eased, kept inside the cork"""
    return lambda u: B._clamp(*env(u, keys))


def ch2_fclamp(z, cx, cy):
    """keep a zoomed-in camera inside a 1920 x 1080 drawing"""
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def ch2_fcam(keys):
    """camera over a full-frame set from keys [(u, (zoom, cx, cy))], eased, never past the drawing's edge"""
    return lambda u: ch2_fclamp(*env(u, keys))


# =================================================================== small drawing helpers
def ch2_pencil(sk, P, t, dur=None, w=1.8, a=0.55, L=3.6, wob=0.6):
    """a soft pencil line on the board (pale ink), drawn from t"""
    L0 = sk.layer
    sk.on(L)
    sk.at(t)
    sk.add(P, w=w, a=a, wob=wob, dur=dur)
    sk.on(L0)


def ch2_hand(sk, txt, x, y, t, size=44, a=0.8, anchor='mm', L=5.6, red=False):
    """pencil handwriting (Kalam), quick and whole"""
    L0 = sk.layer
    sk.on(L)
    sk.at(t)
    K._text(sk, txt, x, y, size=size, font='hand', anchor=anchor, a=a, red=red, dur=0.35)
    sk.on(L0)


def ch2_caps(sk, txt, x, y, t, size=40, a=0.95, anchor='mm', L=5.6):
    L0 = sk.layer
    sk.on(L)
    sk.at(t)
    K.label(sk, txt, x, y, size=size, anchor=anchor, a=a)
    sk.on(L0)


def ch2_alpha(items, a):
    """dynamic items with their opacity scaled by a"""
    if a >= 0.999:
        return list(items)
    out = []
    for it in items:
        if it[0] in ('s', 'r', 'p'):
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 'w':
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 't':
            out.append(it[:2] + (it[2] * a,) + it[3:])
        else:
            out.append(it[:2] + (it[2] * a,) + it[3:])
    return out


def ch2_blank_tag(sk, x, y, t0, tie, s=0.9, ang=0.0, pre=False):
    """a manila tag with NOTHING written on it, tied on by its string (the arrowheads carry no name)"""
    return B.tag(sk, ' ', x, y, t0=t0, tie=tie, s=s, ang=ang, pre=pre)


def ch2_paper(sk, r, t, L=12.0, jit=0.9, seed=3, shadow=True):
    """a plain paper patch (a note, a strip) on the board or a picture"""
    rng = np.random.default_rng(seed)
    P = K._rect(*r) + rng.normal(0, jit, (4, 2))
    L0 = sk.layer
    sk.on(L)
    B.add_paper(sk, P, t, 0.22, shadow=shadow, L=L, off=(5, 8))
    sk.on(L0)
    return P


# =================================================================== the board in this chapter
SEA_LABEL = B.PROJ(23.3, 32.7)
DATE_NOTE = B.PROJ(23.3, 31.6)        # pencilled under the sea's name (lower left of the map)


def ch2_ring_P(key):
    x, y = B.pin_xy(key)
    rng = np.random.default_rng(len(key))
    r = 30.0 if key not in ('mycenae', 'tiryns') else 15.0
    P = ell(x, y, r, r * 0.9, rng.uniform(150, 260), 22)
    return P + rng.normal(0, 0.6, P.shape)


def ch2_notes(sk, t0=0.0, pre=False, label=True, rings=True, note=True, ring_keys=PIN_ORDER):
    """this chapter's pencil notes on the map: the sea's name, rings at the six places, the date"""
    m0 = B._mark(sk)
    if label:
        x, y = SEA_LABEL
        L0 = sk.layer
        sk.on(3.3)
        sk.at(t0)
        K._text(sk, 'Eastern Mediterranean', x, y, size=42, font='serif_i', a=0.6, dur=0.9)
        sk.on(L0)
    if rings:
        for i, k in enumerate(ring_keys):
            ch2_pencil(sk, ch2_ring_P(k), t0 + 0.3 + 0.1 * i, dur=0.3)
    if note:
        ch2_hand(sk, 'c. 1200 BCE', DATE_NOTE[0], DATE_NOTE[1], t0 + 0.5, size=46, a=0.78, L=3.7)
    if pre:
        B._make_pre(sk, m0)


def ch2_board(sk, pins=(), notes=True, cards=True, rings=True, note=True, label=True):
    """the board as it stands in this chapter: map sheet, four suspect cards, the pencil notes, the pins so far"""
    sk.cork = True
    m = B.map_sheet(sk, 0.0, pre=True)
    if cards:
        for n in (1, 2, 3, 4):
            B.card(sk, n, pre=True)
    if notes:
        ch2_notes(sk, pre=True, rings=rings, note=note, label=label)
    for k in pins:
        B.pin(sk, k, pre=True)
    sk.at(0.0)
    sk.on(0)
    return m


def ch2_pins_upto(key):
    """the scene pins already on the board before `key` goes in"""
    out = []
    for k in PIN_ORDER:
        if k == key:
            break
        out.append(k)
    return tuple(out)


# =================================================================== a set drawn small on a pinned picture card
def _clip_path(P, clip):
    try:
        g = LineString(P).intersection(clip)
    except Exception:
        return []
    if g.is_empty:
        return []
    gs = getattr(g, 'geoms', [g])
    out = []
    for q in gs:
        if q.geom_type == 'LineString' and len(q.coords) >= 2:
            out.append(np.asarray(q.coords))
    return out


def _clip_poly(P, clip):
    try:
        g = Polygon(P).buffer(0).intersection(clip)
    except Exception:
        return []
    if g.is_empty:
        return []
    gs = getattr(g, 'geoms', [g])
    return [np.asarray(q.exterior.coords)[:-1] for q in gs if q.geom_type == 'Polygon' and q.area > 1.0]


def ch2_inset(sk, fn, rect_, t0, dur=1.6, pre=False, L=12.0, seed=5, pad=16, caption=None, src=(0, 0, 1920, 1080),
              pins=True):
    """A picture card pinned to the cork: fn(tmp_sketch) draws a set in its own 1920 x 1080 world (the src box of it
    is used); it is scaled into the card (rect_ = x0, y0, x1, y1 of the card), clipped to the picture area, inked in
    over dur from t0 (after the paper lands). caption: small capitals under the picture. Returns the picture box."""
    x0, y0, x1, y1 = rect_
    cap_h = 52 if caption else 0
    ix0, iy0 = x0 + pad, y0 + pad
    ix1 = x1 - pad
    sx0, sy0, sx1, sy1 = src
    s = (ix1 - ix0) / (sx1 - sx0)
    iy1 = iy0 + (sy1 - sy0) * s
    T = -1.0 if pre else t0
    # the card
    rng = np.random.default_rng(seed)
    P = K._rect(x0, y0, x1, iy1 + pad + cap_h) + rng.normal(0, 0.8, (4, 2))
    L0 = sk.layer
    sk.on(L)
    B.add_paper(sk, P, T, 0.2, L=L, off=(7, 11))
    # the set, scaled and clipped
    tmp = Sketch(seed)
    tmp.at(0.0)
    fn(tmp)
    its = tmp.items
    clip = sbox(ix0, iy0, ix1, iy1)
    if its:
        tmin = min(it[-2] for it in its)
        tmax = max(it[-2] + it[-1] for it in its)
        span = max(1e-3, tmax - tmin)
    for it in its:
        typ = it[0]
        lay = L + 0.3 + 0.006 * float(it[-3] if typ != 't' else it[-3])
        if pre:
            tt, dd = -1.0, 0.0
        else:
            tt = T + 0.22 + (it[-2] - tmin) / span * dur
            dd = it[-1] / span * dur
        if typ in ('s', 'r', 'p'):
            Q = (np.asarray(it[1], float) - (sx0, sy0)) * s + (ix0, iy0)
            for q in _clip_path(Q, clip):
                sk.items.append((typ, q, it[2] * s ** 0.62, it[3], lay, tt, dd))
        elif typ in ('k', 'f', 'q'):
            Q = (np.asarray(it[1], float) - (sx0, sy0)) * s + (ix0, iy0)
            for q in _clip_poly(Q, clip):
                sk.items.append((typ, q, it[2], lay, tt, dd))
        elif typ == 'w':
            Q = (np.asarray(it[1], float) - (sx0, sy0)) * s + (ix0, iy0)
            for q in _clip_poly(Q, clip):
                sk.items.append(('w', q, it[2], it[3], lay, tt, dd))
        elif typ == 't':
            p = dict(it[1])
            p['x'] = (p['x'] - sx0) * s + ix0
            p['y'] = (p['y'] - sy0) * s + iy0
            p['size'] = p['size'] * s
            if ix0 < p['x'] < ix1 and iy0 < p['y'] < iy1:
                sk.items.append(('t', p, it[2], lay, tt, dd))
    # a thin rule round the picture, the caption, the pins
    sk.on(L + 0.9)
    sk.at(T + 0.15)
    sk.add(K._close(K._rect(ix0, iy0, ix1, iy1)), w=1.4, a=0.75, wob=0.3, dur=0.0 if pre else 0.35)
    if caption:
        sk.on(L + 0.95)
        sk.at(T + 0.3 + (0 if pre else dur * 0.6))
        K.label(sk, caption, (ix0 + ix1) / 2, iy1 + pad * 0.5 + cap_h / 2, size=36, min_size=34)
    sk.on(L0)
    if pins:
        for px in (x0 + 22, x1 - 22):
            B._pin_sprite(sk, px, y0 + 22, T + 0.1, s=0.8, L=68.0)
    return (ix0, iy0, ix1, iy1)


# =================================================================== shots
def _shot(start, draw, name, seed):
    return B.BoardShot(start, draw, name=name, seed=seed)


def s_1601(S):
    sk = S.sk
    ch2_board(sk, notes=False)
    ch2_notes(sk, S.t(TM.w(16, 'eastern')) + 0.05, rings=False, note=False)
    S.cam = ch2_cam([(0.0, (1.0, 960, 540)), (S.dur, (1.13, 960, 520))])


def s_1602(S):
    sk = S.sk
    ch2_board(sk, notes=False)
    ch2_notes(sk, pre=True, rings=False, note=False)
    t_six = S.t(TM.w(16, 'Six pins'))
    t_pl = S.t(TM.w(16, 'six places'))
    t_d = S.t(TM.w(16, 'twelve hundred'))
    gap = max(0.3, (t_pl + 0.9 - t_six) / 6)
    for i, k in enumerate(PIN_ORDER):
        ch2_pencil(sk, ch2_ring_P(k), t_six + 0.15 + gap * i, dur=0.32)
    ch2_hand(sk, 'c. 1200 BCE', DATE_NOTE[0], DATE_NOTE[1], t_d, size=46, a=0.78, L=3.7)
    S.cam = ch2_cam([(0.0, (1.32, 930, 430)), (t_d - 0.6, (1.3, 960, 470)), (S.dur, (1.26, 980, 480))])


def s_1701(S):
    sk = S.sk
    ch2_board(sk, note=False)
    tp = S.t(TM.w(17, 'Pylos'))
    B.pin(sk, 'pylos', tp - 0.25)
    S.cam = ch2_cam([(0.0, (1.9, 760, 455)), (tp, (2.3, 700, 455)), (S.dur, (2.75, 650, 455))])


# ------------------------------------------------------------------- the wipeable tablet (1702)
def ch2_tablet_shape(cx, cy, sc):
    top = smooth((-172, 6), (-130, -36), (-40, -52), (60, -50), (140, -34), (174, 2))
    botm = smooth((174, 2), (140, 38), (60, 52), (-40, 54), (-130, 40), (-172, 6))
    out = np.vstack([top, botm[1:-1]])
    return out * sc + (cx, cy)


def ch2_signs(sk, cx, cy, sc, t0, dur, seed, L, rows=(-26, 2, 30), x_end=140):
    """rows of Linear B-like signs (our own hand: syllable marks, MAN signs and numbers) pressed in over dur"""
    rng = np.random.default_rng(seed)
    i0 = len(sk.items)
    sk.on(L)
    sk.at(t0)
    for k, yy in enumerate(rows):
        x = -146 + rng.uniform(0, 8)
        while x < x_end:
            r_ = rng.random()
            X, Y = cx + x * sc, cy + yy * sc
            h = 15 * sc
            if r_ < 0.16 and k > 0:
                # a MAN sign: head, body, arms, legs (soft)
                sk.add(ell(X + 6 * sc, Y - h * 0.55, 3.2 * sc, 3.2 * sc, 0, 10), w=1.3 * sc ** 0.6, a=0.9, dur=0.04)
                sk.add(seg((X + 6 * sc, Y - h * 0.35), (X + 6 * sc, Y + h * 0.2), 3), w=1.3 * sc ** 0.6, a=0.9, dur=0.03)
                sk.add(quad((X, Y - h * 0.05), (X + 6 * sc, Y - h * 0.3), (X + 12 * sc, Y - h * 0.05)), w=1.2 * sc ** 0.6,
                       a=0.9, dur=0.03)
                sk.add(poly((X + 1 * sc, Y + h * 0.65), (X + 6 * sc, Y + h * 0.2), (X + 11 * sc, Y + h * 0.65)),
                       w=1.2 * sc ** 0.6, a=0.9, dur=0.03)
                n = int(rng.integers(2, 6))
                for j in range(n):
                    xx = X + (20 + j * 3.2) * sc
                    sk.add(seg((xx, Y - h * 0.4), (xx, Y + h * 0.4), 2), w=1.2 * sc ** 0.6, a=0.9, dur=0.02)
                x += 44
            else:
                kind = rng.integers(0, 7)
                P = None
                if kind == 0:
                    P = poly((X, Y + h * 0.4), (X + 5 * sc, Y - h * 0.45), (X + 10 * sc, Y + h * 0.4))
                elif kind == 1:
                    P = ell(X + 5 * sc, Y, 4.5 * sc, h * 0.42, 0, 10)
                elif kind == 2:
                    P = poly((X, Y - h * 0.4), (X + 10 * sc, Y - h * 0.4), (X + 5 * sc, Y + h * 0.45))
                elif kind == 3:
                    P = seg((X + 5 * sc, Y - h * 0.45), (X + 5 * sc, Y + h * 0.45), 3)
                    sk.add(seg((X, Y - h * 0.05), (X + 10 * sc, Y - h * 0.05), 3), w=1.2 * sc ** 0.6, a=0.9, dur=0.03)
                elif kind == 4:
                    P = poly((X, Y - h * 0.4), (X, Y + h * 0.4), (X + 10 * sc, Y + h * 0.4), (X + 10 * sc, Y - h * 0.4))
                elif kind == 5:
                    P = smooth((X, Y - h * 0.4), (X + 8 * sc, Y - h * 0.2), (X + 2 * sc, Y + h * 0.1),
                               (X + 10 * sc, Y + h * 0.42))
                else:
                    P = poly((X, Y + h * 0.42), (X + 5 * sc, Y - h * 0.42), (X + 10 * sc, Y + h * 0.42))
                    sk.add(seg((X + 2 * sc, Y + h * 0.05), (X + 8 * sc, Y + h * 0.05), 2), w=1.1 * sc ** 0.6, a=0.9,
                           dur=0.02)
                sk.add(P, w=1.35 * sc ** 0.6, a=0.92, wob=0.2, dur=0.04)
                x += 15 + rng.uniform(0, 6)
            if rng.random() < 0.14:
                x += 9
    K._fit(sk, i0, t0, dur, stretch=True, max_stretch=8.0)
    return (i0, len(sk.items))


def s_1702(S):
    sk = S.sk
    sk.cork = False
    t_sun = S.t(TM.w(17, 'sun-dried'))
    t_wipe = S.t(TM.w(17, 'wiped'))
    t_used = S.t(TM.w(17, 'used again'))
    t_end = S.t(TM.we(17, 'each year.'))
    # the clay bench top: a warm wash across the whole frame, the grain of the wood
    sk.on(0)
    sk.at(-1)
    G = rect(-60, -60, 1980, 1140)
    wash(sk, G, (196, 160, 118), 0.34, dur=0.0, delay=0.0)
    soft_band(sk, -60, 1980, 700, 1140, UMBERW, 0.22, n=3, amp=24, seed=2, delay=0.0)
    soft_band(sk, -60, 1980, -60, 260, UMBERW, 0.2, n=2, amp=24, seed=4, delay=0.0, down=True)
    rng = np.random.default_rng(5)
    for y in np.arange(40, 1080, 64):
        P = np.stack([np.linspace(-40, 1960, 40), y + 6 * np.sin(np.linspace(0, 7, 40) + rng.uniform(0, 6))], 1)
        sk.add(P, w=1.0, a=0.16, wob=1.5, dur=0.0)
    # two more tablets drying in the background, a little out of the light
    for (bx, by, bs, ang) in ((300, 230, 1.1, -0.06), (1640, 880, 1.25, 0.08)):
        Q = rot(ch2_tablet_shape(0, 0, bs), (0, 0), ang) + (bx, by)
        sk.occ(Q)
        wash(sk, Q, CLAYW, 0.5, dur=0.0, delay=0.0)
        sk.add(K._close(Q), w=2.2, a=0.6, dur=0.0)
        for yy in (-12, 16):
            sk.add(rot(seg((-130 * bs, yy * bs), (120 * bs, yy * bs), 8), (0, 0), ang) + (bx, by), w=1.0, a=0.35,
                   dur=0.0)
    # the tablet itself
    cx, cy, sc = 960, 560, 3.1
    T = ch2_tablet_shape(cx, cy, sc)
    sk.on(1.6)
    sk.at(-1)
    sk.occ(T + (0, 18))
    wash(sk, T + (0, 18), (150, 112, 82), 0.5, dur=0.0, delay=0.0)
    sk.on(2)
    sk.occ(T)
    wash(sk, T, CLAYW, 0.62, dur=0.0, delay=0.0)
    sk.add(K._close(T), w=3.4, a=0.95, dur=0.0)
    sk.add(arc(cx, cy + 12 * sc, 168 * sc, 46 * sc, 15, 165, 30), w=2.2, a=0.6, dur=0.0)
    for yy in (-12, 16):
        sk.add(seg((cx - 150 * sc, cy + yy * sc), (cx + 150 * sc, cy + yy * sc), 16), w=1.3, a=0.55, dur=0.0)
    # a reed stylus lying by the tablet
    sk.on(1.7)
    stl = np.array([(640, 960), (1130, 905)], float)
    body = np.vstack([seg(stl[0] + (0, -7), stl[1] + (0, -4), 10), seg(stl[1] + (0, 4), stl[0] + (0, 7), 10)])
    sk.occ(body)
    wash(sk, body, (184, 150, 98), 0.6, dur=0.0, delay=0.0)
    sk.add(K._close(body), w=2.0, a=0.85, dur=0.0)
    sk.add(poly(stl[0] + (0, -7), stl[0] + (-40, 12), stl[0] + (0, 7)), w=2.0, a=0.85, dur=0.0)
    for k in range(3):
        p = stl[0] + (stl[1] - stl[0]) * (0.3 + 0.25 * k)
        sk.add(seg(p + (0, -7), p + (2, 6), 3), w=1.4, a=0.6, dur=0.0)
    # first year's signs pressed in from the start
    ch2_signs(sk, cx, cy, sc, 0.25, max(1.5, t_sun - 0.6), seed=11, L=3)
    # the wipe: wet clay smoothed over from left to right (a growing occluder + the clay wash + the rules again)
    x_l, x_r = cx - 176 * sc, cx + 176 * sc
    wd = max(1.2, min(2.6, t_used - t_wipe - 0.1))
    TG = Polygon(T).buffer(-2.5)
    rules = [seg((cx - 150 * sc, cy + yy * sc), (cx + 150 * sc, cy + yy * sc), 40) for yy in (-12, 16)]

    def wipe_x(u):
        return x_l - 10 + (x_r - x_l + 20) * ss((u - t_wipe) / wd)

    def dyn(u):
        out = []
        if u >= t_wipe:
            xw = wipe_x(u)
            for q in _clip_poly(rect(x_l - 20, cy - 80 * sc, xw, cy + 80 * sc), TG):
                out += [('f', q, 1.0, 4.0), ('w', q, CLAYW, 0.62, 4.0)]
            for r_ in rules:
                q = r_[r_[:, 0] <= xw]
                if len(q) > 1:
                    out.append(('s', q, 1.3, 0.55, 4.2))
            for k in range(4):
                y = cy + (-30 + k * 19) * sc
                Q = smooth((x_l + 50, y), (cx - 220, y + 7), (cx + 200, y - 6), (x_r - 50, y + 3))
                Q = Q[Q[:, 0] <= xw - 30]
                if len(Q) > 1:
                    out.append(('s', Q, 1.6, 0.2, 4.3))
        if t_wipe - 0.55 <= u <= t_wipe + wd + 0.7:
            # the hand comes down from above the frame, smooths the clay across, and lifts away
            if u < t_wipe:
                dy = -760 * (1 - ss((u - (t_wipe - 0.55)) / 0.55))
            elif u > t_wipe + wd:
                dy = -760 * ss((u - t_wipe - wd) / 0.7)
            else:
                dy = 0.0
            hx = wipe_x(min(max(u, t_wipe), t_wipe + wd)) - 110
            k = ss((u - t_wipe) / wd)
            out += _HAND(hx, cy - 150 + 14 * math.sin(k * 6.0) + dy)
        return out
    S.dyn = dyn
    sk.on(4.4)
    sk.at(t_wipe + wd)
    sk.add(K._close(T), w=3.4, a=0.95, dur=0.0)
    # the second year's signs
    ch2_signs(sk, cx, cy, sc, t_used + 0.1, max(1.2, t_end - t_used + 0.2), seed=29, L=5)
    # notes
    ch2_hand(sk, 'sun-dried clay', 1420, 300, t_sun + 0.2, size=48, a=0.85, L=8)
    ch2_pencil(sk, smooth((1330, 320), (1230, 360), (1150, 420)), t_sun + 0.3, dur=0.3, w=2.2, a=0.6, L=8)
    ch2_hand(sk, 'wiped, used again', 520, 860, t_used, size=48, a=0.85, L=8)
    S.cam = ch2_fcam([(0.0, (1.04, 960, 560)), (t_wipe, (1.1, 930, 570)), (S.dur, (1.16, 990, 560))])


_HCACHE = {}


def _HAND(x, y):
    """a big hand, palm down, pressing with the thumb (dynamic items at x, y)"""
    if 'h' not in _HCACHE:
        sk = Sketch(9)
        sk.at(-5)
        sk.on(20)
        C.big_hand(sk, 0, 0, s=1.9, pose='open', dressing='young', ang=1.1, f=1, dur=0.0)
        _HCACHE['h'] = ink2.at_time(sk.items, 1e9)
    out = []
    for it in _HCACHE['h']:
        if it[0] == 't':
            continue
        P = np.asarray(it[1], float) + (x, y)
        out.append((it[0], P) + tuple(it[2:]))
    return out


# ------------------------------------------------------------------- fire light (dynamic, never the accent)
def ch2_fire(u, polys, k, seed=0, L=30.0, a=0.42, glow=0.7):
    """ember light flickering over the given polygons, k 0..1 its strength: an orange wash and a lift of the night"""
    if k <= 0.01:
        return []
    out = []
    for i, P in enumerate(polys):
        f = 0.82 + 0.18 * math.sin(u * (7.3 + i * 1.7) + seed + i) * math.sin(u * (3.1 + i) + 2 * i)
        out.append(('w', P, FIRE_W, a * k * f, L))
        if glow > 0:
            out.append(('w', P, ink2.GLOW, glow * k * f, L))
    return out


def ch2_glowspot(x, y, rx, ry, a, L=0.5):
    """a soft pool of firelight: the night lifted under a faint ember wash (no hard edge)"""
    return [('w', ellpoly(x, y, rx * 1.3, ry * 1.2, 24), FIRE_W, 0.7 * a, L),
            ('w', ellpoly(x, y, rx, ry, 24), ink2.GLOW, min(1.0, 0.9 * a), L)]


def ch2_flames(u, x0, x1, yb, h, seed=0, L=31.0, n=3):
    """flame tongues licking up from a base line (ochre-orange washes, a broken ink edge), flickering"""
    if h < 4:
        return []
    out = []
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6, n)
    for i in range(n):
        cx = x0 + (x1 - x0) * (i + 0.5) / n
        hh = h * (0.55 + 0.45 * abs(math.sin(u * (5 + i) + ph[i]))) * (0.7 if i in (0, n - 1) else 1.0)
        w = (x1 - x0) / n * 0.95
        sway = 0.12 * hh * math.sin(u * 6.3 + ph[i])
        P = np.vstack([smooth((cx - w, yb), (cx - w * 0.95, yb - hh * 0.35), (cx - w * 0.35 + sway * 0.4, yb - hh * 0.75),
                              (cx + sway, yb - hh)),
                       smooth((cx + sway, yb - hh), (cx + w * 0.45 + sway * 0.3, yb - hh * 0.6),
                              (cx + w * 0.9, yb - hh * 0.25), (cx + w, yb))[1:]])
        out.append(('w', P, FIRE_W, 0.75, L))
        out.append(('w', P, ink2.GLOW, 0.9, L))
        Q = P[: len(P) // 2 + 2]
        out.append(('s', Q, 1.4, 0.55, L + 0.1))
    return out


def s_1801(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_archive(sk, 'room', state='kept', pre=True, tod='day')
    t_b = S.t(TM.w(18, 'burned'))
    t_k = S.t(TM.w(18, 'baked'))
    dx, dy = an['door']
    # fire comes in from the doorway: light first, then the ember wash spreading over floor and walls
    fk = lambda u: ss((u - (t_b - 0.3)) / 2.4)

    def dyn(u):
        k = fk(u)
        if k <= 0.01:
            return []
        out = []
        # light from the doorway: nested soft pools, strongest at the door (a gradient, not a shape)
        for i in range(6):
            r = (90 + 230 * i) * (0.35 + 0.65 * k)
            f = 0.85 + 0.15 * math.sin(u * 9.0 + i * 1.3) * math.sin(u * 4.1 + i)
            P = ellpoly(dx + 0.55 * r, dy - 140, r * 1.15, r * 0.62, 36)
            out.append(('w', P, FIRE_W, 0.11 * k * f, 30.0))
            out.append(('w', P, ink2.GLOW, 0.16 * k * f, 30.0))
        out += ch2_flames(u, dx - 38, dx + 38, dy, 300 * k, seed=1, L=31.0)
        return out
    S.dyn = dyn
    S.night = lambda u: 0.08 + 0.46 * fk(u)
    # the tablets bake hard and dark, one place after another (bench, then shelves, then floor baskets)
    places = [((an['bench'][0] - 330 + i * 110), an['bench'][1]) for i in range(7)] + list(an['baskets'])
    places.sort(key=lambda p: abs(p[0] - dx))
    sk.on(6.5)
    for i, (x, y) in enumerate(places):
        sk.at(t_k + 0.1 * i)
        if y > 800:
            P = ellpoly(x, y - 50, 70, 26, 16)
        elif y in (460, 290):
            P = ellpoly(x, y - 34, 54, 18, 16)
        else:
            P = ellpoly(x, y + 2, 34, 9, 14)
        sk.wash(P, CLAYF, 0.6, dur=0.7)
    # soot climbing the back wall late in the shot
    sk.at(t_k + 0.8)
    soft_band(sk, 0, 1920, 60, 360, SOOTW, 0.35, n=3, amp=40, seed=8, delay=0.0, down=True)
    S.cam = ch2_fcam([(0.0, (1.06, 940, 560)), (S.dur, (1.2, 1060, 520))])


def s_1802(S):
    sk = S.sk
    sk.cork = False
    t_only = S.t(TM.w(18, 'the only year'))
    t_fin = S.t(TM.w(18, 'final one'))
    SB.set_ground(sk, 'paper', pre=True)
    # earlier years: dotted outlines only, fainter the older they are
    xs = [260, 540, 820]
    for i, x in enumerate(xs):
        T = ch2_tablet_shape(x, 520, 0.72)
        sk.on(3)
        sk.at(0.2 + 0.2 * (len(xs) - 1 - i))
        dashed(sk, K._close(T), dash=12, gap=8, w=2.0, a=0.38 + 0.16 * i, dur=0.4)
    sk.on(3.2)
    sk.at(0.8)
    sk.add(smooth((140, 620), (150, 632), (540, 630), (930, 632), (940, 620)), w=1.8, a=0.5, dur=0.4)
    ch2_hand(sk, 'earlier years: wiped', 540, 680, 0.9, size=48, a=0.8, L=4)
    # the final year: baked hard
    an = PB.tablet_linearb(sk, 1390, 520, s=1.65, t0=-1, pre=True, burnt=True, layer=20)
    tx, ty = an['tag']
    B.tag(sk, 'C', tx + 30, ty + 190, t0=t_only + 0.2, tie=(tx, ty), s=1.0)
    ch2_hand(sk, 'the final year', 1470, 700, t_fin, size=54, a=0.88, L=24)
    S.cam = ch2_fcam([(0.0, (1.06, 880, 580)), (t_fin - 0.4, (1.14, 1080, 580)), (S.dur, (1.24, 1220, 580))])


# ------------------------------------------------------------------- the coast of Pylos (1901)
_WCACHE = {}


def _watcher(sk, x, y, s, f=1, seed=0):
    """a small sentinel in silhouette, a spear held loosely, its butt on the ground"""
    key = ('w', seed % 2)
    if key not in _WCACHE:
        _WCACHE[key] = C.figure('townsman', 'stand', view='side')
    F = _WCACHE[key]
    C.put(sk, F, x, y, s=s, f=f, mode='sil', dur=0.25)
    hx, hy = C.anchor(F, 'hand_n', x, y, s, f)
    top = (hx + f * 18 * s, y - 380 * s)
    sk.add(seg((x + f * 28 * s, y), top, 6), w=max(1.2, 3.0 * s), a=0.95, dur=0.1)
    sk.add(poly(top + np.array([-5 * s, 8 * s]), (top[0] + f * 2 * s, top[1] - 26 * s), top + np.array([6 * s, 8 * s])),
           w=max(1.0, 2.4 * s), a=0.95, dur=0.05)


def ch2_coast(sk):
    """the coast of Pylos from a clifftop (pre-drawn): sea to the left, headlands stepping away to the right into
    haze, the near clifftop in the lower right. Returns the near clifftop's ground y(x)."""
    i0 = len(sk.items)
    sk.at(-1)
    yh = 380
    sk.on(0)
    soft_band(sk, -60, 1980, -60, yh + 10, SKYW, 0.42, n=3, amp=20, seed=2, delay=0.0)
    sea_(sk, -60, 1980, yh, 1140, a=0.7, wa=0.3)
    # far headlands, hazier the further they are: each a rocky ridge running out into the sea
    far = [([(1150, yh + 2), (1220, yh - 16), (1330, yh - 30), (1450, yh - 52), (1600, yh - 58), (1760, yh - 70),
             (1980, yh - 64)], OLIVE, 0.2, 1),
           ([(960, yh + 40), (1020, yh + 18), (1110, yh + 4), (1220, yh - 6), (1360, yh - 30), (1520, yh - 24),
             (1700, yh - 40), (1980, yh - 32)], OLIVE, 0.28, 2),
           ([(800, yh + 150), (860, yh + 112), (960, yh + 90), (1100, yh + 74), (1260, yh + 46), (1420, yh + 52),
             (1640, yh + 30), (1980, yh + 40)], SAGE, 0.34, 3)]
    for pts, col, wa, L in far:
        sk.on(L)
        x0, y0 = pts[0]
        Pl = smooth(*pts)
        body = np.vstack([Pl, [(1980, 1200), (x0 + 700, 1200), (x0 + 40, y0 + 60)]])
        sk.occ(body)
        wash(sk, body, col, wa, dur=0.0, delay=0.0)
        pen(sk, Pl, 1.6 + 0.5 * L, a=0.55 + 0.1 * L)
        sk.add(smooth((x0 + 4, y0), (x0 + 30, y0 + 16 + 6 * L), (x0 + 80, y0 + 30 + 10 * L)), w=1.2, a=0.45, dur=0.0)
        for k in range(3):   # surf at the headland's foot
            sk.add(smooth((x0 - 70 - 40 * k, y0 + 8 + 6 * k), (x0 - 6, y0 + 4 + 6 * k)), w=1.0, a=0.35, wob=0.6,
                   dur=0.0)
    # the near clifftop: a rocky edge dropping to the sea, rough grass on top
    sk.on(4)
    top = smooth((820, 1140), (880, 960), (960, 840), (1060, 770), (1220, 735), (1500, 716), (1980, 706))
    body = np.vstack([top, [(1980, 1160), (820, 1160)]])
    sk.occ(body)
    wash(sk, body, (196, 170, 120), 0.4, dur=0.0, delay=0.0)
    wash(sk, np.vstack([top[3:] + (0, 160), [(1980, 1160), (900, 1160)]]), UMBERW, 0.14, dur=0.0, delay=0.0, k=3)
    face = np.vstack([top[:9], np.array([(1080, 1160), (820, 1160)])])
    wash(sk, face, UMBERW, 0.26, dur=0.0, delay=0.0, k=2)
    pen(sk, top, 3.4)
    rng = np.random.default_rng(4)
    for k in range(9):        # rock strata on the cliff face
        y = 820 + 38 * k
        x = float(np.interp(y, top[::-1, 1], top[::-1, 0])) if y < 1140 else 830
        sk.add(smooth((x + 6, y), (x + 60 + 12 * k, y + 18), (x + 120 + 14 * k, y + 22)), w=1.5, a=0.5, dur=0.0)
    hatch(sk, face, ang=72, sp=13, w=1.1, a=0.3, total=0.0)
    for x in np.arange(1050, 1960, 34):   # grass tufts along the top
        y = float(np.interp(x, top[:, 0], top[:, 1])) + rng.uniform(-2, 6)
        sk.add(poly((x - 6, y + 2), (x - 2, y - 14), (x + 1, y + 2), (x + 5, y - 11), (x + 8, y + 2)), w=1.2, a=0.6,
               dur=0.0)
    for i in range(26):     # stones and scrub on the clifftop
        x = rng.uniform(1100, 1960)
        y = float(np.interp(x, top[:, 0], top[:, 1])) + rng.uniform(40, 380)
        r = rng.uniform(6, 16) * (0.6 + (y - 700) / 600)
        P = K._rpoly(x, y, r, r * 0.6, rng, n=7, jit=0.2)
        sk.occ(P)
        wash(sk, P, STONE, 0.45, dur=0.0, delay=0.0)
        sk.add(K._close(P), w=1.3, a=0.7, dur=0.0)
    for i in range(18):
        x = rng.uniform(1100, 1960)
        y = float(np.interp(x, top[:, 0], top[:, 1])) + rng.uniform(30, 360)
        sk.add(poly((x - 5, y), (x - 2, y - 10), (x + 1, y), (x + 4, y - 9), (x + 7, y)), w=1.1, a=0.5, dur=0.0)
    sk.on(5)
    for (x, r) in ((1700, 40), (1850, 34)):
        bush(sk, x, float(np.interp(x, top[:, 0], top[:, 1])) + 6, r=r, a=0.75, wa=0.4)
    for k in range(i0, len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    return lambda x: float(np.interp(x, top[:, 0], top[:, 1]))


def s_1901(S):
    sk = S.sk
    sk.cork = False
    t_watch = S.t(TM.w(19, 'watch the coast'))
    t_row = S.t(TM.w(19, 'rowers'))
    gy = ch2_coast(sk)
    # watchers: one near on the clifftop, two on the headlands beyond (all looking out to sea)
    sk.on(6)
    i0 = len(sk.items)
    for i, (x, y, sc) in enumerate(((1290, gy(1290) + 4, 0.62), (1060, 436, 0.2), (1270, 384, 0.11))):
        _watcher(sk, x, y, sc, -1, seed=i)
    for k in range(i0, len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    # rowed ships on the sea: they come in from the left as they are named, oars swinging together
    import fx
    ships = []
    for i in range(4):
        tmp = Sketch(40 + i)
        tmp.at(-5)
        tmp.on(5.5)
        fx.ship_glyph(tmp, 0, 0, s=1.0, f=1, kind='galley', sail=False)
        ships.append([it for it in ink2.at_time(tmp.items, 1e9) if not (it[0] == 's' and len(it[1]) == 2 and
                                                                        abs(it[1][0][1] - it[1][1][1]) > 10)])
    lanes = [(520, 1.15), (600, 0.95), (470, 0.8), (430, 0.62)]
    x_end = [520, 330, 700, 560]

    def dyn(u):
        if u < t_row - 1.2:
            return []
        out = []
        for i, (its, (y, sc)) in enumerate(zip(ships, lanes)):
            arr = ss((u - (t_row - 1.2 + 0.25 * i)) / 1.8)
            x = -260 + (x_end[i] + 260) * arr + 14 * (u - t_row)
            bob = 1.5 * math.sin(u * 2.2 + i)
            for it in its:
                P = np.asarray(it[1], float) * sc + (x, y + bob)
                out.append((it[0], P, it[2] * sc ** 0.5) + tuple(it[3:]) if it[0] == 's' else (it[0], P) + tuple(it[2:]))
            ph = math.sin(u * 4.0 + i * 0.7)
            for j in range(7):
                ox = x + (-40 + j * 14) * sc
                out.append(('s', np.array([(ox, y + bob - 2 * sc), (ox - (7 + 7 * ph) * sc, y + bob + 16 * sc)]),
                            1.3 * sc ** 0.5, 0.85, 5.6))
        return out
    S.dyn = dyn
    ch2_hand(sk, 'watchers of the coast', 1560, 560, t_watch, size=50, a=0.88, L=8)
    ch2_pencil(sk, smooth((1430, 580), (1370, 600), (1320, 640)), t_watch + 0.1, dur=0.3, w=2.2, a=0.6, L=8)
    ch2_hand(sk, 'rowers, by the hundred', 430, 700, t_row + 0.4, size=50, a=0.88, L=8)
    ch2_caps(sk, 'Pylos tablets (our paraphrase)', 130, 1000, 0.3, size=34, a=0.85, anchor='lm', L=8)
    S.cam = ch2_fcam([(0.0, (1.1, 1200, 560)), (t_row - 0.6, (1.06, 1000, 560)), (S.dur, (1.04, 940, 560))])


def s_1902(S):
    sk = S.sk
    sk.cork = False
    t_em = S.t(TM.w(19, 'an emergency'))
    t_or = S.t(TM.w(19, 'ordinary business'))
    t_no = S.t(TM.w(19, 'do not say'))
    SB.set_ground(sk, 'paper', pre=True)
    sk.on(1)
    sk.at(-1)
    soft_band(sk, -60, 1980, 760, 1140, UMBERW, 0.12, n=2, amp=20, seed=3, delay=0.0)
    an = PB.tablet_linearb(sk, 960, 430, s=2.7, t0=-1, pre=True, burnt=True, layer=20)
    # the MAN signs and the counts pencil-ringed
    for (x, y) in ((960 - 70, 430 + 2 * 2.7 + 2), (960 + 150, 430 + 30 * 2.7)):
        ch2_pencil(sk, ell(x, y, 70, 40, 200, 14), 0.4, dur=0.35, w=2.2, a=0.55, L=24)
    ch2_hand(sk, 'men, rowers', 960, 640, 0.6, size=46, a=0.8, L=24)
    # two readings
    r1 = B.slip(sk, 'EMERGENCY?', 520, 860, t=t_em, size=52, L=26.0)
    ch2_pencil(sk, smooth((800, 600), (700, 700), (560, 810)), t_em - 0.1, dur=0.3, w=2.2, a=0.6, L=24)
    r2 = B.slip(sk, 'ROUTINE?', 1400, 860, t=t_or, size=52, L=26.0)
    ch2_pencil(sk, smooth((1120, 600), (1220, 700), (1360, 810)), t_or - 0.1, dur=0.3, w=2.2, a=0.6, L=24)
    ch2_hand(sk, '?', 960, 860, t_no, size=110, a=0.75, L=24)
    S.cam = ch2_fcam([(0.0, (1.3, 960, 450)), (t_em - 0.3, (1.12, 960, 560)), (S.dur, (1.0, 960, 560))])


# ------------------------------------------------------------------- Mycenae and Tiryns (2001, 2002)
def ch2_tiryns(sk):
    """Tiryns: a low rise in the plain, enormous walls round it, the palace roofs on top, smoke; the sea beyond"""
    R = SB._Run if False else None
    sk.on(0)
    soft_band(sk, -60, 1980, -60, 520, DUSK, 0.34, n=3, amp=24, seed=2, delay=0.0)
    sk.on(1)
    sk.add(seg((-40, 470), (1960, 470)), w=2.0, a=0.6)
    wash(sk, rect(-40, 470, 1960, 560), SEA, 0.3)
    ridge(sk, [(-40, 430), (400, 360), (800, 420), (1300, 350), (1960, 420)], col=OLIVE, wa=0.2, w=2.0, base=470,
          shade=0.1, a=0.5)
    sk.on(2)
    ridge(sk, [(-40, 640), (500, 600), (1100, 620), (1960, 600)], col=SAGE, wa=0.32, w=2.4, base=1200, shade=0.2,
          a=0.7)
    # the rise
    sk.on(3)
    hill = smooth((260, 760), (520, 640), (900, 590), (1300, 600), (1640, 700), (1760, 760))
    ridge(sk, [tuple(p) for p in hill[::max(1, len(hill) // 7)]], col=SAGE, wa=0.36, w=2.6, base=1200, shade=0.3)
    hy = lambda x: float(np.interp(x, hill[:, 0], hill[:, 1]))
    # the walls, long and massive
    sk.on(4)
    xs = np.linspace(420, 1600, 30)
    top = np.stack([xs, [hy(x) - 120 for x in xs]], 1)
    bot = np.stack([xs, [hy(x) + 40 for x in xs]], 1)
    Wp = np.vstack([top, bot[::-1]])
    SB._cyclopean(sk, Wp, size=46, seed=5, a=0.8, wa=0.45)
    pen(sk, top, 2.6)
    # palace roofs on top, smoking
    sk.on(5)
    for (x, w, h) in ((760, 160, 60), (940, 220, 90), (1180, 150, 56)):
        y = hy(x + w / 2) - 120
        P = rect(x, y - h, x + w, y)
        sk.occ(P)
        ln(sk, closed(P), w=2.0)
        wash(sk, P, PLASTER, 0.4)
        SB._soot(sk, P, a=0.5, seed=int(x))
    for (x, y, h) in ((1020, 380, 360), (860, 420, 260), (1240, 430, 240)):
        SB._smoke_column(sk, x, y, h=h, w0=24, a=0.32, seed=int(x))
    sk.on(6)
    SB._soot(sk, np.vstack([top, top[::-1] + (0, 70)]), a=0.4, seed=4)


def ch2_mycenae(sk):
    SB.set_citadel(sk, 'wide', state='burned', tod='dusk', pre=True)


def s_2001(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('mycenae'))
    t_m = S.t(TM.w(20, 'Mycenae'))
    t_t = S.t(TM.w(20, 'Tiryns'))
    t_g = S.t(TM.w(20, 'the great walled'))
    t_f = S.t(TM.w(20, 'by fire'))
    B.pin(sk, 'mycenae', t_m - 0.2)
    B.pin(sk, 'tiryns', t_t - 0.2)
    ra = (930, 285, 1310, 0)
    ch2_inset(sk, ch2_mycenae, ra, t_g - 0.15, dur=1.2, pre=False, L=12.0, seed=21, caption='Mycenae',
              src=(330, 150, 1730, 937.5))
    rb = (950, 590, 1330, 0)
    ch2_inset(sk, ch2_tiryns, rb, t_g + 0.5, dur=1.2, pre=False, L=13.0, seed=22, caption='Tiryns')
    S.cam = ch2_cam([(0.0, (2.3, 690, 440)), (t_t + 0.3, (2.3, 690, 440)), (t_g + 1.4, (1.58, 950, 585)),
                     (S.dur, (1.64, 960, 590))])


def ch2_strip(sk, r, t0, labels, band_t, band_d, note, L=40.0):
    """a ruled paper strip (a timeline): left and right labels, a hatched band drawn across, a note above it"""
    x0, y0, x1, y1 = r
    ch2_paper(sk, r, t0, L=L, seed=7)
    ym = (y0 + y1) / 2 + 14
    sk.on(L + 0.2)
    sk.at(t0 + 0.15)
    a, b = labels
    K.label(sk, a, x0 + 40, ym, size=38, anchor='lm')
    K.label(sk, b, x1 - 40, ym, size=38, anchor='rm')
    la = x0 + 70 + K.tw(a.upper(), 38, 'serif', 38 * 0.16)
    lb = x1 - 80 - K.tw(b.upper(), 38, 'serif', 38 * 0.16)
    sk.at(t0 + 0.2)
    sk.add(seg((la, ym), (lb, ym), 30), w=2.0, a=0.85, dur=0.3)
    for x in (la, lb):
        sk.add(seg((x, ym - 12), (x, ym + 12), 3), w=2.0, a=0.85, dur=0.05)
    band = rect(la, ym - 9, lb, ym + 9)
    n = 28
    for i in range(n):
        xa = la + (lb - la) * i / n
        sk.items.append(('s', np.array([(xa + 2, ym + 8), (xa + (lb - la) / n + 4, ym - 8)]), 1.6, 0.6, L + 0.3,
                         band_t + band_d * i / n, 0.05))
    sk.on(L + 0.4)
    sk.at(band_t + band_d * 0.5)
    K._text(sk, note, (la + lb) / 2, y0 + 32, size=46, font='serif_i', a=0.95, dur=0.4)


def s_2002(S):
    sk = S.sk
    sk.cork = False
    t_4 = S.t(TM.w(20, 'four centuries'))
    t_n = S.t(TM.w(20, 'nobody in Greece'))
    SB.set_citadel(sk, 'wide', state='after', tod='day', pre=True)
    ch2_strip(sk, (280, 850, 1640, 1012), t_4 - 0.4, ('c. 1200 BCE', 'c. 800 BCE'), t_4, 1.4,
              'about 400 years: no writing in Greece (as far as we know)')
    S.cam = ch2_fcam([(0.0, (1.12, 1060, 420)), (t_4 - 0.6, (1.06, 1000, 500)), (S.dur, (1.02, 970, 540))])


# ------------------------------------------------------------------- Ugarit (2101, 2102, 2201, 2202)
def s_2101(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('ugarit'), note=False)
    t_u = S.t(TM.w(21, 'Ugarit'))
    B.pin(sk, 'ugarit', t_u - 0.2)
    S.cam = ch2_cam([(0.0, (1.9, 760, 470)), (t_u - 0.3, (2.05, 1230, 540)), (S.dur, (2.3, 1280, 560))])


def _town(sk, x0, x1, y, s=1.0, seed=0):
    """a small walled town on a low mound, seen from afar (pre-drawn by the caller)"""
    rng = np.random.default_rng(seed)
    mound = smooth((x0 - 50, y + 16), (x0 + (x1 - x0) * 0.25, y - 26 * s), (x0 + (x1 - x0) * 0.7, y - 36 * s),
                   (x1 + 50, y + 16))
    ridge(sk, [tuple(p) for p in mound[::max(1, len(mound) // 6)]], col=SAGE, wa=0.3, w=1.8, base=y + 4, shade=0.2,
          a=0.75)
    my = lambda x: float(np.interp(x, mound[:, 0], mound[:, 1]))
    for x in np.arange(x0 + 10, x1 - 10, 26 * s):
        w_ = rng.uniform(20, 32) * s
        h_ = rng.uniform(16, 30) * s
        by = my(x) + 5
        Bx = rect(x, by - h_, x + w_, by)
        sk.occ(Bx)
        ln(sk, closed(Bx), w=1.3, a=0.8)
        wash(sk, Bx, PLASTER, 0.42)
        wash(sk, rect(x + w_ * 0.6, by - h_, x + w_, by), UMBERW, 0.2, k=1)
    return my


def ch2_walls(sk):
    """the view from Ugarit's walls at dusk (pre-drawn): the sea to the left, the coast and the inland plain with two
    small towns to the right, the parapet across the foreground. Returns anchors."""
    i0 = len(sk.items)
    sk.at(-1)
    yh = 470
    sk.on(0)
    soft_band(sk, -60, 1980, -60, yh + 10, DUSK, 0.42, n=3, amp=24, seed=3, delay=0.0)
    sea_(sk, -60, 1180, yh, 860, a=0.7, wa=0.3)
    sk.on(1)
    ridge(sk, [(1000, yh - 6), (1300, yh - 50), (1600, yh - 80), (1980, yh - 60)], col=OLIVE, wa=0.22, w=1.8, base=900,
          shade=0.15, a=0.5)
    sk.on(2)
    land = smooth((860, 900), (1000, 700), (1120, 560), (1300, 505), (1600, 490), (1980, 500))
    body = np.vstack([land, [(1980, 1000), (980, 1000)]])
    sk.occ(body)
    wash(sk, body, SAGE, 0.32)
    pen(sk, land, 2.4)
    for k in range(4):
        sk.add(land[:len(land) // 2] + (-16 - 14 * k, 6 + 4 * k), w=1.0, a=0.3 - 0.05 * k)
    sk.on(3)
    towns = []
    for (xa, xb, y, sc, sd) in ((1330, 1520, 560, 1.0, 1), (1660, 1800, 520, 0.8, 2)):
        _town(sk, xa, xb, y, sc, sd)
        towns.append(((xa + xb) / 2, y - 30 * sc))
    for (x, y, r) in ((1240, 640, 26), (1580, 650, 22), (1860, 600, 20)):
        bush(sk, x, y, r=r, a=0.7, wa=0.35)
    # the parapet: dressed stone, a ledge
    sk.on(8)
    top = 820
    P = rect(-60, top, 1980, 1140)
    sk.occ(P)
    wash(sk, P, (196, 176, 146), 0.5)
    pen(sk, seg((-60, top), (1980, top), 40), 3.0)
    ln(sk, seg((-60, top + 34), (1980, top + 34), 40), w=1.8, a=0.7)
    wash(sk, rect(-60, top, 1980, top + 34), CREAMW, 0.3, k=1)
    rng = np.random.default_rng(6)
    for j, y in enumerate((top + 34, top + 140, top + 246)):
        x = -60 + (j % 2) * 120
        while x < 1980:
            w_ = rng.uniform(200, 280)
            ln(sk, seg((x, y), (x, y + 106), 4), w=1.6, a=0.65)
            x += w_
        ln(sk, seg((-60, y + 106), (1980, y + 106), 40), w=1.6, a=0.65)
    soft_band(sk, -60, 1980, top + 40, 1140, UMBERW, 0.18, n=2, amp=10, seed=8, delay=0.0)
    for k in range(i0, len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    return dict(towns=towns, top=top, yh=yh)


def ch2_smoke(u, x, y, h, k, seed=0, L=7.0, w0=16.0, a=0.28):
    """a smoke column rising and leaning in the wind (dynamic, a soft continuous plume); k 0..1 its height so far"""
    if k <= 0.02:
        return []
    n = 16
    pts_l, pts_r = [], []
    for i in range(n + 1):
        f = i / n * k
        yy = y - h * f
        xx = x + 70 * f * f + 7 * math.sin(u * 0.9 + 3 * f + seed)
        r = w0 * (0.6 + 2.6 * f) * (1 + 0.12 * math.sin(u * 1.3 + 9 * f + seed))
        pts_l.append((xx - r, yy))
        pts_r.append((xx + r, yy))
    top = pts_r[-1]
    cap = arc((pts_l[-1][0] + top[0]) / 2, top[1], (top[0] - pts_l[-1][0]) / 2, (top[0] - pts_l[-1][0]) / 3, 0, -180, 10)
    P = np.vstack([np.array(pts_l), cap[::-1] if cap[0][0] < cap[-1][0] else cap, np.array(pts_r[::-1])])
    return [('w', P, SMOKE, a, L), ('w', P[: len(P) // 2 + 4], SMOKE, a * 0.6, L + 0.01)]


def s_2102(S):
    sk = S.sk
    sk.cork = False
    t_let = S.t(TM.w(21, 'letters survive'))
    t_sh = S.t(TM.w(21, 'enemy ships'))
    t_to = S.t(TM.w(21, 'towns'))
    t_fi = S.t(TM.w(21, 'on fire'))
    an = ch2_walls(sk)
    # a clay letter on the ledge, its tag
    ta = PB.tablet_cuneiform(sk, 420, 800, s=0.95, t0=-1, pre=True, layer=20)
    tx, ty = ta['tag']
    B.tag(sk, 'D', tx - 60, ty + 150, t0=S.t(TM.w(21, 'Its last')) + 0.3, tie=(tx, ty), s=0.95)
    sails = [(420, 466, 0.42), (560, 468, 0.5), (700, 465, 0.46), (300, 467, 0.36), (820, 468, 0.4)]
    import fx
    tmp = Sketch(77)
    tmp.at(-5)
    fx.ship_glyph(tmp, 0, 0, s=1.0, f=1, kind='galley', sail=True)
    glyph = ink2.at_time(tmp.items, 1e9)

    def dyn(u):
        out = []
        for i, (x, y, sc) in enumerate(sails):
            k = ss((u - (t_sh + 0.25 * i)) / 0.7)
            if k <= 0:
                continue
            xx = x + 4 * (u - t_sh)
            for it in glyph:   # the ship rises over the horizon: scaled up from the waterline
                P = np.asarray(it[1], float) * (sc, sc * k) + (xx, y)
                if it[0] == 's':
                    out.append(('s', P, it[2] * sc ** 0.5, it[3], 1.5))
                elif it[0] == 'w':
                    out.append(('w', P, (100, 84, 70), 0.7, 1.5))
                else:
                    out.append((it[0], P, it[2], 1.5))
        for i, (x, y) in enumerate(an['towns']):
            k = ss((u - (t_fi - 0.4 + 0.5 * i)) / 3.0)
            if k > 0:
                f = 0.8 + 0.2 * math.sin(u * 8 + i)
                out.append(('w', ellpoly(x, y + 10, 70, 26, 20), FIRE_W, 0.45 * k * f, 3.5))
                out += ch2_smoke(u, x - 10, y, 260, k, seed=i, L=3.6, w0=14)
        return out
    S.dyn = dyn
    ch2_hand(sk, 'ships sighted', 560, 400, t_sh + 0.4, size=44, a=0.85, L=8.5)
    ch2_hand(sk, 'towns set on fire', 1560, 400, t_fi, size=44, a=0.85, L=8.5)
    ch2_caps(sk, "Ugarit's last letters (our paraphrase)", 130, 92, 0.4, size=36, a=0.92, anchor='lm', L=9)
    S.cam = ch2_fcam([(0.0, (1.5, 560, 720)), (t_let + 0.4, (1.45, 600, 700)), (t_sh - 0.2, (1.05, 880, 560)),
                      (t_to - 0.3, (1.08, 1000, 550)), (S.dur, (1.3, 1420, 560))])


def s_2201(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_ugarit(sk, 'empty', tod='dusk', pre=True)
    cx, cy = an['city']
    t_d = S.t(TM.w(22, 'destroyed'))
    S.night = lambda u: 0.22 + 0.2 * ss(u / 3.0)

    def dyn(u):
        k = 0.55 + 0.45 * ss(u / 2.5)
        out = []
        f = 0.85 + 0.15 * math.sin(u * 7.7)
        out.append(('w', ellpoly(cx, cy, 330, 70, 30), FIRE_W, 0.38 * k * f, 3.5))
        out.append(('w', ellpoly(cx, cy, 300, 90, 30), ink2.GLOW, 0.6 * k * f, 3.5))
        for i, x in enumerate((cx - 200, cx - 60, cx + 90, cx + 220)):
            out += ch2_smoke(u, x, cy - 30, (240, 330, 280, 200)[i], min(1.0, 0.5 + u / 6), seed=i * 3, L=3.7,
                             w0=(18, 26, 20, 16)[i], a=(0.16, 0.22, 0.18, 0.14)[i])
        return out
    S.dyn = dyn
    ch2_caps(sk, 'Ugarit, about 1190 BCE', 130, 92, 0.3, size=40, a=0.95, anchor='lm', L=20)
    ch2_hand(sk, 'empty moorings', 1260, 560, t_d - 1.2, size=44, a=0.85, L=20)
    S.cam = ch2_fcam([(0.0, (1.0, 960, 560)), (S.dur, (1.12, 840, 560))])


def ch2_rubble(sk, seed=12):
    """a field of rubble (pre-drawn): ash and earth, scattered stones, two broken wall stubs, weeds"""
    i0 = len(sk.items)
    sk.at(-1)
    rng = np.random.default_rng(seed)
    sk.on(0)
    wash(sk, rect(-60, -60, 1980, 1140), (190, 170, 140), 0.36)
    soft_band(sk, -60, 1980, -60, 380, UMBERW, 0.16, n=2, amp=30, seed=2, delay=0.0, down=True)
    soft_band(sk, -60, 1980, 500, 900, ASH, 0.14, n=2, amp=40, seed=5, delay=0.0)
    sk.on(1)
    for (x0, x1, y, h) in ():
        P = np.array([(x0, y), (x0 + 60, y - h), (x0 + 200, y - h + 20), (x0 + 260, y - h * 0.6), (x1 - 80, y - h * 0.7),
                      (x1, y)])
        sk.occ(P)
        wash(sk, P, (178, 150, 116), 0.45)
        pen(sk, P, 2.2)
        for yy in np.arange(y - h + 30, y, 34):
            ln(sk, seg((x0 + 20, yy), (x1 - 20, yy + 4), 10), w=1.2, a=0.45)
    sk.on(2)
    for i in range(70):
        x, y = rng.uniform(-40, 1960), rng.uniform(260, 1100)
        if abs(x - 900) < 300 and abs(y - 560) < 180:
            continue
        r = rng.uniform(10, 34) * (0.6 + 0.6 * (y - 260) / 840)
        P = K._rpoly(x, y, r, r * 0.65, rng, n=7, jit=0.22)
        sk.occ(P)
        wash(sk, P, (182, 164, 140), 0.5)
        sk.add(K._close(P), w=1.5, a=0.8, wob=0.3, dur=0.01)
        sk.add(P[2:5] + (1.5, 2.5), w=1.2, a=0.35, dur=0.01)
    for i in range(16):
        x, y = rng.uniform(0, 1920), rng.uniform(300, 1060)
        sk.add(poly((x - 6, y), (x - 2, y - 14), (x + 1, y), (x + 5, y - 11), (x + 8, y)), w=1.2, a=0.6, dur=0.01)
    for k in range(i0, len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)


def s_2202(S):
    sk = S.sk
    sk.cork = False
    t_nm = S.t(TM.w(22, 'carries a name'))
    t_nv = S.t(TM.w(22, 'never a city'))
    ch2_rubble(sk)
    x, y, sc = 960, 520, 2.3
    PB.arrowheads(sk, x, y, s=sc, t0=-1, pre=True, layer=20)
    tangs = [(-98.2, -11.0), (-78.8, 18.4), (-58.7, 47.4), (-37.7, 76.1)]
    hang = [(520, 720), (650, 760), (780, 790), (910, 800)]
    for i, ((tx, ty), (hx, hy)) in enumerate(zip(tangs, hang)):
        ch2_blank_tag(sk, hx, hy, S.t(TM.w(22, 'Arrowheads')) + 0.2 + 0.35 * i, tie=(x + tx * sc, y + ty * sc), s=0.85)
    ch2_hand(sk, 'no names', 1240, 760, t_nm + 0.2, size=48, a=0.85, L=24)
    S.cam = ch2_fcam([(0.0, (1.5, 820, 620)), (t_nv - 0.3, (1.35, 860, 600)), (S.dur, (1.0, 960, 540))])


# ------------------------------------------------------------------- Hattusa (2301, 2302, 2401, 2402)
def s_2301(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('hattusa'))
    t_h = S.t(TM.w(23, 'Hattusa'))
    B.pin(sk, 'hattusa', t_h - 0.2)
    t_c = S.t(TM.w(23, 'capital')) + 0.1
    ch2_hand(sk, 'capital of', 1278, 312, t_c, size=38, a=0.85, anchor='lm', L=5.8)
    ch2_hand(sk, 'the Hittites', 1278, 352, t_c + 0.15, size=38, a=0.85, anchor='lm', L=5.8)
    S.cam = ch2_cam([(0.0, (2.1, 1290, 520)), (t_h - 0.2, (2.0, 1250, 330)), (S.dur, (2.35, 1246, 310))])


def s_2302(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_hattusa(sk, 'gate', tod='haze', pre=True)
    t_cl = S.t(TM.w(23, 'looked closely'))
    fk = lambda u: ss(u / 3.0)
    S.night = lambda u: 0.12 + 0.3 * fk(u)

    def dyn(u):
        k = fk(u)
        out = []
        # the glow runs along the walls from both ends toward the gate, smoke rising behind them
        spans = [(-40, 390, 366, 0), (380, 700, 206, 1), (1220, 1545, 206, 1), (1530, 1960, 366, 0)]
        for i, (xa, xb, y, d) in enumerate(spans):
            ki = ss((u - 0.5 * d) / 1.6) * k
            if ki <= 0.02:
                continue
            xs = np.linspace(xa, xb, 30)
            h = 130 * ki
            env_ = np.sin(np.pi * np.clip((xs - xa) / (xb - xa), 0, 1)) ** 0.6
            if xa < 0:
                env_ = np.where(xs < (xa + xb) / 2, 1.0, env_)
            if xb > 1920:
                env_ = np.where(xs > (xa + xb) / 2, 1.0, env_)
            wav = 0.5 + 0.3 * np.sin(xs / 53.0 + u * 2.3 + i) + 0.2 * np.sin(xs / 19.0 - u * 4.1)
            topl = np.stack([xs, y - h * env_ * wav], 1)
            P = np.vstack([topl, [(xb, y + 20), (xa, y + 20)]])
            f = 0.85 + 0.15 * math.sin(u * 7.0 + i)
            out.append(('w', P, FIRE_W, 0.42 * ki * f, 0.5))
            out.append(('w', P, ink2.GLOW, 0.6 * ki * f, 0.5))
            out += ch2_smoke(u, (xa + xb) / 2, y - 30, 300, ki, seed=i * 2, L=0.6, w0=22, a=0.18)
        return out
    S.dyn = dyn
    m0 = B._mark(sk)
    ch2_caps(sk, 'Hattusa, capital of the Hittite empire', 130, 92, 0.3, size=36, a=0.95, anchor='lm', L=20)
    B.remove(sk, B._handle(sk, m0), t_cl - 0.9, 0.5)
    S.cam = ch2_fcam([(0.0, (1.0, 960, 540)), (t_cl - 0.3, (1.03, 960, 545)), (S.dur, (1.7, 960, 600))])


def _dotted_box(sk, x, y, w, h, d, t, a=0.6):
    """the dotted outline of a chest that is no longer there (a box in light perspective)"""
    P = [(x, y), (x + w, y), (x + w, y - h), (x, y - h), (x, y)]
    dashed(sk, np.array(P, float), dash=10, gap=8, w=1.8, a=a, dur=0.3)
    dashed(sk, np.array([(x, y - h), (x + d, y - h - d * 0.5), (x + w + d, y - h - d * 0.5), (x + w, y - h)], float),
           dash=10, gap=8, w=1.8, a=a, dur=0.2)
    dashed(sk, np.array([(x + w + d, y - h - d * 0.5), (x + w + d, y - d * 0.5), (x + w, y)], float), dash=10, gap=8,
           w=1.8, a=a, dur=0.2)


def s_2401(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_hattusa(sk, 'hall', pre=True)
    S.night = an.get('night', 0.34)
    t_v = S.t(TM.w(24, 'the valuables'))
    t_r = S.t(TM.w(24, 'official records'))
    sk.on(6)
    sk.at(t_v)
    _dotted_box(sk, 620, 905, 150, 80, 40, t_v)
    sk.at(t_v + 0.3)
    _dotted_box(sk, 1100, 930, 180, 90, 44, t_v)
    for (x, y, r) in ((1420, 900, 34), (1480, 930, 30)):
        sk.at(t_v + 0.5)
        dashed(sk, ell(x, y - r * 1.6, r, r * 1.6, 90, 0), dash=9, gap=7, w=1.8, a=0.6, dur=0.3)
    ch2_hand(sk, 'valuables gone', 700, 1005, t_v + 0.3, size=44, a=0.85, L=7)
    # records: the dotted shapes of tablet baskets that stood by the far wall
    sk.on(6.2)
    for i, x in enumerate((1290, 1360, 1430)):
        sk.at(t_r - 0.2 + 0.15 * i)
        dashed(sk, np.array([(x - 24, 850), (x - 30, 812), (x + 30, 812), (x + 24, 850), (x - 24, 850)], float),
               dash=7, gap=6, w=1.7, a=0.6, dur=0.15)
    ch2_hand(sk, 'records gone', 1300, 1005, t_r + 0.2, size=44, a=0.85, L=7)
    # a single dropped bead
    sk.on(6.3)
    sk.at(0.6)
    sk.inkfill(ellpoly(880, 965, 10, 8, 12), a=0.85)
    sk.wash(ellpoly(880, 965, 14, 11, 12), (62, 110, 150), 0.7)
    B.tag(sk, 'E', 790, 650, t0=0.4, s=0.95)
    S.cam = ch2_fcam([(0.0, (1.14, 800, 640)), (S.dur, (1.14, 1120, 640))])


def s_2402(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_hattusa(sk, 'hall', pre=True)
    t_fl = S.t(TM.w(24, 'flames came'))
    fk = lambda u: ss((u - (t_fl - 2.2)) / 2.6)
    S.night = lambda u: 0.34 + 0.24 * fk(u)

    def dyn(u):
        k = fk(u)
        if k <= 0.01:
            return []
        out = []
        for i, (x, y) in enumerate(an['doors']):
            f = 0.82 + 0.18 * math.sin(u * 8.3 + i * 2)
            out.append(('w', rect(x - 46, y - 190, x + 46, y), FIRE_W, 0.55 * k * f, 4.8))
            out.append(('w', rect(x - 46, y - 190, x + 46, y), ink2.GLOW, 0.9 * k * f, 4.8))
            fan = np.array([(x - 46, y), (x + 46, y), (x + 46 + 120 * k, y + 260 * k), (x - 46 - 120 * k, y + 260 * k)])
            out.append(('w', fan, FIRE_W, 0.25 * k * f, 4.8))
            out.append(('w', fan, ink2.GLOW, 0.45 * k * f, 4.8))
        return out
    S.dyn = dyn
    ch2_hand(sk, 'nothing inside', 960, 960, S.t(TM.w(24, 'largely empty')), size=48, a=0.85, L=7)
    S.cam = ch2_fcam([(0.0, (1.06, 960, 600)), (S.dur, (1.3, 960, 650))])


# ------------------------------------------------------------------- the question, Troy, Egypt (2501-2702)
Q_RECT = (1060, 345, 1440, 485)


def ch2_question(sk, t0, pre=False):
    """the question card pinned under Hattusa, written in pencil and underlined twice"""
    m0 = B._mark(sk)
    T = -1.0 if pre else t0
    ch2_paper(sk, Q_RECT, T, L=14.0, seed=11)
    B._pin_sprite(sk, (Q_RECT[0] + Q_RECT[2]) / 2, Q_RECT[1] + 18, T + 0.1, s=0.8, L=68.0)
    cx = (Q_RECT[0] + Q_RECT[2]) / 2
    ch2_hand(sk, 'Who empties a capital', cx, Q_RECT[1] + 52, T + 0.25, size=40, a=0.92, L=14.5)
    ch2_hand(sk, 'before it burns?', cx, Q_RECT[1] + 96, T + 0.7, size=40, a=0.92, L=14.5)
    for k in range(2):
        ch2_pencil(sk, smooth((cx - 140, Q_RECT[1] + 120 + 7 * k), (cx, Q_RECT[1] + 123 + 7 * k),
                              (cx + 140, Q_RECT[1] + 119 + 7 * k)), T + 1.2 + 0.25 * k, dur=0.25, w=2.2, a=0.7, L=14.6)
    if pre:
        B._make_pre(sk, m0)


def s_2501(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('troy'))
    t_hold = S.t(TM.w(25, 'Hold on'))
    t_one = S.t(TM.w(25, 'one of our four'))
    t_not = S.t(TM.w(25, 'not the one'))
    ch2_question(sk, 0.1)
    # the lamp low at the upper left: the suspect cards' shadows lengthen; the grain card's falls longest
    L0 = sk.layer
    sk.on(6.6)
    for n, ln_ in ((1, 34), (2, 30), (3, 120), (4, 44)):
        x0, y0, x1, y1 = B.card_rect(n)
        for j in range(3):
            d = ln_ * (j + 1) / 3
            P = np.array([(x1, y0 + 20), (x1 + d, y0 + 20 + d * 0.55), (x1 + d, y1 + d * 0.55), (x0 + d * 0.6, y1 + d * 0.55),
                          (x0, y1)], float)
            sk.items.append(('w', P, B.SHADOW_W, 0.26, sk.layer, t_one + 0.3 + 0.7 * j, 1.0))
    sk.on(L0)
    S.cam = ch2_cam([(0.0, (2.25, 1250, 400)), (t_hold - 0.2, (2.1, 1240, 410)), (t_one + 1.0, (1.0, 960, 540)),
                     (t_not - 0.3, (1.0, 960, 540)), (S.dur, (1.6, 1560, 400))])


def ch2_troy(sk):
    """Troy (pre-drawn): a walled hill above the strait, ships far below on the water, smoke on the walls"""
    sk.at(-1)
    sk.on(0)
    soft_band(sk, -60, 1980, -60, 520, DUSK, 0.32, n=3, amp=24, seed=6, delay=0.0)
    sk.on(1)
    ridge(sk, [(-40, 420), (500, 380), (1100, 410), (1960, 370)], col=OLIVE, wa=0.22, w=2.0, base=470, shade=0.1, a=0.5)
    sk.add(seg((-40, 470), (1960, 470)), w=2.0, a=0.6)
    wash(sk, rect(-40, 470, 1960, 600), SEA, 0.32)
    for k in range(5):
        y = 490 + 22 * k
        sk.add(seg((100 + 90 * k, y), (420 + 120 * k, y)), w=1.0, a=0.35)
        sk.add(seg((1100 - 60 * k, y + 6), (1500 + 50 * k, y + 6)), w=1.0, a=0.35)
    import fx
    for (x, y, sc) in ((420, 520, 0.7), (980, 540, 0.85), (1420, 515, 0.6)):
        fx.ship_glyph(sk, x, y, s=sc, f=1 if x < 900 else -1, kind='galley', sail=True)
    sk.on(3)
    hill = smooth((-40, 760), (300, 700), (620, 560), (900, 520), (1240, 540), (1560, 640), (1960, 700))
    body = np.vstack([hill, [(1960, 1140), (-40, 1140)]])
    sk.occ(body)
    wash(sk, body, SAGE, 0.38)
    pen(sk, hill, 2.8)
    hy = lambda x: float(np.interp(x, hill[:, 0], hill[:, 1]))
    sk.on(4)
    xs = np.linspace(560, 1360, 24)
    top = np.stack([xs, [hy(x) - 110 for x in xs]], 1)
    bot = np.stack([xs, [hy(x) + 30 for x in xs]], 1)
    SB._cyclopean(sk, np.vstack([top, bot[::-1]]), size=44, seed=9, a=0.8, wa=0.45)
    pen(sk, top, 2.6)
    for (x, w, h) in ((760, 120, 60), (930, 170, 80), (1130, 110, 50)):
        y = hy(x + w / 2) - 110
        P = rect(x, y - h, x + w, y)
        sk.occ(P)
        ln(sk, closed(P), w=2.0)
        wash(sk, P, PLASTER, 0.4)
        SB._soot(sk, P, a=0.45, seed=int(x))
    for (x, h) in ((900, 300), (1100, 240)):
        SB._smoke_column(sk, x, hy(x) - 180, h=h, w0=22, a=0.3, seed=int(x))


def s_2601(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('troy'))
    t_p = S.t(TM.w(26, 'goes on'))
    t_st = S.t(TM.w(26, 'the straits'))
    t_bs = S.t(TM.w(26, 'Black Sea'))
    t_c = S.t(TM.w(26, 'the city of Troy'))
    B.pin(sk, 'troy', t_p - 0.1)
    route = smooth(B.pin_xy('troy'), (858, 266), (926, 242), (975, 215), (1004, 182))
    sk.on(3.8)
    sk.at(t_st)
    dashed(sk, route, dash=10, gap=7, w=2.2, a=0.65, dur=max(0.5, t_bs - t_st))
    end = route[-1]
    ch2_pencil(sk, poly(end + (-14, 4), end, end + (2, 15)), t_bs, dur=0.12, w=2.2, a=0.65, L=3.8)
    ch2_hand(sk, 'to the Black Sea', 1030, 178, t_bs, size=38, a=0.85, anchor='lm', L=5.8)
    ch2_inset(sk, ch2_troy, (880, 330, 1250, 0), t_c - 0.1, dur=1.0, L=12.0, seed=31, caption='Troy')
    S.cam = ch2_cam([(0.0, (2.3, 860, 330)), (t_bs + 0.4, (2.0, 930, 300)), (t_c + 1.0, (1.75, 980, 400)),
                     (S.dur, (1.82, 990, 410))])


def s_2602(S):
    sk = S.sk
    ch2_board(sk, pins=ch2_pins_upto('egypt'))
    t_l = S.t(TM.w(26, 'leave it alone'))
    x, y = B.pin_xy('troy')
    ch2_pencil(sk, ell(x - 40, y, 112, 54, 160, 22), S.t(TM.w(26, 'We will pin')) + 0.3, dur=0.6, w=2.6, a=0.7, L=5.9)
    ch2_hand(sk, 'later', x - 70, y - 82, t_l, size=54, a=0.9, L=5.9)
    S.cam = ch2_cam([(0.0, (2.6, 850, 300)), (S.dur, (3.0, 830, 315))])


WALL_RECT = (985, 590, 1235, 0)
NOTE_RECT = (540, 118, 940, 196)


def ch2_tail(sk, t0=0.0, pre=False, t_note=None, t_wall=None, t_line=None):
    """what p27 adds after the lapis pin: the count note, the sketch of the temple wall and the pencil line to it"""
    m0 = B._mark(sk)
    tn = -1.0 if pre else (t_note if t_note is not None else t0)
    ch2_paper(sk, NOTE_RECT, tn, L=14.0, seed=13)
    B._pin_sprite(sk, NOTE_RECT[0] + 20, NOTE_RECT[1] + 18, tn + 0.1, s=0.75, L=68.0)
    ch2_hand(sk, '6 scenes, 1 survivor', (NOTE_RECT[0] + NOTE_RECT[2]) / 2 + 12, NOTE_RECT[1] + 42, tn + 0.2, size=42,
             a=0.92, L=14.5)
    tw_ = -1.0 if pre else (t_wall if t_wall is not None else t0)
    box = ch2_inset(sk, lambda k: SB.set_thebes_wall(k, 'text', tod='raking', pre=True), WALL_RECT, tw_, dur=0.8,
                    pre=pre, L=12.5, seed=41, caption='the witness')
    tl = -1.0 if pre else (t_line if t_line is not None else t0)
    ex, ey = B.pin_xy('egypt')
    ch2_pencil(sk, smooth((ex - 4, ey - 20), (ex - 6, ey - 50), ((box[0] + box[2]) / 2 - 10, box[3] + 60)), tl, dur=0.35,
               w=2.2, a=0.65, L=12.4)
    if pre:
        B._make_pre(sk, m0)


def s_2701(S):
    sk = S.sk
    ch2_board(sk, pins=PIN_ORDER, note=False, label=False)
    t_p = S.t(TM.w(27, 'one more pin'))
    t_a = S.t(TM.w(27, 'attacked'))
    t_s = S.t(TM.w(27, 'Egypt survived'))
    B.pin(sk, 'egypt', t_p + 0.2)
    ex, ey = B.pin_xy('egypt')
    xa, xs, ws, yn = ch2_egypt_xy()
    ch2_hand(sk, 'attacked,', xa, yn, t_a, size=40, a=0.9, anchor='lm', L=5.9)
    ch2_hand(sk, 'survived', xs, yn, t_s + 0.3, size=40, a=0.9, anchor='lm', L=5.9)
    ch2_pencil(sk, seg((xs, yn + 22), (xs + ws, yn + 22), 8), t_s + 0.7, dur=0.25, w=2.2, a=0.7, L=5.9)
    S.cam = ch2_cam([(0.0, (2.0, 1060, 760)), (t_p + 0.3, (2.2, 1080, 830)), (S.dur, (2.3, 1085, 840))])


def ch2_egypt_xy():
    ex, ey = B.pin_xy('egypt')
    wa = K.tw('attacked,', 40, 'hand')
    ws = K.tw('survived', 40, 'hand')
    xa = ex - (wa + ws + 16) / 2
    return xa, xa + wa + 16, ws, ey + 56


def ch2_egypt_notes(sk):
    ex, ey = B.pin_xy('egypt')
    m0 = B._mark(sk)
    xa, xs, ws, yn = ch2_egypt_xy()
    ch2_hand(sk, 'attacked,', xa, yn, -1, size=40, a=0.9, anchor='lm', L=5.9)
    ch2_hand(sk, 'survived', xs, yn, -1, size=40, a=0.9, anchor='lm', L=5.9)
    ch2_pencil(sk, seg((xs, yn + 22), (xs + ws, yn + 22), 8), -1, dur=0.0, w=2.2, a=0.7, L=5.9)
    B._make_pre(sk, m0)


def s_2702(S):
    sk = S.sk
    ch2_board(sk, pins=PIN_ORDER + ('egypt',))
    ch2_egypt_notes(sk)
    t_6 = S.t(TM.w(27, 'Six scenes'))
    t_o = S.t(TM.w(27, 'the only one'))
    ch2_tail(sk, t_note=t_6 - 0.1, t_wall=t_o - 0.6, t_line=t_o + 0.2)
    S.cam = ch2_cam([(0.0, (1.45, 1010, 700)), (t_6 + 0.6, (1.0, 960, 540)), (t_o - 0.5, (1.0, 960, 540)),
                     (S.dur, (1.3, 1140, 650))])


# ------------------------------------------------------------------- the audit (2801-2902)
BOOK_RECT = (480, 630, 905, 935)


def ch2_claim_points(n=147, seed=7):
    """n places for the claimed destructions: on land, near the coasts, clear of the six pins, notes and cards"""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    m = B.map_sheet(Sketch(1), pre=True)
    land = unary_union([Polygon(r).buffer(0) for r in m['land'] if len(r) > 3])
    panel = sbox(*B.PROJ.panel).buffer(-12)
    coast = land.boundary.buffer(42).intersection(land.buffer(6)).intersection(panel)
    keep_out = [sbox(*BOOK_RECT).buffer(14), sbox(*NOTE_RECT).buffer(14),
                sbox(WALL_RECT[0], WALL_RECT[1], WALL_RECT[2], 830).buffer(14),
                sbox(900, 900, 1300, 955)]
    for k in PIN_ORDER + ('egypt',):
        x, y = B.pin_xy(k)
        keep_out.append(Point(x, y).buffer(34))
        _, _, txt, (dx, dy, anc), _ = B.PINS[k]
        b = K.text_box_world(txt, x + dx, y + dy, 36, 'serif', anc, 36 * 0.14)
        keep_out.append(sbox(*b).buffer(16))
    bad = unary_union(keep_out)
    region = coast.difference(bad)
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = region.bounds
    pts = []
    tries = 0
    while len(pts) < n and tries < 40000:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not region.contains(Point(x, y)):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 15 ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    return pts


_CLAIMS = {}


def ch2_claims():
    if 'p' not in _CLAIMS:
        P = ch2_claim_points()
        rng = np.random.default_rng(3)
        order = rng.permutation(len(P))
        _CLAIMS['p'] = [P[i] for i in order]
        _CLAIMS['fail'] = set(int(i) for i in rng.choice(len(P), 94, replace=False))
    return _CLAIMS


def ch2_book(sk, t0, pre=False, lines=0, times=None):
    """J. Millek's notebook pinned over the lower left of the map; `lines` of it written (times: one per line)"""
    m0 = B._mark(sk)
    T = -1.0 if pre else t0
    ch2_paper(sk, BOOK_RECT, T, L=14.0, seed=17)
    x0, y0, x1, y1 = BOOK_RECT
    sk.on(14.2)
    sk.at(T + 0.05)
    for k in range(5):
        sk.add(seg((x0 + 26, y0 + 96 + 50 * k), (x1 - 26, y0 + 96 + 50 * k), 12), w=1.0, a=0.22, dur=0.0)
    sk.add(seg((x0 + 70, y0 + 10), (x0 + 70, y1 - 10), 12), w=1.0, a=0.3, dur=0.0)
    B._pin_sprite(sk, (x0 + x1) / 2, y0 + 18, T + 0.1, s=0.8, L=68.0)
    texts = [('J. Millek, 2023', 'serif_i', 42, 0.95), ('153 claimed destructions', 'hand', 36, 0.92),
             ('94: misdated, weak,', 'hand', 36, 0.92), ('or never happened', 'hand', 36, 0.92),
             ('about 6 in 10', 'hand', 42, 0.95)]
    for k in range(lines):
        txt, f, sz, a = texts[k]
        t = -1.0 if pre else (times[k] if times else T + 0.3 + 0.3 * k)
        sk.on(14.5)
        sk.at(t)
        K._text(sk, txt, x0 + 70, y0 + 74 + 50 * k, size=sz, font=f, anchor='lm', a=a, dur=0.35)
        if k == 4:
            ch2_pencil(sk, seg((x0 + 70, y0 + 300), (x0 + 330, y0 + 298), 10), t + 0.3, dur=0.2, w=2.4, a=0.75, L=14.6)
    if pre:
        B._make_pre(sk, m0)


def ch2_full_state(sk):
    """the board after p27 (all pins, Egypt's notes, the count note, the wall sketch)"""
    ch2_board(sk, pins=PIN_ORDER + ('egypt',))
    ch2_egypt_notes(sk)
    ch2_tail(sk, pre=True)


def s_2801(S):
    sk = S.sk
    ch2_full_state(sk)
    t_w = S.t(TM.w(28, 'warning'))

    def fn(v):
        k = ss(v / 3.2)
        x = 1500 - 700 * k
        y = 260 + 260 * k
        a = 0.3 * min(1.0, v / 0.5) * (1 - ss((v - 2.6) / 0.9))
        sc = 1.25 - 0.15 * math.sin(k * math.pi)
        return [('sprite', ('stamp', 'AUDITED'), x, y, sc, -0.12, 0.0, max(0.0, a))]
    B.add_colour(sk, fn, max(0.2, t_w - 1.0), L=90.0)
    S.cam = ch2_cam([(0.0, (1.06, 960, 540)), (S.dur, (1.0, 960, 540))])


def s_2802(S):
    sk = S.sk
    ch2_full_state(sk)
    t_y = S.t(TM.w(28, 'twenty twenty-three'))
    t_n = S.t(TM.w(28, 'a hundred and fifty-three'))
    t_c = S.t(TM.w(28, 'claimed destructions'))
    ch2_book(sk, t_y, lines=1, times=[t_y + 0.4])
    C_ = ch2_claims()
    span = 2.6
    tin = []
    for i, (x, y) in enumerate(C_['p']):
        t = t_n + span * (i / len(C_['p'])) ** 0.8
        tin.append(t)
        B._pin_sprite(sk, x, y, t, s=0.5, L=64.0)
    x0, y0, x1, y1 = BOOK_RECT

    def dyn(u):
        if u < t_n:
            return []
        n = 6 + sum(1 for t in tin if t <= u)
        txt = f'{n} claimed destructions' if n < 153 else '153 claimed destructions'
        pay = dict(txt=txt, x=x0 + 70, y=y0 + 124, size=36, font='hand', anchor='lm', red=False, track=0)
        return [('t', pay, 0.92, 1.0, 14.5)]
    S.dyn = dyn
    S.cam = ch2_cam([(0.0, (1.0, 960, 540)), (t_y + 0.3, (1.3, 820, 700)), (t_n - 0.3, (1.0, 960, 540)),
                     (S.dur, (1.05, 960, 540))])


def ch2_claims_pre(sk, keep='all'):
    """the claimed-destruction pins already on the board; returns {index: handle}"""
    C_ = ch2_claims()
    hs = {}
    for i, (x, y) in enumerate(C_['p']):
        if keep == 'held' and i in C_['fail']:
            continue
        m0 = B._mark(sk)
        B._pin_sprite(sk, x, y, -100.0, s=0.5, L=64.0, drop=False)
        hs[i] = B._handle(sk, m0)
    return hs


def s_2901(S):
    sk = S.sk
    ch2_full_state(sk)
    hs = ch2_claims_pre(sk)
    t_c = S.t(TM.w(29, 'He concluded'))
    t_94 = S.t(TM.w(29, 'ninety-four'))
    t_nv = S.t(TM.w(29, 'never happened'))
    t_6 = S.t(TM.w(29, 'six in every'))
    ch2_book(sk, 0, pre=True, lines=2)
    ch2_book_lines = [t_94, t_nv - 0.3, t_6]
    x0, y0, x1, y1 = BOOK_RECT
    texts = [('94: misdated, weak,', 36), ('or never happened', 36), ('about 6 in 10', 42)]
    for k, ((txt, sz), t) in enumerate(zip(texts, ch2_book_lines)):
        sk.on(14.5)
        sk.at(t)
        K._text(sk, txt, x0 + 70, y0 + 74 + 50 * (k + 2), size=sz, font='hand', anchor='lm', a=0.93, dur=0.35)
    ch2_pencil(sk, seg((x0 + 70, y0 + 300), (x0 + 330, y0 + 298), 10), t_6 + 0.4, dur=0.2, w=2.4, a=0.75, L=14.6)
    fails = sorted(ch2_claims()['fail'])
    rng = np.random.default_rng(9)
    order = rng.permutation(len(fails))
    span = max(1.5, t_6 - t_94 - 0.2)
    for j, oi in enumerate(order):
        i = fails[oi]
        B.remove(sk, hs[i], t_94 + 0.2 + span * j / len(fails), 0.35)
    S.cam = ch2_cam([(0.0, (1.0, 960, 540)), (t_94, (1.02, 950, 550)), (t_6 - 0.2, (1.08, 900, 600)),
                     (S.dur, (1.25, 800, 700))])


def s_2902(S):
    sk = S.sk
    ch2_full_state(sk)
    hs = ch2_claims_pre(sk, keep='held')
    ch2_book(sk, 0, pre=True, lines=5)
    t_k = S.t(TM.w(29, 'keeps'))
    h = B.stamp(sk, 1110, 410, t0=max(0.2, S.t(TM.w(29, 'So our')) + 0.05), ang=-0.12, s=0.85)
    t_hit = h['t_hit']
    for j, (i, hd) in enumerate(sorted(hs.items())):
        B.remove(sk, hd, t_k + 0.2 + 1.2 * j / max(1, len(hs)), 0.4)
    # the six scenes' burns deepen again
    sk.on(4.2)
    for i, k in enumerate(PIN_ORDER):
        x, y = B.pin_xy(k)
        sk.items.append(('w', ellpoly(x, y, 20, 18, 16), B.BURN_IN, 0.35, 4.2, t_k + 1.4 + 0.12 * i, 0.5))
    cam = ch2_cam([(0.0, (1.0, 960, 540)), (S.dur, (1.06, 900, 500))])
    S.cam = B.thump_cam(cam, t_hit, amp=4.0)


# ------------------------------------------------------------------- back to Egypt (3001, 3002)
def s_3001(S):
    sk = S.sk
    ch2_full_state(sk)
    ch2_book(sk, 0, pre=True, lines=5)
    m0 = B._mark(sk)
    B.stamp(sk, 1110, 410, t0=-5, ang=-0.12, s=0.85)
    B._make_pre(sk, m0)
    t_w = S.t(TM.w(30, 'the wall itself'))
    a = B.card_anchor(1, 'br')
    route = smooth((a[0] + 14, a[1] + 6), (470, 560), (560, 628), (760, 646), (WALL_RECT[0] - 16, 690))
    sk.on(15)
    sk.at(t_w - 0.4)
    dashed(sk, route, dash=12, gap=8, w=2.6, a=0.7, dur=1.0)
    end = route[-1]
    ch2_pencil(sk, poly(end + (-16, -12), end, end + (-18, 10)), t_w + 0.6, dur=0.12, w=2.6, a=0.7, L=15)
    S.cam = ch2_cam([(0.0, (2.0, 255, 330)), (t_w - 0.5, (1.9, 300, 360)), (S.dur, (1.2, 760, 520))])


def s_3002(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_thebes_wall(sk, 'text', tod='raking', pre=True)
    S.night = an.get('night', 0.03)
    t_r = S.t(TM.w(30, 'reads a statement'))
    t_s = S.t(TM.w(30, 'slowly'))

    def dyn(u):
        out = []
        # warm low light sliding slowly across the stone
        x = 200 + 90 * u
        out.append(('w', np.array([(x - 260, -40), (x + 80, -40), (x + 380, 1120), (x + 40, 1120)]), GOLDW, 0.16, 9.0))
        # a ruler set beside one column of signs, sliding down as it is read
        if u > t_r - 0.2:
            k = ss((u - (t_r - 0.2)) / 0.6)
            yy = 160 + 180 * ss((u - t_s) / 4.0) if u > t_s else 160
            rx = 1004
            P = np.array([(rx, yy - 40 + (1 - k) * -300), (rx + 40, yy - 40 + (1 - k) * -300),
                          (rx + 40, yy + 560 + (1 - k) * -300), (rx, yy + 560 + (1 - k) * -300)])
            out += [('f', P, 1.0, 10.0), ('w', P, (196, 160, 104), 0.7, 10.0), ('s', K._close(P), 2.0, 0.9, 10.1)]
            for j in range(12):
                ty = P[0][1] + 20 + j * 48
                out.append(('s', np.array([(rx, ty), (rx + (16 if j % 2 else 10), ty)]), 1.6, 0.85, 10.1))
        return out
    S.dyn = dyn
    S.cam = ch2_fcam([(0.0, (1.0, 960, 540)), (t_r, (1.08, 990, 500)), (S.dur, (1.2, 1010, 470))])


def shots(T):
    global TM
    TM = T
    out = [B.file_shot(T.card_start(16), 2)]
    out.append(_shot(T.card_end(16), s_1601, '1601 the board', 1601))
    out.append(_shot(T.w(16, 'Six pins') - 0.25, s_1602, '1602 six pencil rings', 1602))
    out.append(_shot(T.ps(17) - 0.25, s_1701, '1701 pin one: Pylos', 1701))
    out.append(_shot(T.w(17, 'Its scribes') - 0.25, s_1702, '1702 the wiped tablet', 1702))
    out.append(_shot(T.ps(18) - 0.25, s_1801, '1801 the archive burns', 1801))
    out.append(_shot(T.w(18, 'So the only') - 0.25, s_1802, '1802 the final year (tag C)', 1802))
    out.append(_shot(T.ps(19) - 0.25, s_1901, '1901 watchers of the coast', 1901))
    out.append(_shot(T.w(19, 'Some scholars') - 0.25, s_1902, '1902 emergency or routine', 1902))
    out.append(_shot(T.ps(20) - 0.25, s_2001, '2001 pins two and three', 2001))
    out.append(_shot(T.w(20, 'Their palaces') - 0.25, s_2002, '2002 no writing for 400 years', 2002))
    out.append(_shot(T.ps(21) - 0.25, s_2101, '2101 pin four: Ugarit', 2101))
    out.append(_shot(T.w(21, 'Its last') - 0.25, s_2102, '2102 from the walls (tag D)', 2102))
    out.append(_shot(T.ps(22) - 0.25, s_2201, '2201 Ugarit burns, empty moorings', 2201))
    out.append(_shot(T.w(22, 'Arrowheads') - 0.25, s_2202, '2202 arrowheads, blank tags', 2202))
    out.append(_shot(T.ps(23) - 0.25, s_2301, '2301 pin five: Hattusa', 2301))
    out.append(_shot(T.w(23, 'It burned') - 0.25, s_2302, '2302 the gate in firelight', 2302))
    out.append(_shot(T.ps(24) - 0.25, s_2401, '2401 the empty hall (tag E)', 2401))
    out.append(_shot(T.w(24, 'The city appears') - 0.25, s_2402, '2402 firelight reaches the empty hall', 2402))
    out.append(_shot(T.ps(25) - 0.25, s_2501, '2501 the question; the suspects', 2501))
    out.append(_shot(T.ps(26) - 0.25, s_2601, '2601 pin six: Troy', 2601))
    out.append(_shot(T.w(26, 'We will pin') - 0.25, s_2602, '2602 Troy: later', 2602))
    out.append(_shot(T.ps(27) - 0.25, s_2701, '2701 the survivor pin: Egypt', 2701))
    out.append(_shot(T.w(27, 'Six scenes') - 0.25, s_2702, '2702 six scenes, one survivor', 2702))
    out.append(_shot(T.ps(28) - 0.25, s_2801, '2801 the stamp hovers', 2801))
    out.append(_shot(T.w(28, 'In twenty') - 0.25, s_2802, '2802 Millek: 153 claimed', 2802))
    out.append(_shot(T.ps(29) - 0.25, s_2901, '2901 94 of 153', 2901))
    out.append(_shot(T.w(29, 'So our board') - 0.25, s_2902, '2902 AUDITED', 2902))
    out.append(_shot(T.ps(30) - 0.25, s_3001, '3001 the prow card points to Egypt', 3001))
    out.append(_shot(T.w(30, 'Let us go') - 0.25, s_3002, '3002 the wall at Medinet Habu', 3002))
    return out

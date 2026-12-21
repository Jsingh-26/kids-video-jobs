"""Myths in Ink, film 2 (Ragnarok): cards, maps, timelines, tables, the opening title and the end card.

Every function inks into an ink2.Sketch starting at film-local time t0 and is fully drawn by t0 + dur (items are
retimed to fill [t0, t0 + dur]: strokes appear in drawing order, washes bleed in after their lines). Coordinates are
world pixels; a card is laid out for the frame at cam (1, 960, 540) and is built so the camera can drift and push in.

Conventions (plan 5a, 5d)
  - Card furniture: the RUNESTONE BAND (runestone_band), a single ribbon of two parallel ink lines running round the
    card as one closed loop, with a knot at the lower left: just past the corner the bottom run curls up inward,
    loops back over itself and runs on, crossing itself once (fix round 1: no loose stub). The band is EMPTY (no runes,
    no animal head): nothing false is "written". It inks in from the knot.
  - One short accent rule on every card (accent_rule; the accent ink, sk.red, draws MISTLETOE GREEN in this film).
    The accent is used on cards ONLY for that rule and the small leaf of the story timeline / the rebirth table.
  - Quotations: ENGLISH ONLY (Bellows 1923), reference and translator lower right like a footnote, the green rule
    under the reference. The only Old Norse allowed on any card: NORSE_OK (Thokk's 'haldi Hel því er hefir.' and the
    refrain 'Vituð ér enn, eða hvat?'); quote_card / refrain_strip raise ValueError on any other Old Norse line.
  - Lettering: EB Garamond. Minimum sizes at 1080p: quotes Q_MIN 66, labels LBL_MIN 42, references REF_MIN 34
    (SUB_MIN 38 used for italic second lines and references); _text never letters below TEXT_MIN (34; italic 36)
    and inks small lettering that is meant to be read (alpha >= 0.6) at least SMALL_INK dark (fix round 1). Small lettering (< 50 px) appears FAST and whole (FAST_SMALL s),
    because a slow left-to-right wipe of small text read as cut-off words in review.
  - Card spellings: Bellows's (Baldr, Othin, Hoth) inside quotations, plain English forms elsewhere.
  - Fire is ochre/umber wash with ink lines (never accent ink); no blood colour.
  - Each lettering item goes on its own sub-layer (layer + 0.5 + k/1000) so it is lettered inside a small box (fast)
    and sits in front of the drawing it labels.

Public API (all return a dict of anchors unless noted)
  Title-safe (fix round 1)
    safe_cam(cam, boxes, area=SAFE, zmax=None) -> cam(u)   a camera move adjusted so the world boxes stay title-safe
    card_cam(dur, z1=1.045, ...) -> cam(u)                 the card push-in, the band never crossing the frame edge
    safe_xy(txt, x, y, size, font, anchor, cam=None, dur=None) -> (x, y)   a label nudged title-safe for a move
    text_box_world(txt, x, y, size, font, anchor) ; is_title_safe(boxes, cam, dur) ; SAFE, FRAME_IN, BAND_BOX
  Furniture
    runestone_band(sk, rect=CARD_RECT, t0=0, dur=1.6, bw=24, w=2.3, a=1.0, knot=True, wash=0.32)
        -> {'inner': rect inside the band, 'outer': rect, 'band': bw, 'path': centreline Nx2, 'knot': (x, y)}
        (meander_border is kept as an alias with film 1's signature, so ported code gets the band)
    band_strip(sk, x0, x1, y, t0=None, dur=1.0, bw=24)   a straight length of the band (blunt ends), for long strips
    accent_rule(sk, x, y, w=110, t0=None, dur=0.4)       the green rule (red_rule is the same function)
    label(sk, txt, x, y, size=38, ...)        small capitals (never below LBL_MIN)
    caption(sk, txt, x=110, y=990, ...)       lower-third label with a short ink rule
    margin_note(sk, txt, x, y, ...)           italic annotation on a paper halo, optional pointer
  Cards
    chapter_card(sk, numeral, title, t0, dur, border_pre=False);  chapter_shot(start, end, numeral, title) -> myth.Shot
        CHAPTERS = {'I': "Balder's Dreams", ...}
    quote_card(sk, english_lines, ref, translator=TR, t0, dur, highlight=None, note=None, norse=None, marks=None,
               margin=None)     marks: ('snow', 'rain', 'dew') emblems above the text (shot 016); margin: 'H' (140)
    QUOTES: {key: (lines, ref)} every quoted line of the shot list, English only (key = shot number, e.g. '016')
    quote_strip(sk, line, ref, t0, dur, y=930, lift=0.0)    one quote across the lower third over a picture
    refrain_strip(sk, line, ref, t0, dur, norse=None, y=540, ghosts=2)   the refrain, ghosted twice (shots 068, 153)
    map_card(sk, view, t0, dur, labels=True, dots=(), tracks=False, crosses=False, note=None)
        view: 'natl' (North Atlantic) | 'british' (British Isles) | 'irish' (Irish Sea: Gosforth, Isle of Man)
    family_tree(sk, which='loki' | 'baldr', t0, dur, card=True, x=None, y=None)
    timeline(sk, form='history' | 'story' | 'tally', t0, dur, x_from=None, x_to=None, marks=(...), upto=6)
        history form: TL_X(year), TL_MARKS, tl_line, tl_mark, tl_span (world ~3300 px wide)
        story form:   STORY (six emblems; world ~4000 px wide), story_emblem(sk, k, x, y, s)
        tally form:   a full card (shot 058)
    duels_card(sk, t0, dur, n=5, vidar=False, pair_times=None, times=None) ; duel_pair(sk, k, t0) ; duels_add(sk, k, t)
        times={0: t, 1: t, ..., 'vidar': t}: each pair inks exactly when it is named (fix round 1)
    versions_table(sk, kind, t0, dur, rows_revealed=None, card=True)
        kind: 'wolf_sun' (065) | 'steers' (076) | 'snorri' (110) | 'mighty' (143) | 'rebirth' (144)
  Titles
    opening_title(sk, t0, x=96, y=950, lift=0.0)      'Ragnarok / the whole story' (shot 004)
    end_card(sk, t0, dur=3.0, rect=END_RECT, lift=0.0)  'Myths in Ink' / 'Subscribe for more' in the band, right side
  Desk objects (film 1's, kept unchanged for API compatibility: manuscript_leaf, book_volume, book_cover, book_stack,
    ink_tag, balance, papyrus_roll, picture_book, desk ...). NOTE: their seeds/pomegranate draw in accent ink, which
    is green in this film: do not use those two here. The Norse desk (S14) belongs to the sets kit.
"""
import math
import numpy as np
import ink2
from ink2 import (W, H, Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, text_box, HIC)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, WINE, FIRE,
                 EMBER, IRON, GOLDH)

CARD_RECT = (62, 54, 1858, 1026)        # the runestone band's outer edge on a full-frame card
END_RECT = (1090, 130, 1830, 560)       # the end card's panel (right side; YouTube's element goes below it)
# minimum lettering sizes at 1080p (font size): quotes, labels / names, references / glosses
# fix round 1 (critique #7: references and small labels read 6-8 px tall on a phone): every size up a notch, a floor
# in _text itself (TEXT_MIN, whatever a caller asks), and small lettering always in full dark ink
Q_MIN, LBL_MIN, REF_MIN = 66, 42, 34
SUB_MIN = 38      # italic second lines / glosses / references (never under REF_MIN + 4)
TEXT_MIN = 34     # no lettering anywhere is smaller than this (italic: TEXT_MIN + 2)
SMALL_INK = 0.95  # small lettering (< 50 px) meant to be read is inked at least this dark
NOTE_FONT = 'serif_i'
SAFE = (96, 54, 1824, 1026)             # the 5% title-safe area of the screen
FAST_SMALL = 0.14                       # lettering under 50 px appears in this time (quick and whole)
LEAD = 0.1                              # fix round 1 (critique #8): a card's first lettering starts this soon after
#                                         its cut, together with the band (no seconds of empty card)
TR = 'H. A. Bellows (1923)'
REF_SIZE = 42                           # a card's source reference (lower right)
NORSE_OK = ('haldi Hel því er hefir.', 'haldi Hel því er hefir', 'Vituð ér enn, eða hvat?')
_TXT = [0]




# =================================================================== small helpers
def _t(sk, t0):
    if t0 is not None:
        sk.at(t0)
    return sk.t


def _fit(sk, i0, t0, dur, stretch=True, max_stretch=3.0):
    """retime items i0.. so they run from t0 and end at t0 + dur (squeeze, or stretch up to max_stretch)"""
    S = sk.items[i0:]
    if not S or dur is None:
        return
    end = max(it[-2] + it[-1] for it in S)
    span = max(1e-6, end - t0)
    k = dur / span
    if k > 1 and not stretch:
        return
    k = min(k, max_stretch)
    sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - t0) * k, it[-1] * k) for it in S]
    sk.t = t0 + span * k


def _text(sk, txt, x, y, size=40, font='serif', anchor='mm', a=1.0, red=False, dur=None, track=0, adv=0.9):
    """sk.text on its own sub-layer (small render box, in front of its layer). Never smaller than TEXT_MIN (italic
    TEXT_MIN + 2); small lettering meant to be read (a >= 0.6) is inked at least SMALL_INK dark."""
    size = max(size, TEXT_MIN + (2 if font == 'serif_i' else 0))
    if size < 50 and a >= 0.6:
        a = max(a, SMALL_INK)
    if size < 50:      # small lettering appears quickly and whole (review: slow wipes of small text read as cut words)
        dur = FAST_SMALL if dur is None else min(dur, FAST_SMALL)
    if anchor[1] == 'm' and len(txt) > 1:   # centre on a common baseline, not on this text's own ink box
        f = ink2.font(font, size)
        b, r = f.getbbox(txt), f.getbbox('Hxg')
        y += ((b[1] + b[3]) - (r[1] + r[3])) / 2.0
    L = sk.layer
    _TXT[0] = (_TXT[0] + 1) % 450
    sk.on(math.floor(L) + 0.5 + _TXT[0] / 1000.0)
    sk.text(txt, x, y, size=size, font=font, anchor=anchor, a=a, red=red, dur=dur, track=track, adv=adv)
    sk.on(L)
    return sk


def tw(txt, size, font='serif', track=0):
    """lettering width in world px"""
    b = text_box(dict(txt=txt, x=0, y=0, size=size, font=font, anchor='lm', track=track))
    return b[2] - b[0]


def fit_size(txt, size, maxw, font='serif', track_k=0.0):
    """largest size <= size whose lettering fits maxw"""
    s = size
    while s > 10 and tw(txt, s, font, s * track_k) > maxw:
        s -= 1
    return s


def label(sk, txt, x, y, size=38, anchor='mm', a=1.0, red=False, track=None, font='serif', dur=None, min_size=LBL_MIN):
    """small capitals: upper case, letter-spaced (never smaller than min_size: readable on a phone)"""
    size = max(size, min_size)
    tr = size * 0.16 if track is None else track
    return _text(sk, txt.upper(), x, y, size=size, font=font, anchor=anchor, a=a, red=red, track=tr, dur=dur)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _rrect(x0, y0, x1, y1, r, n=6):
    """rounded rectangle as a closed polyline (starts top-left, clockwise)"""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts.append(arc(cx, cy, r, r, a0, a0 + 90, n))
    P = np.vstack(pts)
    return np.vstack([P, P[:1]])


def _rpoly(cx, cy, rx, ry, rng, n=8, jit=0.12, ang=0.0):
    """a slightly irregular rounded polygon (seeds, pebbles)"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) + rng.uniform(0, 0.6)
    r = 1 + rng.uniform(-jit, jit, n)
    P = np.stack([rx * r * np.cos(a), ry * r * np.sin(a)], 1)
    P = smooth(*np.vstack([P, P[:2]]))[:-1]
    if ang:
        P = rot(P, (0, 0), ang)
    return P + (cx, cy)


def _close(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])



# =================================================================== the runestone band
def _resample(P, step=3.0):
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = max(2, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


def _normals(P):
    d = np.gradient(P, axis=0)
    L = np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9
    d = d / L
    return np.stack([-d[:, 1], d[:, 0]], 1)


def _band_path(rect, knot=True, inset=40, r=40):
    """centreline of the ribbon (screen coords): ONE closed loop round the card, no loose ends. knot=True: at the
    lower-left corner the left side runs on down past the corner and turns back in a small round loop outside the
    corner, crossing itself once at the corner point (over there on the way down) and running on along the
    bottom; the path starts at the top of that loop, heading right (fix round 1: the old knot ended in a stub that
    read as an unfinished pipe). knot=False: plain rounded corners.
    Returns (C, rl): the closed centreline and the corner loop's radius (0 without a knot)."""
    x0, y0, x1, y1 = rect
    I = inset
    X0, Y0, X1, Y1 = x0 + I, y0 + I, x1 - I, y1 - I
    if knot:
        # a ribbon curl on the bottom run just past the corner: a prolate cycloid that rises inward, loops back over
        # itself and runs on (one crossing, closed, no ends). The path starts where the curl starts.
        q = I / 40.0
        R, kk = 15.0 * q, 3.0
        xs = X0 + r + 4 * q
        tt = np.linspace(0, 2 * math.pi, 90)
        curl = np.stack([xs + R * (tt + kk * np.sin(tt)), Y1 - R * kk * (1 - np.cos(tt))], 1)
        rl = R * kk
        start = [curl, seg(tuple(curl[-1]), (X1 - r, Y1))]
    else:
        rl = 0.0
        start = [arc(X0 + r, Y1 - r, r, r, 135, 90, 10), seg((X0 + r, Y1), (X1 - r, Y1))]
    pieces = start + [arc(X1 - r, Y1 - r, r, r, 90, 0),
                      seg((X1, Y1 - r), (X1, Y0 + r)), arc(X1 - r, Y0 + r, r, r, 0, -90),
                      seg((X1 - r, Y0), (X0 + r, Y0)), arc(X0 + r, Y0 + r, r, r, -90, -180)]
    if knot:
        pieces += [seg((X0, Y0 + r), (X0, Y1 - r)), arc(X0 + r, Y1 - r, r, r, 180, 90), seg((X0 + r, Y1), (xs, Y1))]
    else:
        pieces += [seg((X0, Y0 + r), (X0, Y1 - r)), arc(X0 + r, Y1 - r, r, r, 180, 135, 10)]
    C = np.vstack([p if i == 0 else p[1:] for i, p in enumerate(pieces)])
    C = _resample(C, 3.0)
    return C, rl


def _xings(A, B):
    """crossing points of two polylines -> list of (point, index in A, index in B)"""
    out = []
    a0, a1 = A[:-1], A[1:]
    for j in range(len(B) - 1):
        q, sq = B[j], B[j + 1] - B[j]
        r_ = a1 - a0
        den = r_[:, 0] * sq[1] - r_[:, 1] * sq[0]
        ok = np.abs(den) > 1e-9
        qp = q - a0
        t = np.where(ok, (qp[:, 0] * sq[1] - qp[:, 1] * sq[0]) / np.where(ok, den, 1), -1)
        u = np.where(ok, (qp[:, 0] * r_[:, 1] - qp[:, 1] * r_[:, 0]) / np.where(ok, den, 1), -1)
        hit = np.where(ok & (t >= 0) & (t < 1) & (u >= 0) & (u < 1))[0]
        for i in hit:
            out.append((a0[i] + r_[i] * t[i], int(i), j))
    return out


def plen_(P):
    return ink2.plen(np.asarray(P, float))


def _runs(mask):
    """index runs [a, b) where mask is True"""
    out, a = [], None
    for i, m in enumerate(mask):
        if m and a is None:
            a = i
        elif not m and a is not None:
            out.append((a, i))
            a = None
    if a is not None:
        out.append((a, len(mask)))
    return out


def runestone_band(sk, rect=CARD_RECT, t0=0.0, dur=1.6, bw=24, w=2.3, a=1.0, knot=True, c=None, inset=None,
                   wash=0.32):
    """The card's ribbon band: two parallel ink lines bw px apart running round rect as ONE closed loop (no loose
    ends). knot=True: the knot at the lower left - just past the corner the bottom run curls up inward, loops back
    over itself and runs on (one crossing, the falling strand over the rising one); fix round 1: the old knot
    ended in a stub that read as an unfinished pipe. Empty: no runes. Inks in from the knot, round the
    card, back through the knot. c: ignored (film 1's meander cell; kept so meander_border calls still work).
    Returns {'inner': rect inside the band (+14 px clearance), 'outer': rect, 'band': bw, 'path': centreline,
    'knot': (x, y) of the crossing}."""
    T0 = _t(sk, t0)
    x0, y0, x1, y1 = rect
    ins = inset if inset is not None else (40 if (x1 - x0) > 900 else 26)
    rc = 40 if ins >= 40 else 28
    C, rl = _band_path(rect, knot, inset=ins, r=rc)
    N = _normals(C)
    h = bw / 2.0
    L0 = math.floor(sk.layer) + 0.4     # the ribbon lies over anything else drawn on the card's layer (a map's frame
    #                                     and sea run under the knot's curl), under the card's lettering (+0.5 ...)
    D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    Lt = D[-1]
    keep = np.ones(len(C), bool)
    P = np.array([x0 + ins, y1 - ins], float)
    patch = None
    if knot:
        nc = int(np.searchsorted(D, Lt * 0.06)) + 2         # the curl is at the start of the path
        A_ = C[:nc]
        xs_ = [(p_, i_, j_) for p_, i_, j_ in _xings(A_, A_) if j_ > i_ + 6]
        if xs_:
            P, ia_, ib_ = xs_[0]
            dP = np.hypot(C[:, 0] - P[0], C[:, 1] - P[1])
            idx = np.arange(len(C))
            mid = (ia_ + ib_) // 2
            keep[(idx < mid) & (dP < h + 6)] = False          # the rising strand goes UNDER
            ov = np.where((idx >= mid) & (idx < nc) & (dP < h + 10))[0]
            if len(ov):
                patch = (int(ov.min()), int(ov.max()) + 1)
    for side in (+1, -1):
        Lq = C + N * h * side
        for ra, rb in _runs(keep):
            if rb - ra < 2:
                continue
            Q = Lq[ra:rb]
            tq = T0 + dur * D[ra] / Lt
            dq = max(0.03, dur * (D[rb - 1] - D[ra]) / Lt)
            sk.items.append(('s', sk.wobble(Q, 0.25), w * (0.95 if side > 0 else 0.85), a, L0, tq, dq))
    if wash > 0:        # the ribbon's body: a faint stone wash between its lines, in pieces (one polygon round the
        a_ = 0          # crossing ribbon would leave an even-odd hole; the knot's loop in short pieces)
        while a_ < len(C) - 1:
            step = 20 if (knot and D[a_] < Lt * 0.07) else 150
            b_ = min(len(C), a_ + step + 2)
            Bp = np.vstack([C[a_:b_] + N[a_:b_] * h, (C[a_:b_] - N[a_:b_] * h)[::-1]])
            if step == 20:      # the curl is solid paper: what lies under it on the card is hidden
                Bo = np.vstack([C[a_:b_] + N[a_:b_] * (h + 1.2), (C[a_:b_] - N[a_:b_] * (h + 1.2))[::-1]])
                sk.items.append(('f', Bo, 1.0, L0 - 0.02, T0 + dur * D[a_] / Lt, 0.02))
            sk.items.append(('w', Bp, tuple(STONE), wash, L0, T0 + dur * (0.3 + 0.5 * D[a_] / Lt), dur * 0.4))
            a_ += step
    if patch:           # the strand coming down crosses OVER: its piece is laid again on fresh paper above
        ia, ib = patch
        tq = T0 + dur * D[ia] / Lt
        Pc = np.vstack([C[ia:ib] + N[ia:ib] * (h + 0.8), (C[ia:ib] - N[ia:ib] * (h + 0.8))[::-1]])
        sk.items.append(('f', Pc, 1.0, L0 + 0.2, tq, 0.02))
        if wash > 0:
            sk.items.append(('w', Pc, tuple(STONE), wash, L0 + 0.25, tq + 0.05, dur * 0.3))
        for side in (+1, -1):
            sk.items.append(('s', (C + N * h * side)[ia:ib], w * (0.95 if side > 0 else 0.85), a, L0 + 0.3, tq,
                             max(0.03, dur * (D[ib - 1] - D[ia]) / Lt)))
    sk.t = T0 + dur
    m = ins + h + 14
    return dict(inner=(x0 + m, y0 + m, x1 - m, y1 - m), outer=rect, band=bw, path=C, knot=tuple(P))


def meander_border(sk, rect=CARD_RECT, t0=0.0, dur=1.6, c=None, a=1.0, w=1.9):
    """film 1's name, kept for ported code: draws the runestone band"""
    return runestone_band(sk, rect, t0, dur, a=a, w=w)


def band_strip(sk, x0, x1, y, t0=None, dur=1.0, bw=24, w=2.2, a=1.0, wash=0.32):
    """a straight length of the band (two lines bw apart centred on y, blunt ends, faint stone body), inked left
    to right"""
    T0 = _t(sk, t0)
    h = bw / 2
    for side, ww in ((-1, w * 0.95), (1, w * 0.85)):
        sk.items.append(('s', sk.wobble(seg((x0, y + side * h), (x1, y + side * h)), 0.25), ww, a, sk.layer, T0,
                         dur * 0.95))
    for x, tq in ((x0, T0), (x1, T0 + dur * 0.95)):
        sk.items.append(('s', np.array([(x, y - h), (x, y + h)]), w * 0.95, a, sk.layer, tq, 0.05))
    if wash > 0:
        sk.items.append(('w', _rect(x0, y - h, x1, y + h), tuple(STONE), wash, sk.layer, T0 + dur * 0.5, dur * 0.5))
    sk.t = T0 + dur


def accent_rule(sk, x, y, w=110, t0=None, dur=0.4, lw=3.2):
    """the card's one short accent rule (mistletoe green), centred on x"""
    _t(sk, t0)
    sk.red(seg((x - w / 2, y), (x + w / 2, y + 0.6)), w=lw, dur=dur, wob=0.25)
    return dict(x0=x - w / 2, x1=x + w / 2, y=y)


red_rule = accent_rule


# =================================================================== title-safe helpers (fix round 1, critique #6)
FRAME_IN = (10, 10, 1910, 1070)          # "inside the frame" (for the card's band: never crosses the frame edge)
BAND_BOX = (CARD_RECT[0] + 26, CARD_RECT[1] + 26, CARD_RECT[2] - 26, CARD_RECT[3] - 26)   # the band's outer edge


def text_box_world(txt, x, y, size=40, font='serif', anchor='mm', track=0.0, pad=0.0):
    """the world box (x0, y0, x1, y1) a line of lettering covers, grown by pad"""
    b = text_box(dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, track=track))
    return (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)


def _cam_at(cam, u):
    return cam(u) if callable(cam) else cam


def safe_cam(cam, boxes, area=SAFE, zmax=None):
    """A camera (a (zoom, cx, cy) tuple or a function of shot time u, like S.cam) adjusted at every moment so each
    world box in `boxes` - (x0, y0, x1, y1), e.g. text_box_world(...) or BAND_BOX - stays inside `area` of the screen
    (SAFE: the 5% title-safe area; FRAME_IN: just inside the frame edge). The zoom is capped first (a push-in stops
    before a box would have to cross the edge), then the centre moves the least that keeps every box inside. The
    adjustment is continuous, so a smooth move stays smooth. Returns a function u -> (zoom, cx, cy).
    Use: S.cam = cards.safe_cam(myth.drift(1.0, (960, 540), 1.25, (700, 500), S.dur), [box1, box2])."""
    boxes = [tuple(map(float, b)) for b in boxes]
    ax0, ay0, ax1, ay1 = area
    hw0, hw1, hh0, hh1 = ax0 - 960.0, ax1 - 960.0, ay0 - 540.0, ay1 - 540.0

    def f(u):
        z, cx, cy = map(float, _cam_at(cam, u))
        if zmax is not None:
            z = min(z, zmax)
        if not boxes:
            return (z, cx, cy)
        bx0 = min(b[0] for b in boxes); bx1 = max(b[2] for b in boxes)
        by0 = min(b[1] for b in boxes); by1 = max(b[3] for b in boxes)
        z = min(z, (ax1 - ax0) / max(1.0, bx1 - bx0), (ay1 - ay0) / max(1.0, by1 - by0))
        # cx must satisfy, for every box: (x0 - cx) * z >= hw0  and  (x1 - cx) * z <= hw1
        lo = max(b[2] - hw1 / z for b in boxes)
        hi = min(b[0] - hw0 / z for b in boxes)
        cx = min(max(cx, lo), hi) if lo <= hi else (lo + hi) / 2
        lo = max(b[3] - hh1 / z for b in boxes)
        hi = min(b[1] - hh0 / z for b in boxes)
        cy = min(max(cy, lo), hi) if lo <= hi else (lo + hi) / 2
        return (z, cx, cy)
    return f


def safe_xy(txt, x, y, size=40, font='serif', anchor='mm', cam=None, dur=None, track=0.0, area=SAFE, pad=6.0,
            t_from=0.0, steps=24):
    """(x, y) moved the least so the lettering stays inside `area` (title-safe by default) in every frame of a camera
    move: cam = a (zoom, cx, cy) or a function of shot time u sampled from t_from to dur (default: the still frame).
    For a label that rides on a moving camera; for a block of text prefer safe_cam (move the camera instead)."""
    b = text_box_world(txt, x, y, size, font, anchor, track, pad)
    cams = [(1.0, 960.0, 540.0)] if cam is None else (
        [_cam_at(cam, t_from + (dur - t_from) * k / max(1, steps - 1)) for k in range(steps)]
        if callable(cam) and dur is not None else [_cam_at(cam, 0.0)])
    dx = dy = 0.0
    for _ in range(3):
        for (z, cx, cy) in cams:
            sx0 = (b[0] + dx - cx) * z + 960; sx1 = (b[2] + dx - cx) * z + 960
            sy0 = (b[1] + dy - cy) * z + 540; sy1 = (b[3] + dy - cy) * z + 540
            if sx0 < area[0]:
                dx += (area[0] - sx0) / z
            elif sx1 > area[2]:
                dx -= (sx1 - area[2]) / z
            if sy0 < area[1]:
                dy += (area[1] - sy0) / z
            elif sy1 > area[3]:
                dy -= (sy1 - area[3]) / z
    return (x + dx, y + dy)


def is_title_safe(boxes, cam, dur=None, area=SAFE, steps=24):
    """True when every world box stays inside `area` for the whole camera move (sampled); a check for still.py runs"""
    cams = ([_cam_at(cam, dur * k / max(1, steps - 1)) for k in range(steps)] if callable(cam) and dur
            else [_cam_at(cam, 0.0)])
    for (z, cx, cy) in cams:
        for b in boxes:
            if ((b[0] - cx) * z + 960 < area[0] - 0.5 or (b[2] - cx) * z + 960 > area[2] + 0.5 or
                    (b[1] - cy) * z + 540 < area[1] - 0.5 or (b[3] - cy) * z + 540 > area[3] + 0.5):
                return False
    return True


def card_cam(dur, z1=1.045, c1=(960, 532), z0=1.0, c0=(960, 540), boxes=None):
    """the usual slow push-in on a full-frame card, capped so the band never crosses the frame edge and the given
    boxes (default none) stay title-safe: a function u -> (zoom, cx, cy)"""
    import myth
    cam = safe_cam(myth.drift(z0, c0, z1, c1, dur), [BAND_BOX], area=FRAME_IN)
    return safe_cam(cam, boxes) if boxes else cam


# =================================================================== small lettering helpers
def caption(sk, txt, x=110, y=990, size=40, t0=None, dur=None, font='serif_i', anchor='lm', rule=True, a=1.0,
            sub=None, lift=0.0, safe=True):
    """a lower-third label: a short ink rule, then the words (optional smaller second line `sub`).
    lift > 0 adds a soft light under it for night pictures. size is at least LBL_MIN (38), sub at least REF_MIN.
    safe=True keeps the words inside the title-safe area of a still frame (x 96..1824, y 54..1026)."""
    size = max(size, LBL_MIN)
    if safe:
        wq = tw(txt, size, font)
        if sub:
            wq = max(wq, tw(sub, max(SUB_MIN, size * 0.72), 'serif_i'))
        xl = x if anchor[0] == 'l' else (x - wq if anchor[0] == 'r' else x - wq / 2)
        x += max(0.0, SAFE[0] - xl) - max(0.0, xl + wq - SAFE[2])
        ybot = y + size * 0.5 + (size * 1.05 + max(SUB_MIN, size * 0.72) * 0.5 if sub else 0)
        y += max(0.0, SAFE[1] + size * 1.2 - y) - max(0.0, ybot - SAFE[3])
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    wtxt = tw(txt, size, font)
    if lift > 0:
        xa = x if anchor[0] == 'l' else x - wtxt
        sk.glow(_rect(xa - 40, y - size * 1.1, xa + wtxt + 40, y + size * (1.8 if sub else 0.9)), a=lift, dur=0.5)
    if rule:
        xa = x if anchor[0] == 'l' else x - wtxt
        sk.add(seg((xa, y - size * 0.95), (xa + min(90, wtxt * 0.4), y - size * 0.95)), w=1.4, a=0.85 * a, wob=0.2)
    _text(sk, txt, x, y, size=size, font=font, anchor=anchor, a=a)
    if sub:
        _text(sk, sub, x, y + size * 1.08, size=max(SUB_MIN, size * 0.72), font='serif_i', anchor=anchor, a=0.85 * a)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(x=x, y=y, w=wtxt)


def margin_note(sk, txt, x, y, size=42, t0=None, dur=None, point=None, a=0.9, anchor='lm', font=None, halo=True,
                pad=12):
    """an annotation in the margin: EB Garamond italic (font=NOTE_FONT; pass font='hand' only if a scene really wants
    a handwritten note), size >= 40, with an optional pointer stroke to `point`. halo=True lays a little paper under
    the words (pad px round them) so a line of the drawing never runs into the lettering (fix round 2: a label jammed
    against a tree line at 16:03)."""
    font = font or NOTE_FONT
    size = max(size, LBL_MIN + 2)
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    x, y = _clear_spot(sk, txt, x, y, size, font, anchor, pad=max(pad, 14))
    if halo:
        _halo(sk, txt, x, y, size, font, anchor, 0.0, pad=pad)
    _text(sk, txt, x, y, size=size, font=font, anchor=anchor, a=a)
    if point is not None:
        b = text_box(dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, track=0))
        # the pointer leaves from the end of the words nearest the target, clear of the lettering
        bx = b[0] - 8 if point[0] < (b[0] + b[2]) / 2 else b[2] + 8
        by = min(max(point[1], b[1]), b[3])
        sk.add(quad((bx, by), ((bx + point[0]) / 2, (by + point[1]) / 2 + 26), point), w=1.3, a=0.7 * a, wob=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(x=x, y=y)


def _clear_spot(sk, txt, x, y, size, font, anchor, pad=14, reach=110):
    """(x, y) moved up or down (the least, at most `reach` px, inside the title-safe area) so the lettering's box,
    grown by pad, touches no line already in the sketch: an annotation never sits on a drawn line"""
    b = text_box(dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, track=0))
    pts = [np.asarray(it[1], float) for it in sk.items if it[0] in ('s', 'r') and len(it[1]) > 1]
    if not pts:
        return x, y
    P = np.vstack(pts)
    P = P[(P[:, 0] > b[0] - pad - 4) & (P[:, 0] < b[2] + pad + 4)]

    def hits(dy):
        y0, y1 = b[1] + dy - pad, b[3] + dy + pad
        if y0 < SAFE[1] or y1 > SAFE[3]:
            return 10 ** 6
        return int(np.count_nonzero((P[:, 1] > y0) & (P[:, 1] < y1)))
    if hits(0) == 0:
        return x, y
    best = (hits(0), 0)
    for k in range(1, reach // 6 + 1):
        for dy in (-6 * k, 6 * k):
            h = hits(dy)
            if h == 0:
                return x, y + dy
            if h < best[0]:
                best = (h, dy)
    return x, y + best[1]




# =================================================================== chapter card
def chapter_card(sk, numeral, title, t0=0.0, dur=2.5, rect=CARD_RECT, border_pre=False):
    """Roman numeral, green rule, title in spaced ink capitals, inside the runestone band (fully drawn by t0 + dur).
    border_pre=False: the band inks in from the lower-left knot and runs round the card, then the lettering.
    border_pre=True: the band is already there on the shot's first frame and only the lettering inks in.
    Returns {'inner', 'title_y', 'numeral_y', 'rule_y', 'knot'}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    cx = (rect[0] + rect[2]) / 2
    ny, ry, ty = 440, 512, 600
    T = title.upper()
    size = fit_size(T, 70, 1480, 'serif', 0.16)
    if border_pre:
        B = runestone_band(sk, rect, T0, 0.5)
        for k in range(i0, len(sk.items)):
            sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
        i1 = len(sk.items)
        sk.at(T0)
        _text(sk, numeral, cx, ny, size=66, font='serif', track=10, dur=0.2 + 0.06 * len(numeral))
        accent_rule(sk, cx, ry, w=110, t0=T0 + dur * 0.22, dur=0.3)
        sk.at(T0 + dur * 0.32)
        _text(sk, T, cx, ty, size=size, font='serif', track=size * 0.16, dur=dur * 0.45)
        _fit(sk, i1, T0, dur, stretch=False)
    else:
        B = runestone_band(sk, rect, T0, dur * 0.62)
        sk.at(T0 + LEAD)
        _text(sk, numeral, cx, ny, size=66, font='serif', track=10, dur=0.25 + 0.08 * len(numeral))
        accent_rule(sk, cx, ry, w=110, t0=T0 + LEAD + 0.35, dur=0.35)
        sk.at(T0 + LEAD + 0.55)
        _text(sk, T, cx, ty, size=size, font='serif', track=size * 0.16, dur=min(dur * 0.38, 1.1))
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(inner=B['inner'], title_y=ty, numeral_y=ny, rule_y=ry, knot=B['knot'])


CHAPTERS = {'I': "Balder's Dreams", 'II': 'Let Hel Hold What She Has', 'III': 'The Wolf Age',
            'IV': 'The Field of Vigrid', 'V': 'Three Tellings', 'VI': 'The Green Earth'}


def chapter_shot(start, end, numeral, title=None, seed=5, border_pre=False):
    """a myth.Shot for a chapter card (4 s): the band inks in from the lower-left knot and runs round the card,
    then numeral, rule and title, while the camera pushes in slowly (plan 5d). border_pre=True: band already there."""
    import myth
    title = title or CHAPTERS[numeral]

    def draw(S):
        if border_pre:
            chapter_card(S.sk, numeral, title, t0=0.1, dur=1.9, border_pre=True)
        else:
            chapter_card(S.sk, numeral, title, t0=0.0, dur=2.8)
        S.cam = card_cam(S.dur)
        S.night = 0.0

    sh = myth.Shot(start, draw, name=f'chapter {numeral}', seed=seed)
    if end is not None:
        sh.end = end
    return sh


# =================================================================== quote cards
def _check_norse(norse):
    if norse is None:
        return None
    if norse.strip() not in NORSE_OK:
        raise ValueError('Old Norse on a card is limited to NORSE_OK (plan 5d, brief): %r' % norse)
    return norse.strip()


def _quote_lines(lines, quotes):
    lines = [lines] if isinstance(lines, str) else list(lines)
    if quotes and lines:
        lines[0] = '“' + lines[0]
        lines[-1] = lines[-1] + '”'
    return lines


def _wrap_lines(lines, size, maxw, font='serif_i'):
    """keep the given line breaks, but break any line too wide for maxw at `size` between words"""
    out = []
    for l in lines:
        if tw(l, size, font) <= maxw:
            out.append(l)
            continue
        cuts = [i + 1 for i, ch in enumerate(l) if ch in ',;:' and i + 2 < len(l) and l[i + 1] == ' ']
        cuts = [c for c in cuts if tw(l[:c], size, font) <= maxw and tw(l[c + 1:], size, font) <= maxw]
        if cuts:
            c = min(cuts, key=lambda c: abs(c - len(l) / 2))
            out += [l[:c], l[c + 1:]]
            continue
        cur = ''
        for wd in l.split(' '):
            t_ = (cur + ' ' + wd) if cur else wd
            if cur and tw(t_, size, font) > maxw:
                out.append(cur)
                cur = wd
            else:
                cur = t_
        if cur:
            out.append(cur)
    if len(out) > 1 and ' ' not in out[-1] and len(out[-1]) < 8 and ' ' in out[-2]:
        a, b = out[-2].rsplit(' ', 1)
        if tw(b + ' ' + out[-1], size, font) <= maxw:
            out[-2], out[-1] = a, b + ' ' + out[-1]
    return out


def weather_mark(sk, kind, x, y, s=1.0, a=0.95):
    """small ink emblems for shot 016: 'snow' (a six-armed flake), 'rain' (slanting strokes under a cloud line),
    'dew' (a drop on a blade of grass). (x, y) = centre; about 110 px tall at s=1."""
    if kind == 'snow':
        for k in range(6):
            ang = math.radians(90 + 60 * k)
            c, s_ = math.cos(ang), math.sin(ang)
            sk.add(seg((x, y), (x + c * 48 * s, y - s_ * 48 * s)), w=2.2, a=a, wob=0.1, dur=0.06)
            for f in (0.45, 0.72):
                bx, by = x + c * 48 * s * f, y - s_ * 48 * s * f
                for sg in (-1, 1):
                    ang2 = ang + sg * math.radians(42)
                    sk.add(seg((bx, by), (bx + math.cos(ang2) * 15 * s * (1.2 - f), by - math.sin(ang2) * 15 * s *
                                            (1.2 - f))), w=1.6, a=a, wob=0.05, dur=0.04)
    elif kind == 'rain':
        sk.add(smooth((x - 60 * s, y - 30 * s), (x - 30 * s, y - 50 * s), (x, y - 44 * s), (x + 30 * s, y - 56 * s),
                      (x + 62 * s, y - 32 * s)), w=2.0, a=a, wob=0.2, dur=0.18)
        for k in range(6):
            xx = x - 48 * s + k * 19 * s
            yy = y - 18 * s + (k % 2) * 16 * s
            sk.add(seg((xx, yy), (xx - 10 * s, yy + 34 * s)), w=1.8, a=a, wob=0.05, dur=0.05)
    elif kind == 'dew':
        sk.add(smooth((x - 34 * s, y + 52 * s), (x - 18 * s, y + 10 * s), (x + 4 * s, y - 22 * s),
                      (x + 30 * s, y - 40 * s)), w=2.0, a=a, wob=0.15, dur=0.15)
        sk.add(smooth((x - 30 * s, y + 52 * s), (x - 10 * s, y + 24 * s), (x - 6 * s, y + 8 * s)), w=1.4, a=a * 0.8,
               wob=0.1, dur=0.08)
        dx, dy = x + 8 * s, y - 10 * s
        D = np.vstack([arc(dx, dy, 13 * s, 13 * s, -20, 200, 16), [(dx, dy - 30 * s)], [(dx + 12.2 * s, dy - 4.4 * s)]])
        sk.add(D, w=1.9, a=a, wob=0.05, dur=0.12)
        sk.wash(D, SEA, a=0.35, dur=0.4)
    return dict(x=x, y=y)


def quote_card(sk, english_lines, ref, translator=TR, t0=0.0, dur=4.0, highlight=None, note=None, quotes=True,
               size=70, rect=CARD_RECT, cy=480, norse=None, marks=None, margin=None):
    """English quote (italic, 1-3 lines, centred) inside the runestone band; reference and translator lower right
    like a footnote, the short green rule under the reference.
    norse: one of NORSE_OK only (shot 046), inked FIRST above the English in upright EB Garamond (>= 66 px).
    marks: e.g. ('snow', 'rain', 'dew'): small weather emblems drawn in a row above the text, one by one (shot 016).
    margin: a small letter in the left margin beside the first line (the 'H' of shot 140).
    highlight: a word to underline in ink.  note: a small italic gloss lower left.
    Returns {'lines': [(x0, y, x1)], 'ref_xy', 'rule_y', 'norse_y', 'marks': [(kind, x, y, t)], 'times'}."""
    norse = _check_norse(norse)
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    runestone_band(sk, rect, T0, dur * 0.32)
    size = max(size, Q_MIN)
    maxw = (rect[2] - rect[0]) - 260
    lines = _wrap_lines(_quote_lines(english_lines, quotes), size, maxw)
    size = max(Q_MIN, min(fit_size(l, size, maxw, 'serif_i') for l in lines))
    lh = size * (1.38 if len(lines) <= 3 else 1.28)
    top_extra = (size * 1.55 if norse else 0) + (150 if marks else 0)
    cy = cy + top_extra / 2
    cy = min(cy, rect[3] - 250 - (len(lines) - 1) * lh / 2)
    y0 = cy - lh * (len(lines) - 1) / 2
    out, hl, mk = [], None, []
    tq = T0 + LEAD
    norse_y = None
    if marks:
        ym = y0 - (size * 1.55 if norse else 0) - 165
        xs = np.linspace(960 - 230 * (len(marks) - 1) / 2, 960 + 230 * (len(marks) - 1) / 2, len(marks))
        for k, (kind, xm) in enumerate(zip(marks, xs)):
            sk.at(tq + k * dur * 0.06)
            weather_mark(sk, kind, xm, ym, s=1.25)
            mk.append((kind, xm, ym, tq + k * dur * 0.06))
        tq += dur * 0.06 * len(marks)
    if norse:
        norse_y = y0 - size * 1.55
        sk.at(tq)
        _text(sk, norse, 960, norse_y, size=max(Q_MIN, size - 4), font='serif', dur=dur * 0.12, adv=1.0)
        tq += dur * 0.14
    sk.at(tq)
    budget = dur * 0.40
    tot = sum(len(l) for l in lines)
    for k, l in enumerate(lines):
        y = y0 + k * lh
        _text(sk, l, 960, y, size=size, font='serif_i', dur=budget * len(l) / tot, adv=1.0)
        b = text_box(dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', track=0))
        out.append((b[0], y, b[2]))
        if highlight and hl is None and highlight in l:
            i = l.index(highlight)
            xa = b[0] + tw(l[:i], size, 'serif_i')
            hl = (xa, xa + tw(highlight, size, 'serif_i'), y + size * 0.42)
        if k == 0 and margin:
            _text(sk, margin, rect[0] + 110, y, size=LBL_MIN + 6, font='serif', a=0.85, dur=0.1)
    if hl:
        sk.add(seg((hl[0] - 2, hl[2]), (hl[1] + 2, hl[2] + 1.5)), w=2.6, dur=0.4, wob=0.3)
    sk.at(min(T0 + dur * 0.78, tq + budget + 0.3))
    xr, yb = rect[2] - 80, rect[3] - 112
    yref = yb - (50 if translator else 0)
    _text(sk, ref, xr, yref, size=REF_SIZE, font='serif_i', anchor='rm', a=0.95)
    if translator:
        _text(sk, translator if translator.startswith('tr.') or translator.startswith('rendering')
              else 'tr. ' + translator, xr, yb, size=SUB_MIN, font='serif_i', anchor='rm', a=0.85)
    wref = max(tw(ref, REF_SIZE, 'serif_i'), tw('tr. ' + translator, SUB_MIN, 'serif_i') if translator else 0)
    yr = yb + 36
    accent_rule(sk, xr - min(110, wref) / 2, yr, w=min(110, wref), dur=0.3, lw=2.8)
    if note:
        _text(sk, note, rect[0] + 250, yb, size=SUB_MIN, font='serif_i', anchor='lm', a=0.85)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(lines=out, highlight=hl, ref_xy=(xr, yref), rule_y=yr, norse_y=norse_y, marks=mk)


# every quoted line in the shot list, ENGLISH ONLY (Bellows 1923 unless marked); key = shot number.
# Kind: 'card' = quote_card, 'strip' = quote_strip over the picture, 'refrain' = refrain_strip.
QUOTES = {
    '016': ('card', ['I was snowed on with snow, and smitten with rain,', 'And drenched with dew; long was I dead.'],
            'Baldrs draumar 5'),
    '018': ('strip', ['Unwilling I spake, and now would be still.'], 'Baldrs draumar 7, tr. Bellows'),
    '031': ('card', ['I saw for Baldr, the bleeding god'], 'Voluspa 32'),
    '036': ('strip', ['What spake Othin himself in the ears of his son,', 'Ere in the bale-fire he burned?'],
            'Vaf thrudnismal 54, tr. Bellows'),
    '046': ('card', ['Thokk will weep dry tears ...', 'Let Hel hold what she has.'], 'Gylfaginning 49'),
    '060': ('card', ['Brothers shall fight and fell each other'], 'Voluspa 45'),
    '061': ('strip', ['Axe-time, sword-time, shields are sundered,', 'Wind-time, wolf-time, ere the world falls'],
            'Voluspa 45, tr. Bellows'),
    '066': ('strip', ['The giantess old in Ironwood sat'], 'Voluspa 40, tr. Bellows'),
    '068': ('refrain', ['The fetters will burst, and the wolf run free'], 'Voluspa 44, 49, 58 (refrain), tr. Bellows'),
    '081': ('strip', ['Loud blows Heimdall, the horn is aloft'], 'Voluspa 46, tr. Bellows'),
    '095': ('card', ['Nine paces fares the son of Fjorgyn,', 'And, slain by the serpent, fearless he sinks.'],
            'Voluspa 56'),
    '098': ('strip', ["In the giant's son does he thrust his sword", 'Full to the heart'], 'Voluspa 54, tr. Bellows'),
    '099': ('strip', ['The terrible jaws shall he tear apart'], 'Vaf thrudnismal 53, tr. Bellows'),
    '103': ('card', ['The sun turns black, earth sinks in the sea,', 'The hot stars down from heaven are whirled'],
            'Voluspa 57'),
    '112': ('card', ['What shall live of mankind when at last there comes', 'The mighty winter to men?'],
            'Vaf thrudnismal 44'),
    '125': ('card', ['Now do I see the earth anew', 'Rise all green from the waves again'], 'Voluspa 59'),
    '126': ('strip', ['The cataracts fall, and the eagle flies'], 'Voluspa 59, tr. Bellows'),
    '127': ('strip', ['And fish he catches beneath the cliffs'], 'Voluspa 59, tr. Bellows'),
    '131': ('card', ['Then fields unsowed bear ripened fruit,', 'All ills grow better, and Baldr comes back'],
            'Voluspa 62'),
    '133': ('card', ["In Hoddmimir's wood shall hide themselves", 'Lif and Lifthrasir then;',
                     'The morning dews for meat shall they have'], 'Vaf thrudnismal 45'),
    '137': ('strip', ["Her mother's paths shall the maiden tread"], 'Vaf thrudnismal 47, tr. Bellows'),
    '140': ('card', ['There comes on high, all power to hold,', 'A mighty lord, all lands he rules'],
            'Voluspa 65 (Hauksbok only)'),
    '153': ('refrain', ['Would you know yet more?'], 'Voluspa (refrain), tr. Bellows'),
    '160': ('strip', ['From below the dragon dark comes forth'], 'Voluspa 66, tr. Bellows'),
}
QUOTE_NORSE = {'046': 'haldi Hel því er hefir.', '153': 'Vituð ér enn, eða hvat?'}
QUOTE_TR = {'046': 'rendering ours'}


def quote_from_plan(sk, shot, t0=0.0, dur=4.0, **kw):
    """the quote of a shot-list shot (key of QUOTES) drawn as its card / strip / refrain"""
    kind, lines, ref = QUOTES[shot]
    if kind == 'card':
        kw.setdefault('norse', QUOTE_NORSE.get(shot))
        kw.setdefault('translator', QUOTE_TR.get(shot, TR))
        if shot == '016':
            kw.setdefault('marks', ('snow', 'rain', 'dew'))
        # (full build 4, Gemini: the margin 'H' read as a stray letter; the reference already says Hauksbok only)
        return quote_card(sk, lines, ref, t0=t0, dur=dur, **kw)
    if kind == 'refrain':
        kw.setdefault('norse', QUOTE_NORSE.get(shot))
        return refrain_strip(sk, lines[0], ref, t0=t0, dur=dur, **kw)
    return quote_strip(sk, lines, ref, t0=t0, dur=dur, **kw)


def quote_strip(sk, line, ref, t0=0.0, dur=2.5, y=930, x0=96, x1=1824, lift=0.0, layer=80, quotes=True, size=66,
                full=False):
    """a quote over a picture, as a full-width paper band across the lower part of the frame: thin rules top and
    bottom, the italic quote at quote size (>= Q_MIN; a long quote breaks onto two lines, the band growing upward),
    the reference at the lower right (>= SUB_MIN) after a short green rule. The band's bottom stays at most y 1016.
    lift (0..1) lights the band on night pictures. full=True covers the whole frame (a quote card over the picture).
    Returns {'band': (x0, y0, x1, y1)}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    L0 = sk.layer
    sk.on(layer)
    size = max(size, Q_MIN)
    lines = _wrap_lines(_quote_lines(line, quotes), size, (x1 - x0) - 140)
    size = max(Q_MIN, min(fit_size(l, size, (x1 - x0) - 140, 'serif_i') for l in lines))
    lh = size * 1.25
    rs = SUB_MIN
    if full:
        sk.occ(_rect(-400, -400, 2320, 1480), dur=0.3)
        if lift > 0:
            sk.glow(_rect(0, 0, 1920, 1080), a=lift, dur=0.4)
        out = quote_card(sk, lines, ref, None, t0=T0, dur=dur, quotes=False, size=size)
        sk.on(L0)
        return dict(band=(0, 0, 1920, 1080), card=out)
    hb = len(lines) * lh + rs * 1.6 + 46
    by1 = min(y + (lh + rs * 1.6 + 46) / 2, 1016.0)
    by0 = by1 - hb
    sk.occ(_rect(x0, by0, x1, by1), dur=0.3)
    if lift > 0:
        sk.glow(_rect(x0 + 34, by0 + 22, x1 - 34, by1 - 22), a=lift, dur=0.4)
    sk.add(seg((x0, by0), (x1, by0)), w=1.6, a=0.85, dur=dur * 0.2, wob=0.2)
    sk.add(seg((x0, by0 + 6), (x1, by0 + 6)), w=1.0, a=0.6, dur=dur * 0.2, wob=0.2)
    sk.add(seg((x0, by1), (x1, by1)), w=1.6, a=0.85, dur=dur * 0.2, wob=0.2)
    sk.at(T0 + LEAD)
    tot = sum(len(l) for l in lines)
    for k, l in enumerate(lines):
        _text(sk, l, (x0 + x1) / 2, by0 + 22 + lh * (k + 0.5), size=size, font='serif_i', dur=dur * 0.5 * len(l) / tot)
    yr = by1 - rs * 0.8 - 6
    accent_rule(sk, x1 - 50 - tw(ref, rs, 'serif_i') - 60, yr, w=50, dur=0.25, lw=2.6)
    _text(sk, ref, x1 - 50, yr, size=rs, font='serif_i', anchor='rm', a=0.85)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(band=(x0, by0, x1, by1))


def refrain_strip(sk, line, ref, t0=0.0, dur=3.0, norse=None, y=540, ghosts=2, gap=200, layer=80, x_center=960,
                  quotes=True, size=72, lift=0.0, ghost_a=(0.30, 0.14)):
    """The refrain strip (shots 068, 153): a narrow paper band across the frame between two straight lengths of the
    runestone band; the line is lettered once at x_center, then ghosted `ghosts` times behind itself: fainter copies
    trailing to the right along the strip (the camera slides laterally from the line into its echoes).
    norse: one of NORSE_OK (shot 153), lettered small above the English inside the strip.
    The strip runs in world x from x_center - 1100 to the last ghost + 1000 (a long strip for the slide).
    Returns {'band': (x0, y0, x1, y1), 'xs': [x of the line and each ghost], 'times': [t of each]}."""
    norse = _check_norse(norse)
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    L0 = sk.layer
    sk.on(layer)
    txt = _quote_lines(line, quotes)[0]
    size = max(size, Q_MIN)
    wl = tw(txt, size, 'serif_i')
    xs = [x_center + k * (wl + gap) for k in range(ghosts + 1)]
    sx0, sx1 = x_center - wl / 2 - 1100, xs[-1] + wl / 2 + 1000
    hh = 120 + (52 if norse else 0)
    by0, by1 = y - hh / 2 - (26 if norse else 0), y + hh / 2 + (10 if norse else 0)
    sk.occ(_rect(sx0, by0 - 20, sx1, by1 + 20), dur=0.3)
    if lift > 0:
        sk.glow(_rect(sx0, by0, sx1, by1), a=lift, dur=0.4)
    band_strip(sk, sx0, sx1, by0, T0, dur * 0.25)
    band_strip(sk, sx0, sx1, by1, T0, dur * 0.25)
    times = []
    ty = y + (18 if norse else 0)
    tq = T0 + LEAD
    if norse:
        sk.at(tq)
        _text(sk, norse, x_center, by0 + 46, size=46, font='serif', a=0.9, dur=0.25)
        tq += dur * 0.08
    for k, x in enumerate(xs):
        a = 1.0 if k == 0 else ghost_a[min(k - 1, len(ghost_a) - 1)]
        sk.at(tq)
        times.append(tq)
        _text(sk, txt, x, ty, size=size, font='serif_i', a=a, dur=dur * (0.3 if k == 0 else 0.12), adv=1.0)
        tq += dur * (0.32 if k == 0 else 0.12)
    sk.at(T0 + dur * 0.82)
    xr = x_center + wl / 2
    _text(sk, ref, xr, by1 + 48, size=SUB_MIN, font='serif_i', anchor='rm', a=0.9)
    sk.occ(_rect(xr - tw(ref, SUB_MIN, 'serif_i') - 20, by1 + 20, xr + 20, by1 + 76), dur=0.2)
    accent_rule(sk, xr - tw(ref, SUB_MIN, 'serif_i') - 50, by1 + 48, w=40, dur=0.25, lw=2.6)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(band=(sx0, by0, sx1, by1), xs=xs, times=times)


# =================================================================== map machinery (from film 1)
def _fractal(P, rng, rough=0.11, depth=3, minlen=7.0, maxlen=140.0):
    """a closed ring made coast-like: each edge gets recursive midpoint displacement (screen px)"""
    P = np.asarray(P, float)
    for _ in range(depth):
        Q = np.roll(P, -1, axis=0)
        d = Q - P
        L = np.hypot(d[:, 0], d[:, 1])
        nrm = np.stack([-d[:, 1], d[:, 0]], 1) / (L[:, None] + 1e-9)
        off = rng.normal(0, rough, len(P)) * L * (L > minlen) * (L < maxlen)
        M = (P + Q) / 2 + nrm * off[:, None]
        P = np.stack([P, M], 1).reshape(-1, 2)
    return P


class Proj:
    """equirectangular projection (cos of the mid latitude) fitted inside a box; panel = the map's own rectangle"""

    def __init__(self, lon0, lon1, lat0, lat1, box=(130, 120, 1790, 960)):
        self.lon0, self.lat1 = lon0, lat1
        self.cl = math.cos(math.radians((lat0 + lat1) / 2))
        wd, hd = (lon1 - lon0) * self.cl, lat1 - lat0
        bx0, by0, bx1, by1 = box
        self.k = min((bx1 - bx0) / wd, (by1 - by0) / hd)
        pw, ph = wd * self.k, hd * self.k
        self.x0 = (bx0 + bx1) / 2 - pw / 2
        self.y0 = (by0 + by1) / 2 - ph / 2
        self.panel = (self.x0, self.y0, self.x0 + pw, self.y0 + ph)

    def __call__(self, lon, lat):
        return (self.x0 + (lon - self.lon0) * self.cl * self.k, self.y0 + (self.lat1 - lat) * self.k)

    def P(self, pts):
        return np.array([self(a, b) for a, b in pts], float)

    def km(self, km):
        """screen px for a distance in km"""
        return km / 111.2 * self.k


def _clip_line_rect(P, r):
    """split a polyline into the pieces inside rect r"""
    x0, y0, x1, y1 = r
    out, cur = [], []

    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        t0, t1 = 0.0, 1.0
        dx, dy = b[0] - a[0], b[1] - a[1]
        ok = True
        for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
            if abs(p) < 1e-12:
                if q < 0:
                    ok = False
                    break
            else:
                t = q / p
                if p < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        if not ok or t0 > t1:
            if len(cur) > 1:
                out.append(np.array(cur))
            cur = []
            continue
        pa = (a[0] + dx * t0, a[1] + dy * t0)
        pb = (a[0] + dx * t1, a[1] + dy * t1)
        if not cur:
            cur = [pa]
        cur.append(pb)
        if t1 < 1.0:
            out.append(np.array(cur))
            cur = []
    if len(cur) > 1:
        out.append(np.array(cur))
    return [c for c in out if len(c) > 1]


def _clip_poly_rect(P, r):
    x0, y0, x1, y1 = r
    pts = [tuple(p) for p in P]
    for ax, val, keep_ge in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
        out = []
        n = len(pts)
        if n == 0:
            return None
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ia = a[ax] >= val if keep_ge else a[ax] <= val
            ib = b[ax] >= val if keep_ge else b[ax] <= val
            if ia:
                out.append(a)
            if ia != ib:
                t = (val - a[ax]) / (b[ax] - a[ax])
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        pts = out
    return np.array(pts) if len(pts) >= 3 else None


def _land_intervals(rings, y):
    iv = []
    for R in rings:
        xs = []
        n = len(R)
        for i in range(n):
            (xa, ya), (xb, yb) = R[i], R[(i + 1) % n]
            if (ya <= y < yb) or (yb <= y < ya):
                xs.append(xa + (y - ya) * (xb - xa) / (yb - ya))
        xs.sort()
        iv += list(zip(xs[0::2], xs[1::2]))
    iv.sort()
    merged = []
    for a, b in iv:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


def _sea_lines(rings, panel, rng, sp=8.0, gap=5.0):
    """horizontal water lines in the sea part of the panel, broken into hand-ruled lengths"""
    px0, py0, px1, py1 = panel
    out = []
    y = py0 + sp * 0.6
    while y < py1 - 2:
        land = _land_intervals(rings, y)
        free, x = [], px0 + 3
        for a, b in land:
            if b < px0 or a > px1:
                continue
            if a - gap > x:
                free.append((x, min(px1 - 3, a - gap)))
            x = max(x, b + gap)
        if x < px1 - 3:
            free.append((x, px1 - 3))
        for a, b in free:
            xa = a
            while xa < b - 6:
                ln = rng.uniform(70, 260)
                xb = min(b, xa + ln)
                if xb - xa > 5:
                    out.append(np.array([(xa, y + rng.normal(0, 0.3)), (xb, y + rng.normal(0, 0.3))]))
                xa = xb + rng.uniform(5, 16)
        y += sp
    return out


def _mount(sk, x, y, s=1.0, a=0.9, hatch=True, crater=False):
    """a small inked mountain: a cone (flat-topped when crater=True), hachured on its east side; (x, y) = foot centre"""
    top = 30 * s
    if crater:
        P = smooth((x - 26 * s, y), (x - 14 * s, y - top * 0.55), (x - 5 * s, y - top))
        Q = smooth((x + 5 * s, y - top), (x + 14 * s, y - top * 0.55), (x + 26 * s, y))
        sk.add(P, w=1.8, a=a, wob=0.2)
        sk.add(seg((x - 5 * s, y - top), (x + 5 * s, y - top)), w=1.4, a=a, wob=0.1)
        sk.add(Q, w=1.8, a=a, wob=0.2)
    else:
        P = smooth((x - 26 * s, y), (x - 12 * s, y - top * 0.6), (x, y - top))
        Q = smooth((x, y - top), (x + 12 * s, y - top * 0.6), (x + 26 * s, y))
        sk.add(np.vstack([P, Q[1:]]), w=1.8, a=a, wob=0.2)
    if hatch:
        for k in range(5):
            u = (k + 1) / 6.0
            px = x + 3 * s + 20 * s * u
            py = y - top * (1 - u) * 0.95 + 3 * s
            sk.add(seg((px - 2 * s, py), (px - 1 * s, py + 9 * s * (1 - 0.5 * u))), w=1.0, a=a * 0.7, wob=0.05)


def _ridge(sk, pts, s=1.0, a=0.6, rng=None):
    """a range of hills along pts (screen coords): a chain of small inked bumps, hachured on their south-east sides"""
    rng = rng or np.random.default_rng(5)
    P = smooth(*pts)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    step = 15 * s
    for L in np.arange(4, d[-1], step):
        x = float(np.interp(L, d, P[:, 0])) + rng.normal(0, 2)
        y = float(np.interp(L, d, P[:, 1])) + rng.normal(0, 2)
        r = (8 + rng.uniform(-2, 3)) * s
        sk.add(arc(x, y, r, r * 0.8, 195, 345, 10), w=1.3, a=a, wob=0.1, dur=0.05)
        for k in range(3):
            u = 0.3 + 0.22 * k
            ax_ = math.radians(270 + 60 * u)
            px, py = x + r * math.cos(ax_), y + r * 0.8 * math.sin(ax_)
            sk.add(seg((px, py + 1), (px + 1.5 * s, py + 6 * s)), w=0.9, a=a * 0.8, wob=0.05, dur=0.03)


def _halo(sk, txt, x, y, size, font='serif', anchor='mm', track=0.0, pad=5):
    """paper behind a map label (an occluder just under the lettering)"""
    b = text_box(dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, track=track))
    L = sk.layer
    sk.on(math.floor(L) + 0.3)
    sk.occ(_rrect(b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad + size * 0.12, min(10, size * 0.3), 4)[:-1], dur=0.2)
    sk.on(L)


_MAPCTX = {'safe': None, 'avoid': (), 'boxes': None}


def _place_label(box, safe=None, avoid=()):
    """the (dx, dy) that moves a text box (x0, y0, x1, y1, world) off every avoid circle (x, y, r) and inside the
    title-safe area for every camera in `safe` (a (zoom, cx, cy) or a list of them)"""
    x0, y0, x1, y1 = box
    dx = dy = 0.0
    for (cx, cy, r) in (avoid or ()):
        for _ in range(3):
            bx0, by0, bx1, by1 = x0 + dx, y0 + dy, x1 + dx, y1 + dy
            qx, qy = min(max(cx, bx0), bx1), min(max(cy, by0), by1)
            d = math.hypot(qx - cx, qy - cy)
            if d >= r:
                break
            # push along the shorter way out: up/down or left/right
            up, down = (by1 - (cy - r)), ((cy + r) - by0)
            left, right = (bx1 - (cx - r)), ((cx + r) - bx0)
            m = min(up, down, left, right)
            if m == up:
                dy -= up + 2
            elif m == down:
                dy += down + 2
            elif m == left:
                dx -= left + 2
            else:
                dx += right + 2
    if safe is not None:
        cams = [safe] if isinstance(safe[0], (int, float)) else list(safe)
        for (z, cx, cy) in cams:
            sx0 = (x0 + dx - cx) * z + 960
            sx1 = (x1 + dx - cx) * z + 960
            sy0 = (y0 + dy - cy) * z + 540
            sy1 = (y1 + dy - cy) * z + 540
            mx, my = (sx0 + sx1) / 2, (sy0 + sy1) / 2
            if 0 <= mx <= 1920 and 0 <= my <= 1080:
                # mostly in view: bring the whole label inside the title-safe area
                if sx0 < SAFE[0]:
                    dx += (SAFE[0] - sx0) / z
                elif sx1 > SAFE[2]:
                    dx -= (sx1 - SAFE[2]) / z
                if sy0 < SAFE[1]:
                    dy += (SAFE[1] - sy0) / z
                elif sy1 > SAFE[3]:
                    dy -= (sy1 - SAFE[3]) / z
            elif sx1 > 0 and sx0 < 1920 and sy1 > 0 and sy0 < 1080:
                # mostly out of view but a piece shows at the edge: push it just out of the frame
                outs = [(sx1 + 2, -1, 0), (1922 - sx0, 1, 0), (sy1 + 2, 0, -1), (1082 - sy0, 0, 1)]
                m, ux, uy = min(outs)
                if m / z < 0.6 * max(x1 - x0, y1 - y0):
                    dx += ux * m / z
                    dy += uy * m / z
    return dx, dy


def _mlabel(sk, txt, x, y, size=38, anchor='mm', a=1.0, caps=True, font=None, track=None, dur=0.3, halo=True,
            safe=None, avoid=None, min_size=LBL_MIN):
    """a map label: small capitals (caps=True) or italic, on a paper halo. Never smaller than min_size.
    safe: a camera (zoom, cx, cy) or a list of cameras: the label is nudged so its lettering stays inside the
    title-safe area in each; avoid: circles (x, y, r) the label must not cover (a target marker, a dot).
    Inside map_card both default to map_card's own safe= / avoid= arguments."""
    size = max(size, min_size)
    safe = _MAPCTX['safe'] if safe is None else safe
    avoid = _MAPCTX['avoid'] if avoid is None else avoid
    if caps:
        T = txt.upper()
        tr = size * 0.16 if track is None else track
        f = font or 'serif'
    else:
        T = txt
        tr = 0 if track is None else track
        f = font or 'serif_i'
    if safe is not None or avoid:
        b = text_box(dict(txt=T, x=x, y=y, size=size, font=f, anchor=anchor, track=tr))
        dx, dy = _place_label((b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6), safe, avoid)
        x, y = x + dx, y + dy
    placed = _MAPCTX.get('boxes')
    if placed is not None:
        # fix round 1 (critique #20: IRELAND ran into BRITAIN): a label never overlaps one already lettered; it
        # steps up or down (the shorter way) until it is clear by 10 px
        b = text_box(dict(txt=T, x=x, y=y, size=size, font=f, anchor=anchor, track=tr))
        bb = [b[0] - 16, b[1] - 6, b[2] + 16, b[3] + 6]
        for _ in range(6):
            hit = [q for q in placed if bb[0] < q[2] and bb[2] > q[0] and bb[1] < q[3] and bb[3] > q[1]]
            if not hit:
                break
            q = hit[0]
            up, down = bb[3] - q[1], q[3] - bb[1]
            d_ = -up if up <= down else down
            y += d_
            bb[1] += d_; bb[3] += d_
        placed.append(tuple(bb))
    if halo:
        _halo(sk, T, x, y, size, f, anchor, tr)
    _text(sk, T, x, y, size=size, font=f, anchor=anchor, a=a, track=tr, dur=dur)
    return (x, y)


def _dot(sk, x, y, r=6.0, red=False, ring=True):
    if red:
        sk.redfill(ellpoly(x, y, r, r, 16), dur=0.3)
    else:
        sk.inkfill(ellpoly(x, y, r * 0.75, r * 0.75, 14), dur=0.25)
    if ring:
        sk.add(ell(x, y, r + 4, r + 4, 0, 10), w=1.3, a=0.85, wob=0.15)


# =================================================================== maps
import cards_geo as GEO


class ProjLCC:
    """Lambert conformal conic (true shapes for the high-latitude North Atlantic), fitted so the given (lon, lat)
    points fill the box; the map panel is the whole box.  proj(lon, lat) -> world (x, y); proj.P(pts); proj.km(km)"""

    def __init__(self, lon0, lat1, lat2, fit, box, margin=0.9):
        self.lon0 = math.radians(lon0)
        p1, p2 = math.radians(lat1), math.radians(lat2)
        self.n = math.log(math.cos(p1) / math.cos(p2)) / math.log(math.tan(math.pi / 4 + p2 / 2) /
                                                                   math.tan(math.pi / 4 + p1 / 2))
        self.F = math.cos(p1) * math.tan(math.pi / 4 + p1 / 2) ** self.n / self.n
        self.rho0 = self.F / math.tan(math.pi / 4 + math.radians((lat1 + lat2) / 2) / 2) ** self.n
        xy = np.array([self._raw(a, b) for a, b in fit])
        bx0, by0, bx1, by1 = box
        (xa, ya), (xb, yb) = xy.min(0), xy.max(0)
        self.k = margin * min((bx1 - bx0) / (xb - xa), (by1 - by0) / (yb - ya))
        self.xc, self.yc = (xa + xb) / 2, (ya + yb) / 2
        self.cx, self.cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        self.panel = tuple(float(v) for v in box)

    def _raw(self, lon, lat):
        rho = self.F / math.tan(math.pi / 4 + math.radians(lat) / 2) ** self.n
        th = self.n * (math.radians(lon) - self.lon0)
        return rho * math.sin(th), self.rho0 - rho * math.cos(th)

    def __call__(self, lon, lat):
        x, y = self._raw(lon, lat)
        return (self.cx + (x - self.xc) * self.k, self.cy - (y - self.yc) * self.k)

    def P(self, pts):
        return np.array([self(a, b) for a, b in pts], float)

    def km(self, km):
        return km / 6371.0 * self.k


Proj = ProjLCC
MAP_BOX = (150, 135, 1770, 945)
VIEWS = {   # lon0, standard parallels, (lon, lat) points that must fit, data, title
    'natl': dict(lon0=-5.0, lat1=54.0, lat2=64.0, data='NATL', title='The North Atlantic', cart='br',
                 fit=[(-24.6, 64.0), (-13.4, 66.6), (-21.0, 66.5), (-5.6, 49.95), (12.7, 55.5), (-10.6, 51.4),
                      (11.0, 59.0), (13.5, 63.5)]),
    'british': dict(lon0=-4.0, lat1=51.0, lat2=58.0, data='BRIT', title='The British Isles',
                    fit=[(-10.6, 51.4), (1.8, 52.9), (-5.7, 49.95), (-1.0, 60.85), (-7.5, 58.5)]),
    'irish': dict(lon0=-4.5, lat1=53.5, lat2=55.0, data='IRSEA', title='The Irish Sea',
                  fit=[(-6.7, 53.55), (-2.55, 55.02), (-4.6, 53.3), (-6.3, 55.05)]),
}
PLACES = {   # (lon, lat)
    'iceland': (-18.6, 64.95), 'norway': (8.6, 61.0), 'denmark': (9.2, 56.1), 'bergen': (5.33, 60.39),
    'britain': (-1.6, 52.6), 'ireland': (-8.0, 53.1), 'faroes': (-6.9, 62.0), 'sweden': (14.5, 60.2),
    'york': (-1.08, 53.96), 'canterbury': (1.08, 51.28), 'hamburg': (10.0, 53.55), 'clonmacnoise': (-7.99, 53.33),
    'dublin': (-6.26, 53.35), 'gosforth': (-3.43, 54.42), 'kirk_andreas': (-4.43, 54.36),
    'isle_of_man': (-4.53, 54.23), 'cumbria': (-3.0, 54.62), 'scotland': (-4.2, 55.0), 'england': (-2.4, 53.75),
    'wales': (-3.9, 53.1), 'orkney': (-3.0, 59.0), 'shetland': (-1.3, 60.3),
}
# dotted ship tracks (c. 900-1000) along open water, (lon, lat)
TRACKS = [
    [(5.0, 60.4), (2.0, 60.6), (-0.6, 60.95), (-4.0, 61.6), (-6.4, 62.3), (-10.0, 63.0), (-13.4, 64.35)],
    [(4.8, 60.1), (1.0, 59.4), (-2.0, 59.55), (-4.8, 58.95), (-6.2, 58.0), (-6.2, 56.9), (-6.6, 56.0),
     (-5.6, 55.15), (-5.4, 54.2), (-5.9, 53.4)],
    [(8.0, 56.7), (5.5, 56.0), (2.5, 55.0), (0.2, 54.0)],
    [(-20.5, 63.25), (-17.0, 61.5), (-13.0, 58.6), (-10.0, 56.3), (-8.2, 55.45)],
]
CROSSES = ['clonmacnoise', 'york', 'canterbury', 'hamburg']


def _cross_mark(sk, x, y, s=1.0, a=0.95):
    """a small inked cross-mark (Christian neighbours, the year 1000)"""
    sk.add(seg((x, y - 14 * s), (x, y + 14 * s)), w=2.4, a=a, wob=0.05, dur=0.06)
    sk.add(seg((x - 9 * s, y - 5 * s), (x + 9 * s, y - 5 * s)), w=2.4, a=a, wob=0.05, dur=0.06)


def _map_labels(view, pr):
    """(key, text, (x, y), size, caps, anchor, alpha) for each view's labels (key used by labels=(...))"""
    L = []

    def at(key, dx=0, dy=0):
        x, y = pr(*PLACES[key])
        return (x + dx, y + dy)

    if view == 'natl':
        L += [('iceland', 'Iceland', at('iceland', 0, 92), 40, True, 'mm', 1.0),
              ('norway', 'Norway', at('norway'), 40, True, 'mm', 1.0),
              ('denmark', 'Denmark', at('denmark', 70, 10), 40, True, 'lm', 1.0),
              ('britain', 'Britain', at('britain', 70, -4), 40, True, 'mm', 0.95),
              ('ireland', 'Ireland', at('ireland', -84, 64), 40, True, 'mm', 0.95),
              ('faroes', 'Faroes', at('faroes', 0, 46), 38, False, 'mm', 0.85),
              ('atlantic', 'North Atlantic', pr(-17.5, 58.5), 44, False, 'mm', 0.8),
              ('northsea', 'North Sea', pr(3.0, 56.6), 40, False, 'mm', 0.8)]
    elif view == 'british':
        L += [('britain', 'Britain', at('britain', 30, 40), 40, True, 'mm', 0.9),
              ('ireland', 'Ireland', at('ireland', 0, 20), 40, True, 'mm', 0.9),
              ('gosforth', 'Gosforth', at('gosforth', 22, -18), 38, True, 'lm', 1.0),
              ('irishsea', 'Irish Sea', pr(-5.5, 53.75), 38, False, 'mm', 0.8),
              ('northsea', 'North Sea', pr(2.0, 56.2), 40, False, 'mm', 0.8),
              ('atlantic', 'Atlantic', pr(-10.0, 55.6), 40, False, 'mm', 0.8)]
    elif view == 'irish':
        L += [('gosforth', 'Gosforth', at('gosforth', 26, 6), 42, True, 'lm', 1.0),
              ('cumbria', 'Cumbria', at('cumbria', 60, -70), 40, True, 'mm', 0.85),
              ('isle_of_man', 'Isle of Man', at('isle_of_man', 10, 92), 42, True, 'mm', 1.0),
              ('kirk_andreas', 'Kirk Andreas', at('kirk_andreas', -26, -6), 38, False, 'rm', 0.95),
              ('ireland', 'Ireland', pr(-6.35, 54.45), 40, True, 'mm', 0.85),
              ('scotland', 'Scotland', pr(-4.45, 54.98), 40, True, 'mm', 0.85),
              ('england', 'England', pr(-2.75, 53.9), 40, True, 'mm', 0.85),
              ('irishsea', 'Irish Sea', pr(-5.1, 53.75), 44, False, 'mm', 0.8)]
    return L


def map_card(sk, view='natl', t0=0.0, dur=5.0, labels=True, dots=None, ring=None, tracks=False, crosses=False,
             note=None, border=True, sea=True, land_wash=0.16, seed=3, safe=None, avoid=()):
    """An inked map inside the runestone band. Coastlines are real (Natural Earth 1:10m, cards_geo), drawn in a
    Lambert conformal conic projection; sea in thin horizontal strokes; land a faint ochre wash.
    view: 'natl' (Iceland, Norway, Denmark, the British Isles: shots 008, 114, 146) | 'british' (the British Isles,
          Gosforth marked: the wide start of shot 115's push-in) | 'irish' (Gosforth, the Isle of Man: shot 115).
    labels: True (all of the view's labels) | False | a tuple of label keys, e.g. ('iceland', 'norway').
    dots: place keys to mark with a ringed dot (default: none on natl, ('gosforth',) on british/irish,
          plus 'kirk_andreas' on irish).  ring: a place key whose dot gets a larger second ring (the 'ringed' dot).
    tracks: dotted ink ship tracks between Norway, the islands, Iceland, Ireland and Britain (shot 146).
    crosses: small cross-marks on Ireland, Britain and the Continent (shot 146).
    note: an italic line lower left inside the panel ('written in Iceland, 13th century').
    Returns {'proj', 'panel', 'pts': {place: (x, y)}, 'tracks': [Nx2], 'times': {...}}. Labels >= LBL_MIN.
    safe / avoid: as film 1 (cameras in which labels must stay title-safe; circles labels must not cover)."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    _MAPCTX['safe'] = safe if safe is not None else (1.0, 960, 540)
    _MAPCTX['avoid'] = tuple(avoid or ())
    _MAPCTX['boxes'] = []
    V = VIEWS[view]
    pr = ProjLCC(V['lon0'], V['lat1'], V['lat2'], V['fit'], MAP_BOX)
    panel = pr.panel
    px0, py0, px1, py1 = panel
    if border:
        runestone_band(sk, CARD_RECT, T0, dur * 0.22)
    sk.at(T0 + 0.05)
    sk.add(_close(_rect(px0 - 7, py0 - 7, px1 + 7, py1 + 7)), w=1.1, a=0.8, wob=0.2, dur=dur * 0.12)
    sk.add(_close(_rect(px0, py0, px1, py1)), w=1.8, a=0.95, wob=0.2, dur=dur * 0.12)
    LAND = getattr(GEO, V['data'])
    allp = np.vstack([np.asarray(R, float) for R in LAND])
    ext = (allp[:, 0].min(), allp[:, 0].max(), allp[:, 1].min(), allp[:, 1].max())
    rings, raw = [], []
    for R in LAND:
        Q = pr.P(R)
        out = (Q[:, 0].max() < px0 - 20 or Q[:, 0].min() > px1 + 20 or Q[:, 1].max() < py0 - 20 or
               Q[:, 1].min() > py1 + 20)
        rings.append(None if out else Q)
        raw.append(np.asarray(R, float))
    pieces = []
    for i, Q in enumerate(rings):
        if Q is None:
            continue
        span = max(np.ptp(Q[:, 0]), np.ptp(Q[:, 1]))
        if span < 5:
            continue
        Rr = np.vstack([raw[i], raw[i][:1]])
        C = np.vstack([Q, Q[:1]])
        # the clip box's own edges are not coast: cut the ring there
        art = np.zeros(len(C) - 1, bool)
        for ax, v in ((0, ext[0]), (0, ext[1]), (1, ext[2]), (1, ext[3])):
            on = np.abs(Rr[:, ax] - v) < 1e-6
            art |= on[:-1] & on[1:]
        runs, a_ = [], 0
        for j in np.where(art)[0]:
            if j + 1 - a_ >= 2:
                runs.append(C[a_:j + 1])
            a_ = j + 1
        if len(C) - a_ >= 2:
            runs.append(C[a_:])
        for Rn in runs:
            for S in _clip_line_rect(Rn, panel):
                pieces.append((S, 2.4 if span > 160 else (1.9 if span > 40 else 1.4)))
    pieces.sort(key=lambda p: -p[1])
    totlen = sum(ink2.plen(Q) for Q, _ in pieces) or 1
    tc = T0 + min(dur * 0.15, 0.35)
    t_coast = dur * 0.36
    t = tc
    for Q, ww in pieces:
        d = t_coast * ink2.plen(Q) / totlen
        sk.items.append(('s', sk.wobble(Q, 0.35), ww, 0.95, sk.layer, t, max(0.03, d)))
        t += d * 0.9
    live = [R for R in rings if R is not None]
    if land_wash > 0:
        for R in live:
            C = _clip_poly_rect(R, panel)
            if C is not None:
                sk.items.append(('w', C, tuple(OCHRE), land_wash, sk.layer, T0 + dur * 0.5, dur * 0.25))
    ts = T0 + dur * 0.48
    if sea:
        lines = _sea_lines(live, panel, rng, sp=8.5)
        td = dur * 0.30
        for Q in lines:
            f = (Q[0][1] - py0) / max(1, py1 - py0)
            sk.items.append(('s', sk.wobble(Q, 0.25), 0.9, 0.34, sk.layer, ts + td * f, 0.12))
    pts = {k: pr(*v) for k, v in PLACES.items()}
    tl_ = T0 + dur * 0.70
    sk.at(tl_)
    trk = []
    if tracks:
        for k, Tr in enumerate(TRACKS):
            P = smooth(*pr.P(Tr))
            trk.append(P)
            sk.at(tl_ + dur * 0.03 * k)
            _dotted(sk, P, red=False, dash=10, gap=9, w=3.2, dur=dur * 0.12)
    if crosses:
        sk.at(tl_ + dur * 0.1)
        for key in CROSSES:
            _cross_mark(sk, *pts[key], s=1.1)
    if dots is None:
        dots = {'natl': (), 'british': ('gosforth',), 'irish': ('gosforth', 'kirk_andreas')}[view]
    for key in dots:
        x, y = pts[key]
        _dot(sk, x, y, r=6 if key != 'kirk_andreas' else 4.5)
    if ring:
        x, y = pts[ring]
        sk.add(ell(x, y, 22, 22, 200, 16), w=2.0, a=0.95, wob=0.3, dur=0.3)
    sk.at(T0 + dur * 0.78)
    if labels:
        keys = None if labels is True else set(labels)
        for key, txt, (x, y), sz, caps, anc, a in _map_labels(view, pr):
            if keys is not None and key not in keys:
                continue
            _mlabel(sk, txt, x, y, size=sz, caps=caps, anchor=anc, a=a, track=(3 if not caps else None))
    if note:
        _mlabel(sk, note, px0 + 150, py1 - 40, size=40, caps=False, anchor='lm', a=0.95)   # clear of the knot
    # cartouche, top left inside the panel, with the card's green rule
    sk.at(T0 + dur * 0.9)
    title = V['title']
    cw_ = tw(title.upper(), LBL_MIN, 'serif', LBL_MIN * 0.16)
    if V.get('cart', 'tl') == 'br':      # lower right (natl: Iceland sits top left)
        bx0, by0 = px1 - 60 - cw_ - 8, py1 - 92 - 8
        sk.occ(_rect(bx0, by0, px1 - 8, py1 - 8), dur=0.2)
        sk.add(poly((bx0, py1 - 8), (bx0, by0), (px1 - 8, by0)), w=1.3, a=0.85, wob=0.1, dur=0.2)
    else:
        bx0, by0 = px0 + 8, py0 + 8
        sk.occ(_rect(bx0, by0, px0 + 60 + cw_, py0 + 92), dur=0.2)
        sk.add(poly((px0 + 8, py0 + 92), (px0 + 60 + cw_, py0 + 92), (px0 + 60 + cw_, py0 + 8)), w=1.3, a=0.85,
               wob=0.1, dur=0.2)
    label(sk, title, bx0 + 22, by0 + 36, size=LBL_MIN, anchor='lm')
    accent_rule(sk, bx0 + 58, by0 + 68, w=70, dur=0.25, lw=2.6)
    _MAPCTX['safe'], _MAPCTX['avoid'], _MAPCTX['boxes'] = None, (), None
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(proj=pr, panel=panel, pts=pts, tracks=trk, times=dict(coast=tc, sea=ts, labels=tl_))


def _km_len(lonlat):
    d = 0.0
    for (a, b), (c, e) in zip(lonlat, lonlat[1:]):
        dx = (c - a) * 111.32 * math.cos(math.radians((b + e) / 2))
        dy = (e - b) * 110.57
        d += math.hypot(dx, dy)
    return d


def _dotted(sk, P, red=True, dash=11.0, gap=8.0, w=3.4, dur=1.0):
    """a dotted (dashed) road along P, drawn from its first point"""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = d[-1]
    n = int(L // (dash + gap))
    t = sk.t
    for k in range(n + 1):
        a, b = k * (dash + gap), min(L, k * (dash + gap) + dash)
        if b - a < 2:
            continue
        ia, ib = int(np.searchsorted(d, a)), int(np.searchsorted(d, b))
        pa = np.array([np.interp(a, d, P[:, 0]), np.interp(a, d, P[:, 1])])
        pb = np.array([np.interp(b, d, P[:, 0]), np.interp(b, d, P[:, 1])])
        Q = np.vstack([pa, P[ia:ib], pb]) if ib > ia else np.vstack([pa, pb])
        sk.items.append(('r' if red else 's', Q, w if red else w * 0.7, 1.0, sk.layer, t + dur * k / max(1, n), 0.08))
    sk.t = t + dur


def map_marker(sk, x, y, t0=None, s=1.0, red=False):
    """a small ring-and-cross marker (the meadow), for a shot to place and slide over a map"""
    _t(sk, t0)
    sk.add(ell(x, y, 13 * s, 13 * s, 0, 12), w=1.8, wob=0.15)
    if red:
        sk.redfill(ellpoly(x, y, 5 * s, 5 * s, 12))
    else:
        sk.inkfill(ellpoly(x, y, 4 * s, 4 * s, 12))
    for a0 in (0, 90, 180, 270):
        c, s_ = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        sk.add(seg((x + c * 17 * s, y + s_ * 17 * s), (x + c * 25 * s, y + s_ * 25 * s)), w=1.5, wob=0.05)


def map_marker_items(x, y, s=1.0, L=60, a=1.0):
    """the marker as dynamic items (for S.dyn while it slides across a map)"""
    out = [('s', ell(x, y, 13 * s, 13 * s, 0, 12), 1.8, a, L), ('k', ellpoly(x, y, 4 * s, 4 * s, 12), a, L)]
    for a0 in (0, 90, 180, 270):
        c, s_ = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        out.append(('s', seg((x + c * 17 * s, y + s_ * 17 * s), (x + c * 25 * s, y + s_ * 25 * s)), 1.5, a, L))
    return out




# =================================================================== small emblems
def leaf_glyph(sk, x, y, s=1.0, ang=-0.5, a=1.0):
    """a small leaf in the accent green (the green earth / rebirth echo): outline, a light fill, a vein"""
    L = 46 * s
    up = smooth((0, 0), (L * 0.35, -L * 0.30), (L * 0.75, -L * 0.22), (L, 0))
    dn = smooth((L, 0), (L * 0.72, L * 0.22), (L * 0.32, L * 0.26), (0, 0))
    P = rot(np.vstack([up, dn[1:]]), (0, 0), ang) + (x, y)
    sk.redfill(P, a=0.45 * a, dur=0.3)
    sk.red(P, w=2.0 * max(0.7, s), a=a, wob=0.1, dur=0.2)
    sk.red(rot(np.array([(-L * 0.25, 0), (L * 0.85, 0)]), (0, 0), ang) + (x, y), w=1.4, a=a, wob=0.05, dur=0.1)
    return dict(x=x, y=y)


def sword_glyph(sk, x, y, s=1.0, ang=0.0, a=0.95):
    """a plain straight sword (blade, cross-guard, grip, pommel), hilt at the top; (x, y) = centre"""
    def R(P):
        return rot(np.asarray(P, float), (0, 0), ang) + (x, y)
    sk.add(R([(-3 * s, -30 * s), (-3 * s, 62 * s), (0, 72 * s), (3 * s, 62 * s), (3 * s, -30 * s)]), w=1.8, a=a,
           wob=0.05, dur=0.1)
    sk.add(R([(-16 * s, -30 * s), (16 * s, -30 * s)]), w=2.6, a=a, wob=0.05, dur=0.05)
    sk.add(R([(0, -31 * s), (0, -52 * s)]), w=3.0, a=a, wob=0.05, dur=0.05)
    sk.inkfill(R(ellpoly(0, -57 * s, 6 * s, 5 * s, 10)), a=a, dur=0.1)


def _flame(sk, x, y, s=1.0, a=1.0):
    """an ochre-and-umber flame (washes with ink tongues; never accent ink); (x, y) = foot centre"""
    tongues = [((-30, 0), (-40, -50), (-14, -84), (-20, -118)), ((-8, 0), (-22, -70), (10, -110), (2, -160)),
               ((16, 0), (34, -48), (20, -90), (32, -128))]
    out = smooth((-46 * s, 0), (-48 * s, -34 * s), (-34 * s, -70 * s), (-30 * s, -112 * s), (-14 * s, -80 * s),
                 (2 * s, -160 * s), (14 * s, -96 * s), (28 * s, -122 * s), (34 * s, -70 * s), (48 * s, -36 * s),
                 (44 * s, 0))
    shape = np.vstack([out + (x, y), [(x + 44 * s, y), (x - 46 * s, y)]])
    sk.wash(shape, FIRE, a=0.55 * a, dur=0.5)
    core = smooth((-24 * s, 0), (-16 * s, -50 * s), (4 * s, -92 * s), (18 * s, -46 * s), (24 * s, 0))
    sk.wash(np.vstack([core + (x, y), [(x - 24 * s, y)]]), EMBER, a=0.4 * a, dur=0.5)
    for P in tongues:
        sk.add(smooth(*[(x + px * s, y + py * s) for px, py in P]), w=2.0, a=a * 0.9, wob=0.3, dur=0.12)
    sk.add(out + (x, y), w=1.6, a=a * 0.75, wob=0.4, dur=0.2)


def _ship_glyph(sk, x, y, s=1.0, pyre=True, a=0.95):
    """a small clinker longship in side view (curled stem and stern posts, two strakes), a pyre amidships"""
    keel = smooth((-120, -18), (-90, 14), (-30, 24), (30, 24), (90, 14), (122, -20))
    gun = smooth((-108, -24), (-50, -6), (0, -4), (50, -6), (110, -26))
    stern = smooth((-120, -18), (-136, -46), (-128, -72), (-114, -66))
    stem = smooth((122, -20), (138, -48), (130, -74), (116, -68))
    for P, ww in ((keel, 2.6), (gun, 2.2), (stern, 2.4), (stem, 2.4)):
        sk.add(np.asarray(P) * s + (x, y), w=ww * max(0.8, s), a=a, wob=0.2, dur=0.15)
    for f in (0.35, 0.68):
        st = smooth((-112 + 6 * f, -20 + 36 * f), (-50, -4 + 22 * f), (0, -2 + 24 * f), (50, -4 + 22 * f),
                    (114 - 6 * f, -22 + 36 * f))
        sk.add(st * s + (x, y), w=1.3, a=a * 0.8, wob=0.15, dur=0.12)
    hull = np.vstack([keel, gun[::-1]]) * s + (x, y)
    sk.wash(hull, UMBERW, a=0.32, dur=0.5)
    if pyre:
        for k in range(4):
            yy = y - 8 * s - k * 9 * s
            sk.add(seg((x - (34 - 4 * k) * s, yy), (x + (34 - 4 * k) * s, yy)), w=2.0, a=a, wob=0.1, dur=0.05)


def _sleeper_glyph(sk, x, y, s=1.0, a=0.95):
    """a sleeping head in profile on a pillow, eyes closed"""
    sk.occ(ellpoly(x, y - 6 * s, 52 * s, 44 * s, 24), dur=0.2)
    pil = smooth((-92, 40), (-96, 18), (-60, 8), (40, 10), (96, 16), (92, 40))
    sk.add(pil * s + (x, y), w=2.0, a=a, wob=0.2, dur=0.2)
    sk.add(smooth((-92, 40), (0, 44), (92, 40)) * s + (x, y), w=2.0, a=a, wob=0.2, dur=0.15)
    head = smooth((34, 12), (-2, 16), (-42, 6), (-52, -26), (-30, -56), (8, -62), (34, -48), (44, -30), (50, -20),
                  (46, -14), (50, -6), (42, 0), (40, 10))
    sk.add(head * s + (x, y), w=2.4, a=a, wob=0.15, dur=0.25)
    sk.add(arc(x + 26 * s, y - 28 * s, 9 * s, 5 * s, 10, 170, 10), w=1.6, a=a, wob=0.05, dur=0.08)
    for k in range(3):
        sk.add(seg((x + (20 + 5 * k) * s, y - 22 * s), (x + (19 + 5 * k) * s, y - 17 * s)), w=1.0, a=a * 0.8,
               wob=0, dur=0.03)
    for k in range(5):
        sk.add(smooth((-40 + 6 * k, -40 + 10 * k * 0.3), (-20 + 6 * k, -56 + 2 * k), (6 + 4 * k, -60 + k)) * s + (x, y),
               w=1.2, a=a * 0.75, wob=0.2, dur=0.05)
    sk.add(arc(x - 6 * s, y - 20 * s, 8 * s, 11 * s, -60, 200, 12), w=1.4, a=a * 0.8, wob=0.05, dur=0.06)


def _jaw_glyph(sk, x, y, s=1.0, a=0.95):
    """a wolf's head in profile, jaws open (facing right); (x, y) = centre"""
    upper = smooth((-70, -20), (-40, -58), (0, -60), (50, -40), (96, -30))
    snout_u = smooth((96, -30), (100, -22), (92, -16))
    teeth_u = [(92, -16)]
    for k in range(7):
        xx = 88 - k * 12
        teeth_u += [(xx - 3, -6 + (k % 2) * 2), (xx - 6, -15)]
    lower = smooth((-40, 34), (10, 30), (60, 22), (90, 12))
    teeth_l = [(90, 12)]
    for k in range(6):
        xx = 84 - k * 12
        teeth_l += [(xx - 3, 2 - (k % 2) * 2), (xx - 6, 11)]
    for P, ww in ((upper, 2.6), (snout_u, 2.4), (lower, 2.6)):
        sk.add(np.asarray(P) * s + (x, y), w=ww, a=a, wob=0.15, dur=0.15)
    sk.add(np.array(teeth_u) * s + (x, y), w=1.4, a=a, wob=0.0, dur=0.12)
    sk.add(np.array(teeth_l) * s + (x, y), w=1.4, a=a, wob=0.0, dur=0.12)
    sk.add(smooth((-70, -20), (-80, 10), (-40, 34)) * s + (x, y), w=2.4, a=a, wob=0.15, dur=0.1)
    sk.add(poly((-44, -54), (-34, -92), (-14, -60)) * s + (x, y), w=2.2, a=a, wob=0.1, dur=0.1)
    sk.add(smooth((6, -30), (16, -36), (26, -30)) * s + (x, y), w=1.8, a=a, wob=0.05, dur=0.05)
    sk.add(smooth((-60, -10), (-30, 0), (-4, -6)) * s + (x, y), w=1.0, a=a * 0.6, wob=0.2, dur=0.05)


STORY = [('the dream', 'sleeper'), ('the pyre', 'ship'), ('the winter', 'snow'), ('the wolf', 'jaw'),
         ('the fire', 'flame'), ('the green earth', 'leaf')]
STORY_X0, STORY_DX, STORY_Y = 560, 620, 560


def story_emblem(sk, k, x, y, s=1.0):
    """the emblem of STORY[k] centred about (x, y)"""
    kind = STORY[k][1]
    if kind == 'sleeper':
        _sleeper_glyph(sk, x, y + 10 * s, s)
    elif kind == 'ship':
        _ship_glyph(sk, x, y + 20 * s, s * 0.95)
    elif kind == 'snow':
        weather_mark(sk, 'snow', x, y, s=1.15 * s)
    elif kind == 'jaw':
        _jaw_glyph(sk, x - 10 * s, y + 4 * s, s)
    elif kind == 'flame':
        _flame(sk, x, y + 70 * s, s * 0.85)
    elif kind == 'leaf':
        leaf_glyph(sk, x - 40 * s, y + 18 * s, s=1.7 * s, ang=-0.45)


def _swords_glyph(sk, x, y, s=1.0):
    sword_glyph(sk, x, y, s * 0.55, ang=0.6)
    sword_glyph(sk, x, y, s * 0.55, ang=-0.6)


# =================================================================== family trees
def family_tree(sk, which='loki', t0=0.0, dur=5.0, rect=CARD_RECT, card=True, x=None, y=None, lift=0.0):
    """which='loki' (shot 069): LOKI + ANGRBODA over their three children, FENRIR 'the wolf', JORMUNGAND 'the Midgard
       Serpent', HEL, on a card in the runestone band with its green rule.
    which='baldr' (shot 012, caption form): ODIN + FRIGG, a short drop, BALDR, on a small paper patch over the
       picture at (x, y) (default upper right, 1500, 150); lift lights it on a night picture.
    Returns {'pos': {name: (x, y)}}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    pos = {}
    if which == 'baldr':
        x = 1500 if x is None else x
        y = 150 if y is None else y
        sz = 44
        wtop = tw('ODIN + FRIGG', sz, 'serif', sz * 0.16)
        r = _rect(x - wtop / 2 - 40, y - 46, x + wtop / 2 + 40, y + 160)
        sk.occ(r, dur=0.3)
        if lift > 0:
            sk.glow(r, a=lift, dur=0.4)
        sk.at(T0 + LEAD)
        label(sk, 'Odin', x - 34, y, size=sz, anchor='rm')
        _text(sk, '+', x, y - 2, size=40, font='serif')
        label(sk, 'Frigg', x + 34, y, size=sz, anchor='lm')
        sk.add(seg((x, y + 30), (x, y + 78)), w=1.8, dur=0.2)
        label(sk, 'Baldr', x, y + 112, size=sz + 4)
        pos = dict(odin=(x - 112, y), frigg=(x + 112, y), baldr=(x, y + 112))
        _fit(sk, i0, T0, dur, stretch=False)
        return dict(pos=pos, patch=r)
    if card:
        runestone_band(sk, rect, T0, dur * 0.25)
    sz = 48
    pos = {'loki': (700, 300), 'angrboda': (1220, 300), 'fenrir': (480, 600), 'jormungand': (960, 600),
           'hel': (1440, 600)}
    sk.at(T0 + LEAD)
    label(sk, 'Loki', *pos['loki'], size=sz)
    _text(sk, '+', 960, 297, size=44, font='serif')
    label(sk, 'Angrboda', *pos['angrboda'], size=sz)
    yb = 450
    sk.add(seg((960, 336), (960, yb)), w=1.9, dur=0.2)
    sk.add(seg((480, yb), (1440, yb)), w=1.9, dur=0.3)
    for k in ('fenrir', 'jormungand', 'hel'):
        sk.add(seg((pos[k][0], yb), (pos[k][0], pos[k][1] - 40)), w=1.9, dur=0.12)
    for k, nm, sub in (('fenrir', 'Fenrir', 'the wolf'), ('jormungand', 'Jormungand', 'the Midgard Serpent'),
                       ('hel', 'Hel', None)):
        label(sk, nm, *pos[k], size=sz)
        if sub:
            _text(sk, sub, pos[k][0], pos[k][1] + 58, size=40, font='serif_i', a=0.9)
    accent_rule(sk, 960, 730, w=110, dur=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(pos=pos)


# =================================================================== timelines
TL_Y = 560
TL_X0, TL_X1 = 160, 3200
TL_BREAK = (520, 580)


def TL_X(year):
    """world x of a year on the history timeline: 500-600 at 2 px/yr, a break, 850-1400 at 5 px/yr"""
    if year <= 650:
        return 300 + (year - 500) * 2.0
    return 600 + (year - 850) * 5.0


# key: (year or (y0, y1), lines (first = name), side, glyph)
TL_MARKS = {
    'dimsun': (536, ['536', 'the sun dimmed'], 'up', 'sun'),
    'gosforth': ((920, 950), ['Gosforth Cross', 'c. 920–950'], 'down_l', 'stone'),
    'voluspa': ((985, 1015), ['Voluspa composed', 'often placed c. 1000 (uncertain)'], 'up', 'soft'),
    'iceland': ((999, 1000), ['Iceland adopts Christianity', '999 or 1000'], 'down_r', 'cross'),
    'snorri': (1220, ['Snorri Sturluson', 'c. 1220'], 'up', 'book'),
    'codex': (1270, ['Codex Regius', 'c. 1270'], 'down', 'book'),
    'hauksbok': ((1302, 1310), ['Hauksbok', '14th century'], 'up', 'book'),
}


def tl_line(sk, x0, x1, t0=None, dur=1.0, y=TL_Y):
    """ink a stretch of the history timeline's axis from x0 to x1 (left to right); the break mark when crossed"""
    _t(sk, t0)
    T0 = sk.t
    a, b = max(TL_X0, x0), min(TL_X1, x1)
    if b <= a:
        return
    pieces = []
    if a < TL_BREAK[0]:
        pieces.append((a, min(b, TL_BREAK[0])))
    if b > TL_BREAK[1]:
        pieces.append((max(a, TL_BREAK[1]), b))
    L = b - a
    for p, q in pieces:
        tt = T0 + dur * (p - a) / L
        sk.items.append(('s', sk.wobble(seg((p, y), (q, y)), 0.3), 3.0, 1.0, sk.layer, tt, dur * (q - p) / L))
    if a <= TL_BREAK[0] <= b:
        tt = T0 + dur * (TL_BREAK[0] - a) / L
        for dx in (TL_BREAK[0] + 8, TL_BREAK[1] - 8):
            sk.items.append(('s', seg((dx - 10, y + 18), (dx + 10, y - 18)), 2.2, 1.0, sk.layer, tt, 0.15))
    sk.t = T0 + dur


def _tl_glyph(sk, kind, x, y):
    """the small marker drawn above the axis at x (book, stone, cross, soft bracket, dimmed sun, tick)"""
    if kind == 'book':
        sk.occ(_rect(x - 22, y - 70, x + 22, y - 26), dur=0.1)
        sk.add(_close(_rect(x - 20, y - 68, x + 20, y - 28)), w=2.0, wob=0.1, dur=0.12)
        sk.add(seg((x - 15, y - 68), (x - 15, y - 28)), w=1.4, wob=0.05, dur=0.05)
        sk.wash(_rect(x - 20, y - 68, x + 20, y - 28), UMBERW, a=0.4, dur=0.3)
        sk.add(seg((x, y - 24), (x, y + 16)), w=2.6)
    elif kind == 'stone':
        P = np.array([(x - 10, y - 22), (x - 9, y - 66), (x - 18, y - 72), (x - 18, y - 92), (x, y - 100),
                      (x + 18, y - 92), (x + 18, y - 72), (x + 9, y - 66), (x + 10, y - 22)], float)
        sk.wash(P, STONE, a=0.55, dur=0.3)
        sk.add(P, w=2.0, wob=0.1, dur=0.15)
        sk.add(ell(x, y - 82, 9, 9, 0, 10), w=1.4, wob=0.05, dur=0.08)
        sk.add(seg((x - 24, y - 22), (x + 24, y - 22)), w=2.0, wob=0.05, dur=0.05)
        sk.add(seg((x, y - 20), (x, y + 16)), w=2.6)
    elif kind == 'cross':          # below the axis (Voluspa's soft bracket shares the year 1000 above it)
        sk.add(seg((x, y - 12), (x, y + 12)), w=2.6)
        _cross_mark(sk, x, y + 48, s=1.8)
    elif kind == 'soft':
        for k in range(9):
            a0, a1 = 200 + k * 16, 208 + k * 16
            sk.add(arc(x, y, 48, 48, a0, a1, 4), w=1.8, a=0.85, wob=0.0, dur=0.03)
        _text(sk, '?', x, y - 70, size=46, font='serif_i', a=0.9)
    elif kind == 'sun':
        sk.add(ell(x, y - 56, 22, 22, 0, 12), w=2.0, wob=0.1, dur=0.12)
        for k in range(4):
            yy = y - 70 + k * 9
            sk.add(seg((x - 34, yy), (x + 34, yy)), w=1.2, a=0.7, wob=0.2, dur=0.04)
        sk.add(seg((x, y - 26), (x, y + 16)), w=2.6)
    else:
        sk.add(seg((x, y - 16), (x, y + 16)), w=2.6)
        sk.inkfill(ellpoly(x, y, 6, 6, 14), dur=0.2)


def tl_mark(sk, key, t0=None, dur=1.2, y=TL_Y, accent=False, red=None):
    """ink one marker of the history timeline (glyph, leader, lettering). accent=True: the date gets the green rule.
    Returns the marker's x (centre)."""
    accent = accent or bool(red)
    _t(sk, t0)
    T0 = sk.t
    i0 = len(sk.items)
    yr, lines, side, glyph = TL_MARKS[key]
    if isinstance(yr, tuple):
        xa, xb = TL_X(yr[0]), TL_X(yr[1])
        x = (xa + xb) / 2
        if xb - xa > 20 and glyph != 'soft':
            sk.add(seg((xa, y - 12), (xa, y + 12)), w=2.0)
            sk.add(seg((xb, y - 12), (xb, y + 12)), w=2.0)
            sk.add(seg((xa, y - 7), (xb, y - 7)), w=1.4)
            sk.add(seg((xa, y + 7), (xb, y + 7)), w=1.4)
    else:
        x = TL_X(yr)
    _tl_glyph(sk, glyph, x, y)
    if side == 'up':
        y1 = y - 118
        sk.add(seg((x, y - 104), (x, y1)), w=1.2, a=0.7)
        ys = [y1 - 34 - 46 * (len(lines) - 1 - k) for k in range(len(lines))]
        ax, anc = x, 'mm'
    elif side == 'down':
        y1 = y + 70
        sk.add(seg((x, y + 20), (x, y1)), w=1.4, a=0.8)
        ys = [y1 + 32 + 46 * k for k in range(len(lines))]
        ax, anc = x, 'mm'
    else:
        dx = -150 if side == 'down_l' else 150
        y1 = y + 110 + (30 if glyph == 'cross' else 0)
        ys0 = y + (66 if glyph == 'cross' else 20)
        sk.add(quad((x, ys0), (x, ys0 + 60), (x + dx * 0.8, y1)), w=1.4, a=0.8)
        ys = [y1 + 32 + 46 * k for k in range(len(lines))]
        ax, anc = x + dx, ('rm' if dx < 0 else 'lm')
    for k, (ln, yy) in enumerate(zip(lines, ys)):
        if k == 0:
            _text(sk, ln, ax, yy, size=44, font='serif', anchor=anc)
        else:
            _text(sk, ln, ax, yy, size=SUB_MIN + 4, font='serif_i', anchor=anc, a=0.9)
    if accent:
        accent_rule(sk, ax if anc == 'mm' else (ax - 60 if anc == 'rm' else ax + 60), ys[-1] + 34, w=70, dur=0.3,
                    lw=2.8)
    _fit(sk, i0, T0, dur, stretch=False)
    return x


def _tl_cx(key):
    yr = TL_MARKS[key][0]
    return TL_X((yr[0] + yr[1]) / 2) if isinstance(yr, tuple) else TL_X(yr)


def tl_span(sk, key_a, key_b, text, t0=None, dur=1.0, y=TL_Y + 300):
    """a bracket under the axis spanning two markers, with a label ('more than two centuries')"""
    _t(sk, t0)
    T0 = sk.t
    i0 = len(sk.items)
    xa, xb = _tl_cx(key_a), _tl_cx(key_b)
    sk.add(poly((xa, y - 18), (xa, y), (xb, y), (xb, y - 18)), w=1.6, a=0.9)
    sk.add(seg(((xa + xb) / 2, y), ((xa + xb) / 2, y + 16)), w=1.6, a=0.9)
    _text(sk, text, (xa + xb) / 2, y + 54, size=44, font='serif_i')
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(xa=xa, xb=xb, y=y)


def _tl_bands(sk, x0, x1, t0, dur):
    band_strip(sk, x0, x1, 92, t0, dur)
    band_strip(sk, x0, x1, 988, t0, dur)


def timeline(sk, form='history', t0=0.0, dur=4.0, x_from=None, x_to=None, marks=('iceland', 'snorri', 'codex'),
             upto=6, bands=True, accent_first=False):
    """The long timelines the camera travels along (world wider than the frame; bands of the runestone ribbon above
    and below).
    form='history' (shots 009, 107, 123, 151): axis at y=560 from x 160 to 3200 (TL_X(year)); inks the axis from
       x_from to x_to over dur and each key of `marks` (TL_MARKS) as the line reaches it. Later reveals: tl_line,
       tl_mark, tl_span (e.g. tl_span(sk, 'iceland', 'snorri', 'more than two centuries'); tl_span(sk, 'gosforth',
       'snorri', 'some three centuries')).
    form='story' (shot 005): one line from x 300 to 4060 with STORY's six emblems (the dream, the pyre, the winter,
       the wolf, the fire, the green earth: the leaf is the only green), the first `upto` of them, each set as the
       line reaches it. Emblem k sits at x = STORY_X0 + k * STORY_DX.
    form='tally' (shot 058): a card: six tally strokes, three under crossed swords, three under snowflakes, no sun
       between; 'three winters of war' / 'three winters, no summer'; FIMBULVETR, 'the great winter'.
    Returns {'x': {key: x}, 'y', 'x_of': TL_X, 'width'} (history), {'xs': [...], 'y'} (story) or {'xs'} (tally)."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if form == 'story':
        a = 300 if x_from is None else x_from
        b = STORY_X0 + 5 * STORY_DX + 400 if x_to is None else x_to
        if bands:
            _tl_bands(sk, a - 200, b + 200, T0, dur)
        y = STORY_Y
        sk.items.append(('s', sk.wobble(seg((a, y + 120), (b, y + 120)), 0.3), 3.0, 1.0, sk.layer, T0, dur * 0.85))
        xs = []
        for k in range(min(upto, 6)):
            x = STORY_X0 + k * STORY_DX
            xs.append(x)
            f = (x - a) / max(1, b - a)
            sk.at(T0 + dur * 0.85 * max(0.0, min(1.0, f)) - 0.1)
            j0 = len(sk.items)
            story_emblem(sk, k, x, y - 30, s=1.4)
            sk.add(seg((x, y + 108), (x, y + 132)), w=2.4)
            _text(sk, STORY[k][0], x, y + 190, size=46, font='serif_i')
            _fit(sk, j0, sk.items[j0][-2] if len(sk.items) > j0 else T0, min(1.0, dur * 0.15), stretch=False)
        accent_rule(sk, a + 60, y + 150, w=70, t0=T0 + 0.2, dur=0.3)
        sk.t = T0 + dur
        return dict(xs=xs, y=y + 120, width=b + 400)
    if form == 'tally':
        runestone_band(sk, CARD_RECT, T0, dur * 0.25)
        sk.at(T0 + LEAD)
        label(sk, 'Fimbulvetr', 960, 200, size=50)
        _text(sk, '“the great winter”', 960, 262, size=44, font='serif_i', a=0.9)
        accent_rule(sk, 960, 310, w=100, dur=0.3)
        xs = [520 + 150 * k + (90 if k >= 3 else 0) for k in range(6)]
        for k, x in enumerate(xs):
            sk.at(T0 + dur * (0.3 + 0.08 * k))
            if k < 3:
                _swords_glyph(sk, x, 440, s=1.0)
            else:
                weather_mark(sk, 'snow', x, 440, s=0.8)
            sk.add(seg((x + 2, 530), (x - 2, 760)), w=4.2, wob=0.4, dur=0.15)
        _text(sk, 'three winters of war', (xs[0] + xs[2]) / 2, 830, size=44, font='serif_i')
        _text(sk, 'three winters, no summer', (xs[3] + xs[5]) / 2, 830, size=44, font='serif_i')
        _fit(sk, i0, T0, dur, stretch=False)
        return dict(xs=xs)
    a = TL_X0 if x_from is None else x_from
    b = TL_X1 if x_to is None else x_to
    if bands:
        _tl_bands(sk, a - 160, b + 160, T0, dur)
    tl_line(sk, a, b, T0, dur * 0.8)
    xs = {}
    for k, key in enumerate(marks):
        x = _tl_cx(key)
        f = (x - a) / max(1, b - a)
        xs[key] = tl_mark(sk, key, T0 + dur * 0.8 * max(0, min(1, f)) + 0.05, dur=min(1.4, dur * 0.35),
                          accent=(accent_first and k == 0))
    sk.t = T0 + dur
    return dict(x={k: _tl_cx(k) for k in TL_MARKS}, drawn=xs, y=TL_Y, x_of=TL_X, width=TL_X1 + 160)


# =================================================================== the duels
DUELS = [('Odin', 'Fenrir'), ('Thor', 'the Serpent'), ('Freyr', 'Surt'), ('Tyr', 'Garm'), ('Heimdall', 'Loki')]
DUEL_Y0, DUEL_DY, VIDAR_Y = 230, 118, 880


def duel_pair(sk, k, t0=None, dur=0.9, vidar=False):
    """ink pair k (0..4) of DUELS, or VIDAR - FENRIR (vidar=True): left name, the short line, right name"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    a, b = ('Vidar', 'Fenrir') if vidar else DUELS[k]
    y = VIDAR_Y if vidar else DUEL_Y0 + k * DUEL_DY
    label(sk, a, 900, y, size=50, anchor='rm')
    sk.add(seg((928, y + 2), (992, y + 1)), w=3.0, dur=0.25)
    label(sk, b, 1020, y, size=50, anchor='lm')
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(y=y)


def duels_card(sk, t0=0.0, dur=4.0, n=5, vidar=False, pair_times=None, times=None):
    """The duels card (shot 089): ODIN - FENRIR / THOR - THE SERPENT / FREYR - SURT / TYR - GARM / HEIMDALL - LOKI,
    a short ink line between each pair; below a green rule, VIDAR - FENRIR (vidar=True). Three ways to time it:
      n           ink the first n pairs, spread evenly over dur (the card is retimed to fit dur);
      pair_times  [absolute t, ...] (one per pair, in order; None or a missing entry = that pair is not inked by
                  this call), the card is not retimed;
      times       fix round 1 (critique #8): {pair index 0..4 or 'vidar': absolute t} - each named pair inks exactly
                  at its time (as the narration names it) and no other pair, no dash and no empty slot is drawn
                  until its own time; the band and the green rule start at the cut (t0).
    Later pairs can also be added at any time with duel_pair(sk, k, t) / duels_add(sk, k, t).
    Returns {'ys': [...], 'vidar_y', 'times': {k: t inked}}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if times is not None:
        runestone_band(sk, CARD_RECT, T0, min(1.2, max(0.6, dur * 0.25)))
        accent_rule(sk, 960, 800, w=110, t0=T0 + LEAD + 0.2, dur=0.3)
        done = {}
        for k, tk in sorted(((k, v) for k, v in times.items() if v is not None), key=lambda kv: kv[1]):
            if k == 'vidar':
                duel_pair(sk, 0, max(T0, tk), dur=0.8, vidar=True)
            else:
                duel_pair(sk, int(k), max(T0, tk), dur=0.8)
            done[k] = max(T0, tk)
        sk.t = max([T0 + dur] + [v + 0.8 for v in done.values()])
        return dict(ys=[DUEL_Y0 + k * DUEL_DY for k in range(5)], vidar_y=VIDAR_Y, times=done)
    runestone_band(sk, CARD_RECT, T0, dur * 0.25 if not pair_times else 1.0)
    done = {}
    for k in range(n):
        if pair_times:
            tk = pair_times[k] if k < len(pair_times) else None
            if tk is None:
                continue
        else:
            tk = T0 + LEAD + dur * 0.55 * k / max(1, n)
        duel_pair(sk, k, tk, dur=0.9 if pair_times else dur * 0.12)
        done[k] = tk
    accent_rule(sk, 960, 800, w=110, t0=(T0 + 0.6 if pair_times else T0 + dur * 0.3), dur=0.3)
    if vidar:
        tv = pair_times[n] if pair_times and len(pair_times) > n else T0 + dur * 0.85
        if tv is not None:
            duel_pair(sk, 0, tv, dur=0.9 if pair_times else dur * 0.12, vidar=True)
            done['vidar'] = tv
    if not pair_times:
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(ys=[DUEL_Y0 + k * DUEL_DY for k in range(5)], vidar_y=VIDAR_Y, times=done)


def duels_add(sk, k, t, dur=0.8):
    """add one pair to a duels card at absolute time t, exactly when it is named: k = 0..4 (DUELS) or 'vidar'"""
    if k == 'vidar':
        return duel_pair(sk, 0, t, dur=dur, vidar=True)
    return duel_pair(sk, int(k), t, dur=dur)


# =================================================================== versions tables
VERSIONS = {
    'wolf_sun': dict(title='The wolf and the sun', head=('Source', 'Who swallows the sun'),
                     rows=[('Vaf thrudnismal 46–47', None, 'Fenrir himself', None),
                           ('Voluspa 40', None, 'one of Fenrir’s brood', None)],
                     foot='Snorri: “the wolf”; elsewhere named Skoll'),
    'mighty': dict(title='The mighty one, Voluspa 65', head=('Copy', 'The stanza'),
                   rows=[('Codex Regius (R)', 'c. 1270', 'no', 'blank'),
                         ('Hauksbok (H)', '14th century', 'yes', None),
                         ('Snorri', 'c. 1220', 'not quoted', None)]),
    'rebirth': dict(title='The earth rises again', head=('Source', 'Rebirth'),
                    rows=[('Voluspa, Codex Regius', 'c. 1270', 'yes', 'leaf'),
                          ('Voluspa, Hauksbok', '14th century', 'yes', 'leaf'),
                          ('Vaf thrudnismal', 'sons of the gods, the sun’s daughter, Lif and Lifthrasir', 'yes',
                           'leaf')]),
}
SNORRI_ONLY = ['Tyr and Garm', 'Heimdall and Loki', 'the nails of Naglfar', 'Vidar’s shoe',
               'Loki in the cave as Thokk']


def steering_oar(sk, x, y, s=1.0, a=0.95):
    """a ship's side rudder (the 'helm'): a round shaft with the tiller across its head and a broad blade below,
    its trailing edge curved; (x, y) = foot of the blade"""
    def P(*pts):
        return np.array([(x + px * s, y + py * s) for px, py in pts], float)
    blade = np.vstack([P((-8, -176), (-12, -90), (-14, -10)), smooth(*P((-14, -10), (0, 4), (30, 2), (48, -14))),
                       smooth(*P((48, -14), (50, -70), (38, -130), (12, -182)))])
    sk.wash(blade, UMBERW, a=0.32, dur=0.4)
    sk.add(np.vstack([blade, blade[:1]]), w=2.4, a=a, wob=0.15, dur=0.25)
    sk.add(P((-6, -176), (-4, -340)), w=2.0, a=a, wob=0.1, dur=0.12)
    sk.add(P((8, -180), (8, -340)), w=2.0, a=a, wob=0.1, dur=0.12)
    sk.add(smooth(*P((-4, -340), (2, -348), (8, -340))), w=2.0, a=a, wob=0.05, dur=0.05)
    sk.add(P((2, -318), (-112, -300)), w=3.0, a=a, wob=0.1, dur=0.12)
    sk.add(P((-12, -240), (18, -240)), w=2.4, a=a, wob=0.05, dur=0.05)
    for k in range(4):
        yy = -150 + 34 * k
        sk.add(P((-10, yy), (40 - abs(k - 2) * 4, yy + 6)), w=1.1, a=a * 0.6, wob=0.1, dur=0.04)


def _table(sk, spec, T0, dur, rows_revealed, cols=(200, 1000, 1720), ht=330, rh=150):
    rows = spec['rows']
    ht += 50 * (3 - len(rows))
    n = len(rows) if rows_revealed is None else max(1, min(len(rows), rows_revealed))
    sk.at(T0 + LEAD)
    label(sk, spec['title'], 960, 170, size=46)
    accent_rule(sk, 960, 222, w=110, dur=0.3)
    for x, txt in zip((cols[0] + 20, cols[1] + 20), spec['head']):
        label(sk, txt, x, ht - 34, size=LBL_MIN, anchor='lm', a=0.85)
    sk.add(seg((cols[0], ht), (cols[2], ht)), w=2.2, dur=0.4)
    sk.items.append(('s', sk.wobble(seg((cols[1], ht - 56), (cols[1], ht + n * rh)), 0.2), 1.2, 0.6, sk.layer,
                     T0 + dur * 0.1, dur * 0.15))
    per = dur * 0.7 / n
    out = []
    for k in range(n):
        src, sub, val, extra = rows[k]
        ya, yb = ht + k * rh, ht + (k + 1) * rh
        ym = (ya + yb) / 2
        tt = T0 + dur * 0.22 + per * k
        sk.at(tt)
        if sub and len(sub) > 24:      # a long gloss spans the row under both columns
            _text(sk, src, cols[0] + 20, ym - 22, size=48, font='serif', anchor='lm')
            _text(sk, sub, cols[0] + 22, ym + 36, size=SUB_MIN + 4, font='serif_i', anchor='lm', a=0.85)
        else:
            _text(sk, src, cols[0] + 20, ym - (18 if sub else 0), size=48, font='serif', anchor='lm')
            if sub:
                _text(sk, sub, cols[0] + 22, ym + 36, size=SUB_MIN + 4, font='serif_i', anchor='lm', a=0.85)
        vx = cols[1] + 40
        if extra == 'blank':
            _dashed_rect(sk, (vx - 10, ya + 30, vx + 220, yb - 30), dur=per * 0.2)
            _text(sk, val, vx + 260, ym, size=48, font='serif_i', anchor='lm')
        elif extra == 'leaf':
            _text(sk, val, vx, ym - (18 if sub and len(sub) > 24 else 0), size=48, font='serif_i', anchor='lm')
            leaf_glyph(sk, vx + 150, ym - (22 if sub and len(sub) > 24 else 4), s=0.9, ang=-0.5)
        else:
            _text(sk, val, vx, ym, size=48, font='serif_i', anchor='lm')
        sk.add(seg((cols[0], yb), (cols[2], yb)), w=1.2, a=0.6, dur=per * 0.15)
        out.append((ya, yb, tt))
    if spec.get('foot'):
        sk.at(T0 + dur * 0.9)
        _text(sk, spec['foot'], cols[0] + 20, ht + n * rh + 70, size=40, font='serif_i', anchor='lm', a=0.9)
    return out


def versions_table(sk, kind='wolf_sun', t0=0.0, dur=5.0, rows_revealed=None, card=True):
    """The 'versions' cards (plan 5d), in the runestone band, filled row by row:
      'wolf_sun' (065) two rows + Snorri footnote;  'steers' (076) two helms side by side, a name under each;
      'snorri' (110) the list 'Only in Snorri';  'mighty' (143) R no (an empty dashed cell) / H yes / Snorri not
      quoted;  'rebirth' (144) three rows, each 'yes' with a small green leaf.
    rows_revealed: how many rows this call inks (default all). Returns {'rows': [(y_top, y_bot, t)]}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if card:
        runestone_band(sk, CARD_RECT, T0, dur * 0.2)
    rows = []
    if kind == 'steers':
        sk.at(T0 + LEAD)
        label(sk, 'Who steers the ship', 960, 170, size=46)
        accent_rule(sk, 960, 222, w=110, dur=0.3)
        for k, (x, who, src, q) in enumerate(((620, 'Hrym', 'Snorri', 'a giant'),
                                             (1300, 'Loki', 'Voluspa 51', '“at the helm stands Loki”'))):
            sk.at(T0 + dur * (0.25 + 0.35 * k))
            steering_oar(sk, x + 10, 700, s=1.15)
            label(sk, who, x, 790, size=50)
            _text(sk, q, x, 852, size=44, font='serif_i', a=0.9)
            _text(sk, src, x, 910, size=SUB_MIN + 4, font='serif_i', a=0.8)
            rows.append((700, 930, T0 + dur * (0.25 + 0.35 * k)))
    elif kind == 'snorri':
        sk.at(T0 + LEAD)
        label(sk, 'Only in Snorri', 960, 200, size=50)
        accent_rule(sk, 960, 256, w=110, dur=0.3)
        n = len(SNORRI_ONLY) if rows_revealed is None else rows_revealed
        for k, item in enumerate(SNORRI_ONLY[:n]):
            y = 360 + k * 112
            sk.at(T0 + dur * (0.25 + 0.13 * k))
            sk.add(seg((640, y + 4), (672, y + 4)), w=2.2, dur=0.08)
            _text(sk, item, 700, y, size=60, font='serif_i', anchor='lm', dur=0.35)
            rows.append((y - 50, y + 50, T0 + dur * (0.25 + 0.13 * k)))
    else:
        rows = _table(sk, VERSIONS[kind], T0, dur, rows_revealed)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(rows=rows)


# =================================================================== opening title and end card
def opening_title(sk, t0=0.0, x=96, y=950, dur=2.0, lift=0.0):
    """the small lower-left title of shot 004: 'Ragnarok / the whole story' (lift lights it on the night picture)"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if lift > 0:
        sk.glow(_rect(x - 40, y - 60, x + 420, y + 80), a=lift, dur=0.8)
    _text(sk, 'Ragnarok', x, y, size=54, font='serif_i', anchor='lm', dur=0.8)
    _text(sk, 'the whole story', x + 2, y + 54, size=40, font='serif_i', anchor='lm', a=0.9)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(x=x, y=y)


def end_card(sk, t0=0.0, dur=3.0, rect=END_RECT, lift=0.0, layer=90):
    """The end card panel on the right over the last picture (plan 6): paper inside the runestone band (knot at its
    lower left), 'Myths in Ink', one green rule, 'Subscribe for more' in smaller ink capitals. The lower right below
    the panel is left clear for YouTube's end-screen element (one suggested video). lift lights the panel at night.
    Returns {'panel': rect, 'clear': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    L0 = sk.layer
    sk.on(layer)
    x0, y0, x1, y1 = rect
    sk.occ(_rect(x0, y0, x1, y1), dur=0.4)
    if lift > 0:
        sk.glow(_rect(x0 + 20, y0 + 20, x1 - 20, y1 - 20), a=lift, dur=0.6)
    runestone_band(sk, rect, T0, dur * 0.45, bw=18, w=2.0)
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    sk.at(T0 + LEAD)
    _text(sk, 'Myths in Ink', cx, cy - 56, size=88, font='serif', dur=min(1.0, dur * 0.3))
    accent_rule(sk, cx, cy + 14, w=100, dur=0.3)
    sk.at(T0 + min(dur * 0.5, 1.4))
    label(sk, 'Subscribe for more', cx, cy + 80, size=42)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(panel=rect, clear=(1090, 600, 1840, 1030))


# =================================================================== desk objects (film 1, unchanged; kept for API compatibility)
def _dashed_rect(sk, r, dash=10, gap=7, dur=0.5, w=1.4, a=0.8):
    x0, y0, x1, y1 = r
    P = _close(_rect(x0, y0, x1, y1))
    P = np.vstack([seg(P[i], P[i + 1]) for i in range(4)])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    t = sk.t
    n = int(d[-1] // (dash + gap))
    for k in range(n):
        a_, b_ = k * (dash + gap), k * (dash + gap) + dash
        pa = (np.interp(a_, d, P[:, 0]), np.interp(a_, d, P[:, 1]))
        pb = (np.interp(b_, d, P[:, 0]), np.interp(b_, d, P[:, 1]))
        sk.items.append(('s', np.array([pa, pb]), w, a, sk.layer, t + dur * k / n, 0.05))
    sk.t = t + dur


# =================================================================== seeds
def _aril_shape(cx, cy, s, rng, ang=0.0):
    """a pomegranate aril seen from the side: a rounded, slightly faceted kernel, pointed at one end"""
    pts = [(0, -24), (11, -17), (16, -2), (14, 13), (5, 21), (-6, 21), (-14, 12), (-16, -3), (-10, -17)]
    P = np.array(pts, float) * s
    P += rng.normal(0, 0.9 * s, P.shape)
    P = smooth(*np.vstack([P, P[:2]]))[:-1]
    if ang:
        P = rot(P, (0, 0), ang)
    return P + (cx, cy)


def _aril(sk, cx, cy, s=1.0, rng=None, ang=0.0, red=True, a=1.0, hi=True):
    """one aril: red fill, ink outline, a paper highlight (occluder one layer up)"""
    rng = rng or np.random.default_rng(1)
    P = _aril_shape(cx, cy, s, rng, ang)
    if red:
        sk.redfill(P, a=a, dur=0.3)
    sk.add(_close(P), w=max(1.0, 1.6 * s ** 0.6), a=0.85 * a if red else 0.35 * a, wob=0.15, dur=0.12)
    if red and hi:
        L = sk.layer
        sk.on(math.floor(L) + 1)
        hp = np.array([(-8, -10), (-5, -15), (-1, -14), (-5, -7)], float) * s
        hp = rot(hp, (0, 0), ang) + (cx, cy)
        sk.occ(smooth(*np.vstack([hp, hp[:1]])), dur=0.2)
        sk.on(L)
    return P


def seed_row(sk, x, y, n=6, gap=110, s=1.0, t0=None, dur=2.0, red_mask=None, ticks=True, ghost_a=0.35, seed=2):
    """A row of n large seeds (arils) laid down left to right from (x, y) (centre of the first seed), ticked 1..n in
    ink below. red_mask: list of bools (False = a pale ghost outline only).  Returns [{'c': (x, y), 'poly': P}...].
    For the opening's fade ('five fade to ghosts, one stays red') draw with red_mask all False (the ghost outlines)
    and add seed_dyn(...) to S.dyn."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        cx = x + k * gap
        red = True if red_mask is None else bool(red_mask[k])
        ang = rng.uniform(-0.35, 0.35)
        sk.at(T0 + k * 0.4)
        _shadow(sk, cx + 4 * s, y + 30 * s, 22 * s, 6 * s)
        P = _aril(sk, cx, y, s * 1.6, rng, ang=ang, red=red, a=1.0 if red else ghost_a / 0.35)
        out.append(dict(c=(cx, y), poly=P, ang=ang, s=s * 1.6))
        if ticks:
            sk.add(seg((cx, y + 52 * s), (cx, y + 66 * s)), w=1.5, a=0.8, wob=0.1)
            _text(sk, str(k + 1), cx, y + 94 * s, size=max(SUB_MIN, 32 * s), font='serif', a=0.85, dur=0.15)
    _fit(sk, i0, T0, dur, stretch=False)
    return out


def seed_dyn(seeds, appear, fade_at=None, fade_d=1.2, keep=(5,), L=30, ghost_a=0.3):
    """Dynamic red fills for seed_row seeds: seed k turns red at appear[k] (ramp 0.3 s); from fade_at the seeds not in
    keep fade to nothing (their outline thins to a ghost).  Returns f(u) -> items for S.dyn."""
    def f(u):
        out = []
        for k, sd in enumerate(seeds):
            r = min(1.0, max(0.0, (u - appear[k]) / 0.3))
            o = 0.85 * r
            if fade_at is not None and k not in keep:
                g = min(1.0, max(0.0, (u - fade_at) / fade_d))
                r *= (1 - g)
                o = 0.85 * (1 - g) + ghost_a * g if r > 0 or g > 0 else o
            if r > 0.01:
                out.append(('q', sd['poly'], r, L))
                P = sd['poly']
                cx_, cy_ = sd['c']
                hx = cx_ + (P[:, 0].min() - cx_) * 0.45
                hy = cy_ + (P[:, 1].min() - cy_) * 0.55
                out.append(('f', ellpoly(hx, hy, 3.2 * sd.get('s', 1), 5.0 * sd.get('s', 1), 10), r, L + 1))
            if o > 0.01 and (u >= appear[k]):
                out.append(('s', _close(sd['poly']), 2.0, o, L))
        return out
    return f


def _shadow(sk, x, y, rx, ry, a=0.22, col=UMBERW):
    sk.wash(ellpoly(x, y, rx, ry, 24), col, a=a, dur=0.6)


# =================================================================== pomegranate
def _rind_crown(sk, x, y, s, ang=0.0):
    """the calyx crown: a short neck and five pointed sepals"""
    c = (x, y)
    neck = np.array([(-13, 4), (-12, -14), (12, -14), (13, 4)], float) * s
    sk.add(rot(poly(*neck[:2]), (0, 0), ang) + c, w=2.0)
    sk.add(rot(poly(*neck[2:]), (0, 0), ang) + c, w=2.0)
    sk.wash(rot(neck, (0, 0), ang) + c, WINE, a=0.6)
    for dx, h in ((-14, 14), (-7, 22), (0, 26), (7, 22), (14, 14)):
        P = np.array([(dx - 4, -14), (dx * 1.25, -14 - h), (dx + 4, -14)], float) * s
        sk.add(rot(P, (0, 0), ang) + c, w=1.6, wob=0.1)
    sk.add(rot(arc(0, -14 * s, 13 * s, 4 * s, 0, 180), (0, 0), ang) + c, w=1.4, a=0.8)


def _pack_arils(sk, cx, cy, rx, ry, rng, ang=0.0, n_ch=6, core=0.18, size=1.0, t_bloom=None, d_bloom=1.0, L=None,
                ink=True):
    """fill an elliptical cut face with arils in chambers split by pale membranes. Returns the aril polygons."""
    # membranes
    mem = []
    phase = rng.uniform(0, 2 * math.pi)
    for k in range(n_ch):
        a = phase + 2 * math.pi * k / n_ch + rng.uniform(-0.15, 0.15)
        p0 = (cx + rx * core * 0.6 * math.cos(a), cy + ry * core * 0.6 * math.sin(a))
        p1 = (cx + rx * 0.9 * math.cos(a + 0.12), cy + ry * 0.9 * math.sin(a + 0.12))
        mid = ((p0[0] + p1[0]) / 2 + rng.normal(0, 6), (p0[1] + p1[1]) / 2 + rng.normal(0, 4))
        mem.append(quad(p0, mid, p1))
    sp = 15.5 * size
    polys = []
    ys = np.arange(cy - ry, cy + ry + 1, sp * 0.62)
    cand = []
    for j, yy in enumerate(ys):
        off = (sp * 0.5) if j % 2 else 0.0
        for xx in np.arange(cx - rx + off, cx + rx + 1, sp):
            u, v = (xx - cx) / rx, (yy - cy) / ry
            rr = u * u + v * v
            if rr > 0.80 or rr < core ** 2:
                continue
            dmin = min(np.min(np.hypot(M[:, 0] - xx, M[:, 1] - yy)) for M in mem)
            if dmin < 6.5 * size:
                continue
            cand.append((xx + rng.normal(0, 1.2), yy + rng.normal(0, 0.9), math.sqrt(rr)))
    cand.sort(key=lambda c: c[2])
    for i, (xx, yy, rr) in enumerate(cand):
        P = _rpoly(xx, yy, 8.4 * size, 6.4 * size, rng, n=7, jit=0.16, ang=rng.uniform(-0.6, 0.6))
        polys.append((P, rr))
    t0 = sk.t if t_bloom is None else t_bloom
    for i, (P, rr) in enumerate(polys):
        tt = t0 + d_bloom * rr
        sk.items.append(('q', P, 1.0, sk.layer, tt, 0.35))
        if ink:
            sk.items.append(('s', _close(P), 1.0, 0.55, sk.layer, tt + 0.1, 0.1))
        # a paper glint one layer up
        hx, hy = P[:, 0].min() + 3.2 * size, P[:, 1].min() + 2.6 * size
        sk.items.append(('f', ellpoly(hx + 1.5 * size, hy + 1.2 * size, 1.7 * size, 1.1 * size, 8), 1.0,
                         math.floor(sk.layer) + 1, tt + 0.3, 0.2))
    for M in mem:
        sk.add(M, w=1.1, a=0.5, wob=0.3)
    return [P for P, _ in polys]


def light_poly(shape, x, y, w, h, ang=0.32):
    """the outline of a patch of light centred on (x, y), w x h: shape
      'shaft'  a slanting beam from above the frame (a high window) that widens onto (x, y), ending in a soft pool
      'band'   a level band of light right across the frame (a table lit from the side), h tall
      'rect'   a soft rounded rectangle (a lit page, a doorway's light)
      'oval'   the old spotlight ellipse (use sparingly)"""
    if shape == 'oval':
        return ellpoly(x, y, w / 2, h / 2, 40)
    if shape == 'rect':
        return _rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, min(w, h) * 0.22, 6)[:-1]
    if shape == 'band':
        return np.array([(-400, y - h / 2), (2320, y - h / 2 - 30), (2320, y + h / 2 + 30), (-400, y + h / 2)], float)
    if shape == 'shaft':
        top = -300.0
        yb = y + h / 2
        dx = math.tan(ang) * (yb - top)
        return np.vstack([np.array([(x - dx - w * 0.22, top), (x - dx + w * 0.22, top)]),
                          arc(x, yb - h * 0.25, w / 2, h * 0.25, 0, 180, 18)])
    raise ValueError('light shape: ' + shape)


def soft_light(sk, x, y, w, h, shape='shaft', a=0.8, dur=1.2, delay=0.0, steps=4, ang=0.32):
    """a patch of light at night (GLOW), soft-edged by stacking `steps` shrinking copies of light_poly(shape, ...)
    (default a slanting shaft, not a spotlight oval: fix round 2). Lights ignore layers."""
    for k in range(steps):
        f = 1.0 - 0.16 * k
        sk.glow(light_poly(shape, x, y + (h * 0.08 * k if shape == 'shaft' else 0), w * f, h * f, ang),
                a=a * (0.3 + 0.08 * k), dur=dur, delay=delay + 0.15 * k)


def pomegranate_split(sk, x, y, s=1.0, t0=None, dur=4.0, loose=4, glow=0.0, seed=7, glow_shape='shaft'):
    """A split pomegranate on the table: the front half shows its cut face packed with red arils; the back half lies
    rind-up with its crown, a sliver of cut face showing; a few loose seeds. (x, y) = the table point under the fruit.
    glow > 0 lifts the night around the fruit (opening frame).  Returns {'face': (cx, cy, rx, ry), 'crown': (x, y),
    'seeds': [polys], 'bloom_t': t}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    L0 = sk.layer
    if glow > 0:
        if glow_shape == 'oval':
            for k, (rx_, ry_) in enumerate(((520, 380), (420, 300), (330, 230), (250, 170))):
                sk.glow(ellpoly(x + 30 * s, y - 100 * s, rx_ * s, ry_ * s, 40), a=glow * (0.3 + 0.08 * k), dur=1.2,
                        delay=0.15 * k)
        else:
            # light falls on the fruit from a high window (a slanting shaft), or lies across the table (band)
            soft_light(sk, x + 30 * s, y - 100 * s, 1000 * s, 700 * s, shape=glow_shape, a=glow, dur=1.2)
    # --- back half (rind up, crown), behind
    bx, by = x + 150 * s, y - 150 * s
    _shadow(sk, bx + 20 * s, by + 70 * s, 160 * s, 34 * s, a=0.25)
    sk.on(L0)
    body = ellpoly(bx, by - 10 * s, 140 * s, 110 * s, 48)
    sk.add(ell(bx, by - 10 * s, 140 * s, 110 * s, 150, 6), w=3.0)
    # the cut face seen edge-on along the right side
    face_b = rot(ellpoly(0, 0, 34 * s, 104 * s, 30), (0, 0), 0.32) + (bx + 104 * s, by - 18 * s)
    sk.wash(body, WINE, a=0.55, dur=1.0)
    sk.wash(ellpoly(bx - 40 * s, by + 20 * s, 90 * s, 60 * s, 24), TERRA, a=0.25, dur=1.0)
    sk.on(L0 + 1)
    sk.occ(face_b, dur=0.2)
    sk.wash(face_b, CREAMW, a=0.5, dur=0.6)
    sk.add(_close(face_b), w=2.4)
    _rind_crown(sk, bx - 112 * s, by - 80 * s, s * 1.5, ang=-0.95)
    for k in range(3):        # rind shading
        sk.add(arc(bx - 10 * s, by - 10 * s, (110 - k * 16) * s, (88 - k * 12) * s, 40 + k * 8, 110 - k * 6), w=1.1,
               a=0.45)
    sk.on(L0 + 1)
    bloom_b = sk.t
    _pack_arils(sk, bx + 104 * s, by - 18 * s, 24 * s, 88 * s, rng, ang=0.3, n_ch=3, core=0.05, size=s * 0.85,
                t_bloom=None, d_bloom=0.5)
    # --- front half, cut face up
    sk.on(L0 + 3)
    fx, fy = x - 70 * s, y - 70 * s
    rx, ry = 160 * s, 104 * s
    _shadow(sk, fx + 20 * s, y + 6 * s, 190 * s, 38 * s, a=0.3)
    dome = np.vstack([arc(fx, fy, rx, ry, 0, 180, 40), arc(fx, fy + 20 * s, rx * 1.01, ry + 62 * s, 180, 0, 40)])
    sk.occ(np.vstack([arc(fx, fy, rx + 2, ry + 2, 0, 360, 60)[:-1]]), dur=0.2)
    sk.occ(dome, dur=0.2)
    sk.add(arc(fx, fy + 20 * s, rx * 1.01, ry + 62 * s, 178, 2), w=3.2)
    sk.wash(dome, WINE, a=0.6, dur=1.0)
    sk.wash(np.vstack([arc(fx, fy, rx, ry, 20, 160, 30), arc(fx, fy + 20 * s, rx, ry + 62 * s, 150, 30, 30)]),
            TERRA, a=0.25, dur=1.0)
    for k in range(3):
        sk.add(arc(fx + 20 * s, fy + 24 * s, (rx * 0.95 - k * 18 * s), ry + (50 - k * 12) * s, 30 + k * 6, 70 - k * 4),
               w=1.1, a=0.45)
    sk.add(ell(fx, fy, rx, ry, 190, 8), w=3.0)
    sk.add(ell(fx, fy, rx * 0.91, ry * 0.89, 200, 6), w=1.3, a=0.75)     # the pith boundary under the skin
    sk.wash(ellpoly(fx, fy, rx * 0.9, ry * 0.88, 40), CREAMW, a=0.6, dur=0.8)
    sk.wash(ellpoly(fx, fy, rx * 0.9, ry * 0.88, 40), OCHRE, a=0.12, dur=0.8)
    bloom_t = sk.t + 0.2
    seeds = _pack_arils(sk, fx, fy, rx * 0.86, ry * 0.84, rng, n_ch=6, core=0.16, size=s, t_bloom=bloom_t,
                        d_bloom=1.6)
    # loose seeds on the table
    sk.on(L0 + 5)
    for k in range(loose):
        lx = x + (-250 + k * 62 + rng.uniform(-12, 12)) * s
        ly = y + (34 + rng.uniform(-6, 14)) * s
        _shadow(sk, lx + 3, ly + 14 * s, 13 * s, 4 * s, a=0.25)
        _aril(sk, lx, ly, 0.6 * s, rng, ang=rng.uniform(-1.2, 1.2))
    sk.on(L0)
    _fit(sk, i0, T0, dur)
    return dict(face=(fx, fy, rx, ry), crown=(bx - 112 * s, by - 80 * s), seeds=seeds, bloom_t=bloom_t)


# =================================================================== wheat, balance, Olympus
def wheat_ear(sk, x, y, s=1.0, ang=-0.25, t0=None, dur=None, length=330, leaf=True, wash=True, seed=4):
    """an ear of wheat on its stalk from (x, y) (stalk foot) toward angle ang (radians from straight up, + leans
    right). Returns {'tip': (x, y), 'ear': (x0, y0, x1, y1)}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    d = np.array([math.sin(ang), -math.cos(ang)])
    nrm = np.array([-d[1], d[0]])
    p0 = np.array([x, y], float)
    L = length * s
    stalk = quad(p0, p0 + d * L * 0.5 + nrm * 8 * s, p0 + d * L)
    sk.add(stalk, w=2.0 * s ** 0.5)
    if leaf:
        b = p0 + d * L * 0.28
        sk.add(quad(b, b + d * 50 * s + nrm * 26 * s, b + d * 110 * s + nrm * 52 * s), w=1.6 * s ** 0.5)
        sk.add(quad(b, b + d * 70 * s + nrm * 18 * s, b + d * 110 * s + nrm * 52 * s), w=1.3 * s ** 0.5, a=0.8)
    e0 = p0 + d * L * 0.52
    n = 9
    kern = []
    for k in range(n):
        q = e0 + d * (k / n) * L * 0.46
        sz = (1 - 0.35 * (k / n)) * s
        for side in (-1, 1):
            c = q + nrm * side * 8 * sz + d * 4 * s
            P = ellpoly(0, 0, 6.5 * sz, 11 * sz, 14)
            P = rot(P, (0, 0), ang + side * 0.45) + c
            kern.append(P)
            sk.add(_close(P), w=1.3 * s ** 0.5, wob=0.1, dur=0.05)
            tip = c + (d * math.cos(side * 0.45) + nrm * side * math.sin(0.45)) * 10 * sz
            aw = tip + (d * 1.0 + nrm * side * 0.18) * (70 + rng.uniform(-10, 10)) * sz
            sk.add(seg(tip, aw), w=0.9, a=0.75, wob=0.1, dur=0.04)
    top = e0 + d * L * 0.48
    sk.add(seg(top, top + d * 60 * s), w=0.9, a=0.75, dur=0.05)
    if wash:
        for P in kern:
            sk.wash(P, OCHRE, a=0.55, dur=0.6)
        sk.wash(np.vstack([stalk + nrm * 3, stalk[::-1] - nrm * 3]), OCHRE, a=0.35, dur=0.6)
    if dur is not None:
        _fit(sk, i0, T0, dur)
    allp = np.vstack(kern)
    return dict(tip=tuple(top + d * 60 * s), ear=(allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(),
                                                  allp[:, 1].max()))


def tiny_olympus(sk, x, y, s=1.0, t0=None):
    """a tiny Olympus for the balance pan: a peak with a small temple on it and a curl of cloud"""
    _t(sk, t0)
    P = poly((x - 46 * s, y), (x - 20 * s, y - 34 * s), (x - 8 * s, y - 28 * s), (x + 6 * s, y - 50 * s),
             (x + 22 * s, y - 30 * s), (x + 46 * s, y))
    sk.add(P, w=1.6)
    sk.wash(np.vstack([P, [(x - 46 * s, y)]]), STONE, a=0.5)
    _temple_glyph(sk, x + 6 * s, y - 48 * s, s=0.55 * s)
    sk.add(smooth((x - 40 * s, y - 52 * s), (x - 30 * s, y - 60 * s), (x - 18 * s, y - 56 * s), (x - 10 * s, y - 62 * s)),
           w=1.1, a=0.7)


def balance(sk, x, y, s=1.0, tilt=0.0, t0=None, dur=3.0, left=None, right=None):
    """A pan balance standing on the table at (x, y) (foot centre). tilt: beam angle in radians (+ = right pan down).
    left/right: None | 'wheat' | 'olympus' to fill a pan.  Returns {'pivot', 'pans': [(x, y) rim centres]}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    _shadow(sk, x, y + 8 * s, 110 * s, 16 * s)
    sk.add(poly((x - 80 * s, y), (x - 60 * s, y - 22 * s), (x + 60 * s, y - 22 * s), (x + 80 * s, y), (x - 80 * s, y)),
           w=2.4)
    sk.add(seg((x - 8 * s, y - 22 * s), (x - 6 * s, y - 330 * s)), w=2.6)
    sk.add(seg((x + 8 * s, y - 22 * s), (x + 6 * s, y - 330 * s)), w=2.6)
    pv = np.array([x, y - 340 * s])
    sk.add(ell(pv[0], pv[1], 12 * s, 12 * s, 0, 10), w=2.2)
    half = 250 * s
    dv = np.array([math.cos(tilt), math.sin(tilt)])
    A, B = pv - dv * half, pv + dv * half
    sk.add(seg(A + (0, -4 * s), B + (0, -4 * s)), w=2.6)
    sk.add(seg(A + (0, 4 * s), B + (0, 4 * s)), w=2.0)
    sk.add(seg(pv, pv + np.array([math.sin(tilt), -math.cos(tilt)]) * 64 * s), w=1.8)
    sk.wash(_rect(x - 80 * s, y - 22 * s, x + 80 * s, y), GOLDW, a=0.4)
    sk.wash(np.vstack([A + (0, -5 * s), B + (0, -5 * s), B + (0, 5 * s), A + (0, 5 * s)]), GOLDW, a=0.45)
    pans = []
    for E, what in ((A, left), (B, right)):
        hang = 190 * s
        rim = E + (0, hang)
        for dx in (-62, 0, 62):
            sk.add(seg(E, rim + (dx * s, 0)), w=1.0, a=0.85, wob=0.15)
        sk.add(ell(rim[0], rim[1], 66 * s, 13 * s, 180, 6), w=2.0)
        bowl = arc(rim[0], rim[1], 66 * s, 34 * s, 0, 180, 30)
        sk.add(bowl, w=2.4)
        sk.wash(np.vstack([arc(rim[0], rim[1], 66 * s, 13 * s, 180, 360, 20), bowl]), GOLDW, a=0.45)
        if what == 'wheat':
            wheat_ear(sk, rim[0] - 92 * s, rim[1] - 2 * s, s * 0.62, ang=1.32, length=330, leaf=False)
        elif what == 'olympus':
            tiny_olympus(sk, rim[0], rim[1] - 2 * s, s * 1.05)
        pans.append(tuple(rim))
    _fit(sk, i0, T0, dur)
    return dict(pivot=tuple(pv), pans=pans)


# =================================================================== books, rolls, leaves
def _script_lines(sk, x0, y0, x1, rows, lh, rng, amp=2.2, per=7.0, w=1.2, a=0.85, dur=1.0, indent=None):
    """dense handwriting as wavy ink words (no real letters)"""
    t = sk.t
    n = 0
    for r in range(rows):
        y = y0 + r * lh
        x = x0 + (indent[r] if indent and r < len(indent) else 0)
        xe = x1 - (rng.uniform(0, (x1 - x0) * 0.5) if r == rows - 1 else rng.uniform(0, 8))
        while x < xe - 8:
            ln = rng.uniform(14, 58)
            xb = min(xe, x + ln)
            P = wave(x, xb, y, amp * rng.uniform(0.7, 1.2), per * rng.uniform(0.8, 1.2), rng.uniform(0, 6), step=2.0)
            P[:, 1] += rng.normal(0, 0.25, len(P))
            sk.items.append(('s', P, w, a * rng.uniform(0.8, 1.0), sk.layer, t + dur * r / rows + rng.uniform(0, 0.05),
                             0.12))
            if rng.uniform() < 0.25:     # an ascender or descender
                px = rng.uniform(x, xb)
                sk.items.append(('s', seg((px, y - amp * 2.6 * rng.choice([1, -1])), (px + 1.5, y)), w * 0.9, a,
                                 sk.layer, t + dur * r / rows, 0.05))
            x = xb + rng.uniform(5, 10)
            n += 1
    sk.t = t + dur
    return n


def picture_book(sk, x, y, s=1.0, open=True, t0=None, dur=3.0, frame=True, cover_col=WINE, title=None):
    """An illustrated children's book lying on the table, centre (x, y) (pages sit one layer above the cover; draw page
    pictures on layer + 2). open=True: two pages with the gutter at x,
    each with a ruled, round-cornered page frame; open=False: the closed cover with a framed oval (optional title
    lines, e.g. ['Tanglewood', 'Tales']).  Returns {'left': rect, 'right': rect} (inner page frames) or {'cover'}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    Wp, Hp = 330 * s, 440 * s
    if open:
        _shadow(sk, x + 14 * s, y + Hp / 2 + 14 * s, Wp * 1.05, 22 * s)
        # cover boards just showing round the pages
        cov = _rect(x - Wp - 12 * s, y - Hp / 2 - 6 * s, x + Wp + 12 * s, y + Hp / 2 + 18 * s)
        L0 = sk.layer
        sk.add(_close(cov), w=2.4)
        sk.wash(cov, cover_col, a=0.45, dur=0.8)
        sk.on(math.floor(L0) + 1)
        out = {}
        for side in (-1, 1):
            xo = x + side * Wp
            top = bez((xo, y - Hp / 2), (xo - side * Wp * 0.4, y - Hp / 2 - 6 * s), (x + side * 30 * s, y - Hp / 2 - 4 * s),
                      (x + side * 4 * s, y - Hp / 2 + 12 * s))
            bot = bez((xo, y + Hp / 2), (xo - side * Wp * 0.4, y + Hp / 2 - 4 * s), (x + side * 30 * s, y + Hp / 2 - 2 * s),
                      (x + side * 4 * s, y + Hp / 2 + 14 * s))
            page = np.vstack([top, bot[::-1]])
            sk.occ(page, dur=0.2)
            sk.add(top, w=2.2)
            sk.add(bot, w=2.2)
            sk.add(seg((xo, y - Hp / 2), (xo, y + Hp / 2)), w=2.2)
            for k in range(1, 4):         # the page block's edges
                sk.add(seg((xo + side * k * 2.6 * s, y - Hp / 2 + k * 1.5 * s), (xo + side * k * 2.6 * s, y + Hp / 2 + k * 2.6 * s)),
                       w=0.9, a=0.6)
                sk.add(bez((xo + side * k * 2.6 * s, y + Hp / 2 + k * 2.6 * s), (xo - side * Wp * 0.4, y + Hp / 2 + k * 2.6 * s),
                           (x + side * 30 * s, y + Hp / 2 + k * 2.4 * s), (x + side * 4 * s, y + Hp / 2 + 14 * s + k * 2 * s)),
                       w=0.9, a=0.55)
            # gutter shade
            for gw, ga in ((40, 0.10), (22, 0.12), (10, 0.14)):
                g = np.array([(x, y - Hp / 2 + 12 * s), (x + side * gw * s, y - Hp / 2 + 8 * s),
                              (x + side * gw * s, y + Hp / 2 + 8 * s), (x, y + Hp / 2 + 14 * s)])
                sk.wash(g, UMBERW, a=ga, dur=0.8)
            if frame:
                fx0 = min(xo, x + side * 40 * s) + (26 * s if side == -1 else 0)
                fx1 = max(xo, x + side * 40 * s) - (0 if side == -1 else 26 * s)
                fx0, fx1 = (x - Wp + 30 * s, x - 42 * s) if side == -1 else (x + 42 * s, x + Wp - 30 * s)
                fy0, fy1 = y - Hp / 2 + 34 * s, y + Hp / 2 - 30 * s
                sk.add(_rrect(fx0, fy0, fx1, fy1, 16 * s), w=1.8, a=0.85, wob=0.3)
                sk.add(_rrect(fx0 + 7 * s, fy0 + 7 * s, fx1 - 7 * s, fy1 - 7 * s, 11 * s), w=1.0, a=0.6, wob=0.3)
                out['left' if side == -1 else 'right'] = (fx0 + 10 * s, fy0 + 10 * s, fx1 - 10 * s, fy1 - 10 * s)
        sk.add(seg((x, y - Hp / 2 + 12 * s), (x, y + Hp / 2 + 14 * s)), w=1.8)
        sk.on(L0)
        _fit(sk, i0, T0, dur)
        return out
    out = book_cover(sk, x, y, 360 * s, 470 * s, title or [], style='victorian', col=cover_col, t0=T0, dur=dur)
    return out


def book_cover(sk, x, y, w, h, lines=(), style='plain', col=OLIVE, t0=None, dur=2.0, thick=None, sub=None):
    """A closed book lying cover-up, centre (x, y), w x h, with its page block showing at right and bottom.
    style: 'plain' (a modern scholarly book: two rules, title lines in serif) | 'victorian' (a ruled frame with corner
    ornaments and an oval panel; lines lettered in the oval).  Returns {'cover': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    th = thick or 0.06 * w
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    _shadow(sk, x + th, y1 + th * 0.8, w * 0.58, 18)
    block = np.array([(x1, y0 + 4), (x1 + th, y0 + th * 0.7), (x1 + th, y1 + th * 0.7), (x0 + th, y1 + th * 0.7),
                      (x0, y1)])
    sk.add(block, w=2.0)
    for k in range(1, 4):
        sk.add(seg((x1 + th * k / 4, y0 + 4 + th * 0.7 * k / 4), (x1 + th * k / 4, y1 + th * 0.7 * k / 4)), w=0.8,
               a=0.55)
        sk.add(seg((x0 + th * k / 4, y1 + th * 0.7 * k / 4), (x1 + th * k / 4, y1 + th * 0.7 * k / 4)), w=0.8, a=0.55)
    sk.wash(np.vstack([block, [(x1, y1)]]), CREAMW, a=0.5)
    sk.add(_close(_rect(x0, y0, x1, y1)), w=2.6)
    sk.wash(_rect(x0, y0, x1, y1), col, a=0.5, dur=0.8)
    sk.wash(_rect(x0, y0, x0 + w * 0.08, y1), UMBERW, a=0.25, dur=0.8)      # spine side
    sk.add(seg((x0 + w * 0.08, y0 + 2), (x0 + w * 0.08, y1 - 2)), w=1.2, a=0.7)
    if style == 'victorian':
        m = 0.11 * w
        sk.add(_close(_rect(x0 + m, y0 + m, x1 - m, y1 - m)), w=1.6)
        sk.add(_close(_rect(x0 + m + 8, y0 + m + 8, x1 - m - 8, y1 - m - 8)), w=1.0, a=0.8)
        for cx_, cy_ in ((x0 + m, y0 + m), (x1 - m, y0 + m), (x0 + m, y1 - m), (x1 - m, y1 - m)):
            sk.add(ell(cx_, cy_, 10, 10, 0, 10), w=1.3)
            sk.inkfill(ellpoly(cx_, cy_, 4, 4, 10))
        sk.add(ell(x + w * 0.02, y - h * 0.06, w * 0.3, h * 0.24, -90, 8), w=1.8)
        sk.add(ell(x + w * 0.02, y - h * 0.06, w * 0.3 - 9, h * 0.24 - 9, -90, 8), w=1.0, a=0.75)
        sk.occ(ellpoly(x + w * 0.02, y - h * 0.06, w * 0.3 - 12, h * 0.24 - 12, 40), dur=0.2)
        sk.wash(ellpoly(x + w * 0.02, y - h * 0.06, w * 0.3 - 12, h * 0.24 - 12, 40), CREAMW, a=0.5)
        L = list(lines)
        sz = 0.075 * w
        for k, ln in enumerate(L):
            yy = y - h * 0.06 + (k - (len(L) - 1) / 2) * sz * 1.25
            _text(sk, ln, x + w * 0.02, yy, size=fit_size(ln, sz, w * 0.48, 'serif_b'), font='serif_b', dur=0.3)
        if sub:
            _text(sk, sub, x + w * 0.02, y1 - m - 30, size=max(SUB_MIN, 0.05 * w), font='serif_i', dur=0.3)
    else:
        sk.add(seg((x0 + w * 0.16, y0 + h * 0.14), (x1 - w * 0.08, y0 + h * 0.14)), w=1.6)
        sk.add(seg((x0 + w * 0.16, y0 + h * 0.62), (x1 - w * 0.08, y0 + h * 0.62)), w=1.6)
        L = list(lines)
        sz = 0.066 * w
        for k, ln in enumerate(L):
            yy = y0 + h * 0.24 + k * sz * 1.3
            _text(sk, ln, x0 + w * 0.18, yy, size=fit_size(ln, sz, w * 0.74, 'serif'), font='serif', anchor='lm',
                  dur=0.3)
        if sub:
            _text(sk, sub, x0 + w * 0.18, y0 + h * 0.72, size=max(SUB_MIN, 0.05 * w), font='serif_i', anchor='lm', dur=0.3)
    _fit(sk, i0, T0, dur)
    return dict(cover=(x0, y0, x1, y1))


def book_volume(sk, x, y, s=1.0, lines=('HOMERIC', 'HYMNS'), mid=('EVELYN-', 'WHITE'), foot='1914', col=OLIVE,
                t0=None, dur=2.5):
    """A cloth-bound volume standing on the table, spine to us, its front board turned a little toward the left;
    the spine is lettered in small horizontal capitals.  (x, y) = foot of the spine.  Returns {'spine': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    sw, sh = 128 * s, 560 * s
    x0, x1, yt = x - sw / 2, x + sw / 2, y - sh
    _shadow(sk, x - 60 * s, y + 6 * s, 170 * s, 18 * s)
    # front board, foreshortened to the left
    fb = np.array([(x0, yt + 4 * s), (x0 - 170 * s, yt + 26 * s), (x0 - 170 * s, y - 8 * s), (x0, y)])
    sk.add(fb[:3], w=2.2)
    sk.add(seg(fb[2], fb[3]), w=2.2)
    sk.wash(fb, col, a=0.45, dur=0.8)
    sk.wash(fb, UMBERW, a=0.18, dur=0.8)
    # spine (slightly rounded)
    sp = np.vstack([arc(x, yt + 10 * s, sw / 2, 12 * s, 180, 360, 20), seg((x1, yt + 10 * s), (x1, y - 8 * s))[1:],
                    arc(x, y - 8 * s, sw / 2, 10 * s, 0, 180, 20)[1:], seg((x0, y - 8 * s), (x0, yt + 10 * s))[1:]])
    sk.add(sp, w=2.6)
    sk.wash(sp, col, a=0.55, dur=0.8)
    sk.wash(np.array([(x1 - 22 * s, yt + 10 * s), (x1, yt + 10 * s), (x1, y - 8 * s), (x1 - 22 * s, y - 8 * s)]),
            UMBERW, a=0.25)
    for yy in (yt + 60 * s, yt + 76 * s, y - 70 * s, y - 54 * s):        # raised bands
        sk.add(arc(x, yy, sw / 2, 7 * s, 0, 180, 16), w=1.4, a=0.85)
    # label panel
    py0, py1 = yt + 110 * s, yt + 250 * s
    sk.add(_close(_rect(x0 + 14 * s, py0, x1 - 14 * s, py1)), w=1.3)
    sk.occ(_rect(x0 + 16 * s, py0 + 2, x1 - 16 * s, py1 - 2), dur=0.2)
    sk.wash(_rect(x0 + 16 * s, py0 + 2, x1 - 16 * s, py1 - 2), OCHRE, a=0.35)
    # spine lettering as large as the spine allows (fix round 2: it read as specks on a phone)
    sz = 27 * s
    for k, ln in enumerate(lines):
        _text(sk, ln, x, py0 + 44 * s + k * 52 * s, size=fit_size(ln, sz, sw - 46 * s), font='serif_b', dur=0.2)
    for k, ln in enumerate(mid):
        _text(sk, ln, x, py1 + 56 * s + k * 36 * s, size=fit_size(ln, sz * 0.9, sw - 30 * s), font='serif', dur=0.2)
    if foot:
        _text(sk, foot, x, y - 104 * s, size=fit_size(foot, sz * 1.1, sw - 20 * s), font='serif', dur=0.2)
    _fit(sk, i0, T0, dur)
    return dict(spine=(x0, yt, x1, y), label=(x0 + 14 * s, py0, x1 - 14 * s, py1))


BOOK_COLS = [UMBERW, TERRA, OLIVE, WINE, DARK, OCHRE, SAGE]


def book_stack(sk, x, y, n=6, s=1.0, t0=None, dur=3.0, seed=5):
    """A pile of books lying flat, spines to us, growing volume by volume from the table at (x, y) (bottom centre).
    No titles.  Returns {'books': [(x0, y0, x1, y1, t_start)], 'top': y}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    _shadow(sk, x + 10 * s, y + 6 * s, 250 * s, 18 * s)
    books = []
    yb = y
    per = dur / max(1, n)
    for k in range(n):
        h = rng.uniform(42, 66) * s
        w = rng.uniform(380, 470) * s
        dx = rng.uniform(-28, 28) * s
        x0, x1 = x - w / 2 + dx, x + w / 2 + dx
        y0 = yb - h
        tt = T0 + k * per
        sk.at(tt)
        r = h * 0.18
        body = np.vstack([seg((x0 + r, y0), (x1 - r, y0)), arc(x1 - r, y0 + h / 2, r, h / 2, -90, 90, 10)[1:],
                          seg((x1 - r, yb), (x0 + r, yb))[1:], arc(x0 + r, y0 + h / 2, r, h / 2, 90, 270, 10)[1:]])
        L0 = sk.layer
        sk.on(L0 + 0.2 * k)
        sk.occ(body, dur=0.1)
        sk.add(body, w=2.2, dur=per * 0.4)
        col = BOOK_COLS[(k + seed) % len(BOOK_COLS)]
        sk.wash(body, col, a=0.45, dur=0.6)
        sk.wash(np.vstack([seg((x0 + r, yb - h * 0.3), (x1 - r, yb - h * 0.3)), seg((x1 - r, yb), (x0 + r, yb))]),
                UMBERW, a=0.2, dur=0.6)
        for bx in (x0 + 30 * s, x0 + 40 * s, x1 - 40 * s, x1 - 30 * s):
            sk.add(seg((bx, y0 + 3), (bx, yb - 3)), w=1.0, a=0.7, dur=0.05)
        if rng.uniform() < 0.6:      # a blank label
            lx = x0 + w * rng.uniform(0.35, 0.5)
            sk.add(_close(_rect(lx, y0 + h * 0.28, lx + w * 0.18, yb - h * 0.28)), w=1.0, a=0.7, dur=0.1)
        sk.on(L0)
        books.append((x0, y0, x1, yb, tt))
        yb = y0
    _fit(sk, i0, T0, dur)
    return dict(books=books, top=yb)


def papyrus_roll(sk, x, y, s=1.0, open_w=0.0, t0=None, dur=2.5, tag=None, seed=6):
    """A papyrus book-roll lying on the table. Closed: a roll (centre x, y) with a hanging tag (optional lettering,
    e.g. 'Metamorphoses, Book 5').  open_w > 0: unrolled that far to the left between two rolls, showing columns of
    writing.  Returns {'roll': (x, y), 'tag': (x, y) or None, 'sheet': rect or None}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    r = 36 * s
    Lr = 380 * s

    def roll(cx, cy, length, vertical=False):
        x0, x1 = cx - length / 2, cx + length / 2
        _shadow(sk, cx + 10 * s, cy + r + 6 * s, length * 0.55, 10 * s)
        sk.occ(_rect(x0, cy - r, x1, cy + r), dur=0.1)
        sk.add(seg((x0, cy - r), (x1, cy - r)), w=2.2)
        sk.add(seg((x0, cy + r), (x1, cy + r)), w=2.2)
        sk.add(ell(x1, cy, 11 * s, r, -90, 4), w=2.2)
        sk.add(arc(x0, cy, 11 * s, r, 90, 270), w=2.2)
        sk.add(ell(x1, cy, 5 * s, r * 0.45, 0, 6), w=1.2, a=0.8)
        sk.wash(_rect(x0, cy - r, x1 + 10 * s, cy + r), OCHRE, a=0.42, dur=0.8)
        sk.wash(_rect(x0, cy + r * 0.3, x1, cy + r), UMBERW, a=0.22, dur=0.8)
        for k in range(3):
            yy = cy - r * 0.5 + k * r * 0.45
            xa = x0 + rng.uniform(10, 60) * s
            sk.add(seg((xa, yy), (xa + rng.uniform(80, 200) * s, yy + rng.normal(0, 1))), w=0.8, a=0.4)

    tagp, sheet = None, None
    if open_w > 0:
        x1 = x + Lr * 0.25
        x0 = x1 - open_w * s
        sy0, sy1 = y - 150 * s, y + 150 * s
        sheet = (x0, sy0, x1, sy1)
        sk.add(seg((x0, sy0), (x1, sy0)), w=2.0)
        sk.add(seg((x0, sy1), (x1, sy1)), w=2.0)
        sk.wash(_rect(x0, sy0, x1, sy1), OCHRE, a=0.3, dur=0.8)
        sk.wash(_rect(x0, sy0, x1, sy1), SKYW, a=0.3, dur=0.8)
        ncol = max(1, int((x1 - x0 - 80 * s) / (150 * s)))
        cw = (x1 - x0 - 60 * s) / ncol
        for c in range(ncol):
            cx0 = x0 + 34 * s + c * cw
            _script_lines(sk, cx0, sy0 + 34 * s, cx0 + cw - 34 * s, 13, 19 * s, rng, amp=1.8 * s, per=6 * s,
                          w=1.1, a=0.8, dur=0.5)
        # two rolls standing at the ends (vertical cylinders, seen from the front)
        for ex in (x0, x1):
            sk.occ(_rect(ex - 22 * s, sy0 - 14 * s, ex + 22 * s, sy1 + 14 * s), dur=0.1)
            sk.add(seg((ex - 22 * s, sy0 - 8 * s), (ex - 22 * s, sy1 + 8 * s)), w=2.2)
            sk.add(seg((ex + 22 * s, sy0 - 8 * s), (ex + 22 * s, sy1 + 8 * s)), w=2.2)
            sk.add(ell(ex, sy0 - 8 * s, 22 * s, 8 * s, 0, 6), w=2.0)
            sk.add(arc(ex, sy1 + 8 * s, 22 * s, 8 * s, 0, 180), w=2.0)
            sk.wash(_rect(ex - 22 * s, sy0 - 8 * s, ex + 22 * s, sy1 + 8 * s), OCHRE, a=0.45)
            sk.wash(_rect(ex + 6 * s, sy0 - 8 * s, ex + 22 * s, sy1 + 8 * s), UMBERW, a=0.2)
        _shadow(sk, (x0 + x1) / 2, sy1 + 22 * s, (x1 - x0) * 0.55, 12 * s, a=0.18)
    else:
        roll(x, y, Lr)
        if tag is not None:
            ax, ay = x + Lr / 2 + 4 * s, y + 8 * s
            tx, ty = ax + 40 * s, ay + 70 * s
            sk.add(quad((ax, ay), (ax + 30 * s, ay + 20 * s), (tx, ty - 26 * s)), w=1.1, a=0.85)
            if tag:
                tw_ = tw(tag, max(SUB_MIN, 28 * s), 'serif_i') + 36 * s
            else:
                tw_ = 90 * s
            P = np.array([(tx - 16 * s, ty - 26 * s), (tx + tw_, ty - 26 * s), (tx + tw_, ty + 20 * s),
                          (tx - 16 * s, ty + 20 * s)])
            sk.occ(P, dur=0.1)
            sk.add(_close(P), w=1.6)
            sk.wash(P, LINEN, a=0.5)
            if tag:
                _text(sk, tag, tx + 4 * s, ty - 2 * s, size=max(SUB_MIN, 28 * s), font='serif_i', anchor='lm', dur=0.4)
            tagp = (tx, ty)
    _fit(sk, i0, T0, dur)
    return dict(roll=(x, y), tag=tagp, sheet=sheet)


def manuscript_leaf(sk, x, y, s=1.0, t0=None, dur=3.0, ang=-0.05, seed=8):
    """A medieval Greek manuscript leaf (the Moscow manuscript, found 1777): worn parchment, a ruled single column of
    dense minuscule as wavy ink, a headpiece band and a large decorated initial (ink with a terracotta wash - not the
    accent red), marginal notes.  (x, y) = leaf centre.  Returns {'leaf': poly, 'text': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    w, h = 520 * s, 700 * s
    pts = []
    for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for u in np.linspace(0, 1, 9, endpoint=False):
            px = (ax + (bx - ax) * u) * w / 2
            py = (ay + (by - ay) * u) * h / 2
            pts.append((px + rng.normal(0, 3 * s), py + rng.normal(0, 3 * s)))
    leaf = np.array(pts)
    # a worn corner (lower right)
    leaf = np.array([p if not (p[0] > w * 0.32 and p[1] > h * 0.36) else (min(p[0], w * 0.32 + (h * 0.5 - p[1]) * 0.9),
                                                                         p[1]) for p in leaf])
    leaf = rot(leaf, (0, 0), ang) + (x, y)
    _shadow(sk, x + 18 * s, y + h / 2 + 4 * s, w * 0.55, 16 * s, a=0.18)
    sk.occ(leaf, dur=0.2)
    sk.add(_close(leaf), w=2.0, wob=0.6)
    sk.wash(leaf, SKYW, a=0.65, dur=0.8)
    sk.wash(leaf, OCHRE, a=0.14, dur=0.8)
    sk.wash(ellpoly(x - w * 0.28, y + h * 0.33, 70 * s, 50 * s, 18), UMBERW, a=0.15, dur=0.8)     # a stain

    def R(px, py):
        return rot(np.array([(px, py)], float), (0, 0), ang)[0] + (x, y)

    # headpiece: a band of interlace
    hx0, hx1, hy = -w * 0.36, w * 0.36, -h * 0.38
    band = np.array([R(hx0, hy - 14 * s), R(hx1, hy - 14 * s), R(hx1, hy + 14 * s), R(hx0, hy + 14 * s)])
    sk.add(_close(band), w=1.4)
    sk.wash(band, TERRA, a=0.4)
    zz = [R(hx0 + (hx1 - hx0) * k / 24, hy + (10 if k % 2 else -10) * s) for k in range(25)]
    sk.add(np.array(zz), w=1.1, a=0.85)
    # the initial: a large delta with a knot, washed terracotta
    ix, iy = -w * 0.33, -h * 0.25
    D = np.array([R(ix, iy + 62 * s), R(ix + 34 * s, iy - 22 * s), R(ix + 68 * s, iy + 62 * s)])
    sk.add(_close(D), w=3.0)
    Di = np.array([R(ix + 14 * s, iy + 52 * s), R(ix + 34 * s, iy + 2 * s), R(ix + 54 * s, iy + 52 * s)])
    sk.add(_close(Di), w=1.2)
    sk.wash(D, TERRA, a=0.55)
    sk.add(np.array([R(ix + 34 * s + 18 * s * math.cos(a_), iy - 34 * s + 12 * s * math.sin(a_))
                     for a_ in np.linspace(0, 2 * math.pi, 24)]), w=1.2)
    # ruling and text
    tx0, tx1 = -w * 0.36, w * 0.34
    ty0 = -h * 0.29
    rows = 27
    lh = 20.5 * s
    for r in range(rows + 1):           # faint drypoint ruling
        p, q = R(tx0, ty0 + r * lh + 4 * s), R(tx1, ty0 + r * lh + 4 * s)
        sk.add(seg(p, q), w=0.6, a=0.18, wob=0.05, dur=0.02)
    tt = sk.t
    n0 = len(sk.items)
    indent = [90 * s] * 5
    _script_lines(sk, tx0, ty0, tx1, rows, lh, rng, amp=2.0 * s, per=5.5 * s, w=1.15, a=0.85, dur=1.2, indent=indent)
    # rotate the script into the leaf's angle
    for i in range(n0, len(sk.items)):
        it = sk.items[i]
        sk.items[i] = (it[0], rot(it[1], (0, 0), ang) + (x, y)) + it[2:]
    # marginal scholia
    for k in range(5):
        my = ty0 + (3 + k * 3) * lh
        xm = tx1 + 26 * s
        P = wave(xm, xm + rng.uniform(30, 50) * s, my, 1.2 * s, 4.5 * s, rng.uniform(0, 6), step=2.0)
        sk.add(rot(P, (0, 0), ang) + (x, y), w=0.8, a=0.6, wob=0.05, dur=0.05)
    # binding holes on the left edge
    for k in range(4):
        hp = R(-w / 2 + 14 * s, -h * 0.3 + k * h * 0.2)
        sk.add(ell(hp[0], hp[1], 3 * s, 3 * s, 0, 8), w=1.0, a=0.6, dur=0.05)
    _fit(sk, i0, T0, dur)
    return dict(leaf=leaf, text=(x + tx0, y + ty0, x + tx1, y + ty0 + rows * lh))


def ink_tag(sk, x, y, txt, note=None, t0=None, dur=1.5, s=1.0, strike=False):
    """an ink label tag on a string (desk shot 022): lettered txt, optional hand note (e.g. 'later') written beside
    it; strike=True strikes the text through. (x, y) = the tag's eyelet.  Returns {'rect'}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    tsz = max(LBL_MIN, 36 * s)
    w = tw(txt, tsz, 'serif_i') + 60 * s
    h = 62 * s
    P = np.array([(x, y), (x + 22 * s, y - h / 2), (x + w, y - h / 2), (x + w, y + h / 2), (x + 22 * s, y + h / 2)])
    _shadow(sk, x + w / 2 + 6, y + h / 2 + 6, w * 0.5, 7 * s, a=0.15)
    sk.occ(P, dur=0.1)
    sk.add(_close(P), w=1.8)
    sk.wash(P, LINEN, a=0.5)
    sk.add(ell(x + 16 * s, y, 5 * s, 5 * s, 0, 8), w=1.2)
    sk.add(smooth((x + 12 * s, y), (x - 30 * s, y - 20 * s), (x - 70 * s, y - 6 * s), (x - 110 * s, y - 30 * s)), w=1.1,
           a=0.8)
    _text(sk, txt, x + 40 * s, y, size=tsz, font='serif_i', anchor='lm', dur=0.5)
    if strike:
        sk.add(seg((x + 36 * s, y + 2 * s), (x + w - 14 * s, y - 2 * s)), w=2.0)
    if note:
        _text(sk, note, x + w + 24 * s, y + h * 0.55, size=max(LBL_MIN + 2, 38 * s), font=NOTE_FONT, anchor='lm', a=0.9,
              dur=0.4)
        sk.add(quad((x + w + 18 * s, y + h * 0.55), (x + w + 4 * s, y + h * 0.3), (x + w - 8 * s, y + 6 * s)), w=1.1,
               a=0.75)
    _fit(sk, i0, T0, dur)
    return dict(rect=(x, y - h / 2, x + w, y + h / 2))


def hymn_ticks(sk, x0=260, y0=260, cols=33, n=495, red=(), gap=42, row_h=38, t0=None, dur=4.0):
    """the Hymn as n small ticks in rows; ticks whose index is in red are touched red (desk shot 139).
    Returns {'xy': [(x, y)...]}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(13)
    xy = []
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = x0 + c * gap, y0 + r * row_h
        xy.append((x, y))
        P = seg((x + rng.normal(0, 0.8), y - 12), (x + rng.normal(0, 1.2) + 2, y + 12))
        tt = T0 + dur * 0.85 * i / n
        if i in red:
            sk.items.append(('r', seg((x, y - 15), (x + 2, y + 15)), 4.6, 1.0, sk.layer, tt + dur * 0.1, 0.1))
        else:
            sk.items.append(('s', P, 1.8, 0.85, sk.layer, tt, 0.06))
    sk.t = T0 + dur
    return dict(xy=xy)


def moons_strip(sk, x0, y, n=9, gap=120, ticked=9, t0=None, dur=3.0, r=28):
    """a strip of n moons (waxing from a thin crescent to full), each ticked off in turn (shot 044).
    Returns {'xy': [(x, y)], 'tick_t': [t]}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    xy, tts = [], []
    for k in range(n):
        x = x0 + k * gap
        p = 0.12 + 0.88 * k / max(1, n - 1)           # lit fraction
        tt = T0 + dur * k / n
        sk.at(tt)
        sk.add(ell(x, y, r, r, -90, 4), w=1.6)
        tx = r * (1 - 2 * p)
        A = np.radians(np.linspace(270, 90, 24))
        B = np.radians(np.linspace(90, -90, 24))
        dark = np.vstack([np.stack([x + r * np.cos(A), y + r * np.sin(A)], 1),
                          np.stack([x + tx * np.cos(B), y + r * np.sin(B)], 1)])
        if p < 0.98:
            sk.wash(dark, UMBERW, a=0.6, dur=0.4)
            sk.add(np.stack([x + tx * np.cos(B), y + r * np.sin(B)], 1), w=1.0, a=0.6)
        if k < ticked:
            sk.add(seg((x - 24, y + r + 18), (x + 26, y + r + 6)), w=2.0, dur=0.12)
        xy.append((x, y))
        tts.append(tt)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(xy=xy, tick_t=tts)


# =================================================================== the Roman bust
def roman_bust(sk, x, y, s=1.0, who='ovid', f=1, t0=None, dur=3.0, label_=True):
    """A marble portrait bust on a round socle, head in profile facing f (+1 right, -1 left).
    who: 'ovid' (laurel wreath, short locks) | 'cicero' (receding hair, lined brow) | 'plain'.
    (x, y) = foot of the socle (the bust is about 480 s tall).  Returns {'head': (x, y), 'socle': (x, y)}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)

    def T(P):
        P = np.asarray(P, float)
        return np.stack([x + f * P[:, 0] * s, y + P[:, 1] * s], 1)

    def A(P, w=2.4, a=1.0):
        sk.add(T(P), w=w * s ** 0.5, a=a, wob=0.25)

    _shadow(sk, x, y + 6 * s, 110 * s, 14 * s)
    # socle: a round base, a moulding, a short stem
    A(arc(0, 0, 74, 13, 0, 180, 24), 2.4)
    A(seg((-74, 0), (-70, -16)))
    A(seg((74, 0), (70, -16)))
    A(ell(0, -16, 70, 11, 180, 4), 2.0)
    A(smooth((-62, -20), (-44, -34), (-30, -50)), 2.0)
    A(smooth((62, -20), (44, -34), (30, -50)), 2.0)
    A(arc(0, -50, 30, 6, 0, 180, 16), 1.8)
    A(seg((-22, -52), (-18, -150)), 1.8)
    A(seg((22, -52), (18, -150)), 1.8)
    A(arc(0, -110, 20, 4, 0, 180, 12), 1.2, 0.7)
    sk.wash(T(np.vstack([arc(0, 0, 74, 13, 0, 180, 24), arc(0, -16, 70, 11, 180, 360, 24)])), STONE, a=0.45, dur=0.8)
    sk.wash(T(np.array([(-30, -50), (30, -50), (18, -150), (-18, -150)])), STONE, a=0.4)
    # the bust: shoulders cut in the Roman U, toga folds
    chest = smooth((-152, -232), (-134, -196), (-84, -164), (0, -150), (80, -160), (128, -190), (150, -226))
    back_sh = smooth((-152, -232), (-142, -262), (-104, -284), (-50, -294))
    front_sh = smooth((150, -226), (138, -258), (100, -276), (34, -284))
    A(chest, 2.6)
    A(back_sh, 2.6)
    A(front_sh, 2.6)
    for p0, p1, p2 in (((-128, -258), (-40, -214), (60, -158)), ((-98, -278), (0, -236), (112, -186)),
                       ((-56, -290), (40, -258), (140, -232)), ((-142, -216), (-100, -186), (-40, -160))):
        A(quad(p0, p1, p2), 1.5, 0.7)
    # neck
    A(smooth((-44, -300), (-42, -318), (-38, -334)), 2.3)
    A(smooth((30, -282), (26, -296), (24, -304)), 2.3)
    # head in profile (facing +x): forehead, brow, nose, lips, chin, under the jaw
    face = smooth((0, -476), (34, -466), (56, -446), (64, -424), (66, -404), (62, -394), (70, -380), (80, -364),
                  (84, -357), (74, -352), (66, -350), (70, -343), (66, -337), (69, -331), (62, -324), (66, -314),
                  (60, -303), (44, -300), (30, -300), (24, -304))
    back = smooth((0, -476), (-36, -470), (-66, -448), (-80, -414), (-78, -380), (-66, -354), (-48, -338), (-38, -334))
    A(face, 2.5)
    A(back, 2.5)
    A(smooth((-14, -350), (6, -322), (30, -306), (46, -302)), 1.4, 0.65)         # jaw
    A(smooth((-12, -392), (-4, -398), (2, -384), (-2, -366), (-10, -360)), 1.8)    # ear
    A(smooth((-6, -388), (-2, -380), (-6, -370)), 1.1, 0.7)
    A(smooth((38, -404), (52, -408), (64, -404)), 1.6)                             # brow
    A(smooth((44, -394), (52, -396), (58, -392)), 1.4)                             # upper lid
    A(smooth((47, -389), (53, -387), (57, -390)), 1.0, 0.7)                        # lower lid (blank marble eye)
    A(smooth((70, -360), (64, -362), (62, -356)), 1.2, 0.8)                        # nostril
    A(seg((66, -337), (57, -336)), 1.4)                                            # mouth
    A(smooth((60, -372), (54, -358), (58, -346)), 1.0, 0.5)                        # cheek fold
    head = np.vstack([face, back[::-1]])
    if who == 'ovid':
        rng = np.random.default_rng(3)
        for row, (rr, n) in enumerate(((0.88, 11), (0.70, 8))):
            for k in range(n):
                a = math.radians(205 + (k + 0.5 * row) * (125 / n))
                cx_, cy_ = -6 + 72 * rr * math.cos(a), -404 + 70 * rr * math.sin(a)
                ang = a + math.pi / 2
                P = np.array([(cx_ - 7 * math.cos(ang), cy_ - 7 * math.sin(ang)),
                              (cx_ + 3 * math.cos(ang) - 4 * math.sin(ang), cy_ + 3 * math.sin(ang) + 4 * math.cos(ang)),
                              (cx_ + 8 * math.cos(ang), cy_ + 8 * math.sin(ang))])
                A(quad(*P), 1.2, 0.75)
        A(smooth((56, -440), (44, -450), (30, -452)), 1.2, 0.7)
        band = smooth((58, -436), (30, -446), (-8, -448), (-44, -438), (-70, -418))
        A(band, 1.5)
        for k in range(7):
            p = band[int((k + 0.5) / 7 * (len(band) - 1))]
            for sgn in (-1, 1):
                c = np.array(p) + (-9, sgn * 9)
                L = rot(np.array([(-12, 0), (-5, 4.6), (4, 4.6), (12, 0), (4, -4.6), (-5, -4.6)], float), (0, 0),
                        -0.35 * sgn) + c
                A(_close(L), 1.1, 0.9)
                sk.wash(T(L), OLIVE, a=0.5)
        A(smooth((-70, -418), (-84, -400), (-80, -374)), 1.3)
        A(smooth((-70, -418), (-92, -408), (-96, -384)), 1.3)
    elif who == 'cicero':
        for k in range(9):
            a = math.radians(235 + k * 11)
            cx_, cy_ = -14 + 58 * math.cos(a), -396 + 60 * math.sin(a)
            A(quad((cx_ - 6, cy_ - 2), (cx_, cy_ + 3), (cx_ + 6, cy_ - 1)), 1.1, 0.7)
        for k in range(3):
            A(smooth((44, -424 - k * 9), (54, -426 - k * 9), (62, -422 - k * 9)), 0.9, 0.55)
        A(quad((58, -366), (50, -352), (54, -340)), 1.1, 0.6)
    sk.wash(T(head), STONE, a=0.32, dur=0.8)
    bust = np.vstack([chest, front_sh, [(30, -282), (24, -304), (-38, -334), (-44, -300)], back_sh[::-1]])
    sk.wash(T(bust), STONE, a=0.3, dur=0.8)
    sk.hatch(T(np.array([(-74, -400), (-66, -354), (-42, -336), (-46, -380)])), ang=60 if f > 0 else 120, sp=6 * s,
             w=1.0, a=0.4, total=0.3)
    sk.hatch(T(np.array([(-42, -330), (24, -302), (28, -286), (-44, -298)])), ang=40 if f > 0 else 140, sp=6 * s,
             w=1.0, a=0.4, total=0.3)
    sk.hatch(T(np.array([(-150, -228), (-130, -196), (-90, -168), (-110, -220)])), ang=70 if f > 0 else 110,
             sp=7 * s, w=1.0, a=0.35, total=0.3)
    if label_ and who in ('ovid', 'cicero'):
        # the name on a small bronze plaque set on the socle, at reference size at least (fix round 2: the old
        # lettering on the moulding read 22 px for OVID, 27 px for CICERO)
        bsz = max(SUB_MIN, 23 * s)
        tr = bsz * 0.12
        nm = who.upper()
        wq = tw(nm, bsz, 'serif', tr)
        yc = y - 30 * s
        pl = _rect(x - wq / 2 - 14, yc - bsz * 0.62, x + wq / 2 + 14, yc + bsz * 0.62)
        L0 = sk.layer
        sk.on(math.floor(L0) + 0.4)
        sk.occ(pl, dur=0.15)
        sk.wash(pl, OCHRE, a=0.35, dur=0.4)
        sk.add(_close(pl), w=1.5, a=0.9, wob=0.15)
        sk.on(L0)
        _text(sk, nm, x, yc + bsz * 0.04, size=bsz, font='serif', track=tr, a=0.9, dur=0.3)
    _fit(sk, i0, T0, dur)
    return dict(head=(x, y - 400 * s), socle=(x, y))


# =================================================================== the picture-book frame (Chapter 1)
def picture_book_frame(sk, t0=0.0, rect=(150, 70, 1770, 1012), dur=1.6, s=1.0):
    """The ruled page frame that holds all of Chapter 1 (the popular version): a big page lying on the desk, its
    page block at right and bottom, a gutter shade on the left, and a rounded double-ruled frame in a lighter,
    rounder line.  Draw the storybook picture inside the returned rect (on layers above this call's).
    Returns {'inner': rect inside the frame, 'page': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    x0, y0, x1, y1 = rect
    _shadow(sk, (x0 + x1) / 2 + 14, y1 + 14, (x1 - x0) * 0.52, 22, a=0.2)
    for k in range(1, 5):
        sk.add(poly((x1 + 3 * k, y0 + 2 * k), (x1 + 3 * k, y1 + 3 * k), (x0 + 2 * k, y1 + 3 * k)), w=0.9, a=0.55, wob=0.3)
    sk.add(_close(_rect(x0, y0, x1, y1)), w=2.0, a=0.85, wob=0.4)
    sk.wash(_rect(x0, y0, x0 + 70, y1), UMBERW, a=0.2, dur=0.8)
    sk.wash(_rect(x0, y0, x1, y1), LINEN, a=0.12, dur=0.8)
    m = 42
    sk.add(_rrect(x0 + m, y0 + m, x1 - m, y1 - m, 26, 8), w=2.2, a=0.75, wob=0.4)
    sk.add(_rrect(x0 + m + 10, y0 + m + 10, x1 - m - 10, y1 - m - 10, 18, 8), w=1.2, a=0.55, wob=0.4)
    for cx_, cy_, a0 in ((x0 + m + 10, y0 + m + 10, 0), (x1 - m - 10, y0 + m + 10, 90), (x1 - m - 10, y1 - m - 10, 180),
                         (x0 + m + 10, y1 - m - 10, 270)):
        sk.add(arc(cx_ + 22 * math.cos(math.radians(a0 + 45)), cy_ + 22 * math.sin(math.radians(a0 + 45)), 9, 9,
                   a0 + 140, a0 + 400), w=1.1, a=0.6, wob=0.2)
    _fit(sk, i0, T0, dur)
    return dict(inner=(x0 + m + 16, y0 + m + 16, x1 - m - 16, y1 - m - 16), page=rect)


# =================================================================== the desk
def desk(sk, variant='wide', t0=0.0, dur=6.0, seed=1, glow_shape='shaft'):
    """The paper table (S14) seen from above and in front.  Variants:
      'dark'     the opening: a split pomegranate alone (use night 0.6-0.7; light falls on it in a slanting shaft;
                 glow_shape='band' | 'rect' | 'oval' for another light, see light_poly)
      'wide'     the whole table: balance, book pile, manuscript leaf, picture book, pomegranate, papyrus, wheat, seeds
      'tellings' an open picture book (left) and an unrolled papyrus (right) - the two tellings (shot 005)
      'top'      an open picture book from above with blank pages (seeds are placed on it; shots 016, 118)
      'balance'  the balance with an ear of wheat outweighing a tiny Olympus (shot 084)
      'books'    the pile of books beside the closed picture book (shots 021, 022)
      'scholar'  the 1914 volume, a modern scholarly book, a Roman bust (shots 008, 133, 142)
    Returns a dict of the objects' anchor dicts."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    A = {}
    L0 = sk.layer
    if variant == 'dark':
        A['pom'] = pomegranate_split(sk, 980, 660, s=1.45, t0=T0, dur=dur, glow=0.75, glow_shape=glow_shape)
    elif variant == 'wide':
        sk.on(L0)
        A['balance'] = balance(sk, 270, 560, s=0.78, tilt=-0.0, t0=T0, dur=dur * 0.3)
        A['leaf'] = manuscript_leaf(sk, 760, 330, s=0.6, ang=-0.12, t0=T0 + dur * 0.05, dur=dur * 0.3)
        A['stack'] = book_stack(sk, 1560, 470, n=6, s=0.82, t0=T0 + dur * 0.1, dur=dur * 0.3)
        sk.on(L0 + 10)
        A['book'] = picture_book(sk, 560, 760, s=0.62, t0=T0 + dur * 0.3, dur=dur * 0.3)
        A['roll'] = papyrus_roll(sk, 1540, 770, s=0.85, t0=T0 + dur * 0.35, dur=dur * 0.25)
        sk.on(L0 + 20)
        A['pom'] = pomegranate_split(sk, 1100, 760, s=0.72, t0=T0 + dur * 0.45, dur=dur * 0.35)
        A['wheat'] = wheat_ear(sk, 170, 1030, s=0.8, ang=1.05, t0=T0 + dur * 0.6, dur=dur * 0.2, length=360)
        A['seeds'] = seed_row(sk, 860, 980, n=6, gap=64, s=0.5, ticks=False, t0=T0 + dur * 0.8, dur=dur * 0.18)
    elif variant == 'tellings':
        A['book'] = picture_book(sk, 600, 560, s=1.0, t0=T0, dur=dur * 0.5)
        A['roll'] = papyrus_roll(sk, 1500, 560, s=1.0, open_w=560, t0=T0 + dur * 0.45, dur=dur * 0.5)
    elif variant == 'top':
        A['book'] = picture_book(sk, 960, 540, s=1.45, t0=T0, dur=dur, frame=True)
    elif variant == 'balance':
        A['balance'] = balance(sk, 960, 900, s=1.3, tilt=-0.17, left='wheat', right='olympus', t0=T0, dur=dur)
    elif variant == 'books':
        A['stack'] = book_stack(sk, 1180, 900, n=9, s=1.1, t0=T0, dur=dur * 0.7)
        A['book'] = picture_book(sk, 520, 760, s=0.8, open=False, t0=T0 + dur * 0.6, dur=dur * 0.4)
    elif variant == 'scholar':
        A['volume'] = book_volume(sk, 520, 900, s=1.15, t0=T0, dur=dur * 0.4)
        A['foley'] = book_cover(sk, 1000, 760, 400, 270, ['The Homeric Hymn', 'to Demeter'], style='plain', col=TERRA,
                                sub='Helene P. Foley · 1994', t0=T0 + dur * 0.3, dur=dur * 0.35)
        A['bust'] = roman_bust(sk, 1520, 960, s=1.25, who='ovid', f=-1, t0=T0 + dur * 0.55, dur=dur * 0.45)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return A



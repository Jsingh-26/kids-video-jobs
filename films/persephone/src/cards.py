"""Myths in Ink, film 1 (Persephone and Hades): cards, maps, diagrams, the desk (S14), the opening title and the end card.

Every function inks into an ink2.Sketch starting at film-local time t0 and is fully drawn by t0 + dur (the items are
retimed to fill [t0, t0 + dur]: strokes appear in drawing order, washes bleed in after their lines). Coordinates are
world pixels; a card is laid out for the frame at cam (1, 960, 540). Cards are built so the camera can drift and push in:
the meander border sits about 60 px inside the frame edge and every element inks in progressively.

Conventions
  - English only on quote cards (plus the reference and translator); the one Greek exception is the Hymn's title
    (hymn_title_card).  Lettering: EB Garamond ('serif', 'serif_i', 'serif_b') throughout (notes too).
  - Every card: a Greek-key (meander) border that inks in from the left, and one short red rule (sk.red).
  - References sit lower right like a footnote, in small italic.
  - Accent red only for: seeds / the cut fruit, card rules, the Sacred Way, the underline of the word for seed,
    the family tree's 'gave' line.  Everything else is ink and earth washes (pal.py).
  - Each lettering item goes on its own sub-layer (layer + 0.5 + k/1000) so the engine letters it inside a small box
    (fast) and it sits in front of the drawing it labels.

Public API (all return a dict of anchors unless noted)
  Furniture
    meander_border(sk, rect=CARD_RECT, t0=0, dur=1.6, c=5.2, a=1.0)          -> {'inner': rect}
    red_rule(sk, x, y, w=120, t0=None, dur=0.4)
    label(sk, txt, x, y, size=38, ...)        small capitals (upper case, tracked; never below LBL_MIN = 38)
    caption(sk, txt, x=110, y=990, ...)       lower-third label with a short ink rule ('Eleusis',
                                              'Homeric Hymn to Demeter, lines 1-3', 'One manuscript. Moscow, 1777.')
    margin_note(sk, txt, x, y, ...)           annotation in EB Garamond italic (>= 40) on a paper halo, optional pointer
    quote_strip(sk, line, ref, t0, dur, y=930, lift=0.0)   one-line quote across the lower third over a picture
  Cards
    chapter_card(sk, numeral, title, t0=0, dur=2.5);  chapter_shot(start, end, numeral, title) -> myth.Shot
    quote_card(sk, english_lines, ref, translator, t0, dur, highlight=None, note=None)
    hymn_title_card(sk, t0, dur)              ΕΙΣ ΔΗΜΗΤΡΑΝ / Homeric Hymn to Demeter (shot 006)
    map_card(sk, view, t0, dur, labels=True, road=None, eleusis_red=None)   view: greece | attica | sicily | west
    family_tree(sk, t0, dur)
    timeline(sk, t0, dur, x_from=None, x_to=None, marks=(...))  (world ~4400 px wide)  + TL_X, tl_mark, tl_line, tl_span
    calendar_strip(sk, t0, dur, x0=200)        twelve Attic months (world ~3900 px wide)
    versions_wheel(sk, mode, t0, dur, ...)     year wheel by thirds or halves;  wheel_items(...) for a turning wheel (S.dyn)
    versions_table(sk, t0, dur, rows_revealed=4)
  Desk (S14)
    desk(sk, variant, t0, dur)                 variants: dark | wide | tellings | top | balance | books | scholar
    pomegranate_split, seed_row (+ seed_dyn), picture_book, picture_book_frame, papyrus_roll, manuscript_leaf,
    book_stack, book_volume, book_cover, roman_bust, balance, wheat_ear, tiny_olympus, ink_tag, hymn_ticks, moons_strip
  Titles
    opening_title(sk, t0) ; end_card(sk, t0, dur=3.0, lift=0.0)
"""
import math
import numpy as np
import ink2
from ink2 import (W, H, Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, text_box, HIC)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, WINE, FIRE)

CARD_RECT = (62, 54, 1858, 1026)        # the meander border on a full-frame card
# minimum lettering sizes at 1080p (font size): quotes, labels / names, references / glosses
Q_MIN, LBL_MIN, REF_MIN = 66, 38, 28
SUB_MIN = 34      # italic second lines / glosses / references inside the kit (fix round 2: never under REF_MIN + 6;
                  # italic Garamond's small x-height made 30 px lettering read as ~14 px on a phone)
NOTE_FONT = 'serif_i'   # annotations (margin notes, tag notes): EB Garamond italic, not the casual hand font
SAFE = (96, 54, 1824, 1026)             # the 5% title-safe area of the screen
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
    """sk.text on its own sub-layer (small render box, in front of its layer)"""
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


def red_rule(sk, x, y, w=120, t0=None, dur=0.4, lw=3.2):
    """the card's one short red rule, centred on x"""
    _t(sk, t0)
    sk.red(seg((x - w / 2, y), (x + w / 2, y + 0.6)), w=lw, dur=dur, wob=0.25)
    return dict(x0=x - w / 2, x1=x + w / 2, y=y)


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


# =================================================================== the meander border
# one period of the continuous running meander (Greek key), in grid cells: u along the band, v across (0 = outer side)
_KEY = [(0, 0), (0, 3), (3, 3), (3, 1), (2, 1), (2, 2), (1, 2), (1, 0), (4, 0)]
_KEYC = 6.4          # default cell (px): the band is 5 cells deep (rule, gap, 3-cell key, gap, rule)


def _key_run(o, u, v, L, c):
    """the continuous meander along a run of length L from o (direction u, inward v), pattern 1..4 cells in"""
    n = max(1, int(round(L / (4 * c))))
    per = L / n
    cu = per / 4.0
    pts = []
    for i in range(n):
        for k, (p, q) in enumerate(_KEY[:-1] if i < n - 1 else _KEY):
            pts.append((o[0] + u[0] * (i * per + p * cu) + v[0] * (1 + q) * c,
                        o[1] + u[1] * (i * per + p * cu) + v[1] * (1 + q) * c))
    return poly(*pts)


def meander_border(sk, rect=CARD_RECT, t0=0.0, dur=1.6, c=_KEYC, a=1.0, w=1.9):
    """Greek-key band inside rect, inked in from the left (the left side, then top and bottom sweeping right, then the
    right side). c = grid cell; the band is 5 c deep: outer rule, the running key, inner rule; small squares at the
    corners.  Returns {'inner': (x0, y0, x1, y1) inside the band, 'outer': rect, 'band': 5 c}."""
    x0, y0, x1, y1 = rect
    B = 5 * c
    T0 = _t(sk, t0)

    def stroke(P, t, d, ww=w, aa=a):
        sk.items.append(('s', sk.wobble(np.asarray(P, float), 0.22), ww, aa, sk.layer, t, d))

    tl, tm, tr = (T0, 0.16 * dur), (T0 + 0.12 * dur, 0.72 * dur), (T0 + 0.84 * dur, 0.16 * dur)
    for off, ww in ((0.0, w * 0.95), (B, w * 0.8)):
        X0, Y0, X1, Y1 = x0 + off, y0 + off, x1 - off, y1 - off
        stroke(seg((X0, Y0), (X0, Y1)), *tl, ww)
        stroke(seg((X0, Y0), (X1, Y0)), *tm, ww)
        stroke(seg((X0, Y1), (X1, Y1)), *tm, ww)
        stroke(seg((X1, Y0), (X1, Y1)), *tr, ww)
    for (cx, cy, tt) in ((x0, y0, tl), (x0, y1 - B, tl), (x1 - B, y0, tr), (x1 - B, y1 - B, tr)):
        # the corner square: the two rules meet it; draw its inner sides and a small square key
        stroke(_close(_rect(cx + 1.0 * c, cy + 1.0 * c, cx + 4.0 * c, cy + 4.0 * c)), tt[0] + 0.05, 0.12, w * 0.9)
        stroke(_close(_rect(cx + 2.0 * c, cy + 2.0 * c, cx + 3.0 * c, cy + 3.0 * c)), tt[0] + 0.1, 0.08, w * 0.8)
    L = (x1 - x0) - 2 * B
    Hh = (y1 - y0) - 2 * B
    stroke(_key_run((x0 + B, y0), (1, 0), (0, 1), L, c), *tm)
    stroke(_key_run((x0 + B, y1), (1, 0), (0, -1), L, c), *tm)
    stroke(_key_run((x0, y0 + B), (0, 1), (1, 0), Hh, c), *tl)
    stroke(_key_run((x1, y0 + B), (0, 1), (-1, 0), Hh, c), *tr)
    # the corner squares' sides along the runs
    for X in (x0 + B, x1 - B):
        stroke(seg((X, y0), (X, y0 + B)), T0 + (0.1 if X < 960 else 0.84) * dur, 0.05, w * 0.8)
        stroke(seg((X, y1 - B), (X, y1)), T0 + (0.1 if X < 960 else 0.84) * dur, 0.05, w * 0.8)
    for Y in (y0 + B, y1 - B):
        stroke(seg((x0, Y), (x0 + B, Y)), T0, 0.05, w * 0.8)
        stroke(seg((x1 - B, Y), (x1, Y)), T0 + 0.84 * dur, 0.05, w * 0.8)
    sk.t = T0 + dur
    return dict(inner=(x0 + B, y0 + B, x1 - B, y1 - B), outer=rect, band=B)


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
    _fit(sk, i0, T0, dur)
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
    _fit(sk, i0, T0, dur)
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
    """Roman numeral, red rule, title in spaced capitals, inside the meander border (fully drawn by t0 + dur).
    border_pre=True: the border is already drawn on the shot's first frame and only the lettering inks in (from t0,
    numeral, rule, title in quick order), so the card never opens on blank paper.
    Returns {'inner', 'title_y', 'numeral_y', 'rule_y'}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    cx = (rect[0] + rect[2]) / 2
    ny, ry, ty = 440, 512, 600
    T = title.upper()
    size = fit_size(T, 70, 1480, 'serif', 0.16)
    if border_pre:
        meander_border(sk, rect, T0, 0.5)
        for k in range(i0, len(sk.items)):
            sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
        i1 = len(sk.items)
        sk.at(T0)
        _text(sk, numeral, cx, ny, size=66, font='serif', track=10, dur=0.2 + 0.06 * len(numeral))
        red_rule(sk, cx, ry, w=110, t0=T0 + dur * 0.22, dur=0.3)
        sk.at(T0 + dur * 0.32)
        _text(sk, T, cx, ty, size=size, font='serif', track=size * 0.16, dur=dur * 0.45)
        _fit(sk, i1, T0, dur, stretch=False)
    else:
        meander_border(sk, rect, T0, dur * 0.62)
        sk.at(T0 + dur * 0.32)
        _text(sk, numeral, cx, ny, size=66, font='serif', track=10, dur=0.25 + 0.08 * len(numeral))
        red_rule(sk, cx, ry, w=110, t0=T0 + dur * 0.45, dur=0.35)
        sk.at(T0 + dur * 0.55)
        _text(sk, T, cx, ty, size=size, font='serif', track=size * 0.16, dur=dur * 0.40)
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(inner=(rect[0] + 32, rect[1] + 32, rect[2] - 32, rect[3] - 32), title_y=ty, numeral_y=ny, rule_y=ry)


CHAPTERS = {'I': 'The Story We Tell', 'II': 'A Snare for the Girl', 'III': 'The Stranger at the Well',
            'IV': 'The Year Without Bread', 'V': 'Seven Seeds, Three Seeds, Six', 'VI': 'What Happened at Eleusis'}


def chapter_shot(start, end, numeral, title=None, seed=5):
    """a myth.Shot: the chapter card's border is there on the first frame; numeral, rule and title ink in from 0.1 s
    while the camera pushes in slowly (cards last ~4.5 s)"""
    import myth
    title = title or CHAPTERS[numeral]

    def draw(S):
        chapter_card(S.sk, numeral, title, t0=0.1, dur=1.9, border_pre=True)
        S.cam = myth.drift(1.0, (960, 540), 1.045, (960, 532), S.dur)
        S.night = 0.0

    sh = myth.Shot(start, draw, name=f'chapter {numeral}', seed=seed)
    if end is not None:
        sh.end = end
    return sh


# =================================================================== quote cards
def _quote_lines(lines, quotes):
    lines = [lines] if isinstance(lines, str) else list(lines)
    if quotes and lines:
        lines[0] = '“' + lines[0]
        lines[-1] = lines[-1] + '”'
    return lines


def _wrap_lines(lines, size, maxw, font='serif_i'):
    """keep the given line breaks, but break any line too wide for maxw at `size` between words (greedy; a line
    that fits on two is broken after the comma nearest its middle when there is one)"""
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
    # no last line of a single short word: pull one word down from the line above
    if len(out) > 1 and ' ' not in out[-1] and len(out[-1]) < 8 and ' ' in out[-2]:
        a, b = out[-2].rsplit(' ', 1)
        if tw(b + ' ' + out[-1], size, font) <= maxw:
            out[-2], out[-1] = a, b + ' ' + out[-1]
    return out


def quote_card(sk, english_lines, ref, translator=None, t0=0.0, dur=4.0, highlight=None, note=None, quotes=True,
               size=70, rect=CARD_RECT, cy=470):
    """English quote (italic, 1-3 lines, centred), red rule, reference and translator lower right like a footnote.
    highlight = a word to underline in red (e.g. 'seed', 'will').  note = a small italic gloss lower left.
    The quote is set at `size` (never below Q_MIN = 66): a line too long for the card is broken between words onto
    more lines rather than shrunk.
    Returns {'lines': [(x0, y, x1)], 'highlight': (x0, x1, y) or None, 'ref_xy'}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    meander_border(sk, rect, T0, dur * 0.35)
    size = max(size, Q_MIN)
    maxw = (rect[2] - rect[0]) - 220
    lines = _wrap_lines(_quote_lines(english_lines, quotes), size, maxw)
    size = max(Q_MIN, min(fit_size(l, size, maxw, 'serif_i') for l in lines))
    lh = size * (1.38 if len(lines) <= 3 else 1.28)
    cy = min(cy, rect[3] - 230 - (len(lines) - 1) * lh / 2 - size * 1.05)
    y0 = cy - lh * (len(lines) - 1) / 2
    sk.at(T0 + dur * 0.22)
    out, hl = [], None
    budget = dur * 0.45
    tot = sum(len(l) for l in lines)
    for k, l in enumerate(lines):
        y = y0 + k * lh
        d = budget * len(l) / tot
        _text(sk, l, 960, y, size=size, font='serif_i', dur=d, adv=1.0)
        b = text_box(dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', track=0))
        out.append((b[0], y, b[2]))
        if highlight and hl is None and highlight in l:
            i = l.index(highlight)
            xa = b[0] + tw(l[:i], size, 'serif_i')
            xb = xa + tw(highlight, size, 'serif_i')
            hl = (xa, xb, y + size * 0.42)
    yr = y0 + (len(lines) - 1) * lh + size * 1.05 + 30
    red_rule(sk, 960, yr, w=100, t0=T0 + dur * 0.70, dur=0.35)
    if hl:
        sk.at(T0 + dur * 0.76)
        sk.red(seg((hl[0] - 2, hl[2]), (hl[1] + 2, hl[2] + 1.5)), w=3.4, dur=0.45, wob=0.3)
    sk.at(T0 + dur * 0.80)
    xr, yb = rect[2] - 70, rect[3] - 92
    _text(sk, ref, xr, yb - (44 if translator else 0), size=max(36, SUB_MIN), font='serif_i', anchor='rm', a=0.95, dur=dur * 0.1)
    if translator:
        _text(sk, 'tr. ' + translator if not translator.startswith('tr.') else translator, xr, yb, size=SUB_MIN,
              font='serif_i', anchor='rm', a=0.85, dur=dur * 0.08)
    if note:
        _text(sk, note, rect[0] + 70, yb, size=SUB_MIN, font='serif_i', anchor='lm', a=0.85, dur=dur * 0.08)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(lines=out, highlight=hl, ref_xy=(xr, yb), rule_y=yr)


def quote_strip(sk, line, ref, t0=0.0, dur=2.5, y=930, x0=96, x1=1824, lift=0.0, layer=80, quotes=True, size=66,
                full=False):
    """a quote over a picture, as a full-width paper band across the lower part of the frame: thin rules top and
    bottom, the italic quote at quote size (>= Q_MIN = 66; a long quote breaks onto two or three lines, the band
    growing upward), the reference at the lower right (>= REF_MIN) after a short red rule. The band always stays inside
    the title-safe area (its bottom at most y 1016). y is the band's centre for a one-line quote. lift (0..1) lights
    the band on night pictures. full=True covers the whole frame with paper instead (a quote card over the picture).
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
    sk.at(T0 + dur * 0.2)
    tot = sum(len(l) for l in lines)
    for k, l in enumerate(lines):
        _text(sk, l, (x0 + x1) / 2, by0 + 22 + lh * (k + 0.5), size=size, font='serif_i', dur=dur * 0.5 * len(l) / tot)
    yr = by1 - rs * 0.8 - 6
    red_rule(sk, x1 - 50 - tw(ref, rs, 'serif_i') - 60, yr, w=50, dur=0.25, lw=2.6)
    _text(sk, ref, x1 - 50, yr, size=rs, font='serif_i', anchor='rm', a=0.85, dur=dur * 0.15)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(band=(x0, by0, x1, by1))


def hymn_title_card(sk, t0=0.0, dur=4.0, rect=CARD_RECT):
    """the Hymn's Greek title lettered stroke by stroke (the one Greek exception), red rule, English title"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    meander_border(sk, rect, T0, dur * 0.4)
    sk.at(T0 + dur * 0.25)
    _text(sk, 'ΕΙΣ ΔΗΜΗΤΡΑΝ', 960, 440, size=112, font='serif',
          track=22, dur=dur * 0.4)
    red_rule(sk, 960, 540, w=120, t0=T0 + dur * 0.68, dur=0.35)
    sk.at(T0 + dur * 0.74)
    _text(sk, 'Homeric Hymn to Demeter', 960, 620, size=54, font='serif_i', dur=dur * 0.2)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(greek_y=440, english_y=620)


# =================================================================== maps
def _blob(lon, lat, rx, ry, ang=0.0, seed=0, n=11, jit=0.18):
    rng = np.random.default_rng(seed + 101)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = 1 + rng.uniform(-jit, jit, n)
    x, y = rx * r * np.cos(a), ry * r * np.sin(a)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(lon + x[i] * c - y[i] * s, lat + x[i] * s + y[i] * c) for i in range(n)]


# Coastlines as (lon, lat) rings, approximate but shaped from the real coast.
MAINLAND = [  # Balkans: Albanian coast, Greece (with the Peloponnese), Thrace, closed off-frame to the north
    (19.30, 43.0), (19.40, 42.3), (19.55, 41.85), (19.47, 41.60), (19.52, 41.32), (19.43, 41.08), (19.46, 40.85),
    (19.40, 40.62), (19.49, 40.47), (19.30, 40.42), (19.42, 40.28), (19.62, 40.12), (19.82, 39.98), (19.99, 39.86),
    (20.02, 39.70), (20.18, 39.60), (20.25, 39.50), (20.33, 39.37), (20.40, 39.28), (20.55, 39.13), (20.72, 38.98),
    (20.82, 39.04), (20.97, 39.06), (21.11, 39.04), (21.17, 38.98), (21.09, 38.89), (20.95, 38.91), (20.79, 38.93),
    (20.74, 38.86), (20.79, 38.75), (20.86, 38.67), (20.96, 38.59), (21.08, 38.52), (21.15, 38.42), (21.30, 38.35),
    (21.43, 38.33), (21.60, 38.33), (21.77, 38.33), (21.86, 38.39), (22.05, 38.36), (22.21, 38.34), (22.38, 38.36),
    (22.41, 38.43), (22.50, 38.38), (22.62, 38.35), (22.75, 38.29), (22.88, 38.22), (23.00, 38.19), (23.13, 38.16),
    (23.19, 38.09), (23.08, 38.05), (22.97, 38.06), (22.86, 38.03), (22.93, 37.99), (22.97, 37.97),
    # Peloponnese, north coast going west
    (22.92, 37.95), (22.82, 37.99), (22.72, 38.03), (22.60, 38.08), (22.45, 38.15), (22.30, 38.18), (22.15, 38.22),
    (22.08, 38.25), (21.95, 38.30), (21.79, 38.30), (21.73, 38.25), (21.62, 38.17), (21.47, 38.21), (21.38, 38.17),
    (21.29, 38.07), (21.21, 37.96), (21.12, 37.93), (21.10, 37.85), (21.21, 37.79), (21.31, 37.70), (21.36, 37.64),
    (21.49, 37.54), (21.60, 37.40), (21.67, 37.25), (21.62, 37.11), (21.68, 36.92), (21.70, 36.80), (21.81, 36.75),
    (21.88, 36.72), (21.96, 36.80), (22.03, 36.91), (22.11, 37.02), (22.20, 36.95), (22.29, 36.82), (22.37, 36.64),
    (22.48, 36.39), (22.54, 36.56), (22.57, 36.75), (22.68, 36.80), (22.81, 36.72), (22.95, 36.56), (23.06, 36.47),
    (23.20, 36.44), (23.12, 36.59), (23.06, 36.69), (22.99, 36.85), (22.92, 37.00), (22.88, 37.17), (22.78, 37.35),
    (22.72, 37.52), (22.76, 37.58), (22.81, 37.56), (22.90, 37.50), (23.00, 37.45), (23.13, 37.36), (23.18, 37.30),
    (23.26, 37.38), (23.40, 37.44), (23.48, 37.50), (23.41, 37.57), (23.36, 37.62), (23.25, 37.62), (23.15, 37.63),
    (23.08, 37.72), (23.05, 37.82), (23.00, 37.88), (22.99, 37.92),
    # Megarid and Attica (Megara, the Bay of Eleusis, Perama, Piraeus)
    (23.10, 37.93), (23.20, 37.965), (23.30, 37.972), (23.36, 37.968), (23.385, 37.985), (23.400, 38.003),
    (23.430, 38.018), (23.470, 38.030), (23.505, 38.038), (23.541, 38.041), (23.565, 38.036), (23.582, 38.025),
    (23.591, 38.005), (23.583, 37.985), (23.571, 37.968), (23.586, 37.958), (23.615, 37.956), (23.634, 37.946),
    (23.643, 37.936), (23.662, 37.941), (23.690, 37.935),
    (23.72, 37.905), (23.75, 37.862), (23.78, 37.802), (23.83, 37.80), (23.88, 37.775), (23.93, 37.725),
    (23.99, 37.68), (24.025, 37.650), (24.062, 37.712), (24.04, 37.80), (24.052, 37.88), (24.012, 37.98),
    (24.012, 38.03), (24.02, 38.10), (24.06, 38.15), (23.97, 38.23), (23.85, 38.31), (23.74, 38.33), (23.65, 38.39),
    (23.59, 38.46), (23.45, 38.49), (23.30, 38.56), (23.18, 38.63), (23.05, 38.69), (22.93, 38.74), (22.80, 38.80),
    (22.62, 38.86), (22.53, 38.88), (22.62, 38.92), (22.80, 38.95), (22.92, 39.02), (22.85, 39.11), (22.80, 39.18),
    (22.88, 39.30), (22.95, 39.36), (23.05, 39.33), (23.12, 39.23), (23.10, 39.16), (23.01, 39.12), (23.12, 39.10),
    (23.25, 39.12), (23.35, 39.15), (23.26, 39.33), (23.11, 39.49), (22.96, 39.64), (22.80, 39.80), (22.66, 39.95),
    (22.60, 40.10), (22.58, 40.26), (22.62, 40.44), (22.80, 40.56), (22.94, 40.63),
    # Chalkidiki: Kassandra, Sithonia, Athos
    (22.93, 40.52), (22.92, 40.42), (23.05, 40.33), (23.20, 40.27), (23.31, 40.21), (23.30, 40.11), (23.35, 39.97),
    (23.50, 39.93), (23.68, 39.92), (23.62, 40.00), (23.48, 40.08), (23.36, 40.18), (23.45, 40.27), (23.60, 40.24),
    (23.67, 40.20), (23.74, 40.07), (23.80, 39.98), (23.92, 39.95), (23.99, 40.08), (23.90, 40.20), (23.78, 40.33),
    (23.90, 40.36), (24.05, 40.27), (24.18, 40.20), (24.36, 40.13), (24.28, 40.23), (24.10, 40.33), (23.95, 40.42),
    (23.86, 40.50), (23.80, 40.59), (23.70, 40.66), (23.82, 40.76), (23.98, 40.76), (24.25, 40.85), (24.40, 40.93), (24.65, 40.90),
    (24.80, 40.85), (25.10, 40.95), (25.40, 40.99), (25.62, 40.90), (25.88, 40.85), (26.03, 40.73), (26.30, 40.60),
    (26.55, 40.56), (26.40, 40.43), (26.23, 40.30), (26.18, 40.05), (26.40, 40.20), (26.62, 40.38), (26.80, 40.52),
    (27.20, 40.62), (27.50, 40.98), (28.00, 40.96), (28.60, 41.02), (29.00, 41.05), (29.06, 41.22),
    (28.60, 41.32), (28.10, 41.55), (28.0, 43.0)]

ASIA = [  # Anatolia: the Marmara south coast, the Dardanelles, the Aegean and Lycian coasts
    (34.0, 41.6), (31.50, 41.15), (30.20, 41.18), (29.12, 41.22), (29.05, 41.02), (29.30, 40.83), (29.92, 40.76), (29.95, 40.74), (29.40, 40.70), (29.05, 40.45), (28.90, 40.38), (28.20, 40.40), (27.97, 40.36),
    (27.85, 40.50), (27.60, 40.40), (27.10, 40.40), (26.70, 40.37), (26.40, 40.15), (26.22, 40.02), (26.16, 39.80),
    (26.07, 39.47), (26.40, 39.48), (26.70, 39.56), (26.95, 39.55), (26.78, 39.36), (26.68, 39.30), (26.85, 39.07),
    (26.95, 38.92), (26.76, 38.68), (26.90, 38.52), (27.05, 38.46), (27.15, 38.42), (26.95, 38.40), (26.70, 38.43),
    (26.52, 38.62), (26.40, 38.55), (26.36, 38.40), (26.30, 38.32), (26.55, 38.21), (26.78, 38.20), (27.02, 38.04),
    (27.25, 37.86), (27.05, 37.68), (27.24, 37.52), (27.24, 37.38), (27.45, 37.30), (27.60, 37.26), (27.45, 37.12),
    (27.25, 37.02), (27.43, 37.03), (27.80, 37.03), (28.25, 37.05), (28.05, 36.90), (27.70, 36.78), (27.37, 36.68),
    (27.72, 36.70), (28.06, 36.74), (28.27, 36.85), (28.50, 36.75), (28.82, 36.68), (29.10, 36.64), (29.30, 36.30),
    (29.65, 36.20), (30.10, 36.22), (30.42, 36.28), (30.57, 36.60), (30.70, 36.88), (31.00, 36.85), (31.45, 36.75),
    (32.00, 36.55), (32.60, 36.10), (33.50, 36.15), (34.0, 36.5), (34.0, 42.0)]

ITALY = [  # Campania to Apulia: the toe, the heel, closed off-frame to the north
    (13.50, 43.0), (13.70, 41.30), (14.05, 41.05), (14.25, 40.83), (14.45, 40.62), (14.75, 40.66), (14.95, 40.28),
    (15.27, 40.03), (15.62, 40.06), (15.82, 39.88), (15.95, 39.55), (16.05, 39.25), (16.18, 38.92), (16.20, 38.80),
    (15.90, 38.72), (15.84, 38.63), (15.93, 38.55), (15.80, 38.38), (15.71, 38.25), (15.64, 38.12), (15.70, 37.96),
    (16.06, 37.92), (16.20, 38.12), (16.55, 38.45), (16.60, 38.70), (17.00, 38.90), (17.15, 39.05), (17.05, 39.35),
    (16.55, 39.62), (16.50, 39.82), (16.62, 40.12), (16.90, 40.40), (17.25, 40.47), (17.60, 40.30), (17.95, 40.10),
    (18.10, 39.95), (18.36, 39.80), (18.50, 40.15), (18.30, 40.40), (17.95, 40.64), (17.40, 40.88), (16.87, 41.13),
    (16.30, 41.32), (15.95, 41.45), (15.90, 41.95), (16.20, 41.90), (16.05, 42.30), (15.0, 43.0)]

SICILY = [(15.65, 38.27), (15.45, 38.26), (15.24, 38.27), (14.90, 38.12), (14.50, 38.03), (14.02, 38.04), (13.65, 38.05),
          (13.36, 38.13), (13.20, 38.18), (13.05, 38.10), (12.90, 38.05), (12.73, 38.18), (12.50, 38.02), (12.43, 37.80),
          (12.59, 37.65), (12.90, 37.58), (13.08, 37.50), (13.30, 37.38), (13.58, 37.27), (13.94, 37.10), (14.25, 37.06),
          (14.55, 36.86), (14.80, 36.72), (15.10, 36.69), (15.17, 36.90), (15.29, 37.07), (15.22, 37.22), (15.10, 37.40),
          (15.10, 37.52), (15.22, 37.75), (15.29, 37.86), (15.42, 38.00), (15.55, 38.19)]

AFRICA = [(8.5, 37.2), (9.87, 37.27), (10.25, 37.18), (10.33, 36.88), (10.55, 36.78), (10.85, 36.95), (11.05, 37.08),
          (10.98, 36.80), (10.62, 36.42), (10.55, 36.10), (10.64, 35.83), (11.05, 35.50), (11.12, 35.20), (10.92, 34.98),
          (10.75, 34.74), (10.30, 34.40), (10.0, 34.0), (8.5, 34.0)]

EUBOEA = [(22.83, 38.97), (23.00, 39.03), (23.18, 38.96), (23.32, 38.98), (23.42, 38.90), (23.60, 38.80), (23.82, 38.70),
          (24.08, 38.62), (24.18, 38.52), (24.26, 38.37), (24.38, 38.23), (24.58, 38.03), (24.52, 37.97), (24.42, 37.99),
          (24.30, 38.08), (24.22, 38.16), (24.06, 38.22), (23.92, 38.30), (23.80, 38.39), (23.64, 38.45), (23.58, 38.50),
          (23.42, 38.58), (23.28, 38.66), (23.15, 38.74), (23.04, 38.84), (22.92, 38.90)]

CRETE = [(23.52, 35.30), (23.58, 35.52), (23.68, 35.56), (23.78, 35.53), (24.02, 35.52), (24.08, 35.58), (24.20, 35.57),
         (24.25, 35.48), (24.47, 35.37), (24.80, 35.40), (25.13, 35.34), (25.50, 35.30), (25.68, 35.25), (25.75, 35.33),
         (25.85, 35.20), (26.10, 35.21), (26.30, 35.30), (26.25, 35.02), (25.97, 35.02), (25.73, 35.00), (25.40, 34.98),
         (25.00, 34.95), (24.78, 34.93), (24.70, 35.05), (24.40, 35.18), (24.10, 35.20), (23.85, 35.23), (23.60, 35.22)]

SALAMIS = [(23.405, 37.992), (23.440, 37.995), (23.480, 37.988), (23.520, 37.978), (23.548, 37.972), (23.536, 37.958),
           (23.552, 37.951), (23.567, 37.946), (23.546, 37.939), (23.530, 37.924), (23.535, 37.905), (23.520, 37.880),
           (23.500, 37.860), (23.470, 37.846), (23.446, 37.855), (23.430, 37.875), (23.400, 37.885), (23.374, 37.900),
           (23.381, 37.924), (23.420, 37.934), (23.450, 37.945), (23.476, 37.958), (23.450, 37.968), (23.420, 37.972),
           (23.396, 37.978)]

CORFU = [(19.65, 39.76), (19.78, 39.80), (19.93, 39.79), (19.92, 39.68), (19.93, 39.60), (19.98, 39.50), (20.08, 39.42),
         (20.12, 39.37), (20.00, 39.40), (19.88, 39.47), (19.82, 39.56), (19.72, 39.66)]
KEFALONIA = [(20.38, 38.47), (20.47, 38.43), (20.62, 38.50), (20.66, 38.38), (20.80, 38.22), (20.70, 38.09), (20.55, 38.13),
             (20.43, 38.17), (20.48, 38.28), (20.40, 38.33), (20.35, 38.40)]
ZAKYNTHOS = [(20.62, 37.87), (20.72, 37.94), (20.90, 37.80), (20.98, 37.72), (20.85, 37.68), (20.78, 37.72), (20.68, 37.75)]
LESBOS = [(25.84, 39.20), (25.96, 39.33), (26.18, 39.37), (26.40, 39.30), (26.52, 39.18), (26.61, 39.04), (26.52, 38.98),
          (26.40, 39.03), (26.25, 39.10), (26.10, 39.07), (25.96, 39.12)]
CHIOS = [(25.86, 38.57), (26.05, 38.59), (26.14, 38.45), (26.15, 38.30), (26.03, 38.20), (25.93, 38.25), (25.86, 38.37)]
SAMOS = [(26.56, 37.78), (26.75, 37.81), (27.06, 37.72), (26.95, 37.67), (26.68, 37.67), (26.57, 37.72)]
RHODES = [(28.22, 36.45), (28.16, 36.28), (28.08, 36.10), (27.88, 35.98), (27.70, 35.89), (27.75, 36.10), (27.95, 36.33)]

ISLANDS_GR = [CORFU, KEFALONIA, ZAKYNTHOS, LESBOS, CHIOS, SAMOS, RHODES,
              _blob(20.62, 38.72, 0.08, 0.13, 10, 1), _blob(20.70, 38.40, 0.04, 0.08, 0, 2),          # Lefkada, Ithaca
              _blob(22.99, 36.26, 0.08, 0.12, 0, 3), _blob(23.49, 37.73, 0.06, 0.045, 0, 4),           # Kythira, Aegina
              _blob(23.47, 37.34, 0.08, 0.02, 0, 5), _blob(23.15, 37.26, 0.03, 0.02, 0, 6),            # Hydra, Spetses
              _blob(24.83, 37.84, 0.08, 0.17, 40, 7), _blob(25.13, 37.59, 0.10, 0.05, -20, 8),         # Andros, Tinos
              _blob(25.38, 37.45, 0.07, 0.04, 0, 9), _blob(24.93, 37.44, 0.03, 0.06, 0, 10),           # Mykonos, Syros
              _blob(24.33, 37.62, 0.05, 0.07, 0, 11), _blob(24.43, 37.40, 0.04, 0.06, 0, 12),          # Kea, Kythnos
              _blob(24.50, 37.16, 0.05, 0.04, 0, 13), _blob(24.69, 36.98, 0.035, 0.05, 0, 14),         # Serifos, Sifnos
              _blob(24.44, 36.71, 0.11, 0.06, 0, 15), _blob(25.16, 37.06, 0.08, 0.08, 0, 16),          # Milos, Paros
              _blob(25.47, 37.07, 0.11, 0.13, 0, 17), _blob(25.32, 36.73, 0.06, 0.05, 0, 18),          # Naxos, Ios
              _blob(25.88, 36.87, 0.14, 0.04, 30, 19), _blob(25.42, 36.41, 0.04, 0.06, 0, 20),         # Amorgos, Thera
              _blob(26.36, 36.57, 0.08, 0.05, 0, 21), _blob(26.18, 37.60, 0.17, 0.05, -25, 22),        # Astypalaia, Ikaria
              _blob(27.17, 36.85, 0.17, 0.05, 12, 23), _blob(27.15, 35.62, 0.06, 0.18, 0, 24),         # Kos, Karpathos
              _blob(25.25, 39.90, 0.20, 0.10, 0, 25, jit=0.25), _blob(24.67, 40.68, 0.13, 0.12, 0, 26),  # Lemnos, Thasos
              _blob(25.57, 40.46, 0.10, 0.05, 0, 27), _blob(25.85, 40.18, 0.13, 0.06, 0, 28),          # Samothrace, Imbros
              _blob(24.53, 38.88, 0.14, 0.06, 30, 29), _blob(23.47, 39.15, 0.05, 0.03, 0, 30),         # Skyros, Skiathos
              _blob(23.68, 39.14, 0.07, 0.04, -30, 31), _blob(23.92, 39.20, 0.08, 0.03, -30, 32)]      # Skopelos, Alonissos
ISLANDS_IT = [_blob(14.95, 38.48, 0.04, 0.03, 0, 40), _blob(14.85, 38.56, 0.04, 0.03, 0, 41),          # Lipari, Salina
              _blob(14.97, 38.40, 0.03, 0.025, 0, 42), _blob(15.21, 38.79, 0.03, 0.025, 0, 43),        # Vulcano, Stromboli
              _blob(12.33, 37.93, 0.06, 0.03, 0, 44), _blob(12.06, 37.97, 0.04, 0.03, 0, 45),          # Favignana, Marettimo
              _blob(14.40, 35.92, 0.14, 0.07, 30, 46), _blob(14.25, 36.05, 0.05, 0.03, 0, 47),        # Malta, Gozo
              _blob(11.95, 36.79, 0.06, 0.04, 0, 48)]                                                 # Pantelleria         # Malta, Gozo

CYPRUS = [(32.27, 35.05), (32.55, 35.18), (32.90, 35.38), (33.40, 35.33), (33.95, 35.45), (34.58, 35.69),
          (34.0, 35.05), (33.60, 34.95), (33.0, 34.58), (32.65, 34.65), (32.40, 34.75)]

LAND = [MAINLAND, ASIA, ITALY, SICILY, AFRICA, EUBOEA, CRETE, SALAMIS, CYPRUS] + ISLANDS_GR + ISLANDS_IT

PLACES = {'athens': (23.727, 37.984), 'eleusis': (23.541, 38.041), 'piraeus': (23.640, 37.942),
          'henna': (14.279, 37.567), 'etna': (14.995, 37.751), 'olympus': (22.350, 40.086), 'sparta': (22.43, 37.07),
          'syracuse': (15.287, 37.075), 'kerameikos': (23.718, 37.978)}
SACRED_WAY = [(23.718, 37.978), (23.700, 37.985), (23.680, 37.993), (23.660, 38.002), (23.646, 38.009),
              (23.636, 38.013), (23.625, 38.020), (23.613, 38.026), (23.600, 38.034), (23.586, 38.041),
              (23.570, 38.044), (23.555, 38.045), (23.540, 38.043)]

VIEWS = {  # centre longitude, lat0, lat1, title (the longitude span fills the map box)
    'greece': (22.6, 34.75, 41.55, 'Greece'),
    'attica': (23.62, 37.73, 38.235, 'Attica'),
    'sicily': (14.35, 36.55, 38.55, 'Sicily'),
    'west': (19.6, 34.95, 41.85, 'Sicily and Greece'),
}
MAP_BOX = (150, 135, 1770, 945)


def view_bounds(view, box=MAP_BOX):
    lonc, lat0, lat1, title = VIEWS[view]
    cl = math.cos(math.radians((lat0 + lat1) / 2))
    k = (box[3] - box[1]) / (lat1 - lat0)
    span = (box[2] - box[0]) / (k * cl)
    return lonc - span / 2, lonc + span / 2, lat0, lat1, title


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


_MAPCTX = {'safe': None, 'avoid': ()}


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
    if halo:
        _halo(sk, T, x, y, size, f, anchor, tr)
    _text(sk, T, x, y, size=size, font=f, anchor=anchor, a=a, track=tr, dur=dur)
    return (x, y)


def _temple_glyph(sk, x, y, s=1.0, a=1.0):
    """a small sanctuary glyph: steps, three columns, pediment"""
    sk.add(poly((x - 18 * s, y), (x + 18 * s, y)), w=1.8, a=a, wob=0.1)
    sk.add(poly((x - 15 * s, y - 4 * s), (x + 15 * s, y - 4 * s)), w=1.4, a=a, wob=0.1)
    for dx in (-10, 0, 10):
        sk.add(seg((x + dx * s, y - 4 * s), (x + dx * s, y - 19 * s)), w=1.4, a=a, wob=0.1)
    sk.add(poly((x - 15 * s, y - 19 * s), (x + 15 * s, y - 19 * s)), w=1.4, a=a, wob=0.1)
    sk.add(poly((x - 16 * s, y - 21 * s), (x, y - 30 * s), (x + 16 * s, y - 21 * s), (x - 16 * s, y - 21 * s)),
           w=1.4, a=a, wob=0.1)


def _dot(sk, x, y, r=6.0, red=False, ring=True):
    if red:
        sk.redfill(ellpoly(x, y, r, r, 16), dur=0.3)
    else:
        sk.inkfill(ellpoly(x, y, r * 0.75, r * 0.75, 14), dur=0.25)
    if ring:
        sk.add(ell(x, y, r + 4, r + 4, 0, 10), w=1.3, a=0.85, wob=0.15)


def map_card(sk, view='greece', t0=0.0, dur=5.0, labels=True, road=None, eleusis_red=None, border=True, sea=True,
             land_wash=0.16, seed=3, safe=None, avoid=()):
    """an inked map inside the card border. view: 'greece' | 'attica' | 'sicily' | 'west' (Sicily and Greece together,
    for travelling west).  road: None | 'ink' (dotted ink road) | 'red' (the Sacred Way in red), attica view only.
    eleusis_red: fill the Eleusis dot red (default True on the greece view).  Coastlines come from approximate real
    lon/lat outlines, given a hand-drawn crinkle; sea in thin horizontal strokes; land a faint ochre wash.
    Returns {'proj': Proj (proj(lon, lat) -> world x, y), 'panel': rect, 'pts': {place: (x, y)}, 'road': Nx2 or None,
    'road_km': float, 'times': {'coast', 'sea', 'labels'}}.
    Labels are at least LBL_MIN (38) tall. safe: the camera (zoom, cx, cy), or a list of the cameras a shot moves
    through, in which every label must stay inside the title-safe area (labels are nudged in); default: the
    full card camera. avoid: circles (x, y, r) in world px that no label may cover (a target marker over a town:
    pass e.g. [(hx, hy, 40)]). The same safe/avoid apply to _mlabel calls made by the shot right after map_card
    only if passed to them explicitly."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    _MAPCTX['safe'] = safe if safe is not None else (1.0, 960, 540)
    _MAPCTX['avoid'] = tuple(avoid or ())
    lon0, lon1, lat0, lat1, title = view_bounds(view)
    pr = Proj(lon0, lon1, lat0, lat1, box=MAP_BOX)
    panel = pr.panel
    px0, py0, px1, py1 = panel
    if border:
        meander_border(sk, CARD_RECT, T0, dur * 0.22)
    sk.at(T0 + dur * 0.08)
    sk.add(_close(_rect(px0 - 7, py0 - 7, px1 + 7, py1 + 7)), w=1.1, a=0.8, wob=0.2, dur=dur * 0.12)
    sk.add(_close(_rect(px0, py0, px1, py1)), w=1.8, a=0.95, wob=0.2, dur=dur * 0.12)
    # rings in screen space, crinkled like a coast (deterministic per ring)
    rough = 0.10 if view != 'attica' else 0.07
    rings = []
    for i, R in enumerate(LAND):
        Q = pr.P(R)
        bx = (Q[:, 0].max() < px0 - 40 or Q[:, 0].min() > px1 + 40 or Q[:, 1].max() < py0 - 40 or Q[:, 1].min() > py1 + 40)
        rings.append(None if bx else _fractal(Q, np.random.default_rng(1000 + i), rough=rough, depth=3))
    # coastlines, longest first, each clipped to the panel
    pieces = []
    for i in sorted(range(len(rings)), key=lambda i: -len(LAND[i])):
        if rings[i] is None:
            continue
        C = np.vstack([rings[i], rings[i][:1]])
        for Q in _clip_line_rect(C, panel):
            pieces.append((Q, (2.3 if view != 'attica' else 2.6) if len(LAND[i]) > 12 else 1.7))
    totlen = sum(ink2.plen(Q) for Q, _ in pieces) or 1
    tc = T0 + dur * 0.15
    t_coast = dur * 0.36
    t = tc
    for Q, ww in pieces:
        d = t_coast * ink2.plen(Q) / totlen
        sk.items.append(('s', sk.wobble(Q, 0.3), ww, 0.95, sk.layer, t, max(0.03, d)))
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
    tl_ = T0 + dur * 0.72
    sk.at(tl_)
    lt = dur * 0.25
    road_pts, road_km = None, 0.0
    if view in ('greece', 'west'):
        er = True if eleusis_red is None else eleusis_red
        if view == 'greece':
            _mount(sk, *pts['olympus'], s=1.5)
            _dot(sk, *pts['athens'], r=5)
            _dot(sk, *pts['eleusis'], r=5, red=er)
        else:
            _dot(sk, *pts['athens'], r=4)
            _dot(sk, *pts['henna'], r=4)
            _mount(sk, *pts['etna'], s=0.8, crater=True)
        if labels:
            ax, ay = pts['athens']
            ex, ey = pts['eleusis']
            if view == 'greece':
                _mlabel(sk, 'Athens', ax + 18, ay + 22, size=24, anchor='lm', dur=lt * 0.15)
                _mlabel(sk, 'Eleusis', ex - 16, ey - 20, size=24, anchor='rm', dur=lt * 0.15)
                ox, oy = pts['olympus']
                _mlabel(sk, 'Mt Olympus', ox - 40, oy - 10, size=24, caps=False, anchor='rm', a=0.9, dur=lt * 0.1)
                for txt, lo, la, sz, caps in (('Peloponnese', 22.0, 36.62, 18, True), ('Crete', 24.85, 35.27, 20, True),
                                              ('Aegean Sea', 25.2, 38.55, 30, False),
                                              ('Ionian Sea', 18.9, 37.0, 30, False), ('Asia Minor', 29.4, 38.6, 22, True),
                                              ('Italy', 16.4, 40.1, 22, True)):
                    x, y = pr(lo, la)
                    _mlabel(sk, txt, x, y, size=sz, caps=caps, a=0.8, track=(4 if not caps else None),
                            halo=txt not in ('Asia Minor', 'Italy'), dur=lt * 0.1)
            else:
                _mlabel(sk, 'Athens', ax + 12, ay + 18, size=20, anchor='lm', dur=lt * 0.1)
                hx, hy = pts['henna']
                _mlabel(sk, 'Henna', hx + 12, hy + 18, size=20, anchor='lm', dur=lt * 0.1)
                for txt, lo, la, sz, caps in (('Sicily', 13.9, 38.55, 22, True), ('Greece', 21.8, 39.5, 26, True),
                                              ('Italy', 16.2, 40.7, 22, True), ('Ionian Sea', 18.6, 37.4, 28, False)):
                    x, y = pr(lo, la)
                    _mlabel(sk, txt, x, y, size=sz, caps=caps, a=0.8, track=(4 if not caps else None),
                            halo=(not caps) or txt == 'Sicily', dur=lt * 0.1)
    elif view == 'attica':
        er = False if eleusis_red is None else eleusis_red
        hr = np.random.default_rng(17)
        # hills: Aigaleo (cut by the Daphni pass), Parnes, Hymettus, Pateras, Penteli
        for ridge in ([(23.598, 37.975), (23.612, 37.990), (23.626, 38.005)],
                      [(23.645, 38.020), (23.656, 38.040), (23.664, 38.062)],
                      [(23.600, 38.158), (23.660, 38.182), (23.725, 38.185), (23.790, 38.168)],
                      [(23.775, 37.965), (23.792, 37.925), (23.808, 37.885)],
                      [(23.300, 38.062), (23.375, 38.088), (23.450, 38.108)],
                      [(23.865, 38.085), (23.885, 38.060), (23.905, 38.035)]):
            _ridge(sk, [pr(*p) for p in ridge], s=1.0, a=0.55, rng=hr)
        _dot(sk, *pts['athens'], r=6)
        ex, ey = pts['eleusis']
        if er:
            _dot(sk, ex, ey, r=6, red=True)
        _temple_glyph(sk, ex, ey - 14, s=1.1)
        road_pts = smooth(*pr.P(SACRED_WAY))
        road_km = _km_len(SACRED_WAY)
        if road in ('ink', 'red'):
            sk.at(T0 + dur * 0.74)
            _dotted(sk, road_pts, red=(road == 'red'), dur=dur * 0.14)
        if labels:
            ax, ay = pts['athens']
            _mlabel(sk, 'Athens', ax + 16, ay + 30, size=32, anchor='lm', dur=lt * 0.1)
            _mlabel(sk, 'Eleusis', ex, ey - 62, size=32, anchor='mm', dur=lt * 0.1)
            _mlabel(sk, 'sanctuary of Demeter', ex, ey - 112, size=24, caps=False, a=0.85, dur=lt * 0.1)
            x, y = pr(23.463, 37.905)
            _mlabel(sk, 'Salamis', x, y, size=24, a=0.85, halo=False, dur=lt * 0.08)
            x, y = pr(23.485, 38.013)
            _mlabel(sk, 'Bay of Eleusis', x, y, size=22, caps=False, a=0.85, dur=lt * 0.08)
            px_, py_ = pts['piraeus']
            sk.inkfill(ellpoly(px_, py_, 3.5, 3.5, 10), dur=0.2)
            _mlabel(sk, 'Piraeus', px_ + 12, py_ + 20, size=18, anchor='lm', a=0.85, dur=lt * 0.06)
            x, y = pr(23.60, 37.81)
            _mlabel(sk, 'Saronic Gulf', x, y, size=30, caps=False, a=0.85, track=4, dur=lt * 0.08)
            x, y = pr(23.86, 38.15)
            _mlabel(sk, 'Attica', x, y, size=30, a=0.7, track=10, halo=False, dur=lt * 0.08)
            x, y = pr(23.345, 37.996)
            sk.inkfill(ellpoly(x, y, 3.5, 3.5, 10), dur=0.2)
            _mlabel(sk, 'Megara', x - 12, y - 8, size=18, anchor='rm', a=0.8, halo=False, dur=lt * 0.06)
            if road in ('ink', 'red'):
                mid = road_pts[len(road_pts) // 2]
                _mlabel(sk, 'the Sacred Way', mid[0] + 140, mid[1] - 80, size=28, caps=False, dur=lt * 0.1)
                _mlabel(sk, 'about 21 km', mid[0] + 140, mid[1] - 36, size=22, caps=False, a=0.85, dur=lt * 0.08)
        bx, by = px0 + 40, py1 - 44
        L5 = pr.km(5)
        sk.add(seg((bx, by), (bx + 2 * L5, by)), w=1.6, a=0.85, wob=0.1)
        for k in range(3):
            sk.add(seg((bx + k * L5, by - 6), (bx + k * L5, by + 6)), w=1.4, a=0.85, wob=0.1)
        _halo(sk, '0', bx, by + 24, SUB_MIN)
        _text(sk, '0', bx, by + 24, size=SUB_MIN, font='serif', a=0.8, dur=0.1)
        _halo(sk, '10 km', bx + 2 * L5 + 20, by + 24, SUB_MIN)
        _text(sk, '10 km', bx + 2 * L5 + 20, by + 24, size=SUB_MIN, font='serif', a=0.8, dur=0.1)
    elif view == 'sicily':
        hx, hy = pts['henna']
        _dot(sk, hx, hy, r=6)
        lx, ly = pr(14.305, 37.525)        # Lake Pergusa, Ovid's pool near Henna
        sk.add(ell(lx, ly, 7, 4.5, 0, 10), w=1.2, a=0.8, wob=0.1)
        ex, ey = pts['etna']
        _mount(sk, ex, ey, s=2.0, crater=True)
        sk.add(smooth((ex - 2, ey - 64), (ex + 8, ey - 80), (ex + 2, ey - 96), (ex + 14, ey - 112)), w=1.1, a=0.55,
               wob=0.3)
        sy = pts['syracuse']
        sk.inkfill(ellpoly(*sy, 3.5, 3.5, 10), dur=0.2)
        if labels:
            _mlabel(sk, 'Henna', hx + 16, hy + 28, size=30, anchor='lm', dur=lt * 0.1)
            _mlabel(sk, 'Etna', ex + 46, ey + 2, size=30, anchor='lm', dur=lt * 0.1)
            _mlabel(sk, 'Syracuse', sy[0] - 12, sy[1] + 20, size=18, anchor='rm', a=0.8, dur=lt * 0.06)
            for txt, lo, la, sz, caps in (('Sicily', 13.5, 37.75, 30, True), ('Tyrrhenian Sea', 13.6, 38.4, 30, False),
                                          ('Ionian Sea', 16.1, 37.1, 30, False), ('Italy', 16.3, 38.42, 22, True)):
                x, y = pr(lo, la)
                _mlabel(sk, txt, x, y, size=sz, caps=caps, a=0.8, track=(4 if not caps else 10 if sz > 26 else None),
                        halo=not caps, dur=lt * 0.1)
    # cartouche, top left inside the panel, with the card's red rule
    sk.at(T0 + dur * 0.9)
    cw_ = tw(title.upper(), LBL_MIN, 'serif', LBL_MIN * 0.16)
    box = _rect(px0 + 8, py0 + 8, px0 + 60 + cw_, py0 + 92)
    sk.occ(box, dur=0.2)
    sk.add(poly((px0 + 8, py0 + 92), (px0 + 60 + cw_, py0 + 92), (px0 + 60 + cw_, py0 + 8)), w=1.3, a=0.85, wob=0.1,
           dur=0.2)
    label(sk, title, px0 + 30, py0 + 44, size=LBL_MIN, anchor='lm', dur=0.3)
    red_rule(sk, px0 + 66, py0 + 76, w=70, dur=0.25, lw=2.6)
    _MAPCTX['safe'], _MAPCTX['avoid'] = None, ()
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(proj=pr, panel=panel, pts=pts, road=road_pts, road_km=road_km,
                times=dict(coast=tc, sea=ts, labels=tl_))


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


# =================================================================== family tree
def family_tree(sk, t0=0.0, dur=5.0, rect=CARD_RECT, border=True):
    """Cronus + Rhea -> Hades, Zeus, Demeter; Zeus + Demeter -> Persephone (Kore, 'the Maiden'); one red line,
    'gave', from Zeus round past Persephone to Hades.  Returns {'pos': {name: (x, y)}, 'red': Nx2, 'red_t': (t, d)}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if border:
        meander_border(sk, rect, T0, dur * 0.25)
    dy = 45
    pos = {'cronus': (820, 215 + dy), 'rhea': (1100, 215 + dy), 'hades': (520, 470 + dy), 'zeus': (960, 470 + dy),
           'demeter': (1400, 470 + dy), 'persephone': (1180, 730 + dy)}
    sz = 40
    sk.at(T0 + dur * 0.12)
    label(sk, 'Cronus', *pos['cronus'], size=sz, dur=0.3)
    _text(sk, '+', 960, 213 + dy, size=36, font='serif', dur=0.1)
    label(sk, 'Rhea', *pos['rhea'], size=sz, dur=0.25)
    # descent: from the '+' down, a bar, three drops
    yb = 340 + dy
    sk.add(seg((960, 245 + dy), (960, yb)), w=1.8)
    sk.add(seg((520, yb), (1400, yb)), w=1.8)
    for k in ('hades', 'zeus', 'demeter'):
        sk.add(seg((pos[k][0], yb), (pos[k][0], pos[k][1] - 32)), w=1.8)
    for k, nm in (('hades', 'Hades'), ('zeus', 'Zeus'), ('demeter', 'Demeter')):
        label(sk, nm, *pos[k], size=sz, dur=0.25)
    # Zeus + Demeter -> Persephone (the union line, then a drop)
    yz = pos['zeus'][1]
    xa = pos['zeus'][0] + tw('ZEUS', sz, 'serif', sz * 0.16) / 2 + 16
    xb = pos['demeter'][0] - tw('DEMETER', sz, 'serif', sz * 0.16) / 2 - 16
    _text(sk, '+', (xa + xb) / 2, yz - 2, size=34, font='serif', dur=0.1)
    sk.add(seg((xa, yz + 28), (xa, yz + 46)), w=1.6)
    sk.add(seg((xb, yz + 28), (xb, yz + 46)), w=1.6)
    sk.add(seg((xa, yz + 46), (xb, yz + 46)), w=1.6)
    px, py = pos['persephone']
    sk.add(seg((px, yz + 46), (px, py - 34)), w=1.8)
    label(sk, 'Persephone', px, py, size=sz + 4, dur=0.35)
    _text(sk, 'Kore, “the Maiden”', px, py + 52, size=SUB_MIN, font='serif_i', a=0.9, dur=0.3)
    # the red line: from under Zeus, down past Persephone, round and up to Hades
    zx, zy = pos['zeus']
    hx, hy = pos['hades']
    R = smooth((zx - 22, zy + 40), (zx - 14, zy + 140), (px - 212, py - 24), (px - 214, py + 52), (px - 330, py + 112),
               (hx + 150, py + 86), (hx + 40, hy + 170), (hx + 8, hy + 44))
    t_red = T0 + dur * 0.78
    sk.at(t_red)
    sk.red(R, w=3.0, dur=dur * 0.14, wob=0.4)
    # arrow head at Hades
    tip = np.array((hx + 10, hy + 40))
    dv = R[-1] - R[-4]
    dv = dv / (np.hypot(*dv) + 1e-9)
    nv = np.array([-dv[1], dv[0]])
    sk.red(poly(tip - dv * 16 + nv * 9, tip, tip - dv * 16 - nv * 9), w=2.8, dur=0.15, wob=0.1)
    _text(sk, 'gave', px - 450, py + 150, size=LBL_MIN, font='serif_i', a=0.95, dur=0.25)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(pos=pos, red=R, red_t=(t_red, dur * 0.14))


# =================================================================== timeline
TL_Y = 600
TL_X0, TL_X1 = 160, 4380
TL_BREAK = (2960, 3040)


def TL_X(year):
    """world x of a year on the timeline (piecewise: -720..480 at 2.25 px/yr, a break, 1780..2040 at 4.4 px/yr)"""
    if year <= 480:
        return 300 + (year + 720) * 2.25
    return 3100 + (year - 1780) * 4.4


TL_MARKS = {   # key: (year or (y0, y1), lines above (first line = name), side)
    'hymn': ((-650, -550), ['Homeric Hymn to Demeter', 'c. 650–550 BCE', '495 lines · author unknown'], 'up'),
    'ovid': (8, ['Ovid', 'c. 8 CE', 'Metamorphoses, Fasti'], 'up'),
    'claudian': (400, ['Claudian', 'c. 400 CE', 'The Rape of Proserpine'], 'up'),
    'theodosius': ((391, 392), ['Theodosius’s decrees', '391–392 CE'], 'down_l'),
    'alaric': (396, ['Alaric in Greece', '396 CE'], 'down_r'),
    'hawthorne': (1853, ['Hawthorne', '1853', 'Tanglewood Tales'], 'up'),
    'now': (2026, ['now'], 'up'),
}


def tl_line(sk, x0, x1, t0=None, dur=1.0, y=TL_Y):
    """ink a stretch of the timeline's axis from x0 to x1 (left to right); the break mark is drawn when crossed"""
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
        for dx in (TL_BREAK[0] + 22, TL_BREAK[1] - 22):
            sk.items.append(('s', seg((dx - 10, y + 18), (dx + 10, y - 18)), 2.2, 1.0, sk.layer, tt, 0.15))
    if b >= TL_X1 - 1:   # an arrow head at 'now'
        tt = T0 + dur
        sk.items.append(('s', poly((TL_X1 - 22, y - 11), (TL_X1, y), (TL_X1 - 22, y + 11)), 2.6, 1.0, sk.layer,
                         tt - 0.1, 0.15))
    sk.t = T0 + dur


def tl_mark(sk, key, t0=None, dur=1.2, y=TL_Y, red=False):
    """ink one marker (tick or range bar, leader, lettering). red=True: its date gets the card's short red rule.
    Returns the marker's x (centre)."""
    _t(sk, t0)
    T0 = sk.t
    i0 = len(sk.items)
    yr, lines, side = TL_MARKS[key]
    if isinstance(yr, tuple):
        xa, xb = TL_X(yr[0]), TL_X(yr[1])
        x = (xa + xb) / 2
        if xb - xa > 8:
            sk.inkfill(_rect(xa, y - 6, xb, y + 6), dur=0.3)
            sk.add(seg((xa, y - 14), (xa, y + 14)), w=2.0)
            sk.add(seg((xb, y - 14), (xb, y + 14)), w=2.0)
        else:
            sk.add(seg((x, y - 16), (x, y + 16)), w=2.6)
    else:
        x = TL_X(yr)
        sk.add(seg((x, y - 16), (x, y + 16)), w=2.6)
        sk.inkfill(ellpoly(x, y, 6, 6, 14), dur=0.2)
    if side == 'up':
        y1 = y - 70
        sk.add(seg((x, y - 20), (x, y1)), w=1.4, a=0.8)
        ys = [y1 - 34 - 46 * (len(lines) - 1 - k) for k in range(len(lines))]
        ax, anc = x, 'mm'
    else:
        dx = -150 if side == 'down_l' else 150
        y1 = y + 120
        sk.add(quad((x, y + 20), (x, y + 80), (x + dx * 0.8, y1)), w=1.4, a=0.8)
        ys = [y1 + 32 + 44 * k for k in range(len(lines))]
        ax, anc = x + dx, ('rm' if dx < 0 else 'lm')
    for k, (ln, yy) in enumerate(zip(lines, ys)):
        if k == 0:
            _text(sk, ln, ax, yy, size=40, font='serif', anchor=anc, dur=0.3 + 0.02 * len(ln))
        else:
            _text(sk, ln, ax, yy, size=SUB_MIN, font='serif_i', anchor=anc, a=0.9, dur=0.2 + 0.015 * len(ln))
    if red:
        red_rule(sk, x, y + 36, w=70, dur=0.3, lw=2.8)
    _fit(sk, i0, T0, dur, stretch=False)
    return x


def tl_span(sk, key_a, key_b, text, t0=None, dur=1.0, y=TL_Y + 70):
    """a bracket under the axis spanning two markers, with a label ('about six hundred years')"""
    _t(sk, t0)
    T0 = sk.t
    i0 = len(sk.items)

    def xc(k):
        yr = TL_MARKS[k][0]
        return TL_X((yr[0] + yr[1]) / 2) if isinstance(yr, tuple) else TL_X(yr)

    xa, xb = xc(key_a), xc(key_b)
    sk.add(poly((xa, y - 18), (xa, y), (xb, y), (xb, y - 18)), w=1.6, a=0.9)
    sk.add(seg(((xa + xb) / 2, y), ((xa + xb) / 2, y + 16)), w=1.6, a=0.9)
    _text(sk, text, (xa + xb) / 2, y + 52, size=LBL_MIN, font='serif_i', dur=0.4)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(xa=xa, xb=xb, y=y)


def frieze_bands(sk, x0, x1, t0=None, dur=1.0, y_top=64, y_bot=1016, c=_KEYC):
    """two meander bands (above and below) along a long world strip; ink left to right"""
    _t(sk, t0)
    T0 = sk.t
    B = 5 * c

    def sweep(x):
        return (x - x0) / max(1, x1 - x0)

    for yy in (y_top, y_bot - B):
        _band(sk, x0, x1, yy, c, T0, dur, sweep)
    sk.t = T0 + dur


def _band(sk, x0, x1, ytop, c, T0, dur, sweep, w=1.9):
    B = 5 * c
    for off, ww in ((0.0, w * 0.95), (B, w * 0.8)):
        sk.items.append(('s', sk.wobble(seg((x0, ytop + off), (x1, ytop + off)), 0.25), ww, 1.0, sk.layer, T0,
                         dur * 0.95))
    sk.items.append(('s', sk.wobble(_key_run((x0, ytop), (1, 0), (0, 1), x1 - x0, c), 0.22), w, 1.0, sk.layer, T0,
                     dur * 0.95))


def timeline(sk, t0=0.0, dur=4.0, x_from=None, x_to=None, marks=('hymn',), bands=True, red_first=True):
    """The long timeline (world x 160..4380, axis at y=600; the camera travels along it). Inks the bands and the axis
    from x_from to x_to over dur, inking each named marker as the line reaches it.
    Returns {'x': {key: x}, 'y': TL_Y, 'x_of': TL_X, 'width': 4540}; reveal more later with tl_line / tl_mark /
    tl_span (e.g. tl_line(sk, x_hymn, x_ovid, t, 2); tl_mark(sk, 'ovid', t + 2); tl_span(sk, 'hymn', 'ovid',
    'about six hundred years'))."""
    T0 = _t(sk, t0)
    a = TL_X0 if x_from is None else x_from
    b = TL_X1 if x_to is None else x_to
    if bands:
        frieze_bands(sk, a - 160, b + 160, T0, dur)
    tl_line(sk, a, b, T0, dur * 0.8)
    xs = {}
    for k, key in enumerate(marks):
        yr = TL_MARKS[key][0]
        x = TL_X((yr[0] + yr[1]) / 2) if isinstance(yr, tuple) else TL_X(yr)
        f = (x - a) / max(1, b - a)
        xs[key] = tl_mark(sk, key, T0 + dur * 0.8 * max(0, min(1, f)) + 0.05, dur=min(1.4, dur * 0.35),
                          red=(red_first and k == 0))
    sk.t = T0 + dur
    return dict(x={k: (TL_X((v[0][0] + v[0][1]) / 2) if isinstance(v[0], tuple) else TL_X(v[0]))
                   for k, v in TL_MARKS.items()}, drawn=xs, y=TL_Y, x_of=TL_X, width=4540)


ATTIC_MONTHS = [('Hekatombaion', 'Jul–Aug'), ('Metageitnion', 'Aug–Sep'), ('Boedromion', 'Sep–Oct'),
                ('Pyanepsion', 'Oct–Nov'), ('Maimakterion', 'Nov–Dec'), ('Poseideon', 'Dec–Jan'),
                ('Gamelion', 'Jan–Feb'), ('Anthesterion', 'Feb–Mar'), ('Elaphebolion', 'Mar–Apr'),
                ('Mounichion', 'Apr–May'), ('Thargelion', 'May–Jun'), ('Skirophorion', 'Jun–Jul')]


def calendar_strip(sk, t0=0.0, dur=5.0, x0=200, y=540, cw=300, ch=230, marked=True, bands=True):
    """The twelve Attic months in a row of cells (world width ~ x0 + 12 cw + 200). Boedromion and Anthesterion are
    washed ochre and annotated (Greater / Lesser Mysteries).  Returns {'cells': {month: (x0, y0, x1, y1)},
    'mark_t': {month: t}}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    x1 = x0 + 12 * cw
    if bands:
        frieze_bands(sk, x0 - 200, x1 + 200, T0, dur * 0.5)
    yt, yb = y - ch / 2, y + ch / 2
    sk.at(T0)
    sk.items.append(('s', sk.wobble(seg((x0, yt), (x1, yt)), 0.3), 2.0, 1.0, sk.layer, T0, dur * 0.45))
    sk.items.append(('s', sk.wobble(seg((x0, yb), (x1, yb)), 0.3), 2.0, 1.0, sk.layer, T0, dur * 0.45))
    cells, mark_t = {}, {}
    msz = min(fit_size(m, 42, cw - 26, 'serif') for m, _ in ATTIC_MONTHS)     # one size for every month name
    for k, (m, eq) in enumerate(ATTIC_MONTHS):
        xa = x0 + k * cw
        tt = T0 + dur * 0.45 * k / 12
        sk.items.append(('s', sk.wobble(seg((xa, yt), (xa, yb)), 0.2), 1.8, 1.0, sk.layer, tt, 0.15))
        sk.at(tt + 0.05)
        # month names in title case at label size (spaced capitals that large would not fit a cell)
        _text(sk, m, xa + cw / 2, y - 24, size=msz, font='serif', dur=0.3)
        _text(sk, eq, xa + cw / 2, y + 36, size=SUB_MIN, font='serif_i', a=0.85, dur=0.2)
        cells[m] = (xa, yt, xa + cw, yb)
    sk.items.append(('s', sk.wobble(seg((x1, yt), (x1, yb)), 0.2), 1.8, 1.0, sk.layer, T0 + dur * 0.45, 0.15))
    _text(sk, 'the Athenian year', x0, yt - 48, size=LBL_MIN + 2, font='serif_i', anchor='lm', a=0.9, dur=0.3)
    red_rule(sk, x0 + 50, yt - 14, w=100, t0=T0 + dur * 0.1, dur=0.3, lw=2.8)
    if marked:
        for k, (m, note, sub) in enumerate((('Boedromion', 'Greater Mysteries', 'early autumn'),
                                            ('Anthesterion', 'Lesser Mysteries', 'late winter'))):
            xa, ya, xb, yb_ = cells[m]
            tt = T0 + dur * (0.6 + 0.2 * k)
            mark_t[m] = tt
            sk.at(tt)
            sk.wash(_rect(xa + 4, ya + 4, xb - 4, yb_ - 4), OCHRE, a=0.5, dur=0.6)
            sk.add(_close(_rect(xa + 10, ya + 10, xb - 10, yb_ - 10)), w=1.4, a=0.9)
            sk.add(seg(((xa + xb) / 2, yb_ + 8), ((xa + xb) / 2, yb_ + 50)), w=1.4)
            _text(sk, note, (xa + xb) / 2, yb_ + 86, size=42, font='serif', dur=0.4)
            _text(sk, sub, (xa + xb) / 2, yb_ + 134, size=SUB_MIN, font='serif_i', a=0.85, dur=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(cells=cells, mark_t=mark_t, width=x1 + 200)


# =================================================================== the year wheel
def _wedge(cx, cy, r, a0, a1, n=40):
    A = np.radians(np.linspace(a0, a1, n))
    return np.vstack([[(cx, cy)], np.stack([cx + r * np.cos(A), cy + r * np.sin(A)], 1)])


def wheel_geom(cx, cy, r, mode='thirds', ang=0.0):
    """geometry of the year wheel. Angles in degrees, screen (0 = east, +90 = south). The 'below' part is centred at
    the bottom (south).  mode: 'thirds' (one third below) | 'halves'.  ang turns the whole wheel.
    Returns {'below': poly, 'above': poly, 'ticks': [(p_in, p_out)], 'div': [line], 'a_below': (a0, a1)}."""
    frac = 1 / 3 if mode == 'thirds' else 0.5
    half = 180 * frac
    a0, a1 = 90 - half + ang, 90 + half + ang
    below = _wedge(cx, cy, r, a0, a1)
    above = _wedge(cx, cy, r, a1, a0 + 360)
    ticks = []
    for k in range(12):
        a = math.radians(ang + 90 + 15 + 30 * k)       # month boundaries offset half a month from the axis
        ticks.append(((cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a)),
                      (cx + r * 1.06 * math.cos(a), cy + r * 1.06 * math.sin(a))))
    div = []
    for a in (a0, a1):
        ra = math.radians(a)
        div.append(seg((cx, cy), (cx + r * math.cos(ra), cy + r * math.sin(ra))))
    return dict(below=below, above=above, ticks=ticks, div=div, a_below=(a0, a1))


def wheel_items(cx, cy, r, mode='thirds', ang=0.0, L=10, a=1.0, wash=1.0):
    """the year wheel as dynamic items at rotation ang (degrees) - for S.dyn when the wheel turns"""
    g = wheel_geom(cx, cy, r, mode, ang)
    out = [('w', g['below'], UMBERW, 0.62 * wash * a, L), ('w', g['above'], OCHRE, 0.45 * wash * a, L),
           ('s', ell(cx, cy, r, r, 0, 4), 3.2, a, L), ('s', ell(cx, cy, r * 1.06, r * 1.06, 0, 4), 1.2, 0.7 * a, L)]
    for P in g['div']:
        out.append(('s', P, 2.2, a, L))
    for p, q in g['ticks']:
        out.append(('s', seg(p, q), 1.8, a, L))
    out.append(('k', ellpoly(cx, cy, 6, 6, 12), a, L))
    return out


def versions_wheel(sk, mode='thirds', t0=0.0, dur=4.0, cx=960, cy=520, r=290, card=True, labels=True, caption_=None,
                   ref=None, seeds=0, flowers=False, ghost_half=False, wash=True, static=True):
    """The year wheel on a card. mode 'thirds': one third (umber, below) / two thirds (ochre, above);
    'halves': six and six.  seeds: n red seeds set against month ticks of the dark part (e.g. 6 for 'six seeds = six
    months').  flowers: small flowers at spring.  ghost_half: a faint half-line drawn and struck through.
    caption_: a line under the wheel; ref: a small reference lower right.
    Returns {'below': poly, 'above': poly, 'centre': (cx, cy), 'r': r, 'wash_t': t}. For a turning wheel draw the
    ink here with wash=False and add wheel_items(...) to S.dyn."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if card:
        meander_border(sk, CARD_RECT, T0, dur * 0.3)
    g = wheel_geom(cx, cy, r, mode)
    sk.at(T0 + dur * 0.1)
    if static:
        sk.add(ell(cx, cy, r, r, -90, 4), w=3.2, dur=dur * 0.2, wob=0.4)
        sk.add(ell(cx, cy, r * 1.06, r * 1.06, -90, 4), w=1.2, a=0.7, dur=dur * 0.15, wob=0.3)
        for p, q in g['ticks']:
            sk.add(seg(p, q), w=1.8, dur=0.06)
        sk.inkfill(ellpoly(cx, cy, 6, 6, 12), dur=0.2)
        for P in g['div']:
            sk.add(P, w=2.2, dur=0.2)
    else:
        wash = False
    wt = T0 + dur * 0.45
    if wash:
        sk.at(wt)
        sk.wash(g['below'], UMBERW, a=0.62, dur=0.8)
        sk.wash(g['above'], OCHRE, a=0.45, dur=0.8, delay=0.3)
    if ghost_half:
        sk.at(T0 + dur * 0.6)
        _dashed_rect(sk, (cx - r + 4, cy, cx + r - 4, cy), dash=12, gap=8, dur=0.4, w=1.6, a=0.45)
        for sx in (-0.55, 0.55):
            sk.add(seg((cx + sx * r - 22, cy + 26), (cx + sx * r + 22, cy - 26)), w=2.4, a=0.95, dur=0.15)
    if seeds:
        sk.at(T0 + dur * 0.62)
        a0, a1 = g['a_below']
        for k in range(seeds):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / seeds)
            px, py = cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)
            _aril(sk, px, py, 0.55, np.random.default_rng(k + 3), ang=a + math.pi / 2)
            sk.t += 0.12
    if flowers:
        sk.at(T0 + dur * 0.65)
        for k, ad in enumerate((-160, -140, -120)):      # spring: up and to the left of the wheel's top
            a = math.radians(ad)
            _flower(sk, cx + r * 1.17 * math.cos(a), cy + r * 1.17 * math.sin(a), 1.0, k)
    if labels:
        sk.at(T0 + dur * 0.7)
        if mode == 'thirds':
            _text(sk, 'one third below', cx, cy + r + 66, size=42, font='serif_i', dur=0.4)
            _text(sk, 'two thirds above', cx, cy - r - 56, size=42, font='serif_i', dur=0.4)
        else:
            _text(sk, 'six months below', cx, cy + r + 66, size=42, font='serif_i', dur=0.4)
            _text(sk, 'six months above', cx, cy - r - 56, size=42, font='serif_i', dur=0.4)
    if card:
        red_rule(sk, cx, cy + r + 110 if not caption_ else cy + r + 162, w=90, t0=T0 + dur * 0.8, dur=0.3)
    if caption_:
        sk.at(T0 + dur * 0.82)
        _text(sk, caption_, cx, cy + r + 118, size=fit_size(caption_, 44, 1500), font='serif', dur=0.4)
    if ref:
        _text(sk, ref, CARD_RECT[2] - 70, CARD_RECT[3] - 92, size=SUB_MIN, font='serif_i', anchor='rm', a=0.85, dur=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(below=g['below'], above=g['above'], centre=(cx, cy), r=r, wash_t=wt)


def _flower(sk, x, y, s=1.0, seed=0):
    """a small five-petalled flower (ink, cream)"""
    rng = np.random.default_rng(seed + 9)
    sk.add(quad((x, y + 26 * s), (x - 4 * s, y + 12 * s), (x, y + 4 * s)), w=1.4, a=0.9)
    for k in range(5):
        a = math.radians(72 * k + rng.uniform(-10, 10) - 90)
        px, py = x + 8 * s * math.cos(a), y + 8 * s * math.sin(a)
        P = ellpoly(px, py, 6 * s, 4 * s, 12)
        P = rot(P, (px, py), a)
        sk.add(_close(P), w=1.1, a=0.9, wob=0.1)
    sk.inkfill(ellpoly(x, y, 2.5 * s, 2.5 * s, 8), dur=0.2)


# =================================================================== versions table
TABLE_ROWS = [('Hymn to Demeter', 'c. 650\u2013550 BCE', 1, 'a third of the year'),
              ('Ovid, Metamorphoses', 'Book 5', 7, 'half'),
              ('Ovid, Fasti', 'Book 4', 3, 'half'),
              ('“six seeds”', 'no ancient source; Hawthorne, 1853', 6, 'half')]


def versions_table(sk, t0=0.0, dur=5.0, rows_revealed=4, card=True, blank_last=True):
    """The comparison table: SOURCE | SEEDS | BELOW. Seeds are counted out as little red arils.  The last row's source
    cell is a dotted, empty frame ('no ancient source').  rows_revealed: how many rows this call inks (1-4).
    Returns {'rows': [(y_top, y_bot)], 'cols': [x...], 'blank': cell rect, 'row_t': [t...]}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if card:
        meander_border(sk, CARD_RECT, T0, dur * 0.2)
    cols = [170, 820, 1300, 1750]
    ht, rh = 280, 160
    sk.at(T0 + dur * 0.08)
    for x, txt in zip((cols[0] + 20, cols[1] + 20, cols[2] + 20), ('Source', 'Seeds', 'Time below')):
        label(sk, txt, x, ht - 30, size=LBL_MIN, anchor='lm', a=0.85, dur=0.2)
    sk.add(seg((cols[0], ht), (cols[3], ht)), w=2.2, dur=0.4)
    red_rule(sk, cols[0] + 45, ht + 8, w=90, dur=0.25, lw=2.8)
    rows, row_t, blank = [], [], None
    n = max(1, min(4, rows_revealed))
    per = dur * 0.8 / n
    for k in range(n):
        src, sub, ns, below = TABLE_ROWS[k]
        ya, yb = ht + k * rh, ht + (k + 1) * rh
        ym = (ya + yb) / 2
        tt = T0 + dur * 0.15 + per * k
        row_t.append(tt)
        sk.at(tt)
        last = (k == 3)
        if last and blank_last:
            blank = (cols[0] + 10, ya + 16, cols[1] - 20, yb - 16)
            _dashed_rect(sk, blank, dur=per * 0.2)
            _text(sk, src, cols[0] + 30, ym - 14, size=42, font='serif_i', anchor='lm', dur=per * 0.15)
            _text(sk, sub, cols[0] + 32, ym + 34, size=SUB_MIN + 2, font='serif_i', anchor='lm', a=0.8, dur=per * 0.12)
        else:
            _text(sk, src, cols[0] + 20, ym - 14, size=42, font='serif', anchor='lm', dur=per * 0.2)
            _text(sk, sub, cols[0] + 22, ym + 34, size=SUB_MIN + 2, font='serif_i', anchor='lm', a=0.8, dur=per * 0.1)
        # seeds counted out
        rng = np.random.default_rng(40 + k)
        sp = 50
        for j in range(ns):
            _aril(sk, cols[1] + 46 + j * sp, ym, 0.62, rng, ang=rng.uniform(-0.3, 0.3))
            sk.t += per * 0.25 / max(1, ns)
        _text(sk, str(ns), cols[2] - 24, ym + 2, size=LBL_MIN + 2, font='serif_i', anchor='rm', a=0.75, dur=0.15)
        _text(sk, below, cols[2] + 20, ym, size=42, font='serif_i', anchor='lm', dur=per * 0.15)
        sk.add(seg((cols[0], yb), (cols[3], yb)), w=1.2, a=0.6, dur=per * 0.15)
        rows.append((ya, yb))
    for x in cols[1:3]:
        sk.items.append(('s', sk.wobble(seg((x, ht - 50), (x, ht + n * rh)), 0.2), 1.2, 0.6, sk.layer,
                         T0 + dur * 0.1, dur * 0.15))
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(rows=rows, cols=cols, blank=blank, row_t=row_t)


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


# =================================================================== opening title and end card
def opening_title(sk, t0=0.0, x=96, y=950, dur=2.0, lift=0.0):
    """the small lower-left title of shot 004: 'Persephone and Hades / the oldest version'"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if lift > 0:
        sk.glow(_rect(x - 40, y - 60, x + 470, y + 70), a=lift, dur=0.8)
    _text(sk, 'Persephone and Hades', x, y, size=44, font='serif_i', anchor='lm', dur=1.0)
    _text(sk, 'the oldest version', x + 2, y + 48, size=SUB_MIN, font='serif_i', anchor='lm', a=0.88, dur=0.7)
    _fit(sk, i0, T0, dur)
    return dict(x=x, y=y)


def end_card(sk, t0=0.0, dur=3.0, rect=(1080, 120, 1830, 560), lift=0.0, layer=90):
    """the end card panel on the right, over the last picture: meander border, 'Myths in Ink', the line, a red rule,
    and the sources note in small capitals.  The lower right (below the panel) is left clear for YouTube's end-screen
    video element.  lift (0..1): lights the panel on a night picture.  Returns {'panel': rect, 'clear': rect}."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    L0 = sk.layer
    sk.on(layer)
    x0, y0, x1, y1 = rect
    sk.occ(_rect(x0, y0, x1, y1), dur=0.4)
    if lift > 0:
        sk.glow(_rect(x0 + 20, y0 + 20, x1 - 20, y1 - 20), a=lift, dur=0.6)
    meander_border(sk, rect, T0, dur * 0.45, c=4.4)
    cx = (x0 + x1) / 2
    sk.at(T0 + dur * 0.3)
    _text(sk, 'Myths in Ink', cx, y0 + 160, size=86, font='serif', dur=dur * 0.3)
    red_rule(sk, cx, y0 + 228, w=100, dur=0.3)
    _text(sk, 'the old stories, told whole', cx, y0 + 288, size=42, font='serif_i', dur=dur * 0.2)
    _text(sk, 'Sources and line numbers', cx, y1 - 106, size=SUB_MIN, font='serif_i', a=0.85, dur=dur * 0.08)
    _text(sk, 'are in the description.', cx, y1 - 66, size=SUB_MIN, font='serif_i', a=0.85, dur=dur * 0.08)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(panel=rect, clear=(1080, 600, 1840, 1030))

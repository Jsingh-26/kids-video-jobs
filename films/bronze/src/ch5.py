"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 5 "Suspect Three, the Sky", voice parts p64-p80.
Ground: pale straw. Every time comes from TM (ps / w); cuts fall on sentence ends or on the voice's long pauses
(>= 0.5 s: p64 'ships, | in Breasted's', p64 'age, | living' is not used; p79 'spears, | can look').

Shots
  card  FILE 5 (board.file_shot)
  6401 p64  the straw map inks; MERNEPTAH by the Nile; on 'sent grain in ships' the grain route runs from the Nile
            to Ura on the Hittite coast and small grain ships sail it north
  6402 p64  ('in Breasted's') the quote card: "to keep alive that land of Kheta" lettered word by word with the voice;
            Kheta ringed; the gloss 'Kheta = Hatti, the Hittite land' on 'which is Hatti'
  6403 p64  ('one of the two') a heavy grain ship riding low sails north past a headland; HATTI and EGYPT, the two
            great powers, named in the sky; 'living on grain from Egypt'
  6501 p65  Ugarit harbour, the city on its mound: 'From Ugarit there is more'; a letter found in the city
  6502 p65  ('a Hittite king') a clay letter at Ugarit and its retelling (our paraphrase) line by line; tag J tied on;
            on 'life and death' the camera pushes onto the last line, underlined in the accent
  6601 p66  a merchant's court at Ugarit: a scribe writes at a robed figure's word; the king's letter to Egypt retold
            on a slip as he speaks (our paraphrase)
  6602 p66  ('A world of rich') a storeroom of tall jars, all of them empty; the camera tilts down into one
  6701 p67  the laboratory: a window on a hot white sky ('was the sky to blame?'), then down to the bench and its
            empty core tray ('laboratory')
  6702 p67  ('and to lakes') a lagoon in section: pollen drifts down, layer after layer of mud settles, year after year
  6801 p68  Exhibit K: the core stands on the bench, striped; tag K tied on; the camera tracks up it
  6802 p68  ('on the Syrian') the map: Cyprus, the Syrian coast and the Sea of Galilee ringed as named; at each a
            small tree gives way to scrub; 'drier from around 1200 BCE'
  6803 p68  ('in a dry spell') close on the core: tree signs below, scrub signs above; the dry band bracketed
  6901 p69  the band smudges (slow and blurry: centuries); 'wood is sharper': a juniper slice slides in, crisp
  6902 p69  ('A tree lays') the slice grows ring by ring, slowly turning; 1 ring = 1 year; a wide ring 'wet', a
            hairline 'dry'
  7001 p70  the map close on Anatolia: GORDION ringed, a juniper timber inset beside it, its rings
  7002 p70  ('In twenty') a 2023 journal page: ring widths year by year draw across a chart
  7101 p71  macro on the slice: three hairline rings picked out in verdigris; about 1198 to 1196 BCE; give or take three
            years; three dry years in a row
  7102 p71  ('Three bad years') a field on the plateau withers in three quick seasons, YEAR 1 2 3; the Hittite doorstep
  7201 p72  the board: the question card by Hattusa, ringed on 'who empties a capital before it burns?'
  7202 p72  ('Perhaps a royal') the gate of Hattusa: a court of robed figures beside grain jars that are empty
  7301 p73  ox-carts loaded with chests and baskets of tablets roll out of the gate and down the road
  7302 p73  ('The fire came later') the empty city at dusk; small fires catch along the wall; far off, figures come
            down out of the northern hills
  7401 p74  the board: 'not conquered' slips struck through; 'evacuated?' written under the question
  7402 p74  ('That is the strongest') the thick ochre thread runs from the grain card to Hattusa; the DEFENCE sheet
            is unpinned and lifted off the board (it gets its turn)
  7501 p75  a journal page: 'the drought COINCIDES with the collapse', a gap, then 'CAUSED' struck through
  7502 p75  ('And Gordion') the map: a measuring line from Gordion to Hattusa, about 200 km
  7601 p76  barley at sites in Syria, drawn healthy, swaying; a lab tag on one ear: no clear water stress
  7602 p76  ('And droughts') a long timeline: earlier dry spells pass with the world still standing
  7701 p77  the Nile in flood: a green band between dry hills; a farmer walks the bank
  7702 p77  ('So drought') the board: under the grain card a slip 'a pressure', then 'not a verdict'
  7801 p78  the board: the earth threads wind back onto their card; a bead runs along the thick thread to Hattusa; a
            thinner ochre thread runs to Ugarit
  7802 p78  ('And then') the first card-to-card thread: from the dry ear of grain to the bird-headed prow
  7901 p79  a dry valley road: families on the move, ox-carts and walkers, spears carried upright
  7902 p79  ('can look') the reverse view from a town wall: the same column far off in its dust looks like an army
  8001 p80  the board in FILE 5's end state; the camera travels to the last card, the knot of cargo lines
  8002 p80  ('lying in the hold') the wreck cutaway: push in on the hold; the tin ingots ringed; the ground turns clay

End state (FILE 6 assumes it): umber threads wound back on card 2 (spool), ochre threads card 3 -> Hattusa (w 12),
card 3 -> Ugarit (w 7), card 3 -> card 1 (sag 30); tags F and I only; no DEFENCE sheet, no question card.

Helpers (ch5_*): ch5_txt (timed lettering), ch5_cam (float camera keys), ch5_bcam (board camera, clamped),
ch5_straw / ch5_mapground (grounds), ch5_board (the straw board), ch5_stalk / ch5_field_items (grain stalks that
sway and wither), ch5_tree_icon / ch5_scrub_icon, ch5_ship_glyph (a small grain ship on a map), ch5_page (a journal
page), ch5_hills, ch5_tagnote (a paper label tied on with twine). From ch4: ch4_wind, ch4_spool, ch4_spool_prims,
ch4_defence. From ch2: ch2_question (the question card).
"""
import math
import numpy as np
import ink2
from ink2 import seg, arc, ell, ellpoly, poly, quad, bez, smooth, rot
import myth
from myth import Shot, env, ss
import board as B
import cards as K
import sets_ba as SB
import props_ba as PB
import cast_ba as CB
import ch2
import ch4
from ch4 import ch4_wind, ch4_spool, ch4_spool_prims, ch4_defence
from pal import OCHRE, TERRA, STONE, UMBERW, LINEN, SAGE, WOOD, DARK, SKYW, GOLDW, DUSK

ink2.RED = np.array(B.VERDIGRIS, np.float32)

ALL = B.SCENES + ('egypt',)
INK = (43, 29, 20)
VERD = (62, 138, 120)
STRAWW = (222, 200, 140)
GREENW = (132, 150, 92)
DRYW = (214, 184, 112)
SEAW = (150, 164, 160)
PAPERW = (250, 244, 230)
CLAYW = (190, 128, 92)
GORDION = (31.99, 39.65)
HATTUSA = (34.62, 40.02)
SITES = [('Cyprus', (33.61, 34.88), (-24, 44, 'rm')), ('Syrian coast', (35.90, 35.37), (30, 0, 'lm')),
         ('Sea of Galilee', (35.59, 32.82), (30, 0, 'lm'))]


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


# ------------------------------------------------------------------ lettering and cameras
def ch5_txt(sk, txt, x, y, t, size=40, font='serif', anchor='mm', a=1.0, red=False, dur=None, L=None, track=0,
            halo=False):
    """lettering at shot time t (small lettering appears fast and whole); optional paper halo behind it"""
    L0 = sk.layer
    if L is not None:
        sk.on(L)
    sk.at(t)
    if halo:
        K._halo(sk, txt, x, y, size, font, anchor, track)
    if dur is None:
        dur = 0.2 if size < 52 else max(0.3, min(0.8, 0.03 * len(txt)))
    K._text(sk, txt, x, y, size=size, font=font, anchor=anchor, a=a, red=red, dur=dur, track=track)
    sk.items[-1] = sk.items[-1][:-2] + (t, dur)
    sk.on(L0)


def ch5_cam(keys):
    """eased camera keys [(t, (z, cx, cy))] -> cam(u) returning plain floats"""
    def c(u):
        z, x, y = env(u, keys)
        return (float(z), float(x), float(y))
    return c


def ch5_bcam(keys):
    """a board camera: eased keys, kept inside the cork, plain floats"""
    def c(u):
        z, x, y = B._clamp(*env(u, keys))
        return (float(z), float(x), float(y))
    return c


# ------------------------------------------------------------------ grounds
def ch5_straw(sk, strength=0.6):
    SB.set_ground(sk, 'straw', pre=True, strength=strength, x0=-300, width=2520)


def ch5_mapground(sk):
    """pale straw round a clean sheet of map paper (the paper_map's box), lightly straw-tinted"""
    ch5_straw(sk, 0.55)
    sk.on(0.6)
    sk.at(-1)
    box = _rect(100, 92, 1820, 988)
    sk.wash(box + (8, 12), (70, 52, 40), a=0.3, dur=0.0)
    sk.on(0.7)
    sk.occ(box, dur=0.0)
    sk.wash(box, STRAWW, a=0.16, dur=0.0)
    sk.add(_closed(box), w=1.4, a=0.5, dur=0.0)


# ------------------------------------------------------------------ the board in this file
def ch5_board(sk, earth=True, defence=True, question=True, hattusa=False, ugarit=False, prow=False, answer=False):
    """the straw board as FILE 4 left it (all pre): map, pins, four cards, tags F and I, the ships spool on card 1,
    the dotted earth threads to Mycenae and Tiryns (earth=True), the DEFENCE sheet, the question card; and FILE 5's
    own ochre threads already strung as asked"""
    an = B.board(sk, 0, 3, pre=True, ground='straw', pins=ALL, cards=(1, 2, 3, 4))
    B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
    B.tag(sk, 'I', 452, 548, pre=True, ang=-0.12)
    ch4_spool(sk, 1)
    if earth:
        B.thread(sk, 'c2', 'mycenae', 0, 1, 2, style='dotted', pre=True)
        B.thread(sk, 'c2', 'tiryns', 0, 1, 2, style='dotted', pre=True)
    if defence:
        ch4_defence(sk, -1.0, pre=True, lines=3)
    if question:
        ch2.ch2_question(sk, 0, pre=True)
        if answer:
            ch5_answer(sk, -1.0, pre=True)
    if hattusa:
        B.thread(sk, 'c3', 'hattusa', 0, 1, 3, pre=True, w=12.0)
    if ugarit:
        B.thread(sk, 'c3', 'ugarit', 0, 1, 3, pre=True, w=7.0)
    if prow:
        B.thread(sk, 'c3', 'c1.tr', 0, 1, 3, pre=True, w=9.0, sag=30.0)
    return an


ANS_RECT = (850, 500, 1290, 600)


def ch5_answer(sk, t, pre=False, t_strike=None, t_evac=None):
    """the answer under the question card: 'not conquered' struck through, then 'evacuated?'"""
    m0 = B._mark(sk)
    T = -1.0 if pre else t
    ch2.ch2_paper(sk, ANS_RECT, T, L=14.0, seed=17)
    B._pin_sprite(sk, ANS_RECT[0] + 22, ANS_RECT[1] + 18, T + 0.1, s=0.8, L=68.0)
    cx = (ANS_RECT[0] + ANS_RECT[2]) / 2
    ts = T + 0.3 if t_strike is None or pre else t_strike
    te = T + 0.6 if t_evac is None or pre else t_evac
    ch2.ch2_hand(sk, 'conquered?', cx - 90, ANS_RECT[1] + 54, T + 0.2, size=38, a=0.9, L=14.5)
    L0 = sk.layer
    sk.on(14.6)
    sk.at(ts)
    sk.add(seg((cx - 184, ANS_RECT[1] + 56), (cx + 2, ANS_RECT[1] + 50)), w=4.0, a=0.95, wob=0.3, dur=0.25)
    sk.on(L0)
    ch2.ch2_hand(sk, 'evacuated?', cx + 106, ANS_RECT[1] + 56, te, size=40, a=0.95, L=14.5, red=True)
    if pre:
        B._make_pre(sk, m0)
    return m0


# ------------------------------------------------------------------ grain stalks and fields
def ch5_stalk(x, y, h, lean, droop, dry, L, a=1.0, ear=True, sc=1.0):
    """one stalk of barley/wheat as dynamic items: a curved stem from (x, y) up h px, leaning `lean` (radians, +
    right), the ear drooping by `droop` (0 upright .. 1 hanging); dry 0 green .. 1 straw-dry (thinner, paler)"""
    out = []
    top = np.array([x + math.sin(lean) * h, y - math.cos(lean) * h])
    mid = np.array([x + math.sin(lean) * h * 0.45, y - math.cos(lean) * h * 0.55])
    stem = quad((x, y), mid, top, 12)
    col = tuple(int(g + (d - g) * dry) for g, d in zip(GREENW, DRYW))
    out.append(('s', stem, 2.2 * sc, 0.85 * a, L))
    # two leaves
    for k, sgn in ((0.3, 1), (0.5, -1)):
        p = stem[int(k * 11)]
        lf = quad(p, p + (sgn * 26 * sc, -14 * sc + 20 * dry * sc), p + (sgn * (48 - 14 * dry) * sc, (2 + 30 * dry) * sc), 8)
        out.append(('s', lf, 1.3 * sc, 0.6 * a, L))
    if ear:
        ang = -math.pi / 2 + lean + droop * 1.9 * (1 if lean >= 0 else -1) * 0.75 + droop * 0.6
        d = np.array([math.cos(ang), math.sin(ang)])
        n_ = np.array([-d[1], d[0]])
        ln_ = 58 * sc * (1 - 0.15 * dry)
        pts = [top + d * ln_ * i / 6 for i in range(7)]
        P = np.vstack([pts[0] + n_ * 3 * sc] + [p + n_ * 8 * sc * math.sin(math.pi * (i + 0.6) / 7) for i, p in enumerate(pts)]
                      + [p - n_ * 8 * sc * math.sin(math.pi * (i + 0.6) / 7) for i, p in list(enumerate(pts))[::-1]])
        out.append(('w', P, col, (0.6 - 0.15 * dry) * a, L + 0.01))
        out.append(('s', np.vstack([P, P[:1]]), 1.5 * sc, 0.85 * a, L + 0.02))
        for i in range(1, 6):
            p = pts[i]
            out.append(('s', np.array([p, p + d * 6 * sc + n_ * 7 * sc]), 1.0 * sc, 0.6 * a, L + 0.02))
            out.append(('s', np.array([p, p + d * 6 * sc - n_ * 7 * sc]), 1.0 * sc, 0.6 * a, L + 0.02))
        # awns
        tip = pts[-1]
        for k in (-1, 0, 1):
            a2 = ang + 0.18 * k
            out.append(('s', np.array([tip, tip + np.array([math.cos(a2), math.sin(a2)]) * 30 * sc]), 0.9 * sc, 0.55 * a, L + 0.02))
    return out


def ch5_field(seed, x0, x1, y0, y1, n):
    """stalk positions for a field band (sorted back to front)"""
    rng = np.random.default_rng(seed)
    pts = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 6.28), rng.uniform(0.85, 1.15)) for _ in range(n)]
    pts.sort(key=lambda p: p[1])
    return pts


def ch5_field_items(u, pts, y0, y1, dry, droop, wind=1.0, L=30, h0=110, h1=260, a=1.0, sway=0.05):
    out = []
    for i, (x, y, ph, k) in enumerate(pts):
        f = (y - y0) / max(1.0, y1 - y0)
        sc = 0.45 + 0.75 * f
        h = (h0 + (h1 - h0) * f) * k * (1 - 0.12 * dry)
        lean = sway * wind * math.sin(u * 1.6 + ph + x * 0.004) + 0.05 * math.sin(ph * 3)
        out += ch5_stalk(x, y, h, lean, droop, dry, L + f * 2, a=a, sc=sc)
    return out


# ------------------------------------------------------------------ small icons
def ch5_tree_icon(x, y, s, L, a=1.0):
    """a small tree sign (trunk and a round crown) standing on (x, y)"""
    C = ellpoly(x, y - 30 * s, 17 * s, 19 * s, 18)
    return [('w', C, GREENW, 0.55 * a, L), ('s', _closed(C), 1.8 * s ** 0.5, 0.9 * a, L + 0.01),
            ('s', seg((x, y), (x, y - 14 * s), 3), 2.2 * s ** 0.5, 0.9 * a, L + 0.01)]


def ch5_scrub_icon(x, y, s, L, a=1.0):
    """a small dry-country plant sign: a low tuft of grass blades"""
    out = []
    for k in range(-3, 4):
        P = quad((x + 2 * k * s, y), (x + 5 * k * s, y - 14 * s), (x + 9 * k * s, y - (22 - 2 * abs(k)) * s), 6)
        out.append(('s', P, 1.6 * s ** 0.5, 0.9 * a, L + 0.01))
    out.append(('w', ellpoly(x, y - 8 * s, 16 * s, 8 * s, 12), DRYW, 0.55 * a, L))
    return out


def ch5_ship_glyph(x, y, s, L, a=1.0, sacks=True):
    """a small grain ship for a map: crescent hull, mast and a square sail, sacks on deck"""
    hull = np.vstack([quad((x - 26 * s, y - 8 * s), (x, y + 10 * s), (x + 26 * s, y - 8 * s), 10),
                      [(x + 18 * s, y - 4 * s), (x - 18 * s, y - 4 * s)]])
    sail = _rect(x - 13 * s, y - 40 * s, x + 13 * s, y - 16 * s)
    out = [('f', hull, a, L), ('w', hull, (150, 110, 74), 0.7 * a, L), ('s', _closed(hull), 1.8 * s ** 0.5, 0.95 * a, L + 0.01),
           ('f', sail, a, L), ('w', sail, LINEN, 0.6 * a, L), ('s', _closed(sail), 1.4 * s ** 0.5, 0.9 * a, L + 0.01),
           ('s', seg((x, y - 4 * s), (x, y - 44 * s), 3), 1.6 * s ** 0.5, 0.95 * a, L + 0.01)]
    if sacks:
        for k in (-10, 0, 10):
            Sk = ellpoly(x + k * s, y - 8 * s, 5 * s, 4 * s, 8)
            out.append(('w', Sk, STRAWW, 0.9 * a, L + 0.02))
            out.append(('s', _closed(Sk), 1.0, 0.8 * a, L + 0.02))
    return out


def ch5_path_at(P, k):
    """the point and tangent at fraction k along a polyline"""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s = min(max(k, 0.0), 1.0) * d[-1]
    x = np.interp(s, d, P[:, 0])
    y = np.interp(s, d, P[:, 1])
    return float(x), float(y)


def ch5_page(sk, rect, t, ang=-0.02, L=5, lines=True, line_from=None, seed=5):
    """a journal page lying on the ground (shadow, paper, faint ruled text lines); returns its rotation function"""
    x0, y0, x1, y1 = rect
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    page = rot(_rect(x0, y0, x1, y1), c, ang)
    sk.on(L - 0.5)
    sk.at(t)
    sk.wash(page + (10, 14), (70, 52, 40), a=0.3, dur=0.3)
    sk.on(L)
    sk.occ(page, dur=0.25)
    sk.wash(page, PAPERW, a=0.4, dur=0.25)
    sk.add(_closed(page), w=1.6, a=0.75, wob=0.3, dur=0.3)
    if lines:
        rng = np.random.default_rng(seed)
        for yy in np.arange(line_from or (y0 + 80), y1 - 50, 32):
            ln_ = seg((x0 + 60, yy), (x1 - 60 - rng.uniform(0, 160), yy))
            sk.items.append(('s', sk.wobble(rot(ln_, c, ang), 0.3), 1.1, 0.25, L + 0.5, t + 0.3, 0.2))
    return page


def ch5_hills(sk, L=0, y=560, col=(196, 176, 128), a=0.3, seed=3, x0=-300, x1=2220, amp=60):
    """a far ridge line with a soft wash under it (already drawn)"""
    xs = np.linspace(x0, x1, 90)
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6, 3)
    yy = y - amp * (0.6 * np.sin(xs / 310 + ph[0]) + 0.3 * np.sin(xs / 130 + ph[1]) + 0.1 * np.sin(xs / 47 + ph[2]))
    M = np.stack([xs, yy], 1)
    sk.on(L)
    sk.at(-1)
    sk.wash(np.vstack([M, [(x1, 1300), (x0, 1300)]]), col, a=a, dur=0.0)
    sk.add(M, w=1.8, a=0.55, dur=0.0)
    return M


def ch5_tagnote(sk, lines, x, y, tie, t, w=None, size=34, L=12, ang=0.04):
    """a paper label tied on with twine: lines of italic lettering on a small card hanging at (x, y) (its top
    centre), the twine running from the tie point; drawn from t"""
    w = w or max(K.tw(l, size, 'serif_i') for l in lines) + 44
    h = 26 + len(lines) * size * 1.15
    P = rot(_rect(x - w / 2, y, x + w / 2, y + h), (x, y), ang)
    sk.on(L)
    sk.at(t)
    sk.add(quad(tie, ((tie[0] + x) / 2, (tie[1] + y) / 2 + 14), (x, y + 8)), w=2.0, a=0.85, wob=0.2, dur=0.25)
    sk.on(L + 0.1)
    sk.at(t + 0.2)
    sk.wash(P + (5, 7), (70, 52, 40), a=0.25, dur=0.2)
    sk.on(L + 0.2)
    sk.occ(P, dur=0.15)
    sk.wash(P, (236, 214, 166), a=0.6, dur=0.2)
    sk.add(_closed(P), w=1.6, a=0.85, wob=0.2, dur=0.2)
    sk.add(ell(x, y + 12, 5, 5, 0, 0), w=1.4, a=0.8, dur=0.1)
    for i, l in enumerate(lines):
        ch5_txt(sk, l, x, y + 24 + size * 0.62 + i * size * 1.15, t + 0.4 + 0.15 * i, size=size, font='serif_i', L=L + 0.3)
    return P


def ch5_words(TM, k, phrase):
    """[(word, film time)] for the words of `phrase` in part k"""
    i0, i1 = TM._seek(k, phrase)
    return [(TM.W[i][0], TM.v(TM.W[i][1])) for i in range(i0, i1 + 1)]


def ch5_sea(sk, y, L=1, a=0.55, x0=-300, x1=2220):
    """a calm sea from y down (already drawn)"""
    sk.on(L)
    sk.at(-1)
    sk.wash(_rect(x0, y, x1, 1300), SEAW, a=0.42, dur=0.0)
    sk.add(seg((x0, y), (x1, y), 40), w=1.8, a=0.7, wob=0.4, dur=0.0)
    rng = np.random.default_rng(7)
    for k in range(60):
        yy = y + 20 + (k / 60) ** 1.4 * 480
        xx = rng.uniform(x0, x1)
        ll = 30 + 90 * (yy - y) / 480
        sk.add(seg((xx, yy), (xx + ll, yy), 3), w=1.0 + 0.8 * (yy - y) / 480, a=0.35, wob=0.3, dur=0.0)


def ch5_crown(x, y, s, L, a=1.0):
    """a small ink crown glyph (a great power)"""
    P = np.array([(x - 22 * s, y), (x - 24 * s, y - 22 * s), (x - 11 * s, y - 10 * s), (x, y - 28 * s), (x + 11 * s, y - 10 * s),
                  (x + 24 * s, y - 22 * s), (x + 22 * s, y)])
    return [('w', P, GOLDW, 0.6 * a, L), ('s', _closed(P), 2.0 * s ** 0.5, 0.95 * a, L + 0.01)]


def shots(TM):
    S_ = []
    BS = B.BoardShot

    def T(k, ph):
        return TM.w(k, ph) - 0.25

    S_.append(B.file_shot(TM.card_start(64), 5))

    # 6401 ---------------------------------------------------------------- Merneptah's grain ships on the map
    t6402 = T(64, "in Breasted's")

    def d6401(S):
        sk = S.sk
        sk.cork = False
        ch5_mapground(sk)
        m = B.paper_map(sk, 0.0, 2.2, regions=False)
        pr = m['P']
        tm = S.t(TM.w(64, 'pharaoh Merneptah'))
        tg = S.t(TM.w(64, 'sent grain'))
        ts = S.t(TM.w(64, 'in ships'))
        ex, ey = pr(31.3, 30.2)
        sk.on(6)
        ch5_txt(sk, 'EGYPT', ex + 60, ey + 30, 0.9, size=44, anchor='lm', track=6, halo=True)
        ch5_txt(sk, 'MERNEPTAH', ex - 40, ey - 70, tm, size=46, anchor='rm', track=6, halo=True)
        ch5_txt(sk, 'pharaoh of Egypt', ex - 40, ey - 24, tm + 0.25, size=38, font='serif_i', anchor='rm', halo=True)
        hx, hy = pr(*HATTUSA)
        ch5_txt(sk, 'HATTI', hx - 30, hy + 40, tg + 0.6, size=44, anchor='mm', track=6, halo=True)
        ch5_txt(sk, 'the Hittite land', hx - 30, hy + 86, tg + 0.8, size=38, font='serif_i', halo=True)
        B.grain_routes(sk, m, tg - 0.1, 2.4)
        P = smooth(*[pr(*p) for p in B.GRAIN])

        def dyn(u):
            out = []
            for i in range(3):
                k = (u - tg - 0.3 - 1.0 * i) / 5.0
                if k <= 0 or k >= 1:
                    continue
                x, y = ch5_path_at(P, k)
                a = min(1.0, k / 0.05)
                out += ch5_ship_glyph(x, y - 4, 1.5, 40 + i * 0.1, a=a)
            return out
        S.dyn = dyn
        nx, ny = pr(32.6, 31.9)
        ux, uy = pr(34.6, 35.0)
        S.cam = ch5_cam([(0.0, (1.0, 960, 540)), (tm - 0.3, (1.06, 980, 580)), (tg, (1.15, nx - 40, ny - 160)),
                         (S.dur, (1.22, 1010, 600))])
    S_.append(BS(TM.card_end(64), d6401, '6401 Merneptah sends grain in ships', seed=6401))

    # 6402 ---------------------------------------------------------------- the quote: to keep alive that land of Kheta
    t6403 = T(64, 'one of the two')

    def d6402(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.5)
        sk.on(1)
        sk.at(-1)
        r = K.CARD_RECT
        sk.wash(_rect(r[0] + 40, r[1] + 40, r[2] - 40, r[3] - 40), PAPERW, a=0.35, dur=0.0)
        m0 = len(sk.items)
        B.bz_frame(sk, r, 0.0, 0.5)
        myth.predrawn(sk, m0)
        # a small grain sack above the line
        PB.draw(sk, 'grain_sack', 960, 330, s=0.85, t0=0.05, dur=0.7, layer=10)
        ws = ch5_words(TM, 64, 'to keep alive that land of Kheta')
        size = 84
        words = [w.strip('"\u201c\u201d,') for w, _ in ws]
        words[0] = '\u201c' + words[0]
        words[-1] = words[-1] + '\u201d'
        full = ' '.join(words)
        xl = 960 - K.tw(full, size, 'serif_i') / 2
        yq = 470
        kx = None
        for i, (w, (_, tw_)) in enumerate(zip(words, ws)):
            x = xl + K.tw(' '.join(words[:i]) + (' ' if i else ''), size, 'serif_i')
            ch5_txt(sk, w, x, yq, S.t(tw_) - 0.05, size=size, font='serif_i', anchor='lm', dur=0.22, L=20)
            if i == len(words) - 1:
                kx = (x, x + K.tw(w, size, 'serif_i'))
        tk = S.t(ws[-1][1])
        sk.on(22)
        sk.at(tk + 0.45)
        cxk = (kx[0] + kx[1]) / 2 - 8
        sk.red(ell(cxk + 6, yq + 4, (kx[1] - kx[0]) / 2 + 4, 52, start=-70, over=25), w=4.0, dur=0.45, wob=0.6)
        th = S.t(TM.w(64, 'which is Hatti'))
        ch5_txt(sk, 'Kheta = Hatti, the Hittite land', 960, yq + 120, th, size=50, font='serif_i', L=20)
        sk.on(20)
        sk.at(th + 0.2)
        sk.add(seg((cxk, yq + 56), (cxk - 40, yq + 76)), w=1.6, a=0.6, dur=0.15)
        ch5_txt(sk, "J. H. Breasted, Ancient Records of Egypt III \u00a7580 (1906)", r[2] - 150, 860, 0.35, size=38,
                anchor='rm', L=20)
        ch5_txt(sk, "Merneptah's inscription at Karnak", r[2] - 150, 910, 0.5, size=36, font='serif_i', anchor='rm',
                a=0.9, L=20)
        sk.on(20)
        K.accent_rule(sk, r[2] - 150 - 60, 952, w=110, t0=0.6, dur=0.3)
        S.cam = ch5_cam([(0.0, (1.0, 960, 540)), (tk, (1.06, 960, 500)), (S.dur, (1.1, 960, 520))])
    S_.append(BS(t6402, d6402, '6402 "to keep alive that land of Kheta"', seed=6402))

    # 6403 ---------------------------------------------------------------- a grain ship sails north
    t6501 = TM.ps(65) - 0.25

    def d6403(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.35)
        sk.on(0)
        sk.at(-1)
        sk.wash(_rect(-300, -200, 2220, 640), SKYW, a=0.16, dur=0.0)
        # the far coast of Hatti on the right, the sea
        M = np.array([(1250, 700), (1420, 660), (1560, 620), (1700, 608), (1860, 580), (2000, 560), (2220, 550)])
        sk.on(1)
        sk.wash(np.vstack([smooth(*M), [(2220, 720), (1250, 720)]]), (186, 168, 124), a=0.32, dur=0.0)
        sk.add(smooth(*M), w=1.8, a=0.55, dur=0.0)
        ch5_sea(sk, 700, L=1.5)
        tt = S.t(TM.w(64, 'two great powers'))
        tl = S.t(TM.w(64, 'living on grain'))
        sk.on(8)
        for i, (nm, x) in enumerate((('EGYPT', 430), ('HATTI', 1500))):
            ch5_txt(sk, nm, x, 240, tt - 0.25 + 0.35 * i, size=56, track=8, L=8)
        ch5_txt(sk, 'the two great powers of the age', 965, 340, tt + 0.6, size=42, font='serif_i', L=8)
        sk.on(8)
        sk.at(tl - 0.1)
        sk.add(seg((580, 238), (1350, 238), 30), w=2.4, a=0.85, wob=0.3, dur=0.7)
        sk.at(tl + 0.6)
        sk.inkfill(np.array([(1372, 238), (1344, 224), (1344, 252)]), dur=0.1)
        ch5_txt(sk, 'grain', 965, 206, tl + 0.2, size=40, font='serif_i', L=8)

        def dyn(u):
            out = []
            for i in range(2):
                v = u - (tt - 0.25 + 0.35 * i)
                if v > 0:
                    out += ch5_crown(430 + 1070 * i, 178, 1.4, 9, a=min(1.0, v / 0.3))
            its, an = PB.ship_items('grain', 520, 800, s=0.82, f=1, u=u, L=40, bob=0.7, wake=1.0, speed=40.0)
            return out + its
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.1, 760, 600)), (tt - 0.6, (1.06, 880, 560)), (S.dur, (1.02, 950, 540))])
    S_.append(BS(t6403, d6403, '6403 grain ships for Hatti', seed=6403))

    # 6501 ---------------------------------------------------------------- Ugarit: there is more
    t6502 = T(65, 'a Hittite king')

    def d6501(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_ugarit(sk, 'harbour', t0=0.0, dur=1.2, ink_from=0.55)
        S.night = an.get('night', 0.0)
        cx, cy = an['city']
        tl = S.t(TM.w(65, 'one letter'))
        sk.on(30)
        ch5_txt(sk, 'UGARIT', cx, cy - 150, 1.2, size=56, track=8, halo=True, L=30)
        ch5_txt(sk, 'a letter found in the city', cx, cy - 96, tl, size=40, font='serif_i', halo=True, L=30)
        S.cam = ch5_cam([(0.0, (1.0, 960, 540)), (1.4, (1.02, 940, 520)), (S.dur, (1.45, cx, cy - 40))])
    S_.append(BS(t6501, d6501, '6501 from Ugarit there is more', seed=6501))

    # 6502 ---------------------------------------------------------------- the Hittite king's grain letter (J)
    t6601 = TM.ps(66) - 0.25

    def d6502(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.55)
        sk.on(5)
        K.label(sk, 'A LETTER FOUND AT UGARIT', 960, 200, size=44)
        sk.items[-1] = sk.items[-1][:-2] + (-1.0, 0.0)
        tab = PB.draw(sk, 'tablet_cuneiform', 440, 600, s=2.1, pre=True, layer=10)
        tx, ty = tab['tag']
        B.tag(sk, 'J', tx + 40, ty + 120, t0=0.5, tie=(tx, ty), s=1.0)
        rows = [('A Hittite king to Ugarit:', 'Hittite king'), ('send a ship and its crew', 'send a ship'),
                ('to carry hundreds of tons of grain.', 'hundreds of tons'), ('It is a matter of life and death.', 'treats it')]
        for k, (txt, w) in enumerate(rows):
            ch5_txt(sk, txt, 820, 400 + k * 110, S.t(TM.w(65, w)) - 0.1, size=60, font='serif_i', anchor='lm', L=20,
                    dur=0.45)
        tld = S.t(TM.w(65, 'life and death'))
        x0 = 820 + K.tw('It is a matter of ', 60, 'serif_i')
        x1 = 820 + K.tw('It is a matter of life and death', 60, 'serif_i')
        sk.on(21)
        sk.at(tld)
        sk.red(quad((x0, 760), ((x0 + x1) / 2, 768), (x1, 758)), w=4.5, dur=0.6, wob=0.4)
        ch5_txt(sk, '(our paraphrase)', 1700, 860, S.t(TM.w(65, 'treats it')) + 0.4, size=38, font='serif_i',
                anchor='rm', a=0.85, L=20)
        S.cam = ch5_cam([(0.0, (1.12, 700, 520)), (S.t(TM.w(65, 'hundreds')), (1.04, 960, 520)),
                         (S.t(TM.w(65, 'treats it')) - 0.2, (1.04, 980, 540)), (tld + 0.3, (2.0, 1240, 700)),
                         (S.dur, (2.05, 1250, 702))])
    S_.append(BS(t6502, d6502, "6502 the Hittite king's grain letter (J)", seed=6502))

    # 6601 ---------------------------------------------------------------- a king of Ugarit writes to Egypt
    t6602 = T(66, 'A world of rich')

    def d6601(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_ugarit(sk, 'courtyard', pre=True)
        S.night = an.get('night', 0.0)
        L = an['fig']
        sk.on(L)
        sk.at(-1)
        CB.put(sk, CB.fig('scribe', 'press'), 1010, 1000, s=1.25, f=-1, pre=True)
        CB.put(sk, CB.fig('refugee_man', 'stand'), 660, 1010, s=1.35, f=1, mode='sil', pre=True)
        tw_ = S.t(TM.w(66, 'writes to Egypt'))
        rows = [('A king of Ugarit to Egypt:', 'a king of'), ('there is severe hunger in my land;', 'severe hunger'),
                ('send grain to save my people.', 'begs for')]
        px0, py0, px1, py1 = 1080, 110, 1850, 470
        B.add_paper(sk, rot(_rect(px0, py0, px1, py1), ((px0 + px1) / 2, (py0 + py1) / 2), 0.01), 0.2, 0.2, L=40.0)
        for k, (txt, w) in enumerate(rows):
            ch5_txt(sk, txt, px0 + 40, py0 + 72 + k * 84, S.t(TM.w(66, w)) - 0.1, size=50, font='serif_i',
                    anchor='lm', L=41, dur=0.4)
        ch5_txt(sk, '(our paraphrase)', px1 - 30, py1 - 30, S.t(TM.w(66, 'save his people')), size=36,
                font='serif_i', anchor='rm', a=0.85, L=41)
        S.cam = ch5_cam([(0.0, (1.04, 940, 560)), (tw_, (1.08, 980, 540)), (S.dur, (1.14, 1010, 520))])
    S_.append(BS(t6601, d6601, '6601 a king of Ugarit writes to Egypt', seed=6601))

    # 6602 ---------------------------------------------------------------- running short of bread
    t6701 = TM.ps(67) - 0.25

    def d6602(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_storeroom_ba(sk, 'wide', pre=True, state='empty')
        S.night = an.get('night', 0.0)
        tb = S.t(TM.w(66, 'running short'))
        sk.on(an['fig'])
        K.caption(sk, 'running short of bread', x=640, y=930, t0=tb - 0.2, dur=0.4)
        rng = np.random.default_rng(66)
        motes = [(rng.uniform(820, 1100), rng.uniform(300, 900), rng.uniform(0, 6)) for _ in range(26)]

        def dyn(u):
            out = []
            for (x, y, ph) in motes:
                yy = y + 14 * math.sin(u * 0.4 + ph) - 6 * u
                out.append(('w', ellpoly(x + 10 * math.sin(u * 0.3 + ph * 2), yy, 2.5, 2.5, 6), (250, 236, 200), 0.5, 60))
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.05, 960, 470)), (S.dur, (1.22, 960, 600))])
    S_.append(BS(t6602, d6602, '6602 a world running short of bread', seed=6602))
    S_ += ch5_part_b(TM)
    S_ += ch5_part_c(TM)
    return S_


# ====================================================================== p67-p71: the laboratory, mud and wood
CORE_X, CORE_Y, CORE_S = 820, 1000, 1.25


def ch5_core(sk, t0=0.0, dur=0.9, pre=False):
    """the sediment core standing on the bench (Exhibit K)"""
    return PB.sediment_core(sk, CORE_X, CORE_Y, s=CORE_S, t0=t0, dur=dur, pre=pre, layer=20)


def ch5_bench(sk, y=1000, L=2):
    """the laboratory bench top under the core (already drawn)"""
    sk.on(L)
    sk.at(-1)
    top = _rect(-300, y - 6, 2220, y + 40)
    sk.wash(top, (176, 146, 104), a=0.4, dur=0.0)
    sk.wash(_rect(-300, y + 40, 2220, 1300), (120, 92, 64), a=0.35, dur=0.0)
    sk.add(seg((-300, y - 6), (2220, y - 6), 40), w=2.2, a=0.8, wob=0.4, dur=0.0)
    sk.add(seg((-300, y + 40), (2220, y + 40), 40), w=1.6, a=0.6, wob=0.4, dur=0.0)


def ch5_pollen(x, y, s, L, a=1.0):
    """a pollen grain with two air sacs (pine type), tiny"""
    out = []
    for dx in (-5 * s, 5 * s):
        C = ellpoly(x + dx, y + 1 * s, 4.2 * s, 3.6 * s, 10)
        out += [('w', C, (226, 196, 120), 0.8 * a, L), ('s', _closed(C), 0.9, 0.7 * a, L + 0.01)]
    C = ellpoly(x, y, 5 * s, 4 * s, 12)
    out += [('f', C, a, L + 0.02), ('w', C, (214, 176, 96), 0.9 * a, L + 0.02), ('s', _closed(C), 1.1, 0.85 * a, L + 0.03)]
    return out


def ch5_part_b(TM):
    S_ = []
    BS = B.BoardShot

    def T(k, ph):
        return TM.w(k, ph) - 0.25

    # 6701 ---------------------------------------------------------------- the sky to blame? the laboratory
    t6702 = T(67, 'and to lakes')

    def d6701(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        sk.on(0.5)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, 760), (214, 196, 164), a=0.35, dur=0.0)
        wx0, wy0, wx1, wy1 = 640, 90, 1280, 560
        sk.on(1)
        win = _rect(wx0, wy0, wx1, wy1)
        sk.occ(win, dur=0.0)
        sk.wash(win, (250, 240, 206), a=0.55, dur=0.0)
        sk.add(_closed(win), w=3.0, a=0.95, dur=0.0)
        sk.add(_closed(_rect(wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18)), w=2.0, a=0.7, dur=0.0)
        sk.add(seg((wx0 - 40, wy1 + 26), (wx1 + 40, wy1 + 26)), w=3.0, a=0.85, dur=0.0)
        sk.on(1.2)
        sk.add(seg(((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)), w=3.2, a=0.9, dur=0.0)
        sk.add(seg((wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)), w=3.2, a=0.9, dur=0.0)
        # far dry hills through the window
        sk.on(1.1)
        H_ = smooth((wx0, 470), (800, 440), (980, 455), (1140, 430), (wx1, 450))
        sk.wash(np.vstack([H_, [(wx1, wy1), (wx0, wy1)]]), (204, 180, 120), a=0.4, dur=0.0)
        sk.add(H_, w=1.6, a=0.6, dur=0.0)
        ch5_bench(sk, 790, L=2)
        # the empty core tray and a lamp
        tl = S.t(TM.w(67, 'laboratory'))
        sk.on(3)
        sk.at(tl - 0.1)
        tray = np.array([(380, 776), (1540, 776), (1500, 726), (420, 726)])
        sk.occ(tray, dur=0.1)
        sk.wash(tray, (196, 184, 160), a=0.5, dur=0.3)
        sk.add(_closed(tray), w=2.4, a=0.95, dur=0.4)
        sk.add(seg((430, 740), (1490, 740)), w=1.4, a=0.6, dur=0.3)
        for x in np.linspace(560, 1360, 5):
            sk.add(seg((x, 728), (x + 8, 774)), w=1.2, a=0.5, dur=0.08)
        sk.at(-1)
        sk.on(3.2)
        ch5_txt(sk, 'the laboratory', 960, 900, tl + 0.3, size=44, font='serif_i', anchor='mm', L=4)

        def dyn(u):
            out = []
            cx, cy = 960, 250
            out.append(('w', ellpoly(cx, cy, 150 + 10 * math.sin(u * 2), 150 + 10 * math.sin(u * 2), 30), (252, 236, 180), 0.45, 1.05))
            out.append(('w', ellpoly(cx, cy, 58, 58, 24), (250, 226, 150), 0.8, 1.06))
            out.append(('s', ell(cx, cy, 58, 58, 0, 0), 1.6, 0.6, 1.07))
            for k in range(5):        # heat shimmer rising over the hills
                y = 430 - ((u * 22 + k * 30) % 150)
                xs = np.linspace(wx0 + 30, wx1 - 30, 40)
                P = np.stack([xs, y + 3 * np.sin(xs / 22 + u * 3 + k)], 1)
                out.append(('s', P, 1.0, 0.25 * math.sin(math.pi * ((u * 22 + k * 30) % 150) / 150), 1.08))
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.55, 960, 300)), (tl - 0.6, (1.45, 960, 340)), (tl + 0.6, (1.12, 960, 540)),
                         (S.dur, (1.14, 960, 550))])
    S_.append(BS(TM.ps(67) - 0.25, d6701, '6701 the sky to blame? the laboratory', seed=6701))

    # 6702 ---------------------------------------------------------------- a lagoon traps pollen in layers of mud
    t6801 = TM.ps(68) - 0.25

    def d6702(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.35)
        yw = 330
        BL = ((240, yw), (560, 990))
        BR = ((1680, yw), (1360, 990))

        def xl(y):
            return BL[0][0] + (BL[1][0] - BL[0][0]) * (y - yw) / (990 - yw)

        def xr(y):
            return BR[0][0] + (BR[1][0] - BR[0][0]) * (y - yw) / (990 - yw)
        sk.on(0.5)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, yw), SKYW, a=0.18, dur=0.0)
        # the ground in section either side, the water in its bowl
        land = np.array([(-300, yw), BL[0], BL[1], BR[1], BR[0], (2220, yw), (2220, 1300), (-300, 1300)])
        sk.on(1)
        sk.wash(land, (176, 146, 100), a=0.45, dur=0.0)
        bowl = np.array([BL[0], BR[0], BR[1], BL[1]])
        sk.wash(bowl, SEAW, a=0.5, dur=0.0)
        sk.add(np.array([(-300, yw), BL[0], BL[1], BR[1], BR[0], (2220, yw)]), w=2.6, a=0.9, dur=0.0)
        sk.add(seg(BL[0], BR[0], 40), w=1.6, a=0.6, wob=0.6, dur=0.0)
        rng = np.random.default_rng(67)
        for k in range(40):
            x = rng.uniform(-260, 2180)
            y = rng.uniform(yw + 60, 1060)
            if xl(y) - 30 < x < xr(y) + 30:
                continue
            sk.add(seg((x, y), (x + rng.uniform(10, 26), y + rng.uniform(-2, 2))), w=1.2, a=0.4, dur=0.0)
        # trees and reeds on the banks
        trees = [(-40, yw, 2.4), (110, yw, 2.0), (1820, yw, 2.3), (1960, yw, 1.9)]
        its = []
        for (x, y, sc) in trees:
            its += ch5_tree_icon(x, y, sc, 2)
        for it in its:
            sk.items.append(it + (-1.0, 0.0))
        sk.on(2)
        for x in list(np.linspace(250, 330, 5)) + list(np.linspace(1590, 1670, 5)):
            sk.add(quad((x, yw + 6), (x - 4, yw - 30), (x + 6, yw - 64)), w=1.4, a=0.7, dur=0.0)
        tp = S.t(TM.w(67, 'trap pollen'))
        ty = S.t(TM.w(67, 'year after year'))
        tm = S.t(TM.w(67, 'layers of mud'))
        ch5_txt(sk, 'lakes and lagoons', 960, 160, 0.3, size=48, font='serif_i', L=6)
        ch5_txt(sk, 'pollen', 430, 250, tp, size=44, font='serif_i', L=6)
        ch5_txt(sk, 'year after year', 960, 560, ty, size=48, font='serif_i', L=6)
        ch5_txt(sk, 'layers of mud', 960, 1040, tm + 0.2, size=48, font='serif_i', L=6)
        rate = 0.9
        n0 = 9
        th = 15.0
        cols = [(150, 122, 84), (196, 172, 128)]
        rng2 = np.random.default_rng(5)
        specks = [(rng2.choice([-40, 110, 1820, 1960]) + rng2.uniform(-30, 30), rng2.uniform(0, 7.0), rng2.uniform(0, 6))
                  for _ in range(26)]

        def dyn(u):
            out = []
            n = n0 + rate * max(0.0, u - 0.6)
            full = int(n)
            for i in range(full + 1):
                yb = 990 - i * th
                f = 1.0 if i < full else n - full
                if f <= 0.02:
                    continue
                ya = yb - th * f
                xs = np.linspace(xl(ya), xr(ya), 30)
                top = np.stack([xs, ya + 1.6 * np.sin(xs / 37 + i)], 1)
                Pg = np.vstack([top, [(xr(yb), yb), (xl(yb), yb)]])
                out.append(('w', Pg, cols[i % 2], 0.55 if i < full else 0.55 * f, 3))
                out.append(('s', top, 0.9, 0.45 * min(1.0, f * 2), 3.1))
            ytop = 990 - n * th
            for (x0, t0, ph) in specks:
                v = u - t0
                if v < 0:
                    continue
                # drift from the tree crown out over the water, then sink
                tx = 960 + (x0 - 960) * 0.75
                x = x0 + (tx - x0) * min(1.0, v / 2.0) + 12 * math.sin(v * 1.7 + ph)
                y = yw - 60 + 70 * v ** 1.15
                if y > ytop - 4:
                    continue
                out += ch5_pollen(x, y, 1.3, 4)
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.04, 960, 500)), (ty - 0.5, (1.06, 960, 560)), (S.dur, (1.28, 960, 780))])
    S_.append(BS(TM.w(67, 'and to lakes') - 0.25, d6702, '6702 lagoons trap pollen in layers of mud', seed=6702))

    # 6801 ---------------------------------------------------------------- Exhibit K: the core
    t6802 = T(68, 'on the Syrian')

    def d6801(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        ch5_bench(sk, CORE_Y, L=1)
        an = ch5_core(sk, 0.0, 0.45)
        tx, ty = an['tag']
        tk = S.t(TM.w(68, 'Exhibit K'))
        B.tag(sk, 'K', tx + 70, ty + 120, t0=max(0.6, tk + 0.1), tie=(tx, ty), s=1.1)
        tc = S.t(TM.w(68, 'cores drilled'))
        ch5_txt(sk, 'EXHIBIT K', 1300, 520, tk + 0.1, size=56, track=8, L=30)
        ch5_txt(sk, 'a core of lagoon mud', 1300, 590, tc, size=42, font='serif_i', L=30)
        ch5_txt(sk, 'older', 640, 960, tc + 0.4, size=36, font='serif_i', anchor='rm', a=0.85, L=30)
        ch5_txt(sk, 'younger', 640, 230, tc + 0.6, size=36, font='serif_i', anchor='rm', a=0.85, L=30)
        S.cam = ch5_cam([(0.0, (1.35, 900, 760)), (tk + 0.3, (1.25, 960, 640)), (S.dur, (1.12, 1000, 460))])
    S_.append(BS(t6801, d6801, '6801 Exhibit K: a core of mud', seed=6801))

    # 6802 ---------------------------------------------------------------- the three cores on the map
    t6803 = T(68, 'in a dry spell')

    def d6802(S):
        sk = S.sk
        sk.cork = False
        ch5_mapground(sk)
        m = B.paper_map(sk, 0.0, 2.0, pre=True, regions=False)
        pr = m['P']
        tg = S.t(TM.w(68, 'trees giving way'))
        tw_ = S.t(TM.w(68, 'twelve hundred'))
        times = [0.05, S.t(TM.w(68, 'Syrian coast')), S.t(TM.w(68, 'Sea of Galilee'))]
        pts = []
        sk.on(8)
        for (nm, ll, (dx, dy, anc)), t in zip(SITES, times):
            x, y = pr(*ll)
            pts.append((x, y))
            sk.at(t)
            sk.red(ell(x, y, 26, 26, start=210, over=30), w=4.0, dur=0.35, wob=0.4)
            sk.at(t)
            sk.inkfill(ellpoly(x, y, 5, 5, 10), dur=0.1)
            ch5_txt(sk, nm, x + dx, y + dy, t + 0.2, size=40, font='serif_i', anchor=anc, halo=True, L=8)
        ch5_txt(sk, 'drier from around 1200 BCE', 1450, 900, tw_ - 0.2, size=46, font='serif_i', anchor='mm', halo=True, L=8)

        def dyn(u):
            out = []
            for i, ((x, y), t) in enumerate(zip(pts, times)):
                v = u - t - 0.3
                if v <= 0:
                    continue
                k = ss((u - tg - 0.25 * i) / 0.6)
                ix, iy = x + (14 if i == 0 else -62), y + (62 if i == 0 else 30)
                a_in = min(1.0, v / 0.3)
                if k < 1:
                    out += ch5_tree_icon(ix, iy, 1.25, 20, a=a_in * (1 - k))
                if k > 0:
                    out += ch5_scrub_icon(ix, iy, 1.25, 20, a=k)
            return out
        S.dyn = dyn
        c0 = pts[0]
        S.cam = ch5_cam([(0.0, (2.2, c0[0] + 40, c0[1] + 10)), (times[1] + 0.2, (2.1, 1230, 580)),
                         (times[2] + 0.4, (1.85, 1250, 660)), (tw_ - 0.6, (1.55, 1260, 700)), (S.dur, (1.5, 1270, 710))])
    S_.append(BS(t6802, d6802, '6802 cores: Cyprus, the Syrian coast, Galilee', seed=6802))

    # 6803 ---------------------------------------------------------------- the dry band in the core
    t6901 = TM.ps(69) - 0.25

    def d6803(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        ch5_bench(sk, CORE_Y, L=1)
        an = ch5_core(sk, pre=True)
        tx, ty = an['tag']
        B.tag(sk, 'K', tx + 70, ty + 120, pre=True, tie=(tx, ty), s=1.1)
        (bx0, by0), (bx1, by1) = an['bandpts']
        top, bot = CORE_Y - 640 * CORE_S, CORE_Y
        td = S.t(TM.w(68, 'dry spell'))
        tl = S.t(TM.w(68, 'very long'))
        rows = np.arange(bot - 40, top + 20, -56)
        sk.on(25)
        ch5_txt(sk, 'trees', 560, (bot + by1) / 2 + 30, 0.2, size=40, font='serif_i', anchor='rm', L=25)
        ch5_txt(sk, 'dry-country plants', 560, (top + by0) / 2 - 10, 0.9, size=40, font='serif_i', anchor='rm', L=25)
        PB.core_mark(sk, an, t0=td - 0.1, dur=0.9, label='a long dry spell', s=CORE_S)

        def dyn(u):
            out = []
            for j, y in enumerate(rows):
                v = u - 0.1 - 0.09 * j
                if v <= 0:
                    continue
                a = min(1.0, v / 0.25)
                for c in range(2):
                    x = 640 + c * 46 + (j % 2) * 10
                    if y > by1:
                        out += ch5_tree_icon(x, y, 0.95, 24, a=a)
                    else:
                        out += ch5_scrub_icon(x, y, 0.95, 24, a=a)
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.3, 820, 760)), (td - 0.2, (1.3, 860, 600)), (tl, (1.38, 900, 560)), (S.dur, (1.42, 910, 560))])
    S_.append(BS(t6803, d6803, '6803 the core: trees give way, a long dry spell', seed=6803))

    # 6901 ---------------------------------------------------------------- mud is blurry; wood is sharper
    t6902 = T(69, 'A tree lays')

    def d6901(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        ch5_bench(sk, CORE_Y, L=1)
        an = ch5_core(sk, pre=True)
        tx, ty = an['tag']
        B.tag(sk, 'K', tx + 70, ty + 120, pre=True, tie=(tx, ty), s=1.1)
        (bx0, by0), (bx1, by1) = an['bandpts']
        tb = S.t(TM.w(69, 'slow and blurry'))
        tc = S.t(TM.w(69, 'centuries'))
        twd = S.t(TM.w(69, 'wood is sharper'))
        ch5_txt(sk, 'slow and blurry', 960, by0 - 30, tb, size=44, font='serif_i', anchor='lm', L=25)
        ch5_txt(sk, 'it counts in centuries,', 960, by1 + 30, tc, size=40, font='serif_i', anchor='lm', L=25)
        ch5_txt(sk, 'not seasons', 960, by1 + 80, tc + 0.6, size=40, font='serif_i', anchor='lm', L=25)
        cy = (by0 + by1) / 2

        def dyn(u):
            out = []
            k = ss((u - tb + 0.2) / 1.4)
            if k > 0:
                for j in range(5):
                    h = (by1 - by0) * (0.5 + 0.35 * j) * k
                    out.append(('w', ellpoly(CORE_X, cy, 84 + 10 * j, h * 0.5 + 6, 28), (214, 196, 156), 0.3, 22))
            v = u - twd + 0.3
            if v > 0:
                e = ss(v / 1.2)
                x = 2500 - (2500 - 1580) * e
                out += PB.items('tree_rings', x, cy - 10, s=1.15, ang=-30 * (1 - e), L=40)
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (2.2, 900, cy)), (tb + 0.4, (2.0, 960, cy + 10)), (tc + 0.8, (1.8, 1000, cy + 30)),
                         (twd - 0.2, (1.7, 1000, cy + 20)), (twd + 1.0, (1.1, 1180, cy - 10)), (S.dur, (1.08, 1190, cy - 10))])
    S_.append(BS(TM.ps(69) - 0.25, d6901, '6901 mud is blurry, wood is sharper', seed=6901))

    # 6902 ---------------------------------------------------------------- a ring a year
    t7001 = TM.ps(70) - 0.25

    def d6902(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        tr = S.t(TM.w(69, 'one ring'))
        tk = S.t(TM.w(69, 'thick in a wet'))
        tn = S.t(TM.w(69, 'thin in a dry'))
        X, Y, SC = 760, 560, 2.2
        R = 150 * SC
        ch5_txt(sk, '1 ring = 1 year', 1450, 230, tr, size=54, L=30)
        ch5_txt(sk, 'a wet year: a wide ring', 1430, 500, tk, size=44, font='serif_i', anchor='lm', L=30)
        ch5_txt(sk, 'a dry year: a thin one', 1430, 760, tn, size=44, font='serif_i', anchor='lm', L=30)
        sk.on(30)
        sk.at(tk + 0.1)
        sk.add(quad((1415, 500), (1300, 470), (X + 0.40 * R * 1.12, Y - 0.30 * R)), w=2.2, a=0.85, dur=0.35)
        sk.at(tn + 0.1)
        sk.add(quad((1415, 760), (1320, 720), (X + 0.636 * R * 0.9, Y + 0.636 * R * 0.45)), w=2.2, a=0.85, dur=0.35)

        def dyn(u):
            g = 0.08 + 0.92 * ss(u / max(0.5, tk - 0.6))
            g = round(g, 2)
            return PB.items('tree_rings', X, Y, s=SC, ang=1.5 * u, L=20, grow=g)
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.3, X, Y)), (tr, (1.1, 900, 540)), (S.dur, (1.04, 980, 540))])
    S_.append(BS(t6902, d6902, '6902 one ring every year', seed=6902))

    # 7001 ---------------------------------------------------------------- Gordion's juniper timbers
    t7002 = T(70, 'In twenty')

    def d7001(S):
        sk = S.sk
        sk.cork = False
        ch5_mapground(sk)
        m = B.paper_map(sk, 0.0, 2.0, pre=True, regions=False)
        pr = m['P']
        gx, gy = pr(*GORDION)
        hx, hy = pr(*HATTUSA)
        tg = S.t(TM.w(70, 'Gordion'))
        tj = S.t(TM.w(70, 'juniper timbers'))
        tr = S.t(TM.w(70, 'rings run'))
        sk.on(8)
        sk.at(tg)
        sk.red(ell(gx, gy, 16, 16, start=210, over=30), w=3.4, dur=0.35, wob=0.3)
        sk.at(tg)
        sk.inkfill(ellpoly(gx, gy, 4, 4, 10), dur=0.1)
        sk.at(-1)
        sk.inkfill(ellpoly(hx, hy, 4, 4, 10), dur=0.0)
        ch5_txt(sk, 'GORDION', gx - 16, gy - 34, tg + 0.1, size=30, anchor='rm', track=4, halo=True, L=8)
        ch5_txt(sk, 'central Turkey', gx - 16, gy + 2, tg + 0.5, size=26, font='serif_i', anchor='rm', halo=True, L=8)
        ch5_txt(sk, 'HATTUSA', hx + 14, hy - 22, -1, size=26, anchor='lm', track=4, a=0.8, halo=True, L=8)
        # the inset: a juniper timber on a slip of paper
        ix0, iy0, ix1, iy1 = gx - 120, gy + 50, gx + 260, gy + 190
        P = rot(_rect(ix0, iy0, ix1, iy1), ((ix0 + ix1) / 2, (iy0 + iy1) / 2), 0.02)
        sk.on(10)
        sk.at(tj - 0.2)
        sk.wash(P + (5, 7), (70, 52, 40), a=0.3, dur=0.2)
        sk.on(10.2)
        sk.occ(P, dur=0.15)
        sk.wash(P, PAPERW, a=0.5, dur=0.2)
        sk.add(_closed(P), w=1.4, a=0.85, dur=0.2)
        PB.draw(sk, 'juniper_beam', gx + 70, gy + 140, s=0.48, t0=tj, dur=0.8, layer=12)
        ch5_txt(sk, 'juniper timbers', gx + 70, gy + 172, tj + 0.6, size=24, font='serif_i', L=14)
        bx, by = gx + 70 - 0.48 * 290, gy + 140 - 0.48 * 30
        sk.on(14)
        sk.at(tr)
        sk.red(ell(bx, by, 22, 26, start=200, over=30), w=2.6, dur=0.35, wob=0.3)
        S.cam = ch5_cam([(0.0, (1.7, 1110, 420)), (tg + 0.2, (2.0, gx + 50, gy + 110)), (tj, (2.2, gx + 60, gy + 120)),
                         (S.dur, (2.35, gx + 60, gy + 120))])
    S_.append(BS(TM.ps(70) - 0.25, d7001, "7001 Gordion's juniper timbers", seed=7001))

    # 7002 ---------------------------------------------------------------- 2023: what the rings show
    t7101 = TM.ps(71) - 0.25

    def d7002(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.5)
        ch5_page(sk, (330, 110, 1590, 980), 0.0, ang=-0.015, lines=False)
        t23 = S.t(TM.w(70, 'twenty twenty-three'))
        ts = S.t(TM.w(70, 'scientists'))
        tp = S.t(TM.w(70, 'published'))
        ch5_txt(sk, '2023', 960, 230, max(0.1, t23), size=96, L=6)
        ch5_txt(sk, 'a study of the juniper rings from Gordion', 960, 320, ts, size=44, font='serif_i', L=6)
        sk.on(6)
        sk.at(ts + 0.3)
        sk.add(seg((760, 362), (1160, 362)), w=1.6, a=0.7, dur=0.3)
        # the chart: ring width, year by year
        cx0, cy0, cx1, cy1 = 470, 450, 1450, 860
        tp = min(tp, 1.2)
        sk.at(0.3)
        sk.add(np.array([(cx0, cy0), (cx0, cy1), (cx1, cy1)]), w=2.2, a=0.9, dur=0.4)
        ch5_txt(sk, 'ring width', cx0 - 20, cy0 + 10, 0.5, size=34, font='serif_i', anchor='rm', L=6)
        ch5_txt(sk, 'year by year', cx1, cy1 + 46, 0.6, size=34, font='serif_i', anchor='rm', L=6)
        rng = np.random.default_rng(23)
        xs = np.linspace(cx0 + 10, cx1 - 10, 120)
        ys = cy0 + 90 + rng.uniform(-60, 60, len(xs)) + 40 * np.sin(xs / 90)
        for k in range(3):
            j = 72 + k
            ys[j] = cy1 - 30 - rng.uniform(0, 10)
        P = np.stack([xs, ys], 1)
        sk.items.append(('s', P, 2.4, 0.9, 6.2, 0.8, max(2.5, S.t(TM.we(70, 'rings show')) - 1.0)))
        S.cam = ch5_cam([(0.0, (1.12, 960, 400)), (tp, (1.05, 960, 520)), (S.dur, (1.1, 1000, 600))])
    S_.append(BS(t7002, d7002, '7002 2023: what those rings show', seed=7002))

    # 7101 ---------------------------------------------------------------- three hairline rings
    t7102 = T(71, 'Three bad years')

    def d7101(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.4)
        X, Y, SC = 700, 560, 3.0
        an = PB.draw(sk, 'tree_rings', X, Y, s=SC, pre=True, layer=10)
        ta = S.t(TM.w(71, 'Around eleven'))
        tg = S.t(TM.w(71, 'give or take'))
        tt = S.t(TM.w(71, 'three severely'))
        PB.rings_mark(sk, an, t0=ta - 0.1, dur=1.2, s=1.4)
        px0, py0, px1, py1 = 1250, 150, 1850, 520
        B.add_paper(sk, rot(_rect(px0, py0, px1, py1), ((px0 + px1) / 2, (py0 + py1) / 2), 0.015), ta - 0.3, 0.2, L=40.0)
        ch5_txt(sk, 'about 1198 to 1196 BCE', 1550, 240, ta + 0.1, size=52, L=41)
        ch5_txt(sk, 'give or take 3 years', 1550, 320, tg, size=40, font='serif_i', L=41)
        ch5_txt(sk, 'three severely dry', 1550, 400, tt, size=42, font='serif_i', L=41)
        ch5_txt(sk, 'years in a row', 1550, 456, tt + 0.3, size=42, font='serif_i', L=41)
        S.cam = ch5_cam([(0.0, (1.05, 960, 540)), (ta, (1.08, 1050, 520)), (tt, (1.18, 1180, 470)),
                         (S.dur, (1.25, 1220, 460))])
    S_.append(BS(t7101, d7101, '7101 three hairline rings: about 1198-1196 BCE', seed=7101))

    # 7102 ---------------------------------------------------------------- a field withers, three years running
    t7201 = TM.ps(72) - 0.25

    def d7102(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.35)
        sk.on(0.2)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, 600), SKYW, a=0.14, dur=0.0)
        ch5_hills(sk, L=0.5, y=520, col=(200, 180, 130), a=0.28, seed=4, amp=50)
        ch5_hills(sk, L=0.7, y=620, col=(196, 168, 112), a=0.32, seed=9, amp=30)
        tb = S.t(TM.w(71, 'back to back'))
        td = S.t(TM.w(71, 'Hittite doorstep'))
        dur = S.dur
        yrs = [0.2, dur * 0.34, dur * 0.67]
        for i, t in enumerate(yrs):
            ch5_txt(sk, f'YEAR {i + 1}', 420 + i * 540, 150, t, size=48, track=8, a=0.95, L=30)
        ch5_txt(sk, 'on the Hittite doorstep', 960, 1000, td - 0.1, size=44, font='serif_i', halo=True, L=30)
        pts = ch5_field(71, -200, 2120, 640, 1120, 230)

        def dyn(u):
            # each year the crop comes up a little greener, then dries harder and earlier
            y = min(2, int(max(0.0, u - 0.2) / (dur / 3)))
            f = (u - yrs[y]) / (dur / 3)
            peak = (0.85, 0.92, 1.0)[y]
            base = (0.15, 0.4, 0.6)[y]
            dry = base + (peak - base) * ss(f * 1.4)
            droop = 0.15 + 0.85 * dry ** 1.5
            out = ch5_field_items(u, pts, 640, 1120, dry, droop, wind=0.7, L=10, h0=120, h1=330)
            # the sun crosses each year, low and hot
            sx = -100 + 2120 * ((u - yrs[y]) / (dur / 3))
            sy = 480 - 190 * math.sin(math.pi * min(1.0, max(0.0, (u - yrs[y]) / (dur / 3))))
            out.append(('w', ellpoly(sx, sy, 48, 48, 22), (246, 214, 140), 0.6, 0.3))
            out.append(('s', ell(sx, sy, 48, 48, 0, 0), 1.4, 0.45, 0.31))
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.04, 900, 540)), (S.dur, (1.08, 1020, 560))])
    S_.append(BS(t7102, d7102, '7102 three bad years for farmers', seed=7102))
    return S_


# ====================================================================== p72-p80: the answer, the defence, the threads
def ch5_defence_h(sk):
    """the DEFENCE sheet as FILE 4 left it (pre), returning a handle so it can be lifted off"""
    m0 = B._mark(sk)
    ch4_defence(sk, -1.0, pre=True, lines=3)
    return B._handle(sk, m0)


def ch5_question_h(sk, answer=False):
    m0 = B._mark(sk)
    ch2.ch2_question(sk, 0, pre=True)
    if answer:
        ch5_answer(sk, -1.0, pre=True)
    return B._handle(sk, m0)


def ch5_flame(x, y, u, k, L, ph=0.0):
    """a small fire on a wall top: flickering ember washes, glow and a smoke wisp; k 0..1 its size"""
    if k <= 0:
        return []
    out = []
    f = 0.8 + 0.2 * math.sin(u * 9 + ph) + 0.1 * math.sin(u * 23 + 2 * ph)
    h = 34 * k * f
    sw = 5 * k * math.sin(u * 6 + ph)
    out.append(('w', ellpoly(x, y - 10, 70 * k, 50 * k, 20), ink2.GLOW, 0.7 * k, L))
    for j, (wk, hk, col, al) in enumerate(((1.0, 1.0, (222, 120, 56), 0.7), (0.55, 0.62, (246, 196, 110), 0.85))):
        w_ = 15 * k * wk
        hh = h * hk
        P = smooth((x - w_, y), (x - w_ * 0.9, y - hh * 0.35), (x - w_ * 0.4 + sw * 0.5, y - hh * 0.7),
                   (x + sw, y - hh), (x + w_ * 0.5 + sw * 0.5, y - hh * 0.65), (x + w_ * 0.9, y - hh * 0.3), (x + w_, y), n=5)
        out.append(('w', P, col, al, L + 0.01 + 0.01 * j))
    for q in range(3):
        v = (u * 0.35 + q / 3 + ph) % 1.0
        out.append(('w', ellpoly(x + 30 * v + 6 * math.sin(v * 6 + ph), y - h - 160 * v, 8 + 26 * v, 6 + 16 * v, 12),
                    (120, 104, 92), 0.35 * k * (1 - v), L - 0.5))
    return out


def ch5_part_c(TM):
    S_ = []
    BS = B.BoardShot

    def T(k, ph):
        return TM.w(k, ph) - 0.25

    QC = ((ch2.Q_RECT[0] + ch2.Q_RECT[2]) / 2, (ch2.Q_RECT[1] + ch2.Q_RECT[3]) / 2)

    # 7201 ---------------------------------------------------------------- the question can be answered
    t7202 = T(72, 'Perhaps a royal')

    def d7201(S):
        sk = S.sk
        ch5_board(sk, defence=False)
        ch5_defence_h(sk)
        tq = S.t(TM.w(72, 'that question'))
        tw_ = S.t(TM.w(72, 'who empties'))
        x0, y0, x1, y1 = ch2.Q_RECT
        sk.on(15)
        sk.at(tw_ - 0.1)
        sk.red(ell(QC[0], QC[1] + 4, (x1 - x0) / 2 + 34, (y1 - y0) / 2 + 30, start=200, over=30), w=4.5, dur=0.6, wob=0.6)
        S.cam = ch5_bcam([(0.0, (1.05, 960, 540)), (tq, (1.1, 1000, 520)), (tw_ - 0.3, (2.0, QC[0], QC[1] - 30)),
                          (S.dur, (2.15, QC[0], QC[1] - 20))])
    S_.append(BS(TM.ps(72) - 0.25, d7201, '7201 the question from the board', seed=7201))

    # 7202 ---------------------------------------------------------------- a court that cannot feed it
    t7301 = TM.ps(73) - 0.25

    def ch5_gate(sk, tod='haze'):
        an = SB.set_hattusa(sk, 'gate', pre=True, tod=tod)
        return an

    def court(sk, an, L):
        gx, gy = an['gate']
        sk.on(L)
        sk.at(-1)
        for i, (dx, sc, f) in enumerate(((-330, 0.62, 1), (-260, 0.6, 1), (-205, 0.62, 1), (230, 0.6, -1))):
            CB.put(sk, CB.fig('hittite', 'stand'), gx + dx, gy + 58, s=sc, f=f, pre=True)
        for i, (dx, ang) in enumerate(((300, 0.0), (390, 0.0))):
            PB.draw(sk, 'grain_jar', gx + dx, gy + 70, s=0.42, pre=True, layer=L + 1, fill=0.0)
        PB.draw(sk, 'grain_sack', gx + 470, gy + 74, s=0.4, pre=True, layer=L + 1)

    def d7202(S):
        sk = S.sk
        sk.cork = False
        an = ch5_gate(sk)
        S.night = an.get('night', 0.0)
        court(sk, an, an['fig'])
        gx, gy = an['gate']
        tc = S.t(TM.w(72, 'royal court'))
        tf = S.t(TM.w(72, 'no longer feed'))
        sk.on(an['fig'] + 5)
        ch5_txt(sk, 'HATTUSA', 1740, 310, 0.1, size=48, track=8, anchor='rm', halo=True, L=an['fig'] + 5)
        K.caption(sk, 'a court that can no longer feed it?', x=1000, y=990, t0=tf - 0.3, dur=0.4, anchor='mm', rule=False)
        sk.on(an['fig'] + 6)
        sk.at(tf)
        sk.add(quad((gx + 345, gy - 30), (gx + 380, gy + 10), (gx + 420, gy + 22)), w=1.6, a=0.6, dur=0.2)
        ch5_txt(sk, 'empty', gx + 430, gy + 28, tf + 0.1, size=40, font='hand', anchor='lm', a=0.9, L=an['fig'] + 6,
                halo=True)
        S.cam = ch5_cam([(0.0, (1.05, 960, 560)), (tc, (1.12, 975, 590)), (S.dur, (1.22, 990, 600))])
    S_.append(BS(t7202, d7202, '7202 a royal court that can no longer feed it', seed=7202))

    # 7301 ---------------------------------------------------------------- the court moves away
    t7302 = T(73, 'The fire came')

    def d7301(S):
        sk = S.sk
        sk.cork = False
        an = ch5_gate(sk)
        S.night = an.get('night', 0.0)
        court(sk, an, an['fig'] - 4)
        gx, gy = an['gate']
        tk = S.t(TM.w(73, 'the king'))
        to = S.t(TM.w(73, 'his officials'))
        tr = S.t(TM.w(73, 'his records'))
        tm = S.t(TM.w(73, 'moved away'))
        ch5_txt(sk, 'If the harvests failed', 1720, 330, 0.15, size=44, font='serif_i', anchor='rm', halo=True, L=60)
        ch5_txt(sk, 'and the grain ships stopped ...', 1720, 392, S.t(TM.w(73, 'grain ships')), size=44,
                font='serif_i', anchor='rm', halo=True, L=60)
        sk.on(60)
        ch5_txt(sk, 'the king, his officials and his records', 1720, 454, tk, size=44, font='serif_i', anchor='rm', halo=True, L=60)
        ch5_txt(sk, 'may simply have moved away', 1720, 516, tm - 0.3, size=44, font='serif_i', anchor='rm', halo=True, L=60)
        road = np.array([(gx, gy + 10), (gx + 80, gy + 70), (gx + 260, gy + 150), (gx + 560, gy + 260), (gx + 900, gy + 380)])
        movers = [(tk - 0.2, 'cart'), (to - 0.3, 'walk'), (to + 0.6, 'walk'), (tr - 0.3, 'cart'), (tm, 'walk')]

        def dyn(u):
            out = []
            for i, (t0, kind) in enumerate(movers):
                v = u - t0
                if v <= 0:
                    continue
                k = min(1.0, v * 0.15)
                x, y = ch5_path_at(road, k)
                sc = 0.45 + 0.75 * k
                a = min(1.0, v / 0.4)
                L = an['fig'] + 2 + i * 0.1 + k
                if kind == 'cart':
                    its, _ = PB.oxcart_items(x, y, sc, 1, u, L, speed=40.0, a=a, x_move=False)
                    out += its
                else:
                    ph = (v * 0.9) % 1.0
                    F = CB.fig('hittite', 'walk', ph)
                    out += CB.fig_items(F, x, y, sc * 0.75, 1, None, L, a)
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.12, 900, 560)), (tk, (1.1, 1000, 600)), (S.dur, (1.18, 1200, 700))])
    S_.append(BS(t7301, d7301, '7301 the king, his officials and his records move away', seed=7301))

    # 7302 ---------------------------------------------------------------- the fire came later
    t7401 = TM.ps(74) - 0.25

    def d7302(S):
        sk = S.sk
        sk.cork = False
        an = ch5_gate(sk, tod='dusk')
        gx, gy = an['gate']
        # the far hills to the north behind the city
        sk.on(0.6)
        sk.at(-1)
        FH = smooth((-300, 370), (300, 330), (800, 350), (1150, 300), (1500, 240), (1800, 220), (2220, 250))
        sk.wash(np.vstack([FH, [(2220, 400), (-300, 400)]]), (176, 150, 112), a=0.4, dur=0.0)
        sk.add(FH, w=1.8, a=0.6, dur=0.0)
        tf = S.t(TM.w(73, 'fire came'))
        te = S.t(TM.w(73, 'largely empty'))
        to = S.t(TM.w(73, 'old enemies'))
        S.night = lambda u: 0.14 + 0.22 * ss(u / 2.5)
        sk.on(60)
        K.caption(sk, 'a largely empty city', x=270, y=930, t0=te, dur=0.3, lift=0.4)
        K.caption(sk, 'perhaps old enemies from the north', x=1760, y=930, t0=to, dur=0.3, anchor='rm', lift=0.4)
        fires = [(gx - 420, 222, 0.0), (gx + 680, 380, 0.6), (gx + 380, 222, 1.1), (gx - 780, 380, 1.6), (gx + 860, 380, 2.1)]
        rng = np.random.default_rng(73)
        walkers = [(rng.uniform(-200, 300), rng.uniform(0, 1), rng.uniform(0.9, 1.1)) for _ in range(9)]

        def dyn(u):
            out = []
            for (x, y, d) in fires:
                k = ss((u - tf - 0.2 - d) / 1.5)
                out += ch5_flame(x, y, u, k * 1.7, 30, ph=x * 0.01)
            v = u - to + 1.2
            if v > 0:
                for j, (dx, ph, sp) in enumerate(walkers):
                    x = 1900 + dx - 26 * sp * v
                    y = float(np.interp(x, FH[:, 0], FH[:, 1])) + 6 + 2 * j
                    if x > 1250:
                        out += CB.fig_items(CB.fig('refugee_man', 'walk', (ph + v * 0.8) % 1), x, y, 0.12, -1, 'sil', 0.65,
                                            a=min(1.0, v / 0.6))
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.02, 960, 540)), (to - 0.4, (1.08, 1000, 520)), (S.dur, (1.14, 1060, 500))])
    S_.append(BS(t7302, d7302, '7302 the fire came later', seed=7302))

    # 7401 ---------------------------------------------------------------- not conquered: evacuated
    t7402 = T(74, 'That is the strongest')

    def d7401(S):
        sk = S.sk
        ch5_board(sk, defence=False)
        ch5_defence_h(sk)
        tc = S.t(TM.w(74, 'conquered'))
        te = S.t(TM.w(74, 'evacuated'))
        ch5_answer(sk, 0.2, t_strike=tc + 0.4, t_evac=te - 0.05)
        cy = (ch2.Q_RECT[1] + ANS_RECT[3]) / 2
        S.cam = ch5_bcam([(0.0, (1.6, 1200, 380)), (tc, (1.85, 1160, cy)), (S.dur, (1.95, 1150, cy + 10))])
    S_.append(BS(TM.ps(74) - 0.25, d7401, '7401 not conquered, evacuated', seed=7401))

    # 7402 ---------------------------------------------------------------- the strongest thread; the defence's turn
    t7501 = TM.ps(75) - 0.25

    def d7402(S):
        sk = S.sk
        ch5_board(sk, defence=False, answer=True)
        hd = ch5_defence_h(sk)
        tt = S.t(TM.w(74, 'strongest thread'))
        td = S.t(TM.w(74, 'defence still'))
        th = B.thread(sk, 'c3', 'hattusa', tt - 0.3, 1.3, 3, w=12.0)
        B.remove(sk, hd, td + 0.3, 0.9)
        dx = (ch4.DEF_RECT[0] + ch4.DEF_RECT[2]) / 2
        dy = (ch4.DEF_RECT[1] + ch4.DEF_RECT[3]) / 2
        S.cam = ch5_bcam([(0.0, (1.5, 1300, 330)), (tt - 0.3, (1.55, 1450, 220)), (tt + 1.2, (1.6, 1350, 270)),
                          (td - 0.4, (1.4, dx + 60, dy - 40)), (td + 1.3, (1.35, dx + 80, dy - 60)),
                          (S.dur, (1.15, 860, 520))])
    S_.append(BS(t7402, d7402, '7402 the strongest thread; the defence gets its turn', seed=7402))

    # 7501 ---------------------------------------------------------------- coincides, not caused
    t7502 = T(75, 'And Gordion')

    def d7501(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.5)
        ch5_page(sk, (360, 90, 1560, 990), 0.0, ang=0.012, lines=False)
        ta = S.t(TM.w(75, 'The authors'))
        tco = S.t(TM.w(75, 'coincides'))
        tst = S.t(TM.w(75, 'stop short'))
        tca = S.t(TM.w(75, 'caused it'))
        ch5_txt(sk, 'THE TREE-RING STUDY', 960, 200, 0.15, size=44, track=8, L=6)
        ch5_txt(sk, 'its authors say:', 960, 262, S.t(TM.w(75, 'say')), size=40, font='serif_i', a=0.9, L=6)
        ch5_txt(sk, 'the drought', 960, 350, S.t(TM.w(75, 'the drought')), size=56, font='serif_i', L=6)
        ch5_txt(sk, 'coincides', 960, 460, tco, size=110, font='serif_i', L=6)
        ch5_txt(sk, 'with the collapse', 960, 580, tco + 0.6, size=56, font='serif_i', L=6)
        sk.on(6.5)
        sk.at(tco + 0.35)
        sk.add(quad((760, 520), (960, 530), (1160, 516)), w=2.6, a=0.7, wob=0.5, dur=0.4)
        sk.add(quad((770, 534), (960, 544), (1150, 530)), w=2.0, a=0.55, wob=0.5, dur=0.35)
        ch5_txt(sk, 'caused it', 960, 780, tst, size=80, font='serif_i', a=0.75, L=6)
        sk.on(6.6)
        sk.at(tca + 0.2)
        sk.red(seg((790, 790), (1130, 772)), w=5.0, dur=0.35, wob=0.4)
        ch5_txt(sk, 'they stop short of this', 960, 880, tca + 0.3, size=42, font='serif_i', L=6)
        S.cam = ch5_cam([(0.0, (1.15, 960, 380)), (tco, (1.1, 960, 470)), (tst - 0.2, (1.1, 960, 560)),
                         (S.dur, (1.2, 960, 690))])
    S_.append(BS(TM.ps(75) - 0.25, d7501, '7501 coincides, not caused', seed=7501))

    # 7502 ---------------------------------------------------------------- Gordion is not Hattusa
    t7601 = TM.ps(76) - 0.25

    def d7502(S):
        sk = S.sk
        sk.cork = False
        ch5_mapground(sk)
        m = B.paper_map(sk, 0.0, 2.0, pre=True, regions=False)
        pr = m['P']
        gx, gy = pr(*GORDION)
        hx, hy = pr(*HATTUSA)
        sk.on(8)
        sk.at(-1)
        sk.red(ell(gx, gy, 16, 16, start=210, over=30), w=3.4, dur=0.0, wob=0.3)
        sk.inkfill(ellpoly(gx, gy, 4, 4, 10), dur=0.0)
        sk.inkfill(ellpoly(hx, hy, 5, 5, 10), dur=0.0)
        ch5_txt(sk, 'GORDION', gx, gy + 40, -1, size=30, anchor='mm', track=4, halo=True, L=8)
        th = S.t(TM.w(75, 'not Hattusa'))
        tk = S.t(TM.w(75, 'two hundred'))
        tw_ = S.t(TM.w(75, 'the west'))
        sk.at(th - 0.1)
        sk.red(ell(hx, hy, 18, 18, start=210, over=30), w=3.4, dur=0.35, wob=0.3)
        ch5_txt(sk, 'HATTUSA', hx + 28, hy, th, size=30, anchor='lm', track=4, halo=True, L=8)
        a = np.array([gx, gy], float)
        b = np.array([hx, hy], float)
        d = (b - a) / np.hypot(*(b - a))
        n_ = np.array([-d[1], d[0]])
        A, Bp = a + d * 20, b - d * 22
        sk.on(9)
        sk.at(tk - 0.6)
        sk.add(seg(A, Bp, 30), w=2.4, a=0.95, wob=0.2, dur=0.7)
        for k in range(5):
            p = A + (Bp - A) * k / 4
            sk.at(tk - 0.4 + 0.12 * k)
            sk.add(seg(p - n_ * (8 if k % 2 == 0 else 5), p + n_ * (8 if k % 2 == 0 else 5)), w=2.0, a=0.9, dur=0.06)
        mid = (A + Bp) / 2 - n_ * 34
        ch5_txt(sk, 'some 200 km', mid[0], mid[1], tk + 0.3, size=28, font='serif_i', halo=True, L=9)
        ch5_txt(sk, '\u2190 west', gx - 28, gy, tw_, size=28, font='serif_i', anchor='rm', halo=True, L=9)
        c = (a + b) / 2
        S.cam = ch5_cam([(0.0, (2.3, gx + 30, gy + 110)), (th, (2.4, hx - 30, hy + 110)), (tk, (2.2, c[0], c[1] + 110)),
                         (S.dur, (2.3, c[0] - 20, c[1] + 110))])
    S_.append(BS(t7502, d7502, '7502 Gordion is not Hattusa: some 200 km', seed=7502))

    # 7601 ---------------------------------------------------------------- Syrian crops: no clear water stress
    t7602 = T(76, 'And droughts')

    def d7601(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.35)
        sk.on(0.2)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, 600), SKYW, a=0.14, dur=0.0)
        ch5_hills(sk, L=0.5, y=500, col=(200, 184, 136), a=0.26, seed=6, amp=40)
        ch5_hills(sk, L=0.7, y=600, col=(170, 168, 110), a=0.28, seed=8, amp=24)
        tc = S.t(TM.w(76, 'ancient crops'))
        tn = S.t(TM.w(76, 'no clear sign'))
        K.caption(sk, 'ancient crops from sites in Syria', x=1760, y=150, t0=tc - 0.1, dur=0.3, anchor='rm')
        pts = ch5_field(76, -250, 2170, 640, 1120, 240)
        hero = (1060.0, 1060.0)

        def dyn(u):
            out = ch5_field_items(u, pts, 640, 1120, 0.12, 0.18, wind=1.0, L=10, h0=120, h1=330)
            out += ch5_stalk(hero[0], hero[1], 560, 0.03 * math.sin(u * 1.3), 0.12, 0.1, 14, sc=2.6)
            return out
        S.dyn = dyn
        ex, ey = hero[0], hero[1] - 560
        ch5_tagnote(sk, ['no clear sign', 'of water stress'], ex + 230, ey + 80, (ex + 18, ey + 40), tn - 0.3, size=46, L=40)
        S.cam = ch5_cam([(0.0, (1.0, 960, 560)), (tn - 0.5, (1.12, 1100, 520)), (S.dur, (1.22, 1160, 500))])
    S_.append(BS(TM.ps(76) - 0.25, d7601, '7601 Syrian crops: no clear sign of water stress', seed=7601))

    # 7602 ---------------------------------------------------------------- droughts before, the world stood
    t7701 = TM.ps(77) - 0.25

    def d7602(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.5)
        td = S.t(TM.w(76, 'droughts had'))
        tb = S.t(TM.w(76, 'before'))
        tw_ = S.t(TM.w(76, 'without bringing'))
        x0, x1, y = 140, 1780, 500
        sk.on(3)
        sk.at(0.0)
        sk.add(seg((x0, y), (x1, y), 60), w=3.4, a=0.95, wob=0.3, dur=0.5)
        for i, x in enumerate(np.linspace(x0, x1, 17)):
            sk.at(0.1 + 0.03 * i)
            sk.add(seg((x, y - 14), (x, y + 14)), w=2.0, a=0.8, dur=0.05)
        ch5_txt(sk, 'earlier', x0, y + 64, 0.4, size=44, font='serif_i', anchor='lm', L=4)
        ch5_txt(sk, '1200 BCE', 1620, y + 64, 0.5, size=44, anchor='mm', L=4)
        sk.on(2)
        sk.at(0.5)
        sk.wash(_rect(1560, y - 180, 1680, y + 16), (176, 142, 92), a=0.45, dur=0.4)
        ch5_txt(sk, 'drought', 1620, y - 210, 0.7, size=42, font='serif_i', L=4)
        bands = [(330, 80), (720, 100), (1120, 70)]

        def column(cx, cb, t, ang=0.0):
            col = _rect(cx - 20, cb - 170, cx + 20, cb)
            cap = _rect(cx - 36, cb - 192, cx + 36, cb - 170)
            if ang:
                col = rot(col, (cx + 20, cb), ang)
                cap = rot(cap, (cx + 20, cb), ang)
            sk.at(t)
            sk.wash(col, STONE, a=0.55, dur=0.3)
            sk.add(_closed(col), w=2.2, a=0.9, dur=0.2)
            sk.add(_closed(cap), w=2.2, a=0.9, dur=0.15)
            sk.add(_closed(_rect(cx - 36, cb, cx + 36, cb + 20)), w=2.2, a=0.9, dur=0.15)
        for i, (bx, bw) in enumerate(bands):
            t = td + 0.25 + 0.4 * i
            sk.on(2)
            sk.at(t)
            sk.wash(_rect(bx - bw / 2, y - 180, bx + bw / 2, y + 16), (196, 168, 110), a=0.45, dur=0.4)
            ch5_txt(sk, 'drought', bx, y - 210, t + 0.1, size=42, font='serif_i', L=4)
            sk.on(5)
            column(bx, y + 330, tw_ + 0.2 + 0.25 * i)
        sk.on(5)
        column(1620, y + 330, tw_ + 1.0, ang=1.45)
        ch5_txt(sk, 'droughts before, and the world stood', 960, 960, tw_ + 0.9, size=50, font='serif_i', L=4)
        S.cam = ch5_cam([(0.0, (1.1, 820, 500)), (tb, (1.06, 880, 540)), (S.dur, (1.02, 960, 560))])
    S_.append(BS(t7602, d7602, '7602 droughts before, and the world stood', seed=7602))

    # 7701 ---------------------------------------------------------------- Egypt and the Nile came through
    t7702 = T(77, 'So drought')

    def d7701(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.45)
        sk.on(0.2)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, 420), SKYW, a=0.16, dur=0.0)
        ch5_hills(sk, L=0.5, y=400, col=(214, 186, 128), a=0.42, seed=12, amp=50)
        # green fields band and the river
        xs = np.linspace(-300, 2220, 80)
        top = np.stack([xs, 520 + 16 * np.sin(xs / 260)], 1)
        bot = np.stack([xs, 900 + 14 * np.sin(xs / 300 + 1)], 1)
        rt = np.stack([xs, 650 + 18 * np.sin(xs / 220 + 0.5)], 1)
        rb = np.stack([xs, 740 + 18 * np.sin(xs / 220 + 0.8)], 1)
        sk.on(1)
        sk.wash(np.vstack([top, bot[::-1]]), GREENW, a=0.5, dur=0.0)
        sk.add(top, w=1.8, a=0.6, dur=0.0)
        sk.add(bot, w=1.8, a=0.6, dur=0.0)
        sk.on(2)
        sk.wash(np.vstack([rt, rb[::-1]]), (128, 152, 156), a=0.6, dur=0.0)
        sk.add(rt, w=2.4, a=0.9, dur=0.0)
        sk.add(rb, w=2.4, a=0.9, dur=0.0)
        rng = np.random.default_rng(77)
        for k in range(26):
            x = rng.uniform(-260, 2160)
            y = rng.choice([rng.uniform(540, 630), rng.uniform(760, 880)])
            sk.add(seg((x - 40, y), (x + 40, y)), w=1.2, a=0.45, dur=0.0)
        for k in range(14):       # palms along the banks
            x = rng.uniform(-200, 2100)
            y = rng.choice([630.0, 890.0])
            sk.add(quad((x, y), (x + 4, y - 50), (x + 2, y - 96)), w=2.0, a=0.85, dur=0.0)
            for a_ in (-2.4, -1.9, -1.2, -0.7):
                sk.add(quad((x + 2, y - 96), (x + 2 + 30 * math.cos(a_), y - 104 + 18 * math.sin(a_)),
                            (x + 2 + 52 * math.cos(a_), y - 86 + 26 * math.sin(a_) + 20)), w=1.6, a=0.8, dur=0.0)
        tw_ = S.t(TM.w(77, 'watered'))
        tc = S.t(TM.w(77, 'came through'))
        ch5_txt(sk, 'EGYPT', 960, 220, 0.1, size=52, track=8, L=8)
        K.caption(sk, 'watered by the Nile, not by rain', x=1000, y=1000, t0=tw_ + 0.4, dur=0.3, anchor='mm', rule=False)

        def dyn(u):
            out = []
            for k in range(14):
                x = ((k * 190 + u * 40) % 2520) - 300
                y = 680 + (k % 3) * 22 + 16 * math.sin(x / 220 + 0.6)
                out.append(('s', seg((x, y), (x + 70, y + 2), 3), 1.4, 0.45, 2.5))
            out += CB.walk_items('refugee_man', u, 300, 960, s=0.55, f=1, speed=50.0, L=20, mode='wash')
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.05, 900, 560)), (S.dur, (1.12, 1000, 600))])
    S_.append(BS(TM.ps(77) - 0.25, d7701, '7701 Egypt, watered by the Nile, came through', seed=7701))

    # 7702 ---------------------------------------------------------------- a pressure, not a verdict
    t7801 = TM.ps(78) - 0.25

    def d7702(S):
        sk = S.sk
        ch5_board(sk, defence=False, answer=True, hattusa=True)
        tp = S.t(TM.w(77, 'a pressure'))
        tv = S.t(TM.w(77, 'not a verdict'))
        x0, y0, x1, y1 = B.card_rect(3)
        cx = (x0 + x1) / 2
        sk.on(9)
        sk.at(tp - 0.5)
        sk.add(quad((cx, y1 - 4), (cx - 6, y1 + 8), (cx, y1 + 14)), w=2.2, a=0.9, dur=0.2)
        B.slip(sk, 'a pressure', cx, y1 + 40, t=tp - 0.25, size=30)
        B.slip(sk, 'not a verdict', cx, y1 + 82, t=tv - 0.15, size=30)
        S.cam = ch5_bcam([(0.0, (1.5, 1500, 300)), (tp - 0.4, (1.7, 1600, 420)), (S.dur, (1.85, 1620, 450))])
    S_.append(BS(t7702, d7702, '7702 a pressure, not a verdict', seed=7702))

    # 7801 ---------------------------------------------------------------- the sky threads: Hattusa, Ugarit
    t7802 = T(78, 'And then, for')

    def slips_under_card3(sk):
        m0 = B._mark(sk)
        x0, y0, x1, y1 = B.card_rect(3)
        cx = (x0 + x1) / 2
        sk.on(9)
        sk.at(-1)
        sk.add(quad((cx, y1 - 4), (cx - 6, y1 + 8), (cx, y1 + 14)), w=2.2, a=0.9, dur=0.0)
        B.slip(sk, 'a pressure', cx, y1 + 40, t=-1, size=30)
        B.slip(sk, 'not a verdict', cx, y1 + 82, t=-1, size=30)
        return B._handle(sk, m0)

    def d7801(S):
        sk = S.sk
        ch5_board(sk, earth=False, defence=False, question=False, hattusa=True)
        myth.predrawn(sk, 0)
        hs = slips_under_card3(sk)
        hq = ch5_question_h(sk, answer=True)
        B.remove(sk, hq, 0.15, 0.6)
        B.remove(sk, hs, 0.3, 0.6)
        ch4_wind(sk, 2, [('mycenae', 'dotted'), ('tiryns', 'dotted')], 0.5, dur=1.3, stagger=0.3)
        th = S.t(TM.w(78, 'thick one'))
        tu = S.t(TM.w(78, 'thinner one'))
        P = B.thread_path(B.card_anchor(3), B.pin_xy('hattusa'))

        def bead(v):
            u = v - 1000.0
            k = (u - th + 0.1) / 1.0
            if k <= 0 or k >= 1:
                return []
            x, y = ch5_path_at(P, ss(k))
            a = math.sin(math.pi * k)
            C = ellpoly(x, y, 13, 13, 16)
            return [('poly', C, (255, 236, 150), a, 0.4), ('line', _closed(C), 2.2, (120, 88, 30), a, 'plain', 0.0)]
        B.add_colour(sk, bead, -1000.0, L=58.0)
        B.thread(sk, 'c3', 'ugarit', tu - 0.2, 1.1, 3, w=7.0)
        S.cam = ch5_bcam([(0.0, (1.0, 960, 540)), (1.9, (1.0, 960, 540)), (th, (1.35, 1380, 300)),
                          (tu, (1.3, 1400, 380)), (S.dur, (1.25, 1380, 400))])
    S_.append(BS(TM.ps(78) - 0.25, d7801, '7801 the thread: thick to Hattusa, thinner to Ugarit', seed=7801))

    # 7802 ---------------------------------------------------------------- the first card-to-card thread
    t7901 = TM.ps(79) - 0.25

    def d7802(S):
        sk = S.sk
        ch5_board(sk, earth=False, defence=False, question=False, hattusa=True, ugarit=True)
        ch4_spool(sk, 2)
        tr = S.t(TM.w(78, 'a thread runs'))
        tg = S.t(TM.w(78, 'dry ear'))
        tp = S.t(TM.w(78, 'bird-headed prow'))
        td = 2.4
        th = B.thread(sk, 'c3', 'c1.tr', tr - 0.1, td, 3, w=9.0, sag=30.0)
        P = th['P']

        def bead(v):
            u = v - 1000.0
            k = (u - tg - 0.2) / max(0.8, tp - tg + 0.1)
            if k <= 0 or k >= 1:
                return []
            x, y = ch5_path_at(P, ss(k))
            a = min(1.0, 4 * min(k, 1 - k))
            C = ellpoly(x, y, 13, 13, 16)
            return [('poly', C, (255, 236, 150), a, 0.4), ('line', _closed(C), 2.2, (120, 88, 30), a, 'plain', 0.0)]
        B.add_colour(sk, bead, -1000.0, L=58.0)
        tend = tr - 0.1 + td + 0.2
        x1, y1 = ch5_path_at(P, 1.0)
        early = ch5_bcam([(0.0, (1.15, 1100, 420)), (tr - 0.6, (1.45, 1500, 320))])
        late = ch5_bcam([(tend, (1.45, x1, y1 + 120)), (tend + 1.0, (1.0, 960, 540)), (tg + 0.2, (1.0, 960, 540)),
                         (tp, (1.35, 600, 380)), (S.dur, (1.55, 400, 330))])

        def cam(u):
            if u < tr - 0.6:
                return early(u)
            if u > tend:
                return late(u)
            k = B._ease((u - tr + 0.1) / td)
            x, y = ch5_path_at(P, max(0.0, k))
            f = ss((u - tr + 0.6) / 0.5)
            z0, xa, ya = early(u)
            return tuple(float(v) for v in B._clamp(1.45 + (z0 - 1.45) * (1 - f), xa + (x - xa) * f, ya + (y + 120 - ya) * f))
        S.cam = cam
    S_.append(BS(t7802, d7802, '7802 the first thread from card to card: grain to prow', seed=7802))

    # 7901 ---------------------------------------------------------------- families on the move
    t7902 = T(79, 'can look')

    def d7901(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.5)
        sk.on(0.2)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2620, 520), SKYW, a=0.12, dur=0.0)
        ch5_hills(sk, L=0.5, y=470, col=(206, 184, 130), a=0.35, seed=21, amp=70, x1=2620)
        ch5_hills(sk, L=0.7, y=640, col=(196, 168, 112), a=0.3, seed=22, amp=30, x1=2620)
        sk.on(1)
        road = np.array([(-300, 860), (2620, 840)])
        sk.wash(np.array([(-300, 820), (2620, 800), (2620, 900), (-300, 920)]), (210, 186, 140), a=0.35, dur=0.0)
        sk.add(seg((-300, 820), (2620, 800), 60), w=1.6, a=0.5, wob=0.8, dur=0.0)
        sk.add(seg((-300, 920), (2620, 900), 60), w=1.6, a=0.5, wob=0.8, dur=0.0)
        rng = np.random.default_rng(79)
        for k in range(30):     # dry scrub along the verges
            x = rng.uniform(-280, 2600)
            y = rng.choice([rng.uniform(700, 800), rng.uniform(940, 1060)])
            for it in ch5_scrub_icon(x, y, rng.uniform(0.8, 1.3), 1.5):
                sk.items.append(it + (-1.0, 0.0))
        tf = S.t(TM.w(79, 'families'))
        ts = S.t(TM.w(79, 'spears'))
        K.caption(sk, 'families on the move', x=1000, y=1040, t0=tf - 0.1, dur=0.3, anchor='mm', rule=False)
        spear_men = [(0, 0.35), (2, 0.6), (5, 0.1)]

        def spearman(u, x, y, sc, ph0, L):
            d = 46.0 * u * sc
            ph = (ph0 + d / (CB.STRIDE * sc)) % 1.0
            F = CB.fig('refugee_man', 'walk', ph)
            xx = x + d
            out = CB.fig_items(F, xx, y, sc, 1, 'sil', L)
            hx, hy = CB.anchor(F, 'hand_n', xx, y, sc, 1)
            top = np.array([hx + 6 * sc, hy - 230 * sc])
            out.append(('s', np.array([(hx - 2 * sc, hy + 70 * sc), top]), 3.0 * sc ** 0.5, 0.95, L + 0.05))
            head = np.array([top + (0, -30 * sc), top + (6 * sc, -6 * sc), top, top + (-6 * sc, -6 * sc)])
            out.append(('k', head, 0.95, L + 0.05))
            return out

        def dyn(u):
            out = []
            out += CB.family_cart_items(u, 620, 870, s=0.95, f=1, L=20, speed=40.0)
            out += CB.family_cart_items(u, -380, 880, s=0.9, f=1, L=21, speed=40.0)
            out += CB.column_items(u, 1080, 885, s=0.55, f=1, kinds=('refugee_woman', 'refugee_child', 'sea_woman'),
                                   gap=120, speed=40.0, L=24, mode='sil', seed=3, n=3)
            for i, (j, ph) in enumerate(spear_men):
                x = [1320, 180, -560][i]
                out += spearman(u, x, 880 + 4 * i, 0.56, ph, 26 + i)
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.4, 700, 720)), (S.dur, (1.4, 1060, 720))])
    S_.append(BS(TM.ps(79) - 0.25, d7901, '7901 families on the move, spears upright', seed=7901))

    # 7902 ---------------------------------------------------------------- seen from the wall: an invasion
    t8001 = TM.ps(80) - 0.25

    def d7902(S):
        sk = S.sk
        sk.cork = False
        ch5_straw(sk, 0.45)
        sk.on(0.2)
        sk.at(-1)
        sk.wash(_rect(-300, -300, 2220, 600), DUSK, a=0.2, dur=0.0)
        ch5_hills(sk, L=0.5, y=520, col=(198, 172, 120), a=0.35, seed=31, amp=40)
        # the town wall in the foreground, seen from its walkway
        sk.on(6)
        wall = np.vstack([[(-300, 1300)], [(-300, 820)]] + [[(x, 820), (x, 760), (x + 90, 760), (x + 90, 820)]
                         for x in range(-260, 2200, 180)] + [[(2220, 820), (2220, 1300)]])
        sk.occ(wall, dur=0.0)
        sk.wash(wall, STONE, a=0.6, dur=0.0)
        sk.wash(wall, (90, 72, 56), a=0.25, dur=0.0)
        sk.add(wall[1:-1], w=2.6, a=0.95, dur=0.0)
        rng = np.random.default_rng(792)
        for k in range(30):
            y = rng.uniform(850, 1060)
            x = rng.uniform(-280, 2180)
            sk.add(seg((x, y), (x + rng.uniform(40, 100), y + rng.uniform(-2, 2))), w=1.4, a=0.5, dur=0.0)
        rngw = np.random.default_rng(7)
        men = [(rngw.uniform(380, 1560), rngw.uniform(0, 1), rngw.uniform(0, 30)) for _ in range(58)]
        sk.on(7)
        sk.at(-1)
        CB.put(sk, CB.fig('refugee_man', 'stand'), 250, 1110, s=1.45, f=1, mode='sil', pre=True)

        def dyn(u):
            out = []
            k = u / max(1.0, S.dur)
            sc = 0.15 + 0.05 * k
            yb = 640 + 30 * k
            # the dust they raise
            for j in range(13):
                x = 320 + j * 110 + 20 * math.sin(u * 0.8 + j)
                out.append(('w', ellpoly(x, yb - 50 - 10 * math.sin(u + j), 140, 80 + 10 * math.sin(u * 1.3 + j), 16),
                            (190, 164, 120), 0.36, 3))
            for (x, ph, dy) in men:
                xx = 960 + (x - 960) * (1 + 0.15 * k)
                F = CB.fig('refugee_man', 'walk', (ph + u * 0.9) % 1)
                out += CB.fig_items(F, xx, yb + dy, sc, 1 if x < 960 else -1, 'sil', 4 + dy * 0.01)
                if int(ph * 10) % 3 != 1:
                    hx = xx + 4
                    out.append(('s', np.array([(hx, yb + dy - 10), (hx + 2, yb + dy - 300 * sc)]), 1.6, 0.9, 4.2))
            return out
        S.dyn = dyn
        S.cam = ch5_cam([(0.0, (1.05, 940, 600)), (S.dur, (1.3, 960, 640))])
    S_.append(BS(TM.w(79, 'can look') - 0.25, d7902, '7902 from the wall: an invasion', seed=7902))

    # 8001 ---------------------------------------------------------------- one suspect left (FILE 5's end state)
    t8002 = T(80, 'lying in the hold')

    def d8001(S):
        sk = S.sk
        ch5_board(sk, earth=False, defence=False, question=False, hattusa=True, ugarit=True, prow=True)
        ch4_spool(sk, 2)
        to = S.t(TM.w(80, 'one suspect'))
        tp = S.t(TM.w(80, 'plain sight'))
        x0, y0, x1, y1 = B.card_rect(4)
        sk.on(15)
        sk.at(tp)
        sk.red(ell((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 30, (y1 - y0) / 2 + 26, start=200, over=30), w=4.5,
               dur=0.6, wob=0.6)
        S.cam = ch5_bcam([(0.0, (1.0, 960, 540)), (to - 0.2, (1.0, 960, 540)), (to + 1.2, (1.5, 1500, 700)),
                          (S.dur, (1.65, 1560, 760))])
    S_.append(BS(TM.ps(80) - 0.25, d8001, '8001 one suspect left', seed=8001))

    # 8002 ---------------------------------------------------------------- in the hold of the ship
    def d8002(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_wreck(sk, 'cutaway', pre=True)
        S.night = an.get('night', 0.0)
        tx, ty = an['tin']
        th = S.t(TM.w(80, 'hold of'))
        sk.on(40)
        sk.at(th)
        sk.red(ell(tx, ty, 56, 34, start=200, over=30), w=3.6, dur=0.5, wob=0.4)
        ch5_txt(sk, 'tin', tx - 70, ty - 40, th + 0.5, size=36, font='serif_i', anchor='rm', halo=True, L=40)
        sk.on(80)
        sk.items.append(('w', _rect(-300, -300, 2220, 1400), CLAYW, 0.3, 80, S.dur - 1.6, 1.4))
        S.cam = ch5_cam([(0.0, (1.0, 960, 560)), (th, (1.4, tx + 80, ty - 20)), (S.dur, (1.85, tx + 20, ty))])
    S_.append(BS(t8002, d8002, '8002 the tin in the hold', seed=8002))
    return S_

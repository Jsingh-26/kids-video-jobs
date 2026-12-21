"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 4 "Suspect Two, the Earth", voice parts p55-p63.
Ground: cracked earth. Every time comes from TM (ps / w / sent_end); cuts fall on sentence ends (two fall on a colon's
long pause: p56 'storm:' and p60 'methods,').

Shots
  card  FILE 4 (board.file_shot)
  5501 p55  the cracked lintel (suspect two) inks large on the earth ground; a small prow is drawn and struck out on
            'ship'; cracks run out of the lintel's split across the whole ground
  5502 p55  ('The eastern') the paper map on earth: the plate boundaries ink and glow on 'plates'; plate arrows on
            'grind'; quake rings bloom over Greece and Turkey on 'shake often', a big one (and a hard camera shake)
            on 'very badly'
  5601 p56  a journal page: 2000, AMOS NUR geophysicist, ERIC CLINE archaeologist (as named), EARTHQUAKE STORM
  5602 p56  ('a run of') the map: fault after fault lights in turn, a ripple running from each to the next; a
            fifty-year bar (about 1225 to 1175 BCE) fills underneath
  5701 p57  three photographs develop on the earth ground as named, the camera tracking along them: a bulging wall;
            stones knocked out of line; a trench plan under fallen blocks with MYCENAE / TIRYNS / MIDEA and a
            'human remains' find label (no bodies, no bones, no outlines)
  5801 p58  Exhibit I: a wall leaning out of true; tag I is tied on; a plumb bob drops from its top corner and the
            gap between line and wall washes verdigris
  5802 p58  ('Now let') the board: tag I pinned by the earth card; the madder (ships) threads wind back onto the prow
            card as a small spool; the DEFENCE sheet is pinned, '1. 2. 3.' as 'three good points'
  5901 p59  1: a citadel gate after the damage; people carry rubble away in baskets; huts with smoke
  5902 p59  ('People cleared') Tiryns on its hill; the lower town grows in the plain, house by house; a tally slip
  6001 p60  2: a 2018 model of a wall on a ruled panel; a seismogram runs; force arrows test it; TIRYNS, MIDEA tabs
  6002 p60  ('and concluded') the finding: A DESTRUCTIVE EARTHQUAKE? ... a soft grey UNLIKELY stamp thumps down
  6101 p61  3: the empty hall at Hattusa; a shake runs through it; dust sifts down, nothing to fall
  6102 p61  ('Whatever emptied') the board: an umber thread runs from the earth card to Hattusa and is snipped
  6201 p62  close on the earth card: a label tied under it, 'a contributing cause' / 'not the only one'
  6202 p62  ('So this thread') dotted umber threads to Mycenae and Tiryns; pull back: nowhere else
  6301 p63  a palace on its hill cracks and slumps in one fall (dust, no people)
  6302 p63  ('For that') the rubble left as it is while the days run past (the sun arcing over and over); grass,
            one small house; the cracked earth gives way to pale straw (into FILE 5)

Helpers (ch4_*, also used by ch6): ch4_keys (eased key camera), ch4_shake (camera jolts), ch4_rings (quake rings),
ch4_wind / ch4_spool (a suspect's threads winding back onto its card as a small spool; a spool already there),
ch4_board (the standard earth board, all pre), ch4_defence (the DEFENCE sheet), ch4_print (a photograph print),
ch4_palace (the palace facade in falling pieces), ch4_scissors (a pair of scissors as colour prims), ch4_grey_stamp.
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
from pal import OCHRE, TERRA, STONE, UMBERW, LINEN, SAGE, WOOD, BRICK, PLASTER, DARK, SKYW, GOLDW, DUSK

ink2.RED = np.array(B.VERDIGRIS, np.float32)

ALL = B.SCENES + ('egypt',)
MADDER = [('ugarit', 'solid'), ('egypt', 'solid'), ('pylos', 'dotted')]
DEF_RECT = (560, 640, 935, 915)
INK = (43, 29, 20)
VERD = (62, 138, 120)
EARTHW = (176, 142, 100)
STRAWW = (222, 200, 140)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


# ------------------------------------------------------------------ cameras
def ch4_keys(keys):
    return lambda u: env(u, keys)


def ch4_shake(cam, events):
    """cam (tuple or u -> cam) plus jolts: events [(t, amp_px, dur)]; a decaying two-axis shake"""
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        for t, amp, d in events:
            v = u - t
            if 0 <= v < d:
                e = math.sin(math.pi * min(1.0, v / max(0.05, d * 0.15))) if v < d * 0.15 else math.exp(-3.0 * (v - d * 0.15) / d)
                cx += amp * e * (math.sin(v * 53.0) + 0.5 * math.sin(v * 31.0 + 1.0)) / z
                cy += amp * 0.7 * e * math.sin(v * 47.0 + 2.0) / z
        return (z, cx, cy)
    return c


def ch4_rings(x, y, t0, r1=90.0, n=3, L=50, gap=0.28, life=1.6, w=3.0, sy=0.62):
    """dynamic quake rings at (x, y) from t0: n rings expanding to r1 and fading (ink, flattened)"""
    def dyn(u):
        out = []
        for i in range(n):
            v = u - t0 - i * gap
            if v <= 0 or v >= life:
                continue
            k = v / life
            r = 10 + (r1 - 10) * (1 - (1 - k) ** 2)
            out.append(('s', ell(x, y, r, r * sy, 0, 0), w * (1 - 0.5 * k), 0.85 * (1 - k), L))
        return out
    return dyn


# ------------------------------------------------------------------ thread winding (shared with ch6)
def ch4_spool_prims(n, col, k=1.0, loops=4.0, base=0.0):
    """a small spool of thread wound round card n's thread pin: `loops` turns at full, k 0..1 of them shown"""
    ax, ay = B.card_anchor(n)
    out = []
    m = base + k * loops
    i = 0
    while i < m:
        f = min(1.0, m - i)
        r = 9.0 + 2.4 * i
        P = ell(ax + 0.6 * i, ay + 4 + 0.8 * i, r * 1.2, r * 0.78, 200 + 47 * i, 0)
        out.append(('line', ink2.cut(P, max(0.03, f)), 5.2, col, 1.0, 'thread', 0.35))
        i += 1
    return out


def ch4_spool(sk, n, col=None, loops=4.0):
    """a spool already on card n (pre)"""
    col = col or B.THREAD[n]
    B.add_colour(sk, lambda v, n=n, col=col: ch4_spool_prims(n, col, 1.0, loops), -1000.0, L=56.0)


def ch4_wind(sk, n, ends, t0, dur=1.6, stagger=0.25, loops=4.0, col=None, w=9.0):
    """card n's threads (ends: [(pin key or point, style)]) are there at the shot start and wind back onto the card
    from t0, one after another (stagger s apart), each over dur; a spool grows round the card's pin"""
    col = col or B.THREAD[n]
    a = B.card_anchor(n)
    m = len(ends)
    for i, (b, style) in enumerate(ends):
        P = B.thread_path(a, B._end(b))
        ti = t0 + i * stagger
        sty = 'dotted' if style == 'dotted' else 'thread'

        def fn(v, P=P, ti=ti, sty=sty):
            u = v - 1000.0
            k = B._ease((u - ti) / dur)
            if k >= 1:
                return []
            Q = ink2.cut(P, max(0.01, 1 - k))
            return [('line', Q, w, col, 1.0, sty, 0.55)]
        B.add_colour(sk, fn, -1000.0, L=55.0 + 0.01 * i)
        # the far pin's thread wrap stays a moment, then it is clear

    def spool(v):
        u = v - 1000.0
        tot = 0.0
        for i in range(m):
            tot += B._ease((u - t0 - i * stagger) / dur)
        return ch4_spool_prims(n, col, tot / m, loops) if tot > 0 else []
    B.add_colour(sk, spool, -1000.0, L=56.0)


# ------------------------------------------------------------------ the board
def ch4_board(sk, cards=(1, 2, 3, 4), tag_i=True, defence=True, def_lines=3, ground='earth'):
    """the standard FILE 4 board, all already there: earth ground, every pin, the four cards, tag F (and tag I, the
    DEFENCE sheet with def_lines of its points)"""
    an = B.board(sk, 0, 3, pre=True, ground=ground, pins=ALL, cards=cards)
    B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
    if tag_i:
        B.tag(sk, 'I', 452, 548, pre=True, ang=-0.12)
    if defence:
        ch4_defence(sk, -1.0, pre=True, lines=def_lines)
    return an


DEF_LINES = [('1.', 'lived in, grew'), ('2.', '2018: unlikely'), ('3.', 'cannot empty a city')]


def ch4_defence(sk, t0, pre=False, lines=3, nums_t=None, rect=DEF_RECT, rows=DEF_LINES, head='DEFENCE', L=8.0):
    """the DEFENCE sheet pinned on the board (a paper patch, two pins, heading, numbered points).
    nums_t: time the numerals 1. 2. 3. letter on (default with the heading). Returns the sheet's box."""
    x0, y0, x1, y1 = rect
    rng = np.random.default_rng(66)
    P = _rect(x0, y0, x1, y1) + rng.normal(0, 1.0, (4, 2))
    P = rot(P, ((x0 + x1) / 2, (y0 + y1) / 2), -0.025)
    m0 = B._mark(sk)
    sk.on(L)
    B.add_paper(sk, P, t0, 0.1, L=L, off=(7, 11))
    B._pin_sprite(sk, x0 + 26, y0 + 22, t0 + 0.12, s=0.85, L=72.0)
    B._pin_sprite(sk, x1 - 26, y0 + 16, t0 + 0.18, s=0.85, L=72.0)
    sk.on(L + 0.2)
    cx = (x0 + x1) / 2
    K._text(sk, head, cx, y0 + 62, size=44, track=44 * 0.16, dur=0.3)
    sk.items[-1] = sk.items[-1][:-2] + (t0 + 0.3, 0.3)
    sk.items.append(('s', sk.wobble(seg((cx - 120, y0 + 96), (cx + 120, y0 + 96)), 0.4), 1.6, 0.85, sk.layer, t0 + 0.5, 0.3))
    tn = t0 + 0.6 if nums_t is None else nums_t
    for i in range(3):
        y = y0 + 150 + i * 56
        num, txt = rows[i]
        K._text(sk, num, x0 + 40, y, size=36, anchor='lm', dur=0.15)
        sk.items[-1] = sk.items[-1][:-2] + (tn + 0.25 * i, 0.15)
        if i < lines:
            K._text(sk, txt, x0 + 82, y, size=34, font='serif_i', anchor='lm', dur=0.3)
            sk.items[-1] = sk.items[-1][:-2] + (tn + 0.25 * i + 0.1, 0.3)
    if pre:
        B._make_pre(sk, m0)
    return (x0, y0, x1, y1)


def ch4_scissors(x, y, t_close, ang=-0.9, s=1.0, t_in=0.6, L=80.0):
    """colour prims fn(v) for a pair of scissors at (x, y) (the pivot) that slide in open and snap shut at t_close
    (v is seconds since t_close - t_in)"""
    def blade(side, open_):
        a = ang + side * open_
        tip = np.array([math.cos(a), math.sin(a)])
        nr = np.array([-tip[1], tip[0]]) * side
        L_ = 78 * s
        P = np.array([(0, 0), tip * L_ * 0.55 + nr * 7 * s, tip * L_, tip * L_ * 0.5 - nr * 2 * s])
        back = -tip
        ring = ellpoly(*(back * 46 * s + nr * 10 * s), 16 * s, 12 * s, 18)
        return P, ring, back * 30 * s + nr * 6 * s

    def fn(v):
        if v < 0:
            return []
        k_in = ss(min(1.0, v / t_in))
        w = v - t_in
        open_ = 0.42 if w < 0 else 0.42 * max(0.0, 1 - w / 0.12)
        off = np.array([x, y]) + np.array([60.0, -50.0]) * s * (1 - k_in)
        a = min(1.0, v / 0.2)
        out = []
        for side in (1, -1):
            P, ring, neck = blade(side, open_)
            out.append(('poly', P + off, (176, 178, 176), a, 0.5))
            out.append(('line', _closed(P + off), 2.2 * s, INK, a, 'plain', 0.0))
            out.append(('line', np.vstack([np.array([0.0, 0.0]) + off, neck + off]), 5 * s, INK, a, 'plain', 0.4))
            out.append(('line', _closed(ring + off), 5.5 * s, INK, a, 'plain', 0.4))
        out.append(('poly', ellpoly(off[0], off[1], 4 * s, 4 * s, 10), (150, 150, 150), a, 0.0))
        return out
    return fn


# ------------------------------------------------------------------ photographs
def ch4_print(sk, cx, cy, w, h, ang, t0, pre=False, L=10):
    """a photographic print lying on the ground: white border, an inner picture area that 'develops' (a sepia wash
    fading in). Returns (to_world(px, py), inner half sizes): to_world maps print-local coords (origin at centre)."""
    c, s_ = math.cos(ang), math.sin(ang)

    def tw(P):
        P = np.asarray(P, float)
        return np.stack([cx + P[:, 0] * c - P[:, 1] * s_, cy + P[:, 0] * s_ + P[:, 1] * c], 1)
    sk.on(L - 0.5)
    sk.at(t0)
    outer = tw(_rect(-w / 2, -h / 2, w / 2, h / 2))
    sk.wash(outer + (8, 12), (70, 52, 40), a=0.35, dur=0.3)
    sk.on(L)
    sk.occ(outer, dur=0.2)
    sk.wash(outer, (250, 246, 236), a=0.5, dur=0.2)
    sk.add(_closed(outer), w=1.6, a=0.7, wob=0.2, dur=0.2)
    bw = 24
    inner = tw(_rect(-w / 2 + bw, -h / 2 + bw, w / 2 - bw, h / 2 - bw - 16))
    sk.add(_closed(inner), w=1.4, a=0.6, wob=0.1, dur=0.2)
    sk.wash(inner, (204, 186, 150), a=0.35, dur=1.4, delay=0.15)
    # corner mounts
    for (px, py) in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        sx, sy = (1 if px < 0 else -1), (1 if py < 0 else -1)
        tri = tw([(px, py), (px + sx * 38, py), (px, py + sy * 38)])
        sk.wash(tri, (60, 48, 40), a=0.55, dur=0.2)
    if pre:
        for k in range(len(sk.items)):
            pass
    return tw, (w / 2 - bw, h / 2 - bw - 16)


# ------------------------------------------------------------------ the palace that falls (6301 / 6302)
PAL_GY = 690.0      # the hilltop terrace the palace stands on


def _pal_pieces():
    """the facade as pieces: (poly at rest, colour, pivot, fall target dx, dy, rotation, delay, kind)"""
    gy = PAL_GY
    out = []
    # lower storey: five columns between a base and a beam
    for i, x in enumerate(np.linspace(700, 1220, 5)):
        P = np.array([(x - 15, gy - 10), (x + 15, gy - 10), (x + 19, gy - 180), (x - 19, gy - 180)], float)
        side = -1 if x < 960 else 1
        out.append((P, (176, 92, 70), (x, gy - 10), side * (40 + 20 * i % 3), 0, side * (1.25 + 0.15 * i), 0.18 + 0.05 * i, 'col'))
    # the beam over the columns
    out.append((_rect(660, gy - 214, 1260, gy - 180), (196, 170, 130), (960, gy - 180), 30, 170, 0.12, 0.08, 'beam'))
    # the upper storey: two wall blocks with windows
    out.append((_rect(660, gy - 330, 950, gy - 214), (214, 196, 160), (660, gy - 214), -60, 200, -0.55, 0.0, 'wall'))
    out.append((_rect(970, gy - 330, 1260, gy - 214), (214, 196, 160), (1260, gy - 214), 70, 200, 0.6, 0.04, 'wall'))
    # the roof slab with beam ends
    out.append((_rect(630, gy - 356, 1290, gy - 330), (168, 132, 92), (960, gy - 330), -10, 300, -0.08, 0.1, 'roof'))
    return out


def _pal_state(piece, k):
    """piece polygon at fall progress k (0 standing .. 1 on the ground)"""
    P, col, piv, dx, dy, r, delay, kind = piece
    kk = min(1.0, max(0.0, (k - delay) / (1 - delay)))
    e = kk * kk
    Q = rot(P, piv, r * e) + np.array([dx * e, 0.0])
    # drop: settle so the lowest point rests on the ground
    low = Q[:, 1].max()
    target = PAL_GY + 8 - (P[:, 1].max() - P[:, 1].min()) * 0.0
    Q = Q + np.array([0.0, (target - low) * e])
    return Q


def ch4_palace_items(k, L=30, a=1.0, cracks=0.0):
    """the palace facade at fall progress k (0..1) as dynamic items; cracks 0..1 draws splits before it falls"""
    out = []
    for i, pc in enumerate(_pal_pieces()):
        Q = _pal_state(pc, k)
        P, col, piv, dx, dy, r, delay, kind = pc
        Ll = L + 0.1 * i
        out += [('f', Q, a, Ll), ('w', Q, col, 0.55 * a, Ll), ('s', _closed(Q), 2.6, a, Ll + 0.05)]
        if kind == 'wall':
            # two windows, moving with the block
            c0 = P.mean(0)
            for wx in (-70, 50):
                Wn = _rect(c0[0] + wx - 18, c0[1] - 26, c0[0] + wx + 18, c0[1] + 22)
                Wq = _pal_win(Wn, pc, k)
                out += [('w', Wq, (82, 66, 56), 0.55 * a, Ll + 0.02), ('s', _closed(Wq), 1.8, a, Ll + 0.06)]
        if kind == 'roof':
            for bx in np.arange(650, 1280, 32):
                pt = _pal_pt((bx, PAL_GY - 343), pc, k)
                out.append(('s', _closed(ellpoly(pt[0], pt[1], 6, 6, 10)), 1.6, a, Ll + 0.06))
        if kind == 'col':
            # capital and base bands
            for yy in (PAL_GY - 176, PAL_GY - 14):
                A_ = _pal_pt((P[:, 0].min() - 4, yy), pc, k)
                B_ = _pal_pt((P[:, 0].max() + 4, yy), pc, k)
                out.append(('s', np.array([A_, B_]), 4.0, a, Ll + 0.06))
    if cracks > 0:
        for C in _PAL_CRACKS:
            out.append(('s', ink2.cut(C, max(0.02, min(1.0, cracks))), 2.2, a, L + 2))
    return out


def _pal_pt(p, pc, k):
    P, col, piv, dx, dy, r, delay, kind = pc
    Q0 = P
    Q = _pal_state(pc, k)
    # the same rigid motion applied to one point: solve via the first two vertices
    a0, a1 = Q0[0], Q0[1]
    b0, b1 = Q[0], Q[1]
    ang = math.atan2(*(b1 - b0)[::-1]) - math.atan2(*(a1 - a0)[::-1])
    return rot(np.array([p], float) - a0, (0, 0), ang)[0] + b0


def _pal_win(Wn, pc, k):
    return np.array([_pal_pt(p, pc, k) for p in Wn])


_PAL_CRACKS = [smooth((952, PAL_GY - 356), (944, PAL_GY - 300), (958, PAL_GY - 250), (948, PAL_GY - 214)),
               smooth((760, PAL_GY - 330), (790, PAL_GY - 290), (776, PAL_GY - 250)),
               smooth((1180, PAL_GY - 330), (1150, PAL_GY - 296), (1166, PAL_GY - 258), (1150, PAL_GY - 214))]


def ch4_mapground(sk):
    """cracked earth round a clean sheet of map paper (the paper_map's box), lightly earth-tinted"""
    SB.set_ground(sk, 'earth', pre=True, strength=0.55, x0=-300, width=2520)
    sk.on(0.6)
    sk.at(-1)
    box = _rect(100, 92, 1820, 988)
    sk.wash(box + (8, 12), (70, 52, 40), a=0.3, dur=0.0)
    sk.on(0.7)
    sk.occ(box, dur=0.0)
    sk.wash(box, EARTHW, a=0.12, dur=0.0)
    sk.add(_closed(box), w=1.4, a=0.5, dur=0.0)


def ch4_days(u):
    """days passing (6302): day count at shot time u, speeding up to about 0.7 days a second"""
    return 0.5 + 0.2 * u + 0.05 * u * u if u < 5.0 else 0.5 + 1.0 + 1.25 + 0.7 * (u - 5.0)


def ch4_hill(sk, L=0, pre=True, straw=0.0, seed=12):
    """the hill the palace stands on, mountains behind, the plain below (already drawn)"""
    rng = np.random.default_rng(seed)
    sk.on(L)
    sk.at(-1)
    sk.wash(_rect(-200, -200, 2120, 760), SKYW, a=0.18, dur=0.0)
    xs = np.linspace(-200, 2120, 80)
    mt = 430 - 70 * np.sin(xs / 300 + 0.8) - 40 * np.sin(xs / 120 + 2)
    M = np.stack([xs, mt], 1)
    sk.on(L + 1)
    sk.wash(np.vstack([M, [(2120, 900), (-200, 900)]]), (176, 168, 150), a=0.3, dur=0.0)
    sk.add(M, w=1.6, a=0.45, dur=0.0)
    # the hill
    H_ = smooth((-200, 900), (300, 820), (600, PAL_GY + 12), (960, PAL_GY - 4), (1320, PAL_GY + 12), (1620, 820), (2120, 900))
    sk.on(L + 2)
    sk.wash(np.vstack([H_, [(2120, 1300), (-200, 1300)]]), EARTHW, a=0.42, dur=0.0)
    sk.add(H_, w=2.6, a=0.9, dur=0.0)
    # terrace wall line under the palace
    sk.add(seg((600, PAL_GY + 12), (1320, PAL_GY + 12)), w=2.0, a=0.6, dur=0.0)
    for k in range(18):
        x = rng.uniform(-150, 2050)
        y = 900 + rng.uniform(20, 150)
        sk.add(arc(x, y, 12, 6, 180, 360), w=1.4, a=0.5, dur=0.0)


# ------------------------------------------------------------------ the shots
def shots(TM):
    S_ = []
    BS = B.BoardShot

    def T(k, ph):
        return TM.w(k, ph) - 0.25

    S_.append(B.file_shot(TM.card_start(55), 4))

    # 5501 ---------------------------------------------------------------- the cracked lintel
    t5502 = T(55, 'The eastern')

    def d5501(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.55, x0=-300, width=2520)
        LX, LY, LS = 1080, 470, 2.3
        sk.on(20)
        sk.at(0.05)
        i0 = len(sk.items)
        B.lintel(sk, LX, LY, s=LS)
        sk.squeeze(i0, 0.05, 1.5)
        # 'does not travel by ship': a small prow, struck out
        tsh = S.t(TM.w(55, 'travel by ship'))
        sk.on(22)
        sk.at(tsh - 0.1)
        i1 = len(sk.items)
        B.prow(sk, 420, 500, s=0.95)
        sk.squeeze(i1, tsh - 0.1, tsh + 0.55)
        sk.on(24)
        sk.at(S.t(TM.we(55, 'ship')) - 0.05)
        sk.add(seg((290, 600), (560, 380)), w=7.0, a=0.95, wob=0.8, dur=0.25)
        sk.add(seg((300, 390), (556, 596)), w=7.0, a=0.95, wob=0.8, dur=0.25)
        # cracks run out of the lintel's ground line across the earth
        rng = np.random.default_rng(55)
        sk.on(18)
        gy = LY + 92 * LS
        roots = [(LX - 10, gy), (LX + 60, gy), (LX - 150, gy)]
        tc = 1.4
        for j, (rx, ry) in enumerate(roots):
            for b in range(2):
                ang = math.radians(rng.uniform(20, 160)) if b else math.radians(90 + rng.uniform(-30, 30))
                pts = [(rx, ry)]
                x, y = rx, ry
                for st in range(9):
                    ang += rng.normal(0, 0.35)
                    x += math.cos(ang) * rng.uniform(50, 90)
                    y += abs(math.sin(ang)) * rng.uniform(30, 70) + 6
                    pts.append((x, y))
                P = np.array(pts)
                sk.at(tc + 0.18 * (j * 3 + b))
                sk.add(P, w=2.4, a=0.75, wob=0.8, dur=1.4)
                # a side branch
                q = P[4]
                br = np.array([q, q + (rng.uniform(-90, 90), rng.uniform(40, 90)), q + (rng.uniform(-160, 160), rng.uniform(90, 160))])
                sk.at(tc + 0.6 + 0.18 * (j * 3 + b))
                sk.add(smooth(*br), w=1.6, a=0.65, wob=1.0, dur=0.8)
        S.cam = myth.drift(1.0, (960, 540), 1.1, (900, 560), S.dur)
    S_.append(Shot(TM.card_end(55), d5501, '5501 the cracked lintel: not by ship', seed=5501))

    # 5502 ---------------------------------------------------------------- the plates grind; Greece and Turkey shake
    t5601 = TM.ps(56) - 0.25

    def d5502(S):
        sk = S.sk
        ch4_mapground(sk)
        m = B.paper_map(sk, 0, 2.0, pre=True)
        pr = m['P']
        tp = S.t(TM.w(55, 'plates'))
        tg = S.t(TM.w(55, 'grind together'))
        B.fault_lines(sk, m, tp - 0.3, 2.6, keys=('hellenic', 'corinth', 'naf', 'cyprus', 'eaf', 'dst'))
        # plate arrows (ink) and names
        sk.on(6)
        arrows = [((24.4, 31.6), (24.4, 33.6), 'African plate', (24.4, 31.2), 'mm'),
                  ((36.2, 39.75), (33.0, 39.75), 'Anatolian plate', (36.5, 39.0), 'lm'),
                  ((39.6, 33.2), (38.5, 35.0), 'Arabian plate', (40.2, 32.7), 'mm')]
        for i, (a, b, name, lp, anc) in enumerate(arrows):
            pa, pb = np.array(pr(*a)), np.array(pr(*b))
            sk.at(tg - 0.1 + 0.25 * i)
            P = seg(pa, pb, 20)
            sk.add(P, w=7.0, a=0.95, wob=0.4, dur=0.45)
            d = (pb - pa) / np.hypot(*(pb - pa))
            nr = np.array([-d[1], d[0]])
            sk.inkfill(np.array([pb + d * 26, pb - d * 6 + nr * 20, pb - d * 6 - nr * 20]), dur=0.1)
            lx, ly = pr(*lp)
            K._halo(sk, name, lx, ly + 34, 40, 'serif_i', anc)
            K._text(sk, name, lx, ly + 34, size=40, font='serif_i', anchor=anc, dur=0.3)
        # quake rings: often, then once very badly
        ts = S.t(TM.w(55, 'shake often'))
        tb = S.t(TM.w(55, 'very badly'))
        spots = [(22.9, 38.0), (26.6, 38.5), (29.6, 40.5), (24.6, 35.4), (32.8, 40.4), (21.5, 37.4)]
        dyns = []
        for i, (lo, la) in enumerate(spots):
            x, y = pr(lo, la)
            dyns.append(ch4_rings(x, y, ts - 0.2 + 0.28 * i, r1=80, n=2, L=40, life=1.4, w=3.6))
        bx, by = pr(28.2, 39.4)
        dyns.append(ch4_rings(bx, by, tb - 0.1, r1=260, n=4, L=40, life=2.2, w=4.5, gap=0.22))
        S.dyn = lambda u: [it for f in dyns for it in f(u)]
        base = ch4_keys([(0.0, (1.02, 960, 540)), (tp, (1.06, 940, 520)), (tg + 1.0, (1.12, 920, 480)),
                         (S.dur, (1.2, 900, 470))])
        ev = [(ts - 0.2 + 0.28 * i, 2.5, 0.6) for i in range(len(spots))] + [(tb - 0.1, 14.0, 1.6)]
        S.cam = ch4_shake(base, ev)
    S_.append(BS(t5502, d5502, '5502 the plates grind; Greece and Turkey shake', seed=5502))

    # 5601 ---------------------------------------------------------------- Nur and Cline, 2000: an earthquake storm
    t5602 = T(56, 'a run of')

    def d5601(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.55, x0=-300, width=2520)
        # a journal page lying on the ground
        px0, py0, px1, py1 = 250, 150, 1000, 950
        page = rot(_rect(px0, py0, px1, py1), ((px0 + px1) / 2, (py0 + py1) / 2), -0.03)
        sk.on(4)
        sk.at(0.0)
        sk.wash(page + (10, 14), (70, 52, 40), a=0.3, dur=0.3)
        sk.on(5)
        sk.occ(page, dur=0.25)
        sk.wash(page, (250, 244, 230), a=0.4, dur=0.25)
        sk.add(_closed(page), w=1.6, a=0.75, wob=0.3, dur=0.3)
        for yy in np.arange(py0 + 520, py1 - 60, 34):
            ln = seg((px0 + 70, yy + (yy - 550) * 0.0), (px1 - 70 - (60 if int(yy) % 3 == 0 else 0), yy))
            sk.items.append(('s', sk.wobble(rot(ln, ((px0 + px1) / 2, (py0 + py1) / 2), -0.03), 0.3), 1.2, 0.3, 5.5, 0.4 + (yy - py0) * 0.0012, 0.2))
        sk.on(6)
        t2k = S.t(TM.w(56, 'two thousand'))
        K._text(sk, '2000', 625, 270, size=110, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (t2k - 0.1, 0.4)
        sk.items.append(('s', sk.wobble(seg((470, 340), (780, 340)), 0.4), 2.0, 0.85, 6, t2k + 0.3, 0.3))
        for (nm, role, y, ph) in (('AMOS NUR', 'geophysicist', 430, 'Amos Nur'), ('ERIC CLINE', 'archaeologist', 560, 'Eric Cline')):
            tt = S.t(TM.w(56, ph))
            K._text(sk, nm, 625, y, size=58, track=58 * 0.14, dur=0.3)
            sk.items[-1] = sk.items[-1][:-2] + (tt - 0.15, 0.3)
            K._text(sk, role, 625, y + 52, size=40, font='serif_i', dur=0.3)
            sk.items[-1] = sk.items[-1][:-2] + (tt + 0.1, 0.3)
        # the idea: EARTHQUAKE STORM, with a jagged line under it
        te = S.t(TM.w(56, 'earthquake storm'))
        sk.on(8)
        K._text(sk, 'EARTHQUAKE', 1430, 430, size=92, track=92 * 0.12, dur=0.35)
        sk.items[-1] = sk.items[-1][:-2] + (te - 0.15, 0.35)
        K._text(sk, 'STORM', 1430, 545, size=92, track=92 * 0.12, dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (te + 0.25, 0.3)
        xs = np.linspace(1150, 1710, 70)
        rng = np.random.default_rng(3)
        amp = 6 + 28 * np.exp(-((xs - 1430) / 130) ** 2)
        sg = np.stack([xs, 640 + amp * np.sin(xs * 0.55) * rng.uniform(0.6, 1.0, len(xs))], 1)
        sk.items.append(('r', sg, 3.2, 0.95, 8, te + 0.5, 0.8))
        S.cam = ch4_keys([(0.0, (1.25, 640, 440)), (S.t(TM.w(56, 'Eric Cline')), (1.2, 680, 500)),
                          (te - 0.4, (1.0, 960, 520)), (S.dur, (1.08, 1180, 500))])
    S_.append(Shot(t5601, d5601, '5601 2000: Nur and Cline, an earthquake storm', seed=5601))

    # 5602 ---------------------------------------------------------------- fault passes strain to fault
    t5701 = TM.ps(57) - 0.25
    ORDER = ('hellenic', 'corinth', 'naf', 'cyprus', 'eaf', 'dst')

    def d5602(S):
        sk = S.sk
        ch4_mapground(sk)
        m = B.paper_map(sk, 0, 2.0, pre=True)
        pr = m['P']
        t0 = 0.3
        t1 = S.t(TM.we(56, 'the next')) - 0.3
        per = (t1 - t0) / len(ORDER)
        B.fault_lines(sk, m, t0, per * len(ORDER), keys=ORDER)
        # ripple: from the end of each fault a ring expands, its centre running to the start of the next
        ends = []
        for k in ORDER:
            P = smooth(*[pr(*p) for p in B.FAULTS[k]])
            ends.append((P[0], P[-1]))
        dyns = []
        for i in range(len(ORDER)):
            a = ends[i][1] if i == 0 else ends[i][1]
            mid = ends[i][0] * 0.5 + ends[i][1] * 0.5
            dyns.append(ch4_rings(mid[0], mid[1], t0 + i * per + per * 0.5, r1=120, n=2, L=40, life=1.3, w=3.4))

        def runner(u):
            out = []
            for i in range(len(ORDER) - 1):
                v = (u - (t0 + (i + 0.72) * per)) / (per * 0.4)
                if 0 < v < 1:
                    p = ends[i][1] + (ends[i + 1][0] - ends[i][1]) * ss(v)
                    out.append(('w', ellpoly(p[0], p[1], 30, 22, 16), (214, 150, 70), 0.55 * math.sin(math.pi * v), 41))
                    D = ink2.cut(seg(ends[i][1], ends[i + 1][0], 30), max(0.02, ss(v)))
                    out.append(('s', D, 2.0, 0.5 * math.sin(math.pi * v), 41))
            return out
        # fifty years: a bar filling along the bottom of the map
        bx0, bx1, by = 330, 1000, 905
        sk.on(7)
        sk.at(0.2)
        K._halo(sk, 'about 1225 BCE', bx0, by - 40, 36, 'serif_i', 'lm', pad=8)
        K._halo(sk, 'about 1175 BCE', bx1, by - 40, 36, 'serif_i', 'rm', pad=8)
        sk.occ(_rect(bx0 - 6, by - 14, bx1 + 6, by + 14), dur=0.2)
        sk.add(_closed(_rect(bx0, by - 10, bx1, by + 10)), w=2.0, a=0.9, dur=0.3)
        K._text(sk, 'about 1225 BCE', bx0, by - 40, size=36, font='serif_i', anchor='lm', dur=0.3)
        K._text(sk, 'about 1175 BCE', bx1, by - 40, size=36, font='serif_i', anchor='rm', dur=0.3)
        ty = S.t(TM.w(56, 'fifty years'))

        def bar(u):
            k = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
            if k <= 0:
                return []
            x = bx0 + (bx1 - bx0) * k
            return [('w', _rect(bx0 + 2, by - 8, x, by + 8), (176, 112, 60), 0.75, 7.5)]
        sk.on(7.6)
        K._halo(sk, 'about fifty years', (bx0 + bx1) / 2, by + 44, 40, 'serif_i', 'mm', pad=8)
        K._text(sk, 'about fifty years', (bx0 + bx1) / 2, by + 44, size=40, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (ty - 0.1, 0.3)
        S.dyn = lambda u: [it for f in dyns for it in f(u)] + runner(u) + bar(u)
        S.cam = ch4_keys([(0.0, (1.28, 720, 560)), (t0 + 2 * per, (1.2, 900, 500)), (t0 + 4 * per, (1.12, 1100, 520)),
                          (S.dur, (1.02, 960, 545))])
    S_.append(BS(t5602, d5602, '5602 each fault passes its strain on', seed=5602))

    # 5701 ---------------------------------------------------------------- the photographs
    t5801 = TM.ps(58) - 0.25

    def d5701(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.6, x0=-300, width=3500)
        tw_ = S.t(TM.w(57, 'walls that lean'))
        tst = S.t(TM.w(57, 'stones knocked'))
        tm = S.t(TM.w(57, 'and at Mycenae'))
        th = S.t(TM.w(57, 'human remains'))
        # print 1: a wall bulging outward
        to1, (hw, hh) = ch4_print(sk, 600, 520, 640, 500, -0.04, 0.15, L=10)
        sk.on(11)
        # a wall of block courses, distorted: it leans to the right and its face bellies out (a dashed straight
        # edge beside it shows where it should run)
        X0, X1, Y0, Y1 = -hw + 40, hw - 150, -hh + 24, hh - 10

        def dist(P):
            P = np.asarray(P, float)
            fy = (Y1 - P[:, 1]) / (Y1 - Y0)           # 0 at the foot, 1 at the top
            fx = (P[:, 0] - X0) / (X1 - X0)
            dx = 34 * fy + 58 * np.sin(np.pi * fy) * fx ** 1.5
            dy = 10 * np.sin(np.pi * fx) * np.sin(np.pi * fy)
            return np.stack([P[:, 0] + dx, P[:, 1] + dy], 1)
        t_in = 0.7
        outline = np.vstack([seg((X0, Y1), (X0, Y0), 20), seg((X0, Y0), (X1, Y0), 20), seg((X1, Y0), (X1, Y1), 30),
                             seg((X1, Y1), (X0, Y1), 20)])
        sk.at(t_in)
        sk.wash(to1(dist(outline)), (190, 176, 150), a=0.45, dur=1.6)
        sk.add(to1(dist(outline)), w=2.6, a=0.95, wob=0.4, dur=1.2)
        rows = 6
        rng = np.random.default_rng(11)
        for r in range(1, rows):
            yy = Y0 + r * (Y1 - Y0) / rows
            sk.at(t_in + 0.9 + 0.12 * r)
            sk.add(to1(dist(seg((X0, yy), (X1, yy), 30))), w=1.8, a=0.85, wob=0.4, dur=0.3)
        for r in range(rows):
            ya, yb = Y0 + r * (Y1 - Y0) / rows, Y0 + (r + 1) * (Y1 - Y0) / rows
            x = X0 + rng.uniform(20, 70)
            while x < X1 - 30:
                sk.at(t_in + 1.5 + 0.06 * r)
                sk.add(to1(dist(seg((x, ya), (x, yb), 6))), w=1.5, a=0.7, wob=0.3, dur=0.1)
                x += rng.uniform(70, 115)
        # where the face should run: a dashed straight edge from the foot
        P = to1(seg((X1, Y1), (X1, Y0 - 10), 300))
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for s0 in np.arange(0, d[-1], 22):
            mk = (d >= s0) & (d <= s0 + 11)
            if mk.sum() >= 2:
                sk.items.append(('s', P[mk], 2.0, 0.7, 11, tw_ - 0.2 + 0.5 * s0 / d[-1], 0.05))
        sk.on(11.5)
        p_ = to1(np.array([(hw - 120, hh + 24)]))[0]
        K._text(sk, 'leans, bulges', p_[0], p_[1], size=36, font='serif_i', dur=0.2)
        sk.items[-1] = sk.items[-1][:-2] + (tw_ + 0.3, 0.2)
        # print 2: stones knocked out of line
        to2, (hw2, hh2) = ch4_print(sk, 1420, 580, 640, 500, 0.05, tst - 0.6, L=12)
        sk.on(13)
        bw_ = 120
        for r in range(3):
            y0_ = -hh2 + 40 + r * 120
            off = 0 if r % 2 == 0 else 60
            for c in range(5):
                x0_ = -hw2 + 20 + off + c * bw_ - (60 if r % 2 else 0)
                dx, dy, ang = 0, 0, 0.0
                if r == 1 and c == 2:
                    dx, dy, ang = 46, 18, 0.12
                if r == 2 and c == 3:
                    dx, dy, ang = -22, 10, -0.06
                Bk = _rect(max(-hw2 + 6, x0_ + 4), y0_ + 4, min(hw2 - 6, x0_ + bw_ - 4), y0_ + 112)
                Bk = rot(Bk, Bk.mean(0), ang) + (dx, dy)
                sk.at(tst - 0.2 + 0.05 * (r * 5 + c))
                sk.wash(to2(Bk), (190, 176, 150), a=0.45, dur=0.3)
                sk.add(to2(_closed(Bk)), w=2.0, a=0.9, wob=0.4, dur=0.12)
        sk.at(tst + 0.9)
        sk.add(to2(seg((-hw2 + 10, -hh2 + 160), (hw2 - 10, -hh2 + 160), 20)), w=1.2, a=0.6, wob=0.2, dur=0.3)
        K._text(sk, 'out of line', *to2(np.array([(hw2 - 100, hh2 + 24)]))[0], size=36, font='serif_i', dur=0.2)
        sk.items[-1] = sk.items[-1][:-2] + (tst + 0.6, 0.2)
        # print 3: the trench plan: fallen blocks, a find label (no bodies drawn)
        to3, (hw3, hh3) = ch4_print(sk, 2250, 520, 660, 520, -0.03, tm - 0.6, L=14)
        sk.on(15)
        for gx in np.arange(-hw3 + 10, hw3, 90):
            sk.at(tm - 0.2)
            sk.add(to3(seg((gx, -hh3 + 6), (gx, hh3 - 6), 12)), w=1.0, a=0.35, wob=0.1, dur=0.2)
        for gy in np.arange(-hh3 + 10, hh3, 90):
            sk.add(to3(seg((-hw3 + 6, gy), (hw3 - 6, gy), 12)), w=1.0, a=0.35, wob=0.1, dur=0.2)
        sk.at(tm)
        sk.add(to3(np.array([(-hw3 + 20, -60), (hw3 - 20, -90)])), w=3.0, a=0.9, wob=0.6, dur=0.4)
        rng = np.random.default_rng(31)
        blocks = [(-140, 10, 0.3), (-40, 40, -0.2), (60, 0, 0.5), (150, 50, 0.1), (-90, 110, -0.4), (40, 120, 0.25)]
        for i, (bx, by, ba) in enumerate(blocks):
            Bk = rot(_rect(bx - 48, by - 30, bx + 48, by + 30) + rng.normal(0, 4, (4, 2)), (bx, by), ba)
            sk.at(tm + 0.25 + 0.1 * i)
            sk.wash(to3(Bk), (176, 164, 144), a=0.5, dur=0.3)
            sk.add(to3(_closed(Bk)), w=2.2, a=0.95, wob=0.3, dur=0.15)
            sk.hatch(to3(Bk), ang=40, sp=10, w=1.0, a=0.35, total=0.15)
        # place names under the print, as named
        for nm, ph, xo in (('MYCENAE', 'Mycenae', -230), ('TIRYNS', 'Tiryns', 0), ('MIDEA', 'Midea', 230)):
            tt = S.t(TM.w(57, ph))
            p = to3(np.array([(xo, hh3 + 70)]))[0]
            sk.on(16)
            K._halo(sk, nm, p[0], p[1], 40, 'serif', 'mm', track=40 * 0.14, pad=8)
            K._text(sk, nm, p[0], p[1], size=40, track=40 * 0.14, dur=0.15)
            sk.items[-1] = sk.items[-1][:-2] + (tt - 0.1, 0.15)
            sk.items[-2] = sk.items[-2][:-2] + (tt - 0.15, 0.1)
        # the find: a small flag and a label, nothing drawn under the stones
        sk.on(16)
        fp = to3(np.array([(10, 70)]))[0]
        lp = to3(np.array([(-hw3 + 150, -hh3 + 60)]))[0]
        sk.at(th - 0.1)
        sk.add(seg(fp, fp + (0, -54)), w=2.4, a=0.95, dur=0.12)
        sk.redfill(np.array([fp + (0, -54), fp + (30, -44), fp + (0, -34)]), dur=0.1)
        sk.add(quad(fp + (-6, -40), (fp + lp) / 2 + (0, 30), lp + (20, 30)), w=1.4, a=0.75, dur=0.3)
        K._halo(sk, 'human remains', lp[0], lp[1], 38, 'serif_i', 'mm', pad=8)
        K._text(sk, 'human remains', lp[0], lp[1], size=38, font='serif_i', dur=0.25)
        sk.items[-1] = sk.items[-1][:-2] + (th, 0.25)
        K._halo(sk, 'under fallen stone', lp[0], lp[1] + 40, 34, 'serif_i', 'mm', pad=6)
        K._text(sk, 'under fallen stone', lp[0], lp[1] + 40, size=34, font='serif_i', dur=0.25)
        sk.items[-1] = sk.items[-1][:-2] + (th + 0.5, 0.25)
        S.cam = ch4_keys([(0.0, (1.3, 610, 520)), (tw_ + 1.0, (1.2, 640, 540)), (tst - 0.3, (1.18, 1400, 570)),
                          (tm - 0.4, (1.16, 2200, 530)), (th, (1.22, 2220, 520)), (S.dur, (1.3, 2240, 520))])
    S_.append(Shot(t5701, d5701, '5701 the photographs: walls, stones, a trench', seed=5701))

    # 5801 ---------------------------------------------------------------- Exhibit I: the plumb line
    t5802 = T(58, 'Now let the')
    WX, WY, WS, TILT = 760, 900, 1.65, -6.5

    def d5801(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.55, x0=-300, width=2520)
        an = PB.plumb_wall(sk, WX, WY, s=WS, t0=0.0, dur=0.8, layer=30, tilt=TILT, line=False)
        te = S.t(TM.w(58, 'Exhibit'))
        tl = S.t(TM.w(58, 'leaning'))
        tpl = S.t(TM.w(58, 'plumb line'))
        # the wall's leaning top right corner
        Wd, Hw = 260, 300
        tr = rot(np.array([(Wd / 2, -Hw)]), (Wd / 2, 0), math.radians(-TILT))[0]
        top = np.array([WX + tr[0] * WS, WY + tr[1] * WS])
        foot = np.array([WX + Wd / 2 * WS, WY])
        tag_at = an['tag']
        B.tag(sk, 'I', tag_at[0] - 120, tag_at[1] + 60, t0=te - 0.1, tie=tag_at, s=1.25, dur=1.0)
        # 'out of true': where an upright wall's face would stand, a dashed pencil line from the foot
        sk.on(40)
        P = seg(foot, (foot[0], top[1]), 300)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for s0 in np.arange(0, d[-1], 26):
            mk = (d >= s0) & (d <= s0 + 13)
            if mk.sum() >= 2:
                sk.items.append(('s', P[mk], 1.8, 0.6, 40, tl + 0.5 * s0 / d[-1], 0.05))
        sk.at(tl + 0.6)
        K._text(sk, 'out of true', foot[0] + 150, (top[1] + foot[1]) / 2, size=44, font='serif_i', anchor='lm', dur=0.3)
        # the plumb bob drops from the top corner and settles
        bob_y = WY - 40

        def plumb(u):
            if u < tpl - 0.2:
                return []
            v = u - tpl + 0.2
            k = min(1.0, v / 0.55)
            e = 1 - (1 - k) ** 3
            y = top[1] + (bob_y - top[1]) * e
            sw = 0.04 * math.exp(-2.5 * max(0.0, v - 0.55)) * math.sin(6 * max(0.0, v - 0.55)) if v > 0.55 else 0.0
            x = top[0] + (y - top[1]) * sw
            bob = np.array([(x - 12, y - 26), (x + 12, y - 26), (x, y + 8)])
            return [('s', np.array([top, (x, y - 26)]), 1.8, 1.0, 45),
                    ('w', bob, (190, 150, 80), 0.8, 45), ('s', _closed(bob), 2.0, 1.0, 45.1)]
        # the gap between line and wall, washed verdigris, and an arc
        sk.on(41)
        sk.at(tpl + 0.8)
        wedge = np.array([top, (top[0], bob_y - 26), foot + (0, -2)])
        sk.wash(wedge, VERD, a=0.35, dur=0.6)
        sk.red(arc(top[0], top[1], 150, 150, 90, 90 + TILT * 1.0 + 1, 12), w=3.0, dur=0.3)
        S.dyn = plumb
        S.cam = ch4_keys([(0.0, (1.1, 820, 600)), (te + 1.2, (1.14, 800, 620)), (tl, (1.18, 830, 610)),
                          (tpl, (1.25, 860, 640)), (S.dur, (1.35, 880, 660))])
    S_.append(B.BoardShot(TM.ps(58) - 0.25, d5801, '5801 Exhibit I: a wall out of true, the plumb line', seed=5801))

    # 5802 ---------------------------------------------------------------- the board: ships' threads wound back; DEFENCE
    t5901 = TM.ps(59) - 0.25

    def d5802(S):
        sk = S.sk
        ch4_board(sk, tag_i=False, defence=False)
        ch4_wind(sk, 1, MADDER, 0.3, dur=1.3, stagger=0.3)
        B.tag(sk, 'I', 452, 548, t0=0.15, ang=-0.12)
        td = S.t(TM.w(58, 'defence'))
        tt = S.t(TM.w(58, 'three good'))
        ch4_defence(sk, td - 0.3, lines=0, nums_t=tt - 0.1)
        S.cam = ch4_keys([(0.0, (1.55, 420, 420)), (1.8, (1.45, 460, 520)), (td - 0.3, (1.5, 640, 700)),
                          (S.dur, (1.75, 740, 770))])
    S_.append(BS(t5802, d5802, '5802 the board: ships wound back, the defence', seed=5802))

    # 5901 ---------------------------------------------------------------- 1. not abandoned: the clear-up
    t5902 = T(59, 'People cleared')

    def d5901(S):
        sk = S.sk
        an = SB.set_citadel(sk, 'gate', pre=True, state='after')
        gx, gy = an['gate']

        def dyn(u):
            out = []
            s = an['fig_s'](gx) if 'fig_s' in an else 0.8
            s = min(s, 0.9)
            out += CB.walk_items('porter', u, gx - 330, gy + 40, s * 0.95, 1, speed=46, L=60, held='basket')
            out += CB.walk_items('porter', u + 1.3, gx + 120, gy + 70, s, 1, speed=40, L=60.2, held='basket')
            out += CB.walk_items('refugee_woman', u + 0.5, gx + 460, gy + 30, s * 0.9, -1, speed=30, L=59.8)
            return out
        S.dyn = dyn
        sk.on(80)
        K.caption(sk, '1.  not abandoned', x=250, y=950, safe=False, t0=S.t(TM.w(59, 'not abandoned')) - 0.2, dur=0.4)
        S.cam = myth.drift(1.08, (960, 560), 1.16, (1000, 600), S.dur)
    S_.append(Shot(TM.ps(59) - 0.25, d5901, '5901 1: cleared up and stayed', seed=5901))

    # 5902 ---------------------------------------------------------------- Tiryns: the lower town grew
    t6001 = TM.ps(60) - 0.25

    def d5902(S):
        sk = S.sk
        an = SB.set_citadel(sk, 'wide', pre=True, state='after')
        tt = S.t(TM.w(59, 'at Tiryns'))
        tg = S.t(TM.w(59, 'actually grew'))
        rng = np.random.default_rng(59)
        houses = []
        while len(houses) < 24:
            x = rng.normal(820, 380)
            y = rng.uniform(800, 1020)
            if not (80 < x < 1840):
                continue
            if any(abs(x - hx_) < 95 and abs(y - hy_) < 60 for hx_, hy_ in houses):
                continue
            houses.append((x, y))
        houses.sort(key=lambda p: p[1])
        sk.on(30)
        t0, t1 = tt - 0.2, S.dur - 0.8
        for i, (x, y) in enumerate(houses):
            s = 0.9 + (y - 800) / 220 * 0.6
            w, h = 70 * s, 44 * s
            sk.at(t0 + (t1 - t0) * (i / len(houses)) ** 0.8)
            body = _rect(x - w / 2, y - h, x + w / 2, y)
            roof = _rect(x - w / 2 - 6 * s, y - h - 9 * s, x + w / 2 + 6 * s, y - h)
            sk.occ(np.vstack([roof[:2], body[2:]]), dur=0.1)
            sk.wash(body, (226, 210, 176), a=0.55, dur=0.2)
            sk.wash(roof, (168, 132, 92), a=0.6, dur=0.2)
            sk.add(_closed(body), w=1.8, a=0.9, wob=0.3, dur=0.15)
            sk.add(_closed(roof), w=1.8, a=0.9, wob=0.3, dur=0.12)
            sk.add(_closed(_rect(x - 6 * s, y - 22 * s, x + 6 * s, y)), w=1.4, a=0.8, dur=0.06)
        # the tally slip
        sk.on(70)
        sx0, sy0 = 1340, 140
        sk.at(tt - 0.1)
        sk.wash(_rect(sx0 + 8, sy0 + 10, sx0 + 438, sy0 + 210), (70, 52, 40), a=0.3, dur=0.2)
        sk.occ(_rect(sx0, sy0, sx0 + 430, sy0 + 200), dur=0.2)
        sk.add(_closed(_rect(sx0, sy0, sx0 + 430, sy0 + 200)), w=1.6, a=0.8, dur=0.2)
        K._text(sk, 'TIRYNS', sx0 + 215, sy0 + 48, size=44, track=44 * 0.14, dur=0.2)
        K._text(sk, 'the lower town grew', sx0 + 215, sy0 + 94, size=38, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tg - 0.1, 0.3)
        for i in range(len(houses)):
            g, r = divmod(i, 5)
            x = sx0 + 40 + g * 70 + r * 11
            tt_ = t0 + (t1 - t0) * (i / len(houses)) ** 0.8
            if r == 4:
                sk.items.append(('s', sk.wobble(seg((x - 50, sy0 + 172), (x + 6, sy0 + 134)), 0.3), 2.2, 0.9, 70.5, tt_ + 0.1, 0.1))
            else:
                sk.items.append(('s', sk.wobble(seg((x, sy0 + 130), (x, sy0 + 176)), 0.3), 2.2, 0.9, 70.5, tt_ + 0.1, 0.08))

        def smoke(u):
            out = []
            for j, (x, y) in enumerate(houses[:: 3]):
                st = t0 + (t1 - t0) * ((3 * j) / len(houses)) ** 0.8 + 0.6
                if u < st:
                    continue
                for q in range(2):
                    v = ((u - st) * 0.3 + q / 2) % 1.0
                    yy = y - 40 - v * 160
                    out.append(('w', ellpoly(x + 14 + 20 * math.sin(v * 5 + j), yy, 10 + 22 * v, 8 + 16 * v, 12),
                                (200, 196, 188), 0.3 * (1 - v), 31))
            return out
        S.dyn = smoke
        S.cam = ch4_keys([(0.0, (1.0, 960, 540)), (tt, (1.03, 960, 560)), (S.dur, (1.08, 930, 600))])
    S_.append(Shot(t5902, d5902, '5902 Tiryns: the lower town grew', seed=5902))

    # 6001 ---------------------------------------------------------------- 2. the 2018 model
    t6002 = T(60, 'and concluded')
    PNL = (300, 150, 1620, 880)

    def ch4_panel(sk, pre=True):
        x0, y0, x1, y1 = PNL
        sk.on(4)
        sk.at(-1 if pre else 0)
        sk.wash(_rect(x0 + 10, y0 + 14, x1 + 10, y1 + 14), (70, 52, 40), a=0.3, dur=0.2)
        sk.on(5)
        sk.occ(_rect(x0, y0, x1, y1), dur=0.2)
        sk.wash(_rect(x0, y0, x1, y1), (236, 232, 220), a=0.5, dur=0.2)
        sk.add(_closed(_rect(x0, y0, x1, y1)), w=2.4, a=0.9, dur=0.3)
        sk.add(_closed(_rect(x0 + 18, y0 + 18, x1 - 18, y1 - 18)), w=1.2, a=0.5, dur=0.3)
        for gx in np.arange(x0 + 60, x1 - 40, 60):
            sk.add(seg((gx, y0 + 20), (gx, y1 - 20), 10), w=0.8, a=0.18, dur=0.05)
        for gy in np.arange(y0 + 60, y1 - 40, 60):
            sk.add(seg((x0 + 20, gy), (x1 - 20, gy), 10), w=0.8, a=0.18, dur=0.05)

    def d6001(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.5, x0=-300, width=2520)
        ch4_panel(sk)
        myth.predrawn(sk, 0)
        x0, y0, x1, y1 = PNL
        t18 = S.t(TM.w(60, 'twenty eighteen'))
        tre = S.t(TM.w(60, 're-examined'))
        tti = S.t(TM.w(60, 'Tiryns and'))
        tmi = S.t(TM.w(60, 'Midea'))
        tmo = S.t(TM.w(60, 'modern methods'))
        sk.on(8)
        K._text(sk, '2018', x0 + 60, y0 + 70, size=60, anchor='lm', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (t18 - 0.15, 0.3)
        K._text(sk, 'model of the walls', x0 + 220, y0 + 74, size=38, font='serif_i', anchor='lm', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tre, 0.3)
        # tabs
        for nm, tt, xx in (('TIRYNS', tti, x1 - 360), ('MIDEA', tmi, x1 - 160)):
            sk.on(9)
            sk.at(tt - 0.1)
            sk.occ(_rect(xx - 90, y0 + 40, xx + 90, y0 + 100), dur=0.1)
            sk.add(_closed(_rect(xx - 90, y0 + 40, xx + 90, y0 + 100)), w=1.8, a=0.9, dur=0.15)
            K._text(sk, nm, xx, y0 + 72, size=36, track=36 * 0.14, dur=0.15)
        # the wall model (dynamic: a mesh that sways a little as the force arrows test it)
        cx, base, Wd, Hh = 860, 700, 520, 360

        def wall(u):
            if u < tre - 0.3:
                return []
            k = min(1.0, (u - tre + 0.3) / 0.8)
            test = max(0.0, u - tmo + 0.3)
            sway = 10 * math.sin(test * 7.0) * math.exp(-0.15 * test) if test > 0 else 0.0
            out = []
            n_c, n_r = 8, 6
            for r in range(n_r + 1):
                f = r / n_r
                y = base - Hh * f
                xa = cx - Wd / 2 + sway * f
                xb = cx + Wd / 2 + sway * f
                P = ink2.cut(seg((xa, y), (xb, y), 20), max(0.02, min(1.0, k * 1.4 - f * 0.4)))
                out.append(('s', P, 1.6 if 0 < r < n_r else 2.6, 0.9, 10))
            for c in range(n_c + 1):
                x = cx - Wd / 2 + Wd * c / n_c
                P = np.array([(x, base), (x + sway, base - Hh)])
                P = ink2.cut(seg(P[0], P[1], 20), max(0.02, min(1.0, k)))
                out.append(('s', P, 1.6 if 0 < c < n_c else 2.6, 0.9, 10))
            # diagonals of the mesh, every other cell
            if k >= 1:
                for r in range(n_r):
                    for c in range(n_c):
                        if (r + c) % 2:
                            continue
                        f0, f1 = r / n_r, (r + 1) / n_r
                        xa = cx - Wd / 2 + Wd * c / n_c
                        xb = cx - Wd / 2 + Wd * (c + 1) / n_c
                        out.append(('s', np.array([(xa + sway * f0, base - Hh * f0), (xb + sway * f1, base - Hh * f1)]),
                                    0.9, 0.4, 10))
            out.append(('w', _rect(cx - Wd / 2, base - Hh, cx + Wd / 2 + sway, base), (190, 176, 150), 0.25 * k, 9.5))
            # force arrows, pushing one way then the other
            if test > 0:
                for j, yy in enumerate((base - 80, base - 200, base - 310)):
                    side = 1 if math.sin(test * 7.0) > 0 else -1
                    a = min(1.0, test / 0.3)
                    xx = cx - Wd / 2 - 40 if side > 0 else cx + Wd / 2 + 40 + sway
                    L_ = 110
                    P = np.array([(xx - side * L_, yy), (xx, yy)])
                    out.append(('r', P, 6.0, a, 11))
                    out.append(('q', np.array([(xx + side * 18, yy), (xx - side * 6, yy - 16), (xx - side * 6, yy + 16)]), a, 11))
            return out
        # the seismogram along the bottom of the panel
        def trace(u):
            if u < tmo - 0.5:
                return []
            v = u - tmo + 0.5
            xs = np.arange(x0 + 60, min(x1 - 60, x0 + 60 + v * 520), 4.0)
            if len(xs) < 2:
                return []
            amp = 6 + 46 * np.exp(-((xs - (x0 + 420)) / 140) ** 2) + 20 * np.exp(-((xs - (x0 + 900)) / 200) ** 2)
            ys = y1 - 90 + amp * np.sin(xs * 0.41) * np.sin(xs * 0.07 + 1)
            return [('s', np.stack([xs, ys], 1), 2.0, 0.9, 10)]
        S.dyn = lambda u: wall(u) + trace(u)
        sk.on(80)
        K.caption(sk, '2.  re-examined in 2018', x=300, y=960, safe=False, t0=t18 - 0.2, dur=0.4)
        S.cam = ch4_keys([(0.0, (1.06, 960, 500)), (tre, (1.1, 900, 520)), (tmo, (1.14, 880, 560)), (S.dur, (1.2, 870, 580))])
    S_.append(Shot(TM.ps(60) - 0.25, d6001, '6001 2: a 2018 model of the walls', seed=6001))

    # 6002 ---------------------------------------------------------------- unlikely
    t6101 = TM.ps(61) - 0.25

    def d6002(S):
        sk = S.sk
        SB.set_ground(sk, 'earth', pre=True, strength=0.5, x0=-300, width=2520)
        x0, y0, x1, y1 = 420, 130, 1500, 950
        page = _rect(x0, y0, x1, y1)
        sk.on(4)
        sk.at(-1)
        sk.wash(page + (10, 14), (70, 52, 40), a=0.3, dur=0.0)
        sk.on(5)
        sk.occ(page, dur=0.0)
        sk.wash(page, (250, 244, 230), a=0.4, dur=0.0)
        sk.add(_closed(page), w=1.8, a=0.8, dur=0.0)
        sk.add(_closed(_rect(x0 + 24, y0 + 24, x1 - 24, y1 - 24)), w=1.0, a=0.4, dur=0.0)
        K._text(sk, 'FINDINGS', 960, y0 + 90, size=52, track=52 * 0.16, dur=0.0)
        sk.add(seg((800, y0 + 132), (1120, y0 + 132)), w=1.6, a=0.8, dur=0.0)
        tc = S.t(TM.w(60, 'concluded'))
        td = S.t(TM.w(60, 'destructive earthquake'))
        tsi = S.t(TM.w(60, 'those sites'))
        tu = S.t(TM.w(60, 'unlikely'))
        sk.on(6)
        K._text(sk, 'A destructive earthquake', 960, 360, size=64, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (td - 0.2, 0.45)
        K._text(sk, 'at Tiryns and Midea?', 960, 450, size=64, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tsi - 0.2, 0.45)
        # a soft grey stamp: UNLIKELY
        sx, sy = 960, 680
        sk.on(9)
        sk.at(tu - 0.05)
        R_ = rot(_rect(sx - 330, sy - 80, sx + 330, sy + 80), (sx, sy), -0.06)
        sk.wash(R_, (150, 146, 140), a=0.18, dur=0.08)
        sk.items.append(('s', _closed(R_), 6.0, 0.5, 9, tu - 0.05, 0.06))
        sk.items.append(('s', _closed(rot(_rect(sx - 314, sy - 64, sx + 314, sy + 64), (sx, sy), -0.06)), 2.4, 0.45, 9, tu - 0.05, 0.06))
        sk.items.append(('t', dict(txt='UNLIKELY', x=sx, y=sy + 4, size=96, font='serif', anchor='mm', red=False, track=96 * 0.16),
                         0.5, 9, tu - 0.04, 0.06))
        sk.on(80)
        K._text(sk, 'seismology study of Tiryns and Midea, 2018', 960, y1 - 70, size=34, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tc, 0.3)
        base = ch4_keys([(0.0, (1.12, 960, 380)), (td, (1.16, 960, 410)), (tu - 0.1, (1.12, 960, 520)), (S.dur, (1.18, 960, 560))])
        S.cam = B.thump_cam(base, tu, amp=7.0)
    S_.append(Shot(t6002, d6002, '6002 2: a destructive earthquake unlikely', seed=6002))

    # 6101 ---------------------------------------------------------------- 3. Hattusa: nothing left to fall
    t6102 = T(61, 'Whatever emptied')

    def d6101(S):
        sk = S.sk
        an = SB.set_hattusa(sk, 'hall', pre=True)
        tq = S.t(TM.w(61, 'an earthquake'))
        ttr = S.t(TM.w(61, 'treasures and'))
        rng = np.random.default_rng(61)
        motes = [(rng.uniform(150, 1770), rng.uniform(60, 300), rng.uniform(0, 1.2), rng.uniform(140, 260)) for _ in range(70)]

        def dust(u):
            out = []
            for (x, y0_, d0, sp) in motes:
                v = u - tq - d0
                if v <= 0 or v > 3.2:
                    continue
                yy = y0_ + v * sp
                a = 0.5 * min(1.0, v / 0.3) * max(0.0, 1 - v / 3.2)
                out.append(('w', ellpoly(x + 6 * math.sin(v * 3 + x), yy, 4, 4, 6), (120, 104, 88), a, 60))
            return out
        S.dyn = dust
        sk.on(80)
        K.caption(sk, '3.  a quake does not empty a city first', x=230, y=945, safe=False, t0=S.t(TM.w(61, 'Third')) - 0.1, dur=0.4)
        base = myth.drift(1.05, (960, 540), 1.14, (960, 520), S.dur)
        S.cam = ch4_shake(base, [(tq, 9.0, 2.6), (ttr, 4.0, 1.0)])
    S_.append(Shot(TM.ps(61) - 0.25, d6101, '6101 3: the empty hall shakes; nothing to fall', seed=6101))

    # 6102 ---------------------------------------------------------------- the earth thread to Hattusa, snipped
    t6201 = TM.ps(62) - 0.25

    def d6102(S):
        sk = S.sk
        ch4_board(sk, def_lines=3)
        ch4_spool(sk, 1)
        th = S.t(TM.w(61, 'Hattusa'))
        tn = S.t(TM.w(61, 'not the ground'))
        hthr = B.thread(sk, 'c2', 'hattusa', 0.3, max(1.0, th - 0.3), 2, style='solid')
        at = 0.55
        B.cut(sk, hthr, tn + 0.05, at=at, fall=1.1)
        P = hthr['P']
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        Lc = d[-1] * at
        cx_, cy_ = np.interp(Lc, d, P[:, 0]), np.interp(Lc, d, P[:, 1])
        B.add_colour(sk, ch4_scissors(cx_, cy_, 0.0, ang=-0.7, s=1.2, t_in=0.5), tn - 0.45, L=80.0)
        # the scissors leave again after the snip
        sk.colour[-1]['out'] = (tn + 0.6, 0.4)
        S.cam = ch4_keys([(0.0, (1.15, 700, 560)), (th - 0.2, (1.1, 820, 460)), (tn - 0.5, (1.5, cx_, cy_ + 30)),
                          (S.dur, (1.4, cx_, cy_ + 60))])
    S_.append(BS(t6102, d6102, '6102 an earth thread toward Hattusa, snipped', seed=6102))

    # 6201 ---------------------------------------------------------------- a contributing cause
    t6202 = T(62, 'So this thread')

    def hung_halves(sk):
        hthr = B.thread(sk, 'c2', 'hattusa', 0, 1, 2, pre=True)
        B.cut(sk, hthr, -50.0, at=0.55, fall=1.0)
        return hthr

    def d6201(S):
        sk = S.sk
        ch4_board(sk, def_lines=3)
        ch4_spool(sk, 1)
        hung_halves(sk)
        tc = S.t(TM.w(62, 'contributing cause'))
        tno = S.t(TM.w(62, 'not the only'))
        x0, y0, x1, y1 = B.card_rect(2)
        cx = (x0 + x1) / 2
        # a label tied under the card on a short twine
        sk.on(9)
        sk.at(tc - 0.5)
        sk.add(quad((cx, y1 - 4), (cx - 6, y1 + 8), (cx, y1 + 14)), w=2.2, a=0.9, dur=0.2)
        b1 = B.slip(sk, 'a contributing cause', cx, y1 + 38, t=tc - 0.25, size=30)
        b2 = B.slip(sk, 'not the only one', cx, y1 + 80, t=tno - 0.15, size=30)
        S.cam = ch4_keys([(0.0, (1.45, 360, 760)), (tc - 0.4, (1.55, 320, 800)), (S.dur, (1.65, 300, 820))])
    S_.append(BS(TM.ps(62) - 0.25, d6201, '6201 one contributing cause', seed=6201))

    # 6202 ---------------------------------------------------------------- dotted: the Greek citadels only
    t6301 = TM.ps(63) - 0.25

    def d6202(S):
        sk = S.sk
        ch4_board(sk, def_lines=3)
        ch4_spool(sk, 1)
        hung_halves(sk)
        x0, y0, x1, y1 = B.card_rect(2)
        cx = (x0 + x1) / 2
        sk.on(9)
        sk.at(-1)
        sk.add(quad((cx, y1 - 4), (cx - 6, y1 + 8), (cx, y1 + 14)), w=2.2, a=0.9, dur=0.0)
        B.slip(sk, 'a contributing cause', cx, y1 + 38, t=-1, size=30)
        B.slip(sk, 'not the only one', cx, y1 + 80, t=-1, size=30)
        myth.predrawn(sk, 0)
        td = S.t(TM.w(62, 'dotted'))
        tg = S.t(TM.w(62, 'Greek citadels'))
        te = S.t(TM.w(62, 'nowhere else'))
        B.thread(sk, 'c2', 'mycenae', td - 0.3, 0.8, 2, style='dotted')
        B.thread(sk, 'c2', 'tiryns', tg - 0.3, 0.8, 2, style='dotted')
        # 'nowhere else': a pencil tick past each other pin
        sk.on(4.6)
        for i, k in enumerate(('pylos', 'troy', 'ugarit', 'egypt')):
            x, y = B.pin_xy(k)
            sk.at(te + 0.1 + 0.12 * i)
            sk.add(seg((x - 16, y + 30), (x + 16, y + 30)), w=2.0, a=0.7, wob=0.3, dur=0.12)
        S.cam = ch4_keys([(0.0, (1.9, 470, 520)), (tg + 0.6, (1.75, 520, 500)), (te - 0.2, (1.15, 860, 540)),
                          (S.dur, (1.05, 920, 540))])
    S_.append(BS(t6202, d6202, '6202 the dotted earth thread: Mycenae, Tiryns, nowhere else', seed=6202))

    # 6301 ---------------------------------------------------------------- the palace falls in a morning
    t6302 = T(63, 'For that, we')

    def d6301(S):
        sk = S.sk
        ch4_hill(sk)
        tk = S.t(TM.w(63, 'knock a palace'))
        tm = S.t(TM.w(63, 'morning'))
        tw_ = S.t(TM.w(63, 'why nobody'))
        t_f0, t_f1 = tk + 0.35, tk + 1.6
        rng = np.random.default_rng(63)
        puffs = [(rng.uniform(640, 1280), rng.uniform(-20, 20), rng.uniform(0, 0.6), rng.uniform(60, 140)) for _ in range(22)]
        # a low morning sun
        sk.on(1.5)
        sk.at(-1)
        sk.wash(ellpoly(1597, 325, 40, 40, 20), (236, 200, 140), a=0.55, dur=0.0)
        sk.add(ell(1597, 325, 40, 40, 0, 6), w=1.4, a=0.45, dur=0.0)

        def dyn(u):
            k = min(1.0, max(0.0, (u - t_f0) / (t_f1 - t_f0)))
            cr = min(1.0, max(0.0, (u - tk + 0.2) / 0.5))
            out = ch4_palace_items(k, L=30, cracks=cr if k < 0.05 else 0.0)
            for (x, dy, d0, r) in puffs:
                v = u - t_f0 - d0 - 0.4
                if v <= 0 or v > 4.0:
                    continue
                a = 0.6 * min(1.0, v / 0.4) * max(0.0, 1 - v / 4.0)
                out.append(('w', ellpoly(x + dy * v, PAL_GY - 30 - 60 * v, r * (0.5 + 0.4 * v), r * (0.35 + 0.25 * v), 14),
                            (196, 184, 168), a, 32))
            return out
        S.dyn = dyn
        base = ch4_keys([(0.0, (1.05, 960, 520)), (tk, (1.08, 960, 500)), (tw_, (1.04, 960, 520)), (S.dur, (1.0, 960, 540))])
        S.cam = ch4_shake(base, [(tk - 0.1, 11.0, 2.2)])
    S_.append(Shot(TM.ps(63) - 0.25, d6301, '6301 a palace knocked down in a morning', seed=6301))

    # 6302 ---------------------------------------------------------------- nobody builds it back; days pass
    def d6302(S):
        sk = S.sk
        ch4_hill(sk)
        tl = S.t(TM.w(63, 'lasts a great'))
        tlo = S.t(TM.w(63, 'longer than'))
        # the rubble, already down
        for it in ch4_palace_items(1.0, L=30):
            sk.items.append(it + (-1.0, 0.0))
        # grass over the rubble and a small house at the edge
        rng = np.random.default_rng(632)
        sk.on(35)
        for i in range(34):
            x = rng.uniform(620, 1320)
            y = PAL_GY + rng.uniform(-12, 10)
            sk.at(1.0 + 0.12 * i)
            for j in range(3):
                a_ = math.radians(-90 + (j - 1) * 24)
                sk.add(quad((x, y), (x + 4 * math.cos(a_), y - 10), (x + 16 * math.cos(a_), y + 18 * math.sin(a_))),
                       w=1.4, a=0.7, dur=0.2, adv=0.3)
        sk.at(tl - 0.4)
        hx, hy = 1420, PAL_GY + 40
        body = _rect(hx - 44, hy - 46, hx + 44, hy)
        roof = np.array([(hx - 56, hy - 44), (hx, hy - 86), (hx + 56, hy - 44)])
        sk.occ(np.vstack([roof, body[2:]]), dur=0.1)
        sk.wash(body, (226, 210, 176), a=0.55)
        sk.wash(roof, (200, 176, 120), a=0.6)
        sk.add(_closed(body), w=2.0, dur=0.3)
        sk.add(roof, w=2.0, dur=0.3)
        sk.add(_closed(_rect(hx - 10, hy - 26, hx + 10, hy)), w=1.6, dur=0.1)
        # the ground pales from cracked earth to straw (into FILE 5)
        sk.on(1.9)
        sk.items.append(('w', _rect(-300, -300, 2220, 1400), STRAWW, 0.32, 1.9, tlo - 0.6, 2.0))

        def sky(u):
            # days passing: the sun arcs across, faster and faster
            ph = ch4_days(u)
            out = []
            f = (ph % 1.0) / 0.62
            if f < 1.0:
                x = -100 + 2120 * f
                y = 560 - 400 * math.sin(math.pi * f)
                out.append(('w', ellpoly(x, y, 40, 40, 20), (236, 200, 140), 0.55, 1.2))
                out.append(('s', ell(x, y, 40, 40, 0, 6), 1.4, 0.45, 1.2))
            # smoke from the house once built
            if u > tl:
                for q in range(3):
                    v = ((u - tl) * 0.4 + q / 3) % 1.0
                    out.append(('w', ellpoly(1440 + 18 * math.sin(v * 5 + q), PAL_GY - 60 - v * 200, 10 + 24 * v, 8 + 16 * v, 12),
                                (200, 196, 188), 0.3 * (1 - v), 36))
            return out
        S.dyn = sky

        def night(u):
            f = ch4_days(u) % 1.0
            if f < 0.62:
                return 0.0
            return 0.32 * math.sin(math.pi * (f - 0.62) / 0.38)
        S.night = night
        S.cam = myth.drift(1.0, (960, 540), 1.1, (1060, 560), S.dur)
    S_.append(Shot(t6302, d6302, '6302 nobody built it back; days pass', seed=6302))
    return S_

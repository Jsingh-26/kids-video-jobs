"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 7 "The Verdict", voice parts p92-p103.

Every time comes from TM (ps / w / we / sent_end); cuts fall on sentence ends.
  card  FILE 7 (board.file_shot)
  9201 p92  the bare board, pins and cards; each thread runs as it is named (ships: Ugarit, Egypt; earth: Mycenae,
            Tiryns dotted; sky: Hattusa). Slow push.
  9202 p92  ('The system') a verdigris haze breathes round every pin; on 'no card reaches all six' a count slip lands
            under each card (2 OF 6, 2 OF 6, 1 OF 6, NEEDS A PUSH); Troy gets a pencil ring with nothing in it.
  9301 p93  ('So stop') the scene threads are cut and fall slack.
  9302 p93  ('Turn the four cards') bare cork: the four cards pin down in a square facing each other; the threads are
            strung card to card (sky > ships > system > earth > sky).
  9401 p94  ('Here is the chain') along the saffron thread: dry years, grain ships, targets hang on it as named.
  9402 p94  ('People give up') a coast road: an ox-cart and walkers with bundles; boats pushed off a beach.
  9501 p95  ('Raiders') the madder thread: a cut rope, a crossed-out tin ingot; the verdigris thread: an empty jar,
            'palaces can't feed, arm or pay'.
  9502 p95  ('And here and there') the dotted umber thread: a cracked lintel; the camera shakes on 'shakes'.
  9601 p96  ('Every link') the whole loop; a brass bead runs round it, link to link.
  9602 p96  ('It is a loop') A LOOP, NOT A LINE; the bead speeds up; a crown set in its path is shoved aside.
  9701 p97  ('Nor was it') the Medinet Habu wall: 'Year 8 / about 1177 BCE' lettered on the stone; pull back.
  9702 p97  ('The unravelling') a ruled timeline: the 1177 tick widens into a band, about 1200 to 1150 BCE, two
            generation brackets under it.
  9801 p98  ('So, who') nine name cards; PELESET moves to PLACED and a thread runs to five coastal towns; Sherden,
            Shekelesh, Lukka move to GUESSED.
  9901 p99  ('The rest') the other five slide into UNKNOWN, the largest pile; push in on it.
  9902 p99  ('They were several') a row of silhouettes named in turn: raider, hired soldier (horned helmet), a family
            with a cart, a figure walking away from a burned gate.
  10001 p100 the prow card close: ACCUSED, then AND VICTIM pinned under it.
  10002 p100 ('The strangers') the loop again, the bead passing through the prow card; pull back.
  10101 p101 the map board: WHAT WE DO NOT KNOW; blank cards with '?' pin beside Pylos, Ugarit and Hattusa as named.
  10201 p102 ('And what came after') the paper map in the dark; the dark lifts.
  10202 p102 ('Iron working') iron blades glint across the map; a Phoenician ship crosses west trailing a line of
            simple letters; small new kingdoms wash in between.
  10301 p103 ('We went looking') the loop: A CHAIN, NOT A KILLER.
  10302 p103 ('The Sea Peoples are') push in; on 'closed' the stamp CASE CLOSED thumps down.
Helpers (ch7_*): the square card layout and the loop (cards re-pinned in a square by setting board.CARD_POS while they
are drawn), the bead, small ink icons, dynamic paper slips, the timeline, the Phoenician letters.
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, quad, rot
import myth
from myth import env, ss
import board as B
import cards as K
import sets_ba as SB
import props_ba as PB
import cast_ba as CB

ink2.RED = np.array(B.VERDIGRIS, np.float32)

# ---------------------------------------------------------------- the square of cards (bare cork)
SQ = {1: (330, 80), 3: (1290, 80), 4: (330, 620), 2: (1290, 620)}
# the loop: sky (3) > ships (1) > system (4) > earth (2) > sky; (from card.corner, to card.corner, colour, style)
LINKS = [((3, 'tl'), (1, 'tr'), 3, 'solid'), ((1, 'br'), (4, 'tr'), 1, 'solid'),
         ((4, 'br'), (2, 'bl'), 4, 'solid'), ((2, 'tl'), (3, 'bl'), 2, 'dotted')]
INK = (43, 29, 20)


def ch7_square(sk, t0=0.0, pre=True, order=(1, 3, 4, 2), gap=0.35):
    """the four suspect cards pinned in a square on the bare cork (board.card with CARD_POS swapped while drawing)"""
    keep = dict(B.CARD_POS)
    B.CARD_POS.clear(); B.CARD_POS.update(SQ)
    try:
        hs = {n: B.card(sk, n, t0 + i * gap, 1.2, pre=pre) for i, n in enumerate(order)}
    finally:
        B.CARD_POS.clear(); B.CARD_POS.update(keep)
    return hs


def ch7_anchor(n, c):
    keep = dict(B.CARD_POS)
    B.CARD_POS.clear(); B.CARD_POS.update(SQ)
    try:
        return B.card_anchor(n, c)
    finally:
        B.CARD_POS.clear(); B.CARD_POS.update(keep)


def ch7_loop(sk, t0=0.0, dur=4.0, pre=True):
    ths = []
    per = dur / 4
    for i, ((a, ca), (b, cb), n, st) in enumerate(LINKS):
        ths.append(B.thread(sk, ch7_anchor(a, ca), ch7_anchor(b, cb), t0 + i * per, per * 0.9, suspect=n, style=st,
                            pre=pre, sag=26 if i in (0, 2) else 0))
    return ths


def ch7_bead_path(ths):
    """the closed path the bead runs: each thread, then along the card edge to the next thread"""
    pts = []
    for i, th in enumerate(ths):
        pts.append(th['P'])
        nxt = ths[(i + 1) % 4]['P'][0]
        pts.append(seg(th['P'][-1], nxt, 12))
    P = np.vstack(pts)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    return P, d


def ch7_bead(sk, ths, t0, speed=lambda v: 260.0, start=0.0, until=1e9):
    """a brass bead running round the loop from time t0; speed(v) px/s (integrated numerically)"""
    P, d = ch7_bead_path(ths)
    tot = d[-1]
    tab_v = np.linspace(0, 40, 801)
    sp = np.array([speed(v) for v in tab_v])
    dist = np.r_[0, np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(tab_v))]

    def pos(v):
        s = (start * tot + np.interp(v, tab_v, dist)) % tot
        return np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])

    def fn(v):
        if v > until - t0:
            return []
        a = min(1.0, v / 0.3)
        x, y = pos(v)
        out = []
        for k in (3, 2, 1):           # a short glint trail behind it
            xx, yy = pos(max(0.0, v - 0.05 * k))
            out.append(('poly', ellpoly(xx, yy, 9 - k, 9 - k, 16), (248, 226, 158), 0.18 * a * (4 - k) / 3, 0.0))
        out.append(('poly', ellpoly(x, y, 30, 30, 28), (248, 226, 158), 0.35 * a, 0.0))
        out.append(('sprite', ('pin', 'brass'), x, y, 1.9, 0.0, a, 0.6))
        return out
    B.add_colour(sk, fn, t0, L=80.0)
    return pos


def ch7_slip(sk, txt, x, y, t, size=34, font='serif'):
    """a paper slip on the cork with small capitals (lettered at once)"""
    if font == 'serif':
        return B.slip(sk, txt, x, y, 'mm', t=t, size=size, L=8.0)
    b = K.text_box_world(txt, x, y, size, font, 'mm', 0)
    r = (b[0] - 14, b[1] - 9, b[2] + 14, b[3] + 11)
    L0 = sk.layer
    sk.on(8.0)
    B.add_paper(sk, K._rect(*r), t, 0.15, L=8.1, off=(3, 4))
    sk.on(8.2)
    sk.at(t + 0.05)
    K._text(sk, txt, x, y, size=size, font=font, dur=0.15)
    sk.on(L0)
    return r


def ch7_card_slip(sk, x0, y0, w, h, t, L=8.0, pins=True):
    """a small blank paper card on the cork, pinned at its top"""
    rng = np.random.default_rng(int(x0 + y0))
    P = K._rect(x0, y0, x0 + w, y0 + h) + rng.normal(0, 0.6, (4, 2))
    L0 = sk.layer
    sk.on(L)
    B.add_paper(sk, P, t, 0.2, L=L + 0.1, off=(4, 6))
    sk.on(L0)
    if pins:
        B._pin_sprite(sk, x0 + w / 2, y0 + 16, t + 0.05, L=66.0)


def ch7_push(c0, c1, t0=0.0, d=3.0):
    """an eased camera move (zoom in log space, centre eased), kept inside the cork (board.push misplaces the centre
    on some moves, so this module uses its own)"""
    def cam(u):
        k = ss((u - t0) / max(1e-6, d))
        z = math.exp(math.log(c0[0]) + (math.log(c1[0]) - math.log(c0[0])) * k)
        return B._clamp(z, c0[1] + (c1[1] - c0[1]) * k, c0[2] + (c1[2] - c0[2]) * k)
    return cam


def ch7_shake(cam, t_hit, amp=7.0, dur=1.6):
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        v = u - t_hit
        if 0 <= v < dur:
            k = math.exp(-2.6 * v)
            cx += amp * k * math.sin(47 * v) / z
            cy += amp * 0.7 * k * math.sin(61 * v + 1.0) / z
        return (z, cx, cy)
    return c


# ---------------------------------------------------------------- small ink icons (drawn on the cork / slips)
def ch7_icon_field(sk, x, y, s=1.0):
    """dry years: a cracked field under a hard sun"""
    sk.add(ellpoly(x + 40 * s, y - 40 * s, 14 * s, 14 * s, 24), w=2.2, wob=0.2)
    for a in range(0, 360, 45):
        r = math.radians(a)
        sk.add(seg((x + 40 * s + 20 * s * math.cos(r), y - 40 * s + 20 * s * math.sin(r)),
                   (x + 40 * s + 28 * s * math.cos(r), y - 40 * s + 28 * s * math.sin(r))), w=1.6, wob=0.1)
    sk.add(seg((x - 60 * s, y + 4 * s), (x + 60 * s, y + 4 * s)), w=2.4, wob=0.4)
    for P in ([(-48, 6), (-30, 18), (-36, 32)], [(-30, 18), (-6, 22)], [(-6, 22), (4, 36)], [(-6, 22), (14, 10)],
              [(14, 10), (34, 20), (52, 14)], [(34, 20), (30, 34)]):
        sk.add(np.array([(x + px * s, y + py * s) for px, py in P]), w=1.5, wob=0.2)
    sk.wash(K._rect(x - 60 * s, y + 4 * s, x + 60 * s, y + 38 * s), (190, 150, 96), 0.4, 0.4)


def ch7_icon_target(sk, x, y, s=1.0):
    for r in (34, 22, 10):
        sk.red(ellpoly(x, y, r * s, r * s, 40), w=2.6, wob=0.15)
    sk.redfill(ellpoly(x, y, 4 * s, 4 * s, 12))


def ch7_icon_rope(sk, x, y, s=1.0):
    """a rope cut through: two frayed ends"""
    for f in (-1, 1):
        x0 = x + f * 70 * s
        x1 = x + f * 12 * s
        for o in (-5, 0, 5):
            sk.add(smooth((x0, y + o * s), ((x0 + x1) / 2, y + (o + 3 * f) * s), (x1, y + o * s), n=20), w=2.0, wob=0.3)
        for k in range(4):
            sk.add(seg((x1, y + (k - 1.5) * 4 * s), (x1 - f * 10 * s, y + (k - 1.5) * 9 * s)), w=1.3, wob=0.2)
    sk.red(seg((x - 6 * s, y - 22 * s), (x + 6 * s, y + 22 * s)), w=2.6)


def ch7_icon_xingot(sk, x, y, s=1.0):
    SB.oxhide_ingot(sk, x, y, s=0.55 * s, col=(168, 170, 168))
    sk.red(seg((x - 46 * s, y - 34 * s), (x + 46 * s, y + 34 * s)), w=3.4)
    sk.red(seg((x + 46 * s, y - 34 * s), (x - 46 * s, y + 34 * s)), w=3.4)


def ch7_icon_lintel(sk, x, y, s=1.0):
    """a doorway whose lintel has cracked"""
    for X in (x - 50 * s, x + 30 * s):
        sk.add(K._close(K._rect(X, y - 30 * s, X + 20 * s, y + 50 * s)), w=2.0, wob=0.2)
    sk.add(K._close(K._rect(x - 62 * s, y - 52 * s, x + 62 * s, y - 30 * s)), w=2.2, wob=0.2)
    sk.wash(K._rect(x - 62 * s, y - 52 * s, x + 62 * s, y - 30 * s), (176, 160, 136), 0.5, 0.3)
    sk.red(np.array([(x - 4 * s, y - 52 * s), (x + 4 * s, y - 44 * s), (x - 3 * s, y - 38 * s), (x + 5 * s, y - 30 * s)]),
           w=2.6, wob=0.1)


def ch7_crown(x, y, s=1.0, a=1.0, L=60):
    """a simple crown (dynamic items)"""
    pts = [(-40, 20), (-46, -26), (-22, -4), (0, -34), (22, -4), (46, -26), (40, 20)]
    P = np.array([(x + px * s, y + py * s) for px, py in pts + [pts[0]]])
    return [('w', P, (204, 160, 72), 0.85 * a, L), ('s', P, 2.6, a, L + 0.1),
            ('s', seg((x - 40 * s, y + 10 * s), (x + 40 * s, y + 10 * s)), 1.8, a, L + 0.1)]


# ---------------------------------------------------------------- the boards used here
def ch7_scene_board(sk, cards=(1, 2, 3, 4), ground=None):
    """the standard board, all pre: map, every pin, the cards in their corners"""
    return B.board(sk, 0, 3, pre=True, ground=ground, pins=B.SCENES + ('egypt',), cards=cards)


def ch7_loop_board(sk, slips_on1=False):
    """the square of cards and the closed loop, all pre (bare cork)"""
    sk.cork = True
    B._side(sk)
    hs = ch7_square(sk, pre=True)
    ths = ch7_loop(sk, pre=True)
    if slips_on1:
        ch7_accused(sk, -5.0, -5.0)
    return hs, ths


def ch7_accused(sk, t_acc, t_vic):
    x0, y0 = SQ[1]
    ch7_slip(sk, 'ACCUSED', x0 + 150, y0 - 22, t_acc, size=34)
    ch7_slip(sk, 'AND VICTIM', x0 + 150, y0 + 422, t_vic, size=34)
    if t_acc < 0:
        pass


SQ_CENTRE = (960, 540)


def shots(TM):
    BS = B.BoardShot
    out = [B.file_shot(TM.card_start(92), 7)]
    ALL = B.SCENES + ('egypt',)

    # ------------------------------------------------ 9201 count the threads
    t9201 = TM.card_end(92)

    def d9201(S):
        sk = S.sk
        ch7_scene_board(sk)
        runs = [('c1', 'ugarit', 1, 'solid', TM.w(92, 'Ugarit')), ('c1', 'egypt', 1, 'solid', TM.w(92, 'Egypt')),
                ('c2', 'mycenae', 2, 'dotted', TM.w(92, 'two Greek')),
                ('c2', 'tiryns', 2, 'dotted', TM.w(92, 'citadels')), ('c3', 'hattusa', 3, 'solid', TM.w(92, 'Hattusa'))]
        for a, b, n, st, t in runs:
            B.thread(sk, a, b, S.t(t) - 0.45, 0.9, n, style=st)
        S.cam = myth.drift(1.0, (960, 540), 1.1, (930, 520), S.dur)
    out.append(BS(t9201, d9201, '9201 count the threads', seed=921))

    # ------------------------------------------------ 9202 the system touches everywhere; no card reaches six
    t9202 = TM.w(92, 'The system touches') - 0.25

    def d9202(S):
        sk = S.sk
        ch7_scene_board(sk)
        for a, b, n, st in [('c1', 'ugarit', 1, 'solid'), ('c1', 'egypt', 1, 'solid'), ('c2', 'mycenae', 2, 'dotted'),
                            ('c2', 'tiryns', 2, 'dotted'), ('c3', 'hattusa', 3, 'solid')]:
            B.thread(sk, a, b, 0, 1, n, style=st, pre=True)
        th_ = S.t(TM.w(92, 'touches everywhere'))
        pts = [B.pin_xy(k) for k in ALL]

        def haze(v):
            out_ = []
            for i, (x, y) in enumerate(pts):
                k = min(1.0, max(0.0, (v - 0.12 * i) / 0.8))
                br = 0.5 + 0.5 * math.sin(2.2 * v + i)
                for r, a in ((46, 0.10), (32, 0.14), (20, 0.16)):
                    out_.append(('poly', ellpoly(x, y, r + 4 * br, r + 4 * br, 28), B.VERDIGRIS, a * k, 0.0))
            return out_
        B.add_colour(sk, haze, th_, L=30.0)
        # a faint verdigris line from the system card toward each pin (touches, never ties)
        t_no = S.t(TM.w(92, 'no card reaches'))
        cnt = [(1, '2 OF 6'), (2, '2 OF 6'), (3, '1 OF 6'), (4, 'NEEDS A PUSH')]
        for i, (n, txt) in enumerate(cnt):
            x0, y0, x1, y1 = B.card_rect(n)
            yy = y1 + 34
            if n == 4:
                t = th_ + 1.4
            else:
                t = t_no + 0.2 + 0.45 * i
            ch7_slip(sk, txt, (x0 + x1) / 2, yy, t, size=30)
        # Troy: a pencil ring with nothing in it
        tx, ty = B.pin_xy('troy')
        sk.on(4.5).at(S.t(TM.we(92, 'all six pins')) - 0.2)
        sk.add(ell(tx, ty + 2, 40, 34, 210, 30), w=2.0, a=0.8, wob=0.4, dur=0.5)
        S.cam = myth.drift(1.0, (960, 540), 1.04, (960, 545), S.dur)
    out.append(BS(t9202, d9202, '9202 no card reaches six', seed=922))

    # ------------------------------------------------ 9301 stop looking for a single killer: threads cut
    t9301 = TM.w(93, 'So stop') - 0.25

    def d9301(S):
        sk = S.sk
        ch7_scene_board(sk)
        ths = [B.thread(sk, a, b, 0, 1, n, style=st, pre=True) for a, b, n, st in
               [('c1', 'ugarit', 1, 'solid'), ('c1', 'egypt', 1, 'solid'), ('c2', 'mycenae', 2, 'dotted'),
                ('c2', 'tiryns', 2, 'dotted'), ('c3', 'hattusa', 3, 'solid')]]
        tk = S.t(TM.w(93, 'single killer')) - 0.4
        for i, th in enumerate(ths):
            B.cut(sk, th, tk + 0.18 * i, at=0.55, fall=1.0)
        S.cam = myth.drift(1.2, (960, 560), 1.0, (960, 540), S.dur)
    out.append(BS(t9301, d9301, '9301 threads cut', seed=931))

    # ------------------------------------------------ 9302 cards in a square, strung to each other
    t9302 = TM.w(93, 'Turn the four') - 0.25

    def d9302(S):
        sk = S.sk
        sk.cork = True
        B._side(sk)
        ch7_square(sk, 0.15, pre=False, gap=0.45)
        tl = S.t(TM.w(93, 'string the threads'))
        ch7_loop(sk, tl, 4.2, pre=False)
        S.cam = ch7_push((1.12, 960, 540), (1.0, 960, 540), 0.0, S.dur * 0.9)
    out.append(BS(t9302, d9302, '9302 the square, the loop strung', seed=932))

    # ------------------------------------------------ 9401 the saffron link: dry years, grain ships, targets
    t9401 = TM.w(94, 'Here is the') - 0.25

    def d9401(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk)
        P = ths[0]['P']
        xs = [1170, 960, 750]       # right to left along the thread (sky card to ships card)
        words = [('dry years', TM.w(94, 'dry years')), ('grain ships', TM.w(94, 'grain ships')),
                 ('targets', TM.w(94, 'targets'))]
        for i, (x, (txt, t)) in enumerate(zip(xs, words)):
            u = S.t(t) - 0.2
            yt = float(np.interp(x, P[::-1, 0], P[::-1, 1]))
            sk.on(6).at(u)
            sk.add(seg((x, yt), (x, yt + 50)), w=1.6, a=0.8, wob=0.1, dur=0.15)    # the hanging string
            ch7_card_slip(sk, x - 90, yt + 46, 180, 180, u, pins=False)
            sk.on(8.4).at(u + 0.1)
            if i == 0:
                ch7_icon_field(sk, x - 4, yt + 150, 1.2)
            elif i == 1:
                PB.ship(sk, x, yt + 160, 'grain', s=0.22, t0=u + 0.1, dur=0.5, layer=8.4, water=False)
            else:
                ch7_icon_target(sk, x, yt + 136, 1.45)
            ch7_slip(sk, txt, x, yt + 272, u + 0.15, size=36, font='serif_i')
        ua = S.t(TM.w(94, 'dry years'))
        cam = ch7_push((1.7, 1160, 340), (1.7, 760, 340), ua - 0.8, S.t(TM.w(94, 'targets')) - ua + 0.8)
        S.cam = lambda u: (lambda c: B._clamp(c[0] - 0.08 * ss(u / S.dur), c[1], c[2]))(cam(u))
    out.append(BS(t9401, d9401, '9401 dry years, grain ships, targets', seed=941))

    # ------------------------------------------------ 9402 people take to carts and boats
    t9402 = TM.w(94, 'People give') - 0.25

    def d9402(S):
        sk = S.sk
        ch7_coast(sk)
        S.dyn = lambda u: ch7_coast_dyn(u)
        S.cam = myth.drift(1.08, (1000, 560), 1.0, (960, 540), S.dur)
    out.append(myth.Shot(t9402, d9402, '9402 carts and boats', seed=942))

    # ------------------------------------------------ 9501 routes cut; palaces can't feed, arm or pay
    t9501 = TM.w(95, 'Raiders and') - 0.25

    def d9501(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk)
        L1 = ths[1]['P']        # ships > system (vertical, left)
        x = L1[:, 0].mean()
        ym = L1[:, 1].mean()
        u1 = S.t(TM.w(95, 'cut the routes')) - 0.2
        u2 = S.t(TM.w(95, 'tin and copper')) - 0.2
        ch7_card_slip(sk, x - 250, ym - 60, 190, 120, u1, pins=True)
        sk.on(8.4).at(u1 + 0.15)
        ch7_icon_rope(sk, x - 155, ym + 10, 1.0)
        ch7_card_slip(sk, x + 60, ym - 60, 190, 120, u2, pins=True)
        sk.on(8.4).at(u2 + 0.15)
        ch7_icon_xingot(sk, x + 155, ym + 10, 1.0)
        ch7_slip(sk, 'routes cut', x - 155, ym + 100, u1 + 0.4, size=30, font='serif_i')
        ch7_slip(sk, 'tin and copper', x + 155, ym + 100, u2 + 0.3, size=30, font='serif_i')
        # the verdigris link (system > earth): an empty storage jar and the words
        L2 = ths[2]['P']
        u3 = S.t(TM.w(95, 'palaces can no')) - 0.2
        xb = 960
        yb = float(np.interp(xb, L2[:, 0], L2[:, 1]))
        sk.on(6).at(u3)
        sk.add(seg((xb, yb), (xb, yb - 52)), w=1.4, a=0.8, wob=0.1, dur=0.15)
        ch7_card_slip(sk, xb - 80, yb - 230, 160, 180, u3, pins=True)
        sk.on(8.4).at(u3 + 0.1)
        SB.canaanite_jar(sk, xb, yb - 70, h=120, col=(196, 140, 96))
        ch7_slip(sk, "can't feed, arm or pay", xb, yb - 270, S.t(TM.w(95, 'feed')) - 0.1, size=30, font='serif_i')
        c_a = B.cam_point(x - 10, ym + 20, 1.6)
        c_b = B.cam_point(xb, yb - 140, 1.75)
        S.cam = ch7_push(c_a, c_b, u3 - 0.4, 1.4)
    out.append(BS(t9501, d9501, '9501 routes cut, palaces fail', seed=951))

    # ------------------------------------------------ 9502 the ground shakes
    t9502 = TM.w(95, 'And here and') - 0.25

    def d9502(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk)
        P = ths[3]['P']
        x = P[:, 0].mean()
        ym = P[:, 1].mean()
        u = S.t(TM.w(95, 'the ground shakes')) - 0.3
        ch7_card_slip(sk, x - 270, ym - 80, 200, 160, u, pins=True)
        sk.on(8.4).at(u + 0.15)
        ch7_icon_lintel(sk, x - 170, ym + 20, 0.95)
        ch7_slip(sk, 'the ground shakes', x - 170, ym + 120, u + 0.35, size=30, font='serif_i')
        hit = S.t(TM.w(95, 'shakes'))
        cam = myth.drift(1.5, (x - 120, ym), 1.62, (x - 150, ym + 10), S.dur)
        S.cam = ch7_shake(cam, hit, amp=8.0, dur=1.4)
    out.append(BS(t9502, d9502, '9502 the ground shakes', seed=952))

    # ------------------------------------------------ 9601 every link pushes on the next
    t9601 = TM.w(96, 'Every link') - 0.25

    def d9601(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk)
        ch7_bead(sk, ths, 0.3, speed=lambda v: 330.0 + 20 * v, start=0.02)
        S.cam = myth.drift(1.0, (960, 540), 1.07, (960, 540), S.dur)
    out.append(BS(t9601, d9601, '9601 the bead runs round', seed=961))

    # ------------------------------------------------ 9602 a loop, not a line; no king could stop it
    t9602 = TM.w(96, 'It is a loop') - 0.25

    def d9602(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk)
        u0 = S.t(TM.w(96, 'a loop'))
        ch7_slip(sk, 'A LOOP, NOT A LINE', 960, 470, u0, size=44)
        uk = S.t(TM.w(96, 'single king'))
        pos = ch7_bead(sk, ths, 0.0, speed=lambda v: 420.0 + 120 * v, start=0.55)
        # the crown sits on the bottom link; the bead reaches it and shoves it aside
        P = ths[2]['P']
        # find when the bead passes x=960 on the bottom link after uk
        tt = np.arange(uk, S.dur + 2, 0.01)
        xy = np.array([pos(v) for v in tt])
        on = np.where((np.abs(xy[:, 0] - 960) < 14) & (xy[:, 1] > 600))[0]
        thit = float(tt[on[0]]) if len(on) else uk + 1.5
        cy0 = float(np.interp(960, P[:, 0], P[:, 1])) - 10

        def crown(u):
            if u < uk - 0.3:
                return []
            a = min(1.0, (u - uk + 0.3) / 0.35)
            v = max(0.0, u - thit)
            dx = 150 * (1 - math.exp(-3.0 * v))
            dy = -110 * (1 - math.exp(-3.0 * v)) + 260 * max(0.0, v - 0.2) ** 2 * (v < 0.9)
            ang = 0.9 * (1 - math.exp(-3.0 * v))
            its = ch7_crown(0, 0, 1.5, a, L=70)
            out_ = []
            for it in its:
                Q = rot(it[1], (0, 0), ang) + (960 + dx, cy0 - 40 + dy)
                out_.append((it[0], Q) + it[2:])
            return out_
        S.dyn = crown
        S.cam = ch7_push((1.0, 960, 540), (1.12, 960, 570), 0.0, S.dur)
    out.append(BS(t9602, d9602, '9602 a loop, not a line', seed=962))

    # ------------------------------------------------ 9701 the date on the wall
    t9701 = TM.w(97, 'Nor was it') - 0.25

    def d9701(S):
        sk = S.sk
        an = SB.set_thebes_wall(sk, 'text', pre=True)
        u = S.t(TM.w(97, 'eleven seventy-seven')) - 0.3
        sk.on(80).at(u - 1.4)
        plate = K._rect(640, 846, 1280, 1040)
        sk.occ(plate, dur=0.3)
        sk.wash(plate, (236, 224, 198), 0.5, 0.3)
        sk.add(K._close(plate), w=2.0, a=0.8, dur=0.3)
        sk.at(u - 1.0)
        K._text(sk, 'YEAR 8 OF RAMESSES III', 960, 900, size=40, dur=0.4, track=5)
        sk.at(u)
        K._text(sk, 'about 1177 BCE', 960, 970, size=64, font='serif_i', red=True, dur=0.6)
        sk.at(u + 0.6)
        sk.red(seg((760, 1012), (1160, 1012)), w=3.0, dur=0.4)
        S.cam = myth.drift(1.5, (960, 820), 1.0, (960, 540), S.dur)
    out.append(myth.Shot(t9701, d9701, '9701 1177 on the wall', seed=971))

    # ------------------------------------------------ 9702 two generations
    t9702 = TM.w(97, 'The unravelling') - 0.25

    def d9702(S):
        sk = S.sk
        SB.set_ground(sk, 'stone', pre=True, strength=0.7)
        ch7_timeline(sk, S, TM)
    out.append(myth.Shot(t9702, d9702, '9702 1200 to 1150 BCE', seed=972))

    # ------------------------------------------------ 9801 nine names in three piles (runs through p99's first sentence)
    t9801 = TM.w(98, 'So, who') - 0.25

    def d9801(S):
        ch7_names(S, TM)
    out.append(BS(t9801, d9801, '9801 nine names: placed, guessed, unknown', seed=981))

    # ------------------------------------------------ 9902 several peoples
    t9902 = TM.w(99, 'They were several') - 0.25

    def d9902(S):
        ch7_peoples(S, TM)
    out.append(myth.Shot(t9902, d9902, '9902 raiders, soldiers, families, Greeks?', seed=992))

    # ------------------------------------------------ 10001 accused and victim
    t10001 = TM.w(100, 'The accused') - 0.25

    def d10001(S):
        sk = S.sk
        ch7_loop_board(sk)
        ch7_accused(sk, -5.0, S.t(TM.w(100, 'victim')) - 0.15)
        x0, y0 = SQ[1]
        S.cam = myth.drift(2.0, (x0 + 150, y0 + 210), 1.85, (x0 + 160, y0 + 225), S.dur)
        S.cam = (lambda c: (lambda u: B._clamp(*c(u))))(S.cam)
    out.append(BS(t10001, d10001, '10001 accused, and victim', seed=1001))

    t10002 = TM.w(100, 'The strangers') - 0.25

    def d10002(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk, slips_on1=True)
        ch7_bead(sk, ths, 0.0, speed=lambda v: 300.0, start=0.93)
        x0, y0 = SQ[1]
        S.cam = ch7_push(B.cam_point(x0 + 160, y0 + 240, 1.85), (1.0, 960, 540), 0.6, S.dur - 1.0)
    out.append(BS(t10002, d10002, '10002 a link in the chain', seed=1002))

    # ------------------------------------------------ 10101 what we do not know
    t10101 = TM.w(101, 'What we still') - 0.25

    def d10101(S):
        sk = S.sk
        ch7_scene_board(sk)
        ch7_slip(sk, 'WHAT WE DO NOT KNOW', 960, 60, 0.4, size=40)
        qs = [('pylos', 'burned Pylos', (-120, 70)), ('ugarit', 'burned Ugarit', (-40, 80)),
              ('hattusa', 'Hittite court', (-30, 70))]
        cams = []
        for key, ph, (dx, dy) in qs:
            u = S.t(TM.w(101, ph)) - 0.4
            x, y = B.pin_xy(key)
            cx, cy = x + dx, y + dy
            ch7_card_slip(sk, cx - 50, cy - 10, 100, 120, u, L=8.0)
            sk.on(8.4).at(u + 0.2)
            K._text(sk, '?', cx, cy + 62, size=84, red=True, dur=0.2)
            sk.on(4.5).at(u + 0.35)
            sk.add(seg((cx, cy - 10), (x, y)), w=1.2, a=0.6, wob=0.2, dur=0.2)
            cams.append((u, (cx + 10, cy - 10)))
        keys = [(0.0, (1.0, 960.0, 540.0)), (cams[0][0] - 1.0, (1.0, 960.0, 540.0))]
        for u, (x, y) in cams:
            keys.append((u + 0.3, B.cam_point(x, y + 40, 1.8)))
        keys.append((S.dur, B.cam_point(cams[-1][1][0] - 40, cams[-1][1][1] + 50, 1.9)))
        S.cam = lambda u: env(u, keys)
    out.append(BS(t10101, d10101, '10101 what we do not know', seed=1011))

    # ------------------------------------------------ 10201 / 10202 what came after
    t10201 = TM.w(102, 'And what came') - 0.25
    t10202 = TM.w(102, 'Iron working') - 0.25

    def d10201(S):
        sk = S.sk
        m = B.paper_map(sk, pre=True)
        d = S.t(TM.we(102, 'darkness'))
        S.night = lambda u: 0.72 * (1 - ss((u - 0.4) / max(0.5, d - 0.2)))
        S.cam = myth.drift(1.12, (1000, 520), 1.06, (980, 530), S.dur)
    out.append(BS(t10201, d10201, '10201 not only darkness', seed=1021))

    def d10202(S):
        ch7_after(S, TM)
    out.append(BS(t10202, d10202, '10202 iron, alphabet, new kingdoms', seed=1022))

    # ------------------------------------------------ 10301 / 10302 a chain, not a killer; case closed
    t10301 = TM.w(103, 'We went looking') - 0.25

    def d10301(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk, slips_on1=True)
        ch7_bead(sk, ths, 0.0, speed=lambda v: 260.0, start=0.3)
        ch7_slip(sk, 'A CHAIN, NOT A KILLER', 960, 470, S.t(TM.w(103, 'a chain')) - 0.1, size=40)
        S.cam = myth.drift(1.0, (960, 540), 1.08, (960, 520), S.dur)
    out.append(BS(t10301, d10301, '10301 a chain, not a killer', seed=1031))

    t10302 = TM.w(103, 'The Sea Peoples are') - 0.25

    def d10302(S):
        sk = S.sk
        hs, ths = ch7_loop_board(sk, slips_on1=True)
        ch7_slip(sk, 'A CHAIN, NOT A KILLER', 960, 470, -5, size=40)
        ch7_bead(sk, ths, 0.0, speed=lambda v: max(0.0, 260.0 - 40 * v), start=0.62)
        th = S.t(TM.w(103, 'closed')) - 0.05
        h = B.stamp(sk, 960, 640, th - 0.1, ang=-0.1, s=1.05, word='CASE CLOSED')
        cam = ch7_push((1.08, 960, 520), (1.32, 960, 590), 0.0, S.dur)
        S.cam = B.thump_cam(cam, h['t_hit'], 4.0)
    out.append(BS(t10302, d10302, '10302 case closed', seed=1032))
    return out


# ================================================================ 9402 the coast: carts and boats
def ch7_coast(sk):
    sk.on(0)
    sk.wash(K._rect(-40, -40, 1960, 450), (200, 208, 206), 0.32, 0.0)
    shore = smooth((1240, 440), (1330, 600), (1480, 820), (1700, 1120), n=60)
    # far hills over the land
    sk.on(1)
    hills = smooth((-40, 430), (220, 360), (470, 395), (760, 330), (1020, 390), (1240, 440), n=120)
    sk.add(hills, w=1.8, a=0.5)
    sk.wash(np.vstack([hills, [(1240, 450), (-40, 450)]]), (140, 150, 108), 0.3, 0.0)
    # the sea on the right
    sk.on(2)
    sk.add(seg((1240, 440), (1960, 440)), w=1.4, a=0.55)
    sk.wash(np.vstack([[(1240, 440), (1960, 440), (1960, 1120)], shore[::-1]]), (112, 146, 148), 0.42, 0.0)
    sk.wash(np.vstack([shore, (shore + (60, 0))[::-1]]), (150, 170, 160), 0.25, 0.0)
    for i in range(8):
        y = 500 + i * 70
        x0 = 1300 + (y - 440) * 0.62 + 60
        sk.add(seg((x0, y), (x0 + 120 + 10 * i, y)), w=1.0, a=0.28)
    # the land, the road down to the beach
    sk.on(3)
    sk.wash(np.vstack([[(-40, 450), (1240, 450)], shore, [(-40, 1120)]]), (204, 176, 126), 0.36, 0.0)
    sk.add(shore, w=2.2, a=0.75)
    road_a = smooth((-40, 900), (500, 850), (1000, 780), (1380, 720), n=60)
    road_b = smooth((-40, 990), (500, 935), (1000, 850), (1410, 770), n=60)
    sk.add(road_a, w=2.0, a=0.7)
    sk.add(road_b, w=2.0, a=0.7)
    sk.wash(np.vstack([road_a, road_b[::-1]]), (226, 206, 158), 0.45, 0.0)
    for x, y in ((140, 1040), (420, 1010), (760, 960), (300, 620), (700, 560), (980, 600)):
        sk.add(smooth((x, y), (x + 14, y - 16), (x + 26, y)), w=1.3, a=0.45)
    myth.predrawn(sk, 0)


def ch7_coast_dyn(u):
    out = []
    # the ox-cart and walkers on the road, left to right
    its, an = PB.oxcart_items(260, 935, 0.72, 1, u, L=40, speed=30.0)
    out += its
    for i, (kind, x0, y0) in enumerate((('refugee_woman', 620, 905), ('refugee_child', 700, 896), ('refugee_man', 790, 884))):
        F = CB.fig(kind, 'walk', (u * 0.9 + 0.33 * i) % 1)
        out += CB.fig_items(F, x0 + 24 * u, y0 - 3.5 * u, 0.55 if kind != 'refugee_child' else 0.4, 1, 'sil', 41 + i)
    # boats pushed off the beach and one already out
    its_, _ = PB.ship_items('merchant', 1560 + 12 * u, 790, s=0.55, f=1, u=u, L=30, bob=0.5, wake=0.6, speed=0.0)
    out += its_
    its_, _ = PB.ship_items('merchant', 1700 + 20 * u, 560, s=0.36, f=1, u=u + 1.3, L=29, bob=0.6, wake=0.8, speed=0.0)
    out += its_
    for i in range(2):
        F = CB.fig('refugee_man', 'walk', (u * 0.6 + i * 0.5) % 1)
        out += CB.fig_items(F, 1420 + i * 60 + 14 * u, 900 + i * 10, 0.45, 1, 'sil', 31)
    return out


# ================================================================ 9702 the timeline
def ch7_timeline(sk, S, TM):
    y = 600
    X = lambda yr: 960 + (1177 - yr) * 14.0        # 1250 .. 1100 -> x
    sk.on(5).at(0)
    sk.add(seg((X(1250), y), (X(1100), y)), w=3.0)
    for yr in range(1250, 1099, -10):
        h = 26 if yr % 50 == 0 else 12
        sk.add(seg((X(yr), y - h), (X(yr), y + h)), w=2.0 if h > 20 else 1.4)
        if yr % 50 == 0:
            K._text(sk, f'{yr}', X(yr), y + 62, size=40, dur=0.2)
    K._text(sk, 'BCE', X(1100) + 70, y + 6, size=34, anchor='lm', dur=0.2)
    sk.red(seg((X(1177), y - 60), (X(1177), y + 26)), w=4.0)
    K._text(sk, '1177', X(1177), y - 90, size=44, red=True, dur=0.2)
    myth.predrawn(sk, 0)
    u_b = S.t(TM.w(97, 'two generations')) - 0.3
    u_1 = S.t(TM.w(97, 'twelve hundred')) - 0.2
    u_2 = S.t(TM.w(97, 'eleven fifty'))
    # the band widens from 1177 to 1200..1150 (dynamic wash)

    def band(u):
        k = ss((u - u_b) / 2.2) if u > u_b else 0.0
        k2 = ss((u - u_1) / 1.2) if u > u_1 else 0.0
        a0 = X(1177) + (X(1200) - X(1177)) * max(k * 0.5, k2)
        a1 = X(1177) + (X(1150) - X(1177)) * max(k * 0.5, ss((u - u_2) / 1.0) if u > u_2 else 0.0)
        if k <= 0:
            return []
        P = K._rect(a0, y - 20, a1, y + 20)
        return [('w', P, (62, 138, 120), 0.55 * min(1, k * 2), 4.5), ('s', K._close(P), 2.0, 0.8 * min(1, k * 2), 4.6)]
    S.dyn = band
    # generation brackets
    sk.on(6).at(u_b + 0.2)
    for a, b in ((1200, 1175), (1175, 1150)):
        P = smooth((X(a), y + 110), (X(a), y + 128), ((X(a) + X(b)) / 2, y + 128), ((X(a) + X(b)) / 2, y + 142), n=20)
        Q = smooth(((X(a) + X(b)) / 2, y + 142), ((X(a) + X(b)) / 2, y + 128), (X(b), y + 128), (X(b), y + 110), n=20)
        sk.add(P, w=2.0, wob=0.2, dur=0.3)
        sk.add(Q, w=2.0, wob=0.2, dur=0.3)
    K._text(sk, 'one generation', (X(1200) + X(1175)) / 2, y + 182, size=32, font='serif_i', dur=0.3)
    K._text(sk, 'another', (X(1175) + X(1150)) / 2, y + 182, size=32, font='serif_i', dur=0.3)
    sk.at(max(u_2 + 0.4, u_b + 1.0))
    K._text(sk, 'about 1200 to 1150 BCE', 960, 340, size=58, font='serif_i', dur=0.5)
    S.cam = myth.drift(1.25, (X(1177) + 60, 600), 1.0, (960, 560), S.dur)


# ================================================================ 9801 / 9901 nine names
NAMES = ['Peleset', 'Thekel', 'Shekelesh', 'Denyen', 'Weshesh', 'Sherden', 'Lukka', 'Teresh', 'Ekwesh']
GUESS = {'Sherden': 'Sardinia?', 'Shekelesh': 'Sicily?', 'Lukka': 'Lycia?'}
NC_W, NC_H = 270, 84
COLS = {'PLACED': 330, 'GUESSED': 960, 'UNKNOWN': 1590}


def ch7_name_layout():
    grid = {}
    for i, nm in enumerate(NAMES):
        r, c = divmod(i, 3)
        grid[nm] = (960 + (c - 1) * 300, 600 + r * 118)
    final = {'Peleset': (COLS['PLACED'], 270)}
    for i, nm in enumerate(['Sherden', 'Shekelesh', 'Lukka']):
        final[nm] = (COLS['GUESSED'], 270 + i * 106)
    for i, nm in enumerate(['Thekel', 'Denyen', 'Weshesh', 'Teresh', 'Ekwesh']):
        final[nm] = (COLS['UNKNOWN'] + (i % 2) * 10 - 5, 270 + i * 106)
    return grid, final


def ch7_names(S, TM):
    sk = S.sk
    sk.cork = True
    B._side(sk)
    grid, final = ch7_name_layout()
    tm = {}
    u_names = S.t(TM.w(98, 'nine names')) - 0.3
    appear = {nm: u_names + 0.11 * i for i, nm in enumerate(NAMES)}
    tm['Peleset'] = S.t(TM.w(98, 'the Peleset')) + 0.1
    ug = S.t(TM.w(98, 'reasonable guesses')) - 0.4
    for i, nm in enumerate(['Sherden', 'Shekelesh', 'Lukka']):
        tm[nm] = ug + 0.35 * i
    ur = S.t(TM.w(99, 'The rest')) + 0.1
    for i, nm in enumerate(['Thekel', 'Denyen', 'Weshesh', 'Teresh', 'Ekwesh']):
        tm[nm] = ur + 0.3 * i
    hdr = {'PLACED': tm['Peleset'] - 0.3, 'GUESSED': ug - 0.3, 'UNKNOWN': ur - 0.3}
    u_map = S.t(TM.w(98, 'Philistine cities')) - 0.3
    # the question, already on the board; pile headers (pinned slips along the top)
    ch7_slip(sk, 'WHO WERE THE SEA PEOPLES?', 960, 965, -5, size=44)
    for k, x in COLS.items():
        ch7_slip(sk, k, x, 160, hdr[k], size=40)
    # the Philistine coast sketch under PLACED: a coastline and five towns
    x0, y0 = COLS['PLACED'] - 150, 360
    ch7_card_slip(sk, x0, y0, 300, 340, u_map, L=7.0)
    sk.on(7.4).at(u_map + 0.15)
    coast = smooth((x0 + 200, y0 + 40), (x0 + 175, y0 + 130), (x0 + 140, y0 + 215), (x0 + 100, y0 + 300), n=40)
    sk.add(coast, w=2.0, wob=0.3, dur=0.35)
    sk.wash(np.vstack([coast, [(x0 + 8, y0 + 300), (x0 + 8, y0 + 40)]]), (120, 150, 150), 0.3, 0.3)
    towns = [(x0 + 200, y0 + 100), (x0 + 172, y0 + 160), (x0 + 150, y0 + 230), (x0 + 240, y0 + 175), (x0 + 230, y0 + 250)]
    for i, (tx, ty) in enumerate(towns):
        sk.at(u_map + 0.4 + 0.12 * i)
        sk.inkfill(ellpoly(tx, ty, 7, 7, 12), dur=0.1)
    sk.at(u_map + 1.0)
    K._text(sk, 'five Philistine towns', x0 + 150, y0 + 310, size=28, font='serif_i', dur=0.2)
    B.thread(sk, (COLS['PLACED'], 270 + NC_H / 2 - 6), (x0 + 150, y0 + 18), u_map + 0.2, 0.6, 1, sag=10)
    # the moving name cards: paper patches whose outline is updated every frame (in dyn, before the paper mask is
    # drawn) + ink
    ents = []
    for nm in NAMES:
        p = dict(P=K._rect(0, 0, 1, 1), t0=1e9, d=0.0, out=None)
        sk.papers.append(p)
        ents.append((nm, p))
    MOVE = 0.9

    def where(nm, u):
        a, b = grid[nm], final[nm]
        k = ss((u - tm[nm]) / MOVE)
        lift = math.sin(math.pi * k) * 18
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - lift), k

    def dyn(u):
        out_ = []
        for i, (nm, p) in enumerate(ents):
            ta = appear[nm]
            if u < ta:
                p['t0'] = 1e9
                continue
            fa = min(1.0, (u - ta) / 0.2)
            (x, y), k = where(nm, u)
            jit = (i * 37 % 7 - 3) * 0.004
            R = rot(K._rect(x - NC_W / 2, y - NC_H / 2, x + NC_W / 2, y + NC_H / 2), (x, y), jit)
            p['P'] = R
            p['t0'] = ta
            p['d'] = 0.2
            L = 20 + i * 0.5 + (10 if 0.0 < k < 1.0 else 0)
            out_.append(('w', R + (5, 8), B.SHADOW_W, 0.4 * fa, L - 0.2))
            out_.append(('f', R, fa, L))
            out_.append(('s', K._close(R), 1.6, 0.7 * fa, L + 0.1))
            gk = min(1.0, max(0.0, (u - tm[nm] - MOVE * 0.8) / 0.25)) if nm in GUESS else 0.0
            pay = dict(txt=nm.upper(), x=x, y=y + 4 - 14 * gk, size=36, font='serif', anchor='mm', red=False, track=4)
            out_.append(('t', pay, fa, 1.0, L + 0.2))
            if gk > 0:
                pay2 = dict(txt=GUESS[nm], x=x, y=y + 26, size=26, font='serif_i', anchor='mm', red=True, track=0)
                out_.append(('t', pay2, gk, 1.0, L + 0.2))
            out_.append(('w', ellpoly(x, y - NC_H / 2 + 11, 6, 6, 12), (190, 146, 66), 0.9 * fa, L + 0.3))
            out_.append(('s', ellpoly(x, y - NC_H / 2 + 11, 6, 6, 12), 1.2, 0.8 * fa, L + 0.3))
        return out_
    S.dyn = dyn
    keys = [(0.0, (1.5, 960.0, 760.0)), (u_names - 0.6, (1.35, 960.0, 700.0)), (u_names + 1.2, (1.0, 960.0, 540.0)),
            (ur + 0.8, (1.0, 960.0, 540.0)), (ur + 2.4, (1.35, 1260.0, 500.0)), (S.dur, (1.42, 1280.0, 490.0))]
    S.cam = lambda u: B._clamp(*env(u, keys))


# ================================================================ 9902 several peoples
def ch7_peoples(S, TM):
    sk = S.sk
    SB.set_ground(sk, 'paper', pre=True, width=3200)
    sk.on(2).at(0)
    gy = 900
    sk.add(smooth((-40, gy + 6), (1200, gy - 4), (3200, gy + 8), n=80), w=2.0, a=0.6)
    sk.wash(K._rect(-40, gy, 3200, 1120), (206, 182, 140), 0.3, 0.0)
    for x in range(40, 3100, 230):
        sk.add(seg((x, gy + 50 + (x * 7) % 30), (x + 60, gy + 50 + (x * 7) % 30)), w=1.0, a=0.3)
    # the burned gate at the far right, already there: soot over the opening and thin smoke
    CB.gate(sk, 2620, gy, s=0.85, pre=True, layer=10)
    sk.on(11).at(0)
    for k in range(4):
        x = 2650 + k * 75
        sk.add(smooth((x, gy - 330), (x - 24, gy - 420), (x + 18, gy - 510), (x - 12, gy - 610), n=24), w=1.6, a=0.3)
    myth.predrawn(sk, 0)
    groups = [('some raiders', 'raiders', 500), ('hired soldiers', 'soldiers', 1100),
              ('families', 'families', 1750), ('burned palaces', 'greece', 2450)]
    times = {key: S.t(TM.w(99, ph)) - 0.35 for ph, key, x in groups}
    sk.on(60).at(0.2)
    K._text(sk, 'several peoples, not one', 760, 330, size=60, font='serif_i', dur=0.6)
    for ph, key, x in groups:
        sk.on(60).at(times[key] + 0.35)
        txt = {'raiders': 'raiders', 'soldiers': 'hired soldiers', 'families': 'families looking for land',
               'greece': 'from the palaces of Greece?'}[key]
        K._text(sk, txt, x, gy + 110, size=42, font='serif_i', dur=0.3)

    def dyn(u):
        out_ = []
        a = lambda key: min(1.0, max(0.0, (u - times[key]) / 0.25))
        if a('raiders') > 0:
            its = CB.warriors_items(u, 380, gy, s=0.8, f=1, n=2, L=40, seed=2, gap=190)
            out_ += [it[:3] + (it[3] * a('raiders'),) + it[4:] if it[0] in ('s', 'w') else
                     it[:2] + (it[2] * a('raiders'),) + it[3:] for it in its]
        if a('soldiers') > 0:
            for i in range(2):
                F = CB.fig('sea_horned', 'spear' if i == 0 else 'stand')
                out_ += CB.fig_items(F, 1020 + i * 150, gy, 0.8, 1, 'sil', 40 + i, a=a('soldiers'))
        if a('families') > 0:
            its, an = PB.oxcart_items(1600, gy, 0.7, 1, 0.0, L=40, speed=0.0)
            out_ += [it[:3] + (it[3] * a('families'),) + it[4:] if it[0] in ('s', 'w') else
                     it[:2] + (it[2] * a('families'),) + it[3:] for it in its]
            for i, kind in enumerate(('sea_woman', 'sea_child')):
                F = CB.fig(kind, 'stand')
                out_ += CB.fig_items(F, 1560 - i * 80, gy, 0.78 if i == 0 else 0.5, 1, 'sil', 42, a=a('families'))
        if a('greece') > 0:
            F = CB.fig('refugee_man', 'walk', (u * 0.6) % 1)
            out_ += CB.fig_items(F, 2480 - 34 * (u - times['greece']), gy, 0.8, -1, 'sil', 42, a=a('greece'))
        return out_
    S.dyn = dyn
    keys = [(0.0, (1.0, 960.0, 560.0)), (times['raiders'], (1.0, 1000.0, 560.0)),
            (times['families'] + 0.6, (1.0, 1500.0, 560.0)), (times['greece'] + 0.8, (1.0, 2140.0, 560.0)),
            (S.dur, (1.0, 2180.0, 560.0))]
    S.cam = lambda u: env(u, keys)


# ================================================================ 10202 what came after
PHOEN = {   # simple Phoenician letter shapes (our own strokes), unit box 0..1, y down
    'aleph': [[(0.1, 0.25), (0.9, 0.45)], [(0.1, 0.55), (0.9, 0.35)], [(0.55, 0.05), (0.35, 0.95)]],
    'bet': [[(0.2, 0.1), (0.75, 0.1), (0.75, 0.55), (0.2, 0.55)], [(0.75, 0.55), (0.75, 0.95)]],
    'gimel': [[(0.25, 0.95), (0.55, 0.1), (0.85, 0.45)]],
    'dalet': [[(0.2, 0.15), (0.8, 0.15), (0.6, 0.65), (0.2, 0.15)], [(0.6, 0.65), (0.6, 0.95)]],
    'he': [[(0.75, 0.1), (0.75, 0.95)], [(0.75, 0.1), (0.15, 0.1)], [(0.75, 0.4), (0.15, 0.4)], [(0.75, 0.7), (0.15, 0.7)]],
    'waw': [[(0.2, 0.1), (0.5, 0.4), (0.8, 0.1)], [(0.5, 0.4), (0.5, 0.95)]],
}


def ch7_letters_items(x, y, s, k, L=50, a=1.0):
    """the letters as ink strokes, written right to left (as Phoenician was), k = how many are written (float)"""
    out = []
    for i, nm in enumerate(['aleph', 'bet', 'gimel', 'dalet', 'he', 'waw']):
        f = min(1.0, max(0.0, k - i))
        if f <= 0:
            break
        xx = x - i * 1.25 * s
        for P in PHOEN[nm]:
            Q = np.array([(xx + px * s, y + py * s) for px, py in P])
            if f < 1 and len(Q) > 1:
                Q = ink2.cut(smooth(*Q, n=10) if len(Q) > 2 else seg(Q[0], Q[1], 10), f)
            if len(Q) > 1:
                out.append(('s', Q, 3.2, a, L))
    return out


def ch7_after(S, TM):
    sk = S.sk
    m = B.paper_map(sk, pre=True)
    sk.cork = False
    P = m['P']
    # iron: small blades glint across the map as 'Iron working spread' is said
    ui = S.t(TM.w(102, 'Iron working'))
    sites = [(33.0, 35.1), (35.5, 33.6), (32.5, 38.5), (28.0, 37.3), (23.0, 37.8), (35.2, 31.8), (25.0, 35.2)]
    blades = []
    for i, (lon, lat) in enumerate(sites):
        x, y = P(lon, lat)
        blades.append((x, y, ui + 0.15 + 0.32 * i))
    sk.on(30)
    for x, y, t in blades:
        sk.at(t)
        Q = np.array([(x - 30, y + 10), (x + 18, y - 8), (x + 30, y - 14), (x + 20, y - 4), (x - 28, y + 14)]) * 1.7 - (0.7 * x, 0.7 * y)
        sk.wash(Q, (110, 114, 120), 0.85, 0.2)
        sk.add(K._close(Q), w=1.8, wob=0.1, dur=0.15)
        sk.add(seg((x - 51, y + 17), (x - 78, y + 31)), w=6.0, wob=0.1, dur=0.1)
        sk.red(seg((x - 30, y + 4), (x + 30, y - 16)), w=1.6, a=0.7, dur=0.1)
    sk.at(ui + 0.4)
    x0, y0 = P(35.6, 36.6)
    ch7_slip(sk, 'iron', x0 + 120, y0 - 70, ui + 0.5, size=34, font='serif_i')
    # the Phoenician ship: from the coast at Tyre westward, letters in its wake
    ua = S.t(TM.w(102, 'the Phoenicians'))
    ul = S.t(TM.w(102, 'alphabet'))
    xs, ys = P(35.0, 33.3)
    xe, ye = P(27.0, 34.0)
    # new kingdoms: soft washes in the gaps (Levant, south-east Anatolia, Syria), lettered small
    uk = S.t(TM.w(102, 'small new kingdoms'))
    kings = [((35.4, 32.9), 38), ((35.9, 34.6), 34), ((36.8, 36.4), 46), ((34.8, 31.6), 34), ((37.6, 35.0), 44)]
    cols = [(196, 150, 100), (150, 170, 120), (170, 140, 170), (200, 170, 100), (140, 160, 170)]
    sk.on(3)
    for i, ((lon, lat), r) in enumerate(kings):
        x, y = P(lon, lat)
        sk.at(uk + 0.25 * i)
        rng = np.random.default_rng(i + 5)
        Q = np.array([(x + r * (1 + 0.25 * rng.uniform(-1, 1)) * math.cos(a), y + r * 0.8 * (1 + 0.25 * rng.uniform(-1, 1)) * math.sin(a))
                      for a in np.linspace(0, 2 * math.pi, 9)[:-1]])
        Q = np.vstack([Q, Q[:1]])
        sk.wash(Q, cols[i], 0.6, 0.5)
        sk.add(Q, w=1.4, a=0.7, wob=0.4, dur=0.3)
    xk, yk = P(37.2, 33.0)
    ch7_slip(sk, 'small new kingdoms', xk + 40, yk + 120, uk + 0.6, size=34, font='serif_i')

    def dyn(u):
        if u < ua - 0.3:
            return []
        k = ss((u - ua + 0.3) / max(1.0, ul - ua + 4.0))
        x = xs + (xe - xs) * k
        y = ys + (ye - ys) * k
        a = min(1.0, (u - ua + 0.3) / 0.4)
        its, an = PB.ship_items('merchant', x, y, s=0.3, f=-1, u=u, L=60, bob=0.6, wake=0.0, sail=1.0)
        its = [it[:3] + (it[3] * a,) + it[4:] if it[0] in ('s', 'w', 'r', 'p') else it[:2] + (it[2] * a,) + it[3:]
               for it in its]
        kl = (u - ul + 0.2) * 3.0
        its += ch7_letters_items(x + 330, y + 70, 40, kl, L=61)
        return its
    S.dyn = dyn
    S.cam = myth.drift(1.3, (1150, 560), 1.08, (1000, 540), S.dur)

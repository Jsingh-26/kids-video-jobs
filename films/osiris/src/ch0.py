"""Myths in Ink, film 3 (Isis and Osiris): chapter 0 = the cold open (p1-p3) and 'what this film does' (p4-p6).
Starts at film time 0.0, no chapter card (chapter I's card is ch1's). Every time comes from TM.

Shots
  001 p1  THE OPENING FRAME (design 6): the banquet hall at night inks from the lamps outward; in the centre the long
          ornamented chest, lid open, nobody in it. Slow push-in from wide to the chest. On 'the lid is nailed shut'
          the lid comes down, and the close is the cut (design 4: the lid closing is the cut).
  002 p1  ('and the chest is thrown into the Nile') the shut chest riding dark water among reeds under an ochre moon.
          No blue: the accent is held for p22. Lateral drift with the current.
  003 p2  HARD CUT to the wall (sunk relief): close on the upper register, the king enthroned and his offering
          bearers, 'carved this story'. Slow lateral drift.
  004 p2  ('Yet not one of their texts ...') the same wall: from the two kites over the bier the camera rises to
          the middle band and THE EMPTY REGISTER is seen whole for its first two seconds, on 'how the killing is done'.
  005 p3  the desk: close on Plutarch's page, three tiny pictures ink on their words (a couch, the chest, a nail);
          the camera draws back over the desk and the bust of Plutarch inks on 'written by a Greek'.
  006 p3  ('So why would the Egyptians not write it down?') a limestone face with ruled text columns cut EMPTY.
  007 p4  the story timeline (six marks): each emblem inks on its word; Isis, Horus and Set named under marks 3-5.
  008 p5  the history timeline, first pass: the line inks under a travelling camera; Pyramid Texts, Hymn, Chester
          Beatty, Herodotus, Plutarch mark as named; then a pull back over the whole line.
  009 p6  ('Every one of them leaves something out') four insets on the desk, each with one blank patch.
  010 p6  ('So a small label in the corner ...') the wall (the king's register): the source tag 'PYRAMID TEXTS,
          c. 2350 BCE' appears whole in the corner on 'label'.
  011 p6  ('and this film will keep asking ...') cut to paper: the banquet hall again (Plutarch's telling), Greek key
          strip along the bottom, the tag now 'PLUTARCH, c. 100 CE'.

Helpers (prefixed ch0_, imported by ch7.py and chend.py):
  ch0_wall(sk, pre=True, t0=0, dur=4.5)   THE EMPTY REGISTER wall, always the same stone (same seed and rect)
  ch0_insets(sk, t0, dur, labels_t=None)  four framed insets on the desk (wall / Herodotus / Plutarch's page /
                                          papyrus), each with one blank patch; returns their boxes and blanks
  ch0_key_strip(sk, t0, dur)              the thin Greek key strip along the bottom while Plutarch is the teller
  ch0_page_pics(sk, rect, times)          three tiny ink pictures on a page (couch, chest, nail)
"""
import math
import numpy as np
from ink2 import W, H, Sketch, at_time, seg, poly, smooth, ellpoly
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets
import sets_eg as SE
import props_eg as PR
import cast_eg as CA
import wall as WL
from pal import OCHRE, UMBERW

WALL_RECT = (40, 30, 1880, 1050)
WALL_SEED = 1


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


# =================================================================== helpers
def ch0_scr(items, cam):
    """items drawn in screen coordinates (as if cam = (1, 960, 540)) -> world items for camera cam, so they stay
    fixed on screen while the camera moves (the source tag, the key strip, the end card)"""
    z, cx, cy = cam

    def P(p):
        return (np.asarray(p, float) - (W / 2, H / 2)) / z + (cx, cy)
    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            out.append((k, P(it[1]), it[2] / z, it[3], it[4]))
        elif k == 't':
            pay = dict(it[1])
            x, y = P((pay['x'], pay['y']))
            pay.update(x=float(x), y=float(y), size=pay['size'] / z, track=pay.get('track', 0) / z)
            out.append(('t', pay, it[2], it[3], it[4]))
        elif k == 'w':
            out.append(('w', P(it[1]), it[2], it[3], it[4]))
        else:
            out.append((k, P(it[1]), it[2], it[3]))
    return out


def ch0_overlay(S, items):
    """add Sketch items (timed in shot time, laid out in screen px) to the shot as a screen-fixed overlay over
    whatever S.cam does. Call after S.cam and S.dyn are set."""
    items = myth.soften_fades(items)
    prev, cam = S.dyn, S.cam

    def dyn(u):
        c = cam(u) if callable(cam) else cam
        its = list(prev(u)) if prev else []
        return its + ch0_scr(at_time(items, u), c)
    S.dyn = dyn


def ch0_wall(sk, pre=True, t0=0.0, dur=4.5, variant='empty', layer=0):
    """the wall of the empty register (design 4), always the same stone. pre=True: fully cut at the first frame"""
    i0 = len(sk.items)
    sk.on(layer)
    an = WL.wall(sk, variant, t0=t0, dur=dur, rect=WALL_RECT, seed=WALL_SEED)
    if pre:
        myth.predrawn(sk, i0)
    return an


def ch0_key_strip(sk, t0=0.0, dur=1.2, layer=95, x0=40, x1=1880, y=1044):
    """Plutarch's thin Greek key strip along the bottom margin (one edge only), clear of the tag box above it"""
    sk.on(layer)
    sk.at(t0)
    sk.occ(_rect(x0 - 10, y - 8, x1 + 10, H + 10), dur=0.2)
    i0 = len(sk.items)
    sets.meander(sk, x0, x1, y, h=22, w=1.8, a=0.85)
    sk.squeeze(i0, t0, t0 + dur)


def ch0_page_pics(sk, rect, times, layer=30):
    """three tiny ink pictures sitting among a page's lines: a banquet couch, the chest, a nail.
    rect = the page; times = (t_couch, t_chest, t_nail). A paper patch clears the lines under each picture."""
    x0, y0, x1, y1 = rect
    w = x1 - x0
    sk.on(layer)
    out = []
    spots = [(x0 + w * 0.24, y0 + (y1 - y0) * 0.30), (x0 + w * 0.70, y0 + (y1 - y0) * 0.47),
             (x0 + w * 0.34, y0 + (y1 - y0) * 0.68)]
    s = w / 352.0          # 1.0 on the close-up page
    for k, ((cx, cy), t) in enumerate(zip(spots, times)):
        if t is None:
            continue
        sk.at(t)
        rw, rh = 92 * s, 50 * s
        sk.occ(_rect(cx - rw, cy - rh, cx + rw, cy + rh), dur=0.15)
        sk.wash(_rect(cx - rw, cy - rh, cx + rw, cy + rh), (236, 224, 198), a=0.9, dur=0.15)
        if k == 0:          # a banquet couch with lion legs
            sk.add(smooth(*[(cx - 70 * s, cy + 6 * s), (cx - 72 * s, cy - 18 * s), (cx - 60 * s, cy - 24 * s)]),
                   w=1.8 * s, dur=0.15)
            sk.add(seg((cx - 70 * s, cy + 4 * s), (cx + 64 * s, cy + 4 * s)), w=2.0 * s, dur=0.15)
            sk.add(seg((cx - 70 * s, cy + 12 * s), (cx + 64 * s, cy + 12 * s)), w=1.4 * s, dur=0.12)
            for lx in (-58, 54):
                sk.add(smooth(*[(cx + lx * s, cy + 12 * s), (cx + (lx + 4) * s, cy + 26 * s),
                                (cx + (lx - 2) * s, cy + 38 * s), (cx + (lx + 8) * s, cy + 40 * s)]), w=1.6 * s,
                       dur=0.1)
        elif k == 1:        # the chest, shut
            PR.chest(sk, cx, cy + 34 * s, s=0.36 * s, state='closed', t0=t, dur=0.6, layer=layer + 2)
            sk.on(layer)
        else:               # a nail
            sk.add(seg((cx - 50 * s, cy - 6 * s), (cx + 44 * s, cy + 10 * s)), w=3.0 * s, dur=0.15)
            sk.add(seg((cx - 52 * s, cy - 18 * s), (cx - 47 * s, cy + 8 * s)), w=4.0 * s, dur=0.1)
            sk.add(seg((cx + 44 * s, cy + 10 * s), (cx + 58 * s, cy + 14 * s)), w=1.6 * s, dur=0.08)
        out.append((cx, cy))
    return out


def ch0_desk_bg(sk, seed=9, layer=0):
    """the bare desk top (wood wash and grain), fully drawn: the ground the insets lie on"""
    i0 = len(sk.items)
    sk.on(layer)
    sk.at(0.0)
    rng = np.random.default_rng(seed)
    top = _rect(-300, -200, W + 300, H + 200)
    sk.wash(top, SE.WOOD, a=0.38, dur=0.1)
    sk.wash(top, OCHRE, a=0.10, dur=0.1)
    for k in range(int(1500 / 46)):
        yy = -200 + k * 46 + rng.uniform(-8, 8)
        f = rng.uniform(150, 300)
        xs = np.linspace(-300, W + 300, 60)
        P = np.stack([xs, yy + 6 * np.sin(xs / f + k)], 1)
        a0 = rng.uniform(0, 0.4)
        n = len(P)
        sk.items.append(('s', P[int(n * a0):int(n * min(1, a0 + rng.uniform(0.3, 0.7)))], 0.9, 0.22, sk.layer, 0.0,
                         0.1))
    myth.predrawn(sk, i0)


def ch0_tl_icon(sk, kind, x, y, s=1.0, t0=0.0, dur=0.6, layer=10):
    """small ink emblems for the history timeline, standing on (x, y): 'pyramid' | 'stela' | 'roll'"""
    sk.on(layer)
    sk.at(t0)
    i0 = len(sk.items)

    def P(*pts):
        return np.array([(x + px * s, y + py * s) for px, py in pts], float)
    if kind == 'pyramid':
        sk.occ(P((-70, 0), (0, -84), (70, 0)), dur=0.1)
        sk.wash(P((-70, 0), (0, -84), (70, 0)), (214, 190, 150), a=0.5, dur=0.3)
        sk.add(P((-70, 0), (0, -84), (70, 0), (-70, 0)), w=2.2)
        sk.add(P((0, -84), (14, 0)), w=1.4, a=0.7)
        for k in range(1, 5):
            yy = -84 + k * 17
            hw = 70 * (yy + 84) / 84
            sk.add(P((-hw, yy), (hw, yy)), w=0.9, a=0.45)
    elif kind == 'stela':
        out = np.vstack([P((-36, 0), (-36, -70)), smooth(*P((-36, -70), (-30, -96), (0, -104), (30, -96), (36, -70))),
                         P((36, -70), (36, 0), (-36, 0))])
        sk.occ(out, dur=0.1)
        sk.wash(out, (214, 200, 176), a=0.5, dur=0.3)
        sk.add(out, w=2.2)
        sk.add(smooth(*P((-26, -76), (0, -88), (26, -76))), w=1.2, a=0.7)
        for k in range(4):
            sk.add(P((-24 + 16 * k, -64), (-24 + 16 * k, -10)), w=1.0, a=0.55)
    else:   # a papyrus roll, partly opened
        sk.occ(P((-60, -58), (40, -58), (40, 0), (-60, 0)), dur=0.1)
        sk.wash(P((-60, -58), (40, -58), (40, 0), (-60, 0)), (226, 204, 156), a=0.6, dur=0.3)
        sk.add(P((-60, -58), (40, -58), (40, 0), (-60, 0), (-60, -58)), w=2.0)
        for k in range(4):
            sk.add(P((-46 + 22 * k, -48), (-46 + 22 * k, -10)), w=0.9, a=0.5)
        sk.occ(np.array(ellpoly(x + 52 * s, y - 29 * s, 14 * s, 31 * s)), dur=0.1)
        sk.wash(np.array(ellpoly(x + 52 * s, y - 29 * s, 14 * s, 31 * s)), (206, 180, 130), a=0.6, dur=0.3)
        E = np.array(ellpoly(x + 52 * s, y - 29 * s, 14 * s, 31 * s, n=30))
        sk.add(np.vstack([E, E[:1]]), w=2.0)
    sk.squeeze(i0, t0, t0 + dur)


INSET_W, INSET_H = 380, 300


def ch0_inset_boxes(y0=330, gap=56):
    x = (W - (4 * INSET_W + 3 * gap)) / 2
    return [(x + k * (INSET_W + gap), y0, x + k * (INSET_W + gap) + INSET_W, y0 + INSET_H) for k in range(4)]


def _dashed(sk, r, t, a=0.7, w=1.6, dash=12, gap=9):
    """a dashed frame round a blank patch (drawn whole quickly)"""
    x0, y0, x1, y1 = r
    P = np.vstack([seg((x0, y0), (x1, y0)), seg((x1, y0), (x1, y1)), seg((x1, y1), (x0, y1)), seg((x0, y1), (x0, y0))])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = int(d[-1] // (dash + gap))
    for k in range(n):
        a_, b_ = k * (dash + gap), k * (dash + gap) + dash
        pa = (np.interp(a_, d, P[:, 0]), np.interp(a_, d, P[:, 1]))
        pb = (np.interp(b_, d, P[:, 0]), np.interp(b_, d, P[:, 1]))
        sk.items.append(('s', np.array([pa, pb]), w, a, sk.layer, t + 0.4 * k / n, 0.05))


def ch0_insets(sk, t0=0.0, dur=3.0, boxes=None, layer=20, marks_t=None, labels=None, labels_t=None, seed=5):
    """four framed insets on the desk, each with ONE blank patch: (0) a wall, its middle band uncut; (1) Herodotus's
    bust over a blank name plaque; (2) Plutarch's page with blank lines; (3) a papyrus with a blank between columns.
    marks_t: times at which a dashed frame marks each blank (None: no marks). labels: four (name, what) pairs lettered
    under the insets at labels_t. Returns {'boxes', 'blanks'}."""
    boxes = boxes or ch0_inset_boxes()
    blanks = []
    per = dur / 4.0
    for k, (x0, y0, x1, y1) in enumerate(boxes):
        t = t0 + per * k
        L = layer + 10 * k
        sk.on(L)
        sk.at(t)
        # the inset: a shadow, a paper mount, a thin double frame
        sk.wash(_rect(x0 + 10, y0 + 12, x1 + 12, y1 + 14), (90, 66, 46), a=0.35, dur=0.3)
        sk.occ(_rect(x0 - 12, y0 - 12, x1 + 12, y1 + 12), dur=0.2)
        sk.wash(_rect(x0 - 12, y0 - 12, x1 + 12, y1 + 12), (240, 230, 208), a=0.6, dur=0.2)
        sk.add(np.vstack([seg((x0 - 12, y0 - 12), (x1 + 12, y0 - 12)), seg((x1 + 12, y0 - 12), (x1 + 12, y1 + 12)),
                          seg((x1 + 12, y1 + 12), (x0 - 12, y1 + 12)), seg((x0 - 12, y1 + 12), (x0 - 12, y0 - 12))]),
               w=2.0, dur=per * 0.2)
        sk.on(L + 1)
        if k == 0:      # the wall: three registers, the middle one uncut
            i0 = len(sk.items)
            an = WL.wall(sk, 'empty', t0=sk.t, dur=per * 0.7, rect=(x0, y0, x1, y1), seed=WALL_SEED, cols=False)
            e = an['empty']
            blanks.append((e[0] + 6, e[1] + 6, e[2] - 6, e[3] - 6))
        elif k == 1:    # Herodotus: a bust on a plinth, the name plaque left blank
            sk.wash(_rect(x0, y0, x1, y1), (214, 200, 176), a=0.5, dur=0.3)
            cx = (x0 + x1) / 2
            px0, px1, py0, py1 = cx - 90, cx + 90, y1 - 70, y1 - 22
            sk.add(np.vstack([seg((px0, py0), (px1, py0)), seg((px1, py0), (px1, py1)), seg((px1, py1), (px0, py1)),
                              seg((px0, py1), (px0, py0))]), w=2.0, dur=0.3)
            sk.add(seg((px0 + 8, py0 + 8), (px1 - 8, py0 + 8)), w=1.0, a=0.6, dur=0.1)
            CA.place(sk, 'herodotus', 'bust', cx, py0 - 4, s=0.30, t0=sk.t, dur=per * 0.55, layer=L + 3)
            sk.on(L + 1)
            blanks.append((px0 + 14, py0 + 14, px1 - 14, py1 - 8))
        elif k == 2:    # Plutarch's page: lines of text, three lines left blank
            sk.wash(_rect(x0, y0, x1, y1), (244, 236, 216), a=0.7, dur=0.3)
            rng = np.random.default_rng(seed + k)
            ys = np.arange(y0 + 34, y1 - 20, 19)
            gap_rows = set(range(6, 9))
            tt = sk.t
            for j, yy in enumerate(ys):
                if j in gap_rows:
                    continue
                xa, xb = x0 + 34, x1 - 34 - (rng.uniform(40, 120) if j % 5 == 4 else 0)
                xs = np.linspace(xa, xb, 40)
                P = np.stack([xs, yy + 1.6 * np.sin(xs / 7.0 + j)], 1)
                sk.items.append(('s', P, 1.3, 0.75, sk.layer, tt + per * 0.5 * j / len(ys), 0.12))
            blanks.append((x0 + 26, ys[6] - 12, x1 - 26, ys[8] + 12))
        else:           # a papyrus: dashed columns either side of an uncut gap
            WL.papyrus_ground(sk, x0 + 6, x1 - 6, y0 + 30, y1 - 30, t0=sk.t, dur=per * 0.3, seed=seed + 4,
                              borders=True, joins=False)
            sk.on(L + 6)
            WL.text_columns(sk, x0 + 30, y0 + 62, x0 + 140, y1 - 62, 3, 'dash', t0=t + per * 0.35, dur=per * 0.3,
                            seed=seed + 7)
            WL.text_columns(sk, x1 - 140, y0 + 62, x1 - 30, y1 - 62, 3, 'dash', t0=t + per * 0.45, dur=per * 0.3,
                            seed=seed + 8)
            blanks.append((x0 + 160, y0 + 62, x1 - 160, y1 - 62))
        if marks_t is not None:
            sk.on(L + 9)
            _dashed(sk, blanks[-1], marks_t[k])
        if labels is not None:
            sk.on(L + 9)
            nm, what = labels[k]
            cx = (x0 + x1) / 2
            sk.at(labels_t[k])
            C._text(sk, nm, cx, y1 + 56, size=42, font='serif', dur=0.3, track=4)
            sk.at(labels_t[k] + 0.35)
            C._text(sk, what, cx, y1 + 108, size=44, font='serif_i', dur=0.35)
    return dict(boxes=boxes, blanks=blanks)


# =================================================================== shots
def shots(TM):
    out = []

    # ---------------------------------------------------------------- 001 the opening frame
    t_close = TM.w(1, 'and the chest is thrown') - 0.25

    def s001(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night', t0=0.2, dur=7.0)
        S.night = an['night']
        cx, cy = an['chest'][0], an['floor'] + 22
        t_lid = S.t(TM.w(1, 'the lid is nailed'))
        t_shut = S.t(TM.we(1, 'nailed shut,'))
        fl = an['dyn'].get('flames') if isinstance(an.get('dyn'), dict) else None
        S.cam = drift(1.0, (960, 540), 1.75, (cx, cy - 150), S.dur)
        # the open chest inks once the hall is up (a scratch sketch, shown until the lid starts to fall)
        ck = Sketch(1011)
        PR.chest(ck, cx, cy, s=1.0, state='open', t0=5.8, dur=0.9, layer=40)
        chest_ink = myth.soften_fades(ck.items)

        def dyn(u):
            if u < t_lid:
                its = at_time(chest_ink, u)
            else:
                its = PR.chest_dyn(u, cx, cy, s=1.0, t0=t_lid, dur=max(0.6, min(t_shut, S.dur - 0.15) - t_lid), layer=40,
                                   lid_from=1.0, lid_to=0.0, state='open')
            if fl:
                its = list(fl(u)) + list(its)
            return its
        S.dyn = dyn
    out.append(Shot(0.0, s001, name='001 the banquet hall at night, the open chest; the lid comes down', seed=101))

    # ---------------------------------------------------------------- 002 the Nile at night
    def s002(S):
        sk = S.sk
        an = SE.set_nile(sk, 'river', pre=True, x0=-200, width=2400)
        S.night = an['night']
        fx, fy = an['float']
        wat = an['dyn'].get('water')
        S.cam = drift(1.25, (fx - 120, fy - 110), 1.32, (fx + 90, fy - 120), S.dur)

        def dyn(u):
            its = PR.chest_float_dyn(u, fx + 14 * u, fy, s=0.8, layer=40, line=False)
            return (list(wat(u)) if wat else []) + its
        S.dyn = dyn
    out.append(Shot(t_close, s002, name='002 the shut chest on the dark Nile (no blue yet)', seed=102))

    # ---------------------------------------------------------------- 003 / 004 the wall, the empty register
    def s003(S):
        ch0_wall(S.sk, pre=True)
        S.cam = drift(2.05, (560, 238), 2.05, (1100, 232), S.dur)
    out.append(Shot(TM.ps(2) - 0.25, s003, name='003 HARD CUT: the wall, the king enthroned (carved)', seed=103))

    t_how = TM.w(2, 'his brother felled')

    def s004(S):
        ch0_wall(S.sk, pre=True)
        u1 = S.t(t_how) - 0.4
        keys = [(0.0, (2.0, 1010.0, 850.0)), (1.2, (2.0, 1010.0, 850.0)), (u1, (1.0, 960.0, 540.0)),
                (S.dur, (1.04, 960.0, 545.0))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.w(2, 'Yet their spells') - 0.25, s004,
                    name='004 the kites over the bier, up to THE EMPTY REGISTER (first seen)', seed=104))

    # ---------------------------------------------------------------- 005 the desk, Plutarch's page
    def s005(S):
        sk = S.sk
        an = SE.set_desk_eg(sk, 'desk', t0=0.0, pre=True)   # fix (QC pop at the page's arrival): opens on the finished page
        page = an['pages'][1]
        times = (S.t(TM.w(3, 'banquet,')), S.t(TM.w(3, 'the chest,')) + 0.15, S.t(TM.w(3, 'the nails:')) + 0.15)
        ch0_page_pics(sk, page, times, layer=30)
        bx, by = an['bust']
        t_greek = S.t(TM.w(3, 'a Greek.'))
        CA.place(sk, 'plutarch', 'bust', bx, by, s=0.5, t0=t_greek - 0.6, dur=1.4, layer=60)
        px = (page[0] + page[2]) / 2
        py = (page[1] + page[3]) / 2
        u_back = S.t(TM.w(3, 'almost all'))
        keys = [(0.0, (3.4, px - 10, py - 30)), (u_back, (3.2, px, py - 20)), (t_greek + 0.3, (1.25, 1150.0, 600.0)),
                (S.dur, (1.32, 1210.0, 590.0))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.ps(3) - 0.25, s005, name="005 the desk: Plutarch's page, a couch, the chest, a nail; his bust",
                    seed=105))

    # ---------------------------------------------------------------- 006 the uncut text columns
    def s006(S):
        sk = S.sk
        i0 = len(sk.items)
        WL.wall_slab(sk, (-40, -40, 1960, 1120), t0=0.0, dur=0.6, seed=7)
        myth.predrawn(sk, i0)
        WL.registers(sk, (-40, 120, 1960, 960), n=1, t0=0.0, dur=0.3)
        myth.predrawn(sk, i0)
        WL.text_columns(sk, 260, 170, 1660, 900, 18, 'empty', t0=0.4, dur=2.4, seed=11)
        S.cam = drift(1.12, (960, 540), 1.32, (960, 530), S.dur)
    out.append(Shot(TM.w(3, 'So where did') - 0.25, s006, name='006 a limestone face, the text columns ruled and empty',
                    seed=106))

    # ---------------------------------------------------------------- 007 the story timeline
    def s007(S):
        sk = S.sk
        CE.lotus_border(sk, t0=0.0, dur=1.0)
        y = CE.TL_Y - 20
        xs = np.linspace(260, 1660, 6)
        sk.at(0.3)
        sk.add(seg((150, y), (1770, y)), w=3.0, dur=1.6)
        words = ['reign', 'murder;', 'search', 'Horus', 'trial', 'judge']
        names = {2: ('Isis', 'Isis,'), 3: ('Horus', 'Horus'), 4: ('Set', 'Set,')}
        for k, ((kind, nm), x) in enumerate(zip(CE.STORY, xs)):
            t = max(0.4 + 0.2 * k, S.t(TM.w(4, words[k])) - 0.1)
            sk.at(t)
            sk.add(seg((x, y - 14), (x, y + 14)), w=2.6, dur=0.08)
            i0 = len(sk.items)
            CE.story_emblem(sk, kind, x, y - 34, s=1.5)
            sk.squeeze(i0, t, t + 0.7)
            sk.at(t + 0.1)
            C._text(sk, nm, x, y + 72, size=48, dur=0.3)
            if k in names:
                sk.at(S.t(TM.w(4, names[k][1])))
                C._text(sk, names[k][0], x, y + 136, size=44, font='serif_i', dur=0.3)
        u_end = S.t(TM.w(4, 'judge')) + 0.8
        keys = [(0.0, (1.38, 620.0, 560.0)), (S.t(TM.w(4, 'search')), (1.38, 760.0, 560.0)),
                (S.t(TM.w(4, 'trial')), (1.38, 1240.0, 560.0)), (u_end, (1.30, 1320.0, 560.0)),
                (S.dur, (1.04, 960.0, 545.0))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.ps(4) - 0.25, s007, name='007 the story timeline: reign, chest, search, child, trial, judge',
                    seed=107))

    # ---------------------------------------------------------------- 008 the history timeline (first pass)
    def s008(S):
        sk = S.sk
        y = CE.TL_Y
        lay = CE._tl_layout(y)
        when = {'pt': S.t(TM.w(5, 'Egyptian spells')), 'hymn': S.t(TM.w(5, 'hymns,')),
                'cb': S.t(TM.w(5, 'comic papyrus')), 'hdt': S.t(TM.w(5, 'Herodotus')),
                'plu': S.t(TM.w(5, 'Plutarch.'))}
        xs = {k: CE.TL_X(yr) for k, yr, _, _ in CE.TL_MARKS}
        heads = [(0.3, CE.TL_X0), (when['pt'], xs['pt'] + 60), (when['hymn'], xs['hymn'] + 60),
                 (when['cb'], xs['cb'] + 80), (when['hdt'], xs['hdt'] + 60), (when['plu'], xs['plu'] + 60),
                 (when['plu'] + 1.6, CE.TL_X1)]
        for (ta, xa), (tb, xb) in zip(heads, heads[1:]):
            P = seg((xa, y), (xb, y))
            sk.items.append(('s', P, 3.0, 1.0, sk.layer, ta, max(0.1, tb - ta)))
        # BCE | CE at the turn of the era, when the line reaches it
        xe = CE.TL_X(0)
        te = when['hdt'] + (when['plu'] - when['hdt']) * (xe - xs['hdt']) / (xs['plu'] - xs['hdt'])
        sk.items.append(('s', seg((xe, y - 26), (xe, y + 26)), 1.6, 0.8, sk.layer, te, 0.1))
        sk.at(te)
        C._text(sk, 'BCE', xe - 16, y + 52, size=36, font='serif_i', anchor='rm', a=0.8, dur=0.2)
        C._text(sk, 'CE', xe + 16, y + 52, size=36, font='serif_i', anchor='lm', a=0.8, dur=0.2)
        for k in ('pt', 'hymn', 'cb', 'hdt', 'plu'):
            CE.tl_mark(sk, k, when[k], dur=0.5, y=y, lay=lay)
        # an emblem under each mark (labels for these sit above the line; Plutarch's sits below, his bust above)
        ch0_tl_icon(sk, 'pyramid', xs['pt'], y + 150, s=1.2, t0=when['pt'] + 0.2)
        ch0_tl_icon(sk, 'stela', xs['hymn'], y + 156, s=1.2, t0=when['hymn'] + 0.1)
        ch0_tl_icon(sk, 'roll', xs['cb'], y + 140, s=1.2, t0=when['cb'] + 0.2)
        CA.place(sk, 'herodotus', 'bust', xs['hdt'], y + 250, s=0.32, t0=when['hdt'] + 0.1, dur=0.9, layer=30)
        CA.place(sk, 'plutarch', 'bust', xs['plu'], y - 40, s=0.32, t0=when['plu'] + 0.1, dur=0.9, layer=40)
        u_all = when['plu'] + 1.4
        keys = [(0.0, (0.95, 900.0, 600.0)), (when['hymn'] + 0.3, (0.95, 1000.0, 600.0)),
                (when['cb'] + 0.8, (0.95, 1300.0, 600.0)),
                (when['hdt'] - 0.3, (1.0, 2780.0, 600.0)), (when['plu'] + 0.3, (1.0, 2960.0, 600.0)),
                (u_all + 1.4, (0.58, 1960.0, 600.0)), (S.dur, (0.59, 1960.0, 600.0))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.ps(5) - 0.25, s008, name='008 the history timeline, first pass (PT, Hymn, CB, Herodotus, Plutarch)',
                    seed=108))

    # ---------------------------------------------------------------- 009 four insets, four blanks
    def s009(S):
        sk = S.sk
        ch0_desk_bg(sk)
        ch0_insets(sk, t0=0.0, dur=2.6, marks_t=[3.0, 3.35, 3.7, 4.05])
        S.cam = drift(1.0, (960, 520), 1.14, (960, 490), S.dur)
    out.append(Shot(TM.ps(6) - 0.25, s009, name='009 four insets on the desk, each with one blank patch', seed=109))

    # ---------------------------------------------------------------- 010 the tag, shown on the wall
    t_and = TM.w(6, 'and this film') - 0.25

    def s010(S):
        sk = S.sk
        i0 = len(sk.items)
        WL.wall(sk, 'king', t0=0.0, dur=2.2, rect=WALL_RECT, seed=4)
        myth.predrawn(sk, i0, lead=0.7)
        S.cam = drift(1.0, (960, 540), 1.06, (930, 560), S.dur)
        ck = Sketch(110)
        ck.on(90)
        CE.ink_tag(ck, 'PT', t0=S.t(TM.w(6, 'label')) + 0.1)
        ch0_overlay(S, ck.items)
    out.append(Shot(TM.w(6, 'So a small label') - 0.25, s010,
                    name="010 the wall; the source tag 'PYRAMID TEXTS, c. 2350 BCE' appears on 'label'", seed=110))

    # ---------------------------------------------------------------- 011 cut to paper: Plutarch's tag
    def s011(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night', pre=True)
        S.night = an['night']
        cx, cy = an['chest'][0], an['floor'] + 22
        PR.chest(sk, cx, cy, s=1.0, state='closed', t0=0.0, dur=0.1, layer=40)
        myth.predrawn(sk, 0)
        fl = an['dyn'].get('flames') if isinstance(an.get('dyn'), dict) else None
        S.dyn = (lambda u: list(fl(u))) if fl else None
        S.cam = drift(1.0, (960, 540), 1.12, (960, 560), S.dur)
        ck = Sketch(111)
        ch0_key_strip(ck, t0=0.0, dur=0.9)
        ck.on(96)
        CE.ink_tag(ck, 'PLU', t0=0.0)
        ch0_overlay(S, ck.items)
    out.append(Shot(t_and, s011, name="011 paper again: the hall (Plutarch's telling), key strip, tag 'PLUTARCH, c. 100 CE'",
                    seed=111))
    return out

"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 3 "Suspect One, the Strangers in Ships", first half
(voice parts p31-p43): the wall read as a witness statement.

Every time comes from TM (TM.ps / TM.w / TM.we); every shot starts 0.25 s before the first word of a part or a
sentence, so the cuts fall in the breaths. ch2 ends on the wall in gold light (3002); ch3b starts at TM.ps(44) - 0.25
on the Medinet Habu reliefs, wide, at night 0.12 (4401), so this module ends on a cork strip under the lamp.

Shots
  F3    p31  file card FILE 3 (board.file_shot)
  3101  p31  Medinet Habu from the river side in gold light: the harbour basin, the high gate, the first pylon, the
             Theban cliffs; a skiff crosses; MEDINET HABU / the west bank at Thebes slips. Crane down to the gate.
  3102  p31  ('Its text') the wall of text (seen in 3002): exhibit tag A tied to a peg; YEAR 8 OF RAMESSES III and
             'about 1177 BCE' letter into the stone margin as they are spoken
  3201  p32  the wall close: a ruler slides down the first column ('a list of the fallen')
  3202  p32  ('In the nineteen') Breasted's volume; the quoted line letters word by word with the voice, each fallen
             land ringed in verdigris as it is named; reference lower right
  3301  p33  the paper map (stone ground): the five lands ring themselves; KHETA = HATTI, ALASA = CYPRUS slips;
             Kode, Carchemish, Arvad dotted along the coasts of Turkey and Syria
  3302  p33  ('Then, the wall says') pushed in on Syria: a ring of tents at AMURRU, a brushed arrow turns south
  3401  p34  the second quoted line, word by word; under it a frieze of feathered silhouettes marches toward Egypt
             behind a moving ember glow ('fire prepared before them')
  3402  p34  ('Ramesses says') the map close on Canaan and the Delta: forts draw along the coast (DJAHY), then
             Egyptian warships crowd the Nile mouths, oars at an easy slant
  3501  p35  the sea-battle relief drawn close (our own line): bird-head prows, feathered crowns, horned helmets,
             each ringed as it is named; a slow lateral track
  3502  p35  ('This is the prime') the FILE 3 folder: a file photograph (the relief ship and its crew) is clipped on
  3601  p36  a sheet on the cork: WITNESS STATEMENT, the three questions writing themselves as they are asked
  3602  p36  ('The first two') a colossal king (outline, no face) drawn on the wall, his mace raised in a loose arc;
             the camera pulls back along panel after panel of victories: 'a victory monument'
  3701  p37  a lamplit desk, 1855: a hand with a steel pen writes 'peuples de la mer' beside a copy of the
             Egyptian names; the names lift off the copy as five separate slips ('separate peoples')
  3801  p38  one long track: Sherden ships beached on the Delta shore, raiders brought in under guard; on, to the
             army on the march to Kadesh with horned helmets in its ranks
  3901  p39  a map sheet and a picture card on the cork: an arrow from Libya into the Delta (MERNEPTAH); the camera
             moves to the Karnak inscription, exhibit tag G pinned to it
  4001  p40  the two lists side by side; Merneptah's five letter on as they are spoken; a verdigris line links the
             one shared name, SHEKELESH
  4002  p40  ('There was no') name slips drift on the cork, some coming in, some fading out: 'a shifting cast'
  4101  p41  the gate of Hattusa in haze (seen in 2302): a Hittite official stands looking out
  4102  p41  ('Among the letters') a clay letter at Ugarit and its retelling '(our paraphrase)'; a blank frame,
             WITNESS WANTED
  4201  p42  the quoted line again (pre): CARCHEMISH ringed
  4202  p42  ('Carchemish, on') the map close on the Euphrates: Carchemish ringed; a cross-out stroke starts and
             lifts away; the king list runs down past 1200 BCE to the son who calls himself Great King
  4301  p43  the WITNESS STATEMENT again: TRUE: they came / TRUE: Egypt fought, ticked
  4302  p43  ('But the wall') a timeline strip: the one date 'Year 8' stretches into a band of decades; QUERY:
             all at once?; Carchemish: still standing

Helpers built here (prefixed ch3_; the kit had no equivalent): ch3_words (lettering placed word by word on one
baseline, each word at its spoken time), ch3_paper (a pinned sheet), ch3_temple (Medinet Habu from the river),
ch3_wall (a bare wall face for our own relief panels), ch3_king (the colossal outline king), ch3_hand_pen (a hand with
a steel pen), ch3_tents, ch3_brush_arrow, ch3_fort_icon, ch3_ship_icon, ch3_tablet_card, ch3_frame (blank portrait
frame), ch3_strip (the timeline strip). Every shot renders through board.BoardShot (non-board shots set cork False).
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, quad, bez, rot
import myth
from myth import env, ss, drift
import board as B
import cards as K
import sets as ST
import sets_ba as SB
import props_ba as PB
import cast_ba as CB
from sets import pen, ln, flick, wash, rect, closed, soft_band, ridge, dashed, hatch, PRE_T
from pal import (OCHRE, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WOOD, BRONZE, DUSK,
                 DAWNW, SMOKE, EMBERW, PLASTER, GOLDW, LEAFG, HULL)

TM = None
STONE_G = B.GROUNDS['stone']
SAND = SB.SAND
SANDD = SB.SANDD
FIRE_W = (226, 128, 60)
WALL_SEED = 101          # the same wall as ch2's 3002 and ch3b's reliefs


# =================================================================== small helpers
def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def ch3_fclamp(z, cx, cy):
    z, cx, cy = float(z), float(cx), float(cy)
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def ch3_cam(keys):
    """camera over a full-frame drawing from keys [(u, (zoom, cx, cy))], eased, never past the drawing's edge"""
    return lambda u: ch3_fclamp(*env(u, keys))


def ch3_bcam(keys):
    """camera over the cork (kept inside the cork)"""
    return lambda u: tuple(float(v) for v in B._clamp(*env(u, keys)))


def ch3_ring(sk, x, y, rx, ry, t, w=4.0, dur=0.45, L=None, start=215):
    """a verdigris ring drawn round something as it is named"""
    L0 = sk.layer
    if L is not None:
        sk.on(L)
    sk.at(t)
    sk.red(ell(x, y, rx, ry, start=start, over=22), w=w, dur=dur, wob=0.8)
    sk.on(L0)


def ch3_wt(k, phrase, n=None):
    """[(word, start, end)] film times of the words of part k from `phrase` on (n words; default: to the part's end)"""
    i0 = TM._seek(k, phrase)[0]
    a, b = TM.idx[k]
    i1 = b if n is None else i0 + n
    return [(TM.W[i][0], TM.v(TM.W[i][1]), TM.v(TM.W[i][2])) for i in range(i0, i1)]


def ch3_words(sk, lines, cx, y0, size, times, font='serif_i', lh=1.32, L=40.0, dur=0.22, a=1.0, anchor='c',
              t_shift=0.0):
    """Letter `lines` (lists of words as shown) word by word on common baselines: line k's baseline top at
    y0 + k * size * lh, centred on cx (anchor 'c') or starting at cx ('l'). times: one shot-local time per word, in
    reading order. Returns {word index: box (x0, y0, x1, y1)} in world px."""
    f = ink2.font(font, size)
    asc = f.getbbox('Hxg')[1]
    boxes = {}
    i = 0
    L0 = sk.layer
    for k, words in enumerate(lines):
        line = ' '.join(words)
        wl = f.getlength(line)
        x = cx - wl / 2 if anchor == 'c' else cx
        yb = y0 + k * size * lh
        pre = ''
        for w in words:
            xw = x + f.getlength(pre)
            bb = f.getbbox(w)
            sk.on(L + 0.01 * (i % 50))
            sk.at(times[i] + t_shift)
            sk.text(w, xw, yb + (bb[1] - asc), size=size, font=font, anchor='lt', a=a, dur=dur, adv=0.0)
            boxes[i] = (xw + bb[0], yb + (bb[1] - asc), xw + bb[2], yb + (bb[3] - asc))
            pre += w + ' '
            i += 1
    sk.on(L0)
    return boxes


def ch3_paper(sk, r, t0, L=12.0, pins=True, seed=3, d=0.25, ang=0.0, tint=None, tint_a=0.3, pin_t=None):
    """a sheet pinned to the cork (rect r, turned by ang radians about its centre), brass pins at the top corners.
    Returns the sheet polygon."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = r
    P = _rect(x0, y0, x1, y1) + rng.normal(0, 0.8, (4, 2))
    if ang:
        P = rot(P, ((x0 + x1) / 2, (y0 + y1) / 2), ang)
    L0 = sk.layer
    sk.on(L)
    B.add_paper(sk, P, t0, d, L=L, off=(6, 9))
    if tint is not None:
        sk.on(L + 0.02)
        sk.items.append(('w', P, tint, tint_a, sk.layer, t0 + 0.05, max(0.2, d)))
    if pins:
        tp = t0 + 0.1 if pin_t is None else pin_t
        for (px, py) in (P[0] + (P[1] - P[0]) * 0.04 + (P[3] - P[0]) * 0.05,
                         P[1] + (P[0] - P[1]) * 0.04 + (P[2] - P[1]) * 0.05):
            B._pin_sprite(sk, px, py, tp, s=0.8, L=L + 30.0)
    sk.on(L0)
    return P


def ch3_slip(sk, txt, x, y, t, size=38, anchor='mm', L=80.0):
    """a small paper label slip (the board's slip) anywhere: a clean paper patch with small capitals"""
    return B.slip(sk, txt, x, y, anchor=anchor, t=t, size=size, L=L)


def ch3_note(sk, txt, x, y, t, size=40, font='serif_i', anchor='mm', a=0.95, L=81.0, halo=True, red=False):
    """an italic note with a paper halo under it"""
    L0 = sk.layer
    sk.on(L)
    sk.at(t)
    if halo:
        K._halo(sk, txt, x, y, size, font=font, anchor=anchor, pad=8)
    K._text(sk, txt, x, y, size=size, font=font, anchor=anchor, a=a, red=red, dur=0.3)
    sk.on(L0)


def ch3_stone_card(sk, t0=0.0, pre=True, a=0.32, seed=5):
    """a full-frame card on stone-coloured paper (this file's ground): a stone tint and faint chisel marks"""
    rng = np.random.default_rng(seed)
    L0 = sk.layer
    sk.on(0)
    sk.at(t0)
    i0 = len(sk.items)
    sk.wash(_rect(-60, -60, 1980, 1140), STONE_G, a=a, dur=0.3)
    for _ in range(60):
        x, y = rng.uniform(80, 1840), rng.uniform(70, 1010)
        L_ = rng.uniform(14, 40)
        ang = rng.uniform(-0.4, 0.4) + (math.pi / 2 if rng.random() < 0.3 else 0)
        sk.items.append(('s', np.array([(x, y), (x + L_ * math.cos(ang), y + L_ * math.sin(ang))]), 1.0, 0.12, 0.5,
                         t0, 0.05))
    if pre:
        myth.predrawn(sk, i0)
    sk.on(L0)


def ch3_alpha(items, a):
    if a >= 0.999:
        return list(items)
    out = []
    for it in items:
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], it[1], it[2], it[3] * a, it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], it[3] * a, it[4]))
        elif it[0] == 't':
            out.append(('t', it[1], it[2] * a, it[3], it[4]))
        else:
            out.append((it[0], it[1], it[2] * a, it[3]))
    return out


# =================================================================== 3101: Medinet Habu from the river
def _battered(xc, base, top_y, hw_base, hw_top):
    return np.array([(xc - hw_base, base), (xc - hw_top, top_y), (xc + hw_top, top_y), (xc + hw_base, base)], float)


def _round_merlons(x0, x1, y, h=16.0, w=20.0, gap=8.0):
    """a crenellated top with ROUNDED merlons (Medinet Habu's outer wall and high gate)"""
    pts = [(x0, y)]
    x = x0 + 4
    while x + w < x1 - 2:
        pts += [(x, y), (x, y - h + w / 2)]
        pts += list(arc(x + w / 2, y - h + w / 2, w / 2, w / 2, 180, 360, 8))
        pts += [(x + w, y)]
        x += w + gap
    pts.append((x1, y))
    return np.array(pts, float)


def ch3_temple(sk, t0, dur, seed=310):
    """Medinet Habu from the river side in low gold light (world 1920 x 1080): sky, the Theban cliffs, the first pylon,
    the high gate in the crenellated outer wall, palms, the harbour basin and its quay. Returns anchors."""
    rng = np.random.default_rng(seed)
    i0 = len(sk.items)
    sk.at(t0)
    an = {}
    # sky and the low sun at the left
    sk.on(0)
    soft_band(sk, -60, 1980, -60, 520, DUSK, 0.36, n=4, amp=26, seed=3)
    wash(sk, ellpoly(430, 215, 80, 80, 30), GOLDW, 0.4)
    ln(sk, ell(430, 215, 50, 50), w=1.6, a=0.5)
    # the Theban cliffs behind: a long flat-topped scarp with strata and gullies
    sk.on(1)
    top = [(-60, 300), (200, 285), (420, 300), (560, 268), (800, 262), (1100, 250), (1340, 268), (1560, 255),
           (1780, 280), (1980, 270)]
    T = smooth(*top)
    P = np.vstack([T, [(1980, 560), (-60, 560)]])
    sk.occ(P)
    wash(sk, P, SANDD, 0.42)
    pen(sk, T, 2.2, 0.75)
    for xg in np.arange(40, 1900, 130) + rng.uniform(-30, 30, 15):
        yt = float(np.interp(xg, T[:, 0], T[:, 1]))
        flick(sk, smooth((xg, yt + 6), (xg + rng.uniform(-14, 14), yt + 80), (xg + rng.uniform(-20, 20), yt + 170)),
              w=1.3, a=0.45)
    for k in range(2):     # strata
        yy = 345 + k * 70
        S = np.stack([np.linspace(-60, 1980, 50), yy + 8 * np.sin(np.linspace(0, 9, 50) + k)], 1)
        ln(sk, S, w=1.0, a=0.2, wob=0.8)
    for xg in np.arange(100, 1900, 210) + rng.uniform(-40, 40, 9):     # sunlit spurs
        yt = float(np.interp(xg, T[:, 0], T[:, 1]))
        Pp = np.array([(xg - 40, 520), (xg - 6, yt + 30), (xg + 30, yt + 40), (xg + 70, 520)])
        wash(sk, Pp, GOLDW, 0.14, k=3)
    soft_band(sk, -60, 1980, 380, 560, UMBERW, 0.18, n=2, amp=20, seed=5)
    # fields between the cliffs and the temple (sage), long and low
    sk.on(2)
    F = np.vstack([wave(-60, 1980, 520, 4, 380), [(1980, 760), (-60, 760)]])
    sk.occ(F)
    wash(sk, F, SAGE, 0.32)
    ln(sk, wave(-60, 1980, 520, 4, 380), w=1.6, a=0.6)
    # ---- the first pylon (behind): two battered towers with cavetto cornices, the gate between
    sk.on(3)
    base, topy = 700.0, 300.0
    towers = [(790.0, 175.0, 140.0), (1130.0, 175.0, 140.0)]
    for (xc, hb, ht) in towers:
        Pt = _battered(xc, base, topy, hb, ht)
        sk.occ(Pt)
        wash(sk, Pt, SAND, 0.5)
        pen(sk, closed(Pt), 2.8, 0.95)
        # cornice: a lip and a roll
        cor = np.array([(xc - ht - 12, topy - 26), (xc + ht + 12, topy - 26), (xc + ht, topy), (xc - ht, topy)])
        sk.occ(cor)
        pen(sk, closed(cor), 2.2, 0.95)
        wash(sk, cor, SAND, 0.45, k=1)
        ln(sk, seg((xc - ht, topy + 10), (xc + ht, topy + 10)), w=1.6, a=0.7)
        # flag-pole grooves
        for gx in (-60, -20, 20, 60):
            ln(sk, seg((xc + gx * 0.9, topy + 22), (xc + gx * 1.05, base - 40)), w=1.5, a=0.55)
        # the shade side (right): the battered side in shadow, raking light from the left
        sh = np.array([(xc + ht * 0.55, topy + 4), (xc + ht, topy), (xc + hb, base), (xc + hb * 0.62, base)])
        wash(sk, sh, UMBERW, 0.22, k=2)
        # carved figures on the face, small: abstract registers
        for ry in (380, 470, 560):
            ln(sk, seg((xc - ht * 0.8, ry), (xc + ht * 0.8, ry)), w=1.0, a=0.35)
    gate = np.array([(915, base), (915, 470), (1005, 470), (1005, base)])
    sk.occ(gate)
    wash(sk, gate, SAND, 0.5)
    pen(sk, closed(gate), 2.4, 0.95)
    ln(sk, seg((905, 470), (1015, 470)), w=2.2, a=0.9)
    dg = np.array([(935, base), (935, 520), (985, 520), (985, base)])
    wash(sk, dg, DARK, 0.45, k=3)
    an['pylon'] = (960, 320)
    # ---- the outer wall with rounded merlons, low, across the whole view
    sk.on(5)
    wy0, wy1 = 640.0, 770.0
    for (xa, xb) in ((-60, 830), (1090, 1980)):
        Wp = _rect(xa, wy0, xb, wy1)
        sk.occ(Wp)
        wash(sk, Wp, SAND, 0.42)
        pen(sk, _round_merlons(xa, xb, wy0, h=18, w=20, gap=9), 2.0, 0.9)
        ln(sk, seg((xa, wy1), (xb, wy1)), w=2.0, a=0.8)
        for xx in np.arange(xa + 60, xb, 240):          # buttress lines
            ln(sk, seg((xx, wy0 + 6), (xx, wy1)), w=1.2, a=0.4)
        wash(sk, _rect(xa, wy0 + 40, xb, wy1), UMBERW, 0.08, k=4)
    # ---- the high gate (the migdol) on the axis: two towers, the passage, the upper storey with windows
    sk.on(6)
    gb = 790.0
    for (xa, xb) in ((790, 900), (1020, 1130)):
        Pg = np.array([(xa, gb), (xa + 6, 560), (xb - 6, 560), (xb, gb)])
        sk.occ(Pg)
        wash(sk, Pg, SAND, 0.55)
        pen(sk, closed(Pg), 2.6, 0.95)
        pen(sk, _round_merlons(xa + 6, xb - 6, 560, h=20, w=22, gap=8), 2.0, 0.95)
        wash(sk, np.array([(xb - 40, 562), (xb - 6, 560), (xb, gb), (xb - 34, gb)]), UMBERW, 0.25, k=1)
        for wy in (620, 690):
            wr = _rect((xa + xb) / 2 - 12, wy, (xa + xb) / 2 + 12, wy + 30)
            wash(sk, wr, DARK, 0.5, k=2)
            ln(sk, closed(wr), w=1.4, a=0.8)
    upper = _rect(900, 600, 1020, gb)
    sk.occ(upper)
    wash(sk, upper, SAND, 0.5)
    pen(sk, closed(upper), 2.4, 0.95)
    pen(sk, _round_merlons(900, 1020, 600, h=16, w=18, gap=8), 1.8, 0.9)
    pas = np.vstack([seg((928, gb), (928, 712)), arc(960, 712, 32, 18, 180, 360, 10), seg((992, 712), (992, gb))])
    wash(sk, np.vstack([pas, [(928, gb)]]), DARK, 0.6, k=3)
    pen(sk, pas, 2.2, 0.95)
    for wx in (930, 990):
        wr = _rect(wx - 9, 630, wx + 9, 660)
        wash(sk, wr, DARK, 0.5, k=2)
    an['gate'] = (960, gb)
    # sand apron and the quay edge
    sk.on(7)
    Q = np.vstack([wave(-60, 1980, gb, 2, 300), [(1980, 850), (-60, 850)]])
    sk.occ(Q)
    wash(sk, Q, SAND, 0.5)
    ln(sk, wave(-60, 1980, gb, 2, 300), w=2.0, a=0.8)
    for k in range(3):                      # stone steps down into the basin, below the gate
        y_ = 836 + k * 9
        st = _rect(780 - k * 30, y_, 1140 + k * 30, y_ + 9)
        sk.occ(st)
        wash(sk, st, SANDD if k % 2 else SAND, 0.5)
        ln(sk, seg((780 - k * 30, y_), (1140 + k * 30, y_)), w=1.6, a=0.85)
    for k in range(12):                     # long shadows to the right (low sun at the left)
        x = rng.uniform(-40, 1900)
        flick(sk, seg((x, gb + rng.uniform(8, 50)), (x + rng.uniform(40, 120), gb + rng.uniform(8, 50))), w=1.0, a=0.3)
    # palms either side
    sk.on(8)
    for (px, py, h, lean) in ((150, 800, 330, -0.06), (300, 815, 260, 0.08), (1630, 805, 300, 0.05),
                              (1780, 820, 350, -0.07), (480, 790, 200, 0.04)):
        SB.palm(sk, px, py, h=h, lean=lean)
    # the harbour basin: water from the quay to the frame's foot
    sk.on(9)
    Wt = _rect(-60, 850, 1980, 1140)
    sk.occ(_rect(-60, 862, 1980, 1140))
    wash(sk, Wt, SEA, 0.42)
    for k in range(9):
        yy = 885 + k * 24 + rng.uniform(-4, 4)
        for x in rng.uniform(-40, 1900, 5):
            flick(sk, seg((x, yy), (x + rng.uniform(50, 140), yy)), w=1.2, a=0.45)
    wash(sk, ellpoly(960, 905, 300, 26), GOLDW, 0.2, k=1)          # the gate's warm reflection
    sk.on(0)
    end = max(it[-2] + it[-1] for it in sk.items[i0:])
    if dur:
        K._fit(sk, i0, t0, dur, stretch=False)
    an['end'] = end
    return an


def wave(x0, x1, y, amp, period):
    return ink2.wave(x0, x1, y, amp, period)


def s_3101(S):
    sk = S.sk
    sk.cork = False
    ch3_temple(sk, 0.0, None)
    myth.predrawn(sk, 0)
    t_mh = S.t(TM.w(31, 'Medinet Habu'))
    t_th = S.t(TM.w(31, 'across the Nile'))
    ch3_slip(sk, 'MEDINET HABU', 960, 945, t_mh, size=44)
    ch3_note(sk, 'the west bank at Thebes', 960, 1012, t_th, size=40)

    def dyn(u):
        out = []
        # a papyrus skiff crossing the basin, two rowers
        x = -120 + 52 * u
        out += CB.rowers_items(u, x, 950, 0.32, f=1, n=3, L=95, rate=0.5)
        # tiny figures walking in at the high gate (scale)
        out += CB.walk_items('eg_soldier', u, 860, 792, 0.13, 1, speed=28, L=70)
        out += CB.walk_items('eg_soldier', u, 1105, 792, 0.13, -1, speed=24, L=70, phase0=0.4)
        return out
    S.dyn = dyn
    S.night = 0.04
    S.cam = ch3_cam([(0.0, (1.28, 980, 410)), (t_mh - 0.4, (1.12, 965, 520)), (S.dur, (1.05, 960, 560))])


# =================================================================== 3102: the wall of text, the date, tag A
def s_3102(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_thebes_wall(sk, 'text', tod='raking', pre=True, seed=WALL_SEED)
    S.night = an.get('night', 0.03)
    t_a = S.t(TM.w(31, 'Its text'))
    t_y = S.t(TM.w(31, 'eighth year'))
    t_b = S.t(TM.w(31, 'about eleven'))
    # a bronze peg in the margin and exhibit tag A tied to it
    px, py = 1610, 946
    sk.on(60)
    sk.at(t_a)
    sk.wash(ellpoly(px, py, 9, 9), BRONZE, a=0.8, dur=0.2)
    sk.add(ell(px, py, 9, 9), w=2.0, a=0.95, dur=0.2)
    B.tag(sk, 'A', px + 66, py + 18, t0=t_a + 0.15, tie=(px, py), s=0.82, ang=0.1)
    # the date line letters into the stone margin
    sk.on(61)
    sk.at(t_y)
    K._halo(sk, 'YEAR 8 OF RAMESSES III', 870, 945, 46, anchor='mm', pad=12, track=46 * 0.16)
    K.label(sk, 'YEAR 8 OF RAMESSES III', 870, 945, size=46)
    sk.at(t_b)
    K._halo(sk, 'about 1177 BCE', 1380, 948, 46, font='serif_i', anchor='mm', pad=10)
    K._text(sk, 'about 1177 BCE', 1380, 948, size=46, font='serif_i')
    sk.on(62)
    sk.at(t_b + 0.4)
    sk.red(seg((1270, 982), (1490, 983)), w=3.2, dur=0.35, wob=0.3)
    S.cam = ch3_cam([(0.0, (1.0, 960, 540)), (t_a + 0.3, (1.12, 1060, 620)), (t_y - 0.1, (1.38, 1110, 760)),
                     (S.dur, (1.42, 1120, 790))])


# =================================================================== 3201: the wall close, a ruler down the column
def s_3201(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_thebes_wall(sk, 'text_close', tod='raking', pre=True, seed=WALL_SEED)
    S.night = an.get('night', 0.03)

    def dyn(u):
        k = ss(u / 0.5)
        yy = 70 + 260 * ss(max(0.0, u - 0.4) / max(0.5, S.dur - 0.4))
        rx = 548
        off = (1 - k) * -320
        P = np.array([(rx, yy - 60 + off), (rx + 46, yy - 60 + off), (rx + 46, yy + 640 + off), (rx, yy + 640 + off)])
        out = [('f', P, 1.0, 10.0), ('w', P, (196, 160, 104), 0.7, 10.0), ('s', K._close(P), 2.0, 0.9, 10.1)]
        for j in range(14):
            ty = P[0][1] + 20 + j * 48
            out.append(('s', np.array([(rx, ty), (rx + (18 if j % 2 else 11), ty)]), 1.6, 0.85, 10.1))
        out.append(('w', P + (8, 10), UMBERW, 0.3, 9.9))
        return out
    S.dyn = dyn
    S.cam = ch3_cam([(0.0, (1.05, 700, 430)), (S.dur, (1.12, 640, 600))])


# =================================================================== 3202: the quoted line, word by word
Q1_LINES = [['\u201cNot', 'one', 'stood', 'before', 'their', 'hands,'],
            ['from', 'Kheta,', 'Kode,', 'Carchemish,'],
            ['Arvad,', 'Alasa,', 'they', 'were', 'wasted.\u201d']]
Q1_REF = 'J. H. Breasted, Ancient Records of Egypt IV \u00a764 (1906)'
Q1_FALLEN = {7: 'Kheta', 8: 'Kode', 9: 'Carchemish', 10: 'Arvad', 11: 'Alasa'}
Q1_Y0, Q1_SIZE = 380.0, 76


def ch3_book(sk, x, y, t, s=1.0, L=30.0):
    """a cloth-bound volume lying a little turned: cover, spine, a label panel 'ANCIENT / RECORDS / IV'"""
    L0 = sk.layer
    sk.on(L)
    sk.at(t)
    c = (x, y)
    A = -0.05
    cov = rot(_rect(x - 120 * s, y - 160 * s, x + 120 * s, y + 160 * s), c, A)
    B.add_paper(sk, cov, t, 0.2, L=L, off=(8, 12))
    sk.on(L + 0.1)
    sk.wash(cov, (120, 74, 58), a=0.62, dur=0.3)
    sk.add(closed(cov), w=2.4, a=0.95, dur=0.3)
    sp = rot(_rect(x - 120 * s, y - 160 * s, x - 98 * s, y + 160 * s), c, A)
    sk.wash(sp, (90, 54, 42), a=0.5, dur=0.2)
    sk.add(rot(seg((x - 98 * s, y - 158 * s), (x - 98 * s, y + 158 * s)), c, A), w=1.6, a=0.8, dur=0.15)
    for yy in (-136, 136):
        sk.add(rot(seg((x - 92 * s, y + yy * s), (x + 108 * s, y + yy * s)), c, A), w=1.4, a=0.6, dur=0.12)
    inner = rot(_rect(x - 82 * s, y - 104 * s, x + 104 * s, y + 92 * s), c, A)
    sk.occ(inner)
    sk.wash(inner, (226, 206, 160), a=0.55, dur=0.2)
    sk.add(closed(inner), w=1.6, a=0.9, dur=0.2)
    sk.on(L + 0.3)
    for k, (txt, yy, sz, fn) in enumerate((('ANCIENT', -62, 34, 'serif'), ('RECORDS', -20, 34, 'serif'),
                                           ('IV', 52, 48, 'serif_b'))):
        q = rot(np.array([(x + 11 * s, y + yy * s)]), c, A)[0]
        K._text(sk, txt, q[0], q[1], size=sz, font=fn, track=2 if fn == 'serif' else 0)
    sk.on(L0)
    return cov


def _bare(w):
    return w.strip('\u201c\u201d.,;:!?')


def ch3_word_box(word, box, size, font='serif_i'):
    """the box of a word without its punctuation (rings go round the name, not the comma)"""
    f = ink2.font(font, size)
    x0, y0, x1, y1 = box
    lead = word[:len(word) - len(word.lstrip('\u201c'))]
    bw = _bare(word)
    xa = x0 + (f.getlength(lead) if lead else 0)
    return (xa, y0, xa + f.getlength(bw), y1)


def s_3202(S, pre=False):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk)
    sk.on(2)
    m0 = len(sk.items)
    B.bz_frame(sk, K.CARD_RECT, 0.0, 0.5)
    myth.predrawn(sk, m0)
    ts = [S.t(a) for (_, a, _) in ch3_wt(32, 'Not one stood')]
    if pre:
        ts = [-1.0] * len(ts)
    # Breasted named: his volume and his name, upper left
    t_b = -1.0 if pre else 0.05
    t_n = -1.0 if pre else S.t(TM.w(32, 'James Henry'))
    i_b = len(sk.items)
    ch3_book(sk, 470, 300, t_b, s=0.95, L=30.0)
    myth.predrawn(sk, i_b)
    sk.on(31)
    sk.at(t_b + 0.5)
    K._text(sk, 'translation of 1906', 680, 345, size=40, font='serif_i', anchor='lm', a=0.9)
    sk.at(t_n)
    K._text(sk, 'J. H. Breasted', 680, 280, size=56, font='serif', anchor='lm')
    words = [w for line in Q1_LINES for w in line]
    boxes = ch3_words(sk, Q1_LINES, 980, 540, Q1_SIZE, ts, L=40.0)
    # the fallen lands ringed as they are named
    for i, nm in Q1_FALLEN.items():
        x0, y0, x1, y1 = ch3_word_box(words[i], boxes[i], Q1_SIZE)
        ch3_ring(sk, (x0 + x1) / 2, (y0 + y1) / 2 + 3, (x1 - x0) / 2 + 9, (y1 - y0) / 2 + 9, ts[i] + 0.12,
                 w=2.8, dur=0.35, L=45.0, start=200 + 25 * (i % 3))
    sk.on(50)
    sk.at(-1.0 if pre else ts[-1] + 0.5)
    K._text(sk, Q1_REF, 1700, 900, size=38, anchor='rm')
    K.accent_rule(sk, 1640, 938, w=110, dur=0.3)
    if pre:
        myth.predrawn(sk, i_b)
    return dict(boxes=boxes, words=words, ts=ts)


def s_3202_shot(S):
    s_3202(S)
    tq = S.t(TM.w(32, 'Not one stood'))
    S.cam = ch3_cam([(0.0, (1.5, 640, 340)), (tq - 1.4, (1.42, 660, 350)), (tq + 0.2, (1.0, 960, 540)),
                     (S.dur, (1.04, 975, 560))])


# =================================================================== maps (3301, 3302, 3402, 4202)
REG_LON, REG_LAT = (26.6, 41.6), (29.7, 38.4)        # the Levant and the Delta, close
MAP_BOX = (120, 112, 1800, 968)
FALLEN = {          # the five lands of the quoted line: (lon, lat), label, label offset (dx, dy, anchor)
    'Kheta': (34.8, 39.75), 'Kode': (35.3, 36.95), 'Carchemish': (38.0, 36.83), 'Arvad': (35.86, 34.86),
    'Alasa': (33.25, 35.1)}
EUPHRATES = [(38.75, 38.9), (38.55, 38.3), (38.3, 37.75), (38.1, 37.3), (37.98, 37.03), (38.01, 36.82),
             (38.05, 36.4), (38.08, 36.0), (38.6, 35.98), (39.0, 35.95), (39.6, 35.62), (40.14, 35.33),
             (40.5, 34.9), (40.9, 34.45), (41.3, 34.3), (41.7, 34.1)]
COAST_FORTS = [(34.5, 31.45), (34.85, 32.15), (35.1, 32.85), (35.35, 33.5)]
AMURRU = (36.75, 34.35)


def ch3_region_map(sk, lon=REG_LON, lat=REG_LAT, t0=0.0, dur=3.0, pre=True, regions=(), seed=35, tint=0.3,
                   box=MAP_BOX, frame=True, layer=2):
    """a clean paper map of a region filling the card (the board's paper_map with its own projection), on the
    stone ground. Returns {'P': proj, 'panel'}."""
    B._side(sk)
    T0 = K._t(sk, t0)
    m0 = B._mark(sk)
    pr = B.Proj(lon, lat, box)
    rng = np.random.default_rng(seed)
    panel = pr.panel
    rings, pieces = B._land_pieces(pr, panel)
    L0 = sk.layer
    sk.on(layer)
    if frame:
        B.bz_frame(sk, K.CARD_RECT, T0, dur * 0.2)
    sk.at(T0 + 0.1)
    sk.add(K._close(K._rect(*panel)), w=1.6, a=0.85, wob=0.2, dur=dur * 0.1)
    pieces.sort(key=lambda p: p[0][:, 1].min())
    tot = sum(ink2.plen(Q) for Q, _ in pieces) or 1
    t = T0 + 0.3
    for Q, ww in pieces:
        d = dur * 0.42 * ink2.plen(Q) / tot
        sk.items.append(('s', sk.wobble(Q, 0.35), max(2.0, ww * 1.2), 0.92, sk.layer, t, max(0.03, d)))
        t += d * 0.9
    for Q in B._nile(pr):
        sk.items.append(('s', sk.wobble(Q, 0.3), 2.2, 0.8, sk.layer, T0 + dur * 0.5, 0.3))
    for Q in rings:
        C = K._clip_poly_rect(Q, panel)
        if C is not None:
            sk.items.append(('w', C, (206, 172, 112), 0.22, sk.layer, T0 + dur * 0.5, dur * 0.25))
    for Q in K._sea_lines(rings, panel, rng, sp=14.0, gap=8.0):
        sk.items.append(('s', sk.wobble(Q, 0.25), 1.0, 0.24, sk.layer, T0 + dur * 0.6, 0.12))
    sk.at(T0 + dur * 0.8)
    for name, lo, la in regions:
        x, y = pr(lo, la)
        K._text(sk, name, x, y, size=44, font='serif_i', a=0.62)
    sk.on(L0)
    if pre:
        B._make_pre(sk, m0)
    return dict(P=pr, panel=panel)


def ch3_euphrates(sk, pr, t0, dur=0.8, pre=False):
    P = smooth(*[pr(a, b) for a, b in EUPHRATES])
    sk.at(t0)
    i0 = len(sk.items)
    sk.add(P, w=2.6, a=0.8, dur=dur, wob=0.4)
    if pre:
        myth.predrawn(sk, i0)
    return P


def ch3_tents(sk, x, y, t0, r=40.0, n=7, s=1.0, dur=1.0):
    """a ring of small tents (a camp), drawn one after another from t0"""
    for i in range(n):
        a_ = 2 * math.pi * i / n + 0.3
        cx, cy = x + r * math.cos(a_), y + r * 0.7 * math.sin(a_)
        h, w = 22 * s, 16 * s
        sk.at(t0 + dur * i / n)
        P = np.array([(cx - w, cy + h * 0.45), (cx, cy - h * 0.55), (cx + w, cy + h * 0.45)])
        sk.wash(np.vstack([P, P[:1]]), LINEN, a=0.6, dur=0.2)
        sk.add(P, w=2.0, a=0.95, dur=0.12, wob=0.2)
        sk.add(seg((cx, cy - h * 0.55), (cx + 2, cy + h * 0.45)), w=1.4, a=0.8, dur=0.06, wob=0.1)
    sk.at(t0 + dur + 0.1)
    sk.add(ell(x, y + 2, r * 0.3, r * 0.2), w=1.4, a=0.6, dur=0.15)        # the fire in the middle
    sk.wash(ellpoly(x, y + 2, r * 0.3, r * 0.2), FIRE_W, a=0.5, dur=0.3)


def ch3_brush_arrow(P, u_t0, u_dur, L=30.0, wmax=26.0, col=FIRE_W, a=0.55, head=True):
    """dynamic: a brushed wash arrow along P, growing from u_t0 over u_dur; an inked edge and an arrowhead"""
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])

    def items(u):
        k = ss((u - u_t0) / max(1e-6, u_dur))
        if k <= 0.005:
            return []
        Q = ink2.cut(P, k)
        if len(Q) < 3:
            return []
        n = len(Q)
        dd = np.gradient(Q, axis=0)
        nn = np.stack([-dd[:, 1], dd[:, 0]], 1)
        nn /= np.maximum(1e-9, np.hypot(nn[:, 0], nn[:, 1]))[:, None]
        tpr = np.linspace(0.4, 1.0, n) * wmax / 2
        poly_ = np.vstack([Q + nn * tpr[:, None], (Q - nn * tpr[:, None])[::-1]])
        out = [('w', poly_, col, a, L), ('s', Q + nn * tpr[:, None] * 0.9, 1.6, 0.55, L + 0.1),
               ('s', Q - nn * tpr[:, None] * 0.9, 1.6, 0.55, L + 0.1)]
        if head and k > 0.15:
            tip = Q[-1]
            v = Q[-1] - Q[-4]
            v /= max(1e-9, np.hypot(*v))
            nv = np.array([-v[1], v[0]])
            hs = wmax * 1.25
            H_ = np.array([tip + v * hs * 0.8, tip + nv * hs * 0.75, tip - nv * hs * 0.75])
            out += [('w', H_, col, a + 0.1, L), ('s', np.vstack([H_, H_[:1]]), 2.2, 0.9, L + 0.1)]
        return out
    return items


def ch3_fort_icon(sk, x, y, s=1.0, a=0.95):
    """a tiny frontier fort for the map: a walled square with corner towers (front view), foot at (x, y)"""
    w, h = 44 * s, 22 * s
    P = _rect(x - w / 2, y - h, x + w / 2, y)
    sk.occ(P)
    sk.wash(P, STONE, a=0.5, dur=0.2)
    sk.add(closed(P), w=2.0, a=a, dur=0.15)
    for cx in (x - w / 2, x + w / 2):
        T = _rect(cx - 7 * s, y - h - 12 * s, cx + 7 * s, y)
        sk.occ(T)
        sk.wash(T, STONE, a=0.55, dur=0.2)
        sk.add(closed(T), w=2.0, a=a, dur=0.1)
        for k in (-1, 1):
            sk.add(seg((cx + k * 3.5 * s, y - h - 12 * s), (cx + k * 3.5 * s, y - h - 16 * s)), w=1.8, a=a, dur=0.04)
    sk.add(np.vstack([seg((x - 6 * s, y), (x - 6 * s, y - 11 * s)), arc(x, y - 11 * s, 6 * s, 5 * s, 180, 360, 6),
                      seg((x + 6 * s, y - 11 * s), (x + 6 * s, y))]), w=1.6, a=a, dur=0.08)


def s_3301(S, pre=False):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk, a=0.26)
    m = B.paper_map(sk, 0.0, pre=True)
    pr = m['P']
    pts = {k: pr(*v) for k, v in FALLEN.items()}
    tk = -1.0 if pre else S.t(TM.w(33, 'Kheta is'))
    ta = -1.0 if pre else S.t(TM.w(33, 'Alasa is'))
    to = -1.0 if pre else S.t(TM.w(33, 'the others'))
    tt = -1.0 if pre else S.t(TM.w(33, 'Turkey'))
    i0 = len(sk.items)
    # Kheta = Hatti: the Hittite heartland ringed, wide
    x, y = pts['Kheta']
    ch3_ring(sk, x, y, 120, 80, tk + 0.1, w=4.0, dur=0.5, L=40.0)
    ch3_slip(sk, 'KHETA = HATTI', x + 70, y + 104, tk + 0.35, size=36)
    # Alasa = Cyprus
    x, y = pts['Alasa']
    ch3_ring(sk, x - 6, y + 2, 82, 38, ta + 0.1, w=4.0, dur=0.45, L=40.0, start=160)
    ch3_slip(sk, 'ALASA = CYPRUS', x - 70, y + 82, ta + 0.35, size=36)
    # the others: dots and names along the coasts of Turkey and Syria
    for k, (nm, dx, dy, anc) in enumerate((('Kode', -26, 8, 'rm'), ('Carchemish', 22, -26, 'lm'),
                                          ('Arvad', 22, 18, 'lm'))):
        x, y = pts[nm]
        tt_ = to + 0.25 + 0.55 * k
        sk.on(41)
        sk.at(tt_)
        sk.inkfill(ellpoly(x, y, 7, 7, 12), a=0.95, dur=0.15)
        ch3_ring(sk, x, y, 20, 18, tt_ + 0.05, w=3.2, dur=0.3, L=41.0)
        ch3_note(sk, nm, x + dx, y + dy, tt_ + 0.1, size=40, anchor=anc, L=82.0)
    if pre:
        B._make_pre(sk, (i0, 0, 0))
        for c in sk.colour:
            c['t0'] -= 1000.0
        for p in sk.papers:
            p['t0'], p['d'] = -1000.0, 0.0
    return dict(P=pr, pts=pts)


def s_3301_shot(S):
    an = s_3301(S)
    x, y = an['pts']['Kheta']
    ta = S.t(TM.w(33, 'Alasa is'))
    S.cam = ch3_cam([(0.0, (1.3, x - 60, y + 190)), (ta - 0.4, (1.3, x - 70, y + 210)), (ta + 1.2, (1.36, 1190, 430)),
                     (S.dur, (1.42, 1230, 440))])


def s_3302(S):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk, a=0.26)
    m = ch3_region_map(sk, regions=(('Cyprus', 33.1, 34.95),))
    pr = m['P']
    for nm in ('Kode', 'Carchemish', 'Arvad'):
        x, y = pr(*FALLEN[nm])
        sk.on(41)
        sk.at(-1.0)
        sk.inkfill(ellpoly(x, y, 8, 8, 12), a=0.95, dur=0.0)
        dx, anc = (-24, 'rm') if nm == 'Arvad' else (24, 'lm')
        ch3_note(sk, nm, x + dx, y - 24, -1.0, size=38, anchor=anc, L=82.0)
    myth.predrawn(sk, 0)
    tc = S.t(TM.w(33, 'camp'))
    tam = S.t(TM.w(33, 'Amurru'))
    ts_ = S.t(TM.w(33, 'turned south'))
    ax, ay = pr(*AMURRU)
    sk.on(42)
    ch3_tents(sk, ax, ay, tc - 0.1, r=62, n=7, s=1.8, dur=0.9)
    ch3_slip(sk, 'AMURRU', ax + 100, ay - 20, tam, size=38, anchor='lm')
    ch3_note(sk, 'in Syria', ax + 120, ay + 34, tam + 0.4, size=38, anchor='lm')
    route = smooth((ax - 30, ay + 50), pr(35.6, 33.8), pr(34.75, 32.9), pr(34.3, 31.95), pr(33.7, 31.45),
                   pr(32.9, 31.3))
    arrow = ch3_brush_arrow(route, ts_ - 0.1, 1.6, L=40.0, wmax=30, col=FIRE_W, a=0.5)
    S.dyn = arrow
    egx, egy = pr(31.25, 30.6)
    ch3_slip(sk, 'EGYPT', egx, egy + 60, ts_ + 1.0, size=38)
    S.cam = ch3_cam([(0.0, (1.55, ax - 60, ay - 40)), (tc - 0.3, (1.6, ax - 40, ay - 10)),
                     (ts_ - 0.2, (1.55, ax - 120, ay + 40)), (S.dur, (1.3, 1000, 640))])
    return m


# =================================================================== 3401: the second quoted line, the march
Q3_LINES = [['\u201cThey', 'came', 'with', 'fire', 'prepared'], ['before', 'them,', 'forward', 'to', 'Egypt.\u201d']]
Q3_REF = 'J. H. Breasted, Ancient Records of Egypt IV \u00a764 (1906)'


def ch3_flame_items(x, y, s, u, L=6.0, a=1.0, seed=0):
    """a flickering flame (washes and ink tongues), foot at (x, y): dynamic"""
    ph = seed * 1.7
    fl = lambda k: math.sin(u * (9 + k) + ph + k) * 0.12
    out_ = smooth((-40 * s, 0), (-44 * s, -30 * s), (-30 * s, -66 * s * (1 + fl(1))), (-22 * s, -100 * s * (1 + fl(2))),
                  (-8 * s, -76 * s), (4 * s, -146 * s * (1 + fl(3))), (14 * s, -88 * s), (28 * s, -112 * s * (1 + fl(4))),
                  (34 * s, -62 * s), (44 * s, -30 * s), (40 * s, 0))
    shape = np.vstack([out_ + (x, y), [(x + 40 * s, y), (x - 40 * s, y)]])
    core = np.vstack([smooth((-20 * s, 0), (-12 * s, -46 * s), (4 * s, -86 * s * (1 + fl(5))), (16 * s, -42 * s),
                             (20 * s, 0)) + (x, y), [(x - 20 * s, y)]])
    return [('w', shape, (222, 150, 74), 0.6 * a, L), ('w', core, (176, 92, 48), 0.45 * a, L + 0.01),
            ('s', out_ + (x, y), 1.8, 0.8 * a, L + 0.02),
            ('s', smooth((-6 * s, -4 * s), (-14 * s, -50 * s), (4 * s, -96 * s * (1 + fl(6)))) + (x, y), 1.6, 0.7 * a,
             L + 0.02)]


def s_3401(S):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk)
    sk.on(2)
    m0 = len(sk.items)
    B.bz_frame(sk, K.CARD_RECT, 0.0, 0.5)
    myth.predrawn(sk, m0)
    ts = [S.t(a) for (_, a, _) in ch3_wt(34, 'They came with')]
    ch3_words(sk, Q3_LINES, 960, 170, 92, ts, L=40.0)
    sk.on(50)
    sk.at(ts[-1] + 0.4)
    K._text(sk, Q3_REF, 1720, 455, size=38, anchor='rm')
    K.accent_rule(sk, 1660, 493, w=110, dur=0.3)
    # the frieze: a register band like the wall's, the marchers inside it
    GY = 905
    sk.on(5)
    sk.at(-1.0)
    i0 = len(sk.items)
    band = _rect(120, 545, 1800, 940)
    sk.wash(band, SAND, a=0.35, dur=0.0)
    for y in (545, 940):
        sk.add(seg((120, y), (1800, y), 40), w=2.4, a=0.85, dur=0.0)
    sk.add(seg((120, GY + 4), (1800, GY + 4), 40), w=1.6, a=0.6, dur=0.0)
    myth.predrawn(sk, i0)
    t_f = ts[3]

    def dyn(u):
        out = []
        sp = 70.0
        k = ss((u - t_f + 0.2) / 0.7)
        head = 980 + sp * 0.8 * u
        if k > 0:
            for j in range(4):       # the fire going before them
                xf = head + 120 + j * 120
                out += ch3_flame_items(xf, GY, 0.85 + 0.15 * (j % 2), u, L=6.0 + j * 0.05, a=k, seed=j)
            out.append(('w', ellpoly(head + 300, 800, 330, 120, 30), (222, 160, 90), 0.18 * k, 5.5))
        for i, kind in enumerate(('sea_warrior', 'sea_horned', 'sea_warrior', 'sea_warrior', 'sea_horned',
                                  'sea_warrior')):
            x0 = 900 - i * 165
            out += CB.walk_items(kind, u, x0, GY, 0.78, 1, speed=sp, L=20 + i * 0.1, phase0=0.17 * i)
        return out
    S.dyn = dyn
    S.cam = ch3_cam([(0.0, (1.0, 960, 540)), (S.dur, (1.05, 1000, 540))])


# =================================================================== 3402: Djahy and the Nile mouths
NILE_SHIPS = [(30.15, 31.78, 1), (30.72, 31.92, -1), (31.55, 31.8, 1), (32.15, 31.95, -1)]


def s_3402(S):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk, a=0.26)
    m = ch3_region_map(sk, regions=(('Cyprus', 33.1, 34.95),))
    pr = m['P']
    ax, ay = pr(*AMURRU)
    sk.on(42)
    ch3_tents(sk, ax, ay, -5.0, r=62, n=7, s=1.8, dur=0.9)
    ch3_slip(sk, 'AMURRU', ax + 100, ay - 20, -5.0, size=38, anchor='lm')
    myth.predrawn(sk, 0)
    route = smooth((ax - 30, ay + 50), pr(35.6, 33.8), pr(34.75, 32.9), pr(34.3, 31.95), pr(33.7, 31.45),
                   pr(32.9, 31.3))
    arrow = ch3_brush_arrow(route, -5.0, 0.1, L=40.0, wmax=30, col=FIRE_W, a=0.5)
    td = S.t(TM.w(34, 'Djahy'))
    tc = S.t(TM.w(34, 'coast of Canaan'))
    tw_ = S.t(TM.w(34, 'warships'))
    tn = S.t(TM.w(34, 'mouths of'))
    # the frontier: forts along the coast of Canaan, one after another
    sk.on(44)
    for i, (lo, la) in enumerate(COAST_FORTS):
        x, y = pr(lo + 0.45, la)
        sk.at(td - 1.2 + 0.3 * i)
        ch3_fort_icon(sk, x, y, s=1.2)
    fx, fy = pr(35.75, 32.45)
    ch3_slip(sk, 'DJAHY', fx + 70, fy - 30, td + 0.1, size=40, anchor='lm')
    ch3_note(sk, 'the coast of Canaan', fx + 70, fy + 26, tc, size=38, anchor='lm')
    nx, ny = pr(31.1, 31.25)
    ch3_note(sk, 'the mouths of the Nile', nx - 60, ny + 120, tn + 0.2, size=40, anchor='mm')
    ships = [(pr(lo, la), f, tw_ - 0.2 + 0.18 * i) for i, (lo, la, f) in enumerate(NILE_SHIPS)]

    def dyn(u):
        out = arrow(u)
        for (x, y), f, t_in in ships:
            if u < t_in:
                continue
            a = min(1.0, (u - t_in) / 0.35)
            its, _ = PB.ship_items('egypt', x, y + 10, s=0.105, f=f, u=u, L=60, bob=0.6, wake=0.4, a=a,
                                   sail=0.0, oars=6)
            out += its
        return out
    S.dyn = dyn
    S.cam = ch3_cam([(0.0, (1.5, 1240, 560)), (td - 0.6, (1.55, 1250, 560)), (tc + 0.6, (1.5, 1180, 640)),
                     (tn - 0.2, (1.55, 980, 700)), (S.dur, (1.6, 960, 700))])


# =================================================================== 3501: the sea battle relief, close
def s_3501(S):
    sk = S.sk
    sk.cork = False
    t_s = S.t(TM.w(35, 'show the battles'))
    an = SB.set_thebes_wall(sk, 'ships', tod='raking', pre=True, seed=WALL_SEED)
    S.night = an.get('night', 0.03)

    def dyn(u):        # warm raking light sliding along the carved ships as they are described
        x = -300 + 150 * u
        return [('w', np.array([(x - 300, -40), (x + 160, -40), (x + 460, 1120), (x, 1120)]), GOLDW, 0.18, 9.0)]
    S.dyn = dyn
    tf = lambda x, y: (1.75 * (x - 1000) + 960, 1.75 * (y - 380) + 540)
    tb = S.t(TM.w(35, 'heads of birds'))
    tfe = S.t(TM.w(35, 'crowns of feathers'))
    th = S.t(TM.w(35, 'helmets with horns'))
    hx, hy = tf(1002 - 2, 324)
    ch3_ring(sk, hx + 4, hy - 4, 46, 40, tb, w=4.2, dur=0.4, L=95.0)
    fx, fy = tf(800 + 46, 347)
    ch3_ring(sk, fx, fy, 40, 52, tfe, w=4.2, dur=0.4, L=95.0)
    gx, gy = tf(1180 + 46, 350)
    ch3_ring(sk, gx, gy, 44, 52, th, w=4.2, dur=0.4, L=95.0)
    S.cam = ch3_cam([(0.0, (1.12, 700, 520)), (tb - 0.6, (1.12, 860, 500)), (tfe - 0.5, (1.12, 760, 480)),
                     (th - 0.4, (1.12, 1150, 490)), (S.dur, (1.14, 1220, 500))])


# =================================================================== 3502: the file photograph
def ch3_relief_vignette(sk, box, t0, dur=1.0, seed=7):
    """a ship of the sea battle with its crew (our relief line), fitted into box: the 'file photograph'"""
    x0, y0, x1, y1 = box
    i0 = len(sk.items)
    sk.at(t0)
    sk.wash(_rect(x0, y0, x1, y1), SAND, a=0.55, dur=0.2)
    s = (x1 - x0) / 1.25
    cx, cy = (x0 + x1) / 2, y1 - (y1 - y0) * 0.24
    g, st = SB.relief_ship(s, f=-1, crew='mixed', n_crew=5, sail=True)
    SB.put_relief(sk, (g, st), cx, cy, None, w=2.2, shadow=0.4, wa=0.4)
    for k in range(3):
        yy = cy + 12 + k * 14
        P = np.array([(x, yy + (5 if i % 2 else 0)) for i, x in enumerate(np.arange(x0 + 8, x1 - 8, 16))])
        sk.add(P, w=1.1, a=0.5, dur=0.1, wob=0.2)
    K._fit(sk, i0, t0, dur, stretch=False)


def s_3502(S):
    sk = S.sk
    m0 = B._mark(sk)
    B.file_card(sk, 3, 0.0, 0.5)
    B._make_pre(sk, m0)
    tp = 0.15
    # the photograph: white-bordered print, a little turned, dropped onto the folder and clipped
    cxp, cyp, ang = 1330, 845, 0.05
    w, h = 460, 330
    P = rot(_rect(cxp - w / 2, cyp - h / 2, cxp + w / 2, cyp + h / 2), (cxp, cyp), ang)
    sk.on(20)
    B.add_paper(sk, P, tp, 0.25, L=20.0, off=(10, 14))
    inner = (cxp - w / 2 + 26, cyp - h / 2 + 26, cxp + w / 2 - 26, cyp + h / 2 - 70)
    sk.on(21)
    sub = myth.Sketch(5)
    ch3_relief_vignette(sub, inner, 0.0, 0.8)
    for it in sub.items:
        P_ = it[1]
        if it[0] in ('s', 'k', 'f', 'w', 'r', 'q'):
            P_ = rot(np.asarray(P_, float), (cxp, cyp), ang)
        it2 = (it[0], P_) + tuple(it[2:-3]) + (21.0 + (it[-3] % 1.0) * 0.5, tp + 0.3 + it[-2], it[-1])
        sk.items.append(it2)
    sk.on(22)
    sk.at(tp + 0.3)
    q = rot(np.array([(cxp - w / 2 + 26, cyp + h / 2 - 70), (cxp + w / 2 - 26, cyp + h / 2 - 26)]), (cxp, cyp), ang)
    sk.add(closed(rot(_rect(*inner), (cxp, cyp), ang)), w=1.4, a=0.8, dur=0.2)
    c = rot(np.array([(cxp, cyp + h / 2 - 46)]), (cxp, cyp), ang)[0]
    sk.at(tp + 1.0)
    K._text(sk, 'Medinet Habu: the sea battle', c[0], c[1], size=36, font='hand', a=0.85)
    # the paper clip over the top edge
    clip_c = rot(np.array([(cxp + 170, cyp - h / 2 + 8)]), (cxp, cyp), ang)[0]
    Cp = rot(np.vstack([seg((-14, 40), (-14, -40)), arc(0, -40, 14, 14, 180, 360, 8), seg((14, -40), (14, 30)),
                        arc(4, 30, 10, 10, 0, 180, 6), seg((-6, 30), (-6, -30))]) + clip_c, clip_c, ang)
    sk.on(23)
    sk.at(tp + 0.2)
    sk.add(Cp + (3, 4), w=4.0, a=0.25, dur=0.1)
    sk.add(Cp, w=3.4, a=0.95, dur=0.25)
    S.cam = ch3_bcam([(0.0, (1.05, 980, 600)), (S.dur, (1.5, 1240, 780))])


# =================================================================== 3601 / 4301 / 4302: the witness statement
WIT = (440, 70, 1500, 1010)
QS = ['1.  WHO WROTE IT?', '2.  WHAT DID THEY WANT?', '3.  WHAT ELSE DO WE KNOW?']
QY = [430, 540, 650]


def ch3_witness(sk, t0=-1.0, qt=None, pre=True):
    """the WITNESS STATEMENT sheet pinned on the cork, a small print of the wall pinned beside it; the three
    questions in pencil capitals (qt: their times; None = already written)"""
    sk.cork = True
    m0 = B._mark(sk)
    ch3_paper(sk, WIT, t0, L=12.0, seed=11, ang=-0.012)
    sk.on(12.3)
    sk.at(t0 + 0.1)
    K.label(sk, 'WITNESS STATEMENT', 970, 190, size=60)
    K._text(sk, 'the wall at Medinet Habu, Year 8 of Ramesses III', 970, 262, size=40, font='serif_i', a=0.9)
    for y in np.arange(360, 960, 110):
        sk.add(seg((520, y + 34), (1420, y + 34), 30), w=1.1, a=0.28, dur=0.1)
    # the wall, as a small print pinned at the left
    ph = (90, 160, 390, 560)
    ch3_paper(sk, ph, t0, L=13.0, seed=12, ang=0.04, pins=True)
    sk.on(13.2)
    sk.wash(_rect(108, 178, 372, 470), SAND, a=0.55, dur=0.2)
    rng = np.random.default_rng(4)
    for i in range(7):
        x = 128 + i * 36
        sk.add(seg((x, 186), (x, 462)), w=1.0, a=0.5, dur=0.03)
        for j in range(6):
            SB.glyph(sk, int(rng.integers(0, 16)), x + 18, 210 + j * 44, 26, w=1.2, a=0.7, cut=False)
    sk.add(closed(_rect(108, 178, 372, 470)), w=1.6, a=0.8, dur=0.1)
    K._text(sk, 'the witness', 240, 515, size=38, font='hand', a=0.85)
    if pre:
        B._make_pre(sk, m0)
    sk.on(12.5)
    for k, q in enumerate(QS):
        sk.at(-1.0 if qt is None else qt[k])
        i0 = len(sk.items)
        K._text(sk, q, 540, QY[k], size=60, font='hand', anchor='lm', dur=0.45)
        if qt is None:
            myth.predrawn(sk, i0)


def ch3_tick(sk, x, y, t, s=1.0):
    sk.at(t)
    sk.red(np.array([(x - 16 * s, y), (x - 4 * s, y + 16 * s), (x + 24 * s, y - 22 * s)]), w=5.0, dur=0.3, wob=0.3)


def s_3601(S):
    sk = S.sk
    t3 = S.t(TM.w(36, 'three questions'))
    qt = [S.t(TM.w(36, 'who wrote')), S.t(TM.w(36, 'what did they')), S.t(TM.w(36, 'what else'))]
    ch3_witness(sk, qt=qt)
    sk.on(12.6)
    sk.at(t3)
    K._text(sk, '3 questions', 1290, 345, size=44, font='hand', a=0.7, red=True)
    S.cam = ch3_bcam([(0.0, (1.1, 900, 470)), (qt[0] - 0.3, (1.22, 930, 520)), (S.dur, (1.28, 920, 560))])


# =================================================================== 3602: the king and his victories
def ch3_wall(sk, seed=WALL_SEED, tod='raking'):
    """the bare wall face (sandstone courses, cornice, sand), already there; returns (R anchors)"""
    R = ST._Run(sk, 0.0, True, 0, None, None, seed=seed)
    an = dict(bounds=(0, 1920, 0, 1080))
    SB._wall_frame(sk, R, SB._T(), an, 0, 1920, tod, seed)
    return SB._finish(R, an)


def ch3_king_geom(h=560.0):
    """the colossal king in profile (our own simple relief line), facing +x, feet at (0, 0): body, kilt, legs, the
    near arm lowered holding a bow, the tall war crown; NO face. Returns (geom, strokes, shoulder (far arm))."""
    s = h
    U = lambda x, y: (x * s, y * s)
    parts, strokes = [], []
    head = (0.035, -0.905)
    parts.append(Polygon(ellpoly(*U(*head), 0.058 * s, 0.066 * s, 20)))
    parts.append(SB._cap(U(0.02, -0.86), U(0.01, -0.80), 0.03 * s))
    parts.append(Polygon([U(-0.085, -0.80), U(0.085, -0.80), U(0.05, -0.52), U(-0.05, -0.52)]).buffer(0.012 * s))
    for ff in (0.17, -0.15):
        knee = (ff * 0.5 + 0.02, -0.26)
        foot = (ff, -0.025)
        parts.append(SB._chain([U(0.0, -0.50), U(*knee), U(*foot)], 0.036 * s, 0.022 * s))
        parts.append(SB._cap(U(foot[0] - 0.015, -0.015), U(foot[0] + 0.07, -0.01), 0.017 * s))
    parts.append(Polygon([U(-0.07, -0.55), U(0.07, -0.55), U(0.15, -0.30), U(-0.08, -0.31)]))
    # near arm: down and forward, a soft elbow, holding a bow upright
    parts.append(SB._chain([U(0.06, -0.78), U(0.15, -0.64), U(0.25, -0.58)], 0.03 * s, 0.022 * s))
    strokes.append((smooth(U(0.27, -0.86), U(0.31, -0.58), U(0.27, -0.30)), 3.0))
    strokes.append((np.array([U(0.27, -0.86), U(0.27, -0.30)]), 1.0))
    # the war crown: tall, bulging back, a uraeus at the brow
    hx, hy = head
    crown = smooth(U(hx + 0.05, hy + 0.02), U(hx + 0.06, hy - 0.06), U(hx + 0.02, hy - 0.14), U(hx - 0.06, hy - 0.17),
                   U(hx - 0.10, hy - 0.10), U(hx - 0.08, hy - 0.02), U(hx - 0.05, hy + 0.03))
    parts.append(Polygon(crown).buffer(0.004 * s))
    strokes.append((smooth(U(hx + 0.055, hy - 0.04), U(hx + 0.075, hy - 0.06), U(hx + 0.07, hy - 0.08)), 2.0))
    for t in (-0.05, -0.1):
        strokes.append((np.array([U(hx + t, hy - 0.12), U(hx + t + 0.02, hy - 0.02)]), 0.9))
    # a belt and the kilt's apron
    strokes.append((np.array([U(-0.07, -0.55), U(0.07, -0.55)]), 2.0))
    strokes.append((np.array([U(0.02, -0.54), U(0.08, -0.31)]), 1.2))
    return unary_union(parts), strokes, U(-0.05, -0.78)


def ch3_mace_arm(sh, s, ang, L=30.0):
    """dynamic: the far arm raised behind the head with a mace, swinging gently (ang radians off the rest pose)"""
    sh = np.asarray(sh, float)
    el = sh + rot(np.array([(-0.11 * s, -0.13 * s)]), (0, 0), ang)[0]
    hd = el + rot(np.array([(0.05 * s, -0.14 * s)]), (0, 0), ang * 1.3)[0]
    arm = SB._chain([tuple(sh), tuple(el), tuple(hd)], 0.03 * s, 0.022 * s)
    v = rot(np.array([(-0.05, -0.17)]), (0, 0), ang * 1.3)[0] * s
    tip = hd + v
    shaft = SB._cap(tuple(hd - v * 0.15), tuple(tip), 0.009 * s)
    head_ = Point(*tip).buffer(0.034 * s, 12)
    g = unary_union([arm, shaft, head_])
    out = []
    for P in SB._rings(g):
        out += [('w', P + (5, 5), UMBERW, 0.4, L - 0.1), ('f', P, 1.0, L), ('w', P, SAND, 0.45, L + 0.01),
                ('s', np.vstack([P, P[:1]]), 2.6, 0.95, L + 0.02)]
    return out


def s_3602(S):
    sk = S.sk
    sk.cork = False
    an = ch3_wall(sk)
    S.night = an.get('night', 0.03)
    tk = S.t(TM.w(36, 'a king'))
    tv = S.t(TM.w(36, 'victory monument'))
    td = S.t(TM.w(36, 'did not carve'))
    g = sk.on(4)
    # panel frames: three bays of victory scenes
    bays = [(80, 190, 630, 950), (660, 190, 1260, 950), (1290, 190, 1840, 950)]
    i0 = len(sk.items)
    sk.at(0.0)
    for (x0, y0, x1, y1) in bays:
        pen(sk, closed(_rect(x0, y0, x1, y1)), 2.2, 0.85)
    pen(sk, seg((80, 570), (630, 570)), 2.0, 0.8)
    pen(sk, seg((1290, 570), (1840, 570)), 2.0, 0.8)
    # left bay: archers above, a ship of the victory below
    for i in range(4):
        fg, fs = SB.relief_figure('egypt', 'bow', h=165, f=1, phase=i * 0.25)
        SB.put_relief(sk, (fg, fs), 140 + i * 120, 552)
    sg, sst = SB.relief_ship(380, f=1, crew='feather', n_crew=4, sail=True, tilt=0.18)
    SB.put_relief(sk, (sg, sst), 360, 900)
    for k in range(3):
        yy = 905 + k * 12
        ln(sk, np.array([(x, yy + (5 if i % 2 else 0)) for i, x in enumerate(np.arange(100, 610, 18))]), w=1.0, a=0.5)
    # right bay: a file of prisoners led by an Egyptian above, the charging chariot below
    eg_, egs = SB.relief_figure('egypt', 'walk', h=160, f=-1)
    SB.put_relief(sk, (eg_, egs), 1380, 552)
    for i, kind in enumerate(('feather', 'horn', 'feather', 'horn')):
        pg, pst = SB.relief_figure(kind, 'stand', h=150, f=-1, phase=0.2 * i)
        SB.put_relief(sk, (pg, pst), 1500 + i * 90, 552)
    hg, hs = SB.relief_horse(200, f=1, rear=True)
    SB.put_relief(sk, (hg, hs), 1600, 930)
    dr, drs = SB.relief_figure('egypt', 'bow', h=180, f=1)
    SB.put_relief(sk, (dr, drs), 1400, 880)
    W6 = ellpoly(1400, 890, 40, 40, 24)
    sk.occ(W6)
    pen(sk, closed(W6), 2.2, 0.9)
    for k in range(6):
        a_ = k * math.pi / 3
        ln(sk, seg((1400, 890), (1400 + 38 * math.cos(a_), 890 + 38 * math.sin(a_))), w=1.3, a=0.85)
    myth.predrawn(sk, i0)
    # the centre bay: the colossal king draws himself as he is named
    kg, kst, sh_l = ch3_king_geom(600)
    kx, ky = 860, 940
    t_king = 0.15
    sk.at(t_king)
    i1 = len(sk.items)
    SB.put_relief(sk, (kg, kst), kx, ky, w=2.8, shadow=0.45, wa=0.42)
    # the enemies before him, small: a huddle in profile facing him
    for i, (kind, dx, dy) in enumerate((('feather', 1080, 940), ('horn', 1150, 940), ('feather', 1210, 940),
                                        ('horn', 1120, 900), ('feather', 1185, 900))):
        pg, pst = SB.relief_figure(kind, 'stand', h=170 if dy == 940 else 150, f=-1, phase=0.3 * i)
        SB.put_relief(sk, (pg, pst), dx, dy, w=2.0)
    hx, hy = kx + 0.035 * 600, ky - 0.905 * 600
    crown = smooth((hx + 30, hy + 12), (hx + 36, hy - 36), (hx + 12, hy - 84), (hx - 36, hy - 102), (hx - 60, hy - 60),
                   (hx - 48, hy - 12), (hx - 30, hy + 18))
    sk.wash(crown, (110, 120, 140), a=0.35, dur=0.4)
    sk.add(smooth((hx + 32, hy - 6), (hx - 10, hy - 14), (hx - 46, hy - 6)), w=2.2, a=0.9, dur=0.2)
    for k_ in range(5):
        sk.inkfill(ellpoly(hx - 24 + k_ * 9, hy - 50 + (k_ % 2) * 18, 2.6, 2.6, 8), a=0.7, dur=0.1)
    myth.predrawn(sk, i1)
    shx, shy = kx + sh_l[0], ky + sh_l[1]
    t_arm = -1.0

    def dyn(u):
        if u < t_arm:
            return []
        a = 1.0
        ang = 0.18 * math.sin((u - t_arm) * 0.9) - 0.05
        return ch3_alpha(ch3_mace_arm((shx, shy), 600, ang, L=4.6), a)
    S.dyn = dyn
    ch3_slip(sk, 'A VICTORY MONUMENT', 960, 1022, tv - 0.1, size=42)
    S.cam = ch3_cam([(0.0, (1.9, 900, 420)), (tk + 0.2, (1.8, 920, 470)), (tv - 0.4, (1.3, 960, 640)),
                     (tv + 0.9, (1.04, 960, 548)), (S.dur, (1.0, 960, 540))])


# =================================================================== 3701: de Rougé's desk, 1855
DESK_NAMES = ['PELESET', 'THEKEL', 'SHEKELESH', 'DENYEN', 'WESHESH']


def ch3_hand_pen(x, y, L=60.0, a=1.0):
    """dynamic: a right hand in a dark coat sleeve holding a steel pen whose nib is at (x, y)"""
    out = []
    nib = np.array([x, y], float)
    d = np.array([0.38, -0.92])
    d /= np.hypot(*d)
    top = nib + d * 230
    grip = nib + d * 64
    palm = Point(*(grip + (46, 30))).buffer(40, 16)
    fingers = unary_union([SB._cap(tuple(grip + (0, 6)), tuple(grip + (30, 40)), 13),
                           SB._cap(tuple(grip + (14, 18)), tuple(grip + (50, 58)), 12)])
    thumb = SB._cap(tuple(grip + (8, -12)), tuple(grip + (56, -2)), 11)
    hand = unary_union([palm, fingers, thumb])
    wrist = grip + (82, 50)
    arm_dir = np.array([1.0, 0.55])
    arm_dir /= np.hypot(*arm_dir)
    nrm = np.array([-arm_dir[1], arm_dir[0]])
    far = wrist + arm_dir * 900
    sleeve = Polygon([tuple(wrist + nrm * 44), tuple(far + nrm * 120), tuple(far - nrm * 120), tuple(wrist - nrm * 44)])
    cuff = Polygon([tuple(wrist + nrm * 40 - arm_dir * 6), tuple(wrist + nrm * 46 + arm_dir * 26),
                    tuple(wrist - nrm * 46 + arm_dir * 26), tuple(wrist - nrm * 40 - arm_dir * 6)])
    for g, col, wa in ((sleeve, (70, 56, 50), 0.8), (cuff, (240, 234, 220), 0.9), (hand, (212, 172, 136), 0.7)):
        for P in SB._rings(g):
            out += [('f', P, a, L), ('w', P, col, wa * a, L + 0.01), ('s', np.vstack([P, P[:1]]), 2.2, 0.9 * a, L + 0.02)]
        L += 0.05
    for k in (0.3, 0.55):                 # folds of the sleeve
        p = wrist + arm_dir * (120 + 260 * k)
        out.append(('s', np.array([p + nrm * 40, p + arm_dir * 60 + nrm * 10]), 1.6, 0.5 * a, L))
    out.append(('s', smooth(tuple(grip + (20, 44)), tuple(grip + (40, 58)), tuple(grip + (62, 56))), 1.4, 0.7 * a, L))
    out.insert(0, ('s', np.array([nib + d * 20, top]), 4.4, 0.95 * a, L - 0.4))
    out.insert(0, ('s', np.array([nib, nib + d * 24]), 2.0, a, L - 0.39))
    return out


def s_3701(S):
    sk = S.sk
    sk.cork = False
    t_w = S.t(TM.w(37, 'no Egyptian'))
    t_c = S.t(TM.w(37, 'coined'))
    t_n = S.t(TM.w(37, 'Emmanuel'))
    t_y = S.t(TM.w(37, 'eighteen fifty-five'))
    t_s = S.t(TM.w(37, 'listed these'))
    t_p = S.t(TM.w(37, 'separate peoples'))
    # the desk under the lamp: wood, a large sheet, the inkwell, the lamp's pool of light
    sk.on(0)
    sk.at(-1.0)
    i0 = len(sk.items)
    sk.wash(_rect(-60, -60, 1980, 1140), WOOD, a=0.55, dur=0.0)
    for y in range(30, 1100, 46):
        sk.add(np.stack([np.linspace(-60, 1980, 40), y + 6 * np.sin(np.linspace(0, 7, 40) + y)], 1), w=1.0, a=0.18,
               dur=0.0)
    sheet = rot(_rect(140, 120, 1760, 960), (950, 540), -0.015)
    sk.on(2)
    sk.occ(sheet)
    sk.wash(sheet, CREAMW, a=0.35, dur=0.0)
    sk.add(closed(sheet), w=2.0, a=0.85, dur=0.0)
    sk.add(seg((950, 130), (950, 950)), w=1.0, a=0.35, dur=0.0)
    # the left page: a copy of the Egyptian text, columns of signs and five name rings
    rng = np.random.default_rng(9)
    rings = []
    for i in range(9):
        x = 230 + i * 78
        sk.add(seg((x - 36, 200), (x - 36, 880)), w=0.9, a=0.35, dur=0.0)
        yy = 230
        while yy < 860:
            if i in (1, 3, 5, 7, 8) and abs(yy - (300 + 90 * i % 400)) < 40 and len(rings) < 5 and \
                    all(abs(r[0] - x) > 10 for r in rings):
                SB.cartouche(sk, x, yy + 60, 52, 130, seed=40 + i, w=2.0, wa=0.25)
                rings.append((x, yy + 60))
                yy += 150
                continue
            SB.glyph(sk, int(rng.integers(0, 16)), x, yy, 40, w=1.4, a=0.75, cut=False)
            yy += 52
    while len(rings) < 5:
        x = 230 + (len(rings) * 2 + 1) * 78
        rings.append((x, 760))
        SB.cartouche(sk, x, 760, 52, 130, seed=60 + len(rings), w=2.0, wa=0.25)
    # inkwell and a blotter on the right
    iw = (1640, 860)
    sk.on(3)
    sk.occ(ellpoly(*iw, 70, 34))
    sk.wash(ellpoly(*iw, 70, 34), (60, 52, 60), a=0.7, dur=0.0)
    sk.add(ell(*iw, 70, 34), w=2.0, a=0.95, dur=0.0)
    sk.add(ell(iw[0], iw[1] - 6, 26, 12), w=1.6, a=0.95, dur=0.0)
    sk.on(1)
    sk.glow(ellpoly(1250, 420, 900, 560, 40), a=0.55, dur=0.0)
    myth.predrawn(sk, i0)
    # the right page: the French scholar's line, in a steel pen
    sk.on(20)
    lines = [('peuples', 1040, 360, t_c - 0.1), ('de la mer', 1300, 360, t_c + 0.5)]
    for txt, x, y, t in lines:
        sk.at(t)
        sk.text(txt, x, y, size=76, font='hand', anchor='lm', dur=0.6, adv=0.0)
    sk.at(t_n)
    K._text(sk, 'Emmanuel de Roug\u00e9', 1040, 470, size=44, font='serif_i', anchor='lm')
    # a card, 1855, propped against the inkwell
    sk.on(22)
    cp = rot(_rect(1500, 150, 1720, 290), (1610, 220), 0.06)
    sk.at(t_y - 0.1)
    B.add_paper(sk, cp, t_y - 0.1, 0.2, L=22.0, off=(6, 9))
    sk.on(22.2)
    sk.at(t_y)
    K._text(sk, '1855', 1610, 230, size=80, font='serif_b')
    # the five names, each on its own slip (separate peoples): slips drop under the rings in turn
    sk.on(24)
    for k, (x, y) in enumerate(sorted(rings)):
        nm = DESK_NAMES[k]
        tt = t_s + 0.32 * k
        sy = 250 + 140 * k
        ch3_slip(sk, nm, 1110 + (k % 2) * 230, 560 + 70 * k, tt + 0.2, size=36, L=30.0 + k)
        sk.on(24.5)
        sk.at(tt)
        dashed(sk, seg((x + 30, y), (1040 + (k % 2) * 230, 560 + 70 * k), 20), dash=10, gap=8, w=1.6, a=0.5, dur=0.25)
    t_note = t_p + 0.1
    ch3_note(sk, 'five separate peoples', 1450, 900, t_note, size=44, L=40.0)
    # a lens passes over the Egyptian copy looking for the words 'Sea Peoples', and finds none
    pen_x = lambda u: env(u, [(t_c - 0.1, 1040.0), (t_c + 0.5, 1280.0), (t_c + 1.2, 1640.0)])

    def dyn(u):
        out = []
        k = env(u, [(t_w - 0.4, 0.0), (t_w, 1.0), (t_c - 1.0, 1.0), (t_c - 0.6, 0.0)])
        if k > 0.01:
            lx = env(u, [(t_w - 0.4, 260.0), (t_c - 0.6, 860.0)])
            ly = 420 + 160 * math.sin(u * 1.1)
            out += [('w', ellpoly(lx, ly, 80, 80, 30), (236, 228, 200), 0.35 * k, 30.0),
                    ('s', ell(lx, ly, 80, 80), 5.0, 0.9 * k, 30.1),
                    ('s', np.array([(lx + 56, ly + 56), (lx + 140, ly + 140)]), 12.0, 0.9 * k, 30.1)]
        ka = env(u, [(t_c - 0.7, 0.0), (t_c - 0.3, 1.0), (t_y + 0.6, 1.0), (t_y + 1.2, 0.0)])
        if ka > 0.01:
            x = pen_x(u)
            y = 380 + 6 * math.sin(u * 20) if t_c - 0.1 < u < t_c + 1.1 else 380
            out += ch3_alpha(ch3_hand_pen(x, y, L=60.0), ka)
        return out
    S.dyn = dyn
    S.night = 0.18
    S.cam = ch3_cam([(0.0, (1.2, 620, 520)), (t_c - 0.8, (1.25, 760, 480)), (t_c + 0.4, (1.4, 1180, 430)),
                     (t_y + 0.4, (1.3, 1300, 420)), (t_s, (1.08, 1000, 560)), (S.dur, (1.05, 980, 560))])


# =================================================================== 3801: from the Delta raid to Kadesh
def ch3_land(sk, x0, x1, gy, seed=3, sea_to=None):
    """a plain strip of country (already drawn): sky, far hills, the ground, a sea at the left up to sea_to"""
    rng = np.random.default_rng(seed)
    sk.on(0)
    sk.wash(_rect(x0, -200, x1, gy - 10), SKYW, a=0.24, dur=0.0)
    xs = np.linspace(x0, x1, 90)
    hy = gy - 110 - 50 * np.sin(xs / 430.0 + 1.3) - 26 * np.sin(xs / 170.0)
    Hh = np.stack([xs, hy], 1)
    sk.on(1)
    sk.wash(np.vstack([Hh, [(x1, gy), (x0, gy)]]), SAGE, a=0.26, dur=0.0)
    sk.add(Hh, w=1.8, a=0.45, dur=0.0)
    sk.on(2)
    g0 = x0 if sea_to is None else sea_to
    sk.wash(_rect(x0, gy - 6, x1, 1400), OCHRE, a=0.3, dur=0.0)
    sk.add(np.stack([np.linspace(g0, x1, 90), gy + 3 * np.sin(np.linspace(g0, x1, 90) / 90.0)], 1), w=2.6, a=0.85,
           dur=0.0)
    if sea_to is not None:
        Ws = np.vstack([[(x0, gy - 2), (sea_to, gy - 2)], smooth((sea_to, gy - 2), (sea_to - 120, gy + 120),
                                                                 (sea_to - 360, 1400)), [(x0, 1400)]])
        sk.on(2.5)
        sk.occ(Ws)
        sk.wash(Ws, SEA, a=0.45, dur=0.0)
        sk.add(smooth((sea_to, gy - 2), (sea_to - 120, gy + 120), (sea_to - 360, 1400)), w=2.0, a=0.7, dur=0.0)
        for k in range(10):
            yy = gy + 20 + k * 26
            for xx in rng.uniform(x0, sea_to - 100, 4):
                sk.add(seg((xx, yy), (xx + rng.uniform(40, 120), yy)), w=1.1, a=0.4, dur=0.0)
    for x in np.arange(x0 + 40, x1, 160):
        x = x + rng.uniform(-50, 50)
        if sea_to is not None and x < sea_to + 40:
            continue
        y = gy + rng.uniform(40, 220)
        for k in range(4):
            a_ = -90 + (k - 1.5) * 22
            sk.add(quad((x, y), (x + 6 * math.cos(math.radians(a_)), y - 10),
                        (x + 18 * math.cos(math.radians(a_)), y + 22 * math.sin(math.radians(a_)))), w=1.4, a=0.5,
                   dur=0.0)


def ch3_reeds(sk, x0, x1, y, n=30, seed=2):
    rng = np.random.default_rng(seed)
    for x in np.linspace(x0, x1, n) + rng.uniform(-10, 10, n):
        h = rng.uniform(60, 130)
        lean = rng.uniform(-0.15, 0.15)
        P = quad((x, y), (x + h * lean * 0.4, y - h * 0.6), (x + h * lean, y - h))
        sk.add(P, w=1.6, a=0.75, dur=0.0)
        sk.add(ell(x + h * lean, y - h - 8, 7, 11), w=1.3, a=0.7, dur=0.0)


def ch3_city_mound(sk, x, y, s=1.0):
    """a walled city on a mound (Kadesh, distant), a river curling round its foot"""
    M = np.vstack([smooth((x - 260 * s, y), (x - 150 * s, y - 70 * s), (x + 150 * s, y - 74 * s), (x + 260 * s, y)),
                   [(x - 260 * s, y)]])
    sk.occ(M)
    sk.wash(M, SANDD, a=0.4, dur=0.0)
    sk.add(M[:-1], w=2.0, a=0.8, dur=0.0)
    wl = _rect(x - 150 * s, y - 130 * s, x + 150 * s, y - 70 * s)
    sk.occ(wl)
    sk.wash(wl, STONE, a=0.45, dur=0.0)
    sk.add(closed(wl), w=2.0, a=0.85, dur=0.0)
    for cx in np.linspace(x - 150 * s, x + 150 * s, 5):
        T = _rect(cx - 16 * s, y - 158 * s, cx + 16 * s, y - 70 * s)
        sk.occ(T)
        sk.wash(T, STONE, a=0.5, dur=0.0)
        sk.add(closed(T), w=1.8, a=0.85, dur=0.0)
    R_ = smooth((x - 420 * s, y + 30 * s), (x - 200 * s, y + 16 * s), (x + 60 * s, y + 30 * s), (x + 380 * s, y + 18 * s))
    sk.wash(np.vstack([R_ + (0, -8), (R_ + (0, 8))[::-1]]), SEA, a=0.5, dur=0.0)
    sk.add(R_, w=1.4, a=0.6, dur=0.0)


def s_3801(S):
    sk = S.sk
    sk.cork = False
    GY = 840
    ch3_land(sk, -400, 4400, GY, seed=21, sea_to=780)
    sk.on(3)
    ch3_reeds(sk, 790, 960, GY + 4, n=10)
    sk.on(3.5)
    ch3_city_mound(sk, 4000, GY - 60, s=0.8)
    sk.on(4)
    PB.ship(sk, 200, GY + 30, 'sea', s=0.5, pre=True, layer=4, water=False, sail=0.0)
    PB.ship(sk, 520, GY + 70, 'sea', s=0.5, pre=True, layer=4.5, water=False, sail=0.0)
    myth.predrawn(sk, 0)
    t_c = S.t(TM.w(38, 'About a century'))
    t_sh = S.t(TM.w(38, 'Sherden raiders'))
    t_r = S.t(TM.w(38, 'Ramesses the Second'))
    t_m = S.t(TM.w(38, 'Sherden soldiers'))
    t_k = S.t(TM.w(38, 'battle of Kadesh'))
    ch3_slip(sk, 'SHERDEN', 820, 520, t_sh, size=42)
    ch3_note(sk, 'about a century earlier', 820, 585, t_c, size=40)
    ch3_note(sk, 'captured by Ramesses II', 1400, 560, t_r + 0.3, size=40)
    ch3_note(sk, 'Sherden in his army', 2900, 560, t_m + 0.2, size=40)
    ch3_slip(sk, 'KADESH', 4000, 590, t_k - 0.2, size=42)

    def dyn(u):
        out = []
        # raiders come up the beach from the ships
        for i, (kind, x0) in enumerate((('sea_horned', 860), ('sea_horned', 760), ('sea_horned', 670))):
            sp = 46 if u < t_r else 0
            xx = x0 + 46 * min(u, t_r)
            if u < t_r:
                out += CB.walk_items(kind, u, x0, GY + 24, 0.62, 1, speed=46, L=20 + i * 0.1, phase0=0.3 * i)
            else:
                out += CB.fig_items(CB.fig(kind, 'stand'), xx, GY + 24, 0.62, 1, L=20 + i * 0.1)
        # Egyptian spearmen close round them (the capture), then the column leads them away to the right
        for i, (x0, f) in enumerate(((1520, -1), (1630, -1), (1730, -1))):
            out += CB.fig_items(CB.fig('eg_soldier', 'spear'), x0 - 40 * f * ss((u - t_r + 1.0) / 1.2), GY + 24,
                                0.64, f, L=22 + i * 0.1)
        # the army on the march toward Kadesh, horned helmets in its ranks
        kinds = ('eg_soldier', 'eg_soldier', 'sea_horned', 'eg_soldier', 'eg_soldier', 'sea_horned', 'eg_soldier',
                 'eg_soldier', 'eg_soldier', 'sea_horned', 'eg_soldier')
        out += CB.column_items(u, 3000, GY + 30, 0.6, 1, kinds=kinds, gap=135, speed=40, L=26, seed=5)
        out += CB.chariot_items(u, 3200 + 16 * u, GY + 30, 0.55, 1, L=27, speed=0)
        return out
    S.dyn = dyn
    S.cam = ch3_cam_wide([(0.0, (1.45, 700, 720)), (t_sh + 0.4, (1.45, 860, 720)), (t_r, (1.45, 1250, 720)),
                          (t_m - 0.6, (1.45, 2600, 720)), (t_k - 0.4, (1.4, 3400, 710)), (S.dur, (1.4, 3500, 710))])


def ch3_cam_wide(keys):
    def c(u):
        z, cx, cy = env(u, keys)
        hh = 540.0 / z
        return (float(z), float(cx), float(min(max(cy, hh), 1080 - hh)))
    return c


# =================================================================== 3901: Merneptah, Libya, Karnak
LIB_LON, LIB_LAT = (21.5, 33.5), (29.2, 34.4)


def s_3901(S):
    sk = S.sk
    sk.cork = True
    t_m = S.t(TM.w(39, 'Merneptah'))
    t_l = S.t(TM.w(39, 'from Libya'))
    t_k = S.t(TM.w(39, 'at Karnak'))
    t_a = S.t(TM.w(39, 'northern allies'))
    # the map sheet
    r = (70, 110, 1150, 900)
    ch3_paper(sk, r, -1.0, L=10.0, seed=21, ang=-0.01)
    sk.on(10.2)
    m = ch3_region_map(sk, LIB_LON, LIB_LAT, box=(110, 150, 1110, 860), frame=False, pre=True, layer=10.2)
    pr = m['P']
    sk.on(10.4)
    sk.at(-1.0)
    i0 = len(sk.items)
    K._text(sk, 'LIBYA', *pr(24.0, 30.4), size=48, track=7)
    ex, ey = pr(31.0, 30.3)
    myth.predrawn(sk, i0)
    ch3_slip(sk, 'EGYPT', ex + 20, ey + 70, -1.0, size=38, L=30.0)
    route = smooth(pr(23.4, 31.2), pr(26.0, 31.35), pr(28.5, 31.0), pr(30.2, 30.75))
    arrow = ch3_brush_arrow(route, t_l - 1.2, 1.4, L=20.0, wmax=34, col=UMBERW, a=0.45)
    ch3_slip(sk, 'MERNEPTAH', 640, 330, t_m - 0.1, size=40, L=30.0)
    ch3_note(sk, 'about 30 years before Ramesses III', 640, 395, t_m + 0.5, size=38, L=31.0)
    # the picture card: the Karnak inscription, tag G
    r2 = (1240, 150, 1830, 760)
    ch3_paper(sk, r2, -1.0, L=14.0, seed=22, ang=0.02)
    sk.on(14.2)
    sk.at(-1.0)
    i1 = len(sk.items)
    inner = (1275, 195, 1795, 650)
    sk.wash(_rect(*inner), SAND, a=0.55, dur=0.0)
    rng = np.random.default_rng(7)
    for i in range(11):
        x = inner[0] + 20 + i * 46
        sk.add(seg((x, inner[1] + 10), (x, inner[3] - 10)), w=1.0, a=0.45, dur=0.0)
        for j in range(8):
            SB.glyph(sk, int(rng.integers(0, 16)), x + 23, inner[1] + 40 + j * 52, 32, w=1.2, a=0.7, cut=False)
    sk.add(closed(_rect(*inner)), w=1.6, a=0.8, dur=0.0)
    myth.predrawn(sk, i1)
    sk.on(14.4)
    sk.at(t_k)
    K.label(sk, 'KARNAK', 1535, 705, size=44)
    B.tag(sk, 'G', 1785, 190, t0=t_k + 0.3, s=0.9, ang=0.12)
    # five blank slips: the northern allies, names to come
    for k in range(5):
        x = 1290 + k * 108
        P = _rect(x - 46, 830, x + 46, 880)
        sk.on(16 + k * 0.01)
        B.add_paper(sk, P, t_a + 0.15 * k, 0.15, L=16 + k * 0.01, off=(3, 4))
        sk.on(16.3)
        sk.at(t_a + 0.15 * k + 0.1)
        sk.add(seg((x - 30, 862), (x + 30, 862)), w=1.2, a=0.45, dur=0.1)
    ch3_note(sk, 'the northern allies', 1535, 940, t_a + 0.4, size=40, L=31.0, halo=False)
    S.dyn = arrow
    S.cam = ch3_bcam([(0.0, (1.45, 560, 470)), (t_l + 0.4, (1.45, 600, 480)), (t_k - 0.7, (1.3, 1400, 520)),
                      (S.dur, (1.3, 1530, 600))])


# =================================================================== 4001 / 4002: the two lists
MH5 = ['PELESET', 'THEKEL', 'SHEKELESH', 'DENYEN', 'WESHESH']
MP5 = ['EKWESH', 'TERESH', 'LUKKA', 'SHERDEN', 'SHEKELESH']
LIST_R = (230, 90, 1690, 990)
COLX = (560, 1360)
ROWY = [410, 510, 610, 710, 810]


def ch3_lists(sk, mp_t=None, link_t=None, pre_sheet=True):
    sk.cork = True
    m0 = B._mark(sk)
    ch3_paper(sk, LIST_R, -1.0, L=10.0, seed=31, ang=0.008)
    sk.on(10.3)
    sk.at(-1.0)
    K.label(sk, 'MEDINET HABU', COLX[0], 210, size=48)
    K._text(sk, 'Ramesses III, Year 8', COLX[0], 270, size=40, font='serif_i', a=0.9)
    K.label(sk, 'KARNAK', COLX[1], 210, size=48)
    K._text(sk, 'Merneptah, about 30 years earlier', COLX[1], 270, size=40, font='serif_i', a=0.9)
    sk.add(seg((960, 180), (960, 900), 20), w=1.2, a=0.35, dur=0.0)
    for k, nm in enumerate(MH5):
        K.label(sk, nm, COLX[0], ROWY[k], size=50)
    B._make_pre(sk, m0)
    for k, nm in enumerate(MP5):
        sk.at(-1.0 if mp_t is None else mp_t[k])
        i0 = len(sk.items)
        K.label(sk, nm, COLX[1], ROWY[k], size=50)
        if mp_t is None:
            myth.predrawn(sk, i0)
    if link_t is not None:
        wa = K.tw('SHEKELESH', 50, 'serif', 8) / 2
        a = (COLX[0] + wa + 22, ROWY[2])
        b = (COLX[1] - wa - 22, ROWY[4])
        for (x, y), t in ((a, link_t), (b, link_t + 0.15)):
            ch3_ring(sk, x - wa - 22 if x < 960 else x + wa + 22, y, wa + 26, 34, t, w=3.4, L=11.0)
        sk.on(11.2)
        sk.at(link_t + 0.5)
        sk.red(smooth(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 30), b), w=4.5, dur=0.5, wob=0.4)


def s_4001(S):
    sk = S.sk
    mp_t = [S.t(TM.w(40, nm.capitalize())) for nm in ('Ekwesh', 'Teresh', 'Lukka', 'Sherden', 'Shekelesh')]
    t_l = S.t(TM.w(40, 'only one name'))
    ch3_lists(sk, mp_t, t_l)
    S.cam = ch3_bcam([(0.0, (1.15, 1060, 560)), (mp_t[-1] + 0.3, (1.18, 1080, 560)), (t_l + 0.2, (1.15, 960, 560)),
                      (S.dur, (1.18, 960, 580))])


SLOTS = [(560, 420), (1010, 640), (1400, 840), (1380, 420), (580, 840), (980, 400), (520, 630), (1420, 620),
         (990, 850)]
ALL9 = ['PELESET', 'THEKEL', 'SHEKELESH', 'DENYEN', 'WESHESH', 'EKWESH', 'TERESH', 'LUKKA', 'SHERDEN']


def s_4002(S):
    sk = S.sk
    sk.cork = True
    m0 = B._mark(sk)
    ch3_paper(sk, LIST_R, -1.0, L=10.0, seed=31, ang=0.008)
    B._make_pre(sk, m0)
    t_n = S.t(TM.w(40, 'no single people'))
    t_c = S.t(TM.w(40, 'shifting cast'))
    t_g = S.t(TM.w(40, 'come and go'))
    sk.on(11)
    sk.at(t_n)
    K._text(sk, 'the \u2018Sea Peoples\u2019', 960, 200, size=62, font='serif_i')
    bx = K.text_box_world('the \u2018Sea Peoples\u2019', 960, 200, 62, 'serif_i')
    sk.at(t_n + 0.8)
    sk.red(seg((bx[0] - 14, (bx[1] + bx[3]) / 2 + 4), (bx[2] + 14, (bx[1] + bx[3]) / 2 - 2)), w=4.0, dur=0.35, wob=0.4)
    ch3_note(sk, 'a shifting cast', 960, 935, t_c, size=46, L=12.0, halo=False)
    rng = np.random.default_rng(12)
    homes = []
    for k, nm in enumerate(ALL9):
        if k < 5:
            a = (COLX[0], ROWY[k])
        elif nm == 'SHEKELESH':
            a = (COLX[1], ROWY[4])
        else:
            a = (COLX[1], ROWY[k - 5])
        b = SLOTS[k]
        homes.append((nm, a, b, rng.uniform(-0.08, 0.08), rng.uniform(0, 6.3)))
    fades = {1: (t_g, -1), 4: (t_g + 0.6, -1), 7: (t_g + 0.3, -1)}       # these leave the record

    def dyn(u):
        out = []
        k = ss((u - 0.2) / 2.0)
        for i, (nm, a, b, ang, ph) in enumerate(homes):
            x = a[0] + (b[0] - a[0]) * k + 18 * math.sin(u * 0.7 + ph)
            y = a[1] + (b[1] - a[1]) * k + 10 * math.cos(u * 0.6 + ph)
            al = 1.0
            if i in fades:
                al = 1.0 - ss((u - fades[i][0]) / 0.8)
            if al <= 0.01:
                continue
            w = K.tw(nm, 42, 'serif', 6) / 2 + 26
            P = rot(_rect(x - w, y - 34, x + w, y + 34), (x, y), ang * k)
            L = 20 + i * 0.2
            out += [('w', P + (5, 7), UMBERW, 0.25 * al, L - 0.05), ('f', P, al, L), ('w', P, LINEN, 0.35 * al, L + 0.01),
                    ('s', np.vstack([P, P[:1]]), 1.6, 0.85 * al, L + 0.02),
                    ('t', dict(txt=nm, x=x, y=y, size=42, font='serif', anchor='mm', red=False, track=6), al, 1.0,
                     L + 0.03)]
        return out
    S.dyn = dyn
    S.cam = ch3_bcam([(0.0, (1.15, 960, 560)), (S.dur, (1.05, 960, 540))])


# =================================================================== 4101 / 4102: the Hittites puzzled
def s_4101(S):
    sk = S.sk
    sk.cork = False
    an = SB.set_hattusa(sk, 'gate', pre=True)
    S.night = an.get('night', 0.0)
    gx, gy = an.get('gate', (960, 900))
    sk.on(an['fig'])
    CB.put(sk, CB.fig('hittite', 'stand'), gx - 380, gy + 40, s=0.9, f=1, pre=True)
    S.cam = ch3_cam([(0.0, (1.2, gx - 200, 620)), (S.dur, (1.3, gx - 260, 640))])


def s_4102(S):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk)
    sk.on(2)
    m0 = len(sk.items)
    B.bz_frame(sk, K.CARD_RECT, 0.0, 0.5)
    myth.predrawn(sk, m0)
    t0 = 0.05
    sk.on(5)
    sk.at(t0)
    K.label(sk, 'A LETTER FOUND AT UGARIT', 960, 150, size=44)
    PB.draw(sk, 'tablet_cuneiform', 450, 560, s=2.2, pre=True, layer=10)
    ph = [('A Hittite king asks', 'Hittite king'), ('for a man once held captive', 'for a man'),
          ('by a people from the sea,', 'by a people'), ('so that he can question him.', 'so that he')]
    for k, (txt, w) in enumerate(ph):
        sk.on(20)
        sk.at(S.t(TM.w(41, w)))
        K._text(sk, txt, 860, 300 + k * 92, size=62, font='serif_i', anchor='lm')
    sk.at(S.t(TM.w(41, 'so that he')) + 0.8)
    K._text(sk, '(our paraphrase)', 1740, 660, size=38, font='serif_i', anchor='rm', a=0.85)
    # the blank frame: WITNESS WANTED
    tb = S.t(TM.w(41, 'did not know'))
    fr = (900, 730, 1120, 940)
    sk.on(30)
    B.add_paper(sk, _rect(*fr), tb - 0.2, 0.2, L=30.0, off=(5, 8))
    sk.on(30.2)
    sk.at(tb)
    sk.add(closed(_rect(fr[0] + 16, fr[1] + 16, fr[2] - 16, fr[3] - 16)), w=2.4, a=0.9, dur=0.35)
    sk.add(ell(1010, 825, 46, 56), w=1.6, a=0.35, dur=0.3)
    sk.at(tb + 0.5)
    K._text(sk, '?', 1010, 830, size=80, font='serif', red=True)
    sk.at(tb + 0.8)
    K.label(sk, 'WITNESS WANTED', 1160, 840, size=44, anchor='lm')
    S.cam = ch3_cam([(0.0, (1.15, 760, 480)), (tb - 1.0, (1.05, 960, 540)), (S.dur, (1.1, 1000, 600))])


# =================================================================== 4201 / 4202: Carchemish still standing
def s_4201(S):
    an = s_3202(S, pre=True)
    sk = S.sk
    i = 9
    x0, y0, x1, y1 = ch3_word_box(an['words'][i], an['boxes'][i], Q1_SIZE)
    sk.on(46)
    sk.at(0.3)
    sk.red(ell((x0 + x1) / 2, (y0 + y1) / 2 + 3, (x1 - x0) / 2 + 18, (y1 - y0) / 2 + 17, start=190, over=30), w=5.0,
           dur=0.5, wob=0.8)
    cx = (x0 + x1) / 2
    S.cam = ch3_cam([(0.0, (1.2, cx - 80, 620)), (S.dur, (1.5, cx, (y0 + y1) / 2))])


def s_4202(S):
    sk = S.sk
    sk.cork = False
    ch3_stone_card(sk, a=0.26)
    m = ch3_region_map(sk, regions=(('Cyprus', 33.1, 34.95),))
    pr = m['P']
    myth.predrawn(sk, 0)
    tc = S.t(TM.w(42, 'Carchemish, on'))
    te = S.t(TM.w(42, 'Euphrates'))
    tw_ = S.t(TM.w(42, 'wasted'))
    ty = S.t(TM.w(42, 'yet its rulers'))
    tson = S.t(TM.w(42, 'a son of'))
    tg = S.t(TM.w(42, 'Great King'))
    cx, cy = pr(*FALLEN['Carchemish'])
    sk.on(40)
    sk.at(tc)
    sk.inkfill(ellpoly(cx, cy, 9, 9, 12), a=0.95, dur=0.15)
    ch3_ring(sk, cx, cy, 30, 26, tc + 0.1, w=4.0, L=40.0)
    ch3_slip(sk, 'CARCHEMISH', cx + 46, cy - 44, tc + 0.3, size=40, anchor='lm')
    sk.on(39)
    ch3_euphrates(sk, pr, te - 0.3, dur=1.0)
    ex, ey = pr(39.3, 35.95)
    ch3_note(sk, 'Euphrates', ex + 40, ey - 20, te + 0.4, size=38, L=41.0)
    ch3_note(sk, '\u2018wasted\u2019?', cx - 60, cy + 40, tw_ - 0.2, size=40, L=41.0, anchor='rm')
    cross = np.array([(cx - 44, cy - 36), (cx + 44, cy + 36)])

    def dyn(u):
        k = env(u, [(tw_ - 0.1, 0.0), (tw_ + 0.4, 0.55)])
        a = 1.0 - ss((u - ty) / 0.6)
        if k <= 0.01 or a <= 0.01:
            return []
        return [('r', ink2.cut(seg(cross[0], cross[1], 20), k), 6.0, 0.95 * a, 45.0)]
    S.dyn = dyn
    # the list of its rulers on a slip pinned to the map: they carry on past the line of about 1200 BCE
    lr = (1330, 430, 1800, 930)
    sk.on(50)
    B.add_paper(sk, _rect(*lr), ty - 0.4, 0.25, L=50.0, off=(6, 9))
    sk.on(50.3)
    sk.at(ty - 0.2)
    K.label(sk, 'ITS RULERS', 1565, 490, size=40)
    rows = [('Talmi-Teshub', 'the last Hittite viceroy', 580, ty), ('Kuzi-Teshub', 'his son', 780, tson)]
    for nm, gl, y, t in rows:
        sk.at(t)
        K._text(sk, nm, 1370, y, size=50, anchor='lm')
        sk.at(t + 0.3)
        K._text(sk, gl, 1370, y + 50, size=38, font='serif_i', anchor='lm', a=0.9)
    sk.at(ty + 0.8)
    dashed(sk, seg((1350, 690), (1780, 690), 30), dash=12, gap=8, w=2.0, a=0.8, dur=0.5)
    K._text(sk, 'about 1200 BCE', 1780, 720, size=36, font='serif_i', anchor='rm', a=0.85)
    sk.at(tg)
    K._text(sk, '\u2018Great King\u2019', 1565, 880, size=56, font='serif_i', red=True)
    S.cam = ch3_cam([(0.0, (1.7, cx - 40, cy + 120)), (te + 0.4, (1.6, cx + 40, cy + 200)),
                     (ty - 0.3, (1.3, 1340, 540)), (tson, (1.28, 1360, 560)), (S.dur, (1.26, 1380, 565))])


# =================================================================== 4301 / 4302: what holds, what does not
def s_4301(S):
    sk = S.sk
    ch3_witness(sk)
    t1 = S.t(TM.w(43, 'strangers did come'))
    t2 = S.t(TM.w(43, 'Egypt did fight'))
    sk.on(12.6)
    for k, (txt, t) in enumerate((('TRUE: they came', t1), ('TRUE: Egypt fought', t2))):
        y = 830 + k * 86
        sk.at(t)
        K._text(sk, txt, 600, y, size=58, font='hand', anchor='lm', dur=0.4)
        ch3_tick(sk, 560, y - 4, t + 0.45, s=1.2)
    sk.at(S.t(TM.w(43, 'not lying')))
    K._text(sk, 'FINDINGS', 540, 755, size=44, font='hand', anchor='lm', a=0.75)
    S.cam = ch3_bcam([(0.0, (1.15, 930, 560)), (t1 - 0.3, (1.3, 900, 720)), (S.dur, (1.36, 920, 760))])


TL_Y = 560


def tl_x(year):
    """BCE year -> x on the strip (1260 at the left, 1100 at the right)"""
    return 260 + (1260 - year) / 160.0 * 1400


def s_4302(S):
    sk = S.sk
    sk.cork = True
    tw = S.t(TM.w(43, 'the wall squeezes'))
    td = S.t(TM.w(43, 'decades'))
    tm = S.t(TM.w(43, 'dramatic moment'))
    tl = S.t(TM.w(43, 'at least one'))
    # the strip pinned across the cork
    r = (150, 330, 1770, 770)
    ch3_paper(sk, r, -1.0, L=30.0, seed=41, ang=-0.006)
    sk.on(30.3)
    sk.at(-1.0)
    i1 = len(sk.items)
    K.label(sk, 'THE WITNESS AND THE CALENDAR', 960, 395, size=40)
    sk.add(seg((tl_x(1250), TL_Y), (tl_x(1110), TL_Y), 40), w=2.2, a=0.9, dur=0.0)
    for yr in range(1250, 1100, -25):
        x = tl_x(yr)
        sk.add(seg((x, TL_Y - 14), (x, TL_Y + 14)), w=1.8, a=0.85, dur=0.0)
        K._text(sk, f'{yr}', x, TL_Y + 48, size=36, a=0.9)
    K._text(sk, 'BCE', tl_x(1110) + 40, TL_Y + 48, size=36, font='serif_i', anchor='lm', a=0.9)
    myth.predrawn(sk, i1)
    # Year 8: one point
    x8 = tl_x(1177)
    sk.at(tw - 0.1)
    sk.inkfill(ellpoly(x8, TL_Y, 10, 10, 14), a=0.95, dur=0.2)
    K._text(sk, 'Year 8', x8, TL_Y - 46, size=44, font='serif_i')
    xa, xb = tl_x(1225), tl_x(1150)

    def dyn(u):
        k = ss((u - td) / 1.6)
        if k <= 0:
            return []
        a_ = x8 - (x8 - xa) * k
        b_ = x8 + (xb - x8) * k
        P = _rect(a_, TL_Y - 12, b_, TL_Y + 12)
        out = [('w', P, UMBERW, 0.5 * k, 30.5)]
        for x in np.arange(a_, b_, 14):
            out.append(('s', np.array([(x, TL_Y + 11), (x + 12, TL_Y - 11)]), 1.4, 0.7, 30.6))
        return out
    S.dyn = dyn
    sk.on(30.8)
    sk.at(td + 1.2)
    K._text(sk, 'decades of trouble', (xa + xb) / 2, TL_Y - 112, size=44, font='hand', a=0.85)
    sk.at(tm + 0.1)
    K._text(sk, 'QUERY: all at once?', 1480, TL_Y - 112, size=46, font='hand', red=True)
    sk.at(tl + 0.2)
    xc = tl_x(1150)
    xc = tl_x(1162)
    K._text(sk, 'Carchemish: still standing', xc, TL_Y + 130, size=44, font='hand', anchor='lm', a=0.9)
    sk.at(tl + 0.6)
    dashed(sk, seg((xc, TL_Y + 168), (tl_x(1112), TL_Y + 168), 20), dash=10, gap=8, w=2.0, a=0.7, dur=0.4)
    S.cam = ch3_bcam([(0.0, (1.16, 960, 560)), (td, (1.22, 960, 555)), (S.dur, (1.25, 980, 560))])


# =================================================================== shots
def shots(T):
    global TM
    TM = T
    out = [B.file_shot(T.card_start(31), 3)]
    sh = lambda t, fn, name, seed: B.BoardShot(t, fn, name, seed=seed)
    Ts = lambda k, ph: T.w(k, ph) - 0.25
    out.append(sh(T.card_end(31), s_3101, '3101 Medinet Habu from the river', 3101))
    out.append(sh(Ts(31, 'Its text'), s_3102, '3102 Year 8 (tag A)', 3102))
    out.append(sh(T.ps(32) - 0.25, s_3201, '3201 a list of the fallen', 3201))
    out.append(sh(Ts(32, 'In the nineteen'), s_3202_shot, '3202 Breasted: not one stood', 3202))
    out.append(sh(T.ps(33) - 0.25, s_3301_shot, '3301 the fallen on the map', 3301))
    out.append(sh(Ts(33, 'Then, the wall'), s_3302, '3302 a camp in Amurru, south', 3302))
    out.append(sh(T.ps(34) - 0.25, s_3401, '3401 fire prepared before them', 3401))
    out.append(sh(Ts(34, 'Ramesses says'), s_3402, '3402 Djahy and the Nile mouths', 3402))
    out.append(sh(T.ps(35) - 0.25, s_3501, '3501 bird heads, feathers, horns', 3501))
    out.append(sh(Ts(35, 'This is the prime'), s_3502, '3502 the file photograph', 3502))
    out.append(sh(T.ps(36) - 0.25, s_3601, '3601 three questions', 3601))
    out.append(sh(Ts(36, 'The first two'), s_3602, '3602 a king, a victory monument', 3602))
    out.append(sh(T.ps(37) - 0.25, s_3701, '3701 de Rouge, 1855', 3701))
    out.append(sh(T.ps(38) - 0.25, s_3801, '3801 Sherden: the Delta to Kadesh', 3801))
    out.append(sh(T.ps(39) - 0.25, s_3901, '3901 Merneptah, Libya, Karnak (tag G)', 3901))
    out.append(sh(T.ps(40) - 0.25, s_4001, '4001 two lists, one name', 4001))
    out.append(sh(Ts(40, 'There was no'), s_4002, '4002 a shifting cast', 4002))
    out.append(sh(T.ps(41) - 0.25, s_4101, '4101 the Hittites puzzled', 4101))
    out.append(sh(Ts(41, 'Among the letters'), s_4102, '4102 witness wanted', 4102))
    out.append(sh(T.ps(42) - 0.25, s_4201, '4201 the list of the fallen again', 4201))
    out.append(sh(Ts(42, 'Carchemish, on'), s_4202, '4202 Carchemish carries on', 4202))
    out.append(sh(T.ps(43) - 0.25, s_4301, '4301 true: they came', 4301))
    out.append(sh(Ts(43, 'But the wall'), s_4302, '4302 decades, not a moment', 4302))
    return out

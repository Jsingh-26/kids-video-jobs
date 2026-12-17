"""Lost Worlds film 1 (Pompeii): CHAPTER VII "Which Day Was It?" (no hour: a calendar), voice parts p87-p94.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.
The date question stays OPEN: 24 August in the manuscripts against the 2018 charcoal note of 17 October, and the
park's 2023-24 test showed such a note can survive about ten months; nothing on screen settles it for October.

Lettering checked on 17 Dec 2026 (web sources):
  * the date line, Pliny, Letters 6.16.4: 'nonum Kal. Septembres hora fere septima' (the ninth day before the first
    of September = 24 August); manuscript readings reported for the date: 'nonum Kal. Septembres' (M and a),
    'nonum Kal.' with no month (f), 'Kal. Novembres' (some early printed texts) (quemdixerechaos.com, 'Translating
    Pliny's letters about Vesuvius, pt. 4', from the apparatus; a second page, kiwihellenist.blogspot.com 2017, also
    reports 'Novem(bres)'-type readings). Only these three readings are lettered.
  * the 2018 charcoal note, House of the Garden, Regio V: 'the 16th day before the Kalends of November' (Pompeii
    park site; Live Science; artnet) = 17 October; it is lettered only as its date, XVI K NOV.
  * the park's test: a charcoal note written on 12 October 2023, still readable on 24 August 2024 (artnet, Jerusalem
    Post). Lettered as 'October 2023' and 'August 2024: still legible'.

Shots (script 5e, 251-274):
  HOUR VII cards.hour_shot at TM.card_start(87)
  8701 p87  the calendar strip (JUL-NOV, AD 79) inks; a ringed '?' travels along it: which day?
  8702 p87  ('The answer printed') a modern book page; on 'twenty-fourth' the dated sentence is ringed: '24 August 79'
  8703 p87  ('and it comes from') the nephew's letter: the one line, lettered NONVM KAL. SEPTEMBRES, glossed
  8801 p88  three medieval copies side by side, the date line boxed in each; on 'other dates' each box gets its own
            reading: 'nonum Kal. Septembres' / 'nonum Kal.' / 'Kal. Novembres'
  8802 p88  ('And the town itself') the calendar: the August ring solid; a dotted ring appears in October
  8901 p89  the fruit bowl again: rings round the pomegranates and the walnuts; GROUND
  8902 p89  ('and the braziers') the brazier and a heavy cloak on a peg (an empty garment)
  8903 p89  ('and wine already') a storeroom of big jars sunk in the ground, the lids sealed one by one: 'wine sealed
            after the harvest'; 'it begins to look like October'
  9001 p90  the 2018 trench: a wall of bare plaster comes into the light: '2018, Regio V'
  9002 p90  ('dated the sixteenth') the charcoal stick writes the date on the plaster: XVI K NOV, glossed
  9003 p90  ('That is the seventeenth') the calendar: the October ring made solid on 17 October; 'thought not to last'
  9101 p91  the modern test wall: a hand writes a charcoal line, a calendar leaf 'October 2023'; ten leaves flick past;
            'August 2024: still legible'
  9102 p91  ('So the scribble') the calendar for two years: 17 October 79, or 78?; GROUND 'written when?'
  9201 p92  the calendar with both rings dotted and a balance that settles level: 'open'
  9202 p92  ('We can tell you') the clock strip complete above the calendar: 'the hour: yes' / 'the month: not yet'
  9301 p93  a hall in Rome: the emperor's seated silhouette under a canopy, two men in togas from behind take a scroll;
            WRITTEN LATER 'Suetonius; Cassius Dio'
  9302 p93  ('The emperor Titus sent' ... 'and used the estates') the map: two small figures travel south from Rome to the
            grey country round the mountain: 'two former consuls'; 'estates of the heirless dead: to the survivors'
  9303 p93  ('the towns themselves') the plan under a flat grey wash: 'never rebuilt'
  9401 p94  fields and vines on the new soil over a low rise, the changed mountain behind
  9402 p94  ('Digging began') a shaft and tunnel in section, a swinging lantern, a carved block: 'Herculaneum, 1738' /
            'Pompeii, 1748'
  9403 p94  ('and it is not finished') the plan today: two thirds dug, one third blank: 'a third still under the ash'

The clock strip appears whole on its own (9202); cards, maps, the plan, the desk, the excavation and the walls keep
the whole frame, so the strip is not laid over them (the brief's rule: off cards, maps, desks).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, poly
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from ch0 import ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_Fig
from ch6 import (c6_keys, c6_cat, c6_hud, c6_strip, c6_seal, c6_cap, c6_note, c6_cut, c6_rise, c6_dotted, LANES,
                 _plain_desk)
from pal import (ASH, OCHRE, UMBERW, LINEN, PUMICE_W, PUMICE_G, DARK, TERRA, STONE, WOOD, PLASTER, CREAMW, SURGE)

CAL_DUR = 1.0


# =================================================================== the calendar (shared by the calendar shots)
def c7_calendar(sk, rings=(), two_years=False, t0=-1.0, dur=CAL_DUR, caption=None, rect=cards.CARD_RECT, y_off=0.0):
    """the calendar card already drawn (rings drawn live with c7_ring); returns day_x(month, day) and the strip ys"""
    i0 = len(sk.items)
    an = cards.calendar_card(sk, t0=t0, dur=dur, rings=rings, year='AD 79', two_years=two_years, caption=caption, rect=rect)
    if two_years:
        sk.at(t0 + dur * 0.6)
        cards._text(sk, 'AD 78', 190, 770, size=40, font='serif_i', anchor='rm', a=0.75)
        cards._fit(sk, len(sk.items) - 1, t0 + dur * 0.6, 0.2, stretch=False)
    if y_off:
        for k in range(i0, len(sk.items)):
            it = sk.items[k]
            if it[0] == 't':
                p = dict(it[1])
                p['y'] = p['y'] + y_off
                sk.items[k] = ('t', p) + tuple(it[2:])
            else:
                sk.items[k] = (it[0], np.asarray(it[1], float) + (0, y_off)) + tuple(it[2:])
    return an


def c7_ring(x, y, style='solid', a=1.0, L=40, k=1.0):
    """a ring round a day on the calendar strip: solid ink, or dotted (a reading, not settled); k draws it on"""
    P = ell(x, y, 34, 52, 200, 14)
    n = max(2, int(len(P) * min(1.0, k)))
    if style == 'solid':
        return [('s', P[:n], 3.0, a, L)]
    return c6_dotted([('s', P[:n], 3.0, a, L)], dash=10, gap=9, w=3.0, a=a, L=L)


def _cal_cam(dur, x0=960, x1=960, z0=1.0, z1=1.06):
    return c6_keys([(0.0, (z0, x0, 540)), (dur, (z1, x1, 540))])


# =================================================================== p87: which day?
def d8701_question(TM):
    def draw(S):
        sk = S.sk
        an = c7_calendar(sk, t0=-0.2, dur=1.6)
        dx = an['day_x']
        t_q = S.t(TM.w(87, 'which day'))
        S.cam = c6_keys([(0.0, (1.25, 620, 520)), (S.dur, (1.2, 1300, 520))])
        qm = ch0_static(lambda s_: (s_.at(0), cards._text(s_, '?', 0, 0, size=60, dur=0.01)), seed=2)

        def dyn(u):
            # a small ringed question mark slides along the strip, looking for its day
            k = ss((u - 0.6) / max(1.5, S.dur - 0.8))
            x = dx('JUL', 10) + (dx('NOV', 10) - dx('JUL', 10)) * k
            a = c6_rise(u, 0.6, 0.4)
            out = [('s', ell(x, 540, 34, 52, 0, 12), 2.2, 0.7 * a, 40)]
            return out + ch0_alpha(ch0_shift(qm, x, 670), a)
        S.dyn = dyn
    return draw


def d8702_book(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'book', t0=-0.6, pre=False, dur=0.8, ink_from=0.6, tod='modern', seed=171)
        px, py = A['page']
        yu = A['under']
        t_24 = S.t(TM.w(87, 'twenty-fourth'))
        t_79 = S.t(TM.w(87, 'seventy-nine'))
        sk.on(60)
        sk.at(t_24 - 0.1)
        sk.add(ell(px, yu - 6, 250, 30, 190, 12), w=2.4, wob=0.5, dur=0.5)
        n1 = c6_note('24 August 79', t_79 - 0.2, 960, 960, size=64, font='serif')
        S.cam = c6_keys([(0.0, (1.15, px + 120, py - 40)), (t_24, (1.35, px + 60, yu - 60)), (S.dur, (1.4, px + 100, yu - 70))])
        S.dyn = c6_hud(S.cam, n1)
        S.night = 0.0
    return draw


def d8703_line(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'scroll', t0=-0.8, pre=False, dur=1.0, ink_from=0.65, seed=172)
        rows = A['rows']
        yl = A['under']
        x0s, y0s, x1s, y1s = A['sheet']
        t_line = S.t(TM.w(87, 'a single line'))
        t_first = S.t(TM.w(87, 'first letter'))
        sk.on(60)
        # the one line, lettered over its ruled row on a paper tab, then underlined
        sk.at(max(0.2, t_line - 0.6))
        tab = cards._rect(x0s + 60, yl - 40, x1s - 60, yl + 36)
        sk.occ(tab, dur=0.2)
        sk.wash(tab, CREAMW, 0.9, dur=0.2)
        cards._text(sk, 'NONVM KAL. SEPTEMBRES', 960, yl, size=62, track=6, dur=1.0)
        sk.at(max(0.2, t_line - 0.6) + 1.1)
        sk.add(seg((x0s + 120, yl + 40), (x1s - 120, yl + 42)), w=2.4, dur=0.5)
        n1 = c6_note('\u2018the ninth day before the first of September\u2019', t_line + 0.6, 960, 230, size=48,
                     sub='= 24 August')
        cap = c6_cap('Pliny, Letters 6.16', t_first - 0.2)
        S.cam = c6_keys([(0.0, (1.05, 960, 620)), (S.dur, (1.12, 960, 600))])
        S.dyn = c6_hud(S.cam, n1, cap)
        S.night = 0.0
    return draw


# =================================================================== p88: the copies disagree; the town argues
READINGS = ('nonum Kal. Septembres', 'nonum Kal.', 'Kal. Novembres')


def d8801_copies(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'manuscripts', t0=-0.8, pre=False, dur=1.2, ink_from=0.6, seed=173)
        boxes = A['boxes']
        t_med = S.t(TM.w(88, 'medieval copies'))
        t_oth = S.t(TM.w(88, 'other dates'))
        t_aut = S.t(TM.w(88, 'in the autumn'))
        sk.on(60)
        for j, (bx0, by0, bx1, by1) in enumerate(boxes):
            # the reading lettered on a tab above its box
            t = t_oth - 0.2 + 0.45 * j
            cx = (bx0 + bx1) / 2
            sk.at(t)
            w = cards.tw(READINGS[j], 40, 'serif_i')
            tab = cards._rect(cx - w / 2 - 18, by0 - 84, cx + w / 2 + 18, by0 - 26)
            sk.occ(tab, dur=0.2)
            sk.wash(tab, CREAMW, 0.9, dur=0.2)
            sk.add(sets.closed(tab), w=1.4, a=0.8, dur=0.2)
            cards._text(sk, READINGS[j], cx, by0 - 55, size=40, font='serif_i', dur=0.5)
            sk.add(seg((cx, by0 - 26), (cx, by0)), w=1.4, a=0.8, dur=0.1)
        cap = c6_cap('medieval copies', t_med)
        n_aut = c6_note('a November reading would put it in the autumn', t_aut - 0.1, 960, 960, size=44)
        S.cam = c6_keys([(0.0, (1.2, 520, 640)), (t_oth - 0.3, (1.05, 900, 600)), (S.dur, (1.0, 960, 560))])
        hud = c6_hud(S.cam, cap, n_aut)

        def dyn(u):
            # the boxed readings flicker in turn as they are compared
            out = []
            for j, (bx0, by0, bx1, by1) in enumerate(boxes):
                g = max(0.0, math.sin((u - t_oth) * 2.4 - j * 1.6)) if u > t_oth else 0.0
                if g > 0.05:
                    out.append(('w', cards._rect(bx0, by0, bx1, by1), OCHRE, 0.35 * g, 61))
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d8802_calendar(TM):
    def draw(S):
        sk = S.sk
        an = c7_calendar(sk)
        dx = an['day_x']
        t_arg = S.t(TM.w(88, 'argue with August'))
        xa, xo = dx('AUG', 24), dx('OCT', 17)
        cap = c6_note('August?', t_arg - 0.2, 960, 880, size=54)
        S.cam = c6_keys([(0.0, (1.3, xa + 40, 520)), (S.dur, (1.2, (xa + xo) / 2 + 60, 520))])
        hud = c6_hud(S.cam, cap)
        S.dyn = lambda u: c7_ring(xa, 540, 'solid') + c7_ring(xo, 540, 'dotted', k=c6_rise(u, t_arg - 0.4, 0.8)) + hud(u)
    return draw


# =================================================================== p89: the autumn evidence
def d8901_bowl(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'kitchen', pre=True, tod='noon', seed=62)
        bx, by = A['bowl']
        fr = A['fruits']
        t_p = S.t(TM.w(89, 'the pomegranates'))
        t_w = S.t(TM.w(89, 'the walnuts'))
        seal = c6_seal('ground', t_p + 0.3)
        S.cam = c6_keys([(0.0, (1.25, bx, by + 40)), (S.dur, (1.55, bx, by - 10))])
        hud = c6_hud(S.cam, seal)
        pts = [np.asarray(p, float) for p in fr] if fr else []

        def dyn(u):
            out = []
            for j, p in enumerate(pts):
                t = t_p if j < 3 else t_w
                k = c6_rise(u, t - 0.2 + 0.15 * (j % 3), 0.5)
                if k > 0:
                    r = p[2] + 12
                    P = ell(p[0], p[1], r, r * 0.92, 200, 12)
                    out.append(('s', P[:max(2, int(len(P) * k))], 2.6, 0.9, 70))
            return out + hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


def d8902_cloak(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'brazier', pre=True, tod='noon', seed=63)
        bx, by = A['brazier']
        cx, cy = A['cloak']
        t_cl = S.t(TM.w(89, 'heavy clothing'))
        n1 = c6_note('heavy clothing', t_cl, 960, 960, size=52)
        S.cam = c6_keys([(0.0, (1.3, bx, by + 20)), (t_cl, (1.25, (bx + cx) / 2, (by + cy) / 2)), (S.dur, (1.35, cx - 60, cy - 20))])
        S.dyn = c6_hud(S.cam, n1)
        S.night = A['night']
    return draw


def d8903_jars(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_storeroom(sk, 'jars', pre=True, seed=181)
        jars = A['jars']
        t_seal = S.t(TM.w(89, 'sealed in its jars'))
        t_oct = S.t(TM.w(89, 'look like October'))
        sk.on(60)
        # the lids sealed one by one: a disc pressed over each mouth, with a stamped mark
        for j, (x, y) in enumerate(jars):
            r = 36 + (y - 480) * 0.11
            sk.at(t_seal - 0.6 + 0.12 * j)
            D = ellpoly(x, y - 4, r * 1.1, r * 0.34, 20)
            sk.occ(D, dur=0.1)
            sk.wash(D, (196, 184, 160), 0.9, dur=0.15)
            sk.add(ell(x, y - 4, r * 1.1, r * 0.34, 0, 8), w=1.8, dur=0.15)
            sk.add(ell(x, y - 6, r * 0.28, r * 0.1, 0, 6), w=1.4, dur=0.08)
        cap = c6_cap('wine sealed after the harvest', t_seal)
        n1 = c6_note('it begins to look like October', t_oct - 0.2, 960, 200, size=56)
        S.cam = c6_keys([(0.0, (1.25, 600, 760)), (S.dur, (1.15, 1300, 700))])
        S.dyn = c6_hud(S.cam, cap, n1)
        S.night = A['night']
    return draw


# =================================================================== p90: the charcoal note of 2018
def d9001_trench(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'trench', t0=-0.8, pre=False, dur=1.2, ink_from=0.5, seed=191)
        wx0, wy0, wx1, wy1 = A['wall']
        t_ch = S.t(TM.w(90, 'a line of charcoal'))
        sk.on(40)
        # the scribble glimpsed on the plaster as the light comes onto the wall
        sk.at(t_ch)
        cx = (wx0 + wx1) / 2
        sk.add(smooth((cx - 220, 560), (cx - 100, 552), (cx + 40, 562), (cx + 200, 556)), w=2.4, a=0.75, dur=0.6)
        sk.add(smooth((cx - 200, 610), (cx - 40, 606), (cx + 120, 614)), w=2.2, a=0.7, dur=0.5)
        cap = c6_cap('2018, Regio V', 0.4, sub='a house under repair')
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.3, cx, 600))])

        def light(u):
            # a work lamp's light coming onto the plaster
            k = c6_rise(u, 0.2, 1.4)
            return [('w', ellpoly(cx, 600, 520 * k + 40, 300 * k + 30, 30), ink2.GLOW, 0.45 * k, 30)]
        hud = c6_hud(S.cam, cap)
        S.dyn = lambda u: light(u) + hud(u)
        S.night = lambda u: 0.35 * (1 - c6_rise(u, 0.2, 1.6))
    return draw


def _hand_with_tip(pose, dressing, tool, s=1.0, ang=-0.3, f=1):
    """a big hand as static items drawn with its tip at (0, 0) (shift it each frame to follow a line)"""
    tmp = Sketch(5)
    tmp.at(-50)
    an = cast.big_hand(tmp, 0, 0, s=s, pose=pose, dressing=dressing, tool=tool, ang=ang, f=f)
    tx, ty = an['tip']
    return ch0_shift(at_time(tmp.items, 1e9), -tx, -ty)


def d9002_charcoal(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_wall(sk, 'charcoal', pre=True, tod='modern', seed=42)
        (ax0, ay, ax1), (bx0, by, bx1) = A['lines']
        t_16 = S.t(TM.w(90, 'dated the sixteenth'))
        t_nov = S.t(TM.we(90, 'of November'))
        txt = 'XVI K NOV'
        size = 120
        w = cards.tw(txt, size, 'hand')
        x0 = 960 - w / 2
        wdur = min(1.8, max(1.2, t_nov - t_16 + 0.3))
        sk.on(40)
        sk.at(max(0.1, t_16 - 0.3))
        cards._text(sk, txt, 960, 470, size=size, font='hand', dur=wdur)
        # the rest of the note: a second line of quick strokes we do not letter
        sk.at(max(0.1, t_16 - 0.3) + wdur + 0.1)
        xs = np.linspace(760, 1200, 5)
        for j in range(4):
            sk.add(smooth((xs[j], 600), (xs[j] + 30, 588), (xs[j] + 70, 604), (xs[j] + 100, 594)), w=3.6, a=0.75, dur=0.25)
        hand = _hand_with_tip('write', 'plain', 'charcoal', s=1.1, ang=0.25, f=-1)
        gl = c6_note('\u2018the 16th day before the first of November\u2019', max(0.4, t_16 + 0.8), 960, 860, size=50)
        S.cam = c6_keys([(0.0, (1.2, 820, 520)), (t_nov, (1.25, 1000, 540)), (S.dur, (1.15, 960, 600))])
        hud = c6_hud(S.cam, gl)
        ta = max(0.1, t_16 - 0.3)

        def dyn(u):
            k = (u - ta) / wdur
            if k < -0.3 or k > 1.6:
                return hud(u)
            if k <= 1.0:
                x, y = x0 + w * max(0.0, k), 500 + 8 * math.sin(u * 9)
            else:
                kk = (k - 1.0) / 0.6
                x, y = 760 + 440 * kk, 600
            return ch0_shift(hand, x, y) + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d9003_oct17(TM):
    def draw(S):
        sk = S.sk
        an = c7_calendar(sk)
        dx = an['day_x']
        t_17 = S.t(TM.w(90, 'the seventeenth of October'))
        t_last = S.t(TM.w(90, 'not thought'))
        xa, xo = dx('AUG', 24), dx('OCT', 17)
        n1 = c6_note('XVI K NOV = 17 October', t_17 - 0.2, 960, 860, size=56, font='serif')
        n2 = c6_note('charcoal: thought not to last long', t_last, 960, 220, size=46)
        S.cam = c6_keys([(0.0, (1.15, xo - 160, 540)), (S.dur, (1.2, xo - 60, 540))])
        hud = c6_hud(S.cam, n1, n2)

        def dyn(u):
            k = c6_rise(u, t_17, 0.5)
            out = c7_ring(xa, 540, 'solid', a=0.7) + c7_ring(xo, 540, 'dotted', a=1 - k)
            if k > 0:
                out += c7_ring(xo, 540, 'solid', k=k, L=41)
            return out + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p91: the park's test; 79 or 78?
def d9101_test(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_wall(sk, 'test', pre=True, tod='modern', seed=43)
        (lx0, ly, lx1), = A['lines']
        tx, ty = A['tag']
        t_oct = S.t(TM.w(91, 'in October'))
        t_ten = S.t(TM.w(91, 'ten months later'))
        sk.on(40)
        wdur = max(1.0, min(2.4, t_ten - 0.8))
        sk.at(0.3)
        line = smooth((lx0, ly), (lx0 + 200, ly - 8), (lx0 + 420, ly + 6), (lx1, ly - 4))
        sk.add(line, w=4.0, a=0.8, dur=wdur)
        sk.add(smooth((lx0 + 40, ly + 70), (lx0 + 260, ly + 64), (lx0 + 460, ly + 76)), w=3.6, a=0.75, dur=wdur * 0.6)
        hand = _hand_with_tip('write', 'modern', 'charcoal', s=1.0, ang=-0.25)
        # a calendar leaf pinned beside the panel: OCTOBER 2023, then ten leaves flick to AUGUST 2024
        months = ['OCT 2023', 'NOV 2023', 'DEC 2023', 'JAN 2024', 'FEB 2024', 'MAR 2024', 'APR 2024', 'MAY 2024', 'JUN 2024',
                  'JUL 2024', 'AUG 2024']
        leaves = []
        for j, mname in enumerate(months):
            def fn(s_, mname=mname):
                s_.on(70)
                Rr = cards._rect(1500, 300, 1740, 520)
                s_.occ(Rr)
                s_.add(sets.closed(Rr), w=2.2)
                s_.wash(Rr, CREAMW, 0.9)
                s_.inkfill(cards._rect(1500, 300, 1740, 344), a=0.25)
                cards._text(s_, mname.split()[0], 1620, 400, size=56, track=4, dur=0.01)
                cards._text(s_, mname.split()[1], 1620, 470, size=46, font='serif_i', dur=0.01)
            leaves.append(ch0_static(fn, seed=j))
        n1 = c6_note('still legible', t_ten + 0.3, 960, 960, size=56)
        cap = c6_cap('the park\u2019s test, Pompeii', 0.3)
        S.cam = c6_keys([(0.0, (1.12, 880, 520)), (S.dur, (1.0, 960, 540))])
        hud = c6_hud(S.cam, n1, cap)
        ta = 0.3

        def dyn(u):
            out = []
            k = (u - ta) / wdur
            if -0.2 < k < 1.15:
                x = lx0 + (lx1 - lx0) * min(1.0, max(0.0, k))
                out += ch0_shift(hand, x, ly + 6 * math.sin(u * 8))
            # the leaves: October on the wall until 'ten months later', then flick through to August
            kf = (u - (t_ten - 0.3)) / 1.0
            i = 0 if kf <= 0 else min(len(leaves) - 1, int(kf * (len(leaves) - 1)) + 1)
            out += leaves[i] if u >= ta - 0.2 else []
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d9102_twoyears(TM):
    def draw(S):
        sk = S.sk
        an = c7_calendar(sk, two_years=True)
        dx = an['day_x']
        t_yr = S.t(TM.w(91, 'a year before'))
        t_wk = S.t(TM.w(91, 'not a week'))
        xa, xo = dx('AUG', 24), dx('OCT', 17)
        n1 = c6_note('17 October 79, or 78?', t_yr + 0.2, 960, 930, size=54, sub='written when?')
        seal = c6_seal('ground', t_wk - 0.2, x=1730, y=880, r=60)
        S.cam = c6_keys([(0.0, (1.1, xo - 120, 560)), (S.dur, (1.0, 960, 560))])
        hud = c6_hud(S.cam, n1, seal)

        def dyn(u):
            k = c6_rise(u, 0.2, 0.5)
            out = c7_ring(xa, 540, 'solid', a=0.7)
            out += c7_ring(xo, 540, 'solid', a=1 - k) + c7_ring(xo, 540, 'dotted', a=k, L=41)
            out += c7_ring(xo, 770, 'dotted', k=c6_rise(u, t_yr - 0.4, 0.7), L=41)
            return out + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p92: open
def _balance_items(cx, xa, xb, ang, y=700, L=45):
    """a hanging balance between two calendar days, its beam tilted by ang (radians)"""
    half = (xb - xa) / 2
    dxh, dyh = math.cos(ang) * half, math.sin(ang) * half
    a_ = (cx - dxh, y - dyh)
    b_ = (cx + dxh, y + dyh)
    out = [('s', np.array([(cx, 820), (cx, y)]), 3.0, 0.95, L), ('s', np.array([a_, b_]), 3.0, 0.95, L)]
    for (x, yy) in (a_, b_):
        out.append(('s', np.array([(x, yy), (x, yy + 40)]), 1.4, 0.9, L))
        out.append(('s', arc(x, yy + 40, 50, 18, 0, 180, 12), 2.0, 0.95, L))
    out.append(('s', ell(cx, y, 8, 8, 0, 8), 1.6, 0.9, L))
    return out


def d9201_open(TM):
    def draw(S):
        sk = S.sk
        an = c7_calendar(sk)
        dx = an['day_x']
        t_open = S.t(TM.w(92, 'it is open'))
        t_dead = S.t(TM.w(92, 'August is not dead'))
        xa, xo = dx('AUG', 24), dx('OCT', 17)
        n1 = c6_note('open', t_open, 960, 900, size=72, font='serif', halo=False)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.08, (xa + xo) / 2, 600))])
        hud = c6_hud(S.cam, n1)

        def dyn(u):
            # the beam dips toward October ('autumn is a serious case'), back toward August ('not dead'), settles level
            a = 0.12 * math.sin(max(0.0, u - 0.2) * 2.2) * math.exp(-max(0.0, u - 0.2) / 1.6)
            a += 0.06 * c6_rise(u, 0.0, 0.6) * (1 - c6_rise(u, t_dead - 0.3, 0.8))
            a -= 0.05 * c6_rise(u, t_dead - 0.3, 0.5) * (1 - c6_rise(u, t_dead + 0.6, 1.0))
            return (c7_ring(xa, 540, 'dotted') + c7_ring(xo, 540, 'dotted') + _balance_items((xa + xo) / 2, xa, xo, a)
                    + hud(u))
        S.dyn = dyn
    return draw


def d9202_hour_month(TM):
    def draw(S):
        sk = S.sk
        cards.lw_frame(sk, cards.CARD_RECT, -0.8, 0.4)
        # the strip, complete from 1 pm to 8 am, above; the calendar below (both dotted rings)
        st = cards.clock_strip(sk, 'top', t0=-0.6, dur=0.6, hour=32.0, deposit=1.0, lanes=LANES, rect=(180, 150, 1740, 290))
        i0 = len(sk.items)
        an = c7_calendar(sk, t0=-0.5, dur=0.6, rect=(-500, -500, -400, -400), y_off=200)
        dx = an['day_x']
        xa, xo = dx('AUG', 24), dx('OCT', 17)
        t_hour = S.t(TM.w(92, 'the hour'))
        t_month = S.t(TM.w(92, 'the month'))
        n1 = c6_note('the hour: yes', t_hour, 960, 380, size=56, font='serif')
        n2 = c6_note('the month: not yet', t_month, 960, 980, size=56, font='serif')
        S.cam = c6_keys([(0.0, (1.05, 960, 600)), (t_hour - 0.2, (1.1, 960, 420)), (t_month - 0.3, (1.05, 960, 640)),
                         (S.dur, (1.0, 960, 560))])
        hud = c6_hud(S.cam, n1, n2)
        S.dyn = lambda u: c7_ring(xa, 740, 'dotted') + c7_ring(xo, 740, 'dotted') + hud(u)
    return draw


# =================================================================== p93: Titus; the relief; never rebuilt
def d9301_rome(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_rome_hall(sk, 'canopy', pre=True, seed=191)
        sx, sy = A['seat']
        (r1x, r1y), (r2x, r2y) = A['receivers']
        t_t = S.t(TM.w(93, 'Titus'))
        t_two = S.t(TM.w(93, 'two senior'))
        sk.on(50)
        cast.put(sk, cast.figure('titus', 'seated', view='side'), sx, sy, s=0.85, mode='sil', layer=50, dur=0.01)
        sen = [ch0_Fig('toga', 'back', s=1.05, L=60 + 0.1 * j) for j in range(2)]
        cap = c6_cap('the emperor TITUS', t_t + 0.1, sub='two former consuls sent to Campania')
        seal = ch0_hud(lambda s_: cards.seal(s_, 'later', x=1680, y=320, r=80, t0=t_two, ang=-0.08,
                                             note='Suetonius; Cassius Dio'), seed=7)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.15, sx, 600))])
        hud = c6_hud(S.cam, cap, seal)

        def dyn(u):
            k = ss(u / max(1.5, t_two))
            out = []
            for j, (F, (x, y)) in enumerate(zip(sen, ((r1x, r1y), (r2x, r2y)))):
                yy = y + 120 * (1 - k)
                out += F.items(x, yy - 40, pose='walk' if k < 0.97 else ('hand_out' if j == 0 and u > t_two else 'stand'),
                               phase=u * 1.4 + j * 0.5, s=1.05)
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d9302_relief(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'campania', t0=-1.0, dur=1.2, labels=('naples', 'pompeii'), seed=4, title=False)
        P = m['pts']
        rx, ry = P['rome']
        px, py = P['pompeii']
        vx, vy = m['proj'](14.426, 40.821)
        t_est = S.t(TM.w(93, 'the estates'))
        sk.on(55)
        # the grey country round the mountain
        sk.at(-0.6)
        sk.wash(ellpoly(vx, vy + 10, 90, 60, 24), (130, 124, 118), 0.6, dur=0.3)
        sk.add(ell(vx, vy + 10, 90, 60, 0, 12), w=1.2, a=0.6, dur=0.2)
        _rome_dot = cards._dot(sk, rx, ry, r=6)
        cards._mlabel(sk, 'ROME', rx + 70, ry - 20, size=cards.LBL_MIN)
        route = smooth((rx, ry), (rx + 120, ry + 140), (rx + 420, ry + 380), (vx - 60, vy - 40), (vx, vy))
        cards.map_track(sk, m, [tuple(p) for p in route[::max(1, len(route) // 6)]] + [(vx, vy)], t0=0.2,
                        dur=max(1.0, t_est - 0.6), w=2.4)
        sen = ch0_Fig('toga', 'side', s=0.22, L=70, mode='sil')
        n1 = c6_note('estates of the heirless dead: to the survivors', t_est + 0.2, 960, 980, size=44)
        cap = c6_note('from Rome to Campania', 0.4, 960, 200, size=50)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(route, axis=0).T))])
        S.cam = c6_keys([(0.0, (1.25, rx + 160, ry + 160)), (S.dur, (1.4, vx - 80, vy - 60))])
        hud = c6_hud(S.cam, n1, cap)

        def dyn(u):
            k = ss(u / max(1.2, t_est - 0.2))
            s_ = d[-1] * k
            x, y = np.interp(s_, d, route[:, 0]), np.interp(s_, d, route[:, 1])
            out = sen.items(x - 8, y, pose='walk', phase=u * 1.5) + sen.items(x + 10, y + 4, pose='walk', phase=u * 1.5 + 0.4)
            return out + hud(u)
        S.dyn = dyn
    return draw


def d9303_buried(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, buried=True, seed=111)
        t_nr = S.t(TM.w(93, 'never rebuilt'))
        n1 = c6_note('never rebuilt', t_nr - 0.2, 960, 980, size=56)
        S.cam = c6_keys([(0.0, (1.25, 960, 520)), (S.dur, (1.05, 960, 540))])
        hud = c6_hud(S.cam, n1)

        def dyn(u):
            # a slow second wash settles over the plan: nothing is redrawn on top
            k = c6_rise(u, 0.0, max(1.0, S.dur))
            return [('w', cards._rect(240, 140, 1680, 920), (150, 144, 136), 0.25 * k, 90)] + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p94: forgotten; dug; not finished
def d9401_fields(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'fields', pre=True, seed=192)
        t_soil = S.t(TM.w(94, 'on new soil'))
        sheep = [cast.sheep(j % 2) for j in range(4)]
        sk.on(60)
        n1 = c6_note('fields and vineyards on new soil', t_soil - 0.4, 960, 200, size=50)
        S.cam = c6_keys([(0.0, (1.2, 620, 700)), (S.dur, (1.2, 1320, 660))])
        hud = c6_hud(S.cam, n1)
        sh_items = [cast.figure_items(F, 0, 0, 0.55, 1 if j % 2 else -1, 'wash', 60) for j, F in enumerate(sheep)]

        def dyn(u):
            out = []
            for j, its in enumerate(sh_items):
                x = 1250 + j * 110 + 20 * math.sin(u * 0.4 + j)
                y = 860 + 40 * (j % 2)
                out += ch0_shift(its, x, y)
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d9402_shaft(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'shaft', pre=True, seed=193)
        lx, ly = A['lantern']
        bx, by = A['block']
        tx, ty = A['shaft_top']
        t_h = S.t(TM.w(94, 'at Herculaneum'))
        t_p = S.t(TM.w(94, 'and at Pompeii'))
        n1 = c6_note('Herculaneum, 1738', t_h + 0.2, 1380, 140, size=54, font='serif')
        n2 = c6_note('Pompeii, 1748', t_p + 0.2, 1380, 220, size=54, font='serif')
        S.cam = c6_keys([(0.0, (1.3, tx + 160, ty + 120)), (t_h + 0.5, (1.25, tx + 300, ty + 360)), (S.dur, (1.15, (lx + bx) / 2, by - 140))])
        hud = c6_hud(S.cam, n1, n2)

        def dyn(u):
            # a lantern hung in the tunnel, swaying; a basket of earth hauled up the shaft on its rope
            out = fx.swing_items(u, (lx, 720), 50, amp=0.18, period=2.4, s=0.9, lit=True, L=60)
            k = (u * 0.18) % 1.0
            yb = 820 - 520 * k
            out += [('s', np.array([(tx, ty - 40), (tx, yb)]), 1.4, 0.9, 61),
                    ('f', cards._rect(tx - 26, yb, tx + 26, yb + 40), 1.0, 61), ('w', cards._rect(tx - 26, yb, tx + 26, yb + 40), WOOD, 0.6, 61),
                    ('s', sets.closed(cards._rect(tx - 26, yb, tx + 26, yb + 40)), 1.8, 0.9, 61.1)]
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.2
    return draw


def d9403_third(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, excavated=True, seed=111)
        P = A['P']
        t_third = S.t(TM.w(94, 'a third of Pompeii'))
        bx, by = P(0.78, 0.4)
        n1 = c6_note('a third still under the ash', t_third, 960, 980, size=56)
        S.cam = c6_keys([(0.0, (1.0, 960, 540)), (t_third, (1.3, bx, by + 30)), (S.dur, (1.35, bx, by + 30))])
        hud = c6_hud(S.cam, n1)

        def dyn(u):
            k = c6_rise(u, t_third - 0.4, 0.8)
            # a dotted ring round the blank third, pulsing once
            P_ = ell(bx, by + 20, 260, 220, 200, 12)
            return c6_dotted([('s', P_[:max(2, int(len(P_) * k))], 2.0, 0.85, 80)], dash=12, gap=10, w=2.4) + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph: c6_cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(87), 'VII'),
        Shot(TM.card_end(87), d8701_question(TM), name='8701 calendar: which day?', seed=871),
        Shot(TM.sent_end(87, 1), d8702_book(TM), name='8702 the book: 24 August 79', seed=872),
        Shot(W_(87, 'and it comes from'), d8703_line(TM), name='8703 NONVM KAL. SEPTEMBRES', seed=873),
        Shot(TM.ps(88) - 0.3, d8801_copies(TM), name='8801 the copies do not agree', seed=881),
        Shot(TM.sent_end(88, 1), d8802_calendar(TM), name='8802 calendar: an autumn ring', seed=882),
        Shot(TM.ps(89) - 0.3, d8901_bowl(TM), name='8901 pomegranates and walnuts', seed=891),
        Shot(W_(89, 'and the braziers'), d8902_cloak(TM), name='8902 the brazier, the heavy cloak', seed=892),
        Shot(W_(89, 'and wine already'), d8903_jars(TM), name='8903 wine sealed: it looks like October', seed=893),
        Shot(TM.ps(90) - 0.3, d9001_trench(TM), name='9001 2018: the wall under repair', seed=901),
        Shot(W_(90, 'dated the sixteenth'), d9002_charcoal(TM), name='9002 XVI K NOV in charcoal', seed=902),
        Shot(TM.sent_end(90, 1), d9003_oct17(TM), name='9003 calendar: 17 October', seed=903),
        Shot(TM.ps(91) - 0.3, d9101_test(TM), name='9101 the park test: still legible', seed=911),
        Shot(TM.sent_end(91, 1), d9102_twoyears(TM), name='9102 calendar: 79, or 78?', seed=912),
        Shot(TM.ps(92) - 0.3, d9201_open(TM), name='9201 the balance: open', seed=921),
        Shot(TM.sent_end(92, 1), d9202_hour_month(TM), name='9202 the hour yes, the month not yet', seed=922),
        Shot(TM.ps(93) - 0.3, d9301_rome(TM), name='9301 Titus in Rome', seed=931),
        Shot(W_(93, 'and used the estates'), d9302_relief(TM), name='9302 map: the relief', seed=932),
        Shot(W_(93, 'the towns themselves'), d9303_buried(TM), name='9303 never rebuilt', seed=933),
        Shot(TM.ps(94) - 0.3, d9401_fields(TM), name='9401 fields on new soil', seed=941),
        Shot(TM.sent_end(94, 1), d9402_shaft(TM), name='9402 digging: 1738 and 1748', seed=942),
        Shot(W_(94, 'and it is not finished'), d9403_third(TM), name='9403 a third still under the ash', seed=943),
    ]

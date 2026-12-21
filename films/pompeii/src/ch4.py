"""Lost Worlds film 1 (Pompeii): CHAPTER IV "The Night of Stones" (evening to about 1 am), voice parts p51-p60.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds. Light: lamp night in umber.
Helpers come from ch3 (c3_*).

Shots (script 5e 139-168):
  HOUR IV   cards.hour_shot at TM.card_start(51) (with the umber wash: the chapter is night)
  5101 p51  the street by lamplight, buried to the doorways' upper halves; a walker with a lamp on the surface (139)
  5102 p51  ('and it has changed') the gauge: the white layer ends at a ruled line, the grey layer climbs above it;
            white pumice / grey pumice / more than 1 m (140)
  5103 p51  ('the mountain is now') the section: the jet driven up from the deep chamber in a darker wash; GROUND (141)
  5104 p51  ('and the column') the scale bar: the column climbs past the 30 km tick: over 30 km (141)
  5201 p52  a balance over the buried roof: a block of pumice against weights added one by one; 'a metre of pumice:
            hundreds of kilos on every square metre' (142)
  5202 p52  ('and all over Pompeii') the beam from below: the crack opens, dust pours, a sudden short drop (143)
  5203 p52  ('roofs and upper floors') the house in section: the front roof comes down in a rush of strokes, the lamp
            goes out; no figures (144)
  5301 p53  the room after: pumice, beams and tiles; one empty dotted outline far off on the surface; GROUND (145)
  5302 p53  ('about four in ten') the count card: four of ten outlines shaded pumice-grey (146)
  5303 p53  ('Inside felt safe') the threshold: the figure steps back inside, the door closes; inside was the mistake
            (147)
  5401 p54  a street door from inside, pumice heaped against it; a hand pushes; it does not move (148)
  5402 p54  ('so people climb') a shutter on the upper floor: someone climbs out and drops to the pumice (149)
  5403 p54  ('and walk on') walkers with lamps on the new surface; the old pavement dotted below; a metre or more
            above the street (150)
  5501 p55  the old on a bed, someone holding a hand (151)
  5502 p55  ('people guarding') the shopkeeper on his strongbox behind the bars, a lamp at his feet (152)
  5503 p55  ('very likely') a back room: one stands at the outer door, listening (153)
  5504 p55  ('and people who') a family with bundles sits and waits (154)
  5601 p56  the strip full: the marker crosses midnight; the SEEN lane's drawing turns from the terrace to the villa
            (155)
  5602 p56  ('The courtyard') the drift climbs toward the sill of his door; a servant knocks (156)
  5603 p56  ('and the house itself') the colonnade sways; the lamp swings (157)
  5701 p57  the hall: one points up at the roof, one out at the sky; the heavy figure between (158)
  5702 p57  ('They choose the sky') out of the door into the falling stones, pillows on heads, torches (160)
  5703 p57  ('having pillows') the quoted line, the hands tying a pillow on (159)
  5801 p58  the bay at night: two lamps light at once, at Stabiae and at Pompeii (161)
  5802 p58  ('and nobody') at the gate one pulls, one hangs back (162)
  5803 p58  ('The danger') the column behind a curtain of falling stones (163)
  5901 p59  the section: the blast holds the tower up, thick arrows; GROUND (164)
  5902 p59  ('A little after midnight') the arrows thin; the tower's edges lose their line and sag (165)
  5903 p59  ('and part of') one flank of the column drops and runs down the outside (166)
  6001 p60  the slope: the fallen cloud keeps coming, low, toward the camera; the camera backs away (167)
  6002 p60  ('It is now') the map at night: a grey tongue runs west, toward HERCULANEUM; about 1 am (168)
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
from pal import ASH, PUMICE_W, PUMICE_G, DARK, OCHRE, WOOD, LINEN, SURGE, STONE, PLASTER, TERRA
from ch3 import (c3_inside, c3_clip_panel, c3_keys, c3_static, c3_shift, c3_rot, c3_alpha, c3_layer, c3_hud, c3_hud_dyn, c3_cat, c3_Fig,
                 c3_Column, c3_strip, c3_seal, c3_caption, c3_note, c3_wash_all, c3_deposit, _cut)

VILLA = ('villa', 'doorstep')


def _strip(h, m, lanes=('terrace', 'doorstep')):
    return c3_strip(h, m, night=True, lanes=lanes)


def _flicker(glows, k=1.0, L=9):
    def f(u):
        out = []
        for j, (x, y, r) in enumerate(glows):
            fl = 0.8 + 0.2 * math.sin(u * (5.0 + j) + j * 1.7) * math.sin(u * 2.3 + j)
            out.append(('w', ellpoly(x, y, r * 0.8, r * 0.8, 20), ink2.GLOW, 0.22 * fl * k, L))
        return out
    return f


# =================================================================== p51: the town again; grey pumice
def d5101_street(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=31, tod='lamp', ash=1.1)
        ground = A['ground']
        t_m = S.t(TM.w(51, 'more than a metre'))
        lamps = _flicker(A.get('glows', []))
        walker = c3_Fig('townsman', 'side', s=0.55, f=1, mode='sil', L=60, held='lamp')

        def man(u):
            x = 420 + 55 * u
            y = ground(x)
            out = walker.items(x, y, pose='walk', phase=u * 0.9)
            fp = walker.anchor('flame', x, y, pose='walk', phase=u * 0.9)
            return out + fx.lamp_items(u, fp[0], fp[1], r=80, k=0.9)

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.6, weight='grey', size=0.7, ground=ground,
                                   seed=51, L=70, speed=470)
        lab = c3_note('more than a metre', t_m + 0.2, 1500, 985, size=52)
        strip = _strip(22.0, 1.05)
        S.cam = c3_keys([(0.0, (1.2, 640, 600)), (S.dur, (1.45, 900, 640))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: lamps(u) + man(u) + fall(u) + hud(u)
        S.night = A['night']
    return draw


def d5102_gauge(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'ext', pre=True, seed=61, tod='lamp', ash=0.0)
        gy, ppm = A['gy'], A['ppm']
        gx = A['gauge']['ticks'][0][1][0]
        t_grey = S.t(TM.w(51, 'to grey'))
        white = c3_deposit(-40, 1960, gy, ppm, L=24, seed=7)
        grey = c3_deposit(-40, 1960, gy, ppm, L=25, seed=8, col=PUMICE_G, base=1.05)
        line_y = gy - 1.05 * ppm
        sk.on(20)
        sk.at(-5)
        sk.glow(ellpoly(gx + 200, line_y, 300, 220, 30), a=0.45, dur=0.1)

        def mg(u):
            return 1.05 + 0.17 * ss((u - 0.2) / max(1.5, S.dur - 0.8))

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.4, weight='grey', size=1.0,
                                   ground=lambda x: gy - mg(u) * ppm, seed=52, L=40, speed=470)

        def rule(u):
            return [('s', seg((-40, line_y), (1960, line_y)), 2.2, 0.9, 26)]
        la = c3_note('white pumice', 0.4, 1180, 900, size=46)
        lb = c3_note('grey pumice', t_grey, 1180, 600, size=46)
        lc = c3_note('more than 1 m', t_grey + 0.8, 1180, 380, size=50, font='serif')
        S.cam = c3_keys([(0.0, (1.8, gx + 240, line_y + 90)), (S.dur, (1.7, gx + 260, line_y - 60))])
        hud = c3_hud_dyn(c3_cat(la, lb, lc), S.cam)
        S.dyn = lambda u: white(1.05) + grey(mg(u)) + rule(u) + fall(u) + hud(u)
        S.night = A['night'] - 0.1
    return draw


def d5103_chamber(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'chamber', pre=True, seed=23)
        jet = np.asarray(A['jet'], float)
        cx, cy = A['chamber']
        vx, vy = A['vent']
        t_deep = S.t(TM.w(51, 'deeper down'))
        sk.on(10)
        sk.at(-5)
        sk.wash(ellpoly(cx, cy, 180, 34, 30), DARK, 0.5, dur=0.1)

        def jt(u):
            return fx.section_jet(u, jet, k=1.0, dark=1.0, thin=0.0, L=20)

        def deep(u):
            # the jet now drawn from deep in the chamber: a darker core rising from its floor
            a = ss((u - 0.3) / 1.0)
            k = ss((u - 0.2) / 1.6)
            top = cy + 20 - (cy + 20 - vy) * k
            P = np.array([(cx - 16, cy + 24), (cx + 16, cy + 24), (vx + 10, top), (vx - 10, top)])
            return [('w', P, DARK, 0.55 * a, 21)]
        seal = c3_seal('ground', 0.3)
        lab = c3_note('denser rock, from deeper down', t_deep - 0.4, 1300, 160, size=50)
        S.cam = c3_keys([(0.0, (1.35, cx, cy - 120)), (S.dur, (1.2, vx, (vy + cy) / 2 - 80))])
        hud = c3_hud_dyn(c3_cat(seal, lab), S.cam)
        S.dyn = lambda u: jt(u) + deep(u) + hud(u)
        S.night = A['night']
    return draw


def d5104_scale(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'scale', pre=True, seed=24)
        km = A['km']
        vx, vy = A['vent']
        bx = A['bar_x']
        t_hi = S.t(TM.w(51, 'higher than ever'))
        h = lambda u: 24.0 + 7.0 * ss((u - 0.1) / max(1.5, S.dur - 0.6))

        def column(u):
            top = km(h(u))
            ys = np.linspace(vy - 10, top, 30)
            f = (vy - ys) / max(1, vy - top)
            w = 20 + 60 * f ** 0.6
            sway = 8 * np.sin(ys * 0.01 + u)
            L_ = np.stack([vx - w + sway, ys], 1)
            R_ = np.stack([vx + w + sway, ys], 1)
            crown = [(vx - 200, top + 40), (vx - 150, top + 6), (vx + 210, top + 2), (vx + 250, top + 34)]
            P = np.vstack([L_, crown, R_[::-1]])
            return [('w', P, ASH, 0.75, 30), ('w', P, DARK, 0.18, 30.1), ('s', np.vstack([P, P[:1]]), 1.8, 0.8, 30.2)]

        def marker(u):
            y = km(h(u))
            return [('s', seg((bx - 40, y), (bx + 40, y)), 3.0, 0.95, 40)]
        lab = c3_note('over 30 km', t_hi - 0.2, 1560, 180, size=54, font='serif')
        S.cam = c3_keys([(0.0, (1.4, vx + 200, 760)), (S.dur, (1.0, 960, 560))])
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: column(u) + marker(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p52: the weight; roofs give way
def _block(x, y, w, h, L):
    P = cards._rect(x - w / 2, y - h, x + w / 2, y)
    rng = np.random.default_rng(3)
    out = [('f', P, 1.0, L), ('w', P, PUMICE_G, 0.9, L + 0.01), ('s', np.vstack([P, P[:1]]), 2.0, 0.9, L + 0.02)]
    for _ in range(26):
        px, py = rng.uniform(x - w / 2 + 8, x + w / 2 - 8), rng.uniform(y - h + 8, y - 8)
        out.append(('s', ell(px, py, 5, 4, 0, 8), 1.0, 0.55, L + 0.03))
    return out


def d5201_balance(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'roof', pre=True, seed=67, tod='lamp', ash=1.0)
        t_carry = S.t(TM.w(52, 'never built'))
        T_end = S.dur
        PV = np.array([960.0, 250.0])
        HALF = 330.0
        n_w = 7
        t_ws = [0.6 + j * max(0.35, (T_end - 1.6) / n_w) for j in range(n_w)]

        def bal(u):
            nw = sum(1 for t in t_ws if u >= t)
            tilt = -0.2 + 0.024 * nw + 0.01 * math.sin(u * 3) * (nw < n_w)
            d = np.array([math.cos(tilt), math.sin(tilt)])
            Aa, Bb = PV - d * HALF, PV + d * HALF
            out = [('s', seg(PV, (960, 470)), 3.0, 0.95, 50), ('s', seg((900, 470), (1020, 470)), 3.0, 0.95, 50),
                   ('s', seg(Aa, Bb), 3.4, 0.95, 50.1), ('s', ell(PV[0], PV[1], 12, 12, 0, 10), 2.2, 0.9, 50.2)]
            for E, side in ((Aa, 0), (Bb, 1)):
                rim = E + (0, 150)
                for dx in (-80, 0, 80):
                    out.append(('s', seg(E, rim + (dx, 0)), 1.2, 0.85, 50))
                bowl = arc(rim[0], rim[1], 90, 34, 0, 180, 24)
                out += [('f', np.vstack([bowl, [rim + (90, 0)]]), 1.0, 50.3), ('s', bowl, 2.4, 0.95, 50.4),
                        ('s', seg(rim - (90, 0), rim + (90, 0)), 2.0, 0.9, 50.4)]
                if side == 0:
                    out += _block(rim[0], rim[1] - 2, 150, 110, 50.5)
                else:
                    for j in range(nw):
                        yy = rim[1] - 2 - 22 * j
                        P = cards._rect(rim[0] - 50 + 4 * (j % 2), yy - 20, rim[0] + 50 + 4 * (j % 2), yy)
                        out += [('f', P, 1.0, 50.5 + 0.01 * j), ('w', P, (120, 104, 80), 0.85, 50.5 + 0.01 * j),
                                ('s', np.vstack([P, P[:1]]), 1.6, 0.9, 50.51 + 0.01 * j)]
            return out
        sk.on(45)
        sk.at(-5)
        sk.glow(ellpoly(960, 330, 640, 300, 30), a=0.8, dur=0.1)
        cap = c3_note('a metre of pumice: hundreds of kilos', 0.5, 960, 900, size=50,
                      sub='on every square metre of roof')
        strip = _strip(22.4, 1.1)
        S.cam = c3_keys([(0.0, (1.05, 960, 520)), (t_carry, (1.15, 960, 470)), (S.dur, (1.22, 980, 450))])
        hud = c3_hud_dyn(c3_cat(strip, cap), S.cam)
        S.dyn = lambda u: bal(u) + hud(u)
        S.night = A['night']
    return draw


def d5202_beam(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'beam', pre=True, seed=66, tod='lamp', ash=0.0, crack=0.25)
        cx, cy = A['beam']
        T = S.dur
        rng = np.random.default_rng(8)
        pts = [(cx - 380, cy + 2)]
        for j in range(19):
            pts.append((pts[-1][0] + 40, cy + rng.uniform(-11, 11)))
        P = np.array(pts)

        def crack(u):
            k = ss(u / max(0.8, T * 0.7))
            w = 2.0 + 4.0 * k
            Q = P.copy()
            Q[:, 1] += 18 * k * np.sin(np.linspace(0, math.pi, len(P)))
            return [('s', Q, w, 0.95, 40), ('k', np.vstack([Q + (0, -w * 0.6), (Q + (0, w * 0.6))[::-1]]), 0.6 * k, 40)]

        def dust(u):
            k = 0.5 + 1.5 * ss(u / max(0.8, T * 0.7))
            return fx.ash_items(u, (cx - 420, cy + 20, cx + 420, 1100), dens=2.0 * k, drift=0.1, seed=6, L=42, speed=140)
        strip = _strip(22.6, 1.15)
        base = c3_keys([(0.0, (1.3, cx, cy + 40)), (S.dur, (1.5, cx, cy + 30))])
        t_drop = T * 0.72

        def cam(u):
            z, x, y = base(u)
            if u > t_drop:
                d = u - t_drop
                y -= 26 * min(1.0, d / 0.08) * math.exp(-max(0.0, d - 0.08) * 3)
            return (z, x, y)
        S.cam = cam
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: crack(u) + dust(u) + hud(u)
        S.night = A['night']
    return draw


def _section_items(tod, roof_fall, seed=62, ash=1.1):
    out = {}
    def fn(s_):
        out['A'] = sets.set_house(s_, 'section', pre=True, seed=seed, tod=tod, ash=ash, roof_fall=roof_fall)
    its = c3_static(fn, seed=seed)
    return its, out['A']


def d5203_rooffall(TM):
    def draw(S):
        sk = S.sk
        intact, A = _section_items('lamp', 0.0)
        fallen, B = _section_items('night', 1.0)
        t_give = S.t(TM.w(52, 'give way'))
        roof = np.asarray(A['roof'], float)
        lx, ly = A['lamp']
        xa, xf = A['blocks']['front']
        gy = A['gy']
        rng = np.random.default_rng(5)
        streaks = [(rng.uniform(xa, xf), rng.uniform(0, 0.4), rng.uniform(60, 160)) for _ in range(36)]

        def scene(u):
            if u < t_give:
                return intact + fx.lamp_items(u, lx, ly, r=170, k=1.0)
            d = u - t_give
            out = list(fallen)
            # the rush of strokes into the room
            for (x, dl, L_) in streaks:
                f = (d - dl) / 0.5
                if 0 < f < 1.3:
                    y = roof[1][1] + (gy - 60 - roof[1][1]) * min(1.0, f)
                    out.append(('s', seg((x, y - L_), (x + 6, y)), 2.4, 0.85 * (1 - max(0.0, f - 1) / 0.3), 60))
            dk = ss(d / 0.4) * (1 - ss((d - 0.6) / 2.4))
            if dk > 0:
                cxm, cym = (xa + xf) / 2, (roof[1][1] + gy) / 2
                out += [('w', ellpoly(cxm, cym, (xf - xa) * 0.75, (gy - roof[1][1]) * 0.6, 30), (150, 140, 128), 0.45 * dk, 61),
                        ('w', ellpoly(cxm, cym + 30, (xf - xa) * 0.5, (gy - roof[1][1]) * 0.4, 30), (150, 140, 128), 0.3 * dk, 61.01)]
                out += fx.ash_items(u, (xa - 60, roof[1][1] - 40, xf + 60, gy), dens=4.0 * dk, drift=0.4, seed=9, L=62, speed=60)
            # the lamp gutters out
            lk = 1 - ss(d / 0.35)
            if lk > 0:
                out += fx.lamp_items(u, lx, ly, r=170, k=lk)
            return out
        strip = _strip(22.8, 1.15)
        S.cam = fx_shake(c3_keys([(0.0, (1.2, xf - 40, 640)), (t_give, (1.35, (xa + xf) / 2 + 60, 660)),
                                  (S.dur, (1.4, (xa + xf) / 2 + 40, 680))]), t_give, 0.6, 9.0)
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: scene(u) + hud(u)
        S.night = lambda u: A['night'] if u < t_give + 0.2 else B['night'] + 0.08
    return draw


def fx_shake(cam, t0, dur, amp):
    return lambda u: fx.shake(cam(u), u, t0, dur, amp)


# =================================================================== p53: four in ten; inside was the mistake
def d5301_after(TM):
    def draw(S):
        sk = S.sk
        fallen, B = _section_items('night', 1.0)
        sk.items += [it + (-5.0, 0.0) for it in fallen]
        xa, xf = B['blocks']['front']
        gy = B['gy']
        F = cast.figure('townsman', 'lie', view='side')
        sk.on(70)
        sk.at(0.8)
        cast.put(sk, F, (xa + xf) / 2 + 30, gy - 112, s=0.55, f=1, mode='dotted', layer=70, dur=1.0)
        seal = c3_seal('ground', 0.6)
        strip = _strip(23.0, 1.2)
        # a slow push that stops well short of the outline
        S.cam = c3_keys([(0.0, (1.05, 960, 600)), (S.dur, (1.35, (xa + xf) / 2 + 180, 640))])
        hud = c3_hud_dyn(c3_cat(seal, strip), S.cam)
        S.dyn = lambda u: fx.ash_items(u, (-40, -40, 1960, 1100), dens=1.0, drift=0.2, seed=12, L=80, speed=60) + hud(u)
        S.night = B['night'] + 0.08
    return draw


def d5302_count(TM):
    def draw(S):
        sk = S.sk
        t_in = S.t(TM.w(53, 'indoors'))
        cards.count_card(sk, t0=0.0, dur=max(2.0, t_in - 0.4), pale=4, dark=0,
                         caption='about 4 in 10 of those found: in the pumice layer, mostly indoors')
        S.cam = c3_keys([(0.0, (1.07, 940, 556)), (S.dur, (1.02, 965, 544))])   # a slow, steady push-out the whole shot (QC: the clamped camera froze 3 s)
        S.night = 0.45
    return draw


def d5303_inside(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'threshold', pre=True, seed=64, tod='lamp', ash=1.0)
        sx, sy = A['sill']
        bx0, by0, bx1, by1 = A['outside']
        lx, ly = A['lamp']
        t_mis = S.t(TM.w(53, 'inside was the mistake'))
        fig = c3_Fig('townsman', 'back', s=1.0, L=60, mode='sil')
        T = max(1.2, t_mis - 0.8)

        def person(u):
            k = ss(u / T)
            # steps back in, toward us, and turns aside
            return fig.items(sx - 260 * k, sy + 4 + 170 * k, pose='walk' if 0.02 < k < 0.98 else 'stand',
                             phase=u * 0.9, s=1.0 + 0.4 * k)

        def door(u):
            k = ss((u - T + 0.3) / 1.0)
            if k <= 0:
                return []
            w = (bx1 - bx0) / 2 * k
            out = []
            for (a0, a1) in ((bx0, bx0 + w), (bx1 - w, bx1)):
                P = cards._rect(a0, by0, a1, by1)
                out += [('f', P, 1.0, 50), ('w', P, WOOD, 0.85, 50.1), ('s', np.vstack([P, P[:1]]), 2.0, 0.9, 50.2)]
            return out

        def outside(u):
            return fx.pumice_items(u, (bx0, by0, bx1, by1), rate=3.0, weight='mixed', size=0.9, ground=lambda x: by1 - 10,
                                   seed=41, L=8, speed=470)
        lab = c3_note('inside was the mistake', t_mis, 1380, 985, size=56)
        strip = _strip(23.1, 1.2)
        S.cam = c3_keys([(0.0, (1.25, sx, sy - 260)), (S.dur, (1.0, sx - 60, 560))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: outside(u) + door(u) + fx.lamp_items(u, lx, ly, r=210, k=1.0) + person(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p54: doors buried; over the pumice by lamplight
def d5401_door(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'door', pre=True, seed=65, tod='lamp', ash=1.0)
        px, py = A['push']
        lx, ly = A['lamp']
        t_bur = S.t(TM.w(54, 'are buried'))
        hand = c3_static(lambda s_: (s_.on(70), cast.big_hand(s_, 0, 0, s=1.2, pose='open', dressing='plain', ang=-1.4)))

        def h(u):
            k = ss((u - t_bur + 0.6) / 0.6)
            if k <= 0:
                return []
            shove = 6 * abs(math.sin(u * 7)) if u > t_bur + 0.3 else 0
            return c3_alpha(c3_shift(hand, px + 10 + shove, py + 230 + 80 * (1 - k)), k)
        strip = _strip(23.2, 1.2)
        S.cam = c3_keys([(0.0, (1.0, 960, 560)), (t_bur, (1.2, px + 40, py + 60)), (S.dur, (1.45, px + 40, py + 80))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: fx.lamp_items(u, lx, ly, r=220, k=1.0) + h(u) + hud(u)
        S.night = A['night']
    return draw


def d5402_climb(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'upper', pre=True, seed=33, tod='lamp', ash=1.2)
        wx, wy = A['window']
        gr = A['ground'](wx)
        man = c3_Fig('townsman', 'side', s=1.2, f=1, mode='sil', L=60)
        T1 = max(1.0, S.dur * 0.45)

        def m(u):
            if u < T1:
                k = ss(u / T1)
                return man.items(wx + 10, wy + 40 + 120 * k, pose='climb_out')
            k = ss((u - T1) / 0.6)
            y = wy + 160 + (gr - (wy + 160)) * k ** 2
            return man.items(wx + 30 + 20 * k, y, pose='climb_out' if k < 0.9 else 'stand')

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.2, weight='grey', size=1.0, ground=A['ground'],
                                   seed=53, L=72, speed=470)
        strip = _strip(23.3, 1.2)
        S.cam = c3_keys([(0.0, (1.12, wx, wy + 160)), (S.dur, (1.2, wx + 40, gr - 220))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: fx.lamp_items(u, wx - 180, wy + 20, r=140, k=0.7, flame=False) + m(u) + fall(u) + hud(u)
        S.night = A['night']
    return draw


def d5403_surface(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'house', pre=True, seed=34, tod='lamp', ash=1.25, x0=-300, width=2700)
        gy, ppm = A['gy'], A['ppm']
        ground = A['ground']
        t_above = S.t(TM.w(54, 'above the pavement'))
        sk.on(60)
        sk.at(-5)
        # the old pavement under the pumice, dotted, and the stepping stones in dotted section
        sk.on(26)
        sets.dashed(sk, np.array([(-300, gy), (2400, gy)]), dash=16, gap=10, w=3.0, a=0.95, dur=0.1)
        for (x, y) in A.get('stones', []):
            sets.dashed(sk, np.vstack([ell(x, gy - 10, 34, 14, 180, 6)]), dash=8, gap=6, w=2.2, a=0.9, dur=0.05)
        party = [('townsman', 'lamp', 0), ('townswoman', 'bundle', -170), ('child', None, -250), ('townsman', 'lamp', -420)]
        figs = [(c3_Fig(w, 'side', s=0.85, f=1, mode='sil', L=70 + j, held=h), dx, h) for j, (w, h, dx) in enumerate(party)]
        V = 85.0

        def walkers(u):
            out = []
            for (F, dx, h) in figs:
                x = 600 + dx + V * u
                y = ground(x)
                ph = u * 0.9 + dx * 0.01
                out += F.items(x, y, pose='walk', phase=ph)
                if h == 'lamp':
                    fp = F.anchor('flame', x, y, pose='walk', phase=ph)
                    out += fx.lamp_items(u, fp[0], fp[1], r=120, k=0.95, seed=int(-dx))
            return out
        lab = c3_note('a metre or more above the street', t_above - 0.3, 1300, 985, size=50)
        strip = _strip(23.4, 1.25)
        S.cam = lambda u: (1.2, 560 + V * 0.95 * u, 690)
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: walkers(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p55: who is still here
def d5501_bedroom(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'bedroom', pre=True, seed=68, tod='lamp', ash=0.0)
        bx, by = A['bed']
        glows = A.get('glows', [])
        t_old = S.t(TM.w(55, 'the old'))
        t_those = S.t(TM.w(55, 'and those who'))
        old = c3_Fig('old', 'side', s=0.95, f=1, mode='sil', L=60)
        carer = c3_Fig('townswoman', 'side', s=0.95, f=-1, mode='sil', L=61)

        _o = old.items(bx - 40, by + 2, pose='recline')
        _oy = max(float(np.asarray(it[1], float)[:, 1].max()) for it in _o if it[0] != 't')
        old_items = c3_shift(_o, dx=-190, dy=by + 44 - _oy)   # resting on the mattress, head at the pillow

        def people(u):
            return old_items + carer.items(bx + 360, by + 140, pose='seated')
        la = c3_note('the old, the sick', t_old, 560, 985, size=50)
        lb = c3_note('and those who stayed with them', t_those, 1340, 985, size=50)
        strip = _strip(23.5, 1.25)
        S.cam = c3_keys([(0.0, (1.15, bx + 40, 640)), (S.dur, (1.4, bx + 120, 680))])
        hud = c3_hud_dyn(c3_cat(strip, la, lb), S.cam)
        S.dyn = lambda u: sum((fx.lamp_items(u, x, y, r=r, k=1.0, flame=False, seed=j) for j, (x, y, r) in enumerate(glows)), []) + \
            people(u) + hud(u)
        S.night = A['night']
    return draw


def d5502_shop(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'shop', pre=True, seed=35, tod='lamp', ash=0.35)
        un = A['units'][1]
        kx, ky = un['keeper']
        bx_, by_ = un['strongbox']
        gy = A['gy']
        t_g = S.t(TM.w(55, 'guarding'))
        keeper = c3_Fig('townsman', 'side', s=1.0, f=1, mode='sil', L=60)
        sk.on(80)
        sk.at(-5)
        # the barred front of the shop (bars in front of him)
        for j in range(9):
            x = 980 + j * 34
            P = cards._rect(x - 4, 560, x + 4, gy)
            sk.occ(P, dur=0.02)
            sk.wash(P, (70, 58, 46), 0.95, dur=0.02)
        for y in (580, 840):
            sk.add(seg((970, y), (1270, y)), w=4.0, a=0.95, dur=0.02)
        lab = c3_note('guarding', t_g, 960, 985, size=54)
        strip = _strip(23.6, 1.25)
        S.cam = c3_keys([(0.0, (1.7, 1120, 700)), (S.dur, (1.6, bx_ - 60, 720))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: keeper.items(bx_ - 20, by_ - 40, pose='seated', L=55) + \
            fx.lamp_items(u, bx_ + 70, gy - 16, r=130, k=1.0, seed=2) + hud(u)
        S.night = A['night']
    return draw


def d5503_service(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'service', pre=True, seed=69, tod='lamp', ash=0.0)
        dx_, dy_ = A['door']
        lx, ly = A['listen']
        glows = A.get('glows', [])
        t_told = S.t(TM.w(55, 'told to stay'))
        group = [c3_Fig(w, 'side', s=0.95, f=1, mode='sil', L=60 + j) for j, w in enumerate(('servant', 'townswoman', 'servant'))]
        lis = c3_Fig('servant', 'side', s=0.98, f=1, mode='sil', L=64)

        def people(u):
            out = []
            for j, F in enumerate(group):
                out += F.items(520 + j * 110, 920 + 4 * j, pose='sit_ground' if j != 1 else 'seated')
            out += lis.items(lx, ly, pose='listen')
            return out
        lab = c3_note('told to stay', t_told, 960, 960, size=54, sub='very likely: an inference')
        strip = _strip(23.7, 1.25)
        S.cam = c3_keys([(0.0, (1.3, 760, 700)), (S.dur, (1.35, lx - 40, 690))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: sum((fx.lamp_items(u, x, y, r=r, k=1.0, flame=False, seed=j) for j, (x, y, r) in enumerate(glows)), []) + \
            people(u) + hud(u)
        S.night = A['night']
    return draw


def d5504_waiting(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'atrium', pre=True, seed=63, tod='lamp', ash=0.6)
        (fx1, fy1), (fx2, fy2) = A['family']
        lx, ly = A['lamp']
        ox, oy = A['opening']
        t_wr = S.t(TM.w(55, 'judged wrong'))
        fam = [c3_Fig('townsman', 'side', s=1.0, f=1, mode='sil', L=60, held='bundle'),
               c3_Fig('townswoman', 'side', s=1.0, f=1, mode='sil', L=60.5),
               c3_Fig('child', 'side', s=1.0, f=-1, mode='sil', L=61)]

        def people(u):
            return (fam[0].items(fx1 + 40, fy1, pose='sit_ground') + fam[1].items(fx1 + 200, fy1, pose='seated') +
                    fam[2].items(fx1 + 300, fy1, pose='sit_ground'))

        def stones(u):
            return fx.pumice_items(u, (ox - 230, -40, ox + 230, 900), rate=1.0, weight='grey', size=0.9,
                                   ground=lambda x: 900, seed=39, L=20, speed=470)
        lab = c3_note('judged wrong', t_wr, 1500, 985, size=54)
        strip = _strip(23.8, 1.3)
        S.cam = c3_keys([(0.0, (1.45, fx1 + 180, fy1 - 160)), (S.dur, (1.05, 900, 600))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: fx.lamp_items(u, lx, ly, r=190, k=1.0) + stones(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p56: at Stabiae: the drift, the sway
def d5601_midnight(TM):
    def draw(S):
        sk = S.sk
        a_terr = c3_static(lambda s_: (cards.clock_strip(s_, 'full', t0=-1.0, dur=0.5, hour=13.0, upto=13.0, deposit=0.85),
                                       s_.items.__delitem__(slice(-3, None))), seed=5)
        stv = {}

        def fv(s_):
            stv['st'] = cards.clock_strip(s_, 'full', t0=-1.0, dur=0.5, hour=13.0, upto=13.0, deposit=0.85, lanes=VILLA)
            del s_.items[-3:]
        a_villa = c3_static(fv, seed=5)
        st = stv['st']
        X = st['x']
        (ya0, ya1), (yb0, yb1) = st['lanes']
        mk, ink = st['dyn']['marker'], st['dyn']['ink']
        t_st = S.t(TM.w(56, 'At Stabiae'))
        h = lambda u: 23.7 + 0.7 * ss((u - 0.2) / max(1.0, S.dur - 0.6))

        def strip(u):
            hh = h(u)
            base = a_terr if hh < 24.0 else a_villa
            out = list(base) + ink(hh) + mk(u, hh)
            return out
        ts = [k * 0.05 for k in range(400)]
        t_sw = next((t for t in ts if h(t) >= 24.0), S.dur)
        ix, iy = st['rect'][0] + 360 * 0.14, (ya0 + ya1) / 2

        def pulse(u):
            d = u - t_sw
            if d < 0 or d > 1.2:
                return []
            r = 40 + 70 * d
            return [('s', ell(ix, iy, r, r * 0.7, 0, 12), 2.4, 0.9 * (1 - d / 1.2), 95)]
        sk.on(80)
        sk.at(max(0.4, t_st))
        lx_ = X(18.5)
        cards._text(sk, 'SEEN, at Stabiae, after midnight', lx_, ya0 - 150, size=52, font='serif_i')
        _r = st['rect']
        _cy = (ya0 - 190 + yb1 + 90) / 2          # the title, both lanes and the hour labels, centred
        S.cam = cards.safe_cam(c3_keys([(0.0, (1.02, 950, _cy)), (S.dur, (1.12, 930, _cy + 10))]),
                               [cards.text_box_world('SEEN, at Stabiae, after midnight', lx_, ya0 - 150, 52, 'serif_i', pad=10),
                                (_r[0] - 20, ya0 - 120, _r[2] + 20, yb1 + 70)])
        S.dyn = lambda u: strip(u) + pulse(u)
    return draw


def d5602_courtyard(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'courtyard', pre=True, seed=95, tod='lamp', ash=0.15)
        dx_, dy_ = A['door']
        sx, sy = A['servants']
        ppm = A['ppm']
        t_wake = S.t(TM.w(56, 'they wake him'))
        dep = c3_deposit(-40, 1960, dy_, ppm, L=40, seed=11, col=PUMICE_G)

        def m(u):
            return 0.2 + 0.5 * ss(u / max(1.0, S.dur))
        sv = c3_Fig('servant', 'side', s=1.0, f=1, mode='sil', L=60, held='lamp')

        def knock(u):
            y = dy_ - m(u) * ppm
            # one held knocking pose all shot (QC: switching poses every 0.45 s popped); the knock is a small rock
            # toward the door, stronger once they wake him
            k = 1.0 if u > t_wake - 1.2 else 0.35
            x = dx_ - 210 + 7 * k * max(0.0, math.sin(u * 2 * math.pi / 0.9))
            out = sv.items(x, y, pose='knock')
            fp = sv.anchor('flame', x, y, pose='knock')
            return out + fx.lamp_items(u, fp[0], fp[1], r=150, k=1.0)

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.8, weight='mixed', size=0.9,
                                   ground=lambda x: dy_ - m(u) * ppm, seed=56, L=72, speed=470)
        strip = _strip(24.35, 1.3, lanes=VILLA)
        S.cam = c3_keys([(0.0, (1.35, dx_ - 180, dy_ - 300)), (S.dur, (1.4, dx_ - 80, dy_ - 140))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: dep(m(u)) + knock(u) + fall(u) + hud(u)
        S.night = A['night']
    return draw


def d5603_sway(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'colonnade', pre=True, seed=96, tod='lamp', ash=0.3)
        px, py = A['lamp_hang']

        def dust(u):
            return fx.ash_items(u, (-40, 160, 1960, 1100), dens=1.2, drift=0.3, seed=14, L=70, speed=80)
        strip = _strip(24.4, 1.3, lanes=VILLA)

        def cam(u):
            k = ss(u / 0.8)
            return (1.12, 960 + 34 * k * math.sin(u * 2 * math.pi / 2.4), 560 + 6 * k * math.sin(u * 4 * math.pi / 2.4))
        S.cam = cam
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: fx.swing_items(u, (px, py), 300, amp=0.28, period=2.4, lit=True) + dust(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p57: the roof or the sky; pillows
def d5701_argue(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'hall', pre=True, seed=97, tod='lamp', ash=0.0)
        G = A['group']
        px, py = A['lamp_hang']
        t_roof = S.t(TM.w(57, 'a roof that might fall'))
        t_sky = S.t(TM.w(57, 'under a sky'))
        a = c3_Fig('pomponianus', 'side', s=1.05, f=1, mode='sil', L=60)
        b = c3_Fig('servant', 'side', s=1.0, f=-1, mode='sil', L=60)
        c = c3_Fig('townswoman', 'side', s=1.0, f=1, mode='sil', L=60)
        ad = c3_Fig('admiral', 'back', s=1.3, L=62)

        def people(u):
            out = a.items(G[0][0], G[0][1], pose='look_up' if u > t_roof - 0.3 else 'gesture')
            out += c.items(G[1][0] - 40, G[1][1], pose='stand_still')
            out += ad.items(G[2][0] - 40, G[2][1] + 40, pose='stand')
            out += b.items(G[3][0] + 120, G[3][1], pose='point' if u > t_sky - 0.3 else 'gesture')
            return out
        la = c3_note('a roof that might fall', t_roof + 0.2, 520, 260, size=48)
        lb = c3_note('a sky raining rock', t_sky + 0.3, 1420, 260, size=48)
        S.cam = c3_keys([(0.0, (1.25, G[0][0] + 160, 680)), (t_sky, (1.25, G[3][0] - 60, 680)), (S.dur, (1.15, 960, 640))])
        hud = c3_hud_dyn(c3_cat(la, lb), S.cam)
        S.dyn = lambda u: fx.swing_items(u, (px, py), 220, amp=0.06, period=2.4, lit=True) + people(u) + hud(u)
        S.night = A['night']
    return draw


def d5702_out(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'door', pre=True, seed=98, tod='lamp', ash=0.0)
        bx0, by0, bx1, by1 = A['outside']
        dx_, dy_ = A['door']
        files = [('servant', 'torch', 0.0), ('admiral', None, 0.5), ('pomponianus', None, 1.0), ('townswoman', 'torch', 1.5)]
        figs = [(c3_Fig(w, 'back', s=1.25 if w == 'admiral' else 1.1, L=60 + j, mode='wash' if w == 'admiral' else 'sil',
                        held=h, pillow=True), t0, h) for j, (w, h, t0) in enumerate(files)]
        T = 2.2

        def walk(u):
            out = []
            for (F, t0, h) in figs:
                k = (u - t0) / T
                if k <= 0 or k >= 1:
                    continue
                x = dx_ + 40 * math.sin(t0 * 3)
                y = 1080 - (1080 - dy_ + 140) * k
                s = (1.0 - 0.55 * k)
                out += F.items(x, y, pose='walk', phase=u * 0.9, s=F.s * s, a=1 - ss((k - 0.85) / 0.15))
                if h == 'torch':
                    fp = F.anchor('flame', x, y, pose='walk', phase=u * 0.9, s=F.s * s)
                    out += fx.torch_items(u, fp[0], fp[1], s=s)
            return out

        def outside(u):
            return fx.stone_curtain(u, (bx0, by0, bx1, by1), seed=4, L=8)
        seal = c3_seal('seen', 0.6)
        S.cam = c3_keys([(0.0, (1.15, dx_, 640)), (S.dur, (1.4, dx_, dy_ - 250))])
        hud = c3_hud_dyn(seal, S.cam)
        S.dyn = lambda u: outside(u) + walk(u) + hud(u)
        S.night = A['night']
    return draw


def _pillow(sk, x, y, s=1.0):
    P = smooth((x - 130 * s, y), (x - 120 * s, y - 70 * s), (x, y - 84 * s), (x + 120 * s, y - 70 * s), (x + 130 * s, y),
               (x + 120 * s, y + 60 * s), (x, y + 74 * s), (x - 120 * s, y + 60 * s), (x - 130 * s, y))
    sk.occ(P)
    sk.add(P, w=2.4, wob=0.4)
    sk.wash(P, LINEN, 0.9)
    for j in range(3):
        sk.add(smooth((x - 80 * s + j * 60 * s, y - 50 * s), (x - 70 * s + j * 60 * s, y), (x - 84 * s + j * 60 * s, y + 46 * s)),
               w=1.0, a=0.5, wob=0.3)
    # the linen strip round it and down to the knot
    band = np.array([(x - 140 * s, y - 6 * s), (x + 140 * s, y + 6 * s), (x + 140 * s, y + 30 * s), (x - 140 * s, y + 18 * s)])
    sk.occ(band)
    sk.wash(band, (226, 214, 190), 0.95)
    sk.add(np.vstack([band, band[:1]]), w=1.6, a=0.85)


def d5703_quote(TM):
    def draw(S):
        sk = S.sk
        rect = cards.CARD_RECT
        cards.lw_frame(sk, rect, t0=-0.6, dur=0.6)
        lines, ref = cards.QUOTES_LW['Q3']
        t_tied = S.t(TM.w(57, 'tied upon'))
        t_nap = S.t(TM.w(57, 'with napkins'))
        t_end = S.t(TM.pe(57))
        X = 1385
        sz = min(cards.fit_size(l, 66, 790, 'serif_i') for l in lines)
        sk.on(40)
        sk.at(0.1)
        cards._text(sk, lines[0], X, 470, size=sz, font='serif_i', dur=max(0.8, t_nap - 0.4))
        sk.at(max(0.6, t_nap - 0.1))
        cards._text(sk, lines[1], X, 470 + sz * 1.3, size=sz, font='serif_i', dur=0.8)
        sk.at(max(1.0, t_nap + 0.5))
        cards._text(sk, ref, rect[2] - 150, 840, size=cards.REF_SIZE - 4, font='serif_i', anchor='rm')
        cards.accent_rule(sk, rect[2] - 210, 880, w=110, dur=0.3)
        PX = 540
        # the picture: a pillow with a linen strip, two hands pulling the knot
        sk.on(30)
        sk.at(-0.4)
        _pillow(sk, PX, 540, s=1.0)
        hl = c3_static(lambda s_: (s_.on(36), cast.big_hand(s_, 0, 0, s=0.8, pose='tie', dressing='plain', ang=0.5)))
        hr = c3_static(lambda s_: (s_.on(36), cast.big_hand(s_, 0, 0, s=0.8, pose='tie', dressing='plain', ang=-0.5, f=-1)))

        def hands(u):
            pull = 16 * abs(math.sin(u * 3.0)) * (1 - ss((u - t_tied - 1.5) / 0.6))
            out = c3_shift(hl, PX - 152 - 68 - pull, 575)
            out += c3_shift(hr, PX + 152 + 68 + pull, 575)
            ky = 610
            knot = [('s', smooth((PX - 152 - pull, 568), (PX - 52, 598), (PX, ky)), 2.4, 0.9, 35),
                    ('s', smooth((PX + 152 + pull, 568), (PX + 52, 598), (PX, ky)), 2.4, 0.9, 35),
                    ('s', ell(PX, ky, 12, 9, 0, 8), 2.2, 0.9, 35),
                    ('s', smooth((PX, ky + 6), (PX - 18, ky + 40), (PX - 30, ky + 70)), 2.0, 0.85, 35),
                    ('s', smooth((PX, ky + 6), (PX + 20, ky + 42), (PX + 35, ky + 72)), 2.0, 0.85, 35)]
            return knot + out
        S.cam = cards.card_cam(S.dur, z1=1.04)
        S.dyn = hands
    return draw


# =================================================================== p58: the same choice; the stones hide it
def d5801_two_lamps(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-2.0, dur=1.4, night=True, seed=3)
        pts = m['pts']
        sx, sy = pts['stabiae']
        px, py = pts['pompeii']
        t_hr = S.t(TM.w(58, 'at the same hour'))

        def lamps(u):
            k = ss((u - t_hr + 0.2) / 0.5)
            if k <= 0:
                return []
            out = []
            for (x, y) in ((sx, sy), (px, py)):
                fl = 0.85 + 0.15 * math.sin(u * 6 + x)
                out += [('w', ellpoly(x, y, 70 * k, 70 * k, 24), ink2.GLOW, 0.8 * fl, 70),
                        ('w', ellpoly(x, y, 9, 9, 12), OCHRE, 0.95 * k, 71)]
            return out
        lab = c3_note('the same choice, the same hour', t_hr + 0.3, 960, 985, size=52)
        S.cam = c3_inside(c3_keys([(0.0, (1.5, sx, sy - 10)), (t_hr + 0.4, (1.55, (sx + px) / 2, (sy + py) / 2)),
                                   (S.dur, (1.6, px - 20, py + 10))]),
                          (m['panel'][0] - 8, m['panel'][1] - 40, m['panel'][2] + 8, m['panel'][3] + 8))
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: lamps(u) + hud(u)
        S.night = 0.35
    return draw


def d5802_gate(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'gate', pre=True, seed=73, tod='lamp', ash=1.2)
        ax, ay = A['arch']
        ground = A['ground']
        t_fact = S.t(TM.w(58, 'the fact'))
        pull = c3_Fig('townsman', 'side', s=1.05, f=1, mode='sil', L=60, held='lamp')
        hang = c3_Fig('townswoman', 'side', s=1.0, f=-1, mode='sil', L=60.5)
        kid = c3_Fig('child', 'side', s=1.0, f=-1, mode='sil', L=61)

        def people(u):
            x0 = ax - 280
            out = pull.items(x0 + 120 + 8 * math.sin(u * 2), ground(x0 + 120), pose='lead')
            out += hang.items(x0 - 60, ground(x0 - 60), pose='stand_still')
            out += kid.items(x0 - 140, ground(x0 - 140), pose='stand_still')
            fp = pull.anchor('flame', x0 + 120, ground(x0 + 120), pose='lead')
            return out + fx.lamp_items(u, fp[0], fp[1], r=150, k=1.0)

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.5, weight='grey', size=0.9, ground=ground,
                                   seed=58, L=72, speed=470)
        strip = _strip(24.6, 1.35)
        S.cam = c3_keys([(0.0, (1.15, ax - 200, 640)), (S.dur, (1.4, ax - 260, 700))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: people(u) + fall(u) + hud(u)
        S.night = A['night']
    return draw


def d5803_curtain(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='night')
        summit = A['summit']
        t_hid = S.t(TM.w(58, 'hiding it'))
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=1.0, h=760, scale=0.9, wind=1, spread=1.0, seed=3, fallout=0.9,
                        night=1.0, dark=0.75)

        def near(u):
            r = 3.0 - 1.8 * ss((u - 0.5) / max(1.5, S.dur - 1.0))
            return (fx.pumice_items(u, (-40, -40, 1960, 1100), rate=r, weight='mixed', size=2.2, seed=61, L=80, speed=900) +
                    fx.ash_items(u, (-40, -40, 1960, 1100), dens=2.4 * r / 3, seed=62, L=81))
        lab = c3_note('the stones have been hiding it', t_hid - 0.4, 960, 985, size=50)
        S.cam = c3_keys([(0.0, (1.5, summit[0] + 80, summit[1] - 160)), (S.dur, (1.1, summit[0] + 220, 460))])
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: col.items(u) + near(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p59: the column falters
def d5901_holds(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'chamber', pre=True, seed=23)
        jet = np.asarray(A['jet'], float)
        vx, vy = A['vent']
        cx, cy = A['chamber']
        t_hold = S.t(TM.w(59, 'hold it up'))

        def arrows(u):
            out = fx.section_jet(u, jet, k=1.0, dark=0.6, thin=0.0, L=20)
            # thick arrows above the vent, pushing up the tower
            for j in range(3):
                f = (u * 0.5 + j / 3) % 1.0
                y = vy - 40 - 320 * f
                for dx in (-70, 70):
                    x = vx + dx
                    out.append(('s', seg((x, y + 60), (x, y)), 5.0, 0.9 * math.sin(math.pi * f), 22))
                    out.append(('s', poly((x - 18, y + 22), (x, y), (x + 18, y + 22)), 5.0, 0.9 * math.sin(math.pi * f), 22))
            return out + _tower(u, vx, vy, 0.0)
        seal = c3_seal('ground', 0.5)
        lab = c3_note('the blast holds it up', t_hold, 480, 985, size=50)
        S.cam = c3_keys([(0.0, (1.3, cx, cy - 160)), (S.dur, (1.35, vx, vy - 60))])
        hud = c3_hud_dyn(c3_cat(seal, lab), S.cam)
        S.dyn = lambda u: arrows(u) + hud(u)
        S.night = A['night']
    return draw


def _tower(u, vx, vy, f, L=19):
    """the column above the vent as a plain section shape; f 0..1: it falters (the edges bulge out and sag)"""
    ys = np.linspace(vy - 10, -80, 30)
    q = (vy - ys) / (vy + 80)
    w = 30 + 120 * q ** 0.8
    bulge = f * 140 * np.sin(np.pi * np.clip(q * 1.3, 0, 1)) ** 2
    sag = f * 60 * q ** 2
    L_ = np.stack([vx - w - bulge + 4 * np.sin(ys * 0.02 + u), ys + sag], 1)
    R_ = np.stack([vx + w + bulge * 1.2 + 4 * np.sin(ys * 0.02 + u + 1), ys + sag * 1.3], 1)
    P = np.vstack([L_, R_[::-1]])
    out = [('w', P, ASH, 0.55, L)]
    a = 0.85 * (1 - 0.6 * f)
    out += [('s', L_, 1.8, a, L + 0.1), ('s', R_, 1.8, a, L + 0.1)]
    return out


def d5902_falters(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'chamber', pre=True, seed=23)
        jet = np.asarray(A['jet'], float)
        vx, vy = A['vent']
        t_fal = S.t(TM.w(59, 'it falters'))
        f = lambda u: ss((u - t_fal + 0.8) / 2.0)

        def items(u):
            out = fx.section_jet(u, jet, k=1.0, dark=0.6, thin=0.9 * f(u), L=20)
            ff = f(u)
            for j in range(2):
                fr = (u * 0.35 + j / 2) % 1.0
                y = vy - 40 - 200 * fr * (1 - 0.6 * ff)
                for dx in (-70, 70):
                    x = vx + dx
                    a = 0.9 * math.sin(math.pi * fr) * (1 - 0.7 * ff)
                    w = 5.0 - 3.0 * ff
                    out.append(('s', seg((x, y + 50), (x, y)), w, a, 22))
                    out.append(('s', poly((x - 14, y + 18), (x, y), (x + 14, y + 18)), w, a, 22))
            return out + _tower(u, vx, vy, ff)
        lab = c3_note('a little after midnight', 0.4, 1440, 985, size=52)
        S.cam = c3_keys([(0.0, (1.35, vx, vy - 60)), (S.dur, (1.3, vx, vy - 20))])
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: items(u) + hud(u)
        S.night = A['night']
    return draw


def d5903_collapse(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='night')
        summit = A['summit']
        t_fall = S.t(TM.w(59, 'fall back'))
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=1.0, h=760, scale=0.9, wind=1, spread=1.0, seed=3, fallout=0.9,
                        night=1.0, dark=0.8,
                        kw_fun=lambda u: dict(collapse=round(0.55 * ss((u - 0.3) / max(1.5, S.dur - 0.5)), 2),
                                              sag=round(0.4 * ss(u / 1.5), 2)))
        S.cam = c3_keys([(0.0, (1.3, summit[0] + 60, summit[1] - 300)), (t_fall, (1.25, summit[0] + 40, summit[1] - 150)),
                         (S.dur, (1.2, summit[0], summit[1] - 60))])
        S.dyn = col.items
        S.night = A['night']
    return draw


# =================================================================== p60: it does not land and stop
def d6001_surge(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'slope', pre=True, seed=25, tod='night')
        gully = np.asarray(A['gully'], float)
        T = max(1.5, S.dur)
        k = lambda u: 0.15 + 0.85 * ss(u / T)

        def surge(u):
            return fx.surge_items(u, gully, k(u), h=300, seed=5, L=50, dark=0.7, persp=1.0, spread=0.6)
        # the camera backs away in front of it
        S.cam = c3_keys([(0.0, (1.45, 620, 520)), (S.dur, (1.0, 960, 560))])
        S.dyn = surge
        S.night = A['night']
    return draw


def d6002_tongue(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-2.0, dur=1.4, night=True, seed=3)
        pts = m['pts']
        hx, hy = pts['herculaneum']
        vx, vy = pts['vesuvius']
        t_one = S.t(TM.w(60, 'one in the morning'))
        t_not = S.t(TM.w(60, 'not Pompeii'))

        def items(u):
            out = list(fan_c)
            kk = ss((u - 0.3) / max(1.5, t_not - 0.3))
            out += cards.map_tongue(m, k=kk, to='herculaneum', width=70, L=61)
            return out
        fan_c = c3_clip_panel(cards.map_fan(m, k=1.0, bearing=125, spread=34, length=520, L=45, dark=0.5), m['panel'])
        ring = cards.map_ring(sk, m, 'herculaneum', t0=t_not, r=30)
        la = c3_note('about 1 am', t_one, 380, 985, size=52)
        lb = c3_note('toward HERCULANEUM', t_not - 0.4, 980, 985, size=52)
        S.cam = c3_inside(c3_keys([(0.0, (1.45, vx, vy + 30)), (S.dur, (1.75, (vx + hx) / 2 - 20, (vy + hy) / 2 + 140))]),
                          (m['panel'][0] - 8, m['panel'][1] - 40, m['panel'][2] + 8, m['panel'][3] + 8))
        hud = c3_hud_dyn(c3_cat(la, lb), S.cam)
        S.dyn = lambda u: items(u) + ring['pulse'](u, t_not) + hud(u)
        S.night = 0.35
    return draw


# =================================================================== the chapter
def shots(TM):
    W_ = lambda k, ph: _cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(51), 'IV', night=0.45),
        Shot(TM.card_end(51), d5101_street(TM), name='5101 back into the town by lamplight', seed=511),
        Shot(W_(51, 'and it has changed'), d5102_gauge(TM), name='5102 white to grey, more than 1 m', seed=512),
        Shot(W_(51, 'the mountain is now'), d5103_chamber(TM), name='5103 denser rock from deeper down', seed=513),
        Shot(W_(51, 'and the column'), d5104_scale(TM), name='5104 the column higher than ever', seed=514),
        Shot(TM.ps(52) - 0.3, d5201_balance(TM), name='5201 what a metre of stone weighs', seed=521),
        Shot(W_(52, 'and all over Pompeii'), d5202_beam(TM), name='5202 the beam cracks', seed=522),
        Shot(W_(52, 'roofs and upper floors'), d5203_rooffall(TM), name='5203 roofs give way', seed=523),
        Shot(TM.ps(53) - 0.3, d5301_after(TM), name='5301 the room after', seed=531),
        Shot(W_(53, 'about four in ten'), d5302_count(TM), name='5302 about 4 in 10, mostly indoors', seed=532),
        Shot(TM.sent_end(53, 1), d5303_inside(TM), name='5303 inside was the mistake', seed=533),
        Shot(TM.ps(54) - 0.3, d5401_door(TM), name='5401 doors buried', seed=541),
        Shot(W_(54, 'so people climb'), d5402_climb(TM), name='5402 out of upper windows', seed=542),
        Shot(W_(54, 'and walk on'), d5403_surface(TM), name='5403 on the surface by lamplight', seed=543),
        Shot(TM.ps(55) - 0.3, d5501_bedroom(TM), name='5501 the old and those who stay', seed=551),
        Shot(W_(55, 'people guarding'), d5502_shop(TM), name='5502 guarding', seed=552),
        Shot(W_(55, 'very likely'), d5503_service(TM), name='5503 told to stay', seed=553),
        Shot(W_(55, 'and people who'), d5504_waiting(TM), name='5504 judged wrong', seed=554),
        Shot(TM.ps(56) - 0.3, d5601_midnight(TM), name='5601 past midnight, at Stabiae', seed=561),
        Shot(TM.sent_end(56, 1), d5602_courtyard(TM), name='5602 the courtyard fills', seed=562),
        Shot(W_(56, 'and the house itself'), d5603_sway(TM), name='5603 the house sways', seed=563),
        Shot(TM.ps(57) - 0.3, d5701_argue(TM), name='5701 a roof or the sky', seed=571),
        Shot(TM.sent_end(57, 1), d5702_out(TM), name='5702 they choose the sky', seed=572),
        Shot(W_(57, 'having pillows'), d5703_quote(TM), name='5703 quote: pillows tied on', seed=573),
        Shot(TM.ps(58) - 0.3, d5801_two_lamps(TM), name='5801 the same choice, the same hour', seed=581),
        Shot(W_(58, 'and nobody'), d5802_gate(TM), name='5802 at the gate', seed=582),
        Shot(TM.sent_end(58, 1), d5803_curtain(TM), name='5803 the stones hide it', seed=583),
        Shot(TM.ps(59) - 0.3, d5901_holds(TM), name='5901 the blast holds it up', seed=591),
        Shot(TM.sent_end(59, 1), d5902_falters(TM), name='5902 it falters', seed=592),
        Shot(W_(59, 'and part of'), d5903_collapse(TM), name='5903 part of it falls back', seed=593),
        Shot(TM.ps(60) - 0.3, d6001_surge(TM), name='6001 it does not land and stop', seed=601),
        Shot(TM.sent_end(60, 1), d6002_tongue(TM), name='6002 toward Herculaneum, about 1 am', seed=602),
    ]

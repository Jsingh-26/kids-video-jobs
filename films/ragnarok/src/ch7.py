"""Myths in Ink, film 2 (Ragnarok): 'What it was for' (p73-p79), the film's close. No chapter card: the small inked
heading 'What it was for' letters in at the top left of the first shot. Every time comes from TM. One shot per
sentence (p79 cuts once, at its semicolon, as p5 does), so each shot carries its own internal change.

Shots:
  701 p73  536: a sun over a northern coast and thin grain inks in; 'What it was for' heading; on 'two archaeologists
           argued in twenty twelve' the reference letters in; '536' on its words; on 'a veil of dust dimmed the sun'
           grey-brown strokes veil the disc to a dim ring. Slow push-in on the disc.
  702 p74  the grave again, exactly the opening frame (same set, same push-in): Odin before the risen Seeress, the
           horse by the gate; on 'the gods are told all of it beforehand' the refrain strip 'Would you know yet more?'
           (Vitud er enn, eda hvat?) letters across the top and its echoes slide in.
  703 p75  memory and the ride: three pale insets in the sky over Vigrid ink as named (the grave 'the dead', the
           giant's hall in stone 'a giant', the well 'a severed head'); on 'gives an eye' an eye-shape sinks in the
           well's water; on 'gathers an army' the insets fade and the camera comes down to the plain: the hosts, Odin in
           the gold helmet on Sleipnir; on 'still rides out' he gallops right; the wolf's jaw lies open at the frame
           edge; the camera ends on his face with the jaw beyond.
  704 p76  the gods in a line on the measured plain, still; on 'arming' they arm one by one (a helmet buckled, a belt
           drawn tight, a horn slung, a hammer lifted); on 'with no reward promised' they turn and walk out, small.
  705 p77  a pale picture of a hall c. 900 (a speaker by the fire, listeners on the benches; 'c. 900: unrecorded')
           hangs above the scribe's desk; on 'or whether that grandeur' the camera comes down to the scribe's leaf and quill,
           and on 'their own book about last things' to the larger book with the cross on its cover.
  706 p78  one vertical shot: the green hills at dusk; on 'a dragon flying up' Nidhogg rises from behind the dark
           ridge, the dead on its wings (silhouette); the quote strip 'From below the dragon dark comes forth'; on 'the
           last words belong to the dead woman' the camera sinks down through the earth to the grave, and on 'but now
           must I sink' the Seeress goes down and the turf closes over her.
  707 p79  the grave wide, the mound whole: Odin steps up and mounts; the horse turns away to the right.
  708 p79  ('she goes back into the ground ...') the Hel-road: the rider climbs, small, toward a thin grey light at
           the top right; the hound sits by the road and does not howl. The end card (chend.py) continues this
           picture without a visible cut.

Helpers (prefixed ch7_): ch7_inset_items (shrink any drawn items into a box, clipped, as sets.inset does for a set),
ch7_helroad (the Hel-road world shared with chend), ch7_road_pos (the rider's way up the road), ch7_strata (the
earth cut away under the green hills). Shared with ch0: ch0_Rider, ch0_Walker, ch0_shift, ch0_alpha, ch0_scr,
ch0_keys, ch0_mist, ch0_grave, ch0_still, ch0_glow.
"""
import math
import numpy as np
import ink2
from ink2 import W, H, Sketch, at_time, seg, poly, arc, ell, ellpoly, smooth, quad, rot, GLOW, plen
import myth
from myth import Shot, drift, env, ss
import cards
import cast
import beasts
import sets
import stone
from pal import OCHRE, GOLDW, UMBERW, DARK, STONE, CREAMW, FIRE, EMBER, IRON, SKYW, OLIVE, GREENW
from ch0 import (ch0_Rider, ch0_Walker, ch0_shift, ch0_alpha, ch0_scr, ch0_keys, ch0_mist, ch0_grave, ch0_still,
                 ch0_glow, ch0_retime, ch0_breath)


# =================================================================== helpers
def ch7_inset_items(items, bounds, box, frame=True, layer=None, w_min=0.7):
    """static or dynamic items drawn for the world area bounds (x0, x1, y0, y1) -> shrunk into box (x0, y0, x1, y1)
    and clipped to it (lines, fills, washes), line widths scaled by s**0.6 (sets.inset for any items, figures too).
    Text is dropped. frame=True adds a thin pale frame line (dynamic form). Returns (items, s, (ox, oy))."""
    bx0, bx1, by0, by1 = bounds
    X0, Y0, X1, Y1 = box
    s = min((X1 - X0) / (bx1 - bx0), (Y1 - Y0) / (by1 - by0))
    ox = X0 + ((X1 - X0) - (bx1 - bx0) * s) / 2
    oy = Y0 + ((Y1 - Y0) - (by1 - by0) * s) / 2
    ws = s ** 0.6
    r = (X0, Y0, X1, Y1)
    out = []
    for it in items:
        if it[0] == 't':
            continue
        P = (np.asarray(it[1], float) - (bx0, by0)) * s + (ox, oy)
        if it[0] in ('s', 'r'):
            for q in sets.clip_line_rect(P, r):
                out.append((it[0], q, max(w_min, it[2] * ws)) + tuple(it[3:]))
        else:
            Q = sets.clip_poly_rect(P, r)
            if Q is not None and len(Q) >= 3:
                out.append((it[0], Q) + tuple(it[2:]))
    return out, s, (ox - bx0 * s, oy - by0 * s)


def ch7_relayer(items, dL):
    """move items (static or dynamic) dL layers up"""
    out = []
    for it in items:
        k = 4 if it[0] in ('s', 'r', 'w') else 3
        out.append(it[:k] + (it[k] + dL,) + it[k + 1:])
    return out


def ch7_map(P, s, o):
    return np.asarray(P, float) * s + np.asarray(o, float)


def ch7_frame_line(box, a=0.55, layer=70, w=1.6):
    X0, Y0, X1, Y1 = box
    return ('s', np.array([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)], float), w, a, layer)


def ch7_road_pos(an, d):
    """a point d px along the Hel-road from its lower-left end (the way up), and the local slope angle"""
    P = np.asarray(an['road'], float)[::-1]
    P = np.vstack([P[0] + (P[0] - P[1]) / np.hypot(*(P[0] - P[1])) * 400, P])     # the road runs on below the frame
    seglen = np.hypot(*np.diff(P, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seglen)])
    d = max(0.0, min(cum[-1], d))
    i = int(np.searchsorted(cum, d, side='right') - 1)
    i = min(i, len(seglen) - 1)
    q = (d - cum[i]) / max(1e-6, seglen[i])
    p = P[i] + (P[i + 1] - P[i]) * q
    return p, math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])


HELROAD_CAM = (0.62, 1600, 480)        # the end picture (shot 708's last frame and the whole end card)
HELROAD_SPEED = 20.0                   # px/s along the road: a walk, climbing


def ch7_helroad():
    """the Hel-road world shared by shot 708 and the end card: the nine ridges with the grey light at the top
    right, already drawn; Garm sitting silent on a ridge by the road. Returns (items, an)."""
    sk = Sketch(251)
    an = sets.set_helroad(sk, 'ridges', pre=True, x0=0, width=3200, layer=0, light=True)
    # a little more of the grey light, high at the right (the way back up)
    sk.on(1)
    sk.at(sets.PRE_T + 1)
    sk.glow(ellpoly(2860, 60, 640, 300, 30), a=0.35, dur=0.1)
    # the hound by the road: sitting, mouth shut (it watches him pass and does not howl)
    sk.on(30)
    Gm = beasts.wolf('sit', kind='garm', jaw=0.0, detail=1)
    gx, gy = 1430.0, 556.0
    beasts.put(sk, Gm, gx, gy, 0.42, -1)
    an['garm'] = (gx, gy)
    return at_time(sk.items, 1e9), an


def ch7_rider_items(rider, an, film_t, t_start, d0=420.0, speed=HELROAD_SPEED):
    """the small rider climbing the road at film time film_t (he set out from road distance d0 at t_start)"""
    d = d0 + (film_t - t_start) * speed
    p, ang = ch7_road_pos(an, d)
    return rider.at(p[0], p[1] + 4, 'walk', phase=d / 130.0)


def ch7_strata(sk, y0, y1, x0=-200, x1=2120, seed=3):
    """the earth cut away between y0 (the green hills' ground, above) and y1 (the grave's dark sky, below): bands of
    umber washes, stones, a few roots hanging down from the turf, getting darker as they go down"""
    rng = np.random.default_rng(seed)
    n = 6
    for i in range(n):
        a = y0 + (y1 - y0) * i / n
        b = y0 + (y1 - y0) * (i + 1) / n + 30
        xs = np.linspace(x0, x1, 30)
        top = a + 14 * np.sin(xs / 230 + i * 1.3) + (0 if i == 0 else 6 * np.sin(xs / 90 + i))
        bot = b + 12 * np.sin(xs / 260 + i * 2.1)
        P = np.vstack([np.stack([xs, top], 1), np.stack([xs[::-1], bot[::-1]], 1)])
        sk.wash(P, UMBERW if i < 3 else DARK, 0.30 + 0.07 * i, dur=0.1)
        if i > 0:
            sk.add(np.stack([xs, top], 1), w=1.4, a=0.45, wob=1.0, dur=0.1)
    for k in range(70):
        cx = rng.uniform(x0, x1)
        cy = rng.uniform(y0 + 60, y1 - 30)
        rx, ry = rng.uniform(14, 46), rng.uniform(9, 24)
        P = ellpoly(cx, cy, rx, ry, 14)
        P = P + rng.normal(0, 2.0, P.shape)
        sk.wash(P, STONE, 0.35, dur=0.1)
        sk.add(np.vstack([P, P[:1]]), w=1.2, a=0.55, wob=0.5, dur=0.05)
    for k in range(16):
        x = rng.uniform(x0 + 100, x1 - 100)
        L = rng.uniform(120, 300)
        pts = [(x, y0 + 10)]
        for j in range(4):
            pts.append((pts[-1][0] + rng.uniform(-30, 30), pts[-1][1] + L / 4))
        sk.add(smooth(*pts), w=1.3, a=0.5, wob=0.6, dur=0.05)


# =================================================================== 701 536: the dimmed sun
def s701(TM):
    t0 = TM.ps(73) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = sets.set_sky(sk, 'dim', t0=0.0, dur=6.5, layer=0)
        sx, sy, sr = an['sun']
        veil = an['dyn']['veil']
        t_v0, t_v1 = T(TM.w(73, 'a veil')), T(TM.we(73, 'the north'))
        sk.on(60)
        sk.at(T(TM.w(73, 'five thirty-six')) - 0.15)
        sk.text('536', sx - sr - 190, sy - 26, size=78, font='serif', anchor='rm', dur=0.5)
        sk.at(T(TM.w(73, 'when a veil')))
        sk.text('a veil of dust', sx - sr - 190, sy + 42, size=46, font='serif_i', anchor='rm', a=0.9, dur=0.5)
        # screen-fixed lettering: the heading, then the reference (they take the same corner, one after the other)
        hs = Sketch(13)
        hs.on(90)
        hs.at(0.4)
        hs.text('What it was for', 120, 112, size=58, font='serif_i', anchor='lm', dur=0.9)
        cards.accent_rule(hs, 175, 162, w=110, t0=1.2, dur=0.3)
        head = myth.soften_fades(hs.items)
        t_ref = T(TM.w(73, 'two archaeologists'))
        rs = Sketch(14)
        rs.on(90)
        rs.at(t_ref)
        rs.text('B. Gräslund and N. Price, Antiquity 86 (2012)', 120, 112, size=40, font='serif_i', anchor='lm',
                a=0.95, dur=0.5)
        rs.at(t_ref + 0.6)
        rs.text('the great winter and the dust veil of 536', 120, 162, size=36, font='serif_i', anchor='lm', a=0.85,
                dur=0.5)
        ref = myth.soften_fades(rs.items)
        cam = ch0_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.32, sx - 140, sy + 150))])

        def dyn(u):
            out = []
            if u >= t_v0:
                out += veil(min(1.0, (u - t_v0) / max(1.0, t_v1 - t_v0)))
            hk = 1.0 - ss((u - t_ref + 1.2) / 0.8)
            out += ch0_scr(ch0_alpha(at_time(head, u), hk), cam(u))
            out += ch0_scr(at_time(ref, u), cam(u))
            return out
        S.dyn = dyn
        S.cam = cam
        S.night = an['night']
    return Shot(t0, draw, name='701 What it was for: 536, the dimmed sun', seed=1701)


# =================================================================== 702 the grave again: told beforehand
def ch7_grave_tableau(sk, an, s=0.66, seer='watch', odin='stand_over', horse=True):
    """the opening's figures on the wide grave, already in place (static): the horse by the gate, Odin left of the
    mound, the Seeress risen in it"""
    mx, my = an['mound']
    if horse:
        sk.on(40)
        Hs = beasts.sleipnir(0.0, 'stand')
        beasts.put(sk, Hs, 470.0, 1000.0, s, -1)
    sk.on(an['behind_layer'])
    cast.put_seeress(sk, cast.seeress(seer), mx, my + 6, s, -1, rise=1.0)
    sk.on(60)
    cast.put(sk, cast.odin(odin), 610.0, an['odin'][1], s, 1)


def s702(TM):
    t0 = TM.ps(74) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = ch0_grave(sk, 'night', pre=True, layer=0)
        ch7_grave_tableau(sk, an)
        myth.predrawn(sk, 0)
        t_r = T(TM.w(74, 'that the gods'))
        rs = Sketch(15)
        cards.refrain_strip(rs, 'Would you know yet more?', 'Voluspa (refrain), tr. Bellows', t0=t_r, dur=2.2,
                            norse='Vituð ér enn, eða hvat?', y=190, ghosts=2, lift=0.75, x_center=960)
        strip = myth.soften_fades(rs.items)
        cam = ch0_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.66, 860, 742))])

        def dyn(u):
            out = ch0_mist(u + 300, y0=860, y1=1040, a=0.14)
            out.append(ch0_glow(an['mound'][0], an['mound'][1] - 60, 150, 140, 0.25, layer=2))
            slide = -46.0 * max(0.0, u - t_r)
            out += ch0_scr(ch0_shift(at_time(strip, u), slide, 0.0), cam(u))
            return out
        S.dyn = dyn
        S.cam = cam
        S.night = 0.74
    return Shot(t0, draw, name='702 the grave again: told all of it beforehand', seed=1702)


# =================================================================== 703 memory, and the ride toward the wolf
def s703(TM):
    t0 = TM.ps(75) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        Wd = 3000
        an = sets.set_vigrid(sk, 'armies', pre=True, x0=0, width=Wd, layer=0)
        hor = an['horizon']
        # the wolf's jaw, open, lying on the earth at the right: (drawn before the camera ever sees it)
        sk.on(100)
        sk.at(-50)
        jx, jy = 2620.0, 985.0
        beasts.fenrir_jaws(sk, jx, jy, f=-1, jaw=0.9, top_y=-120.0, layer=100)
        myth.predrawn(sk, 0)
        # the three pale insets in the sky, each inked on its words
        t_dead, t_giant = T(TM.w(75, 'the dead')), T(TM.w(75, 'a giant'))
        t_head, t_eye = T(TM.w(75, 'a severed head')), T(TM.w(75, 'gives an eye'))
        t_army, t_rides = T(TM.w(75, 'gathers an army')), T(TM.w(75, 'still rides out'))
        boxes = [(200, 90, 740, 394), (790, 90, 1330, 394), (1380, 90, 1920, 394)]
        insets = []
        g = Sketch(31)
        a1 = sets.set_grave(g, 'night', t0=t_dead - 0.1, dur=1.4, pale=True, layer=0)
        its, sc, o = ch7_inset_items(g.items, a1['bounds'], boxes[0])
        insets.append((ch7_relayer(its, 70), t_dead - 0.1))
        g2 = Sketch(32)
        g2.on(0)
        stone.PALE[0] = 0.5
        try:
            stone.giants_hall(g2, 960, 540, s=1.4, t0=t_giant - 0.1, dur=1.4, stake=False)
        finally:
            stone.PALE[0] = 1.0
        its2, _, _ = ch7_inset_items(g2.items, (0, 1920, 0, 1080), boxes[1])
        insets.append((ch7_relayer(its2, 70), t_giant - 0.1))
        g3 = Sketch(33)
        a3 = sets.set_tree(g3, 'well', t0=t_head - 0.1, dur=1.4, pale=True, layer=0)
        its3, s3, o3 = ch7_inset_items(g3.items, a3['bounds'], boxes[2])
        insets.append((ch7_relayer(its3, 70), t_head - 0.1))
        head_d, eye_d = a3['dyn']['head'], a3['dyn']['eye']
        fl = [ch7_frame_line(b, layer=95) for b in boxes]
        # the rider: Odin in the gold helmet on Sleipnir, before the left host; he rides out on 'still rides out'
        rider = ch0_Rider(s=0.95, f=1, layer=60, pose='ride_spear', battle=True, nph=12)
        yr = 960.0
        x0r, x1r = 560.0, 2140.0
        t_r0, t_r1 = t_rides - 0.2, S.dur - 0.6

        def rx(u):
            if u <= t_r0:
                return x0r
            q = min(1.0, (u - t_r0) / (t_r1 - t_r0))
            return x0r + (x1r - x0r) * (q * q * (3 - 2 * q) * 0.5 + q * 0.5)

        def dyn(u):
            out = []
            fade = 1.0 - ss((u - t_army) / 1.2)
            if fade > 0:
                for (its, ta), b, fr in zip(insets, boxes, fl):
                    if u < ta:
                        continue
                    k = min(1.0, (u - ta) / 0.5) * fade
                    out.append(('f', np.array([(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], float), k, 69))
                    out += ch0_alpha(at_time(its, u), fade, occ=False)
                    out.append((fr[0], fr[1], fr[2], fr[3] * k, fr[4]))
                if u >= t_head + 0.6:
                    hd = ch7_relayer(ch7_inset_items(head_d(min(1.0, (u - t_head - 0.6) / 0.8)), a3['bounds'], boxes[2], frame=False)[0], 80)
                    out += ch0_alpha(hd, fade)
                if u >= t_eye:
                    ey = ch7_relayer(ch7_inset_items(eye_d(min(1.0, (u - t_eye) / 1.6)), a3['bounds'], boxes[2], frame=False)[0], 80)
                    out += ch0_alpha(ey, fade)
            if u < t_r0:
                out += rider.at(x0r, yr, 'stand')
            else:
                x = rx(u)
                out += rider.at(x, yr, 'gallop', phase=(u - t_r0) * 1.8)
            return out
        S.dyn = dyn
        cam = ch0_keys([(0.0, (1.0, 1060, 330)), (t_eye + 1.0, (1.04, 1060, 320)), (t_army + 1.8, (0.86, 1100, 560)),
                        (t_r0 + 0.3, (0.86, 1050, 560)), (t_r1, (1.3, x1r + 150, 760)), (S.dur, (1.36, x1r + 170, 770))])

        def camf(u):
            z, cx, cy = cam(u)
            if u > t_r0:          # track the rider once he rides
                cx = max(cx, rx(u) + 260)
            return (z, cx, cy)
        S.cam = camf
        S.night = 0.0
    return Shot(t0, draw, name='703 the dead, the giant, the head, the eye; he rides out', seed=1703)


# =================================================================== 704 arming all the same
def s704(TM):
    t0 = TM.ps(76) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = sets.set_vigrid(sk, 'empty', pre=True, x0=0, width=2600, layer=0)
        myth.predrawn(sk, 0)
        gy = 930.0
        s = 1.0
        xs = [430, 640, 850, 1060, 1270, 1490]
        t_arm, t_rew = T(TM.w(76, 'arming')), T(TM.w(76, 'with no reward'))
        line = [  # (standing figure, arming figure, walk fn, walk kwargs)
            (cast.odin('stand', battle=True), None, cast.odin, dict(pose='walk', battle=True)),
            (cast.crowd('god', 'stand', 1), cast.crowd('god', 'buckle', 1), cast.crowd, dict(role='god', pose='walk', variant=1)),
            (cast.crowd('god', 'stand', 2), cast.crowd('god', 'cinch', 2), cast.crowd, dict(role='god', pose='walk', variant=2)),
            (cast.young_god('stand', as_='heimdall'), cast.young_god('horn_slung', as_='heimdall'), cast.young_god,
             dict(pose='walk', as_='heimdall')),
            (cast.young_god('stand', as_='tyr'), None, cast.young_god, dict(pose='walk', as_='tyr')),
            (cast.thor('stand'), cast.thor('arm'), cast.thor, dict(pose='walk')),
        ]
        figs = []
        for i, (Fs, Fa, fn, kw) in enumerate(line):
            L = 40 + 14 * i
            st = ch0_still(Fs, 0.0, 0.0, s, 1, L)
            ar = ch0_still(Fa, 0.0, 0.0, s, 1, L) if Fa is not None else st
            wk = ch0_Walker(lambda fn=fn, kw=kw, **a: fn(**{**kw, **a}), s=s, f=1, layer=L, period=1.3, nph=10)
            figs.append((st, ar, wk, xs[i], t_arm + 0.45 * i - 0.2 if Fa is not None else 1e9))
        v = 150.0

        def dyn(u):
            out = []
            for st, ar, wk, x, ta in figs:
                if u >= t_rew:
                    out += wk.at(u + x * 0.01, x + v * (u - t_rew), gy)
                elif u < ta:
                    out += ch0_shift(st, x, gy)
                else:
                    out += ch0_shift(ar, x, gy)
            return out
        S.dyn = dyn
        S.cam = ch0_keys([(0.0, (1.25, 560, 720)), (t_arm - 0.5, (1.25, 1000, 720)), (t_arm + 2.4, (1.2, 1250, 715)),
                          (t_rew + 0.2, (1.15, 1200, 700)), (S.dur, (0.82, 1320, 600))])
        S.night = 0.0
    return Shot(t0, draw, name='704 the gods arming all the same', seed=1704)


# =================================================================== 705 heard that way, or a gift from the writers
def ch7_hall_items():
    """the summer hall c. 900 in pale line: a speaker standing by the hearth, listeners on the benches (plain ovals
    for faces), drawn complete; returns (items, bounds)"""
    sk = Sketch(281)
    an = sets.set_farm(sk, 'hall', pre=True, layer=0, pale=0.6)
    L0 = an['behind_layer']
    for i, (x, y) in enumerate(an['listeners']):
        if i % 2 == 1 and i not in (5, 9):
            continue
        sk.on(L0 + 0.5 + 0.01 * i)
        cast.put(sk, cast.crowd('listener', 'seated', variant=i, mode='line'), float(x), float(y) + 84, 0.8,
                 1 if x < 900 else -1)
    sk.on(30)
    sx, sy = an['speaker']
    cast.put(sk, cast.crowd('listener', 'speak', variant=3), sx, sy, 0.95, 1)
    its = at_time(sk.items, 1e9)
    return ch0_alpha(its, 0.6), an['bounds']


def s705(TM):
    t0 = TM.ps(77) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = sets.set_desk(sk, 'scribe', pre=True, layer=0)
        myth.predrawn(sk, 0)
        box = (560, -440, 1360, 10)
        hall, hb = ch7_hall_items()
        hall_in, _, _ = ch7_inset_items(hall, hb, box)
        hall_in = ch7_relayer(hall_in, 60)
        paper = ('f', np.array([(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])], float), 1.0, 59)
        frame_l = ch7_frame_line(box, a=0.5, layer=95)
        cs = Sketch(17)
        cs.on(96)
        cs.at(T(TM.w(77, 'nine hundred')) - 0.2)
        cs.text('c. 900: unrecorded', (box[0] + box[2]) / 2, box[3] + 50, size=46, font='serif_i', a=0.9, dur=0.5)
        cap = myth.soften_fades(cs.items)
        t_or, t_book = T(TM.w(77, 'or whether')), T(TM.w(77, 'their own book'))
        vx0, vy0, vx1, vy1 = an['volume']['rect']

        def dyn(u):
            return [paper] + hall_in + [frame_l] + at_time(cap, u)
        S.dyn = dyn
        cy_box = (box[1] + box[3]) / 2
        S.cam = ch0_keys([(0.0, (1.85, (box[0] + box[2]) / 2, cy_box + 20)), (t_or - 0.2, (1.78, (box[0] + box[2]) / 2, cy_box + 30)),
                          (t_or + 2.4, (0.78, 980, 250)), (t_book - 0.3, (0.79, 990, 255)),
                          (t_book + 1.8, (1.25, (vx0 + vx1) / 2 - 180, (vy0 + vy1) / 2 + 40)),
                          (S.dur, (0.8, 990, 250))])
        S.night = 0.0
    return Shot(t0, draw, name='705 a hall c. 900, or the writers\' gift', seed=1705)


# =================================================================== 706 the dragon, and the dead woman sinks
D_UP = -2300.0          # the green hills hang this far above the grave (world y)


def s706(TM):
    t0 = TM.ps(78) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        # the grave, already drawn, below; the Seeress risen in it, Odin beside it
        ga = ch0_grave(sk, 'close', pre=True, layer=0)
        gx, gy = ga['odin']
        mx, my = ga['mound']
        sk.on(30)
        cast.put(sk, cast.odin('stand_over'), gx + 40, gy, 1.55, 1)
        # the green hills at dusk, drawn in their own sketch and lifted up by D_UP
        hs = Sketch(311)
        ha = sets.set_sea(hs, 'dusk', pre=True, layer=0)
        hills = ch0_shift(at_time(hs.items, 1e9), 0.0, D_UP)
        rt = (ha['ridge_top'][0], ha['ridge_top'][1] + D_UP)
        # the earth between them, cut away
        es = Sketch(5)
        es.on(9)
        es.at(-100)
        ch7_strata(es, D_UP + 1080 - 20, 40)
        earth = at_time(es.items, 1e9)
        t_dr, t_words = T(TM.w(78, 'a dragon')), T(TM.w(78, 'and the last words'))
        t_sink = T(TM.w(78, 'but now'))
        qs = Sketch(18)
        cards.quote_from_plan(qs, '160', t0=T(TM.w(78, 'the last stanza')), dur=1.6)
        quote = myth.soften_fades(qs.items)
        seer_cache = {}
        turf = ga['dyn']['turf']

        def seer(r, pose):
            key = (int(r * 40), pose)
            if key not in seer_cache:
                k2 = Sketch(9)
                k2.on(ga['behind_layer'])
                k2.at(-100)
                cast.put_seeress(k2, cast.seeress(pose), mx, my + 6, 1.55, -1, rise=key[0] / 40.0)
                seer_cache[key] = at_time(k2.items, 1e9)
            return seer_cache[key]
        path = lambda u: (rt[0] - 120 * max(0.0, u - t_dr) - 40, rt[1] + 180 - 95 * min(3.5, max(0.0, u - t_dr)) ** 1.1,
                          -0.18)
        cam_dn = 1.1

        def dyn(u):
            out = hills + earth
            if u >= t_dr - 0.3:
                out += beasts.bird_dyn(u, 'nidhogg', path=path, s=0.75, f=-1, layer=6, flap_rate=0.9)
            out += ch0_scr(at_time(quote, u), cam(u)) if u < t_words + 0.2 else []
            if u < t_sink:
                out += seer(1.0, 'watch')
                out += turf(u, 1.0)
            else:
                q = min(1.0, (u - t_sink) / 2.0)
                out += seer(1.0 - q, 'sink')
                out += turf(u, 1.0 - max(0.0, (q - 0.75) / 0.25))
            return out
        top = (1.0, 960, D_UP + 540)
        cam = ch0_keys([(0.0, (1.0, 960, D_UP + 560)), (t_dr, (1.02, 1000, D_UP + 520)), (t_words, (1.05, 1060, D_UP + 470)),
                        (t_words + 2.6, (1.3, 820, 640)), (S.dur, (1.36, 800, 660))])
        S.cam = cam
        S.dyn = dyn
        S.night = lambda u: env(u, [(t_words, 0.45), (t_words + 2.2, 0.74)])
    return Shot(t0, draw, name='706 the dragon over the green hills; now must I sink', seed=1706)


# =================================================================== 707 the mound whole; he mounts
def s707(TM):
    t0 = TM.ps(79) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = ch0_grave(sk, 'night', pre=True, layer=0)
        myth.predrawn(sk, 0)
        yr = 1000.0
        horse = ch0_Rider(s=0.66, f=1, layer=40, rider=False)
        rider = ch0_Rider(s=0.66, f=1, layer=40, pose='ride', nph=12)
        st_mount = ch0_still(cast.odin('mount'), 0.0, 0.0, 0.66, 1, 60)
        t_up = T(TM.w(79, 'and it has')) - 0.3
        t_go = t_up + 1.2

        def dyn(u):
            out = ch0_mist(u + 600, y0=860, y1=1040, a=0.14)
            if u < t_up:
                out += ch0_shift(horse._get('stand', 0), 470.0, yr)
                out += ch0_shift(st_mount, 470.0 - 30, yr + 8)
            elif u < t_go:
                out += rider.at(470.0, yr, 'stand')
            else:
                x = 470.0 + 150.0 * (u - t_go) ** 1.15
                out += rider.at(x, yr, 'walk', phase=(x - 470.0) / 210.0)
            return out
        S.dyn = dyn
        S.cam = ch0_keys([(0.0, (1.25, 760, 700)), (S.dur, (1.0, 960, 560))])
        S.night = 0.74
    return Shot(t0, draw, name='707 the mound whole: Odin mounts', seed=1707)


# =================================================================== 708 the road home (the end card holds on it)
def s708(TM):
    t0 = TM.w(79, 'she goes back') - 0.25

    def draw(S):
        base, an = ch7_helroad()
        rider = ch0_Rider(s=0.36, f=1, layer=40, pose='ride', nph=12)
        t_start = S.shot.start

        def dyn(u):
            return list(base) + ch7_rider_items(rider, an, t_start + u, t_start)
        S.dyn = dyn
        p0, _ = ch7_road_pos(an, 420.0)
        z0 = 1.15
        S.cam = ch0_keys([(0.0, (z0, max(960 / z0, p0[0] + 380), min(1080 - 540 / z0, p0[1] - 200))),
                          (S.dur * 0.75, HELROAD_CAM), (S.dur, HELROAD_CAM)])
        S.night = an['night']
    return Shot(t0, draw, name='708 the Hel-road: he rides home with the knowledge', seed=1708)


def shots(TM):
    return [s701(TM), s702(TM), s703(TM), s704(TM), s705(TM), s706(TM), s707(TM), s708(TM)]

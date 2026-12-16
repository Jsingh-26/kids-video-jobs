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
        hs.text('What it was for', 150, 168, size=58, font='serif_i', anchor='lm', dur=0.9)
        cards.accent_rule(hs, 205, 218, w=110, t0=1.2, dur=0.3)
        head = myth.soften_fades(hs.items)
        t_ref = T(TM.w(73, 'two archaeologists'))
        rs = Sketch(14)
        rs.on(90)
        rs.at(t_ref)
        rs.text('B. Gräslund and N. Price, Antiquity 86 (2012)', 150, 168, size=40, font='serif_i', anchor='lm',
                a=0.95, dur=0.5)
        rs.at(t_ref + 0.6)
        rs.text('the great winter and the dust veil of 536', 150, 218, size=36, font='serif_i', anchor='lm', a=0.85,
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
    """p75 (fix round 1: a new angle; no triptych of insets, no jaws on the ground): we stand just behind Odin. He sits
    Sleipnir large in the left foreground, cropped at the hooves, gold helmet, looking out over the plain; far ahead,
    on the horizon, the wolf stands waiting, a dark shape against the sky. What he has done is lettered in the sky as
    it is named (the dead, a giant, a severed head, an eye); on 'gathers an army' the words go and the camera eases
    back to show the host behind him; on 'still rides out' he gallops away from us toward the wolf and the camera
    follows from behind, the wolf growing ahead."""
    t0 = TM.ps(75) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        Wd = 3200
        an = sets.set_vigrid(sk, 'armies', pre=True, x0=0, width=Wd, layer=0)
        hor = an['horizon']
        # the wolf ahead, far, on the horizon (the kit's one wolf, as a dark silhouette)
        sk.on(3)                                   # behind the giants' host: it looms over them
        sk.at(-50)
        Fw = beasts.silhouette(beasts.wolf('stalk', kind='fenrir', jaw=0.45), 'grey')
        wx, wy = 2620.0, hor + 120.0
        beasts.put(sk, Fw, wx, wy, 1.7, -1)
        myth.predrawn(sk, 0)
        t_dead, t_giant = T(TM.w(75, 'the dead')), T(TM.w(75, 'a giant'))
        t_head, t_eye = T(TM.w(75, 'a severed head')), T(TM.w(75, 'gives an eye'))
        t_army, t_rides = T(TM.w(75, 'gathers an army')), T(TM.w(75, 'still rides out'))
        # the litany in the sky, screen-fixed, each word on its word
        ws = Sketch(34)
        ws.on(95)
        items_ = [(t_dead, 'the dead'), (t_giant, 'a giant'), (t_head, 'a severed head'), (t_eye, 'an eye')]
        LS, GAP = 56, 56
        tot = sum(cards.tw(txt, LS, 'serif_i') for _, txt in items_) + GAP * (len(items_) - 1)
        x = 1130.0 - tot / 2                      # centred over the plain ahead of him, clear of his helmet
        def top_for_base(txt, fnt, yb):
            # the kit's anchors place the glyph box; set the box's top so every word sits on one baseline yb
            f = ink2.font(fnt, LS)
            return yb - f.getmetrics()[0] + f.getbbox(txt)[1]
        for t, txt in items_:
            ws.at(t - 0.05)
            ws.text(txt, x, top_for_base(txt, 'serif_i', 205), size=LS, font='serif_i', anchor='lt', a=0.92, dur=0.3)
            x += cards.tw(txt, LS, 'serif_i') + GAP
            if txt != 'an eye':
                ws.at(t + 0.2)
                ws.text('·', x - GAP / 2, 190, size=LS, font='serif', anchor='mm', a=0.6, dur=0.1)
        litany = myth.soften_fades(ws.items)
        rider = ch0_Rider(s=1.7, f=1, layer=60, pose='ride_spear', battle=True, nph=12)
        yr = 1150.0
        x0r, x1r = 430.0, 1900.0
        t_r0, t_r1 = t_rides - 0.2, S.dur

        def rx(u):
            if u <= t_r0:
                return x0r
            q = min(1.0, (u - t_r0) / max(0.5, t_r1 - t_r0))
            return x0r + (x1r - x0r) * (0.55 * q * q * (3 - 2 * q) + 0.45 * q)

        base_cam = ch0_keys([(0.0, (1.0, 960, 560)), (max(0.5, t_army - 0.3), (1.04, 990, 545)),
                             (t_army + 1.6, (0.94, 1000, 560)), (t_r0 + 0.2, (0.94, 1010, 560)),
                             (S.dur, (1.0, 2200, 560))])

        def camf(u):
            z, cx, cy = base_cam(u)
            if u > t_r0:                       # follow from behind: he stays in the left third, the wolf ahead
                cx = min(max(cx, rx(u) + 520), 3200 - 960 / z - 20)
            return (z, cx, cy)

        def dyn(u):
            k = 1.0 - ss((u - t_army) / 1.0)
            out = []
            if k > 0.01:
                out += ch0_scr(ch0_alpha(at_time(litany, u), k), camf(u))
            if u < t_r0:
                out += rider.at(x0r, yr, 'stand')
            else:
                out += rider.at(rx(u), yr, 'gallop', phase=(u - t_r0) * 1.6)
            return out
        S.dyn = dyn
        S.cam = camf
        S.night = 0.0
    return Shot(t0, draw, name='703 behind Odin: the dead, a giant, a head, an eye; he rides at the wolf', seed=1703)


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
    """p77 (fix round 1): the three things laid out in one balanced row on the desk, all in the frame: at the left a
    sheet with a pale drawing of a hall c. 900 (a speaker by the fire, listeners on the benches) and under it 'c. 900:
    unrecorded'; in the middle the scribe's vellum leaf with the quill; at the right the larger closed book with the
    cross on its cover. The camera rests on each as it is named, then draws back to the whole row."""
    t0 = TM.ps(77) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        Y = 500
        box = (150, Y - 175, 710, Y + 175)               # the hall sheet (560 x 350)
        lx, vx = 1080, 1660
        sk.at(-50)
        sk.on(2)
        Lf = sets.set_desk_leaf(sk, lx, Y, s=0.66, written=16, rows=20)
        vol = sets.set_desk_volume(sk, vx, Y - 10, s=0.7, cross=True)
        sk.on(1)                                          # the hall sheet's paper and shadow
        sh = np.array([(box[0] - 18, box[1] - 18), (box[2] + 18, box[1] - 14), (box[2] + 16, box[3] + 18),
                       (box[0] - 16, box[3] + 16)], float)
        sk.wash(ellpoly((box[0] + box[2]) / 2 + 16, box[3] + 26, 300, 16, 24), UMBERW, 0.18)
        sk.occ(sh)
        sk.wash(sh, CREAMW, 0.35)
        sk.add(np.vstack([sh, sh[:1]]), w=1.8, wob=0.4)
        myth.predrawn(sk, 0)
        # the quill lying across the leaf, nib at the last written line
        qk = Sketch(19)
        qk.on(6)
        qk.at(-50)
        sets.set_desk_quill(qk, Lf['pen'][0], Lf['pen'][1], s=0.75, ang=-0.85)
        quill = at_time(qk.items, 1e9)
        hall, hb = ch7_hall_items()
        hall_in, _, _ = ch7_inset_items(hall, hb, (box[0] + 8, box[1] + 8, box[2] - 8, box[3] - 8))
        hall_in = ch7_relayer(hall_in, 10)
        cs = Sketch(17)
        cs.on(30)
        cs.at(T(TM.w(77, 'nine hundred')) - 0.2)
        cs.text('c. 900: unrecorded', (box[0] + box[2]) / 2, box[3] + 72, size=46, font='serif_i', a=0.9, dur=0.4)
        cap = myth.soften_fades(cs.items)
        t_or, t_book = T(TM.w(77, 'or whether')), T(TM.w(77, 'their own book'))
        t_know = T(TM.w(77, 'is exactly'))
        t_back = min(S.dur, max(t_book + 2.4, t_know + 1.4))

        def dyn(u):
            # the label goes while the camera rests on the leaf and the book (it would sit cut at the frame's
            # edge), and comes back with the whole row
            k = 1.0 - ss((u - t_or - 0.1) / 0.5) + ss((u - t_back + 0.4) / 0.6)
            return hall_in + quill + ch0_alpha(at_time(cap, u), min(1.0, max(0.0, k)), occ=False)
        S.dyn = dyn
        hcx = (box[0] + box[2]) / 2
        S.cam = ch0_keys([(0.0, (1.55, hcx + 30, Y + 30)), (max(0.5, t_or - 0.3), (1.6, hcx + 30, Y + 35)),
                          (t_or + 1.2, (1.45, lx, Y + 10)), (max(t_or + 1.4, t_book - 0.4), (1.45, lx + 20, Y + 10)),
                          (t_book + 1.0, (1.45, vx - 10, Y + 10)), (max(t_book + 1.2, t_know - 0.2), (1.45, vx - 20, Y + 10)),
                          (t_back, (0.95, 985, Y + 40)), (S.dur, (0.95, 985, Y + 40))])
        S.night = 0.0
    return Shot(t0, draw, name="705 a hall c. 900, the writers' leaf, their book: one row on the desk", seed=1705)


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
def ch7_clip_below(P, c):
    """polygon P cut to the half plane y <= c (Sutherland-Hodgman, one edge)"""
    out = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = a[1] <= c, b[1] <= c
        if ia:
            out.append(a)
        if ia != ib:
            t = (c - a[1]) / (b[1] - a[1])
            out.append(a + (b - a) * t)
    return np.array(out) if out else np.zeros((0, 2))


class ch7_Culled:
    """a fixed list of dynamic items with each item's bounding box worked out once, so a close camera only hands
    the renderer the items it can see (the Hel-road world is large; shot 708 pushes in on the rider)"""

    def __init__(self, items):
        self.items = list(items)
        bb = []
        for it in self.items:
            if it[0] == 't':
                bb.append(None)
            else:
                P = np.asarray(it[1], float)
                w = it[2] if it[0] in ('s', 'r') else 0.0
                bb.append((P[:, 0].min() - w, P[:, 1].min() - w, P[:, 0].max() + w, P[:, 1].max() + w))
        self.bb = bb

    def visible(self, cam, pad=80.0):
        z, cx, cy = cam
        x0, x1 = cx - W / 2 / z - pad, cx + W / 2 / z + pad
        y0, y1 = cy - H / 2 / z - pad, cy + H / 2 / z + pad
        vis = [(it, k) for k, (it, b) in enumerate(zip(self.items, self.bb))
               if b is None or (b[2] >= x0 and b[0] <= x1 and b[3] >= y0 and b[1] <= y1)]
        # fix round 2 (708 rendered at ~1.4 s a frame): each ridge is closed by an opaque occluder that runs down past
        # the bottom of the view, and an opaque occluder resets ink and wash under it. So whatever a lower layer draws
        # below the highest point of a nearer ridge's top edge (its "floor" in this view) is wiped anyway: those
        # parts are cut off before the renderer sees them, which keeps each layer's working box small. Light washes
        # (GLOW) are kept whole (an occluder does not hide light). The picture is the same, pixel for pixel.
        floors = {}
        for it, k in vis:
            if it[0] == 'f' and it[2] >= 0.999:
                fy = self._floor(k, x0, y0, x1, y1)
                if fy is not None:
                    floors[it[-1]] = min(fy, floors.get(it[-1], 1e9))
        if not floors:
            return [it for it, k in vis]
        Ls = sorted(floors)
        out = []
        for it, k in vis:
            L = it[-1]
            cut = min([floors[m] for m in Ls if m > L], default=None)
            if cut is None or (it[0] == 'w' and it[2] == GLOW) or it[0] == 't':
                out.append(it)
                continue
            b = self.bb[k]
            if b[1] >= cut:
                continue                    # wholly under a nearer ridge
            if b[3] > cut and it[0] in ('f', 'w', 'k', 'q'):
                P = ch7_clip_below(np.asarray(it[1], float), cut)
                if len(P) < 3:
                    continue
                it = (it[0], P) + it[2:]
            out.append(it)
        return out

    def _floor(self, k, x0, y0, x1, y1):
        """the lowest y (world) below which item k's polygon covers the whole view width down to its bottom, or None"""
        b = self.bb[k]
        if not (b[0] <= x0 and b[2] >= x1 and b[3] >= y1):
            return None
        P = np.asarray(self.items[k][1], float)
        xs = np.linspace(x0, x1, 41)
        A, B = P, np.roll(P, -1, axis=0)
        top = []
        for x in xs:
            m = (A[:, 0] <= x) != (B[:, 0] <= x)
            if not np.any(m):
                return None
            a, bb = A[m], B[m]
            yy = a[:, 1] + (x - a[:, 0]) * (bb[:, 1] - a[:, 1]) / np.where(bb[:, 0] == a[:, 0], 1e-9, bb[:, 0] - a[:, 0])
            top.append(yy.min())
        fy = max(top) + 30.0                # a margin for soft (quarter-size) wash edges and antialiasing
        if fy >= y1 - 10:
            return None
        return fy if self._covers(k, x0, fy, x1, y1) else None

    def _covers(self, k, x0, y0, x1, y1):
        """is the rectangle wholly inside item k's polygon (a grid of points inside, no vertex inside the box)"""
        b = self.bb[k]
        if not (b[0] <= x0 and b[1] <= y0 and b[2] >= x1 and b[3] >= y1):
            return False
        P = np.asarray(self.items[k][1], float)
        if np.any((P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)):
            return False
        gx, gy = np.meshgrid(np.linspace(x0, x1, 25), np.linspace(y0, y1, 15))
        X, Y = gx.ravel()[:, None], gy.ravel()[:, None]
        A, B = P, np.roll(P, -1, axis=0)
        ax, ay, bx, by = A[:, 0][None], A[:, 1][None], B[:, 0][None], B[:, 1][None]
        cr = ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx - ax) / np.where(by == ay, 1e-9, by - ay))
        return bool(np.all(cr.sum(1) % 2 == 1))


def ch7_follow_cam(an, film_t, t_ride, z):
    """the camera that keeps the small rider on the Hel-road in the lower left third, looking up the road ahead"""
    d = 420.0 + (film_t - t_ride) * HELROAD_SPEED
    p, _ = ch7_road_pos(an, d)
    return (z, p[0] + 430.0 / z, p[1] - 170.0 / z)


def ch7_ride_zoom(film_t, t_ride, t_end):
    """the slow push-in on the rider over shot 708 (fix round 1: he was a speck for 14 s)"""
    return 1.12 + 0.5 * ss((film_t - t_ride) / max(1.0, t_end - t_ride))


def s708(TM):
    """p79 ('she goes back into the ground, he rides home ...'): the Hel-road; the camera follows the rider from
    close behind and pushes slowly in on him as he climbs toward the grey light; the hound by the road does not
    howl. The end card (chend.py) draws back from this frame to the whole road."""
    t0 = TM.w(79, 'she goes back') - 0.25

    def draw(S):
        base, an = ch7_helroad()
        rider = ch0_Rider(s=0.36, f=1, layer=40, pose='ride', nph=12)
        t_start = S.shot.start
        t_end = t_start + S.dur

        world = ch7_Culled(base)
        cam = lambda u: ch7_follow_cam(an, t_start + u, t_start, ch7_ride_zoom(t_start + u, t_start, t_end))

        def dyn(u):
            return world.visible(cam(u)) + ch7_rider_items(rider, an, t_start + u, t_start)
        S.dyn = dyn
        S.cam = cam
        S.night = an['night']
    return Shot(t0, draw, name='708 the Hel-road: he rides home with the knowledge', seed=1708)


def shots(TM):
    return [s701(TM), s702(TM), s703(TM), s704(TM), s705(TM), s706(TM), s707(TM), s708(TM)]

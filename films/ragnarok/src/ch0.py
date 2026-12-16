"""Myths in Ink, film 2 (Ragnarok): chapter 0 = the cold open (p1-p2) and 'what this film does' (p3-p5).
Starts at film time 0.0, no chapter card (the card for chapter I is ch1's). Every time comes from TM.

Shots (one per sentence: p1-p4 are each one sentence; p5 cuts once, at its semicolon):
  001 p1  THE OPENING FRAME: the grave at Hel's eastern door inks stroke by stroke on umber paper as the first words
          come; Odin on Sleipnir walks in from the right on 'rode down', past the mound to the gate, and stops; he
          steps down on 'stood over a grave', walks back and stands over the mound; on 'forced' he raises his arms
          and chants (breath marks); the turf tears on 'wake' and the Seeress rises to the waist, eyes shut, by
          'death'. The camera pushes in slowly from wide the whole time. Mist drifts low over the ground.
  002 p2  the two-shot (the 'close' grave, already drawn): the Seeress speaks; between them three small pictures are
          breathed out, each on its words: a burning tree ('how the end will come'), a wolf's open jaw ('what will
          kill him'); on 'change nothing at all' they fade; the camera drifts from her mouth along the pictures to
          Odin, who does not move. 'Ragnarok / the whole story' letters in small, lower left, on
          'and that knowing' (about 0:32; nothing is lettered before 0:30).
  003 p3  the story timeline: the line inks left to right and the camera travels with it; the sleeper on 'first bad
          dream', the pyre, the winter and the wolf as the camera passes, the flame on 'last fire', and the small
          green leaf (the only colour so far) on 'green earth'; then a pull back to see the whole line.
  004 p4  the desk: the small worn codex and the larger volume ink; a pan from the one to the other; captions under
          each as it is named ('Codex Regius, c. 1270 / the poems' and 'Snorri Sturluson, c. 1220 / the Edda'), and
          'written in Iceland' small at the top on 'made in Iceland'.
  005 p5  the history timeline: the cross at 1000 on 'year one thousand', the two books at 1220 and 1270 on 'written
          down by Christians', the bracket 'more than two centuries' on its words.
  006 p5  ('this film keeps asking ...') the desk close: the vellum leaf with the quill at the end of a line still
          being written; push in across the leaf to the tiny cross already drawn in the margin (shot 138 returns to it).

Helpers (prefixed ch0_, shared with ch7.py and chend.py, which bookend the film with the same grave and rider):
  ch0_shift(items, dx, dy)          move dynamic items            ch0_alpha(items, k)   fade dynamic items
  ch0_scr(items, cam)               screen-fixed items over a moving camera (titles)
  ch0_Rider(...)                    Odin on Sleipnir, cached per gait phase, moved each frame (cheap)
  ch0_Walker(...)                   a walking figure, cached per phase
  ch0_mist(u, ...)                  low drifting mist bands that lift the umber night a little
  ch0_grave(sk, variant, ...)       the S1 grave with this film's extra atmosphere (ground tufts, a lit mound)
  ch0_breath(sk, ...)               small chant marks rising from a mouth
  ch0_burning_tree(sk, x, y, s)     a small bare tree with ochre flame tongues (fire is never the accent)
  ch0_spear(x, y, s, ang)           a spear as dynamic items, any angle
"""
import math
import numpy as np
import ink2
from ink2 import W, H, Sketch, at_time, seg, poly, arc, ell, ellpoly, smooth, quad, bez, rot, GLOW
import myth
from myth import Shot, drift, env, ss
import cards
import cast
import beasts
import sets
from pal import OCHRE, GOLDW, UMBERW, DARK, STONE, CREAMW, FIRE, EMBER, IRON, SKYW


# =================================================================== small item helpers
def ch0_shift(items, dx, dy=0.0, s=1.0, c=(0.0, 0.0)):
    """move (and optionally scale about c) dynamic items"""
    d = np.array([dx, dy], float)
    c = np.asarray(c, float)
    out = []
    for it in items:
        k = it[0]
        if k == 't':
            p = dict(it[1])
            p['x'] = float((p['x'] - c[0]) * s + c[0] + dx)
            p['y'] = float((p['y'] - c[1]) * s + c[1] + dy)
            p['size'] = p['size'] * s
            out.append(('t',) + (p,) + tuple(it[2:]))
        elif k in ('s', 'r'):
            out.append((k, (np.asarray(it[1]) - c) * s + c + d, it[2] * (s ** 0.6), it[3], it[4]))
        else:
            out.append((k, (np.asarray(it[1]) - c) * s + c + d) + tuple(it[2:]))
    return out


def ch0_alpha(items, k, occ=True):
    """multiply the strength of dynamic items by k (occluders too unless occ=False)"""
    if k >= 0.999:
        return list(items)
    out = []
    for it in items:
        t = it[0]
        if k <= 0.002:
            continue
        if t in ('s', 'r'):
            out.append((t, it[1], it[2], it[3] * k, it[4]))
        elif t == 'w':
            out.append(('w', it[1], it[2], it[3] * k, it[4]))
        elif t == 't':
            out.append(('t', it[1], it[2] * k, it[3], it[4]))
        elif t == 'f':
            if occ:
                out.append(('f', it[1], it[2] * k, it[3]))
        else:
            out.append((t, it[1], it[2] * k, it[3]))
    return out


def ch0_scr(items, cam):
    """items drawn in screen coordinates (as if cam = (1, 960, 540)) -> world items for camera cam, so they stay
    fixed on screen while the camera moves (titles, captions)"""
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


def ch0_camf(S):
    return (lambda u: S.cam(u)) if callable(S.cam) else (lambda u: S.cam)


def ch0_keys(keys):
    """camera from keys [(u, (z, cx, cy))], eased between keys"""
    return lambda u: env(u, keys)


def ch0_retime(sk, i0, a, b, i1=None):
    """re-time sk.items[i0:i1] to ink between shot times a and b, keeping their order"""
    items = sk.items
    i1 = len(items) if i1 is None else i1
    if i1 <= i0:
        return
    beg = min(it[-2] for it in items[i0:i1])
    end = max(it[-2] + it[-1] for it in items[i0:i1])
    k = (b - a) / max(1e-6, end - beg)
    for j in range(i0, i1):
        t0, d = items[j][-2], items[j][-1]
        items[j] = items[j][:-2] + (a + (t0 - beg) * k, max(0.02, d * k))


# =================================================================== the rider and the walker
class ch0_Rider:
    """Odin on Sleipnir as cached dynamic items: each gait phase (nph per stride) is built once at the origin and
    moved each frame. pose: an odin() riding pose. f=-1 rides to the left."""

    def __init__(self, s=0.62, f=-1, layer=40, pose='ride', battle=False, nph=12, sil=False, rider=True, spear=True):
        self.s, self.f, self.L, self.pose, self.battle, self.nph = s, f, layer, pose, battle, nph
        self.sil, self.rider, self.spear = sil, rider, spear
        self.cache = {}

    def _get(self, gait, k):
        key = (gait, k)
        if key not in self.cache:
            ph = k / self.nph
            Hs = beasts.sleipnir(ph, gait if gait != 'stand' else 'stand')
            if self.sil:
                Hs = beasts.silhouette(Hs, 'ink' if self.sil is True else self.sil)
            its = beasts.items(Hs, 0.0, 0.0, self.s, self.f, self.L)
            if self.rider:
                sad = beasts.anchor(Hs, 'saddle', 0.0, 0.0, self.s, self.f)
                R = cast.odin(self.pose, battle=self.battle, spear=self.spear)
                if self.sil:
                    R = cast.shade(R)
                sk = Sketch(5)
                sk.on(self.L + 12)
                sk.at(-100)
                cast.mount(sk, R, sad, self.s, self.f)
                its = its + at_time(sk.items, 1e9)
            self.cache[key] = its
        return self.cache[key]

    def at(self, x, y, gait='walk', phase=0.0):
        k = int(round((phase % 1.0) * self.nph)) % self.nph if gait not in ('stand',) else 0
        return ch0_shift(self._get(gait, k), x, y)


class ch0_Walker:
    """a walking figure whose walk cycle is built once (nph phases) and moved each frame.
    fn: a cast figure function taking stride/lift; pose_kw: its other arguments."""

    def __init__(self, fn, s=1.0, f=1, layer=60, period=1.2, nph=10, **kw):
        self.fn, self.s, self.f, self.L, self.per, self.nph, self.kw = fn, s, f, layer, period, nph, kw
        self.cache = {}

    def _get(self, k):
        if k not in self.cache:
            st, lf = cast.walk_params(k / self.nph * self.per, self.per)
            F = self.fn(stride=st, lift=lf, **self.kw)
            sk = Sketch(7)
            sk.on(self.L)
            sk.at(-100)
            cast.put(sk, F, 0.0, 0.0, self.s, self.f)
            self.cache[k] = at_time(sk.items, 1e9)
        return self.cache[k]

    def at(self, u, x, y):
        k = int((u % self.per) / self.per * self.nph) % self.nph
        return ch0_shift(self._get(k), x, y)


def ch0_still(F, x, y, s, f, layer):
    """a figure, complete, as dynamic items"""
    sk = Sketch(7)
    sk.on(layer)
    sk.at(-100)
    cast.put(sk, F, x, y, s, f)
    return at_time(sk.items, 1e9)


# =================================================================== atmosphere
def ch0_mist(u, y0=880, y1=1010, x0=-200, x1=2200, a=0.16, n=3, speed=9.0, layer=9, seed=3):
    """low mist: a few long soft bands drifting sideways; GLOW washes, so they lift the umber night a little"""
    out = []
    rng = np.random.default_rng(seed)
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        th = 18 + 10 * rng.random()
        ph = rng.random() * 6.28
        dx = (u * speed * (1 + 0.4 * i)) % 600
        xs = np.linspace(x0 - 600 + dx, x1 + dx, 40)
        top = yy - th - 9 * np.sin(xs / 210 + ph + u * 0.05)
        bot = yy + th + 7 * np.sin(xs / 170 + ph * 1.7)
        P = np.vstack([np.stack([xs, top], 1), np.stack([xs[::-1], bot[::-1]], 1)])
        out.append(('w', P, GLOW, a * (0.7 + 0.3 * math.sin(u * 0.4 + i)), layer + 0.1 * i))
    return out


def ch0_grave(sk, variant='night', t0=0.0, pre=False, dur=None, layer=0, seed=201):
    """S1 the grave (sets.set_grave) plus this film's extra atmosphere: a few dead grass tufts and pebbles on the
    near ground (inked after the set), and a faint light lifting the mound (the Seeress's place)"""
    i0 = len(sk.items)
    an = sets.set_grave(sk, variant, t0=t0, pre=pre, dur=dur, layer=layer, seed=seed)
    if not pre:
        ch0_reorder(sk, i0, len(sk.items), t0, dur or 8.0)
    rng = np.random.default_rng(seed + 9)
    sk.on(layer + 7)
    if not pre:
        sk.at(t0 + (dur or 8.0) * 0.8)
    else:
        sk.at(sets.PRE_T + 1)
    gr = an['ground']
    xs = rng.uniform(40, 1880, 16)
    for x in xs:
        if variant == 'night' and 660 < x < 1380:
            continue
        if variant == 'close' and 240 < x < 1900:
            continue
        y = gr(x) + rng.uniform(30, 150)
        for j in range(rng.integers(3, 6)):
            a_ = rng.uniform(-0.5, 0.5)
            L = rng.uniform(12, 26)
            p0 = np.array([x + j * 4 - 8, y])
            sk.add(np.array([p0, p0 + [math.sin(a_) * L, -L]]), w=1.1, a=0.55, wob=0.3, dur=0.06)
    mx, my = an['mound']
    sk.on(layer + 1)
    sk.glow(ellpoly(mx, my + 30, 420, 230, 30), a=0.22, dur=3.0)
    sk.on(layer)
    return an


def ch0_reorder(sk, i0, i1, T0, D, stages=None):
    """re-time a drawn set (sk.items[i0:i1]) so it inks the way an illustrator would over [T0, T0 + D]: the long
    contours first (wall line, ground, gate, mound), then the middle strokes, then the small detail (stones,
    hatching, pebbles, stars), with each wash bleeding in after the lines it belongs under. An occluder goes down
    with the stroke that follows it."""
    from ink2 import plen
    st = stages or dict(L=(0.0, 0.30, 0.9), M=(0.18, 0.62, 0.35), S=(0.34, 0.97, None), k=(0.40, 0.97, 0.3),
                        w=(0.30, 0.90, 1.8))
    items = sk.items
    cls = {}
    for j in range(i0, i1):
        it = items[j]
        if it[0] in ('s', 'r'):
            L = plen(it[1])
            c = 'L' if L > 400 else ('M' if L > 80 else 'S')
        elif it[0] in ('w',):
            c = 'w'
        elif it[0] == 'f':
            c = 'f'
        else:
            c = 'k'
        cls.setdefault(c, []).append(j)
    new = {}
    for c, js in cls.items():
        if c == 'f':
            continue
        a, b, dd = st[c]
        js = sorted(js, key=lambda j: items[j][-2])
        n = max(1, len(js))
        for r, j in enumerate(js):
            t = T0 + D * (a + (b - a) * r / n)
            d = items[j][-1] if dd is None else dd
            new[j] = (t, max(0.03, min(d, D * 0.25)))
    for j in cls.get('f', []):
        nxt = [new[q][0] for q in range(j + 1, i1) if q in new]
        new[j] = (min(nxt[:1] or [T0]), 0.05)
    for j, (t, d) in new.items():
        items[j] = items[j][:-2] + (t, d)


def ch0_breath(t0, x, y, f=1, s=1.0, n=4, every=0.55, life=2.2, u=0.0, layer=70):
    """chant marks: small curls rising from a mouth at (x, y) toward +x*f, one every `every` s from t0, each living
    `life` s (rising, opening, fading). Dynamic items at u."""
    out = []
    if u < t0:
        return out
    for i in range(n * 3):
        tb = t0 + i * every
        q = (u - tb) / life
        if q < 0 or q > 1:
            continue
        cx = x + f * (14 + 70 * q) * s
        cy = y - (6 + 60 * q) * s + 8 * math.sin(i * 1.7) * s
        r = (5 + 9 * q) * s
        P = arc(cx, cy, r, r * 0.8, 200 if f > 0 else -20, 200 + 230 if f > 0 else -20 - 230, 16)
        if f < 0:
            P = P[::-1]
        a = 0.75 * min(1.0, q * 6) * (1 - q) ** 1.2
        out.append(('s', P, 1.5 * s ** 0.6, a, layer))
    return out


def ch0_burning_tree(sk, x, y, s=1.0, flames=True, a=0.85):
    """a small bare tree (an ash: trunk, three roots, forked crown) with ochre flame tongues in its branches.
    (x, y) = the foot of the trunk. Ink line + ochre/ember washes; never the accent."""
    P = lambda *pts: np.asarray(pts, float) * s + (x, y)
    sk.add(P((0, 0), (-4, -60), (-2, -120)), w=2.4 * s ** 0.6, a=a, dur=0.25)
    sk.add(P((14, 0), (10, -60), (8, -120)), w=2.4 * s ** 0.6, a=a, dur=0.25)
    for r in (((0, 0), (-20, 8), (-44, 12)), ((12, 0), (32, 8), (54, 14)), ((6, 0), (4, 10), (0, 20))):
        sk.add(smooth(*[tuple(np.asarray(p) * s + (x, y)) for p in r]), w=1.8 * s ** 0.6, a=a, dur=0.12)
    br = [((2, -110), (-30, -150), (-70, -170)), ((6, -118), (10, -170), (2, -214)),
          ((8, -112), (44, -150), (80, -176)), ((-20, -140), (-40, -190), (-50, -206)),
          ((30, -140), (56, -190), (64, -210)), ((-50, -160), (-86, -168), (-100, -150)),
          ((60, -166), (96, -170), (108, -150))]
    for b in br:
        sk.add(smooth(*[tuple(np.asarray(p) * s + (x, y)) for p in b]), w=1.6 * s ** 0.6, a=a, dur=0.12)
    if flames:
        rng = np.random.default_rng(int(x) % 31)
        for (fx, fy, fh) in ((-60, -170, 46), (0, -212, 54), (64, -184, 50), (-24, -150, 34), (36, -150, 36),
                             (90, -156, 30), (-92, -150, 28)):
            h, w_ = fh * s, fh * 0.36 * s
            cx, cy = x + fx * s, y + fy * s
            tip = (cx + rng.uniform(-6, 6) * s, cy - h)
            Pf = smooth((cx - w_, cy), (cx - w_ * 0.8, cy - h * 0.45), (cx - w_ * 0.2, cy - h * 0.8), tip,
                        (cx + w_ * 0.3, cy - h * 0.7), (cx + w_ * 0.9, cy - h * 0.4), (cx + w_, cy))
            sk.wash(Pf, FIRE, 0.55, dur=0.4)
            sk.wash(ellpoly(cx, cy - h * 0.3, w_ * 0.5, h * 0.3, 12), EMBER, 0.45, dur=0.4)
            sk.add(Pf, w=1.2 * s ** 0.6, a=0.75, dur=0.1)


def ch0_spear(x, y, s, ang, L=300.0, layer=70, a=0.85):
    """a spear (shaft, leaf-shaped iron head, a binding) as dynamic items: (x, y) its middle, ang its angle
    (0 = pointing right, + clockwise)"""
    c = np.array([x, y], float)
    d = np.array([math.cos(ang), math.sin(ang)])
    nrm = np.array([-d[1], d[0]])
    b = c - d * L * 0.5 * s
    tip = c + d * L * 0.5 * s
    hb = tip - d * 40 * s
    out = [('s', np.array([b, hb]), 2.2 * s ** 0.6, a, layer)]
    head = np.array([hb, hb + d * 12 * s + nrm * 7 * s, tip, hb + d * 12 * s - nrm * 7 * s, hb])
    out.append(('f', head, 1.0, layer))
    out.append(('w', head, IRON, 0.6 * a, layer))
    out.append(('s', head, 1.6 * s ** 0.6, a, layer))
    for k in range(3):
        p = hb - d * (6 + 5 * k) * s
        out.append(('s', np.array([p + nrm * 3.5 * s, p - nrm * 3.5 * s]), 1.2 * s ** 0.6, a * 0.8, layer))
    return out


def ch0_glow(x, y, rx, ry, a, layer=1):
    return ('w', ellpoly(x, y, rx, ry, 28), GLOW, a, layer)


# =================================================================== 001 the opening frame
def s001(TM):
    t_end = TM.ps(2) - 0.25

    def draw(S):
        sk = S.sk
        # the set inks from just before the first frame: strokes are already under way on frame 1
        an = ch0_grave(sk, 'night', t0=-0.8, dur=8.2, layer=0)
        gr = an['ground']
        mx, my = an['mound']
        T = S.t
        t_rode, t_dead = T(TM.w(1, 'rode')), T(TM.we(1, 'the dead'))
        t_stood, t_grave = T(TM.w(1, 'stood over')), T(TM.we(1, 'a grave'))
        t_forced, t_wake = T(TM.w(1, 'forced')), T(TM.w(1, 'wake'))
        t_death = T(TM.we(1, 'of death'))
        yr = 1000.0                                    # the rider's way: well in front of the mound
        x_in, x_stop = 2080.0, 470.0
        rider = ch0_Rider(s=0.66, f=-1, layer=40, pose='ride', nph=12)
        t_r0 = t_rode - 0.2
        t_r1 = max(t_r0 + 2.6, t_dead + 0.5)           # arrives at the gate as 'dead' ends
        t_down = max(t_r1 + 0.25, t_stood)             # steps down on 'stood'
        t_walk0 = t_down + 0.55
        x_odin = 610.0
        t_walk1 = t_walk0 + 1.5
        walker = ch0_Walker(cast.odin, s=0.66, f=1, layer=60, period=1.25, nph=10, pose='walk')
        F_mount = cast.odin('mount')
        F_over = cast.odin('stand_over')
        F_raise = cast.odin('arms_raised')
        t_raise = max(t_walk1 + 0.3, t_forced)
        t_rise0 = t_wake - 0.3                          # the turf tears on 'wake'
        t_rise1 = min(t_death - 0.2, t_rise0 + 3.4)
        still_cache = {}

        def odin_still(F, key, x):
            if key not in still_cache:
                still_cache[key] = ch0_still(F, 0.0, 0.0, 0.66, 1, 60)
            return ch0_shift(still_cache[key], x, yo(x))

        turf = an['dyn']['turf']
        yo = lambda x: an['odin'][1] + (yr - an['odin'][1]) * max(0.0, min(1.0, (x_odin - x) / (x_odin - x_stop - 40)))
        seer_cache = {}

        def dyn(u):
            out = ch0_alpha(ch0_mist(u, y0=860, y1=1040, a=0.14), min(1.0, max(0.0, (u - 3.0) / 3.0)))
            # the rider: in from the right, walking (a steady, unhurried pace), slowing to a stop at the gate
            if t_r0 <= u:
                q = min(1.0, (u - t_r0) / (t_r1 - t_r0))
                k = 1 - (1 - q) ** 1.8
                x = x_in + (x_stop - x_in) * k
                if u < t_r1:
                    out += rider.at(x, yr, 'walk', phase=(x_in - x) / 210.0)
                elif u < t_down:
                    out += rider.at(x_stop, yr, 'stand')
                else:
                    # the rider has stepped down: the horse stands; Odin beside it (mount pose, one foot still up)
                    out += ch0_shift(horse_only._get('stand', 0), x_stop, yr)
            if t_down <= u < t_walk0:
                out += odin_still(F_mount, 'mount', x_stop + 40)
            elif t_walk0 <= u < t_walk1:
                q = ss((u - t_walk0) / (t_walk1 - t_walk0))
                x = x_stop + 40 + (x_odin - x_stop - 40) * q
                out += walker.at(u, x, yo(x))
            elif u >= t_walk1:
                out += odin_still(F_raise if u >= t_raise else F_over, 'raise' if u >= t_raise else 'over', x_odin)
                if u >= t_raise:
                    hx, hy = x_odin + 44 * 0.66, yo(x_odin) - 250 * 0.66
                    out += ch0_breath(t_raise + 0.2, hx, hy, f=1, s=0.9, u=u, layer=75, n=int((t_rise1 - t_raise) / 0.55) // 3 + 1)
            # the turf tears and the Seeress rises (eyes shut) out of the mound
            if u >= t_rise0:
                k = min(1.0, (u - t_rise0) / 0.9)
                out += turf(u, k)
                rq = max(0.0, min(1.0, (u - t_rise0 - 0.5) / max(0.5, t_rise1 - t_rise0 - 0.5)))
                key = int(rq * 40)
                if key > 0:
                    if key not in seer_cache:
                        sk2 = Sketch(9)
                        sk2.on(an['behind_layer'])
                        sk2.at(-100)
                        cast.put_seeress(sk2, cast.seeress('rise'), mx, my + 6, 0.66, -1, rise=key / 40.0)
                        seer_cache[key] = at_time(sk2.items, 1e9)
                    out += seer_cache[key]
                    out.append(ch0_glow(mx, my - 60, 150, 140, 0.25 * rq, layer=2))
            return out

        horse_only = ch0_Rider(s=0.66, f=-1, layer=40, rider=False)
        S.dyn = dyn
        S.night = 0.74
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_r1, (1.08, 920, 570)), (t_rise1 + 0.4, (1.68, 860, 752)),
                          (S.dur, (1.72, 862, 756))])
    return Shot(0.0, draw, name='001 the grave at Hel\'s door (opening frame)', seed=1001)


# =================================================================== 002 the two-shot: what she tells him
def ch0_title_items(t0):
    """'Ragnarok / the whole story', small, lower left, in screen coordinates (a soft light under it)"""
    sk = Sketch(11)
    sk.on(95)
    cards.opening_title(sk, t0=t0, x=110, y=930, dur=1.6, lift=0.55)
    return myth.soften_fades(sk.items)


def s002(TM):
    t0 = TM.ps(2) - 0.25

    def draw(S):
        sk = S.sk
        an = ch0_grave(sk, 'close', pre=True, layer=0)
        T = S.t
        gx, gy = an['odin']
        mx, my = an['mound']
        s = 1.55
        sk.on(an['behind_layer'])
        cast.put_seeress(sk, cast.seeress('speak'), mx, my + 6, s, -1, rise=1.0)
        sk.on(30)
        cast.put(sk, cast.odin('stand_over'), gx + 40, gy, s, 1)
        mouth = (mx - 44 * s, my - 222 * s)
        t_tree, t_jaw = T(TM.w(2, 'how the end')), T(TM.w(2, 'what will kill'))
        t_know, t_title = T(TM.w(2, 'knowing')), T(TM.w(2, 'and that knowing'))
        t_gone = T(TM.w(2, 'nothing at all'))
        # the three breathed pictures, each in its own sketch (reveal times shot-local), with a soft light behind
        pics = []
        sk1 = Sketch(21); sk1.on(60); sk1.at(t_tree)
        ch0_burning_tree(sk1, 950, 660, s=0.92)
        pics.append((sk1.items, (950, 560, 160, 150), t_tree))
        sk2 = Sketch(22); sk2.on(60); sk2.at(t_jaw)
        cards.story_emblem(sk2, 3, 690, 470, s=1.15)
        pics.append((sk2.items, (682, 473, 135, 95), t_jaw))
        pics = [(myth.soften_fades(it), g, ta) for it, g, ta in pics]
        title = ch0_title_items(t_title)

        def dyn(u):
            out = ch0_mist(u, y0=960, y1=1100, a=0.12)
            gone = 1.0 - ss((u - t_gone) / 1.6)
            for its, (x, y, rx, ry), ta in pics:
                if u < ta:
                    continue
                k = min(1.0, (u - ta) / 0.8) * gone
                out += ch0_alpha(at_time(its, u), gone, occ=False)
                out.append(('w', ellpoly(x, y, rx, ry, 30), GLOW, 0.55 * k, 1))
            out += ch0_scr(at_time(title, u), cam(u))
            return out
        cam = ch0_keys([(0.0, (1.5, mouth[0] - 120, mouth[1] + 60)), (T(TM.w(2, 'exactly')), (1.3, 800, 620)),
                        (t_know + 0.4, (1.32, 740, 628)), (t_gone, (1.5, 610, 650)), (S.dur, (1.55, 600, 652))])
        S.cam = cam
        S.dyn = dyn
        S.night = 0.74
    return Shot(t0, draw, name='002 the Seeress speaks: what she tells him', seed=1002)


# =================================================================== 003 the story timeline
def ch0_group_retime(items, groups):
    """groups: {key: (indices, a, b)} -> re-time each group of items to ink between a and b, keeping their order"""
    for key, (idx, a, b) in groups.items():
        if not idx:
            continue
        beg = min(items[j][-2] for j in idx)
        end = max(items[j][-2] + items[j][-1] for j in idx)
        k = (b - a) / max(1e-6, end - beg)
        for j in idx:
            t0, d = items[j][-2], items[j][-1]
            items[j] = items[j][:-2] + (a + (t0 - beg) * k, max(0.02, d * k))


def ch0_item_x(it):
    if it[0] == 't':
        return float(it[1]['x'])
    P = np.asarray(it[1], float)
    return float(P[:, 0].mean())


def ch0_item_span(it):
    if it[0] == 't':
        return 0.0
    P = np.asarray(it[1], float)
    return float(np.ptp(P[:, 0]))


def s003(TM):
    t0 = TM.ps(3) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        sk.on(10)
        i0 = len(sk.items)
        cards.timeline(sk, 'story', t0=0.0, dur=8.0, upto=6)
        items = sk.items
        tk = [T(TM.w(3, 'first bad dream')) - 0.1]
        tf = T(TM.w(3, 'last fire')) + 0.1
        for k in (1, 2, 3):
            tk.append(tk[0] + 0.5 + (tf - tk[0] - 0.6) * k / 4)
        tk.append(tf)
        tk.append(T(TM.w(3, 'green earth')) + 0.1)
        groups = {'furn': ([], -1.0, 1.0), 'line': ([], 0.8, T(TM.we(3, 'in order')) + 0.3)}
        for k in range(6):
            groups[k] = ([], tk[k], tk[k] + (1.6 if k == 5 else 0.9))
        for j in range(i0, len(items)):
            it = items[j]
            span = ch0_item_span(it)
            if span > 1500:
                key = 'line' if (it[0] == 's' and abs(np.asarray(it[1])[:, 1].mean() - (cards.STORY_Y + 120)) < 8) \
                    else 'furn'
            else:
                x = ch0_item_x(it)
                if x < cards.STORY_X0 - 260:
                    key = 'furn'
                else:
                    key = int(max(0, min(5, round((x - cards.STORY_X0) / cards.STORY_DX))))
            groups[key][0].append(j)
        ch0_group_retime(items, groups)
        # the film's subject, lettered as it is named: held on the screen (between the upper band and the emblems)
        # while the camera travels, so it is never cut by the frame
        tk_ = Sketch(13)
        tk_.on(12)
        tk_.at(T(TM.w(3, 'Ragnarok')) - 0.1)
        tk_.text('Ragnarok', 960, 262, size=112, font='serif', dur=0.9)
        tk_.at(T(TM.w(3, 'the Norse end')))
        tk_.text('the Norse end of the world', 960, 346, size=54, font='serif_i', a=0.9, dur=0.6)
        ttl = myth.soften_fades(tk_.items)
        xl = cards.STORY_X0 + 5 * cards.STORY_DX
        t_past = T(TM.w(3, 'and then past'))
        # travel: the line's start (the dream at the left, inside the title-safe margin), along it as the emblems
        # come, then on past the fire to rest on the last three (the wolf, the fire, the green leaf)
        cam = ch0_keys([(0.0, (0.72, 1590, 560)), (tk[0] + 0.9, (0.72, 1615, 560)), (tf + 0.5, (0.72, 2290, 560)),
                        (t_past, (0.72, 2300, 560)), (tk[5] + 0.3, (1.0, 3040, 540)), (S.dur, (1.03, 3060, 540))])
        S.cam = cam
        S.dyn = lambda u: ch0_scr(at_time(ttl, u), cam(u))
        S.night = 0.0
    return Shot(t0, draw, name='003 the story timeline: dream to green earth', seed=1003)


# =================================================================== 004 the two books
def ch0_caption(sk, x, y, name, sub, t, size=46, layer=80):
    """a small two-line label centred at (x, y): the name, then an italic line; lettered fast and whole"""
    L = sk.layer
    sk.on(layer)
    sk.at(t)
    sk.text(name, x, y, size=size, font='serif', dur=0.5)
    sk.at(t + 0.35)
    sk.text(sub, x, y + size * 1.05, size=int(size * 0.82), font='serif_i', a=0.9, dur=0.5)
    sk.on(L)


def s004(TM):
    t0 = TM.ps(4) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        an = sets.set_desk(sk, 'books', t0=-1.4, dur=2.6, layer=0)      # under way at the cut
        cx0, cy0, cx1, cy1 = an['codex']['rect']
        vx0, vy0, vx1, vy1 = an['volume']['rect']
        ccx, vcx = (cx0 + cx1) / 2, (vx0 + vx1) / 2
        hdr = Sketch(14)
        hdr.on(80)
        hdr.at(T(TM.w(4, 'Iceland')) - 0.1)
        hdr.text('made in Iceland', 960, 120, size=46, font='serif', dur=0.5)       # held on the screen, title-safe
        ch0_caption(sk, ccx, cy1 + 70, 'Codex Regius, c. 1270', 'the Poetic Edda', T(TM.w(4, 'twelve seventy')) - 0.2)
        ch0_caption(sk, vcx, vy1 + 62, 'Snorri Sturluson, c. 1220', 'the Edda, a handbook of myth',
                    T(TM.w(4, 'twelve twenty')) - 0.2)
        t_col, t_hb = T(TM.w(4, 'a collection')), T(TM.w(4, "and a poets'"))
        # in on the codex, then across to the volume, framed so the codex's caption stays whole (title-safe)
        cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_col - 0.3, (1.02, 950, 545)), (t_col + 1.6, (1.4, ccx + 60, 600)),
                        (t_hb - 0.2, (1.42, ccx + 70, 602)), (t_hb + 2.0, (1.25, 1000, 600)),
                        (S.dur - 1.5, (1.08, 960, 565)), (S.dur, (1.06, 960, 565))])
        S.cam = cam
        # the header goes before the camera moves in, so the books never run into it
        S.dyn = lambda u: ch0_scr(ch0_alpha(at_time(hdr.items, u), 1.0 - ss((u - t_col - 0.2) / 0.6), occ=False), cam(u))
        S.night = 0.0
    return Shot(t0, draw, name='004 the desk: the two books', seed=1004)


# =================================================================== 005 the history timeline
def s005(TM):
    t0 = TM.ps(5) - 0.25

    def draw(S):
        sk = S.sk
        T = S.t
        sk.on(10)
        cards.timeline(sk, 'history', t0=-1.2, dur=2.4, x_from=760, x_to=3000, marks=())      # under way at the cut
        cards.tl_mark(sk, 'iceland', t0=T(TM.w(5, 'year one')) - 0.4, dur=1.2)
        tw = T(TM.w(5, 'written down'))
        cards.tl_mark(sk, 'snorri', t0=tw - 0.1, dur=1.0)
        cards.tl_mark(sk, 'codex', t0=tw + 0.7, dur=1.0)
        cards.tl_span(sk, 'iceland', 'codex', 'more than two centuries', t0=T(TM.w(5, 'more than')) - 0.1, dur=1.2)
        xi, xs, xc = cards._tl_cx('iceland'), cards._tl_cx('snorri'), cards._tl_cx('codex')
        S.cam = ch0_keys([(0.0, (1.15, xi + 60, 600)), (T(TM.w(5, 'year one')) + 1.0, (1.15, xi + 140, 640)),
                          (tw + 1.4, (1.1, 2235, 620)), (T(TM.w(5, 'more than')) + 1.2,
                                                                        (0.98, (xi + xc) / 2 + 20, 690)),
                          (S.dur, (1.0, (xi + xc) / 2 + 20, 690))])
        S.night = 0.0
    return Shot(t0, draw, name='005 the history timeline: 1000, 1220, 1270', seed=1005)


# =================================================================== 006 the leaf and the cross in its margin
def s006(TM):
    t0 = TM.w(5, 'this film keeps') - 0.25

    def draw(S):
        sk = S.sk
        sk.on(2)
        sk.at(0.0)
        i0 = len(sk.items)
        lf = sets.set_desk_leaf(sk, 930, 540, s=1.0, written=17, rows=22, seed=8)
        ch0_retime(sk, i0, -1.4, 0.9)
        (rx0, ry), (rx1, _) = lf['row_y'](17)
        xc, yc = lf['cross']
        qsk = Sketch(3)
        qsk.on(30)
        qsk.at(-100)
        sets.set_desk_quill(qsk, 0.0, 0.0, s=0.72, ang=-0.75)
        quill = at_time(qsk.items, 1e9)
        rng = np.random.default_rng(6)
        word = []
        x = rx0
        while x < rx1 - 30:
            w_ = rng.uniform(26, 70)
            word.append((x, min(rx1, x + w_)))
            x += w_ + rng.uniform(9, 14)
        t_w0, t_w1 = 0.6, S.dur * 0.62

        def dyn(u):
            q = max(0.0, min(1.0, (u - t_w0) / (t_w1 - t_w0)))
            xn = rx0 + (rx1 - rx0) * q
            out = []
            for a, b in word:
                if xn <= a:
                    break
                bb = min(b, xn)
                xs = np.arange(a, bb, 3.0)
                if len(xs) < 2:
                    continue
                ys = ry - 4 + 4.5 * np.abs(np.sin((xs - a) * 0.55)) + 1.5 * np.sin(xs * 1.7)
                out.append(('s', np.stack([xs, ys], 1), 1.3, 0.85, 20))
            # the quill: rests at the end of the line once it is written
            bob = 3 * math.sin(u * 11) if q < 1 else 0.0
            out += ch0_shift(quill, xn, ry + 2 + bob)
            return out
        S.dyn = dyn
        S.cam = ch0_keys([(0.0, (1.35, (rx0 + rx1) / 2 - 60, ry - 40)), (t_w1, (1.6, (rx1 + xc) / 2, (ry + yc) / 2)),
                          (S.dur, (2.5, xc - 20, yc + 10))])
        S.night = 0.0
    return Shot(t0, draw, name='006 the leaf: the cross in the margin', seed=1006)


def shots(TM):
    return [s001(TM), s002(TM), s003(TM), s004(TM), s005(TM), s006(TM)]

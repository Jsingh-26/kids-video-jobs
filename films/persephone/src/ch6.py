"""Myths in Ink, film 1 (Persephone and Hades): CHAPTER VI 'What Happened at Eleusis' (parts 58-69; part 57 too
if myth.CHAPTERS ever moves the card before it). The film's close: the pilgrims' road, the night in the Telesterion
with its blank centre, the secret, the end of the rites, then 'what it was for' (p63-p69, slower and quieter) down to
Demeter with a torch in each hand on the night road. The end card after p69 belongs to chend.py.

Shots (all timed with TM, never fixed seconds):
  chapter card VI
  (p57 only if the chapter starts at 57: Hymn 480 quote card; the plain of shades with a small lit group)
  601 the Sacred Way: the procession walks in (parallax pan)      602 men and women, free and slaves, a Roman
  603 map of Attica, the Sacred Way inked in red                   604 'as Demeter fasted' (the veiled stranger)
  605 the kykeon bowl fills                                        606 the Telesterion at night, torchbearers
  607 inside: the forest of columns, the blank; finger to lips    608 Cicero
  609 the Athenian year: Boedromion, Anthesterion                  610 one ear of grain, lit in the dark
  611 timeline: Theodosius                                         612 the ruin today (Alaric)
  613a 'What it was for' (heading)  613 the year wheel, she rises in spring   614 the Hymn's 495 lines, a few red
  615 summer or winter: jars under the sun, then snow              616 Demeter's grief (bust)
  617 Foley's edition; a mother and a daughter   618 the frieze: the wedding   618b the abduction, Demeter's torch
  619 Demeter refuses, Olympus far above                           620 Persephone, queen below
  621 she goes down the stair; Demeter above with a torch          622 initiates standing in the dark before the blank
  623 mother and daughter, a carved relief                         624 a torch in each hand, walking the earth (last)

Helpers added here (the kit lacked them): ch6_Walker (cached walk cycles moved per frame: cheap processions),
ch6_shift (move dynamic items), ch6_stair_walk (a figure going down a stair tread by tread), ch6_par (parallax of a
set drawn in its own sketch).
"""
import math
import numpy as np
import myth
import cast
import sets
import cards
import ch5
from myth import Shot, drift, env, ss
from ink2 import Sketch, at_time, seg, poly, arc, ell, ellpoly, smooth, quad, GLOW
from pal import OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WINE, FIRE


# =================================================================== helpers
def ch6_shift(items, dx, dy=0.0):
    """move dynamic items by (dx, dy)"""
    d = np.array([dx, dy], float)
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
        else:
            out.append((it[0], np.asarray(it[1]) + d) + tuple(it[2:]))
    return out


class ch6_Walker:
    """a walking figure whose walk cycle is built once (nph phases) and moved each frame: cheap enough for a
    procession of six to ten. fn = a cast figure function taking stride/lift (girl, demeter, persephone ...)."""

    def __init__(self, fn, s=1.0, f=1, layer=60, period=1.2, nph=10, seed=7, phase=0.0, **kw):
        self.fn, self.s, self.f, self.L, self.per, self.nph, self.seed, self.ph, self.kw = \
            fn, s, f, layer, period, nph, seed, phase, kw
        self.cache = {}

    def _get(self, k):
        if k not in self.cache:
            st, lf = cast.walk_params(self.per * k / self.nph, self.per)
            F = self.fn(stride=st, lift=lf, **self.kw)
            its = cast._fig_items(F, 0.0, 0.0, self.s, self.f, self.L, self.seed)
            tor = []
            for name in ('torch_n', 'torch_f'):
                if name in getattr(F, 'anchors', {}):
                    p = cast._map(np.array(F.anchors[name]), 0.0, 0.0, self.s, self.f)
                    tor.append((float(p[0]), float(p[1]), self.L + (8 if name == 'torch_n' else 1)))
            self.cache[k] = (its, tor)
        return self.cache[k]

    def items(self, u, x, y, light=0.75, flames=True, glow_r=None):
        k = int(math.floor((u / self.per + self.ph) * self.nph)) % self.nph
        its, tor = self._get(k)
        out = ch6_shift(its, x, y)
        if flames:
            for i, (tx, ty, L) in enumerate(tor):
                out += cast.flame(u, x + tx, y + ty + 3 * self.s, self.s, L, size=1.0, light=light, glow_r=glow_r,
                                  seed=self.seed + i)
        return out


def ch6_par(bg, depth, cam, cx0, cy0=None):
    """dyn function: the set in sketch bg with its layers shifted for parallax as the camera pans.
    depth {layer: k} (k = 0 far ... 1 near); layers not listed move with the camera (k = 1)."""
    def f(u):
        c = cam(u) if callable(cam) else cam
        dx = c[1] - cx0
        dy = 0.0 if cy0 is None else c[2] - cy0
        sh = {L: ((1 - k) * dx, (1 - k) * dy) for L, k in depth.items() if k < 1}
        return sets.parallax_items(at_time(bg.items, u), sh)
    return f


def ch6_stair_walk(u, treads, i0, t_step, s, layer, fig_kw=None, seed=5, f=1):
    """Persephone going down a stair one tread per t_step seconds from tread i0 (treads: points on the tread
    midline, top first). The swinging foot reaches down to the next tread, then the body lowers onto it, so the
    planted foot never slides and she never walks on air."""
    fig_kw = fig_kw or {}
    n = len(treads)
    q = max(0.0, u / t_step)
    i = int(q)
    p = q - i
    a = min(n - 1, i0 + i)
    b = min(n - 1, a + 1)
    A, B = np.array(treads[a]), np.array(treads[b])
    r = (B[1] - A[1]) / s                       # riser in figure units
    sw = 1 if i % 2 == 0 else -1                # which foot leads this step (+1: the near foot)
    if p < 0.5:                                 # the leading foot swings from the tread above down to the next
        k = ss(p / 0.5)
        pos = A + (B - A) * 0.12 * k
        lead = (r * (1 - 2 * k)) if i > 0 else (-r * k)
        trail = 0.0
        stride = sw * (-0.45 + 0.9 * k)
    else:                                       # the body lowers onto it; the other foot stays on its tread
        k = ss((p - 0.5) / 0.5)
        pos = A + (B - A) * (0.12 + 0.88 * k)
        lead = -r * (1 - k)
        trail = r * k
        stride = sw * 0.45
    lead, trail = max(-9.0, min(9.0, lead * 0.25)), min(9.0, trail * 0.25)   # the chiton hides the feet: small lifts
    lift = (lead, trail) if sw > 0 else (trail, lead)      # (near, far); lift > 0 raises a foot, < 0 lowers it
    F = cast.persephone('walk', crown=True, stride=stride, lift=lift, tilt=0.12, expr='calm', **fig_kw)
    return cast._fig_items(F, float(pos[0]), float(pos[1]), s, f, layer, seed)


def ch6_shade_items(its, a_line=0.42):
    """a figure's items (dynamic form) as a shade of the dead: opaque (its occluders kept, so nothing shows through),
    filled pale grey and lifted out of the night by a light wash, its lines thin and faint"""
    out, big = [], []
    for it in its:
        k = it[0]
        if k in ('s', 'r'):
            out.append(('s', it[1], it[2] * 0.8, it[3] * a_line, it[4]))
        elif k == 'f':
            out.append(it)
            P = np.asarray(it[1])
            if np.ptp(P[:, 0]) * np.ptp(P[:, 1]) > 1500:        # light and grey only on the big forms (cheap)
                big.append(it)
        elif k == 'k':
            out.append(('s', np.vstack([it[1], it[1][:1]]), 1.0, a_line, it[-1]))
    # one light wash and one grey wash per shade, over its whole outline
    if big:
        L = max(it[-1] for it in big)
        P = np.vstack([np.asarray(it[1]) for it in big])
        hull = _hull(P)
        out.append(('w', hull, GLOW, 0.36, L))
        out.append(('w', hull, STONE, 0.2, L))
    return out


def _hull(P):
    """convex hull of points (monotone chain)"""
    P = sorted(set(map(tuple, np.round(P, 1))))
    if len(P) < 3:
        return np.array(P)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def ch6_caption(sk, *a, **kw):
    """cards.caption on a layer in front of every set (sets' occluders would hide it)"""
    L = sk.layer
    sk.on(200)
    r = cards.caption(sk, *a, **kw)
    sk.on(L)
    return r


def ch6_pin(S, layer=200):
    """call last in a draw: the captions (ch6_caption puts them on layer 200) are lifted out of the scene and kept
    fixed on screen, where they were placed for an unmoved frame, whatever the camera does (inside the safe area)"""
    def L_of(it):
        return it[4] if it[0] in ('s', 'r', 'w') else it[3]
    pins = [it for it in S.sk.items if layer <= L_of(it) < layer + 1]
    if not pins:
        return
    S.sk.items = [it for it in S.sk.items if not (layer <= L_of(it) < layer + 1)]
    ov = Sketch(1)
    ov.items = pins
    pin = ch5.ch5_overlay(ov, S.cam)
    old = S.dyn
    S.dyn = (lambda u: list(old(u)) + pin(u)) if old is not None else pin


def ch6_put(sk, F, x, y, s=1.0, f=1, t0=0.0, dur=1.4, layer=None):
    """cast.put, with the figure inked (lines, then occluders and washes) within t0 .. t0 + dur, so it never hangs
    half transparent for long"""
    if layer is not None:
        sk.on(layer)
    sk.at(t0)
    i0 = len(sk.items)
    cast.put(sk, F, x, y, s, f)
    its = sk.items[i0:]
    if its:
        end = max(it[-2] + it[-1] for it in its)
        k = dur / max(1e-6, end - t0)
        sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - t0) * k, it[-1] * k) for it in its]
        sk.t = t0 + dur
    return F


def ch6_squeeze(sk, i0, t0, dur):
    its = sk.items[i0:]
    if its:
        end = max(it[-2] + it[-1] for it in its)
        k = dur / max(1e-6, end - t0)
        sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - t0) * k, it[-1] * k) for it in its]
        sk.t = t0 + dur


def _cut(TM, k, phrase):
    return TM.w(k, phrase) - 0.25


# =================================================================== the chapter
def shots(TM):
    k0 = min(k for k, v in myth.CHAPTERS.items() if v == 'VI')
    out = [cards.chapter_shot(TM.card_start(k0), None, 'VI', 'What Happened at Eleusis')]
    if k0 <= 57:
        out += _p57(TM, TM.card_end(57))
        t58 = TM.ps(58) - 0.25
    else:
        t58 = TM.card_end(58)
    out += _road(TM, t58)
    out += _rites(TM)
    out += _secret(TM)
    out += _end_of_rites(TM)
    out += _what_for(TM)
    out += _mother(TM)
    out += _close(TM)
    return out


# ------------------------------------------------------------------- p57 (only if the chapter starts there)
def _p57(TM, t0):
    def quote(S):
        """the card frame already there; 'the Hymn's promise' on 'ends with a promise', then the two lines lettered
        as they are spoken, then the reference"""
        sk = S.sk
        cards.meander_border(sk, cards.CARD_RECT, -50.0, 0.5)
        t_pr = max(0.05, S.t(TM.ps(57)))
        t_h = S.t(TM.w(57, 'Happy is he'))
        t_m = S.t(TM.we(57, 'these mysteries'))
        sk.at(t_pr)
        cards.label(sk, "the Hymn's promise", 960, 236, size=40, a=0.85, dur=0.7)
        cards.red_rule(sk, 960, 280, w=90, t0=t_pr + 0.6, dur=0.3)
        lines = cards._quote_lines(['Happy is he among men upon earth', 'who has seen these mysteries'], True)
        size = min(cards.fit_size(l, 76, 1520, 'serif_i') for l in lines)
        lh = size * 1.38
        y0 = 530 - lh / 2
        tot = sum(len(l) for l in lines)
        span = max(1.5, t_m - t_h - 0.1)
        tt = t_h - 0.05
        for k, l in enumerate(lines):
            d = span * len(l) / tot
            sk.at(tt)
            cards._text(sk, l, 960, y0 + k * lh, size=size, font='serif_i', dur=d, adv=1.0)
            t_l2 = tt
            tt += d
        sk.at(t_l2)
        xr, yb = cards.CARD_RECT[2] - 90, cards.CARD_RECT[3] - 100
        cards._text(sk, 'Homeric Hymn to Demeter 480–482', xr, yb - 46, size=40, font='serif_i', anchor='rm', dur=0.5)
        cards._text(sk, 'tr. Hugh G. Evelyn-White', xr, yb, size=36, font='serif_i', anchor='rm', a=0.85, dur=0.4)
        S.cam = drift(1.0, (960, 540), 1.02, (960, 535), S.dur)

    def gloom(S):
        """the plain of the shades: pale, bowed shades of the dead drifting slowly in the umber dark (large, in the
        foreground and middle distance), and to the right a small group of the living with torches in a warm pool of
        light. The camera starts on the lit group and drifts left into the gloom as the words reach 'darkness and
        gloom'."""
        sk = S.sk
        an = sets.set_underworld(sk, 'gloom', pre=True, x0=-300, width=2600, layer=0, lamps=False)
        lit = an.get('lit', (1728, 900))
        gy = 930.0
        # the light: two braziers and a torch, their light an uneven pool on the ground (not a round spotlight)
        sk.on(8).at(-50)
        lamps = [sets.tripod_lamp(sk, lit[0] - 200, gy + 40, 1.0), sets.tripod_lamp(sk, lit[0] + 230, gy + 60, 1.05)]
        for j, (dx, dy, rx, ry, a_) in enumerate(((-200, -90, 300, 230, 0.55), (230, -70, 320, 240, 0.55),
                                                  (20, -170, 330, 300, 0.6), (10, 60, 520, 110, 0.5))):
            sk.on(5 + j)
            sk.glow(ellpoly(lit[0] + dx, gy + dy, rx, ry, 36), a=a_, dur=0.5)
        # the lit group: three initiates, one with a torch, standing in the light (already there at the cut)
        figs_ = []
        for i, (dx, v, p, f) in enumerate(((-90, 0, 'stand', 1), (30, 1, 'torch', 1), (150, 2, 'stand', -1))):
            L = 60 + 12 * i
            sk.on(L).at(-50)
            F = cast.girl(p, role='initiate', variant=v)
            cast.put(sk, F, lit[0] + dx, gy + 40, 1.05, f)
            figs_.append((F, lit[0] + dx, f, L))
        # the shades: figures of the crowd rig turned to pale, bowed forms; each built once and drifted per frame
        spec = [(40, 1110, 1.75, 'villager', 0, 1), (520, 1130, 1.9, 'initiate', 2, -1), (980, 1100, 1.6, 'lord', 1, 1),
                (-140, 1000, 1.15, 'lord', 3, 1), (280, 990, 1.1, 'slave', 0, -1), (760, 1005, 1.2, 'villager', 3, -1),
                (1180, 985, 1.0, 'initiate', 1, 1), (120, 950, 0.75, 'initiate', 1, 1), (640, 945, 0.72, 'villager', 1, -1),
                (1010, 948, 0.7, 'slave', 2, 1)]
        shades = []
        for k, (x, y, sc, role, v, f) in enumerate(sorted(spec, key=lambda q: q[1])):
            F = cast.girl('stand', role=role, variant=v, expr='closed', bow=0.14, tilt=0.18)
            its = cast._fig_items(F, 0.0, 0.0, sc, f, 30 + 3 * k, seed=80 + k)
            shades.append((ch6_shade_items(its), x, y, 9 + 5 * (k % 3), 0.7 + 0.37 * k))
        mist = an['dyn'].get('mist')

        def dyn(u):
            out = mist(u) if mist else []
            for i, p_ in enumerate(lamps):
                out += sets.fire_items(p_[0], p_[1], u, s=0.85, L=9, glow=False, seed=i)
            for its, x, y, v, ph in shades:
                out += ch6_shift(its, x - v * u + 6 * math.sin(u * 0.5 + ph), y + 3 * math.sin(u * 0.8 + ph))
            for F, x, f, L in figs_:
                out += cast.torch_flames(u, F, x, gy + 40, 1.05, f, L, light=0.85)
            return out
        S.dyn = dyn
        t_dead = S.t(TM.w(57, 'once he is dead'))
        t_gl = S.t(TM.w(57, 'darkness and gloom'))
        S.cam = lambda u: (env(u, [(0, 1.08), (t_dead, 1.06), (t_gl + 0.5, 1.12), (S.dur, 1.14)]),
                           env(u, [(0, lit[0] - 330), (max(0.8, t_dead - 1.5), lit[0] - 420), (t_gl + 0.5, 560.0),
                                   (S.dur, 520.0)]),
                           env(u, [(0, 620.0), (S.dur, 640.0)]))
        S.night = an.get('night', 0.78)
    return [Shot(t0, quote, name='600a Hymn 480: happy is he who has seen', seed=600),
            Shot(_cut(TM, 57, 'Whoever has not'), gloom, name='600b darkness and gloom', seed=601)]


# ------------------------------------------------------------------- p58-p59 s1: the road
ROLES_A = [('initiate', 0, 'procession'), ('lord', 1, 'walk'), ('villager', 2, 'procession'), ('slave', 0, 'walk'),
           ('initiate', 3, 'procession'), ('lord', 2, 'procession'), ('initiate', 1, 'walk'), ('roman', 0, 'procession'),
           ('villager', 3, 'walk'), ('initiate', 2, 'procession')]
ROAD = dict(x0=-700, width=3400, seed=121)


def _road_set(sk, pre, t0=0.2, dur=5.0):
    return sets.set_sacred_way(sk, 'road', t0=t0, pre=pre, x0=ROAD['x0'], width=ROAD['width'], layer=0, dur=dur,
                               seed=ROAD['seed'])


def _road(TM, t0):
    v = 92.0          # walking speed, world px/s at s = 0.6

    def a_proc(S):
        bg = Sketch(121)
        an = _road_set(bg, False, 0.0, 1.5)
        ground = an['ground']
        walkers = [ch6_Walker(cast.girl, s=0.6, f=-1, layer=60 + 12 * i, period=1.1, seed=40 + i, phase=0.37 * i,
                              role=r, variant=vv, pose=p) for i, (r, vv, p) in enumerate(ROLES_A)]
        t_in = 1.4
        cam = lambda u: (1.2, env(u, [(0, 1500.0), (2.2, 1500.0), (S.dur, 1500.0 - 0.3 * v * (S.dur - 2.2))]), 610.0)
        S.cam = cam
        par = ch6_par(bg, an['depth'], cam, 1500.0, 610.0)
        wind, sea = an['dyn']['wind'], an['dyn']['sea']

        def dyn(u):
            its = par(u) + sea(u) + wind(u)
            for i, wk in enumerate(walkers):
                x = 2310 + 128 * i - v * (u - t_in)
                if x < cam(u)[1] + 900:
                    its += wk.items(u, x, ground(x) + 6)
            return its
        S.dyn = dyn

    def b_who(S):
        bg = Sketch(121)
        an = _road_set(bg, True)
        ground = an['ground']
        cast_ = [('initiate', 0, 'procession'), ('lord', 1, 'walk'), ('initiate', 2, 'walk'), ('slave', 0, 'procession'),
                 ('roman', 0, 'procession')]
        walkers = [ch6_Walker(cast.girl, s=0.6, f=-1, layer=60 + 12 * i, period=1.1, seed=50 + i, phase=0.31 * i,
                              role=r, variant=vv, pose=p) for i, (r, vv, p) in enumerate(cast_)]
        X = lambda i, u: 760 + 165 * i - v * u
        tw_ = S.t(TM.w(58, 'Men and women'))
        tsl = S.t(TM.w(58, 'slaves'))
        tro = S.t(TM.w(58, 'Roman emperors'))
        keys = [(0, (X(0, 0) + X(1, 0)) / 2), (max(0.5, tw_ + 1.2), (X(1, tw_ + 1.2) + X(2, tw_ + 1.2)) / 2),
                (tsl, X(3, tsl) - 10), (tro + 0.3, X(4, tro + 0.3) - 30), (S.dur, X(4, S.dur) - 60)]
        keys = sorted(keys)
        S.cam = lambda u: (1.75, env(u, keys), 790.0)
        wind, sea = an['dyn']['wind'], an['dyn']['sea']

        def dyn(u):
            its = at_time(bg.items, u) + sea(u) + wind(u)
            for i, wk in enumerate(walkers):
                x = X(i, u)
                its += wk.items(u, x, ground(x) + 6)
            return its
        S.dyn = dyn

    def c_map(S):
        """the map of Attica the viewer has seen (Chapter II): there, finished, at the cut; only the Sacred Way inks in,
        in red, as it is named. The card frame stays whole (zoom no more than 1.03) and every label in the safe area."""
        sk = S.sk
        i0 = len(sk.items)
        m = cards.map_card(sk, 'attica', t0=0.0, dur=1.0, labels=True, road=None)
        myth.predrawn(sk, i0)
        R = np.asarray(m['road'])
        ta, tb = S.t(TM.w(59, 'some thirteen')), S.t(TM.we(59, 'Sacred Way'))
        ta = max(0.3, ta - 0.2)
        dr = max(1.0, min(2.4, (tb - ta) * 0.8))
        sk.on(30)
        sk.at(ta)
        cards._dotted(sk, R, red=True, dur=dr)
        mid = R[len(R) // 2]
        sk.at(min(ta + dr - 0.1, S.dur - 1.3))
        cards._mlabel(sk, 'the Sacred Way', mid[0] + 30, mid[1] - 64, size=32, caps=False, anchor='lm', dur=0.5)
        cards._mlabel(sk, 'about 21 km', mid[0] + 30, mid[1] - 28, size=26, caps=False, anchor='lm', a=0.85, dur=0.4)
        sk.on(0)
        # framed inside the map panel from the first frame (the card border and the map's title stay wholly out of
        # the picture: no cut strip, no cut lettering), drifting in on the road as it is drawn
        S.cam = ch5.ch5_safe_cam(lambda u: (env(u, [(0, 1.55), (ta, 1.56), (S.dur, 1.6)]),
                                            env(u, [(0, 905.0), (ta, 900.0), (S.dur, 880.0)]),
                                            env(u, [(0, 553.0), (S.dur, 556.0)])),
                                 [it for it in sk.items if not (it[0] == 't' and (it[1]['y'] > 900 or it[1]['y'] < 200))],
                                 S.dur, zmin=1.5)

    return [Shot(t0, a_proc, name='601 the Sacred Way: the procession', seed=601),
            Shot(_cut(TM, 58, 'Men and women'), b_who, name='602 men and women, free and slaves, Roman emperors', seed=602),
            Shot(TM.ps(59) - 0.25, c_map, name='603 map: the Sacred Way, about 21 km', seed=603)]


# ------------------------------------------------------------------- p59 s2-s4: fast, kykeon, the night
def _rites(TM):
    def d_fast(S):
        an = sets.set_house(S.sk, 'day', pre=True, layer=0)
        st = an['stool']
        S.sk.at(-50)
        S.sk.on(20)
        F = cast.demeter('sit_stool_veil', form='nurse')
        cast.put(S.sk, F, st[0], st[1] - F.anchors['seat'][1], 1.0, 1)
        hx, hy = an['head'] if 'head' in an else (st[0] + 30, st[1] - 120)
        fire = an['dyn'].get('fire')
        S.dyn = (lambda u: fire(u)) if fire else None
        S.cam = drift(2.05, (st[0] - 20, st[1] - 105), 2.2, (st[0] + 5, st[1] - 112), S.dur)

    def d_kykeon(S):
        sk = S.sk
        an = sets.set_house(sk, 'table', pre=True, layer=0)
        bx, by = an['bowl']
        sk.on(12).at(-50)
        r = 70 * 3.3
        sets.kykeon_bowl(sk, bx, by, s=3.3, view='top')
        t1 = S.t(TM.w(59, 'kykeon'))
        t2 = S.t(TM.w(59, 'barley drink'))
        sk.on(20).at(max(0.15, t1 - 0.1))
        sk.wash(ellpoly(bx, by, r * 0.8, r * 0.8, 40), OCHRE, a=0.55, dur=0.9)
        sk.wash(ellpoly(bx + 12, by + 10, r * 0.62, r * 0.6, 40), STONE, a=0.35, dur=1.0, delay=0.2)
        sk.add(arc(bx, by, r * 0.64, r * 0.64, 200, 320), w=1.4, a=0.5, dur=0.5)
        rng = np.random.default_rng(6)
        sk.on(22).at(max(0.4, t2 - 0.1))
        for k in range(26):
            a_ = rng.uniform(0, 2 * math.pi)
            rr = r * 0.7 * math.sqrt(rng.uniform(0.02, 1))
            px, py = bx + rr * math.cos(a_), by + rr * math.sin(a_)
            g = ellpoly(px, py, 6, 3.6, 10)
            from ink2 import rot
            g = rot(g, (px, py), rng.uniform(0, 3))
            sk.wash(g, GOLDW, a=0.85, dur=0.3)
            sk.add(np.vstack([g, g[:1]]), w=1.1, a=0.8, dur=0.03, adv=0.5)
        # mint: three sprigs laid across the rim
        sk.on(24)
        sk.at(max(0.6, t2 + 0.5))
        for k, (ang, L_, (ox, oy)) in enumerate(((0.5, 190, (-0.55, -0.62)), (2.3, 160, (0.45, -0.35)), (-1.2, 150, (0.15, 0.62)))):
            p0 = np.array([bx + r * ox, by + r * oy])
            d = np.array([math.cos(ang), math.sin(ang)])
            sk.add(seg(p0, p0 + d * L_), w=2.0, dur=0.12)
            for j in range(3):
                q = p0 + d * (34 + 44 * j)
                for sg in (-1, 1):
                    nn = np.array([-d[1], d[0]]) * sg
                    leaf = smooth(tuple(q), tuple(q + nn * 22 + d * 10), tuple(q + nn * 30 + d * 26), tuple(q + d * 18), tuple(q))
                    sk.occ(leaf, dur=0.1)
                    sk.add(leaf, w=1.2, dur=0.06, adv=0.6)
                    sk.wash(leaf, OLIVE, a=0.6, dur=0.4)
        ch6_caption(sk, 'the kykeon: barley meal, water and mint', x=130, y=975, size=40, t0=max(0.3, t1 + 0.2), dur=1.2)
        S.cam = drift(1.0, (960, 540), 1.1, (bx, by - 10), S.dur)
        ch6_pin(S)

    def e_night(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'exterior', t0=0.0, dur=1.5, layer=0)
        tor0 = an['dyn']['torches']
        te = float(an['t_end'])
        tor = lambda u: tor0(u, k=env(u, [(0, 0.0), (te - 0.8, 0.0), (te, 1.0)]))
        cx, cy = an['door']
        walkers = [ch6_Walker(cast.girl, s=1.0, f=1, layer=60 + 12 * i, period=1.3, seed=70 + i, phase=0.29 * i,
                              role=r, variant=v, pose='torch') for i, (r, v) in
                   enumerate((('initiate', 0), ('lord', 1), ('initiate', 3), ('villager', 2), ('lord', 0)))]

        def path(i, u):
            g = -170 * i + 115 * u - 120         # distance travelled along the approach
            x = -160 + g
            k = min(1.0, max(0.0, (x + 200) / 1000.0))
            y = 1060 - 150 * k
            s_ = 0.58 - 0.12 * k
            return x, y, s_

        def dyn(u):
            its = tor(u)
            for i, wk in enumerate(walkers):
                x, y, s_ = path(i, u)
                if x < -120:
                    continue
                wk.s = s_ if abs(wk.s - s_) > 0.02 else wk.s
                if wk.s != getattr(wk, '_s', None):
                    wk.cache = {}
                    wk._s = wk.s
                its += wk.items(u, x, y, light=0.8)
            return its
        S.dyn = dyn
        S.night = 0.75
        ch6_caption(sk, 'the Telesterion, the hall of initiation', x=1100, y=965, size=40,
                      t0=S.t(TM.w(59, 'Telesterion')) - 0.1, dur=1.2, lift=0.55)
        S.cam = drift(1.0, (960, 540), 1.3, (cx, cy - 150), S.dur)
        ch6_pin(S)

    return [Shot(_cut(TM, 59, 'They fasted'), d_fast, name='604 as Demeter fasted', seed=604),
            Shot(_cut(TM, 59, 'They drank'), d_kykeon, name='605 the kykeon, her barley drink', seed=605),
            Shot(_cut(TM, 59, 'And at night'), e_night, name='606 at night, by torchlight: the Telesterion', seed=606)]


# ------------------------------------------------------------------- p60: the secret
def _crowd_heads(sk, xs, y, s, layer, seed=3):
    """a row of initiates in silhouette (dark umber figures) facing the centre, feet below the frame"""
    for i, x in enumerate(xs):
        f = 1 if x < 960 else -1
        F = cast.girl('stand' if i % 3 else 'look_up', role=['initiate', 'lord', 'villager', 'slave'][i % 4], variant=i % 4)
        G = cast.silhouette(F, incise=False)
        sk.on(layer + 10 * i)
        cast.put(sk, G, x, y + (i % 2) * 18, s * (0.94 + 0.05 * (i % 3)), f)


def _secret(TM):
    def f_inside(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'interior', t0=0.0, dur=1.6, layer=0)
        sk.at(1.2)
        xs = [70, 250, 420, 560, 1360, 1500, 1670, 1850]
        _crowd_heads(sk, xs, 1215, 1.25, 40)
        ts = S.t(TM.w(60, 'and the secret'))
        B = cast.bust('initiate', expr='closed', angle='profile', gesture='finger_lips')
        ch6_put(sk, B, 330, 1090, 0.86, 1, t0=max(2.2, ts - 0.3), dur=1.4, layer=150)
        bl = an['dyn']['blank_light']
        S.dyn = lambda u: bl(u, k=0.9 + 0.1 * math.sin(u * 0.8))
        S.night = 0.7
        S.cam = drift(1.0, (960, 540), 1.1, (960, 560), S.dur)

    def h_cicero(S):
        sk = S.sk
        cards.roman_bust(sk, 1420, 1010, s=1.55, who='cicero', f=-1, t0=0.0, dur=1.0)
        t_d = S.t(TM.w(60, 'to die'))
        sk.at(max(1.5, t_d - 0.1))
        cards._text(sk, 'to die', 640, 430, size=84, font='serif_i', dur=0.5)
        cards._text(sk, 'with a better hope', 640, 540, size=84, font='serif_i', dur=1.0)
        cards.red_rule(sk, 640, 618, w=110, dur=0.35)
        ch6_caption(sk, 'Cicero, an initiate', x=130, y=915, size=48, sub='On the Laws 2.36', t0=0.4, dur=1.0)
        S.cam = drift(1.0, (960, 540), 1.05, (930, 530), S.dur)
        ch6_pin(S)

    return [Shot(TM.ps(60) - 0.25, f_inside, name='607 inside: nobody knows; the secret was kept', seed=607),
            Shot(_cut(TM, 60, 'Cicero'), h_cicero, name='608 Cicero: to die with a better hope', seed=608)]


# ------------------------------------------------------------------- p61-p62: calendar, the ear, the end
def _end_of_rites(TM):
    def i_calendar(S):
        """the Athenian year as a card of twelve months, three to a row, the whole year readable at once (no pan, so
        no lettering slides out of the picture; month names at label size); Boedromion and Anthesterion washed ochre
        and annotated as they are named"""
        sk = S.sk
        cards.meander_border(sk, cards.CARD_RECT, -50.0, 0.5)
        cw, ch, x0, y0 = 540, 168, 150, 262
        sk.at(0.05)
        cards._text(sk, 'the Athenian year', x0 + 8, 186, size=44, font='serif_i', anchor='lm', a=0.92, dur=0.4)
        cards.red_rule(sk, x0 + 60, 216, w=100, t0=0.3, dur=0.3, lw=2.8)
        cells = {}
        for r in range(5):
            y = y0 + r * ch
            sk.items.append(('s', sk.wobble(seg((x0, y), (x0 + 3 * cw, y)), 0.3), 1.8 if 0 < r < 4 else 2.2, 1.0,
                             sk.layer, 0.05 + 0.12 * r, 0.45))
        for k in range(4):
            xa = x0 + k * cw
            sk.items.append(('s', sk.wobble(seg((xa, y0), (xa, y0 + 4 * ch)), 0.2), 1.8, 1.0, sk.layer, 0.1 + 0.08 * k, 0.5))
        for i, (m, eq) in enumerate(cards.ATTIC_MONTHS):
            r, c = divmod(i, 3)
            xa, ya = x0 + c * cw, y0 + r * ch
            sk.at(0.25 + 0.06 * i)
            cards.label(sk, m, xa + cw / 2, ya + ch / 2 - 42, size=38, dur=0.25)
            cards._text(sk, eq, xa + cw / 2, ya + ch / 2 + 6, size=38, font='serif_i', a=0.88, dur=0.2)
            cells[m] = (xa, ya, xa + cw, ya + ch)
        for k, (m, note, ph) in enumerate((('Boedromion', 'Greater Mysteries · early autumn', 'Boedromion'),
                                            ('Anthesterion', "Lesser Mysteries · winter's end", "winter's end"))):
            xa, ya, xb, yb_ = cells[m]
            tt = max(1.2, S.t(TM.w(61, ph)) - 0.1)
            sk.at(tt)
            sk.wash(cards._rect(xa + 4, ya + 4, xb - 4, yb_ - 4), OCHRE, a=0.5, dur=0.6)
            sk.add(cards._close(cards._rect(xa + 10, ya + 10, xb - 10, yb_ - 10)), w=1.4, a=0.9, dur=0.4)
            cards._text(sk, note, (xa + xb) / 2, ya + ch / 2 + 52, size=cards.fit_size(note, 38, cw - 40, 'serif'),
                        font='serif', dur=0.5)
        S.cam = ch5.ch5_safe_cam(drift(1.0, (960, 540), 1.02, (965, 545), S.dur), sk.items, S.dur)

    def j_ear(S):
        """the last vision as one hostile witness told it: an ear of grain held up in the dark hall. No round
        spotlight: a broad level band of lamplight crosses the room at the height of the ear; the stalk is there at the
        cut, the ear itself inks in on its words, and the band brightens as it is shown"""
        sk = S.sk
        t_ear = S.t(TM.w(61, 'an ear of grain'))
        t_per = S.t(TM.w(61, 'Perhaps'))
        sk.on(10)
        i0 = len(sk.items)
        t_e0 = max(0.4, t_ear - 0.9)
        A = cards.wheat_ear(sk, 1000, 1060, s=1.7, ang=-0.05, t0=t_e0, dur=1.8, length=500, seed=9)
        # the stalk and its leaf stand in the dark from the first frame; only the ear itself is drawn on the words
        n_pre = 0
        for it in sk.items[i0:]:
            if it[0] == 's' and n_pre < 2:
                n_pre += 1
            else:
                break
        myth.predrawn(sk, i0, i0 + n_pre)
        ex0, ey0, ex1, ey1 = A['ear']
        yc = (ey0 + ey1) / 2
        ch6_caption(sk, 'Hippolytus, Refutation of All Heresies 5.8', x=130, y=920, size=46,
                    sub='c. 230 CE · an ear of grain, shown in silence', t0=0.6, dur=1.4, lift=0.35)
        S.night = 0.62

        def dyn(u):
            k = env(u, [(0, 0.3), (max(0.5, t_e0), 0.35), (max(1.0, t_ear + 0.4), 0.9), (t_per, 0.9),
                        (t_per + 1.6, 0.6)])
            out = []
            for j, (h, a_) in enumerate(((560, 0.2), (400, 0.28), (270, 0.36), (160, 0.46))):
                R = np.array([(-300, yc - h / 2), (2220, yc - h / 2 - 30), (2220, yc + h / 2 - 30), (-300, yc + h / 2)])
                out.append(('w', R, GLOW, k * a_ * 1.1, 2 + j))
            return out
        S.dyn = dyn
        S.cam = drift(1.0, (960, 560), 1.1, (985, 530), S.dur)
        ch6_pin(S)

    def k_timeline(S):
        sk = S.sk
        X = cards.TL_X
        # the timeline the viewer knows: there, finished, at the cut (Ovid and Claudian on it); only Theodosius inks in
        i0 = len(sk.items)
        cards.frieze_bands(sk, X(-100) - 1400, X(480) + 1400, 0.0, 1.0)   # the bands run on past the picture
        tl = cards.timeline(sk, t0=0.0, dur=2.4, x_from=X(-100), x_to=X(480), marks=('ovid', 'claudian'), red_first=False,
                            bands=False)
        myth.predrawn(sk, i0)
        tt = S.t(TM.w(62, 'Theodosius'))
        cards.tl_mark(sk, 'theodosius', t0=max(0.4, tt - 0.2), dur=1.3, red=True)
        xt = X(391.5)
        # (zoom never above 1, no vertical move: the meander bands stay whole; every label in the safe area)
        S.cam = ch5.ch5_safe_cam(lambda u: (1.0, env(u, [(0, X(150)), (max(1, tt - 0.5), xt - 320), (S.dur, xt - 260)]),
                                            540.0), sk.items, S.dur)

    def l_ruin(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'ruin', t0=0.0, dur=1.8, layer=0)
        wind = sets._wind_fn(-100, 2120, lambda x: 1000.0, 0, n=16, h=40, ys=(1010, 1075))
        S.dyn = lambda u: wind(u, strength=1.2)
        ch6_caption(sk, 'Alaric in Greece, 396 CE', x=130, y=150, size=42, t0=S.t(TM.w(62, 'Alaric')) - 0.1, dur=1.2)
        bx0, by0, bx1, by1 = an['blank']
        S.cam = drift(1.18, (960, (by0 + by1) / 2), 1.0, (960, 540), S.dur)
        ch6_pin(S)

    return [Shot(TM.ps(61) - 0.25, i_calendar, name='609 Boedromion; a lesser rite at winter\'s end', seed=609),
            Shot(_cut(TM, 61, 'One Christian'), j_ear, name='610 an ear of grain, shown in silence', seed=610),
            Shot(TM.ps(62) - 0.25, k_timeline, name='611 timeline: Theodosius', seed=611),
            Shot(_cut(TM, 62, 'In three ninety-six'), l_ruin, name='612 the sanctuary never recovered', seed=612)]


# ------------------------------------------------------------------- p63-p64: what it was for
def _what_for(TM):
    def m_head(S):
        sk = S.sk
        sk.at(0.15)
        cards._text(sk, 'What it was for', 960, 500, size=96, font='serif_i', dur=1.3)
        cards.red_rule(sk, 960, 590, w=120, t0=1.4, dur=0.4)
        S.cam = drift(1.0, (960, 540), 1.06, (960, 530), S.dur)

    def m_wheel(S):
        sk = S.sk
        cx, cy, r = 960, 540, 270
        t_fl = S.t(TM.w(63, 'flowers'))
        t_ri = S.t(TM.w(63, 'She rises'))
        # the year wheel the viewer knows: there, finished, at the cut
        i0 = len(sk.items)
        cards.versions_wheel(sk, 'thirds', t0=0.1, dur=2.6, cx=cx, cy=cy, r=r, card=True, labels=True)
        myth.predrawn(sk, i0)
        # flowers at spring, inked as they are named
        rng_ = [(-160, 0), (-142, 1), (-124, 2), (-170, 3)]
        sk.at(max(0.3, t_fl - 0.1))
        for ad, k in rng_:
            a_ = math.radians(ad)
            cards._flower(sk, cx + r * 1.18 * math.cos(a_), cy + r * 1.18 * math.sin(a_), 1.1, k)
        # the daughter: a small mark travelling round the rim, crossing up out of the dark third as she 'rises'
        a_rise = 150.0

        def ang(u):
            return a_rise + (u - t_ri) * 11.0

        def dyn(u):
            a_ = math.radians(ang(u))
            if u < 0.1:
                return []
            px, py = cx + r * 0.84 * math.cos(a_), cy + r * 0.84 * math.sin(a_)
            k = min(1.0, (u - 0.1) / 0.4)
            return [('k', ellpoly(px, py, 11, 11, 16), k, 30), ('s', ell(px, py, 19, 19, 0, 4), 1.6, 0.8 * k, 30),
                    ('w', ellpoly(px, py, 26, 26, 16), GOLDW, 0.5 * k, 29)]
        S.dyn = dyn
        S.cam = ch5.ch5_safe_cam(drift(1.0, (960, 540), 1.04, (960, 532), S.dur), sk.items, S.dur)

    def n_ticks(S):
        sk = S.sk
        # the 495-line grid the viewer knows (Chapter II, same place): there, finished, at the cut; the few lines on
        # the seasons are touched red as the words say 'a few of its lines'
        red = (400, 401, 402, 453, 454)
        i0 = len(sk.items)
        G = cards.hymn_ticks(sk, x0=268, y0=300, red=(), t0=0.0, dur=1.0)
        myth.predrawn(sk, i0)
        t_few = max(0.4, S.t(TM.w(63, 'only a few')))
        for j, i in enumerate(red):
            x, y = G['xy'][i]
            sk.items.append(('r', seg((x, y - 15), (x + 2, y + 15)), 4.6, 1.0, sk.layer, t_few + 0.12 * j, 0.12))
        sk.at(t_few + 0.3)
        cards._text(sk, 'the seasons: a few lines of 495', 960, 946, size=44, font='serif_i', dur=0.8)
        cards.red_rule(sk, 960, 994, w=90, dur=0.3)
        ry = G['xy'][red[0]][1]
        S.cam = ch5.ch5_safe_cam(lambda u: (env(u, [(0, 1.0), (t_few, 1.04), (S.dur, 1.06)]),
                                            env(u, [(0, 960.0), (S.dur, 960.0)]),
                                            env(u, [(0, 560.0), (t_few, 600.0), (S.dur, 610.0)])), sk.items, S.dur)

    def o_jars(S):
        sk = S.sk
        an = sets.set_fields(sk, 'jars', t0=0.0, dur=1.5, layer=0)
        sun = an['sun']
        tw_ = S.t(TM.w(64, 'Others keep'))
        # the two readings as italic serif notes (the film's lettering, not a casual hand)
        sk.on(100)
        sk.at(max(1.0, S.t(TM.w(64, 'dry Greek'))))
        cards._text(sk, 'summer?', sun[0] + 110, sun[1] + 20, size=52, font='serif_i', anchor='lm', dur=0.6)
        sk.at(max(1.5, tw_ + 0.2))
        cards._text(sk, 'winter?', sun[0] - 470, sun[1] + 60, size=52, font='serif_i', anchor='lm', dur=0.6)
        sk.on(0)

        def dyn(u):
            k = env(u, [(0, 0.0), (tw_ - 0.2, 0.0), (tw_ + 1.6, 1.0)])
            out = []
            if k > 0:
                out.append(('w', np.array([(-300, -400), (2300, -400), (2300, 382), (-300, 382)], float), UMBERW, 0.32 * k, 9))
                out += sets._snow_items(-100, 2120, u, k * 0.9, 45)
            return out
        S.dyn = dyn
        cam_a = (1.2, sun[0] - 260, sun[1] + 260)
        S.cam = lambda u: (env(u, [(0, cam_a[0]), (min(S.dur, 5.5), 1.02), (S.dur, 1.0)]),
                           env(u, [(0, cam_a[1]), (min(S.dur, 5.5), 960.0), (S.dur, 960.0)]),
                           env(u, [(0, cam_a[2]), (min(S.dur, 5.5), 530.0), (S.dur, 520.0)]))

    def q_grief(S):
        sk = S.sk
        B = cast.bust('demeter', expr='grief', angle='profile')
        x, y, s_ = 1120, 1150, 1.18
        hx, hy = cast.anchor(B, 'head', x, y, s_, -1)
        # light raking in from high on the left, a slanting shaft across her face (no round spotlight), there at the
        # cut with the bust already drawn; the shaft slowly widens
        d = np.array([0.62, 0.78])
        d = d / np.hypot(*d)
        n_ = np.array([-d[1], d[0]])
        c = np.array([hx + 20.0, hy + 40.0])

        def shaft(w0, w1, a0=-1400.0, a1=900.0):
            A, B_ = c + d * a0, c + d * a1
            return np.array([A + n_ * w0, B_ + n_ * w1, B_ - n_ * w1, A - n_ * w0])
        for j, (w0, w1, a_) in enumerate(((260, 520, 0.42), (170, 360, 0.48), (90, 210, 0.5))):
            sk.on(2 + j).at(-50.0)
            sk.glow(shaft(w0, w1), a=a_, dur=0.5)
        sk.on(1).at(-50.0)
        sk.glow(ellpoly(hx - 10, hy + 30, 210, 150, 30), a=0.3, dur=0.5)
        ch6_put(sk, B, x, y, s_, -1, t0=-50.0, dur=1.0, layer=20)
        S.night = 0.5
        S.cam = drift(1.06, (hx - 160, hy + 160), 1.14, (hx - 90, hy + 110), S.dur)

    return [Shot(TM.ps(63) - 0.25, m_head, name='613a what was this story for?', seed=6131),
            Shot(_cut(TM, 63, 'The familiar'), m_wheel, name='613 the seasons; she rises in spring', seed=613),
            Shot(_cut(TM, 63, 'Yet the seasons'), n_ticks, name='614 a few of its 495 lines', seed=614),
            Shot(TM.ps(64) - 0.25, o_jars, name='615 summer? winter?', seed=615),
            Shot(_cut(TM, 64, 'The poem itself'), q_grief, name='616 its attention is elsewhere', seed=616)]


# ------------------------------------------------------------------- p65-p66: a mother and a daughter
def _mother(TM):
    def r_foley(S):
        sk = S.sk
        cards.book_cover(sk, 640, 520, 700, 480, ['The Homeric Hymn', 'to Demeter'], style='plain', col=TERRA,
                         sub='Helene P. Foley · 1994', t0=0.0, dur=1.1)
        ch6_caption(sk, 'Helene P. Foley, The Homeric Hymn to Demeter (1994)', x=130, y=975, size=38,
                      t0=S.t(TM.w(65, 'Helene Foley')) + 0.2, dur=1.4)
        t_m = S.t(TM.w(65, 'a mother'))
        t0_ = max(2.8, t_m - 0.2)
        sk.at(t0_)
        i0 = len(sk.items)
        cast.embrace_pair(sk, 1440, 960, s=1.8, layer=60)
        ch6_squeeze(sk, i0, t0_, 1.6)
        S.cam = drift(1.0, (960, 540), 1.06, (1000, 540), S.dur)
        ch6_pin(S)

    FR = dict(x0=0, width=4200, layer=0)

    def frieze_all(sk, fr, T, pre):
        """the wedding procession (father, mother with torches, the cart, the groom's house) and the abduction
        (Demeter with her torch behind the chariot); T: name -> ink time (ignored when pre)"""
        P = -50.0 if pre else None
        # the bride's father: a robed, bearded man with a staff (the elbow low and bent, never a rigid pointing arm)
        i0 = len(sk.items)
        ch5.ch5_frieze_dis(sk, 520, fr, f=1, t0=P if pre else T['father'])
        if not pre:
            its = sk.items[i0:]
            st = min(it[-2] for it in its)
            en = max(it[-2] + it[-1] for it in its)
            k_ = min(1.0, 1.2 / max(1e-6, en - st))
            sk.items[i0:] = [it[:-2] + (T['father'] + (it[-2] - st) * k_, it[-1] * k_) for it in its]
            ch5.ch5_snap_fills(sk, i0)
        frieze_at(sk, 'torchbearer', 830, fr, P if pre else T['mother'])
        frieze_at(sk, 'wedding', 1330, fr, P if pre else T['cart'])
        _frieze_house(sk, 2000, fr, P if pre else T['house'])
        frieze_at(sk, 'ceres', 2720, fr, P if pre else T.get('ceres', 1e9))
        frieze_at(sk, 'dis_chariot', 3260, fr, P if pre else T.get('dis', 1e9))

    def s_frieze(S):
        sk = S.sk
        fr = sets.set_frieze(sk, 'band', pre=True, **FR)      # the frieze the viewer knows (Chapter V)
        t_ = lambda ph: S.t(TM.w(65, ph))
        # the bride's father is there from the cut (the frieze is never an empty band while the voice runs)
        T = dict(father=0.05, mother=max(0.6, t_('a bride') - 0.3),
                 cart=max(1.0, t_('a bride') + 0.2), house=max(1.4, t_("husband's") - 0.5))
        i0 = len(sk.items)
        frieze_all(sk, fr, T, False)
        # the abduction figures belong to the next shot: drop them here
        sk.items[i0:] = [it for it in sk.items[i0:] if it[-2] < 1e8]
        y_mid = (fr['band'][1] + fr['band'][3]) / 2
        keys = sorted([(0.0, 700.0), (max(0.5, t_('a bride')), 900.0), (max(1.0, t_("husband's")), 1480.0),
                       (S.dur, 1620.0)])
        S.cam = lambda u: (1.25, env(u, keys), y_mid + 10)
        S.frieze_y = y_mid

    def t_frieze(S):
        sk = S.sk
        fr = sets.set_frieze(sk, 'band', pre=True, **FR)
        frieze_all(sk, fr, {}, True)
        y_mid = (fr['band'][1] + fr['band'][3]) / 2
        t_ = lambda ph: S.t(TM.w(66, ph))
        keys = sorted([(0.0, 2760.0), (max(0.5, t_('the abduction')), 2860.0), (max(1.0, t_("mother's side")), 2900.0),
                       (max(1.5, t_('a kind of death')), 3080.0), (S.dur, 3120.0)])
        S.cam = lambda u: (env(u, [(0, 1.42), (S.dur, 1.55)]), env(u, keys), y_mid + 6)

    def u_refuse(S):
        sk = S.sk
        an = sets.set_olympus(sk, 'far', pre=True, layer=0)          # Olympus far off, as in Chapter II
        # a raised palm: the whole arm lifts on a long diagonal, the elbow soft and open (~155 deg). Fix round 4
        # (build 10): the hand at shoulder height left the upper arm level with the forearm raised (read as square)
        F = cast.demeter('refuse', hf=1, expr='stern', arm_n=cast._A((100, -262), 'palm_out', wrist=-0.1))
        i0 = len(sk.items)
        ch6_put(sk, F, 520, 1260, 2.15, 1, t0=0.0, dur=0.6, layer=30)
        # fix round 4: her paper is down from the first frame (no clouds showing through a half-drawn figure)
        sk.items[i0:] = [it[:-2] + (0.0, 0.05) if it[0] == 'f' else it for it in sk.items[i0:]]
        sm = an['dyn']['smoke']
        t_h = S.t(TM.w(66, 'and to be heard'))
        S.dyn = lambda u: sm(u, k=env(u, [(0, 1.0), (t_h, 1.0), (S.dur, 0.25)]))
        S.cam = drift(1.0, (900, 600), 1.1, (880, 560), S.dur)

    return [Shot(TM.ps(65) - 0.25, r_foley, name='617 Foley: a mother and a daughter', seed=617),
            Shot(_cut(TM, 65, 'in a world where'), s_frieze, name='618 a bride left her mother\'s house', seed=618),
            Shot(TM.ps(66) - 0.25, t_frieze, name='618b the abduction, from the mother\'s side', seed=6181),
            Shot(_cut(TM, 66, 'And the Hymn imagines'), u_refuse, name='619 a mother with the power to refuse', seed=619)]


def frieze_at(sk, kind, x, fr, t0, f=1):
    i0 = len(sk.items)
    r = cast.frieze_figure(sk, kind, x, fr=fr, f=f, t0=t0)
    # retime: ink the figure over about 1.2 s from t0
    its = sk.items[i0:]
    if its:
        st = min(it[-2] for it in its)
        en = max(it[-2] + it[-1] for it in its)
        k = min(1.0, 1.2 / max(1e-6, en - st))
        sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - st) * k, it[-1] * k) for it in its]
        ch5.ch5_snap_fills(sk, i0)          # fix round 4: silhouettes land solid (no see-through ghost)
    return r


def _frieze_house(sk, x, fr, t0):
    """the groom's house in black figure: a doorway with columns and a gable, the door open"""
    base, top = fr['base'], fr['top']
    sc = fr['scale']
    L = fr['fig_layer']
    sk.on(L).at(t0)
    h = 330 * sc
    w = 220 * sc
    for dx in (-w / 2, w / 2 - 22 * sc):
        sk.inkfill(cards._rect(x + dx, base - h, x + dx + 22 * sc, base), dur=0.3)
    sk.inkfill(np.array([(x - w / 2 - 30 * sc, base - h), (x + w / 2 + 30 * sc, base - h), (x, base - h - 70 * sc)]), dur=0.3)
    sk.inkfill(cards._rect(x - w / 2 - 30 * sc, base - h - 4, x + w / 2 + 30 * sc, base - h + 16 * sc), dur=0.3)
    sk.inkfill(cards._rect(x - w / 2 + 30 * sc, base - h + 40 * sc, x + w / 2 - 52 * sc, base), a=0.55, dur=0.4)
    sk.on(L + 1)
    sk.wash(cards._rect(x - w / 2 + 40 * sc, base - h + 50 * sc, x - w / 2 + 64 * sc, base - 8), TERRA, a=0.7, dur=0.3)


# ------------------------------------------------------------------- p67-p69: the close
def _close(TM):
    def v_queen(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'hall', pre=True, layer=0)
        sk.on(30).at(-50)
        F = cast.persephone_front(expr='calm')
        x, y, s = 960, 1010, 1.62
        cast.put(sk, F, x, y, s, 1)
        fl = an['dyn']['flames']
        S.dyn = lambda u: fl(u)
        S.night = 0.72
        head = (x, y - 272 * s)
        def cam(u):
            z = env(u, [(0, 1.55), (S.dur, 1.35)])
            cy = env(u, [(0, y - 160), (min(S.dur, 7.0), head[1] + 40), (S.dur, head[1] + 60)])
            return (z, 960.0, min(1080 - 540 / z, max(540 / z, cy)))
        S.cam = cam

    def w_stair(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'stair', pre=True, layer=0)
        tr = an['stair']
        top = an['stair_top']
        # Demeter at the head of the stair with a torch, on the rim of the light
        sk.on(30).at(-50)
        Fd = cast.demeter('stand_torch', expr='down')
        dx_, dy_ = top[0] - 150, -1100.0
        cast.put(sk, Fd, dx_, dy_, 1.0, 1)
        t_step = 0.78
        i0 = 2
        t_sh = S.t(TM.w(67, 'It is given'))

        def cam(u):
            q = min(len(tr) - 2, i0 + u / t_step)
            i = int(q)
            p = np.array(tr[i]) + (np.array(tr[i + 1]) - np.array(tr[i])) * (q - i)
            w = ss(min(1.0, max(0.0, (u - 0.6) / 2.6)))
            yc = (1 - w) * -1190.0 + w * (p[1] - 150)
            xc = (1 - w) * (top[0] + 40) + w * (p[0] - 60)
            return (1.35, xc, yc)
        S.cam = cam
        na = an['night_at']
        S.night = lambda u: na(cam(u)[2])

        def dyn(u):
            its = ch6_stair_walk(u, tr, i0, t_step, 1.2, 60, seed=5)
            its += cast.torch_flames(u, Fd, dx_, dy_, 1.0, 1, 30, light=0.8)
            if u > t_sh - 0.2:
                z, xc, yc = cam(u)
                wx, wy = xc + 690 / z, yc + 330 / z
                a_ = min(1.0, (u - t_sh + 0.2) / 0.8)
                its += cards.wheel_items(wx, wy, 70 / z, 'thirds', ang=(u - t_sh) * 24.0, L=200, a=a_, wash=a_)
            return its
        S.dyn = dyn

    def x_dark(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'interior', pre=True, layer=0)
        sk.at(-50)
        people = [(250, 1, 'torch', 'initiate', 0), (420, 1, 'stand', 'lord', 1), (560, 1, 'look_up', 'initiate', 2),
                  (1370, -1, 'look_up', 'villager', 3), (1520, -1, 'stand', 'initiate', 1), (1690, -1, 'torch', 'lord', 2)]
        figs_ = []
        for i, (x, f, p, r, v) in enumerate(people):
            sk.on(40 + 12 * i)
            F = cast.girl(p, role=r, variant=v)
            cast.put(sk, F, x, 1050, 0.92, f)
            figs_.append((F, x, f, 40 + 12 * i))
        bl = an['dyn']['blank_light']

        def dyn(u):
            its = bl(u, k=0.85 + 0.15 * math.sin(u * 0.6))
            for i, (F, x, f, L) in enumerate(figs_):
                its += cast.torch_flames(u, F, x, 1050, 0.92, f, L, light=0.75, seed=i * 3)
            return its
        S.dyn = dyn
        S.night = 0.74
        S.cam = drift(1.12, (960, 640), 1.3, (960, 590), S.dur)

    def y_relief(S):
        sk = S.sk
        sk.on(2).at(0.0)
        panel = cards._rect(250, 120, 1670, 990)
        sk.occ(panel, dur=0.2)
        sk.wash(panel, STONE, a=0.5, dur=0.6)
        sk.add(cards._close(panel), w=3.0, dur=0.35)
        sk.add(cards._close(cards._rect(280, 150, 1640, 960)), w=1.4, a=0.8, dur=0.3)
        # both carved figures inked fast and washed with colour (never a bare white figure beside a coloured one):
        # Persephone's chiton takes a warmer cream wash than her usual pale linen, so the pair read as one painted relief
        ch6_put(sk, cast.bust('demeter', expr='calm', angle='profile'), 640, 960, 1.05, 1, t0=0.1, dur=0.8, layer=20)
        who = cast.WHO['persephone']
        keep = who.get('col')
        who['col'] = (220, 184, 136)
        try:
            Bp = cast.bust('persephone', expr='calm', angle='profile', crown=True)
        finally:
            who['col'] = keep
        ch6_put(sk, Bp, 1290, 960, 1.05, -1, t0=0.3, dur=0.8, layer=40)
        # lines and washes together: the painted relief is whole within about half a second of the cut
        myth.predrawn(sk, 0, lead=0.55)
        S.cam = drift(1.0, (960, 560), 1.05, (960, 540), S.dur)

    def z_last(S):
        """ends exactly on the first frame of chend's end card (same S5 dawn set x0=-200 w=2600 seed 51, Demeter at
        x=250, s=0.72, walking 26 px/s with the same step phase, camera (1, 960, 540), dawn 0.3, night 0.72), so the end
        card arrives on a seamless cut"""
        D = S.dur
        bg = Sketch(3)
        an = sets.set_night_road(bg, 'dawn', pre=True, x0=-200, width=2600, layer=0, seed=51)
        ground = an['ground']
        dawn, sea, wind = an['dyn']['dawn'], an['dyn']['sea'], an['dyn']['wind']
        v = 26.0
        X = lambda u: 250 + v * (u - D)
        t_t = S.t(TM.w(69, 'A goddess'))

        def cam(u):
            z = env(u, [(0, 1.5), (max(1.0, t_t), 1.45), (D, 1.0)])
            cx = env(u, [(0, 150.0), (max(1.0, t_t), 190.0), (D, 960.0)])
            cy = env(u, [(0, 690.0), (max(1.0, t_t), 690.0), (D, 540.0)])
            return (z, cx, cy)
        S.cam = cam
        par = ch6_par(bg, an['depth'], cam, 960.0, 540.0)

        def dyn(u):
            k = env(u, [(0, 0.0), (max(1.0, t_t), 0.05), (D, 0.3)])
            x = X(u)
            st = lambda uu: cast.walk_params(uu - D, 1.3)[0]
            lf = lambda uu: cast.walk_params(uu - D, 1.3)[1]
            return (par(u) + dawn(k) + sea(u) + wind(u, strength=0.6) +
                    cast.dynfig(u, cast.demeter, x, ground(x) + 4, 0.72, f=1, pose='torches', layer=20, light=0.85,
                                stride=st, lift=lf))
        S.dyn = dyn
        S.night = lambda u: env(u, [(0, 0.74), (D, 0.72)])

    return [Shot(TM.ps(67) - 0.25, v_queen, name='620 a queen now, with honours of her own below', seed=620),
            Shot(_cut(TM, 67, 'The loss is not'), w_stair, name='621 she must go down again: a shape, a season', seed=621),
            Shot(TM.ps(68) - 0.25, x_dark, name='622 standing in the dark, expecting a return', seed=622),
            Shot(_cut(TM, 68, "It was Demeter's"), y_relief, name="623 Demeter's story before Persephone's", seed=623),
            Shot(TM.ps(69) - 0.25, z_last, name='624 a torch in each hand, looking for her child', seed=624)]

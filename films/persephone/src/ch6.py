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


def ch6_caption(sk, *a, **kw):
    """cards.caption on a layer in front of every set (sets' occluders would hide it)"""
    L = sk.layer
    sk.on(200)
    r = cards.caption(sk, *a, **kw)
    sk.on(L)
    return r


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
        cards.quote_card(S.sk, ['Happy is he among men upon earth', 'who has seen these mysteries'],
                         'Homeric Hymn to Demeter 480', 'Hugh G. Evelyn-White', t0=0.1,
                         dur=min(5.0, S.dur * 0.6))
        S.cam = drift(1.0, (960, 540), 1.05, (960, 520), S.dur)

    def gloom(S):
        an = sets.set_underworld(S.sk, 'gloom', pre=True, layer=0, lamps=True)
        lit = an.get('lit', (1500, 900))
        # a small lit group of the living between the lamps, the rest of the plain in gloom
        figs_ = []
        for i, (dx, v, p) in enumerate(((-55, 0, 'stand'), (35, 1, 'torch'), (125, 2, 'stand'))):
            F = ch6_put(S.sk, cast.girl(p, role='initiate', variant=v), lit[0] + dx, lit[1] + 10, 0.62,
                        -1 if i == 2 else 1, t0=0.4 + 0.3 * i, dur=1.0, layer=30 + 12 * i)
            figs_.append((F, lit[0] + dx, -1 if i == 2 else 1, 30 + 12 * i))
        mist = an['dyn'].get('shades_mist')
        fl = an['dyn'].get('flames')

        def dyn(u):
            out = (mist(u) if mist else []) + (fl(u) if fl else [])
            if u > 1.4:
                for F, x, f, L in figs_:
                    out += cast.torch_flames(u, F, x, lit[1] + 10, 0.62, f, L, light=0.7)
            return out
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.2, (min(1920 - 800, lit[0] - 120), lit[1] - 230), S.dur)
        S.night = an.get('night', 0.75)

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
        an = _road_set(bg, False, 0.1, 3.4)
        ground = an['ground']
        walkers = [ch6_Walker(cast.girl, s=0.6, f=-1, layer=60 + 12 * i, period=1.1, seed=40 + i, phase=0.37 * i,
                              role=r, variant=vv, pose=p) for i, (r, vv, p) in enumerate(ROLES_A)]
        t_in = 2.3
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
        sk = S.sk
        m = cards.map_card(sk, 'attica', t0=0.1, dur=3.2, labels=True, road=None)
        R = np.asarray(m['road'])
        ta, tb = S.t(TM.w(59, 'some thirteen')), S.t(TM.we(59, 'Sacred Way'))
        ta = max(3.3, ta)
        dr = max(1.0, min(2.2, (tb - ta) * 0.7))
        sk.at(ta)
        cards._dotted(sk, R, red=True, dur=dr)
        mid = R[len(R) // 2]
        sk.at(min(ta + dr - 0.1, S.dur - 1.3))
        cards._mlabel(sk, 'the Sacred Way', mid[0] + 40, mid[1] - 58, size=28, caps=False, dur=0.5)
        cards._mlabel(sk, 'about 21 km', mid[0] + 40, mid[1] - 26, size=22, caps=False, a=0.85, dur=0.4)
        c1 = (float(np.mean(R[:, 0])) + 20, float(np.mean(R[:, 1])) - 40)
        S.cam = lambda u: (env(u, [(0, 1.0), (2.6, 1.0), (S.dur, 1.42)]), env(u, [(0, 960.0), (2.6, 960.0), (S.dur, c1[0])]),
                           env(u, [(0, 540.0), (2.6, 540.0), (S.dur, c1[1])]))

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
        ch6_caption(sk, 'the kykeon: barley meal, water and mint', x=110, y=992, size=32, t0=max(0.3, t1 + 0.2), dur=1.2)
        S.cam = drift(1.0, (960, 540), 1.1, (bx, by - 10), S.dur)

    def e_night(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'exterior', t0=0.0, dur=2.4, layer=0)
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
        ch6_caption(sk, 'the Telesterion, the hall of initiation', x=310, y=955, size=32,
                      t0=S.t(TM.w(59, 'Telesterion')) - 0.1, dur=1.2, lift=0.55)
        S.cam = drift(1.0, (960, 540), 1.3, (cx, cy - 150), S.dur)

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
        an = sets.set_sacred_way(sk, 'interior', t0=0.0, dur=3.4, layer=0)
        sk.at(2.6)
        xs = [70, 250, 420, 560, 1360, 1500, 1670, 1850]
        _crowd_heads(sk, xs, 1215, 1.25, 40)
        ts = S.t(TM.w(60, 'and the secret'))
        B = cast.bust('initiate', expr='closed', angle='profile', gesture='finger_lips')
        ch6_put(sk, B, 330, 1090, 0.86, 1, t0=max(3.6, ts - 0.3), dur=1.4, layer=150)
        bl = an['dyn']['blank_light']
        S.dyn = lambda u: bl(u, k=0.9 + 0.1 * math.sin(u * 0.8))
        S.night = 0.7
        S.cam = drift(1.0, (960, 540), 1.1, (960, 560), S.dur)

    def h_cicero(S):
        sk = S.sk
        cards.roman_bust(sk, 1420, 1010, s=1.55, who='cicero', f=-1, t0=0.1, dur=2.6)
        t_d = S.t(TM.w(60, 'to die'))
        sk.at(max(1.5, t_d - 0.1))
        cards._text(sk, 'to die', 640, 430, size=84, font='serif_i', dur=0.5)
        cards._text(sk, 'with a better hope', 640, 540, size=84, font='serif_i', dur=1.0)
        cards.red_rule(sk, 640, 618, w=110, dur=0.35)
        ch6_caption(sk, 'Cicero, an initiate', x=110, y=968, size=34, sub='On the Laws 2.36', t0=0.5, dur=1.2)
        S.cam = drift(1.0, (960, 540), 1.06, (930, 530), S.dur)

    return [Shot(TM.ps(60) - 0.25, f_inside, name='607 inside: nobody knows; the secret was kept', seed=607),
            Shot(_cut(TM, 60, 'Cicero'), h_cicero, name='608 Cicero: to die with a better hope', seed=608)]


# ------------------------------------------------------------------- p61-p62: calendar, the ear, the end
def _end_of_rites(TM):
    def i_calendar(S):
        sk = S.sk
        cs = cards.calendar_strip(sk, t0=0.1, dur=2.6, x0=200, marked=False)
        cells = cs['cells']
        for k, (m, note, sub, ph) in enumerate((('Boedromion', 'Greater Mysteries', 'early autumn', 'Boedromion'),
                                                 ('Anthesterion', 'Lesser Mysteries', "late winter", "winter's end"))):
            xa, ya, xb, yb_ = cells[m]
            tt = max(1.6, S.t(TM.w(61, ph)) - 0.1)
            sk.at(tt)
            sk.wash(cards._rect(xa + 4, ya + 4, xb - 4, yb_ - 4), OCHRE, a=0.5, dur=0.6)
            sk.add(cards._close(cards._rect(xa + 10, ya + 10, xb - 10, yb_ - 10)), w=1.4, a=0.9, dur=0.4)
            sk.add(seg(((xa + xb) / 2, yb_ + 8), ((xa + xb) / 2, yb_ + 50)), w=1.4, dur=0.15)
            cards._text(sk, note, (xa + xb) / 2, yb_ + 86, size=36, font='serif', dur=0.4)
            cards._text(sk, sub, (xa + xb) / 2, yb_ + 128, size=28, font='serif_i', a=0.85, dur=0.3)
        xb0 = (cells['Boedromion'][0] + cells['Boedromion'][2]) / 2
        xa0 = (cells['Anthesterion'][0] + cells['Anthesterion'][2]) / 2
        tB = S.t(TM.w(61, 'Boedromion'))
        tA = S.t(TM.w(61, "winter's end"))
        keys = sorted([(0.0, xb0 - 420), (max(0.6, tB - 0.2), xb0), (max(1.2, tB + 1.0), xb0 + 60),
                       (max(1.8, tA - 0.1), xa0 - 40), (max(2.4, S.dur), xa0 + 20)])
        S.cam = lambda u: (env(u, [(0, 1.06), (S.dur, 1.0)]), env(u, keys), 560.0)

    def j_ear(S):
        sk = S.sk
        t_ear = S.t(TM.w(61, 'an ear of grain'))
        t_per = S.t(TM.w(61, 'Perhaps'))
        sk.on(10)
        cards.wheat_ear(sk, 1000, 1040, s=1.0, ang=-0.05, t0=0.4, dur=max(3.0, t_ear + 1.0), length=780, seed=9)
        ch6_caption(sk, 'Hippolytus, Refutation of All Heresies 5.8', x=150, y=960, size=30,
                      sub='c. 230 CE: “an ear of grain, reaped in silence” (paraphrase)', t0=0.6, dur=1.6, lift=0.35)
        S.night = 0.62

        def dyn(u):
            k = env(u, [(0, 0.0), (1.2, 0.0), (max(2.0, t_ear), 0.9), (t_per, 0.9), (t_per + 1.6, 0.62)])
            out = []
            for j, (f_, a_) in enumerate(((1.6, 0.22), (1.25, 0.3), (0.95, 0.38), (0.65, 0.5))):
                out.append(('w', ellpoly(1010, 620, 240 * f_, 400 * f_, 40), GLOW, k * a_ / 0.5 * 0.55, 2 + j))
            return out
        S.dyn = dyn
        S.cam = drift(1.0, (960, 560), 1.1, (985, 530), S.dur)

    def k_timeline(S):
        sk = S.sk
        X = cards.TL_X
        tl = cards.timeline(sk, t0=0.0, dur=2.4, x_from=X(-100), x_to=X(480), marks=('ovid', 'claudian'), red_first=False)
        tt = S.t(TM.w(62, 'Theodosius'))
        cards.tl_mark(sk, 'theodosius', t0=max(2.6, tt - 0.2), dur=1.3, red=True)
        xt = X(391.5)
        S.cam = lambda u: (env(u, [(0, 0.92), (S.dur, 1.05)]), env(u, [(0, X(150)), (max(1, tt - 0.5), xt - 60), (S.dur, xt - 20)]),
                           env(u, [(0, 560.0), (S.dur, 640.0)]))

    def l_ruin(S):
        sk = S.sk
        an = sets.set_sacred_way(sk, 'ruin', t0=0.0, dur=4.6, layer=0)
        wind = sets._wind_fn(-100, 2120, lambda x: 1000.0, 0, n=16, h=40, ys=(1010, 1075))
        S.dyn = lambda u: wind(u, strength=1.2)
        ch6_caption(sk, 'Alaric in Greece, 396 CE', x=150, y=215, size=34, t0=S.t(TM.w(62, 'Alaric')) - 0.1, dur=1.2)
        bx0, by0, bx1, by1 = an['blank']
        S.cam = drift(1.18, (960, (by0 + by1) / 2), 1.0, (960, 540), S.dur)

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
        cards.versions_wheel(sk, 'thirds', t0=0.1, dur=2.6, cx=cx, cy=cy, r=r, card=True, labels=True)
        # flowers at spring, inked as they are named
        rng_ = [(-160, 0), (-142, 1), (-124, 2), (-170, 3)]
        sk.at(max(2.8, t_fl - 0.1))
        for ad, k in rng_:
            a_ = math.radians(ad)
            cards._flower(sk, cx + r * 1.18 * math.cos(a_), cy + r * 1.18 * math.sin(a_), 1.1, k)
        # the daughter: a small mark travelling round the rim, crossing up out of the dark third as she 'rises'
        a_rise = 150.0

        def ang(u):
            return a_rise + (u - t_ri) * 11.0

        def dyn(u):
            a_ = math.radians(ang(u))
            if u < 2.4:
                return []
            px, py = cx + r * 0.84 * math.cos(a_), cy + r * 0.84 * math.sin(a_)
            k = min(1.0, (u - 2.4) / 0.5)
            return [('k', ellpoly(px, py, 11, 11, 16), k, 30), ('s', ell(px, py, 19, 19, 0, 4), 1.6, 0.8 * k, 30),
                    ('w', ellpoly(px, py, 26, 26, 16), GOLDW, 0.5 * k, 29)]
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.08, (900, 500), S.dur)

    def n_ticks(S):
        sk = S.sk
        red = (400, 401, 402, 453, 454)
        cards.hymn_ticks(sk, x0=267, y0=250, red=red, t0=0.1, dur=2.2)
        cards._text(sk, 'the seasons: a few lines of 495', 960, 900, size=40, font='serif_i', dur=0.8)
        cards.red_rule(sk, 960, 945, w=90, dur=0.3)
        S.cam = drift(1.5, (900, 450), 1.0, (960, 560), S.dur)

    def o_jars(S):
        sk = S.sk
        an = sets.set_fields(sk, 'jars', t0=0.0, dur=3.4, layer=0)
        sun = an['sun']
        tw_ = S.t(TM.w(64, 'Others keep'))
        cards.margin_note(sk, 'summer?', sun[0] + 110, sun[1] + 20, size=40, t0=max(2.0, S.t(TM.w(64, 'dry Greek'))), dur=0.8)
        cards.margin_note(sk, 'winter?', sun[0] - 470, sun[1] + 60, size=40, t0=max(3.0, tw_ + 0.2), dur=0.8)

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
        for j, (rr, a_) in enumerate(((620, 0.35), (430, 0.45), (260, 0.5))):
            sk.on(2 + j).at(0.0)
            sk.glow(ellpoly(hx - 40, hy + 60, rr * 1.2, rr, 40), a=a_, dur=1.2)
        ch6_put(sk, B, x, y, s_, -1, t0=0.2, dur=1.8, layer=20)
        S.night = 0.42
        S.cam = drift(1.0, (1000, 560), 1.12, (hx - 60, hy + 80), S.dur)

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
                         sub='Helene P. Foley · 1994', t0=0.1, dur=2.4)
        ch6_caption(sk, 'Helene P. Foley, The Homeric Hymn to Demeter (1994)', x=110, y=992, size=30,
                      t0=S.t(TM.w(65, 'Helene Foley')) + 0.2, dur=1.4)
        t_m = S.t(TM.w(65, 'a mother'))
        t0_ = max(2.8, t_m - 0.2)
        sk.at(t0_)
        i0 = len(sk.items)
        cast.embrace_pair(sk, 1440, 960, s=1.8, layer=60)
        ch6_squeeze(sk, i0, t0_, 1.6)
        S.cam = drift(1.0, (960, 540), 1.06, (1000, 540), S.dur)

    FR = dict(x0=0, width=4200, layer=0)

    def frieze_all(sk, fr, T, pre):
        """the wedding procession (father, mother with torches, the cart, the groom's house) and the abduction
        (Demeter with her torch behind the chariot); T: name -> ink time (ignored when pre)"""
        P = -50.0 if pre else None
        frieze_at(sk, 'ascalaphus', 520, fr, P if pre else T['father'])
        frieze_at(sk, 'torchbearer', 830, fr, P if pre else T['mother'])
        frieze_at(sk, 'wedding', 1330, fr, P if pre else T['cart'])
        _frieze_house(sk, 2000, fr, P if pre else T['house'])
        frieze_at(sk, 'ceres', 2720, fr, P if pre else T.get('ceres', 1e9))
        frieze_at(sk, 'dis_chariot', 3260, fr, P if pre else T.get('dis', 1e9))

    def s_frieze(S):
        sk = S.sk
        fr = sets.set_frieze(sk, 'band', t0=0.0, dur=2.0, **FR)
        t_ = lambda ph: S.t(TM.w(65, ph))
        T = dict(father=max(1.2, t_('fathers') - 0.2), mother=max(1.8, t_('a bride') - 0.3),
                 cart=max(2.2, t_('a bride') + 0.2), house=max(2.6, t_("husband's") - 0.5))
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
        an = sets.set_olympus(sk, 'far', t0=0.0, dur=2.6, layer=0)
        F = cast.demeter('refuse', hf=1, expr='stern', arm_n=cast._A((88, -214), 'palm_out'))   # open elbow
        ch6_put(sk, F, 520, 1260, 2.15, 1, t0=1.3, dur=1.5, layer=30)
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
    r = sets.frieze_figure(sk, kind, x, fr=fr, f=f, t0=t0)
    # retime: ink the figure over about 1.2 s from t0
    its = sk.items[i0:]
    if its:
        st = min(it[-2] for it in its)
        en = max(it[-2] + it[-1] for it in its)
        k = min(1.0, 1.2 / max(1e-6, en - st))
        sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - st) * k, it[-1] * k) for it in its]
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
        sk.wash(panel, STONE, a=0.5, dur=0.8)
        sk.add(cards._close(panel), w=3.0, dur=0.6)
        sk.add(cards._close(cards._rect(280, 150, 1640, 960)), w=1.4, a=0.8, dur=0.5)
        ch6_put(sk, cast.bust('demeter', expr='calm', angle='profile'), 640, 960, 1.05, 1, t0=0.5, dur=1.5, layer=20)
        ch6_put(sk, cast.bust('persephone', expr='calm', angle='profile', crown=True), 1290, 960, 1.05, -1, t0=1.3,
                dur=1.5, layer=40)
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

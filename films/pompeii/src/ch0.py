"""Lost Worlds film 1 (Pompeii): chapter 0 = the COLD OPEN (p1-p5) and the 4 s TITLE card. Starts at film time 0.0.
Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.

Shots (script 5e shots 001-012; numbers kept so the Short's crop table and the review can name them):
  001 p1  OPENING FRAME, one take: the terrace at Misenum inks in (noon paper, no lettering); the mother comes to the
          parapet from behind and lifts her arm on 'calls'; her brother, the admiral, climbs up into frame from the
          house steps on 'her brother'; a thin grey stroke climbs from the far mountain, ember at its base ('something
          strange in the sky'). Slow push-in over her shoulder, then a tilt up to the stroke. (001 + 002 of the list.)
  003 p2  the mountain across the bay (long view): the cloud climbs as a trunk on 'climbing', spreads into branches on
          'spreading'; 'about 30 km across the bay' on 'thirty kilometres'. Tilt up with the column, pull back on the
          crown. (003 + 004.)
  005 p2  ('Her son is seventeen') the terrace again, the column full over the bay; the boy from behind a little apart
          from the two adults, a scroll in his hand; the small title 'Pompeii / the last day, hour by hour' inks lower
          left at about 0:30; on 'pine tree' a pale umbrella pine is sketched in the sky beside the column and fades.
  006 p3  the bay map, already half inked: POMPEII ringed on 'a town', the cloud's grey shadow spreads south-east down
          the wind until it covers the ring. Push in to the town.
  007 p3  ('Nearly all of them ...') the street at noon, wide: walkers, a mule and cart, a child; nobody looks up; the
          thin column over the roofs at the right. Slow pan.
  008 p3  ('and in about eighteen hours ...') the clock strip, full: travel right along the notches from the ember marker
          at about 1 pm to the blank end; pull back to the whole strip as 'about eighteen hours' is lettered over it.
  009 p4  the steps at Misenum: the admiral (small, side silhouette) goes down toward the harbour, arm raised; small
          figures run to the boats; the column over the far shore.
  010 p4  ('the boy says he would rather stay and study') the boy's small table on the terrace: he sits back down (his
          back), his hand finds the line on the wax tablet; the column keeps growing over the top edge.
  011 p5  the tablet close: the hand writes; the written line runs off the tablet and becomes the horizon of the bay;
          SEAL: SEEN stamped lower right on 'the one eyewitness'.
  012 p5  ('and by the ash itself') a Pompeii doorstep: fine grey ash stipples down and settles on the stone; the
          GROUND seal stamped beside SEEN on 'ash itself'.
  TITLE   cards.title_shot at TM.title_start() (4 s, before hour card I).

Helpers (prefixed ch0_; ch1 imports them): ch0_keys (camera from keys), ch0_ink (squeeze what fn draws into a time
window), ch0_static (finished items of a drawing), ch0_shift / ch0_alpha (move / fade dynamic items), ch0_hud +
ch0_hud_dyn (screen-fixed lettering and seals over a moving camera), ch0_Fig (a cast figure as cached dynamic items,
re-posed on a phase), ch0_column (the eruption column as dyn items, cached by quantised time).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, quad
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from pal import ASH, OLIVE, SEA, STONE, UMBERW, LINEN, PUMICE_W

TERRACE_SEED = 11          # the same terrace every time we come back to it (001, 005, ch1 051)
TERRACE_COL = dict(h=430, scale=0.46, wind=1, spread=1.0, seed=3)      # the column as seen from the terrace


# =================================================================== helpers (shared with ch1)
def ch0_keys(keys):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys"""
    return lambda u: env(u, keys)


def ch0_ink(sk, t0, dur, fn, layer=None):
    """run fn() with the cursor at t0 (and on layer), squeezing what it draws into [t0, t0 + dur]"""
    i0 = len(sk.items)
    L0 = sk.layer
    if layer is not None:
        sk.on(layer)
    sk.at(t0)
    r = fn()
    cards._fit(sk, i0, t0, dur, stretch=False)
    sk.on(L0)
    return r


def ch0_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch0_shift(items, dx=0.0, dy=0.0, k=1.0, c=(0.0, 0.0)):
    """dynamic items moved by (dx, dy), scaled by k about c"""
    c = np.asarray(c, float)
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1])
            p['x'] = float((p['x'] - c[0]) * k + c[0] + dx)
            p['y'] = float((p['y'] - c[1]) * k + c[1] + dy)
            p['size'] = p['size'] * k
            out.append(('t', p) + tuple(it[2:]))
            continue
        P = (np.asarray(it[1], float) - c) * k + c + (dx, dy)
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], P, it[2] * (k ** 0.6)) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def ch0_alpha(items, a):
    """dynamic items with their strength multiplied by a (occluders are dropped when a is small)"""
    if a >= 0.999:
        return list(items)
    out = []
    for it in items:
        k = it[0]
        if a <= 0.002:
            continue
        if k in ('s', 'r', 'p', 'w'):
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif k == 't':
            out.append(it[:2] + (it[2] * a,) + it[3:])
        elif k == 'f':
            if a > 0.5:
                out.append(it)
        else:
            out.append(it[:2] + (it[2] * a,) + it[3:])
    return out


def ch0_hud(fn, seed=3, layer=300):
    """timed items drawn by fn(sk) in SCREEN coordinates (a seal, a title, a caption) for ch0_hud_dyn; on a high
    layer so they sit in front of the whole drawing"""
    sk = Sketch(seed)
    sk.at(0.0)
    sk.on(layer)
    fn(sk)
    return myth.soften_fades(sk.items)


def ch0_scr(items, cam):
    """dynamic items laid out in SCREEN coordinates -> world items for the camera (zoom, cx, cy)"""
    z, cx, cy = cam
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1])
            p['x'] = cx + (p['x'] - 960) / z
            p['y'] = cy + (p['y'] - 540) / z
            p['size'] = p['size'] / z
            p['track'] = p.get('track', 0) / z
            out.append(('t', p) + tuple(it[2:]))
            continue
        P = (np.asarray(it[1], float) - (960.0, 540.0)) / z + (cx, cy)
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], P, it[2] / z) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def ch0_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u, carried into the world for the camera at u, so they stay put on
    the screen while the camera moves under them"""
    def dyn(u):
        return ch0_scr(at_time(items, u), cam(u) if callable(cam) else cam)
    return dyn


class ch0_Fig:
    """a cast figure as dynamic items, cached per (pose, quantised phase): draw it anywhere each frame cheaply"""

    def __init__(self, who, view='back', s=1.0, f=1, mode='wash', L=60, held=None, nph=12, **kw):
        self.who, self.view, self.s, self.f, self.mode, self.L, self.held, self.nph, self.kw = \
            who, view, s, f, mode, L, held, nph, kw
        self._c = {}

    def items(self, x, y, pose='stand', phase=0.0, s=None, a=1.0, f=None):
        q = int(round((phase % 1.0) * self.nph)) % self.nph if pose in ('walk', 'run') else 0
        key = (pose, q)
        if key not in self._c:
            F = cast.figure(self.who, pose, view=self.view, phase=q / self.nph, held=self.held, **self.kw)
            self._c[key] = (F, cast.figure_items(F, 0.0, 0.0, 1.0, 1, self.mode, self.L))
        F, its = self._c[key]
        s = self.s if s is None else s
        f = self.f if f is None else f
        out = []
        for it in its:
            P = np.asarray(it[1], float) * (f * s, s) + (x, y)
            if it[0] in ('s', 'r', 'p'):
                out.append((it[0], P, max(0.8, it[2] * s ** 0.5)) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return ch0_alpha(out, a) if a < 0.999 else out

    def ink(self, sk, x, y, t0, dur=0.8, pose='stand', layer=None, s=None, f=None):
        """ink the figure into sk (appears over dur from t0, occluder first)"""
        F = cast.figure(self.who, pose, view=self.view, held=self.held, **self.kw)
        sk.at(t0)
        cast.put(sk, F, x, y, self.s if s is None else s, self.f if f is None else f, mode=self.mode,
                 layer=self.L if layer is None else layer, dur=dur)
        return F


class ch0_column:
    """the eruption column at a base point as dynamic items: k(u) its growth (0..1), cached by quantised time (the
    column's own billowing is slow, so 8 updates a second read as smooth drift)"""

    def __init__(self, base, kfun, L=30, q=8.0, **kw):
        self.base, self.kfun, self.L, self.q, self.kw = base, kfun, L, q, kw
        self._c = {}

    def items(self, u):
        uq = round(u * self.q) / self.q
        k = round(float(self.kfun(uq)), 3)
        key = (uq, k)
        if key not in self._c:
            if len(self._c) > 400:
                self._c.clear()
            self._c[key] = fx.column_items(uq, self.base, k=k, L=self.L, **self.kw)
        return self._c[key]


def ch0_seal_hud(kind, t0, x=1690, y=880, r=88, ang=-0.08):
    """an evidence seal stamped in screen space (lower right) at shot time t0"""
    return ch0_hud(lambda sk: cards.seal(sk, kind, x=x, y=y, r=r, t0=t0, ang=ang), seed=7)


def ch0_terrace(sk, pre=True, t0=0.0, dur=None, ink_from=0.0, tod='noon'):
    return sets.set_misenum(sk, 'terrace', t0=t0, pre=pre, dur=dur, seed=TERRACE_SEED, tod=tod, ink_from=ink_from)


# where the three stand at the parapet (feet), seen from behind; all left of the far mountain so it stays clear
MOTHER = dict(x=1040, y=1066, s=1.32)
ADMIRAL = dict(x=850, y=1070, s=1.36)
BOY = dict(x=1490, y=1064, s=1.18)


# =================================================================== p1: the opening frame
def d001_terrace(TM):
    def draw(S):
        sk = S.sk
        A = ch0_terrace(sk, pre=False, t0=0.0, dur=2.6, ink_from=0.3)
        summit = A['summit']
        t_woman = S.t(TM.w(1, 'a woman'))
        t_calls = S.t(TM.w(1, 'calls'))
        t_bro = S.t(TM.w(1, 'her brother'))
        t_str = S.t(TM.w(1, 'something strange'))
        mo = ch0_Fig('mother', 'back', s=MOTHER['s'], L=60)
        ad = ch0_Fig('admiral', 'back', s=ADMIRAL['s'], L=64)
        # the mother comes to the parapet as the set finishes inking and lifts her arm as the first words arrive
        # (script 6); she points again, higher, on 'calls'
        t_in = 0.5
        t_pt = TM.ps(1) - S.shot.start - 0.1
        y_rest = MOTHER['y']

        def mother(u):
            if u < t_in:
                return []
            k = ss((u - t_in) / 1.6)
            pose = 'point' if u >= t_pt else ('walk' if k < 0.98 else 'stand')
            y = y_rest + 70 * (1 - k)
            return mo.items(MOTHER['x'], y, pose=pose, phase=(u - t_in) * 0.9, s=MOTHER['s'] * (1.06 - 0.06 * k),
                            a=min(1.0, (u - t_in) / 0.4))

        # her brother climbs up into frame from the house steps below the terrace edge
        t_up = t_bro - 0.3

        def admiral(u):
            if u < t_up:
                return []
            k = ss((u - t_up) / 2.2)
            pose = 'climb' if k < 0.95 else 'stand'
            return ad.items(ADMIRAL['x'], ADMIRAL['y'] + 260 * (1 - k), pose=pose)

        # the thin grey stroke: begins before 'something strange', ember at its base
        t_col = max(t_in + 1.0, t_str - 2.2)
        col = ch0_column(summit, lambda u: 0.04 + 0.22 * ss((u - t_col) / max(1.0, S.dur - t_col)) if u > t_col else 0.0,
                         L=30, glow=0.9, **TERRACE_COL)
        S.dyn = lambda u: col.items(u) + mother(u) + admiral(u)
        # slow push-in over her shoulder toward the far shore, then a tilt up to the stroke
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_bro, (1.1, 1010, 600)), (t_str, (1.16, 1100, 545)),
                          (S.dur, (1.24, 1180, 455))])
        S.night = A['night']
    return draw


# =================================================================== p2: the cloud climbs
def d003_column(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', t0=-1.0, pre=False, dur=1.6, ink_from=0.55, seed=21)
        summit = A['summit']
        t_cl = S.t(TM.w(2, 'a cloud is climbing'))
        t_tr = S.t(TM.w(2, 'like a trunk'))
        t_br = S.t(TM.w(2, 'spreading into'))
        t_km = S.t(TM.w(2, 'thirty kilometres'))

        def k(u):
            # trunk climbs from the cut, reaches the crown on 'trunk', spreads on 'spreading into branches'
            if u < t_tr:
                return 0.18 + 0.45 * ss((u + 0.6) / max(1.0, t_tr + 0.6))
            return 0.63 + 0.37 * ss((u - t_br + 0.6) / 2.4)
        col = ch0_column(summit, k, L=30, h=600, scale=0.92, wind=1, spread=1.0, glow=0.9, seed=3)
        cap = ch0_hud(lambda s_: cards.caption(s_, 'about 30 km across the bay', x=960, y=850, size=46, t0=t_km - 0.2,
                                               dur=0.5, anchor='mm', rule=False))
        # tilt up with the column as it grows; pull back and drift right along the branches
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.32, summit[0] + 40, 610)), (t_cl, (1.3, summit[0] + 40, 590)),
                                         (t_tr, (1.12, summit[0] + 70, 410)), (t_br + 0.5, (1.02, 960, 470)),
                                         (S.dur, (1.0, 990, 520))]), [], area=cards.SAFE)
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: col.items(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p2: her son is seventeen
def d005_boy(TM):
    def draw(S):
        sk = S.sk
        A = ch0_terrace(sk, pre=True)
        summit = A['summit']
        mo = ch0_Fig('mother', 'back', s=MOTHER['s'], L=60)
        ad = ch0_Fig('admiral', 'back', s=ADMIRAL['s'], L=64)
        boy = ch0_Fig('boy', 'back', s=BOY['s'], L=68, held='scroll')
        t_son = S.t(TM.w(2, 'Her son'))
        t_pine = S.t(TM.w(2, 'pine tree'))
        t_write = S.t(TM.w(2, 'he will write'))
        # the boy stands a little apart (right), on his own; he comes in on 'Her son'
        t_in = max(0.2, t_son - 0.3)
        # the pale pine sketched in the sky beside the column (comparison), then fading
        px, py = summit[0] - 410, summit[1] - 40
        pine_items = ch0_static(lambda s_: sets.umbrella_pine(s_, px, py, h=330, wa=0.22, seed=4, lean=0.05), seed=4)
        pine_items = [it for it in pine_items if it[0] != 'f']
        pine_items = [it[:-1] + (40,) for it in pine_items]

        def pine_dyn(u):
            if u < t_pine - 0.6:
                return []
            a = min(1.0, (u - t_pine + 0.6) / 0.9) * (1.0 - ss((u - (S.dur - 1.6)) / 1.4))
            return ch0_alpha(pine_items, 0.75 * a)
        col = ch0_column(summit, lambda u: 0.9 + 0.1 * ss(u / 4.0), L=30, glow=0.85, **TERRACE_COL)
        title = ch0_hud(lambda s_: cards.opening_title_lw(s_, t0=0.3, x=120, y=150, dur=1.6))

        def boy_items(u):
            if u < t_in:
                return []
            k = ss((u - t_in) / 1.4)
            return boy.items(BOY['x'] + 60 * (1 - k), BOY['y'] + 40 * (1 - k), pose='walk' if k < 0.95 else 'stand',
                             phase=(u - t_in) * 0.9, a=min(1.0, (u - t_in) / 0.4))
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_son, (1.0, 965, 540)), (t_write, (1.05, 1010, 540)),
                          (S.dur, (1.07, 1010, 515))])
        still = mo.items(MOTHER['x'], MOTHER['y'], pose='point') + ad.items(ADMIRAL['x'], ADMIRAL['y'], pose='stand')
        hud = ch0_hud_dyn(title, S.cam)
        S.dyn = lambda u: col.items(u) + pine_dyn(u) + still + boy_items(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p3: the map, the street, the strip
def d006_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.4, dur=2.4, labels=('vesuvius',), title=False)
        t_town = S.t(TM.w(3, 'a town'))
        t_cloud = S.t(TM.w(3, 'Under that cloud'))
        sk.on(20)
        ring = cards.map_ring(sk, m, 'pompeii', t0=t_town - 0.1, r=30)
        px, py = m['pts']['pompeii']
        sk.at(t_town + 0.1)
        cards._dot(sk, px, py, r=6)
        cards._mlabel(sk, 'POMPEII', px + 110, py - 10, size=cards.LBL_MIN)

        def fan(u):
            k = ss((u - t_cloud + 0.4) / max(1.5, t_town + 1.2 - t_cloud))
            return cards.map_fan(m, k=k, bearing=128, spread=30, length=420, L=12) if k > 0 else []
        S.dyn = lambda u: fan(u) + ring['pulse'](u, t_town + 0.3)
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.0, 960, 540)), (t_town, (1.12, 1060, 560)),
                                         (S.dur, (1.34, px - 40, py - 30))]),
                               [cards.text_box_world('POMPEII', px + 110, py - 10, cards.LBL_MIN, track=6, pad=10),
                                (px - 40, py - 40, px + 40, py + 40)])
        S.night = 0.0
    return draw


class ch0_Walkers:
    """small townspeople walking along a street line as side silhouettes: [(who, x0, speed px/s, f, phase0, held)]"""

    def __init__(self, specs, y, s, L=70, mode='sil', xlim=(-200, 2200)):
        self.specs, self.y, self.s, self.L, self.mode, self.xlim = specs, y, s, L, mode, xlim
        self.figs = {}

    def items(self, u):
        out = []
        for i, (who, x0, v, f, ph, held) in enumerate(self.specs):
            if (who, f, held) not in self.figs:
                self.figs[(who, f, held)] = ch0_Fig(who, 'side', s=self.s, f=f, mode=self.mode, L=self.L + i * 0.5,
                                                    held=held, nph=10)
            x = x0 + v * u
            if not (self.xlim[0] < x < self.xlim[1]):
                continue
            pose = 'walk' if v else 'stand'
            out += self.figs[(who, f, held)].items(x, self.y, pose=pose, phase=ph + u * abs(v) / (95 * self.s))
        return out


def d007_street(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', t0=-1.2, pre=False, dur=1.8, ink_from=0.6, tod='noon', seed=31)
        gy = A['gy']
        s = 0.5
        walkers = ch0_Walkers([('townsman', 120, 34, 1, 0.0, None), ('townswoman', 760, -28, -1, 0.3, 'basket'),
                               ('porter', -80, 30, 1, 0.6, 'jar'), ('child', 1040, 52, 1, 0.1, None),
                               ('townsman', 1500, -24, -1, 0.5, 'bundle'), ('townswoman', 1820, -30, -1, 0.2, None)],
                              gy + 6, s, L=70)
        mule = ch0_Fig('townsman', 'side', s=s, f=1, mode='sil', L=72, nph=10)
        mul = {}

        def mule_items(u):
            x = 380 + 26 * u
            q = int(round((u * 1.4) % 1.0 * 8)) % 8
            if q not in mul:
                M = cast.mule(q / 8, 'walk', 'mule')
                mul[q] = cast.figure_items(M, 0, 0, 1.0, 1, 'sil', 71)
            its = [(it[0], np.asarray(it[1]) * (s, s) + (x, gy + 40)) + tuple(it[2:]) for it in mul[q]]
            return its + mule.items(x - 70, gy + 40, pose='walk', phase=u * 0.55)
        col = ch0_column(A['summit'], lambda u: 0.45 + 0.1 * ss(u / 6.0), L=8, h=330, scale=0.3, wind=1, spread=0.8,
                         glow=0.8, seed=3)
        S.dyn = lambda u: col.items(u) + walkers.items(u) + mule_items(u)
        S.cam = ch0_keys([(0.0, (1.18, 720, 640)), (S.dur, (1.18, 1100, 600))])
        S.night = A['night']
    return draw


def d008_strip(TM):
    def draw(S):
        sk = S.sk
        st = cards.clock_strip(sk, 'full', t0=-1.0, dur=1.8, hour=13.0)
        X = st['x']
        lanes = st['lanes']
        t_h = S.t(TM.w(3, 'eighteen hours'))
        t_run = S.t(TM.w(3, 'will run out'))
        y_b = lanes[0][0] - 150
        sk.on(30)
        sk.at(t_h - 0.2)
        sk.add(np.array([(X(13.0), y_b + 26), (X(13.0), y_b), (X(32.0), y_b), (X(32.0), y_b + 26)]), w=2.2, wob=0.2,
               dur=0.9)
        cards._text(sk, 'about eighteen hours', (X(13.0) + X(32.0)) / 2, y_b - 40, size=54, font='serif_i', dur=0.7)
        marker = st['dyn']['marker']
        S.dyn = lambda u: marker(u, 13.0)
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.5, X(13.0) + 120, 560)), (0.8, (1.5, X(13.0) + 200, 560)), (t_h - 0.4, (1.5, X(31.0) - 300, 560)),
                                         (t_run, (1.0, 960, 520)), (S.dur, (1.02, 960, 520))]),
                               [(X(13.0) - 30, y_b - 80, X(13.0) + 30, y_b)], area=cards.SAFE)
        S.night = 0.0
    return draw


# =================================================================== p4: the admiral goes; the boy stays
def d009_steps(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'steps', t0=-1.2, pre=False, dur=1.8, ink_from=0.6, seed=12)
        st = A['steps']
        summit = A['summit']
        t_adm = S.t(TM.w(4, 'an admiral'))
        t_ship = S.t(TM.w(4, 'a ship'))
        t_ask = S.t(TM.w(4, 'asks the boy'))
        ad = ch0_Fig('admiral', 'side', s=1.0, f=-1, mode='sil', L=60, nph=10)
        # down the steps from the top (right) toward the harbour (left), a pause to raise an arm on 'orders a ship'
        path = np.array(st, float)
        dist = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])

        def at(d):
            return float(np.interp(d, dist, path[:, 0])), float(np.interp(d, dist, path[:, 1]))

        t0 = max(0.3, t_adm - 0.8)

        def adm(u):
            if u < t0:
                return []
            # walks down, pauses at the arm-raise, walks on
            v = 95.0
            if u < t_ship:
                d = (u - t0) * v
                pose = 'walk'
            elif u < t_ship + 1.4:
                d = (t_ship - t0) * v
                pose = 'gesture'
            else:
                d = (t_ship - t0) * v + (u - t_ship - 1.4) * v
                pose = 'walk'
            d = min(d, dist[-1])
            x, y = at(d)
            sc = 0.62 + 0.3 * d / dist[-1]
            return ad.items(x, y + 4, pose=pose, phase=u * 0.9, s=sc, a=min(1.0, (u - t0) / 0.4))
        runners = []
        for j, (dl, x0) in enumerate(((0.0, 560), (0.5, 640), (1.1, 520))):
            F = ch0_Fig('runner' if j != 1 else 'servant', 'side', s=0.42, f=-1, mode='sil', L=56 + j, nph=8)
            runners.append((t_ship + 0.3 + dl, x0, F))

        def run_items(u):
            out = []
            for (ta, x0, F) in runners:
                if u < ta:
                    continue
                k = (u - ta)
                x = x0 - 120 * k
                y = 900 - 40 * min(1.0, k / 1.2)
                if x < 60:
                    continue
                out += F.items(x, y, pose='run', phase=k * 1.6)
            return out
        col = ch0_column(summit, lambda u: 1.0, L=8, h=320, scale=0.34, wind=1, spread=1.0, glow=0.85, seed=3)
        S.dyn = lambda u: col.items(u) + adm(u) + run_items(u)
        S.cam = ch0_keys([(0.0, (1.12, 1060, 560)), (t_ship, (1.15, 860, 650)), (t_ask, (1.12, 700, 700)),
                          (S.dur, (1.1, 640, 690))])
        S.night = A['night']
    return draw


def ch0_boy_at_table(sk, x=1330, floor=1046, s=1.18, layer=70, t0=-50.0, dur=0.8):
    """the boy's small table on the terrace: a bench, a little table with a scroll and the wax tablet; returns the
    seat point (for the boy's back view, seated) and the tablet point"""
    L0 = sk.layer
    sk.on(layer)
    sk.at(t0)
    sets.bench(sk, x, floor, w=230 * s, h=62 * s)
    tx, ty = x + 150 * s, floor - 40
    sets.table(sk, tx, ty, w=200 * s, h=118 * s)
    top = ty - 118 * s
    sets.scroll_prop(sk, tx - 30 * s, top - 6, w=110 * s, s=0.5 * s, lines=3, seed=2)
    sets.tablet_prop(sk, tx + 52 * s, top - 4, s=0.32 * s, written=0.4, seed=3, ang=-0.05)
    if t0 > -10:
        cards._fit(sk, len(sk.items) - 1, t0, dur, stretch=False)
    sk.on(L0)
    return dict(seat=(x - 10 * s, floor - 62 * s), tablet=(tx + 52 * s, top - 4))


def d010_table(TM):
    """the boy sits back down at his small table on the terrace (from behind), the column over the bay; the adults
    have gone in; push in from wide to his back and the tablet"""
    def draw(S):
        sk = S.sk
        A = ch0_terrace(sk, pre=True)
        summit = A['summit']
        t_says = S.t(TM.w(4, 'the boy says'))
        t_study = S.t(TM.w(4, 'and study'))
        i0 = len(sk.items)
        tb = ch0_boy_at_table(sk, layer=50, t0=-50.0)
        boy = ch0_Fig('boy', 'back', s=BOY['s'], L=68)
        bx, by = tb['seat']

        def boy_items(u):
            # walks in to the bench, sits on 'stay and study'
            t_sit = max(0.6, t_study - 1.2)
            if u < t_sit:
                k = ss(u / t_sit)
                return boy.items(bx + 200 * (1 - k), 1062, pose='walk', phase=u * 0.9)
            return boy.items(bx, by, pose='seated_write_shins')
        mo = ch0_Fig('mother', 'back', s=MOTHER['s'], L=60)
        col = ch0_column(summit, lambda u: 0.95 + 0.05 * ss(u / 5.0), L=30, glow=0.85, **TERRACE_COL)
        S.dyn = lambda u: col.items(u) + mo.items(MOTHER['x'], MOTHER['y'], pose='stand') + boy_items(u)
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_says, (1.04, 1010, 560)), (S.dur, (1.3, 1240, 690))])
        S.night = A['night']
    return draw


# =================================================================== p5: the eyewitness and the ash
def d011_writing(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'tablet', t0=-1.0, pre=False, dur=1.4, ink_from=0.7, seed=131)
        le = A['line_end']
        t_why = S.t(TM.w(5, 'why we know'))
        t_last = S.t(TM.w(5, 'the last day'))
        t_eye = S.t(TM.w(5, 'the one eyewitness'))
        y0 = le[1] + 4
        xa, xb = le[0] - 10, le[0] + 230          # the line written on the wax
        t_w0, t_run = 0.4, max(1.8, t_why - 0.2)
        # the hand (young dressing, a stylus), moved so its point follows the writing
        hk = Sketch(9)
        hk.at(-50)
        hk.on(70)
        anc = cast.big_hand(hk, 0.0, 0.0, s=0.95, pose='write', dressing='young', ang=-0.45, tool='stylus', layer=70)
        hand = at_time(hk.items, 1e9)
        tip = np.array(anc['tip'], float)

        def head(u):
            return xa + (xb - xa) * ss((u - t_w0) / max(0.5, t_run - t_w0))

        def hand_items(u):
            x = head(u)
            lift = ss((u - t_run) / 0.9)
            a = 1.0 - ss((u - t_run - 0.3) / 0.7)
            if a <= 0.01:
                return []
            dx, dy = x - tip[0] + 30 * lift, y0 - tip[1] + 70 * lift + 3 * math.sin(u * 9)
            return ch0_alpha(ch0_shift(hand, dx, dy), a)

        def written(u):
            x = head(u)
            if x <= xa + 2:
                return []
            xs = np.linspace(xa, x, max(3, int((x - xa) / 8)))
            P = np.stack([xs, y0 + 2.5 * np.sin(xs * 0.21) + 1.5 * np.sin(xs * 0.53)], 1)
            return [('s', P, 2.2, 0.85, 66)]
        # the line runs off the tablet, across the paper, and becomes the shoreline of the bay
        X1 = 3500
        yh = y0 - 260
        run_P = np.vstack([quad((xb, y0), (1750, y0 + 10), (2150, yh)), seg((2150, yh), (X1, yh))[1:]])
        sk.on(60)
        sk.at(t_run)
        sk.add(run_P, w=2.6, a=0.95, wob=0.3, dur=max(1.4, t_last - t_run - 0.4))
        # beyond the desk: the bay - the far shore and its mountain, sea strokes and the column (from the terrace)
        sk.on(5)
        mx = 2780
        cone = sets.cone_profile(mx, yh, 270, 104, seed=3)
        sk.at(t_last - 1.0)
        sk.add(cone, w=2.4, wob=0.3, dur=0.9)
        sk.wash(np.vstack([cone, [(cone[-1][0], yh), (cone[0][0], yh)]]), OLIVE, 0.35)
        sk.add(seg((2000, yh), (2500, yh - 6)), w=1.8, wob=0.3, dur=0.3)
        sk.add(seg((3060, yh - 4), (3500, yh - 12)), w=1.8, wob=0.3, dur=0.3)
        for j in range(8):
            yy = yh + 28 + j * 30
            sk.add(seg((2020 + 30 * j + 60 * (j % 2), yy), (3480 - 26 * j, yy)), w=1.0, a=0.35, wob=0.3, dur=0.12)
        sk.wash(np.array([(1990, yh), (3520, yh), (3520, yh + 300), (1990, yh + 300)]), SEA, 0.24)
        summit = tuple(cone[len(cone) // 2])
        col = ch0_column(summit, lambda u: 0.8 + 0.2 * ss((u - t_last) / 3.0) if u > t_last - 1.2 else 0.0, L=8,
                         h=420, scale=0.45, wind=1, spread=0.9, glow=0.85, seed=3)
        seal = ch0_seal_hud('seen', t_eye - 0.1)
        S.cam = ch0_keys([(0.0, (1.3, xa + 120, y0 - 30)), (t_run, (1.28, xb - 20, y0 - 30)),
                          (t_run + 1.2, (1.12, xb + 520, y0 - 150)), (t_last + 0.6, (1.0, 2700, yh - 40)),
                          (S.dur, (1.0, 2760, yh - 70))])
        hud = ch0_hud_dyn(seal, S.cam)
        S.dyn = lambda u: col.items(u) + written(u) + hand_items(u) + hud(u)
        S.night = 0.0
    return draw


def d012_doorstep(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'doorstep', t0=-1.0, pre=False, dur=1.4, ink_from=0.7, ash=0.0, seed=33)
        step = A['step']
        t_ash = S.t(TM.w(5, 'the ash itself'))
        # the hand's width of fine grey ash: stipple falling, then settling as a thin grey layer on the step
        box = (step[0] - 520, -200, step[0] + 520, step[1] + 10)
        gy = step[1]

        top = np.array([(529, 754), (1391, 754), (1444, 864), (478, 864)], float)     # the step's top face
        rng = np.random.default_rng(12)
        DOTS = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(1.6, 3.0), rng.uniform(0.3, 0.6)) for _ in range(420)]

        def settle(u):
            # a dusting that thickens: a grey wash over the step's top face and a stipple of grains on it
            k = ss((u + 0.4) / 2.6)
            if k <= 0.01:
                return []
            out = [('w', top, ASH, 0.55 * k, 46)]
            n = int(len(DOTS) * k)
            for fx_, fy_, r, a in DOTS[:n]:
                y = 754 + fy_ * 108
                xl = 529 + (478 - 529) * fy_
                xr = 1391 + (1444 - 1391) * fy_
                out.append(('k', ellpoly(xl + fx_ * (xr - xl), y, r, r * 0.8, 5), a, 46.2))
            return out
        seen = ch0_hud(lambda s_: cards.seal(s_, 'seen', x=1500, y=880, r=88, t0=-1.0, ang=-0.08), seed=7)
        ground = ch0_hud(lambda s_: cards.seal(s_, 'ground', x=1730, y=880, r=88, t0=t_ash, ang=0.06), seed=8)
        S.cam = ch0_keys([(0.0, (1.18, 960, 470)), (S.dur, (1.32, 960, 640))])
        h1, h2 = ch0_hud_dyn(seen, S.cam), ch0_hud_dyn(ground, S.cam)

        def fall(u):
            its = fx.ash_items(u, box, dens=2.2, drift=0.25, seed=5, L=45, speed=70) + \
                fx.ash_items(u, box, dens=1.6, drift=0.3, pale=True, seed=6, L=45.2, speed=55)
            return [(it[0], it[1] * 1.0, it[2] * 1.6) + tuple(it[3:]) if it[0] == 'p' else it for it in its]
        S.dyn = lambda u: fall(u) + settle(u) + h1(u) + h2(u)
        S.night = A['night']
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph, d=0.25: TM.w(k, ph) - d
    return [
        Shot(0.0, d001_terrace(TM), name='001 terrace: the mother points, her brother comes up, the stroke rises', seed=1),
        Shot(TM.ps(2) - 0.3, d003_column(TM), name='003 the cloud climbs like a trunk and spreads', seed=3),
        Shot((TM.sent_end(2, 1) + TM.w(2, 'Her son')) / 2, d005_boy(TM), name='005 her son, seventeen; the pine', seed=5),
        Shot(TM.ps(3) - 0.3, d006_map(TM), name='006 map: under that cloud, a town', seed=6),
        Shot((TM.sent_end(3, 1) + TM.w(3, 'Nearly all')) / 2, d007_street(TM), name='007 the street at noon, wide', seed=7),
        Shot(W_(3, 'and in about'), d008_strip(TM), name='008 clock strip: about eighteen hours', seed=8),
        Shot(TM.ps(4) - 0.3, d009_steps(TM), name='009 the admiral goes down to the harbour', seed=9),
        Shot(W_(4, 'the boy says'), d010_table(TM), name='010 the boy stays at his table', seed=10),
        Shot(TM.ps(5) - 0.3, d011_writing(TM), name='011 the writing line becomes the shore; SEEN', seed=11),
        Shot(W_(5, 'and by the ash'), d012_doorstep(TM), name='012 ash on a Pompeii doorstep; GROUND', seed=12),
        cards.title_shot(TM.title_start()),
    ]

"""Lost Worlds film 1 (Pompeii): CHAPTER V "Dawn" (about 1 am to 8 am), voice parts p61-p75.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.
Cuts fall on sentence ends or on a clause join, never inside a phrase.

Death is treated soberly: nobody is drawn dying and no body is drawn. People in danger are small silhouettes; when a
surge has passed they are EMPTY outlines (line mode) or dots turned to rings on the plan; the casts are the kit's
featureless white outline; the admiral is seen small, from behind or in silhouette, and afterwards only the sailcloth
and a faint dotted outline remain. The frame stays wide at those moments.

Shots (script 5e, 169-213):
  HOUR V   cards.hour_shot at TM.card_start(61)
  6101 p61  three panels: not lava (struck) / not ashfall (struck) / SURGE; the camera slides to the third
  6102 p61  ('It is a cloud') the third panel large: a live rolling front along the ground; 'hot gas and ash, too
            heavy to rise'
  6103 p61  ('pouring down') the slope at night: the surge pours down the gully, over the wall, across the vines; GROUND
  6201 p62  walker / horse / surge as bars growing at their rates
  6202 p62  ('and in the dark') the house in section, lamp-lit: grey comes under the door and down the roof opening at
            once ('A door will not keep it out'), the lamp goes out, the rooms fill to the ceiling
  6301 p63  the bay map at night: a grey tongue runs west to HERCULANEUM; 'about 1 am'
  6302 p63  ('Hundreds of its people') the boat sheds from the sea: small figures and lamps in the arches and on the
            sand looking seaward; 'more than 300 found here'; GROUND
  6303 p63  ('waiting, perhaps') pan from the arches out to the dark empty sea; the upturned boat
  6401 p64  the front comes from behind the town; grey closes each arch from the top like a blind; nothing else
  6402 p64  ('and the town was buried') the town in section, layer on layer; the bracket 'up to about 20 m'
  6403 p64  ('For years') two journal pages: 'earlier view: extreme heat' / 'Martyn et al., Antiquity (2020): cooler,
            slower'; p64 last clause: the ringed '?' between them, 'still argued'
  6501 p65  the plan in grey dawn: a front from the north dies against the wall; 'about 6:30 am', 'stops at the walls'
  6502 p65  ('Anyone who saw it') inside the gate on the pumice: people turn to the grey bank rising beyond the wall
  6601 p66  the plan: the heavier front goes over the wall and across the whole town; dots become empty rings
  6603 p66  ('and everyone still') the street, empty, as the grey rolls down it and fills the frame
  6701 p67  the count card: four pale, six surge-grey; 'about 6 in 10 of those found: in the surge layers'
  6702 p67  ('on top of the pumice') the deposit section; where people were found: above the pumice
  6703 p67  ('They were not') a dinner sketched in pale line, struck through on the beat: 'not frozen at dinner'
  6801 p68  the road of tombs: empty outlines upright in mid-stride, a tall one holding a small one's hand
  6802 p68  ('carrying keys') close on the things drawn solid beside them: keys, coins, a lamp; GROUND 'found with them'
  6803 p68  ('A still larger') the map at dawn: the widest tongue spreads over Pompeii and out over the bay; 'about 8 am'
  6901 p69  the tally in fives: 'about 1,150 found'
  6902 p69  ('in the two thirds') the plan, two thirds hatched as dug
  6903 p69  ('and there were certainly') roads run off the plan into blank paper: 'a count, not a death toll'
  7001 p70  the plan full of dots (a town of well over 10,000); on 'most people got out' most of them walk out
  7002 p70  ('The historian') two inscribed slabs joined by a line: family names traced after 79 (after S. Tuck)
  7003 p70  ('turning up afterwards') the coast to Ostia: tracks from Pompeii, each town ringed as it is named
  7101 p71  the hollow in the hardened ash: not a body turned to stone
  7102 p71  ('and in eighteen sixty-three') cuffed hands tip a jug; plaster fills the hollow; 'Giuseppe Fiorelli, 1863'
  7201 p72  the white outline in its glass case, a visitor before it: 'the shape of a space'
  7202 p72  ('That eight o'clock surge') the map: the tongue moving south round the bay: 'toward STABIAE'
  7203 p72  ('where a tired') the shore at Stabiae in grey dawn: the heavy man from behind, pillow tied on
  7301 p73  the surf; the ships still pinned in, bows rearing
  7302 p73  ('He lies down') two servants spread a sail; he lowers himself onto it
  7303 p73  ('and twice') a hand holds out a cup, twice; SEEN
  7401 p74  a low ember line and yellow haze along the beach; the others run
  7402 p74  ('He gets to his feet') wide, far: two men raise him; on 'collapses' he sinks and the haze closes over
  7403 p74  ('when daylight returns') clean daylight: the sailcloth, a faint dotted outline: 'found two days later'
  7501 p75  the letter: the nephew's line, a windpipe sketched in the margin; SEEN, his nephew's opinion
  7502 p75  ('Modern doctors') the companions in pale ink, standing, unharmed: 'they breathed the same air'
  7503 p75  ('the honest answer') the blank ring: 'not known'

The two-clock strip (top) runs over the slope, the house, Herculaneum, the gate, the street, the road, and Stabiae;
cards, maps, the plan, the desk and the excavation keep the whole frame.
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
from ch3 import c3_inside, c3_clip_panel
from ch0 import ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_Fig
from pal import ASH, OCHRE, UMBERW, LINEN, PUMICE_W, DARK, TERRA, SURGE, STONE, BRONZE, IRON, WOOD

LANES = ('villa', 'doorstep')


# =================================================================== small helpers
def c5_clamp(z, cx, cy):
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def c5_keys(keys, clamp=True):
    if not clamp:
        return lambda u: env(u, keys)
    return lambda u: c5_clamp(*env(u, keys))


def c5_panel(m):
    """a map's panel with room for its title, for c3_inside"""
    x0, y0, x1, y1 = m['panel']
    return (x0 - 8, y0 - 40, x1 + 8, y1 + 8)


def c5_strip(hour, deposit=0.9, night=False):
    return ch0_hud(lambda s_: cards.clock_strip(s_, 'top', t0=-2.0, dur=0.3, hour=hour, deposit=deposit, night=night,
                                                lanes=LANES), seed=12, layer=290)


def c5_seal(kind, t0, note=None, x=1690, y=880, r=88):
    return ch0_hud(lambda s_: cards.seal(s_, kind, x=x, y=y, r=r, t0=t0, ang=-0.08, note=note), seed=7)


def c5_cap(txt, t0, x=120, y=985, size=48, sub=None, anchor='lm', lift=0.0):
    return ch0_hud(lambda s_: cards.caption(s_, txt, x=x, y=y, size=size, t0=t0, dur=0.5, sub=sub, anchor=anchor, lift=lift))


def c5_note(txt, t0, x, y, size=48, font='serif_i', anchor='mm', halo=True, a=1.0):
    """lettered words in screen space with a soft paper patch under them (they read over any picture)"""
    def fn(s_):
        s_.at(t0)
        if halo:
            w = cards.tw(txt, size, font)
            xa = x - w / 2 if anchor[0] == 'm' else (x if anchor[0] == 'l' else x - w)
            s_.occ(cards._rect(xa - 26, y - size * 0.75, xa + w + 26, y + size * 0.7), dur=0.2)
            s_.wash(cards._rect(xa - 26, y - size * 0.75, xa + w + 26, y + size * 0.7), (236, 226, 204), 0.55, dur=0.3)
        cards._text(s_, txt, x, y, size=size, font=font, anchor=anchor, a=a, dur=0.5)
    return ch0_hud(fn, seed=9)


def cat(*parts):
    out = []
    for p in parts:
        out += p
    return out


def hudd(cam, *parts):
    return ch0_hud_dyn(cat(*parts), cam)


def _cut(TM, k, phrase):
    return TM.w(k, phrase) - 0.15


def _ground(A, y):
    g = A.get('ground')
    return g if callable(g) else (lambda x: float(y))


def _rise(u, t0, d=0.6):
    return ss((u - t0) / max(1e-6, d))


def _dotted(items, dash=10.0, gap=8.0, w=1.8, a=0.85, L=None):
    out = []
    for it in items:
        if it[0] != 's':
            continue
        P = np.asarray(it[1], float)
        if len(P) < 2:
            continue
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for k in range(int(d[-1] // (dash + gap)) + 1):
            a0, b0 = k * (dash + gap), min(d[-1], k * (dash + gap) + dash)
            if b0 - a0 < 2:
                continue
            ts = np.linspace(a0, b0, 3)
            out.append(('s', np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1), w, a,
                        it[-1] if L is None else L))
    return out


class c5_Surge:
    """fx.surge_items along a path, cached by quantised time (12 updates a second: the billows are slow)"""

    def __init__(self, path, kfun, q=12.0, **kw):
        self.path, self.kfun, self.q, self.kw = np.asarray(path, float), kfun, q, kw
        self._c = {}

    def items(self, u):
        uq = round(u * self.q) / self.q
        k = round(float(self.kfun(uq)), 3)
        if k <= 0.001:
            return []
        key = (uq, k)
        if key not in self._c:
            if len(self._c) > 300:
                self._c.clear()
            self._c[key] = fx.surge_items(uq, self.path, k, **self.kw)
        return self._c[key]


def _haze(u, k, y_top, col=(150, 142, 128), a=0.6, L=80, x0=-80, x1=2000, y_bot=1120):
    """a ground haze (ash, or the yellow-grey fumes) rising to y_top as k goes 0..1: a soft wavy-topped wash"""
    if k <= 0.003:
        return []
    xs = np.linspace(x0, x1, 30)
    yt = y_bot - (y_bot - y_top) * k + 22 * np.sin(xs / 140 + u * 0.8)
    P = np.vstack([np.stack([xs, yt], 1), [(x1, y_bot), (x0, y_bot)]])
    P2 = np.vstack([np.stack([xs, yt + 90], 1), [(x1, y_bot), (x0, y_bot)]])
    return [('w', P, col, a * min(1.0, k * 1.6), L), ('w', P2, col, 0.5 * a * min(1.0, k * 1.6), L + 0.01)]


# =================================================================== p61: what a surge is
def d6101_three(TM):
    def draw(S):
        t_lava = S.t(TM.w(61, 'not lava'))
        t_ash = S.t(TM.w(61, 'not falling'))
        cards.diagram_three(S.sk, t0=-0.5, dur=max(2.5, t_ash + 1.0), struck=(0, 1))
        # all three panels stay on screen (the card band never crosses the frame); a slow drift toward SURGE
        S.cam = cards.safe_cam(c5_keys([(0.0, (1.0, 940, 545)), (t_ash + 0.3, (1.03, 980, 545)), (S.dur, (1.06, 1010, 545))]),
                               [cards.BAND_BOX], area=cards.FRAME_IN)
    return draw


def d6102_front(TM):
    """the third panel large: a live grey front rolls along the ground, the air above it empty"""
    def draw(S):
        sk = S.sk
        cards.lw_frame(sk, cards.CARD_RECT, -0.6, 0.5)
        gy = 760
        sk.at(-0.4)
        sk.add(seg((180, gy), (1740, gy)), w=2.4, dur=0.3)
        for k in range(9):            # a few still lines of air above, untouched
            y = 300 + k * 26
            sk.add(seg((240 + 40 * (k % 3), y), (520 + 40 * (k % 3), y)), w=1.0, a=0.25, dur=0.1)
        t_cloud = S.t(TM.w(61, 'a cloud'))
        t_heavy = S.t(TM.w(61, 'too heavy'))
        sk.at(t_heavy)
        cards._text(sk, 'hot gas and ash, too heavy to rise', 960, 900, size=56, font='serif_i', dur=0.8)
        cards.accent_rule(sk, 960, 950, w=110, t0=t_heavy + 0.8)
        path = np.array([(250, gy), (1720, gy)])
        sg = c5_Surge(path, lambda u: 0.1 + 0.85 * ss(u / max(2.0, S.dur)), h=260, seed=11, L=40, dark=0.55,
                      body_h=0.7)
        S.cam = c5_keys([(0.0, (1.0, 960, 540)), (t_cloud, (1.05, 900, 560)), (S.dur, (1.22, 1100, 600))])
        S.dyn = sg.items
    return draw


def d6103_slope(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'slope', pre=True, tod='night', seed=27)
        g = np.asarray(A['gully'], float)
        t_ground = S.t(TM.w(61, 'along the ground'))
        sg = c5_Surge(g, lambda u: 0.05 + 0.8 * ss(u / max(2.5, S.dur - 0.3)), h=140, seed=5, L=40, dark=0.55,
                      persp=0.7, spread=0.45)
        seal = c5_seal('ground', t_ground)
        strip = c5_strip(25.0, night=True)
        # track downhill with it
        S.cam = c5_keys([(0.0, (1.15, 760, 520)), (S.dur * 0.6, (1.08, 820, 600)), (S.dur, (1.02, 880, 600))])
        hud = hudd(S.cam, strip, seal)
        S.dyn = lambda u: sg.items(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p62: faster than a horse; no door keeps it out
def d6201_bars(TM):
    def draw(S):
        an = cards.speed_bars(S.sk, t0=-0.6, dur=1.0)
        bars = an['dyn']['bars']
        t_h = S.t(TM.w(62, 'faster than'))
        S.cam = c5_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.08, 1060, 560))])
        S.dyn = lambda u: bars(max(0.0, (u - t_h + 0.4)) * 0.9)
    return draw


def d6202_house(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'section', pre=True, tod='lamp', ash=0.0, seed=61)
        gy = A['gy']
        dx, _ = A['door']
        bl = A['blocks']
        ox, oy = A['opening']
        lx, ly = A['lamp']
        t_door = S.t(TM.w(62, 'A door'))
        t_roof = S.t(TM.w(62, 'neither will'))
        t0 = t_door - 0.3
        dep = gy                              # the floor (the pumice in the rooms is left out so the rooms read)
        heights = {'front': 470, 'atrium': 370, 'back': 380}

        def grey(u):
            k = ss((u - t0) / max(1.5, S.dur - t0 - 0.6))
            if k <= 0:
                return []
            out = []
            # under the door: a low tongue running in along the pumice
            kd = ss((u - t0) / 0.9)
            xa, xf = bl['front']
            tip = xa + 20 + (xf - xa) * kd
            out.append(('w', np.array([(xa - 120, dep - 70), (tip, dep - 40 - 10 * math.sin(u * 3)), (tip + 30, dep),
                                       (xa - 120, dep)]), SURGE, 0.8, 70))
            # down the roof opening: a falling plume into the atrium
            kr = ss((u - t0 - 0.2) / 1.0)
            yb = oy + (dep - oy) * kr
            xs = np.linspace(ox - 80, ox + 80, 10)
            out.append(('w', np.vstack([[(ox - 70, oy - 40), (ox + 70, oy - 40)], np.stack([xs[::-1], yb + 14 * np.sin(xs[::-1] / 20 + u * 3)], 1)]),
                        SURGE, 0.75, 70))
            # then every room fills to the ceiling
            for name, (u0, u1) in bl.items():
                hh = heights[name]
                yy = dep - (dep - (gy - hh)) * k
                xs = np.linspace(u0 + 14, u1 - 14, 12)
                top = np.stack([xs, yy + 8 * np.sin(xs / 40 + u * 2)], 1)
                out.append(('w', np.vstack([top, [(u1 - 14, dep), (u0 + 14, dep)]]), SURGE, 0.8 * min(1.0, k * 2), 70.1))
            return out

        def lamp(u):
            k = 1.0 - ss((u - t_door - 0.4) / 0.6)
            return fx.lamp_items(u, lx, ly, r=160, k=k, flame=k > 0.05, L=60) if k > 0.01 else []
        strip = c5_strip(25.2, night=True)
        S.cam = c5_keys([(0.0, (1.0, 960, 560)), (t_door, (1.06, 930, 590)), (S.dur, (1.12, 960, 610))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: lamp(u) + grey(u) + hud(u)
        S.night = lambda u: 0.62 + 0.2 * ss((u - t_door) / 1.2)
    return draw


# =================================================================== p63: the first surge runs west
def d6301_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.2, dur=1.5, night=True, seed=3)
        pts = m['pts']
        t_w = S.t(TM.w(63, 'runs west'))
        t_h = S.t(TM.w(63, 'to Herculaneum'))
        ring = cards.map_ring(sk, m, 'herculaneum', t0=t_h + 0.3, r=30)
        hx, hy = pts['herculaneum']
        vx, vy = pts['vesuvius']
        cap = c5_cap('HERCULANEUM, about 1 am', t_h + 0.2, x=120, y=985)
        S.cam = c3_inside(c5_keys([(0.0, (1.15, vx - 60, vy + 40)), (t_w, (1.25, (vx + hx) / 2, (vy + hy) / 2 + 30)),
                                   (S.dur, (1.5, hx + 20, hy + 20))]), c5_panel(m))
        hud = hudd(S.cam, cap)
        S.dyn = lambda u: (cards.map_tongue(m, k=ss((u - t_w + 0.3) / 2.2), to='herculaneum', width=46)
                           + ring['pulse'](u, t_h + 0.4) + hud(u))
    return draw


def _shed_people(A, seed=3, on_sand=True):
    """small figures in the arches (and a few on the sand) with lamps: [(Fig, x, y, s, f, pose)], lamp points"""
    rng = np.random.default_rng(seed)
    by = A['beach_y']
    whos = ['townsman', 'townswoman', 'old', 'child', 'servant', 'townswoman']
    out, lamps = [], []
    for j, (x0, y0, x1, y1) in enumerate(A['arches']):
        for i in range(3 if j % 2 == 0 else 2):
            x = x0 + 30 + (x1 - x0 - 60) * (i + 0.5) / 3 + rng.uniform(-6, 6)
            w = whos[(j * 3 + i) % len(whos)]
            out.append((ch0_Fig(w, 'side', s=0.34 if w != 'child' else 0.33, f=1, mode='sil', L=50 + 0.2 * i, nph=6), x,
                        by - 4, 'stand'))
        if j % 2 == 1:
            lamps.append(((x0 + x1) / 2 + 10, by - 78))
    if on_sand:
        for k, x in enumerate(np.linspace(260, 1680, 7)):
            w = whos[k % len(whos)]
            y = by + 46 + rng.uniform(-8, 22)
            out.append((ch0_Fig(w, 'side', s=0.4, f=1 if k % 3 else -1, mode='sil', L=56 + 0.2 * k, nph=6,
                                held='lamp' if k % 3 == 0 else None), x, y, 'stand'))
            if k % 3 == 0:
                lamps.append((x + 22, y - 100))
    return out, lamps


def d6302_sheds(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_herculaneum(sk, 'sheds', pre=True, tod='night', seed=101)
        people, lamps = _shed_people(A, 3, on_sand=True)
        t_300 = S.t(TM.w(63, 'more than three'))
        t_sheds = S.t(TM.w(63, 'arched boat'))

        def dyn(u):
            out = []
            for i, (F, x, y, pose) in enumerate(people):
                out += F.items(x, y, pose=pose)
            for i, (x, y) in enumerate(lamps):
                out += fx.lamp_items(u, x, y, r=70, k=0.9, seed=i, L=58)
            return out
        seal = c5_seal('ground', t_300 + 0.2)
        cap = c5_cap('more than 300 found here', t_300 + 0.3, x=120, y=985)
        strip = c5_strip(25.3, night=True)
        S.cam = c5_keys([(0.0, (1.35, 620, 680)), (t_sheds, (1.3, 1000, 640)), (S.dur, (1.25, 1300, 640))])
        hud = hudd(S.cam, strip, seal, cap)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = A['night']
    return draw


def d6303_sea(TM):
    """from the arches (left) out across the sand to the empty water: one wide drawing, the sheds at left, the sea and
    the upturned boat at right"""
    def draw(S):
        sk = S.sk
        A = sets.set_herculaneum(sk, 'sheds', pre=True, tod='night', seed=101, x0=-1500, width=1920)
        B = sets.set_herculaneum(sk, 'sea', pre=True, tod='night', seed=103, x0=420, width=1920)
        people, lamps = _shed_people(A, 3, on_sand=False)

        def dyn(u):
            out = []
            for (F, x, y, pose) in people:
                out += F.items(x, y, pose=pose)
            for i, (x, y) in enumerate(lamps):
                out += fx.lamp_items(u, x, y, r=70, k=0.85, seed=i, L=58)
            return out
        t_boats = S.t(TM.w(63, 'for boats'))
        cap = c5_note('no ships came', t_boats + 0.5, 1180, 720, size=50)
        strip = c5_strip(25.4, night=True)
        S.cam = c5_keys([(0.0, (1.0, -560, 560)), (t_boats - 0.6, (1.0, 0, 560)), (t_boats + 0.6, (1.0, 1180, 560)), (S.dur, (1.0, 1400, 560))], clamp=False)
        hud = hudd(S.cam, strip, cap)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = B['night']
    return draw


# =================================================================== p64: buried; the argument over how
def d6401_blinds(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_herculaneum(sk, 'sheds', pre=True, tod='night', seed=101)
        people, lamps = _shed_people(A, 3, on_sand=False)
        arches = A['arches']
        T = max(3.0, S.dur - 0.8)
        # the front comes over the town from behind: a dark band down the skyline, then the arches close in turn
        top = c5_Surge(np.array([(-300, 330), (2300, 330)]), lambda u: ss(u / (T * 0.55)), h=420, seed=8, L=45, dark=0.7,
                       body_h=0.8)

        def dyn(u):
            out = top.items(u)
            for (F, x, y, pose) in people:
                out += F.items(x, y, pose=pose)
            dim = 1.0 - ss((u - T * 0.3) / (T * 0.4))
            for i, (x, y) in enumerate(lamps):
                if dim > 0.02:
                    out += fx.lamp_items(u, x, y, r=70, k=0.85 * dim, seed=i, L=58)
            for j, box in enumerate(arches):
                k = ss((u - T * 0.3 - 0.18 * j) / (T * 0.45))
                if k > 0:
                    out += fx.surge_blind(u, box, k, L=62)
            out += _haze(u, ss((u - T * 0.45) / (T * 0.5)), A['beach_y'] - 120, col=(140, 132, 122), a=0.55, L=64)
            return out
        strip = c5_strip(25.5, night=True)
        S.cam = (1.0, 960, 560)
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = A['night']
    return draw


def d6402_section(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_herculaneum(sk, 'section', pre=True, tod='modern', seed=105, buried=1.0)
        (bx, y_old), (_, y_new) = A['bracket']
        t_20 = S.t(TM.w(64, 'twenty metres'))
        bx = bx + 20

        def bracket(u):
            k = ss((u - 0.3) / max(1.0, t_20 - 0.3))
            if k <= 0:
                return []
            yt = y_old - (y_old - y_new) * k
            out = [('s', np.array([(bx, y_old), (bx, yt)]), 3.0, 0.95, 90),
                   ('s', np.array([(bx - 18, y_old), (bx + 18, y_old)]), 3.0, 0.95, 90),
                   ('s', np.array([(bx - 18, yt), (bx + 18, yt)]), 3.0, 0.95, 90)]
            for j in range(1, 21):
                yy = y_old - j * 30
                if yy >= yt:
                    out.append(('s', np.array([(bx, yy), (bx + (14 if j % 5 == 0 else 8), yy)]), 1.6, 0.8, 90))
            return out
        note = c5_note('up to about 20 m', t_20, 480, 300, size=52)
        S.cam = c5_keys([(0.0, (1.25, 760, 800)), (t_20, (1.12, 860, 560)), (S.dur, (1.0, 960, 520))])
        hud = hudd(S.cam, note)
        S.dyn = lambda u: bracket(u) + hud(u)
        S.night = 0.0
    return draw


def d6403_journals(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'journals', t0=-1.0, pre=False, dur=1.2, ink_from=0.6, seed=137)
        lx, ly = A['left']
        rx, ry = A['right']
        t_inst = S.t(TM.w(64, 'in an instant'))
        t_study = S.t(TM.w(64, 'a study of'))
        t_slow = S.t(TM.w(64, 'a slower death'))
        t_over = S.t(TM.w(64, 'and that argument'))
        n1 = c5_note('earlier view: extreme heat, an instant', t_inst - 0.2, 560, 960, size=46)
        n2 = c5_note('Martyn et al., Antiquity (2020): cooler, slower', t_slow - 0.4, 1390, 960, size=46)
        gx, gy = A['gap']

        def qring(u):
            k = ss((u - t_over) / 0.6)
            if k <= 0:
                return []
            r = 70
            P = ell(gx, gy - 60, r, r * 0.85, 200, 12)
            n = max(2, int(len(P) * k))
            out = [('f', ellpoly(gx, gy - 60, r, r * 0.85, 30), 1.0, 95), ('w', ellpoly(gx, gy - 60, r, r * 0.85, 30),
                                                                         (246, 240, 226), 0.9, 95.1),
                   ('s', P[:n], 2.4, 0.95, 95.2)]
            if k > 0.6:
                out.append(('t', dict(txt='?', x=gx, y=gy - 60, size=92, font='serif', anchor='mm', red=False, track=0),
                            1.0, 1.0, 95.3))
                out.append(('t', dict(txt='still argued', x=gx, y=gy + 70, size=46, font='serif_i', anchor='mm',
                                      red=False, track=0), 1.0, min(1.0, (k - 0.6) / 0.4), 95.3))
            return out
        S.cam = c5_keys([(0.0, (1.45, lx, ly - 80)), (t_study, (1.4, lx + 80, ly - 80)),
                         (t_slow, (1.35, rx, ry - 80)), (t_over, (1.2, gx, gy - 40)), (S.dur, (1.15, gx, gy - 30))])
        hud = hudd(S.cam, n1, n2)

        def notes(u):
            out = hud(u)
            return out
        S.dyn = lambda u: qring(u) + notes(u)
        S.night = 0.0
    return draw


# =================================================================== p65: the first surge dies at the wall
def d6501_plan(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, dots=300, tod='dawn', seed=111)
        sg = A['dyn']['surge']
        t_dies = S.t(TM.w(65, 'dies against'))
        gN = A['P'](0.5, 0.0)
        c1 = c5_cap('about 6:30 am, first grey light', 0.3, x=120, y=985)
        n2 = c5_note('stops at the walls', t_dies + 0.3, 960, 120, size=50)
        S.cam = c5_keys([(0.0, (1.3, gN[0], gN[1] + 40)), (t_dies, (1.4, gN[0], gN[1] + 90)), (S.dur, (1.35, gN[0] + 40, gN[1] + 100))])
        hud = hudd(S.cam, c1, n2)
        S.dyn = lambda u: sg(u, ss(u / max(1.5, t_dies + 0.5)), heavy=False) + hud(u)
        S.night = A['night']
    return draw


def d6502_gate(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'gate', pre=True, tod='dawn', ash=2.3, seed=71)
        ax, ay = A['arch']
        gr = _ground(A, ay)
        t_saw = S.t(TM.w(65, 'Anyone who'))
        t_mean = S.t(TM.w(65, 'what it meant'))
        figs = [(ch0_Fig('townsman', 'side', s=0.5, f=1, mode='sil', L=60, nph=8), ax - 520, 0.0),
                (ch0_Fig('townswoman', 'side', s=0.48, f=1, mode='sil', L=60.5, nph=8, held='bundle'), ax - 400, 0.5),
                (ch0_Fig('child', 'side', s=0.48, f=1, mode='sil', L=61, nph=8), ax - 340, 0.8),
                (ch0_Fig('old', 'side', s=0.5, f=-1, mode='sil', L=61.5, nph=8), ax + 420, 0.3)]

        def people(u):
            out = []
            for i, (F, x, d) in enumerate(figs):
                turned = u > t_saw - 0.2 + d * 0.6
                out += F.items(x, gr(x) + 6, pose='look_up' if turned else 'stand', f=(1 if turned else -1) if i < 3 else -1)
            return out

        def bank(u):
            k = ss((u + 1.0) / max(2.0, S.dur))
            xs = np.linspace(-100, 2020, 30)
            yt = 560 - 300 * k + 30 * np.sin(xs / 90 + u * 0.7)
            P = np.vstack([np.stack([xs, yt], 1), [(2020, 900), (-100, 900)]])
            return [('w', P, (120, 112, 104), 0.7, 0.6), ('w', P + (0, 60), (100, 92, 86), 0.4, 0.61)]
        strip = c5_strip(30.6, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.05, ax, 560)), (t_mean, (1.18, ax - 150, 520)), (S.dur, (1.22, ax - 180, 500))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: bank(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p66: the next one does not stop
def d6601_over(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, dots=300, tod='dawn', seed=111)
        sg = A['dyn']['surge']
        t_over = S.t(TM.w(66, 'comes over'))
        bx0, by0, bx1, by1 = A['box']
        c1 = c5_cap('about 7:30 am', 0.3, x=120, y=985)
        T1 = max(t_over + 2.5, S.dur - 0.4)
        kf = lambda u: 0.08 * ss(u / max(0.5, t_over)) + 0.92 * ss((u - t_over) / max(1.0, T1 - t_over))
        cy = lambda u: by0 - 60 + (by1 - by0 + 120) * kf(u)
        S.cam = lambda u: (1.15 - 0.1 * kf(u), 960, min(700, max(400, cy(u) - 60)))
        hud = hudd(S.cam, c1)
        S.dyn = lambda u: sg(u, kf(u), heavy=True) + hud(u)
        S.night = A['night']
    return draw


def d6603_street(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', pre=True, tod='dawn', ash=2.4, seed=31)
        gr = _ground(A, A['gy'])
        T = max(2.0, S.dur - 0.6)
        path = np.array([(2300, gr(1900)), (960, gr(960)), (-400, gr(0))])
        sg = c5_Surge(path, lambda u: ss(u / T), h=520, seed=9, L=60, dark=0.65, body_h=0.85)

        def fill(u):
            k = ss((u - T * 0.7) / (T * 0.4))
            if k <= 0:
                return []
            return [('w', np.array([(-50, -50), (1970, -50), (1970, 1130), (-50, 1130)]), (126, 116, 106), 0.85 * k, 70)]
        strip = c5_strip(31.5, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.15, 1100, 600)), (S.dur, (1.05, 900, 560))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: sg.items(u) + fill(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p67: where they were found
def d6701_count(TM):
    def draw(S):
        cards.count_card(S.sk, t0=-0.4, dur=max(2.2, S.t(TM.w(67, 'in these layers')) + 0.6), pale=4, dark=6,
                         caption='about 6 in 10 of those found: in the surge layers')
        S.cam = c5_keys([(0.0, (1.12, 640, 520)), (S.dur, (1.12, 1280, 520))])
    return draw


def d6702_layers(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'layers', pre=True, tod='modern', seed=63)
        gy, ppm = A['gy'], A['ppm']           # (A['layers'] is the drawing's layer range after R.finish)
        lay = [(n_, gy - m0 * ppm, gy - m1 * ppm) for n_, m0, m1 in
               (('white pumice', 0.0, 1.4), ('grey pumice', 1.4, 2.6), ('surge layers', 2.6, 3.5))]
        found = A.get('found', [])
        t_st = S.t(TM.w(67, 'in the streets'))
        n1 = c5_note('above the pumice: they had lived through the night', t_st, 960, 980, size=46)
        lab_items = []
        for j, (n_, y0, y1) in enumerate(lay):
            lab_items.append((n_, 160, (y0 + y1) / 2, 0.3 + 0.35 * j))

        def marks(u):
            out = []
            for j, (x, y) in enumerate(found):
                k = ss((u - 0.6 - 0.25 * j) / 0.3)
                if k <= 0:
                    continue
                r = 16 * k
                out += [('s', np.array([(x - r, y - r), (x + r, y + r)]), 3.0, 0.95, 90),
                        ('s', np.array([(x - r, y + r), (x + r, y - r)]), 3.0, 0.95, 90)]
            return out
        def labels(u):
            out = []
            for (n_, x, y, t0) in lab_items:
                k = ss((u - t0) / 0.4)
                if k > 0:
                    w = cards.tw(n_, 44, 'serif_i')
                    P = cards._rect(x - 14, y - 34, x + w + 14, y + 30)
                    out += [('f', P, 1.0, 92), ('w', P, (236, 226, 204), 0.7 * k, 92.1),
                            ('t', dict(txt=n_, x=x, y=y, size=44, font='serif_i', anchor='lm', red=False, track=0), 1.0, k, 92.2)]
            return out
        ys = [y for (_, y0, y1) in lay for y in (y0, y1)]
        ylo, yhi = (max(ys), min(ys)) if ys else (900, 400)
        S.cam = c5_keys([(0.0, (1.25, 960, ylo - 120)), (S.dur, (1.1, 960, yhi + 160))])
        hud = hudd(S.cam, n1)
        S.dyn = lambda u: marks(u) + labels(u) + hud(u)
        S.night = 0.0
    return draw


def d6703_dinner(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'dining', pre=True, tod='noon', pale=True, seed=95)
        couches = A['couches']
        t_frozen = S.t(TM.w(67, 'frozen'))
        sk.on(60)
        for j, (x, y) in enumerate(couches[:3]):
            sk.at(0.2 + 0.3 * j)
            F = cast.figure('townsman' if j % 2 else 'toga', 'recline', view='side', held='cup' if j == 1 else None)
            cast.put(sk, F, x - 20, y - 30, s=0.55, f=1 if j % 2 == 0 else -1, mode='line', a=0.45, layer=60 + j)
        sk.on(90)
        sk.at(t_frozen)
        sk.add(np.array([(260, 860), (1660, 300)]), w=5.0, a=0.95, wob=0.8, dur=0.35)
        n1 = c5_note('not frozen at dinner', t_frozen + 0.3, 960, 980, size=52)
        S.cam = c5_keys([(0.0, (1.05, 960, 560)), (S.dur, (1.0, 960, 540))])
        hud = hudd(S.cam, n1)
        S.dyn = hud
        S.night = 0.0
    return draw


# =================================================================== p68: on their feet and moving
def _keys_items(x, y, s=1.0, L=80):
    out = [('s', ell(x, y, 16 * s, 16 * s, 0, 4), 2.6, 0.95, L)]
    for j, a0 in enumerate((0.7, 1.6)):
        bx, by = x + math.cos(a0) * 16 * s, y + math.sin(a0) * 16 * s
        ex, ey = bx + math.cos(a0) * 44 * s, by + math.sin(a0) * 44 * s
        out.append(('s', np.array([(bx, by), (ex, ey)]), 3.2 * s ** 0.5, 0.95, L))
        nx, ny = -math.sin(a0), math.cos(a0)
        out.append(('s', np.array([(ex, ey), (ex + nx * 10 * s, ey + ny * 10 * s), (ex + nx * 10 * s - math.cos(a0) * 10 * s,
                                                                                   ey + ny * 10 * s - math.sin(a0) * 10 * s)]), 2.6, 0.95, L))
    return [('w', ellpoly(x, y, 16 * s, 16 * s, 16), IRON, 0.0, L)] + out


def _purse_items(x, y, s=1.0, L=80):
    P = smooth((x - 26 * s, y), (x - 30 * s, y - 26 * s), (x - 12 * s, y - 40 * s), (x, y - 44 * s), (x + 12 * s, y - 40 * s),
               (x + 30 * s, y - 26 * s), (x + 26 * s, y), (x - 26 * s, y))
    out = [('f', P, 1.0, L), ('w', P, (150, 116, 84), 0.75, L), ('s', P, 2.4, 0.95, L + 0.1),
           ('s', np.array([(x - 12 * s, y - 40 * s), (x + 12 * s, y - 40 * s)]), 2.0, 0.9, L + 0.1)]
    for j in range(4):
        cx, cy = x + 44 * s + j * 22 * s, y - 6 * s - (j % 2) * 6 * s
        C = ellpoly(cx, cy, 11 * s, 6 * s, 14)
        out += [('f', C, 1.0, L + 0.2), ('w', C, BRONZE, 0.8, L + 0.2), ('s', np.vstack([C, C[:1]]), 1.6, 0.9, L + 0.3)]
    return out


def _lamp_items(x, y, s=1.0, L=80):
    P = smooth((x - 34 * s, y), (x - 30 * s, y - 18 * s), (x + 10 * s, y - 22 * s), (x + 44 * s, y - 12 * s), (x + 30 * s, y),
               (x - 34 * s, y))
    return [('f', P, 1.0, L), ('w', P, TERRA, 0.7, L), ('s', P, 2.4, 0.95, L + 0.1),
            ('s', ell(x - 6 * s, y - 18 * s, 8 * s, 3 * s, 0, 8), 1.6, 0.8, L + 0.1)]


def d6801_road(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'tombs', pre=True, tod='dawn', ash=2.4, seed=73, width=2800, x0=-440)
        ry = A['road_y']
        gr = _ground(A, ry + 40)
        sk.on(70)
        sk.at(-30)
        xs = (380, 820, 1460)
        cast.hand_in_hand(sk, xs[0], gr(xs[0]) + 4, s=0.62, f=1, mode='line', who=('townsman', 'child'), view='side',
                          gap=120, layer=70, phase=0.2)
        cast.put(sk, cast.figure('townswoman', 'walk', phase=0.6, held='bundle'), xs[1], gr(xs[1]) + 6, s=0.62, f=1,
                 mode='line', layer=72)
        cast.put(sk, cast.figure('old', 'walk', phase=0.1), xs[2], gr(xs[2]) + 2, s=0.6, f=1, mode='line', layer=73)
        cast.put(sk, cast.figure('townsman', 'walk', phase=0.45), xs[2] + 330, gr(xs[2] + 330) + 4, s=0.6, f=1, mode='line',
                 layer=74)
        strip = c5_strip(31.6, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.2, 300, 620)), (S.dur, (1.2, 1500, 620))], clamp=False)
        hud = hudd(S.cam, strip)
        S.dyn = hud
        S.night = A['night']
    return draw


def d6802_objects(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'tombs', pre=True, tod='dawn', ash=2.4, seed=73, width=2800, x0=-440)
        ry = A['road_y']
        gr = _ground(A, ry + 40)
        x0 = 820
        sk.on(70)
        sk.at(-30)
        cast.put(sk, cast.figure('townswoman', 'walk', phase=0.6, held='bundle'), x0, gr(x0) + 6, s=0.62, f=1, mode='line',
                 layer=72)
        cast.hand_in_hand(sk, x0 + 330, gr(x0 + 330) + 4, s=0.62, f=1, mode='line', who=('townsman', 'child'),
                          view='side', gap=120, layer=74, phase=0.2)
        t_keys = S.t(TM.w(68, 'keys'))
        t_coins = S.t(TM.w(68, 'coins'))
        t_child = S.t(TM.w(68, 'children'))
        y = gr(x0) + 4

        def objs(u):
            out = []
            if u > t_keys - 0.2:
                out += ch0_alpha(_keys_items(x0 + 120, y - 14, 1.2), _rise(u, t_keys - 0.2, 0.4))
            if u > t_coins - 0.2:
                out += ch0_alpha(_purse_items(x0 - 140, y - 4, 1.2), _rise(u, t_coins - 0.2, 0.4))
            if u > t_coins + 0.4:
                out += ch0_alpha(_lamp_items(x0 + 230, y - 4, 1.2), _rise(u, t_coins + 0.4, 0.4))
            return out
        seal = c5_seal('ground', t_keys)
        n1 = c5_note('found with them', t_coins + 0.6, 560, 300, size=50)
        S.cam = c5_keys([(0.0, (1.7, x0 + 40, y - 120)), (t_child, (1.55, x0 + 180, y - 140)), (S.dur, (1.45, x0 + 230, y - 150))],
                        clamp=False)
        hud = hudd(S.cam, seal, n1)
        S.dyn = lambda u: objs(u) + hud(u)
        S.night = A['night']
    return draw


def d6803_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.2, dur=1.5, seed=3)
        pts = m['pts']
        px, py = pts['pompeii']
        sx, sy = pts['stabiae']
        t_eight = S.t(TM.w(68, 'about eight'))
        t_fur = S.t(TM.w(68, 'much further'))
        from shapely.geometry import Polygon as _Poly
        px0, py0, px1, py1 = m['panel']
        panel = _Poly([(px0 + 3, py0 + 3), (px1 - 3, py0 + 3), (px1 - 3, py1 - 3), (px0 + 3, py1 - 3)])

        def clip(its):
            out = []
            for it in its:
                if it[0] not in ('w',):
                    out.append(it)
                    continue
                g = _Poly(it[1]).buffer(0).intersection(panel)
                for q in (list(g.geoms) if hasattr(g, 'geoms') else [g]):
                    if hasattr(q, 'exterior') and q.area > 4:
                        out.append((it[0], np.asarray(q.exterior.coords)) + tuple(it[2:]))
            return out

        def tongues(u):
            out = cards.map_tongue(m, k=1.0, to='herculaneum', width=46, L=60)
            k = ss((u - t_eight + 0.5) / 3.0)
            out += c3_clip_panel(cards.map_fan(m, k=0.15 + 0.85 * k, bearing=165, spread=70, length=560, L=61, dark=0.4), m['panel'])
            return clip(out)
        c1 = c5_cap('about 8 am: the largest', t_eight, x=120, y=985)
        S.cam = c3_inside(c5_keys([(0.0, (1.5, px, py - 40)), (t_fur, (1.25, px - 20, py + 40)),
                                        (S.dur, (1.1, px - 60, py + 60))]), c5_panel(m))
        hud = hudd(S.cam, c1)
        S.dyn = lambda u: tongues(u) + hud(u)
    return draw


# =================================================================== p69: a count, not a death toll
def d6901_tally(TM):
    def draw(S):
        t_n = S.t(TM.w(69, 'About eleven'))
        cards.count_card(S.sk, t0=max(0.0, t_n - 0.6), dur=max(2.0, S.dur - t_n - 0.2), tally=23,
                         caption='about 1,150 found')
        S.cam = c5_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.08, 900, 520))])
    return draw


def d6902_dug(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', t0=-0.8, pre=False, dur=1.4, excavated=True, tod='modern', seed=111)
        t_two = S.t(TM.w(69, 'two thirds'))
        n1 = c5_note('two thirds excavated', t_two + 0.3, 960, 980, size=50)
        S.cam = c5_keys([(0.0, (1.0, 960, 530)), (S.dur, (1.12, 860, 520))])
        S.dyn = hudd(S.cam, n1)
    return draw


def d6903_roads(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, excavated=True, tod='modern', seed=111, x0=0)
        gates = A['gates']
        bx0, by0, bx1, by1 = A['box']
        cxp, cyp = (bx0 + bx1) / 2, (by0 + by1) / 2
        t_more = S.t(TM.w(69, 'certainly more'))
        t_count = S.t(TM.w(69, 'what we have'))
        sk.on(60)
        ends = []
        for j, (nm, (gx, gy)) in enumerate(sorted(gates.items())):
            d = np.array([gx - cxp, gy - cyp])
            d = d / (np.hypot(*d) + 1e-9)
            e = np.array([gx, gy]) + d * 900
            P = smooth((gx, gy), (gx + d[0] * 300 + 40 * math.sin(j), gy + d[1] * 300), tuple(e))
            sk.at(0.3 + 0.2 * j)
            sk.add(P, w=2.4, a=0.85, dur=1.2)
            ends.append((nm, (gx, gy), d))
        # the road the camera follows: the one leaving furthest to the right
        nm, (gx, gy), d = max(ends, key=lambda e: e[1][0])

        def marks(u):
            out = []
            k = ss((u - t_more) / 1.6)
            for j in range(5):
                f = 0.25 + 0.15 * j
                if k * 1.2 < f:
                    continue
                x, y = gx + d[0] * 900 * f, gy + d[1] * 900 * f
                out.append(('s', ell(x, y, 6, 6, 0, 8), 1.6, 0.85, 62))
            return out
        n1 = c5_note('a count, not a death toll', t_count + 0.2, 960, 980, size=52)
        S.cam = c5_keys([(0.0, (1.0, 960, 540)), (t_more, (1.15, gx, gy)), (t_count, (1.25, gx + d[0] * 420, gy + d[1] * 420)),
                         (S.dur, (1.25, gx + d[0] * 520, gy + d[1] * 520))], clamp=False)
        hud = hudd(S.cam, n1)
        S.dyn = lambda u: marks(u) + hud(u)
    return draw


# =================================================================== p70: most people got out
def d7001_dots(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', pre=True, tod='modern', seed=111)
        dots = A['dyn']['dots']
        t_out = S.t(TM.w(70, 'most people'))
        n1 = c5_note('well over 10,000', 0.4, 520, 980, size=50)
        n2 = c5_note('about 1,150 found', t_out + 1.6, 1400, 980, size=50)

        def dd(u):
            if u < t_out - 0.3:
                return dots(u, mode='solid', n=300)
            return dots((u - t_out + 0.3) * 1.6, mode='left', k=0.12, n=300, seed2=4)
        S.cam = c5_keys([(0.0, (1.05, 960, 540)), (S.dur, (0.98, 960, 540))], clamp=False)
        hud = hudd(S.cam, n1, n2)
        S.dyn = lambda u: dd(u) + hud(u)
    return draw


def d7002_stones(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'inscriptions', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=139)
        lx, ly = A['left']
        rx, ry = A['right']
        t_tr = S.t(TM.w(70, 'has traced'))
        sk.on(80)
        sk.at(t_tr)
        cards._dotted(sk, np.array([(lx + 300, ly + 130), (rx - 300, ry + 130)]), red=False, dash=12, gap=9, w=3.0, dur=0.8)
        n1 = c5_note('Pompeii, before 79', 0.6, 540, 200, size=46)
        n2 = c5_note('later, elsewhere', t_tr + 0.6, 1380, 200, size=46)
        c1 = c5_cap('family names traced after 79 (after S. Tuck)', t_tr + 0.3, x=120, y=985, size=46)
        S.cam = c5_keys([(0.0, (1.25, lx, ly + 80)), (t_tr + 0.4, (1.1, 960, ly + 120)), (S.dur, (1.12, rx - 60, ry + 120))])
        S.dyn = hudd(S.cam, n1, n2, c1)
    return draw


def d7003_coast(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'campania', t0=-1.0, dur=1.6, seed=5)
        pts = m['pts']
        names = (('naples', 'Naples'), ('cumae', 'Cumae'), ('puteoli', 'Puteoli'), ('ostia', 'Ostia'))
        sk.on(70)
        for key, word in names:
            t = S.t(TM.w(70, word))
            cards.map_track(sk, m, ['pompeii', key], t0=max(0.0, t - 0.9), dur=0.8)
            cards.map_ring(sk, m, key, t0=t, r=28)
        px, py = pts['pompeii']
        ox, oy = pts['ostia']
        t_n = S.t(TM.w(70, 'Naples'))
        t_o = S.t(TM.w(70, 'Ostia'))
        S.cam = c3_inside(c5_keys([(0.0, (1.3, px - 80, py - 40)), (t_n, (1.25, px - 160, py - 80)),
                                        (t_o, (1.0, (px + ox) / 2, (py + oy) / 2)), (S.dur, (0.98, 960, 540))]), c5_panel(m))
    return draw


# =================================================================== p71: the hollows; Fiorelli's plaster
def d7101_hollow(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'hollow', t0=-0.8, pre=False, dur=1.4, ink_from=0.5, seed=151)
        H = np.asarray(A['hollow'], float)
        cx, cy = H.mean(axis=0)
        t_ash = S.t(TM.w(71, 'The ash hardened'))
        n1 = c5_note('not a body turned to stone', 0.8, 960, 960, size=50)
        n2 = c5_note('the space left in the hardened ash', t_ash + 0.6, 960, 960, size=50)
        S.cam = c5_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.35, cx, cy - 30))])
        h1, h2 = hudd(S.cam, n1), hudd(S.cam, n2)
        S.dyn = lambda u: (h1(u) if u < t_ash + 0.5 else []) + h2(u)
        S.night = 0.0
    return draw


def d7102_plaster(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'hollow', pre=True, seed=151)
        H = np.asarray(A['hollow'], float)
        hx, hy = A['hole']
        t_name = S.t(TM.w(71, 'Fiorelli'))
        t_pl = S.t(TM.w(71, 'filled with'))
        t_pour = min(t_pl - 0.4, t_name + 0.8)
        hand = ch0_static(lambda s_: (s_.on(80), cast.big_hand(s_, 0, 0, s=1.0, pose='pour', dressing='cuff19', tool='jug',
                                                               ang=0.45)))
        an = cast.big_hand(Sketch(1), 0, 0, s=1.0, pose='pour', dressing='cuff19', tool='jug', ang=0.45)
        tip = np.array(an['tip'], float)
        yb, yt = H[:, 1].max(), H[:, 1].min()

        def pour(u):
            k = ss((u - 0.2) / 0.8)
            out = ch0_shift(hand, hx - tip[0] + 40 * (1 - k), hy - 30 - tip[1] - 120 * (1 - k))
            if u > t_pour:
                ks = ss((u - t_pour) / 0.5)
                y_end = hy + (yb - hy) * ks
                out.append(('s', np.array([(hx, hy - 30), (hx - 4, y_end)]), 5.0, 0.6, 79))
                out.append(('w', np.array([(hx - 6, hy - 30), (hx + 4, hy - 30), (hx - 2, y_end), (hx - 10, y_end)]),
                            (246, 240, 226), 0.9, 79))
            return out

        def fill(u):
            k = ss((u - t_pour - 0.4) / max(1.0, S.dur - t_pour - 0.8))
            if k <= 0:
                return []
            ylev = yb - (yb - yt) * k
            Q = H.copy()
            Q[:, 1] = np.maximum(Q[:, 1], ylev)
            return [('w', Q, ink2.HIC, 0.85, 40), ('w', Q, (226, 214, 190), 0.25, 40.1)]
        c1 = c5_cap('Giuseppe Fiorelli, 1863', t_name, x=120, y=985, size=48)
        S.cam = c5_keys([(0.0, (1.2, hx + 60, hy + 220)), (t_pour, (1.15, hx + 80, hy + 280)), (S.dur, (1.25, H[:, 0].mean(), yb - 60))])
        hud = hudd(S.cam, c1)
        S.dyn = lambda u: fill(u) + pour(u) + hud(u)
        S.night = 0.0
    return draw


# =================================================================== p72: the museum; toward Stabiae
def d7201_case(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_after(sk, 'case', pre=True, seed=153)
        vx, vy = A['visitor']
        c0, c1_, c2, c3 = A['case']
        vis = ch0_Fig('visitor', 'side', s=0.95, f=-1, mode='sil', L=70)
        t_sh = S.t(TM.w(72, 'the shape'))
        n1 = c5_note('the shape of a space', t_sh + 0.3, 960, 300, size=56)
        S.cam = c5_keys([(0.0, (1.0, 1100, 640)), (S.dur, (1.3, (c0 + c2) / 2 + 40, (c1_ + c3) / 2))])
        hud = hudd(S.cam, n1)
        S.dyn = lambda u: vis.items(vx - 120, vy - 40, pose='stand') + hud(u)
        S.night = 0.0
    return draw


def d7202_south(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.2, dur=1.5, seed=3)
        pts = m['pts']
        sx, sy = pts['stabiae']
        px, py = pts['pompeii']
        t_st = S.t(TM.w(72, 'toward Stabiae'))
        ring = cards.map_ring(sk, m, 'stabiae', t0=t_st + 0.2, r=30)

        def tongue(u):
            k = 0.5 + 0.5 * ss(u / max(1.5, S.dur - 0.3))
            return cards.map_tongue(m, k=k, frm='pompeii', to='stabiae', width=110, L=61, beyond=0.1)
        c1 = c5_cap('toward STABIAE', t_st, x=120, y=985)
        S.cam = c3_inside(c5_keys([(0.0, (1.5, px, py + 30)), (S.dur, (1.6, sx, sy + 10))]), c5_panel(m))
        hud = hudd(S.cam, c1)
        S.dyn = lambda u: tongue(u) + ring['pulse'](u, t_st + 0.3) + hud(u)
    return draw


ADM = dict(x=1060, y=955, s=0.6)


def d7203_shore(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=0.9)
        waves = A['dyn']['waves']
        ad = ch0_Fig('admiral', 'back', s=ADM['s'], L=70, pillow=True)
        strip = c5_strip(32.0, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.15, 1060, 700)), (S.dur, (1.35, 1150, 640))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: waves(u) + ad.items(ADM['x'], ADM['y'], pose='stand') + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p73: the sailcloth, the cold water
def d7301_ships(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=1.0)
        waves = A['dyn']['waves']
        ships = A['ships']
        ad = ch0_Fig('admiral', 'back', s=ADM['s'], L=70, pillow=True)
        rock = lambda u: [('s', ell(x + 6 * math.sin(u * 1.6 + j), y - 34 - 8 * math.sin(u * 1.6 + j), 2, 2, 0, 4), 0.1, 0.0, 30)
                          for j, (x, y) in enumerate(ships)]
        t_wild = S.t(TM.w(73, 'too wild'))
        n1 = c5_note('the sea still too wild', t_wild, 1400, 180, size=46)
        strip = c5_strip(32.0, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.3, 900, 820)), (S.dur, (1.3, 1350, 520))])
        hud = hudd(S.cam, strip, n1)
        S.dyn = lambda u: waves(u) + rock(u) + ad.items(ADM['x'], ADM['y'], pose='stand') + hud(u)
        S.night = A['night']
    return draw


def d7302_sail(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=0.8)
        waves = A['dyn']['waves']
        sx, sy = A['sail']
        t_lies = S.t(TM.w(73, 'He lies'))
        t_sp = S.t(TM.w(73, 'spread out'))
        sv1 = ch0_Fig('servant', 'side', s=0.55, f=1, mode='sil', L=72)
        sv2 = ch0_Fig('sailor', 'side', s=0.55, f=-1, mode='sil', L=72.5)
        ad = ch0_Fig('admiral', 'side', s=0.6, f=-1, mode='sil', L=74, pillow=True)
        W2 = 170

        def sail(u):
            k = ss((u - 0.2) / max(1.0, t_sp - 0.2))
            w = 40 + W2 * 2 * k
            P = np.array([(sx - w / 2, sy + 6), (sx + w / 2, sy + 2), (sx + w / 2 - 20, sy - 22), (sx - w / 2 + 16, sy - 18)])
            return [('f', P, 1.0, 66), ('w', P, (226, 214, 186), 0.75, 66), ('s', np.vstack([P, P[:1]]), 2.0, 0.9, 66.1)]

        def people(u):
            k = ss((u - 0.2) / max(1.0, t_sp - 0.2))
            out = sv1.items(sx - 60 - W2 * k, sy + 8, pose='kneel' if k < 0.98 else 'stand')
            out += sv2.items(sx + 60 + W2 * k, sy + 8, pose='kneel' if k < 0.98 else 'stand')
            ka = ss((u - t_sp - 0.3) / 1.4)
            if ka < 0.5:
                out += ad.items(sx + 250 - 150 * ka * 2, sy + 4, pose='walk' if ka < 0.45 else 'stand', phase=u * 0.6)
            else:
                out += ad.items(sx + 40, sy + 2, pose='sit_ground')
            return out
        strip = c5_strip(32.1, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.3, sx + 80, sy - 220)), (t_lies, (1.45, sx + 40, sy - 150)), (S.dur, (1.6, sx + 20, sy - 120))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: waves(u) + sail(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


def d7303_cup(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=0.8)
        sx, sy = A['sail']
        sets.sailcloth(sk, sx, sy, w=340)
        t_tw = S.t(TM.w(73, 'twice'))
        t_cold = S.t(TM.w(73, 'cold water'))
        hand = ch0_static(lambda s_: (s_.on(80), cast.big_hand(s_, 0, 0, s=0.55, pose='hold', dressing='young', tool='cup',
                                                               ang=0.15, f=-1)))   # offered from the right, toward him
        ad = ch0_Fig('admiral', 'side', s=0.6, f=1, mode='sil', L=74, pillow=True)   # turned toward the cup

        def offer(u):
            out = []
            for j, t0 in enumerate((max(0.3, t_tw - 1.2), t_cold + 0.3)):
                k = ss((u - t0) / 0.6) * (1 - ss((u - t0 - 1.4) / 0.6))
                if k > 0.01:
                    out += ch0_shift(hand, sx + 330 - 150 * k, sy - 70 - 6 * j)
            return out
        seal = c5_seal('seen', t_tw)
        S.cam = c5_keys([(0.0, (2.1, sx + 120, sy - 70)), (S.dur, (2.2, sx + 140, sy - 66))])
        hud = hudd(S.cam, seal)
        S.dyn = lambda u: ad.items(sx + 40, sy + 2, pose='sit_ground') + offer(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p74: flames and sulphur; daylight, two days later
def d7401_fumes(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=0.8)
        waves = A['dyn']['waves']
        sx, sy = A['sail']
        sets.sailcloth(sk, sx, sy, w=340)
        t_run = S.t(TM.w(74, 'the others run'))
        ad = ch0_Fig('admiral', 'side', s=0.6, f=-1, mode='sil', L=74, pillow=True)
        others = [(ch0_Fig(w, 'side', s=0.5, f=-1, mode='sil', L=76 + 0.3 * i, nph=10), x)
                  for i, (w, x) in enumerate((('servant', sx - 300), ('sailor', sx - 420), ('townsman', sx + 320),
                                              ('servant', sx + 460)))]

        def dyn(u):
            k = ss(u / max(1.5, S.dur * 0.6))
            out = fx.beach_fire_items(u, 1300, 2000, sy + 40, k=k, L=60)
            out += _haze(u, k * 0.8, 420, col=(196, 182, 128), a=0.4, L=82)
            out += ad.items(sx + 40, sy + 2, pose='sit_ground')
            for i, (F, x) in enumerate(others):
                if u < t_run:
                    out += F.items(x, sy + 10, pose='stand')
                else:
                    d = (u - t_run) * 260 * (1 if x < sx else 0.8)
                    out += F.items(x - d, sy + 10, pose='run', phase=(u - t_run) * 1.6 + i * 0.3)
            return out
        strip = c5_strip(32.2, deposit=0.95)
        S.cam = c5_keys([(0.0, (1.2, 1500, 760)), (t_run, (1.2, 1100, 760)), (S.dur, (1.2, 900, 760))])
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: waves(u) + dyn(u) + hud(u)
        S.night = A['night']
    return draw


def d7402_rise(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.6, seed=91, surf=0.8)
        waves = A['dyn']['waves']
        sx, sy = A['sail']
        sets.sailcloth(sk, sx, sy, w=340)
        t_two = S.t(TM.w(74, 'leaning on'))
        t_col = S.t(TM.w(74, 'collapses'))
        ad = ch0_Fig('admiral', 'back', s=0.42, L=74, pillow=True)
        h1 = ch0_Fig('servant', 'back', s=0.4, L=73)
        h2 = ch0_Fig('servant', 'back', s=0.4, L=73.5)
        X = sx + 40

        def dyn(u):
            out = fx.beach_fire_items(u, 1300, 2000, sy + 40, k=1.0, L=60)
            ka = ss((u - t_col) / 1.0)
            out += h1.items(X - 52, sy + 4, pose='push' if u < t_col + 0.6 else 'stand')
            out += h2.items(X + 52, sy + 4, pose='push' if u < t_col + 0.6 else 'stand')
            if u < t_two - 0.3:
                out += ad.items(X, sy + 2, pose='seated')
            else:
                out += ad.items(X, sy + 2 + 90 * ka * 0.42, pose='stand' if ka < 0.5 else 'seated')
            out += _haze(u, 0.5 + 0.5 * ss((u - t_col) / 1.4), 380, col=(184, 172, 128), a=0.6, L=82)
            return out
        strip = c5_strip(32.3, deposit=0.95)
        S.cam = (1.1, 1000, 640)
        hud = hudd(S.cam, strip)
        S.dyn = lambda u: waves(u) + dyn(u) + hud(u)
        S.night = A['night']
    return draw


def d7403_after(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='noon', ash=0.6, seed=91, surf=0.15)
        waves = A['dyn']['waves']
        sx, sy = A['sail']
        sets.sailcloth(sk, sx, sy, w=340)
        t_found = S.t(TM.w(74, 'his body'))
        t_asl = S.t(TM.w(74, 'more asleep'))
        F = cast.figure('admiral', 'lie', view='side', pillow=False)
        outline = _dotted(cast.figure_items(F, sx + 20, sy - 8, 0.55, -1, 'line', 70), dash=8, gap=9, w=1.6, a=0.45, L=70)
        n1 = c5_note('found two days later', t_found, 960, 200, size=50)
        n2 = c5_note('\u2018more asleep than dead\u2019 (our paraphrase)', t_asl, 960, 980, size=46)
        S.cam = c5_keys([(0.0, (1.3, sx, 470)), (t_found, (1.45, sx + 20, sy - 120)), (S.dur, (1.55, sx + 20, sy - 90))])
        hud = hudd(S.cam, n1, n2)
        S.dyn = lambda u: waves(u) + ch0_alpha(outline, _rise(u, t_found - 0.4, 1.0)) + hud(u)
        S.night = 0.0
    return draw


# =================================================================== p75: the cause: we do not know
def d7501_letter(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'letter', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=141)
        lx, ly = A['letter']
        rows = A['rows']
        t_fum = S.t(TM.w(75, 'the fumes'))
        t_wp = S.t(TM.w(75, 'a windpipe'))
        mx, my = lx + 400, ly - 120
        sk.on(80)
        # underline the nephew's line, then the windpipe sketched in the margin: a tube with its rings
        sk.at(t_fum - 0.3)
        y_u = rows[2] + 14 if len(rows) > 2 else ly - 60
        sk.add(np.array([(lx - 250, y_u), (lx + 150, y_u + 2)]), w=2.4, dur=0.5)
        sk.at(t_wp)
        sk.add(smooth((mx - 18, my - 120), (mx - 20, my), (mx - 14, my + 120)), w=2.2, dur=0.5)
        sk.add(smooth((mx + 18, my - 120), (mx + 20, my), (mx + 26, my + 120)), w=2.2, dur=0.5)
        for j in range(9):
            yy = my - 100 + j * 26
            sk.add(arc(mx, yy, 20, 7, 0, 180, 8), w=1.4, a=0.8, dur=0.06)
        seal = c5_seal('seen', t_fum, note="his nephew's opinion")
        S.cam = c5_keys([(0.0, (1.4, lx - 40, ly - 60)), (t_wp, (1.45, lx + 200, ly - 100)), (S.dur, (1.5, lx + 260, ly - 110))])
        hud = hudd(S.cam, seal)
        S.dyn = hud
    return draw


def d7502_breathed(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, tod='noon', ash=0.6, seed=91, surf=0.2, pale=True)
        sx, sy = A['sail']
        t_heart = S.t(TM.w(75, 'suggest his heart'))
        sk.on(70)
        for j, (w, dx) in enumerate((('servant', -380), ('sailor', -250), ('townsman', 240), ('servant', 380), ('sailor', 520))):
            sk.at(0.2 + 0.25 * j)
            cast.put(sk, cast.figure(w, 'stand', view='side'), sx + dx, sy + 10, s=0.55, f=1 if dx < 0 else -1, mode='line',
                     a=0.55, layer=70 + j)
        n1 = c5_note('they breathed the same air, and lived', 0.6, 960, 200, size=48)
        n2 = c5_note('modern doctors: perhaps his heart', t_heart, 960, 980, size=48)
        S.cam = c5_keys([(0.0, (1.3, sx - 300, sy - 140)), (S.dur, (1.3, sx + 380, sy - 140))])
        S.dyn = hudd(S.cam, n1, n2)
        S.night = 0.0
    return draw


def d7503_blank(TM):
    def draw(S):
        sk = S.sk
        cards.lw_frame(sk, cards.CARD_RECT, -0.6, 0.5)
        cards.blank_ring(sk, 960, 500, r=150, t0=0.2, txt='not known', dur=1.0)
        S.cam = cards.card_cam(S.dur)
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph: _cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(61), 'V', night=0.0),
        Shot(TM.card_end(61), d6101_three(TM), name='6101 not lava, not ashfall: SURGE', seed=611),
        Shot(TM.sent_end(61, 1), d6102_front(TM), name='6102 hot gas and ash, too heavy to rise', seed=612),
        Shot(W_(61, 'pouring down'), d6103_slope(TM), name='6103 down the slope, along the ground', seed=613),
        Shot(TM.ps(62) - 0.3, d6201_bars(TM), name='6201 faster than a galloping horse', seed=621),
        Shot(W_(62, 'and in the dark'), d6202_house(TM), name='6202 no door, no roof keeps it out', seed=622),
        Shot(TM.ps(63) - 0.3, d6301_map(TM), name='6301 map: the first surge runs west', seed=631),
        Shot(TM.sent_end(63, 1), d6302_sheds(TM), name='6302 the boat sheds: more than 300 found', seed=632),
        Shot(W_(63, 'waiting, perhaps'), d6303_sea(TM), name='6303 boats that never came', seed=633),
        Shot(TM.ps(64) - 0.3, d6401_blinds(TM), name='6401 grey closes each arch', seed=641),
        Shot(W_(64, 'and the town was buried'), d6402_section(TM), name='6402 buried under up to 20 m', seed=642),
        Shot(TM.sent_end(64, 1), d6403_journals(TM), name='6403 an instant, or slower: still argued', seed=643),
        Shot(TM.ps(65) - 0.3, d6501_plan(TM), name='6501 plan: a surge dies at the north wall', seed=651),
        Shot(TM.sent_end(65, 1), d6502_gate(TM), name='6502 an hour to understand', seed=652),
        Shot(TM.ps(66) - 0.3, d6601_over(TM), name='6601 plan: over the wall, through the town', seed=661),
        Shot(W_(66, 'and everyone still'), d6603_street(TM), name='6603 the street fills', seed=663),
        Shot(TM.ps(67) - 0.3, d6701_count(TM), name='6701 count: 6 in 10 in the surge layers', seed=671),
        Shot(W_(67, 'on top of'), d6702_layers(TM), name='6702 above the pumice', seed=672),
        Shot(TM.sent_end(67, 1), d6703_dinner(TM), name='6703 not frozen at dinner', seed=673),
        Shot(TM.ps(68) - 0.3, d6801_road(TM), name='6801 outlines on the road, on their feet', seed=681),
        Shot(W_(68, 'carrying keys'), d6802_objects(TM), name='6802 keys, coins, a lamp', seed=682),
        Shot(TM.sent_end(68, 1), d6803_map(TM), name='6803 map: about 8 am, the largest', seed=683),
        Shot(TM.ps(69) - 0.3, d6901_tally(TM), name='6901 tally: about 1,150 found', seed=691),
        Shot(W_(69, 'in the two thirds'), d6902_dug(TM), name='6902 plan: two thirds dug', seed=692),
        Shot(W_(69, 'and there were certainly'), d6903_roads(TM), name='6903 a count, not a death toll', seed=693),
        Shot(TM.ps(70) - 0.3, d7001_dots(TM), name='7001 most people got out', seed=701),
        Shot(TM.sent_end(70, 1), d7002_stones(TM), name='7002 family names traced (after S. Tuck)', seed=702),
        Shot(W_(70, 'turning up'), d7003_coast(TM), name='7003 map: Naples, Cumae, Puteoli, Ostia', seed=703),
        Shot(TM.ps(71) - 0.3, d7101_hollow(TM), name='7101 the hollow in the ash', seed=711),
        Shot(W_(71, 'and in eighteen'), d7102_plaster(TM), name='7102 Fiorelli, 1863: the plaster', seed=712),
        Shot(TM.ps(72) - 0.3, d7201_case(TM), name='7201 the shape of a space', seed=721),
        Shot(TM.sent_end(72, 1), d7202_south(TM), name='7202 map: toward Stabiae', seed=722),
        Shot(W_(72, 'where a tired'), d7203_shore(TM), name='7203 a heavy man on a beach', seed=723),
        Shot(TM.ps(73) - 0.3, d7301_ships(TM), name='7301 no ship can get away', seed=731),
        Shot(TM.sent_end(73, 1), d7302_sail(TM), name='7302 the sailcloth', seed=732),
        Shot(W_(73, 'and twice'), d7303_cup(TM), name='7303 twice he asks for water', seed=733),
        Shot(TM.ps(74) - 0.3, d7401_fumes(TM), name='7401 flames, sulphur; the others run', seed=741),
        Shot(TM.sent_end(74, 1), d7402_rise(TM), name='7402 he rises, and falls', seed=742),
        Shot(W_(74, 'when daylight'), d7403_after(TM), name='7403 two days later', seed=743),
        Shot(TM.ps(75) - 0.3, d7501_letter(TM), name='7501 the nephew: the fumes', seed=751),
        Shot(TM.sent_end(75, 1), d7502_breathed(TM), name='7502 the same air', seed=752),
        Shot(W_(75, 'the honest answer'), d7503_blank(TM), name='7503 we do not know', seed=753),
    ]

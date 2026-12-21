"""Lost Worlds film 1 (Pompeii): CHAPTER II "The Seventh Hour" (about 1 pm), voice parts p22-p35.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.
Cuts fall on sentence ends or on a clause join ('and climbs', 'toward Nuceria', ...), never inside a phrase.

Shots (script 5e; the shot list's order is kept unless the words ask otherwise):
  HOUR II  cards.hour_shot at TM.card_start(22)
  2201 p22  the Roman day: the half-circle sundial, the shadow crosses noon and rests in the seventh space;
            'hora septima = about 1 pm' (the first sentence is about the hour, so the card comes first)
  2202 p22  the terrace again, now complete: the mother at the parapet points at the full column; SEEN seal on
            'notices'; she turns on 'tells her brother'. Push in over her shoulder.
  2301 p23  the colonnade at Misenum: the camera passes along four bays as the day is listed (a couch in the sun, the
            plunge bath, the tray, the table of scrolls with the heavy man reading); PLINY THE ELDER on his name; on
            'He calls for his shoes' a servant comes in and kneels with the sandals and he rises (one take: the
            sentence is too short for its own shot)
  2303 p23  ('and climbs') the upper terrace: he climbs the steps from behind; the horizon and the far column rise
            into frame
  2401 p24  the far shore in haze, ridges overlapping; the column rises from somewhere among them: 'which mountain?'
  2402 p24  ('The nephew') decades later, another desk: the older hand writes the letter (Pliny the Younger, Letters
            6.16); the camera slides to the printed title page on 'an English translation' (W. Melmoth, 1746)
  2501 p25  the quoted line, lettered as spoken beside a column growing on the card: trunk on 'trunk', branches on
            'branches'; reference lower right with the ember rule
  2502 p25  ('Think of') a real umbrella pine large in front, the column small behind it making the same shape; the
            camera racks from the pine to the column. Runs through 'That is what he saw.'
  2601 p26  ('Here is what the ground says') the mountain cut in half: the jet driven up the pipe; GROUND seal and
            'gas, ash and pumice'
  2602 p26  ('and rising') the scale: the column climbs past the 5 km ticks; an airliner outline at about 11 km; pull back
            to the whole bar; p27 'The mountain underneath it' tilts down to the small cone: 'Vesuvius, a little over
            1 km'
  2701 p27  ('At that height') the top flattens and spreads like ink in water; long wind strokes push it one way
  2801 p28  the bay map: the wind arrow to the south-east, the grey fan; slide west to HERCULANEUM 'a dusting', back
            down the fan to POMPEII 'directly under it'
  2901 p29  the street at noon; the grey comes down the sky, shadows go; a shopkeeper looks up; on 'rain stones' pale
            pumice starts to fall, a few, then many. STRIP (top)
  2903 p29  ('white pumice') a hand holds a piece of pumice: full of holes, weightless; pea-size, then walnut-size stones
  2904 p29  ('with now and then') a dark heavy stone falls among the pale ones and snaps an awning pole; GROUND seal
  3001 p30  the house front: a depth gauge ruled beside the wall, the pale layer rising past the first mark;
            'about 15 cm an hour'
  3002 p30  ('filling gutters') the cutaway house in grey: pumice heaps on the roofs, fills the gutter, drifts against
            the door (slide from the roof down to the door)
  3003 p30  ('and nobody') the clock strip large: the marker at the eighth notch, the rest blank; 'nobody knows how long'
  3101 p31  the atrium, lamp-lit: a family under the roof, a cushion held over a child, a pan held like a helmet
  3102 p31  ('do you leave now') the open door: outside, stones falling; inside, the lamp; a figure on the threshold;
            'leave now?' / 'wait?'. p32 'A great many people leave.': the figure goes out.
  3201 p32  ('We know') the empty stable: rings, manger, a dotted mule where the animal stood; GROUND seal
  3202 p32  ('carts gone') Pompeii's landing: a dotted cart, mooring posts and boat-shaped gaps; 'carts gone, boats gone'
  3203 p32  ('strongboxes emptied') the open, empty chest; 'what is missing'
  3301 p33  the gate from inside: people with bundles, a child on shoulders, a mule, lamps, pass through the arch
  3302 p33  ('toward Nuceria') the road of tombs: walkers under falling stone, left to right
  3303 p33  ('Every hour') the map: dotted tracks creep away south and east, the fan thinning over them
  3401 p34  the clock strip full: the two lanes come apart (SEEN, from Misenum / GROUND, at Pompeii)
  3402 p34  ('The boy at Misenum') the terrace: the boy's back, the cloud far off, the ruled sight-line: '30 km'
  3403 p34  ('and in two long letters') the two letters: names underlined as found; a ringed blank: 'Pompeii': not once
  3501 p35  the column from Misenum: under the flat top the far shore goes black
  3502 p35  ('but one member') the harbour: the heavy man on the quay, a fast boat readied, the light turning ochre;
            STRIP about 3 pm

The two-clock strip (top) runs over the Misenum colonnade and every Pompeii scene of the chapter (2301,
2901-3002, 3101-3302, 3502); the shots of the sky, cards, maps and desks keep the whole frame.
Helpers (prefixed ch2_): copies of chapter 0's small helpers (camera keys, ink windows, static items, screen-space
lettering, cached figures and column), ch2_strip (the top strip in screen space), ch2_seal, ch2_label.
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, quad, poly
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from pal import (ASH, OLIVE, SEA, STONE, UMBERW, LINEN, PUMICE_W, PUMICE_G, DARK, OCHRE, WOOD, TERRA, SURGE, DUSK)

TERRACE_SEED = 11          # the same terrace as the cold open (ch0 001, 005)
TERRACE_COL = dict(h=430, scale=0.46, wind=1, spread=1.0, seed=3)
MOTHER = dict(x=905, y=1066, s=1.32)
BOY = dict(x=1490, y=1064, s=1.18)
STREET_SEED = 31


# =================================================================== small helpers (as in ch0)
def ch2_clamp(z, cx, cy):
    """keep a zoomed-in camera inside the 1920 x 1080 drawing (no bare paper past a set's edge)"""
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def ch2_keys(keys, clamp=True):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys (kept inside the drawing unless clamp=False)"""
    if not clamp:
        return lambda u: env(u, keys)
    return lambda u: ch2_clamp(*env(u, keys))


def ch2_ink(sk, t0, dur, fn, layer=None):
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


def ch2_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch2_shift(items, dx=0.0, dy=0.0, k=1.0, c=(0.0, 0.0)):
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


def ch2_alpha(items, a):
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


def ch2_layer(items, L):
    """dynamic items moved onto layer L (+ their own offsets kept)"""
    if not items:
        return []
    lo = min(it[-1] for it in items)
    return [it[:-1] + (L + (it[-1] - lo),) for it in items]


def ch2_hud(fn, seed=3, layer=300):
    """timed items drawn by fn(sk) in SCREEN coordinates (a seal, a caption, the strip) for ch2_hud_dyn"""
    sk = Sketch(seed)
    sk.at(0.0)
    sk.on(layer)
    fn(sk)
    return myth.soften_fades(sk.items)


def ch2_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u carried into the world for the camera at u (they stay put on the
    screen while the camera moves under them)"""
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        out = []
        for it in at_time(items, u):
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
    return dyn


class ch2_Fig:
    """a cast figure as dynamic items, cached per (pose, quantised phase)"""

    def __init__(self, who, view='back', s=1.0, f=1, mode='wash', L=60, held=None, nph=12, **kw):
        self.who, self.view, self.s, self.f, self.mode, self.L, self.held, self.nph, self.kw = \
            who, view, s, f, mode, L, held, nph, kw
        self._c = {}

    def items(self, x, y, pose='stand', phase=0.0, s=None, a=1.0, f=None, mode=None):
        q = int(round((phase % 1.0) * self.nph)) % self.nph if pose in ('walk', 'run') else 0
        md = self.mode if mode is None else mode
        key = (pose, q, md)
        if key not in self._c:
            F = cast.figure(self.who, pose, view=self.view, phase=q / self.nph, held=self.held, **self.kw)
            self._c[key] = cast.figure_items(F, 0.0, 0.0, 1.0, 1, md, self.L)
        its = self._c[key]
        s = self.s if s is None else s
        f = self.f if f is None else f
        out = []
        for it in its:
            P = np.asarray(it[1], float) * (f * s, s) + (x, y)
            if it[0] in ('s', 'r', 'p'):
                out.append((it[0], P, max(0.8, it[2] * s ** 0.5)) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return ch2_alpha(out, a) if a < 0.999 else out


class ch2_Mule:
    """the mule / donkey as cached dynamic items per gait phase"""

    def __init__(self, s=0.8, f=1, mode='sil', L=55, kind='mule', nph=12):
        self.s, self.f, self.mode, self.L, self.kind, self.nph = s, f, mode, L, kind, nph
        self._c = {}

    def items(self, x, y, phase=0.0, pose='walk', a=1.0, mode=None):
        q = int(round((phase % 1.0) * self.nph)) % self.nph if pose == 'walk' else 0
        md = self.mode if mode is None else mode
        key = (q, pose, md)
        if key not in self._c:
            F = cast.mule(q / self.nph, pose=pose, kind=self.kind)
            self._c[key] = cast.figure_items(F, 0.0, 0.0, 1.0, 1, md, self.L)
        out = []
        for it in self._c[key]:
            P = np.asarray(it[1], float) * (self.f * self.s, self.s) + (x, y)
            if it[0] in ('s', 'r', 'p'):
                out.append((it[0], P, max(0.8, it[2] * self.s ** 0.5)) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return ch2_alpha(out, a) if a < 0.999 else out


class ch2_column:
    """the eruption column as dynamic items: k(u) its growth, cached by quantised time (8 updates a second); extra
    keyword functions (spread_f, night_f ...) are not needed here, the column's own billowing carries the motion"""

    def __init__(self, base, kfun, L=30, q=8.0, kw_fun=None, **kw):
        self.base, self.kfun, self.L, self.q, self.kw, self.kw_fun = base, kfun, L, q, kw, kw_fun
        self._c = {}

    def items(self, u):
        uq = round(u * self.q) / self.q
        k = round(float(self.kfun(uq)), 3)
        extra = self.kw_fun(uq) if self.kw_fun else {}
        key = (uq, k, tuple(sorted((a, round(b, 3)) for a, b in extra.items())))
        if key not in self._c:
            if len(self._c) > 400:
                self._c.clear()
            kw = dict(self.kw)
            kw.update(extra)
            self._c[key] = fx.column_items(uq, self.base, k=k, L=self.L, **kw)
        return self._c[key]


def ch2_strip(hour, deposit=0.0, night=False):
    """the two-clock strip along the top edge, already in place (screen space, for ch2_hud_dyn)"""
    return ch2_hud(lambda s_: cards.clock_strip(s_, 'top', t0=-2.0, dur=0.3, hour=hour, deposit=deposit, night=night),
                   seed=12, layer=290)


def ch2_seal(kind, t0, x=1690, y=880, r=88, ang=-0.08, note=None):
    """an evidence seal stamped lower right in screen space at shot time t0"""
    return ch2_hud(lambda s_: cards.seal(s_, kind, x=x, y=y, r=r, t0=t0, ang=ang, note=note), seed=7)


def ch2_caption(txt, t0, x=120, y=985, size=46, sub=None, lift=0.0, anchor='lm', dur=0.5):
    return ch2_hud(lambda s_: cards.caption(s_, txt, x=x, y=y, size=size, t0=t0, dur=dur, sub=sub, lift=lift, anchor=anchor))


def ch2_note(txt, t0, x, y, size=48, font='serif_i', a=1.0, anchor='mm', halo=True, dur=0.5):
    """a lettered note in screen space with a soft paper patch under it (so it reads over any picture)"""
    def fn(s_):
        s_.at(t0)
        if halo:
            w = cards.tw(txt, size, font)
            xa = x - w / 2 if anchor[0] == 'm' else (x if anchor[0] == 'l' else x - w)
            s_.occ(cards._rect(xa - 26, y - size * 0.75, xa + w + 26, y + size * 0.7), dur=0.2)
            s_.wash(cards._rect(xa - 26, y - size * 0.75, xa + w + 26, y + size * 0.7), (236, 226, 204), 0.5, dur=0.3)
        cards._text(s_, txt, x, y, size=size, font=font, anchor=anchor, a=a, dur=dur)
    return ch2_hud(fn, seed=9)


def _hudcat(*parts):
    out = []
    for p in parts:
        out += p
    return out


def _cut(TM, k, phrase):
    return TM.w(k, phrase) - 0.15


# =================================================================== p22: the Roman day, the mother points
def d2201_roman_day(TM):
    def draw(S):
        # the frame and dial are well under way at the cut (the card has to read at once); the words follow
        an = cards.roman_day_card(S.sk, t0=-1.1, dur=min(3.4, max(2.0, S.dur - 0.6)), hour=7)
        sh = an['dyn']['shadow']
        S.dyn = lambda u: sh(u + 0.6)
        # slow arc along the dial: push in a little and drift from the left of the dial to the seventh space
        S.cam = ch2_keys([(0.0, (1.0, 930, 560)), (S.dur, (1.08, 985, 560))])
    return draw


def d2202_terrace(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'terrace', pre=True, seed=TERRACE_SEED, tod='noon')
        summit = A['summit']
        t_not = S.t(TM.w(22, 'notices'))
        t_tell = S.t(TM.w(22, 'and tells'))
        mo = ch2_Fig('mother', 'back', s=MOTHER['s'], L=60)
        col = ch2_column(summit, lambda u: 1.0, L=30, glow=0.85, **TERRACE_COL)
        seal = ch2_seal('seen', t_not)

        def mother(u):
            pose = 'point' if u < t_tell + 0.3 else 'turn'
            return mo.items(MOTHER['x'], MOTHER['y'], pose=pose)
        # push in over her shoulder toward the column
        S.cam = ch2_keys([(0.0, (1.0, 960, 560)), (t_tell, (1.16, 1080, 520)), (S.dur, (1.2, 1060, 515))])
        hud = ch2_hud_dyn(seal, S.cam)
        S.dyn = lambda u: col.items(u) + mother(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p23: the heavy man's day
def d2301_colonnade(TM):
    """the four bays as the day is listed; on 'He calls for his shoes' a servant comes in and kneels with the
    sandals, and the heavy man rises from his scrolls"""
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'colonnade', t0=-1.2, pre=False, dur=1.6, ink_from=0.6, seed=41, tod='noon')
        bays = A['bays']
        fl = A['floor']
        t_name = S.t(TM.w(23, 'Pliny the Elder'))
        t_sun = S.t(TM.w(23, 'some sun'))
        t_bath = S.t(TM.w(23, 'a cold bath'))
        t_lunch = S.t(TM.w(23, 'lunch'))
        t_books = S.t(TM.w(23, 'his books'))
        t_shoes = S.t(TM.w(23, 'He calls'))
        rx, ry = A['reader']
        X_AD = rx + 40
        ad = ch2_Fig('admiral', 'side', s=0.62, f=-1, mode='sil', L=46, held='scroll')
        sv = ch2_Fig('servant', 'side', s=0.6, f=-1, mode='sil', L=50)
        t_rise = t_shoes + 0.7
        sand = ch2_static(lambda s_: (s_.on(52), sets.pen(s_, smooth((0, 0), (16, -4), (34, -1), (38, 4), (5, 5), (0, 0)), 1.8),
                                      sets.wash(s_, np.array([(0, 0), (16, -4), (34, -1), (38, 4), (5, 5)]), WOOD, 0.7)))

        def people(u):
            if u < t_books - 0.5:
                return []
            a = min(1.0, (u - t_books + 0.5) / 0.6)
            out = ad.items(X_AD, fl, pose='seated_read' if u < t_rise else 'stand', a=a)
            if u > t_shoes - 0.8:
                k = ss((u - t_shoes + 0.8) / 1.0)
                out += sv.items(X_AD + 300 - 160 * k, fl, pose='walk' if k < 0.95 else 'kneel', phase=u * 0.9)
                if k > 0.9:
                    for dx in (-40, -10):
                        out += ch2_shift(sand, X_AD + 110 + dx, fl - 4)
            return out
        # warm sun in the first bay, a ripple on the plunge bath
        sk.on(12)
        sk.at(t_sun - 0.3)
        sk.glow(ellpoly(bays[0][0], bays[0][1] - 160, 230, 170, 24), a=0.55, dur=1.0)
        strip = ch2_strip(13.15)
        name = ch2_caption('PLINY THE ELDER', t_name, x=120, y=960, size=48, sub='commander of the fleet')
        bx = [b[0] for b in bays]

        def ripple(u):
            if u < t_bath - 0.5:
                return []
            a = min(1.0, (u - t_bath + 0.5) / 0.6)
            out = []
            for j in range(3):
                r = 30 + ((u * 40 + j * 40) % 120)
                out.append(('s', arc(bx[1], bays[1][1] + 30, r, r * 0.18, 200, 340, 12), 1.2, 0.5 * a * (1 - r / 150), 14))
            return out
        # pan right across the four bays, each arriving as it is named; tilt down to the sandals, up as he rises
        # (the camera stays inside the drawing: at zoom z the centre keeps 960 / z from each edge)
        S.cam = ch2_keys([(0.0, (1.3, 740, 690)), (t_sun + 0.4, (1.3, 760, 690)),
                          (t_bath + 0.3, (1.3, 860, 700)), (t_lunch + 0.3, (1.3, 1060, 700)),
                          (t_books + 0.4, (1.3, 1180, 690)), (t_shoes + 0.2, (1.5, min(1280, X_AD + 40), 760)),
                          (S.dur, (1.42, min(1270, X_AD + 20), 700))])
        hud = ch2_hud_dyn(_hudcat(strip, name), S.cam)
        S.dyn = lambda u: ripple(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


def d2303_upper(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'upper', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=43, tod='noon')
        st = np.asarray(A['steps'], float)
        summit = A['summit']
        ad = ch2_Fig('admiral', 'back', s=1.15, L=60)
        col = ch2_column(summit, lambda u: 1.0, L=30, glow=0.8, h=300, scale=0.38, wind=1, spread=0.9, seed=3)
        n = len(st)
        T = max(3.0, S.dur - 1.2)

        def climber(u):
            k = ss(u / T)
            i = min(n - 1.001, k * (n - 1))
            j = int(i)
            f = i - j
            x, y = st[j] * (1 - f) + st[j + 1] * f
            s = 1.15 * (1 - 0.42 * k)
            return ad.items(x, y, pose='climb' if k < 0.96 else 'stand', phase=u * 0.8, s=s)
        # follow him up; the horizon rises into frame
        y_top, y_bot = st[-1][1], st[0][1]
        S.cam = ch2_keys([(0.0, (1.5, 960, y_bot - 220)), (T * 0.6, (1.25, 960, (y_top + y_bot) / 2 - 120)),
                          (S.dur, (1.05, 990, 520))])
        S.dyn = lambda u: col.items(u) + climber(u)
        S.night = A['night']
    return draw


# =================================================================== p24: which mountain? the letter decades later
def d2401_ridges(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'ridges', t0=-1.0, pre=False, dur=1.5, ink_from=0.55, seed=24, tod='noon')
        summit = A['summit']
        t_which = S.t(TM.w(24, 'which mountain'))
        # the column rises from among the ridges (its base hidden behind the second ridge)
        col = ch2_column((summit[0], summit[1] + 30), lambda u: 0.55 + 0.45 * ss(u / max(2.0, S.dur)), L=0.9, glow=0.0,
                         h=520, scale=0.62, wind=1, spread=0.9, seed=5, fallout=0.3)
        q = ch2_note('which mountain?', t_which, 1440, 900, size=58)
        S.cam = ch2_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.14, 1020, 600))])
        hud = ch2_hud_dyn(q, S.cam)
        S.dyn = lambda u: col.items(u) + hud(u)
        S.night = A['night']
    return draw


def d2402_letter(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'title_page', t0=-1.0, pre=False, dur=1.5, ink_from=0.6, seed=52)
        lx, ly = A['letter']
        px, py = A['page']
        t_tr = S.t(TM.w(24, 'an English translation'))
        t_words = S.t(TM.w(24, 'here are his words'))
        # the older hand writes (big hand, 'old' sleeve, pen), moving along the lines
        hand = ch2_static(lambda s_: (s_.on(60), cast.big_hand(s_, 0, 0, s=1.05, pose='write', dressing='old',
                                                               tool='pen', ang=-0.15)))

        def hand_dyn(u):
            k = ss(u / 0.8) * (1 - ss((u - t_words) / 0.8))
            if k <= 0.01:
                return []
            line = (u * 0.33) % 1.0
            row = int(u * 0.33) % 6
            x = lx - 260 + 380 * line
            y = ly - 150 + row * 34
            return ch2_alpha(ch2_shift(hand, x - 120, y + 20 + 60 * (1 - k)), k)
        ref = ch2_caption('Pliny the Younger, Letters 6.16', 0.6, x=120, y=985, size=46)
        tr = ch2_caption('translated by William Melmoth, 1746', t_tr + 0.2, x=1800, y=985, size=46, anchor='rm')
        S.cam = ch2_keys([(0.0, (1.5, lx, ly - 20)), (t_words, (1.45, lx + 40, ly - 30)), (t_tr + 0.4, (1.35, px, py - 30)),
                          (S.dur, (1.3, px, py - 40))])
        hud = ch2_hud_dyn(_hudcat(ref, tr), S.cam)
        S.dyn = lambda u: hand_dyn(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p25: the quoted line; the umbrella pine
Q1_LINES = ('\u2018it shot up to a great height', 'in the form of a trunk,', 'which extended itself at the top',
            'into a sort of branches\u2019')
Q1_CUES = ('It shot up', 'in the form', 'which extended', 'into a sort')


def d2501_quote(TM):
    def draw(S):
        sk = S.sk
        rect = cards.CARD_RECT
        cards.lw_frame(sk, rect, t0=-1.0, dur=0.8)
        # a small far mountain and a sea line on the left of the card, where the column grows
        sk.on(2)
        sk.at(-0.8)
        mx, gy = 470, 900
        cone = sets.cone_profile(mx, gy, 210, 92, flat=0.12, seed=4)
        sets.pen(sk, seg((140, gy), (820, gy)), 2.2)
        sets.pen(sk, cone, 2.4)
        sets.wash(sk, np.vstack([cone, [(cone[-1][0], gy), (cone[0][0], gy)]]), OLIVE, 0.35)
        for j in range(5):
            sets.flick(sk, seg((170 + 120 * j, gy + 30 + 14 * (j % 2)), (240 + 120 * j, gy + 30 + 14 * (j % 2))), w=1.0, a=0.45)
        top = cone[len(cone) // 2]
        t_tr = S.t(TM.we(25, 'of a trunk'))
        t_br = S.t(TM.w(25, 'into a sort'))
        t_end = S.t(TM.sent_end(25, 1))

        def k(u):
            if u < t_tr:
                return 0.06 + 0.66 * ss((u + 0.3) / max(1.0, t_tr + 0.3))
            return 0.72 + 0.28 * ss((u - t_br + 0.4) / max(1.0, t_end - t_br + 0.4))
        col = ch2_column((float(top[0]), float(top[1])), k, L=20, glow=0.8, h=620, scale=0.56, wind=1, spread=0.26,
                         seed=7, fallout=0.0)
        # the words, line by line as they are spoken (exact Melmoth text)
        sk.on(40)
        x0 = 1330
        size = 62
        ys = [330, 420, 540, 630]
        for j, (line, cue) in enumerate(zip(Q1_LINES, Q1_CUES)):
            sk.at(S.t(TM.w(25, cue)) - 0.1)
            cards._text(sk, line, x0, ys[j], size=size, font='serif_i', dur=min(1.2, 0.05 * len(line)))
        ref = cards.QUOTES_LW['Q1'][1]
        sk.at(S.t(TM.w(25, 'into a sort')) + 0.6)
        cards._text(sk, ref, rect[2] - 150, 840, size=cards.REF_SIZE - 4, font='serif_i', anchor='rm')
        cards.accent_rule(sk, rect[2] - 150 - 60, 880, w=110, dur=0.3)
        S.cam = ch2_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.045, 975, 532))])
        S.dyn = lambda u: col.items(u)
    return draw


def d2502_pine(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_hillside(sk, 'pine', t0=-1.0, pre=False, dur=1.6, ink_from=0.5, seed=161, tod='noon')
        summit = A['summit']
        t_have = S.t(TM.w(25, 'and you have it'))
        col = ch2_column(summit, lambda u: 1.0, L=4, glow=0.6, h=470, scale=0.34, wind=1, spread=0.3, seed=7, fallout=0.0)
        # rack from the pine's crown to the column behind it: same shape, small and far
        S.cam = ch2_keys([(0.0, (1.15, 760, 380)), (max(1.2, t_have - 0.8), (1.12, 860, 420)),
                          (t_have + 1.2, (1.55, summit[0] - 10, 470)), (S.dur, (1.62, summit[0] - 10, 455))])
        S.dyn = lambda u: col.items(u)
        S.night = A['night']
    return draw


# =================================================================== p26-p27: what the ground says; the scale
def d2601_section(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'chamber', t0=-1.0, pre=False, dur=1.5, ink_from=0.5, seed=23)
        jet = A['jet']
        t_jet = S.t(TM.w(26, 'a jet of gas'))
        t_blast = S.t(TM.w(26, 'blasting out'))
        seal = ch2_seal('ground', t_jet - 0.2)
        lab = ch2_note('gas, ash and pumice', t_jet + 0.5, 1430, 610, size=54)

        def jet_dyn(u):
            k = ss((u - 0.2) / max(1.0, t_blast - 0.2))
            return fx.section_jet(u, jet, k=max(0.02, k), dark=0.0)
        cx, cy = A['chamber']
        vx, vy = A['vent']
        S.cam = ch2_keys([(0.0, (1.35, cx, cy - 120)), (t_jet, (1.25, cx, (cy + vy) / 2)), (t_blast + 0.5, (1.1, vx, vy + 120)),
                          (S.dur, (1.05, vx + 40, vy + 160))])
        hud = ch2_hud_dyn(_hudcat(seal, lab), S.cam)
        S.dyn = lambda u: jet_dyn(u) + hud(u)
    return draw


def _airliner(sk, x, y, s=1.0):
    """a small modern airliner outline, side view, nose left"""
    P = smooth((x - 70 * s, y), (x - 60 * s, y - 8 * s), (x + 50 * s, y - 9 * s), (x + 70 * s, y - 26 * s),
               (x + 78 * s, y - 26 * s), (x + 72 * s, y - 4 * s), (x + 60 * s, y + 4 * s), (x - 60 * s, y + 6 * s),
               (x - 70 * s, y))
    sk.occ(P)
    sets.pen(sk, P, 2.0)
    sets.wash(sk, P, (220, 214, 204), 0.6)
    W_ = np.array([(x - 6 * s, y + 1 * s), (x + 18 * s, y + 1 * s), (x + 2 * s, y + 22 * s), (x - 12 * s, y + 22 * s)])
    sets.pen(sk, np.vstack([W_, W_[:1]]), 1.6)
    for j in range(6):
        sk.inkfill(ellpoly(x - 46 * s + 14 * j * s, y - 2 * s, 2.2 * s, 2.2 * s, 6), a=0.7, dur=0.02)


def d2602_scale(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_section(sk, 'scale', t0=-1.0, pre=False, dur=1.4, ink_from=0.5, seed=23, column_km=0.0)
        km = A['km']
        bx = A['bar_x']
        vx, vy = A['vent']
        t_30 = S.t(TM.w(26, 'thirty kilometres'))
        t_air = S.t(TM.w(26, 'airliner'))
        t_three = S.t(TM.w(26, 'about three times'))
        t_mtn = S.t(TM.w(27, 'The mountain beneath'))
        t_km1 = S.t(TM.w(27, 'a kilometre'))
        H = (vy - km(25.5)) / 0.78           # trunk top at about 25 km, the dome near 30

        def k(u):
            return 0.08 + 0.64 * ss((u + 0.4) / max(1.0, t_30 + 0.6)) + 0.28 * ss((u - t_30) / 3.0)

        def trunk_top(u):
            return vy - 0.78 * H * min(1.0, k(u) / 0.72)
        col = ch2_column((vx, vy), k, L=20, glow=0.7, h=H, scale=0.9, wind=-1, spread=0.42, seed=9, fallout=0.0)
        # the km labels appear as the column passes each tick
        sk.on(60)
        for kk in (5, 10, 15, 20, 25, 30):
            y = km(kk)
            uu = 0.0
            for j in range(200):
                if trunk_top(j * 0.1) <= y + 10:
                    uu = j * 0.1
                    break
            else:
                uu = t_30
            sk.at(min(uu, t_30))
            cards._text(sk, '%d km' % kk, bx + 52, y, size=40, anchor='lm')
        # the airliner at about 11 km
        ax, ay = bx - 170, km(11)
        sk.on(55)
        ch2_ink(sk, t_air - 0.3, 0.6, lambda: _airliner(sk, ax, ay, s=1.0))
        hud1 = _hudcat(ch2_note('airliner, about 10 to 12 km', t_air + 0.2, 400, 800, size=44),
                       ch2_note('column, nearly 30 km', t_three + 0.3, 400, 880, size=44))
        hud2 = ch2_note('Vesuvius, a little over 1 km', t_km1, 1300, 990, size=50)
        # long tilt up the scale with the column's head; pull back to the whole bar; tilt down to the small mountain
        keys = [(0.0, (1.5, 980, vy - 220)), (max(0.5, t_air - 1.0), (1.4, 980, trunk_top(t_air - 1.0) + 220)),
                (t_air + 0.6, (0.94, 960, 520)), (t_mtn, (0.94, 960, 525)), (t_km1 + 0.3, (2.0, vx + 60, vy - 40)),
                (S.dur, (2.05, vx + 60, vy - 40))]
        S.cam = ch2_keys(keys)
        hd1, hd2 = ch2_hud_dyn(hud1, S.cam), ch2_hud_dyn(hud2, S.cam)
        S.dyn = lambda u: col.items(u) + (hd1(u) if u < t_mtn else []) + hd2(u)
    return draw


def d2701_spread(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='noon')
        summit = A['summit']
        t_spr = S.t(TM.w(27, 'spreads sideways'))
        t_wind = S.t(TM.w(27, 'the high winds'))

        def spread(u):
            return {'spread': 0.35 + 0.65 * ss((u - t_spr + 1.0) / 3.5)}
        col = ch2_column(summit, lambda u: 1.0, L=30, kw_fun=spread, glow=0.8, h=600, scale=0.92, wind=1, seed=3,
                         fallout=0.6)
        rng = np.random.default_rng(27)
        strokes = [(rng.uniform(-400, 1900), rng.uniform(40, 330), rng.uniform(160, 360), rng.uniform(0.8, 1.3))
                   for _ in range(22)]

        def wind(u):
            a = ss((u - t_wind + 0.6) / 1.0)
            if a <= 0:
                return []
            out = []
            for j, (x, y, L, sp) in enumerate(strokes):
                xx = ((x + u * 260 * sp + 400) % 2500) - 400
                fade = min(1.0, (xx + 400) / 300, (2100 - xx) / 300)
                if fade <= 0:
                    continue
                P = np.stack([np.linspace(xx, xx + L, 8), y + 3 * np.sin(np.linspace(0, 3, 8) + j)], 1)
                out.append(('s', P, 1.8, 0.55 * a * fade, 25))
            return out
        S.cam = ch2_keys([(0.0, (1.45, summit[0] + 40, 300)), (t_spr, (1.4, summit[0] + 180, 280)),
                          (S.dur, (1.25, summit[0] + 520, 300))])
        S.dyn = lambda u: col.items(u) + wind(u)
        S.night = A['night']
    return draw


# =================================================================== p28: the wind on the map
def d2801_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.4, dur=2.2, seed=3)
        pts = m['pts']
        t_se = S.t(TM.w(28, 'south-east'))
        t_her = S.t(TM.w(28, 'Herculaneum'))
        t_dust = S.t(TM.w(28, 'a dusting'))
        t_pom = S.t(TM.w(28, 'Pompeii, ten'))
        t_dir = S.t(TM.w(28, 'directly under'))
        sk.on(50)
        # the wind arrow runs beside the fan, north-east of it, so it never covers the POMPEII label; the fan is kept
        # inside the map panel
        _b = math.radians(125)
        _nx, _ny = math.cos(_b), math.sin(_b)          # the normal to the arrow, toward the south-west
        _v = pts['vesuvius']
        m_w = dict(m, pts=dict(pts, wind0=(_v[0] - _nx * 100 + math.sin(_b) * 60, _v[1] - _ny * 100 - math.cos(_b) * 60)))
        cards.map_wind(sk, m_w, t0=t_se - 0.4, frm='wind0', bearing=125, length=175, txt='wind')
        from shapely.geometry import Polygon as _Poly
        _px0, _py0, _px1, _py1 = m['panel']
        _panel = _Poly([(_px0 + 3, _py0 + 3), (_px1 - 3, _py0 + 3), (_px1 - 3, _py1 - 3), (_px0 + 3, _py1 - 3)])

        def _clip(its):
            out = []
            for it in its:
                g = _Poly(it[1]).buffer(0).intersection(_panel)
                for q in (list(g.geoms) if hasattr(g, 'geoms') else [g]):
                    if hasattr(q, 'exterior') and q.area > 4:
                        out.append((it[0], np.asarray(q.exterior.coords)) + tuple(it[2:]))
            return out

        def fan(u):
            kf = ss((u - t_se) / 2.2)
            if kf <= 0:
                return []
            return _clip(cards.map_fan(m, k=kf, bearing=125, spread=34, length=520, L=45,
                                       dark=0.7 * ss((u - t_dir + 0.3) / 1.2)))
        hx, hy = pts['herculaneum']
        px, py = pts['pompeii']
        vx, vy = pts['vesuvius']
        ring = cards.map_ring(sk, m, 'pompeii', t0=t_dir, r=30)
        c1 = ch2_caption('HERCULANEUM: a dusting', t_dust, x=120, y=985, size=48)
        c2 = ch2_caption('POMPEII: directly under it', t_dir, x=120, y=985, size=48)
        S.cam = cards.safe_cam(ch2_keys([(0.0, (1.0, 960, 540)), (t_se, (1.12, vx + 40, vy + 60)),
                                         (t_her + 0.2, (1.5, hx - 20, hy + 30)), (t_pom - 0.4, (1.5, hx + 10, hy + 40)),
                                         (t_dir, (1.55, px + 60, py + 20)), (S.dur, (1.62, px + 70, py + 30))]), [],
                               area=cards.SAFE)
        h1, h2 = ch2_hud_dyn(c1, S.cam), ch2_hud_dyn(c2, S.cam)
        S.dyn = lambda u: fan(u) + ring['pulse'](u, t_dir) + (h1(u) if u < t_pom else []) + h2(u)
    return draw


# =================================================================== p29: the daylight goes; the stones begin
def _grey_down(u, t0, dur, y_end=1080, L=6, a=0.55):
    """the grey coming down the sky from the top: a wash whose lower edge descends (soft, wavy)"""
    k = ss((u - t0) / max(0.1, dur))
    if k <= 0:
        return []
    yb = 40 + (y_end - 40) * k
    xs = np.linspace(-60, 1980, 24)
    edge = np.stack([xs, yb + 28 * np.sin(xs * 0.006 + u * 0.4)], 1)
    P = np.vstack([[(-60, -60), (1980, -60)], edge[::-1]])
    P2 = np.vstack([[(-60, -60), (1980, -60)], (edge - (0, 140))[::-1]])
    return [('w', P, ASH, a * min(1.0, k * 1.5), L), ('w', P2, (120, 116, 110), 0.25 * min(1.0, k * 1.5), L + 0.01)]


def d2901_street(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', pre=True, seed=STREET_SEED, tod='noon')
        gy = A['gy']
        t_day = S.t(TM.w(29, 'the daylight'))
        t_goes = S.t(TM.we(29, 'goes first'))
        keeper = ch2_Fig('townsman', 'side', s=0.38, f=1, mode='sil', L=40)
        walkers = [ch2_Fig('townswoman', 'side', s=0.36, f=-1, mode='sil', L=41, held='basket'),
                   ch2_Fig('child', 'side', s=0.36, f=-1, mode='sil', L=42),
                   ch2_Fig('porter', 'side', s=0.39, f=1, mode='sil', L=43, held='jar')]
        t_look = t_day + 0.4

        def people(u):
            out = keeper.items(980, gy + 40, pose='look_up' if u > t_look else 'stand')
            # two walkers slow and stop, a porter goes on
            for j, (F, x0, v) in enumerate(zip(walkers, (1500, 1440, 300), (-40, -40, 55))):
                stop = t_look + 0.6 + 0.4 * j if j < 2 else 99
                uu = min(u, stop)
                pose = 'walk' if u < stop else ('look_up' if j == 0 else 'stand')
                out += F.items(x0 + v * uu, gy + 46 + 6 * j, pose=pose, phase=uu * 0.9)
            return out
        strip = ch2_strip(13.5, deposit=0.0)
        S.night = lambda u: 0.12 * ss((u - t_day) / max(1.0, S.dur - t_day))
        # tilt up into the darkening sky
        S.cam = ch2_keys([(0.0, (1.35, 1000, 720)), (t_look, (1.3, 1000, 680)), (S.dur, (1.12, 1000, 470))])
        hud = ch2_hud_dyn(strip, S.cam)
        t_rain = S.t(TM.w(29, 'rain stones'))

        def stones(u):
            if u < t_rain - 0.5:
                return []
            r = 0.2 + 1.3 * ss((u - t_rain + 0.5) / 2.5)
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=r, weight='white', size=0.7, ground=lambda x: gy + 60,
                                   seed=29, L=50, speed=430)
        S.dyn = lambda u: _grey_down(u, t_day - 0.6, max(2.0, t_goes - t_day + 2.0), y_end=900) + stones(u) + people(u) + hud(u)
    return draw


def d2903_hand(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'stones', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=STREET_SEED + 3, tod='grey')
        t_peas = S.t(TM.w(29, 'size of peas'))
        t_wal = S.t(TM.w(29, 'of walnuts'))
        HX, HY, HS = 330, 930, 2.4
        hand = ch2_static(lambda s_: (s_.on(70), cast.big_hand(s_, 0, 0, s=HS, pose='open', dressing='young', tool='pumice',
                                                               ang=-0.32)))
        # the palm (for the falling bits): where the 'open' hand's palm lands after the tilt
        _pc = np.array([0.55 * 140 * HS, -0.05 * 140 * HS])
        _ca, _sa = math.cos(-0.32), math.sin(-0.32)
        PALM = (HX + _pc[0] * _ca - _pc[1] * _sa, HY + _pc[0] * _sa + _pc[1] * _ca)
        hand = [it for it in hand]
        rng = np.random.default_rng(3)
        bits = [(rng.uniform(-40, 50), rng.uniform(-10, 10)) for _ in range(6)]

        def pebble(x, y, r, a=1.0, L=72):
            P = ellpoly(x, y, r, r * 0.8, 9)
            out = [('f', P, 0.95, L), ('w', P, PUMICE_W, 0.95 * a, L), ('s', np.vstack([P, P[:1]]), 1.4, 0.8 * a, L + 0.1)]
            for j in range(3):
                out.append(('k', ellpoly(x + r * 0.4 * math.cos(j * 2.1), y + r * 0.3 * math.sin(j * 2.1), r * 0.14, r * 0.12, 6),
                            0.6 * a, L + 0.1))
            return out

        def hand_dyn(u):
            bob = 4 * math.sin(u * 1.3)
            out = ch2_shift(hand, HX, HY + bob)
            # pea-size bits, then walnut-size, dropping into the palm
            palm = (PALM[0], PALM[1] + bob - 0.2 * 140 * HS)
            for j, (dx, dy) in enumerate(bits):
                big = j >= 3
                t0 = (t_wal if big else t_peas) + 0.25 * (j % 3)
                if u < t0 - 0.6:
                    continue
                k = ss((u - t0 + 0.6) / 0.6)
                y = palm[1] + dy - 18 - 260 * (1 - k)
                out += pebble(palm[0] + dx * 1.4, y, (16 if big else 7) * (HS / 2.1), L=72 + 0.2 * j)
            return out

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.2, weight='white', size=1.1, ground=A['ground'],
                                   seed=31, L=40, speed=460)
        strip = ch2_strip(13.7, deposit=0.04)
        S.cam = ch2_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.12, 860, 560))])
        hud = ch2_hud_dyn(strip, S.cam)
        S.dyn = lambda u: fall(u) + hand_dyn(u) + hud(u)
        S.night = 0.08
    return draw


def d2904_awning(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'bar', pre=True, seed=STREET_SEED + 4, tod='grey', ash=0.05)
        gy = A['gy']
        t_hit = S.t(TM.w(29, 'heavy lump'))
        t_kill = S.t(TM.w(29, 'can kill'))
        X0, X1, Y = 1120, 1560, 560
        POLE = X1 - 6
        intact = ch2_static(lambda s_: (s_.on(30), sets.awning(s_, X0, X1, Y, drop=70),
                                        sets.pen(s_, seg((POLE, Y + 70), (POLE, gy)), 3.2)))
        broken = ch2_static(lambda s_: (s_.on(30), sets.awning(s_, X0, X1, Y, drop=70, broken=True),
                                        sets.pen(s_, seg((POLE, gy), (POLE, Y + 230)), 3.2),
                                        sets.pen(s_, seg((POLE + 2, Y + 236), (POLE + 120, gy - 4)), 3.2)))
        y_hit = Y + 230

        def scene(u):
            if u < t_hit:
                out = list(intact)
            else:
                out = list(broken)
                # splinters, a jolt
                k = 1 - ss((u - t_hit) / 0.5)
                if k > 0:
                    for j in range(6):
                        a = -2.6 + 0.4 * j
                        r = 30 + 90 * (1 - k)
                        out.append(('s', seg((POLE + math.cos(a) * r * 0.4, y_hit + math.sin(a) * r * 0.4),
                                             (POLE + math.cos(a) * r, y_hit + math.sin(a) * r)), 2.0, 0.8 * k, 35))
            # the dark stone: falls, hits the pole, rolls to the ground
            tf = t_hit - 0.55
            if u >= tf:
                if u < t_hit:
                    kk = (u - tf) / 0.55
                    x, y = POLE - 12, -60 + (y_hit + 60) * kk * kk
                else:
                    kk = min(1.0, (u - t_hit) / 0.7)
                    x, y = POLE - 12 - 120 * kk, y_hit + (gy - 30 - y_hit) * kk * kk
                P = smooth((x - 30, y), (x - 18, y - 24), (x + 16, y - 26), (x + 32, y - 4), (x + 20, y + 22), (x - 22, y + 20), (x - 30, y))
                out += [('k', P, 0.88, 46), ('s', P, 2.2, 0.95, 46.1)]
            return out

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.6, weight='white', size=1.0, ground=lambda x: gy,
                                   seed=33, L=40, speed=470)
        seal = ch2_seal('ground', t_hit + 0.1)
        cap = ch2_caption('white pumice, with heavier rock fragments', t_kill, x=120, y=985, size=44)
        strip = ch2_strip(13.8, deposit=0.06)
        # close on the awning; a whip to the snapped pole
        S.cam = ch2_keys([(0.0, (1.3, 1180, 620)), (t_hit - 0.35, (1.32, 1240, 620)), (t_hit + 0.15, (1.55, POLE - 40, y_hit + 40)),
                          (S.dur, (1.5, POLE - 60, y_hit + 60))])
        hud = ch2_hud_dyn(_hudcat(strip, seal, cap), S.cam)
        S.dyn = lambda u: scene(u) + fall(u) + hud(u)
        S.night = 0.1
    return draw


# =================================================================== p30: it does not stop
def _deposit_dyn(x0, x1, gy, ppm, metres, L=24, seed=5, top_a=1.0):
    """the pale pumice layer as dynamic items at `metres` deep on a ground at gy: occludes what it buries"""
    rng = np.random.default_rng(seed)
    dots = [(rng.uniform(x0, x1), rng.uniform(0, 1.6), rng.uniform(2.5, 6.0)) for _ in range(int((x1 - x0) / 7))]

    def items(m, u=0.0):
        if m <= 0.002:
            return []
        h = m * ppm
        xs = np.linspace(x0, x1, 40)
        top = gy - h + 3 * np.sin(xs * 0.03 + seed)
        P = np.vstack([np.stack([xs, top], 1), [(x1, gy + 6), (x0, gy + 6)]])
        out = [('f', P, 1.0, L), ('w', P, PUMICE_W, 0.95, L), ('w', P, PUMICE_G, 0.2, L + 0.01),
               ('s', np.stack([xs, top], 1), 1.8, 0.8 * top_a, L + 0.02)]
        for (x, mm, r) in dots:
            if mm < m - 0.02:
                y = gy - mm * ppm
                out.append(('s', ell(x, y, r, r * 0.8, 0, 8), 0.9, 0.45, L + 0.02))
        return out
    return items


def d3001_gauge(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'ext', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=61, tod='grey', ash=0.0)
        gy, ppm = A['gy'], A['ppm']
        ticks = A['gauge']['ticks']
        t_cm = S.t(TM.w(30, 'fifteen centimetres'))
        gx = ticks[0][1][0]
        dep = _deposit_dyn(-40, 1960, gy, ppm, 1.0, L=24, seed=7)

        def m(u):
            return 0.12 + 0.5 * ss(u / max(1.0, S.dur))
        lab = ch2_note('about 15 cm an hour', t_cm, 1250, 760, size=54)
        strip = ch2_strip(14.0, deposit=0.12)

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.4, weight='white', size=0.9,
                                   ground=lambda x: gy - m(u) * ppm, seed=35, L=40, speed=470)
        # slow tilt up the gauge
        S.cam = ch2_keys([(0.0, (2.0, gx + 230, gy - 40)), (S.dur, (1.8, gx + 250, gy - 120))])
        hud = ch2_hud_dyn(_hudcat(strip, lab), S.cam)
        S.dyn = lambda u: dep(m(u)) + fall(u) + hud(u)
        S.night = A['night'] + 0.08
    return draw


def d3002_section(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'section', pre=True, seed=62, tod='grey', ash=0.0)
        gy, ppm = A['gy'], A['ppm']
        roof = np.asarray(A['roof'], float)
        dx_, dy_ = A['door']
        t_gut = S.t(TM.w(30, 'filling gutters'))
        t_roof = S.t(TM.w(30, 'loading roofs'))
        t_door = S.t(TM.w(30, 'drifting against'))
        dep = _deposit_dyn(-40, 1960, gy, ppm, 1.0, L=24, seed=9)

        def heap(u):
            # pumice heaping on the roof slopes (a mound that thickens), filling the gutter at the eaves
            k = ss((u - t_gut + 0.5) / max(1.0, S.dur - t_gut))
            if k <= 0:
                return []
            a_, b_, c_ = roof
            th = 8 + 46 * k
            top = smooth(a_ + (-8, -6), (b_[0], b_[1] - th), c_ + (8, -6))
            P = np.vstack([top, [c_, b_, a_]])
            out = [('f', P, 1.0, 26), ('w', P, PUMICE_W, 0.95, 26), ('s', top, 1.8, 0.85, 26.1)]
            # the gutter brimming over at both eaves
            for (ex, ey) in (a_, c_):
                out.append(('w', ellpoly(ex, ey + 4, 18 + 10 * k, 8 + 6 * k, 12), PUMICE_W, 0.95, 26.2))
                out.append(('s', arc(ex, ey + 4, 18 + 10 * k, 8 + 6 * k, 180, 360, 10), 1.4, 0.8, 26.3))
            return out

        def drift(u):
            # the drift against the street door (left side of the house front)
            k = ss((u - t_door + 0.6) / 2.5)
            if k <= 0:
                return []
            h = 30 + 120 * k
            P = smooth((dx_ - 150, gy), (dx_ - 60, gy - h * 0.6), (dx_ - 8, gy - h), (dx_ + 6, gy - h * 0.8), (dx_ + 6, gy))
            return [('f', P, 1.0, 27), ('w', P, PUMICE_W, 0.95, 27), ('s', P, 1.8, 0.85, 27.1)]

        def m(u):
            return 0.25 + 0.3 * ss(u / max(1.0, S.dur))

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.3, weight='white', size=0.85,
                                   ground=lambda x: gy - m(u) * ppm, seed=37, L=40, speed=470)
        strip = ch2_strip(14.2, deposit=0.16)
        # from the roof down to the door
        S.cam = ch2_keys([(0.0, (1.7, roof[1][0] + 40, roof[1][1] + 60)), (t_roof + 0.4, (1.6, roof[1][0] - 20, roof[1][1] + 140)),
                          (t_door, (1.55, dx_ + 60, gy - 150)), (S.dur, (1.5, dx_ + 80, gy - 170))])
        hud = ch2_hud_dyn(strip, S.cam)
        S.dyn = lambda u: dep(m(u)) + heap(u) + drift(u) + fall(u) + hud(u)
        S.night = A['night'] + 0.1
    return draw


def d3003_strip(TM):
    def draw(S):
        sk = S.sk
        st = cards.clock_strip(sk, 'full', t0=-1.0, dur=1.2, hour=14.0, deposit=0.2)
        X = st['x']
        t_how = S.t(TM.w(30, 'how long'))
        mk = st['dyn']['marker']
        y_lab = 880
        sk.on(80)
        sk.at(t_how - 0.2)
        cards._text(sk, 'nobody knows how long', X(26.0), y_lab, size=56, font='serif_i')
        # travel right along the blank part of the strip
        S.cam = cards.safe_cam(ch2_keys([(0.0, (1.18, 900, 545)), (S.dur, (1.3, X(25.0), 600))]),
                               [cards.text_box_world('nobody knows how long', X(26.0), y_lab, size=56, font='serif_i')],
                               area=cards.SAFE)
        S.dyn = lambda u: mk(u, 14.0)
    return draw


# =================================================================== p31: leave now, or wait?
def d3101_atrium(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'atrium', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=63, tod='lamp', ash=0.2)
        (fx1, fy1), (fx2, fy2) = A['family']
        lx, ly = A['lamp']
        ox, oy = A['opening']
        t_cush = S.t(TM.w(31, 'a cushion'))
        t_pan = S.t(TM.w(31, 'a pan'))
        # the family under the roof from the first frame: on 'a cushion' the adult lifts it over the child; on 'a pan'
        # the other holds the bronze pan on the head like a helmet
        adult = ch2_Fig('townsman', 'side', s=1.0, f=1, mode='sil', L=40, held='cushion')
        child = ch2_Fig('child', 'side', s=1.0, f=-1, mode='sil', L=41)
        woman = ch2_Fig('townswoman', 'side', s=1.0, f=-1, mode='sil', L=44, held='pan')

        def family(u):
            out = adult.items(fx1 + 160, fy1, pose='hold_overhead' if u > t_cush - 0.2 else 'stand')
            out += child.items(fx1 + 255, fy1, pose='stand_still')
            out += woman.items(fx2 - 140, fy2, pose='shield_head' if u > t_pan - 0.2 else 'stand')
            return out

        def stones(u):
            # pumice coming down through the roof opening into the basin
            return fx.pumice_items(u, (ox - 230, -40, ox + 230, 900), rate=0.9, weight='white', size=0.9,
                                   ground=lambda x: 900, seed=39, L=20, speed=470)
        strip = ch2_strip(14.3, deposit=0.2, night=True)
        S.cam = ch2_keys([(0.0, (1.02, 960, 600)), (S.dur, (1.2, 900, 640))])
        hud = ch2_hud_dyn(strip, S.cam)
        S.dyn = lambda u: fx.lamp_items(u, lx, ly, r=190, k=1.0) + stones(u) + family(u) + hud(u)
        S.night = A['night']
    return draw


def d3102_threshold(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'threshold', pre=True, seed=64, tod='grey', ash=0.3)
        sx, sy = A['sill']
        bx0, by0, bx1, by1 = A['outside']
        t_leave = S.t(TM.w(31, 'leave now'))
        t_wait = S.t(TM.w(31, 'or wait'))
        t_go = S.t(TM.ps(32))
        fig = ch2_Fig('townsman', 'back', s=1.0, L=60, held='cushion', mode='sil')

        def person(u):
            if u < t_go:
                return fig.items(sx, sy + 4, pose='stand')
            k = ss((u - t_go) / 2.2)
            # out into the falling stones: smaller, up the street beyond the door, then gone
            return fig.items(sx + 30 * k, sy + 4 - 200 * k, pose='walk', phase=(u - t_go) * 0.9, s=1.0 - 0.55 * k,
                             a=1.0 - ss((k - 0.75) / 0.25))

        def outside(u):
            its = fx.pumice_items(u, (bx0, by0, bx1, by1), rate=3.0, weight='mixed', size=0.9, ground=lambda x: by1 - 10,
                                  seed=41, L=8, speed=470)
            return its
        lab = _hudcat(ch2_note('leave now?', t_leave, 520, 520, size=60, halo=True),
                      ch2_note('wait?', t_wait, 1420, 520, size=60, halo=True))
        strip = ch2_strip(14.4, deposit=0.22)
        # hold on the figure on the threshold; drift out, then back in
        S.cam = ch2_keys([(0.0, (1.2, sx, sy - 260)), (t_leave, (1.0, sx, 540)), (t_go, (1.04, sx, 530)),
                          (S.dur, (1.25, sx, sy - 330))])
        hud = ch2_hud_dyn(_hudcat(strip, lab), S.cam)
        S.dyn = lambda u: outside(u) + fx.lamp_items(u, 330, 560, r=200, k=0.9) + person(u) + hud(u)
        S.night = A['night'] + 0.18
    return draw


# =================================================================== p32: what is missing
def _dotted_items(items, dash=11.0, gap=9.0, w=1.8, a=0.85, L=None):
    """finished items redrawn as a dotted outline (their strokes cut into dashes; no fills)"""
    out = []
    for it in items:
        if it[0] not in ('s',):
            continue
        P = np.asarray(it[1], float)
        if len(P) < 2:
            continue
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        n = int(d[-1] // (dash + gap))
        for k in range(n + 1):
            a0, b0 = k * (dash + gap), min(d[-1], k * (dash + gap) + dash)
            if b0 - a0 < 2:
                continue
            ts = np.linspace(a0, b0, 3)
            Q = np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1)
            out.append(('s', Q, w, a, it[-1] if L is None else L))
    return out


def d3201_stable(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'stable', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=STREET_SEED + 5, tod='grey', ash=0.3)
        gy = A['gy']
        un = A['units'][1]
        mx, my = un['mule']
        t_we = S.t(TM.w(32, 'We know'))
        t_st = S.t(TM.w(32, 'stables'))
        mule = ch2_Mule(s=1.0, f=1, mode='dotted', L=50)

        def ghosts(u):
            # the dotted mule where the animal stood, fading
            a = ss((u - t_st + 0.4) / 0.6) * (1 - 0.7 * ss((u - S.dur + 1.2) / 1.2))
            return mule.items(mx - 90, my, pose='stand', a=a) if a > 0.01 else []
        seal = ch2_seal('ground', t_we)
        strip = ch2_strip(14.5, deposit=0.24)
        # pan across the empty stalls
        S.cam = ch2_keys([(0.0, (1.35, 760, 640)), (t_st + 0.3, (1.3, mx - 40, 660)), (S.dur, (1.28, mx + 120, 660))])
        hud = ch2_hud_dyn(_hudcat(strip, seal), S.cam)
        S.dyn = lambda u: ghosts(u) + hud(u)
        S.night = A['night'] + 0.1
    return draw


def d3202_landing(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_landing(sk, 'boats_gone', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=171, tod='grey', ash=0.25)
        gaps = A['gaps']
        t_boats = S.t(TM.w(32, 'boats gone'))
        cap = ch2_caption('carts gone, boats gone', t_boats, x=120, y=985, size=50)
        cart_items = _dotted_items(ch2_static(lambda s_: (s_.on(50), sets.cart(s_, 0, 0, s=1.1, f=-1))), L=50)

        def cart(u):
            # the dotted cart on the strand road, where a cart stood
            a = ss((u - 0.1) / 0.5)
            return ch2_alpha(ch2_shift(cart_items, 620, 1000), a) if a > 0.01 else []

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.0, weight='white', size=0.8, ground=lambda x: 905,
                                   seed=43, L=40, speed=470)
        strip = ch2_strip(14.6, deposit=0.25)
        S.cam = ch2_keys([(0.0, (1.3, 760, 800)), (t_boats, (1.3, 900, 790)), (S.dur, (1.3, 1140, 780))])
        hud = ch2_hud_dyn(_hudcat(strip, cap), S.cam)
        S.dyn = lambda u: cart(u) + fall(u) + hud(u)
        S.night = A['night'] + 0.08
    return draw


def d3203_strongbox(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'strongbox', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=65, tod='grey', ash=0.0)
        cx, cy = A['chest']
        t_far = S.t(TM.w(32, 'far fewer'))
        cap = ch2_caption('what is missing', t_far, x=120, y=960, size=52, sub='after S. Tuck')
        strip = ch2_strip(14.7, deposit=0.26)
        S.cam = ch2_keys([(0.0, (1.1, cx, cy)), (S.dur, (1.55, cx, cy + 10))])
        hud = ch2_hud_dyn(_hudcat(strip, cap), S.cam)
        S.dyn = lambda u: hud(u)
        S.night = A['night'] + 0.1
    return draw


# =================================================================== p33: out by the gates
def d3301_gate(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'gate', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=71, tod='grey', ash=0.35)
        path = np.asarray(A['through'], float)
        bx0, by0, bx1, by1 = A['beyond']
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
        cast_ = [('townsman', 'bundle', 0.0), ('townswoman', 'lamp', 1.1), ('child', None, 1.6), ('old', None, 2.6),
                 ('townsman', 'lamp', 3.6), ('townswoman', 'bundle', 4.4), ('porter', 'bundle', 5.6)]
        figs = [(ch2_Fig(w, 'back', s=1.0, L=60 - j, held=h, mode='sil'), t) for j, (w, h, t) in enumerate(cast_)]
        mule = ch2_Mule(s=0.9, f=1, mode='sil', L=58)
        T_WALK = 6.5

        def at_path(k):
            s = d[-1] * k
            return np.interp(s, d, path[:, 0]), np.interp(s, d, path[:, 1])

        def walkers(u):
            out = []
            for (F, t0) in figs:
                k = (u - t0) / T_WALK
                if k <= 0 or k >= 1:
                    continue
                x, y = at_path(k)
                s = 1.45 * (1 - 0.78 * k)
                out += F.items(x + (30 if F.who == 'child' else 0), y, pose='walk', phase=u * 0.9, s=s,
                               a=1.0 - ss((k - 0.85) / 0.15))
            k = (u - 2.0) / T_WALK
            if 0 < k < 1:
                x, y = at_path(k)
                mm = mule.items(x - 120 * (1 - k), y, phase=u * 0.8)
                out += ch2_shift(mm, 0, 0, k=(1 - 0.78 * k) * 1.2, c=(x - 120 * (1 - k), y))
            return out

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.2, weight='white', size=0.9, ground=A['ground'],
                                   seed=45, L=70, speed=470)
        strip = ch2_strip(14.8, deposit=0.28)
        ax, ay = A['arch']
        S.cam = ch2_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.3, ax, ay - 230))])
        hud = ch2_hud_dyn(strip, S.cam)
        S.dyn = lambda u: walkers(u) + fall(u) + hud(u)
        S.night = A['night'] + 0.08
    return draw


def d3302_road(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'tombs', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=72, tod='grey', ash=0.4, x0=-200,
                          width=2900)
        (lx0, ly), (lx1, _) = A['lane']
        party = [('townsman', 'bundle', 0.0, 1.0), ('townswoman', 'lamp', -150, 0.97), ('child', None, -230, 1.03),
                 ('old', None, -360, 0.93), ('townsman', 'cushion', -470, 1.0), ('townswoman', 'basket', -600, 0.98),
                 ('porter', 'bundle', -760, 1.02)]
        figs = [(ch2_Fig(w, 'side', s=0.62, f=1, L=60 + j, held=h, mode='sil'), dx, sp) for j, (w, h, dx, sp) in enumerate(party)]
        mule = ch2_Mule(s=0.55, f=1, mode='sil', L=58)
        V = 95.0

        def walkers(u):
            out = []
            for (F, dx, sp) in figs:
                x = 1060 + dx + V * u * sp
                out += F.items(x, ly + 40, pose='walk', phase=u * 0.95 * sp + dx * 0.01)
            x = 1060 - 900 + V * u
            out += mule.items(x, ly + 40, phase=u * 0.8)
            return out

        def fall(u):
            return fx.pumice_items(u, (-200, -40, 2600, 1100), rate=1.4, weight='mixed', size=0.85, ground=lambda x: ly + 40,
                                   seed=47, L=70, speed=470)
        cap = ch2_caption('toward Nuceria and Stabiae', 0.3, x=120, y=985, size=50)
        strip = ch2_strip(14.9, deposit=0.3)
        # lateral track with the walkers, left to right
        S.cam = lambda u: (1.15, 760 + V * 0.95 * u, 640)
        hud = ch2_hud_dyn(_hudcat(strip, cap), S.cam)
        S.dyn = lambda u: walkers(u) + fall(u) + hud(u)
        S.night = A['night'] + 0.08
    return draw


def d3303_tracks(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-3.0, dur=1.0, seed=3)
        pts = m['pts']
        pr = m['proj']
        px, py = pts['pompeii']
        t_hour = S.t(TM.w(33, 'Every hour'))
        sk.on(50)
        cards.map_wind(sk, m, t0=-2.0, bearing=125, length=330, txt=None)
        routes = [[(14.485, 40.749), (14.53, 40.748), (14.58, 40.752), (14.64, 40.755)],      # east, toward Nuceria
                  [(14.485, 40.749), (14.49, 40.73), (14.487, 40.704), (14.47, 40.68)],       # south, to Stabiae
                  [(14.485, 40.749), (14.51, 40.72), (14.55, 40.69), (14.6, 40.66)]]         # south-east, inland
        sk.on(55)
        for j, R in enumerate(routes):
            cards.map_track(sk, m, [pr(*p) for p in R], t0=0.2 + 0.5 * j, dur=max(1.5, S.dur - 1.5), w=4.2)
        sk.on(70)
        sk.at(t_hour)
        cards._text(sk, 'every hour, further away', px + 40, py + 250, size=48, font='serif_i')

        def fan(u):
            return cards.map_fan(m, k=1.0, bearing=125, spread=34, length=520, L=45, dark=0.35)
        S.cam = cards.safe_cam(ch2_keys([(0.0, (1.6, px + 60, py + 40)), (S.dur, (1.2, px - 40, py + 60))]),
                               [cards.text_box_world('every hour, further away', px + 40, py + 250, size=48, font='serif_i')],
                               area=cards.SAFE)
        S.dyn = lambda u: fan(u)
    return draw


# =================================================================== p34: the two clocks come apart
def d3401_split(TM):
    def draw(S):
        sk = S.sk
        tmp = Sketch(5)
        tmp.at(-50)
        st = cards.clock_strip(tmp, 'full', t0=-50, dur=1.0, hour=15.0, deposit=0.3)
        its = at_time(tmp.items, 1e9)
        (ya0, ya1), (yb0, yb1) = st['lanes']
        mid = (ya1 + yb0) / 2
        X = st['x']
        def _y(it):
            return it[1]['y'] if it[0] == 't' else float(np.asarray(it[1], float)[:, 1].mean())
        upper = [it for it in its if _y(it) < mid]
        lower = [it for it in its if _y(it) >= mid]
        t_apart = S.t(TM.w(34, 'come apart'))
        mk = st['dyn']['marker']

        def dy(u):
            return 190 * ss((u - t_apart + 0.5) / 1.0)

        def strip(u):
            d_ = dy(u)
            return ch2_shift(upper, 0, -d_ * 0.4) + ch2_shift(lower, 0, d_ * 0.6)
        sk.on(80)
        sk.at(t_apart + 0.3)
        cards._text(sk, 'SEEN, from Misenum', 1030, ya1 - 76 + 52, size=50, font='serif_i')
        sk.at(t_apart + 0.6)
        cards._text(sk, 'GROUND, at Pompeii', 1030, yb0 + 114 - 48, size=50, font='serif_i')
        S.cam = ch2_keys([(0.0, (1.0, 960, 540)), (t_apart + 1.6, (1.05, 960, 520)), (S.dur, (1.12, 960, 640))])
        S.dyn = lambda u: strip(u)
    return draw


def d3402_boy(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'terrace', pre=True, seed=TERRACE_SEED, tod='noon')
        summit = A['summit']
        (sx0, sy0), (sx1, sy1) = A['sightline']
        t_km = S.t(TM.w(34, 'thirty kilometres'))
        t_cant = S.t(TM.w(34, 'he cannot see'))
        boy = ch2_Fig('boy', 'back', s=BOY['s'], L=68, held='scroll')
        col = ch2_column(summit, lambda u: 1.0, L=30, glow=0.85, **TERRACE_COL)
        # the ruled sight-line across the water, stopping short of the far shore
        stop = 0.86
        ex, ey = sx0 + (sx1 - sx0) * stop, sy0 + (sy1 - sy0) * stop
        sk.on(50)
        sk.at(0.6)
        sets.dashed(sk, np.array([(sx0, sy0), (ex, ey)]), dash=16, gap=10, w=2.6, a=0.9, dur=max(1.2, t_km - 0.6))
        sk.add(seg((ex - 10, ey + 14), (ex + 10, ey - 14)), w=2.6, dur=0.15)
        lab = ch2_note('30 km', t_km, 1000, 470, size=58)

        def veil(u):
            # under the cloud the far shore is hidden: what he cannot see
            a = ss((u - t_cant + 0.3) / 1.2)
            if a <= 0:
                return []
            P = np.array([(summit[0] + 40, 300), (1980, 260), (1980, 600), (summit[0] + 40, 600)])
            return [('w', smooth(*P, P[0]), DARK, 0.45 * a, 25)]
        S.cam = ch2_keys([(0.0, (1.2, sx0 + 40, sy0 - 40)), (t_km, (1.3, (sx0 + ex) / 2 + 60, (sy0 + ey) / 2 + 10)),
                          (S.dur, (1.22, ex + 20, ey + 10))])
        hud = ch2_hud_dyn(lab, S.cam)
        S.dyn = lambda u: col.items(u) + boy.items(BOY['x'], BOY['y']) + hud(u)
        S.night = A['night']
    return draw


def d3403_letters(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'two_letters', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=53)
        lx, ly = A['left']
        rx, ry = A['right']
        rows_l = list(A['rows_l'])
        rows_r = list(A['rows_r'])
        t0_ = 0.3
        t_pom = S.t(TM.w(34, 'the name Pompeii'))
        finds = [('Misenum', lx, rows_l[1]), ('Vesuvius', lx, rows_l[4]), ('Stabiae', rx, rows_r[2]), ('Misenum', rx, rows_r[7])]
        sk.on(60)
        n = len(finds)
        for j, (name, x, y) in enumerate(finds):
            t = t0_ + (t_pom - 1.2 - t0_) * j / n
            xx = x - 120 + 60 * (j % 2)
            sk.at(t)
            sk.add(seg((xx - 70, y + 12), (xx + 90, y + 12)), w=2.6, wob=0.3, dur=0.3)
            cards._text(sk, name, xx + 10, y - 26, size=40, font='serif_i')
        cards.blank_ring(sk, rx + 60, rows_r[9] - 10, r=80, t0=t_pom - 0.2, txt=None)
        lab = ch2_note('\u2018Pompeii\u2019: not once', t_pom + 0.3, 1350, 985, size=52)
        S.cam = ch2_keys([(0.0, (1.4, lx, rows_l[0] + 40)), ((t_pom - 1.2) * 0.5, (1.4, lx + 40, rows_l[6])),
                          (t_pom - 1.0, (1.35, rx, rows_r[5])), (t_pom + 0.4, (1.3, rx + 40, rows_r[8])),
                          (S.dur, (1.22, rx + 30, rows_r[8] - 10))])
        hud = ch2_hud_dyn(lab, S.cam)
        S.dyn = lambda u: hud(u)
    return draw


# =================================================================== p35: what he never sees; the admiral goes
def d3501_black(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='noon')
        summit = A['summit']
        col = ch2_column(summit, lambda u: 1.0, L=30, glow=0.8, h=600, scale=0.92, wind=1, spread=1.0, seed=3, fallout=0.9)
        t_never = S.t(TM.w(35, 'never sees'))

        rng = np.random.default_rng(35)
        streaks = [(summit[0] + 180 + 1500 * (j + rng.uniform(0, 1)) / 30, rng.uniform(40, 70), rng.uniform(0.85, 1.1))
                   for j in range(30)]

        def black(u):
            # what he cannot see: the ash falling out of the crown thickens into a dark curtain over the far shore
            a = ss((u - 0.4) / max(1.5, t_never - 0.4))
            if a <= 0:
                return []
            out = []
            for j, (x, w, kk) in enumerate(streaks):
                y0 = 170 + 30 * math.sin(j * 1.7)          # the tops start inside the crown (hidden behind it)
                for q, (fr, al) in enumerate(((1.0, 0.14), (0.85, 0.16), (0.7, 0.18), (0.55, 0.18))):
                    y1 = y0 + (820 - y0) * fr * kk + 30 * math.sin(u * 0.4 + j)
                    yy = np.linspace(y0, y1, 10)
                    tp = np.sqrt(np.clip(1 - ((yy - y0) / max(1, y1 - y0)) ** 3, 0, 1)) * 0.9 + 0.1
                    sh = (yy - y0) * 0.2
                    P = np.vstack([np.stack([x - w * tp + sh, yy], 1), np.stack([x + w * tp + sh, yy], 1)[::-1]])
                    out.append(('w', P, DARK, al * a, 25 + 0.01 * q))
            return out
        # tilt down from the cloud top into the black
        S.cam = ch2_keys([(0.0, (1.3, summit[0] + 420, 230)), (S.dur, (1.25, summit[0] + 520, 640))])
        S.dyn = lambda u: black(u) + col.items(u)
        S.night = A['night']
    return draw


def d3502_harbour(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'harbour', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, seed=47, tod='noon')
        qy = A['quay_y']
        bx, by = A['boat']
        summit = A['summit']
        t_look = S.t(TM.w(35, 'go and look'))
        t_aft = S.t(TM.w(35, 'middle of the afternoon'))
        sk.on(30)
        sk.at(-0.4)
        fx.ship_glyph(sk, bx + 80, by - 70, s=2.2, f=-1, kind='galley', sail=False, wash=True)
        col = ch2_column(summit, lambda u: 1.0, L=8, glow=0.7, h=320, scale=0.36, wind=1, spread=1.0, seed=3, fallout=0.6)
        ad = ch2_Fig('admiral', 'side', s=0.85, f=1, mode='sil', L=60)
        sailors = [ch2_Fig('sailor', 'side', s=0.8, f=-1, mode='sil', L=62, held='bundle'),
                   ch2_Fig('sailor', 'side', s=0.8, f=1, mode='sil', L=63)]

        def people(u):
            x = 260 + 105 * u
            out = ad.items(min(x, bx - 260), qy, pose='walk' if x < bx - 260 else 'point', phase=u * 0.8)
            out += sailors[0].items(bx - 80 - 40 * math.sin(u * 0.7), qy, pose='walk', phase=u)
            out += sailors[1].items(bx + 140, qy, pose='stand')     # no arm raised by the boat (Gemini Dec 17: stiff arm)
            return out

        def ochre(u):
            a = ss((u - t_look) / max(1.0, S.dur - t_look))
            return [('w', np.array([(-60, -60), (1980, -60), (1980, 1140), (-60, 1140)]), DUSK, 0.32 * a, 3)] if a > 0 else []
        strip = ch2_strip(15.0, deposit=0.35)
        cap = ch2_caption('about 3 pm', t_aft, x=1800, y=985, size=50, anchor='rm')
        S.cam = ch2_keys([(0.0, (1.3, 520, 700)), (S.dur, (1.2, bx - 260, 640))])
        hud = ch2_hud_dyn(_hudcat(strip, cap), S.cam)
        S.dyn = lambda u: ochre(u) + col.items(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== the chapter
def shots(TM):
    W_ = lambda k, ph: _cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(22), 'II'),
        Shot(TM.card_end(22), d2201_roman_day(TM), name='2201 the Roman day: hora septima', seed=221),
        Shot(TM.sent_end(22, 1), d2202_terrace(TM), name='2202 the terrace: she notices the cloud', seed=222),
        Shot(TM.ps(23) - 0.3, d2301_colonnade(TM), name='2301 the colonnade: his day as usual', seed=231),
        Shot(W_(23, 'and climbs'), d2303_upper(TM), name='2303 he climbs for a better view', seed=233),
        Shot(TM.ps(24) - 0.3, d2401_ridges(TM), name='2401 which mountain?', seed=241),
        Shot(TM.sent_end(24, 1), d2402_letter(TM), name='2402 the letter, and Melmoth 1746', seed=242),
        Shot(TM.ps(25) - 0.3, d2501_quote(TM), name='2501 quote: a trunk ... branches', seed=251),
        Shot(TM.sent_end(25, 1), d2502_pine(TM), name='2502 the umbrella pine', seed=252),
        Shot(TM.sent_end(26, 1), d2601_section(TM), name='2601 what the ground says: the jet', seed=261),
        Shot(W_(26, 'and rising'), d2602_scale(TM), name='2602 nearly 30 km; the mountain, 1 km', seed=262),
        Shot(TM.sent_end(27, 1), d2701_spread(TM), name='2701 the top spreads; the winds decide', seed=271),
        Shot(TM.ps(28) - 0.3, d2801_map(TM), name='2801 map: south-east; a dusting; directly under', seed=281),
        Shot(TM.ps(29) - 0.3, d2901_street(TM), name='2901 the daylight goes first; stones begin', seed=291),
        Shot(W_(29, 'white pumice'), d2903_hand(TM), name='2903 white pumice, peas, walnuts', seed=293),
        Shot(W_(29, 'with now and then'), d2904_awning(TM), name='2904 a heavy lump of rock', seed=294),
        Shot(TM.ps(30) - 0.3, d3001_gauge(TM), name='3001 about 15 cm an hour', seed=301),
        Shot(W_(30, 'filling gutters'), d3002_section(TM), name='3002 gutters, roofs, doors', seed=302),
        Shot(W_(30, 'and nobody'), d3003_strip(TM), name='3003 nobody knows how long', seed=303),
        Shot(TM.ps(31) - 0.3, d3101_atrium(TM), name='3101 a cushion or a pan', seed=311),
        Shot(W_(31, 'do you leave'), d3102_threshold(TM), name='3102 leave now, or wait?', seed=312),
        Shot(TM.sent_end(32, 1), d3201_stable(TM), name='3201 stables with no animals', seed=321),
        Shot(W_(32, 'carts gone'), d3202_landing(TM), name='3202 carts gone, boats gone from the shore', seed=322),
        Shot(W_(32, 'strongboxes'), d3203_strongbox(TM), name='3203 strongboxes emptied', seed=323),
        Shot(TM.ps(33) - 0.3, d3301_gate(TM), name='3301 out by the gates', seed=331),
        Shot(W_(33, 'toward Nuceria'), d3302_road(TM), name='3302 the road of tombs', seed=332),
        Shot(TM.sent_end(33, 1), d3303_tracks(TM), name='3303 every hour further away', seed=333),
        Shot(TM.ps(34) - 0.3, d3401_split(TM), name='3401 the two clocks come apart', seed=341),
        Shot(TM.sent_end(34, 1), d3402_boy(TM), name='3402 the boy: a cloud, 30 km away', seed=342),
        Shot(W_(34, 'and in two long'), d3403_letters(TM), name='3403 two letters: Pompeii, not once', seed=343),
        Shot(TM.ps(35) - 0.3, d3501_black(TM), name='3501 what he never sees', seed=351),
        Shot(W_(35, 'but one member'), d3502_harbour(TM), name='3502 one of his family goes to look', seed=352),
    ]

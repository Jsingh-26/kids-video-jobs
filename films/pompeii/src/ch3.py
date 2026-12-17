"""Lost Worlds film 1 (Pompeii): CHAPTER III "The Admiral Sails Toward It" (about 3 pm to midnight), voice parts
p36-p50, with the mid-film re-hook (p49).

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.
Cuts fall on sentence ends or clause joins, never inside a phrase. Light: ochre dusk on paper (p36-p47), then night.

Shots (script 5e 097-138; the order follows the words, so 099 comes before 097):
  HOUR III  cards.hour_shot at TM.card_start(36)
  3601 p36  the upper terrace: the heavy man from behind at the rail, breathing hard after the steps, the column over
            the bay; PLINY THE ELDER / in his middle fifties (099)
  3602 p36  ('He has written') his shelves: 37 of the pigeonholes are ticked one after another; 'Natural History' /
            '37 books' (097)
  3603 p36  ('and a strange cloud') an open scroll: a fish, a plant, a star, a mine in the margin, then the cloud (098)
  3701 p37  the harbour: a light galley run out on the slip, sailors pushing (100)
  3702 p37  ('and he offers') the terrace table: the admiral half turns and holds out a hand toward the harbour; the
            boy stays at his tablet (101)
  3703 p37  ('The nephew') the tablet close: a set exercise in a firmer hand at the top; the boy's hand stays; SEEN;
            'he would rather get on with his work' (our paraphrase) (102)
  3801 p38  the house door: a runner comes up the path with folded tablets as the admiral steps out (103)
  3802 p38  ('It is from') the tablets open in two heavy hands: a few ruled lines; 'from RECTINA' (104)
  3803 p38  ('whose villa') the bay map: a villa mark at the foot of the mountain; the land roads behind it struck out;
            an arrow out to sea: 'no way out but by sea' (105)
  3901 p39  the harbour: the small boat is left; a big hull runs down a slip (106)
  3902 p39  ('What began') one warship drawn large, the oars swinging together; 'quadriremes of the Misenum fleet' (107)
  3903 p39  ('meaning to bring') the map: four ship marks leave Misenum; small villa marks tick along the shore (108)
  4001 p40  the bay at dusk: the warships pull toward the column; small boats pass them the other way (109)
  4002 p40  ('His nephew says') on deck from the stern: he points at the cloud, a secretary writes; SEEN (110)
  4101 p41  the clock strip full: the marker runs on, the lower lane lights; GROUND about 5 to 6 pm (111)
  4102 p41  ('In Pompeii') the house front: the pale layer past a walker's knee, past the half-metre tick (112)
  4103 p41  ('and the first roofs') a roof beam from below: dust sifts down; a hairline crack runs along it (113)
  4201 p42  the deck: fine grey ash comes down over the deck and the rowers' backs (114)
  4202 p42  ('then pumice') the planks close: pumice bounces, a black cracked stone lands and rolls; a sailor shields
            his head; SEEN; 'blackened stones' (our paraphrase) (115)
  4203 p42  ('Then the water') over the bow: the water pales over a new bank, the shore a broken grey line; push
            forward and stop dead; 'shallows' / 'shore blocked' (116)
  4301 p43  the stern: the helmsman turns and points back the way they came; the admiral's back (117)
  4302 p43  ('His answer') the quoted line: FORTES FORTVNA IVVAT: POMPONIANVM PETE above, the Melmoth English lettered
            as it is spoken (118)
  4401 p44  the map, one take: the course swings south to STABIAE; the wind arrow lies along it 'in, not out'; the
            villa mark under the mountain greys over: RECTINA (119-121)
  4501 p45  the folded tablets on the doorstep where they were put down (122)
  4502 p45  ('Nobody knows') a ringed blank: 'not known'; faint dotted figures come and go round it (123)
  4601 p46  Stabiae at dusk: loaded ships at anchor, their pennants blown inshore; STABIAE (124)
  4602 p46  ('The admiral embraces') two small silhouettes meet on the sand; POMPONIANUS (125)
  4603 p46  ('and asks') the bath door: the heavy figure walks through the steam; the door closes (126)
  4701 p47  the dining room, lamp-lit: he reclines and raises his cup; the others sit upright, facing the window
            (127-128)
  4702 p47  ('It is a performance') the servants crowd the doorway, watching him; SEEN, as told to his nephew (129)
  4801 p48  the window at night: ember patches flare and spread on the black slope (130)
  4802 p48  ('He tells them') his hand waves it away; a farm bonfire and an empty hut are sketched and fade (131)
  4803 p48  ('then he goes') the bedroom door across the courtyard: servants with a lamp; the snoring (132)
  4901 p49  RE-HOOK: the clock strip full frame: both lanes inked to nearly midnight; 11 hours gone, about 7 to come;
            then a slow travel into the blank (133)
  4902 p49  ('and almost everyone') the town plan: most dots have gone out of the gates; those left are solid ink:
            still alive (134)
  5001 p50  Herculaneum at night: lamps in the windows, hardly any ash; almost untouched (136)
  5002 p50  ('If the day') the road of tombs: people walk out with lamps through the falling stones (135, 137)
  5003 p50  ('what turns it') the column at night, ember at the base, lightning; long tilt up (138)

The two-clock strip (top, cards.clock_strip) runs over Misenum (3601, 3701, 3702, 3801, 3901, 4501), every
Pompeii scene (4102, 4103, 5002), the ship once the stones fall (4202, 4203, 4301), Stabiae (4601-4702, 4803) and
Herculaneum (5001); the desks, cards, maps, the window close-ups and the sky shots keep the whole frame. Helpers (prefixed
c3_) are shared with ch4.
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
from pal import (ASH, OLIVE, SEA, STONE, UMBERW, LINEN, PUMICE_W, PUMICE_G, DARK, OCHRE, WOOD, TERRA, SURGE, DUSK,
                 PLASTER, HULL)

TERRACE_SEED = 11
TERRACE_COL = dict(h=430, scale=0.46, wind=1, spread=1.0, seed=3)
DOOR_SEED = 37
HARBOUR_SEED = 47


# =================================================================== helpers (c3_, shared with ch4)
def c3_clamp(z, cx, cy):
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def c3_keys(keys, clamp=True):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys (kept inside the drawing unless clamp=False)"""
    if not clamp:
        return lambda u: env(u, keys)
    return lambda u: c3_clamp(*env(u, keys))


def c3_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def c3_shift(items, dx=0.0, dy=0.0, k=1.0, c=(0.0, 0.0), ky=None):
    c = np.asarray(c, float)
    ky = k if ky is None else ky
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1])
            p['x'] = float((p['x'] - c[0]) * k + c[0] + dx)
            p['y'] = float((p['y'] - c[1]) * ky + c[1] + dy)
            p['size'] = p['size'] * k
            out.append(('t', p) + tuple(it[2:]))
            continue
        P = (np.asarray(it[1], float) - c) * (k, ky) + c + (dx, dy)
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], P, it[2] * (k ** 0.6)) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def c3_rot(items, c, ang):
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
            continue
        out.append((it[0], ink2.rot(np.asarray(it[1], float), c, ang)) + tuple(it[2:]))
    return out


def c3_alpha(items, a):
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


def c3_layer(items, L):
    if not items:
        return []
    lo = min(it[-1] for it in items)
    return [it[:-1] + (L + (it[-1] - lo),) for it in items]


def c3_hud(fn, seed=3, layer=300):
    """timed items drawn by fn(sk) in SCREEN coordinates (a seal, a caption, the strip)"""
    sk = Sketch(seed)
    sk.at(0.0)
    sk.on(layer)
    fn(sk)
    return myth.soften_fades(sk.items)


def c3_scr(items, cam):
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


def c3_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u carried into the world for the camera at u"""
    def dyn(u):
        return c3_scr(at_time(items, u), cam(u) if callable(cam) else cam)
    return dyn


def c3_cat(*parts):
    out = []
    for p in parts:
        out += p
    return out


class c3_Fig:
    """a cast figure as dynamic items, cached per (pose, quantised phase, mode); sy squashes it vertically about the
    feet (breathing)"""

    def __init__(self, who, view='back', s=1.0, f=1, mode='wash', L=60, held=None, nph=12, **kw):
        self.who, self.view, self.s, self.f, self.mode, self.L, self.held, self.nph, self.kw = \
            who, view, s, f, mode, L, held, nph, kw
        self._c = {}
        self._F = {}

    def fig(self, pose='stand', phase=0.0):
        q = int(round((phase % 1.0) * self.nph)) % self.nph if pose in ('walk', 'run', 'climb') else 0
        key = (pose, q)
        if key not in self._F:
            self._F[key] = cast.figure(self.who, pose, view=self.view, phase=q / self.nph, held=self.held, **self.kw)
        return self._F[key], q

    def items(self, x, y, pose='stand', phase=0.0, s=None, a=1.0, f=None, mode=None, sy=1.0, L=None):
        F, q = self.fig(pose, phase)
        md = self.mode if mode is None else mode
        key = (pose, q, md)
        if key not in self._c:
            self._c[key] = cast.figure_items(F, 0.0, 0.0, 1.0, 1, md, self.L)
        s = self.s if s is None else s
        f = self.f if f is None else f
        out = []
        for it in self._c[key]:
            P = np.asarray(it[1], float) * (f * s, s * sy) + (x, y)
            if it[0] in ('s', 'r', 'p'):
                out.append((it[0], P, max(0.8, it[2] * s ** 0.5)) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        if L is not None:
            out = c3_layer(out, L)
        return c3_alpha(out, a) if a < 0.999 else out

    def anchor(self, name, x, y, pose='stand', phase=0.0, s=None, f=None):
        F, _ = self.fig(pose, phase)
        return cast.anchor(F, name, x, y, self.s if s is None else s, self.f if f is None else f)


class c3_Column:
    """the eruption column as dynamic items: k(u) its growth; kw_fun(u) -> extra keyword args (collapse, sag ...);
    cached by quantised time (8 a second)"""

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


def c3_inside(cam, box, pad=0.0):
    """a camera kept inside a drawn panel (x0, y0, x1, y1): wherever the view is smaller than the panel it may not
    show past its edges; where it is larger it stays centred on it"""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad

    def f(u):
        z, cx, cy = map(float, cam(u) if callable(cam) else cam)
        hw, hh = 960.0 / z, 540.0 / z
        cx = min(max(cx, x0 + hw), x1 - hw) if x1 - x0 >= 2 * hw else (x0 + x1) / 2
        cy = min(max(cy, y0 + hh), y1 - hh) if y1 - y0 >= 2 * hh else (y0 + y1) / 2
        return (z, cx, cy)
    return f


def c3_clip_panel(items, panel, inset=3):
    """filled/washed polygons cut to a map panel"""
    from shapely.geometry import Polygon as _Poly
    px0, py0, px1, py1 = panel
    pan = _Poly([(px0 + inset, py0 + inset), (px1 - inset, py0 + inset), (px1 - inset, py1 - inset), (px0 + inset, py1 - inset)])
    out = []
    for it in items:
        if it[0] not in ('w', 'f', 'k'):
            out.append(it)
            continue
        g = _Poly(it[1]).buffer(0).intersection(pan)
        for q in (list(g.geoms) if hasattr(g, 'geoms') else [g]):
            if hasattr(q, 'exterior') and q.area > 4:
                out.append((it[0], np.asarray(q.exterior.coords)) + tuple(it[2:]))
    return out


def c3_dep(metres):
    """the GROUND lane's doorstep icon fill (0..1) for a deposit in metres"""
    return min(1.0, metres / 1.5)


def c3_strip(hour, metres=0.0, night=False, lanes=('terrace', 'doorstep')):
    """the two-clock strip along the top edge, already in place (screen space)"""
    return c3_hud(lambda s_: cards.clock_strip(s_, 'top', t0=-2.0, dur=0.3, hour=hour, deposit=c3_dep(metres),
                                               night=night, lanes=lanes), seed=12, layer=290)


def c3_seal(kind, t0, x=1690, y=880, r=88, ang=-0.08, note=None):
    return c3_hud(lambda s_: cards.seal(s_, kind, x=x, y=y, r=r, t0=t0, ang=ang, note=note), seed=7)


def c3_caption(txt, t0, x=120, y=985, size=48, sub=None, lift=0.0, anchor='lm', dur=0.5):
    return c3_hud(lambda s_: cards.caption(s_, txt, x=x, y=y, size=size, t0=t0, dur=dur, sub=sub, lift=lift,
                                           anchor=anchor))


def c3_note(txt, t0, x, y, size=50, font='serif_i', a=1.0, anchor='mm', halo=True, dur=0.5, sub=None):
    """a lettered note in screen space on a soft paper patch (reads over any picture); sub: a smaller second line"""
    def fn(s_):
        s_.at(t0)
        if halo:
            w = cards.tw(txt, size, font)
            if sub:
                w = max(w, cards.tw(sub, 40, 'serif_i'))
            xa = x - w / 2 if anchor[0] == 'm' else (x if anchor[0] == 'l' else x - w)
            yb = y + size * 0.7 + (52 if sub else 0)
            s_.occ(cards._rect(xa - 26, y - size * 0.8, xa + w + 26, yb), dur=0.2)
            s_.wash(cards._rect(xa - 26, y - size * 0.8, xa + w + 26, yb), (236, 226, 204), 0.55, dur=0.3)
        cards._text(s_, txt, x, y, size=size, font=font, anchor=anchor, a=a, dur=dur)
        if sub:
            s_.at(t0 + 0.3)
            cards._text(s_, sub, x, y + 52, size=40, font='serif_i', anchor=anchor, a=0.9, dur=0.4)
    return c3_hud(fn, seed=9)


def c3_wash_all(col, a, L=3):
    return [('w', np.array([(-200, -200), (2120, -200), (2120, 1280), (-200, 1280)]), col, a, L)]


def c3_deposit(x0, x1, gy, ppm, L=24, seed=5, col=PUMICE_W, edge_a=0.8, base=0.0):
    """a pumice layer as dynamic items: items(m) = the layer from `base` metres up to m metres on a ground at gy"""
    rng = np.random.default_rng(seed)
    dots = [(rng.uniform(x0, x1), rng.uniform(0, 2.6), rng.uniform(2.5, 6.0)) for _ in range(int((x1 - x0) / 6))]

    def items(m, u=0.0):
        if m <= base + 0.002:
            return []
        xs = np.linspace(x0, x1, 40)
        top = gy - m * ppm + 3 * np.sin(xs * 0.03 + seed)
        bot = gy - base * ppm
        P = np.vstack([np.stack([xs, top], 1), [(x1, bot + 6), (x0, bot + 6)]])
        out = [('f', P, 1.0, L), ('w', P, col, 0.95, L), ('w', P, PUMICE_G, 0.2, L + 0.01),
               ('s', np.stack([xs, top], 1), 1.8, edge_a, L + 0.02)]
        for (x, mm, r) in dots:
            if base < mm < m - 0.02:
                out.append(('s', ell(x, gy - mm * ppm, r, r * 0.8, 0, 8), 0.9, 0.45, L + 0.02))
        return out
    return items


def c3_tablets(sk, x, y, s=1.0, open_=True, rows=4, a=0.95):
    """a pair of hinged wax tablets (open: two leaves side by side; closed: one leaf with a cord)"""
    w, h = 170 * s, 120 * s
    leaves = [(x - w - 4 * s, x - 4 * s), (x + 4 * s, x + w + 4 * s)] if open_ else [(x - w / 2, x + w / 2)]
    for (a0, a1) in leaves:
        P = cards._rect(a0, y - h / 2, a1, y + h / 2)
        sk.occ(P)
        sets.pen(sk, sets.closed(P), 2.4 * s ** 0.5, a=a)
        sets.wash(sk, P, WOOD, 0.6)
        inner = cards._rect(a0 + 12 * s, y - h / 2 + 12 * s, a1 - 12 * s, y + h / 2 - 12 * s)
        sets.wash(sk, inner, DARK, 0.55)
        sets.ln(sk, sets.closed(inner), w=1.2, a=0.7)
        if open_:
            for r in range(rows):
                yy = y - h / 2 + 30 * s + r * (h - 50 * s) / max(1, rows - 1)
                xa = a0 + 22 * s
                xb = a1 - 22 * s - (40 * s if r == rows - 1 else 0)
                pts = [(xx, yy + 2.0 * s * math.sin(xx * 0.4)) for xx in np.linspace(xa, xb, 18)]
                sk.pale(np.array(pts), w=1.2, a=0.85, wob=0.2)
    if open_:
        for yy in (y - h * 0.25, y + h * 0.25):
            sk.add(ell(x, yy, 6 * s, 6 * s, 0, 8), w=1.4, a=0.8)
    else:
        sk.add(smooth((x - w / 2 - 10, y - 8), (x, y + 4), (x + w / 2 + 14, y - 6), (x + w / 2 + 40, y + 20)), w=1.6, a=0.8)


def c3_villa(sk, x, y, s=1.0, a=0.95):
    """a tiny villa mark for maps (a block with a roof)"""
    sk.occ(cards._rect(x - 12 * s, y - 10 * s, x + 12 * s, y + 6 * s), dur=0.05)
    sk.add(sets.closed(cards._rect(x - 11 * s, y - 8 * s, x + 11 * s, y + 6 * s)), w=1.6, a=a, wob=0.1, dur=0.08)
    sk.add(poly((x - 14 * s, y - 8 * s), (x, y - 18 * s), (x + 14 * s, y - 8 * s)), w=1.6, a=a, wob=0.1, dur=0.08)
    sk.wash(cards._rect(x - 11 * s, y - 8 * s, x + 11 * s, y + 6 * s), PLASTER, 0.7, dur=0.1)


def _cut(TM, k, phrase):
    return TM.w(k, phrase) - 0.15


# =================================================================== p36: the most curious man
def d3601_rail(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'upper', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=43, tod='dusk')
        summit = A['summit']
        st = np.asarray(A['steps'], float)
        top = st[-1]
        t_name = S.t(TM.w(36, 'Pliny the Elder'))
        t_heavy = S.t(TM.w(36, 'heavy'))
        t_cur = S.t(TM.w(36, 'most curious'))
        ad = c3_Fig('admiral', 'back', s=1.0, L=60)
        X_AD, Y_AD = top[0] - 10, top[1] + 6
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=0.85, h=300, scale=0.4, wind=1, spread=1.0, seed=3)

        def man(u):
            # shoulders heaving after the steps: a slow breath that calms over the shot
            br = 0.016 * math.sin(u * 2.6) * (1.0 - 0.5 * ss(u / max(1.0, S.dur)))
            pose = 'stand' if u < t_cur else 'turn'
            return ad.items(X_AD, Y_AD, pose=pose, sy=1.0 + br)
        name = c3_caption('PLINY THE ELDER', t_name + 0.3, x=120, y=960, size=50, sub='in his middle fifties')
        strip = c3_strip(15.05, 0.5)
        # slow push in on his back and the column beyond
        S.cam = c3_keys([(0.0, (1.15, X_AD + 40, Y_AD - 300)), (t_heavy, (1.3, X_AD + 60, Y_AD - 330)),
                         (S.dur, (1.55, (X_AD + summit[0]) / 2 + 20, Y_AD - 330))])
        hud = c3_hud_dyn(c3_cat(strip, name), S.cam)
        S.dyn = lambda u: col.items(u) + man(u) + hud(u)
        S.night = A['night']
    return draw


def d3602_shelves(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'shelves', t0=-1.0, pre=False, dur=1.3, ink_from=0.6, seed=54)
        holes = np.asarray(A['holes'], float)
        t_enc = S.t(TM.w(36, 'an encyclopedia'))
        t_37 = S.t(TM.w(36, 'thirty-seven books'))
        t_end = S.t(TM.we(36, 'thirty-seven books'))
        # the order the ticks go in: row by row, left to right (the reading order of the shelves)
        order = sorted(range(len(holes)), key=lambda i: (round(holes[i][1] / 40), holes[i][0]))[:37]
        T0, T1 = max(0.3, t_enc - 0.4), max(t_enc + 1.0, t_end - 0.2)
        sk.on(40)
        for j, i in enumerate(order):
            x, y = holes[i]
            sk.at(T0 + (T1 - T0) * j / 37)
            # a label tag hung on the roll and a tick on it
            tag = cards._rect(x - 34, y + 30, x + 34, y + 58)
            sk.occ(tag, dur=0.05)
            sk.wash(tag, LINEN, 0.9, dur=0.08)
            sk.add(sets.closed(tag), w=1.4, a=0.85, wob=0.1, dur=0.06)
            sk.add(smooth((x - 14, y + 44), (x - 4, y + 52), (x + 16, y + 34)), w=2.6, a=0.95, wob=0.2, dur=0.1)
        lab1 = c3_note('Natural History', t_enc + 0.2, 960, 120, size=58, font='serif_i')
        lab2 = c3_note('37 books', t_37 + 0.2, 960, 980, size=58, font='serif_i')
        # a long pan across the shelves, following the ticks
        hy = [holes[i][1] for i in order]
        S.cam = c3_keys([(0.0, (1.55, 640, hy[0] + 40)), (T0 + (T1 - T0) * 0.3, (1.5, 1200, hy[11] + 40)),
                         (T0 + (T1 - T0) * 0.7, (1.4, 900, (hy[20] + hy[30]) / 2 + 30)), (T1, (1.12, 960, 540)),
                         (S.dur, (1.06, 960, 540))])
        hud = c3_hud_dyn(c3_cat(lab1, lab2), S.cam)
        S.dyn = hud
        S.night = A['night']
    return draw


def d3603_scroll(TM):
    """an open scroll of his: the right-hand column is pictures, not words: a fish, a plant, a star, a mine; on
    'a strange cloud' the last space gets a cloud (a trunk spreading into branches), ringed on 'his subject'"""
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'scroll', pre=True, seed=55)
        x0, y0, x1, y1 = A['sheet']
        t_cloud = S.t(TM.w(36, 'a strange cloud'))
        t_subj = S.t(TM.w(36, 'his subject'))
        # the picture column: clear the written lines there (the sheet's own colour) and rule it off
        X0, X1, Y0, Y1 = 1000, 1450, 588, 940
        sk.on(30)
        sk.at(-5)
        sk.occ(cards._rect(X0, Y0, X1, Y1), dur=0.05)
        sk.wash(cards._rect(X0, Y0, X1, Y1), (236, 222, 192), 0.95, dur=0.05)
        sk.add(seg((X0 - 6, Y0 + 6), (X0 - 6, Y1 - 6)), w=1.2, a=0.6, dur=0.05)
        cells = [(1075, 690), (1225, 690), (1375, 690), (1075, 850), (1225, 850), (1375, 850)]
        sk.on(40)
        _margin_drawings_row(sk, [c[0] for c in cells[:4]], 0.0, 0.0, gap=0.0, ys=[c[1] for c in cells[:4]], t0s=(-5, -5, -5, -5))
        # the cloud, drawn in the last cell as it is named
        cx, cy = cells[5]
        sk.at(t_cloud + 0.15)
        sk.add(smooth((cx - 6, cy + 62), (cx - 5, cy + 20), (cx - 10, cy - 12), (cx - 44, cy - 34), (cx - 74, cy - 30)), w=2.0, dur=0.35)
        sk.add(smooth((cx + 6, cy + 62), (cx + 5, cy + 20), (cx + 12, cy - 12), (cx + 50, cy - 32), (cx + 80, cy - 24)), w=2.0, dur=0.35)
        for j in range(5):
            sk.add(arc(cx - 64 + j * 32, cy - 40, 22, 15, 180, 360, 10), w=1.8, dur=0.08)
        sk.add(seg((cx - 60, cy + 64), (cx + 60, cy + 64)), w=1.6, dur=0.1)
        sk.at(t_subj)
        sk.add(ell(cx, cy + 4, 96, 92, 200, 14), w=2.6, wob=0.8, dur=0.5)
        # slide across the drawings, settle on the cloud
        S.cam = c3_keys([(0.0, (1.75, 1150, 720)), (t_cloud - 0.2, (1.7, 1260, 760)), (S.dur, (1.85, cx - 30, cy - 10))])
        S.night = A['night']
    return draw


def _margin_drawings_row(sk, xs, y, t0, gap=0.3, ys=None, t0s=None):
    """four small sketches: fish, plant, star, mine (at xs, each at ys[i] or y; inked at t0s[i] or t0 + i * gap)"""
    ys = ys or [y] * 4
    t0s = t0s or [t0 + i * gap for i in range(4)]
    (fx_, px_, sx_, mx), (fy, py, sy, my) = xs, ys
    sk.at(t0s[0])
    sk.add(smooth((fx_ - 60, fy), (fx_ - 20, fy - 22), (fx_ + 30, fy - 10), (fx_ + 50, fy), (fx_ + 30, fy + 10),
                  (fx_ - 20, fy + 22), (fx_ - 60, fy)), w=2.0, wob=0.3, dur=0.25)
    sk.add(poly((fx_ + 48, fy), (fx_ + 76, fy - 18), (fx_ + 70, fy), (fx_ + 76, fy + 18), (fx_ + 48, fy)), w=1.8, dur=0.12)
    sk.add(ell(fx_ - 40, fy - 4, 3, 3, 0, 6), w=1.6, dur=0.05)
    for j in range(3):
        sk.add(arc(fx_ - 4 + j * 14, fy, 6, 14, 300, 420, 6), w=1.0, a=0.7, dur=0.03)
    sk.at(t0s[1])
    sk.add(smooth((px_, py + 56), (px_ + 4, py + 10), (px_ - 2, py - 54)), w=1.8, dur=0.2)
    for j, sg in enumerate((-1, 1, -1, 1)):
        yy = py + 32 - j * 24
        sk.add(smooth((px_, yy), (px_ + sg * 22, yy - 14), (px_ + sg * 40, yy - 6), (px_ + sg * 22, yy + 2), (px_, yy)), w=1.4, dur=0.08)
    sk.at(t0s[2])
    pts = [(sx_ + math.sin(math.radians(a)) * (38 if j % 2 == 0 else 15), sy - math.cos(math.radians(a)) * (38 if j % 2 == 0 else 15))
           for j, a in enumerate(range(0, 361, 36))]
    sk.add(np.array(pts), w=1.8, dur=0.25)
    sk.at(t0s[3])
    sk.add(seg((mx - 50, my - 40), (mx + 50, my - 40)), w=1.8, dur=0.08)
    sk.add(seg((mx - 16, my - 40), (mx - 16, my + 50)), w=1.6, dur=0.08)
    sk.add(seg((mx + 16, my - 40), (mx + 16, my + 50)), w=1.6, dur=0.08)
    for j in range(4):
        sk.add(seg((mx - 16, my - 24 + j * 20), (mx + 16, my - 24 + j * 20)), w=1.0, dur=0.03)
    sk.add(seg((mx + 34, my - 40), (mx + 34, my + 10)), w=1.0, dur=0.05)
    sk.add(sets.closed(cards._rect(mx + 26, my + 10, mx + 42, my + 24)), w=1.2, dur=0.05)


# =================================================================== p37: a fast boat; the nephew stays
def d3701_boat(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'harbour', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=HARBOUR_SEED, tod='dusk')
        qy = A['quay_y']
        bx, by = A['boat']
        summit = A['summit']
        slips = np.asarray(A['slips'], float)
        t_ready = S.t(TM.w(37, 'made ready'))
        gal = c3_static(lambda s_: (s_.on(30), fx.ship_glyph(s_, 0, 0, s=2.4, f=-1, kind='galley', sail=False, wash=True)))
        col = c3_Column(summit, lambda u: 1.0, L=8, glow=0.7, h=320, scale=0.36, wind=1, spread=1.0, seed=3, fallout=0.6)
        sail = [c3_Fig('sailor', 'side', s=0.8, f=-1, mode='sil', L=62 + j, held=h) for j, h in enumerate((None, 'bundle', None))]
        poses = ('push', 'carry', 'pass_up')
        # the galley slides off its slip into the harbour water (run out): from the slip's foot to the boat point
        sx, sy = slips[-1][0] + 60, qy - 30
        ex, ey = bx + 60, by - 60
        T = max(2.0, t_ready + 1.5)

        def boat(u):
            k = ss(u / T)
            x, y = sx + (ex - sx) * k, sy + (ey - sy) * k - 12 * math.sin(math.pi * k)
            out = c3_shift(gal, x, y)
            out += c3_layer([('s', arc(x + 30, y + 6, 120 + 40 * k, 14, 200, 340, 12), 1.2, 0.5 * k, 31)], 31)
            for j, F in enumerate(sail):
                px = x + 250 + j * 120 - 60 * k + (40 * math.sin(u * 0.8) if j == 1 else 0)
                out += F.items(px, qy, pose=poses[j] if k < 0.95 or j == 1 else 'stand', phase=u)
            return out
        strip = c3_strip(15.15, 0.5)
        # track along the hull as it runs out
        S.cam = c3_keys([(0.0, (1.25, sx + 300, 650)), (T, (1.2, ex + 100, 640)), (S.dur, (1.18, ex + 120, 630))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: col.items(u) + boat(u) + hud(u)
        S.night = A['night']
    return draw


def d3702_offer(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'terrace', pre=True, seed=TERRACE_SEED, tod='dusk')
        summit = A['summit']
        import ch0
        tb = ch0.ch0_boy_at_table(sk, layer=50, t0=-50.0)
        bx, by = tb['seat']
        t_off = S.t(TM.w(37, 'he offers'))
        t_place = S.t(TM.w(37, 'a place'))
        boy = c3_Fig('boy', 'back', s=1.18, L=68)
        ad = c3_Fig('admiral', 'back', s=1.36, L=62)
        AX, AY = 760, 1070
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=0.85, **TERRACE_COL)

        def people(u):
            pose = 'stand' if u < t_off - 0.2 else ('turn' if u < t_place - 0.1 else 'hand_out')
            return ad.items(AX, AY, pose=pose) + boy.items(bx, by, pose='seated_write')
        strip = c3_strip(15.2, 0.5)
        # drift from the open hand to the boy's back
        S.cam = c3_keys([(0.0, (1.12, AX + 120, 640)), (t_place, (1.16, AX + 260, 650)), (S.dur, (1.3, bx + 60, 700))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: col.items(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


def d3703_tablet(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'tablet', pre=True, seed=56)
        tx, ty = A['tablet']
        t_set = S.t(TM.w(37, 'been set'))
        t_says = S.t(TM.w(37, 'says he'))
        # the exercise set at the top in another, firmer hand: thick, upright strokes
        sk.on(40)
        sk.at(max(0.2, t_set - 0.2))
        x0 = tx - 150
        for j in range(9):
            xx = x0 + j * 30
            sk.pale(seg((xx, ty - 70), (xx + 4, ty - 40)), w=3.0, a=0.95, wob=0.2, dur=0.08)
            if j % 3 == 1:
                sk.pale(seg((xx - 8, ty - 56), (xx + 14, ty - 56)), w=2.6, a=0.9, wob=0.2, dur=0.05)
        hand = c3_static(lambda s_: (s_.on(60), cast.big_hand(s_, 0, 0, s=0.9, pose='write', dressing='young',
                                                             tool='stylus', ang=-0.2)))

        def hand_dyn(u):
            # the hand writes a few small strokes under the exercise, then stays still
            k = ss(u / 0.7)
            wr = min(1.0, max(0.0, u / max(1.0, t_says)))
            x = tx - 150 + 200 * wr
            y = ty - 6 + 4 * math.sin(u * 9) * (1 - ss((u - t_says) / 0.4))
            return c3_alpha(c3_shift(hand, x - 70, y + 40 + 40 * (1 - k)), k)

        def lines(u):
            wr = min(1.0, max(0.0, u / max(1.0, t_says)))
            if wr <= 0.02:
                return []
            xs = np.linspace(tx - 150, tx - 150 + 200 * wr, 24)
            return [('p', np.stack([xs, ty - 8 + 3 * np.sin(xs * 0.5)], 1), 1.3, 0.85, 45)]
        seal = c3_seal('seen', t_says)
        cap = c3_caption('he would rather get on with his work', t_says + 0.2, x=120, y=960, size=48,
                         sub='our paraphrase \u00b7 Pliny, Letters 6.16')
        S.cam = c3_keys([(0.0, (1.5, tx, ty - 10)), (S.dur, (1.85, tx - 40, ty - 20))])
        hud = c3_hud_dyn(c3_cat(seal, cap), S.cam)
        S.dyn = lambda u: lines(u) + hand_dyn(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p38: a note arrives
def d3801_runner(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'door', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=DOOR_SEED, tod='dusk')
        path = np.asarray(A['path'], float)
        dx_, dy_ = A['door']
        t_note = S.t(TM.w(38, 'a note'))
        run = c3_Fig('runner', 'side', s=0.95, f=1, mode='sil', L=64, held='tablet')
        ad = c3_Fig('admiral', 'side', s=0.95, f=-1, mode='sil', L=62)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
        T = max(1.5, t_note + 0.6)

        def people(u):
            k = ss(u / T) * 0.92
            s_ = d[-1] * k
            x, y = np.interp(s_, d, path[:, 0]), np.interp(s_, d, path[:, 1])
            out = run.items(x, y, pose='run' if k < 0.9 else 'pass_up', phase=u * 1.4)
            # the admiral steps out of the door toward him
            ka = ss((u - 0.4) / 1.4)
            out += ad.items(dx_ - 40 - 90 * ka, dy_, pose='walk' if ka < 0.98 else 'stand', phase=u * 0.8)
            return out
        strip = c3_strip(15.3, 0.5)
        # follow the runner in
        S.cam = c3_keys([(0.0, (1.2, path[len(path) // 3][0] + 200, 700)), (T, (1.3, dx_ - 260, dy_ - 200)),
                         (S.dur, (1.36, dx_ - 230, dy_ - 210))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: people(u) + hud(u)
        S.night = A['night']
    return draw


def d3802_tablets(TM):
    def draw(S):
        sk = S.sk
        # a plain warm ground (the tablets held up close against the dusk light)
        sk.on(1)
        sk.at(-2)
        sk.wash(np.array([(-60, -60), (1980, -60), (1980, 1140), (-60, 1140)]), DUSK, 0.35, dur=0.1)
        t_rec = S.t(TM.w(38, 'Rectina'))
        sk.on(40)
        cx, cy = 960, 500
        tab = c3_static(lambda s_: (s_.on(40), c3_tablets(s_, 0, 0, s=2.4, open_=True, rows=5)))
        hl = c3_static(lambda s_: (s_.on(60), cast.big_hand(s_, 0, 0, s=1.15, pose='hold', dressing='old', ang=0.2)))
        hr = c3_static(lambda s_: (s_.on(60), cast.big_hand(s_, 0, 0, s=1.15, pose='hold', dressing='old', ang=-0.2, f=-1)))

        def held(u):
            k = ss(u / 1.0)
            # the leaves swing open as the hands bring them up
            dy = 120 * (1 - k)
            out = c3_shift(tab, cx, cy + dy, k=1.0, ky=0.25 + 0.75 * k, c=(0, 0))
            out += c3_shift(hl, cx - 370 - 88, cy + 66 + dy)
            out += c3_shift(hr, cx + 370 + 88, cy + 66 + dy)
            return out
        cap = c3_note('from RECTINA', t_rec - 0.1, 960, 900, size=62, font='serif')
        S.cam = c3_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.18, 960, 540))])
        hud = c3_hud_dyn(cap, S.cam)
        S.dyn = lambda u: held(u) + hud(u)
        S.night = 0.0
    return draw


def d3803_villa_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-2.4, dur=2.6, labels=('misenum', 'vesuvius', 'pompeii', 'stabiae'), seed=3)
        pts = m['pts']
        pr = m['proj']
        rx, ry = pts['rectina']
        vx, vy = pts['vesuvius']
        t_foot = S.t(TM.w(38, 'foot of the mountain'))
        t_way = S.t(TM.w(38, 'no way out'))
        t_sea = S.t(TM.w(38, 'by sea'))
        t_beg = S.t(TM.w(38, 'begging'))
        sk.on(50)
        sk.at(max(0.1, t_foot - 0.4))
        c3_villa(sk, rx, ry, s=1.6)
        cards._mlabel(sk, 'a villa', rx - 70, ry + 46, size=cards.LBL_MIN, caps=False)
        # the land roads behind it, inland round the mountain, then struck out
        roads = [[(rx, ry), (rx + 30, ry - 60), (vx - 60, vy - 40)], [(rx, ry), (rx + 70, ry - 10), (vx + 30, vy + 40)]]
        sk.at(max(0.3, t_foot + 0.3))
        for R in roads:
            sets.dashed(sk, smooth(*np.array(R, float)), dash=12, gap=8, w=2.0, a=0.85, dur=0.6)
        sk.at(t_way - 0.1)
        for R in roads:
            p = np.array(R[1], float)
            sk.add(seg(p + (-22, -22), p + (22, 22)), w=3.4, wob=0.2, dur=0.15)
            sk.add(seg(p + (-22, 22), p + (22, -22)), w=3.4, wob=0.2, dur=0.15)
        # the one way left: out to sea
        sk.at(t_sea - 0.2)
        A_ = np.array([rx - 10, ry + 20])
        B_ = np.array([rx - 160, ry + 190])
        sk.add(smooth(A_, (A_ + B_) / 2 + (10, 0), B_), w=3.0, wob=0.2, dur=0.5)
        d_ = (B_ - A_) / np.hypot(*(B_ - A_))
        n_ = np.array([-d_[1], d_[0]])
        sk.add(np.array([B_ - d_ * 24 + n_ * 14, B_, B_ - d_ * 24 - n_ * 14]), w=3.0, dur=0.15)
        note = c3_note('no way out but by sea', t_sea, 960, 985, size=54)
        ring = cards.map_ring(sk, m, 'rectina', t0=t_beg, r=34)
        S.cam = c3_inside(c3_keys([(0.0, (1.0, 960, 540)), (t_foot, (1.7, rx + 20, ry - 10)),
                                   (t_sea, (1.55, rx - 60, ry + 80)), (S.dur, (1.5, rx - 40, ry + 60))]), (m['panel'][0] - 8, m['panel'][1] - 40, m['panel'][2] + 8, m['panel'][3] + 8))
        hud = c3_hud_dyn(note, S.cam)
        S.dyn = lambda u: ring['pulse'](u, t_beg) + hud(u)
    return draw


# =================================================================== p39: the fleet goes out
def d3901_slips(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'harbour', pre=True, seed=HARBOUR_SEED, tod='dusk')
        qy = A['quay_y']
        bx, by = A['boat']
        summit = A['summit']
        slips = np.asarray(A['slips'], float)
        sk.on(30)
        sk.at(-5)
        fx.ship_glyph(sk, bx + 60, by - 60, s=2.4, f=-1, kind='galley', sail=False, wash=True)
        hull = c3_static(lambda s_: (s_.on(28), fx.ship_glyph(s_, 0, 0, s=3.4, f=-1, kind='galley', sail=False, wash=True)))
        col = c3_Column(summit, lambda u: 1.0, L=8, glow=0.7, h=320, scale=0.36, wind=1, spread=1.0, seed=3, fallout=0.6)
        crew = [c3_Fig('sailor', 'side', s=0.62, f=-1, mode='sil', L=26 + j * 0.1) for j in range(4)]

        def hulls(u):
            out = []
            for j, (sx, sy) in enumerate(slips[:3]):
                k = ss((u - 0.6 - 0.9 * j) / 3.2)
                x = sx + 70 + 40 * k
                y = sy + 10 + (qy - 40 - sy) * k
                out += c3_shift(hull, x, y, k=0.55)
            return out
        strip = c3_strip(15.4, 0.55)
        # pan from the small boat up to the big hulls
        S.cam = c3_keys([(0.0, (1.4, bx + 40, by - 90)), (S.dur, (1.3, slips[1][0] + 120, 730))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: col.items(u) + hulls(u) + hud(u)
        S.night = A['night']
    return draw


def d3902_warship(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'side', pre=True, seed=81, tod='dusk')
        ship = A['ship']
        summit = A['summit']
        t_war = S.t(TM.w(39, 'big warships'))
        col = c3_Column(summit, lambda u: 1.0, L=4, glow=0.7, h=360, scale=0.4, wind=1, spread=1.0, seed=3, fallout=0.6)
        cap = c3_caption('quadriremes of the Misenum fleet', t_war, x=120, y=985, size=50)

        def wake(u):
            out = []
            for j in range(4):
                x = 420 - ((u * 70 + j * 120) % 480)
                out.append(('s', seg((x, 840 + j * 9), (x - 90, 842 + j * 9)), 1.2, 0.45, 9))
            return out
        # a slow lateral track along the whole ship (the ship moves right; the camera keeps pace a little behind)
        S.cam = c3_keys([(0.0, (1.3, 640, 700)), (S.dur, (1.22, 1130, 640))])
        hud = c3_hud_dyn(cap, S.cam)
        S.dyn = lambda u: col.items(u) + fx.oars_items(u, ship, rate=0.55) + wake(u) + hud(u)
        S.night = A['night']
    return draw


SHORE = [(14.348, 40.802), (14.37, 40.794), (14.392, 40.786), (14.415, 40.775), (14.44, 40.762), (14.458, 40.748),
         (14.472, 40.733), (14.482, 40.715)]


def d3903_fleet_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-3.0, dur=1.0, labels=('misenum', 'vesuvius', 'pompeii', 'stabiae'), seed=3)
        pts = m['pts']
        pr = m['proj']
        mx, my = pts['misenum']
        t_any = S.t(TM.w(39, 'anyone he can reach'))
        t_crowd = S.t(TM.w(39, 'crowded shore'))
        sk.on(52)
        # small villa marks along the shore under the mountain, a little inland
        for j, (lo, la) in enumerate(SHORE):
            x, y = pr(lo + 0.006, la + 0.004)
            sk.at(t_any + 0.2 + 0.12 * j)
            c3_villa(sk, x, y, s=0.9)
            if j % 2 == 0:
                x2, y2 = pr(lo + 0.014, la + 0.009)
                c3_villa(sk, x2, y2, s=0.7)
        ship = c3_static(lambda s_: (s_.on(55), fx.ship_glyph(s_, 0, 0, s=0.5, f=1, kind='galley', sail=False, wash=True)))
        course = np.array([pr(14.10, 40.776), pr(14.18, 40.77), pr(14.27, 40.78), pr(14.33, 40.79)], float)
        cd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(course, axis=0).T))])

        def fleet(u):
            out = []
            for j in range(4):
                k = ss((u - 0.2 - 0.35 * j) / max(2.0, S.dur - 1.0)) * 0.9
                s_ = cd[-1] * k
                x, y = np.interp(s_, cd, course[:, 0]), np.interp(s_, cd, course[:, 1])
                out += c3_shift(ship, x - 18 * j, y + 16 * (j % 2))
                if k > 0.05:
                    out.append(('s', seg((x - 40 - 18 * j, y + 4 + 16 * (j % 2)), (x - 90 - 18 * j, y + 6 + 16 * (j % 2))), 1.2, 0.5, 54))
            return out
        lab = c3_note('anyone along that shore', t_crowd, 960, 985, size=52)
        S.cam = c3_inside(c3_keys([(0.0, (1.35, mx + 160, my + 20)), (t_any, (1.3, (mx + pts['herculaneum'][0]) / 2 + 120, my)),
                                   (S.dur, (1.4, pts['vesuvius'][0] - 20, pts['vesuvius'][1] + 90))]), (m['panel'][0] - 8, m['panel'][1] - 40, m['panel'][2] + 8, m['panel'][3] + 8))
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: fleet(u) + hud(u)
    return draw


# =================================================================== p40: straight for it
def d4001_bay(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='dusk')
        summit = A['summit']
        yh = A['horizon']
        t_leav = S.t(TM.w(40, 'everyone else'))
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=0.8, h=600, scale=0.92, wind=1, spread=1.0, seed=3, fallout=0.7)
        war = c3_static(lambda s_: (s_.on(60), fx.ship_glyph(s_, 0, 0, s=1.0, f=1, kind='galley', sail=False, wash=True)))
        merch = c3_static(lambda s_: (s_.on(58), fx.ship_glyph(s_, 0, 0, s=1.0, f=-1, kind='merchant', sail=True, wash=True)))

        def ships(u):
            out = []
            # the warships in line ahead, nearest largest, pulling right toward the column
            for j in range(4):
                s = 2.6 - 0.5 * j
                y = yh + 270 - 70 * j
                x = 120 + 330 * j + 52 * u * s
                out += c3_layer(c3_shift(war, x, y, k=s), 60 + 0.5 * (3 - j))
            # small boats the other way, nearer the camera, crossing them
            for j in range(3):
                s = 1.5 - 0.3 * j
                y = yh + 200 - 45 * j + (60 if j == 0 else 0)
                x = 1780 - 230 * j - u * 70 * s - (260 if j == 1 else 0)
                out += c3_layer(c3_shift(merch, x, y, k=s), 58 + 0.5 * (2 - j))
            return out
        # hold wide as the two streams cross
        S.cam = c3_keys([(0.0, (1.06, 900, 560)), (S.dur, (1.12, 960, 560))])
        S.dyn = lambda u: col.items(u) + ships(u)
        S.night = A['night']
    return draw


def d4002_deck(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'deck', pre=True, seed=82, tod='dusk')
        summit = A['summit']
        ax, ay = A['admiral']
        sx, sy = A['secretary']
        t_says = S.t(TM.w(40, 'His nephew says'))
        t_notes = S.t(TM.w(40, 'dictate notes'))
        col = c3_Column(summit, lambda u: 1.0, L=4, glow=0.8, h=420, scale=0.5, wind=1, spread=1.0, seed=3, fallout=0.7)
        ad = c3_Fig('admiral', 'back', s=1.3, L=60)
        sec = c3_Fig('servant', 'side', s=1.15, f=-1, mode='sil', L=61, held='tablet')

        def people(u):
            out = ad.items(ax + 40, ay, pose='point' if u > 0.6 else 'stand')
            out += sec.items(sx + 80, sy + 10, pose='seated_write' if u > t_notes - 0.4 else 'stand')
            return out
        seal = c3_seal('seen', t_says + 0.2)
        S.cam = c3_keys([(0.0, (1.0, 960, 600)), (S.dur, (1.18, 980, 560))])
        hud = c3_hud_dyn(seal, S.cam)
        S.dyn = lambda u: col.items(u) + people(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== p41: the other clock
def d4101_strip(TM):
    def draw(S):
        sk = S.sk
        st = cards.clock_strip(sk, 'full', t0=-1.2, dur=1.2, hour=15.6, upto=13.0, deposit=0.3)
        del sk.items[-3:]            # the strip's own marker: the moving one below replaces it
        X = st['x']
        (ya0, ya1), (yb0, yb1) = st['lanes']
        mk = st['dyn']['marker']
        ink = st['dyn']['ink']
        t_clock = S.t(TM.w(41, 'the other clock'))
        h = lambda u: 15.6 + 2.0 * ss((u - 0.4) / max(1.0, t_clock + 0.6))

        def lane(u):
            a = ss((u - t_clock + 0.3) / 0.8)
            if a <= 0:
                return []
            return [('w', cards._rect(X(13.0), yb0, X(h(u)), yb1), (150, 146, 140), 0.45 * a, 79),
                    ('s', cards._rect(X(13.0) - 8, yb0 - 8, X(32.0) + 8, yb1 + 8)[[0, 1, 2, 3, 0]], 3.2, 0.9 * a, 79.5)]
        sk.on(80)
        sk.at(t_clock + 0.4)
        cards._text(sk, 'GROUND, about 5 to 6 pm', X(17.5), yb1 + 130, size=54, font='serif_i')
        S.cam = cards.safe_cam(c3_keys([(0.0, (1.0, 960, 540)), (t_clock, (1.08, 900, 560)), (S.dur, (1.08, 950, (yb0 + yb1) / 2 + 50))]),
                               [cards.text_box_world('GROUND, about 5 to 6 pm', X(17.5), yb1 + 130, 54, 'serif_i', pad=10)])
        S.dyn = lambda u: ink(h(u)) + lane(u) + mk(u, h(u))
    return draw


def d4102_gauge(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'ext', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=61, tod='grey', ash=0.0)
        gy, ppm = A['gy'], A['ppm']
        ticks = A['gauge']['ticks']
        wx, wy = A['walker']
        gx = ticks[0][1][0]
        t_half = S.t(TM.w(41, 'half a metre'))
        dep = c3_deposit(-40, 1960, gy, ppm, L=24, seed=7)
        walker = c3_Fig('townsman', 'side', s=1.15, f=1, mode='sil', L=22)

        def m(u):
            return 0.42 + 0.14 * ss(u / max(1.0, S.dur))

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=1.5, weight='white', size=1.0,
                                   ground=lambda x: gy - m(u) * ppm, seed=35, L=40, speed=470)
        lab = c3_note('more than 0.5 m', t_half, 1300, 700, size=58)
        strip = c3_strip(17.5, 0.55)
        S.cam = c3_keys([(0.0, (1.7, gx + 260, gy - 30)), (S.dur, (1.55, gx + 300, gy - 160))])
        hud = c3_hud_dyn(c3_cat(strip, lab), S.cam)
        S.dyn = lambda u: walker.items(wx + 40, gy, pose='stand_still') + dep(m(u)) + fall(u) + hud(u)
        S.night = A['night'] + 0.12
    return draw


def d4103_beam(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'beam', t0=-1.0, pre=False, dur=1.2, ink_from=0.65, seed=66, tod='grey', ash=0.0, crack=0.0)
        cx, cy = A['beam']
        t_creak = S.t(TM.w(41, 'creak'))
        rng = np.random.default_rng(4)
        pts = [(cx - 320, cy + rng.uniform(-4, 4))]
        for j in range(16):
            pts.append((pts[-1][0] + 40, cy + rng.uniform(-9, 9)))
        P = np.array(pts)

        def crack(u):
            k = ss((u - t_creak + 1.2) / 1.6)
            if k <= 0:
                return []
            return [('s', ink2.cut(P, k) if k < 1 else P, 1.6 + 1.2 * k, 0.95, 40)]

        def dust(u):
            k = 0.4 + 0.6 * ss((u - t_creak + 1.0) / 1.0)
            return fx.ash_items(u, (cx - 420, cy + 30, cx + 420, 1100), dens=1.8 * k, drift=0.1, seed=5, L=42, speed=90)
        strip = c3_strip(17.6, 0.58)
        S.cam = fx_shake_keys(c3_keys([(0.0, (1.15, cx, cy + 60)), (S.dur, (1.55, cx + 20, cy + 20))]), t_creak, 0.5, 4.0)
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: crack(u) + dust(u) + hud(u)
        S.night = A['night'] + 0.15
    return draw


def fx_shake_keys(cam, t0, dur, amp):
    """a camera function with a short shake (fx.shake) laid over it"""
    return lambda u: fx.shake(cam(u), u, t0, dur, amp)


# =================================================================== p42: ash, stones, shallows
def d4201_ashdeck(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'deck', pre=True, seed=82, tod='grey')
        summit = A['summit']
        ax, ay = A['admiral']
        sx, sy = A['secretary']
        t_hot = S.t(TM.w(42, 'hotter and thicker'))
        col = c3_Column(summit, lambda u: 1.0, L=4, glow=0.8, h=520, scale=0.62, wind=1, spread=1.0, seed=3, fallout=0.9)
        rowers = [c3_Fig('sailor', 'back', s=1.0 + 0.1 * j, L=58 + j, mode='sil') for j in range(3)]
        ad = c3_Fig('admiral', 'back', s=1.3, L=62)

        def people(u):
            out = []
            for j, F in enumerate(rowers):
                lean = 6 * math.sin(u * 2.2 + j * 1.1)
                out += F.items(330 + 560 * j + (0 if j != 1 else 260) + lean, 1000 - 10 * j, pose='seated')
            out += ad.items(ax + 40, ay, pose='stand')
            return out

        def ash(u):
            d = 0.6 + 1.6 * ss((u - 0.3) / max(1.0, t_hot + 1.0))
            return fx.ash_items(u, (-40, -40, 1960, 1100), dens=d, drift=0.5, seed=9, L=70, speed=120)

        def grey(u):
            return c3_wash_all(ASH, 0.12 + 0.18 * ss(u / max(1.0, S.dur)), L=6)
        # tilt down from the dark sky to the deck
        S.cam = c3_keys([(0.0, (1.25, 960, 330)), (S.dur, (1.1, 960, 640))])
        S.dyn = lambda u: grey(u) + col.items(u) + people(u) + ash(u)
        S.night = A['night']
    return draw


def d4202_stones(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'deck', pre=True, seed=82, tod='grey')
        t_pum = S.t(TM.w(42, 'then pumice'))
        t_bl = S.t(TM.w(42, 'blackened'))
        deck = lambda x: 1000.0 + (x - 960) * 0.02
        sail = c3_Fig('sailor', 'side', s=1.35, f=-1, mode='sil', L=64)
        rng = np.random.default_rng(12)
        stone = np.array([(math.cos(a) * r, math.sin(a) * r * 0.8) for a, r in
                          zip(np.linspace(0, 2 * math.pi, 11)[:-1], rng.uniform(26, 38, 10))])

        def falling(u):
            r = 0.6 + 1.4 * ss((u - t_pum + 0.3) / 1.0)
            out = fx.pumice_items(u, (300, -40, 1700, 1100), rate=r, weight='mixed' if u > t_bl else 'white', size=1.5,
                                  ground=deck, seed=21, L=70, speed=520)
            out += fx.ash_items(u, (300, -40, 1700, 1100), dens=1.6, drift=0.4, seed=10, L=71, speed=120)
            return out

        def black_stone(u):
            # the black cracked stone: falls, hits, rolls across the planks
            t0 = t_bl + 0.1
            if u < t0:
                return []
            tt = u - t0
            if tt < 0.45:
                x, y = 1240 - 40 * tt, 200 + (deck(1240) - 30 - 200) * (tt / 0.45) ** 2
                rot = tt * 2
            else:
                k = min(1.0, (tt - 0.45) / 2.0)
                x, y = 1222 - 420 * (1 - (1 - k) ** 2), deck(1100) - 30 - 16 * abs(math.sin(k * 7)) * (1 - k)
                rot = 0.9 + 8 * (1 - (1 - k) ** 2)
            P = ink2.rot(stone, (0, 0), rot) + (x, y)
            c1 = ink2.rot(np.array([(-20, -10), (-2, 2), (6, -4), (22, 10)]), (0, 0), rot) + (x, y)
            return [('f', P, 1.0, 74), ('k', P, 0.92, 74.1), ('s', np.vstack([P, P[:1]]), 1.8, 0.9, 74.2),
                    ('p', c1, 1.6, 0.8, 74.3)]

        def man(u):
            return sail.items(760, deck(760), pose='cover_head' if u > t_pum else 'look_up')
        seal = c3_seal('seen', t_bl)
        cap = c3_caption('\u2018blackened stones\u2019', t_bl + 0.3, x=120, y=985, size=48, sub='our paraphrase')
        S.cam = c3_keys([(0.0, (1.7, 1100, 820)), (t_bl + 0.5, (1.75, 1150, 840)), (S.dur, (1.7, 900, 850))])
        hud = c3_hud_dyn(c3_cat(seal, cap), S.cam)
        _st = c3_hud_dyn(c3_strip(17.75, 0.62), S.cam)
        S.dyn = lambda u: c3_wash_all(ASH, 0.28, L=6) + falling(u) + man(u) + black_stone(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


def d4203_bow(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'bow', pre=True, seed=83, tod='grey')
        bx0, by0, bx1, by1 = A['shallows']
        shy = A['shore_y']
        t_sh = S.t(TM.w(42, 'turns shallow'))
        t_blk = S.t(TM.w(42, 'is blocked'))

        def pale(u):
            a = ss((u - t_sh + 0.4) / 1.2)
            if a <= 0:
                return []
            P = smooth((bx0 + 60, by0 + 10), (bx1 - 60, by0 + 4), (bx1 + 10, by1 - 10), (bx0 - 10, by1), (bx0 + 60, by0 + 10))
            return [('w', P, (226, 216, 196), 0.55 * a, 5)]

        def ash(u):
            return fx.ash_items(u, (-40, -40, 1960, 1100), dens=1.2, drift=0.4, seed=11, L=70, speed=110)
        la = c3_note('shallows', t_sh + 0.3, 520, 700, size=52)
        lb = c3_note('shore blocked', t_blk + 0.2, 1400, 330, size=52)
        # push forward over the bow, then stop dead (a fast ease and a small jolt)
        z1 = env(0, [(0, 1)])

        def cam(u):
            k = min(1.0, u / max(0.5, t_blk - 0.3))
            z = 1.0 + 0.3 * (1 - (1 - k) ** 1.6)
            jolt = 0.0
            if u > t_blk - 0.3:
                d = u - (t_blk - 0.3)
                jolt = 10 * math.exp(-d * 6) * math.sin(d * 30)
            return (z, 960, 560 - 40 * k + jolt)
        S.cam = cam
        hud = c3_hud_dyn(c3_cat(la, lb), S.cam)
        _st = c3_hud_dyn(c3_strip(17.8, 0.63), S.cam)
        S.dyn = lambda u: c3_wash_all(ASH, 0.2, L=4) + pale(u) + ash(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


# =================================================================== p43: the helmsman; the proverb
def d4301_stern(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sea(sk, 'stern', pre=True, seed=84, tod='grey')
        hx, hy = A['helm']
        px, py = A['point']
        t_adv = S.t(TM.w(43, 'advises'))
        helm = c3_Fig('sailor', 'side', s=1.25, f=-1, mode='sil', L=64)
        ad = c3_Fig('admiral', 'back', s=1.4, L=62)

        def people(u):
            pose = 'steer' if u < t_adv - 0.2 else 'point'
            return helm.items(hx + 40, hy, pose=pose) + ad.items(1500, 1075, pose='stand')

        def ash(u):
            return fx.ash_items(u, (-40, -40, 1960, 1100), dens=1.4, drift=0.4, seed=12, L=70, speed=120)
        S.cam = c3_keys([(0.0, (1.3, hx + 160, hy - 260)), (t_adv + 0.4, (1.25, hx + 300, hy - 260)),
                         (S.dur, (1.2, 1300, 700))])
        _st = c3_hud_dyn(c3_strip(17.9, 0.64), S.cam)
        S.dyn = lambda u: c3_wash_all(ASH, 0.22, L=7) + people(u) + ash(u) + _st(u)
        S.night = A['night']
    return draw


Q2_LATIN = 'FORTES FORTVNA IVVAT: POMPONIANVM PETE'      # Pliny, Letters 6.16.11 (checked: Dickinson DCC, quemdixerechaos)


def d4302_quote(TM):
    def draw(S):
        sk = S.sk
        rect = cards.CARD_RECT
        cards.lw_frame(sk, rect, t0=-0.8, dur=0.8)
        lines, ref = cards.QUOTES_LW['Q2']
        t_prov = S.t(TM.w(43, 'a proverb'))
        t_f = S.t(TM.w(43, 'Fortune befriends'))
        t_c = S.t(TM.w(43, 'carry me'))
        t_end = S.t(TM.pe(43))
        sz = min(cards.fit_size(l, 76, 1500, 'serif_i') for l in lines)
        y0 = 500
        sk.on(40)
        sk.at(0.15)
        cards._text(sk, Q2_LATIN, 960, y0 - 150, size=44, track=6, a=0.95, dur=1.2)
        sk.at(max(1.0, t_prov - 0.1))
        cards._text(sk, 'an old proverb', 960, y0 - 92, size=40, font='serif_i', a=0.85, dur=0.6)
        sk.at(t_f - 0.1)
        cards._text(sk, lines[0], 960, y0, size=sz, font='serif_i', dur=max(0.8, t_c - t_f - 0.3))
        sk.at(t_c - 0.1)
        cards._text(sk, lines[1], 960, y0 + sz * 1.3, size=sz, font='serif_i', dur=max(0.8, t_end - t_c - 0.2))
        sk.at(t_c + 0.4)
        yr = y0 + 2 * sz * 1.3 + 120
        cards._text(sk, ref, rect[2] - 150, min(yr, 900), size=cards.REF_SIZE - 4, font='serif_i', anchor='rm')
        cards.accent_rule(sk, rect[2] - 210, min(yr, 900) + 40, w=110, dur=0.3)
        S.cam = cards.card_cam(S.dur, z1=1.05)
    return draw


# =================================================================== p44: round the bay to Stabiae
def d4401_course(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-3.0, dur=1.0, labels=('misenum', 'vesuvius', 'pompeii', 'stabiae'), seed=3)
        pts = m['pts']
        pr = m['proj']
        rx, ry = pts['rectina']
        sx, sy = pts['stabiae']
        t_st = S.t(TM.w(44, 'at Stabiae'))
        t_wind = S.t(TM.w(44, 'and the wind'))
        t_out = S.t(TM.w(44, 'sail out'))
        t_rec = S.t(TM.w(44, "Rectina's shore"))
        t_all = S.t(TM.we(44, 'at all'))
        sk.on(50)
        sk.at(-3)
        c3_villa(sk, rx, ry, s=1.6)
        ship = c3_static(lambda s_: (s_.on(56), fx.ship_glyph(s_, 0, 0, s=0.55, f=1, kind='galley', sail=False, wash=True)))
        # the new course, dotted round the bay, close along the shore, to Stabiae
        course = np.array([pr(14.36, 40.765), pr(14.40, 40.748), pr(14.44, 40.728), pr(14.465, 40.712), (sx - 18, sy + 4)], float)
        cs = smooth(*course)
        cd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(cs, axis=0).T))])
        cards.map_track(sk, m, course, t0=0.3, dur=max(1.2, t_st - 0.2), w=3.6)
        sk.at(t_st + 0.1)
        cards.map_ring(sk, m, 'stabiae', t0=t_st + 0.1, r=28)
        # the wind arrow lies along the course, inshore
        cards.map_wind(sk, m, t0=t_wind, frm='herculaneum', bearing=135, length=300, txt=None)

        def fleet(u):
            k = ss((u - 0.3) / max(1.5, t_st + 0.4))
            out = []
            for j in range(4):
                kk = max(0.0, k - 0.05 * j)
                s_ = cd[-1] * kk
                x, y = np.interp(s_, cd, cs[:, 0]), np.interp(s_, cd, cs[:, 1])
                out += c3_shift(ship, x - 10 * j, y - 12 * j)
            return out

        def grey(u):
            # Rectina's stretch of shore greys over
            a = ss((u - t_rec + 0.2) / 1.6)
            if a <= 0:
                return []
            P = ellpoly(rx + 10, ry - 4, 70 + 40 * a, 46 + 26 * a, 24)
            return [('w', P, (118, 112, 104), 0.7 * a, 60), ('w', ellpoly(rx + 6, ry, 50, 32, 20), (90, 86, 80), 0.4 * a, 60.1)]

        def fan(u):
            return fan_c
        fan_c = c3_clip_panel(cards.map_fan(m, k=1.0, bearing=125, spread=34, length=520, L=45, dark=0.4), m['panel'])
        lab_s = c3_note('to STABIAE', t_st + 0.3, 1440, 985, size=52)
        lab_w = c3_note('the wind: in, not out', t_wind + 0.4, 960, 985, size=52)
        lab_r = c3_note('RECTINA', t_rec + 0.4, 960, 985, size=52, font='serif')
        S.cam = c3_inside(c3_keys([(0.0, (1.45, rx, ry + 40)), (t_st, (1.5, (rx + sx) / 2 + 20, (ry + sy) / 2 + 20)),
                                        (t_wind + 0.3, (1.45, pts['herculaneum'][0] + 60, ry + 30)),
                                        (t_out + 0.4, (1.5, (rx + sx) / 2, (ry + sy) / 2)),
                                        (t_rec, (1.62, rx - 100, ry + 100)), (S.dur, (1.7, rx - 96, ry + 104))]), (m['panel'][0] - 8, m['panel'][1] - 40, m['panel'][2] + 8, m['panel'][3] + 8))
        h_s, h_w, h_r = c3_hud_dyn(lab_s, S.cam), c3_hud_dyn(lab_w, S.cam), c3_hud_dyn(lab_r, S.cam)
        S.dyn = lambda u: (fan(u) + fleet(u) + grey(u) + (h_s(u) if u < t_wind else []) +
                           (h_w(u) if t_wind <= u < t_rec else []) + h_r(u))
    return draw


# =================================================================== p45: did she get away?
def d4501_doorstep(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum(sk, 'door', pre=True, seed=DOOR_SEED, tod='dusk')
        dx_, dy_ = A['step']
        sk.on(50)
        sk.at(-5)
        c3_tablets(sk, dx_ - 60, dy_ - 14, s=0.55, open_=False)
        strip = c3_strip(18.1, 0.7)

        def dusk(u):
            return c3_wash_all(DUSK, 0.18 * ss(u / max(1.0, S.dur)), L=3)
        S.cam = c3_keys([(0.0, (1.15, dx_ - 120, dy_ - 220)), (S.dur, (1.75, dx_ - 60, dy_ - 70))])
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: dusk(u) + hud(u)
        S.night = A['night']
    return draw


def d4502_blank(TM):
    def draw(S):
        sk = S.sk
        t_last = S.t(TM.w(45, 'the last'))
        t_most = S.t(TM.w(45, 'most of the people'))
        cards.blank_ring(sk, 960, 470, r=150, t0=0.1, txt='not known', dur=1.0)
        figs = []
        rng = np.random.default_rng(3)
        whos = ['townsman', 'townswoman', 'child', 'old', 'porter', 'townswoman', 'townsman', 'child', 'townsman', 'old']
        for j, w in enumerate(whos):
            x = 220 + j * 165 + rng.uniform(-20, 20)
            if 640 < x < 1280:
                x += 480 if x > 960 else -480
            figs.append((c3_Fig(w, 'side', s=0.75, f=1 if j % 2 else -1, mode='dotted', L=40 + j), x, 960 + rng.uniform(-20, 20),
                         rng.uniform(0, 1.2)))

        def ghosts(u):
            out = []
            for (F, x, y, d) in figs:
                a = ss((u - min(t_last, t_most - 1.5) - d) / 0.8) * (1 - 0.6 * ss((u - S.dur + 1.0) / 1.0))
                if a > 0:
                    out += F.items(x, y, pose='stand_still', a=a)
            return out
        S.cam = c3_keys([(0.0, (1.12, 960, 520)), (S.dur, (1.0, 960, 560))])
        S.dyn = ghosts
    return draw


# =================================================================== p46: Stabiae
def d4601_shore(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=91, tod='dusk')
        ships = np.asarray(A['ships'], float)
        t_wait = S.t(TM.w(46, 'is waiting'))
        waves = A['dyn'].get('waves')

        def pennants(u):
            out = []
            for j, (x, y) in enumerate(ships):
                tx, ty = x + 6, y - 62
                fl = [(tx, ty)]
                for q in range(1, 6):
                    fl.append((tx - q * 9, ty + 3 * math.sin(u * 5 + q * 0.9 + j) + q * 0.6))
                out.append(('s', np.array(fl), 1.6, 0.85, 40))
            return out
        cap = c3_caption('STABIAE', 0.4, x=120, y=985, size=56)
        lab = c3_note('waiting for the wind to change', t_wait + 0.2, 1350, 985, size=46)
        S.cam = c3_keys([(0.0, (1.3, 900, 620)), (S.dur, (1.3, 1350, 620))])
        hud = c3_hud_dyn(c3_cat(cap, lab), S.cam)
        _st = c3_hud_dyn(c3_strip(18.4, 0.75), S.cam)
        S.dyn = lambda u: (waves(u) if waves else []) + pennants(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


def d4602_embrace(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'shore', pre=True, seed=91, tod='dusk')
        (m1x, m1y), (m2x, m2y) = A['meet']
        t_emb = S.t(TM.w(46, 'embraces'))
        t_cheer = S.t(TM.w(46, 'cheer up'))
        waves = A['dyn'].get('waves')
        ad = c3_Fig('admiral', 'side', s=1.05, f=1, L=60)
        po = c3_Fig('pomponianus', 'side', s=1.0, f=-1, L=59)

        def people(u):
            k = ss(u / max(0.8, t_emb + 0.2))
            x = m1x - 260 + (m2x - 90 - (m1x - 260)) * k
            pose = 'walk' if k < 0.95 else ('arms_spread' if u < t_cheer - 0.1 else 'gesture')
            return po.items(m2x, m2y, pose='stand_still') + ad.items(x, m1y, pose=pose, phase=u * 0.8)
        cap = c3_caption('POMPONIANUS', t_emb - 0.4, x=1800, y=985, size=52, anchor='rm')
        S.cam = c3_keys([(0.0, (1.5, m1x + 40, m1y - 200)), (S.dur, (1.85, m2x - 40, m2y - 180))])
        hud = c3_hud_dyn(cap, S.cam)
        _st = c3_hud_dyn(c3_strip(18.5, 0.76), S.cam)
        S.dyn = lambda u: (waves(u) if waves else []) + people(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


def d4603_bath(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'bath', pre=True, seed=92, tod='dusk')
        dx_, dy_ = A['door']
        steam = A['dyn'].get('steam')
        ad = c3_Fig('admiral', 'back', s=1.3, L=60)
        T = max(1.5, S.dur - 1.2)

        def man(u):
            k = ss(u / T)
            s = 1.3 * (1 - 0.35 * k)
            return ad.items(dx_ - 20 + 20 * k, 1060 - (1060 - dy_) * k, pose='walk' if k < 0.98 else 'stand', phase=u * 0.8,
                            s=s, a=1 - ss((k - 0.85) / 0.15))

        def closing(u):
            k = ss((u - T + 0.2) / 0.8)
            if k <= 0:
                return []
            w = 170 * k
            out = []
            for (a0, a1) in ((dx_ - 170, dx_ - 170 + w), (dx_ + 170 - w, dx_ + 170)):
                P = cards._rect(a0, dy_ - 560, a1, dy_)
                out += [('f', P, 1.0, 70), ('w', P, WOOD, 0.8, 70.1), ('s', np.vstack([P, P[:1]]), 1.8, 0.85, 70.2)]
            return out
        S.cam = c3_keys([(0.0, (1.1, dx_, 640)), (S.dur, (1.35, dx_, dy_ - 220))])
        _st = c3_hud_dyn(c3_strip(18.7, 0.78), S.cam)
        S.dyn = lambda u: (steam(u) if steam else []) + man(u) + closing(u) + _st(u)
        S.night = A['night']
    return draw


# =================================================================== p47: dinner, a performance
def d4701_dinner(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'dining', pre=True, seed=93, tod='lamp')
        (c1x, c1y), (c2x, c2y), (c3x, c3y) = A['couches']
        tx, ty = A['table']
        t_cheer = S.t(TM.w(47, 'cheerful'))
        ad = c3_Fig('admiral', 'side', s=0.95, f=1, mode='sil', L=60, held='cup', lean=-14)
        gs = [c3_Fig('pomponianus', 'side', s=0.95, f=-1, mode='sil', L=60),
              c3_Fig('townswoman', 'side', s=0.95, f=-1, mode='sil', L=60.5),
              c3_Fig('friend', 'side', s=0.92, f=-1, mode='sil', L=61)]

        def people(u):
            # he reclines with his cup and lifts it on 'cheerful'; the others sit upright on the edge, facing the window
            lift = 14 * ss((u - t_cheer + 0.3) / 0.6) * (1 - ss((u - t_cheer - 1.6) / 0.8))
            out = ad.items(c1x + 20, c1y + 80, pose='seated', sy=1.0 + lift * 0.002)
            out += gs[0].items(c2x - 90, c2y + 80, pose='seated')
            out += gs[1].items(c2x + 90, c2y + 80, pose='seated')
            out += gs[2].items(c3x + 140, c3y + 78, pose='seated')
            return out
        lamps = [g for g in A.get('glows', [])]

        def lights(u):
            out = []
            for j, (x, y, r) in enumerate(lamps[:2]):
                out += fx.lamp_items(u, x, y, r=r, k=1.0, flame=False, seed=j)
            return out
        S.cam = c3_keys([(0.0, (1.15, 700, 700)), (t_cheer, (1.25, 760, 640)), (S.dur, (1.3, 1000, 560))])
        _st = c3_hud_dyn(c3_strip(19.6, 0.85, night=True), S.cam)
        S.dyn = lambda u: lights(u) + people(u) + _st(u)
        S.night = A['night']
    return draw


def d4702_doorway(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'dining', pre=True, seed=93, tod='lamp')
        (c1x, c1y), (c2x, c2y), (c3x, c3y) = A['couches']
        sx, sy = A['servants']
        t_perf = S.t(TM.w(47, 'a performance'))
        t_terr = S.t(TM.w(47, 'terrified household'))
        ad = c3_Fig('admiral', 'side', s=0.95, f=1, mode='sil', L=60, held='cup', lean=-14)
        sv = [c3_Fig(w, 'side', s=0.95 - 0.04 * j, f=1, mode='sil', L=64 - 0.3 * j)
              for j, w in enumerate(('servant', 'townswoman', 'servant', 'child'))]

        def people(u):
            out = ad.items(c1x + 20, c1y + 80, pose='seated')
            for j, F in enumerate(sv):
                out += F.items(sx - 70 + j * 62, sy + 4 * j, pose='stand_still' if j != 1 else 'lean', L=56 + j * 0.2)
            return out
        lamps = [g for g in A.get('glows', [])]
        seal = c3_seal('seen', t_terr, note='as told to his nephew', x=1660, y=800)
        S.cam = c3_keys([(0.0, (1.6, sx + 160, sy - 210)), (t_terr, (1.45, (sx + c1x) / 2 + 60, c1y - 200)),
                         (S.dur, (1.4, c1x + 40, c1y - 190))])
        hud = c3_hud_dyn(seal, S.cam)
        _st = c3_hud_dyn(c3_strip(19.8, 0.86, night=True), S.cam)
        S.dyn = lambda u: sum((fx.lamp_items(u, x, y, r=r, k=1.0, flame=False, seed=j) for j, (x, y, r) in enumerate(lamps[:2])), []) + people(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


# =================================================================== p48: flame on the mountain; he sleeps
def d4801_window(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'window', pre=True, seed=94, tod='night')
        slope = np.asarray(A['slope'], float)
        sx_, sy_ = A['summit']
        t_fl = S.t(TM.w(48, 'broad sheets'))

        def fires(u):
            k = ss((u - t_fl + 0.6) / 2.0)
            return fx.slope_fire_items(u, slope, k=k, seed=7, L=40)
        S.cam = c3_keys([(0.0, (1.0, 960, 520)), (S.dur, (1.5, sx_, sy_ + 120))])
        S.dyn = fires
        S.night = A['night']
    return draw


def d4802_wave(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'window', pre=True, seed=94, tod='night')
        slope = np.asarray(A['slope'], float)
        sx_, sy_ = A['summit']
        t_bon = S.t(TM.w(48, 'only bonfires'))
        t_hou = S.t(TM.w(48, 'empty houses'))
        hand = c3_static(lambda s_: (s_.on(80), cast.big_hand(s_, 0, 0, s=1.4, pose='open', dressing='old', ang=-0.5)))

        def hand_dyn(u):
            ang = 0.35 * math.sin(u * 3.2) * ss(u / 0.6)
            H = c3_shift(hand, 1380, 900 + 40 * (1 - ss(u / 0.6)))
            return c3_rot(H, (1180, 980), ang)
        # the lie, sketched in the air: a farm bonfire, then an empty hut; each fades
        bon = c3_static(lambda s_: (s_.on(60), _bonfire_sketch(s_, 0, 0)))
        hut = c3_static(lambda s_: (s_.on(60), _hut_sketch(s_, 0, 0)))

        def sketches(u):
            out = []
            a1 = ss((u - t_bon + 0.1) / 0.5) * (1 - ss((u - t_hou + 0.3) / 0.6))
            if a1 > 0:
                out += c3_alpha(c3_shift(bon, 620, 640), a1)
            a2 = ss((u - t_hou + 0.1) / 0.5) * (1 - ss((u - S.dur + 0.6) / 0.6))
            if a2 > 0:
                out += c3_alpha(c3_shift(hut, 1240, 600), a2)
            return out
        note = c3_note('\u2018only bonfires\u2019', t_bon + 0.2, 380, 985, size=50, sub='our paraphrase')
        S.cam = c3_keys([(0.0, (1.15, 1000, 600)), (S.dur, (1.1, 960, 600))])
        hud = c3_hud_dyn(note, S.cam)
        S.dyn = lambda u: fx.slope_fire_items(u, slope, k=1.0, seed=7, L=40) + sketches(u) + hand_dyn(u) + hud(u)
        S.night = A['night']
    return draw


def _bonfire_sketch(sk, x, y):
    """a little farm bonfire drawn in plain ink lines (no fire colour: it is a story, not the mountain)"""
    for j in range(5):
        a = -0.6 + 0.3 * j
        sk.add(seg((x + math.sin(a) * 70, y + 60), (x - math.sin(a) * 40, y + 20)), w=3.0, wob=0.3)
    for j, (dx, h) in enumerate(((-30, 90), (0, 130), (28, 100))):
        sk.add(smooth((x + dx - 18, y + 20), (x + dx - 10, y + 20 - h * 0.5), (x + dx, y + 20 - h), (x + dx + 10, y + 20 - h * 0.5),
                      (x + dx + 18, y + 20)), w=2.4, wob=0.4)
    sk.add(smooth((x + 10, y - 120), (x - 20, y - 170), (x + 20, y - 220), (x - 10, y - 270)), w=1.6, a=0.6, wob=0.5)


def _hut_sketch(sk, x, y):
    """an empty hut, its roof catching (plain ink)"""
    sk.add(sets.closed(cards._rect(x - 90, y - 40, x + 90, y + 70)), w=2.6, wob=0.3)
    sk.add(poly((x - 110, y - 40), (x, y - 120), (x + 110, y - 40)), w=2.6, wob=0.3)
    sk.add(sets.closed(cards._rect(x - 20, y + 10, x + 20, y + 70)), w=2.0, wob=0.2)
    for j in range(3):
        sk.add(smooth((x - 40 + 40 * j, y - 90), (x - 50 + 40 * j, y - 140), (x - 30 + 40 * j, y - 180)), w=1.8, a=0.7, wob=0.4)


def d4803_snore(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_stabiae(sk, 'courtyard', pre=True, seed=95, tod='lamp', ash=0.15)
        dx_, dy_ = A['door']
        sx, sy = A['servants']
        t_bed = S.t(TM.w(48, 'goes to bed'))
        t_sn = S.t(TM.w(48, 'snoring'))
        sv = [c3_Fig('servant', 'side', s=1.0, f=1, mode='sil', L=60, held='lamp'),
              c3_Fig('townsman', 'side', s=1.0, f=1, mode='sil', L=60.5)]

        def people(u):
            out = sv[0].items(sx, sy, pose='stand')
            out += sv[1].items(sx - 110, sy + 6, pose='listen' if u > t_sn - 0.6 else 'stand_still')
            fxp = sv[0].anchor('flame', sx, sy, pose='stand')
            out += fx.lamp_items(u, fxp[0], fxp[1], r=150, k=1.0)
            return out

        def snore(u):
            out = []
            if u < t_sn - 0.8:
                return out
            for j in range(3):
                ph = ((u - t_sn + 0.8) * 0.5 + j / 3) % 1.0
                y = dy_ - 220 - 220 * ph
                xs = np.linspace(dx_ + 40, dx_ + 150, 12)
                ys = y + 7 * np.sin(xs * 0.12 + u * 3)
                out.append(('s', np.stack([xs + 30 * ph, ys], 1), 2.0, 0.8 * math.sin(math.pi * ph), 70))
            return out

        def fall(u):
            return fx.pumice_items(u, (-40, -40, 1960, 1100), rate=0.7, weight='white', size=0.8, ground=A['ground'],
                                   seed=31, L=72, speed=470)
        S.cam = c3_keys([(0.0, (1.1, (sx + dx_) / 2, 620)), (S.dur, (1.4, dx_ - 60, dy_ - 200))])
        _st = c3_hud_dyn(c3_strip(22.4, 1.0, night=True), S.cam)
        S.dyn = lambda u: people(u) + snore(u) + fall(u) + _st(u)
        S.night = A['night']
    return draw


# =================================================================== p49: THE RE-HOOK
def d4901_rehook(TM):
    def draw(S):
        sk = S.sk
        H = 23.8
        st = cards.clock_strip(sk, 'full', t0=-0.6, dur=1.0, hour=13.0, upto=13.0, deposit=0.85)
        del sk.items[-3:]
        ink = st['dyn']['ink']
        X = st['x']
        (ya0, ya1), (yb0, yb1) = st['lanes']
        mk = st['dyn']['marker']
        t_mid = S.t(TM.w(49, 'nearly midnight'))
        t_11 = S.t(TM.w(49, 'eleven hours'))
        t_wrong = S.t(TM.w(49, 'get wrong'))
        sk.on(80)
        y_top = ya0 - 170
        sk.at(t_mid)
        cards._text(sk, 'nearly midnight', X(H), y_top, size=56, font='serif_i')
        y_lo = yb1 + 140
        sk.at(t_11)
        cards._text(sk, '11 hours gone', X(18.3), y_lo, size=54, font='serif_i')
        sk.at(t_11 + 0.8)
        cards._text(sk, 'about 7 to come', X(28.0), y_lo, size=54, font='serif_i')
        # under 'get wrong': a bracket over the blank (what most people think has already happened)
        boxes = [cards.text_box_world('nearly midnight', X(H), y_top, 56, 'serif_i', pad=10),
                 cards.text_box_world('11 hours gone', X(18.3), y_lo, 54, 'serif_i', pad=10),
                 cards.text_box_world('about 7 to come', X(28.0), y_lo, 54, 'serif_i', pad=10)]
        S.cam = cards.safe_cam(c3_keys([(0.0, (1.0, 960, 540)), (t_wrong, (1.04, 940, 540)), (t_11 + 0.6, (1.06, 960, 560)),
                                        (S.dur, (1.2, X(27.0), 580))]), boxes)
        h = lambda u: 13.0 + (H - 13.0) * ss((u + 0.3) / 2.2)
        S.dyn = lambda u: ink(h(u)) + mk(u, h(u))
    return draw


def d4902_plan(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', t0=-1.0, pre=False, dur=1.3, ink_from=0.6, seed=111, dots=0)
        dots = A['dyn']['dots']
        t_alive = S.t(TM.w(49, 'still alive'))
        fx_, fy_ = A['forum']
        # most of the town has gone out of the gates; those left stay solid ink: still alive
        lab = c3_note('still alive', t_alive, 960, 985, size=60)
        S.cam = c3_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.3, fx_ + 200, fy_ - 20))])
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: dots(0.6 + 1.15 * u, mode='left', k=0.12, n=300) + hud(u)
        S.night = 0.0
    return draw


# =================================================================== p50: Herculaneum; walked out of
def d5001_herc(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_herculaneum(sk, 'bluff', t0=-1.0, pre=False, dur=1.3, ink_from=0.65, seed=101, tod='night')
        glows = A.get('glows', [])
        t_bar = S.t(TM.w(50, 'barely been touched'))

        def lamps(u):
            out = []
            for j, (x, y, r) in enumerate(glows[::2]):
                fl = 0.75 + 0.25 * math.sin(u * (2.0 + 0.3 * (j % 4)) + j)
                out.append(('w', ellpoly(x + 40, y, r * 0.5, r * 0.4, 16), ink2.GLOW, 0.25 * fl, 9))
            return out
        cap = c3_caption('HERCULANEUM', 0.4, x=120, y=985, size=56, lift=0.6)
        lab = c3_note('almost untouched', t_bar + 0.2, 1500, 985, size=52)
        S.cam = c3_keys([(0.0, (1.25, 760, 470)), (S.dur, (1.25, 1180, 470))])
        hud = c3_hud_dyn(c3_cat(cap, lab), S.cam)
        _st = c3_hud_dyn(c3_strip(23.6, 1.15, night=True), S.cam)
        S.dyn = lambda u: lamps(u) + hud(u) + _st(u)
        S.night = A['night']
    return draw


def d5002_walkout(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_gate(sk, 'tombs', pre=True, seed=72, tod='lamp', ash=0.9, x0=-200, width=2900)
        (lx0, ly), (lx1, _) = A['lane']
        gy = A['ground'](960)
        t_storm = S.t(TM.w(50, 'storm of stones'))
        t_walk = S.t(TM.w(50, 'walked out'))
        party = [('townsman', 'lamp', 0.0, 1.0), ('townswoman', 'bundle', -160, 0.97), ('child', None, -240, 1.03),
                 ('old', None, -380, 0.92), ('townsman', 'lamp', -520, 1.0), ('townswoman', 'lamp', -680, 0.98)]
        figs = [(c3_Fig(w, 'side', s=0.8, f=1, L=60 + j, held=h, mode='sil'), dx, sp, h) for j, (w, h, dx, sp) in enumerate(party)]
        V = 70.0

        def walkers(u):
            out = []
            for (F, dx, sp, h) in figs:
                x = 820 + dx + V * u * sp
                y = A['ground'](x)
                out += F.items(x, y, pose='walk', phase=u * 0.9 * sp + dx * 0.01)
                if h == 'lamp':
                    fp = F.anchor('flame', x, y, pose='walk', phase=u * 0.9 * sp + dx * 0.01)
                    out += fx.lamp_items(u, fp[0], fp[1], r=110, k=0.9, seed=int(-dx))
            return out

        def fall(u):
            r = 1.3 + 0.8 * ss((u - t_storm + 0.5) / 1.0)
            return fx.pumice_items(u, (-200, -40, 2700, 1100), rate=r, weight='mixed', size=0.95, ground=A['ground'],
                                   seed=47, L=70, speed=470)
        strip = c3_strip(23.9, 1.2, night=True)
        S.cam = lambda u: (1.12, 820 + V * 0.95 * u, 600)
        hud = c3_hud_dyn(strip, S.cam)
        S.dyn = lambda u: walkers(u) + fall(u) + hud(u)
        S.night = A['night']
    return draw


def d5003_column(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'long', pre=True, seed=21, tod='night')
        summit = A['summit']
        t_not = S.t(TM.w(50, 'has not happened'))
        col = c3_Column(summit, lambda u: 1.0, L=30, glow=1.0, h=760, scale=0.9, wind=1, spread=1.0, seed=3, fallout=0.9,
                        night=1.0, dark=0.75, kw_fun=lambda u: dict(lightning=0.6 + 0.4 * math.sin(u * 1.7)))

        def light(u):
            return fx.lightning_items(u, (summit[0] - 200, 120, summit[0] + 500, summit[1] - 200), k=0.8, seed=13, L=34)
        lab = c3_note('what turns it into Pompeii', t_not - 1.4, 960, 900, size=54, sub='has not happened yet') if False else \
            c3_note('what turns it into Pompeii has not happened yet', t_not - 0.6, 960, 985, size=50)
        # a long tilt up from the glowing base to the crown
        S.cam = c3_keys([(0.0, (1.6, summit[0], summit[1] - 40)), (S.dur, (1.05, summit[0] + 260, 420))])
        hud = c3_hud_dyn(lab, S.cam)
        S.dyn = lambda u: col.items(u) + light(u) + hud(u)
        S.night = A['night']
    return draw


# =================================================================== the chapter
def shots(TM):
    W_ = lambda k, ph: _cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(36), 'III'),
        Shot(TM.card_end(36), d3601_rail(TM), name='3601 the heavy man at the rail', seed=361),
        Shot(W_(36, 'He has written'), d3602_shelves(TM), name='3602 37 books', seed=362),
        Shot(W_(36, 'and a strange cloud'), d3603_scroll(TM), name='3603 a strange cloud is his subject', seed=363),
        Shot(TM.ps(37) - 0.3, d3701_boat(TM), name='3701 a light, fast boat', seed=371),
        Shot(W_(37, 'and he offers'), d3702_offer(TM), name='3702 he offers his nephew a place', seed=372),
        Shot(TM.sent_end(37, 1), d3703_tablet(TM), name='3703 the nephew would rather work', seed=373),
        Shot(TM.ps(38) - 0.3, d3801_runner(TM), name='3801 a note arrives', seed=381),
        Shot(TM.sent_end(38, 1), d3802_tablets(TM), name='3802 from Rectina', seed=382),
        Shot(W_(38, 'whose villa'), d3803_villa_map(TM), name='3803 no way out but by sea', seed=383),
        Shot(TM.ps(39) - 0.3, d3901_slips(TM), name='3901 that changes the trip', seed=391),
        Shot(TM.sent_end(39, 1), d3902_warship(TM), name='3902 the warships of the fleet', seed=392),
        Shot(W_(39, 'meaning to bring'), d3903_fleet_map(TM), name='3903 anyone along that shore', seed=393),
        Shot(TM.ps(40) - 0.3, d4001_bay(TM), name='4001 straight for it', seed=401),
        Shot(TM.sent_end(40, 1), d4002_deck(TM), name='4002 notes on each new shape', seed=402),
        Shot(TM.ps(41) - 0.3, d4101_strip(TM), name='4101 the other clock', seed=411),
        Shot(TM.sent_end(41, 1), d4102_gauge(TM), name='4102 more than half a metre', seed=412),
        Shot(W_(41, 'and the first roofs'), d4103_beam(TM), name='4103 the first roofs creak', seed=413),
        Shot(TM.ps(42) - 0.3, d4201_ashdeck(TM), name='4201 ash on the decks', seed=421),
        Shot(W_(42, 'then pumice'), d4202_stones(TM), name='4202 pumice and blackened stones', seed=422),
        Shot(TM.sent_end(42, 1), d4203_bow(TM), name='4203 shallows, shore blocked', seed=423),
        Shot(TM.ps(43) - 0.3, d4301_stern(TM), name='4301 the helmsman advises turning back', seed=431),
        Shot(TM.sent_end(43, 1), d4302_quote(TM), name='4302 quote: Fortune befriends the brave', seed=432),
        Shot(TM.ps(44) - 0.3, d4401_course(TM), name='4401 to Stabiae; the wind; Rectina', seed=441),
        Shot(TM.ps(45) - 0.3, d4501_doorstep(TM), name='4501 the tablets where they were put down', seed=451),
        Shot(W_(45, 'Nobody knows'), d4502_blank(TM), name='4502 not known', seed=452),
        Shot(TM.ps(46) - 0.3, d4601_shore(TM), name='4601 Stabiae: loaded ships', seed=461),
        Shot(TM.sent_end(46, 1), d4602_embrace(TM), name='4602 the embrace', seed=462),
        Shot(W_(46, 'and asks'), d4603_bath(TM), name='4603 the bath', seed=463),
        Shot(TM.ps(47) - 0.3, d4701_dinner(TM), name='4701 dinner, cheerful', seed=471),
        Shot(TM.sent_end(47, 1), d4702_doorway(TM), name='4702 a performance for the household', seed=472),
        Shot(TM.ps(48) - 0.3, d4801_window(TM), name='4801 sheets of flame on the mountain', seed=481),
        Shot(TM.sent_end(48, 1) if False else W_(48, 'He tells them'), d4802_wave(TM), name='4802 only bonfires', seed=482),
        Shot(W_(48, 'then he goes'), d4803_snore(TM), name='4803 he snores', seed=483),
        Shot(TM.ps(49) - 0.3, d4901_rehook(TM), name='4901 RE-HOOK: nearly midnight', seed=491),
        Shot(W_(49, 'and almost everyone'), d4902_plan(TM), name='4902 still alive', seed=492),
        Shot(TM.ps(50) - 0.3, d5001_herc(TM), name='5001 Herculaneum almost untouched', seed=501),
        Shot(TM.sent_end(50, 1), d5002_walkout(TM), name='5002 a storm most people walked out of', seed=502),
        Shot(W_(50, 'what turns it'), d5003_column(TM), name='5003 not happened yet', seed=503),
    ]

"""Myths in Ink, film 2 (Ragnarok): CHAPTER I "Balder's Dreams", voice parts p6-p16.

Balder sleeps badly (p6), the council and Odin's ride down past the hound (p7), the grave at the eastern door and the
dead woman who rises complaining (p8, quote card Baldrs draumar 5), the false name, Hel's decked benches and
'unwilling I spake' (p9), Hod and the branch: victim, hand and wood (p10), Frigg's oaths, the list drawn as named
(p11), the game in the ring (p12), Loki at the loom and the mistletoe, the FIRST colour of the film (p13), Hod given
the sprig and guided (p14), Balder falls and the gods cannot act on sanctuary ground (p15), and Voluspa's few lines
(p16).

Every action is timed from the voice with TM.w / TM.we / TM.ps (never fixed seconds), so it follows the real narration.
Helpers made here (the kit lacks them; all prefixed ch1_): ch1_dream (the unfinished pale sketch of a falling figure
over the sleeper), ch1_rider (Sleipnir with Odin in the saddle, one frame), ch1_seeress_rise (the Seeress rising out of
the turf, cached by rise level), ch1_breath (chant marks), ch1_emblem (the parties of Frigg's contract as small ink
emblems), ch1_quote (a kit quote card whose lines and marks ink as they are spoken), ch1_rock (a rock for the hound),
ch1_thrown (stones and spears in flight).
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, quad, bez, rot, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss, lerp
import cards
import sets
import cast
import beasts
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, FIRE, EMBER,
                 IRON, GOLDH)

TAU = 2 * math.pi


# ======================================================================= small helpers
def _cam_keys(keys):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys"""
    def cam(u):
        return env(u, keys)
    return cam


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _ink(sk, t0, dur, fn, layer=None):
    """run fn() with the cursor at t0 (and on layer) and squeeze what it draws into [t0, t0 + dur]"""
    i0 = len(sk.items)
    L0 = sk.layer
    if layer is not None:
        sk.on(layer)
    sk.at(t0)
    r = fn()
    cards._fit(sk, i0, t0, dur, stretch=False)
    sk.on(L0)
    return r


def _fig(sk, fig, x, y, s=1.0, f=1, layer=20, t0=-50.0, dur=1.0, **kw):
    """a cast figure inked into sk between t0 and t0 + dur (t0 < 0: already drawn)"""
    return _ink(sk, t0, dur, lambda: cast.put(sk, fig, x, y, s, f, **kw), layer)


def _bfig(sk, F, x, y, s=1.0, f=1, layer=20, t0=-50.0, dur=1.0, ang=0.0):
    """a beasts rig inked into sk between t0 and t0 + dur"""
    return _ink(sk, t0, dur, lambda: beasts.put(sk, F, x, y, s, f, ang=ang), layer)


def _static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def _move(items, dx=0.0, dy=0.0, c=None, ang=0.0, k=1.0):
    """dynamic items moved by (dx, dy), turned by ang about c and scaled by k about c"""
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
            continue
        P = np.asarray(it[1], float)
        if c is not None and (ang or k != 1.0):
            P = rot((P - c) * k + c, c, ang) if ang else (P - c) * k + c
        P = P + (dx, dy)
        if it[0] in ('s', 'r') and k != 1.0:
            out.append((it[0], P, it[2] * k ** 0.6) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def _fade(items, a):
    """dynamic items with their alpha multiplied by a"""
    out = []
    for it in items:
        if it[0] in ('s', 'r'):
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 'w':
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 't':
            out.append(it[:2] + (it[2] * a,) + it[3:])
        else:
            out.append(it[:2] + (it[2] * a,) + it[3:])
    return out


def _relayer(items, L):
    """dynamic items moved onto layers L + (their layer - min layer)"""
    if not items:
        return items
    lo = min(it[-1] for it in items)
    return [it[:-1] + (L + (it[-1] - lo),) for it in items]


def ch1_hud(fn, seed=3):
    """timed items drawn by fn(sk) in SCREEN coordinates (a quote strip, a caption) for ch1_hud_dyn"""
    sk = Sketch(seed)
    sk.at(0.0)
    fn(sk)
    return myth.soften_fades(sk.items)


def ch1_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u, mapped into the world for the camera at u, so they stay put on the
    screen while the camera moves under them"""
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        out = []
        for it in at_time(items, u):
            if it[0] == 't':
                pay = dict(it[1])
                pay['x'] = cx + (pay['x'] - 960) / z
                pay['y'] = cy + (pay['y'] - 540) / z
                pay['size'] = pay['size'] / z
                pay['track'] = pay.get('track', 0) / z
                out.append(('t', pay) + tuple(it[2:]))
                continue
            P = (np.asarray(it[1], float) - o) / z + c
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] / z) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return out
    return dyn


def ch1_cull(sk, box, i0=0):
    """drop the items of sk.items[i0:] that lie wholly outside box (x0, y0, x1, y1): a close shot of a big drawn
    world only renders what the camera can see (keeps frames inside the time budget)"""
    x0, y0, x1, y1 = box
    keep = sk.items[:i0]
    for it in sk.items[i0:]:
        if it[0] == 't':
            keep.append(it)
            continue
        P = np.asarray(it[1], float)
        if P[:, 0].max() < x0 or P[:, 0].min() > x1 or P[:, 1].max() < y0 or P[:, 1].min() > y1:
            continue
        keep.append(it)
    sk.items[:] = keep


# ======================================================================= ch1 helpers
def ch1_dream(sk, x, y, s, t0, dur, a=0.5, seed=3, done=0.8):
    """the dream over the sleeper: a few broken, pale strokes of a falling figure, never finished. Only the figure's
    main contour lines, each cut short (at most `done` of its length), no paper fill and no wash: a sketch in the air,
    not a ghost of a figure. Inked between t0 and t0 + dur."""
    tmp = Sketch(seed)
    tmp.at(0)
    cast.put(tmp, cast.balder('fall', t=0.45), 0, 0, s, 1)
    lines = [it for it in tmp.items if it[0] == 's' and ink2.plen(np.asarray(it[1])) > 30]
    rng = np.random.default_rng(seed)
    rng.shuffle(lines)
    lines = lines[:max(6, int(len(lines) * 0.8))]
    lines.sort(key=lambda it: it[-2])
    n = len(lines)
    for i, it in enumerate(lines):
        P = np.asarray(it[1], float)
        f = rng.uniform(min(0.45, done * 0.7), done)
        P = ink2.cut(P, f) + (x, y)
        if len(P) < 2:
            continue
        sk.items.append(('s', P, max(1.6, it[2] * 0.9), a * rng.uniform(0.75, 1.0), sk.layer, t0 + dur * i / n, dur / n * 2.5))


_RIDER = {}


def ch1_rider(u, x, y, s, f=-1, phase=0.0, gait='gallop', layer=60, pose='ride_lean', ang=0.0, steps=16):
    """Sleipnir with Odin in the saddle as dynamic items for one frame. (x, y) = the horse's feet. The gallop is
    cached in `steps` phases (built once at the origin, then scaled and moved)."""
    q = int(round((phase % 1.0) * steps)) % steps
    key = (q, gait, pose, f, layer)
    if key not in _RIDER:
        F = beasts.sleipnir(q / steps, gait)
        its = beasts.items(F, 0.0, 0.0, 1.0, f, layer, 0.0)
        sad = beasts.anchor(F, 'saddle', 0.0, 0.0, 1.0, f, 0.0)
        its += cast.dynfig(0.0, cast.odin, sad[0], sad[1], 1.0, f, layer=layer + 10, pose=pose, flames=False)
        _RIDER[key] = its
    return _move(_RIDER[key], x, y, c=np.array([0.0, 0.0]), ang=ang, k=s)


class ch1_seeress_rise:
    """the Seeress rising out of the turf at (x, y) as dynamic items, cached by rise level (0..1 in `levels` steps).
    pose may change once risen (pose_at(u))."""

    def __init__(self, x, y, s, f=-1, layer=6, levels=18):
        self.x, self.y, self.s, self.f, self.L, self.n = x, y, s, f, layer, levels
        self.cache = {}

    def items(self, rise, pose='rise'):
        q = int(round(max(0.0, min(1.0, rise)) * self.n))
        key = (q, pose)
        if key not in self.cache:
            def fn(sk):
                sk.on(self.L)
                cast.put_seeress(sk, cast.seeress(pose), self.x, self.y, self.s, self.f, rise=q / self.n)
            self.cache[key] = _static(fn) if q > 0 else []
        return self.cache[key]


def ch1_breath(sk, x, y, t0, dur, n=5, s=1.0, a=0.75, seed=4):
    """the chant: small ink marks rising from the mouth like breath, one after another, curling up and away"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        tt = t0 + dur * i / n
        dx = rng.uniform(10, 40) * s
        yy = y - 30 * s * i
        P = smooth((x + dx, yy), (x + dx + 18 * s, yy - 14 * s), (x + dx + 8 * s, yy - 30 * s),
                   (x + dx + 26 * s, yy - 44 * s))
        sk.items.append(('s', P, 1.6 * s ** 0.6, a * (1 - 0.1 * i), sk.layer, tt, 0.35))


def ch1_rock(sk, x, y, w, h, seed=7, col=STONE, a=0.55):
    """a rough rock with a flat top; (x, y) = the middle of its top (where a beast stands), w x h"""
    rng = np.random.default_rng(seed)
    pts = [(x - w * 0.55, y + h), (x - w * 0.5, y + h * 0.4), (x - w * 0.42, y + 4), (x - w * 0.1, y - 2),
           (x + w * 0.25, y + 2), (x + w * 0.46, y + h * 0.3), (x + w * 0.56, y + h)]
    P = smooth(*[(px + rng.normal(0, 3), py + rng.normal(0, 2)) for px, py in pts])
    body = np.vstack([P, [(x + w * 0.6, y + h + 40), (x - w * 0.6, y + h + 40)]])
    sk.occ(body)
    sk.add(P, w=3.0, a=0.95)
    sk.wash(body, col, a)
    for k in range(5):
        xx = x + rng.uniform(-0.4, 0.4) * w
        yy = y + rng.uniform(0.25, 0.8) * h
        sk.add(smooth((xx, yy), (xx + rng.uniform(10, 30), yy + rng.uniform(5, 20)),
                      (xx + rng.uniform(20, 50), yy + rng.uniform(15, 40))), w=1.3, a=0.55)


# ======================================================================= p6: the sleeper
BED_SEED = 231
BAL_BED = dict(x=1010, y=668, s=1.42)       # Balder lying on the bed (hip point on the mattress)
DREAM = (1080, 572, 1.0)                   # the dream sketch: inside the bed closet above him
DREAM_GLOW = ellpoly(1020, 470, 250, 130)


def _bed(sk, pre=True, t0=0.0, dur=None):
    return sets.set_hall(sk, 'bed', t0=t0, pre=pre, layer=0, dur=dur, seed=BED_SEED)


def _sleeper(sk, t0=-50.0, dur=1.0):
    return _fig(sk, cast.balder('asleep'), BAL_BED['x'], BAL_BED['y'], BAL_BED['s'], 1, layer=20, t0=t0, dur=dur)


def d011_sleeper(TM):
    """p6 in ONE take (the old cut at 'the son of' fell inside the sentence): the bed hall is well under way at the
    cut; the sleeper inks on 'a god', the dream on 'sleeps badly'; the camera eases back as Odin and Frigg come to
    the bedside on their names (the family tree beside them), and the dream comes again on 'dreams night after
    night' while the camera settles in."""
    def draw(S):
        sk = S.sk
        A = _bed(sk, pre=False, t0=-2.3, dur=3.1)
        t_god = S.t(TM.w(6, 'a god'))
        _sleeper(sk, t0=max(0.3, t_god - 0.4), dur=1.3)
        # the dream: a pale unfinished falling figure above him, from 'sleeps badly'
        t_b = S.t(TM.w(6, 'sleeps badly'))
        sk.on(15)
        t_o = S.t(TM.w(6, 'Odin'))
        ch1_dream(sk, *DREAM, t_b, max(2.5, t_o - t_b - 0.5), a=0.9)
        sk.at(t_b - 0.2)
        sk.glow(DREAM_GLOW, a=0.7, dur=1.4)
        t_f = S.t(TM.w(6, 'Frigg'))
        g = A['ground']
        _fig(sk, cast.frigg('by_bed'), 1490, g(1490), 1.5, -1, layer=40, t0=t_f - 0.2, dur=1.1)
        _fig(sk, cast.odin('look_down'), 1660, g(1660), 1.55, -1, layer=60, t0=t_o - 0.3, dur=1.2)
        sk.on(90)
        cards.family_tree(sk, 'baldr', t0=t_o, dur=max(1.2, t_f + 0.6 - t_o), x=440, y=215, lift=0.85)
        # 'dreams night after night': the dream strokes come again, a little further on
        t_d = S.t(TM.w(6, 'dreams night'))
        sk.on(16)
        ch1_dream(sk, *DREAM, t_d, max(2.0, S.dur - t_d - 0.6), a=0.85, seed=11, done=0.7)
        S.night = A['night']
        fl = A['dyn']['flames']
        S.dyn = lambda u: fl(u)
        S.cam = _cam_keys([(0.0, (1.16, 960, 585)), (t_b + 1.0, (1.24, 990, 600)), (t_o - 0.5, (1.22, 1000, 596)),
                           (t_f + 0.8, (1.0, 990, 540)), (t_d, (1.02, 980, 545)), (S.dur, (1.14, 920, 575))])
    return draw


# ======================================================================= p7: the council and the ride
FIELD_W = 2400
FIELD_SEED = 211


def _field(sk, pre=True, t0=0.0, dur=None, variant='ring', **kw):
    return sets.set_field(sk, variant, t0=t0, pre=pre, x0=0, width=FIELD_W if variant == 'ring' else 1920, layer=0,
                          dur=dur, seed=FIELD_SEED, **kw)


def _ring_gods(sk, A, t0=-50.0, dur=2.0, skip=(), poses=None, layer0=20, scale=1.0, mode='line'):
    """the gods standing round the ring (the near arc is left open so the centre reads). Returns the list of their
    (x, y, s, f)."""
    cx, cy, rx, ry = A['ring']
    out = []
    thetas = [200, 222, 245, 268, 292, 316, 340, 160, 138]
    order = sorted(range(len(thetas)), key=lambda i: math.sin(math.radians(thetas[i])))
    for j, i in enumerate(order):
        if i in skip:
            continue
        th = thetas[i]
        x, y = A['ring_pt'](th)
        k = (y - (cy - ry)) / (2 * ry)
        s = (0.78 + 0.22 * k) * scale
        f = 1 if math.cos(math.radians(th)) < 0 else -1
        role = 'goddess' if i % 3 == 1 else 'god'
        pose = (poses or {}).get(i, 'ring')
        F = cast.crowd(role, pose, variant=i)
        _fig(sk, F, x, y, s, f, layer=layer0 + 12 * j, t0=t0 + dur * j / len(order) * 0.7, dur=dur * 0.35)
        out.append((x, y, s, f, i))
    return out


def d013_council(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=False, t0=-1.4, dur=2.2)      # well under way at the cut
        g = A['ground']
        cx, cy, rx, ry = A['ring']
        _ring_gods(sk, A, t0=0.1, dur=2.0, skip=(5,))
        # Sleipnir stands saddled at the right, by the oak
        hx = 2010
        H = beasts.sleipnir(0.0, 'stand')
        t_s = S.t(TM.w(7, 'saddles'))
        t_e = S.t(TM.w(7, 'eight-legged'))
        _bfig(sk, H, hx, g(hx) + 40, 0.95, 1, layer=150, t0=min(t_s - 1.2, 3.5), dur=1.4)
        # Odin turns away from the ring and walks to the horse
        ox0 = A['ring_pt'](316)[0]
        oy = cy + ry * 0.55
        t_w = S.t(TM.w(7, 'in a short'))
        t_m = t_s - 0.15
        sad = beasts.anchor(H, 'withers', hx, g(hx) + 40, 0.95, 1)
        ox1 = sad[0] - 120
        oy1 = g(hx) + 40

        def odin_x(u):
            return ox0 + (ox1 - ox0) * ss((u - t_w) / max(0.5, t_m - t_w))

        def odin_y(u):
            return oy + (oy1 - oy) * ss((u - t_w) / max(0.5, t_m - t_w))
        tmp = Sketch(3)
        _fig(tmp, cast.odin('stand'), ox0, oy, 0.92, 1, layer=140, t0=0.2, dur=1.0)
        O0 = tmp.items

        def dyn(u):
            if u < t_w:
                return at_time(O0, u)
            if u < t_m:
                return cast.dynfig(u, cast.odin, odin_x(u), odin_y(u), 0.92 + 0.06 * ss((u - t_w) / (t_m - t_w)), 1,
                                   layer=160, walk=1.2, pose='walk')
            return cast.dynfig(u, cast.odin, ox1, oy1, 0.98, 1, layer=160, pose='mount')
        S.dyn = dyn
        S.night = 0.0
        # kept inside the field's drawn width (2400): no bare paper past its right edge
        S.cam = _cam_keys([(0.0, (1.0, 1150, 560)), (t_w, (1.02, 1150, 560)), (t_m, (1.12, 1540, 600)),
                           (t_e, (1.2, 1595, 630)), (S.dur, (1.24, 1620, 640))])
    return draw


ROAD_W = 3200


def d014_ride(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_helroad(sk, 'ridges', t0=-1.3, pre=False, width=ROAD_W, layer=0, dur=2.0, seed=251)      # under way at the cut
        road = np.array(sorted(A['road'], key=lambda p: -p[0]), float)      # from the top right down to the left
        # the rider runs down the road (resampled by length)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(road, axis=0).T))])
        t_r = 0.4
        t_end = S.dur
        t_h = S.t(TM.w(7, 'a hound'))
        # the hound on its rock, at the lower left, beside the road
        hxr, hyr = 760, 905
        ch_r = lambda: ch1_rock(sk, hxr, hyr, 300, 160, seed=12, col=STONE, a=0.5)
        _ink(sk, t_h - 1.2, 0.6, ch_r, layer=120)
        G = beasts.wolf('howl_stand', kind='garm')
        _bfig(sk, G, hxr - 10, hyr + 2, 1.25, -1, layer=135, t0=t_h - 0.7, dur=1.0)

        def pos(u):
            k = min(1.0, max(0.0, (u - t_r) / (t_end - t_r)))
            k = 0.08 + 0.92 * (k * 0.75 + 0.25 * ss(k))
            L = d[-1] * k
            x = float(np.interp(L, d, road[:, 0]))
            y = float(np.interp(L, d, road[:, 1]))
            return x, y, 0.32 + 0.5 * k
        S.night = A['night']
        par = A['par']

        def dyn(u):
            x, y, s = pos(u)
            return ch1_rider(u, x, y + 6, s, -1, phase=u * 2.2, layer=60)
        S.dyn = dyn

        def cam(u):
            x, y, s = pos(u)
            cx = min(2240, max(960, x - 120))
            cy = min(640, max(420, y - 60))
            return (1.0, cx, cy)
        S.cam = cam
    return draw


# ======================================================================= p8-p10: the grave at the eastern door
GRAVE_SEED = 201
OD_G = dict(x=486, s=1.55)                  # Odin at the grave (x; y from the ground): as ch0 stages him
SEER = dict(x=1075, s=1.55, dy=6)           # the Seeress at the mound top (as ch0: mound x, mound y + 6)
GRAVE2 = (1.42, 780, 640)                   # the camera's two-shot at the grave


def _grave(sk, pre=True):
    """the grave close, exactly as the cold open (ch0) left it: its set plus ch0's tufts and mound light"""
    try:
        from ch0 import ch0_grave
        return ch0_grave(sk, 'close', pre=pre, layer=0, seed=GRAVE_SEED)
    except ImportError:
        return sets.set_grave(sk, 'close', pre=pre, layer=0, seed=GRAVE_SEED)


def _odin_grave_dyn(A, keys, layer=120):
    """Odin at the grave as dynamic items: keys [(u_from, pose)] (the last key at or before u wins)"""
    g = A['ground']
    x = OD_G['x']
    y = g(x)

    cache = {}

    def dyn(u):
        pose = keys[0][1]
        for t, p in keys:
            if u >= t:
                pose = p
        if pose not in cache:
            cache[pose] = cast.dynfig(0.0, cast.odin, x, y, OD_G['s'], 1, layer=layer, pose=pose, flames=False)
        return cache[pose]
    return dyn


def _odin_head(A, pose='arms_raised'):
    g = A['ground']
    return cast.anchor(cast.odin(pose), 'head', OD_G['x'], g(OD_G['x']), OD_G['s'], 1)


def ch1_quote(sk, lines, ref, t_band, t_lines, t_ref, marks=None, t_marks=None, **kw):
    """cards.quote_card whose parts ink as they are spoken: the band from t_band (1.0 s), each quoted line at its
    t_lines[k] (whole and quick, like all large lettering), each weather mark at t_marks[k], the reference, translator
    and green rule at t_ref."""
    i0 = len(sk.items)
    r = cards.quote_card(sk, lines, ref, t0=0.0, dur=10.0, marks=marks, **kw)
    k = Sketch(1)
    cards.runestone_band(k, cards.CARD_RECT, 0.0, 1.0)
    nb = len(k.items)
    its = sk.items[i0:]
    nm = []
    if marks:
        for kind in marks:
            k = Sketch(1)
            cards.weather_mark(k, kind, 960, 300, s=1.25)
            nm.append(len(k.items))
    out = []

    def retime(seq, a, d):
        if not seq:
            return []
        b0 = min(it[-2] for it in seq)
        b1 = max(it[-2] + it[-1] for it in seq)
        sp = max(1e-6, b1 - b0)
        return [it[:-2] + (a + (it[-2] - b0) * d / sp, max(0.04, it[-1] * d / sp)) for it in seq]
    out += retime(its[:nb], t_band, 1.0)
    j = nb
    for m, n in enumerate(nm):
        out += retime(its[j:j + n], t_marks[m], 0.5)
        j += n
    rest = its[j:]
    li = 0
    tail = []
    for it in rest:
        if it[0] == 't' and it[1]['font'] == 'serif_i' and it[1]['size'] >= cards.Q_MIN and li < len(t_lines):
            out.append(it[:-2] + (t_lines[li], 0.8))
            li += 1
        else:
            tail.append(it)
    out += retime(tail, t_ref, 0.6)
    sk.items[i0:] = out
    return r


def d015_chant(TM):
    def draw(S):
        sk = S.sk
        A = _grave(sk)
        mx, my = A['mound']
        t_c = S.t(TM.w(8, 'chants spells'))
        t_g = S.t(TM.w(8, 'until a'))
        t_r = S.t(TM.w(8, 'rises,'))
        t_k = S.t(TM.w(8, 'complaining'))
        od = _odin_grave_dyn(A, [(0, 'stand_over'), (t_c - 0.1, 'arms_raised'), (t_k + 0.3, 'stand_over')])
        hx, hy = _odin_head(A)
        sk.on(140)
        ch1_breath(sk, hx + 40, hy - 10, t_c + 0.2, max(1.5, t_g - t_c), n=6, s=1.6)
        sk.at(t_c)
        sk.glow(ellpoly(hx + 90, hy - 80, 150, 120), a=0.35, dur=1.0)
        R = ch1_seeress_rise(SEER['x'], my + SEER['dy'], SEER['s'], -1, layer=A['behind_layer'])
        turf = A['dyn']['turf']
        t_r0 = t_g + 0.6
        t_r1 = t_r + 1.2

        def dyn(u):
            out = od(u)
            k = ss((u - t_g) / 0.9)
            out += turf(u, k=k)
            rz = ss((u - t_r0) / max(0.8, t_r1 - t_r0))
            if rz > 0:
                out += R.items(rz, 'speak' if u > t_k else 'rise')
            return out
        S.dyn = dyn
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.0, 960, 560)), (t_g, (1.12, 880, 590)), (t_r1, (1.36, 800, 630)),
                           (S.dur, (1.4, 785, 640))])
    return draw


def d016_quote(TM):
    def draw(S):
        sk = S.sk
        tl = [S.t(TM.w(8, 'I was snowed')), S.t(TM.w(8, 'and drenched'))]
        tm = [S.t(TM.we(8, 'with snow,')) - 0.25, S.t(TM.we(8, 'with rain,')) - 0.25, S.t(TM.we(8, 'with dew;')) - 0.25]
        # the band is under way at the cut and the first line inks at once (no empty card while the voice runs)
        tl[0] = 0.05
        ch1_quote(sk, ['I was snowed on with snow, and smitten with rain,', 'And drenched with dew; long was I dead.'],
                  'Baldrs draumar 5', -0.9, tl, 0.9, marks=('snow', 'rain', 'dew'), t_marks=tm)
        S.cam = drift(1.0, (960, 540), 1.03, (960, 534), S.dur)      # the reference stays title-safe
        S.night = 0.0
    return draw


def d017a_false_name(TM):
    def draw(S):
        sk = S.sk
        A = _grave(sk)
        mx, my = A['mound']
        od = _odin_grave_dyn(A, [(0, 'lean_in')])
        R = ch1_seeress_rise(SEER['x'], my + SEER['dy'], SEER['s'], -1, layer=A['behind_layer'])
        turf = A['dyn']['turf']
        hx, hy = _odin_head(A, 'lean_in')
        sk.on(140)
        ch1_breath(sk, hx + 50, hy + 10, 0.5, 1.6, n=3, s=1.4, a=0.6, seed=9)
        S.dyn = lambda u: od(u) + turf(u) + R.items(1.0, 'watch')
        S.night = A['night']
        S.cam = drift(GRAVE2[0] - 0.04, (800, 640), GRAVE2[0], GRAVE2[1:], S.dur)
    return draw


HEL_W = 2600


def d017_benches(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_hall(sk, 'hel', t0=-1.8, pre=False, width=HEL_W, layer=0, dur=2.6, bars=True, seed=241)
        t_b = S.t(TM.w(9, 'benches'))
        t_g = S.t(TM.w(9, 'gold,'))
        t_m = S.t(TM.w(9, 'the mead'))
        t_bd = S.t(TM.w(9, 'Balder,'))
        vx, vy = A['vat']
        hx, hy = A['high_seat']
        # 'decked with gold': the rings above the benches catch a gold light
        sk.on(12)
        t_g = max(0.1, t_g)          # the question ended on 'gold' just before the cut: the rings catch it at once
        sk.at(t_g - 0.2)
        for k, x in enumerate(np.arange(60, HEL_W * 0.62, 120)):
            sk.at(t_g - 0.3 + 0.05 * k)
            sk.glow(ellpoly(x, 575, 46, 46), a=0.75, dur=0.5)
            sk.wash(ellpoly(x, 575, 26, 26), GOLDH, a=0.45, dur=0.5)
        # the mead: a light on the covered vat, then on the empty high seat
        sk.at(t_m - 0.2)
        sk.glow(ellpoly(vx, vy - 20, 190, 160), a=0.55, dur=1.0)
        sk.at(t_bd - 0.3)
        sk.glow(ellpoly(hx, hy - 60, 210, 260), a=0.6, dur=1.2)
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.12, 760, 560)), (max(0.5, t_m - 1.6), (1.12, 900, 560)), (t_m - 0.2, (1.12, 1500, 580)),
                           (t_bd + 0.3, (1.18, 1980, 560)), (S.dur, (1.2, 2010, 560))])
    return draw


def d018_unwilling(TM):
    def draw(S):
        sk = S.sk
        A = _grave(sk)
        mx, my = A['mound']
        t_a = S.t(TM.w(9, 'adding'))
        t_u = S.t(TM.w(9, 'unwilling'))
        od = _odin_grave_dyn(A, [(0, 'lean_in')])
        R = ch1_seeress_rise(SEER['x'], my + SEER['dy'], SEER['s'], -1, layer=A['behind_layer'])
        turf = A['dyn']['turf']
        S.cam = _cam_keys([(0.0, GRAVE2), (t_a + 0.2, GRAVE2), (t_a + 1.6, (1.5, 790, 630)),
                           (S.dur, (1.54, 790, 628))])
        hud = ch1_hud_dyn(ch1_hud(lambda k: (k.on(200), cards.quote_from_plan(k, '018', t0=t_u - 0.45, dur=1.6,
                                                                               lift=0.8, layer=400))), S.cam)
        S.dyn = lambda u: od(u) + turf(u) + R.items(1.0, 'turn_away' if u > t_a + 0.2 else 'speak') + hud(u)
        S.night = A['night']
    return draw


def ch1_roundel(sk, cx, cy, r, t0, content, a=1.0):
    """a small round patch of lit paper with a thin ink ring, inked at t0, then content() drawn inside it (night)"""
    sk.at(t0)
    sk.glow(ellpoly(cx, cy, r * 1.25, r * 1.25), a=0.9, dur=0.5)
    sk.occ(ellpoly(cx, cy, r, r), dur=0.3)
    sk.add(ell(cx, cy, r, r), w=2.0, a=0.9 * a, dur=0.4)
    i0 = len(sk.items)
    sk.at(t0 + 0.25)
    content()
    cards._fit(sk, i0, t0 + 0.25, 0.9, stretch=False)


def ch1_branch(sk, x, y, s=1.0, seed=5):
    """a bare branch, a short forked length of wood with a few twigs (no leaves): the weapon in Baldrs draumar"""
    rng = np.random.default_rng(seed)
    a = smooth((x - 90 * s, y + 40 * s), (x - 20 * s, y + 10 * s), (x + 40 * s, y - 14 * s), (x + 95 * s, y - 44 * s))
    sk.add(a, w=4.2 * s ** 0.6, a=1.0)
    b = smooth((x - 86 * s, y + 52 * s), (x - 14 * s, y + 22 * s), (x + 44 * s, y - 2 * s), (x + 92 * s, y - 32 * s))
    sk.add(b, w=2.4 * s ** 0.6, a=0.9)
    sk.wash(np.vstack([a, b[::-1]]), (150, 112, 76), 0.6)
    for p0, p1 in [((-10, 14), (10, -40)), ((30, -6), (64, -2)), ((55, -24), (70, -66)), ((-50, 30), (-62, -6))]:
        P = quad((x + p0[0] * s, y + p0[1] * s), (x + (p0[0] + p1[0]) / 2 * s + 6 * s, y + (p0[1] + p1[1]) / 2 * s),
                 (x + p1[0] * s, y + p1[1] * s))
        sk.add(P, w=1.8 * s ** 0.6, a=0.9)


def _mini_bust(sk, who, cx, cy, s=0.3, expr='calm', f=1):
    F = cast.norse_bust(who, expr=expr)
    cast.put(sk, F, cx - 70 * s * f, cy + 260 * s, s, f)


def d019_names(TM):
    def draw(S):
        sk = S.sk
        A = _grave(sk)
        mx, my = A['mound']
        t_h = S.t(TM.w(10, 'Hod,'))
        t_br = S.t(TM.w(10, "Balder's own"))
        t_w = S.t(TM.w(10, 'a branch;'))
        od = _odin_grave_dyn(A, [(0, 'lean_in')])
        R = ch1_seeress_rise(SEER['x'], my + SEER['dy'], SEER['s'], -1, layer=A['behind_layer'])
        turf = A['dyn']['turf']
        sk.on(220)
        ch1_roundel(sk, 1480, 300, 118, t_h - 0.2, lambda: _mini_bust(sk, 'hod', 1480, 300, 0.33, f=-1))
        sk.on(232)
        sk.at(t_h + 0.35)
        cards.label(sk, 'Hod', 1480, 462, size=40, dur=0.3)
        sk.at(t_br)
        cards._text(sk, "Balder's brother", 1480, 510, size=36, font='serif_i', dur=0.3)
        sk.on(240)
        ch1_roundel(sk, 1770, 560, 118, t_w - 0.15, lambda: ch1_branch(sk, 1770, 566, 0.95))
        S.dyn = lambda u: od(u) + turf(u) + R.items(1.0, 'speak')
        S.night = A['night']
        S.cam = _cam_keys([(0.0, (1.2, 1180, 520)), (t_h, (1.22, 1240, 500)), (t_w + 0.6, (1.24, 1380, 520)),
                           (S.dur, (1.25, 1400, 520))])
    return draw


def d020_father(TM):
    def draw(S):
        sk = S.sk
        S.night = 0.72
        t_b = S.t(TM.w(10, 'so before'))
        t_f = S.t(TM.w(10, 'the father'))
        t_v = S.t(TM.w(10, 'the victim,'))
        t_hd = S.t(TM.w(10, 'the hand'))
        t_wd = S.t(TM.w(10, 'the wood.'))
        # a faint ground of night: no set, the three things the father now knows, and the father
        xs = [930, 1300, 1670]
        y = 470
        sk.on(20)
        ch1_roundel(sk, xs[0], y, 150, 0.02, lambda: _mini_bust(sk, 'balder', xs[0], y + 6, 0.42, f=-1))
        sk.on(40)
        ch1_roundel(sk, xs[1], y, 150, 0.6, lambda: _mini_bust(sk, 'hod', xs[1], y + 6, 0.42, f=-1))
        sk.on(60)
        ch1_roundel(sk, xs[2], y, 150, 1.2, lambda: ch1_branch(sk, xs[2], y + 8, 1.2))
        sk.on(100)
        _fig(sk, cast.norse_bust('odin', expr='stern'), 300, 1120, 1.25, 1, layer=100, t0=t_f - 0.5, dur=1.2)
        sk.on(120)
        # full build 5 (Gemini): the two busts read alike, so each roundel names its god under its role
        for x, t, txt, nm in zip(xs, (t_v, t_hd, t_wd), ('the victim', 'the hand', 'the wood'), ('Balder', 'Hod', None)):
            sk.at(t - 0.1)
            sk.glow(_rect(x - 130, y + 175, x + 130, y + (300 if nm else 245)), a=0.6, dur=0.4)
            cards._text(sk, txt, x, y + 210, size=48, font='serif_i', dur=0.3)
            if nm:
                cards._text(sk, nm.upper(), x, y + 268, size=36, font='serif', dur=0.25)
        S.cam = _cam_keys([(0.0, (1.08, 1300, 520)), (t_f - 0.6, (1.05, 1150, 540)), (t_f + 1.0, (1.0, 960, 540)),
                           (S.dur, (1.04, 980, 540))])
    return draw


# ======================================================================= p11: Frigg's contract
FRIGG_SEED = 233
FS = dict(s=1.35)    # Frigg in the set's high seat: her seat point on the set's seat point


def ch1_frigg_in_seat(**kw):
    """cast.frigg seated without the rig's own chair (its box and front post): she sits in the set's high seat"""
    F = cast.frigg(**kw)
    F.parts = [p for p in F.parts if p['lo'] not in (-3, -2.5)]
    return F


def _frigg_hall(sk, pre=True, t0=0.0, dur=None):
    return sets.set_hall(sk, 'frigg', t0=t0, pre=pre, layer=0, dur=dur, seed=FRIGG_SEED)


def d021_frigg(TM):
    def draw(S):
        sk = S.sk
        A = _frigg_hall(sk, pre=False, t0=-1.4, dur=2.2)      # well under way at the cut
        sx, sy = A['seat']
        s = FS['s']
        t_c = S.t(TM.w(11, 'by contract'))
        fy = sy + 85.7 * s
        t_r = S.t(TM.w(11, 'tries'))
        tmp = Sketch(4)
        _fig(tmp, ch1_frigg_in_seat(pose='seated'), sx, fy, s, 1, layer=20, t0=0.2, dur=1.1)
        F0 = tmp.items
        S.night = 0.0
        t_up = max(2.4, t_c - 0.3)

        F1 = _static(lambda k: (k.on(20), cast.put(k, ch1_frigg_in_seat(pose='oath'), sx, fy, s, 1)))

        def dyn(u):
            return at_time(F0, u) if u < t_up else F1
        S.dyn = dyn
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.5, sx - 40, sy - 10))])
    return draw


PARTIES = [('fire', 'fire', 'Fire'), ('water', 'water,', 'Water'), ('iron', 'iron', 'Iron'),
           ('metal', 'every metal,', 'Every metal'), ('stones', 'stones,', 'Stones'), ('earth', 'earth,', 'Earth'),
           ('trees', 'trees,', 'Trees'), ('sick', 'sicknesses,', 'Sicknesses'), ('beasts', 'beasts,', 'Beasts'),
           ('birds', 'birds,', 'Birds'), ('poison', 'poison', 'Poison'), ('snakes', 'snakes', 'Snakes')]


def ch1_emblem(sk, kind, x, y, s=1.0):
    """one party to Frigg's contract as a small ink emblem about 170 px across, standing on y (its foot line), centred
    on x. Fire is ochre and umber; nothing is green."""
    rng = np.random.default_rng(abs(hash(kind)) % 997)
    if kind == 'fire':
        cards._flame(sk, x, y, s=1.0 * s)
    elif kind == 'water':
        for k in range(3):
            P = ink2.wave(x - 90 * s, x + 90 * s, y - 30 * s - 34 * k * s, 9 * s, 70 * s, phase=k * 1.3, step=6)
            sk.add(P, w=2.4, a=0.95)
        sk.wash(_rect(x - 92 * s, y - 112 * s, x + 92 * s, y - 20 * s), SEA, 0.35)
    elif kind == 'iron':
        P = np.array([(x - 85 * s, y - 20 * s), (x - 65 * s, y - 62 * s), (x + 70 * s, y - 62 * s), (x + 88 * s, y - 20 * s),
                      (x - 85 * s, y - 20 * s)])
        sk.occ(P)
        sk.add(P, w=2.6)
        sk.wash(P, IRON, 0.75)
        sk.add(seg((x - 62 * s, y - 56 * s), (x + 64 * s, y - 56 * s)), w=1.2, a=0.6)
    elif kind == 'metal':
        R1 = ell(x - 36 * s, y - 60 * s, 44 * s, 44 * s)
        R2 = ell(x - 36 * s, y - 60 * s, 30 * s, 30 * s)
        sk.occ(ellpoly(x - 36 * s, y - 60 * s, 44 * s, 44 * s))
        sk.add(R1, w=2.4)
        sk.add(R2, w=1.8)
        sk.wash(np.vstack([R1, R2[::-1]]), GOLDH, 0.8)
        C = ellpoly(x + 52 * s, y - 40 * s, 30 * s, 30 * s)
        sk.occ(C)
        sk.add(ell(x + 52 * s, y - 40 * s, 30 * s, 30 * s), w=2.2)
        sk.wash(C, (176, 160, 140), 0.6)
    elif kind == 'stones':
        for cx, cy, rx, ry in ((-52, -34, 46, 32), (40, -30, 52, 28), (-4, -78, 38, 26)):
            P = ellpoly(x + cx * s, y + cy * s, rx * s, ry * s, 14)
            P = P + rng.normal(0, 2.5, P.shape)
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=2.4)
            sk.wash(P, STONE, 0.55)
    elif kind == 'earth':
        P = smooth((x - 95 * s, y - 4 * s), (x - 60 * s, y - 50 * s), (x - 10 * s, y - 64 * s), (x + 50 * s, y - 52 * s),
                   (x + 95 * s, y - 4 * s))
        body = np.vstack([P, [(x + 95 * s, y), (x - 95 * s, y)]])
        sk.occ(body)
        sk.add(P, w=2.6)
        sk.add(seg((x - 98 * s, y), (x + 98 * s, y)), w=1.8, a=0.8)
        sk.wash(body, UMBERW, 0.55)
        for k in range(7):
            bx = x - 50 * s + k * 16 * s
            by = float(np.interp(bx, P[:, 0], P[:, 1]))
            sk.add(seg((bx, by), (bx + rng.uniform(-6, 6) * s, by - rng.uniform(16, 28) * s)), w=1.4, a=0.85)
    elif kind == 'trees':
        sk.add(seg((x, y), (x - 4 * s, y - 80 * s)), w=4.0)
        sk.add(seg((x + 10 * s, y), (x + 4 * s, y - 80 * s)), w=3.0)
        Cr = arc(x, y - 125 * s, 70 * s, 55 * s, 0, 360, 28)[:-1]
        Cr = Cr + rng.normal(0, 3, Cr.shape)
        sk.occ(Cr)
        sk.add(np.vstack([Cr, Cr[:1]]), w=2.4)
        sk.wash(Cr, OLIVE, 0.45)
    elif kind == 'sick':
        # a low bed with a figure under a cover: the sick
        sk.add(seg((x - 95 * s, y - 40 * s), (x + 95 * s, y - 40 * s)), w=2.6)
        for xx in (x - 88 * s, x + 88 * s):
            sk.add(seg((xx, y - 40 * s), (xx, y)), w=2.4)
        sk.add(seg((x - 95 * s, y - 40 * s), (x - 95 * s, y - 70 * s)), w=2.4)
        cov = smooth((x - 50 * s, y - 42 * s), (x - 30 * s, y - 64 * s), (x + 20 * s, y - 70 * s), (x + 60 * s, y - 60 * s),
                     (x + 86 * s, y - 42 * s))
        sk.occ(np.vstack([cov, [(x - 50 * s, y - 42 * s)]]))
        sk.add(cov, w=2.2)
        sk.wash(np.vstack([cov, [(x - 50 * s, y - 42 * s)]]), LINEN, 0.6)
        sk.occ(ellpoly(x - 68 * s, y - 56 * s, 16 * s, 15 * s))
        sk.add(ell(x - 68 * s, y - 56 * s, 16 * s, 15 * s), w=2.0)
        sk.wash(ellpoly(x - 68 * s, y - 56 * s, 16 * s, 15 * s), SKIN, 0.5)
    elif kind == 'beasts':
        beasts.put(sk, beasts.wolf('stand', detail=0), x - 10 * s, y, 0.62 * s, 1)
    elif kind == 'birds':
        beasts.put(sk, beasts.bird('eagle', 'glide', detail=0), x, y - 70 * s, 0.5 * s, 1)
    elif kind == 'poison':
        # a small flask, a drop falling from its lip
        B = smooth((x - 16 * s, y - 120 * s), (x - 14 * s, y - 92 * s), (x - 46 * s, y - 60 * s), (x - 40 * s, y - 8 * s),
                   (x, y), (x + 40 * s, y - 8 * s), (x + 46 * s, y - 60 * s), (x + 14 * s, y - 92 * s),
                   (x + 16 * s, y - 120 * s))
        sk.occ(np.vstack([B, B[:1]]))
        sk.add(B, w=2.4)
        sk.wash(np.vstack([B, B[:1]]), DARK, 0.45)
        dx, dy = x + 60 * s, y - 70 * s
        D = np.vstack([arc(dx, dy, 11 * s, 11 * s, -30, 210, 14), [(dx, dy - 26 * s)]])
        sk.add(np.vstack([D, D[:1]]), w=1.8)
        sk.wash(D, DARK, 0.7)
    elif kind == 'snakes':
        t = np.linspace(0, 1, 40)
        spine = np.stack([x - 90 * s + 180 * s * t, y - 30 * s - 26 * s * np.sin(t * 2.4 * math.pi)], 1)
        F = beasts.serpent_body(spine, [6, 16, 18, 16, 12], scales=False, belly=False, lw=2.0, detail=0)
        beasts.put(sk, F, 0, 0, 1.0, 1)


def d022_parties(TM):
    def draw(S):
        sk = S.sk
        S.night = 0.0
        gap = 370
        x0 = 800
        y = 650
        es = 1.4
        xs = [x0 + gap * k for k in range(len(PARTIES))]
        x_end = xs[-1] + 900
        ts = [S.t(TM.w(11, w)) for _, w, _ in PARTIES]
        # the strip: a band above and below, running on past the last party into blank paper
        sk.on(4)
        cards.band_strip(sk, 120, x_end + 1000, 330, t0=0.0, dur=1.2)
        cards.band_strip(sk, 120, x_end + 1000, 830, t0=0.05, dur=1.2)
        # Frigg's raised hand at the head of the strip
        _ink(sk, 0.15, 0.8, lambda: cast.big_hand_norse(sk, 420, 800, 1.0, pose='open', ang=-1.62, L=330,
                                                          sleeve='wool'), layer=10)
        for k, ((kind, w, lab), x, t) in enumerate(zip(PARTIES, xs, ts)):
            _ink(sk, t - 0.15, 0.55, lambda kind=kind, x=x: ch1_emblem(sk, kind, x, y, es), layer=20 + 4 * k)
            sk.on(22 + 4 * k)
            sk.at(t)
            cards.label(sk, lab, x, 740, size=40, dur=0.14)
        # after the last party: one more place on the strip, left empty (nothing drawn in it, no name)
        t_nv = S.t(TM.w(11, 'never to'))
        sk.on(80)
        xe = xs[-1] + gap * 1.15
        for k, P in enumerate(sets.dashed(ell(xe, y - 90, 95, 95), dash=12, gap=10)):
            sk.items.append(('s', P, 1.6, 0.55, 80, t_nv + 0.02 * k, 0.08))
        t_sw = S.t(TM.w(11, 'all swear'))
        t_end = S.t(TM.we(11, 'her son.'))
        cxs = [(0.0, 960.0)] + [(t, max(960.0, x - 330)) for t, x in zip(ts, xs)] + [(t_sw + 0.4, xs[-1] + 120),
                                                                                       (S.dur, xe - 60)]

        def cam(u):
            return (1.08, env(u, [(t, (v,)) for t, v in cxs])[0], 580)
        S.cam = cam
    return draw


# ======================================================================= p12: the game
BAL_RING = dict(s=1.0, dy=12)       # Balder in the middle of the ring


class ch1_thrown:
    """stones and spears thrown at Balder that stop short of him and fall away harmlessly into a heap at his feet.
    throws: [(t0, (sx, sy) start, kind 'stone'|'spear', side +1/-1)]; chest (x, y) where they aim; feet (x, y)."""

    def __init__(self, throws, chest, feet, fly=0.7, fall=0.45, stop=46.0, layer=300, seed=5, k=1.0):
        rng = np.random.default_rng(seed)
        self.T = []
        for j, (t0, src, kind, side) in enumerate(throws):
            src = np.asarray(src, float)
            c = np.asarray(chest, float) + (0, rng.uniform(-30, 40) * k)
            d = c - src
            d = d / (np.hypot(*d) + 1e-9)
            stop_p = c - d * stop * k
            heap = np.asarray(feet, float) + (side * rng.uniform(26, 90) * k, rng.uniform(-4, 10) * k)
            self.T.append(dict(t0=t0, src=src, stop=stop_p, heap=heap, kind=kind, dir=d, rest=rng.uniform(-0.12, 0.12),
                               r=rng.uniform(15, 21) * k, fly=fly, fall=fall))
        self.L, self.k = layer, k

    def _stone(self, p, r, L):
        P = ellpoly(p[0], p[1], r, r * 0.78, 12)
        return [('f', P, 1.0, L), ('w', P, (150, 140, 124), 0.85, L),
                ('s', np.vstack([P, P[:1]]), 2.2 * self.k ** 0.6, 0.95, L)]

    def _spear(self, p, ang, L):
        k = self.k
        d = np.array([math.cos(ang), math.sin(ang)])
        n = np.array([-d[1], d[0]])
        tip = p
        a = tip - d * 26 * k
        out = [('s', np.array([a - d * 170 * k, a]), 2.4 * k ** 0.6, 0.95, L)]
        head = np.array([tip, a + n * 6 * k, a - d * 4 * k, a - n * 6 * k])
        out += [('w', head, IRON, 0.8, L), ('s', np.vstack([head, head[:1]]), 1.6 * k ** 0.6, 0.95, L)]
        return out

    def items(self, u):
        out = []
        for T in self.T:
            q = u - T['t0']
            if q < 0:
                continue
            ang0 = math.atan2(T['dir'][1], T['dir'][0])
            if q < T['fly']:
                f = q / T['fly']
                f = 1 - (1 - f) ** 1.6                  # slowing as it nears him
                p = T['src'] + (T['stop'] - T['src']) * f - (0, 60 * self.k * math.sin(math.pi * f))
                ang = ang0
            elif q < T['fly'] + T['fall']:
                f = (q - T['fly']) / T['fall']
                p = T['stop'] + (T['heap'] - T['stop']) * np.array([ss(f), f * f])
                ang = ang0 + ((T['rest'] if T['dir'][0] > 0 else math.pi + T['rest']) - ang0) * ss(f)
            else:
                p = T['heap']
                ang = T['rest'] if T['dir'][0] > 0 else math.pi + T['rest']
            L = self.L if q < T['fly'] + T['fall'] else self.L - 20
            if T['kind'] == 'stone':
                out += self._stone(p, T['r'], L)
            else:
                out += self._spear(p, ang, L)
        return out


def _game_throws(gods, t_list, chest):
    """one throw per time in t_list, from the gods in turn (their near hand, shoulder high)"""
    out = []
    for j, t in enumerate(t_list):
        x, y, s, f, i = gods[(j * 5) % len(gods)]
        src = (x + 40 * s * f, y - 190 * s)
        out.append((t, src, 'spear' if j % 3 == 1 else 'stone', 1 if x < chest[0] else -1))
    return out


def _ring_scene(S, sk, A, poses=None, t_ink=None, skip=(3,)):
    """the ring with the gods round it and Balder smiling in the middle; returns (gods, chest, feet)"""
    cx, cy, rx, ry = A['ring']
    gods = _ring_gods(sk, A, t0=-50, dur=1.0, poses=poses, skip=skip)
    bx, by = cx, cy + BAL_RING['dy']
    if t_ink is None:
        _fig(sk, cast.balder('smile'), bx, by, BAL_RING['s'], -1, layer=200)
    else:
        _fig(sk, cast.balder('smile'), bx, by, BAL_RING['s'], -1, layer=200, t0=t_ink, dur=1.0)
    chest = (bx + 8, by - 165 * BAL_RING['s'])
    return gods, chest, (bx, by + 4)


def d023_game(TM):
    """p12 in ONE take (the old cut at 'for the pleasure of' fell inside the sentence and jumped to the same ring):
    the game in the ring, the throws from 'game', and the camera moving in through the throwing to a close-up of
    Balder as 'everything' falls away from him: one spear slowing to a stop a hand's breadth from his chest."""
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=True)
        gods, chest, feet = _ring_scene(S, sk, A, poses={1: 'laugh', 4: 'laugh', 7: 'laugh'}, skip=(3,))
        t_g = S.t(TM.w(12, 'game,'))
        t_t = S.t(TM.w(12, 'throw stones'))
        t_p = S.t(TM.w(12, 'for the pleasure'))
        t_e = S.t(TM.w(12, 'everything fall'))
        t_h = S.t(TM.w(12, 'harmlessly.'))
        tl = [t_g + 0.2, t_g + 1.4] + list(np.arange(t_t, t_e - 1.8, 0.55))
        TH = ch1_thrown(_game_throws(gods, tl, chest), chest, feet, seed=3)
        # one spear from the left, slowly, stopping a hand's breadth from his chest, then falling; two more after
        sp = [(t_e - 1.5, (chest[0] - 520, chest[1] - 40), 'spear', -1)]
        more = [(t_h + 0.3, (chest[0] + 480, chest[1] - 80), 'stone', 1), (t_h + 0.9, (chest[0] - 480, chest[1] - 60), 'stone', -1)]
        TH1 = ch1_thrown(sp, (chest[0], chest[1] - 24), feet, fly=1.3, fall=0.8, stop=40, seed=2)
        TH2 = ch1_thrown(more, chest, feet, seed=9)
        S.dyn = lambda u: TH.items(u) + TH1.items(u) + TH2.items(u)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.3, 1160, 630)), (t_t, (1.38, 1150, 640)), (t_p, (1.6, chest[0] - 30, chest[1] + 230)),
                           (t_e, (2.25, chest[0] - 55, chest[1] + 55)), (t_e + 1.4, (2.2, chest[0] - 20, chest[1] + 90)),
                           (S.dur, (2.15, chest[0], chest[1] + 90))])
    return draw


# ======================================================================= p13: Loki at the loom, the mistletoe
def d025_loom(TM):
    def draw(S):
        sk = S.sk
        A = _frigg_hall(sk, pre=True)
        g = A['ground']
        lx, ly = A['loom']
        t_g = S.t(TM.w(13, 'goes to'))
        t_d = S.t(TM.w(13, 'disguised'))
        t_l = S.t(TM.w(13, 'learns'))
        t_n = S.t(TM.w(13, 'never asked'))
        fs = 1.45
        fx = lx + 175
        F0 = _static(lambda k: (k.on(40), cast.put(k, cast.frigg('loom'), fx, g(fx), fs, -1)))
        F1 = _static(lambda k: (k.on(40), cast.put(k, cast.frigg('point_west'), fx, g(fx), fs, -1)))
        # Loki, as an old woman, comes in from the right and stands behind her
        kx1 = fx + 300
        kx0 = 2150
        t_w0, t_w1 = max(0.4, t_g - 0.6), t_l - 0.2
        K1 = _static(lambda k: (k.on(70), cast.put(k, cast.loki('speak', dress='old_woman'), kx1, g(kx1), fs * 0.97, -1)))

        def dyn(u):
            out = F1 if u > t_n else F0
            if t_w0 <= u < t_w1:
                k = ss((u - t_w0) / (t_w1 - t_w0))
                x = kx0 + (kx1 - kx0) * k
                out = out + cast.dynfig(u, cast.loki, x, g(x), fs * 0.97, -1, layer=70, pose='stand',
                                        dress='old_woman', flames=False)
            elif u >= t_w1:
                out = out + K1
            return out
        S.dyn = dyn
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.18, 900, 560)), (t_w1, (1.25, 800, 540)), (S.dur, (1.36, 790, 510))])
    return draw


def d026_mistletoe(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=False, variant='edge', t0=-0.9, dur=1.6, sprig=False)      # under way at the cut
        sx, sy = A['sprig']
        t_m = S.t(TM.w(13, 'mistletoe'))
        t_w = S.t(TM.w(13, 'west of'))
        t_p = S.t(TM.w(13, 'he pulls'))
        t_up = S.t(TM.we(13, 'it up.'))
        sk.on(90)
        cards.caption(sk, 'west of Valhalla', x=130, y=960, t0=t_w, dur=0.3)
        # the sprig inks as it is named: the film's first green
        tmp = Sketch(6)
        tmp.on(30)
        tmp.at(t_m - 0.1)
        sets.mistletoe(tmp, sx, sy, s=1.35)
        cards._fit(tmp, 0, t_m - 0.1, 1.2)
        SPR = myth.soften_fades(tmp.items)
        # the hand: open as it reaches in, closed on the sprig as it pulls
        t_g = t_p + 0.15
        reach = lambda u: ss((u - (t_p - 0.9)) / 0.95)
        HO = _static(lambda k: cast.big_hand_norse(k, 0, 0, 1.0, pose='half', ang=-1.2, L=380, sleeve='dark',
                                                   layer=50))
        HS = _static(lambda k: cast.big_hand_norse(k, 0, 0, 1.0, pose='grasp', ang=-1.2, L=380, sleeve='dark',
                                                   holding='sprig', layer=50))
        HG = [it for it in HS if it[0] not in ('r', 'q')]
        # where the closed hand pinches (the foot of the kit's held sprig) relative to its wrist
        rp = np.vstack([np.asarray(it[1]) for it in HS if it[0] in ('r', 'q')])
        grip = np.array([np.median(rp[:, 0]), rp[:, 1].max() - 10])
        target = np.array([sx, sy + 34])
        w_end = target - grip
        w_start = w_end + (420, 700)
        SPR_END = at_time(SPR, 1e9)

        def dyn(u):
            out = []
            if u < t_g:
                out += at_time(SPR, u)
                k = reach(u)
                if k > 0:
                    w = w_start + (w_end - w_start) * k
                    out += _move(HO, *w)
            else:
                k = ss((u - t_g) / max(0.6, t_up + 0.4 - t_g))
                d = np.array([160, 760]) * k
                out += _move(HG, *(w_end + d)) + _move(SPR_END, *d)
            return out
        S.dyn = dyn
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_m - 0.2, (1.15, sx, sy + 120)), (t_p, (1.45, sx, sy + 80)),
                           (S.dur, (1.4, sx + 30, sy + 140))])
    return draw


# ======================================================================= p14: Hod outside the ring, the sprig given
HOD_S = 1.0


def _hod_xy(A):
    hx, hy = A['hod']
    return hx + 60, hy


def d027_hod(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=True)
        gods, chest, feet = _ring_scene(S, sk, A, poses={0: 'laugh', 2: 'laugh', 4: 'laugh', 6: 'laugh', 8: 'laugh'})
        hx, hy = _hod_xy(A)
        t_b = S.t(TM.w(14, 'blind'))
        t_n = S.t(TM.w(14, 'nothing to'))
        t_l = S.t(TM.w(14, 'so Loki'))
        _fig(sk, cast.hod('stand'), hx, hy, HOD_S, 1, layer=260, t0=-50)
        # the game goes on in the ring
        tl = list(np.arange(0.3, S.dur - 0.3, 0.9))
        TH = ch1_thrown(_game_throws(gods, tl, chest), chest, feet, seed=12)
        old = [(-50 + 0.1 * j, (feet[0] + (-1) ** j * 400, chest[1] - 60), 'spear' if j % 3 == 1 else 'stone',
                1 if j % 2 else -1) for j in range(9)]
        TH0 = ch1_thrown(old, chest, feet, seed=6)
        # Loki, himself again, comes up behind him
        lx1 = hx - 80 * HOD_S
        lx0 = hx - 700
        t0w, t1w = t_b - 0.2, min(t_l - 0.1, S.dur - 0.1)

        def dyn(u):
            out = TH.items(u) + TH0.items(u)
            if u >= t0w:
                k = ss((u - t0w) / (t1w - t0w))
                x = lx0 + (lx1 - lx0) * k
                if u < t1w:
                    out += cast.dynfig(u, cast.loki, x, hy, HOD_S, 1, layer=240, walk=1.1, pose='walk', flames=False)
                else:
                    out += cast.dynfig(0.0, cast.loki, lx1, hy, HOD_S, 1, layer=240, pose='stand', flames=False)
            return out
        S.dyn = dyn
        S.night = 0.0
        # on Hod at the ring's edge (not the wide ring again): the game a blur of throws behind him
        S.cam = _cam_keys([(0.0, (1.85, hx + 150, hy - 200)), (t_n + 0.6, (1.7, hx + 40, hy - 190)),
                           (S.dur, (1.66, hx + 10, hy - 185))])
    return draw


def _hands_ground(sk):
    """a plain day ground for the close hands: the field's far horizon line and dry grass"""
    sk.on(0)
    sk.at(-50)
    sk.wash(_rect(-200, 820, 2120, 1300), (214, 192, 150), 0.35)
    sk.add(ink2.wave(-200, 2120, 820, 3, 400), w=2.0, a=0.6)
    rng = np.random.default_rng(4)
    for k in range(40):
        x = rng.uniform(-100, 2000)
        y = rng.uniform(860, 1060)
        sk.add(seg((x, y), (x + rng.uniform(-6, 6), y - rng.uniform(10, 22))), w=1.2, a=0.5)


def d028a_hands(TM):
    def draw(S):
        sk = S.sk
        _hands_ground(sk)
        S.night = 0.0
        t_put = S.t(TM.w(14, 'in his hand'))
        # Hod's open hand, palm up, from the left
        hw = np.array([360.0, 720.0])
        HE = _static(lambda k: cast.big_hand_norse(k, *hw, 1.0, pose='palm_up', ang=-0.12, flip=-1, L=400,
                                                   sleeve='wool', layer=40))
        HF = _static(lambda k: cast.big_hand_norse(k, *hw, 1.0, pose='palm_up', ang=-0.12, flip=-1, L=400,
                                                   sleeve='wool', layer=40, holding='sprig'))
        palm = np.asarray(cast.big_hand_norse(Sketch(1), *hw, 1.0, pose='palm_up', ang=-0.12, flip=-1, L=400,
                                              sleeve='wool'), float)
        # Loki's hand with the sprig, from the upper right
        LS = _static(lambda k: cast.big_hand_norse(k, 0, 0, 1.0, pose='grasp', ang=2.3, f=1, L=360, sleeve='dark',
                                                   holding='sprig', layer=80))
        rp = np.vstack([np.asarray(it[1]) for it in LS if it[0] in ('r', 'q')])
        grip = np.array([np.median(rp[:, 0]), rp[:, 1].max() - 10])
        LE = _static(lambda k: cast.big_hand_norse(k, 0, 0, 1.0, pose='half', ang=2.3, f=1, L=360, sleeve='dark',
                                                   layer=80))
        w_end = palm + (10, -30) - grip
        w_start = w_end + (700, -900)
        t_in0 = 0.0
        t_in1 = t_put + 0.3
        t_out1 = t_put + 1.3

        def dyn(u):
            if u < t_in1:
                k = ss((u - t_in0) / (t_in1 - t_in0))
                return HE + _move(LS, *(w_start + (w_end - w_start) * k))
            k = ss((u - t_in1) / (t_out1 - t_in1))
            return HF + _move(LE, *(w_end + (w_start - w_end) * k))
        S.dyn = dyn
        S.cam = _cam_keys([(0.0, (1.0, 960, 560)), (t_put, (1.08, 860, 600)), (S.dur, (1.12, 820, 610))])
    return draw


def d028b_guided(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=True)
        gods, chest, feet = _ring_scene(S, sk, A, poses={0: 'laugh', 2: 'laugh', 4: 'laugh', 6: 'laugh', 8: 'laugh'})
        old = [(-50 + 0.1 * j, (feet[0] + (-1) ** j * 400, chest[1] - 60), 'spear' if j % 3 == 1 else 'stone',
                1 if j % 2 else -1) for j in range(11)]
        TH0 = ch1_thrown(old, chest, feet, seed=6)
        hx, hy = _hod_xy(A)
        cast.loki_guides_hod(sk, hx, hy, HOD_S, 1, layer=240)
        myth.predrawn(sk, 0)
        S.dyn = TH0.items
        S.night = 0.0
        t_h = S.t(TM.w(14, 'honour'))
        # close on the two of them (Loki's hand on Hod's arm), drifting along the line of his aim toward Balder
        S.cam = _cam_keys([(0.0, (2.7, hx + 30, hy - 175)), (t_h, (2.5, hx + 100, hy - 175)),
                           (S.dur, (2.3, hx + 190, hy - 185))])
    return draw


# ======================================================================= p15: the shoot goes through Balder
def ch1_balder_fall(t):
    """Balder falling (cast.balder 'fall', t 0..1), with the near arm going slack as he lands instead of staying
    raised (the kit's t=1 keeps it up): it comes down to lie along his side"""
    k = ss((t - 0.35) / 0.65)
    a0 = np.array([66.0, -226.0 + 40 * t])
    a1 = np.array(cast.ARMS_AT_SIDES[0], float)     # fix round 2: he lands with his arms straight down his sides
    h = a0 + (a1 - a0) * k
    f0 = np.array([-40.0, -188.0])
    f1 = np.array(cast.ARMS_AT_SIDES[1], float)
    g = f0 + (f1 - f0) * k
    wr = {} if k < 0.5 else {'wrist': 0.0}
    return cast.balder('fall', t=t, arm_n=cast._A((float(h[0]), float(h[1])), 'open' if k < 0.5 else 'relaxed', **wr),
                       arm_f=cast._A((float(g[0]), float(g[1])), 'open' if k < 0.5 else 'relaxed', **wr))


class ch1_falling:
    """Balder falling as dynamic items (cached by fall progress)"""

    def __init__(self, x, y, s, f=-1, layer=200, n=14):
        self.x, self.y, self.s, self.f, self.L, self.n = x, y, s, f, layer, n
        self.cache = {}

    def items(self, t):
        q = int(round(max(0.0, min(1.0, t)) * self.n))
        if q not in self.cache:
            F = ch1_balder_fall(q / self.n) if q > 0 else cast.balder('smile')
            self.cache[q] = _static(lambda k: (k.on(self.L), cast.put(k, F, self.x, self.y, self.s, self.f)))
        return self.cache[q]


def d029_shoot(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=True)
        cx, cy, rx, ry = A['ring']
        _ring_gods(sk, A, t0=-50, dur=1.0, skip=(3,))
        old = [(-50 + 0.1 * j, (cx + (-1) ** j * 400, cy - 220), 'spear' if j % 3 == 1 else 'stone',
                1 if j % 2 else -1) for j in range(11)]
        bx, by = cx, cy + BAL_RING['dy']
        chest = (bx + 8, by - 165 * BAL_RING['s'])
        TH0 = ch1_thrown(old, chest, (bx, by + 4), seed=6)
        hx, hy = _hod_xy(A)
        t_s = S.t(TM.w(15, 'The shoot'))
        t_th = S.t(TM.w(15, 'through'))
        t_f = S.t(TM.w(15, 'falls'))
        t_d = S.t(TM.we(15, 'dead,'))
        # Hod aims with Loki's hand on his shoulder; at 'The shoot' he throws
        # fix round 2: the aiming pose, Loki a full gap behind (his hand away from the shoot), as in the throw
        G0 = _static(lambda k: cast.loki_guides_hod(k, hx, hy, HOD_S, 1, layer=240, gap=74, mode='aim'))
        G1 = _static(lambda k: (k.on(240), cast.put(k, cast.loki('guide', arm_f=cast._A((80, -198), 'open', wrist=0.5)),
                                                    hx - 74 * HOD_S, hy, HOD_S, 1),
                                k.on(252), cast.put(k, cast.hod('throw'), hx, hy, HOD_S, 1)))
        hand0 = cast.anchor(cast.hod('aim'), 'hand_n', hx, hy, HOD_S, 1)
        # the single green line, from his hand to Balder's chest, and on a little past him
        P = smooth(tuple(hand0), ((hand0[0] + chest[0]) / 2 - 60, min(hand0[1], chest[1]) - 250),
                   (chest[0] - 230, chest[1] - 290), (chest[0] - 20, chest[1] + 4),
                   (chest[0] + 60, chest[1] + 12))
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        t_l0, t_l1 = t_s + 0.35, t_th + 0.35
        FALL = ch1_falling(bx, by, BAL_RING['s'], -1, layer=200)
        t_f0, t_f1 = t_f - 0.15, t_d + 0.1

        def dyn(u):
            out = TH0.items(u)
            out += G0 if u < t_s + 0.3 else G1
            if t_l0 <= u < t_l1 + 1.6:
                k = min(1.0, (u - t_l0) / (t_l1 - t_l0))
                a = 1.0 - ss((u - t_l1 - 0.4) / 1.2)
                kt = max(0.0, k - 0.25)          # the line's tail follows its head: a shoot in flight, not a rope
                lo = np.searchsorted(d, d[-1] * kt)
                hi = np.searchsorted(d, d[-1] * k)
                Q = P[lo:max(lo + 2, hi + 1)]
                if len(Q) > 1:
                    out.append(('r', Q, 4.0, a, 320))
            k = ss((u - t_f0) / (t_f1 - t_f0))
            out += FALL.items(k)
            return out
        S.dyn = dyn
        S.night = 0.0
        # the reverse: on Balder, the target, smiling in the ring; the green line comes in from Hod off-frame left,
        # then the camera eases back to hold his fall
        S.cam = _cam_keys([(0.0, (2.1, chest[0] - 140, chest[1] + 45)), (t_l0, (2.1, chest[0] - 150, chest[1] + 45)),
                           (t_l1, (1.8, chest[0] - 40, chest[1] + 110)), (t_d, (1.62, bx - 20, by - 170)),
                           (S.dur, (1.6, bx - 20, by - 172))])
    return draw


def d030_frozen(TM):
    def draw(S):
        sk = S.sk
        A = _field(sk, pre=True, variant='wide')
        cx, cy, rx, ry = A['ring']
        gods = _ring_gods(sk, A, t0=-50, dur=1.0, skip=(3,), scale=0.62,
                          poses={i: 'aghast' for i in range(9)})
        bx, by = cx, cy + 6
        _fig(sk, ch1_balder_fall(1.0), bx + 40, by, 0.62, -1, layer=200)
        hx, hy = A['hod']
        _fig(sk, cast.hod('stand'), hx + 20, hy, 0.66, 1, layer=210)
        t_sp = S.t(TM.w(15, 'cannot speak'))
        t_sa = S.t(TM.w(15, 'sanctuary.'))
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (2.1, cx, cy - 70)), (t_sp + 0.5, (2.05, cx, cy - 70)), (t_sa - 0.2, (1.0, 960, 560)),
                           (S.dur, (0.98, 960, 556))])
    return draw


# ======================================================================= p16: Voluspa's few lines
def d031_codex(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'codex_open', t0=-1.2, dur=1.8, layer=0)      # well under way at the cut
        (p0, p1) = A['codex']['pages']
        t_v = S.t(TM.w(16, 'Old Norse'))
        t_o = S.t(TM.w(16, 'older than'))
        t_f = S.t(TM.w(16, 'only a few'))
        sk.on(60)
        sk.at(t_v)
        cards._text(sk, 'Voluspa', 1265, 420, size=66, font='serif_i', dur=0.5)
        sk.at(t_v + 0.6)
        cards._text(sk, "the Seeress's Prophecy", 1265, 500, size=42, font='serif_i', a=0.9, dur=0.3)
        sk.at(t_o)
        cards._text(sk, 'probably older than Snorri', 1265, 580, size=38, font='serif_i', a=0.8, dur=0.3)
        # 'a few lines': a bracket in the margin beside four lines of the left page
        y0, y1 = 520, 600
        x = p0[0] - 16
        sk.at(t_f)
        sk.add(np.array([(x + 10, y0), (x, y0), (x, y1), (x + 10, y1)]), w=2.6, a=0.95, dur=0.5)
        sk.add(seg((x - 10, (y0 + y1) / 2), (x - 64, (y0 + y1) / 2 + 10)), w=1.6, a=0.8, dur=0.3)
        S.night = 0.0
        S.cam = _cam_keys([(0.0, (1.0, 960, 560)), (t_f - 0.3, (1.1, 880, 560)), (S.dur, (1.22, 785, 566))])
    return draw


def d032_quote(TM):
    def draw(S):
        sk = S.sk
        t_q = S.t(TM.w(16, 'I saw'))
        t_n = S.t(TM.w(16, 'they name'))
        t_m = S.t(TM.w(16, 'the mistletoe'))
        t_h = S.t(TM.w(16, 'Hod,', after=TM.w(16, 'they name')))
        t_l = S.t(TM.w(16, 'not Loki.'))
        ch1_quote(sk, ['I saw for Baldr, the bleeding god'], 'Voluspa 32', -0.8, [max(0.15, t_q)], 0.6)
        sk.on(60)
        sk.at(t_n)
        cards.label(sk, 'named', 700, 690, size=40, dur=0.14)
        sk.at(t_m)
        cards._text(sk, 'the mistletoe', 1000, 690, size=46, font='serif_i', dur=0.2)
        sk.at(t_h)
        cards._text(sk, 'Hod', 1270, 690, size=46, font='serif_i', dur=0.2)
        sk.at(t_l - 0.1)
        cards.label(sk, 'not named', 700, 790, size=40, dur=0.14)
        sk.at(t_l + 0.1)
        cards._text(sk, 'Loki', 1000, 790, size=46, font='serif_i', dur=0.2)
        S.cam = drift(1.0, (960, 540), 1.03, (960, 548), S.dur)      # the reference stays title-safe
        S.night = 0.0
    return draw


# ======================================================================= the shot list
def shots(TM):
    W_ = lambda k, ph, d=0.25: TM.w(k, ph) - d
    out = [
        cards.chapter_shot(TM.card_start(6), None, 'I', "Balder's Dreams"),
        Shot(TM.card_end(6), d011_sleeper(TM), name='011 Balder sleeps badly; Odin and Frigg', seed=1101),
        Shot(TM.ps(7) - 0.25, d013_council(TM), name='013 council; Odin goes to Sleipnir', seed=1131),
        Shot(W_(7, 'and rides down'), d014_ride(TM), name='014 the ride down past the hound', seed=1141),
        Shot(TM.ps(8) - 0.25, d015_chant(TM), name='015 the chant; the dead woman rises', seed=1151),
        Shot(W_(8, "in Bellows's"), d016_quote(TM), name='016 quote: snowed on with snow', seed=1161),
        Shot(TM.ps(9) - 0.25, d017a_false_name(TM), name='017a the false name', seed=1171),
        Shot((TM.we(9, 'with gold,') + TM.w(9, 'and she answers')) / 2, d017_benches(TM),
             name="017 Hel's benches decked with gold", seed=1172),
        Shot(W_(9, 'adding each'), d018_unwilling(TM), name='018 unwilling I spake', seed=1181),
        Shot(TM.ps(10) - 0.25, d019_names(TM), name='019 Hod, the branch', seed=1191),
        Shot(W_(10, 'so before'), d020_father(TM), name='020 victim, hand and wood', seed=1201),
        Shot(TM.ps(11) - 0.25, d021_frigg(TM), name="021 Frigg's contract", seed=1211),
        Shot(W_(11, 'fire and'), d022_parties(TM), name='022 the parties, drawn as named', seed=1221),
        Shot(TM.ps(12) - 0.25, d023_game(TM), name='023 the game in the ring; everything falls away', seed=1231),
        Shot(TM.ps(13) - 0.25, d025_loom(TM), name='025 Loki at the loom, disguised', seed=1251),
        Shot(W_(13, 'a shoot of'), d026_mistletoe(TM), name='026 the mistletoe: first green', seed=1261),
        Shot(TM.ps(14) - 0.25, d027_hod(TM), name='027 Hod outside the ring; Loki comes', seed=1271),
        Shot(W_(14, 'so Loki'), d028a_hands(TM), name='028a the sprig laid in his hand', seed=1281),
        Shot(W_(14, 'offers to'), d028b_guided(TM), name='028b honour Balder like the rest', seed=1282),
        Shot(TM.ps(15) - 0.25, d029_shoot(TM), name='029 the shoot goes through Balder', seed=1291),
        Shot(W_(15, 'cannot speak'), d030_frozen(TM), name='030 the gods cannot act: sanctuary', seed=1301),
        Shot(TM.ps(16) - 0.25, d031_codex(TM), name="031 Voluspa's few lines", seed=1311),
        Shot(W_(16, 'I saw'), d032_quote(TM), name='032 quote: I saw for Baldr', seed=1321),
    ]
    return out

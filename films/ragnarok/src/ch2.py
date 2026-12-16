"""Myths in Ink, film 2 (Ragnarok): CHAPTER II, Let Hel Hold What She Has (parts p17-p28).

The funeral ship and Nanna, the unanswered whisper (a ringed blank; the giant's poem in carved stone), Hermod's
nine-night ride on Sleipnir, the gold-roofed bridge and the leap over Hel's gate, Balder in the high seat, Hel's test,
the whole world weeping (cold things weeping like thawing frost), Thokk in her cave and her verse, Snorri's "people
believe", Loki as a salmon and the net, the binding on three stones (stated, not shown), the snake and Sigyn's bowl,
the earthquake, "until Ragnarok", and the three doubtful witnesses (the hall of the three thrones vanishes).

Every time inside a shot follows the voice through TM (ps / pe / w / we); nothing is fixed in seconds.
Helpers defined here (prefix ch2_):
  ch2_items(F, ...)        a placed figure's (or beast rig's) items, inked from t0 over dur, or complete
  ch2_vis(items, u, ...)   items visible at shot time u (between t_on and t_off)
  ch2_phases(u, phases)    the items of the latest phase begun by u (a pose snapping to the next)
  ch2_shift(vis, dx, dy)   visible items moved by (dx, dy) (cheap motion of a figure built once)
  ch2_cycle(fn, n)         n pre-built phases of a walk / gallop cycle at the origin; ch2_cycle_at picks one
  ch2_blank(sk, ...)       the ringed blank: a small patch of bare paper ringed by a thin line (plan 5a)
  ch2_drop(...)            one drop of water / venom (plain ink, a little paper fill)
  ch2_shake(cam, ...)      a camera with a short shudder (the earthquake)
  ch2_spur(sk, ...)        a knob of rock hanging from the cave roof (the snake's hold)
  ch2_strip_stones(F)      the bound Loki rig without its own small stones (he lies on the set's big ones)
  ch2_sketch_outline(...)  a figure's outline as thin, unfinished ink lines only (the lean profile in Thokk's face)
"""
import math
import numpy as np
import ink2
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, at_time, GLOW, HIC)
import myth
from myth import Shot, drift, env, ss
import cast
import beasts as B
import sets
import cards
import stone
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, FIRE, EMBER, IRON,
                 GOLDH)

WOODC = (150, 112, 76)


# =================================================================== helpers
def ch2_items(F, x, y, s=1.0, f=1, layer=20, t0=None, dur=None, seed=7, beast=False, speed=2600.0, **kw):
    """the items of a placed figure (cast) or rig (beasts, beast=True), inked from shot time t0 (squeezed into dur
    seconds when given); t0=None gives the complete figure (already there at the shot's first frame). The figure's
    paper (occluders) goes down with its first stroke."""
    sk = Sketch(seed, speed=speed)
    sk.on(layer)
    sk.at(-100.0 if t0 is None else t0)
    if beast:
        B.put(sk, F, x, y, s, f, **kw)
    else:
        cast.put(sk, F, x, y, s, f, **kw)
    if t0 is not None:
        if dur is not None:
            sk.squeeze(0, t0, t0 + dur)
        sk.items = [it[:-2] + (t0, 0.05) if it[0] == 'f' else it for it in sk.items]
    return sk.items


def ch2_vis(items, u, t_on=-1e9, t_off=1e9):
    if u < t_on or u >= t_off:
        return []
    return at_time(items, u)


def ch2_phases(u, phases):
    """phases = [(t_start, items), ...] in time order: the items of the latest phase begun by u"""
    cur = None
    for t, its in phases:
        if u >= t:
            cur = its
    return [] if cur is None else at_time(cur, u)


def ch2_shift(vis, dx, dy):
    """visible (dynamic-form) items moved by (dx, dy)"""
    d = np.array([dx, dy], float)
    out = []
    for it in vis:
        if it[0] == 't':
            pay = dict(it[1])
            pay['x'] += dx
            pay['y'] += dy
            out.append(('t', pay) + tuple(it[2:]))
        else:
            out.append((it[0], it[1] + d) + tuple(it[2:]))
    return out


def ch2_to_world(vis, cam):
    """visible items laid out in SCREEN coordinates (a caption, a tally) -> world items that land there under the
    camera cam = (zoom, cx, cy): lettering and lines stay fixed on the screen while the picture moves"""
    z, cx, cy = cam
    c, o = np.array([cx, cy], float), np.array([960.0, 540.0])
    out = []
    for it in vis:
        if it[0] == 't':
            pay = dict(it[1])
            pay['x'] = cx + (pay['x'] - 960) / z
            pay['y'] = cy + (pay['y'] - 540) / z
            pay['size'] = pay['size'] / z
            out.append(('t', pay) + tuple(it[2:]))
        elif it[0] in ('s', 'r'):
            out.append((it[0], c + (it[1] - o) / z, it[2] / z) + tuple(it[3:]))
        else:
            out.append((it[0], c + (it[1] - o) / z) + tuple(it[2:]))
    return out


def ch2_caption_items(txt, t, x=110, y=990, size=40, layer=99, lift=0.0, sub=None):
    """a lower-third caption as built items in SCREEN coordinates (use with ch2_to_world on a moving camera)"""
    sk = Sketch(3)
    sk.on(layer)
    cards.caption(sk, txt, x=x, y=y, size=size, t0=t, lift=lift, sub=sub)
    return sk.items


def ch2_cycle(fn, n=8, s=1.0, f=1, layer=50, beast=False, seed=7):
    """n complete phases of a moving figure built at the origin: fn(k) -> Fig for k = 0 .. n-1 (phase k / n)"""
    return [at_time(ch2_items(fn(k), 0.0, 0.0, s, f, layer, seed=seed, beast=beast), 1e9) for k in range(n)]


def ch2_cycle_at(cache, u, period, x, y, phase0=0.0):
    k = int(((u / period + phase0) % 1.0) * len(cache)) % len(cache)
    return ch2_shift(cache[k], x, y)


def ch2_blank(sk, x, y, rx=46, ry=34, t0=0.0, layer=95, a=0.85):
    """the ringed blank (plan 5a): a small patch of bare paper ringed by a thin line, where words would be"""
    L0 = sk.layer
    sk.on(layer)
    sk.at(t0)
    P = ellpoly(x, y, rx, ry, 40)
    sk.occ(P, dur=0.4)
    sk.glow(ellpoly(x, y, rx * 1.25, ry * 1.25, 30), a=0.55, dur=0.6)
    sk.add(ell(x, y, rx, ry, start=200, over=6), w=1.3, a=a, dur=0.9, wob=0.25)
    sk.on(L0)


def ch2_drop_poly(x, y, r=6.0):
    """a drop hanging from (x, y) (its top), about 2.7 r long"""
    dp = [(0, 0), (r * 0.6, r * 0.9), (r, r * 1.9), (0, r * 2.7), (-r, r * 1.9), (-r * 0.6, r * 0.9), (0, 0)]
    return smooth(*dp) + np.array([x, y])


def ch2_drop(x, y, r=6.0, layer=90, a=1.0, col=STONE):
    """one drop as dynamic items: paper fill, a plain ink outline, a faint grey wash"""
    D = ch2_drop_poly(x, y, r)
    return [('f', D, 1.0, layer), ('w', D, col, 0.35 * a, layer), ('s', D, 1.3, a, layer)]


def ch2_shake(cam, t0, dur=1.2, amp=9.0, freq=17.0):
    """a camera (tuple or u -> tuple) with a short shudder from t0, dying away over dur"""
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        q = (u - t0) / dur
        if 0 <= q < 1:
            e = (1 - q) ** 1.6
            cx += amp * e * math.sin(u * freq * 6.28)
            cy += amp * 0.7 * e * math.sin(u * freq * 4.7 + 1.3)
        return (z, cx, cy)
    return c


def ch2_clamp(cam, x0=0.0, x1=1920.0, y0=0.0, y1=1080.0):
    """a camera kept inside the drawn world (no bare paper past a set's edge)"""
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        hw, hh = 960 / z, 540 / z
        cx = min(max(cx, x0 + hw), x1 - hw) if x1 - x0 > 2 * hw else (x0 + x1) / 2
        cy = min(max(cy, y0 + hh), y1 - hh) if y1 - y0 > 2 * hh else (y0 + y1) / 2
        return (z, cx, cy)
    return c


def ch2_spur(sk, x, y, s=1.0, layer=6):
    """a knob of rock hanging from the cave roof down to (x, y) (its tip), dark, with an ink edge"""
    L0 = sk.layer
    sk.on(layer)
    P = smooth((x - 70 * s, y - 130 * s), (x - 46 * s, y - 52 * s), (x - 16 * s, y - 6 * s), (x + 8 * s, y + 2 * s),
               (x + 30 * s, y - 30 * s), (x + 64 * s, y - 120 * s))
    Q = np.vstack([P, [(x + 90 * s, y - 220 * s), (x - 96 * s, y - 220 * s)]])
    sk.occ(Q, dur=0.2)
    sk.wash(Q, DARK, 0.62, dur=0.6)
    sk.add(P, w=2.2, wob=0.6)
    sk.add(smooth((x - 30 * s, y - 70 * s), (x - 10 * s, y - 40 * s), (x + 4 * s, y - 60 * s)), w=1.0, a=0.5)
    sk.on(L0)


def ch2_strip_stones(F):
    """the bound Loki rig without its own three small stones (lo == -4): he lies across the set's big stones"""
    F.parts = [p for p in F.parts if p.get('lo') != -4]
    return F


def ch2_noseat(F):
    """a seated figure without the seat its rig draws (lo <= -2.5): it sits in a seat the set has drawn"""
    F.parts = [p for p in F.parts if p.get('lo', 0) > -2.5]
    return F


def ch2_side(F, x, win=7.0, top=False, lo_min=-3.5, lo_max=7.9):
    """the underside (or top side) of a figure's paper at local x: the largest (smallest) y of its body occluders
    within win of x (the rig's own stones and bands left out). None where the body has nothing at x."""
    ys = []
    for p in F.parts:
        if p['k'] == 'f' and lo_min <= p.get('lo', 0) <= lo_max:
            P = np.asarray(p['P'], float)
            m = np.abs(P[:, 0] - x) < win
            if m.any():
                ys.append(float(P[m, 1].min() if top else P[m, 1].max()))
    if not ys:
        return None
    return min(ys) if top else max(ys)


def ch2_warp(F, fn):
    """apply fn (an Nx2 -> Nx2 map) to every shape and point anchor of a figure, in place"""
    for p in F.parts:
        p['P'] = fn(np.asarray(p['P'], float))
    for key, v in list(F.anchors.items()):
        a = np.asarray(v, float) if not isinstance(v, (int, float)) else None
        if a is None:
            continue
        if a.shape == (2,):
            F.anchors[key] = tuple(fn(a[None, :])[0])
        elif a.ndim == 2 and a.shape[1] == 2:
            F.anchors[key] = fn(a)
    return F


def ch2_rest_on_back(F, xs=None):
    """a lying figure moved so its BACK rests on y = 0 (the kit rests the lowest point, often a heel or a hand, so
    the back can float): the deepest underside at the shoulders and the hips touches the line"""
    if xs is None:
        hd = float(F.anchors['head'][0])
        xs = (hd + 46, hd * 0.5, 0.0)
    lows = [y for y in (ch2_side(F, x) for x in xs) if y is not None]
    dy = -max(lows) if lows else 0.0
    return ch2_warp(F, lambda P: P + np.array([0.0, dy]))


def ch2_lay_flat(F, n=6):
    """a lying figure laid down along y = 0 from shoulders to heels: the underside at a few stations along the body
    is brought onto the line (a small vertical bend, so no part of the back or legs floats above what it lies on)"""
    hd = float(F.anchors['head'][0])
    xs_all = np.concatenate([np.asarray(p['P'], float)[:, 0] for p in F.parts if p['k'] == 'f'])
    x1 = float(xs_all.max()) - 14
    st = list(np.linspace(hd + 40, x1, n))
    sh = []
    for x in st:
        u = ch2_side(F, x, win=8.0)
        sh.append(None if u is None else -u)
    pts = [(x, d) for x, d in zip(st, sh) if d is not None]
    if not pts:
        return F
    xs_, ds_ = [p[0] for p in pts], [p[1] for p in pts]
    return ch2_warp(F, lambda P: P + np.stack([np.zeros(len(P)), np.interp(P[:, 0], xs_, ds_)], 1))


def ch2_loki_bound(an, arch=False):
    """Loki lying ACROSS the set's three stones: shoulders, hips and knees each touching a stone top, the body
    sagging between them, and a band of dark iron round him at each stone, wrapped down over the stone's top edge.
    The kit rig's own small stones and bands are dropped; the body is scaled so the shoulder and knee land on the
    set's outer stones, and bent (a vertical shift that changes along the body) so the underside meets each top.
    Returns (Fig, scale, (x, y)): put it at (x, y) with that scale (y = the hip stone's top)."""
    F = cast.loki('arch' if arch else 'lie', dress='bound')
    F.parts = [p for p in F.parts if p.get('lo') not in (-4, 8)]
    hd = float(F.anchors['head'][0])
    loc = [hd + 42.0, 0.0, 66.0]                      # shoulders, hips, knees along the lying body (local x)
    W_ = [an['shoulders'], an['hips'], an['knees']]
    ls = (W_[2][0] - W_[0][0]) / (loc[2] - loc[0])
    X, Y = float(W_[1][0]), float(W_[1][1])
    tgt = [(w_[1] - Y) / ls + 0.6 for w_ in W_]        # a hair past the top edge: touching, not floating
    sh = []
    for xl, t in zip(loc, tgt):
        u = ch2_side(F, xl, win=9.0)
        sh.append(0.0 if u is None else t - u)
    ch2_warp(F, lambda P: P + np.stack([np.zeros(len(P)), np.interp(P[:, 0], loc, sh)], 1))
    for xl, t in zip(loc, tgt):
        top = ch2_side(F, xl, win=6.0, top=True)
        top = (t - 40.0) if top is None else top - 1.2
        bot = t + 13.0                               # down over the stone's edge
        mid = (top + bot) / 2
        a_ = smooth((xl - 5.5, bot), (xl - 6.8, mid), (xl - 4.5, top + 1), (xl + 1, top - 1.6), (xl + 6.2, top + 1),
                    (xl + 6.8, mid), (xl + 5.5, bot))
        a_ = np.vstack([a_, a_[:1]])
        F.parts.append(dict(k='f', P=a_, g='body', lo=8))
        F.parts.append(dict(k='w', P=a_, col=IRON, a=0.9, g='body', lo=8))
        F.parts.append(dict(k='k', P=a_, a=0.5, g='body', lo=8))
        F.parts.append(dict(k='s', P=a_, w=1.8, a=1.0, g='body', lo=8, speed=None))
        # where the band bites into the body, and where it turns over the stone
        F.parts.append(dict(k='s', P=smooth((xl - 3, top + 4), (xl + 1, top + 2), (xl + 4, top + 4)), w=0.9, a=0.5,
                            g='body', lo=8, speed=None))
        F.parts.append(dict(k='s', P=seg((xl - 5.8, t + 1.5), (xl + 5.8, t + 1.5)), w=1.0, a=0.6, g='body', lo=8,
                            speed=None))
    return F, ls, (X, Y)


def ch2_deck(sk, x0, x1, y, depth=34.0, layer=25, seed=4):
    """the ship's deck amidships, seen a little from above: a strip of planking from y (its near edge) back to
    y - depth, with plank seams and butt joints; opaque, so it lies over the hull's strakes"""
    L0 = sk.layer
    sk.on(layer)
    rng = np.random.default_rng(seed)
    P = np.array([(x0, y + 4), (x1, y + 4), (x1 - 8, y - depth), (x0, y - depth)])
    sk.occ(P, dur=0.05)
    sk.wash(P, WOODC, 0.5, dur=0.1)
    sk.add(seg((x0, y + 4), (x1, y + 4), 14), w=2.8, wob=0.3)
    sk.add(seg((x0, y - depth), (x1 - 8, y - depth), 14), w=1.8, a=0.85, wob=0.3)
    for j in (1, 2):
        yy = y + 4 - (depth + 4) * j / 3
        sk.add(seg((x0, yy), (x1 - 4, yy), 10), w=1.0, a=0.45, wob=0.4)
    for j in range(3):
        y_a = y + 4 - (depth + 4) * j / 3
        y_b = y + 4 - (depth + 4) * (j + 1) / 3
        for x in np.arange(x0 + rng.uniform(40, 200), x1 - 30, rng.uniform(260, 340)):
            sk.add(seg((x, y_a - 1), (x - 2, y_b + 1)), w=1.0, a=0.5)
    sk.on(L0)


def ch2_rider_cycle(rider_fn, n=6, s=0.5, f=1, layer=50, gait='gallop', seed=9):
    """Sleipnir with a rider, n phases of the gallop built at the origin (ground at y=0)"""
    out = []
    for k in range(n):
        H = B.sleipnir(k / n, gait)
        sk = Sketch(seed)
        sk.on(layer).at(-100)
        B.put(sk, H, 0.0, 0.0, s, f)
        sx, sy = B.anchor(H, 'saddle', 0.0, 0.0, s, f)
        sk.on(layer + 12).at(-100)
        cast.mount(sk, rider_fn(), (sx, sy), s, f)
        out.append(at_time(sk.items, 1e9))
    return out


def ch2_sketch_outline(F, x, y, s, f=1, layer=80, t0=0.0, dur=2.0, upto=0.7, w=1.1, a=0.75, seed=5, ymax=None):
    """a figure drawn as thin ink lines only (no paper, no washes, no fills), inked from t0 and left unfinished:
    only the first `upto` of its strokes, the longest first (the lean profile glimpsed inside Thokk's face).
    ymax: keep only lines lying above that local y (a bust's head without its shoulders)."""
    sk = Sketch(seed, speed=900.0)
    sk.on(layer)
    sk.at(t0)
    lines = [p for p in F.parts if p['k'] == 's' and (ymax is None or float(np.mean(p['P'][:, 1])) < ymax)]
    lines = sorted(lines, key=lambda p: -float(np.ptp(p['P'][:, 0]) + np.ptp(p['P'][:, 1])))
    keep = lines[:max(1, int(len(lines) * upto))]
    for p in keep:
        P = np.stack([x + f * p['P'][:, 0] * s, y + p['P'][:, 1] * s], 1)
        sk.add(P, w=w, a=a, wob=0.4)
    sk.squeeze(0, t0, t0 + dur)
    return sk.items


def ch2_label(sk, txt, x, y, t, size=40, layer=99):
    """a name in small capitals on a paper halo, lettered fast and whole (as the name is spoken)"""
    L0 = sk.layer
    sk.on(layer)
    sk.at(t)
    cards._mlabel(sk, txt, x, y, size=size, dur=0.14)
    sk.on(L0)


def ch2_caption(sk, txt, t, x=110, y=990, size=40, layer=99):
    L0 = sk.layer
    sk.on(layer)
    cards.caption(sk, txt, x=x, y=y, size=size, t0=t)
    sk.on(L0)


# =================================================================== the funeral (p17, p18)
def ch2_scale_items(sk, i0, c_from, c_to, k, i1=None):
    """redraw sk.items[i0:i1] k times larger about c_from, moved to c_to (a close-up of a place already drawn):
    geometry scaled, line widths by k**0.6 (pen-sized lines), lettering left out"""
    i1 = len(sk.items) if i1 is None else i1
    a, b = np.array(c_from, float), np.array(c_to, float)
    ws = k ** 0.6
    new = []
    for it in sk.items[i0:i1]:
        if it[0] == 't':
            continue
        P = (np.asarray(it[1], float) - a) * k + b
        if it[0] in ('s', 'r'):
            new.append((it[0], P, it[2] * ws) + tuple(it[3:]))
        else:
            new.append((it[0], P) + tuple(it[2:]))
    sk.items[i0:i1] = new


def _shore_world(sk, pre=True, t0=0.0, dur=None, k=1.0, c=None):
    """S4 the shore at width 2800 with the funeral ship on its rollers and the pyre built amidships.
    k > 1: the same place drawn k times larger, the ship's keel moved to c (the close shots).
    Returns (anchors, M, ship (x, y), pyre top (x, y), deck y); M maps a 1x world point into this drawing."""
    i0 = len(sk.items)
    an = sets.set_shore(sk, 'day', t0=t0, pre=pre, x0=0, width=2800, layer=0, dur=dur)
    sx, sy = an['ship']
    F = B.longship('side', 'funeral', L=1100, B=110, D=130)
    sk.on(20)
    sk.at(-100.0 if pre else t0 + (dur or 4.0) * 0.45)
    B.put(sk, F, sx, sy, 1.0)
    px, py = B.anchor(F, 'pyre_top', sx, sy, 1.0)
    sk.on(30)
    top = B.pyre(sk, px, py + 6, w=300, h=140)
    if pre:
        myth.predrawn(sk, i0)
    c = (sx, sy) if c is None else c
    M = lambda p: (c[0] + (p[0] - sx) * k, c[1] + (p[1] - sy) * k)
    if k != 1.0:
        ch2_scale_items(sk, i0, (sx, sy), c, k)
    return an, M, M((sx, sy)), M(top), M((px, py + 6))[1]


def _p17_p18(TM, out):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    # 033 They carry Balder to the sea to burn him on his own ship: grey bearers carry the bier down the dune path to
    # the great ship on its rollers; the pyre stands amidships.
    def d_carry(S):
        sk = S.sk
        D = S.dur
        an, M, ship, top, deck = _shore_world(sk, pre=False, t0=0.0, dur=3.2)
        sk.squeeze(0, -1.6, 2.4)      # the shore well under way at the cut
        path = np.vstack([[(-700.0, an['path'][0][1] - 20)], np.asarray(an['path'], float)])
        dl = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
        def at(dist):
            return (float(np.interp(dist, dl, path[:, 0])), float(np.interp(dist, dl, path[:, 1])))
        s = 0.78
        period = 1.25
        # the bier party: two bearers at the near side (ends), two at the far side, the bier with Balder between
        near = ch2_cycle(lambda k: cast.crowd('bearer', 'carry', variant=1, mode='grey',
                                              **dict(zip(('stride', 'lift'), cast.walk_params(k / 8 * period, period)))),
                         8, s=s, layer=110, seed=11)
        near2 = ch2_cycle(lambda k: cast.crowd('bearer', 'carry', variant=3, mode='grey',
                                               **dict(zip(('stride', 'lift'), cast.walk_params(k / 8 * period, period)))),
                          8, s=s, layer=130, seed=12)
        far = ch2_cycle(lambda k: cast.crowd('bearer', 'carry', variant=2, mode='grey',
                                             **dict(zip(('stride', 'lift'), cast.walk_params(k / 8 * period, period)))),
                        8, s=s * 0.97, layer=60, seed=13)
        hand = cast.anchor(cast.crowd('bearer', 'carry', variant=1, mode='grey'), 'hand_n', 0, 0, s, 1)
        hy = hand[1] - 4
        # the bier: a plank with a linen cloth, Balder lying on it (head toward the back)
        bk = Sketch(21)
        bk.on(84).at(-100)
        Lb = 330 * s
        plank = np.array([(-Lb / 2, hy - 6), (Lb / 2, hy - 6), (Lb / 2, hy + 6), (-Lb / 2, hy + 6)])
        bk.occ(plank)
        bk.add(np.vstack([plank, plank[:1]]), w=1.8)
        bk.wash(plank, WOODC, 0.55)
        cloth = np.array([(-Lb / 2 + 14, hy - 8), (Lb / 2 - 14, hy - 8), (Lb / 2 - 24, hy + 18), (-Lb / 2 + 24, hy + 18)])
        bk.on(86).occ(cloth)
        bk.add(cloth[[1, 2, 3, 0]], w=1.3, a=0.8)
        bk.wash(cloth, LINEN, 0.5)
        bk.on(92)
        cast.put(bk, cast.balder('bier'), 10, hy - 8, s * 0.95, 1)
        bier = at_time(bk.items, 1e9)
        d0 = 420.0
        d1 = d0 + 185.0 * D

        def party(u):
            dd = d0 + (d1 - d0) * min(1.0, u / max(1.0, D))
            x, y = at(dd)
            xb, yb = at(dd - 200 * s)
            xf, yf = at(dd + 200 * s)
            its = ch2_cycle_at(far, u, period, xb + 26, yb - 10, 0.5) + ch2_cycle_at(far, u, period, xf + 26, yf - 10)
            its += ch2_shift(bier, x, y)
            its += ch2_cycle_at(near, u, period, xb, yb, 0.0) + ch2_cycle_at(near2, u, period, xf, yf, 0.5)
            return its
        S.dyn = party
        S.cam = drift(1.0, (980, 540), 1.04, (1330, 560), D)
        S.night = 0.0
    out.append(Shot(TM.card_end(17), d_carry, name='033 they carry Balder to his ship', seed=201))

    # 034 Nanna at the ship's side: she sees the body taken aboard (Balder inks onto the pyre), her hand goes to her
    # chest, she folds; the camera rises from her to the pyre.
    def d_nanna(S):
        sk = S.sk
        D = S.dur
        an, M, ship, top, deck = _shore_world(sk, pre=True)
        s = 0.8
        t_aboard = S.t(w(17, 'taken aboard'))
        t_break = S.t(w(17, 'her heart breaks'))
        t_dies = S.t(w(17, 'and she dies'))
        sk.on(60).at(max(0.3, t_aboard - 0.9))
        cast.put(sk, cast.balder('bier'), top[0] + 20, top[1], s)
        nx, ny = an['nanna']
        nx -= 10
        A = ch2_items(cast.woman('stand', as_='nanna'), nx, ny, s, 1, 100)
        Bc = ch2_items(cast.woman('hand_chest', as_='nanna'), nx, ny, s, 1, 100)
        folds = [ch2_items(cast.woman('fold', as_='nanna', t=k / 5), nx, ny, s, 1, 100) for k in range(1, 6)]
        ph = [(-1, A), (t_aboard + 0.5, Bc)] + [(t_break + 0.25 + 0.3 * k, F) for k, F in enumerate(folds)]
        S.dyn = lambda u: ch2_phases(u, ph)
        ch2_label(sk, 'NANNA', nx + 4, ny + 46, max(0.4, S.t(w(17, 'Nanna')) - 0.1), size=40)
        z0, z1 = 1.55, 1.5
        S.cam = lambda u: env(u, [(0, (z0, 1430, 680)), (t_aboard, (z0, 1440, 672)),
                                  (t_dies, (z1, 1470, 660)), (D, (z1, 1560, 560))])
        S.night = 0.0
    out.append(Shot(w(17, 'and when his wife') - 0.25, d_nanna, name='034 Nanna sees him taken aboard', seed=202))

    # 035 she is laid beside him; One question about this funeral is never answered: close on the pyre, Odin bends
    # to his son's ear; where the words would be, the paper is left bare (the ringed blank).
    def d_whisper(S):
        sk = S.sk
        D = S.dur
        k = 2.0                                     # the close: the shore and ship drawn 2x, pen-sized lines
        sk.at(-100)
        an, M, ship, top, deck_y = _shore_world(sk, pre=True, k=k, c=(1160.0, 1040.0))
        sb = 0.8 * k
        bx = top[0] + 10
        # the deck he stands on: planking laid over the hull amidships, the pyre standing on it
        ddep = 38.0
        sk.at(-100)
        ch2_deck(sk, -400.0, top[0] + 520, deck_y, depth=ddep, layer=25)
        # the pyre's top: a linen sheet over the last logs, seen a little from above, so the two can lie on it
        tx, ty = top
        sk.on(40).at(-100)
        sh_ = np.array([(tx - 214, ty + 3), (tx + 214, ty + 3), (tx + 200, ty - 62), (tx - 200, ty - 62)])
        sk.occ(sh_)
        sk.wash(sh_, LINEN, 0.55)
        sk.add(np.vstack([sh_, sh_[:1]]), w=1.6, a=0.85)
        for xx in np.linspace(tx - 170, tx + 170, 5):
            sk.add(smooth((xx, ty + 3), (xx + 3, ty + 16), (xx - 2, ty + 26)), w=1.0, a=0.5)
        sk.add(np.array([(tx - 214, ty + 3), (tx - 206, ty + 24), (tx + 206, ty + 24), (tx + 214, ty + 3)]), w=1.2, a=0.6)
        # Balder lies on his back on the near half, arms at his sides; Nanna lies beside him on the far half
        Fb = ch2_lay_flat(cast.balder('bier'))
        Fn = ch2_lay_flat(cast.woman('lie', as_='nanna'))
        sk.on(70).at(-100)
        cast.put(sk, Fb, bx, ty + 2, sb)
        sk.on(55).at(-100)
        cast.put(sk, Fn, bx + 46, ty - 28, sb * 0.96)      # fix round 2: on the sheet (she lay 16 px above it)
        # Odin on the deck at the head end (there from the first frame), bending to the ear
        hx = cast.anchor(Fb, 'head', bx, ty + 2, sb)
        ox = hx[0] - 150 - 70 * sb
        oy = deck_y - ddep * 0.45
        A = ch2_items(cast.odin('stand', spear=False), ox, oy, sb, 1, 90)
        Fo = cast.odin('bend_whisper', spear=False)
        Bo = ch2_items(Fo, ox, oy, sb, 1, 90)
        t_bend = S.t(w(18, 'about this funeral'))
        S.dyn = lambda u: ch2_phases(u, [(0, A), (t_bend, Bo)])
        mo = cast.anchor(Fo, 'head', ox, oy, sb)
        bxk, byk = (mo[0] + 30 * sb + hx[0]) / 2 - 4, (mo[1] + hx[1]) / 2 - 10
        ch2_blank(sk, bxk, byk, rx=32, ry=25, t0=S.t(w(18, 'never answered')) - 0.1)
        self_c = (bxk + 40, byk + 10)
        S.cam = lambda u: env(u, [(0, (1.0, 1000, 540)), (t_bend - 0.4, (1.05, 990, 540)),
                                  (D, (1.55, self_c[0] - 20, self_c[1] + 40))])
        S.night = 0.0
    out.append(Shot(w(17, 'and she is laid') - 0.25, d_whisper, name='035 the unanswered whisper', seed=203))

    # 036 in another poem Odin asks a giant what he whispered: a different telling, so it is cut in stone: the
    # seated giant and the wanderer in the broad hat, heads close; the question as a strip beneath.
    def stone_hall(t0, dur, surrender):
        sk = Sketch(31)
        sk.on(10)
        an = stone.giants_hall(sk, 960, 405, s=0.9, t0=t0, dur=dur, surrender=surrender)
        return sk.items, an
    def d_stone(S):
        sk = S.sk
        D = S.dur
        its, an = stone_hall(-1.0, 2.4, False)      # the panel under way at the cut
        sk.items.extend(its)
        cards.quote_from_plan(sk, '036', t0=1.5, dur=2.6)
        S.cam = drift(1.0, (925, 540), 1.0, (990, 540), D)      # a pan only: the strip's reference stays title-safe
        S.night = 0.0
    out.append(Shot(w(18, 'in another poem') - 0.25, d_stone, name='036 the giant\'s poem, in stone', seed=204))

    def d_stone_close(S):
        sk = S.sk
        D = S.dur
        A, an = stone_hall(-50, 1.0, False)
        Bs, _ = stone_hall(-50, 1.0, True)
        t_def = S.t(w(18, 'admits defeat'))
        S.dyn = lambda u: ch2_phases(u, [(-1, A), (t_def, Bs)])
        gx, gy = an['giant_head']
        wx, wy = an['wanderer_head']
        S.cam = lambda u: env(u, [(0, (1.32, (gx + wx) / 2 + 20, gy + 150)), (t_def - 0.2, (1.38, (gx + wx) / 2, gy + 150)),
                                  (D, (1.3, (gx + wx) / 2 - 30, gy + 160))])
        S.night = 0.0
    out.append(Shot(w(18, 'and the giant') - 0.25, d_stone_close, name='036b the giant admits defeat', seed=205))



# =================================================================== Hermod's ride (p19, p20, p21)
def _hel_hall(sk):
    """S3 Hel's hall at width 2600 (seen before: fully drawn), the dead grey on the benches, Balder and Nanna in the
    high seat. Returns (anchors, s)."""
    an = sets.set_hall(sk, 'hel', pre=True, x0=0, width=2600, layer=0)
    s = 1.1
    bl = an['behind_layer']
    for i, (x, y) in enumerate(an['seats']):
        if i % 2 == 1 and i < 12:
            continue
        sk.on(bl - 0.6 + 0.04 * i).at(-100)
        cast.put(sk, cast.crowd('dead', 'seated_bowed', variant=i % 5, mode='grey'), x + 18, y + 82.3 * s, s)
    hx, hy = an['high_seat']
    sk.on(30).at(-100)
    cast.put(sk, ch2_noseat(cast.woman('enthroned', as_='nanna')), hx - 30, hy + 81.5 * s * 1.18, s * 1.18)
    sk.on(42).at(-100)
    cast.put(sk, ch2_noseat(cast.balder('highseat')), hx + 40, hy + 85.7 * s * 1.18, s * 1.18)
    myth.predrawn(sk, 0)
    return an, s


def _p19_p21(TM, out):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    # 037 Frigg asks who will ride to Hel; Odin's son Hermod steps forward out of the line of gods.
    def d_frigg(S):
        sk = S.sk
        D = S.dur
        an = sets.set_hall(sk, 'frigg', pre=True, layer=0)
        fl = an['floor']
        s = 1.08
        sk.on(20).at(-100)
        cast.put(sk, cast.frigg('ask'), 860, fl, s * 1.04, 1)
        gods = [(1290, 'god', 0), (1500, 'god', 3), (1640, 'goddess', 1), (1780, 'god', 4)]
        for i, (x, role, v) in enumerate(gods):
            sk.on(40 + 12 * i).at(-100)
            cast.put(sk, cast.crowd(role, 'stand', variant=v), x, fl, s, -1)
        myth.predrawn(sk, 0)
        t_her = S.t(w(19, "and Odin's son"))
        hx0, hx1 = 1395, 1170
        A = ch2_items(cast.young_god('stand', as_='hermod'), hx0, fl, s, -1, 46)
        steps = [ch2_items(cast.young_god('step_forward', as_='hermod', **dict(zip(('stride', 'lift'),
                                                                                 cast.walk_params(q * 0.5, 1.0)))),
                           hx0 + (hx1 - hx0) * q, fl, s, -1, 100) for q in (0.25, 0.5, 0.75)]
        Bh = ch2_items(cast.young_god('step_forward', as_='hermod'), hx1, fl, s, -1, 100)
        ph = [(-1, A)] + [(t_her + 0.2 + 0.22 * k, F) for k, F in enumerate(steps)] + [(t_her + 0.86, Bh)]
        S.dyn = lambda u: ch2_phases(u, ph)
        ch2_label(sk, 'HERMOD', hx1, fl + 52, S.t(w(19, 'Hermod')) - 0.05)
        S.cam = lambda u: env(u, [(0, (1.2, 980, 640)), (t_her - 0.6, (1.16, 1060, 640)), (D, (1.24, 1250, 650))])
        S.night = 0.0
    out.append(Shot(ps(19) - 0.25, d_frigg, name='037 Frigg asks; Hermod steps forward', seed=206))

    # 038 Hermod rides nine nights down through valleys so dark he sees nothing: nine ridgelines in deepening umber,
    # the rider small on the pale road; nine small strokes are ticked in the corner, one a night.
    def d_ride(S):
        sk = S.sk
        D = S.dur
        an = sets.set_helroad(sk, 'ridges', pre=True, x0=0, width=3200, layer=0)
        road = np.asarray(an['road'], float)
        dl = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(road, axis=0).T))])
        s = 0.5
        cyc = ch2_rider_cycle(lambda: cast.young_god('ride_lean', as_='hermod'), 6, s, -1, layer=60)
        def pos(u):
            d = dl[-1] * (0.06 + 0.9 * min(1.0, u / D))
            return float(np.interp(d, dl, road[:, 0])), float(np.interp(d, dl, road[:, 1]))
        def cam(u):
            x, y = pos(u)
            k = min(1.0, u / D)
            z = 1.0 + 0.08 * k
            return (z, min(max(x - 120 + 80 * k, 960 / z + 4), 3200 - 960 / z - 4), min(max(y - 40, 540 / z + 2), 1080 - 540 / z - 2))
        t_nine = S.t(w(19, 'nine nights'))
        t_dark = S.t(w(19, 'until he reaches'))
        def dyn(u):
            x, y = pos(u)
            its = ch2_cycle_at(cyc, u, 0.42, x, y + 4)
            z, cx, cy = cam(u)
            n = 0 if u < t_nine else 1 + int(8 * min(1.0, (u - t_nine) / max(0.5, t_dark - t_nine)))
            tk = [('s', seg((110 + j * 24, 96), (115 + j * 24, 142), 3), 2.6, 0.9, 90) for j in range(n)]
            tk += [('w', np.array([(80, 70), (110 + 24 * 9, 70), (110 + 24 * 9, 168), (80, 168)]), GLOW, 0.5, 89)] if n else []
            return its + ch2_to_world(tk + at_time(cap, u), (z, cx, cy))
        cap = ch2_caption_items('nine nights', t_nine + 0.3, size=44, lift=1.0)
        S.dyn = dyn
        S.cam = cam
        S.night = 0.68
    out.append(Shot(w(19, 'and rides nine') - 0.25, d_ride, name='038 nine nights through the dark valleys', seed=207))

    # 039 He crosses its gold-roofed bridge, jumps the gate of Hel without touching it: the rider gallops under the
    # ochre roof over the black river and clears the high barred gate, all eight legs tucked.
    def d_bridge(S):
        sk = S.sk
        D = S.dur
        an = sets.set_helroad(sk, 'bridge', pre=True, layer=0)
        deck = np.asarray(an['deck'], float)
        s = 0.45
        cyc = ch2_rider_cycle(lambda: cast.young_god('ride_lean', as_='hermod'), 6, s, 1, layer=60)
        t_jump = S.t(w(20, 'jumps the gate'))
        x_to = an['leap'][0][0] - 100
        gx, gtop = an['gate'][0], an['gate_top']
        x_land = an['leap'][-1][0] + 170
        t_in = 0.0
        t_off = t_jump - 0.1
        lead = (t_off - t_in)
        jd = 1.7
        # a tight leap: at the top the hooves clear the gate's top bar by a hand's breadth, no more
        hop = 605.0 - (gtop - 24.0 - 14.0 * s)
        # the bridge's near parapet drawn again in front of the rider, so he rides ON the deck, under the roof
        # (his legs behind the planking), not along the outside of it
        bx0_, bx1_, dy0_ = 1920 * 0.04, 1920 * 0.66, 650.0
        arch_ = lambda x: dy0_ - 34 * math.sin(math.pi * min(1, max(0, (x - bx0_) / (bx1_ - bx0_))))
        xs_ = np.linspace(bx0_ - 40, bx1_ + 30, 30)
        dtop_ = np.array([(x, arch_(x)) for x in xs_])
        par_ = np.vstack([dtop_ + (0, 1.5), (dtop_ + (0, -90))[::-1]])
        sk.on(64).at(-100)
        sk.occ(par_)
        sk.wash(par_, UMBERW, 0.42)
        sk.add(dtop_ + (0, -90), w=2.4)
        sk.add(dtop_, w=3.0)
        for x in np.arange(bx0_, bx1_, 22):
            sk.add(seg((x, arch_(x) - 88), (x, arch_(x) - 2)), w=1.0, a=0.5)
        myth.predrawn(sk, 0)
        def leap_items(q):
            H = B.sleipnir(0.0, 'leap', leap=q)
            sk2 = Sketch(9)
            sk2.on(60).at(-100)
            xx = x_to + (x_land - x_to) * q
            yy = 650 + (560 - 650) * q - hop * 4 * q * (1 - q)
            B.put(sk2, H, xx, yy, s, 1)
            sx, sy = B.anchor(H, 'saddle', xx, yy, s, 1)
            sk2.on(72).at(-100)
            cast.mount(sk2, cast.young_god('ride_lean', as_='hermod'), (sx, sy), s, 1)
            return at_time(sk2.items, 1e9), (xx, yy)
        LQ = [leap_items(q) for q in np.linspace(0, 1, 13)]
        def rider(u):
            if u < t_off:
                k = (u - t_in) / lead
                x = 260 + (x_to - 260) * k
                y = float(np.interp(x, deck[:, 0], deck[:, 1], left=650, right=650))
                return ch2_cycle_at(cyc, u, 0.42, x, y), (x, y)
            q = (u - t_off) / jd
            if q < 1:
                its, p = LQ[min(12, int(q * 12 + 0.5))]
                return its, p
            x = x_land + (u - t_off - jd) * 260
            return ch2_cycle_at(cyc, u, 0.42, x, 560), (x, 560)
        S.dyn = lambda u: rider(u)[0] if u >= t_in else []
        def cam(u):
            x, y = rider(max(u, t_in))[1]
            follow = (1.38, min(max(x + 120, 960 / 1.38), 1920 - 960 / 1.38), 548)
            # wide for the leap, then a slow push toward the shut gate he has cleared
            wide = env(u, [(t_off + jd, (1.0, 960.0, 300.0)), (D, (1.1, 1040.0, 330.0))])
            k = env(u, [(0, 0.0), (t_off - 0.9, 0.0), (t_off + 0.1, 1.0)])
            return tuple(a_ + (b_ - a_) * k for a_, b_ in zip(follow, wide))
        S.cam = cam
        S.night = 0.68
    out.append(Shot(ps(20) - 0.25, d_bridge, name='039 the gold-roofed bridge, the leap over the gate', seed=208))

    # 040 and finds his brother in the seat of honour; in the morning he asks Hel to let Balder ride home: a pan
    # along the benches of grey dead to the high seat (Balder, Nanna beside him), then to Hel, Hermod before her.
    def d_hall(S):
        sk = S.sk
        D = S.dur
        an, s = _hel_hall(sk)
        t_morn = S.t(w(20, 'in the morning'))
        t_hel = S.t(w(20, 'asks Hel'))
        hel_x = an['hel'][0] + 40
        A = ch2_items(cast.woman('enthroned', as_='hel'), hel_x, an['floor'], s * 1.12, -1, 60, t0=t_morn - 0.2,
                      dur=1.3)
        Hm = ch2_items(cast.young_god('stand', as_='hermod'), hel_x - 270, an['floor'], s, 1, 80,
                       t0=t_morn + 0.4, dur=1.2)
        Hs = ch2_items(cast.young_god('speak', as_='hermod'), hel_x - 270, an['floor'], s, 1, 80)
        S.dyn = lambda u: at_time(A, u) + ch2_phases(u, [(t_morn + 0.4, Hm), (t_hel, Hs)])
        ch2_label(sk, 'HEL', hel_x - 40, an['floor'] + 52, S.t(w(20, 'asks Hel')) + 0.15)
        S.cam = lambda u: env(u, [(0, (1.15, 900, 600)), (t_morn - 0.8, (1.15, 1700, 600)),
                                  (D, (1.1, 2560 - 960 / 1.1, 590))])
        S.night = 0.7
    out.append(Shot(w(20, 'and finds his') - 0.25, d_hall, name="040 Balder in the high seat; Hermod asks Hel", seed=209))

    # 041 Hel sets a test: she raises one finger; beside her a balance is drawn, and at "weep" a single tear falls
    # into one pan.
    def d_test(S):
        sk = S.sk
        D = S.dur
        k = 2.2
        an = sets.set_hall(sk, 'hel', pre=True, x0=0, width=2600, layer=0)
        ch2_scale_items(sk, 0, (1900.0, 700.0), (1060.0, 520.0), k)
        floor = 520 + (an['floor'] - 700) * k
        hs = 1.1 * 1.12 * k * 0.92
        hx = 1240
        A = ch2_items(cast.woman('enthroned', as_='hel'), hx, floor, hs, -1, 30)
        Fr = cast.woman('raise_finger', as_='hel')
        Bf = ch2_items(Fr, hx, floor, hs, -1, 30)
        t_up = S.t(w(21, 'Hel sets')) + 0.3
        t_bal = S.t(w(21, 'if everything'))
        t_weep = S.t(w(21, 'will weep'))
        bx, by, bs = 600, 260, 1.9
        sk.on(70)
        sk.at(t_bal)
        i0 = len(sk.items)
        Bal0 = Sketch(4)
        Bal0.on(70).at(t_bal)
        Bal0.add(seg((bx, by - 400), (bx, by - 14)), w=1.6, a=0.85, dur=0.3)
        B.balance(Bal0, bx, by, bs, tear=False)
        Bal0.squeeze(0, t_bal, t_bal + 1.6)
        Bal1 = Sketch(4)
        Bal1.on(70).at(-100)
        Bal1.add(seg((bx, by - 400), (bx, by - 14)), w=1.6, a=0.85, dur=0.3)
        B.balance(Bal1, bx, by, bs, tear=True)
        bal1 = Bal1.items
        # where the tear lands: the left pan (the balance's tear sits there)
        tx = bx - 130 * bs
        t_land = t_weep + 1.0
        def dyn(u):
            its = ch2_phases(u, [(-1, A), (t_up, Bf)])
            its += at_time(Bal0.items, u) if u < t_land else at_time(bal1, 1e9)
            if t_weep - 0.2 <= u < t_land:
                q = ss((u - (t_weep - 0.2)) / 1.2)
                its += ch2_drop(tx, by - 120 + (by + 150 * bs - by + 120) * q * 0.86, 6.0, layer=78)
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 1100, 520)), (t_up + 0.6, (1.12, 1160, 440)),
                                  (t_bal + 0.6, (1.05, 880, 480)), (D, (1.1, 760, 520))])
        S.night = 0.66
    out.append(Shot(ps(21) - 0.25, d_test, name='041 Hel sets a test: if everything weeps', seed=210))

    # 042 but if one thing refuses, he stays with her: Balder in the high seat, Nanna beside him; Hel before them.
    def d_stays(S):
        sk = S.sk
        D = S.dur
        an, s = _hel_hall(sk)
        hel_x = an['hel'][0] + 40
        sk.on(60).at(-100)
        cast.put(sk, cast.woman('enthroned', as_='hel'), hel_x, an['floor'], s * 1.12, -1)
        myth.predrawn(sk, 0)
        hx, hy = an['high_seat']
        S.cam = drift(1.35, (1900, 640), 1.6, (1960, 610), D)
        S.night = 0.72
    out.append(Shot(w(21, 'but if one') - 0.25, d_stays, name='042 he stays with her', seed=211))


# =================================================================== everything weeps; Thokk (p22, p23, p24)
def _p22_p24(TM, out):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    # 043 So messengers go out, and people weep, and animals, and earth and stones and trees and every metal: the
    # farmstead in a thaw; riders go out along the four roads; at the door two people weep; the horse by the byre
    # hangs its head; a drop runs down the standing stone, the bare tree, the iron pot, each as it is named.
    def d_weep(S):
        sk = S.sk
        D = S.dur
        an = sets.set_farm(sk, 'thaw', t0=-1.5, dur=2.6, x0=0, width=2600, layer=0)      # under way at the cut
        yard = an['yard']
        sm = 0.56
        hcyc = []
        for k in range(6):
            Hh = cast.horse(k / 6, 'gallop', harness=False)
            sk2 = Sketch(5)
            sk2.on(40).at(-100)
            cast.put(sk2, Hh, 0, 0, sm)
            sk2.on(52).at(-100)
            cast.mount(sk2, cast.crowd('messenger', 'ride', variant=2), (-6 * sm, -186 * sm), sm)
            hcyc.append(at_time(sk2.items, 1e9))
        hcyc_l = [ch2_shift([(it[0], np.array([2 * 0, 0]) + it[1] * np.array([-1, 1])) + tuple(it[2:])
                             if it[0] != 't' else it for it in c], 0, 0) for c in hcyc]
        roads = [np.asarray(r, float) for r in an['roads']]
        t_go = S.t(w(22, 'messengers go out')) - 0.2
        def rider(u, r, faceleft, delay):
            q = (u - t_go - delay) / 6.0
            if q <= 0:
                return []
            q = min(q, 1.0)
            P = roads[r]
            x = float(np.interp(q, [0, 1], [P[0, 0], P[-1, 0]]))
            y = float(np.interp(q, [0, 1], [P[0, 1], P[-1, 1]]))
            return ch2_cycle_at(hcyc_l if faceleft else hcyc, u, 0.45, x, y + 6)
        # people at the door, the horse at the byre
        dx, dy = an['door']
        t_people = S.t(w(22, 'and people weep'))
        P1 = ch2_items(cast.crowd('farmwife', 'weep', variant=1), dx - 70, dy + 8, 0.6, 1, 70, t0=t_people - 0.3, dur=0.8)
        P2 = ch2_items(cast.crowd('farmer', 'weep', variant=2), dx + 70, dy + 8, 0.6, -1, 82, t0=t_people - 0.1, dur=0.8)
        bx, by = an['byre']['door']
        t_anim = S.t(w(22, 'and animals'))
        Hs = ch2_items(cast.horse(0.0, 'stand', harness=False, head_up=-0.6), bx - 150, by + 30, 0.5, 1, 60,
                       t0=t_anim - 0.4, dur=0.8)
        wp = an['weepers']
        t_st, t_tr, t_me = S.t(w(22, 'and stones')), S.t(w(22, 'and trees')), S.t(w(22, 'every metal'))
        drip = an['dyn']['drips']
        def dyn(u):
            its = at_time(P1, u) + at_time(P2, u) + at_time(Hs, u)
            its += rider(u, 0, True, 0.0) + rider(u, 1, False, 0.3)
            for (x, y), t in ((wp[0], t_st), (wp[2], t_tr), (wp[1], t_me)):
                if u >= t:
                    ph = ((u - t) * 0.45) % 1.0
                    its += [('s', seg((x, y), (x + 1, y + 90 * ph), 6), 2.0, 0.8, 95)] + \
                        ch2_drop(x + 1, y + 90 * ph, 6.5, layer=95)
            if u >= t_anim:
                ex, ey = cast.anchor(cast.horse(0.0, 'stand', harness=False, head_up=-0.6), 'mouth', bx - 150, by + 30, 0.5)
                ph = ((u - t_anim) * 0.5) % 1.0
                its += [('k', ellpoly(ex - 22, ey - 12 + 30 * ph, 2.6, 4.0, 8), 0.8, 95)]
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (0.76, 1290, 560)), (t_people - 0.3, (0.8, 1250, 580)), (D, (0.9, 1180, 620))])
        S.night = 0.08
    out.append(Shot(ps(22) - 0.25, d_weep, name='043 messengers go out, and everything weeps', seed=212))

    # 044 the way, Snorri says, cold things weep when they are brought out of the frost into warmth: the eave of the
    # house in a thaw, every icicle running; the camera tilts down the wet wall to a wet stone; warmth comes in.
    def d_thaw(S):
        sk = S.sk
        D = S.dur
        an = sets.set_farm(sk, 'eave', t0=0.0, dur=2.4, layer=0)
        t_warm = S.t(w(22, 'into warmth'))
        sk.on(9).at(t_warm - 0.4)
        sk.wash(np.array([(1100, -100), (2100, -100), (2100, 1200), (700, 1200)]), OCHRE, 0.14, dur=2.5)
        drip = an['dyn']['drips']
        S.dyn = lambda u: drip(u) if u > 1.6 else []
        S.cam = lambda u: env(u, [(0, (1.22, 960, 420)), (1.2, (1.22, 960, 430)), (D, (1.16, 1060, 700))])
        S.night = 0.08
    out.append(Shot(w(22, 'the way, Snorri') - 0.25, d_thaw, name='044 cold things weep, out of the frost', seed=213))

    # 045 On the way home they find a giantess sitting in a cave: the cave mouth, the messengers outside, inside a
    # big rough-clad woman on a rock, arms folded, dry-eyed. She gives her name: THOKK.
    def d_cave(S):
        sk = S.sk
        D = S.dur
        an = sets.set_cavern(sk, 'mouth', t0=-1.6, dur=2.6, layer=0)     # well under way at the cut
        sx, sy = an['seat']
        ts = 1.38
        Ft = cast.thokk('seated')
        Ft.parts = [p for p in Ft.parts if p.get('lo') != -3]
        t_gi = S.t(w(23, 'a giantess'))
        T = ch2_items(Ft, sx + 10, sy + 92.4 * ts, ts, 1, 30, t0=max(1.2, t_gi - 0.6), dur=1.4)
        ms = []
        for i, (x, y) in enumerate(an['outside'][:3]):
            ms.append(ch2_items(cast.crowd('messenger', 'stand', variant=i), x + 40 * i - 40, y + 4, 0.86, -1,
                                50 + 12 * i, t0=0.6 + 0.3 * i, dur=0.9))
        S.dyn = lambda u: at_time(T, u) + sum((at_time(m, u) for m in ms), [])
        ch2_label(sk, 'THOKK', sx + 30, an['mouth'][1] + 66, S.t(w(23, 'Thock')) - 0.1)
        fx, fy = cast.anchor(Ft, 'head', sx + 10, sy + 92.4 * ts, ts)
        S.cam = lambda u: env(u, [(0, (1.0, 1000, 560)), (t_gi, (1.0, 1060, 580)), (D, (1.4, fx + 160, fy + 170))])
        S.night = 0.3
    out.append(Shot(ps(23) - 0.25, d_cave, name='045 a giantess in a cave: Thokk', seed=214))

    # 046 Thokk's verse: the Old Norse line first, then the film's plain rendering.
    def d_verse(S):
        cards.quote_from_plan(S.sk, '046', t0=-1.3, dur=4.2)      # the band under way, the first line inking at the cut
        S.cam = drift(1.0, (960, 540), 1.05, (960, 530), S.dur)
        S.night = 0.0
    out.append(Shot(w(23, 'she will weep') - 0.25, d_verse, name='046 card: let Hel hold what she has', seed=215))

    # 047 People believe, Snorri adds, that she was Loki: close on the giantess's face; inside it, in thinner line,
    # a lean male profile is begun and not finished; a small question mark beside it.
    def d_believe(S):
        sk = S.sk
        D = S.dur
        an = sets.set_cavern(sk, 'mouth', pre=True, layer=0)
        sx, sy = an['seat']
        k = 2.3
        c = (760.0, 780.0)
        ch2_scale_items(sk, 0, (sx, sy), c, k)
        ts = 1.38 * k
        Ft = cast.thokk('seated')
        Ft.parts = [p for p in Ft.parts if p.get('lo') != -3]
        fx0, fy0 = c[0] + 10 * k, c[1] + 92.4 * ts
        sk.on(30).at(-100)
        cast.put(sk, Ft, fx0, fy0, ts)
        myth.predrawn(sk, 0)
        hx, hy = cast.anchor(Ft, 'head', fx0, fy0, ts)
        Lb = cast.norse_bust('loki')
        bs = ts * 0.205
        bh = Lb.anchors['head']
        t_loki = S.t(w(24, 'that she was Loki')) - 0.3
        Ol = ch2_sketch_outline(Lb, hx - bh[0] * bs + 4, hy - bh[1] * bs + 6, bs, 1, layer=60, t0=t_loki, dur=1.8,
                                upto=0.55, w=1.5, a=0.8, ymax=-330)
        sk.items.extend(Ol)
        sk.on(62).at(t_loki + 1.9)
        cards._text(sk, '?', hx + 150, hy - 70, size=64, font='serif', dur=0.15)
        caps = ch2_caption_items("'People believe ...'", S.t(ps(24)) + 0.2, sub='Snorri, Gylfaginning 49', lift=0.9)
        cam = lambda u: env(u, [(0, (1.0, hx + 60, hy + 200)), (t_loki, (1.06, hx + 60, hy + 180)),
                                (D, (1.22, hx + 60, hy + 140))])
        S.cam = cam
        S.dyn = lambda u: ch2_to_world(at_time(caps, u), cam(u))
        S.night = 0.3
    out.append(Shot(ps(24) - 0.25, d_believe, name='047 people believe she was Loki', seed=216))

    # 048 the whole world's grief defeated by a single refusal that nobody can prove: Hel's gate shut; behind the
    # bars, small and lit, Balder in the high seat. Slow pull back.
    def d_gate(S):
        sk = S.sk
        D = S.dur
        an = sets.set_helroad(sk, 'gate', pre=True, layer=0)
        bl = an['behind_layer']
        # behind the bars, nearer than the set's own small seat: the high seat, lit, and Balder in it, big enough to
        # read between the bars (his head and shoulders in a gap)
        hx, hfoot, ss_ = 996.0, 700.0, 0.78
        sk.on(bl - 0.6).at(-100)
        HS = sets.high_seat(sk, hx, hfoot, s=ss_, a=0.85)
        sk.glow(ellpoly(hx, hfoot - 190, 330, 300, 30), a=0.75)
        sk.on(bl - 0.4).at(-100)
        bs = 1.05
        cast.put(sk, ch2_noseat(cast.balder('highseat')), hx, HS['seat'][1] + 85.7 * bs, bs)
        myth.predrawn(sk, 0)
        # the bars hide all but slivers of him, so his name is lettered on a paper tab beside his head
        ch2_label(sk, 'BALDER', hx + 150, hfoot - 250, 0.3, size=40)
        S.cam = drift(1.55, (hx - 20, hfoot - 200), 1.0, (960, 540), D)
        S.night = 0.7
    out.append(Shot(w(24, 'because in his') - 0.25, d_gate, name='048 the gate stays shut', seed=217))


# =================================================================== Loki caught and bound (p25, p26, p27)
def _bound_figs(variant, an, arch=False):
    """Loki bound across the set's three stones (ch2_loki_bound: each stone touching him at shoulders, hips and
    knees), with the iron of the bands as a separate list. Returns (fig, lines_fig, iron_fig, scale, (x, y))."""
    F, ls, (hx, hy) = ch2_loki_bound(an, arch)
    Fl = ch2_loki_bound(an, arch)[0]
    Fl.parts = [p for p in Fl.parts if not (p.get('lo') == 8 and p['k'] in ('w', 'k'))]
    Fi = ch2_loki_bound(an, arch)[0]
    Fi.parts = [p for p in Fi.parts if p.get('lo') == 8 and p['k'] in ('w', 'k')]
    return F, Fl, Fi, ls, (hx, hy)


def _cave_group(sk, variant, layer=20, pre=True, t0=0.0, dur=None, sigyn='hold', arch=False):
    """S6 the cave ('bound' close or 'wide'), Loki on the stones, the snake on its spur, Sigyn with the bowl.
    Returns a dict of points: face, bowl, fang, spur, plus the anchors."""
    an = sets.set_cavern(sk, variant, t0=t0, pre=pre, layer=0, dur=dur)
    F, Fl, Fi, ls, (hx, hy) = _bound_figs(variant, an, arch)
    face = cast.anchor(F, 'face', hx, hy, ls)
    Sg = cast.woman('hold_bowl', as_='sigyn')
    bw = Sg.anchors['bowl']
    floor = an['sigyn'][1]
    sgx = face[0] - bw[0] * ls
    bowl = (face[0], floor + bw[1] * ls)
    k = ls / 2.67
    spur = (face[0] + 6 * k, bowl[1] - 260 * k)
    return dict(an=an, F=F, Fl=Fl, Fi=Fi, ls=ls, hips=(hx, hy), face=face, Sg=Sg, sgx=sgx, floor=floor, bowl=bowl,
                spur=spur, ks=0.95 * k)


def _p25_p27(TM, out):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    # 049 Loki runs and hides as a salmon under a waterfall, but the gods net him: a salmon holds under the fall;
    # Thor wades in the pool with the net, a god holds the far end on the bank; the fish leaps and drops into the net.
    def d_net(S):
        sk = S.sk
        D = S.dur
        an = sets.set_river(sk, 'fall', t0=-1.3, dur=2.2, x0=0, width=2600, layer=0)      # under way at the cut
        water = an['dyn']['water']
        wx, wy = an['wade']
        ry = an['river_y']
        ts = 1.0
        Th = ch2_items(cast.thor('wade_net', hammer=False), wx + 190, wy + 120, ts, -1, 40, t0=1.4, dur=1.2,
                       water=ry + 6)
        Fth = cast.thor('wade_net', hammer=False)
        hn = cast.anchor(Fth, 'hand_n', wx + 190, wy + 120, ts, -1)
        gx = 1480
        gy = an['ground'](gx)
        Fg = cast.crowd('god', 'carry', variant=3)
        G = ch2_items(Fg, gx, gy, 0.95, -1, 60, t0=1.6, dur=1.0)
        gh = cast.anchor(Fg, 'hand_n', gx, gy, 0.95, -1)
        t_net = S.t(w(25, 'net him'))
        t_leap = t_net - 1.3
        nets = []
        for b in np.linspace(0, 1, 5):
            nk = Sketch(6)
            nk.on(30).at(-100)
            B.net(nk, hn[0] - 40 * b, hn[1], gh[0], gh[1], depth=62 + 18 * b, sag=0.3, mesh=20, belly=40 * b)
            nets.append(at_time(nk.items, 1e9))
        sx0, sy0 = an['salmon']
        catch = (hn[0] + (gh[0] - hn[0]) * 0.35, ry + 34)
        def fish(u):
            fk = Sketch(8)
            fk.on(34).at(-100)
            if u < t_leap:
                B.salmon(fk, sx0 + 6 * math.sin(u * 2.0), sy0 + 4, 0.9, 1, bend=0.12 * math.sin(u * 3.1))
            else:
                q = min(1.0, (u - t_leap) / 1.0)
                x = sx0 + (catch[0] - sx0) * q
                y = sy0 + (catch[1] - sy0) * q - 260 * 4 * q * (1 - q)
                ang = -0.9 + 1.8 * q
                if q >= 1:
                    ang, x, y = 0.25, catch[0], catch[1]
                fk.on(46 if q < 1 else 34)
                B.salmon(fk, x, y, 0.9, 1, ang=ang, bend=0.35 * math.sin(q * 9))
            return at_time(fk.items, 1e9)
        t_s = S.t(w(25, 'salmon')) - 0.4
        def dyn(u):
            its = water(u) if u > 1.9 else []
            if u > t_s:
                its += fish(u)
            if u > 2.4:
                b = min(1.0, max(0.0, (u - 2.4) / max(0.5, t_net + 0.6 - 2.4)))
                its += nets[int(b * 4 + 0.5)]
            return its + at_time(Th, u) + at_time(G, u)
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 960, 560)), (t_leap, (1.08, 900, 600)), (D, (1.2, 860, 640))])
        S.night = 0.0
    out.append(Shot(ps(25) - 0.25, d_net, name='049 the salmon under the fall; the net', seed=218))

    # 050 set three flat stones on edge in a cave, and bind him across them with the entrails of his own son, which
    # harden into iron: the stones ink as named, Loki is laid across them and the bands appear; at "harden into
    # iron" they go dark. (The binding material is in the narration only.)
    def d_bind(S):
        sk = S.sk
        D = S.dur
        g = _cave_group(sk, 'bound', pre=False, t0=-1.5, dur=2.4)      # the cave well under way at the cut
        t_bind = S.t(w(25, 'and bind him'))
        t_iron = S.t(w(25, 'which harden'))
        Lk = ch2_items(g['Fl'], g['hips'][0], g['hips'][1], g['ls'], 1, 30, t0=t_bind - 0.4, dur=2.4)
        Ir = ch2_items(g['Fi'], g['hips'][0], g['hips'][1], g['ls'], 1, 30, t0=t_iron + 0.3, dur=1.4)
        sk.items.extend(Lk + Ir)
        hx, hy = g['hips']
        S.cam = lambda u: env(u, [(0, (1.0, 960, 560)), (t_bind - 0.5, (1.12, 960, 600)),
                                  (D, (1.3, hx - 40, hy - 40))])
        S.night = 0.7
    out.append(Shot(w(25, 'set three flat') - 0.25, d_bind, name='050 three stones; Loki bound', seed=219))

    # 051 A snake is hung above his face to drip venom, and his wife Sigyn stands holding a bowl beneath it: close on
    # the snake, the drop swelling at the fang and falling into the bowl.
    def cave_scene(S, variant, sigyn_from=None, pre=True):
        sk = S.sk
        g = _cave_group(sk, variant, pre=True)
        sk.on(25).at(-100)
        cast.put(sk, g['F'], g['hips'][0], g['hips'][1], g['ls'])
        ch2_spur(sk, g['spur'][0], g['spur'][1], s=g['ls'] / 2.67, layer=7)
        myth.predrawn(sk, 0)
        return g

    def snake_items(g, drop, sway=0.0):
        F = B.snake_hanging(drop=drop, sway=sway)
        return F, ch2_items(F, g['spur'][0] - 4, g['spur'][1] - 6, g['ks'], 1, 12, beast=True)

    def drip_cycle(g, u, period=2.2, into='bowl'):
        """the snake with a drop swelling at its fang, falling every period seconds into the bowl (or the face)"""
        q = (u % period) / period
        swell = min(1.0, q / 0.75)
        F, its = snake_items(g, swell if q < 0.75 else 0.0, sway=0.15 * math.sin(u * 0.9))
        its = at_time(its, 1e9)
        fx, fy = B.anchor(F, 'fang', g['spur'][0] - 4, g['spur'][1] - 6, g['ks'])
        if q >= 0.75:
            yt = g['bowl'][1] - 10 if into == 'bowl' else g['face'][1] - 6
            f = (q - 0.75) / 0.25
            its += ch2_drop(fx, fy + (yt - fy) * f * f, 5.0 * g['ks'] + 1.5, layer=24)
        return its, (fx, fy)

    def d_snake(S):
        D = S.dur
        g = cave_scene(S, 'bound')
        sk = S.sk
        t_sig = S.t(w(26, 'and his wife'))
        Sg = ch2_items(g['Sg'], g['sgx'], g['floor'], g['ls'], 1, 50, t0=t_sig - 0.2, dur=0.9)
        t_sn = S.t(w(26, 'A snake')) + 0.1
        Fs, sn_in = snake_items(g, 0.0)
        def dyn(u):
            if u < t_sn + 1.2:
                its = at_time(sn_in, u - t_sn + 0.0) if u >= t_sn else []
                its = at_time(ch2_items(Fs, g['spur'][0] - 4, g['spur'][1] - 6, g['ks'], 1, 12, t0=t_sn, dur=1.1,
                                        beast=True), u) if u >= t_sn else []
            else:
                its = drip_cycle(g, u - t_sn - 1.2, into='bowl' if u > t_sig + 1.4 else 'face')[0]
            return its + at_time(Sg, u)
        S.dyn = dyn
        ch2_label(S.sk, 'SIGYN', g['sgx'] - 170, g['floor'] - 230, S.t(w(26, 'Siggin')) - 0.05)
        fx, fy = g['face']
        S.cam = ch2_clamp(lambda u: env(u, [(0, (1.45, fx + 40, g['spur'][1] + 160)),
                                            (t_sig, (1.35, fx - 40, g['bowl'][1] + 40)),
                                            (D, (1.25, fx - 60, g['bowl'][1] + 120))]))
        S.night = 0.66
    out.append(Shot(ps(26) - 0.25, d_snake, name='051 the snake; Sigyn holds the bowl', seed=220))

    # 052 whenever she turns to empty it the venom lands: Sigyn turns away with the full bowl, a drop falls on his
    # face, he arches; the picture shudders.
    def d_lands(S):
        D = S.dur
        sk = S.sk
        g = _cave_group(sk, 'bound', pre=True)
        ch2_spur(sk, g['spur'][0], g['spur'][1], s=g['ls'] / 2.67, layer=7)
        myth.predrawn(sk, 0)
        t_turn = S.t(w(26, 'whenever she turns')) + 0.5
        t_land = S.t(w(26, 'the venom lands'))
        hx, hy = g['hips']
        L0 = ch2_items(g['F'], hx, hy, g['ls'], 1, 25)
        Fa = _bound_figs('bound', g['an'], arch=True)[0]
        L1 = ch2_items(Fa, hx, hy, g['ls'], 1, 25)
        S0 = ch2_items(g['Sg'], g['sgx'], g['floor'], g['ls'], 1, 50)
        hd = g['F'].anchors['head'][0]
        Sa = ch2_items(cast.woman('carry_bowl', as_='sigyn', stride=0.35), hx + (hd - 95) * g['ls'], g['floor'],
                       g['ls'], -1, 50)
        def dyn(u):
            its = ch2_phases(u, [(-1, L0), (t_land + 0.15, L1)]) + ch2_phases(u, [(-1, S0), (t_turn, Sa)])
            if u < t_turn:
                its += drip_cycle(g, u + 0.3, into='bowl')[0]
            else:
                q = (u - t_turn) / max(0.3, t_land + 0.1 - t_turn)
                F, sn = snake_items(g, min(1.0, q * 1.3) if q < 0.75 else 0.0)
                its += at_time(sn, 1e9)
                fx, fy = B.anchor(F, 'fang', g['spur'][0] - 4, g['spur'][1] - 6, g['ks'])
                if 0.75 <= q < 1.0:
                    f = (q - 0.75) / 0.25
                    its += ch2_drop(fx, fy + (g['face'][1] - 6 - fy) * f * f, 6.0, layer=24)
            return its
        S.dyn = dyn
        fx, fy = g['face']
        base = lambda u: env(u, [(0, (1.15, fx + 60, fy - 60)), (D, (1.2, fx + 60, fy - 30))])
        S.cam = ch2_shake(ch2_clamp(base, -40, 1960), t_land + 0.15, dur=1.3, amp=10)
        S.night = 0.68
    out.append(Shot(w(26, 'whenever she turns') - 0.25, d_lands, name='052 she turns; the venom lands', seed=221))

    # 052b and his shuddering is what people call an earthquake: the farmstead again; the roof-posts shiver and a
    # crack runs across the field.
    def d_quake(S):
        sk = S.sk
        D = S.dur
        an = sets.set_farm(sk, 'thaw', pre=True, x0=0, width=2600, layer=0)
        crack = an['dyn']['crack']
        t_q = S.t(w(26, 'earthquake')) - 0.4
        S.dyn = lambda u: crack(u, k=ss(min(1.0, max(0.0, (u - 0.3) / 2.2))))
        base = drift(0.86, (1300, 600), 0.92, (1260, 640), D)
        def cam(u):
            c = ch2_shake(base, 0.2, dur=2.4, amp=8)(u)
            return ch2_shake(lambda _: c, t_q, dur=1.4, amp=6)(u)
        S.cam = cam
        S.night = 0.12
    out.append(Shot(w(26, 'and his shuddering') - 0.25, d_quake, name='052b the earthquake', seed=222))

    # 053 There he lies, Snorri says, until Ragnarok: the cave wide and dark, the two small in it, the bowl raised
    # again; a very slow pull back.
    def d_until(S):
        sk = S.sk
        D = S.dur
        g = cave_scene(S, 'wide')
        Sg = ch2_items(g['Sg'], g['sgx'], g['floor'], g['ls'], 1, 50)
        S.dyn = lambda u: at_time(Sg, 1e9) + drip_cycle(g, u, period=2.6)[0]
        cap = ch2_caption_items("'until Ragnarok'", S.t(w(27, 'until Ragnarok')) + 0.2, size=44, lift=1.0,
                                sub='Snorri, Gylfaginning 50')
        cam = drift(1.25, (g['face'][0] + 60, g['face'][1] - 80), 0.98, (960, 540), D)
        S.cam = cam
        S.dyn = lambda u: at_time(Sg, 1e9) + drip_cycle(g, u, period=2.6)[0] + ch2_to_world(at_time(cap, u), cam(u))
        S.night = 0.74
    out.append(Shot(ps(27) - 0.25, d_until, name='053 there he lies until Ragnarok', seed=223))

    # 054 every account of the end is a prophecy, told in the future tense: the desk, the written leaf; beside it
    # three small verb tags are lettered, each with a pointer to the page.
    def d_future(S):
        sk = S.sk
        D = S.dur
        an = sets.set_desk(sk, 'leaf', pre=True, layer=0)
        t_f = S.t(w(27, 'told in the future'))
        tags = ['will come', 'will break', 'will fall']
        ys = [390, 540, 690]
        for i, (txt, y) in enumerate(zip(tags, ys)):
            t = max(0.4, t_f - 1.6) + 0.55 * i
            sk.on(60).at(t)
            sk.add(seg((1250, y - 4), (1330, y - 10)), w=1.4, a=0.8, dur=0.25, wob=0.3)
            sk.at(t + 0.2)
            cards._text(sk, txt, 1350, y - 10, size=50, font='hand', anchor='lm', dur=0.14)
        cap = ch2_caption_items('every account of the end: the future tense', t_f + 0.3)
        S.cam = drift(1.12, (900, 560), 1.0, (1060, 560), D)
        S.dyn = lambda u: ch2_to_world(at_time(cap, u), S.cam(u))     # held on the screen, title-safe
        S.night = 0.0
    out.append(Shot(w(27, 'since every account') - 0.25, d_future, name='054 told in the future tense', seed=224))


# =================================================================== the three doubtful witnesses (p28)
def _p28(TM, out):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    # 055 And look at who does the telling: a dead woman forced to speak, a giant who wagers his head and loses:
    # two stone panels inked as each is named; the camera drifts on to the empty place where a third would go.
    def d_witnesses(S):
        sk = S.sk
        D = S.dur
        t_w = S.t(w(28, 'a dead woman'))
        t_g = S.t(w(28, 'a giant who'))
        sk.on(10)
        stone.narrator_panel(sk, 0, 560, 500, s=0.78, t0=min(-0.8, t_w - 1.3), dur=2.6)
        sk.on(12)
        stone.narrator_panel(sk, 1, 1200, 500, s=0.78, t0=t_g - 1.0, dur=2.6)
        ch2_label(sk, 'VOLUSPA', 560, 900, t_w + 1.0, size=38, layer=40)
        ch2_label(sk, 'VAFTHRUDNISMAL', 1200, 900, t_g + 1.2, size=38, layer=40)
        S.cam = lambda u: env(u, [(0, (1.08, 620, 530)), (t_w + 0.5, (1.05, 700, 530)), (t_g + 0.6, (1.0, 960, 540)),
                                  (D, (0.98, 1200, 540))])
        S.night = 0.0
    out.append(Shot(ps(28) - 0.25, d_witnesses, name='055 the witnesses: a dead woman, a giant', seed=225))

    # 056 and, in Snorri, three figures on three thrones in a hall that turns out to be an illusion: the hall of the
    # three thrones with the traveller before them; walls, thrones and figures thin to dotted line and are gone,
    # leaving the traveller on a bare plain.
    def d_thrones(S):
        sk = S.sk
        D = S.dur
        t_v = S.t(w(28, 'turns out to'))
        d_v = 1.8
        an = sets.set_hall(sk, 'thrones', t0=-1.0, dur=1.8, layer=0, vanish=(t_v, d_v))
        hall = an['dyn']['hall']
        figs_ = []
        for (x, y), who, pose in zip(an['thrones'], ('high', 'just_as_high', 'third'), ('speak', 'seated', 'seated')):
            Fe = ch2_noseat(cast.enthroned(who, pose))
            figs_ += ch2_items(Fe, x, y + 87.36 * 0.92, 0.92, -1, 20, t0=1.0, dur=1.1)
        tx, ty = an['traveller']
        Tr = ch2_items(cast.crowd('wanderer', 'stand', variant=2), tx, ty, 1.0, 1, 40, t0=1.4, dur=1.0)
        cap = ch2_caption_items("Gylfaginning: 'the tricking of Gylfi'", 0.9)
        cam = drift(1.08, (900, 560), 0.98, (900, 560), D)
        def dyn(u):
            its = hall(u)
            its += sets.vanish_items(figs_, u, t_v + 0.2, d_v) if u >= t_v else at_time(figs_, u)
            return its + at_time(Tr, u) + ch2_to_world(at_time(cap, u), cam(u))
        S.dyn = dyn
        S.cam = cam
        S.night = 0.0
    out.append(Shot(w(28, 'and, in Snorri') - 0.25, d_thrones, name='056 the hall of the three thrones vanishes',
                    seed=226))


# =================================================================== the shot list
def shots(TM):
    out = [cards.chapter_shot(TM.card_start(17), None, 'II', 'Let Hel Hold What She Has')]
    _p17_p18(TM, out)
    _p19_p21(TM, out)
    _p22_p24(TM, out)
    _p25_p27(TM, out)
    _p28(TM, out)
    return out

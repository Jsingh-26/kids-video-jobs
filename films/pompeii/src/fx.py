"""Lost Worlds, film 1 (Pompeii): the effects (plan 5a 'Motion', 5b new rigs). Every effect is a function of shot
time u that returns DYNAMIC items (ink2's per-frame tuples, added in S.dyn(u)), unless it says it draws into a sketch.
Positions are world pixels; L is the layer (default FX = 40: in front of sets and figures; pass a lower layer to put an
effect behind figures).

THE COLUMN
  column_items(u, base, h=820, k=1.0, wind=1, spread=1.0, dark=0.5, glow=0.8, collapse=0.0, night=0.0, lightning=0.0,
               seed=1, L=FX, scale=1.0, sag=0.0)
      the eruption column from its vent `base`: k 0..1 grows the trunk (0..0.72) then spreads the crown ('pine')
      downwind (wind=+1 right, -1 left); lobes drift upward with u; dark 0..1 blotches; glow: ember-orange at the
      base (the accent); sag 0..1 the tower's edge losing its line (165); collapse 0..1 one flank peels away and a heavy
      grey wash slides down the outside of the trunk (166); lightning 0..1 pale flashes in it at night (138).
  column_grow(u, t0, t1) -> k   an eased growth key for column_items
  section_jet(u, path, k=1.0, dark=0.0, thin=0.0, L=FX)   the grey jet driven up the pipe on set_section (068, 141, 164)
FALLING THINGS
  pumice_items(u, box, rate=1.0, weight='white'|'grey'|'mixed', size=1.0, ground=None, wind=0.0, seed=2, L=FX)
      falling pumice: open pale stones with short motion streaks (white), darker solid stones (grey/lithics);
      ground(x) -> y makes them bounce and vanish there
  ash_items(u, box, dens=1.0, drift=0.3, pale=False, seed=3, L=FX)   fine ash stipple drifting down (pale=True: in
      the dark, PALE ink)
  stone_curtain(u, box, seed=4, L=FX)       the curtain of falling stones in front of the column (163)
THE SURGE
  surge_items(u, path, k, h=260, rolls=True, seed=5, L=FX, dark=0.6, occ=0.85)   the pyroclastic surge: a ground-hugging
      rolling front advancing along `path` (a ground polyline) to fraction k; a heavy grey-umber body behind it, curling
      rolls at the head (NOT lava: no fire colour). h is the head's height in px.
  surge_blind(u, box, k, L=FX)   grey closing an opening from the top, like a blind coming down (178)
DARK AND LIGHT
  darkness_items(u, k=1.0, seed=6, L=FX)    the Darkness: pale ash stipple drifting in a near-black frame (set the
      shot's night to 0.93)
  lamp_items(u, x, y, r=120, k=1.0, flame=True, seed=0, L=FX)   a lit lamp's flicker: soft light and a small ochre
      flame (never the accent)
  torch_items(u, x, y, s=1.0, seed=0, L=FX)   a torch flame (ochre wash, ink outline) with its light
  slope_fire_items(u, pts, k=1.0, seed=7, L=FX)   broad ember-orange patches flaring on the dark slope (130): the
      ACCENT at full strength; pts = [(x, y, r)] patch centres
  cracks_items(u, box, k=1.0, seed=8, L=FX)   twisting ember cracks opening and shutting in the black bank (228)
  beach_fire_items(u, x0, x1, y, k=1.0, seed=9, L=FX)   the low line of ember along the beach with a yellow-grey haze (209)
  lightning_items(u, box, k=1.0, seed=10, L=FX)   pale lightning strokes (night)
SEA AND SHIPS (draw into a sketch unless noted)
  warship(sk, x, y, s=1.0, f=1, oars=0.0, sail=False, view='side')   a quadrireme of the Misenum fleet: ram, two banks of
      oars from an outrigger, mast and yard, curved stern post, steering oars. Returns anchors deck_fore, deck_aft,
      helm, mast_top, bow. view='side' only (deck/bow/stern views are the sets in sets.set_sea)
  oars_items(u, an, rate=0.6, L=FX)   the oars of a warship(..., oars=None) swinging out together (107)
  ship_glyph(sk, x, y, s=1.0, f=1, kind='galley'|'merchant', sail=True, a=0.95)   a small ship silhouette (map
      marks, horizons, the pinned ships at Stabiae)
  sea_back_items(u, k, x0, x1, y_water, y_far, seed=11, L=FX)   the waterline retreating down the beach in steps (226)
MOTION
  shake(cam, u, t0, dur, amp=10.0, seed=12) -> cam   the frame itself shakes (036, 056, 077)
  lean_items(an_columns, u, amp=0.016) -> list of angles  (use cast / set columns lean by angle; 157)
  swing_items(u, pivot, length, amp=0.25, period=1.6, s=1.0, lit=True, L=FX)   a hanging lamp swinging (050, 157)
  rings_items(u, centre, rx, ry, k=1.0, L=FX)   the wine in a cup shivering into rings (050)
  carts_items(u, x, y, s=1.0, amp=120, period=3.0, L=FX)   a cart rolling one way, stopping, rolling back (225)
"""
import math
import numpy as np
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, GLOW, HIC
from pal import (ASH, PUMICE_W, PUMICE_G, SURGE, DARK, UMBERW, OCHRE, EMBERW, LINEN, HULL, WOOD, SEA, STONE, SMOKE,
                 DAWNW)

FX = 40


def _ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def column_grow(u, t0, t1):
    return _ss((u - t0) / max(1e-6, t1 - t0))


# =================================================================== the column
def _union_outline(circles, n=14):
    """outline polygons of a union of circles (x, y, r): shapely when present, else a convex-ish envelope"""
    try:
        from shapely.geometry import Point
        from shapely.ops import unary_union
        U = unary_union([Point(x, y).buffer(r, n) for (x, y, r) in circles if r > 0.5])
        polys = list(U.geoms) if hasattr(U, 'geoms') else [U]
        return [np.asarray(p.exterior.coords, float) for p in polys if p.area > 50]
    except Exception:
        P = np.vstack([ellpoly(x, y, r, r, n) for (x, y, r) in circles])
        c = P.mean(0)
        a = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0])
        bins = np.linspace(-math.pi, math.pi, 90)
        out = []
        for i in range(len(bins) - 1):
            m = (a >= bins[i]) & (a < bins[i + 1])
            if m.any():
                d = np.hypot(*(P[m] - c).T)
                out.append(P[m][np.argmax(d)])
        return [np.array(out)]


def _column_circles(u, base, h, k, wind, spread, seed, scale, sag, collapse):
    rng = np.random.default_rng(seed)
    bx, by = base
    out = []
    trunk_k = min(1.0, k / 0.72)
    top = by - h * 0.78 * trunk_k
    w0 = 26 * scale
    n = 46
    for i in range(n):
        f = i / (n - 1)
        if f > trunk_k:
            break
        y = by - h * 0.78 * f
        lean = wind * (f ** 2.2) * 60 * scale
        w = w0 + 120 * scale * f ** 1.1
        ph = rng.uniform(0, 6.28)
        drift = (u * 0.22 + rng.uniform(0, 1)) % 1.0
        for side in (-1, 1):
            r = w * (0.55 + 0.25 * math.sin(u * 0.9 + ph + side)) * (1 + 0.15 * sag * f)
            x = bx + lean + side * w * (0.55 + 0.3 * sag * f) + rng.normal(0, 4 * scale)
            out.append((x, y - drift * 20 * scale, r))
        out.append((bx + lean, y, w * 0.9))
    if k > 0.72:      # the crown: a flat umbrella pushed downwind
        c = _ss((k - 0.72) / 0.28)
        cx = bx + wind * 60 * scale
        cy = top - 30 * scale
        ext_r = (300 + 900 * c * spread) * scale
        ext_l = (180 + 260 * c * spread) * scale
        th = (70 + 70 * c) * scale
        m = 34
        for i in range(m):
            f = i / (m - 1)
            dx = -ext_l + (ext_l + ext_r) * f
            x = cx + wind * dx
            thick = th * (1 - 0.55 * abs(f - 0.25) ** 1.4)
            sagd = (dx / max(1, ext_r)) ** 2 * 60 * scale * (0.4 + sag)
            ph = rng.uniform(0, 6.28)
            r = thick * (0.7 + 0.25 * math.sin(u * 0.7 + ph))
            out.append((x + 10 * math.sin(u * 0.3 + ph) * scale, cy + sagd - rng.uniform(0, th * 0.6), r))
            out.append((x, cy + sagd + th * 0.35, r * 0.75))
    if collapse > 0:    # one flank peels away and slides down the outside of the trunk
        c = _ss(collapse)
        side = -wind
        for i in range(16):
            f = i / 15
            y = top + (by - top) * (0.1 + 0.85 * f * c)
            x = bx + side * (70 + 160 * f) * scale * (0.6 + c)
            r = (70 + 60 * (1 - f)) * scale * (0.5 + 0.7 * c)
            out.append((x, y, r))
    return out, top


def column_items(u, base, h=820, k=1.0, wind=1, spread=1.0, dark=0.5, glow=0.8, collapse=0.0, night=0.0, lightning=0.0,
                 seed=1, L=FX, scale=1.0, sag=0.0, ink=1.0):
    if k <= 0.005:
        return []
    circles, top = _column_circles(u, base, h, k, wind, spread, seed, scale, sag, collapse)
    outs = _union_outline(circles)
    items = []
    rng = np.random.default_rng(seed + 100)
    for P in outs:
        items.append(('f', P, 0.92, L))
        items.append(('w', P, ASH, 0.55 + 0.15 * night, L))
        items.append(('s', P, 2.2 * scale ** 0.5, 0.85 * ink, L + 0.2))
    # internal drift: curls on some lobes, blotches (pale and dark)
    for j, (x, y, r) in enumerate(circles[::3]):
        ph = (u * 0.15 + j * 0.37) % 1.0
        if rng.random() < 0.5:
            a0 = rng.uniform(180, 260)
            items.append(('s', arc(x, y - ph * 10, r * 0.55, r * 0.45, a0, a0 + 120, 10), 1.2 * scale ** 0.5, 0.45 * ink,
                          L + 0.2))
        if rng.random() < dark * 0.6:
            items.append(('w', ellpoly(x + r * 0.2, y + r * 0.1, r * 0.7, r * 0.55, 14), DARK, 0.22 * dark, L + 0.1))
        elif rng.random() < 0.3:
            items.append(('w', ellpoly(x - r * 0.2, y - r * 0.2, r * 0.5, r * 0.4, 14), HIC, 0.25, L + 0.1))
    # ember at the base (the accent)
    if glow > 0:
        bx, by = base
        g = glow * (0.85 + 0.15 * math.sin(u * 5.3))
        gw = 40 * scale
        P = np.array([(bx - gw * 1.6, by + 4), (bx - gw * 0.8, by - 40 * scale), (bx, by - 70 * scale * g),
                      (bx + gw * 0.8, by - 40 * scale), (bx + gw * 1.6, by + 4)])
        items.append(('q', smooth(*P), 0.55 * g, L + 0.3))
        for jj, (kr, ka) in enumerate(((1.0, 0.14), (0.72, 0.18), (0.48, 0.24))):
            items.append(('w', ellpoly(bx, by - 26 * scale, gw * 2.0 * kr, 44 * scale * kr, 18), (217, 120, 64 + jj), ka * g,
                          L + 0.1))
        for j in range(3):
            a = -math.pi / 2 + (j - 1) * 0.5 + 0.15 * math.sin(u * 3 + j)
            items.append(('r', seg((bx + (j - 1) * 10 * scale, by), (bx + math.cos(a) * 60 * scale * g, by + math.sin(a) * 60 * scale * g), 6),
                          2.0 * scale ** 0.5, 0.8 * g, L + 0.3))
        if night > 0.2:
            items.append(('w', ellpoly(bx, by - 40 * scale, 150 * scale, 110 * scale, 20), GLOW, 0.7 * g, L + 0.4))
    if lightning > 0 and night > 0.2:
        x0 = min(c[0] for c in circles); x1 = max(c[0] for c in circles)
        items += lightning_items(u, (x0, top, x1, base[1] - 60), k=lightning, seed=seed + 7, L=L + 0.5)
    return items


def section_jet(u, path, k=1.0, dark=0.0, thin=0.0, L=FX):
    """the grey jet driven up the pipe of set_section: wash along the path to fraction k, small upward arrows that
    thin out when thin -> 1"""
    P = np.asarray(path, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Ltot = d[-1] * k
    ts = np.linspace(0, Ltot, 40)
    C = np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1)
    w = np.linspace(14, 60, 40) * (1 - 0.6 * thin)
    left = C + np.stack([-w, 0 * w], 1)
    right = C + np.stack([w, 0 * w], 1)
    body = np.vstack([left, right[::-1]])
    col = DARK if dark > 0.5 else ASH
    items = [('w', body, col, 0.6, L), ('s', left, 1.4, 0.6, L), ('s', right, 1.4, 0.6, L)]
    n_ar = int(6 * (1 - 0.7 * thin)) + 1
    for j in range(n_ar):
        f = ((u * 0.6 + j / n_ar) % 1.0) * k
        y_i = int(f * 39)
        x, y = C[y_i]
        L_ = 34 * (1 - 0.5 * thin)
        items.append(('s', seg((x, y + L_), (x, y)), 2.4 * (1 - 0.5 * thin), 0.9, L + 0.1))
        items.append(('s', poly((x - 10, y + 12), (x, y), (x + 10, y + 12)), 2.4 * (1 - 0.5 * thin), 0.9, L + 0.1))
    return items


# =================================================================== falling things
def pumice_items(u, box, rate=1.0, weight='white', size=1.0, ground=None, wind=0.0, seed=2, L=FX, speed=520.0):
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    n = int(70 * rate * (x1 - x0) / 1920)
    items = []
    for i in range(n):
        x = rng.uniform(x0, x1)
        sp = speed * rng.uniform(0.75, 1.25)
        ph = rng.uniform(0, 1)
        span = (y1 - y0) + 80
        y = y0 - 40 + ((u * sp / span + ph) % 1.0) * span
        x = x + wind * (y - y0) * 0.2
        gy = ground(x) if ground else y1 + 100
        heavy = weight == 'grey' or (weight == 'mixed' and rng.random() < 0.25)
        r = rng.uniform(4.0, 8.5) * size * (1.2 if heavy else 1.0)
        if y > gy:
            # a small bounce, then gone
            over = y - gy
            if over < 40:
                bx = x + 12 * (over / 40)
                by = gy - 18 * math.sin(math.pi * over / 40)
                items.append(('s', ell(bx, by, r, r * 0.85, 0, 8), 1.0, 0.7, L))
            continue
        streak = seg((x - wind * 6, y - r - 16 * size), (x, y - r))
        items.append(('s', streak, 0.9, 0.35, L))
        if heavy:
            items.append(('k', ellpoly(x, y, r, r * 0.85, 8), 0.75, L))
        else:
            P = ellpoly(x, y, r, r * 0.85, 8)
            items.append(('f', P, 0.9, L))
            items.append(('w', P, PUMICE_W, 0.9, L))
            items.append(('s', np.vstack([P, P[:1]]), 1.0, 0.75, L))
    return items


def ash_items(u, box, dens=1.0, drift=0.3, pale=False, seed=3, L=FX, speed=60.0):
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    n = int(260 * dens * (x1 - x0) * (y1 - y0) / (1920 * 1080))
    items = []
    span = y1 - y0 + 20
    for i in range(n):
        ph = rng.uniform(0, 1)
        sp = speed * rng.uniform(0.6, 1.4)
        y = y0 + ((u * sp / span + ph) % 1.0) * span
        x = x0 + (rng.uniform(0, 1) * (x1 - x0) + drift * 40 * math.sin(u * 0.7 + i) + drift * u * 10) % (x1 - x0)
        r = rng.uniform(0.9, 2.0)
        if pale:
            items.append(('p', seg((x, y), (x + 0.8, y + 1.6), 2), 1.6, rng.uniform(0.35, 0.8), L))
        else:
            items.append(('k', ellpoly(x, y, r, r, 5), rng.uniform(0.25, 0.55), L))
    return items


def stone_curtain(u, box, seed=4, L=FX):
    """a dense curtain of falling stone strokes (the column hard to see through them)"""
    return pumice_items(u, box, rate=3.2, weight='mixed', size=1.3, seed=seed, L=L, speed=700) + \
        ash_items(u, box, dens=2.5, seed=seed + 1, L=L)


# =================================================================== the surge
def surge_items(u, path, k, h=260, rolls=True, seed=5, L=FX, dark=0.6, occ=0.85, body_h=0.75, persp=0.0, spread=0.0):
    """the rolling front along a ground path to fraction k. persp > 0: the front grows as it comes down the frame
    (toward the camera): h is multiplied by 1 + persp * (y - y_start) / 1000"""
    if k <= 0.001:
        return []
    P = np.asarray(path, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Lf = d[-1] * min(1.0, k)
    n = 48
    ts = np.linspace(0, Lf, n)
    G = np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1)
    rng = np.random.default_rng(seed)
    circles = []
    for i, (x, y) in enumerate(G):
        f = i / (n - 1)
        hh = h * (body_h + (1 - body_h) * f ** 3) * (0.85 + 0.15 * math.sin(i * 1.7 + u * 2)) * (1 + persp * (y - G[0][1]) / 1000)
        r = hh * 0.55
        circles.append((x, y - r * 0.8, r))
        circles.append((x + rng.normal(0, 6), y - hh * 0.95, r * 0.6))
        if spread > 0:      # a fan widening as it comes down toward the camera (a slope, a gully)
            for sg in (-1, 1):
                for j in (1, 2):
                    circles.append((x + sg * j * spread * hh * 0.55 * (0.4 + f), y - r * 0.6, r * (1 - 0.2 * j)))
    # the head: rolling curls
    hx, hy = G[-1]
    h = h * (1 + persp * (hy - G[0][1]) / 1000)
    dirv = G[-1] - G[-2] if len(G) > 1 else np.array([1.0, 0])
    dirv = dirv / (np.hypot(*dirv) + 1e-9)
    for j in range(5):
        a = u * 3 + j * 1.3
        rr = h * (0.35 + 0.1 * j / 4)
        cx = hx - dirv[0] * h * 0.25 * j + dirv[0] * h * 0.25
        cy = hy - rr * (0.9 + 0.3 * j)
        circles.append((cx, cy, rr))
    outs = _union_outline(circles)
    items = []
    for Q in outs:
        items.append(('f', Q, occ, L))
        items.append(('w', Q, SURGE, 0.8, L))
        items.append(('s', Q, 2.2, 0.85, L + 0.2))
    # dark near the ground, curls at the head
    for i in range(0, n, 3):
        x, y = G[i]
        items.append(('w', ellpoly(x, y - h * 0.12, h * 0.5, h * 0.16, 14), DARK, 0.3 * dark, L + 0.1))
    if rolls:
        for j in range(5):
            a = u * 4 + j * 1.3
            rr = h * (0.22 + 0.04 * j)
            cx = hx - dirv[0] * h * 0.2 * j
            cy = hy - h * (0.35 + 0.18 * j)
            items.append(('s', arc(cx, cy, rr, rr * 0.8, math.degrees(a), math.degrees(a) + 220, 16), 1.6, 0.7, L + 0.2))
        for i in range(0, n - 4, 5):
            x, y = G[i]
            items.append(('s', arc(x, y - h * 0.4, h * 0.25, h * 0.15, 180 + 30 * math.sin(u + i), 320, 10), 1.2, 0.45, L + 0.2))
    return items


def surge_blind(u, box, k, L=FX):
    x0, y0, x1, y1 = box
    yb = y0 + (y1 - y0) * _ss(k)
    P = np.array([(x0, y0), (x1, y0), (x1, yb), (x0, yb)])
    edge = np.stack([np.linspace(x0, x1, 12), yb + 6 * np.sin(np.linspace(0, 6, 12) + u * 3)], 1)
    body = np.vstack([P[:2], edge[::-1]])
    return [('f', body, 0.95, L), ('w', body, (160, 150, 138), 0.9, L), ('w', body, HIC, 0.25, L + 0.01),
            ('s', edge, 2.0, 0.9, L + 0.02)]


# =================================================================== dark and light
def darkness_items(u, k=1.0, seed=6, L=FX, box=(0, 0, 1920, 1080)):
    return ash_items(u, box, dens=1.6 * k, drift=0.5, pale=True, seed=seed, L=L, speed=40)


def lamp_items(u, x, y, r=120, k=1.0, flame=True, seed=0, L=FX):
    f = k * (0.88 + 0.08 * math.sin(u * 7.3 + seed) + 0.04 * math.sin(u * 17.1 + 2 * seed))
    items = []
    for j, (rr, aa) in enumerate(((r, 0.65), (r * 0.6, 0.75), (r * 0.3, 0.9))):
        items.append(('w', ellpoly(x, y, rr * f, rr * 0.9 * f, 24), GLOW, aa * f, L + j * 0.01))
    if flame:
        fl = smooth((x - 5, y + 6), (x - 6, y - 4), (x + 1 * math.sin(u * 9), y - 16 * f), (x + 6, y - 4), (x + 5, y + 6))
        items.append(('w', fl, OCHRE, 0.95, L + 0.05))
        items.append(('s', fl, 1.0, 0.7, L + 0.06))
    return items


def torch_items(u, x, y, s=1.0, seed=0, L=FX):
    items = []
    for j in range(3):
        ph = u * (6 + j) + seed + j
        hh = (38 + 8 * math.sin(ph)) * s
        P = smooth((x - 10 * s, y), (x - 12 * s + 3 * math.sin(ph), y - hh * 0.5), (x + 4 * math.sin(ph * 1.3) * s, y - hh),
                   (x + 12 * s, y - hh * 0.45), (x + 10 * s, y))
        items.append(('w', P, OCHRE, 0.75, L + 0.05))
        if j == 0:
            items.append(('s', P, 1.2, 0.8, L + 0.06))
    items += lamp_items(u, x, y - 20 * s, r=150 * s, flame=False, seed=seed, L=L)
    return items


def slope_fire_items(u, pts, k=1.0, seed=7, L=FX):
    """broad ember-orange patches on the night slope: the ACCENT at full strength (130)"""
    rng = np.random.default_rng(seed)
    items = []
    for j, (x, y, r) in enumerate(pts):
        g = k * (0.75 + 0.25 * math.sin(u * (2 + rng.uniform(0, 2)) + j))
        P = []
        for i in range(12):
            a = 2 * math.pi * i / 12
            rr = r * g * (0.8 + 0.3 * math.sin(a * 3 + u + j))
            P.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.45))
        P = smooth(*(P + P[:2]))
        items.append(('q', P, 0.75 * g, L))
        items.append(('w', ellpoly(x, y, r * 1.6 * g, r * 0.8 * g, 18), GLOW, 0.6 * g, L + 0.1))
        for t in range(3):
            a0 = rng.uniform(0, 2 * math.pi)
            items.append(('r', seg((x + math.cos(a0) * r * 0.5, y), (x + math.cos(a0) * r * 0.7, y - r * 0.5 * g)), 1.6, 0.8 * g, L + 0.2))
    return items


def cracks_items(u, box, k=1.0, seed=8, L=FX):
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    items = []
    for j in range(7):
        ph = (u * 0.5 + j / 7) % 1.0
        g = k * math.sin(math.pi * ph) ** 2
        if g < 0.05:
            continue
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        P = [(x, y)]
        for i in range(7):
            P.append((P[-1][0] + rng.uniform(20, 50), P[-1][1] + rng.uniform(-30, 30)))
        P = smooth(*P)
        items.append(('r', P, 2.0 + 3 * g, 0.9 * g, L))
        items.append(('w', np.vstack([P + (0, -14), (P + (0, 14))[::-1]]), GLOW, 0.4 * g, L + 0.1))
    return items


def beach_fire_items(u, x0, x1, y, k=1.0, seed=9, L=FX):
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, 40)
    top = y - (10 + 12 * np.abs(np.sin(xs / 37 + u * 3))) * k
    P = np.vstack([np.stack([xs, top], 1), np.stack([xs, np.full_like(xs, y + 4)], 1)[::-1]])
    haze = np.vstack([np.stack([xs, y - 140 * k + 20 * np.sin(xs / 120 + u)], 1), np.stack([xs, np.full_like(xs, y)], 1)[::-1]])
    return [('w', haze, (200, 186, 140), 0.45 * k, L), ('q', P, 0.8 * k, L + 0.1),
            ('r', np.stack([xs, top], 1), 1.6, 0.9 * k, L + 0.2)]


def lightning_items(u, box, k=1.0, seed=10, L=FX):
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed + int(u * 2.5))
    if rng.random() > 0.45 * k + 0.2:
        return []
    x = rng.uniform(x0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.2)
    y = rng.uniform(y0, (y0 + y1) / 2)
    P = [(x, y)]
    for i in range(7):
        P.append((P[-1][0] + rng.uniform(-30, 30), P[-1][1] + rng.uniform(30, 60)))
    P = np.array(P)
    out = [('p', P, 3.0, 0.95 * k, L)]
    j = rng.integers(2, 5)
    out.append(('p', np.vstack([P[j], P[j] + (rng.uniform(20, 50), rng.uniform(20, 50))]), 1.8, 0.8 * k, L))
    out.append(('w', ellpoly(x, y + 120, 160, 200, 16), GLOW, 0.4 * k, L))
    return out


# =================================================================== sea and ships
def _hull(x, y, s, f):
    """the warship's hull outline (side view, bow toward +x*f): a long low hull, a ram at the waterline, a curved
    stern post"""
    pts = [(-330, -60), (-300, -20), (-250, 0), (250, 0), (300, -6), (372, -6), (380, 8), (300, 14), (290, -2)]
    keel = smooth((-340, -70), (-320, -18), (-260, 6), (0, 12), (260, 6), (300, 0))
    top = smooth((-330, -64), (-200, -52), (0, -50), (240, -54), (300, -66))
    ram = np.array([(300, -4), (380, 0), (384, 8), (380, 16), (296, 14)])
    stern = smooth((-330, -64), (-360, -110), (-350, -170), (-322, -200), (-300, -190))
    T = lambda P: np.column_stack([x + f * np.asarray(P)[:, 0] * s, y + np.asarray(P)[:, 1] * s])
    return T(keel), T(top), T(ram), T(stern)


def warship(sk, x, y, s=1.0, f=1, oars=0.0, sail=False, a=0.95, layer=None):
    """a quadrireme (side view): y = the waterline under midships. oars=None leaves the oars to oars_items()."""
    L0 = sk.layer if layer is None else layer
    sk.on(L0)
    keel, top, ram, stern = _hull(x, y, s, f)
    body = np.vstack([top, keel[::-1]])
    sk.occ(body)
    sk.add(top, w=3.0 * s ** 0.5, a=a, wob=0.4)
    sk.add(keel, w=2.6 * s ** 0.5, a=a, wob=0.4)
    sk.add(np.vstack([top[:1], keel[:1]]), w=2.4, a=a)
    sk.occ(ram)
    sk.add(np.vstack([ram, ram[:1]]), w=2.2, a=a)
    sk.wash(ram, (150, 120, 80), 0.6)
    sk.add(stern, w=3.0 * s ** 0.5, a=a, wob=0.3)
    sk.wash(body, HULL, 0.55)
    # the oar box (outrigger) with oar ports in two banks, the deck rail, a shield-less rail
    box = np.array([(x + f * -220 * s, y - 50 * s), (x + f * 230 * s, y - 50 * s), (x + f * 230 * s, y - 26 * s),
                    (x + f * -220 * s, y - 26 * s)])
    sk.occ(box)
    sk.add(np.vstack([box, box[:1]]), w=1.8, a=a)
    sk.wash(box, WOOD, 0.5)
    ports = []
    for row, yy in enumerate((-44, -32)):
        for i in range(14):
            px = x + f * (-200 + i * 31 + row * 15) * s
            sk.inkfill(ellpoly(px, y + yy * s, 3.2 * s, 2.4 * s, 6), a=0.85, dur=0.05)
            ports.append((px, y + yy * s))
    rail = smooth((x + f * -310 * s, y - 70 * s), (x, y - 66 * s), (x + f * 280 * s, y - 72 * s))
    sk.add(rail, w=1.6, a=a)
    for i in range(10):
        px = x + f * (-280 + i * 60) * s
        sk.add(seg((px, y - 52 * s), (px, y - 68 * s)), w=1.0, a=a * 0.8, dur=0.03)
    # the eye on the bow
    sk.add(ell(x + f * 262 * s, y - 32 * s, 9 * s, 5 * s, 0, 6), w=1.4, a=a, dur=0.05)
    # mast, yard, furled or set sail
    mx = x + f * 20 * s
    sk.add(seg((mx, y - 52 * s), (mx, y - 330 * s)), w=3.0 * s ** 0.5, a=a)
    yard = seg((mx - 170 * s, y - 300 * s), (mx + 170 * s, y - 310 * s))
    sk.add(yard, w=2.4 * s ** 0.5, a=a)
    if sail:
        S_ = np.array([(mx - 170 * s, y - 300 * s), (mx + 170 * s, y - 310 * s), (mx + 160 * s, y - 120 * s),
                       (mx - 160 * s, y - 112 * s)])
        sk.occ(S_)
        sk.add(np.vstack([S_, S_[:1]]), w=1.8, a=a)
        sk.wash(S_, LINEN, 0.5)
    else:
        sk.add(smooth((mx - 166 * s, y - 296 * s), (mx, y - 286 * s), (mx + 166 * s, y - 306 * s)), w=2.0, a=a)
    for sg in (-1, 1):
        sk.add(seg((mx, y - 326 * s), (x + f * sg * 300 * s, y - 68 * s)), w=1.0, a=a * 0.7, dur=0.05)
    # the steering oars at the stern
    so = seg((x + f * -290 * s, y - 70 * s), (x + f * -350 * s, y + 40 * s))
    sk.add(so, w=3.2 * s ** 0.5, a=a)
    sk.inkfill(ellpoly(x + f * -350 * s, y + 40 * s, 10 * s, 22 * s, 10), a=0.8)
    an = dict(deck_fore=(x + f * 200 * s, y - 66 * s), deck_aft=(x + f * -250 * s, y - 66 * s),
              helm=(x + f * -300 * s, y - 70 * s), mast_top=(mx, y - 330 * s), bow=(x + f * 380 * s, y), ports=ports, f=f,
              s=s, waterline=y)
    if oars is not None:
        sk.items += oars_items(0.0, an, phase=oars, L=L0)
    return an


def oars_items(u, an, rate=0.6, phase=None, L=FX):
    f, s, yw = an['f'], an['s'], an['waterline']
    ph = (u * rate) % 1.0 if phase is None else phase
    sw = math.sin(2 * math.pi * ph)
    lift = max(0.0, math.cos(2 * math.pi * ph))
    items = []
    for (px, py) in an['ports']:
        tip = (px + f * sw * 40 * s, yw + 60 * s - lift * 50 * s)
        items.append(('s', np.array([(px, py), tip]), 1.4 * s ** 0.5, 0.85, L))
        if lift < 0.2:
            items.append(('s', arc(tip[0], yw + 4, 8 * s, 3 * s, 180, 360, 6), 1.0, 0.5, L))
    return items


def ship_glyph(sk, x, y, s=1.0, f=1, kind='galley', sail=True, a=0.95, wash=True):
    """a small ship silhouette (y = waterline)"""
    if kind == 'galley':
        hull = smooth((-60, -12), (-48, 4), (40, 4), (64, -2), (70, -6))
        stern = smooth((-60, -12), (-72, -28), (-64, -38))
    else:
        hull = smooth((-50, -16), (-40, 4), (40, 4), (52, -16))
        stern = smooth((-50, -16), (-58, -30), (-50, -36))
    T = lambda P: np.column_stack([x + f * np.asarray(P)[:, 0] * s, y + np.asarray(P)[:, 1] * s])
    H_ = T(hull)
    body = np.vstack([H_, T([(70 if kind == 'galley' else 52, -12), (-60 if kind == 'galley' else -50, -12)])])
    sk.occ(body)
    sk.add(H_, w=2.0 * s ** 0.5, a=a, wob=0.2)
    sk.add(T(stern), w=1.8 * s ** 0.5, a=a, wob=0.2)
    sk.add(T([(-60, -12), (64, -12)]), w=1.4, a=a, wob=0.1)
    if wash:
        sk.wash(body, HULL, 0.6)
    sk.add(T([(4, -12), (4, -70)]), w=1.6, a=a, wob=0.1)
    if sail:
        Sl = T([(-26, -66), (34, -66), (30, -24), (-22, -22)])
        sk.occ(Sl)
        sk.add(np.vstack([Sl, Sl[:1]]), w=1.4, a=a, wob=0.1)
        if wash:
            sk.wash(Sl, LINEN, 0.55)
    elif kind == 'galley':
        for i in range(6):
            sk.add(T([(-36 + i * 14, -4), (-42 + i * 14, 12)]), w=1.0, a=a, dur=0.03)


def sea_back_items(u, k, x0, x1, y_water, y_far, seed=11, L=FX):
    """the waterline drawn back down the beach in three steps (k 0..1); wet sand behind it"""
    steps = min(3, int(k * 3 + 1e-6))
    f = steps / 3 + (k * 3 - steps) / 3 * 0.3
    y = y_water + (y_far - y_water) * min(1.0, f)
    xs = np.linspace(x0, x1, 40)
    line = np.stack([xs, y + 6 * np.sin(xs / 90 + u * 0.8)], 1)
    items = [('w', np.vstack([np.stack([xs, np.full_like(xs, y_water)], 1), line[::-1]]), UMBERW, 0.3, L),
             ('s', line, 2.0, 0.9, L)]
    for j in range(steps):
        yy = y_water + (y_far - y_water) * (j / 3)
        items.append(('s', np.stack([xs, yy + 4 * np.sin(xs / 70 + j)], 1), 1.0, 0.45, L))
    return items


# =================================================================== motion
def shake(cam, u, t0, dur, amp=10.0, seed=12):
    """a shaken camera: the frame itself shakes between t0 and t0 + dur (amp px, easing in and out)"""
    z, cx, cy = cam(u) if callable(cam) else cam
    if not (t0 <= u <= t0 + dur):
        return (z, cx, cy)
    e = math.sin(math.pi * (u - t0) / dur)
    dx = amp * e * (math.sin(u * 41 + seed) + 0.5 * math.sin(u * 67))
    dy = amp * 0.6 * e * math.sin(u * 53 + 2 * seed)
    return (z, cx + dx / z, cy + dy / z)


def lean_angle(u, amp=0.016, period=2.4):
    """the lean of the colonnade's columns at time u (radians: a degree one way, then the other)"""
    return amp * math.sin(2 * math.pi * u / period)


def swing_items(u, pivot, length, amp=0.25, period=1.6, s=1.0, lit=True, L=FX):
    a = amp * math.sin(2 * math.pi * u / period)
    px, py = pivot
    ex, ey = px + math.sin(a) * length, py + math.cos(a) * length
    items = [('s', seg((px, py), (ex, ey), 6), 1.4, 0.9, L)]
    body = smooth((ex - 22 * s, ey + 10 * s), (ex - 24 * s, ey), (ex, ey - 8 * s), (ex + 24 * s, ey), (ex + 32 * s, ey + 2 * s),
                  (ex + 30 * s, ey + 10 * s), (ex - 22 * s, ey + 10 * s))
    items += [('f', body, 1.0, L), ('w', body, (181, 88, 58), 0.5, L), ('s', body, 1.6, 0.9, L)]
    if lit:
        items += lamp_items(u, ex + 30 * s, ey - 6 * s, r=110 * s, L=L + 0.1)
    return items


def rings_items(u, centre, rx, ry, k=1.0, L=FX):
    cx, cy = centre
    items = []
    for j in range(4):
        f = ((u * 0.9 + j / 4) % 1.0)
        a = k * (1 - f) * 0.8
        if a > 0.05:
            items.append(('s', ell(cx, cy, rx * f * 0.95, ry * f * 0.95, 0, 8), 1.2, a, L))
    return items


def carts_items(u, x, y, s=1.0, amp=120, period=3.0, L=FX):
    """a cart rolling one way, stopping, rolling back on level ground (225): wheel and bed outline only"""
    ph = (u % period) / period
    off = amp * math.sin(2 * math.pi * ph) * (1 if ph < 0.5 else 1)
    cx = x + off
    r = 46 * s
    rot_ = off / r
    items = [('f', ellpoly(cx, y - r, r, r, 24), 1.0, L), ('w', ellpoly(cx, y - r, r, r, 24), WOOD, 0.3, L),
             ('s', ell(cx, y - r, r, r, 0, 8), 2.4, 0.95, L)]
    for k in range(6):
        a = rot_ + k * math.pi / 3
        items.append(('s', seg((cx, y - r), (cx + math.cos(a) * r, y - r + math.sin(a) * r), 3), 1.4, 0.9, L))
    bed_ = np.array([(cx - 110 * s, y - r - 46 * s), (cx + 90 * s, y - r - 46 * s), (cx + 90 * s, y - r - 14 * s),
                     (cx - 110 * s, y - r - 14 * s)])
    items += [('f', bed_, 1.0, L - 0.1), ('w', bed_, WOOD, 0.45, L - 0.1), ('s', np.vstack([bed_, bed_[:1]]), 2.2, 0.95, L - 0.1),
              ('s', seg((cx + 90 * s, y - r - 22 * s), (cx + 220 * s, y - r - 4 * s), 4), 2.0, 0.9, L)]
    return items

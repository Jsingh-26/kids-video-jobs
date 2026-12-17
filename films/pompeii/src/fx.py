"""Lost Worlds, film 1 (Pompeii): the effects (plan 5a 'Motion', 5b new rigs). Every effect is a function of shot
time u that returns DYNAMIC items (ink2's per-frame tuples, added in S.dyn(u)), unless it says it draws into a sketch.
Positions are world pixels; L is the layer (default FX = 40: in front of sets and figures; pass a lower layer to put an
effect behind figures).

THE COLUMN
  column_items(u, base, h=820, k=1.0, wind=1, spread=1.0, dark=0.5, glow=0.8, collapse=0.0, night=0.0, lightning=0.0,
               seed=1, L=FX, scale=1.0, sag=0.0, ink=1.0, fallout=0.5, flank=0.32)
      the eruption column from its vent `base`, drawn as one billowing ink-and-wash mass: k 0..1 grows the trunk
      (0..0.72, a cauliflower head climbing) then the crown: an overshooting dome over the trunk and a flat umbrella
      that spreads downwind (wind=+1 right, -1 left) and droops and dissolves into wash at its far end. Billows climb
      the trunk and drift out along the crown continuously (nothing pops between frames); soft shading (shadow side,
      lobe crescents, a lifted rim toward the light) and a broken outline; darker and denser near the vent. glow: a
      soft ember underglow and a flickering fountain of short accent strokes at the vent (the accent; no hard shape).
      fallout 0..1: grey streaks raining out under the downwind crown. sag 0..1 the tower's edge losing its line
      (165); collapse 0..1 a flank fails: a skirt of billows slides down outside the trunk and runs out down the
      mountain's sides (slope `flank`, dy/dx) (166); lightning 0..1 pale flashes in it at night (138).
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
  surge_items(u, path, k, h=260, rolls=True, seed=5, L=FX, dark=0.6, occ=0.95, body_h=0.75, persp=0.0, spread=0.0)
      the pyroclastic surge: a fast, ground-hugging, turbulent cloud advancing along `path` (a ground polyline) to
      fraction k. A dense dark base flat on the ground; a billowing body that is tallest at the forward-leaning head
      (billows rolling forward over its top) and lower behind, where shed billows loft as pale ash; dust and grit
      kicked up ahead of the nose, speed streaks along the base. NOT lava: no fire colour. h is the head's height in
      px. persp: grows as it comes down the frame toward the camera; spread: fans out sideways with a lobed front (a
      slope seen head-on: then its foot is a soft line across the ground).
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


# =================================================================== shared: soft shading of a billowing union of lobes
def _geo_polys(g, min_area=30.0):
    """shapely geometry -> list of exterior rings (numpy), largest first"""
    if g is None or g.is_empty:
        return []
    gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
    out = []
    for p in gs:
        if getattr(p, 'geom_type', '') == 'Polygon' and p.area > min_area:
            out.append((p.area, np.asarray(p.exterior.coords, float)))
        elif hasattr(p, 'geoms'):
            out += [(q.area, np.asarray(q.exterior.coords, float)) for q in p.geoms
                    if getattr(q, 'geom_type', '') == 'Polygon' and q.area > min_area]
    out.sort(key=lambda t: -t[0])
    return [P for _, P in out]


def _lines(g):
    if g is None or g.is_empty:
        return []
    gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
    out = []
    for q in gs:
        if q.geom_type == 'LineString' and q.length > 4:
            out.append(np.asarray(q.coords, float))
        elif hasattr(q, 'geoms'):
            out += _lines(q)
    return out


def _billow_shading(lobes, U, light=(-0.62, -0.78), L=FX, scale=1.0, night=0.0, ink=1.0, body=ASH, body_a=0.55,
                    shade=0.34, lift=0.30, detail=0.34, n_detail=40, outline_w=2.1, rng=None, outline=True,
                    occ=0.92, fade_fn=None, cres_min=3.0):
    """the ink-and-wash treatment shared by the column and the surge: U = the shapely union of the lobes.
    - an occluder and a body wash over the whole silhouette
    - the shadow side: each lobe's crescent away from the light (lobe minus itself pushed toward the light), and a
      broad rim of the whole mass away from the light -> two stacked umber washes (soft: washes are painted at 1/4)
    - a lifted rim toward the light (HIC) so the billows read as round
    - short broken inner contour strokes along the lit top of lobes that lie INSIDE the mass (the cauliflower), clipped
      to the mass, never whole circles
    - a broken outline whose weight and tone vary along it; fade_fn(x, y) -> 0..1 thins it (a tail dissolving)"""
    from shapely import affinity
    from shapely.geometry import Point
    items = []
    rng = rng or np.random.default_rng(0)
    lx, ly = light
    outs = _geo_polys(U)
    if not outs:
        return items
    for P in outs:
        items.append(('f', P, occ, L))
        items.append(('w', P, body, body_a, L))
    rs = np.array([r for (_, _, r) in lobes]) if lobes else np.array([10.0])
    rmed = float(np.median(rs))
    # 1. broad shadow rim: the mass minus itself pushed toward the light
    d = rmed * 0.55
    rim = U.difference(affinity.translate(U, lx * d, ly * d))
    for P in _geo_polys(rim, 20):
        items.append(('w', P, DARK, shade * (0.85 + 0.3 * night), L + 0.10))
    # 2. per-lobe crescents (cauliflower volume), only where the lobe is inside the mass
    cres = []
    for (x, y, r) in lobes:
        if r < cres_min:
            continue
        c = Point(x, y).buffer(r, 10)
        c2 = Point(x + lx * r * 0.42, y + ly * r * 0.42).buffer(r * 0.92, 10)
        cres.append(c.difference(c2))
    if cres:
        from shapely.ops import unary_union
        CR = unary_union(cres).intersection(U)
        for P in _geo_polys(CR, 12):
            items.append(('w', P, UMBERW, shade * 0.55, L + 0.11))
    # 3. lifted rim toward the light
    if lift > 0:
        lit = U.difference(affinity.translate(U, -lx * d * 0.6, -ly * d * 0.6))
        for P in _geo_polys(lit, 20):
            items.append(('w', P, HIC, lift * (1 - 0.8 * night), L + 0.12))
    # 4. inner contour strokes on lobe tops (inside the mass only)
    if detail > 0 and lobes:
        inner = U.buffer(-max(2.0, rmed * 0.12))
        idx = rng.permutation(len(lobes))[:n_detail]
        for i in idx:
            x, y, r = lobes[i]
            if r < max(6, cres_min):
                continue
            a0 = math.degrees(math.atan2(ly, lx)) - 55 + rng.uniform(-15, 15)
            A = arc(x, y, r, r, a0, a0 + rng.uniform(70, 110), 12)
            from shapely.geometry import LineString
            for Q in _lines(LineString(A).intersection(inner)):
                items.append(('s', Q, 1.15 * max(0.6, scale) ** 0.5, detail * ink * rng.uniform(0.7, 1.0), L + 0.2))
    # 5. broken outline
    if outline:
        for P in outs:
            n = len(P)
            step = max(6, n // 18)
            for i0 in range(0, n - 1, step):
                Q = P[i0:min(n, i0 + step + 1)]
                if len(Q) < 2:
                    continue
                f = 1.0 if fade_fn is None else float(fade_fn(*Q[len(Q) // 2]))
                if f < 0.06:
                    continue
                a = (0.62 + 0.3 * rng.random()) * ink * f
                items.append(('s', Q, outline_w * max(0.6, scale) ** 0.5 * (0.75 + 0.45 * rng.random()), a, L + 0.2))
    return items


def _lobes_union(lobes, n=12):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    return unary_union([Point(x, y).buffer(r, n) for (x, y, r) in lobes if r > 0.8])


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


def _col_width(f, scale):
    return (24 + 140 * f ** 1.15) * scale


def _column_lobes(u, base, h, k, wind, spread, seed, scale, sag, collapse, flank):
    """the lobes (x, y, r) of the column at time u. Everything that moves is a continuous function of u (lobes rise
    up the trunk and drift out along the crown on looping phases, swelling in and shrinking out inside the mass),
    so nothing pops between frames."""
    rng = np.random.default_rng(seed)
    bx, by = base
    trunk_k = min(1.0, k / 0.72)
    H = h * 0.78

    def cx(f):
        return bx + wind * (f ** 2.2) * 70 * scale

    def cy(f):
        return by - H * f

    lobes, tail = [], []
    # trunk core: a column of overlapping discs, breathing slowly
    n = 30
    for i in range(n):
        f = trunk_k * i / (n - 1)
        w = _col_width(f, scale) * (1 + 0.12 * sag * f)
        lobes.append((cx(f), cy(f), w * (0.80 + 0.05 * math.sin(u * 0.8 + i * 1.9))))
    # edge billows climbing the trunk on looping phases
    N = 11
    for side in (-1, 1):
        for j in range(N):
            rj = np.random.default_rng(seed * 131 + j * 7 + (side > 0))
            p = (u * 0.055 * rj.uniform(0.8, 1.2) + j / N + 0.5 * (side > 0) / N) % 1.0
            f = p
            if f > trunk_k:
                continue
            w = _col_width(f, scale) * (1 + 0.15 * sag * f)
            env = math.sin(math.pi * p) ** 0.7 * _ss((trunk_k - f) / 0.1 + 0.05)
            r = w * rj.uniform(0.40, 0.58) * env
            x = cx(f) + side * w * (0.55 + 0.30 * sag * f) * rj.uniform(0.85, 1.05)
            lobes.append((x, cy(f) + rj.normal(0, 4 * scale), r))
    # the rising head while the trunk is still climbing (a cauliflower cap)
    if k < 0.78:
        f = trunk_k
        w = _col_width(f, scale)
        g = 1 - _ss((k - 0.66) / 0.12)
        for j in range(6):
            a = math.radians(200 + 140 * j / 5) + 0.25 * math.sin(u * 0.9 + j)
            rr = w * (0.55 + 0.12 * math.sin(u * 1.3 + j * 2.1)) * g
            lobes.append((cx(f) + math.cos(a) * w * 0.55, cy(f) + math.sin(a) * w * 0.45, rr))
        lobes.append((cx(f), cy(f), w * 0.95 * g + 1))
    top = cy(trunk_k)
    # the crown: a dome over the trunk and a flat umbrella pushed downwind; lobes drift outward on looping phases
    if k > 0.72:
        c = _ss((k - 0.72) / 0.28)
        wt = _col_width(1.0, scale)
        ox, oy = cx(1.0), top - 10 * scale
        ext_r = (260 + 940 * c * spread) * scale
        ext_l = (150 + 260 * c * spread) * scale
        th0 = (62 + 78 * c) * scale
        dome = wt * (0.95 + 0.4 * c)
        for j in range(8):        # the overshooting dome where the trunk punches into the crown
            a = math.radians(185 + 170 * j / 7)
            lobes.append((ox + math.cos(a) * dome * 0.6 + wind * 10 * scale,
                          oy - 30 * scale * c + math.sin(a) * dome * 0.5 + 6 * scale * math.sin(u * 0.7 + j),
                          dome * (0.48 + 0.07 * math.sin(u * 0.9 + 2 * j))))
        lobes.append((ox, oy, dome * 0.9))

        def crown_y(e):       # the crown's centre line: level over the trunk, drooping slowly downwind
            return oy + (e ** 1.6) * 90 * scale * (0.6 + sag) * c

        for side, ext, M, sp in ((wind, ext_r, 26, 0.03), (-wind, ext_l, 10, 0.018)):
            for j in range(M):
                rj = np.random.default_rng(seed * 977 + j * 13 + (side > 0) * 500)
                p = (u * sp + j / M) % 1.0
                e = p ** 0.9
                dx = side * ext * e
                thick = th0 * (1.25 - 0.75 * e) if side == wind else th0 * (1.1 - 0.6 * e)
                env = min(1.0, (1 - p) / 0.22) ** 0.8
                x = ox + dx
                yc = crown_y(e)
                dst = tail if (e > (0.8 if side == wind else 0.82)) else lobes
                # billows on the top surface
                dst.append((x, yc - thick * rj.uniform(0.15, 0.45), thick * rj.uniform(0.5, 0.78) * env))
                # the body
                dst.append((x + side * thick * 0.2, yc + thick * 0.05, thick * 0.55 * env))
                # the flatter underside, with soft hanging bulges
                dst.append((x + side * thick * 0.35, yc + thick * rj.uniform(0.32, 0.45), thick * rj.uniform(0.3, 0.42) * env))
    if collapse > 0:    # a flank of the column fails: a skirt of billows slides down outside the trunk and runs out along the ground
        c = _ss(collapse)
        for side, amt in ((-wind, 1.0), (wind, 0.4)):
            fs = 0.5
            w_s = _col_width(fs, scale)
            P0 = (cx(fs) + side * w_s * 0.7, cy(fs))
            P1 = (bx + side * _col_width(0.12, scale) * 2.4, by - 20 * scale)
            run = (120 + 340 * amt) * scale
            P2 = (bx + side * run, by + flank * run - 10 * scale)
            seg_l = [math.hypot(P1[0] - P0[0], P1[1] - P0[1]), math.hypot(P2[0] - P1[0], P2[1] - P1[1])]
            tot = sum(seg_l)
            front = c * tot
            m = 40
            for j in range(m):
                s_ = front * j / (m - 1)
                if s_ <= seg_l[0]:
                    q = s_ / seg_l[0]
                    x = P0[0] + (P1[0] - P0[0]) * q
                    y = P0[1] + (P1[1] - P0[1]) * q
                else:
                    q = (s_ - seg_l[0]) / seg_l[1]
                    x = P1[0] + (P2[0] - P1[0]) * q
                    y = P1[1] + (P2[1] - P1[1]) * q
                rj = np.random.default_rng(seed * 31 + j + (side > 0) * 99)
                fr = s_ / max(1.0, front)                         # 0 at the source .. 1 at the running front
                head = _ss((fr - 0.7) / 0.3)
                r = (30 + 14 * rj.random() + 5 * math.sin(u * 1.6 + j)) * scale * (0.6 + 0.45 * amt) * (0.75 + 0.25 * c)
                hh = r * (1.6 + 1.4 * head) * (1.25 if s_ <= seg_l[0] else 1.0)   # height of the billowing mass here
                lobes.append((x, y - r * 0.6, r))
                for row in range(1, 3):
                    yy = y - r * 0.6 - hh * row / 3
                    lobes.append((x - side * r * (0.2 + 0.25 * rj.random()) * row, yy, r * rj.uniform(0.7, 0.95)))
                if s_ <= seg_l[0]:     # the curtain is wide where it falls past the trunk
                    lobes.append((x - side * r * 1.1, y - r * 0.3, r * 1.1))
    return lobes, tail, top


def column_items(u, base, h=820, k=1.0, wind=1, spread=1.0, dark=0.5, glow=0.8, collapse=0.0, night=0.0, lightning=0.0,
                 seed=1, L=FX, scale=1.0, sag=0.0, ink=1.0, fallout=0.5, flank=0.32):
    """the eruption column (see the module docstring). New optional args: fallout 0..1 the grey veil of ash raining
    out under the downwind crown; flank: the slope (dy/dx) of the mountain's side that a collapse runs down."""
    if k <= 0.005:
        return []
    lobes, tail, top = _column_lobes(u, base, h, k, wind, spread, seed, scale, sag, collapse, flank)
    rng = np.random.default_rng(seed + 100)
    bx, by = base
    items = []
    U = _lobes_union(lobes)
    # the fallout veil under the downwind crown: soft streaks of grey that fade toward the ground (behind the column)
    if fallout > 0 and k > 0.8:
        c = _ss((k - 0.8) / 0.2)
        xs = [x for (x, y, r) in lobes + tail if (x - bx) * wind > 220 * scale]
        if xs:
            x_a, x_b = (min(xs), max(xs)) if wind > 0 else (max(xs), min(xs))
            rv = np.random.default_rng(seed + 31)
            nst = 15
            for j in range(nst):
                f0 = (j + rv.uniform(0.1, 0.9)) / nst
                xm = x_a + (x_b - x_a) * f0
                wv = abs(x_b - x_a) / nst * rv.uniform(0.35, 0.7)
                y0 = top + (40 + 60 * f0) * scale
                full = (by - y0) * rv.uniform(0.75, 1.15) + 40 * scale * math.sin(u * 0.35 + j)
                for q, kk in ((0.35, 0), (0.55, 1), (0.78, 2), (1.0, 3)):
                    y1 = y0 + full * q
                    sk_ = wind * (y1 - y0) * 0.22        # sheared by the wind
                    yy = np.linspace(y0, y1, 6)
                    wob = np.sin(yy * 0.01 + j + u * 0.3) * wv * 0.25
                    tp = 1 - 0.85 * ((yy - y0) / max(1, y1 - y0)) ** 1.5      # taper to a soft point
                    left = np.stack([xm - wv * tp + wob + wind * (yy - y0) * 0.22, yy], 1)
                    right = np.stack([xm + wv * tp + wob + wind * (yy - y0) * 0.22, yy], 1)
                    P = np.vstack([left, right[::-1]])
                    a_ = fallout * c * (0.04 + 0.025 * math.sin(u * 0.6 + 2.1 * j) + 0.03 * f0)
                    items.append(('w', P, ASH, a_, L - 0.3 + 0.01 * kk))
    # the dissolving tail of the crown: wash only, fading out downwind
    tail = [t_ for t_ in tail if t_[2] > 14 * scale]
    if tail:
        UT = _lobes_union(tail)
        for P in _geo_polys(UT.difference(U.buffer(2)), 20):
            items.append(('w', P, ASH, 0.35 + 0.1 * night, L - 0.1))
    shade = 0.30 + 0.12 * dark
    items += _billow_shading(lobes, U, L=L, scale=scale, night=night, ink=ink, body=ASH, body_a=0.5 + 0.18 * night,
                             shade=shade, lift=0.32, detail=0.26, n_detail=26, rng=rng,
                             fade_fn=lambda x, y: 1.0 - 0.75 * _ss(((x - bx) * wind / max(1.0, 900 * scale * spread)) - 0.2))
    # darker, denser trunk near the vent (lithics): stacked bands clipped to the mass, so it darkens smoothly downward
    trunk_k = min(1.0, k / 0.72)
    w0 = _col_width(0.0, scale)
    Hh = h * 0.78 * trunk_k
    from shapely.geometry import Polygon as _Pg
    for jj, fr in enumerate((0.55, 0.38, 0.24, 0.12)):
        wc = _col_width(fr * trunk_k, scale) * 1.6
        band = _Pg([(bx - wc - 40 * scale, by + 20 * scale), (bx - wc, by - Hh * fr), (bx + wc + wind * 20 * scale, by - Hh * fr),
                    (bx + wc + 40 * scale, by + 20 * scale)]).intersection(U)
        for P in _geo_polys(band, 10):
            items.append(('w', P, DARK, (0.08 + 0.07 * dark) * (1 + 0.3 * jj), L + 0.13 + 0.002 * jj))
    for j, (x, y, r) in enumerate(lobes[::5]):
        if rng.random() < dark * 0.4:
            Bl = _Pg(ellpoly(x + r * 0.15, y + r * 0.2, r * 0.55, r * 0.4, 14)).intersection(U)
            for P in _geo_polys(Bl, 10):
                items.append(('w', P, DARK, 0.12 * dark, L + 0.14))
    # ember at the base (the accent): a soft underglow hugging the vent and a flickering fountain of short strokes
    if glow > 0:
        g = glow * (0.85 + 0.15 * math.sin(u * 5.3))
        for jj, (kw, kh, ka) in enumerate(((2.6, 1.0, 0.10), (1.6, 0.8, 0.20), (1.0, 0.6, 0.30))):
            items.append(('w', ellpoly(bx, by - 18 * scale * kh, w0 * kw, 60 * scale * kh, 20),
                          (217, 120 + jj, 64), ka * g, L + 0.15 + 0.01 * jj))
        lit = _Pg([(bx - w0 * 1.1, by + 4), (bx - _col_width(0.16, scale), by - Hh * 0.2), (bx + _col_width(0.16, scale), by - Hh * 0.2),
                   (bx + w0 * 1.1, by + 4)]).intersection(U)
        for P in _geo_polys(lit, 10):
            items.append(('w', P, EMBERW, 0.18 * g, L + 0.18))
        rf = np.random.default_rng(seed + 5)
        for j in range(10):
            ph = rf.uniform(0, 6.28)
            a = -math.pi / 2 + rf.uniform(-0.5, 0.5) + 0.12 * math.sin(u * 4.1 + ph)
            ln_ = (18 + 44 * rf.random()) * scale * g * (0.55 + 0.45 * abs(math.sin(u * 3.3 + ph)))
            x0 = bx + rf.uniform(-0.8, 0.8) * w0
            P = seg((x0, by + 2), (x0 + math.cos(a) * ln_, by + math.sin(a) * ln_), 6)
            items.append(('r', P, (1.3 + 1.4 * rf.random()) * scale ** 0.5, (0.55 + 0.35 * rf.random()) * g, L + 0.3))
        if night > 0.2:
            items.append(('w', ellpoly(bx, by - 40 * scale, 150 * scale, 110 * scale, 20), GLOW, 0.65 * g, L + 0.4))
            items.append(('w', ellpoly(bx, by - Hh * 0.22, _col_width(0.3, scale) * 1.3, Hh * 0.25, 20), GLOW, 0.3 * g * night, L + 0.41))
    if lightning > 0 and night > 0.2:
        xs = [c_[0] for c_ in lobes]
        items += lightning_items(u, (min(xs), top, max(xs), base[1] - 60), k=lightning, seed=seed + 7, L=L + 0.5)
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
def surge_items(u, path, k, h=260, rolls=True, seed=5, L=FX, dark=0.6, occ=0.95, body_h=0.75, persp=0.0, spread=0.0):
    """the pyroclastic surge: a fast, ground-hugging, turbulent cloud advancing along a ground path to fraction k.
    A dense dark basal layer hugs the ground; above it a billowing body that is tallest at the head (a rolling nose
    whose billows turn forward over the top) and lower behind, where billows shed off the head drift back and loft
    as pale ash. Dust is kicked up ahead of the nose; speed streaks run along the base. Never fire colours.
    persp > 0: it grows as it comes down the frame (toward the camera): sizes x 1 + persp * (y - y_start) / 1000.
    spread > 0: it fans out sideways as it comes (a slope, a gully), with a lobed front."""
    if k <= 0.001:
        return []
    from shapely.geometry import Point
    from shapely.ops import unary_union
    P = np.asarray(path, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Lf = d[-1] * min(1.0, k)
    prog = min(1.0, k)               # how far it has come: the fan widens as it runs
    y_start = P[0][1]

    def at(sb):                      # point and unit direction of travel at distance sb behind the front
        s = min(Lf, max(0.0, Lf - sb))
        x = np.interp(s, d, P[:, 0]); y = np.interp(s, d, P[:, 1])
        s2 = min(d[-1], s + 6.0); s1 = max(0.0, s2 - 12.0)
        dx = np.interp(s2, d, P[:, 0]) - np.interp(s1, d, P[:, 0])
        dy = np.interp(s2, d, P[:, 1]) - np.interp(s1, d, P[:, 1])
        n_ = math.hypot(dx, dy) + 1e-9
        return x, y, dx / n_, dy / n_

    def hs(y):
        return max(0.3, 1 + persp * (y - y_start) / 1000)

    lobes, wisps, base_ell, streaks, curls, feet = [], [], [], [], [], []
    hx, hy, tx, ty = at(0.0)
    fwd_x = 1.0 if tx >= 0 else -1.0          # which way 'forward' reads on screen (for the roll)
    step = 0.26 * h
    rate = 0.55                                # billows shed back off the head, in steps per second
    m0 = int(math.floor(-u * rate)) - 1
    m1 = int(math.ceil(Lf / step - u * rate)) + 1
    for m in range(m0, m1 + 1):
        sb = (m + u * rate) * step
        if sb < 0.0 or sb > Lf:
            continue
        rj = np.random.default_rng((seed * 7919 + m * 104729) % (2 ** 32))
        x, y, ux, uy = at(sb)
        nx_, ny_ = _lat(ux, uy)
        sc = hs(y)
        hh = h * sc
        fr_src = 1 - sb / max(1.0, Lf)              # 1 at the front, 0 at the source
        # height of the cloud here: a low nose, the tall head, a lower body behind
        if sb < 0.3 * h:
            H_ = hh * (0.45 + 0.55 * _ss(sb / (0.3 * h)))
        elif sb < 1.0 * h:
            H_ = hh
        else:
            H_ = hh * (0.85 * body_h + (1 - 0.85 * body_h) * math.exp(-(sb - h) / (0.8 * h))) * (0.88 + 0.12 * math.sin(m * 1.3))
        taper = _ss((Lf - sb) / (1.4 * h) + 0.08)    # thins out back at the source
        H_ *= 0.45 + 0.55 * taper
        hw = spread * hh * (0.45 + 2.0 * (fr_src * prog) ** 1.5) if spread > 0 else 0.0
        nl = 1 + 2 * int(math.ceil(hw / (0.55 * hh))) if hw > 0 else 1
        for li in range(nl):
            off = 0.0 if nl == 1 else (-1 + 2 * li / (nl - 1)) * hw
            lag = 0.0 if hw <= 0 else 0.3 * hh * (off / hw) ** 2 + 0.12 * hh * math.sin(li * 2.3 + m)
            if sb + lag > Lf:
                continue
            if hw > 0:
                off += rj.normal(0, 0.12 * hh)
            xx, yy = x - ux * lag + nx_ * off, y - uy * lag + ny_ * off
            Hl = H_ * (1 - 0.25 * (abs(off) / hw) ** 2 if hw > 0 else 1) * rj.uniform(0.85, 1.1)
            r0 = 0.30 * Hl
            lean = 0.16 * Hl * fwd_x * (1 if abs(tx) > 0.5 else 0)       # the top runs ahead of the base: it rushes
            lobes.append((xx + rj.normal(0, 0.04 * hh), yy - r0 * 0.85, r0 * rj.uniform(0.95, 1.2)))
            kt = _ss((taper - 0.2) / 0.3)          # thin at the source: only the low layer
            lobes.append((xx + 0.5 * lean + rj.normal(0, 0.08 * hh), yy - Hl * 0.5, 0.29 * Hl * rj.uniform(0.85, 1.15) * kt))
            rt = 0.24 * Hl * rj.uniform(0.7, 1.15) * kt
            xt, yt = xx + lean + rj.normal(0, 0.10 * hh), yy - Hl * rj.uniform(0.72, 0.86)
            lobes.append((xt, yt, rt))
            for q in range(3):          # cauliflower: small billows on the big ones
                a = math.radians(rj.uniform(200, 340))
                lobes.append((xt + math.cos(a) * rt * 0.85, yt + math.sin(a) * rt * 0.85, rt * rj.uniform(0.3, 0.48) * kt))
            base_ell.append((xx, yy, max(step, 0.4 * hh) * 0.75, 0.24 * Hl))
            feet.append((xx, yy))
            # lofting ash: pale billows rising off the back of the body, older ones higher and fainter
            if sb > 1.3 * h and li % 2 == 0 and rj.random() < 0.7:
                age = min(1.0, (sb - 1.3 * h) / (5.0 * h))
                wisps.append((xx + rj.normal(0, 0.1 * hh), yy - Hl * (0.85 + 0.9 * age), 0.32 * Hl * (1 + 0.8 * age),
                              (1 - age) * taper))
            if rj.random() < 0.6:
                streaks.append((xx, yy - 0.06 * Hl - rj.uniform(0, 0.18) * Hl, ux, uy, hh * rj.uniform(0.3, 0.8), fr_src))
    # the head: billows turning forward over the top of the nose
    hsx = hs(hy)
    hh = h * hsx
    heads = [(0.0, 1.0)]
    if spread > 0:
        hw = spread * hh * (0.45 + 2.0 * prog ** 1.5)
        nl = 1 + 2 * int(math.ceil(hw / (0.55 * hh)))
        heads = [((-1 + 2 * li / (nl - 1)) * hw, 1 - 0.25 * ((-1 + 2 * li / (nl - 1)) ** 2)) for li in range(nl)]
    for hi, (off, kh) in enumerate(heads):
        lag = 0.0 if spread <= 0 else 0.3 * hh * (off / max(1e-6, spread * hh * (0.45 + 2.0 * prog ** 1.5))) ** 2 + 0.12 * hh * math.sin(hi * 2.3)
        if lag > Lf:
            continue
        x0, y0, ux, uy = at(lag + 0.5 * h)
        nx_, ny_ = _lat(ux, uy)
        x0 += nx_ * off; y0 += ny_ * off
        cxh, cyh = x0 + (0.14 * hh * kh * fwd_x if abs(tx) > 0.5 else 0.0), y0 - 0.66 * hh * kh
        R = 0.34 * hh * kh
        nh = 6
        for j in range(nh):
            ph = (u * 0.45 + j / nh + 0.13 * hi) % 1.0
            th = math.radians(180 - 210 * ph)          # back -> over the top -> down the front
            ex = math.cos(th) * fwd_x * (1.0 if abs(tx) > 0.5 else 0.35)     # head-on: the billows boil up and over toward us
            ey = -math.sin(th)
            rr = 0.28 * hh * kh * (0.35 + 0.65 * math.sin(math.pi * ph) ** 0.6)
            lx_, ly_ = cxh + R * ex, cyh + R * ey * 0.9
            lobes.append((lx_, ly_, rr))
            for q in range(2):
                a = th + (q - 0.5) * 0.9
                lobes.append((lx_ + math.cos(a) * fwd_x * rr * 0.8, ly_ - math.sin(a) * rr * 0.8, rr * 0.42))
            if rolls and 0.15 < ph < 0.75:
                a0 = math.degrees(math.atan2(-1, 0.6 * fwd_x))
                curls.append((lx_, ly_, rr * 0.7, a0 - 60 * fwd_x, a0 + 80 * fwd_x))
        lobes.append((cxh, cyh, 0.40 * hh * kh))
        lobes.append(((cxh + x0) / 2, y0 - 0.32 * hh * kh, 0.36 * hh * kh))
        # the nose, low and pushing forward
        nx, ny, _, _ = at(lag + 0.12 * h)
        nx += nx_ * off; ny += ny_ * off
        lobes.append((nx, ny - 0.17 * hh * kh, 0.2 * hh * kh))
    if not lobes:
        return []
    hsx = hs(hy)
    U = unary_union([Point(x, y).buffer(r, 12) for (x, y, r) in lobes if r > 0.8])
    flat = abs(tx) > 0.6
    if flat:            # sit it on the ground: nothing below the path (a soft flat base, not a row of round bottoms)
        from shapely.geometry import Polygon
        gx = np.linspace(min(P[:, 0]) - 2 * h, max(P[:, 0]) + 2 * h, 40)
        o = np.argsort(P[:, 0])
        gy = np.interp(gx, P[o, 0], P[o, 1]) + 0.04 * h
        below = Polygon(np.vstack([np.stack([gx, gy], 1), [(gx[-1], gy.max() + 4 * h), (gx[0], gy.max() + 4 * h)]]))
        U = U.difference(below)

        def ground_fade(x, y):
            g = np.interp(x, P[o, 0], P[o, 1])
            return _ss((g - y) / (0.12 * h) - 0.3)
    else:               # head-on: the front's foot is a soft line across the ground, not a row of hanging balls
        from shapely.geometry import Polygon
        F = np.array(feet + [(hx, hy)])
        xs_ = np.linspace(F[:, 0].min() - h, F[:, 0].max() + h, 48)
        bw = max(20.0, (xs_[1] - xs_[0]) * 1.5)
        ys_ = np.array([F[np.abs(F[:, 0] - x) < bw, 1].max() if np.any(np.abs(F[:, 0] - x) < bw) else F[:, 1].max()
                        for x in xs_])
        ys_ = np.convolve(np.pad(ys_, 3, mode='edge'), np.ones(7) / 7, mode='valid') + 0.05 * h * hsx
        U = U.difference(Polygon(np.vstack([np.stack([xs_, ys_], 1), [(xs_[-1], ys_.max() + 1e4), (xs_[0], ys_.max() + 1e4)]])))

        def ground_fade(x, y):
            return _ss((np.interp(x, xs_, ys_) - y) / (0.1 * h * hsx) - 0.3)
    items = []
    # dust kicked up ahead of the nose, and the low veil it trails (behind the body)
    rd = np.random.default_rng(seed + 17)
    for (off, kh) in heads:
        dx_, dy_, ux, uy = at(-0.3 * h)
        nx_, ny_ = _lat(ux, uy)
        dx_ += nx_ * off; dy_ += ny_ * off
        items.append(('w', ellpoly(dx_, dy_ - 0.06 * hh, 0.55 * hh * kh, 0.12 * hh * kh, 18), ASH, 0.28, L - 0.05))
        items.append(('w', ellpoly(dx_ - ux * 0.2 * hh, dy_ - 0.1 * hh, 0.4 * hh * kh, 0.2 * hh * kh, 18), PUMICE_G, 0.18, L - 0.04))
    # lofting ash: pale, outline-free, partly hidden behind the body
    for j, (x, y, r, a) in enumerate(wisps):
        if a > 0.04 and r > 0.5:   # a wisp shrunk to nothing (r can dip below 0 late in the surge) draws nothing
            rw = np.random.default_rng(seed + 900 + j)
            for q in range(3):
                items.append(('w', ellpoly(x + rw.normal(0, r * 0.5), y + rw.normal(0, r * 0.3), r * rw.uniform(0.8, 1.4),
                                           r * rw.uniform(0.5, 0.8), 14), ASH, 0.16 * a, L - 0.06 + 0.005 * q))
    items += _billow_shading(lobes, U, L=L, scale=max(0.6, h / 260.0), night=0.3, ink=1.0, body=SURGE, body_a=0.78,
                             shade=0.30 + 0.15 * dark, lift=0.30, detail=0.30, n_detail=36, outline_w=2.0,
                             rng=np.random.default_rng(seed + 3), occ=occ, fade_fn=ground_fade, cres_min=0.17 * h)
    # the dense dark base hugging the ground: stacked bands clipped to the cloud (head-on: the lower rim of the mass)
    if not flat:
        from shapely import affinity
        for jj, (dy, ka) in enumerate(((0.45, 0.18), (0.25, 0.24), (0.12, 0.3))):
            B = U.difference(affinity.translate(U, 0, -dy * h * max(1.0, hsx)))
            for Q in _geo_polys(B, 15):
                items.append(('w', Q, DARK, ka * (0.6 + 0.6 * dark), L + 0.15 + 0.01 * jj))
        base_ell = []
    for jj, (ky, ka) in enumerate(((1.5, 0.16), (1.0, 0.22), (0.55, 0.32))):
        if not base_ell:
            break
        B = unary_union([Point(x, y).buffer(1, 8) if False else
                         _ellipse_shape(x, y - ry * ky * 0.6, rx, ry * ky * 1.6) for (x, y, rx, ry) in base_ell])
        for Q in _geo_polys(B.intersection(U), 15):
            items.append(('w', Q, DARK, ka * (0.6 + 0.6 * dark), L + 0.15 + 0.01 * jj))
    # speed streaks along the base, rushing back from the front
    for j, (x, y, ux, uy, ln_, fr) in enumerate(streaks[::2]):
        o = ((u * 2.2 + j * 0.37) % 1.0) * 0.5 * ln_
        A = seg((x - ux * o, y - uy * o), (x - ux * (o + ln_), y - uy * (o + ln_)), 5)
        items.append(('s', A, 1.5, 0.42 * (0.4 + 0.6 * fr), L + 0.21))
    # the roll: curling strokes over the head
    inner = U.buffer(-3)
    from shapely.geometry import LineString
    for (x, y, r, a0, a1) in curls:
        A = arc(x, y, r, r * 0.85, min(a0, a1), max(a0, a1), 14)
        for Q in _lines(LineString(A).intersection(inner)):
            items.append(('s', Q, 1.7, 0.55, L + 0.22))
    # flung grit ahead of the nose
    for j in range(7):
        ph = (u * 1.1 + j / 7) % 1.0
        x, y, ux, uy = at(-(0.05 + 0.5 * ph) * h)
        yy = y - hh * (0.05 + 0.3 * math.sin(math.pi * ph) * rd.uniform(0.4, 1.0))
        rr = (2.0 + 2.5 * rd.random()) * max(0.7, hsx)
        if spread > 0:
            x += rd.uniform(-1, 1) * spread * hh * 2
        items.append(('k', ellpoly(x, yy, rr, rr * 0.8, 6), 0.55 * (1 - ph), L + 0.23))
    return items


def _lat(ux, uy):
    """the sideways direction for a front travelling along (ux, uy): along the ground for a level path; straight
    across the frame for a path that runs down the frame toward the camera"""
    if abs(uy) > abs(ux):
        return (1.0 if uy > 0 else -1.0), 0.0
    return -uy, ux


def _ellipse_shape(x, y, rx, ry):
    from shapely.geometry import Polygon
    return Polygon(ellpoly(x, y, max(1.0, rx), max(1.0, ry), 16))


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

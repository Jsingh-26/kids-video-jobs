"""Lost Worlds, film 1 (Pompeii): the drawn locations (plan 5c, S1-S15 and the one-off settings).

Calling convention (the Myths in Ink sets convention, kept so chapter builders work the same way):

    set_xxx(sk, variant, t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon', ash=0.0,
            pale=False, seed=..., **kw)

  sk       an ink2.Sketch: the set inks into it big forms first, detail after, washes bleeding in after the lines
  variant  the dressing / camera place (each set's docstring lists them)
  t0       shot time of the first stroke (ignored with pre=True);  pre=True: fully drawn at the shot's first frame
  x0,width the world span in x (pass 2600-3400 for long pans; layouts stretch to any width >= 1920)
  layer    the set uses layers layer .. layer+9 (put figures at layer+10 .. layer+30; fx default to layer+40)
  speed    ink speed px/s (default 3600);  dur: squeeze the inking into dur s (default ceiling MAX_DRAW = 14 s)
  tod      time of day / light (pal.LIGHT): 'noon' | 'grey' | 'dusk' | 'lamp' | 'night' | 'black' | 'dawn' |
           'greyday' | 'modern'. Sets the returned 'night' value, the sky and ground washes, lit lamps.
  ash      the deposit at that moment, in METRES (0 = clean; 0.15 = the first hour; 0.5 = 5-6 pm; 1.0-1.4 = midnight,
           white then grey pumice; 2.5 = after the surges; 5 = buried). Every set that stands on ground at Pompeii,
           Stabiae or Misenum takes it: pumice fills the street to that depth, heaps on roofs and sills, drifts
           against doors; above 1.4 m the top is grey pumice; above 2.2 m thin dark surge bands lie on top.
  pale     True (or a strength 0..1): the pale 'memory' line (shot 036, 213)
  ink_from 0..1: open with that share of the inking already down (shots that return to a set)

Returns a dict of anchors:
  'ground'  x -> y where figures stand (on top of the deposit when ash > 0)   'bounds' (x0, x1, y0, y1)
  'night'   the night value for compose()            'glows' [(x, y, r)] light sources (lamps, windows)
  'dyn'     {name: f(u, ...) -> dynamic items}       't_end', 'items' (i0, i1), 'layers' (first, last)
  'ppm'     pixels per metre at that set's scale     named points listed in each docstring
  'fig'     suggested figure layer (layer + 12)      'fx' suggested fx layer (layer + 40)

Sets (variants):
  S1  set_misenum('terrace' | 'steps' | 'colonnade' | 'upper' | 'door' | 'harbour' | 'table')
  S3  set_street('wide' | 'bakery' | 'oven' | 'bar' | 'fuller' | 'stones' | 'temple' | 'trench' | 'stable' | 'shop' |
                 'doorstep' | 'upper' | 'roofline' | 'cup')
  S4  set_wall('notice' | 'graffiti' | 'charcoal' | 'test')
  S5  set_mountain('long' | 'ridges' | 'green' | 'vines' | 'summit' | 'slope' | 'street_end')   (the column: fx.py)
      set_section('chamber' | 'scale' | 'collapse')  the cut-away mountain diagram with its scale bar
  S6  set_house('ext' | 'roof' | 'door' | 'atrium' | 'threshold' | 'kitchen' | 'brazier' | 'strongbox' | 'beam' |
                'section' | 'bedroom' | 'service' | 'layers')
  S7  set_gate('gate' | 'tombs')
  S8  set_sea('side' | 'deck' | 'bow' | 'stern' | 'bay')            (the warship rig: fx.warship)
  S9  set_stabiae('shore' | 'bath' | 'dining' | 'window' | 'courtyard' | 'colonnade' | 'hall' | 'door')
  S10 set_herculaneum('bluff' | 'sheds' | 'sea' | 'section')
  S11 set_plan('town' | 'dots' | 'split' | 'buried', dots=..., surge=0..1, excavated=False)
  S12 set_misenum_night('house' | 'courtyard' | 'street' | 'road' | 'shore' | 'roadside' | 'landscape' | 'sky')
  S13 set_desk('tablet' | 'letter' | 'shelves' | 'scroll' | 'title_page' | 'two_letters' | 'journals' | 'inscriptions'
               | 'manuscripts' | 'book' | 'chest')
  S14 set_horizon('ships' | 'empty')                               (the wide Mediterranean maps: cards.lw_map)
  S15 set_after('hollow' | 'plaster' | 'cast' | 'case' | 'fields' | 'shaft' | 'trench')
  one-offs  set_hillside('sheep' | 'pine'), set_landing(), set_storeroom(), set_rome_hall(), set_darkness()
Props (draw at the sketch cursor, on the current layer): umbrella_pine, cypress, vine_rows, house_front, roof_tiles,
column_ion, arch, door, shutter, awning, amphora, dolium_counter, mill, oven, vat, stepping_stones, cart, lamp_stand,
hanging_lamp, brazier, fruit_bowl, strongbox, couch, bed, bench, table, scroll, tablet, jar, tomb_front, sailcloth,
deposit (the ash/pumice fill: deposit(sk, x0, x1, ground_y, metres, ppm, ...)), pumice_heap, ruler_gauge.
"""
import math
import numpy as np
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, plen, GLOW, HIC)
from pal import (OCHRE, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WINE, IRON, ASH, PUMICE_W,
                 PUMICE_G, SURGE, VINE, PLASTER, RUST, BRICK, WOOD, HULL, BRONZE, DUSK, DAWNW, SMOKE, LEAFG, EMBERW,
                 LIGHT)

DEF_SPEED = 3600.0
MAX_DRAW = 14.0
PRE_T = -900.0
FG = 40
_WS = 1.0
_WOB = 1.0


# =================================================================== run context
class _Run:
    """sets the sketch cursor, layer and speed for one set and restores them afterwards"""

    def __init__(self, sk, t0, pre, layer, speed, dur, seed=None, pale=False, ink_from=0.0):
        self.sk, self.pre, self.dur, self.L0 = sk, pre, dur, layer
        self.pale = pale
        self.ink_from = ink_from
        self.i0 = len(sk.items)
        self.saved = (sk.layer, sk.speed, sk.t, sk.rng)
        self.t_start = PRE_T if pre else t0
        sk.speed = speed or DEF_SPEED
        sk.at(self.t_start)
        sk.on(layer)
        if seed is not None:
            sk.rng = np.random.default_rng(seed)

    def L(self, k):
        self.sk.on(self.L0 + k)
        return self.sk

    def finish(self, an):
        sk = self.sk
        cursor = sk.t
        if self.pre:
            sk.squeeze(self.i0, PRE_T, -0.05)
        else:
            sk.squeeze(self.i0, self.t_start, self.t_start + (self.dur or MAX_DRAW))
            if self.dur:     # stretch short sets to fill a longer dur a little (never more than 1.6x)
                its = sk.items[self.i0:]
                end = max((it[-2] + it[-1] for it in its), default=self.t_start)
                if end - self.t_start > 0.05 and end < self.t_start + self.dur * 0.6:
                    k = min(1.6, self.dur * 0.75 / (end - self.t_start))
                    sk.items[self.i0:] = [it[:-2] + (self.t_start + (it[-2] - self.t_start) * k, it[-1] * k)
                                          for it in its]
        if self.ink_from > 0 and not self.pre:
            its = sk.items[self.i0:]
            if its:
                end = max(it[-2] + it[-1] for it in its)
                cut_t = self.t_start + (end - self.t_start) * self.ink_from
                out = []
                for it in its:
                    if it[-2] + it[-1] <= cut_t:
                        out.append(it[:-2] + (PRE_T, 0.0))
                    else:
                        t_ = max(self.t_start, it[-2] - (cut_t - self.t_start))
                        out.append(it[:-2] + (t_, it[-1]))
                sk.items[self.i0:] = out
        if self.pale:
            _pale_items(sk, self.i0, self.pale)
            an['pale'] = True
        its = sk.items[self.i0:]
        end = max((it[-2] + it[-1] for it in its), default=self.t_start)
        layers = [it[-3] for it in its]
        sk.layer, sk.speed, t_prev, sk.rng = self.saved
        sk.t = t_prev if self.pre else min(cursor, end)
        an['t_end'] = end
        an['items'] = (self.i0, len(sk.items))
        an['layers'] = (min(layers), max(layers)) if layers else (self.L0, self.L0)
        an.setdefault('glows', [])
        an.setdefault('dyn', {})
        an.setdefault('night', 0.0)
        an.setdefault('fig', self.L0 + 12)
        an.setdefault('fx', self.L0 + 40)
        return an


def _pale_items(sk, i0, k):
    """the pale memory line: ink lighter and thinner, washes almost gone, no light"""
    k = 0.45 if k is True else float(k)
    out = []
    for it in sk.items[i0:]:
        if it[0] in ('s', 'r'):
            out.append(('s', it[1], it[2] * 0.7, it[3] * k) + it[4:])
        elif it[0] in ('k', 'q'):
            out.append(('k', it[1], it[2] * k * 0.5) + it[3:])
        elif it[0] == 'w':
            if it[2] in (GLOW,):
                continue
            out.append(('w', it[1], it[2], it[3] * 0.35 * k) + it[4:])
        else:
            out.append(it)
    sk.items[i0:] = out


def partly_drawn(sk, an, k):
    """make a set built earlier open with share k of its inking already down"""
    i0, i1 = an['items']
    its = sk.items[i0:i1]
    if not its:
        return an
    t0 = min(it[-2] for it in its)
    end = max(it[-2] + it[-1] for it in its)
    cut_t = t0 + (end - t0) * k
    sk.items[i0:i1] = [it[:-2] + (PRE_T, 0.0) if it[-2] + it[-1] <= cut_t else
                       it[:-2] + (max(t0, it[-2] - (cut_t - t0)), it[-1]) for it in its]
    return an


# =================================================================== strokes (the house pen)
def pen(sk, P, w=4.0, a=1.0, wob=0.8, adv=0.85, speed=None):
    """a reed-pen stroke with a pressure taper: thin at both ends, full width in the middle"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return
    w *= _WS
    P = sk.wobble(P, wob * _WOB)
    d_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Ltot = d_[-1]
    d = max(0.04, Ltot / (speed or sk.speed))
    t = sk.t
    sk.items.append(('s', P, w * 0.55, a, sk.layer, t, d))
    if Ltot > 24 and len(P) >= 4:
        i0 = int(np.searchsorted(d_, Ltot * 0.14))
        i1 = int(np.searchsorted(d_, Ltot * 0.86))
        if i1 - i0 >= 2:
            sk.items.append(('s', P[i0:i1], w, a, sk.layer, t + d * 0.14, d * 0.72))
    sk.t = t + d * adv


def ln(sk, P, w=2.0, a=1.0, wob=0.6, **kw):
    sk.add(P, w=w * _WS, a=a, wob=wob * _WOB, **kw)


def flick(sk, P, w=1.4, a=0.8, wob=0.3):
    """a tiny detail stroke that hardly advances the clock"""
    sk.add(P, w=w * _WS, a=a, wob=wob * _WOB, dur=0.05, adv=0.22)


def tone(col, k):
    """the same wash colour under another key (ink2 paints all washes of one colour in a layer as one mask: a toned
    copy stacks on top instead of replacing)"""
    return (col[0], col[1], min(255, col[2] + k)) if k else tuple(col)


def wash(sk, P, col, a=0.4, dur=1.1, delay=0.15, k=0):
    sk.wash(np.asarray(P, float), tone(col, k), a, dur=dur, delay=delay)


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def strip(P, w):
    """a polygon of width w around the polyline P"""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-9, np.hypot(n[:, 0], n[:, 1]))[:, None]
    return np.vstack([P + n * w / 2, (P - n * w / 2)[::-1]])


def hatch(sk, P, ang=40, sp=10, w=1.2, a=0.5, total=0.5):
    sk.hatch(np.asarray(P, float), ang=ang, sp=sp, w=w * _WS, a=a, total=total)


def soft_band(sk, x0, x1, ytop, ybot, col, a, n=3, amp=16, seed=0, delay=0.2, down=False):
    """a graded wash with wavy edges, strongest at the bottom (down=True: at the top)"""
    rng = np.random.default_rng(seed)
    for k in range(n):
        f = (k + 1) / n
        xs = np.linspace(x0 - 30, x1 + 30, 40)
        if down:
            yb = ytop + (ybot - ytop) * f + amp * np.sin(xs / 140.0 + rng.uniform(0, 6)) * f
            P = np.vstack([[(x0 - 30, ytop - 4)], [(x1 + 30, ytop - 4)], np.stack([xs, yb], 1)[::-1]])
        else:
            yt = ybot - (ybot - ytop) * f + amp * np.sin(xs / 140.0 + rng.uniform(0, 6)) * f
            P = np.vstack([np.stack([xs, yt], 1), [(x1 + 30, ybot + 4), (x0 - 30, ybot + 4)]])
        wash(sk, P, col, a / n, delay=delay * k, k=k + 1)


def wobbly(P, amp, rng, step=30.0):
    """a closed or open polyline nudged by smooth noise (hand-drawn edges for washes)"""
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = max(2, int(d[-1] / step) + 2)
    ctrl = rng.normal(0, amp, (n, 2))
    s = np.linspace(0, d[-1], n)
    return P + np.stack([np.interp(d, s, ctrl[:, 0]), np.interp(d, s, ctrl[:, 1])], 1)


def dashed(sk, P, dash=12.0, gap=9.0, w=1.6, a=0.85, dur=0.6):
    """a dashed ink line along P (used for dotted outlines and sight-lines)"""
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = d[-1]
    n = int(L // (dash + gap))
    t = sk.t
    for k in range(n + 1):
        a0, b0 = k * (dash + gap), min(L, k * (dash + gap) + dash)
        if b0 - a0 < 2:
            continue
        ts = np.linspace(a0, b0, 4)
        Q = np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1)
        sk.items.append(('s', Q, w, a, sk.layer, t + dur * k / max(1, n), 0.06))
    sk.t = t + dur


def _rng(sk):
    return sk.rng


# =================================================================== light (tod) and ground
def sky_light(sk, R, x0, x1, y_top, y_hor, tod, an, k_sky=1.0):
    """the light of the moment over a set's sky: washes, grey coming down, night value into an"""
    Lg = LIGHT[tod]
    an['night'] = Lg['night']
    an['tod'] = tod
    sk_ = R.L(0)
    if Lg['sky'] is not None:
        col, a = Lg['sky']
        soft_band(sk_, x0, x1, y_top - 40, y_hor + 4, col, a * k_sky, n=3, amp=18, seed=7, delay=0.1)
    if Lg['ash_sky'] > 0:
        soft_band(sk_, x0, x1, y_top - 60, y_top + (y_hor - y_top) * 0.9, ASH, 0.32 * Lg['ash_sky'] * k_sky, n=3,
                  amp=26, seed=9, delay=0.4, down=True)
    if tod == 'dusk':
        soft_band(sk_, x0, x1, y_hor - 160, y_hor + 4, OCHRE, 0.25, n=2, amp=10, seed=3)


def ground_light(sk, R, x0, x1, y0, y1, tod):
    Lg = LIGHT[tod]
    if Lg['ground'] is not None:
        col, a = Lg['ground']
        wash(R.L(8), rect(x0 - 20, y0, x1 + 20, y1), col, a, delay=0.6, k=3)


# =================================================================== the deposit (ash in metres)
def deposit(sk, x0, x1, gy, metres, ppm, R=None, layer=None, seed=0, surface=True, stones=True, section=False,
            top_fn=None, fill_to=None):
    """the pumice and ash fill from ground y gy up to `metres` (ppm px per metre), drawn as a layered deposit:
    white pumice (to 1.4 m), grey pumice above, dark surge bands above 2.2 m. section=True draws the boundaries as
    ruled lines with hatching (the cut-away diagrams); otherwise a soft lumpy surface with pebbles on top.
    Occludes what is behind it (drawn on the current layer). Returns the surface function x -> y."""
    if metres <= 0.01:
        return lambda x: gy
    rng = np.random.default_rng(seed + 11)
    h = metres * ppm
    xs = np.linspace(x0 - 20, x1 + 20, max(12, int((x1 - x0) / 40)))
    if top_fn is None:
        top = gy - h + (np.sin(xs / 97.0 + seed) * 3 + np.sin(xs / 31.0 + 2 * seed) * 1.6) * min(1.0, metres * 2)
    else:
        top = np.array([top_fn(x) for x in xs])
    yb_all = gy + 6 if fill_to is None else fill_to
    body = np.vstack([np.stack([xs, top], 1), [(x1 + 20, yb_all), (x0 - 20, yb_all)]])
    sk.occ(body)
    # bands
    bounds = [(0.0, min(metres, 1.4), PUMICE_W, 0.85), (1.4, min(metres, 2.2), PUMICE_G, 0.8),
              (2.2, metres, SURGE, 0.6)]
    for k, (m0, m1, col, a) in enumerate(bounds):
        if m1 <= m0:
            continue
        yb, yt = gy - m0 * ppm, gy - m1 * ppm
        if m0 == 0.0 and fill_to is not None:
            yb = fill_to
        ytt = np.maximum(top, yt) if m1 >= metres - 1e-6 else np.full_like(xs, yt)
        P = np.vstack([np.stack([xs, ytt], 1), np.stack([xs, np.full_like(xs, yb)], 1)[::-1]])
        wash(sk, P, col, a, delay=0.2 + 0.15 * k, k=k + 1)
        if m0 > 0:
            yy = yb + np.sin(xs / 60.0 + k) * (0.6 if section else 2.0)
            if section:
                sk.add(np.stack([xs, yy], 1), w=1.6, a=0.75, wob=0.2)
            else:
                flick(sk, np.stack([xs, yy], 1), w=1.0, a=0.35)
    if metres > 2.2:      # thin dark surge bands
        for j in range(int(min(5, (metres - 2.2) * 3)) + 1):
            yb = gy - (2.25 + j * 0.28) * ppm
            if yb < top.min() + 4:
                break
            P = np.vstack([np.stack([xs, np.full_like(xs, yb - 3)], 1), np.stack([xs, np.full_like(xs, yb + 3)], 1)[::-1]])
            wash(sk, P, SURGE, 0.5, delay=0.3, k=4 + j)
    # the surface line
    sk.add(np.stack([xs, top], 1), w=2.0, a=0.85, wob=0.5)
    if section:
        hatch(sk, body, ang=12, sp=18, w=0.9, a=0.22, total=0.3)
    # pumice pebbles: small open rings and dots through the deposit, larger near the surface
    if stones:
        n = int((x1 - x0) * min(h, 700) / 520)
        for _ in range(n):
            x = rng.uniform(x0, x1)
            ytop = np.interp(x, xs, top)
            dd = h * rng.uniform(0, 1) ** 1.6
            yy = ytop + 3 + dd
            m_here = (gy - yy) / ppm
            r = rng.uniform(1.8, 4.6) * (1.25 if dd < 14 else 1.0) * min(1.6, max(0.7, ppm / 135.0))
            dark = m_here > 1.4
            if rng.random() < 0.6:
                flick(sk, ell(x, yy, r, r * 0.8, rng.uniform(0, 360), 6), w=1.0, a=0.55 if not dark else 0.7)
            else:
                sk.inkfill(ellpoly(x, yy, r * 0.55, r * 0.5, 6), a=rng.uniform(0.3, 0.55), dur=0.1)
        if not section:
            wash(sk, body, ASH, 0.16, delay=0.25, k=9)
    return lambda x: float(np.interp(x, xs, top))


def pumice_heap(sk, x0, x1, y, h, seed=0, a=0.85, col=PUMICE_W):
    """a heap (on a roof, a sill, against a door): a mound with pebbles"""
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, 18)
    f = np.sin(np.linspace(0, np.pi, 18)) ** 0.8
    top = y - h * f + rng.normal(0, 1.2, 18)
    body = np.vstack([np.stack([xs, top], 1), [(x1, y + 2), (x0, y + 2)]])
    sk.occ(body)
    wash(sk, body, col, a, delay=0.2)
    sk.add(np.stack([xs, top], 1), w=1.6, a=0.8, wob=0.4)
    for _ in range(int((x1 - x0) / 10)):
        x = rng.uniform(x0 + 4, x1 - 4)
        yy = np.interp(x, xs, top) + rng.uniform(2, max(3, h * 0.6))
        flick(sk, ell(x, yy, 2.4, 2.0, rng.uniform(0, 360), 6), w=0.8, a=0.45)
    return body


def ruler_gauge(sk, x, gy, ppm, metres=2.0, step=0.5, label=True, a=0.9, side=1):
    """a depth gauge: a ruled post beside a wall, ticked every `step` metres (labels are the card builder's job:
    returns {'ticks': [(m, (x, y))]})"""
    top = gy - metres * ppm
    pen(sk, seg((x, gy + 4), (x, top)), 3.0, a)
    ticks = []
    m = 0.0
    while m <= metres + 1e-6:
        y = gy - m * ppm
        L = 26 if abs(m - round(m)) < 1e-6 else 14
        flick(sk, seg((x, y), (x + side * L, y)), w=2.0 if L > 20 else 1.4, a=a)
        ticks.append((m, (x + side * (L + 10), y)))
        m += step
    return dict(ticks=ticks, top=(x, top))


# =================================================================== landscape props
def ridge(sk, pts, col=OLIVE, wa=0.35, w=4.0, base=1500, shade=0.5, occ=True, a=1.0):
    """a hill line with its wash and slope hatching on the falling slopes"""
    P = smooth(*pts)
    body = np.vstack([P, [(P[-1][0], base), (P[0][0], base)]])
    if occ:
        sk.occ(body)
    pen(sk, P, w, a)
    rng = sk.rng
    if shade > 0:
        for i in range(2, len(P) - 2, 2):
            x, y = P[i]
            dx, dy = P[i + 1] - P[i - 1]
            if dx == 0:
                continue
            sl = dy / dx
            if sl > 0.1 and rng.random() < shade:
                L = rng.uniform(14, 34) * (0.6 + min(1.0, sl))
                ang = math.atan2(1.0, -0.55)
                flick(sk, np.array([(x + 3, y + 5), (x + 3 + math.cos(ang) * L, y + 5 + math.sin(ang) * L)]),
                      w=1.2, a=0.45 * a)
    if wa > 0:
        wash(sk, body, col, wa)
    return P


def sea(sk, x0, x1, y_hor, y_bot, a=0.7, wa=0.32, dash=True, col=SEA):
    """the sea: a horizon line, horizontal dashes spreading toward the viewer, an olive-grey wash"""
    pen(sk, seg((x0, y_hor), (x1, y_hor)), 2.4, a)
    rng = sk.rng
    if dash:
        y, k = y_hor + 8, 0
        while y < y_bot - 4:
            gap = 6 + k * 3.2
            x = x0 + rng.uniform(0, 80)
            while x < x1 - 20:
                L = rng.uniform(26, 80) * (1 + k * 0.16)
                if rng.random() < 0.6:
                    flick(sk, seg((x, y), (min(x1, x + L), y + rng.uniform(-0.8, 0.8))), w=1.0 + 0.07 * k, a=0.4 * a)
                x += L + rng.uniform(40, 140)
            y += gap
            k += 1
    wash(sk, rect(x0, y_hor, x1, y_bot), col, wa)
    soft_band(sk, x0, x1, y_hor, y_hor + (y_bot - y_hor) * 0.4, col, wa * 0.5, n=2, amp=8, seed=3, down=True)


def sea_glints(x0, x1, y_hor, y_bot, u, L, a=0.4, seed=3, n=36):
    """dynamic: short dashes sliding on the sea"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        f = rng.uniform(0.15, 1.0) ** 1.6
        y = y_hor + 8 + f * (y_bot - y_hor - 12)
        spd = 6 + 14 * f
        x = x0 + (rng.uniform(0, 1) * (x1 - x0) + u * spd) % (x1 - x0)
        Ld = 14 + 40 * f
        ph = (u * 0.5 + rng.uniform(0, 1)) % 1.0
        al = a * math.sin(math.pi * ph)
        if al > 0.05:
            out.append(('s', seg((x, y), (x + Ld, y), 3), 1.0 + f, al, L))
    return out


def umbrella_pine(sk, x, y, h=420, a=1.0, wa=0.45, seed=0, lean=0.06):
    """the stone pine (Pinus pinea): a bare, slightly bent trunk forking high and a flat, broad crown (shot 004/067)"""
    rng = np.random.default_rng(seed)
    top = (x + lean * h, y - h * 0.72)
    trunk = smooth((x, y), (x + lean * h * 0.3, y - h * 0.35), (top[0] - 6, top[1] + 20), top)
    tw = h * 0.035
    body = np.vstack([strip(trunk, tw)])
    sk.occ(body)
    pen(sk, trunk + (-tw / 2, 0), 2.6, a)
    pen(sk, trunk + (tw / 2, 0), 2.2, a)
    wash(sk, body, UMBERW, 0.5)
    # forks
    for dx in (-0.32, -0.12, 0.18, 0.36):
        b = quad(top, (top[0] + dx * h * 0.4, top[1] - h * 0.05), (top[0] + dx * h, top[1] - h * 0.1))
        pen(sk, b, 2.0, a * 0.9)
    # crown: a flat lumpy cap, wider than tall
    cw, ch = h * 0.75, h * 0.22
    cx, cy = top[0] + h * 0.02, top[1] - h * 0.12
    xs = np.linspace(-1, 1, 40)
    upper = cy - ch * (1 - xs ** 2) ** 0.55 - rng.normal(0, 0.012, 40) * h
    lump = np.array([cx + xs * cw, upper]).T
    under = np.array([cx + xs[::-1] * cw * 0.96, cy + ch * 0.1 + 8 * np.sin(xs[::-1] * 9 + seed)]).T
    crown = np.vstack([lump, under])
    sk.occ(crown)
    pen(sk, lump, 3.0, a)
    ln(sk, under, w=1.8, a=a * 0.8)
    for _ in range(26):
        px = cx + rng.uniform(-0.9, 0.9) * cw
        py = cy - rng.uniform(-0.1, 0.8) * ch
        flick(sk, arc(px, py, 18, 9, 200, 340, 8), w=1.1, a=0.45 * a)
    wash(sk, crown, LEAFG, wa)
    wash(sk, np.vstack([np.array([cx + xs * cw, cy + 2 * np.ones(40)]).T, under]), DARK, wa * 0.35, k=1)
    return dict(top=(cx, cy - ch), crown=crown)


def cypress(sk, x, y, h=260, a=1.0, wa=0.5):
    r = h * 0.11
    left = smooth((x, y), (x - r, y - h * 0.4), (x - r * 0.6, y - h * 0.8), (x, y - h))
    right = smooth((x, y - h), (x + r * 0.6, y - h * 0.8), (x + r, y - h * 0.4), (x, y))
    body = np.vstack([left, right])
    sk.occ(body)
    pen(sk, left, 2.0, a)
    pen(sk, right, 2.0, a)
    wash(sk, body, LEAFG, wa)


def bush(sk, x, y, r=40, a=0.8, wa=0.4, col=LEAFG):
    rng = sk.rng
    pts = []
    for i in range(9):
        t = math.pi * (1 - i / 8)
        rr = r * (1 + rng.uniform(-0.15, 0.15))
        pts.append((x + math.cos(t) * rr, y - math.sin(t) * rr * 0.75))
    P = smooth(*pts)
    body = np.vstack([P, [(x + r, y + 2), (x - r, y + 2)]])
    sk.occ(body)
    ln(sk, P, w=1.8, a=a)
    wash(sk, body, col, wa)


def vine_rows(sk, x0, x1, y0, y1, n=7, a=0.7, slope=0.0, green=True, pickers=0, seed=0):
    """vineyard rows in long parallel strokes across a slope, small posts and leaf scribbles; pale green wash
    (chapter 1 only). pickers: that many tiny figures among the rows (silhouette blobs, cast.py does better ones)"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        f = i / max(1, n - 1)
        y = y0 + (y1 - y0) * f
        xa, xb = x0 + slope * (y - y0), x1 - slope * (y - y0) * 0.2
        P = seg((xa, y), (xb, y - (xb - xa) * 0.03))
        ln(sk, P, w=1.2 + 1.2 * f, a=a)
        x = xa + rng.uniform(10, 40)
        while x < xb - 10:
            yy = y - (x - xa) * 0.03
            flick(sk, seg((x, yy), (x, yy - 8 - 10 * f)), w=1.0, a=a * 0.7)
            if rng.random() < 0.7:
                flick(sk, arc(x + 6, yy - 10 - 10 * f, 7 + 6 * f, 4 + 4 * f, 190, 350, 6), w=0.9, a=a * 0.6)
            x += rng.uniform(16, 30) * (1 + f)
        out.append((xa, xb, y))
    if green:
        wash(sk, rect(x0, y0 - 20, x1, y1 + 10), VINE, 0.35)
    return out


# =================================================================== architecture props
def tiles(sk, x0, x1, y, h=26, a=0.85, ridge_=True, slope=0.0, wa=0.38):
    """a tiled roof edge seen from the street: the eave line, imbrex ridges as short verticals, terracotta wash"""
    P = np.array([(x0 - 10, y), (x1 + 10, y), (x1 - 8 + slope, y - h), (x0 + 8 - slope, y - h)], float)
    sk.occ(P)
    ln(sk, seg((x0 - 10, y), (x1 + 10, y)), w=2.2, a=a)
    ln(sk, seg((x0 + 8 - slope, y - h), (x1 - 8 + slope, y - h)), w=1.6, a=a)
    x = x0
    while x < x1:
        flick(sk, seg((x, y - 2), (x + 2, y - h + 2)), w=1.1, a=a * 0.6)
        x += 18
    wash(sk, P, TERRA, wa)
    return P


def roof_pitch(sk, x0, x1, y, h, a=0.9, wa=0.4, rows=6):
    """a pitched tiled roof seen from the side (a triangle with tile courses)"""
    xm = (x0 + x1) / 2
    P = np.array([(x0 - 14, y), (xm, y - h), (x1 + 14, y)], float)
    sk.occ(P)
    pen(sk, P, 2.6, a)
    for k in range(1, rows):
        f = k / rows
        flick(sk, seg((x0 - 14 + (xm - x0 + 14) * f, y - h * f), (x1 + 14 - (x1 + 14 - xm) * f, y - h * f)), w=1.0,
              a=a * 0.45)
    wash(sk, P, TERRA, wa)
    return P


def wall_block(sk, x0, y0, x1, y1, col=PLASTER, wa=0.45, a=0.9, courses=False, cracks=0, w=2.6):
    """a plastered wall face: outline, base dado band, faint coursing (opus incertum showing where plaster fell)"""
    R_ = rect(x0, y0, x1, y1)
    sk.occ(R_)
    pen(sk, seg((x0, y1), (x0, y0)), w, a)
    pen(sk, seg((x0, y0), (x1, y0)), w, a)
    pen(sk, seg((x1, y0), (x1, y1)), w, a)
    ln(sk, seg((x0, y1 - (y1 - y0) * 0.16), (x1, y1 - (y1 - y0) * 0.16)), w=1.2, a=a * 0.5)
    wash(sk, R_, col, wa)
    wash(sk, rect(x0, y1 - (y1 - y0) * 0.16, x1, y1), RUST, 0.18, k=1)
    rng = sk.rng
    if courses:
        for _ in range(int((x1 - x0) * (y1 - y0) / 9000)):
            x = rng.uniform(x0 + 10, x1 - 30)
            y = rng.uniform(y0 + 10, y1 - 20)
            flick(sk, ell(x, y, rng.uniform(8, 16), rng.uniform(5, 8), rng.uniform(0, 360), 6), w=0.8, a=0.3)
    for _ in range(cracks):
        x = rng.uniform(x0 + 20, x1 - 20)
        P = [(x, y1)]
        for k in range(5):
            P.append((P[-1][0] + rng.uniform(-14, 14), P[-1][1] - (y1 - y0) * rng.uniform(0.08, 0.16)))
        ln(sk, np.array(P), w=1.4, a=0.8)
    return R_


def door(sk, x, y, w2=46, h=170, a=0.9, dark=0.65, open_=False, leaves=True, arch_=False):
    """a doorway (centre x, sill y): jambs, lintel, the dark opening (umber wash) or two closed leaves with studs"""
    x0, x1 = x - w2, x + w2
    top = y - h
    if arch_:
        P = np.vstack([[(x0, y)], arc(x, top + w2, w2, w2, 180, 360, 16), [(x1, y)]])
    else:
        P = np.array([(x0, y), (x0, top), (x1, top), (x1, y)], float)
    sk.occ(np.vstack([P, [(x0, y)]]))
    pen(sk, P, 2.6, a)
    ln(sk, seg((x0 - 10, top - 8), (x1 + 10, top - 8)), w=2.0, a=a * 0.9) if not arch_ else None
    ln(sk, seg((x0 - 8, y + 2), (x1 + 8, y + 2)), w=2.2, a=a)
    inner = np.vstack([P[:-1] if not arch_ else P, [(x1, y), (x0, y)]])
    if open_ or not leaves:
        wash(sk, inner, UMBERW, dark)
        wash(sk, inner, DARK, dark * 0.5, k=1)
    else:
        ln(sk, seg((x, y), (x, top + (w2 if arch_ else 0))), w=1.6, a=a * 0.8)
        for xx in (x0 + w2 * 0.5, x + w2 * 0.5):
            for yy in np.linspace(top + 30, y - 24, 4):
                sk.inkfill(ellpoly(xx, yy, 2.0, 2.0, 6), a=0.6, dur=0.1)
        wash(sk, inner, WOOD, 0.45)
    return dict(sill=(x, y), top=(x, top), inner=inner, x0=x0, x1=x1)


def window(sk, x, y, w2=22, h=36, a=0.85, lit=False, dark=0.6, shutter=False):
    P = rect(x - w2, y - h, x + w2, y)
    sk.occ(P)
    ln(sk, closed(P), w=1.8, a=a)
    if lit:
        wash(sk, P, OCHRE, 0.6)
    else:
        wash(sk, P, UMBERW, dark)
    if shutter:
        ln(sk, seg((x, y - h), (x, y)), w=1.2, a=a * 0.7)
    return P


def column_ion(sk, x, yb, h, r=16, a=0.9, wa=0.3, col=STONE, fluted=True, brick=False):
    """a slim column with a base and a simple capital (the colonnades at Misenum and Stabiae)"""
    P1 = seg((x - r, yb - 8), (x - r * 0.85, yb - h + 12))
    P2 = seg((x + r, yb - 8), (x + r * 0.85, yb - h + 12))
    body = np.vstack([P1, P2[::-1]])
    sk.occ(body)
    pen(sk, P1, 2.2, a)
    pen(sk, P2, 2.2, a)
    ln(sk, closed(rect(x - r * 1.35, yb - 9, x + r * 1.35, yb)), w=1.6, a=a)
    ln(sk, closed(rect(x - r * 1.5, yb - h, x + r * 1.5, yb - h + 12)), w=1.6, a=a)
    flick(sk, arc(x - r * 1.5, yb - h + 6, 6, 6, 90, 330, 8), w=1.1, a=a)
    flick(sk, arc(x + r * 1.5, yb - h + 6, 6, 6, -150, 90, 8), w=1.1, a=a)
    if fluted:
        for dx in (-0.45, 0.0, 0.45):
            flick(sk, seg((x + dx * r, yb - 14), (x + dx * r * 0.85, yb - h + 16)), w=0.9, a=a * 0.4)
    wash(sk, body, BRICK if brick else col, wa)
    wash(sk, np.vstack([seg((x + r * 0.3, yb - 8), (x + r * 0.25, yb - h + 12)), P2[::-1]]), UMBERW, 0.22, k=1)
    return body


def arch(sk, x, y, w2, h, a=0.9, depth=0.0, dark=0.6, voussoirs=True, col=STONE):
    """an arch opening in a wall (gate, boat shed): the opening (dark), voussoir ring"""
    spring = y - h + w2
    inner = np.vstack([[(x - w2, y)], arc(x, spring, w2, w2, 180, 360, 24), [(x + w2, y)]])
    outer = np.vstack([[(x - w2 - 26, y)], arc(x, spring, w2 + 26, w2 + 26, 180, 360, 24), [(x + w2 + 26, y)]])
    pen(sk, inner, 2.6, a)
    ln(sk, outer[1:-1], w=1.8, a=a * 0.85)
    if voussoirs:
        for ang in np.linspace(185, 355, 9):
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            flick(sk, seg((x + c * w2, spring + s_ * w2), (x + c * (w2 + 26), spring + s_ * (w2 + 26))), w=1.2, a=a * 0.7)
    wash(sk, closed(inner), UMBERW, dark)
    wash(sk, closed(inner), DARK, dark * 0.5, k=1)
    return dict(inner=inner, spring=spring)


def awning(sk, x0, x1, y, drop=40, a=0.85, col=LINEN, broken=False):
    pole = 60
    if broken:
        P = np.array([(x0, y), (x1, y + drop * 0.4), (x1 - 30, y + drop * 1.8), (x0 + 10, y + drop)], float)
    else:
        P = np.array([(x0, y), (x1, y + drop * 0.4), (x1, y + drop), (x0, y + drop * 0.6)], float)
    sk.occ(P)
    ln(sk, closed(P), w=1.8, a=a)
    for k in range(1, 5):
        xx = x0 + (x1 - x0) * k / 5
        flick(sk, seg((xx, y + drop * 0.08 * k), (xx, y + drop * (0.6 + 0.08 * k))), w=0.9, a=a * 0.5)
    wash(sk, P, col, 0.5)
    if not broken:
        ln(sk, seg((x1 - 4, y + drop), (x1 - 4, y + drop + pole + 40)), w=2.2, a=a)
    return P


def amphora(sk, x, y, h=70, a=0.9, wa=0.45, col=TERRA, lean=0.0):
    """an amphora standing on its point (or leaned): body, neck, two handles"""
    r = h * 0.2
    pts = [(0, 0), (-r * 0.3, -h * 0.12), (-r, -h * 0.45), (-r * 0.9, -h * 0.68), (-r * 0.35, -h * 0.76),
           (-r * 0.3, -h * 0.95), (r * 0.3, -h * 0.95), (r * 0.35, -h * 0.76), (r * 0.9, -h * 0.68), (r, -h * 0.45),
           (r * 0.3, -h * 0.12), (0, 0)]
    P = smooth(*pts)
    P = rot(P, (0, 0), lean) + (x, y)
    sk.occ(P)
    ln(sk, P, w=1.8, a=a)
    for sg in (-1, 1):
        H_ = rot(np.array(arc(sg * r * 0.55, -h * 0.84, r * 0.35, h * 0.08, 90 + sg * 90 - 80, 90 + sg * 90 + 80, 8)),
                 (0, 0), lean) + (x, y)
        flick(sk, H_, w=1.4, a=a)
    wash(sk, P, col, wa)
    return P


def jar(sk, x, y, r=30, h=None, a=0.9, wa=0.45, col=TERRA, lid=False):
    """a round storage jar (dolium) standing on the ground"""
    h = h or r * 1.7
    pts = [(-r * 0.5, 0), (-r, -h * 0.35), (-r * 0.95, -h * 0.7), (-r * 0.45, -h), (r * 0.45, -h), (r * 0.95, -h * 0.7),
           (r, -h * 0.35), (r * 0.5, 0)]
    P = smooth(*pts) + (x, y)
    sk.occ(np.vstack([P, [(x + r * 0.5, y), (x - r * 0.5, y)]]))
    ln(sk, P, w=1.8, a=a)
    ln(sk, ell(x, y - h, r * 0.45, r * 0.12, 0, 10), w=1.4, a=a)
    if lid:
        sk.inkfill(ellpoly(x, y - h - 2, r * 0.42, r * 0.11, 14), a=0.7)
    wash(sk, P, col, wa)
    return P


def lamp_oil(sk, x, y, s=1.0, a=0.9, lit=False):
    """a small clay oil lamp (seen from the side): body, nozzle, handle; lit: an ochre flame (never the accent)"""
    body = smooth((x - 16 * s, y), (x - 18 * s, y - 8 * s), (x, y - 12 * s), (x + 18 * s, y - 8 * s), (x + 26 * s, y - 6 * s),
                  (x + 24 * s, y), (x - 16 * s, y))
    sk.occ(body)
    ln(sk, body, w=1.5, a=a)
    flick(sk, arc(x - 20 * s, y - 6 * s, 6 * s, 5 * s, 90, 270, 8), w=1.2, a=a)
    wash(sk, body, TERRA, 0.45)
    if lit:
        fl = smooth((x + 24 * s, y - 6 * s), (x + 20 * s, y - 16 * s), (x + 25 * s, y - 28 * s), (x + 29 * s, y - 16 * s),
                    (x + 24 * s, y - 6 * s))
        wash(sk, fl, OCHRE, 0.9)
        ln(sk, fl, w=1.0, a=0.7)
    return (x + 25 * s, y - 16 * s)


def lamp_stand(sk, x, y, h=150, a=0.9, lit=True):
    """a tall bronze lampstand with a lamp on top"""
    ln(sk, seg((x, y), (x, y - h)), w=2.4, a=a)
    for dx in (-18, 0, 18):
        flick(sk, seg((x, y - 20), (x + dx, y)), w=1.8, a=a)
    ln(sk, seg((x - 14, y - h), (x + 14, y - h)), w=2.0, a=a)
    return lamp_oil(sk, x - 4, y - h - 1, 0.9, a, lit)


def brazier(sk, x, y, s=1.0, a=0.9, lit=False):
    """a bronze brazier on three legs with charcoal in it (shot 053, 258)"""
    bowl = smooth((x - 60 * s, y - 70 * s), (x - 50 * s, y - 50 * s), (x, y - 42 * s), (x + 50 * s, y - 50 * s), (x + 60 * s, y - 70 * s))
    rim = np.vstack([bowl, [(x - 60 * s, y - 70 * s)]])
    sk.occ(rim)
    pen(sk, bowl, 2.4, a)
    ln(sk, seg((x - 62 * s, y - 70 * s), (x + 62 * s, y - 70 * s)), w=2.0, a=a)
    for dx in (-40, 0, 40):
        P = quad((x + dx * 0.8 * s, y - 46 * s), (x + dx * 1.1 * s, y - 20 * s), (x + dx * 1.2 * s, y))
        ln(sk, P, w=2.2, a=a)
        flick(sk, ell(x + dx * 1.2 * s, y - 2, 5 * s, 3 * s, 0, 8), w=1.2, a=a)
    rng = sk.rng
    for _ in range(9):
        cx = x + rng.uniform(-44, 44) * s
        sk.inkfill(ellpoly(cx, y - 72 * s - rng.uniform(0, 6) * s, 6 * s, 4 * s, 7), a=0.8, dur=0.1)
    wash(sk, rim, BRONZE, 0.5)
    if lit:
        wash(sk, rect(x - 50 * s, y - 90 * s, x + 50 * s, y - 70 * s), OCHRE, 0.6)


def fruit_bowl(sk, x, y, s=1.0, a=0.95):
    """a bowl of pomegranates and walnuts, drawn carefully and larger than usual (shot 052): crowned pomegranates,
    wrinkled walnuts. Pomegranates in a dull red-brown WINE wash (never the accent)."""
    bowl = smooth((x - 150 * s, y - 60 * s), (x - 120 * s, y - 10 * s), (x, y), (x + 120 * s, y - 10 * s), (x + 150 * s, y - 60 * s))
    rng = np.random.default_rng(4)
    fruits = []
    for (dx, dy, r, kind) in ((-80, -92, 46, 'p'), (10, -112, 52, 'p'), (92, -88, 42, 'p'), (-30, -60, 24, 'w'),
                              (40, -58, 22, 'w'), (-112, -62, 20, 'w'), (118, -60, 21, 'w')):
        cx, cy, rr = x + dx * s, y + dy * s, r * s
        if kind == 'p':
            P = np.vstack([arc(cx, cy, rr, rr * 0.95, -60, 240, 30), [(cx - rr * 0.25, cy - rr * 1.05), (cx - rr * 0.18, cy - rr * 1.25),
                           (cx - rr * 0.05, cy - rr * 1.1), (cx + rr * 0.08, cy - rr * 1.28), (cx + rr * 0.2, cy - rr * 1.08),
                           (cx + rr * 0.3, cy - rr * 1.22), (cx + rr * 0.5, cy - rr * 0.86)]])
            sk.occ(P)
            pen(sk, P, 2.6, a)
            flick(sk, arc(cx + rr * 0.2, cy - rr * 0.2, rr * 0.5, rr * 0.6, -40, 50, 8), w=1.1, a=0.5)
            wash(sk, P, WINE, 0.55)
            wash(sk, ellpoly(cx - rr * 0.35, cy - rr * 0.3, rr * 0.3, rr * 0.22, 12), CREAMW, 0.5, k=1)
        else:
            P = ellpoly(cx, cy, rr, rr * 0.85, 18)
            sk.occ(P)
            pen(sk, closed(P), 2.0, a)
            ln(sk, seg((cx - rr * 0.1, cy - rr * 0.85), (cx + rr * 0.05, cy + rr * 0.85)), w=1.2, a=0.8)
            for _ in range(4):
                qx = cx + rng.uniform(-0.6, 0.6) * rr
                flick(sk, wave(qx - rr * 0.2, qx + rr * 0.2, cy + rng.uniform(-0.5, 0.5) * rr, 2, 6), w=0.9, a=0.5)
            wash(sk, P, BRICK, 0.45)
        fruits.append((cx, cy, rr))
    body = np.vstack([bowl, [(x + 150 * s, y - 60 * s), (x - 150 * s, y - 60 * s)]])
    sk.occ(body)
    pen(sk, bowl, 2.8, a)
    ln(sk, arc(x, y - 60 * s, 150 * s, 14 * s, 180, 360, 24), w=1.6, a=a * 0.8)
    ln(sk, seg((x - 40 * s, y + 2), (x + 40 * s, y + 2)), w=2.2, a=a)
    wash(sk, body, BRONZE, 0.45)
    return dict(fruits=fruits, centre=(x, y - 70 * s))


def strongbox(sk, x, y, s=1.0, a=0.95, open_=False, empty=True):
    """an iron-bound wooden chest (shot 088): bands, studs, hasp; open_ shows the empty inside and the raised lid"""
    w, h = 170 * s, 110 * s
    B = rect(x - w / 2, y - h, x + w / 2, y)
    sk.occ(B)
    pen(sk, closed(B), 2.8, a)
    for f in (0.2, 0.8):
        xx = x - w / 2 + w * f
        ln(sk, seg((xx, y - h), (xx, y)), w=4.0, a=a * 0.8)
        for yy in np.linspace(y - h + 14, y - 12, 4):
            sk.inkfill(ellpoly(xx, yy, 3 * s, 3 * s, 6), a=0.8, dur=0.05)
    wash(sk, B, WOOD, 0.5)
    if open_:
        lid = np.array([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 + 10 * s, y - h - 70 * s), (x - w / 2 + 10 * s, y - h - 74 * s)])
        sk.occ(lid)
        pen(sk, closed(lid), 2.4, a)
        wash(sk, lid, WOOD, 0.4)
        inside = np.array([(x - w / 2 + 8, y - h + 2), (x + w / 2 - 8, y - h + 2), (x + w / 2 - 14, y - h + 30 * s),
                           (x - w / 2 + 14, y - h + 30 * s)])
        wash(sk, inside, DARK, 0.6, k=1)
    else:
        ln(sk, seg((x - w / 2, y - h + 24 * s), (x + w / 2, y - h + 24 * s)), w=1.8, a=a)
        ln(sk, closed(rect(x - 10 * s, y - h + 20 * s, x + 10 * s, y - h + 46 * s)), w=1.6, a=a)
        wash(sk, rect(x - w / 2, y - h, x + w / 2, y - h + 24 * s), IRON, 0.3, k=1)
    return dict(top=(x, y - h), box=B)


def couch(sk, x, y, w=300, s=1.0, a=0.9, col=WINE):
    """a dining couch (lectus): turned legs, mattress, a raised end"""
    h = 80 * s
    top = y - h
    mat = np.array([(x - w / 2, top), (x + w / 2, top), (x + w / 2, top + 22 * s), (x - w / 2, top + 22 * s)])
    sk.occ(mat)
    pen(sk, closed(mat), 2.2, a)
    wash(sk, mat, col, 0.42)
    end = smooth((x - w / 2, top), (x - w / 2 - 14 * s, top - 40 * s), (x - w / 2 + 16 * s, top - 52 * s))
    ln(sk, end, w=2.4, a=a)
    for xx in (x - w / 2 + 20, x + w / 2 - 20):
        P = np.array([(xx - 5, top + 22 * s), (xx - 8, y - 30 * s), (xx - 3, y - 18 * s), (xx - 6, y), (xx + 6, y),
                      (xx + 3, y - 18 * s), (xx + 8, y - 30 * s), (xx + 5, top + 22 * s)])
        sk.occ(P)
        ln(sk, P, w=1.6, a=a)
        wash(sk, P, BRONZE, 0.4)
    return dict(seat=(x, top), head=(x - w / 2 + 30, top))


def bed(sk, x, y, w=320, s=1.0, a=0.9):
    top = y - 70 * s
    P = rect(x - w / 2, top, x + w / 2, top + 26 * s)
    sk.occ(P)
    pen(sk, closed(P), 2.2, a)
    wash(sk, P, LINEN, 0.45)
    for xx in (x - w / 2 + 14, x + w / 2 - 14):
        ln(sk, seg((xx, top + 26 * s), (xx, y)), w=3.0, a=a)
    pil = ellpoly(x - w / 2 + 44, top - 6, 36, 14, 16)
    sk.occ(pil)
    ln(sk, closed(pil), w=1.6, a=a)
    wash(sk, pil, CREAMW, 0.5)
    return dict(top=(x, top), head=(x - w / 2 + 44, top - 6))


def bench(sk, x, y, w=260, h=60, a=0.9, col=STONE):
    P = rect(x - w / 2, y - h, x + w / 2, y - h + 16)
    sk.occ(P)
    pen(sk, closed(P), 2.4, a)
    for xx in (x - w / 2 + 24, x + w / 2 - 24):
        Q = rect(xx - 10, y - h + 16, xx + 10, y)
        sk.occ(Q)
        ln(sk, closed(Q), w=1.8, a=a)
        wash(sk, Q, col, 0.4)
    wash(sk, P, col, 0.4)
    return dict(seat=(x, y - h))


def table(sk, x, y, w=220, h=110, a=0.9, round_=False):
    top = y - h
    if round_:
        P = ellpoly(x, top, w / 2, 14, 24)
        sk.occ(P)
        pen(sk, closed(P), 2.2, a)
        ln(sk, seg((x, top + 14), (x, y)), w=4.0, a=a)
        for dx in (-30, 30):
            flick(sk, seg((x, y - 20), (x + dx, y)), w=2.2, a=a)
        wash(sk, P, WOOD, 0.45)
    else:
        P = rect(x - w / 2, top, x + w / 2, top + 12)
        sk.occ(P)
        pen(sk, closed(P), 2.2, a)
        for xx in (x - w / 2 + 12, x + w / 2 - 12):
            ln(sk, seg((xx, top + 12), (xx, y)), w=3.0, a=a)
        wash(sk, P, WOOD, 0.45)
    return dict(top=(x, top))


def scroll_prop(sk, x, y, w=200, s=1.0, a=0.9, open_=True, lines=5, seed=0):
    """a papyrus roll: open (two rolled ends with written columns between) or rolled with a tag"""
    rng = np.random.default_rng(seed)
    if open_:
        h = 90 * s
        sheet_ = rect(x - w / 2, y - h, x + w / 2, y)
        sk.occ(sheet_)
        ln(sk, seg((x - w / 2, y - h), (x + w / 2, y - h)), w=1.4, a=a)
        ln(sk, seg((x - w / 2, y), (x + w / 2, y)), w=1.4, a=a)
        for xe in (x - w / 2, x + w / 2):
            R_ = ellpoly(xe, y - h / 2, 12 * s, h / 2 + 4, 16)
            sk.occ(R_)
            pen(sk, closed(R_), 2.2, a)
            wash(sk, R_, OCHRE, 0.45)
        for k in range(lines):
            yy = y - h + 16 * s + k * (h - 26 * s) / max(1, lines - 1)
            xa = x - w / 2 + 22
            while xa < x + w / 2 - 30:
                L = rng.uniform(14, 34) * s
                flick(sk, seg((xa, yy), (min(x + w / 2 - 24, xa + L), yy + rng.uniform(-0.6, 0.6))), w=1.1, a=0.65)
                xa += L + 6
        wash(sk, sheet_, CREAMW, 0.55)
        return dict(sheet=sheet_, lines=[(x - w / 2 + 22, y - h + 16 * s + k * (h - 26 * s) / max(1, lines - 1), x + w / 2 - 24)
                                         for k in range(lines)])
    R_ = rect(x - w / 2, y - 22 * s, x + w / 2, y)
    sk.occ(R_)
    pen(sk, closed(R_), 2.2, a)
    ln(sk, ell(x + w / 2, y - 11 * s, 6 * s, 11 * s, 0, 12), w=1.4, a=a)
    wash(sk, R_, OCHRE, 0.4)
    return dict(sheet=R_)


def tablet_prop(sk, x, y, s=1.0, a=0.95, written=0.6, stylus=False, seed=1, ang=0.0):
    """a wax tablet: a wooden frame round a dark wax field with scratched lines (written = share filled)"""
    rng = np.random.default_rng(seed)
    w, h = 220 * s, 150 * s
    out = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    inn = rect(x - w / 2 + 16 * s, y - h / 2 + 16 * s, x + w / 2 - 16 * s, y + h / 2 - 16 * s)
    if ang:
        out, inn = rot(out, (x, y), ang), rot(inn, (x, y), ang)
    sk.occ(out)
    pen(sk, closed(out), 2.6, a)
    ln(sk, closed(inn), w=1.6, a=a)
    wash(sk, out, WOOD, 0.45)
    wash(sk, inn, DARK, 0.45, k=1)
    rows = 6
    lines = []
    for k in range(rows):
        yy = y - h / 2 + 30 * s + k * 18 * s
        xe = x - w / 2 + 26 * s + (w - 52 * s) * (1.0 if (k + 1) / rows <= written else max(0.0, written * rows - k))
        if xe <= x - w / 2 + 30 * s:
            break
        xa = x - w / 2 + 26 * s
        while xa < xe:
            L = rng.uniform(8, 22) * s
            q = seg((xa, yy), (min(xe, xa + L), yy + rng.uniform(-0.6, 0.6)), 3)
            if ang:
                q = rot(q, (x, y), ang)
            sk.items.append(('s', q, 1.4, 0.8, sk.layer, sk.t, 0.05))
            sk.t += 0.012
            xa += L + 5 * s
        lines.append((x - w / 2 + 26 * s, yy, xe))
    if stylus:
        P = seg((x + w / 2 + 10, y + h / 2), (x + w / 2 + 100 * s, y - h / 2 + 10))
        ln(sk, P, w=3.0, a=a)
    return dict(field=inn, lines=lines, end=(lines[-1][2], lines[-1][1]) if lines else (x, y))


def cart(sk, x, y, s=1.0, a=0.9, f=1, wheel_rot=0.0):
    """a two-wheeled cart (side view), shafts toward +x*f"""
    r = 46 * s
    c = (x, y - r)
    W_ = ellpoly(c[0], c[1], r, r, 28)
    sk.occ(W_)
    pen(sk, closed(W_), 2.6, a)
    for k in range(6):
        ang = wheel_rot + k * math.pi / 3
        flick(sk, seg(c, (c[0] + math.cos(ang) * r, c[1] + math.sin(ang) * r)), w=1.4, a=a)
    bed_ = rect(x - 110 * s, y - r - 46 * s, x + 90 * s, y - r - 14 * s)
    sk.occ(bed_)
    pen(sk, closed(bed_), 2.4, a)
    ln(sk, seg((x + 90 * s * f if f > 0 else x - 110 * s, y - r - 22 * s), (x + 220 * s * f, y - r - 4 * s)), w=2.2, a=a)
    wash(sk, bed_, WOOD, 0.45)
    wash(sk, W_, WOOD, 0.3)
    return dict(hub=c)


def tomb_front(sk, x, y, w=150, h=200, kind='altar', a=0.9, seed=0):
    """a tomb beside the road outside the gate: 'altar' (a block with a cornice), 'exedra' (a curved bench),
    'aedicula' (a small temple front)"""
    rng = np.random.default_rng(seed)
    if kind == 'exedra':
        P = np.vstack([[(x - w / 2, y)], arc(x, y - h * 0.2, w / 2, h * 0.5, 180, 360, 20), [(x + w / 2, y)]])
        sk.occ(np.vstack([P, [(x - w / 2, y)]]))
        pen(sk, P, 2.4, a)
        ln(sk, seg((x - w / 2 + 10, y - h * 0.18), (x + w / 2 - 10, y - h * 0.18)), w=1.6, a=a)
        wash(sk, P, STONE, 0.4)
        return P
    base = rect(x - w / 2, y - h * 0.18, x + w / 2, y)
    body = rect(x - w * 0.4, y - h * 0.8, x + w * 0.4, y - h * 0.18)
    corn = rect(x - w * 0.47, y - h * 0.9, x + w * 0.47, y - h * 0.8)
    for P in (base, body, corn):
        sk.occ(P)
    for P in (base, body, corn):
        pen(sk, closed(P), 2.2, a)
    if kind == 'aedicula':
        tri = np.array([(x - w * 0.47, y - h * 0.9), (x, y - h * 1.08), (x + w * 0.47, y - h * 0.9)])
        sk.occ(tri)
        pen(sk, tri, 2.2, a)
        wash(sk, tri, STONE, 0.35)
    else:
        for sg in (-1, 1):
            flick(sk, ell(x + sg * w * 0.38, y - h * 0.95, 9, 9, 0, 10), w=1.4, a=a)
    # a blank inscription panel (ruled strokes, no real name)
    ln(sk, closed(rect(x - w * 0.28, y - h * 0.66, x + w * 0.28, y - h * 0.42)), w=1.3, a=a * 0.8)
    for k in range(3):
        yy = y - h * 0.62 + k * h * 0.06
        flick(sk, seg((x - w * 0.22, yy), (x + w * (0.22 - 0.06 * k), yy)), w=1.0, a=0.5)
    for P in (base, body, corn):
        wash(sk, P, STONE, 0.4)
    wash(sk, rect(x + w * 0.15, y - h * 0.8, x + w * 0.4, y - h * 0.18), UMBERW, 0.2, k=1)
    return body


def sailcloth(sk, x, y, w=300, a=0.85):
    """a sail spread on the sand (shot 207)"""
    P = np.array([(x - w / 2, y + 6), (x + w / 2, y + 2), (x + w / 2 - 20, y - 22), (x - w / 2 + 16, y - 18)])
    sk.occ(P)
    ln(sk, closed(P), w=1.8, a=a)
    for k in range(1, 5):
        flick(sk, seg((x - w / 2 + w * k / 5, y + 4), (x - w / 2 + w * k / 5 + 6, y - 19)), w=0.9, a=0.4)
    wash(sk, P, LINEN, 0.5)
    return P


def stepping_stones(sk, x, y, n=3, a=0.9, w=56, gap=70):
    out = []
    for k in range(n):
        xx = x + (k - (n - 1) / 2) * gap
        P = smooth((xx - w / 2, y), (xx - w / 2 + 6, y - 26), (xx + w / 2 - 6, y - 28), (xx + w / 2, y))
        sk.occ(np.vstack([P, [(xx - w / 2, y)]]))
        pen(sk, P, 2.4, a)
        wash(sk, np.vstack([P, [(xx - w / 2, y)]]), STONE, 0.5)
        out.append((xx, y - 28))
    return out


def lamp_glow(sk, x, y, r=110, a=0.85):
    """the light round a lit lamp at night: GLOW washes on three layers for a soft falloff"""
    L = sk.layer
    for k, (rr, aa) in enumerate(((r, a * 0.7), (r * 0.6, a * 0.8), (r * 0.3, a))):
        sk.on(L + k * 0.01)
        sk.glow(ellpoly(x, y, rr, rr * 0.9, 24), a=aa, dur=0.6)
    sk.on(L)




# =================================================================== shared pieces of the bay
def cone_profile(cx, base_y, half_w, h, flat=0.08, n=40, seed=0, burnt=False):
    """the mountain of 79: ONE broad cone with gently concave flanks and a small flat top (Strabo); points left to
    right along the skyline"""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-1, 1, n)
    ax = np.abs(xs)
    prof = np.where(ax < flat, 1.0, 1.0 - np.clip((ax - flat) / (1 - flat), 0, 1) ** 0.72)
    prof = prof - 0.04 * np.sin(xs * 9 + seed) * (1 - ax) * (0.5 if not burnt else 1.4)
    ys = base_y - h * np.clip(prof, 0, 1) + rng.normal(0, 0.6, n)
    return np.stack([cx + xs * half_w, ys], 1)


def flank_shade(cone, base_y, k=0.45):
    """the shaded right flank of a cone as a tapering sliver (no vertical edge under the summit)"""
    n = len(cone)
    R_ = cone[n // 2:]
    top = R_[0]
    inner = np.stack([top[0] + (R_[:, 0] - top[0]) * k, R_[:, 1] + (base_y - R_[:, 1]) * 0.0], 1)
    inner[:, 1] = top[1] + (R_[:, 1] - top[1]) * 0.0 + (base_y - top[1]) * np.linspace(0, 1, len(R_))
    return np.vstack([R_, inner[::-1]])


def far_shore(sk, R, x0, x1, y_hor, mx, half_w=300, h=110, a=0.85, green=True, tod='noon', seed=0, haze=0.0,
              layer=1):
    """the far shore of the bay seen from Misenum: a low coast line with the one mountain (summit near (mx, y_hor-h)).
    Returns the summit (x, y) and the skyline points."""
    sk_ = R.L(layer)
    rng = np.random.default_rng(seed)
    # low coastal hills each side of the cone
    left = smooth((x0 - 20, y_hor - 6), (mx - half_w * 1.4, y_hor - 14), (mx - half_w * 1.05, y_hor - 10))
    right = smooth((mx + half_w * 1.05, y_hor - 9), (mx + half_w * 1.7, y_hor - 22), (mx + half_w * 2.2, y_hor - 30),
                   (x1 + 20, y_hor - 12))
    cone = cone_profile(mx, y_hor - 4, half_w, h, seed=seed)
    sky_ = np.vstack([left, cone, right])
    body = np.vstack([sky_, [(x1 + 20, y_hor + 2), (x0 - 20, y_hor + 2)]])
    sk_.occ(body)
    pen(sk_, cone, 2.6, a)
    ln(sk_, left, w=1.6, a=a * 0.7)
    ln(sk_, right, w=1.6, a=a * 0.7)
    # slope hatching on the shaded right flank
    for i in range(len(cone) // 2 + 2, len(cone) - 2, 2):
        x, y = cone[i]
        L = rng.uniform(10, 26)
        flick(sk_, seg((x - 2, y + 4), (x - 2 - L * 0.45, y + 4 + L)), w=1.0, a=0.4 * a)
    col = VINE if (green and tod in ('noon',)) else OLIVE
    wash(sk_, body, col, 0.34 if green else 0.3)
    wash(sk_, flank_shade(cone, y_hor), OLIVE, 0.2, k=1)
    if haze > 0:
        wash(sk_, body, SKYW, haze, k=2)
    top = cone[len(cone) // 2]
    return dict(summit=(float(top[0]), float(top[1])), skyline=sky_, cone=cone)


def _parapet(sk, R, x0, x1, top, bot, floor_y, a=0.95, balusters=True, seed=0):
    """the terrace parapet: a coping slab over a balustrade, the terrace floor in front"""
    sk_ = R.L(5)
    rng = np.random.default_rng(seed)
    cop = rect(x0 - 30, top, x1 + 30, top + 34)
    wallr = rect(x0 - 30, top + 34, x1 + 30, bot)
    sk_.occ(cop)
    sk_.occ(wallr)
    pen(sk_, seg((x0 - 30, top), (x1 + 30, top)), 3.4, a)
    pen(sk_, seg((x0 - 30, top + 34), (x1 + 30, top + 34)), 2.6, a)
    pen(sk_, seg((x0 - 30, bot), (x1 + 30, bot)), 2.4, a)
    if balusters:
        x = x0 + 30
        while x < x1:
            P = smooth((x - 12, bot), (x - 18, bot - 30), (x - 9, bot - (bot - top - 34) * 0.55), (x - 15, top + 40))
            Q = P.copy()
            Q[:, 0] = 2 * x - Q[:, 0]
            ln(sk_, P, w=1.6, a=a * 0.85)
            ln(sk_, Q, w=1.6, a=a * 0.85)
            body = np.vstack([P, Q[::-1]])
            wash(sk_, body, STONE, 0.3)
            x += 74
    else:
        # a solid wall with stone joints
        for k in range(1, 4):
            yy = top + 34 + (bot - top - 34) * k / 4
            flick(sk_, seg((x0 - 30, yy), (x1 + 30, yy)), w=0.9, a=0.35)
    wash(sk_, cop, STONE, 0.5)
    wash(sk_, wallr, STONE, 0.22, k=1)
    # joints in the coping
    x = x0 + rng.uniform(60, 160)
    while x < x1:
        flick(sk_, seg((x, top + 2), (x, top + 32)), w=1.2, a=0.6)
        x += rng.uniform(200, 320)
    # the floor: big stone flags in perspective
    sk2 = R.L(4)
    fl = rect(x0 - 30, bot, x1 + 30, 1100)
    sk2.occ(fl)
    for k in range(4):
        yy = bot + (1100 - bot) * (k + 1) ** 1.6 / 4 ** 1.6
        flick(sk2, seg((x0 - 30, yy), (x1 + 30, yy)), w=1.0 + 0.3 * k, a=0.45)
    cx = (x0 + x1) / 2
    for dx in np.linspace(-1.2, 1.2, 9):
        flick(sk2, seg((cx + dx * 500, bot), (cx + dx * 1100, 1100)), w=1.0, a=0.35)
    wash(sk2, fl, STONE, 0.28)
    return dict(top=top, bot=bot)


# =================================================================== S1 Misenum (noon .. evening)
def set_misenum(sk, variant='terrace', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None,
                tod='noon', ash=0.0, pale=False, seed=11, ink_from=0.0, column_room=True):
    """S1 Misenum: the villa terrace and parapet over the bay, colonnade, upper platform, house door, harbour.
      'terrace'   OPENING FRAME: the parapet across the lower third, open water, the far shore with one low mountain.
                  anchors: summit (column base), stand_l/stand_c/stand_r (feet points behind the parapet, figures from
                  behind, s ~ 2.2), parapet_top, horizon, sightline (from terrace to the far shore)
      'steps'     the terrace edge with a flight of steps down to the left; the harbour below; anchors steps[k], top,
                  bottom, run (path of the small figures to the harbour)
      'colonnade' a sunny colonnade, columns with four vignette bays (couch in the sun, plunge bath, tray, table of
                  scrolls); width 2600 recommended; anchors bays[k] (x, floor y), reader (seat in the last bay)
      'upper'     a flight of steps rising away to a higher platform with a rail, the bay opening beyond; anchors
                  steps[k] (figure feet going up, smaller as they rise), rail, summit
      'door'      the house door on a path: anchors door, sill, path (runner coming up), step (where tablets lie)
      'harbour'   the quay, slipways with hulls, the small fast boat at the quay; anchors quay_y, boat, slips[k], summit
      'table'     the boy's small table on the terrace in the foreground (scroll, wax tablet, stylus), the bay and the
                  mountain over its top edge; anchors tablet, scroll, summit
    tod: 'noon' (default), 'grey', 'dusk'. Leave the sky clear above the summit: fx.column draws the cloud."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    sk_ = R.L(0)
    if variant == 'terrace':
        yh = 560
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.66, half_w=250, h=96, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 780, a=0.7, wa=0.3)
        # a far headland at the left edge (Misenum's own coast) to frame the water
        ridge(R.L(3), [(x0 - 40, 610), (x0 + 90, 602), (x0 + 210, 618), (x0 + 330, 650), (x0 + 420, 700)], col=OLIVE, wa=0.3, base=800, shade=0.3)
        for k, (bx, by) in enumerate(((x0 + 70, 606), (x0 + 150, 606))):
            cypress(R.L(3), bx, by + 6, h=70 + 20 * k, wa=0.4)
        # a small sail far out on the bay
        sl_ = R.L(2)
        sx = x0 + width * 0.34
        ln(sl_, smooth((sx, 600), (sx + 10, 580), (sx + 4, 556)), w=1.4)
        wash(sl_, np.array([(sx, 600), (sx + 10, 580), (sx + 4, 556), (sx - 2, 600)]), LINEN, 0.5)
        flick(sl_, seg((sx - 16, 602), (sx + 18, 602)), w=1.6)
        par = _parapet(sk, R, x0, X1, 760, 905, 905, seed=seed)
        # a potted shrub and a column base at the right edge (the villa)
        column_ion(R.L(6), X1 - 110, 905, 960, r=48, wa=0.38)
        for px in (x0 + width * 0.12,):
            jar(R.L(7), px, 1020, r=70, h=110, wa=0.45)
            for k in range(7):
                bush(R.L(7), px - 60 + k * 20, 905 - (k % 2) * 16, r=34, wa=0.45)
        an.update(summit=fs['summit'], horizon=yh, parapet_top=760, floor=905,
                  stand_l=(x0 + width * 0.3, 1060), stand_c=(x0 + width * 0.45, 1070), stand_r=(x0 + width * 0.62, 1065),
                  sightline=[(x0 + width * 0.42, 700), fs['summit']])
        an['ground'] = lambda x: 1062.0
    elif variant == 'table':
        yh = 470
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.7, half_w=210, h=80, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 640, a=0.65, wa=0.3)
        _parapet(sk, R, x0, X1, 630, 720, 720, balusters=False, seed=seed)
        # the table top, close, filling the lower part
        s2 = R.L(7)
        top = np.array([(x0 - 40, 820), (X1 + 40, 800), (X1 + 40, 1100), (x0 - 40, 1100)])
        s2.occ(top)
        pen(s2, seg((x0 - 40, 820), (X1 + 40, 800)), 3.2)
        for k in range(5):
            flick(s2, seg((x0 - 40, 860 + 50 * k), (X1 + 40, 842 + 50 * k)), w=0.9, a=0.3)
        wash(s2, top, WOOD, 0.4)
        s3 = R.L(8)
        sc = scroll_prop(s3, x0 + width * 0.36, 930, w=560, s=1.5, lines=5, seed=seed)
        tb = tablet_prop(s3, x0 + width * 0.74, 960, s=1.1, written=0.5, seed=seed, ang=-0.06)
        ln(s3, seg((x0 + width * 0.74 + 140, 1020), (x0 + width * 0.74 + 250, 900)), w=3.2)     # the stylus
        an.update(summit=fs['summit'], horizon=yh, tablet=(x0 + width * 0.74, 960), scroll=(x0 + width * 0.36, 880),
                  tablet_end=tb['end'], table_y=810)
        an['ground'] = lambda x: 1062.0
    elif variant == 'steps':
        yh = 430
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.78, half_w=180, h=70, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 820, a=0.6, wa=0.3)
        # harbour basin lower left: a mole and small hulls
        hb = R.L(3)
        mole = smooth((x0 - 20, 700), (x0 + 300, 690), (x0 + 520, 720), (x0 + 600, 760))
        pen(hb, mole, 2.4)
        wash(hb, np.vstack([mole, [(x0 + 600, 790), (x0 - 20, 790)]]), STONE, 0.4)
        for k in range(5):
            hx = x0 + 120 + k * 95
            hull = smooth((hx - 34, 760), (hx - 26, 774), (hx + 26, 774), (hx + 40, 756))
            pen(hb, hull, 1.8)
            flick(hb, seg((hx, 762), (hx, 712)), w=1.2)
            wash(hb, np.vstack([hull, [(hx - 34, 760)]]), HULL, 0.5)
        gd = R.L(4)
        gr = rect(x0 - 30, 800, X1 + 30, 1100)
        gd.occ(gr)
        ln(gd, wave(x0 - 30, x0 + width * 0.5, 800, 3, 120), w=1.4, a=0.6)
        wash(gd, gr, SAGE, 0.32)
        for k in range(14):
            bush(gd, x0 + 40 + k * 70, 840 + (k % 3) * 18, r=26, wa=0.3)
        # terrace (upper right) and the steps descending left
        tr = R.L(5)
        terr = np.array([(x0 + width * 0.52, 640), (X1 + 30, 640), (X1 + 30, 700), (x0 + width * 0.52 + 300, 700)])
        tr.occ(terr)
        pen(tr, seg((x0 + width * 0.52, 640), (X1 + 30, 640)), 3.0)
        wash(tr, terr, STONE, 0.3)
        st = []
        n = 9
        for k in range(n + 1):
            f = k / n
            xa = x0 + width * (0.52 - 0.42 * f)
            ya = 640 + 330 * f
            xb = xa + 260 - 60 * f
            st.append(((xa + xb) / 2, ya))
            pen(tr, seg((xa, ya), (xb, ya)), 2.0 + 0.6 * f, 0.9)
            if k < n:
                flick(tr, seg((xa, ya), (xa - 47, ya + 37)), w=1.4)
        wallp = np.array([(x0 + width * 0.52 + 260, 640), (x0 + width * 0.1 + 200, 970), (x0 + width * 0.1 + 200, 1100),
                          (X1 + 30, 1100), (X1 + 30, 640)])
        tr.occ(wallp)
        pen(tr, seg((x0 + width * 0.52 + 260, 640), (x0 + width * 0.1 + 200, 970)), 2.4)
        wash(tr, wallp, STONE, 0.3, k=2)
        for k in range(1, 6):
            flick(tr, seg((x0 + width * 0.52 + 260 - 62 * k, 640 + 66 * k), (X1 + 30, 640 + 66 * k)), w=0.9, a=0.3)
        ln(tr, seg((x0 + width * 0.52 + 300, 700), (X1 + 30, 700)), w=1.6, a=0.7)
        wash(tr, np.array([(x0 + width * 0.52, 640), (x0 + width * 0.52 + 260, 640), (x0 + width * 0.1 + 200, 970),
                           (x0 + width * 0.1, 970)]), STONE, 0.42, k=1)
        an.update(summit=fs['summit'], horizon=yh, steps=st, top=st[0], bottom=st[-1],
                  run=[st[-1], (x0 + 520, 900), (x0 + 360, 800)])
        an['ground'] = lambda x: 1000.0
    elif variant == 'colonnade':
        floor = 900
        sky_light(sk, R, x0, X1, 0, 620, tod, an)
        # the garden beyond: a low hedge and the sea far behind
        sea(R.L(1), x0, X1, 600, 700, a=0.5, wa=0.25)
        bk = R.L(2)
        for x in np.arange(x0 + 40, X1, 160):
            bush(bk, x + sk.rng.uniform(-30, 30), 720, r=60, wa=0.35)
        # back wall of the portico with a painted dado
        wl = R.L(3)
        wall_block(wl, x0 - 20, 330, X1 + 20, floor, col=PLASTER, wa=0.3)
        n = max(5, int(width / 420))
        xs = np.linspace(x0 + 160, X1 - 160, n)
        bays = []
        for i in range(n - 1):
            cx = (xs[i] + xs[i + 1]) / 2
            bays.append((cx, floor))
            # each bay has a pale garden opening (the light) in the back wall
            wash(wl, rect(xs[i] + 50, 380, xs[i + 1] - 50, floor - 120), SKYW, 0.45, k=2)
            ln(wl, closed(rect(xs[i] + 50, 380, xs[i + 1] - 50, floor - 120)), w=1.6, a=0.7)
        roof = R.L(4)
        ent = rect(x0 - 20, 230, X1 + 20, 300)
        roof.occ(ent)
        pen(roof, seg((x0 - 20, 300), (X1 + 20, 300)), 3.0)
        pen(roof, seg((x0 - 20, 230), (X1 + 20, 230)), 2.6)
        wash(roof, ent, STONE, 0.4)
        tiles(roof, x0 - 20, X1 + 20, 230, h=40)
        cl = R.L(6)
        for x in xs:
            column_ion(cl, x, floor, floor - 300, r=24)
        fl = R.L(5)
        frect = rect(x0 - 20, floor, X1 + 20, 1100)
        fl.occ(frect)
        pen(fl, seg((x0 - 20, floor), (X1 + 20, floor)), 2.6)
        wash(fl, frect, STONE, 0.3)
        wash(fl, rect(x0 - 20, floor, X1 + 20, 1100), OCHRE, 0.12, k=1)
        # vignettes: a couch in the sun, a plunge bath, a tray, a table of scrolls
        vg = R.L(7)
        kinds = ['couch', 'bath', 'tray', 'scrolls']
        for i, (bx, by) in enumerate(bays[:4]):
            k = kinds[i % 4]
            if k == 'couch':
                couch(vg, bx, by, w=230, col=LINEN)
                soft = ellpoly(bx, by - 120, 160, 120, 20)
                wash(vg, soft, OCHRE, 0.18, k=2)
            elif k == 'bath':
                P = np.array([(bx - 140, by), (bx + 140, by), (bx + 110, by + 40), (bx - 110, by + 40)])
                vg.occ(P)
                pen(vg, closed(P), 2.2)
                for j in range(3):
                    flick(vg, wave(bx - 100, bx + 100, by + 14 + 8 * j, 2, 30), w=1.0, a=0.5)
                wash(vg, P, SEA, 0.45)
            elif k == 'tray':
                table(vg, bx, by, w=150, h=95, round_=True)
                for dx in (-30, 6, 36):
                    jar(vg, bx + dx, by - 96, r=10, h=24, wa=0.5)
            else:
                table(vg, bx, by, w=220, h=105)
                for j in range(4):
                    scroll_prop(vg, bx - 60 + j * 40, by - 106 - (j % 2) * 18, w=60, s=0.8, open_=False)
        an.update(bays=bays, reader=(bays[min(3, len(bays) - 1)][0] + 70, floor), floor=floor,
                  columns=[(float(x), floor) for x in xs])
        an['ground'] = lambda x: float(floor + 60)
    elif variant == 'upper':
        yh = 470
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.6, half_w=230, h=88, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 640, a=0.6, wa=0.3)
        # the upper platform's rail across the middle, the flight rising to it from the bottom of the frame
        rl = R.L(4)
        plat = rect(x0 - 30, 620, X1 + 30, 700)
        rl.occ(plat)
        pen(rl, seg((x0 - 30, 620), (X1 + 30, 620)), 2.6)
        wash(rl, plat, STONE, 0.35)
        for x in np.arange(x0 + 20, X1, 90):
            ln(rl, seg((x, 620), (x, 560)), w=1.6, a=0.8)
        pen(rl, seg((x0 - 30, 560), (X1 + 30, 560)), 2.6)
        cx = x0 + width * 0.5
        stp = R.L(6)
        steps_ = []
        n = 8
        for k in range(n):
            f = k / (n - 1)
            y = 1080 - 380 * f ** 0.9
            hw = 420 - 260 * f
            P = rect(cx - hw, y - 380 / n * 0.9, cx + hw, y)
            stp.occ(P)
            pen(stp, seg((cx - hw, y), (cx + hw, y)), 2.6 - f)
            wash(stp, P, STONE, 0.3 + 0.1 * (k % 2))
            steps_.append((cx, y - 8))
        for sg in (-1, 1):
            side = np.array([(cx + sg * 430, 1100), (cx + sg * 160, 700), (cx + sg * 1200, 700), (cx + sg * 1200, 1100)])
            stp.occ(side)
            pen(stp, seg((cx + sg * 430, 1090), (cx + sg * 160, 700)), 2.6)
            ln(stp, seg((cx + sg * 160, 700), (cx + sg * 1200, 700)), w=2.0)
            wash(stp, side, STONE, 0.38, k=3)
            for k in range(1, 5):
                flick(stp, seg((cx + sg * (160 + 67 * k), 700 + 95 * k), (cx + sg * 1200, 700 + 95 * k)), w=0.9, a=0.3)
        an.update(summit=fs['summit'], horizon=yh, steps=steps_, rail=(cx, 620))
        an['ground'] = lambda x: 1060.0
    elif variant == 'door':
        sky_light(sk, R, x0, X1, 0, 600, tod, an)
        # a garden slope with a path winding up from the lower left to the door at right
        bg = R.L(1)
        ridge(bg, [(x0 - 20, 560), (x0 + width * 0.3, 520), (x0 + width * 0.6, 545), (X1 + 20, 500)], col=OLIVE, wa=0.25,
              base=1100, shade=0.2)
        for x in (x0 + 180, x0 + 420, x0 + 700):
            cypress(R.L(2), x, 640, h=300)
        hs = R.L(4)
        wall_block(hs, x0 + width * 0.55, 260, X1 + 40, 900, col=PLASTER, wa=0.45)
        tiles(hs, x0 + width * 0.55, X1 + 40, 260, h=40)
        d = door(hs, x0 + width * 0.74, 880, w2=80, h=300, open_=False)
        # the step in front of the door (tablets go here)
        stp = R.L(5)
        st = rect(x0 + width * 0.74 - 150, 880, x0 + width * 0.74 + 150, 920)
        stp.occ(st)
        pen(stp, closed(st), 2.2)
        wash(stp, st, STONE, 0.45)
        # the path
        pth = R.L(3)
        L_ = smooth((x0 + 60, 1100), (x0 + width * 0.25, 1000), (x0 + width * 0.42, 960), (x0 + width * 0.62, 925), n=60)
        R_ = smooth((x0 + 360, 1100), (x0 + width * 0.32, 1030), (x0 + width * 0.48, 985), (x0 + width * 0.66, 935), n=60)
        ln(pth, L_, w=2.0)
        ln(pth, R_, w=2.0)
        wash(pth, np.vstack([L_, R_[::-1]]), OCHRE, 0.25)
        wash(pth, rect(x0 - 20, 560, X1 + 20, 1100), SAGE, 0.25)
        mid = (L_ + R_) / 2
        an.update(door=d['sill'], sill=(x0 + width * 0.74, 880), step=(x0 + width * 0.74, 880), path=mid)
        an['ground'] = lambda x: float(np.interp(x, mid[:, 0], mid[:, 1])) if x < mid[-1][0] else 900.0
    elif variant == 'harbour':
        yh = 450
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.7, half_w=200, h=76, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 860, a=0.6, wa=0.32)
        # slipways along the left: sloping ramps with big hulls drawn up, roofs over some
        sl = R.L(3)
        slips = []
        for k in range(4):
            bx = x0 + 120 + k * 230
            ramp = np.array([(bx - 90, 640), (bx + 90, 640), (bx + 120, 820), (bx - 60, 820)])
            sl.occ(ramp)
            ln(sl, closed(ramp), w=1.6)
            wash(sl, ramp, STONE, 0.35)
            roof_pitch(sl, bx - 90, bx + 90, 520, 60, wa=0.35)
            for xx in (bx - 90, bx + 90):
                ln(sl, seg((xx, 520), (xx, 640)), w=2.0)
            slips.append((bx + 15, 730))
        # the quay across the foreground
        q = R.L(6)
        quay = rect(x0 - 30, 900, X1 + 30, 1100)
        q.occ(quay)
        pen(q, seg((x0 - 30, 900), (X1 + 30, 900)), 3.2)
        for x in np.arange(x0 + 40, X1, 150):
            flick(q, seg((x, 900), (x - 10, 1100)), w=1.2, a=0.5)
        wash(q, quay, STONE, 0.42)
        for x in (x0 + width * 0.45, x0 + width * 0.8):
            post = rect(x - 14, 860, x + 14, 905)
            q.occ(post)
            pen(q, closed(post), 2.2)
            wash(q, post, WOOD, 0.5)
        an.update(summit=fs['summit'], horizon=yh, quay_y=900, slips=slips, boat=(x0 + width * 0.6, 905))
        an['ground'] = lambda x: 1000.0
    else:
        raise ValueError(variant)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S5 the mountain
def set_mountain(sk, variant='long', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
                 ash=0.0, pale=False, seed=21, ink_from=0.0, burnt=False):
    """S5 the mountain. The column itself is fx.column (put its base at an['summit']).
      'long'        from Misenum across the bay: a low horizon, the far shore with the cone; huge sky for the column
      'ridges'      three or four overlapping ridges in haze; the column rises from somewhere among them (shot 062);
                    anchors summit (behind the second ridge)
      'green'       the single broad cone close, green wash to the top, woods as soft stipple (shot 042)
      'street_end'  the cone seen over Pompeii's rooftops from the street's end (shot 042 framing)
      'vines'       the lower slopes: vine rows in long strokes, pickers' places, a wine jar in the foreground (043);
                    anchors pickers [(x, y)], jar
      'summit'      Strabo's summit: a flat barren grey top, pitted sooty rocks 'as if eaten by fire' (045-047);
                    anchors hollow (where the ember spark goes)
      'slope'       the slope the surge comes down: a gully, a field wall, a vineyard (171, 167); anchors gully (path
                    down the slope, top to bottom), wall
    tod: noon | grey | dusk | night | black | dawn. burnt=True: the flanks grey (after the eruption)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    rng = np.random.default_rng(seed)
    green = tod in ('noon',) and not burnt
    if variant == 'long':
        yh = 760
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.42, half_w=330, h=130, tod=tod, seed=seed, green=green)
        sea(R.L(2), x0, X1, yh, 1100, a=0.65, wa=0.3)
        an.update(summit=fs['summit'], horizon=yh)
    elif variant == 'ridges':
        yh = 760
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        sea(R.L(4), x0, X1, yh, 1100, a=0.6, wa=0.3)
        profiles = [(620, 0.55, 0.14), (660, 0.45, 0.2), (700, 0.38, 0.28), (735, 0.3, 0.38)]
        summit = None
        for k, (yb, amp, haze) in enumerate(profiles):
            pts = []
            for i in range(9):
                f = i / 8
                pts.append((x0 - 40 + (width + 80) * f, yb - 90 * amp * math.sin(math.pi * f * (1.2 + 0.3 * k) + k) -
                            rng.uniform(0, 30) * amp))
            sk_ = R.L(1 + k * 0.5 if False else 1)
            sk_.on(R.L0 + 1 + k * 0.01)
            P = ridge(sk_, pts, col=OLIVE, wa=0.2 + 0.05 * k, base=yh + 4, shade=0.2, a=0.55 + 0.12 * k)
            wash(sk_, np.vstack([P, [(X1 + 40, yh), (x0 - 40, yh)]]), SKYW, 0.35 - 0.08 * k, k=2)
            if k == 1:
                i = int(len(P) * 0.55)
                summit = (float(P[i][0]), float(P[i][1]))
        an.update(summit=summit, horizon=yh)
    elif variant in ('green', 'street_end'):
        yb = 900 if variant == 'green' else 640
        sky_light(sk, R, x0, X1, 0, yb, tod, an)
        mx = x0 + width * 0.5
        hw, h = (820, 560) if variant == 'green' else (560, 300)
        cone = cone_profile(mx, yb, hw, h, seed=seed, burnt=burnt)
        sk_ = R.L(2)
        body = np.vstack([[(x0 - 40, yb + 10)], cone, [(X1 + 40, yb + 10)], [(X1 + 40, 1100), (x0 - 40, 1100)]])
        sk_.occ(body)
        pen(sk_, cone, 3.2)
        ln(sk_, seg((x0 - 40, yb + 10), cone[0]), w=2.0)
        ln(sk_, seg(cone[-1], (X1 + 40, yb + 10)), w=2.0)
        wash(sk_, body, VINE if green else (OLIVE if not burnt else ASH), 0.42)
        # woods as soft stipple on the upper slopes, vine rows below, gullies as long strokes
        for _ in range(int(hw * h / 900)):
            x = mx + rng.uniform(-0.9, 0.9) * hw
            ytop = float(np.interp(x, cone[:, 0], cone[:, 1]))
            y = ytop + rng.uniform(10, (yb - ytop) * 0.7)
            if green:
                flick(sk_, arc(x, y, 7, 5, 190, 350, 5), w=1.0, a=0.42)
            else:
                flick(sk_, seg((x, y), (x + 4, y + 2)), w=1.0, a=0.35)
        for g in range(7):
            f = -0.7 + g * 0.23
            top = (mx + f * hw * 0.25, yb - h * 0.85)
            P = quad(top, (mx + f * hw * 0.6, yb - h * 0.45), (mx + f * hw * 1.0, yb - 8))
            flick(sk_, P, w=1.0, a=0.35)
        wash(sk_, flank_shade(cone, yb), OLIVE, 0.22, k=1)
        if burnt:
            wash(sk_, body, PUMICE_G, 0.3, k=2)
        if variant == 'street_end':
            # Pompeii's rooftops in the foreground: a jumble of tiled roofs and a few walls
            rf = R.L(5)
            x = x0 - 40
            while x < X1:
                w_ = rng.uniform(160, 320)
                ytop = rng.uniform(700, 780)
                wall_block(rf, x, ytop, x + w_, 1100, col=PLASTER, wa=0.32)
                if rng.random() < 0.6:
                    roof_pitch(rf, x + 10, x + w_ - 10, ytop, rng.uniform(40, 70), wa=0.4)
                else:
                    tiles(rf, x, x + w_, ytop, h=24)
                for k in range(int(w_ // 120)):
                    window(rf, x + 50 + k * 110, ytop + 110, w2=16, h=30)
                x += w_ - 6
            an['ground'] = lambda x: 1062.0
        an.update(summit=(float(cone[len(cone) // 2][0]), float(cone[len(cone) // 2][1])), horizon=yb)
    elif variant == 'vines':
        sky_light(sk, R, x0, X1, 0, 300, tod, an)
        sk_ = R.L(1)
        slope = smooth((x0 - 40, 220), (x0 + width * 0.4, 160), (x0 + width * 0.8, 90), (X1 + 40, 40))
        body = np.vstack([slope, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        sk_.occ(body)
        pen(sk_, slope, 3.0)
        wash(sk_, body, SAGE if not green else VINE, 0.3)
        rows = []
        for i in range(10):
            f = i / 9
            y = 260 + 720 * f ** 1.3
            xa, xb = x0 - 40, X1 + 40
            yb_ = y - (xb - xa) * 0.12 * (1 - f)
            P = smooth((xa, y), ((xa + xb) / 2, (y + yb_) / 2 + 8 * f), (xb, yb_))
            pen(R.L(2), P, 1.2 + 2.6 * f, 0.85)
            # vines along the row: posts and leaf clumps getting bigger toward the viewer
            x = xa + rng.uniform(0, 40)
            while x < xb:
                yy = float(np.interp(x, P[:, 0], P[:, 1]))
                hh = 10 + 60 * f ** 1.4
                flick(R.L(2), seg((x, yy), (x + 1, yy - hh)), w=1.0 + 1.2 * f, a=0.8)
                for _ in range(1 + int(3 * f)):
                    flick(R.L(2), arc(x + rng.uniform(-hh * 0.3, hh * 0.5), yy - hh * rng.uniform(0.6, 1.0),
                                      6 + 18 * f, 4 + 10 * f, 180, 360, 7), w=0.9 + f, a=0.6)
                x += 26 + 90 * f ** 1.3
            rows.append(P)
        if green:
            wash(R.L(3), body, VINE, 0.3, k=2)
        pickers = [(x0 + width * 0.3, float(np.interp(x0 + width * 0.3, rows[4][:, 0], rows[4][:, 1]))),
                   (x0 + width * 0.62, float(np.interp(x0 + width * 0.62, rows[5][:, 0], rows[5][:, 1]))),
                   (x0 + width * 0.48, float(np.interp(x0 + width * 0.48, rows[3][:, 0], rows[3][:, 1])))]
        fg = R.L(7)
        amphora(fg, x0 + width * 0.12, 1080, h=330, lean=0.18, wa=0.5)
        an.update(pickers=pickers, jar=(x0 + width * 0.12, 1080), rows=rows)
    elif variant == 'summit':
        sky_light(sk, R, x0, X1, 0, 600, tod, an)
        sk_ = R.L(2)
        top = smooth((x0 - 40, 700), (x0 + width * 0.15, 520), (x0 + width * 0.32, 470), (x0 + width * 0.68, 462),
                     (x0 + width * 0.86, 520), (X1 + 40, 690))
        body = np.vstack([top, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        sk_.occ(body)
        pen(sk_, top, 3.2)
        wash(sk_, body, ASH, 0.45)
        # the flat floor of the summit, cracked, and pitted sooty rocks 'as if eaten by fire'
        for k in range(16):
            cx = x0 + rng.uniform(0.08, 0.92) * width
            cy = rng.uniform(560, 1000)
            rr = rng.uniform(30, 90) * (0.5 + (cy - 500) / 600)
            pts = []
            for i in range(11):
                t = math.pi * (1 - i / 10)
                q = 1 + rng.uniform(-0.25, 0.2)
                pts.append((cx + math.cos(t) * rr * q, cy - math.sin(t) * rr * 0.7 * q))
            P = np.array(pts)
            body2 = np.vstack([P, [(cx + rr, cy + 4), (cx - rr, cy + 4)]])
            sk_.occ(body2)
            ln(sk_, P, w=2.0, a=0.9)
            # broken strokes: pits and holes
            for _ in range(int(rr / 6)):
                px = cx + rng.uniform(-0.7, 0.7) * rr
                py = cy - rng.uniform(0.1, 0.5) * rr
                if rng.random() < 0.5:
                    flick(sk_, ell(px, py, rng.uniform(2, 6), rng.uniform(2, 4), 0, 6), w=1.0, a=0.7)
                else:
                    sk_.inkfill(ellpoly(px, py, rng.uniform(1.5, 4), rng.uniform(1.5, 3), 6), a=0.6, dur=0.05)
            wash(sk_, body2, DARK, 0.4)
            wash(sk_, body2, ASH, 0.3, k=1)
        for k in range(10):
            x = x0 + rng.uniform(0.1, 0.9) * width
            y = rng.uniform(520, 1000)
            P = [(x, y)]
            for j in range(4):
                P.append((P[-1][0] + rng.uniform(20, 60), P[-1][1] + rng.uniform(-14, 14)))
            dashed(sk_, np.array(P), dash=9, gap=6, w=1.2, a=0.6, dur=0.2)
        an.update(hollow=(x0 + width * 0.52, 640))
    elif variant == 'slope':
        sky_light(sk, R, x0, X1, 0, 340, tod, an)
        sk_ = R.L(1)
        sl = smooth((x0 - 40, 160), (x0 + width * 0.5, 300), (X1 + 40, 520))
        body = np.vstack([sl, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        sk_.occ(body)
        pen(sk_, sl, 3.0)
        wash(sk_, body, OLIVE if not green else VINE, 0.32)
        # the gully: two banks curving down toward the camera
        gl = R.L(2)
        g1 = smooth((x0 + width * 0.28, 230), (x0 + width * 0.32, 520), (x0 + width * 0.4, 800), (x0 + width * 0.36, 1100))
        g2 = smooth((x0 + width * 0.34, 250), (x0 + width * 0.42, 520), (x0 + width * 0.52, 800), (x0 + width * 0.56, 1100))
        pen(gl, g1, 2.4)
        pen(gl, g2, 2.4)
        hatch(gl, np.vstack([g1, g2[::-1]]), ang=70, sp=16, w=1.0, a=0.35, total=0.4)
        wash(gl, np.vstack([g1, g2[::-1]]), UMBERW, 0.28)
        # a field wall across the slope and a vineyard below it
        wall_y = lambda x: 640 + (x - x0) * 0.08
        wx = np.linspace(x0 - 40, X1 + 40, 30)
        W_ = np.stack([wx, [wall_y(x) for x in wx]], 1)
        Wt = W_ - (0, 40)
        wb = np.vstack([Wt, W_[::-1]])
        gl.occ(wb)
        pen(gl, Wt, 2.4)
        pen(gl, W_, 2.0)
        for x in np.arange(x0, X1, 46):
            flick(gl, seg((x, wall_y(x) - 40), (x + 4, wall_y(x))), w=1.0, a=0.5)
        wash(gl, wb, STONE, 0.45)
        vine_rows(R.L(3), x0 - 40, X1 + 40, 760, 1060, n=6, a=0.75, green=green, seed=seed)
        mid = (g1 + g2) / 2 if len(g1) == len(g2) else g1
        an.update(gully=mid, wall=W_)
    else:
        raise ValueError(variant)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


def set_section(sk, variant='chamber', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
                seed=23, column_km=0.0, ink_from=0.0):
    """S5 the mountain cut in half (a plain line diagram on clean paper, shots 068, 141, 164-165):
      'chamber'   the cone in section: the magma chamber, the pipe; anchors chamber, vent (top of the pipe), jet (the
                  path up the pipe and above the vent for fx.section_jet)
      'scale'     the small cone at the foot of a tall vertical scale bar ruled every 5 km to 30 km (069-071);
                  anchors bar_x, km(y) -> function km -> world y, vent, airliner (the ~11 km point)
    column_km: when > 0, a plain grey column is drawn up to that height on the scale (otherwise fx draws it)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=0.0)
    if variant == 'chamber':
        gy = 640
        sk_ = R.L(2)
        mx = x0 + width * 0.5
        cone = cone_profile(mx, gy, 640, 300, flat=0.1, seed=seed)
        pen(sk_, seg((x0 + 60, gy), cone[0]), 2.4)
        pen(sk_, cone, 3.2)
        pen(sk_, seg(cone[-1], (X1 - 60, gy)), 2.4)
        ground = np.vstack([[(x0 + 60, gy)], cone, [(X1 - 60, gy), (X1 - 60, 1010), (x0 + 60, 1010)]])
        sk_.occ(ground)
        ln(sk_, closed(np.array([(x0 + 60, gy), (X1 - 60, gy), (X1 - 60, 1010), (x0 + 60, 1010)])), w=1.8, a=0.8)
        hatch(sk_, ground, ang=25, sp=22, w=0.9, a=0.28, total=0.6)
        wash(sk_, ground, STONE, 0.3)
        # chamber and pipe
        ch = ellpoly(mx, 900, 260, 70, 40)
        top = cone[len(cone) // 2]
        pipe_l = smooth((mx - 26, 840), (mx - 18, 700), (top[0] - 14, top[1]))
        pipe_r = smooth((mx + 26, 840), (mx + 18, 700), (top[0] + 14, top[1]))
        pipe = np.vstack([pipe_l, pipe_r[::-1]])
        sk_.occ(ch)
        sk_.occ(pipe)
        pen(sk_, closed(ch), 2.8)
        pen(sk_, pipe_l, 2.4)
        pen(sk_, pipe_r, 2.4)
        wash(sk_, ch, DARK, 0.45)
        sk_.redfill(ellpoly(mx, 905, 220, 50, 40), a=0.28, dur=0.6)
        wash(sk_, pipe, DARK, 0.4)
        an.update(chamber=(mx, 900), vent=(float(top[0]), float(top[1])), jet=np.array([(mx, 880), (mx, 700), tuple(top),
                  (top[0], top[1] - 400)]), ground=lambda x: gy)
    elif variant == 'scale':
        gy = 1000
        bx = x0 + width * 0.68
        kmpx = 30.0     # 30 px per km: 30 km = 900 px
        km = lambda k: gy - k * kmpx
        sk_ = R.L(2)
        mx = x0 + width * 0.42
        cone = cone_profile(mx, gy, 60, 36, flat=0.12, seed=seed)     # a little over 1 km: ~36 px
        pen(sk_, seg((x0 + 80, gy), (X1 - 80, gy)), 2.4)
        pen(sk_, cone, 2.6)
        wash(sk_, np.vstack([cone, [(cone[-1][0], gy), (cone[0][0], gy)]]), OLIVE, 0.4)
        pen(sk_, seg((bx, gy), (bx, km(30))), 3.0)
        for k in range(0, 31):
            L = 30 if k % 5 == 0 else 10
            flick(sk_, seg((bx, km(k)), (bx + L, km(k))), w=2.2 if k % 5 == 0 else 1.2, a=0.95)
        if column_km > 0:
            top = km(column_km)
            P = np.array([(mx - 26, gy - 30), (mx - 60, top + 120), (mx - 210, top + 40), (mx - 230, top), (mx + 380, top - 10),
                          (mx + 360, top + 50), (mx + 70, top + 130), (mx + 26, gy - 30)])
            Q = smooth(*P)
            sk_.occ(Q)
            pen(sk_, Q, 2.2)
            wash(sk_, Q, ASH, 0.5)
        top = cone[len(cone) // 2]
        an.update(bar_x=bx, km=km, vent=(float(top[0]), float(top[1])), airliner=(mx + 140, km(11)),
                  foot=(mx, gy), ground=lambda x: gy)
    else:
        raise ValueError(variant)
    return R.finish(an)


# =================================================================== S3 the Pompeii street (cross-section)
UW, GF, UF = 640.0, 300.0, 190.0      # a street unit at s=1: width, ground floor height, upper floor height


def mill(sk, x, gy, s=1.0, a=0.95, turned=0.0):
    """an hourglass millstone (catillus over meta) on its round base, with the wooden frame sockets"""
    h = 190 * s
    base = rect(x - 70 * s, gy - 34 * s, x + 70 * s, gy)
    sk.occ(base)
    pen(sk, closed(base), 2.4, a)
    wash(sk, base, STONE, 0.45)
    meta = np.array([(x - 46 * s, gy - 34 * s), (x - 10 * s, gy - 118 * s), (x + 10 * s, gy - 118 * s), (x + 46 * s, gy - 34 * s)])
    sk.occ(meta)
    pen(sk, closed(meta), 2.2, a)
    cat = smooth((x - 52 * s, gy - h), (x - 14 * s, gy - h * 0.62), (x - 52 * s, gy - 80 * s))
    cat2 = cat.copy()
    cat2[:, 0] = 2 * x - cat2[:, 0]
    body = np.vstack([cat, cat2[::-1]])
    sk.occ(body)
    pen(sk, cat, 2.6, a)
    pen(sk, cat2, 2.6, a)
    ln(sk, seg((x - 52 * s, gy - h), (x + 52 * s, gy - h)), w=2.0, a=a)
    ln(sk, seg((x - 52 * s, gy - 80 * s), (x + 52 * s, gy - 80 * s)), w=1.6, a=a)
    sx = math.cos(turned) * 22 * s
    for sg in (-1, 1):
        P = rect(x + sg * sx - 8 * s, gy - h * 0.66, x + sg * sx + 8 * s, gy - h * 0.58)
        sk.occ(P)
        ln(sk, closed(P), w=1.4, a=a)
    wash(sk, body, STONE, 0.5)
    wash(sk, meta, STONE, 0.35, k=1)
    wash(sk, np.vstack([cat2, [(x, gy - 80 * s), (x, gy - h)]]), UMBERW, 0.2, k=2)
    return dict(top=(x, gy - h), centre=(x, gy - h * 0.6), r=70 * s)


def oven(sk, x, gy, s=1.0, a=0.95, lit=True):
    """the bread oven: a domed brick mass with an arched mouth, a chimney flue"""
    w, h = 300 * s, 230 * s
    body = np.vstack([[(x - w / 2, gy)], arc(x, gy - h * 0.55, w / 2, h * 0.45, 180, 360, 24), [(x + w / 2, gy)]])
    sk.occ(closed(body))
    pen(sk, body, 2.8, a)
    m = arch(sk, x, gy - 50 * s, 60 * s, 110 * s, a=a, dark=0.0, voussoirs=True)
    for k in range(5):
        yy = gy - 20 * s - k * 36 * s
        flick(sk, seg((x - w / 2 + 8, yy), (x - 80 * s, yy)), w=0.9, a=0.35)
        flick(sk, seg((x + 80 * s, yy), (x + w / 2 - 8, yy)), w=0.9, a=0.35)
    wash(sk, closed(body), BRICK, 0.42)
    if lit:
        wash(sk, closed(m['inner']), OCHRE, 0.8, k=3)
        wash(sk, ellpoly(x, gy - 90 * s, 50 * s, 40 * s, 16), OCHRE, 0.45, k=4)
    else:
        wash(sk, closed(m['inner']), DARK, 0.6, k=3)
    fl = rect(x - 18 * s, gy - h - 60 * s, x + 18 * s, gy - h + 20 * s)
    sk.occ(fl)
    ln(sk, closed(fl), w=1.8, a=a)
    wash(sk, fl, BRICK, 0.4)
    return dict(mouth=(x, gy - 95 * s), floor=(x, gy - 50 * s))


def dolium_counter(sk, x0, x1, gy, s=1.0, a=0.95, jars=4, l_shape=True):
    """the L-shaped bar counter with round jar mouths in its marble top (seen in section: front face and top)"""
    h = 120 * s
    top_y = gy - h
    front = rect(x0, top_y, x1, gy)
    sk.occ(front)
    pen(sk, closed(front), 2.6, a)
    topw = np.array([(x0 - 6, top_y), (x1 + 6, top_y), (x1 - 20 * s, top_y - 26 * s), (x0 + 14 * s, top_y - 26 * s)])
    sk.occ(topw)
    pen(sk, closed(topw), 2.2, a)
    mouths = []
    for k in range(jars):
        cx = x0 + (x1 - x0) * (k + 0.6) / (jars + 0.2)
        P = ellpoly(cx, top_y - 13 * s, 26 * s, 8 * s, 18)
        sk.occ(P)
        pen(sk, closed(P), 1.8, a)
        wash(sk, P, DARK, 0.6)
        mouths.append((cx, top_y - 13 * s))
    # marble patches on the front (opus sectile)
    rng = sk.rng
    for _ in range(int((x1 - x0) / 40)):
        px, py = rng.uniform(x0 + 10, x1 - 30), rng.uniform(top_y + 10, gy - 20)
        flick(sk, closed(np.array([(px, py), (px + 18 * s, py + 3), (px + 14 * s, py + 16 * s), (px - 2, py + 12 * s)])),
              w=0.9, a=0.5)
    wash(sk, front, STONE, 0.42)
    wash(sk, topw, CREAMW, 0.5)
    if l_shape:
        side = np.array([(x1, gy), (x1, top_y), (x1 + 60 * s, top_y - 40 * s), (x1 + 60 * s, gy - 40 * s)])
        sk.occ(side)
        pen(sk, closed(side), 2.0, a)
        wash(sk, side, STONE, 0.5, k=1)
    return dict(top=top_y, mouths=mouths, lean=(x1 - 40 * s, top_y))


def vat(sk, x, gy, s=1.0, a=0.95, cloth=True):
    """a fuller's treading vat: a low basin with side walls for the hands; cloth in it"""
    w, h = 130 * s, 80 * s
    P = rect(x - w / 2, gy - h, x + w / 2, gy)
    sk.occ(P)
    pen(sk, closed(P), 2.4, a)
    for sg in (-1, 1):
        wl = rect(x + sg * w / 2 - 12 * s, gy - h - 70 * s, x + sg * w / 2 + 12 * s, gy - h)
        sk.occ(wl)
        ln(sk, closed(wl), w=2.0, a=a)
        wash(sk, wl, STONE, 0.45)
    wash(sk, P, STONE, 0.4)
    if cloth:
        flick(sk, wave(x - w / 2 + 8, x + w / 2 - 8, gy - h + 12 * s, 4 * s, 26 * s), w=1.4, a=0.7)
        wash(sk, rect(x - w / 2 + 6, gy - h + 4, x + w / 2 - 6, gy - h + 26 * s), LINEN, 0.5, k=1)
    return dict(stand=(x, gy - h + 18 * s))


def scaffold(sk, x0, x1, y_top, gy, a=0.9, levels=3):
    """a lattice of scaffold poles lashed together (temple under repair)"""
    xs = np.linspace(x0, x1, 5)
    for x in xs:
        ln(sk, seg((x, gy), (x + 4, y_top)), w=2.2, a=a)
    for k in range(levels):
        y = gy - (gy - y_top) * (k + 1) / (levels + 0.4)
        ln(sk, seg((x0 - 20, y), (x1 + 20, y - 4)), w=2.0, a=a)
        rect_ = rect(x0, y - 8, x1, y)
        wash(sk, rect_, WOOD, 0.4)
        for x in xs:
            flick(sk, seg((x - 5, y - 6), (x + 6, y + 6)), w=1.2, a=a)
    for i in range(len(xs) - 1):
        ln(sk, seg((xs[i], gy - 10), (xs[i + 1], y_top + 40)), w=1.2, a=a * 0.7)
    return [(float(x), gy) for x in xs]


def temple_front(sk, x, gy, w=520, h=560, a=0.95, n=6, podium=110):
    """a temple front on a tall podium with steps: columns, architrave, pediment"""
    pod = rect(x - w / 2, gy - podium, x + w / 2, gy)
    sk.occ(pod)
    pen(sk, closed(pod), 2.6, a)
    wash(sk, pod, STONE, 0.42)
    st = rect(x - w * 0.3, gy - podium, x + w * 0.3, gy)
    for k in range(6):
        flick(sk, seg((x - w * 0.3, gy - podium * k / 6), (x + w * 0.3, gy - podium * k / 6)), w=1.2, a=0.7)
    ln(sk, closed(st), w=1.6, a=a)
    cy = gy - podium
    ch = h - podium - 150
    for k in range(n):
        cx = x - w / 2 + 30 + (w - 60) * k / (n - 1)
        column_ion(sk, cx, cy, ch, r=18, wa=0.32)
    arch_ = rect(x - w / 2 - 10, cy - ch - 50, x + w / 2 + 10, cy - ch)
    sk.occ(arch_)
    pen(sk, closed(arch_), 2.4, a)
    wash(sk, arch_, STONE, 0.4)
    ped = np.array([(x - w / 2 - 20, cy - ch - 50), (x, cy - ch - 150), (x + w / 2 + 20, cy - ch - 50)])
    sk.occ(ped)
    pen(sk, ped, 2.6, a)
    ln(sk, np.array([(x - w / 2 + 30, cy - ch - 58), (x, cy - ch - 128), (x + w / 2 - 30, cy - ch - 58)]), w=1.4, a=a * 0.7)
    wash(sk, ped, STONE, 0.4)
    return dict(top=(x, cy - ch - 150), floor=(x, cy), steps=(x, gy))


def _unit(sk, R, kind, x, gy, s, tod, ash, seed=0, lamps=None):
    """one street unit (a shop bay cut open like a doll's house) from x to x + UW*s; returns its anchors"""
    rng = np.random.default_rng(seed)
    w = UW * s
    gf, uf = GF * s, UF * s
    x1 = x + w
    top = gy - gf - uf
    out = dict(x0=x, x1=x1, cx=x + w / 2)
    night = LIGHT[tod]['night']
    lit = LIGHT[tod]['lamp']
    if kind == 'temple':
        t = temple_front(R.L(3), x + w / 2, gy, w=w * 0.86, h=gf + uf + 70 * s)
        sc = scaffold(R.L(4), x + w * 0.1, x + w * 0.5, gy - gf - uf * 0.7, gy)
        out.update(t, scaffold=sc, workers=[(x + w * 0.2, gy - (gf + uf * 0.7) / 3.4 * 2), (x + w * 0.38, gy - (gf + uf * 0.7) / 3.4)])
        return out
    if kind == 'fountain':
        b = R.L(4)
        bas = rect(x + w * 0.3, gy - 70 * s, x + w * 0.7, gy)
        b.occ(bas)
        pen(b, closed(bas), 2.4)
        wash(b, bas, STONE, 0.45)
        pil = rect(x + w * 0.45, gy - 170 * s, x + w * 0.55, gy - 70 * s)
        b.occ(pil)
        pen(b, closed(pil), 2.2)
        wash(b, pil, STONE, 0.5)
        flick(b, quad((x + w * 0.5, gy - 130 * s), (x + w * 0.44, gy - 110 * s), (x + w * 0.42, gy - 72 * s)), w=1.4, a=0.7)
        # a house wall behind
        wall_block(R.L(2), x, top + 30 * s, x1, gy, col=PLASTER, wa=0.38)
        tiles(R.L(2), x, x1, top + 30 * s, h=28 * s)
        for k in range(3):
            window(R.L(2), x + w * (0.2 + 0.3 * k), top + 150 * s, w2=16 * s, h=30 * s, lit=lit)
        out.update(spout=(x + w * 0.42, gy - 72 * s), stand=(x + w * 0.2, gy))
        return out
    # the cut-away building: back wall, party walls, floor beam, upper room, roof
    bg = R.L(2)
    back = rect(x, top, x1, gy)
    bg.occ(back)
    wash(bg, back, PLASTER if kind != 'stable' else STONE, 0.5)
    wash(bg, rect(x, gy - gf, x1, gy), UMBERW, 0.16 + 0.2 * (kind in ('stable', 'shop')), k=1)
    # dado and a painted panel or two on the back wall of the ground floor
    ln(bg, seg((x, gy - gf * 0.28), (x1, gy - gf * 0.28)), w=1.2, a=0.45)
    wash(bg, rect(x, gy - gf * 0.28, x1, gy), RUST, 0.16, k=2)
    # upper room: a small window in the back wall and a stool
    window(bg, x + w * 0.7, gy - gf - uf * 0.35, w2=18 * s, h=34 * s, lit=lit, shutter=True)
    st = R.L(5)
    for xe in (x, x1):
        pier = rect(xe - 14 * s, top, xe + 14 * s, gy)
        st.occ(pier)
        pen(st, seg((xe - 14 * s, gy), (xe - 14 * s, top)), 2.6)
        pen(st, seg((xe + 14 * s, gy), (xe + 14 * s, top)), 2.6)
        wash(st, pier, STONE, 0.5)
        for k in range(1, 7):
            flick(st, seg((xe - 14 * s, top + (gy - top) * k / 7), (xe + 14 * s, top + (gy - top) * k / 7)), w=0.9, a=0.4)
    beam = rect(x, gy - gf - 16 * s, x1, gy - gf)
    st.occ(beam)
    pen(st, closed(beam), 2.4)
    wash(st, beam, WOOD, 0.55)
    for k in range(1, 6):
        xx = x + w * k / 6
        st.inkfill(ellpoly(xx, gy - gf - 8 * s, 6 * s, 6 * s, 10), a=0.75, dur=0.05)
    tiles(st, x - 14 * s, x1 + 14 * s, top, h=34 * s)
    rf = rect(x - 14 * s, top, x1 + 14 * s, top + 12 * s)
    pen(st, closed(rf), 2.0)
    wash(st, rf, WOOD, 0.5)
    # contents
    c = R.L(6)
    if kind == 'bakery':
        out['mills'] = [mill(c, x + w * 0.22, gy, s * 0.9), mill(c, x + w * 0.46, gy, s * 0.9)]
        out['oven'] = oven(c, x + w * 0.78, gy, s * 0.8, lit=True)
        out['donkey'] = (x + w * 0.34, gy + 4)
        out['baker'] = (x + w * 0.6, gy)
        # shelves with round loaves
        for k in range(3):
            xx = x + w * 0.62 + k * 40 * s
            yy = gy - gf + 70 * s
            loaf = ellpoly(xx, yy, 18 * s, 9 * s, 14)
            c.occ(loaf)
            ln(c, closed(loaf), w=1.4)
            wash(c, loaf, OCHRE, 0.6)
        ln(c, seg((x + w * 0.56, gy - gf + 80 * s), (x + w * 0.74, gy - gf + 80 * s)), w=2.0)
    elif kind == 'bar':
        out['counter'] = dolium_counter(c, x + w * 0.12, x + w * 0.7, gy, s)
        out['ladle'] = (x + w * 0.36, gy)
        out['lean'] = (x + w * 0.78, gy)
        for k in range(4):
            amphora(c, x + w * (0.82 + 0.03 * k), gy, h=80 * s, lean=0.25, wa=0.45)
        ln(c, seg((x + w * 0.1, gy - gf * 0.72), (x + w * 0.62, gy - gf * 0.72)), w=2.0)
        for k in range(6):
            jar(c, x + w * (0.14 + 0.08 * k), gy - gf * 0.72, r=12 * s, h=26 * s, wa=0.45, col=BRONZE if k % 2 else TERRA)
        hx, hy = x + w * 0.45, gy - gf + 20 * s
        flick(c, seg((hx, gy - gf), (hx, hy + 30 * s)), w=1.2)
        out['lamp'] = lamp_oil(c, hx - 18 * s, hy + 44 * s, s * 1.2, lit=lit)
    elif kind == 'fuller':
        out['vats'] = [vat(c, x + w * (0.18 + 0.22 * k), gy, s) for k in range(3)]
        ln(c, smooth((x + w * 0.06, gy - gf * 0.8), (x + w * 0.5, gy - gf * 0.72), (x + w * 0.94, gy - gf * 0.8)), w=1.6)
        for k in range(5):
            cx = x + w * (0.12 + 0.18 * k)
            cl = np.array([(cx - 30 * s, gy - gf * 0.78), (cx + 30 * s, gy - gf * 0.76), (cx + 26 * s, gy - gf * 0.45),
                           (cx - 24 * s, gy - gf * 0.47)])
            c.occ(cl)
            ln(c, closed(cl), w=1.4)
            for j in range(3):
                flick(c, seg((cx - 20 * s + 18 * j * s, gy - gf * 0.76), (cx - 18 * s + 18 * j * s, gy - gf * 0.48)), w=0.8, a=0.4)
            wash(c, cl, LINEN if k % 2 else OCHRE, 0.45)
    elif kind == 'stable':
        for k in range(3):
            xx = x + w * (0.25 + 0.25 * k)
            flick(c, ell(xx, gy - gf * 0.5, 9 * s, 9 * s, 0, 12), w=2.0)
        mg = rect(x + w * 0.12, gy - 110 * s, x + w * 0.88, gy - 70 * s)
        c.occ(mg)
        pen(c, closed(mg), 2.2)
        wash(c, mg, WOOD, 0.45)
        for k in range(8):
            flick(c, seg((x + w * (0.15 + 0.09 * k), gy - 108 * s), (x + w * (0.17 + 0.09 * k), gy - 130 * s)), w=1.0, a=0.6)
        out['mule'] = (x + w * 0.5, gy)
        out['rings'] = [(x + w * (0.25 + 0.25 * k), gy - gf * 0.5) for k in range(3)]
    elif kind == 'shop':
        for row_ in range(2):
            yy = gy - gf * (0.45 + 0.3 * row_)
            ln(c, seg((x + w * 0.08, yy), (x + w * 0.6, yy)), w=2.0)
            for k in range(5):
                jar(c, x + w * (0.12 + 0.1 * k), yy, r=14 * s, h=34 * s, col=TERRA if (k + row_) % 2 else BRONZE, wa=0.45)
        sb = strongbox(c, x + w * 0.78, gy, s * 0.8)
        out['strongbox'] = (x + w * 0.78, gy)
        out['keeper'] = (x + w * 0.62, gy)
        # a barred door leaf at the front (folding shutter boards)
        for k in range(4):
            xx = x + w * (0.02 + 0.03 * k)
            ln(c, seg((xx, gy), (xx, gy - gf * 0.85)), w=2.2)
        wash(c, rect(x + w * 0.0, gy - gf * 0.85, x + w * 0.11, gy), WOOD, 0.45)
    elif kind == 'house':
        # a closed house front (not cut away): door, a high window, the wall for notices
        hf = R.L(4)
        wall_block(hf, x, top + 12 * s, x1, gy, col=PLASTER, wa=0.5)
        d = door(hf, x + w * 0.3, gy, w2=50 * s, h=200 * s)
        window(hf, x + w * 0.75, gy - gf - 70 * s, w2=20 * s, h=40 * s, lit=lit, shutter=True)
        window(hf, x + w * 0.3, gy - gf - 70 * s, w2=20 * s, h=40 * s, lit=lit, shutter=True)
        out.update(door=d['sill'], notice=(x + w * 0.72, gy - gf * 0.55), upper_window=(x + w * 0.75, gy - gf - 70 * s))
        for k in range(3):     # ghosts of painted notices
            yy = gy - gf * (0.75 - 0.13 * k)
            wash(hf, rect(x + w * 0.52, yy - 22 * s, x + w * 0.95, yy), RUST, 0.12, k=2)
            for j in range(5):
                flick(hf, seg((x + w * (0.54 + 0.08 * j), yy - 4 * s), (x + w * (0.54 + 0.08 * j) + 22 * s, yy - 4 * s)),
                      w=3.0 * s, a=0.25)
    if lit and kind in ('bar', 'bakery', 'shop', 'stable', 'fuller'):
        lamps = lamps if lamps is not None else []
        lamps.append((x + w * 0.45, gy - gf + 60 * s, 160 * s))
    return out


STREET = ['fountain', 'bakery', 'bar', 'house', 'fuller', 'temple', 'stable', 'shop']


def set_street(sk, variant='wide', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
               ash=0.0, pale=False, seed=31, ink_from=0.0, units=None, mountain=True, trench=False, s=None):
    """S3 a Pompeii street in cross-section: shopfronts in a row cut open like a doll's house (bakery with mills and
    oven, bar with its counter, a house front for notices, fuller's vats, the temple under scaffold, the stable, a
    shop), raised pavement, the roadway with stepping stones in front.
      'wide'      the whole street, small and busy (s=0.46); the mountain over the roofs at the right
      'bakery' | 'bar' | 'fuller' | 'temple' | 'stable' | 'shop' | 'house'   that unit close (s=1), neighbours cut
      'stones'    the roadway close: three raised blocks, cart ruts, kerbs (shot 027); anchors stones, cart_y
      'trench'    a trench open along the kerb, a lead pipe, tools on the spoil heap (041)
      'doorstep'  a threshold stone, door jambs, close (012): anchors step (the hand's-width of ash settles here)
      'upper'     the upper storey of the house front, a shutter, the pumice surface below (149, 150)
      'roofline'  the tiled roof edge seen from the street (078), anchors eave (pebbles bounce here)
      'cup'       the bar counter close: a cup on the marble, a hanging lamp above (050): anchors cup, lamp
    Anchors: units [dict per unit: x0, x1, cx and contents: mills, oven, donkey, baker, counter, ladle, lean, vats,
    workers, mule, rings, strongbox, keeper, door, notice], gy (pavement), road_y, ground (on the deposit), glows,
    summit (wide), stones. ash in metres (ppm = 135 * s)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    rng = np.random.default_rng(seed)
    lamps = []
    tod_l = LIGHT[tod]
    if variant in ('wide',) + tuple(STREET):
        if variant == 'wide':
            s = s or 0.46
            gy = 760
            kinds = units or STREET
            span = UW * s * len(kinds)
            xs = x0 + (width - span) / 2 + np.arange(len(kinds)) * UW * s
        else:
            s = s or 1.0
            gy = 860
            i = STREET.index(variant)
            kinds = [STREET[(i - 1) % len(STREET)], variant, STREET[(i + 1) % len(STREET)]]
            xs = x0 + width / 2 - UW * s * 1.5 + np.arange(3) * UW * s
        ppm = 135.0 * s
        sky_light(sk, R, x0, X1, 0, gy - (GF + UF) * s, tod, an)
        if mountain and variant == 'wide':
            mx = x0 + width * 0.8
            cone = cone_profile(mx, gy - (GF + UF) * s + 20, 330, 150, seed=seed)
            m = R.L(1)
            body = np.vstack([cone, [(cone[-1][0], gy), (cone[0][0], gy)]])
            m.occ(body)
            pen(m, cone, 2.4, 0.8)
            wash(m, body, VINE if tod == 'noon' else OLIVE, 0.32)
            wash(m, flank_shade(cone, gy - (GF + UF) * s + 20), OLIVE, 0.18, k=1)
            an['summit'] = (float(cone[len(cone) // 2][0]), float(cone[len(cone) // 2][1]))
        us = []
        for k, (kind, xx) in enumerate(zip(kinds, xs)):
            us.append(_unit(sk, R, kind, float(xx), gy, s, tod, ash, seed=seed + k, lamps=lamps))
        # pavement, kerb, roadway
        pv = R.L(7)
        kerb = 28 * s
        road = rect(x0 - 30, gy + kerb, X1 + 30, 1100)
        pave = rect(x0 - 30, gy, X1 + 30, gy + kerb)
        pv.occ(pave)
        pv.occ(road)
        pen(pv, seg((x0 - 30, gy), (X1 + 30, gy)), 2.6)
        pen(pv, seg((x0 - 30, gy + kerb), (X1 + 30, gy + kerb)), 2.4)
        for x in np.arange(x0, X1, 70 * s + 20):
            flick(pv, seg((x, gy + 2), (x, gy + kerb - 2)), w=1.0, a=0.5)
        wash(pv, pave, STONE, 0.42)
        wash(pv, road, STONE, 0.3)
        # basalt paving blocks of the road, ruts
        for k in range(3):
            yy = gy + kerb + (1080 - gy - kerb) * (k + 1) / 3.5
            flick(pv, wave(x0 - 30, X1 + 30, yy, 2, 90), w=1.0, a=0.4)
        for x in np.arange(x0 + rng.uniform(0, 60), X1, 110 * s + 30):
            flick(pv, seg((x, gy + kerb + 6), (x + rng.uniform(-20, 20), 1080)), w=0.8, a=0.25)
        an['stones'] = stepping_stones(pv, xs[min(2, len(xs) - 1)] if variant == 'wide' else x0 + width * 0.72,
                                       gy + kerb + 70 * s + 30, n=3, w=60 * s + 20, gap=80 * s + 26)
        if trench:
            tr = rect(x0 + width * 0.1, gy + kerb, x0 + width * 0.45, gy + kerb + 40 * s)
            wash(pv, tr, DARK, 0.6, k=2)
            ln(pv, closed(tr), w=1.8)
        an['road_y'] = gy + kerb + 60 * s
        an['gy'] = gy
        an['ppm'] = ppm
        an['units'] = us
        # the deposit
        dp = R.L(8)
        if ash > 0:
            surf = deposit(dp, x0, X1, gy + kerb * 0.5, ash, ppm, seed=seed, fill_to=1100)
            for u_ in us:
                if 'x0' in u_ and ash > 0.08:
                    pumice_heap(dp, u_['x0'] - 10 * s, u_['x1'] + 10 * s, gy - (GF + UF) * s - 34 * s,
                                min(40 * s, ash * 26 * s), seed=seed + 3)
            an['ground'] = surf
        else:
            an['ground'] = lambda x, gy=gy: float(gy + 6)
    elif variant == 'stones':
        gy = 600
        s = 1.0
        sky_light(sk, R, x0, X1, 0, 200, tod, an)
        bk = R.L(2)
        wall_block(bk, x0 - 30, 150, X1 + 30, gy, col=PLASTER, wa=0.42)
        for k in range(3):
            door(bk, x0 + width * (0.2 + 0.3 * k), gy, w2=60, h=260, open_=(k == 1))
        pv = R.L(5)
        kerb = 40
        pave = rect(x0 - 30, gy, X1 + 30, gy + kerb)
        road = rect(x0 - 30, gy + kerb, X1 + 30, 1100)
        pv.occ(pave)
        pv.occ(road)
        pen(pv, seg((x0 - 30, gy), (X1 + 30, gy)), 2.6)
        pen(pv, seg((x0 - 30, gy + kerb), (X1 + 30, gy + kerb)), 2.6)
        wash(pv, pave, STONE, 0.42)
        wash(pv, road, STONE, 0.32)
        # polygonal basalt blocks
        for _ in range(60):
            cx, cy = rng.uniform(x0, X1), rng.uniform(gy + kerb + 30, 1080)
            r = rng.uniform(30, 60) * (0.6 + (cy - gy) / 600)
            P = np.array([(cx + r * math.cos(a_), cy + r * 0.5 * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 7)[:-1] + rng.uniform(0, 1)])
            flick(pv, closed(P), w=0.9, a=0.35)
        # ruts toward the camera
        for xx in (x0 + width * 0.66, x0 + width * 0.66 + 220):
            ln(pv, seg((xx, gy + kerb), (xx + 60, 1100)), w=2.0, a=0.6)
        an['stones'] = stepping_stones(pv, x0 + width * 0.4, 860, n=3, w=150, gap=200)
        an.update(gy=gy, cart_y=1000, ppm=135.0, ground=lambda x: 870.0)
        if ash > 0:
            an['ground'] = deposit(R.L(8), x0, X1, gy + kerb, ash, 135.0, seed=seed)
    elif variant == 'trench':
        gy = 640
        sky_light(sk, R, x0, X1, 0, 200, tod, an)
        bk = R.L(2)
        wall_block(bk, x0 - 30, 160, X1 + 30, gy, col=PLASTER, wa=0.42, courses=True, cracks=1)
        door(bk, x0 + width * 0.8, gy, w2=60, h=260)
        pv = R.L(5)
        pave = rect(x0 - 30, gy, X1 + 30, 1100)
        pv.occ(pave)
        pen(pv, seg((x0 - 30, gy), (X1 + 30, gy)), 2.6)
        wash(pv, pave, STONE, 0.38)
        tr = np.array([(x0 - 30, 740), (X1 + 30, 740), (X1 + 30, 820), (x0 - 30, 820)])
        pv.occ(tr)
        pen(pv, seg((x0 - 30, 740), (X1 + 30, 740)), 2.4)
        pen(pv, seg((x0 - 30, 820), (X1 + 30, 820)), 2.4)
        wash(pv, tr, DARK, 0.55)
        wash(pv, tr, UMBERW, 0.3, k=1)
        # a lead pipe lying beside it, tools on a spoil heap
        pipe = strip(seg((x0 + width * 0.12, 900), (x0 + width * 0.6, 912)), 18)
        pv.occ(pipe)
        pen(pv, closed(pipe), 2.2)
        wash(pv, pipe, IRON, 0.55)
        heap = pumice_heap(pv, x0 + width * 0.66, x0 + width * 0.95, 960, 90, seed=seed, col=UMBERW)
        ln(pv, seg((x0 + width * 0.74, 900), (x0 + width * 0.84, 780)), w=3.0)       # a pick handle
        ln(pv, poly((x0 + width * 0.82, 770), (x0 + width * 0.86, 790), (x0 + width * 0.9, 770)), w=3.2)
        ln(pv, seg((x0 + width * 0.7, 940), (x0 + width * 0.62, 830)), w=2.6)        # a shovel
        sh = np.array([(x0 + width * 0.6, 800), (x0 + width * 0.64, 800), (x0 + width * 0.635, 840), (x0 + width * 0.605, 840)])
        pv.occ(sh)
        ln(pv, closed(sh), w=1.8)
        wash(pv, sh, IRON, 0.5)
        an.update(gy=gy, trench=(x0 + width * 0.4, 780), pipe=(x0 + width * 0.36, 906), ppm=135.0,
                  ground=lambda x: 1000.0)
    elif variant == 'doorstep':
        gy = 760
        sky_light(sk, R, x0, X1, 0, 100, tod, an)
        bk = R.L(2)
        wall_block(bk, x0 - 30, -40, X1 + 30, gy, col=PLASTER, wa=0.45)
        d = door(bk, x0 + width * 0.5, gy, w2=260, h=900, open_=True)
        st = R.L(5)
        sill = np.array([(x0 + width * 0.5 - 340, gy), (x0 + width * 0.5 + 340, gy), (x0 + width * 0.5 + 380, gy + 90),
                         (x0 + width * 0.5 - 380, gy + 90)])
        st.occ(sill)
        pen(st, closed(sill), 3.0)
        ln(st, seg((x0 + width * 0.5 - 300, gy + 30), (x0 + width * 0.5 + 300, gy + 30)), w=1.6, a=0.6)   # the slot
        for xx in (x0 + width * 0.5 - 240, x0 + width * 0.5 + 240):
            st.inkfill(ellpoly(xx, gy + 30, 12, 6, 12), a=0.7)
        wash(st, sill, STONE, 0.55)
        pv = rect(x0 - 30, gy + 90, X1 + 30, 1100)
        st.occ(pv)
        pen(st, seg((x0 - 30, gy + 90), (X1 + 30, gy + 90)), 2.4)
        wash(st, pv, STONE, 0.38)
        an.update(step=(x0 + width * 0.5, gy + 40), ppm=420.0, gy=gy + 90, ground=lambda x: gy + 90.0)
        if ash > 0:
            an['ground'] = deposit(R.L(8), x0, X1, gy + 92, ash, 420.0, seed=seed)
    elif variant == 'upper':
        gy = 1180
        sky_light(sk, R, x0, X1, 0, 120, tod, an)
        hf = R.L(3)
        wall_block(hf, x0 - 30, 140, X1 + 30, gy, col=PLASTER, wa=0.45)
        tiles(hf, x0 - 30, X1 + 30, 140, h=50)
        wdw = window(hf, x0 + width * 0.45, 560, w2=90, h=180, lit=tod_l['lamp'], shutter=True, dark=0.7)
        # one shutter leaf swung open
        leaf = np.array([(x0 + width * 0.45 + 90, 380), (x0 + width * 0.45 + 200, 400), (x0 + width * 0.45 + 200, 580),
                         (x0 + width * 0.45 + 90, 560)])
        hf.occ(leaf)
        pen(hf, closed(leaf), 2.2)
        wash(hf, leaf, WOOD, 0.5)
        balc = rect(x0 - 30, 600, X1 + 30, 640)
        hf.occ(balc)
        pen(hf, closed(balc), 2.4)
        wash(hf, balc, WOOD, 0.45)
        an.update(window=(x0 + width * 0.45, 560), sill=(x0 + width * 0.45, 560), ppm=180.0)
        if ash > 0:
            an['ground'] = deposit(R.L(8), x0, X1, gy, ash, 180.0, seed=seed)
        else:
            an['ground'] = lambda x: 1060.0
    elif variant == 'roofline':
        sky_light(sk, R, x0, X1, 0, 700, tod, an)
        hf = R.L(3)
        wall_block(hf, x0 - 30, 560, X1 + 30, 1120, col=PLASTER, wa=0.45)
        for k in range(4):
            window(hf, x0 + width * (0.14 + 0.24 * k), 800, w2=26, h=52, shutter=True)
        # the eave: tile ends (antefixes) and roof slope above
        rf = R.L(5)
        slope_ = np.array([(x0 - 30, 560), (X1 + 30, 560), (X1 + 30, 380), (x0 - 30, 380)])
        rf.occ(slope_)
        pen(rf, seg((x0 - 30, 560), (X1 + 30, 560)), 3.0)
        pen(rf, seg((x0 - 30, 380), (X1 + 30, 380)), 2.2)
        for x in np.arange(x0, X1 + 30, 48):
            ln(rf, seg((x, 560), (x + 30, 380)), w=1.6, a=0.7)
            P = smooth((x - 12, 560), (x - 14, 540), (x, 530), (x + 14, 540), (x + 12, 560))
            rf.occ(np.vstack([P, [(x - 12, 560)]]))
            ln(rf, P, w=1.6)
            wash(rf, np.vstack([P, [(x - 12, 560)]]), TERRA, 0.55)
        wash(rf, slope_, TERRA, 0.4)
        an.update(eave=[(x0 - 30, 552), (X1 + 30, 552)], roof=slope_, ppm=135.0)
        if ash > 0:
            pumice_heap(R.L(6), x0 - 30, X1 + 30, 382, min(160, ash * 120), seed=seed)
    elif variant == 'cup':
        sky_light(sk, R, x0, X1, 0, 100, tod, an)
        bk = R.L(1)
        wall_block(bk, x0 - 30, -30, X1 + 30, 760, col=PLASTER, wa=0.4)
        for k in range(5):
            amphora(bk, x0 + 160 + k * 120, 740, h=170, lean=0.2, wa=0.3)
        c = R.L(4)
        top = np.array([(x0 - 30, 760), (X1 + 30, 760), (X1 + 30, 1100), (x0 - 30, 1100)])
        c.occ(top)
        pen(c, seg((x0 - 30, 760), (X1 + 30, 760)), 3.2)
        wash(c, top, CREAMW, 0.55)
        for _ in range(10):
            cx, cy = rng.uniform(x0, X1), rng.uniform(800, 1060)
            flick(c, smooth((cx, cy), (cx + 60, cy + 10), (cx + 120, cy - 6)), w=0.9, a=0.3)
        jm = ellpoly(x0 + width * 0.24, 900, 190, 54, 30)
        c.occ(jm)
        pen(c, closed(jm), 2.6)
        wash(c, jm, DARK, 0.6)
        # the cup: a two-handled drinking cup
        cx, cy = x0 + width * 0.62, 880
        cup = smooth((cx - 90, cy - 120), (cx - 80, cy - 40), (cx - 30, cy), (cx + 30, cy), (cx + 80, cy - 40), (cx + 90, cy - 120))
        c.occ(np.vstack([cup, [(cx - 90, cy - 120)]]))
        pen(c, cup, 2.8)
        rim = ellpoly(cx, cy - 120, 90, 20, 30)
        c.occ(rim)
        pen(c, closed(rim), 2.2)
        wash(c, rim, WINE, 0.6)
        foot = rect(cx - 36, cy, cx + 36, cy + 20)
        c.occ(foot)
        ln(c, closed(foot), w=2.0)
        for sg in (-1, 1):
            ln(c, arc(cx + sg * 104, cy - 86, 26, 22, 90 - sg * 90 - 90, 90 - sg * 90 + 90, 12), w=2.2)
        wash(c, np.vstack([cup, [(cx - 90, cy - 120)]]), BRONZE, 0.5)
        lx, ly = x0 + width * 0.38, 330
        ln(c, seg((lx, -40), (lx, ly - 40)), w=1.6)
        lp = lamp_oil(c, lx - 40, ly, 2.4, lit=tod_l['lamp'])
        an.update(cup=(cx, cy - 120), cup_r=(90, 20), lamp=(lx, ly - 40), lamp_hang=(lx, -40), ppm=400.0,
                  ground=lambda x: 760.0)
    else:
        raise ValueError(variant)
    for (x, y, r) in lamps:
        an['glows'].append((x, y, r)) if 'glows' in an else an.setdefault('glows', []).append((x, y, r))
    if tod_l['lamp']:
        gl = R.L(9)
        for (x, y, r) in an.get('glows', []):
            lamp_glow(gl, x, y, r)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S4 the wall
def painted_notice(sk, lines, x, y, size=96, a=0.85, rust=True, dur=None, gap=1.12):
    """tall painted capitals on plaster (an election notice): DARK INK with a thin rust wash under each line (never
    the accent). lines: list of strings (check the Latin before render); returns the line boxes"""
    from ink2 import text_box
    boxes = []
    for k, txt in enumerate(lines):
        yy = y + k * size * gap
        b = text_box(dict(txt=txt, x=x, y=yy, size=size, font='serif_b', anchor='mm', track=size * 0.06))
        if rust:
            wash(sk, rect(b[0] - 10, b[1] - 8, b[2] + 10, b[3] + 10), RUST, 0.22)
        sk.text(txt, x, yy, size=size, font='serif_b', anchor='mm', a=a, dur=dur, track=size * 0.06)
        boxes.append(b)
    return boxes


def set_wall(sk, variant='notice', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
             ash=0.0, pale=False, seed=41, ink_from=0.0, old_notices=True):
    """S4 the wall: whitened plaster with painted notices and scratched writing (11, 12, 90, 91).
      'notice'    a whitened panel ready for a notice; older notices half whitewashed over show through (029); anchors
                  panel (x0, y0, x1, y1) for painted_notice(), brush (where the painter's hand starts), bar_door (the
                  bar's door below at right for the cup-raisers)
      'graffiti'  plaster close, dozens of scratchings: tallies, names as scratched strokes, sums, a little ship;
                  anchors space (x0, y0, x1, y1) left for the couplet, nail (where the nail point starts)
      'charcoal'  bare grey plaster of a house under repair (2018): anchors lines (where the charcoal lines go)
      'test'      the modern test wall: a clean plaster panel framed by modern brick, a small label tag and a ruled
                  frame (2023); anchors lines, tag"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=LIGHT[tod]['night'])
    rng = np.random.default_rng(seed)
    w0 = R.L(1)
    if variant in ('notice', 'graffiti'):
        wall_block(w0, x0 - 40, -40, X1 + 40, 1120, col=PLASTER, wa=0.5, courses=True)
        # plaster fall at the edges shows the rubble core
        for (cx, cy) in ((x0 + 120, 120), (X1 - 200, 980)):
            P = wobbly(ellpoly(cx, cy, 160, 90, 20), 12, rng)
            ln(w0, closed(P), w=1.4, a=0.7)
            wash(w0, P, STONE, 0.5, k=2)
            for _ in range(14):
                q = ellpoly(cx + rng.uniform(-120, 120), cy + rng.uniform(-60, 60), rng.uniform(10, 22), rng.uniform(7, 12), 8)
                flick(w0, closed(q), w=1.0, a=0.6)
    if variant == 'notice':
        pnl = (x0 + width * 0.12, 250, x0 + width * 0.88, 760)
        if old_notices:
            for k, (yy, sz) in enumerate(((320, 120), (480, 90), (630, 110))):
                xx = x0 + width * 0.5 + rng.uniform(-60, 60)
                txt = ''.join(rng.choice(list('ACDEILMNOPRSTV')) for _ in range(int(rng.integers(7, 11))))
                w0.text(txt, xx, yy, size=sz, font='serif_b', anchor='mm', a=0.09, track=sz * 0.08, dur=0.2)
                wash(w0, rect(x0 + width * 0.1, yy - sz * 0.6, x0 + width * 0.9, yy + sz * 0.6), RUST, 0.08, k=3)
            # the fresh whitewash over them: a pale highlight wash with ragged brush edges
            P = wobbly(rect(*pnl), 14, rng)
            w0.wash(P, HIC, 0.55, dur=1.0, delay=0.4)
            ln(w0, closed(P), w=0.8, a=0.25)
        d = R.L(3)
        door(d, X1 - 220, 1100, w2=110, h=330, open_=True)
        an.update(panel=pnl, brush=(pnl[0] + 30, pnl[1] + 60), bar_door=(X1 - 220, 1100), ground=lambda x: 1080.0)
    elif variant == 'graffiti':
        sp = (x0 + width * 0.18, 380, x0 + width * 0.82, 700)
        w1 = R.L(2)
        for _ in range(70):
            x, y = rng.uniform(x0 + 40, X1 - 40), rng.uniform(60, 1020)
            if sp[0] - 20 < x < sp[2] + 20 and sp[1] - 30 < y < sp[3] + 30:
                continue
            kind = rng.random()
            if kind < 0.35:      # tallies
                for j in range(int(rng.integers(3, 7))):
                    flick(w1, seg((x + j * 9, y), (x + j * 9 + 2, y + 34)), w=1.0, a=0.6)
                if rng.random() < 0.6:
                    flick(w1, seg((x - 4, y + 26), (x + 44, y + 8)), w=1.0, a=0.6)
            elif kind < 0.75:    # a 'name': thin capitals as strokes
                xx = x
                for j in range(int(rng.integers(4, 9))):
                    hgt = rng.uniform(22, 34)
                    flick(w1, seg((xx, y + hgt), (xx + rng.uniform(-4, 8), y)), w=1.0, a=0.6)
                    if rng.random() < 0.5:
                        flick(w1, seg((xx, y + hgt * 0.5), (xx + 12, y + hgt * 0.5)), w=0.9, a=0.55)
                    xx += rng.uniform(12, 18)
            elif kind < 0.9:     # sums: numerals as I, V, X strokes
                xx = x
                for j in range(int(rng.integers(3, 6))):
                    if rng.random() < 0.5:
                        flick(w1, seg((xx, y), (xx, y + 26)), w=1.0, a=0.6)
                        xx += 8
                    else:
                        flick(w1, seg((xx, y), (xx + 14, y + 26)), w=1.0, a=0.6)
                        flick(w1, seg((xx + 14, y), (xx, y + 26)), w=1.0, a=0.6)
                        xx += 20
            else:                # a little ship
                hull = smooth((x, y + 30), (x + 20, y + 44), (x + 80, y + 44), (x + 100, y + 26))
                flick(w1, hull, w=1.1, a=0.65)
                flick(w1, seg((x + 50, y + 40), (x + 50, y - 20)), w=1.0, a=0.65)
                flick(w1, poly((x + 50, y - 16), (x + 84, y + 4), (x + 50, y + 14)), w=1.0, a=0.6)
                for j in range(4):
                    flick(w1, seg((x + 30 + j * 14, y + 44), (x + 24 + j * 14, y + 60)), w=0.9, a=0.55)
        an.update(space=sp, nail=(sp[0] + 20, sp[1] + 40), ground=lambda x: 1080.0)
    elif variant == 'charcoal':
        sky_light(sk, R, x0, X1, 0, 200, 'modern', an)
        wall_block(w0, x0 - 40, -40, X1 + 40, 1120, col=STONE, wa=0.32, courses=False)
        for _ in range(30):
            cx, cy = rng.uniform(x0, X1), rng.uniform(0, 1080)
            flick(w0, wave(cx, cx + rng.uniform(60, 200), cy, 1.5, 40), w=0.8, a=0.25)
        # a broken top edge where the wall is still being uncovered (earth above)
        e = R.L(2)
        top = np.stack([np.linspace(x0 - 40, X1 + 40, 30), 120 + 30 * np.sin(np.linspace(0, 7, 30)) + rng.normal(0, 8, 30)], 1)
        body = np.vstack([top, [(X1 + 40, -40), (x0 - 40, -40)]])
        e.occ(body)
        pen(e, top, 2.4)
        wash(e, body, UMBERW, 0.45)
        an.update(lines=[(x0 + width * 0.28, 470, x0 + width * 0.7), (x0 + width * 0.3, 560, x0 + width * 0.58)],
                  ground=lambda x: 1080.0)
    elif variant == 'test':
        sky_light(sk, R, x0, X1, 0, 200, 'modern', an)
        for yy in np.arange(-20, 1100, 60):
            off = 0 if int(yy / 60) % 2 else 60
            for xx in np.arange(x0 - 80 + off, X1 + 80, 120):
                flick(w0, closed(rect(xx, yy, xx + 116, yy + 56)), w=0.9, a=0.35)
        wash(w0, rect(x0 - 40, -40, X1 + 40, 1120), BRICK, 0.35)
        pnl = rect(x0 + width * 0.18, 220, x0 + width * 0.82, 860)
        w1 = R.L(2)
        w1.occ(pnl)
        pen(w1, closed(pnl), 2.6)
        wash(w1, pnl, PLASTER, 0.55)
        tag = rect(x0 + width * 0.7, 780, x0 + width * 0.8, 830)
        w1.occ(tag)
        ln(w1, closed(tag), w=1.4)
        wash(w1, tag, CREAMW, 0.5)
        an.update(lines=[(x0 + width * 0.3, 470, x0 + width * 0.7)], tag=(x0 + width * 0.75, 805), panel=pnl,
                  ground=lambda x: 1080.0)
    else:
        raise ValueError(variant)
    return R.finish(an)


# =================================================================== S6 the cutaway house
def room(sk, R, x0, X1, y0, floor, col=PLASTER, a=0.9, dado=True, panels=True, niche=None, seed=0):
    """an interior back wall in the Pompeian manner: a dark dado, painted panels framed by thin lines, a floor"""
    rng = np.random.default_rng(seed)
    w = R.L(1)
    B = rect(x0 - 30, y0, X1 + 30, floor)
    w.occ(B)
    wash(w, B, col, 0.5)
    if dado:
        d = rect(x0 - 30, floor - (floor - y0) * 0.22, X1 + 30, floor)
        wash(w, d, WINE, 0.35, k=1)
        ln(w, seg((x0 - 30, d[0][1]), (X1 + 30, d[0][1])), w=1.4, a=0.7)
    if panels:
        n = max(2, int((X1 - x0) / 420))
        for k in range(n):
            px0 = x0 + (X1 - x0) * k / n + 40
            px1 = x0 + (X1 - x0) * (k + 1) / n - 40
            P = rect(px0, y0 + (floor - y0) * 0.12, px1, floor - (floor - y0) * 0.3)
            ln(w, closed(P), w=1.3, a=0.6)
            wash(w, P, OCHRE if k % 2 else RUST, 0.18, k=2)
    if niche is not None:
        nx, ny = niche
        P = np.vstack([[(nx - 50, ny)], arc(nx, ny - 80, 50, 50, 180, 360, 14), [(nx + 50, ny)]])
        pen(w, P, 2.0)
        wash(w, closed(P), UMBERW, 0.5, k=3)
    f = R.L(2)
    Fl = rect(x0 - 30, floor, X1 + 30, 1100)
    f.occ(Fl)
    pen(f, seg((x0 - 30, floor), (X1 + 30, floor)), 2.6)
    for k in range(3):
        yy = floor + (1100 - floor) * (k + 1) ** 1.5 / 3 ** 1.5
        flick(f, seg((x0 - 30, yy), (X1 + 30, yy)), w=0.9, a=0.35)
    wash(f, Fl, STONE, 0.32)
    for _ in range(40):     # cocciopesto flecks
        flick(f, ell(rng.uniform(x0, X1), rng.uniform(floor + 10, 1080), 2, 1.5, 0, 6), w=0.8, a=0.35)
    return B


def set_house(sk, variant='section', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
              ash=0.0, pale=False, seed=61, ink_from=0.0, roof_fall=0.0, surge_fill=0.0, crack=0.0):
    """S6 the cutaway house: atrium with its roof opening, tiled roofs, an upper floor, the street door, kitchen corner,
    back rooms; fills with pumice against a depth gauge.
      'section'   the whole house cut in half (doll's-house view): street door at left, atrium with compluvium and
                  impluvium, upper floor over the front rooms, back bedroom; anchors door, atrium, rooms {name: (x, floor)},
                  roof (polyline), gauge (x), ppm. roof_fall 0..1 brings the front roof down (shots 143-145, no figures).
                  surge_fill 0..1 fills the rooms with a grey wash to the ceiling (174)
      'ext'       the house front from the street with a depth gauge ruled beside the wall (080, 112); anchors gauge
                  ticks, door, walker (where a walker silhouette stands for scale)
      'roof'      the roof seen from the street: gutter filling (081); 'beam' a roof beam from inside, crack 0..1 (113,
                  143)
      'door'      the street door from inside, drift against it (082); anchors door, push (a hand point)
      'atrium'    the atrium interior, lamp-lit, the roof opening above (083, 154); anchors family [(x, floor)], lamp
      'threshold' the open door from inside: the street in falling stone outside, the lamp inside (084, 147);
                  anchors sill (the figure stands exactly on it), lamp, outside (box of the street view for fx)
      'kitchen'   the corner with the fruit bowl (052, 257); 'brazier' (053, 258, with a cloak on a peg);
      'strongbox' an open empty chest (088); 'bedroom' a bed and a stool (151); 'service' a back room with a closed
                  outer door (153); 'layers' a clean section of the deposits on the pavement (189): anchors layers
                  [(name, y0, y1)], found [(x, y)] (where people were found: above the pumice)
    ash in metres (ppm 135 at the 'section' scale)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    rng = np.random.default_rng(seed)
    lit = LIGHT[tod]['lamp']
    an['night'] = LIGHT[tod]['night']
    lamps = []
    if variant == 'section':
        gy, ppm = 900, 135.0
        sky_light(sk, R, x0, X1, 0, 300, tod, an)
        xa, xb = x0 + width * 0.12, x0 + width * 0.92
        xf, xbk = xa + 330, xb - 360          # front block | atrium | back block
        Hf, Ha, Hb = 470, 330, 380
        b = R.L(2)
        # interiors: plaster back walls, darker toward the back rooms
        for (u0, u1, hh, aa) in ((xa, xf, Hf, 0.4), (xf, xbk, Ha, 0.32), (xbk, xb, Hb, 0.46)):
            P = rect(u0, gy - hh, u1, gy)
            b.occ(P)
            wash(b, P, PLASTER, aa)
            wash(b, rect(u0, gy - 80, u1, gy), WINE, 0.28, k=1)
            ln(b, seg((u0, gy - 80), (u1, gy - 80)), w=1.0, a=0.5)
        # painted panels in the atrium
        for k in range(3):
            px = xf + 60 + k * (xbk - xf - 120) / 3
            ln(b, closed(rect(px + 10, gy - Ha + 60, px + (xbk - xf - 120) / 3 - 10, gy - 110)), w=1.1, a=0.5)
        # the cut walls: solid section strips (hatched), floors and the upper floor
        w_ = R.L(3)
        walls = [(xa, Hf + 10), (xf, Hf + 10), (xbk, Hb + 10), (xb, Hb + 10)]
        for (x, hh) in walls:
            P = rect(x - 14, gy - hh, x + 14, gy)
            w_.occ(P)
            pen(w_, closed(P), 2.4)
            wash(w_, P, STONE, 0.6)
            hatch(w_, P, ang=45, sp=9, w=0.9, a=0.55, total=0.15)
        up = rect(xa, gy - 250, xf, gy - 234)
        w_.occ(up)
        pen(w_, closed(up), 2.4)
        wash(w_, up, WOOD, 0.6)
        up2 = rect(xbk, gy - 230, xb, gy - 214)
        w_.occ(up2)
        pen(w_, closed(up2), 2.2)
        wash(w_, up2, WOOD, 0.6)
        # openings: the street door in the front wall, an inner doorway, a back window
        d = door(R.L(4), xa, gy, w2=26, h=190, open_=True, leaves=False)
        door(R.L(4), xbk, gy, w2=22, h=170, open_=True, leaves=False)
        window(R.L(4), xa + 170, gy - 340, w2=22, h=44, lit=lit, shutter=True)
        # roofs: a pitched roof over the front block, the atrium roofs sloping in to the opening, a back roof
        rf = R.L(5)
        yfr = gy - Hf - 10
        k_ = min(1.0, roof_fall)
        front_roof = np.array([(xa - 40, yfr + 6), (xa + 165, yfr - 90), (xf + 40, yfr + 6)])
        if k_ > 0:
            front_roof = np.array([(xa - 40, yfr + 6 + 190 * k_), (xa + 165, yfr - 90 + 330 * k_), (xf + 40, yfr + 6 + 230 * k_)])
        mid = (xf + xbk) / 2
        atr_l = np.array([(xf, gy - Ha - 50), (mid - 90, gy - Ha + 10)])
        atr_r = np.array([(mid + 90, gy - Ha + 10), (xbk, gy - Ha - 50)])
        back_roof = np.array([(xbk - 40, gy - Hb - 4), (xb - 180, gy - Hb - 100), (xb + 40, gy - Hb - 4)])
        for P in (front_roof, back_roof):
            body = np.vstack([P, [P[0]]])
            rf.occ(body)
            pen(rf, P, 3.2)
            pen(rf, seg(P[0], P[2]), 2.0)
            for j in range(1, 5):
                f = j / 5
                flick(rf, seg(P[0] + (P[1] - P[0]) * f, P[2] + (P[1] - P[2]) * f), w=1.0, a=0.5)
            wash(rf, body, TERRA, 0.5)
        for P in (atr_l, atr_r):
            T = strip(P, 26)
            rf.occ(T)
            pen(rf, closed(T), 2.4)
            wash(rf, T, TERRA, 0.5)
        # the impluvium under the opening, a lamp, a table
        im = rect(mid - 110, gy - 14, mid + 110, gy)
        rf.occ(im)
        ln(rf, closed(im), w=2.0)
        wash(rf, im, SEA, 0.55)
        lamp_stand(R.L(6), xf + 90, gy, h=200, lit=lit)
        table(R.L(6), xbk + 180, gy, w=160, h=90, round_=True)
        rooms = {'front': (xa + 165, gy), 'upper': (xa + 165, gy - 250), 'atrium': (mid - 200, gy), 'back': (xb - 180, gy)}
        an.update(door=(xa, gy), rooms=rooms, atrium=(mid, gy), opening=(mid, gy - Ha + 10), roof=front_roof, gauge=xa - 90,
                  ppm=ppm, lamp=(xf + 90, gy - 216), gy=gy, blocks=dict(front=(xa, xf), atrium=(xf, xbk), back=(xbk, xb)))
        if lit:
            lamps.append((xf + 108, gy - 216, 170))
        g = R.L(7)
        gr = rect(x0 - 30, gy, X1 + 30, 1100)
        g.occ(gr)
        pen(g, seg((x0 - 30, gy), (X1 + 30, gy)), 2.8)
        hatch(g, gr, ang=20, sp=24, w=0.9, a=0.25, total=0.3)
        wash(g, gr, STONE, 0.35)
        if roof_fall > 0.6:
            pumice_heap(R.L(6), xa + 20, xf - 20, gy - 2, 120, seed=seed)
            for j in range(9):
                bx = xa + 30 + rng.uniform(0, 260)
                flick(R.L(6), seg((bx, gy - 60 - rng.uniform(0, 40)), (bx + rng.uniform(30, 90), gy - 40 - rng.uniform(0, 40))), w=3.0, a=0.9)
        if surge_fill > 0:
            yy = gy - Hf * min(1.0, surge_fill)
            for (u0, u1, hh) in ((xa, xf, Hf), (xf, xbk, Ha + 40), (xbk, xb, Hb)):
                wash(R.L(6), rect(u0 + 14, max(yy, gy - hh), u1 - 14, gy), SURGE, 0.75, k=5)
        if ash > 0:
            an['ground'] = deposit(R.L(8), x0, X1, gy, ash, ppm, seed=seed)
            if ash > 0.1 and roof_fall < 0.6:
                pumice_heap(R.L(8), xa - 30, xf + 30, yfr - 20, min(120, ash * 70), seed=seed + 2)
        else:
            an['ground'] = lambda x: float(gy)
        ruler_gauge(R.L(8), xa - 90, gy, ppm, metres=3.0, side=-1)
    elif variant == 'ext':
        gy, ppm = 880, 180.0
        sky_light(sk, R, x0, X1, 0, 200, tod, an)
        h_ = R.L(2)
        wall_block(h_, x0 + width * 0.3, 120, X1 + 40, gy, col=PLASTER, wa=0.45)
        tiles(h_, x0 + width * 0.3, X1 + 40, 120, h=44)
        d = door(h_, x0 + width * 0.62, gy, w2=70, h=330)
        window(h_, x0 + width * 0.84, 380, w2=30, h=60, lit=lit, shutter=True)
        pv = R.L(4)
        P = rect(x0 - 30, gy, X1 + 30, 1100)
        pv.occ(P)
        pen(pv, seg((x0 - 30, gy), (X1 + 30, gy)), 2.6)
        wash(pv, P, STONE, 0.35)
        if ash > 0:
            an['ground'] = deposit(R.L(6), x0, X1, gy, ash, ppm, seed=seed, fill_to=1100)
        else:
            an['ground'] = lambda x: float(gy + 30)
        g = ruler_gauge(R.L(7), x0 + width * 0.26, gy, ppm, metres=3.0, step=0.5, side=-1)
        an.update(gauge=g, door=d['sill'], walker=(x0 + width * 0.14, gy + 30), ppm=ppm, gy=gy)
    elif variant in ('roof', 'beam'):
        if variant == 'roof':
            sky_light(sk, R, x0, X1, 0, 600, tod, an)
            v = set_street.__wrapped__ if hasattr(set_street, '__wrapped__') else None
            hf = R.L(3)
            wall_block(hf, x0 - 30, 600, X1 + 30, 1120, col=PLASTER, wa=0.45)
            rf = R.L(5)
            sl = np.array([(x0 - 30, 600), (X1 + 30, 600), (X1 + 30, 300), (x0 - 30, 300)])
            rf.occ(sl)
            for x in np.arange(x0 - 20, X1 + 40, 60):
                ln(rf, seg((x, 600), (x + 50, 300)), w=2.0, a=0.75)
            pen(rf, seg((x0 - 30, 300), (X1 + 30, 300)), 2.4)
            wash(rf, sl, TERRA, 0.45)
            gut = rect(x0 - 30, 600, X1 + 30, 640)
            rf.occ(gut)
            pen(rf, closed(gut), 2.6)
            wash(rf, gut, STONE, 0.5)
            spout = rect(x0 + width * 0.6, 620, x0 + width * 0.6 + 120, 650)
            rf.occ(spout)
            ln(rf, closed(spout), w=2.0)
            wash(rf, spout, TERRA, 0.5)
            an.update(gutter=(x0 - 30, 600, X1 + 30, 640), spout=(x0 + width * 0.6 + 120, 650), ppm=150.0)
            if ash > 0:
                pumice_heap(R.L(6), x0 - 30, X1 + 30, 602, min(300, ash * 160), seed=seed)
                if ash > 0.15:
                    pumice_heap(R.L(6), x0 + width * 0.6 + 60, x0 + width * 0.6 + 260, 1100, 120, seed=seed + 1)
        else:
            sky_light(sk, R, x0, X1, 0, 100, tod, an)
            b = R.L(1)
            wash(b, rect(x0 - 30, -30, X1 + 30, 1110), UMBERW, 0.35)
            # rafters and tile undersides
            for x in np.arange(x0, X1 + 60, 140):
                P = strip(seg((x, -30), (x - 80, 1110)), 30)
                b.occ(P)
                pen(b, closed(P), 1.8, 0.8)
                wash(b, P, WOOD, 0.4)
            bm = R.L(3)
            sag = 40 * crack
            top = smooth((x0 - 40, 470), (x0 + width / 2, 480 + sag), (X1 + 40, 470))
            bot = smooth((x0 - 40, 600), (x0 + width / 2, 610 + sag), (X1 + 40, 600))
            body = np.vstack([top, bot[::-1]])
            bm.occ(body)
            pen(bm, top, 3.2)
            pen(bm, bot, 3.2)
            for _ in range(12):
                xx = rng.uniform(x0, X1)
                flick(bm, wave(xx, xx + rng.uniform(100, 300), rng.uniform(500, 580), 2, 60), w=1.0, a=0.5)
            wash(bm, body, WOOD, 0.55)
            if crack > 0:
                cx = x0 + width * 0.52
                P = [(cx - 300 * crack, 540)]
                for j in range(9):
                    P.append((P[-1][0] + 600 * crack / 9, 540 + rng.uniform(-10, 10) + sag * math.sin(math.pi * j / 8)))
                ln(bm, np.array(P), w=1.6 + 2.0 * crack, a=0.95)
            an.update(beam=(x0 + width / 2, 540), ppm=150.0)
    elif variant in ('door', 'threshold', 'atrium', 'kitchen', 'brazier', 'strongbox', 'bedroom', 'service'):
        floor = 860
        sky_light(sk, R, x0, X1, 0, 200, tod, an)
        room(sk, R, x0, X1, -30, floor, seed=seed,
             niche=(x0 + width * 0.82, 560) if variant in ('kitchen', 'brazier') else None)
        c = R.L(5)
        an['ground'] = lambda x: float(floor + 40)
        if variant in ('door', 'threshold'):
            dx = x0 + width * (0.5 if variant == 'threshold' else 0.42)
            w2, h = (220, 640) if variant == 'threshold' else (170, 600)
            op = rect(dx - w2, floor - h, dx + w2, floor)
            if variant == 'door':
                c.occ(op)
            pen(c, closed(op), 3.2)
            if variant == 'threshold':
                # outside: the street in falling stone (grey sky, the house opposite)
                o = R.L(4)
                o.occ(op)
                wash(o, op, ASH, 0.45)
                wall_block(o, dx - w2, floor - h * 0.6, dx + w2, floor, col=PLASTER, wa=0.35)
                door(o, dx + 40, floor, w2=50, h=170)
                if ash > 0:
                    deposit(o, dx - w2, dx + w2, floor, ash, 135.0, seed=seed)
                sill = rect(dx - w2 - 30, floor - 6, dx + w2 + 30, floor + 26)
                c.occ(sill)
                pen(c, closed(sill), 2.4)
                wash(c, sill, STONE, 0.55)
                an.update(sill=(dx, floor + 2), outside=(dx - w2, floor - h, dx + w2, floor))
            else:
                # the closed door leaves, a drift of pumice heaped against them inside the crack
                ln(c, seg((dx, floor - h), (dx, floor)), w=2.0)
                wash(c, op, WOOD, 0.5)
                for xx in (dx - w2 / 2, dx + w2 / 2):
                    for yy in np.linspace(floor - h + 60, floor - 40, 6):
                        c.inkfill(ellpoly(xx, yy, 4, 4, 8), a=0.7, dur=0.05)
                bar_ = rect(dx - w2 - 20, floor - h * 0.5, dx + w2 + 20, floor - h * 0.5 + 24)
                c.occ(bar_)
                ln(c, closed(bar_), w=2.0)
                wash(c, bar_, WOOD, 0.55)
                if ash > 0:
                    pumice_heap(R.L(6), dx - w2 - 10, dx + w2 + 60, floor + 2, min(90, ash * 160), seed=seed)
                an.update(door=(dx, floor), push=(dx + w2 * 0.4, floor - h * 0.5))
            if lit:
                lx = x0 + width * (0.16 if variant == 'threshold' else 0.82)
                lamp_stand(c, lx, floor + 30, h=330, lit=True)
                lamps.append((lx - 4 + 22, floor + 30 - 330 - 16, 220))
                an['lamp'] = (lx, floor - 300)
        elif variant == 'atrium':
            # the roof opening above (light), impluvium, lamp
            op = np.array([(x0 + width * 0.3, -30), (x0 + width * 0.7, -30), (x0 + width * 0.64, 140), (x0 + width * 0.36, 140)])
            c.occ(op)
            pen(c, closed(op), 2.6)
            wash(c, op, ASH if ash > 0 or tod != 'noon' else SKYW, 0.5)
            rfo = np.array([(x0 - 30, -30), (x0 + width * 0.3, -30), (x0 + width * 0.36, 140), (x0 - 30, 200)])
            rfp = np.array([(X1 + 30, -30), (x0 + width * 0.7, -30), (x0 + width * 0.64, 140), (X1 + 30, 200)])
            for P in (rfo, rfp):
                c.occ(P)
                pen(c, closed(P), 2.2)
                wash(c, P, WOOD, 0.5)
            im = np.array([(x0 + width * 0.36, floor + 20), (x0 + width * 0.64, floor + 20), (x0 + width * 0.68, floor + 80),
                           (x0 + width * 0.32, floor + 80)])
            c.occ(im)
            pen(c, closed(im), 2.4)
            wash(c, im, SEA, 0.5)
            lamp_stand(c, x0 + width * 0.18, floor + 40, h=360, lit=lit)
            if lit:
                lamps.append((x0 + width * 0.18 + 18, floor + 40 - 376, 240))
            bench(c, x0 + width * 0.82, floor + 40, w=300, h=90)
            an.update(family=[(x0 + width * 0.25, floor + 60), (x0 + width * 0.8, floor + 60)], lamp=(x0 + width * 0.18, floor - 320),
                      opening=(x0 + width * 0.5, 140))
            if ash > 0:
                pumice_heap(R.L(6), x0 + width * 0.34, x0 + width * 0.66, floor + 70, min(140, ash * 90), seed=seed)
        elif variant == 'kitchen':
            table(c, x0 + width * 0.45, floor + 40, w=700, h=280)
            fb = fruit_bowl(R.L(6), x0 + width * 0.45, floor + 40 - 282, s=1.25)
            for k in range(3):
                jar(c, x0 + width * (0.1 + 0.07 * k), floor + 40, r=36, h=70, wa=0.45)
            an.update(bowl=fb['centre'], fruits=fb['fruits'])
        elif variant == 'brazier':
            brazier(c, x0 + width * 0.42, floor + 40, s=2.6, lit=False)
            # a heavy woollen cloak hung on a peg (an empty garment)
            px, py = x0 + width * 0.78, 220
            ln(c, seg((px - 20, py), (px + 30, py + 10)), w=4.0)
            ck = smooth((px, py), (px - 110, py + 120), (px - 140, py + 420), (px - 60, py + 470), (px + 60, py + 460),
                        (px + 120, py + 400), (px + 90, py + 120), (px, py))
            c.occ(ck)
            pen(c, ck, 2.8)
            for j in range(4):
                flick(c, smooth((px - 60 + j * 40, py + 120), (px - 70 + j * 44, py + 300), (px - 60 + j * 40, py + 450)), w=1.2, a=0.55)
            wash(c, ck, UMBERW, 0.5)
            an.update(brazier=(x0 + width * 0.42, floor - 160), cloak=(px, py + 250))
        elif variant == 'strongbox':
            strongbox(c, x0 + width * 0.5, floor + 60, s=2.6, open_=True)
            an.update(chest=(x0 + width * 0.5, floor - 230))
        elif variant == 'bedroom':
            bed(c, x0 + width * 0.48, floor + 60, w=820, s=2.0)
            stl = rect(x0 + width * 0.8, floor - 30, x0 + width * 0.9, floor - 10)
            c.occ(stl)
            ln(c, closed(stl), w=2.0)
            for xx in (x0 + width * 0.81, x0 + width * 0.89):
                ln(c, seg((xx, floor - 10), (xx, floor + 60)), w=2.4)
            wash(c, stl, WOOD, 0.45)
            lamp_oil(c, x0 + width * 0.1, floor - 60, 2.0, lit=lit)
            if lit:
                lamps.append((x0 + width * 0.1 + 50, floor - 92, 200))
            an.update(bed=(x0 + width * 0.48, floor + 60 - 140), seat=(x0 + width * 0.85, floor + 60))
        elif variant == 'service':
            d = door(c, x0 + width * 0.7, floor + 30, w2=110, h=460, open_=False)
            for k in range(3):
                amphora(c, x0 + width * (0.12 + 0.06 * k), floor + 40, h=200, lean=0.15 * (k - 1))
            ln(c, seg((x0 + width * 0.3, floor - 300), (x0 + width * 0.5, floor - 300)), w=2.4)
            lamp_oil(c, x0 + width * 0.4, floor - 302, 1.6, lit=lit)
            if lit:
                lamps.append((x0 + width * 0.4 + 40, floor - 330, 180))
            an.update(door=(x0 + width * 0.7, floor + 30), listen=(x0 + width * 0.62, floor + 60))
    elif variant == 'layers':
        an['night'] = 0.0
        gy = 900
        ppm = 220.0
        b = R.L(2)
        pv = rect(x0 - 30, gy, X1 + 30, 1100)
        b.occ(pv)
        pen(b, seg((x0 - 30, gy), (X1 + 30, gy)), 3.0)
        for x in np.arange(x0, X1, 160):
            flick(b, seg((x, gy), (x, gy + 50)), w=1.2, a=0.6)
        wash(b, pv, STONE, 0.45)
        layers_ = [('white pumice', 0.0, 1.4), ('grey pumice', 1.4, 2.6)]
        surf = deposit(b, x0, X1, gy, 3.5, ppm * 0.95, seed=seed, section=True, stones=True)
        # thin dark surge bands on top (drawn as clean ruled bands)
        for j in range(4):
            yb = gy - (2.75 + j * 0.2) * ppm * 0.95
            P = rect(x0 - 30, yb - 8, X1 + 30, yb + 8)
            wash(R.L(3), P, SURGE, 0.65, k=j)
            ln(R.L(3), seg((x0 - 30, yb - 8), (X1 + 30, yb - 8)), w=1.4, a=0.8)
        layers_.append(('surge layers', 2.6, 3.5))
        an.update(layers=[(n_, gy - m0 * ppm * 0.95, gy - m1 * ppm * 0.95) for n_, m0, m1 in layers_],
                  found=[(x0 + width * f, gy - 2.7 * ppm * 0.95) for f in (0.3, 0.55, 0.78)], gy=gy, ppm=ppm * 0.95)
    else:
        raise ValueError(variant)
    an['glows'] = [(x, y, r) for (x, y, r) in lamps]
    if lit and lamps:
        gl = R.L(9)
        for (x, y, r) in lamps:
            lamp_glow(gl, x, y, r)
    return R.finish(an)


# =================================================================== S7 the Nuceria gate and the road of tombs
def set_gate(sk, variant='gate', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
             ash=0.0, pale=False, seed=71, ink_from=0.0):
    """S7 the Nuceria gate and the road of tombs.
      'gate'   the arch of the gate seen from inside the town: the vault, the town wall each side, the road running out
               through it (089, 162, 184); anchors arch (x, y floor), through [(x, y)] (a path out through the arch,
               figures get smaller), beyond (the view through the arch)
      'tombs'  the road outside the walls lined with tomb fronts, the road running left-right (090, 135, 191);
               width 2600-3200 for a track; anchors road_y, lane [(x, y)] path for walkers (left to right, away from
               the town at left)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    rng = np.random.default_rng(seed)
    if variant == 'gate':
        sky_light(sk, R, x0, X1, 0, 640, tod, an)
        cx = x0 + width * 0.5
        floor = 900
        # beyond the arch: fields and the road dwindling
        bg = R.L(1)
        ridge(bg, [(x0, 620), (cx - 200, 600), (cx + 300, 615), (X1, 600)], col=OLIVE, wa=0.25, base=900, shade=0.2)
        road_far = np.array([(cx - 30, 640), (cx + 30, 640), (cx + 240, floor), (cx - 240, floor)])
        bg.occ(road_far)
        ln(bg, seg((cx - 30, 640), (cx - 240, floor)), w=1.6)
        ln(bg, seg((cx + 30, 640), (cx + 240, floor)), w=1.6)
        wash(bg, road_far, STONE, 0.2)
        for f_ in (0.35, 0.65):
            flick(bg, seg((cx - 30 + 60 * f_, 640), (cx - 240 + 480 * f_, floor)), w=1.0, a=0.5)
        for k in range(4):
            tomb_front(bg, cx - 120 - k * 80, 650 + k * 20, w=50 + k * 10, h=70 + k * 14, seed=k)
        # the gate mass with its vault (occludes everything but the opening)
        gm = R.L(4)
        w2, h = 230, 600
        spring = floor - h + w2
        mass = np.vstack([[(x0 - 40, floor), (x0 - 40, 60), (X1 + 40, 60), (X1 + 40, floor)], [(cx + w2, floor)],
                          arc(cx, spring, w2, w2, 360, 180, 30), [(cx - w2, floor)]])
        gm.occ(mass)
        pen(gm, np.vstack([[(cx - w2, floor)], arc(cx, spring, w2, w2, 180, 360, 30), [(cx + w2, floor)]]), 3.2)
        for ang in np.linspace(182, 358, 13):
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            flick(gm, seg((cx + c * w2, spring + s_ * w2), (cx + c * (w2 + 60), spring + s_ * (w2 + 60))), w=1.6, a=0.85)
        ln(gm, arc(cx, spring, w2 + 60, w2 + 60, 180, 360, 30), w=2.2)
        # wall blocks (large ashlar)
        for yy in np.arange(100, floor, 80):
            off = 0 if int(yy / 80) % 2 else 60
            for xx in np.arange(x0 - 40 + off, X1 + 40, 150):
                inside = abs(xx + 75 - cx) < w2 + 70 and yy > spring - w2 - 70
                if not inside:
                    flick(gm, closed(rect(xx, yy, xx + 146, yy + 76)), w=1.0, a=0.45)
        wash(gm, mass, STONE, 0.5)
        wash(gm, np.vstack([[(cx + w2, floor)], arc(cx, spring, w2, w2, 360, 300, 10), [(cx + w2 + 60, spring - 40), (cx + w2 + 60, floor)]]),
             UMBERW, 0.3, k=1)
        # the wall top: battlements against the sky
        for xx in np.arange(x0 - 40, X1 + 40, 120):
            P = rect(xx, 0, xx + 70, 60)
            gm.occ(P)
            pen(gm, closed(P), 2.2)
            wash(gm, P, STONE, 0.5)
        fl = R.L(5)
        P = rect(x0 - 40, floor, X1 + 40, 1100)
        fl.occ(P)
        pen(fl, seg((x0 - 40, floor), (X1 + 40, floor)), 2.6)
        for k in range(2):
            ln(fl, seg((cx - 120 + 240 * k, floor), (cx - 300 + 600 * k, 1100)), w=1.6, a=0.6)
        wash(fl, P, STONE, 0.38)
        through = [(cx - 380, 1050), (cx - 60, 940), (cx, 860), (cx + 10, 720), (cx + 4, 660)]
        an.update(arch=(cx, floor), through=through, beyond=(cx - w2, spring - w2, cx + w2, floor))
        if ash > 0:
            an['ground'] = deposit(R.L(7), x0, X1, floor + 40, ash, 135.0, seed=seed, fill_to=1100)
        else:
            an['ground'] = lambda x: float(floor + 60)
    elif variant == 'tombs':
        road_y = 860
        sky_light(sk, R, x0, X1, 0, 560, tod, an)
        bg = R.L(1)
        ridge(bg, [(x0 - 40, 540), (x0 + width * 0.3, 520), (x0 + width * 0.7, 560), (X1 + 40, 530)], col=OLIVE, wa=0.24,
              base=800, shade=0.2)
        for x in np.arange(x0 + 100, X1, 380):
            cypress(R.L(2), x + rng.uniform(-60, 60), 720, h=rng.uniform(180, 260))
        # the town wall at the far left
        tw = R.L(3)
        wall_block(tw, x0 - 40, 380, x0 + 180, road_y, col=STONE, wa=0.45)
        for xx in np.arange(x0 - 40, x0 + 180, 70):
            P = rect(xx, 340, xx + 40, 380)
            tw.occ(P)
            ln(tw, closed(P), w=1.8)
            wash(tw, P, STONE, 0.45)
        kinds = ['altar', 'exedra', 'aedicula', 'altar', 'aedicula', 'exedra', 'altar']
        x = x0 + 320
        k = 0
        while x < X1 - 80:
            tomb_front(R.L(4), x, road_y - 60, w=rng.uniform(170, 230), h=rng.uniform(300, 380), kind=kinds[k % len(kinds)], seed=k)
            x += rng.uniform(260, 360)
            k += 1
        rd = R.L(5)
        P = np.array([(x0 - 40, road_y - 60), (X1 + 40, road_y - 60), (X1 + 40, 1100), (x0 - 40, 1100)])
        rd.occ(P)
        pen(rd, seg((x0 - 40, road_y - 60), (X1 + 40, road_y - 60)), 2.2)
        ln(rd, seg((x0 - 40, road_y + 120), (X1 + 40, road_y + 120)), w=1.8, a=0.7)
        for k in range(2):
            flick(rd, wave(x0 - 40, X1 + 40, road_y + 20 + 50 * k, 2, 120), w=1.0, a=0.35)
        wash(rd, P, STONE, 0.35)
        lane = [(x0 + 120, road_y + 40), (X1 - 60, road_y + 40)]
        an.update(road_y=road_y, lane=lane)
        if ash > 0:
            an['ground'] = deposit(R.L(7), x0, X1, road_y + 60, ash, 135.0, seed=seed, fill_to=1100)
        else:
            an['ground'] = lambda x: float(road_y + 40)
    else:
        raise ValueError(variant)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S8 the sea and the warship
def set_sea(sk, variant='bay', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='dusk', ash=0.0,
            pale=False, seed=81, ink_from=0.0, ships=4):
    """S8 the sea and the warship (107, 109-117).
      'side'   one warship drawn large in side view on the open bay (fx.warship; oars=None so fx.oars_items swings
               them); anchors ship (the warship anchors), summit (far, at right)
      'bay'    the ships in line ahead pulling toward the column at dusk, small boats going the other way;
               anchors ships [(x, y, s)], summit, boats [(x, y)]
      'deck'   on deck looking forward from the stern: planks converging to the bow, rails, the mast, the column
               ahead over the bow; anchors admiral (feet, from behind), secretary, summit, deck_y(x)
      'bow'    over the bow: the bow post and forward rails in the foreground, the water paling over a new bank ahead,
               the far shore a broken grey line (116); anchors shallows (box)
      'stern'  the stern post curling up at left, the helmsman's place at the steering oar, the wake behind (117);
               anchors helm (feet), point (the way back)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    import fx
    if variant in ('side', 'bay'):
        yh = 600 if variant == 'side' else 520
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * (0.82 if variant == 'side' else 0.7), half_w=200, h=80, tod=tod,
                       seed=seed, green=False)
        sea(R.L(2), x0, X1, yh, 1100, a=0.65, wa=0.34)
        an['summit'] = fs['summit']
        if variant == 'side':
            an['ship'] = fx.warship(R.L(6), x0 + width * 0.42, 820, s=1.9, f=1, oars=None)
        else:
            shp = []
            for k in range(ships):
                s = 0.5 + 0.22 * k
                x = x0 + width * (0.6 - 0.15 * k)
                y = yh + 50 + 120 * k ** 1.3
                fx.warship(R.L(3 + k * 0.5 if False else 3), x, y, s=s, f=1, oars=0.15 * k, layer=R.L0 + 3 + k)
                shp.append((x, y, s))
            boats = []
            for k in range(3):
                bx, by = x0 + width * (0.82 - 0.1 * k), yh + 160 + 60 * k
                fx.ship_glyph(R.L(3), bx, by, s=0.7, f=-1, kind='merchant', sail=True)
                boats.append((bx, by))
            an.update(ships=shp, boats=boats)
    elif variant == 'deck':
        yh = 470
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.52, half_w=210, h=86, tod=tod, seed=seed, green=False)
        sea(R.L(2), x0, X1, yh, 900, a=0.6, wa=0.32)
        d = R.L(5)
        cx = x0 + width * 0.5
        bowx, bowy = cx + 40, 560
        deck = np.array([(x0 - 60, 1100), (X1 + 60, 1100), (bowx + 60, bowy), (bowx - 40, bowy)])
        d.occ(deck)
        for sg in (-1, 1):
            edge = seg((cx + sg * 1100, 1100), (bowx + sg * 50, bowy))
            pen(d, edge, 3.0)
            rail = seg((cx + sg * 1100, 860), (bowx + sg * 54, bowy - 40))
            pen(d, rail, 2.4)
            for f in np.linspace(0.05, 0.9, 10):
                p0 = edge[0] + (edge[-1] - edge[0]) * f
                p1 = rail[0] + (rail[-1] - rail[0]) * f
                ln(d, np.array([p0, p1]), w=1.6 * (1 - f) + 0.6, a=0.8)
            wash(d, np.vstack([edge, rail[::-1]]), HULL, 0.45, k=1)
        for k in range(-6, 7):
            flick(d, seg((cx + k * 160, 1100), (bowx + k * 6, bowy)), w=1.0, a=0.4)
        wash(d, deck, WOOD, 0.42)
        # the mast stands on the deck in the middle distance
        my = 760
        pen(d, seg((cx + 20, my), (cx + 20, 60)), 4.0)
        pen(d, seg((cx - 300, 150), (cx + 340, 140)), 3.0)
        ln(d, smooth((cx - 296, 156), (cx + 20, 172), (cx + 336, 146)), w=2.2)
        dg = lambda x: 1000.0
        an.update(summit=fs['summit'], admiral=(cx - 260, 1040), secretary=(cx + 200, 1030), deck_y=dg, bow=(bowx, bowy))
    elif variant == 'bow':
        yh = 470
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        sea(R.L(2), x0, X1, yh, 1100, a=0.6, wa=0.34)
        # the far shore: a broken line of fallen grey; the shallows paling ahead
        sh = R.L(3)
        xs = np.linspace(x0 - 30, X1 + 30, 40)
        rng = np.random.default_rng(seed)
        top = yh - 18 - 26 * np.abs(np.sin(xs / 140)) - rng.uniform(0, 12, 40)
        for i in range(0, 38, 3):
            ln(sh, np.stack([xs[i:i + 3], top[i:i + 3]], 1), w=2.0, a=0.8)
        wash(sh, np.vstack([np.stack([xs, top], 1), [(X1 + 30, yh), (x0 - 30, yh)]]), PUMICE_G, 0.6)
        bank = np.array([(x0 + width * 0.15, 560), (x0 + width * 0.85, 552), (x0 + width * 0.95, 640), (x0 + width * 0.05, 650)])
        sh.wash(smooth(*np.vstack([bank, bank[:2]])), HIC, 0.55, dur=1.0, delay=0.3)
        for k in range(5):
            flick(sh, wave(x0 + width * 0.12, x0 + width * 0.88, 575 + 15 * k, 2, 60), w=0.9, a=0.4)
        b = R.L(6)
        cx = x0 + width * 0.5
        bowP = np.array([(cx - 520, 1100), (cx - 40, 760), (cx, 700), (cx + 40, 760), (cx + 520, 1100)])
        b.occ(bowP)
        pen(b, bowP, 3.2)
        pen(b, smooth((cx, 700), (cx + 10, 620), (cx + 40, 590)), 3.0)
        for sg in (-1, 1):
            ln(b, seg((cx + sg * 30, 770), (cx + sg * 480, 1090)), w=2.0, a=0.8)
        wash(b, bowP, HULL, 0.5)
        wash(b, np.array([(cx - 40, 760), (cx + 40, 760), (cx + 480, 1100), (cx - 480, 1100)]), WOOD, 0.35, k=1)
        an.update(shallows=(x0 + width * 0.1, 550, x0 + width * 0.9, 650), shore_y=yh - 20)
    elif variant == 'stern':
        yh = 500
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        sea(R.L(2), x0, X1, yh, 1100, a=0.6, wa=0.34)
        # the wake: two spreading lines behind the ship toward the far shore (the way back)
        wk = R.L(3)
        for sg in (-1, 1):
            ln(wk, smooth((x0 + width * 0.45, 860), (x0 + width * (0.45 + sg * 0.1), 650), (x0 + width * (0.45 + sg * 0.25), yh + 6)),
               w=1.6, a=0.6)
        s_ = R.L(6)
        post = smooth((x0 + width * 0.12, 1100), (x0 + width * 0.16, 760), (x0 + width * 0.14, 440), (x0 + width * 0.06, 300),
                      (x0 - 20, 330))
        P = strip(post, 70)
        s_.occ(P)
        pen(s_, closed(P), 3.0)
        for k in range(6):
            flick(s_, seg(post[10 + k * 12] - (30, 0), post[10 + k * 12] + (30, 0)), w=1.2, a=0.6)
        wash(s_, P, HULL, 0.55)
        dk = np.array([(x0 + width * 0.1, 900), (X1 + 30, 900), (X1 + 30, 1100), (x0 + width * 0.1, 1100)])
        s_.occ(dk)
        pen(s_, seg((x0 + width * 0.1, 900), (X1 + 30, 900)), 3.0)
        wash(s_, dk, WOOD, 0.45)
        oar = strip(seg((x0 + width * 0.3, 640), (x0 + width * 0.42, 1100)), 20)
        s_.occ(oar)
        pen(s_, closed(oar), 2.4)
        wash(s_, oar, WOOD, 0.55)
        an.update(helm=(x0 + width * 0.32, 1000), point=(x0 + width * 0.45, yh), tiller=(x0 + width * 0.31, 680))
    else:
        raise ValueError(variant)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S9 Stabiae
def set_stabiae(sk, variant='shore', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='dusk',
                ash=0.0, pale=False, seed=91, ink_from=0.0, surf=0.4):
    """S9 Stabiae: the beach with pinned ships, Pomponianus's villa.
      'shore'      a beach under a bluff with the villa on top; ships loaded with chests ride at anchor, bows to the wind
                   that pins them in; high broken waves (surf 0..1); anchors meet (two figures' feet), ships, sail (where
                   the sailcloth is spread), villa, shoreline (y), dyn waves(u)
      'bath'       a door from which steam curls (126): anchors door, steam (start point), dyn steam(u)
      'dining'     three couches round a low table, lamps on stands; through the wide window the mountain (127-129):
                   anchors couches [(x, y)], window (box), servants (doorway feet), table
      'window'     the window close at night: the black slope of the mountain beyond (130): anchors slope [(x, y, r)]
                   for fx.slope_fire_items, frame (box)
      'courtyard'  a small courtyard, a closed bedroom door across it, servants' place with a lamp (132, 156):
                   anchors door, sill (rises with ash), servants
      'colonnade'  a colonnade (157): anchors columns [(x, y)] (lean them with fx.lean_angle), lamp_hang
      'hall'       a hall with a beamed roof (158, 159): anchors group [(x, y)], roof
      'door'       the door to outside, open on the falling stone (160): anchors door, outside (box)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    rng = np.random.default_rng(seed)
    lit = LIGHT[tod]['lamp'] or tod in ('night', 'dusk')
    lamps = []
    import fx
    if variant == 'shore':
        yh = 540
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        sea(R.L(2), x0, X1, yh, 820, a=0.6, wa=0.36)
        # the bluff and the villa on its top, at the left
        bl = R.L(3)
        bluff = smooth((x0 - 40, 360), (x0 + width * 0.22, 380), (x0 + width * 0.3, 520), (x0 + width * 0.36, 800))
        body = np.vstack([bluff, [(x0 + width * 0.36, 1100), (x0 - 40, 1100)]])
        bl.occ(body)
        pen(bl, bluff, 3.0)
        hatch(bl, body, ang=75, sp=18, w=1.0, a=0.35, total=0.4)
        wash(bl, body, OLIVE, 0.38)
        for k in range(4):
            vx = x0 + 40 + k * 110
            wall_block(bl, vx, 260 + (k % 2) * 20, vx + 100, 372, col=PLASTER, wa=0.45, w=2.0)
            roof_pitch(bl, vx, vx + 100, 260 + (k % 2) * 20, 30, wa=0.45)
        for k in range(5):
            column_ion(bl, x0 + 470 + k * 34, 372, 80, r=7, wa=0.3)
        # the beach
        bc = R.L(4)
        shore_y = 820
        beach = rect(x0 - 40, shore_y, X1 + 40, 1100)
        bc.occ(beach)
        pen(bc, wave(x0 - 40, X1 + 40, shore_y, 4, 160), 2.4)
        wash(bc, beach, OCHRE, 0.28)
        wash(bc, beach, ASH, 0.2 if tod != 'noon' else 0.0, k=1)
        for _ in range(60):
            x, y = rng.uniform(x0, X1), rng.uniform(shore_y + 20, 1080)
            flick(bc, seg((x, y), (x + rng.uniform(10, 30), y)), w=0.9, a=0.3)
        # ships at anchor, bows to the wind (pointing left, into the wind blowing onshore from the right)
        shp = []
        for k in range(4):
            sx, sy = x0 + width * (0.48 + 0.13 * k), yh + 110 + 40 * (k % 2)
            fx.ship_glyph(R.L(3), sx, sy, s=1.2 + 0.2 * (k % 2), f=-1, kind='merchant', sail=False)
            # chests on deck
            for j in range(2):
                bxx = sx + (j * 22 - 12) * 1.2
                P = rect(bxx - 8, sy - 30, bxx + 8, sy - 16)
                R.L(3).occ(P)
                ln(R.L(3), closed(P), w=1.2)
            ln(R.L(3), seg((sx - 70, sy - 4), (sx - 110, sy + 30)), w=1.0, a=0.6)    # anchor cable
            shp.append((sx, sy))
        an['dyn']['waves'] = lambda u, k=surf: [('s', np.stack([xs_, shore_y - 6 - k * 18 * np.abs(np.sin(xs_ / 70 + u * 2.2 + j))], 1), 1.6, 0.6, R.L0 + 41)
                                                for j in range(3) for xs_ in [np.linspace(x0, X1, 60) + j * 30]]
        an.update(meet=[(x0 + width * 0.55, 960), (x0 + width * 0.66, 960)], ships=shp, sail=(x0 + width * 0.6, 990),
                  villa=(x0 + 220, 300), shoreline=shore_y)
        an['ground'] = lambda x: 980.0
        if ash > 0:
            an['ground'] = deposit(R.L(7), x0 + width * 0.36, X1, 1020, ash, 135.0, seed=seed, fill_to=1100)
    elif variant in ('bath', 'courtyard', 'door'):
        floor = 880
        sky_light(sk, R, x0, X1, 0, 300, tod, an)
        if variant == 'courtyard':
            # an open court: the far wall with the bedroom door, a column each side, the sky above
            w0 = R.L(2)
            wall_block(w0, x0 + width * 0.18, 220, x0 + width * 0.82, floor, col=PLASTER, wa=0.45)
            tiles(w0, x0 + width * 0.18, x0 + width * 0.82, 220, h=34)
            d = door(w0, x0 + width * 0.5, floor, w2=90, h=320, open_=False)
            for xx in (x0 + width * 0.1, x0 + width * 0.9):
                column_ion(R.L(5), xx, floor + 40, 760, r=34)
            fl = R.L(3)
            F_ = rect(x0 - 30, floor, X1 + 30, 1100)
            fl.occ(F_)
            pen(fl, seg((x0 - 30, floor), (X1 + 30, floor)), 2.6)
            wash(fl, F_, STONE, 0.35)
            an.update(door=(x0 + width * 0.5, floor), servants=(x0 + width * 0.26, floor + 80), sill=(x0 + width * 0.5, floor))
            if lit:
                lamps.append((x0 + width * 0.3, floor - 120, 180))
            if ash > 0:
                an['ground'] = deposit(R.L(7), x0, X1, floor + 40, ash, 135.0, seed=seed, fill_to=1100)
            else:
                an['ground'] = lambda x: float(floor + 80)
        else:
            room(sk, R, x0, X1, -30, floor, seed=seed)
            c = R.L(5)
            dx = x0 + width * 0.5
            op = rect(dx - 170, floor - 560, dx + 170, floor)
            if variant == 'door':
                o = R.L(4)
                o.occ(op)
                wash(o, op, ASH, 0.5)
                wash(o, op, DARK, 0.3 if tod != 'noon' else 0.0, k=1)
                an['outside'] = (dx - 170, floor - 560, dx + 170, floor)
            else:
                wash(c, op, UMBERW, 0.45)
                an['dyn']['steam'] = lambda u, dx=dx: [('s', smooth(*[(dx - 60 + 60 * j + 18 * math.sin(u * 1.4 + j + t), floor - 520 - 70 * t)
                                                                       for t in np.linspace(0, 1, 6)]), 1.4, 0.55 * (1 - ((u * 0.4 + j / 3) % 1.0)), R.L0 + 41)
                                                       for j in range(3)]
                an['steam'] = (dx, floor - 520)
            pen(c, closed(op), 3.0)
            an['door'] = (dx, floor)
            an['ground'] = lambda x: float(floor + 60)
    elif variant in ('dining', 'window'):
        floor = 880
        sky_light(sk, R, x0, X1, 0, 300, tod, an)
        room(sk, R, x0, X1, -30, floor, seed=seed)
        w0 = R.L(3)
        if variant == 'dining':
            wb = (x0 + width * 0.32, 160, x0 + width * 0.68, 560)
        else:
            wb = (x0 + width * 0.12, 120, x0 + width * 0.88, 880)
        W_ = rect(*wb)
        w0.occ(W_)
        # the view: night sky, the dark mountain
        night_view = tod in ('lamp', 'night', 'black')
        wash(w0, W_, DARK if night_view else SKYW, 0.55 if night_view else 0.4)
        my = wb[3] - (wb[3] - wb[1]) * 0.12
        mx = (wb[0] + wb[2]) / 2
        cone = cone_profile(mx, my, (wb[2] - wb[0]) * 0.48, (wb[3] - wb[1]) * 0.42, seed=seed)
        body = np.vstack([cone, [(cone[-1][0], wb[3]), (cone[0][0], wb[3])]])
        pen(w0, cone, 2.6)
        wash(w0, body, DARK if night_view else OLIVE, 0.6 if night_view else 0.4, k=1)
        pen(w0, closed(W_), 3.0)
        for xx in np.linspace(wb[0], wb[2], 4)[1:-1]:
            ln(w0, seg((xx, wb[1]), (xx, wb[3])), w=2.4)
        sill = rect(wb[0] - 20, wb[3], wb[2] + 20, wb[3] + 24)
        w0.occ(sill)
        pen(w0, closed(sill), 2.2)
        wash(w0, sill, STONE, 0.5)
        sl = []
        for k in range(5):
            f = 0.2 + 0.15 * k
            x = cone[0][0] + (cone[-1][0] - cone[0][0]) * f
            yt = float(np.interp(x, cone[:, 0], cone[:, 1]))
            sl.append((x, yt + (my - yt) * rng.uniform(0.25, 0.6), (wb[2] - wb[0]) * 0.05))
        an.update(window=wb, slope=sl, frame=wb, summit=(float(cone[len(cone) // 2][0]), float(cone[len(cone) // 2][1])))
        if variant == 'dining':
            c = R.L(6)
            tb = table(c, x0 + width * 0.5, floor + 70, w=240, h=90, round_=True)
            cs = [couch(c, x0 + width * 0.22, floor + 90, w=380), couch(c, x0 + width * 0.78, floor + 90, w=380)]
            couch(R.L(7), x0 + width * 0.5, floor + 190, w=520)
            for xx in (x0 + width * 0.08, x0 + width * 0.92):
                lamp_stand(c, xx, floor + 60, h=360, lit=lit)
                if lit:
                    lamps.append((xx + 18, floor + 60 - 376, 220))
            an.update(couches=[(x0 + width * 0.22, floor + 10), (x0 + width * 0.78, floor + 10), (x0 + width * 0.5, floor + 110)],
                      table=(x0 + width * 0.5, floor - 20), servants=(x0 + width * 0.06, floor + 100))
        an['ground'] = lambda x: float(floor + 60)
    elif variant in ('colonnade', 'hall'):
        floor = 900
        sky_light(sk, R, x0, X1, 0, 300, tod, an)
        room(sk, R, x0, X1, 160, floor, seed=seed, panels=(variant == 'hall'))
        rf = R.L(3)
        beam_y = 160
        top = rect(x0 - 30, -30, X1 + 30, beam_y)
        rf.occ(top)
        wash(rf, top, WOOD, 0.45)
        for x in np.arange(x0, X1 + 60, 120):
            ln(rf, seg((x, -30), (x + 20, beam_y)), w=2.2, a=0.8)
        pen(rf, seg((x0 - 30, beam_y), (X1 + 30, beam_y)), 3.2)
        cols = []
        if variant == 'colonnade':
            for k in range(5):
                xx = x0 + width * (0.1 + 0.2 * k)
                column_ion(R.L(5), xx, floor + 20, floor + 20 - beam_y, r=30)
                cols.append((xx, floor + 20))
        an.update(columns=cols, lamp_hang=(x0 + width * 0.5, beam_y), roof=beam_y,
                  group=[(x0 + width * f, floor + 80) for f in (0.3, 0.42, 0.55, 0.68)])
        if lit:
            lamps.append((x0 + width * 0.5, beam_y + 250, 220))
        an['ground'] = lambda x: float(floor + 80)
    else:
        raise ValueError(variant)
    an['glows'] = lamps
    if LIGHT[tod]['lamp'] or tod in ('night',):
        gl = R.L(9)
        for (x, y, r) in lamps:
            lamp_glow(gl, x, y, r)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S10 Herculaneum's shore
def set_herculaneum(sk, variant='bluff', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='night',
                    ash=0.0, pale=False, seed=101, ink_from=0.0, buried=0.0):
    """S10 Herculaneum's shore.
      'bluff'   a neat town on its bluff above the beach, lamps in windows, hardly any ash on the roofs (136)
      'sheds'   from the sea: the beach and a row of arched vaults in the sea wall, the town above (176, 178);
                anchors arches [box (x0, y0, x1, y1)] (for fx.surge_blind), beach_y, crowd [(x, y)]
      'sea'     the dark water beyond, no hulls, a single upturned boat on the sand (177); anchors boat
      'section' the town in section, buried layer on layer: old beach to new surface (179); anchors bracket
                ((x, y_old_beach), (x, y_new_surface)); buried 0..1 the fill"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=60.0)
    rng = np.random.default_rng(seed)
    lit = tod in ('night', 'lamp', 'dusk')
    lamps = []
    if variant in ('bluff', 'sheds'):
        sky_light(sk, R, x0, X1, 0, 420, tod, an)
        beach_y = 900 if variant == 'sheds' else 860
        wall_top = 560 if variant == 'sheds' else 600
        # the town on top: house blocks, roofs, lit windows
        t = R.L(2)
        x = x0 - 30
        while x < X1:
            w_ = rng.uniform(140, 260)
            ytop = wall_top - rng.uniform(140, 260)
            wall_block(t, x, ytop, x + w_, wall_top, col=PLASTER, wa=0.42, w=2.0)
            roof_pitch(t, x + 6, x + w_ - 6, ytop, rng.uniform(26, 50), wa=0.42) if rng.random() < 0.7 else tiles(t, x, x + w_, ytop, h=20)
            for k in range(int(w_ // 90)):
                wx = x + 40 + k * 80
                wy = ytop + 70
                window(t, wx, wy, w2=12, h=24, lit=lit and rng.random() < 0.6)
                if lit:
                    lamps.append((wx, wy - 12, 60))
            x += w_ - 4
        # the sea wall with the arched sheds
        sw = R.L(4)
        wallP = rect(x0 - 30, wall_top, X1 + 30, beach_y)
        sw.occ(wallP)
        pen(sw, seg((x0 - 30, wall_top), (X1 + 30, wall_top)), 3.0)
        wash(sw, wallP, STONE, 0.45)
        arches = []
        if variant == 'sheds':
            n = 7
            for k in range(n):
                cx = x0 + width * (0.1 + 0.8 * k / (n - 1))
                a_ = arch(sw, cx, beach_y, 70, 250, dark=0.65)
                arches.append((cx - 70, beach_y - 250, cx + 70, beach_y))
        else:
            for yy in np.arange(wall_top + 40, beach_y, 50):
                flick(sw, seg((x0 - 30, yy), (X1 + 30, yy)), w=0.9, a=0.3)
        bc = R.L(5)
        beach = rect(x0 - 30, beach_y, X1 + 30, 980)
        bc.occ(beach)
        pen(bc, seg((x0 - 30, beach_y), (X1 + 30, beach_y)), 2.4)
        wash(bc, beach, OCHRE, 0.3)
        sea(R.L(6), x0, X1, 980, 1100, a=0.6, wa=0.4)
        an.update(arches=arches, beach_y=beach_y, crowd=[(x0 + width * f, beach_y + 50) for f in np.linspace(0.12, 0.88, 9)])
        an['ground'] = lambda x: float(beach_y + 50)
    elif variant == 'sea':
        sky_light(sk, R, x0, X1, 0, 520, tod, an)
        sea(R.L(2), x0, X1, 520, 860, a=0.55, wa=0.45)
        bc = R.L(4)
        beach = rect(x0 - 30, 860, X1 + 30, 1100)
        bc.occ(beach)
        pen(bc, wave(x0 - 30, X1 + 30, 860, 3, 140), 2.4)
        wash(bc, beach, OCHRE, 0.3)
        # an upturned boat on the sand
        bx, by = x0 + width * 0.55, 1000
        hull = smooth((bx - 260, by), (bx - 220, by - 90), (bx, by - 110), (bx + 220, by - 90), (bx + 270, by - 10), (bx + 260, by))
        body = np.vstack([hull, [(bx - 260, by)]])
        bc.occ(body)
        pen(bc, hull, 3.0)
        for k in range(4):
            flick(bc, smooth((bx - 220 + k * 10, by - 20 - k * 20), (bx, by - 30 - k * 22), (bx + 230 - k * 10, by - 24 - k * 18)), w=1.2, a=0.6)
        wash(bc, body, HULL, 0.55)
        an.update(boat=(bx, by - 110))
        an['ground'] = lambda x: 980.0
    elif variant == 'section':
        an['night'] = 0.0
        gy0 = 900
        k = 1.0 if buried <= 0 else buried
        t = R.L(2)
        x = x0 + 300
        while x < X1 - 200:
            w_ = rng.uniform(140, 220)
            ytop = 620 - rng.uniform(0, 120)
            wall_block(t, x, ytop, x + w_, 760, col=PLASTER, wa=0.35, w=2.0)
            roof_pitch(t, x + 6, x + w_ - 6, ytop, 30, wa=0.35)
            x += w_ + 10
        b = R.L(3)
        cliff = np.array([(x0 + 260, 760), (x0 + 260, gy0)])
        pen(b, poly((x0 - 30, gy0), (x0 + 200, gy0), (x0 + 260, 760), (X1 + 30, 760)), 2.6)
        wash(b, np.array([(x0 + 200, gy0), (x0 + 260, 760), (X1 + 30, 760), (X1 + 30, gy0 + 120), (x0 + 200, gy0 + 120)]), STONE, 0.35)
        # the fill: layer on layer up to the new surface, about 20 m (ppm 30 here)
        new_surface = gy0 - 20 * 30 * k
        for j in range(8):
            y1 = gy0 - j * 75 * k
            y0_ = gy0 - (j + 1) * 75 * k
            if y0_ < new_surface - 1:
                break
            P = rect(x0 - 30, y0_, X1 + 30, y1)
            wash(R.L(6), P, SURGE if j % 2 else PUMICE_G, 0.42, k=j)
            ln(R.L(6), seg((x0 - 30, y0_), (X1 + 30, y0_)), w=1.2, a=0.6)
        pen(R.L(7), seg((x0 - 30, new_surface), (X1 + 30, new_surface)), 2.6)
        hatch(R.L(7), rect(x0 - 30, new_surface, X1 + 30, gy0), ang=15, sp=26, w=0.8, a=0.2, total=0.3)
        bx_ = x0 + 120
        an.update(bracket=((bx_, gy0), (bx_, new_surface)), old_beach=(x0 + 100, gy0), ppm=30.0)
        an['ground'] = lambda x: float(new_surface)
    else:
        raise ValueError(variant)
    an['glows'] = lamps
    if lit and lamps:
        gl = R.L(9)
        for (x, y, r) in lamps[:16]:
            lamp_glow(gl, x, y, r)
    return R.finish(an)


# =================================================================== S11 the plan of Pompeii
def point_in(Pg, x, y):
    """ray-casting point-in-polygon"""
    Pg = np.asarray(Pg, float)
    xa, ya = Pg[:, 0], Pg[:, 1]
    xb, yb = np.roll(xa, -1), np.roll(ya, -1)
    c = ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya + 1e-12) + xa)
    return bool(np.count_nonzero(c) % 2)


PLAN_WALL = [(0.0, 0.36), (0.07, 0.14), (0.28, 0.03), (0.52, 0.0), (0.78, 0.04), (0.94, 0.17), (1.0, 0.44), (0.98, 0.72),
             (0.88, 0.9), (0.64, 0.97), (0.47, 0.92), (0.3, 0.88), (0.14, 0.78), (0.04, 0.6)]
PLAN_GATES = {'Herculaneum': (0.04, 0.24), 'Vesuvius': (0.47, 0.01), 'Nola': (0.99, 0.33), 'Sarno': (0.99, 0.6),
              'Nuceria': (0.74, 0.95), 'Stabiae': (0.47, 0.92), 'Marina': (0.02, 0.56)}


def set_plan(sk, variant='town', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=111, ink_from=0.0, box=(260, 160, 1660, 900), excavated=False, buried=False, dots=0, tod='modern'):
    """S11 the plan of Pompeii (a line diagram on paper): the walls and seven gates, the street grid, blocks, the forum,
    the theatres, the amphitheatre in the south-east corner.
      'town'   the plan; dots=N lays N solid people-dots inside the walls (035); excavated=True hatches the excavated
               two thirds and leaves one third blank (194, 274); buried=True lays a flat grey wash over all (271)
    box: the plan's box in world px. Anchors: P(fx, fy) -> world point (0..1 plan coords, north up), gates {name: (x,y)},
      forum, amphitheatre, theatre, wall (closed polyline), inside(x, y) -> bool, dots [(x, y)] (deterministic),
      dyn: dots(u, mode='solid'|'outline'|'left', k=1.0, seed=0) -> items (mode 'left': only share k stay, the rest
      walk out of the nearest gate over u); surge(u, k, heavy=False) -> items: the front crossing from the north, dots
      behind it turned to empty outlines (heavy=True goes over the wall, False dies against the north wall)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=LIGHT[tod]['night'])
    bx0, by0, bx1, by1 = box
    P = lambda fx_, fy: (bx0 + (bx1 - bx0) * fx_, by0 + (by1 - by0) * fy)
    rng = np.random.default_rng(seed)
    wallP = np.array([P(*q) for q in PLAN_WALL])
    wl = wallP
    for _ in range(4):      # Chaikin corner cutting on the closed ring
        Q = np.roll(wl, -1, axis=0)
        wl = np.stack([0.75 * wl + 0.25 * Q, 0.25 * wl + 0.75 * Q], 1).reshape(-1, 2)
    wl = closed(wl)
    inside = lambda x, y: point_in(wl, x, y)
    s_ = R.L(2)
    # blocks (insulae): a grid of small rectangles clipped to the walls
    xs = np.linspace(bx0, bx1, 19)
    ys = np.linspace(by0, by1, 11)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if inside(cx, cy) and rng.random() < 0.94:
                q = rect(xs[i] + 6, ys[j] + 6, xs[i + 1] - 6, ys[j + 1] - 6)
                ln(s_, closed(q), w=1.0, a=0.55)
                wash(s_, q, STONE, 0.18)
    # the main streets
    for fy in (0.35, 0.6):
        ln(s_, seg(P(0.0, fy), P(1.0, fy)), w=2.0, a=0.85)
    for fx_ in (0.3, 0.47, 0.73):
        ln(s_, seg(P(fx_, 0.0), P(fx_, 1.0)), w=2.0, a=0.85)
    # the wall over the streets' ends: paper outside
    out = R.L(3)
    w0x, w0y = wl[0]
    outside = np.vstack([wl, [(w0x, w0y), (bx0 - 300, w0y), (bx0 - 300, by1 + 300), (bx1 + 300, by1 + 300),
                              (bx1 + 300, by0 - 300), (bx0 - 300, by0 - 300), (bx0 - 300, w0y)]])
    out.occ(outside)
    pen(out, wl, 4.2)
    snapped = {}
    for name, q in PLAN_GATES.items():
        g0 = np.array(P(*q))
        gx, gy = wl[int(np.argmin(np.hypot(*(wl - g0).T)))]
        snapped[name] = (float(gx), float(gy))
        out.inkfill(rect(gx - 9, gy - 9, gx + 9, gy + 9), a=0.95, dur=0.1)
    # forum, theatres, amphitheatre
    pl = R.L(4)
    fo = rect(*P(0.2, 0.47), *P(0.27, 0.63))
    pl.occ(fo)
    pen(pl, closed(fo), 2.2)
    wash(pl, fo, OCHRE, 0.35)
    th = np.vstack([[P(0.46, 0.84)], arc(*P(0.5, 0.84), (bx1 - bx0) * 0.04, (by1 - by0) * 0.07, 180, 360, 16), [P(0.54, 0.84)]])
    pl.occ(closed(th))
    pen(pl, closed(th), 2.0)
    wash(pl, closed(th), OCHRE, 0.35)
    am = ellpoly(*P(0.9, 0.76), (bx1 - bx0) * 0.045, (by1 - by0) * 0.07, 28)
    pl.occ(am)
    pen(pl, closed(am), 2.4)
    ln(pl, closed(ellpoly(*P(0.9, 0.76), (bx1 - bx0) * 0.025, (by1 - by0) * 0.04, 20)), w=1.4)
    wash(pl, am, OCHRE, 0.35)
    if excavated:
        ex = R.L(2)
        ex.on(R.L0 + 2.5)
        # the unexcavated third: the north-east and the east (blank paper with a dashed edge)
        un = np.array([P(0.62, 0.0), P(1.05, 0.0), P(1.05, 1.0), P(0.8, 1.0), P(0.8, 0.62), P(0.62, 0.45)])
        ex.occ(un)
        dashed(ex, np.array([P(0.62, 0.02), P(0.62, 0.45), P(0.8, 0.62), P(0.8, 0.98)]), w=2.0)
        hatch(ex, np.array([P(0.0, 0.0), P(0.62, 0.0), P(0.62, 0.45), P(0.8, 0.62), P(0.8, 1.0), P(0.0, 1.0)]), ang=35, sp=16,
              w=0.9, a=0.3, total=0.5)
    if buried:
        wash(R.L(8), wobbly(rect(bx0 - 60, by0 - 60, bx1 + 60, by1 + 60), 10, rng), ASH, 0.6)
    # the dots (deterministic)
    D = []
    tries = 0
    rr = np.random.default_rng(seed + 5)
    while len(D) < max(dots, 600) and tries < 20000:
        x, y = rr.uniform(bx0, bx1), rr.uniform(by0, by1)
        if inside(x, y):
            D.append((x, y))
        tries += 1
    gates = snapped
    if dots:
        dl = R.L(6)
        for (x, y) in D[:dots]:
            dl.inkfill(ellpoly(x, y, 4.5, 4.5, 8), a=0.9, dur=0.04)

    def dots_items(u, mode='solid', k=1.0, n=None, seed2=0, L=R.L0 + 41):
        n = n or dots or 300
        items = []
        rq = np.random.default_rng(seed2)
        names = list(gates)
        for i, (x, y) in enumerate(D[:n]):
            stay = rq.random() < k
            if mode == 'left' and not stay:
                g = gates[min(names, key=lambda nm: (gates[nm][0] - x) ** 2 + (gates[nm][1] - y) ** 2)]
                f = min(1.0, u * 0.25 * rq.uniform(0.6, 1.4))
                x, y = x + (g[0] - x) * f * 1.15, y + (g[1] - y) * f * 1.15
                if f >= 1.0:
                    continue
            if mode == 'outline':
                items.append(('s', ell(x, y, 4.5, 4.5, 0, 8), 1.2, 0.85, L))
            else:
                items.append(('k', ellpoly(x, y, 4.5, 4.5, 8), 0.9, L))
        return items

    def surge_items_(u, k, heavy=False, n=None, L=R.L0 + 42):
        n = n or dots or 300
        yf = by0 - 80 + (by1 - by0 + 200) * k if heavy else by0 - 80 + 120 * min(1.0, k)
        xs_ = np.linspace(bx0 - 80, bx1 + 80, 40)
        edge = yf + 18 * np.sin(xs_ / 60 + u * 2)
        top = by0 - 200
        poly_ = np.vstack([[(bx0 - 80, top), (bx1 + 80, top)], np.stack([xs_, edge], 1)[::-1]])
        items = [('w', poly_, SURGE, 0.55, L), ('s', np.stack([xs_, edge], 1), 2.0, 0.85, L + 0.1)]
        for (x, y) in D[:n]:
            if heavy and y < yf:
                items.append(('f', ellpoly(x, y, 6, 6, 8), 1.0, L + 0.2))
                items.append(('s', ell(x, y, 4.5, 4.5, 0, 8), 1.2, 0.9, L + 0.3))
        return items
    an['dyn'].update(dots=dots_items, surge=surge_items_)
    an.update(P=P, gates=gates, forum=P(0.235, 0.55), amphitheatre=P(0.9, 0.76), theatre=P(0.5, 0.82), wall=wl,
              inside=inside, dots=D, box=box)
    return R.finish(an)


# =================================================================== S12 Misenum by night and morning
def set_misenum_night(sk, variant='house', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None,
                      tod='lamp', ash=0.0, pale=False, seed=121, ink_from=0.0, sea_k=0.0):
    """S12 Misenum by night and next morning (76-85, 95).
      'house'      the house at night, one lit window (the boy's back at his table inside it): anchors window (box),
                   desk (inside the window: the boy's seat), door
      'courtyard'  the small courtyard between the house and the sea, a bench (219-222): anchors bench, seats
                   [(x, y) x2], stride (where the friend strides in from), sea
      'street'     tall house fronts leaning in over a narrow street, first light (224): anchors lane [(x, y)] (toward
                   the edge of town), crowd (box)
      'road'       open ground outside the town, the road, carts (225, 231-233): anchors road_y, cart (x, y), lane,
                   back (the bay behind, for the black bank)
      'shore'      the beach and the sea; dyn sea(u, k) draws the waterline drawn back (226); anchors fish [(x, y)]
      'roadside'   the side of the road where two sit as the crowd passes (234, 241, 275): anchors seats, feet (the
                   crowd's feet line)
      'landscape'  the grey day: road, walls, trees, roofs rounded over with pale grey like snow (244); anchors pair
      'sky'        a flat dull sun disc behind haze, pale ochre (243): anchors sun
    tod: 'lamp' (night), 'black', 'dawn', 'greyday'. ash in metres (the drift at their feet)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), ppm=135.0)
    rng = np.random.default_rng(seed)
    lamps = []
    lit = LIGHT[tod]['lamp']
    snow = variant == 'landscape'
    if variant == 'house':
        sky_light(sk, R, x0, X1, 0, 500, tod, an)
        h_ = R.L(2)
        wall_block(h_, x0 + width * 0.12, 260, x0 + width * 0.88, 900, col=PLASTER, wa=0.5)
        roof_pitch(h_, x0 + width * 0.12, x0 + width * 0.88, 260, 110, wa=0.45)
        wb = (x0 + width * 0.4, 430, x0 + width * 0.6, 660)
        W_ = rect(*wb)
        h_.occ(W_)
        pen(h_, closed(W_), 3.0)
        wash(h_, W_, OCHRE, 0.65)
        door(h_, x0 + width * 0.22, 900, w2=60, h=260)
        window(h_, x0 + width * 0.76, 560, w2=30, h=60, lit=False, shutter=True)
        g = R.L(4)
        G = rect(x0 - 30, 900, X1 + 30, 1100)
        g.occ(G)
        pen(g, seg((x0 - 30, 900), (X1 + 30, 900)), 2.6)
        wash(g, G, STONE, 0.35)
        lamps.append(((wb[0] + wb[2]) / 2, (wb[1] + wb[3]) / 2, 260))
        an.update(window=wb, desk=((wb[0] + wb[2]) / 2, wb[3]), door=(x0 + width * 0.22, 900))
        an['ground'] = lambda x: 980.0
    elif variant in ('courtyard', 'roadside', 'landscape', 'road'):
        yh = 560
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        if variant == 'courtyard':
            sea(R.L(1), x0, X1, yh, 720, a=0.5, wa=0.35)
            w_ = R.L(3)
            wall_block(w_, x0 - 30, 620, X1 + 30, 760, col=STONE, wa=0.42, w=2.4)
            wall_block(w_, x0 - 30, 200, x0 + width * 0.18, 960, col=PLASTER, wa=0.45)
            door(w_, x0 + width * 0.09, 960, w2=60, h=260, open_=True)
            fl = R.L(4)
            F_ = rect(x0 - 30, 960, X1 + 30, 1100)
            fl.occ(F_)
            pen(fl, seg((x0 - 30, 960), (X1 + 30, 960)), 2.4)
            wash(fl, F_, STONE, 0.35)
            b = bench(R.L(5), x0 + width * 0.55, 980, w=420, h=80)
            an.update(bench=b['seat'], seats=[(x0 + width * 0.5, 980), (x0 + width * 0.6, 980)], stride=(x0 + width * 0.09, 1000),
                      sea=(x0 + width * 0.5, 640))
            an['ground'] = lambda x: 1000.0
        else:
            far = R.L(1)
            if variant == 'road':
                sea(far, x0, X1, yh, 700, a=0.5, wa=0.35)
                ridge(far, [(x0 - 40, yh - 6), (x0 + width * 0.3, yh - 30), (x0 + width * 0.5, yh - 4)], col=OLIVE, wa=0.25,
                      base=yh + 2, shade=0.2)
            else:
                ridge(far, [(x0 - 40, yh), (x0 + width * 0.4, yh - 60), (x0 + width * 0.7, yh - 20), (X1 + 40, yh - 50)],
                      col=OLIVE, wa=0.3, base=800, shade=0.2)
            # roadside things: a field wall, trees, a few roofs
            mid = R.L(3)
            for k, x in enumerate(np.linspace(x0 + 80, X1 - 100, 5)):
                if variant == 'landscape' or k % 2:
                    umbrella_pine(mid, x, 760, h=rng.uniform(220, 300), seed=k) if k % 2 else cypress(mid, x, 760, h=200)
            if variant in ('landscape', 'roadside'):
                for k in range(3):
                    xx = x0 + width * (0.15 + 0.3 * k)
                    wall_block(mid, xx, 640, xx + 180, 760, col=PLASTER, wa=0.4, w=2.0)
                    roof_pitch(mid, xx, xx + 180, 640, 40, wa=0.4)
            rd = R.L(4)
            road_y = 860
            G = rect(x0 - 30, 760, X1 + 30, 1100)
            rd.occ(G)
            pen(rd, seg((x0 - 30, 760), (X1 + 30, 760)), 2.4)
            wash(rd, G, SAGE, 0.3)
            rp = rect(x0 - 30, road_y - 40, X1 + 30, road_y + 80)
            ln(rd, seg((x0 - 30, road_y - 40), (X1 + 30, road_y - 40)), w=1.8)
            ln(rd, seg((x0 - 30, road_y + 80), (X1 + 30, road_y + 80)), w=1.8)
            wash(rd, rp, OCHRE, 0.28, k=1)
            for k in range(14):
                bush(rd, x0 + rng.uniform(0, width), road_y + rng.uniform(120, 200), r=rng.uniform(20, 40), wa=0.3)
            an.update(road_y=road_y, lane=[(x0 - 60, road_y + 40), (X1 + 60, road_y + 40)], cart=(x0 + width * 0.5, road_y + 30),
                      back=(x0, 200, X1, yh), seats=[(x0 + width * 0.42, road_y + 160), (x0 + width * 0.5, road_y + 160)],
                      feet=road_y + 40, pair=(x0 + width * 0.45, road_y + 60))
            an['ground'] = lambda x, road_y=road_y: float(road_y + 40)
            if snow:
                # everything rounded over with pale grey, like snow
                sn = R.L(7)
                for k in range(3):
                    xx = x0 + width * (0.15 + 0.3 * k)
                    pumice_heap(sn, xx - 20, xx + 200, 642, 50, seed=k, col=PUMICE_W)
                for x in np.linspace(x0 + 80, X1 - 100, 5):
                    pumice_heap(sn, x - 90, x + 90, 700, 40, seed=int(x), col=PUMICE_W)
                ash = max(ash, 0.3)
        if ash > 0:
            an['ground'] = deposit(R.L(8), x0, X1, (an.get('road_y', 960) + 40) if variant != 'courtyard' else 960, ash, 135.0,
                                   seed=seed, fill_to=1100)
    elif variant == 'street':
        sky_light(sk, R, x0, X1, 0, 200, tod, an)
        s_ = R.L(2)
        # two rows of tall fronts in steep perspective, leaning in
        vx, vy = x0 + width * 0.5, 420
        for sg in (-1, 1):
            xe = x0 + width * (0.5 + sg * 0.62)
            P = np.array([(xe, -40), (vx + sg * 70, 120), (vx + sg * 70, 560), (xe, 1100)])
            s_.occ(P)
            pen(s_, P, 3.0)
            for k in range(1, 6):
                f = k / 6
                top = np.array([xe, -40]) + (np.array([vx + sg * 70, 120]) - np.array([xe, -40])) * f
                bot = np.array([xe, 1100]) + (np.array([vx + sg * 70, 560]) - np.array([xe, 1100])) * f
                ln(s_, np.array([top, bot]), w=1.4, a=0.6)
                # a door and a window per bay
                dt = bot + (top - bot) * 0.25
                flick(s_, np.array([bot + (top - bot) * 0.02, dt]), w=1.2, a=0.7)
            wash(s_, P, PLASTER, 0.45)
            wash(s_, P, UMBERW, 0.18, k=1)
        st = R.L(3)
        road = np.array([(vx - 70, 560), (vx + 70, 560), (x0 + width * 0.8, 1100), (x0 + width * 0.2, 1100)])
        st.occ(road)
        wash(st, road, STONE, 0.4)
        ln(st, seg((vx - 70, 560), (x0 + width * 0.2, 1100)), w=1.6)
        ln(st, seg((vx + 70, 560), (x0 + width * 0.8, 1100)), w=1.6)
        an.update(lane=[(vx, 600), (vx, 1050)], crowd=(x0 + width * 0.3, 700, x0 + width * 0.7, 1080))
        an['ground'] = lambda x: 1000.0
    elif variant == 'shore':
        yh = 420
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        sea(R.L(2), x0, X1, yh, 700, a=0.55, wa=0.4)
        bc = R.L(4)
        beach = rect(x0 - 30, 700, X1 + 30, 1100)
        bc.occ(beach)
        pen(bc, wave(x0 - 30, X1 + 30, 700, 3, 180), 2.4)
        wash(bc, beach, OCHRE, 0.28)
        import fx as _fx
        an['dyn']['sea'] = lambda u, k: _fx.sea_back_items(u, k, x0, X1, 700, 980, L=R.L0 + 41)
        an.update(fish=[(x0 + width * f, rng.uniform(800, 960)) for f in (0.2, 0.33, 0.45, 0.6, 0.72, 0.84)], water_y=700)
        an['ground'] = lambda x: 1040.0
    elif variant == 'sky':
        sky_light(sk, R, x0, X1, 0, 900, tod, an)
        sk_ = R.L(2)
        sx, sy = x0 + width * 0.55, 380
        D_ = ellpoly(sx, sy, 110, 110, 40)
        sk_.occ(D_)
        ln(sk_, closed(D_), w=1.6, a=0.6)
        wash(sk_, D_, OCHRE, 0.45)
        soft_band(sk_, x0, X1, 200, 600, SMOKE, 0.35, n=4, amp=40, seed=seed, delay=0.4)
        ridge(R.L(3), [(x0 - 40, 900), (x0 + width * 0.5, 860), (X1 + 40, 890)], col=PUMICE_G, wa=0.35, base=1100, shade=0.1)
        an.update(sun=(sx, sy))
    else:
        raise ValueError(variant)
    an['glows'] = lamps
    if lit and lamps:
        gl = R.L(9)
        for (x, y, r) in lamps:
            lamp_glow(gl, x, y, r)
    ground_light(sk, R, x0, X1, 0, 1080, tod)
    return R.finish(an)


# =================================================================== S13 the desk
def _desk_surface(sk, R, x0, X1, y=620, col=WOOD):
    d = R.L(1)
    P = rect(x0 - 40, y, X1 + 40, 1110)
    d.occ(P)
    pen(d, seg((x0 - 40, y), (X1 + 40, y)), 3.0)
    for k in range(7):
        flick(d, wave(x0 - 40, X1 + 40, y + 60 + 64 * k, 2, 240), w=0.9, a=0.28)
    wash(d, P, col, 0.42)
    wall = rect(x0 - 40, -40, X1 + 40, y)
    d.occ(wall)
    wash(d, wall, PLASTER, 0.35)
    return y


def written_leaf(sk, x, y, w, h, rows=10, a=0.85, seed=0, col=CREAMW, ang=0.0, hand='latin', box_row=None, under=None):
    """a written leaf (papyrus, parchment or print): ruled rows of written strokes (no real words); box_row draws a
    box round one row; under underlines one row. Returns row ys"""
    rng = np.random.default_rng(seed)
    P = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    if ang:
        P = rot(P, (x, y), ang)
    sk.occ(P)
    pen(sk, closed(P), 2.2, a)
    wash(sk, P, col, 0.55)
    ys = []
    for r in range(rows):
        yy = y - h / 2 + h * 0.12 + (h * 0.78) * r / max(1, rows - 1)
        xa = x - w / 2 + w * 0.1
        xe = x + w / 2 - w * 0.1 - (rng.uniform(0, w * 0.3) if r == rows - 1 else 0)
        while xa < xe:
            L = rng.uniform(w * 0.04, w * 0.12) if hand != 'print' else rng.uniform(w * 0.05, w * 0.1)
            q = seg((xa, yy), (min(xe, xa + L), yy + (rng.uniform(-0.8, 0.8) if hand != 'print' else 0)), 3)
            if ang:
                q = rot(q, (x, y), ang)
            sk.items.append(('s', q, 1.3 if hand != 'print' else 2.0, 0.75, sk.layer, sk.t, 0.04))
            sk.t += 0.008
            xa += L + w * 0.018
        ys.append(yy)
        if box_row == r:
            B = rect(x - w / 2 + w * 0.07, yy - h * 0.04, x + w / 2 - w * 0.07, yy + h * 0.04)
            ln(sk, closed(rot(B, (x, y), ang) if ang else B), w=2.0, a=0.95)
        if under == r:
            q = seg((x - w / 2 + w * 0.1, yy + h * 0.025), (x + w / 2 - w * 0.2, yy + h * 0.025))
            ln(sk, rot(q, (x, y), ang) if ang else q, w=2.0, a=0.95)
    return ys


def set_desk(sk, variant='tablet', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
             pale=False, seed=131, ink_from=0.0):
    """S13 the desk (scrolls, tablets, letters, books: no real words are written, only ruled strokes; lettering is
    the card builder's).
      'tablet'       the boy's tablet and stylus, a scroll beside it (011, 102): anchors tablet, line_end (where the
                     writing line runs off: to the horizon), stylus
      'letter'       the older man's desk decades later: a papyrus letter, a pen and inkpot, a lamp (063, 223, 247, 248):
                     anchors letter, rows [y], pen, lamp
      'shelves'      a wall of scroll pigeonholes (097): anchors holes [(x, y)] (37+ cells, tick them), shelf box
      'scroll'       an unrolling scroll with a line to underline (037, 044, 098): anchors rows [y], margin (x, y) for a
                     small sketch, under (y of row 3)
      'title_page'   the letter beside an eighteenth-century printed title page (064): anchors page, letter
      'two_letters'  two letters side by side (094, 249): anchors left, right, rows_l, rows_r
      'journals'     two journal pages side by side (180, 181): anchors left, right, gap (between them)
      'inscriptions' two stone slabs with a name cut in capitals as ruled strokes (199): anchors left, right
      'manuscripts'  three manuscript leaves in different hands, the date line boxed (254, 255): anchors leaves
                     [(x, y)], boxes [box]
      'book'         a modern printed book page with one sentence underlined (252): anchors page, under
      'chest'        a chest with the tablet put away, a row of year notches ruled along the desk edge (246):
                     anchors chest, notches [(x, y)]"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=LIGHT[tod]['night'])
    rng = np.random.default_rng(seed)
    cx = x0 + width / 2
    if variant == 'tablet':
        y = _desk_surface(sk, R, x0, X1, 520)
        c = R.L(3)
        sc = scroll_prop(c, x0 + width * 0.3, 780, w=560, s=1.6, lines=5, seed=seed)
        tb = tablet_prop(c, x0 + width * 0.7, 820, s=2.0, written=0.55, seed=seed)
        st = seg((x0 + width * 0.82, 1000), (x0 + width * 0.92, 760))
        ln(c, st, w=4.0)
        an.update(tablet=(x0 + width * 0.7, 820), line_end=tb['end'], stylus=(x0 + width * 0.82, 1000), scroll=(x0 + width * 0.3, 700))
    elif variant == 'letter':
        y = _desk_surface(sk, R, x0, X1, 480)
        c = R.L(3)
        rows = written_leaf(c, cx - 80, 780, 820, 480, rows=9, seed=seed, ang=-0.03)
        ink_ = ellpoly(x0 + width * 0.78, 640, 50, 18, 20)
        c.occ(np.vstack([ink_[:10], [(x0 + width * 0.78 + 50, 720), (x0 + width * 0.78 - 50, 720)]]))
        pen(c, smooth((x0 + width * 0.78 - 50, 640), (x0 + width * 0.78 - 56, 700), (x0 + width * 0.78, 726), (x0 + width * 0.78 + 56, 700),
                      (x0 + width * 0.78 + 50, 640)), 2.4)
        ln(c, closed(ink_), w=1.8)
        wash(c, smooth((x0 + width * 0.78 - 50, 640), (x0 + width * 0.78 - 56, 700), (x0 + width * 0.78, 726), (x0 + width * 0.78 + 56, 700),
                       (x0 + width * 0.78 + 50, 640)), TERRA, 0.5)
        ln(c, seg((x0 + width * 0.74, 600), (x0 + width * 0.86, 420)), w=3.0)
        lp = lamp_oil(c, x0 + width * 0.12, 600, 2.4, lit=True)
        an.update(letter=(cx - 80, 780), rows=rows, pen=(x0 + width * 0.8, 520), lamp=lp)
    elif variant == 'shelves':
        sh = R.L(2)
        B = rect(x0 + 120, 60, X1 - 120, 1020)
        sh.occ(B)
        pen(sh, closed(B), 3.0)
        wash(sh, B, WOOD, 0.45)
        holes = []
        nc, nr = 10, 5
        for j in range(nr):
            for i in range(nc):
                hx0 = x0 + 150 + i * (width - 300) / nc
                hy0 = 90 + j * 930 / nr
                H_ = rect(hx0 + 6, hy0 + 6, hx0 + (width - 300) / nc - 6, hy0 + 930 / nr - 6)
                sh.occ(H_)
                ln(sh, closed(H_), w=1.6)
                wash(sh, H_, DARK, 0.4)
                # rolls seen end-on: small circles
                hc = ((H_[0] + H_[2]) / 2)
                for q in range(int(rng.integers(3, 7))):
                    rx_ = hc[0] + rng.uniform(-40, 40)
                    ry_ = H_[2][1] - 18 - rng.uniform(0, 80)
                    P = ellpoly(rx_, ry_, 14, 14, 12)
                    sh.occ(P)
                    ln(sh, closed(P), w=1.2)
                    wash(sh, P, OCHRE, 0.55)
                holes.append((float(hc[0]), float(hc[1])))
        an.update(holes=holes, shelf=(x0 + 120, 60, X1 - 120, 1020))
    elif variant == 'scroll':
        _desk_surface(sk, R, x0, X1, 420)
        c = R.L(3)
        rows = written_leaf(c, cx, 760, 1200, 420, rows=8, seed=seed)
        for xe in (cx - 620, cx + 620):
            Rr = ellpoly(xe, 760, 40, 230, 24)
            c.occ(Rr)
            pen(c, closed(Rr), 2.6)
            wash(c, Rr, OCHRE, 0.5)
        an.update(rows=rows, under=rows[3], margin=(cx + 470, 620), sheet=(cx - 600, 550, cx + 600, 970))
    elif variant in ('title_page', 'two_letters', 'journals', 'book'):
        _desk_surface(sk, R, x0, X1, 360)
        c = R.L(3)
        if variant == 'title_page':
            rl = written_leaf(c, x0 + width * 0.3, 720, 520, 600, rows=12, seed=seed, ang=-0.04)
            P = rect(x0 + width * 0.53, 420, x0 + width * 0.86, 1020)
            c.occ(P)
            pen(c, closed(P), 2.4)
            wash(c, P, CREAMW, 0.6)
            px_ = (P[0][0] + P[1][0]) / 2
            # printed title page: a big first line, rules, a printer's ornament, smaller lines, a date line
            for k, (yy, wd, th) in enumerate(((500, 0.8, 7), (560, 0.6, 4), (620, 0.7, 4), (740, 0.5, 3), (790, 0.4, 3), (960, 0.3, 4))):
                L_ = (P[1][0] - P[0][0]) * wd
                ln(c, seg((px_ - L_ / 2, yy), (px_ + L_ / 2, yy)), w=th, a=0.8)
            ln(c, seg((px_ - 140, 680), (px_ + 140, 680)), w=1.2)
            ln(c, seg((px_ - 140, 688), (px_ + 140, 688)), w=1.2)
            for sg in (-1, 1):
                flick(c, arc(px_ + sg * 30, 870, 26, 16, 0, 330, 12), w=1.4, a=0.8)
            an.update(page=(px_, 720), letter=(x0 + width * 0.3, 720))
        elif variant in ('two_letters', 'journals'):
            col = CREAMW if variant == 'two_letters' else (236, 232, 222)
            hand = 'latin' if variant == 'two_letters' else 'print'
            rl = written_leaf(c, x0 + width * 0.3, 720, 600, 640, rows=11, seed=seed, col=col, hand=hand, ang=-0.02)
            rr = written_leaf(c, x0 + width * 0.7, 720, 600, 640, rows=11, seed=seed + 1, col=col, hand=hand, ang=0.02)
            if variant == 'journals':
                # a flame mark on one, a bone outline with a scale on the other
                fl = smooth((x0 + width * 0.3 - 30, 560), (x0 + width * 0.3 - 40, 500), (x0 + width * 0.3, 440), (x0 + width * 0.3 + 40, 500),
                            (x0 + width * 0.3 + 30, 560), (x0 + width * 0.3 - 30, 560))
                wash(c, fl, OCHRE, 0.5)
                ln(c, fl, w=2.0)
                bx_, by_ = x0 + width * 0.7, 500
                bone = np.vstack([arc(bx_ - 110, by_, 22, 26, 90, 270, 10), arc(bx_ + 110, by_, 22, 26, -90, 90, 10)])
                ln(c, closed(bone), w=2.2)
                ln(c, seg((bx_ - 120, by_ + 60), (bx_ + 120, by_ + 60)), w=1.6)
                for k in range(7):
                    flick(c, seg((bx_ - 120 + k * 40, by_ + 60), (bx_ - 120 + k * 40, by_ + 70 + 8 * (k % 2))), w=1.2, a=0.9)
            an.update(left=(x0 + width * 0.3, 720), right=(x0 + width * 0.7, 720), rows_l=rl, rows_r=rr, gap=(cx, 720))
        else:
            rl = written_leaf(c, cx - 280, 720, 520, 680, rows=14, seed=seed, col=(242, 238, 228), hand='print', under=6)
            rr = written_leaf(c, cx + 280, 720, 520, 680, rows=14, seed=seed + 1, col=(242, 238, 228), hand='print')
            pen(c, seg((cx, 380), (cx, 1060)), 2.0)
            an.update(page=(cx - 280, 720), under=rl[6])
    elif variant == 'inscriptions':
        _desk_surface(sk, R, x0, X1, 360, col=STONE)
        c = R.L(3)
        for k, xx in enumerate((x0 + width * 0.28, x0 + width * 0.72)):
            P = rect(xx - 300, 440, xx + 300, 900)
            c.occ(P)
            pen(c, closed(P), 3.2)
            wash(c, P, STONE, 0.55)
            for _ in range(30):
                flick(c, ell(xx + rng.uniform(-280, 280), rng.uniform(460, 880), 3, 2, 0, 6), w=0.8, a=0.4)
            for r in range(3):
                yy = 540 + r * 110
                nlet = 7 - r * 2
                for i in range(nlet):
                    lx = xx - nlet * 30 + i * 60
                    flick(c, seg((lx, yy), (lx, yy + 70)), w=3.6, a=0.75)
                    flick(c, seg((lx - 14, yy), (lx + 14, yy)), w=2.4, a=0.7)
        an.update(left=(x0 + width * 0.28, 560), right=(x0 + width * 0.72, 560))
    elif variant == 'manuscripts':
        _desk_surface(sk, R, x0, X1, 360)
        c = R.L(3)
        leaves, boxes = [], []
        for k, xx in enumerate((x0 + width * 0.2, x0 + width * 0.5, x0 + width * 0.8)):
            ang = (-0.05, 0.02, 0.06)[k]
            rows = written_leaf(c, xx, 720, 480, 620, rows=10, seed=seed + k, col=(230, 214, 180), ang=ang, box_row=4 + (k % 2))
            leaves.append((xx, 720))
            yy = rows[4 + (k % 2)]
            boxes.append((xx - 220, yy - 25, xx + 220, yy + 25))
        an.update(leaves=leaves, boxes=boxes)
    elif variant == 'chest':
        _desk_surface(sk, R, x0, X1, 520)
        c = R.L(3)
        strongbox(c, x0 + width * 0.4, 900, s=2.6, open_=True)
        tablet_prop(c, x0 + width * 0.4, 560, s=1.2, written=1.0, seed=seed, ang=0.1)
        nts = []
        for k in range(30):
            xx = x0 + 120 + k * (width - 240) / 29
            flick(c, seg((xx, 1000), (xx, 1030 + (14 if k % 5 == 0 else 0))), w=2.0, a=0.9)
            nts.append((xx, 1000))
        an.update(chest=(x0 + width * 0.4, 700), notches=nts)
    else:
        raise ValueError(variant)
    return R.finish(an)


# =================================================================== S14 the sea horizon (hand-off)
def set_horizon(sk, variant='ships', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
                pale=False, seed=141, ink_from=0.0, n=7, stop_x=None):
    """S14 the bare sea horizon of the hand-off and the end card (282, 283): 'ships' a row of small ship silhouettes
    in stiff profile that have stopped short of the shore (a strip of coast at the far left); 'empty' the bare horizon.
    Leave the right half clear for the end card. anchors ships [(x, y)], horizon"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    yh = 640
    sky_light(sk, R, x0, X1, 0, yh, tod, an)
    sea(R.L(2), x0, X1, yh, 1100, a=0.65, wa=0.32)
    ridge(R.L(3), [(x0 - 40, yh - 30), (x0 + 120, yh - 24), (x0 + 260, yh - 6), (x0 + 330, yh + 2)], col=OLIVE, wa=0.3,
          base=yh + 3, shade=0.2)
    shp = []
    if variant == 'ships':
        import fx
        for k in range(n):
            x = x0 + 470 + k * 120
            fx.ship_glyph(R.L(4), x, yh + 22 + (k % 2) * 6, s=0.9, f=-1, kind='galley', sail=True)
            shp.append((x, yh + 22))
    an.update(ships=shp, horizon=yh)
    return R.finish(an)


# =================================================================== S15 Pompeii after
def lying_outline(cx, cy, s=1.0, curled=0.5):
    """a lying human shape as ONE smooth outline with no features (the hollow in the ash, the white cast): head,
    body, one arm drawn up toward the face, knees a little drawn up (curled 0..1). Returns an Nx2 closed polygon."""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    T = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    parts = [Point(*T([(-330, -20)])[0]).buffer(48 * s, 16),
             LineString(T([(-270, -6), (-120, 6), (40, 14)])).buffer(62 * s, 12),
             LineString(T([(40, 14), (150, -10 - 50 * curled), (230, 30 * curled)])).buffer(36 * s, 12),
             LineString(T([(40, 30), (160, 40 - 30 * curled), (300, 50)])).buffer(32 * s, 12),
             LineString(T([(-230, 10), (-260, 60), (-320, 40)])).buffer(22 * s, 10)]
    U = unary_union(parts).buffer(18 * s, 8).buffer(-18 * s, 8)
    if hasattr(U, 'geoms'):
        U = max(U.geoms, key=lambda g: g.area)
    return np.asarray(U.exterior.coords, float)


def set_after(sk, variant='hollow', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='modern',
              pale=False, seed=151, ink_from=0.0, fill=0.0, cut=0.0):
    """S15 Pompeii after (200-203, 260, 272, 273).
      'hollow'   hardened ash in section with a hollow in it, human-shaped and EMPTY (the shape is a plain rounded
                 cavity, no features); fill 0..1 pours pale plaster up it from the bottom (201); anchors hole (the
                 small hole at the top where the jug pours), hollow (polygon)
      'cast'     the ash cut away (cut 0..1 removes it in strokes): what is left is a white outline only (202);
                 anchors outline (polygon)
      'case'     a ruled glass museum case with the white outline lying inside, a visitor's place (203): anchors
                 visitor, case
      'fields'   vine rows and a ploughed field over a low rise; the mountain with its NEW shape (Vesuvius inside the
                 Somma ridge) behind (272)
      'shaft'    an eighteenth-century shaft and tunnel in section, a lantern, a carved block coming to light (273):
                 anchors lantern, block, shaft_top
      'trench'   a 2018 trench in a house: a wall of bare plaster coming into the light (260): anchors wall (box)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=LIGHT[tod]['night'])
    rng = np.random.default_rng(seed)
    cx = x0 + width / 2
    # the hollow: a lying human shape as rounded blobs (head, body, a bent leg), NO features
    def hollow_shape(cx_, cy_, s_=1.0):
        return lying_outline(cx_, cy_, s_)
    if variant in ('hollow', 'cast', 'case'):
        if variant in ('hollow', 'cast'):
            a_ = R.L(2)
            block = rect(x0 - 30, 160, X1 + 30, 1100) if variant == 'hollow' else rect(cx - 640, 260, cx + 640, 900)
            Hs = hollow_shape(cx, 620 if variant == 'hollow' else 830)
            if variant == 'hollow' or cut < 1.0:
                bl = block if variant == 'hollow' else rect(cx - 640, 260 + 640 * cut, cx + 640, 900)
                a_.occ(bl)
                for k in range(9):
                    flick(a_, wave(x0, X1, 200 + k * 100, 4, 160), w=1.0, a=0.35)
                hatch(a_, bl, ang=12, sp=20, w=0.9, a=0.25, total=0.4)
                wash(a_, bl, ASH, 0.6)
                pen(a_, seg((x0 - 30, 160), (X1 + 30, 160)), 2.6)
            h_ = R.L(3)
            if variant == 'hollow':
                h_.occ(Hs)
                wash(h_, Hs, DARK, 0.5)
                pen(h_, closed(Hs), 2.4)
                # the small hole at the top and a channel to it
                ln(h_, seg((cx - 60, 160), (cx - 70, 560)), w=2.0)
                ln(h_, seg((cx - 40, 160), (cx - 50, 560)), w=2.0)
                if fill > 0:
                    ys = Hs[:, 1]
                    yb, yt = ys.max(), ys.min()
                    ylev = yb - (yb - yt) * fill
                    Q = Hs.copy()
                    Q[:, 1] = np.maximum(Q[:, 1], ylev)
                    h_.wash(Q, HIC, 0.85, dur=0.4)
                    wash(h_, Q, PLASTER, 0.3, k=1)
                an.update(hole=(cx - 55, 160), hollow=Hs)
            else:
                h_.occ(Hs)
                h_.wash(Hs, HIC, 0.6, dur=0.5)
                pen(h_, closed(Hs), 2.4)
                an.update(outline=Hs)
            if variant == 'cast':
                ground = rect(x0 - 30, 900, X1 + 30, 1100)
                h_.occ(ground)
                pen(h_, seg((x0 - 30, 900), (X1 + 30, 900)), 2.2)
                wash(h_, ground, STONE, 0.35)
        else:
            c = R.L(2)
            room(sk, R, x0, X1, -30, 860, seed=seed, panels=False, dado=False)
            case = rect(cx - 520, 520, cx + 520, 860)
            base = rect(cx - 540, 860, cx + 540, 960)
            c.on(R.L0 + 4)
            c.occ(base)
            pen(c, closed(base), 2.6)
            wash(c, base, WOOD, 0.5)
            Hs = hollow_shape(cx, 760, 0.8)
            c.occ(Hs)
            c.wash(Hs, HIC, 0.6, dur=0.5)
            pen(c, closed(Hs), 2.2)
            ln(c, closed(case), w=2.0)
            for k in range(4):
                flick(c, seg((cx - 480 + k * 60, 540), (cx - 520 + k * 60, 640)), w=1.0, a=0.35)
            an.update(visitor=(cx + 700, 1000), case=(cx - 520, 520, cx + 520, 860), outline=Hs)
        an['ground'] = lambda x: 1000.0
    elif variant == 'fields':
        sky_light(sk, R, x0, X1, 0, 520, 'noon', an)
        m = R.L(1)
        mx = x0 + width * 0.62
        # Somma's ridge (the old rim) and the younger cone inside it
        somma = smooth((mx - 700, 560), (mx - 420, 380), (mx - 200, 330), (mx + 80, 400), (mx + 200, 470))
        cone = cone_profile(mx + 220, 560, 360, 260, flat=0.05, seed=seed)
        for P_ in (somma, cone):
            body = np.vstack([P_, [(P_[-1][0], 560), (P_[0][0], 560)]])
            m.occ(body)
            pen(m, P_, 2.6)
            wash(m, body, OLIVE, 0.35)
        f_ = R.L(3)
        rise = smooth((x0 - 40, 640), (x0 + width * 0.4, 560), (X1 + 40, 640))
        body = np.vstack([rise, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        f_.occ(body)
        pen(f_, rise, 2.6)
        wash(f_, body, SAGE, 0.32)
        vine_rows(R.L(4), x0 - 40, x0 + width * 0.5, 680, 1040, n=7, green=False, seed=seed)
        for k in range(10):     # ploughed furrows
            yy = 700 + k * 36
            ln(R.L(4), seg((x0 + width * 0.55, yy), (X1 + 40, yy - 20)), w=1.2 + 0.1 * k, a=0.6)
        wash(R.L(4), rect(x0 + width * 0.55, 680, X1 + 40, 1100), OCHRE, 0.25)
        an.update(summit=(mx + 220, 300))
    elif variant == 'shaft':
        ground_y = 260
        g = R.L(2)
        earth = rect(x0 - 30, ground_y, X1 + 30, 1100)
        g.occ(earth)
        pen(g, seg((x0 - 30, ground_y), (X1 + 30, ground_y)), 2.6)
        hatch(g, earth, ang=15, sp=22, w=0.9, a=0.3, total=0.4)
        wash(g, earth, ASH, 0.5)
        sh = R.L(3)
        shaft = rect(x0 + width * 0.25, ground_y - 2, x0 + width * 0.32, 820)
        tun = rect(x0 + width * 0.25, 720, x0 + width * 0.78, 860)
        for P_ in (shaft, tun):
            sh.occ(P_)
            wash(sh, P_, DARK, 0.45)
        pen(sh, poly((x0 + width * 0.25, ground_y), (x0 + width * 0.25, 860), (x0 + width * 0.78, 860)), 2.6)
        pen(sh, poly((x0 + width * 0.32, ground_y), (x0 + width * 0.32, 720), (x0 + width * 0.78, 720)), 2.6)
        for k in range(10):     # rungs of a ladder
            yy = ground_y + 30 + k * 50
            flick(sh, seg((x0 + width * 0.26, yy), (x0 + width * 0.31, yy)), w=1.8, a=0.9)
        lx, ly = x0 + width * 0.6, 760
        ln(sh, seg((lx, 720), (lx, ly)), w=1.4)
        lan = rect(lx - 16, ly, lx + 16, ly + 40)
        sh.occ(lan)
        ln(sh, closed(lan), w=1.8)
        wash(sh, lan, OCHRE, 0.7)
        sh.glow(ellpoly(lx, ly + 20, 160, 110, 20), a=0.5)
        # a carved block (a capital) half out of the tunnel face
        bx_ = x0 + width * 0.76
        blk = np.array([(bx_ - 80, 860), (bx_ - 70, 790), (bx_ + 60, 790), (bx_ + 70, 860)])
        sh.occ(blk)
        pen(sh, closed(blk), 2.4)
        for k in range(3):
            flick(sh, arc(bx_ - 40 + k * 40, 812, 14, 10, 180, 360, 8), w=1.2)
        wash(sh, blk, STONE, 0.6)
        an.update(lantern=(lx, ly + 20), block=(bx_, 830), shaft_top=(x0 + width * 0.285, ground_y))
    elif variant == 'trench':
        g = R.L(2)
        top = 300
        earth = rect(x0 - 30, -30, X1 + 30, top)
        wash(g, earth, UMBERW, 0.4)
        wall = rect(x0 + width * 0.2, top, x0 + width * 0.8, 960)
        g.occ(wall)
        pen(g, closed(wall), 2.6)
        wash(g, wall, PLASTER, 0.45)
        for side in (rect(x0 - 30, top, x0 + width * 0.2, 1100), rect(x0 + width * 0.8, top, X1 + 30, 1100)):
            g.occ(side)
            hatch(g, side, ang=20, sp=18, w=0.9, a=0.35, total=0.3)
            wash(g, side, ASH, 0.55)
        fl = rect(x0 + width * 0.2, 960, x0 + width * 0.8, 1100)
        g.occ(fl)
        wash(g, fl, ASH, 0.4)
        pen(g, seg((x0 + width * 0.2, 960), (x0 + width * 0.8, 960)), 2.2)
        # a measuring pole and a tag (an excavation)
        ln(g, seg((x0 + width * 0.86, 1000), (x0 + width * 0.86, 500)), w=4.0)
        for k in range(10):
            if k % 2:
                wash(g, rect(x0 + width * 0.86 - 6, 500 + k * 50, x0 + width * 0.86 + 6, 550 + k * 50), DARK, 0.7, k=2)
        an.update(wall=(x0 + width * 0.2, top, x0 + width * 0.8, 960))
    else:
        raise ValueError(variant)
    return R.finish(an)


# =================================================================== one-off settings
def set_hillside(sk, variant='sheep', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
                 pale=False, seed=161, ink_from=0.0, column_base=None):
    """a hillside: 'sheep' a slope for a flock (038; the sheep are cast.sheep, their places in anchors flock);
    'pine' a real umbrella pine large in the foreground, the bay and the far mountain small behind it (067):
    anchors summit (for a small fx.column), pine (crown box)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    rng = np.random.default_rng(seed)
    if variant == 'sheep':
        sky_light(sk, R, x0, X1, 0, 400, tod, an)
        ridge(R.L(1), [(x0 - 40, 380), (x0 + width * 0.5, 300), (X1 + 40, 360)], col=OLIVE, wa=0.25, base=700, shade=0.2)
        h_ = R.L(2)
        slope_ = smooth((x0 - 40, 520), (x0 + width * 0.5, 470), (X1 + 40, 560))
        body = np.vstack([slope_, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        h_.occ(body)
        pen(h_, slope_, 3.0)
        wash(h_, body, SAGE, 0.32)
        for _ in range(40):
            x = rng.uniform(x0, X1)
            flick(h_, seg((x, rng.uniform(560, 1060)), (x + 6, rng.uniform(560, 1060) - 10)), w=0.9, a=0.3)
        fl = []
        for j in range(4):
            for i in range(9):
                fl.append((x0 + width * (0.12 + 0.09 * i) + rng.uniform(-20, 20), 640 + j * 110 + rng.uniform(-10, 10)))
        an.update(flock=fl)
        an['ground'] = lambda x: 900.0
    elif variant == 'pine':
        yh = 760
        sky_light(sk, R, x0, X1, 0, yh, tod, an)
        fs = far_shore(sk, R, x0, X1, yh, x0 + width * 0.68, half_w=150, h=56, tod=tod, seed=seed)
        sea(R.L(2), x0, X1, yh, 900, a=0.5, wa=0.3)
        g = R.L(3)
        G = smooth((x0 - 40, 880), (x0 + width * 0.4, 900), (X1 + 40, 870))
        body = np.vstack([G, [(X1 + 40, 1100), (x0 - 40, 1100)]])
        g.occ(body)
        pen(g, G, 2.6)
        wash(g, body, SAGE, 0.35)
        pn = umbrella_pine(R.L(5), x0 + width * 0.3, 1000, h=920, seed=seed)
        an.update(summit=fs['summit'], pine=pn['top'])
    else:
        raise ValueError(variant)
    return R.finish(an)


def set_landing(sk, variant='boats_gone', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='grey',
                pale=False, seed=171, ink_from=0.0, ash=0.2):
    """Pompeii's landing (087): mooring posts and boat-shaped gaps drawn in dotted line on the strand"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    yh = 480
    sky_light(sk, R, x0, X1, 0, yh, tod, an)
    sea(R.L(1), x0, X1, yh, 700, a=0.55, wa=0.35)
    b = R.L(3)
    strand = rect(x0 - 30, 700, X1 + 30, 1100)
    b.occ(strand)
    pen(b, wave(x0 - 30, X1 + 30, 700, 3, 160), 2.4)
    wash(b, strand, OCHRE, 0.3)
    gaps = []
    for k in range(4):
        px = x0 + width * (0.16 + 0.22 * k)
        post = rect(px - 14, 760, px + 14, 860)
        b.occ(post)
        pen(b, closed(post), 2.4)
        wash(b, post, WOOD, 0.55)
        hx, hy = px + 100, 900
        hull = np.vstack([smooth((hx - 130, hy - 20), (hx - 100, hy + 20), (hx + 100, hy + 20), (hx + 140, hy - 24)),
                          [(hx - 130, hy - 20)]])
        dashed(b, hull, dash=12, gap=9, w=1.8)
        dashed(b, np.array([(px + 14, 800), (hx - 120, hy - 20)]), dash=8, gap=8, w=1.2, a=0.6, dur=0.2)
        gaps.append((hx, hy))
    if ash > 0:
        deposit(R.L(6), x0, X1, 1080, ash, 300.0, seed=seed)
    an.update(gaps=gaps)
    return R.finish(an)


def set_storeroom(sk, variant='jars', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
                  pale=False, seed=181, ink_from=0.0):
    """a farm storeroom (259): rows of big jars (dolia) sunk to their shoulders in the ground, lids sealed"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=LIGHT[tod]['night'])
    w_ = R.L(1)
    wall_block(w_, x0 - 30, -30, X1 + 30, 420, col=PLASTER, wa=0.4)
    tiles(w_, x0 - 30, X1 + 30, 60, h=40)
    g = R.L(2)
    G = rect(x0 - 30, 420, X1 + 30, 1100)
    g.occ(G)
    pen(g, seg((x0 - 30, 420), (X1 + 30, 420)), 2.4)
    wash(g, G, UMBERW, 0.3)
    jars_ = []
    for j, (yy, sc) in enumerate(((540, 0.6), (700, 0.85), (900, 1.15))):
        n = 7 - j
        for i in range(n):
            xx = x0 + width * (i + 0.5) / n
            r = 90 * sc
            body = np.vstack([arc(xx, yy, r, r * 0.55, 180, 360, 20), [(xx + r, yy + 10), (xx - r, yy + 10)]])
            gj = R.L(3 + j)
            gj.occ(body)
            pen(gj, arc(xx, yy, r, r * 0.55, 180, 360, 20), 2.6)
            mouth = ellpoly(xx, yy - r * 0.55, r * 0.42, r * 0.12, 18)
            gj.occ(mouth)
            gj.inkfill(mouth, a=0.75)
            ln(gj, closed(ellpoly(xx, yy - r * 0.6, r * 0.46, r * 0.14, 18)), w=1.6)
            wash(gj, body, TERRA, 0.45)
            ln(gj, wave(xx - r * 1.1, xx + r * 1.1, yy + 8, 2, 30), w=1.4, a=0.7)
            jars_.append((xx, yy - r * 0.55))
    an.update(jars=jars_)
    return R.finish(an)


def set_rome_hall(sk, variant='canopy', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, tod='noon',
                  pale=False, seed=191, ink_from=0.0):
    """a hall in Rome (269): columns, a dais with a canopy where a seated silhouette goes; anchors seat (the seated
    figure's feet), receivers [(x, y)] (two men in togas from behind)"""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080))
    floor = 900
    room(sk, R, x0, X1, -30, floor, seed=seed, panels=True)
    for k in range(6):
        column_ion(R.L(3), x0 + width * (0.08 + 0.168 * k), floor, floor + 30, r=34, col=STONE)
    d = R.L(4)
    cx = x0 + width * 0.5
    dais = rect(cx - 300, floor - 80, cx + 300, floor)
    d.occ(dais)
    pen(d, closed(dais), 2.6)
    for k in range(3):
        flick(d, seg((cx - 300, floor - 26 * k), (cx + 300, floor - 26 * k)), w=1.2, a=0.6)
    wash(d, dais, STONE, 0.5)
    can = np.vstack([[(cx - 260, 240)], arc(cx, 240, 260, 70, 180, 360, 20), [(cx + 260, 240), (cx + 240, 300), (cx - 240, 300)]])
    d.occ(can)
    pen(d, closed(can), 2.4)
    wash(d, can, WINE, 0.5)
    for sg in (-1, 1):
        ln(d, seg((cx + sg * 250, 300), (cx + sg * 250, floor - 80)), w=2.6)
    an.update(seat=(cx, floor - 80), receivers=[(cx - 260, floor + 120), (cx + 200, floor + 120)])
    an['ground'] = lambda x: float(floor + 120)
    return R.finish(an)


def set_darkness(sk, variant='black', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
                 seed=201, ink_from=0.0, room_=False):
    """the Darkness (235-240): a near-black umber frame (night 0.93) with drifting pale ash (dyn ash(u)); room_=True
    sketches a small sealed room with a lamp in PALE line (235), anchors lamp (pinch it out by dropping the glow).
    Keep the clock strip on top (cards)."""
    R = _Run(sk, t0, pre, layer, speed, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(dyn={}, bounds=(x0, X1, 0, 1080), night=0.93)
    import fx
    s_ = R.L(1)
    s_.wash(rect(x0 - 30, -30, X1 + 30, 1110), DARK, 0.25)
    if room_:
        cx, cy = x0 + width * 0.5, 600
        Rm = rect(cx - 260, cy - 180, cx + 260, cy + 180)
        s_.pale(closed(Rm), w=2.0, a=0.7)
        s_.pale(seg((cx - 260, cy + 180), (cx - 360, cy + 260)), w=1.6, a=0.6)
        s_.pale(seg((cx + 260, cy + 180), (cx + 360, cy + 260)), w=1.6, a=0.6)
        s_.pale(closed(rect(cx - 60, cy - 10, cx + 60, cy + 180)), w=1.6, a=0.6)
        s_.pale(smooth((cx - 30, cy + 40), (cx, cy + 30), (cx + 40, cy + 36)), w=1.6, a=0.7)
        an['lamp'] = (cx + 40, cy + 20)
    an['dyn']['ash'] = lambda u, k=1.0: fx.darkness_items(u, k, L=R.L0 + 41)
    return R.finish(an)

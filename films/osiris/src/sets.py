"""Myths in Ink: the drawn locations.  FILM 2 (Ragnarok) uses the Norse sets S1-S12 and S14 at the end of this file;
film 1's Greek sets (set_meadow ... set_frieze) are kept above them, unchanged except that fire_items() now draws Norse
fire (ochre/umber wash, never the accent ink, which in film 2 is mistletoe green).

FILM 2 SETS (story-plan 5c; every variant the shot list 5e needs).  Calling convention (as film 1):

    set_xxx(sk, variant, t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False, **kw)

  sk       an ink2.Sketch; the set inks into it big forms first, detail after, washes bleeding in after the lines
  t0       shot time of the first stroke (ignored with pre=True);  pre=True: fully drawn at the shot's first frame
  x0,width the world span in x (ask 2600-3400 for long pans);  layer: the set uses layer .. layer+8
  speed    ink speed px/s (default 3600);  dur: squeeze the inking into dur s (default ceiling MAX_DRAW = 20 s:
           pass dur= the shot's drawing time, e.g. 6-8 s)
  pale     True (or a line strength 0..1): the pale 'memory' line (lighter, thinner, washes almost gone, no light)
  returns  anchors: 'ground'(x) stand y, 'night' suggested night value, 'glows' [(x, y, r)], 'dyn' {name: f(u, ...) ->
           dynamic items}, 'bounds' (x0, x1, y0, y1), 't_end', 'items' (i0, i1), 'layers', plus named points (each
           docstring lists them). 'behind_layer' where a figure must stand BEHIND part of the set.

  S1  set_grave('night'|'close')                    grave mound at Hel's eastern door; dyn turf(u, k)
  S2  set_field('ring'|'wide'|'edge', mistletoe_on=False, sprig=True)   assembly field, ring, posts, oak, mistletoe
  S3  set_hall('bed'|'frigg'|'hel'|'thrones', bars=False, vanish=(t, d))  the long hall in four dressings
  S4  set_shore('day'|'awash')                      beach, rollers, ship anchor; pyre(sk, x, y, s)
  S5  set_helroad('ridges'|'bridge'|'gate'|'cave', light=False)   nine ridges, gold-roofed bridge, gate, Garm's cave
  S6  set_cavern('mouth'|'bound'|'wide')           Thokk's cave mouth; the three stones; dyn drip(u)(fang, to_y)
  S7  set_river('fall'|'new')                       waterfall and pool; 'new' = green banks; dyn water(u)
  S8  set_farm('thaw'|'eave'|'winter'|'yard'|'flooded'|'hall')   farmstead; dyn drips, snow, crack, fire
  S9  set_sky('chase'|'dark'|'split'|'bifrost'|'daughter'|'dim')  dyn stars(u, k), bridge(u, k), veil(k); dotted_throne()
  S10 set_tree('roots'|'well'|'whole'|'wood', roots=None)  Yggdrasil's surroundings (tree rig = beasts.py); dyn head, eye,
                                                    outside; dew_leaf()
  S11 set_sea('empty'|'dark'|'sinking'|'rising'|'cliffs'|'meadow'|'slope'|'dusk', pieces=False)  dyn swell, land(u, k),
                                                    rise(u, k, g); playing_pieces()
  S12 set_vigrid('empty'|'armies'|'burning'|'duel')  the measured plain; hosts on 'par' layers; dyn fire(u, k)
  S14 set_desk('books'|'leaf'|'codex_open'|'knife'|'shoe'|'stitched'|'ruler'|'copy'|'two'|'divide'|'wide'|'scribe')
      objects: set_desk_codex, set_desk_volume, set_desk_leaf, set_desk_quill, set_desk_knife, set_desk_parings,
      set_desk_ruler, set_desk_shoe, set_desk_stitched, thick_shoe
  FIX ROUND 1: any set_xxx(..., ink_from=0.6) (or partly_drawn(sk, an, k)) opens with that share of its inking
  already down and inks only the rest from t0; ridge() crest shading no longer makes block artifacts (Hel-road);
  _host draws warriors with spears, shields, banners and riders; fire_band draws rising tongues and umber smoke;
  set_desk_shoe(cut=True, knife=False) is the cobbler's trimmed sole; thick_shoe the offcut sole.
  Helpers: inset(sk, an, box) (shrink a drawn set into a box, clipped: the pale insets), vanish_items(), dashed(),
  flame_items() / flame() (Norse fire), fire_band(), snow_items(), steam_items(), haze_band(), side_shade(),
  sprig_items() / mistletoe() (THE accent), green_tufts() (accent grass, p60 on only), oak(), ve_post(), high_seat(),
  longhouse(), iron_pot(), standing_stone(), flat_stone().
  Accent (sk.red) appears ONLY in: the mistletoe, green_tufts and the green leaves of S7 'new', S9 'daughter', S10 'wood',
  S11 green variants; GREENW washes only there too.  demo_sets.py renders every variant (kit/sets/).

FILM 1 docstring follows (Greek sets).

Myths in Ink, film 1 (Persephone and Hades): the 13 drawn locations S1-S13 of the plan (section 5c).
S14, the desk, belongs to the cards builder.

Every set is one function

    set_xxx(sk, variant='...', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, **kw)

  sk       an ink2.Sketch: the set is inked into it, big forms first, detail after, washes bleeding in after the lines
  variant  see each set
  t0       shot time the first stroke starts (ignored when pre=True)
  pre      True: the set is already fully drawn at the shot's first frame (all items at negative time), for returning places
  x0,width the set's world span in x is x0 .. x0+width (layout scales to any width >= 1920; ask 2600-3400 for long pans)
  layer    the set uses layers layer .. layer+8 (keep figures at layer+10 or above; foreground helpers default to layer+40)
  speed    ink speed in px/s (default 3600); dur: squeeze the whole set into dur seconds (default: at most MAX_DRAW = 20 s;
           most sets ink in 7-16 s)
  book     True: the lighter, rounder picture-book line of Chapter 1 (thinner, less wobble, fewer details)

and returns a dict of anchors:
  'ground'   function x -> y where figures stand        'bounds'  (x0, x1, y0, y1) world area the set covers
  'night'    suggested night value (0 day, 0.6-0.8 night)  'glows'   [(x, y, r)] suggested light sources
  'dyn'      {name: function(u, ...) -> dynamic items} small moving things (wind, smoke, ripples, flames ...)
  named positions (x, y) such as 'throne', 'well', 'hearth', 'chasm_left' ... (listed in each set's docstring)
  't_end'    shot time the set is fully inked;  'items' (i0, i1) the set's slice of sk.items;  'layers' (first, last)

Dynamic items use ink2's per-frame form: ('s', P, w, a, L), ('r', P, w, a, L), ('k', poly, a, L), ('q', poly, a, L),
('f', poly, a, L), ('w', poly, col, a, L). A shot adds them in S.dyn(u).

Parallax (S5, S12 road): the set puts each depth on its own layer and returns 'par' {name: layer} and 'depth' {layer: k};
parallax_items(items, {layer: dx}) shifts the visible items of those layers each frame (k=0 far sky ... 1 foreground).

Sets (world bounds and variants in each docstring):
  S1  set_meadow(variant='spring'|'empty'|'split'|'cutaway')      S8  set_well('day')
  S2  set_chasm('open'|'sealed'|'way_up')                         S9  set_house('day'|'night'|'table')
  S3  set_underworld('hall'|'stair'|'gloom')                       S10 set_temple('bare'|'plan'|'built'|'interior'|'hillside'|'front')
  S4  set_olympus('temple'|'far')                                  S11 set_fields('wheat'|'barren'|'blooming'|'cutaway'|'jars')
  S5  set_night_road('night'|'dawn')                               S12 set_sacred_way('road'|'exterior'|'interior'|'ruin')
  S6  set_cave('night'|'close')                                    S13 set_frieze('band'|'garden') + frieze_figure(kind, x, fr=...)
  S7  set_sun_sky('high'|'low')

Props usable anywhere (each draws at the sketch cursor on the current layer): olive(), cypress(), flower(), flower_clump(),
grass(), wheat_ear(), rock(), rockface(), cloud(), cloud_bank(), ridge(), sea(), stars(), crescent(), column(), steps(),
entablature(), temple_front(), throne(), couch(), klismos(), stool(), loom(), amphora(), altar(), tripod_lamp(),
pomegranate_tree(), doorway(), house_block(), town(), roof_edge(), stele(), basket(), kykeon_bowl(), cradle(), meander().
Dynamic helpers (return per-frame items): fire_items(), smoke_items(), rays_items(), sea_ripples(), blades(), parallax_items().

Engine notes (ink2 behaviour the sets work around): washes of one colour in one layer replace each other instead of
stacking (use wash(..., k=n) / tone() to stack); wash edges are rasterised at 1/4 size (keep free wash edges wavy or under
an ink line); glows stack only across layers (_glow puts three on consecutive layers for a soft falloff).
"""
import math
import numpy as np
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, plen, clip_poly_below, GLOW, HIC)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WINE, FIRE)

DEF_SPEED = 3600.0
MAX_DRAW = 20.0        # default ceiling on a set's inking time in seconds (pass dur to choose)
PRE_T = -900.0
FG_LAYER = 40           # default layer for foreground dynamic items (in front of figures)
_WS = 1.0               # width scale (book mode 0.72)
_WOB = 1.0              # wobble scale (book mode 0.4)
_BOOK = False


# =================================================================== run context
class _Run:
    """sets the sketch cursor, layer and speed for one set and restores them afterwards"""

    def __init__(self, sk, t0, pre, layer, speed, dur, book=False, seed=None, pale=False):
        global _WS, _WOB, _BOOK
        self.sk, self.pre, self.dur, self.L0 = sk, pre, dur, layer
        self.pale = pale
        self.i0 = len(sk.items)
        self.saved = (sk.layer, sk.speed, sk.t, sk.rng)
        self.t_start = PRE_T if pre else t0
        sk.speed = speed or DEF_SPEED
        sk.at(self.t_start)
        sk.on(layer)
        if seed is not None:
            sk.rng = np.random.default_rng(seed)
        _WS, _WOB, _BOOK = (0.72, 0.35, True) if book else (1.0, 1.0, False)

    def L(self, k):
        self.sk.on(self.L0 + k)
        return self.sk

    def finish(self, an):
        global _WS, _WOB, _BOOK
        sk = self.sk
        cursor = sk.t
        if self.pre:
            sk.squeeze(self.i0, PRE_T, -0.05)
        elif self.dur:
            sk.squeeze(self.i0, self.t_start, self.t_start + self.dur)
        else:       # never let a set take longer than MAX_DRAW to ink unless asked (dense wheat or flowers)
            sk.squeeze(self.i0, self.t_start, self.t_start + MAX_DRAW)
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
        _WS, _WOB, _BOOK = 1.0, 1.0, False
        return an


# =================================================================== strokes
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
    """the same wash colour under another key: ink2 paints all washes of one colour in a layer into one mask, so
    overlapping washes of one colour replace each other; a toned copy stacks on top instead"""
    return (col[0], col[1], min(255, col[2] + k)) if k else tuple(col)


def wash(sk, P, col, a=0.4, dur=1.1, delay=0.15, k=0):
    """a watercolour wash; k > 0 makes it stack over earlier washes of the same colour (see tone)"""
    sk.wash(np.asarray(P, float), tone(col, k), a, dur=dur, delay=delay)


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def strip(P, w):
    """a polygon of width w around the polyline P"""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-9, np.hypot(n[:, 0], n[:, 1]))[:, None]
    return np.vstack([P + n * w / 2, (P - n * w / 2)[::-1]])


def band_wash(sk, x0, x1, y0, y1, col, a, n=4, up=True):
    """a graded wash: strongest at y1 (up=True) or at y0, fading across the band"""
    for k in range(n):
        f = (k + 1) / n
        if up:
            wash(sk, rect(x0, y1 - (y1 - y0) * f, x1, y1), col, a / n, delay=0.1 * k, k=k + 1)
        else:
            wash(sk, rect(x0, y0, x1, y0 + (y1 - y0) * f), col, a / n, delay=0.1 * k, k=k + 1)


def hatch_lines(sk, P, ang=40, sp=10, w=1.3, a=0.5, total=0.6):
    sk.hatch(np.asarray(P, float), ang=ang, sp=sp, w=w * _WS, a=a, total=total)


def _f(x):
    return float(x)


# =================================================================== landscape pieces
def ridge(sk, pts, col=OLIVE, wa=0.35, w=4.5, base=1500, shade=0.55, occ=True, crest=0.0, a=1.0, seed=None):
    """a hill or mountain line with its wash and slope hatching on the shaded (right-facing) slopes"""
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
                L = rng.uniform(16, 40) * (0.6 + min(1.0, sl))
                ang = math.atan2(1.0, -0.55)
                q = np.array([(x + 3, y + 5), (x + 3 + math.cos(ang) * L, y + 5 + math.sin(ang) * L)])
                flick(sk, q, w=1.3, a=0.5 * a)
    wash(sk, body, col, wa)
    if crest > 0:
        # a second, darker wash on the shaded (falling) slopes only: one sliver per continuous falling run, its lower
        # edge tapering into the crest line at both ends and wavering (short straight-sided patches rasterise as dark
        # blocks: the 'block artifacts' on the Hel-road hills)
        for i in range(1, len(P) - 6, 6):          # (keeps the sketch's random sequence as it was: the sets'
            seg_ = P[i:i + 7]                      # layouts after this call stay unchanged)
            if seg_[-1][1] - seg_[0][1] > 12:
                rng.uniform(-10, 0), rng.uniform(40, 90)
        rng = np.random.default_rng(int(abs(P[0][0]) * 7 + abs(P[0][1]) * 13) % 100000)
        n_ = len(P)
        dyx = np.gradient(P[:, 1]) / (np.abs(np.gradient(P[:, 0])) + 1e-6)
        fall = dyx > 0.08
        i = 0
        while i < n_:
            if not fall[i]:
                i += 1
                continue
            j = i
            while j < n_ and fall[j]:
                j += 1
            if j - i >= 6:
                seg_ = P[i:j]
                drop = seg_[-1][1] - seg_[0][1]
                if drop > 12:
                    dep = min(110.0, 30 + drop * 0.5) * rng.uniform(0.8, 1.1)
                    tt = np.linspace(0, 1, len(seg_))
                    prof = np.sin(np.pi * tt) ** 0.7
                    lo = np.stack([seg_[:, 0] - 6 * prof,
                                   seg_[:, 1] + dep * prof * (1 + 0.1 * np.sin(tt * 7 + dep))], 1)[::-1]
                    wash(sk, np.vstack([seg_, lo[1:-1]]), col, wa * crest * 0.8, delay=0.3, k=1)
            i = j
    return P


def sky(sk, x0, x1, y_top, y_hor, col=SKYW, a=0.5):
    """warm sky band, strongest just above the horizon, paper above (soft, wavy-edged layers)"""
    soft_band(sk, x0, x1, y_hor - (y_hor - y_top) * 0.42, y_hor + 4, col, a * 0.5, n=3, amp=14, seed=4, delay=0.0)


def cloud(sk, x, y, s=1.0, a=0.8, wa=0.0, flip=1, n=4, curl=True):
    """a calm cloud as on a painted pot: one scalloped upper outline on a flat base, an inner curl or two"""
    rng = sk.rng
    circ = []
    for i in range(n):
        f = (i + 0.5) / n
        r = (38 + 34 * math.sin(math.pi * f) + rng.uniform(-6, 6)) * s
        cx = x + flip * (f - 0.5) * 2 * 120 * s
        circ.append((cx, y - r * 0.45, r))
    xa = min(c[0] - c[2] for c in circ)
    xb = max(c[0] + c[2] for c in circ)
    xs = np.linspace(xa + 2, xb - 2, 90)
    top = []
    for xx in xs:
        ys = [cy - math.sqrt(max(0.0, r * r - (xx - cx) ** 2)) * 0.62 for (cx, cy, r) in circ if abs(xx - cx) < r]
        top.append((xx, min(min(ys) if ys else y, y)))
    T = np.array(top)
    T[:, 1] = np.minimum(T[:, 1], y)
    keep = T[:, 1] < y - 1
    T = T[keep] if keep.sum() > 4 else T
    base = smooth((T[0][0] - 6 * s, y), (x, y + 3 * s), (T[-1][0] + 6 * s, y))
    body = np.vstack([T, base[::-1]])
    sk.occ(body)
    ln(sk, np.vstack([[(T[0][0] - 6 * s, y)], T, [(T[-1][0] + 6 * s, y)]]), w=2.0, a=a)
    ln(sk, base, w=1.5, a=a * 0.65)
    if curl:
        for (cx, cy, r) in circ[1:-1][:2]:
            flick(sk, arc(cx - r * 0.15, cy + r * 0.22, r * 0.32, r * 0.22, 170, 420, 14), w=1.2, a=a * 0.55)
    if wa > 0:
        wash(sk, np.vstack([base, (base + (0, -22 * s))[::-1]]), UMBERW, wa)
    return body


def sea(sk, x0, x1, y_hor, y_bot, a=0.7, wa=0.32, dash=True, seed=None):
    """the sea: a horizon line, horizontal dashes spreading toward the viewer, a grey-olive wash"""
    pen(sk, seg((x0, y_hor), (x1, y_hor)), 2.6, a)
    rng = sk.rng
    if dash:
        y, k = y_hor + 9, 0
        while y < y_bot - 4:
            gap = 6 + k * 3.5
            x = x0 + rng.uniform(0, 80)
            while x < x1 - 20:
                L = rng.uniform(30, 90) * (1 + k * 0.18)
                if rng.random() < 0.62:
                    flick(sk, seg((x, y), (min(x1, x + L), y + rng.uniform(-0.8, 0.8))), w=1.1 + 0.08 * k, a=0.42 * a)
                x += L + rng.uniform(40, 140)
            y += gap
            k += 1
    wash(sk, rect(x0, y_hor, x1, y_bot), SEA, wa)
    soft_band(sk, x0, x1, y_hor, y_hor + (y_bot - y_hor) * 0.4, SEA, wa * 0.5, n=3, amp=10, seed=3, down=True)


def sea_ripples(x0, x1, y_hor, y_bot, u, L, a=0.4, seed=3):
    """dynamic glints sliding on the sea (cheap: a few dozen short dashes)"""
    rng = np.random.default_rng(seed)
    out = []
    n = 40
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


def stars(sk, x0, x1, y0, y1, n=60, a=0.8, seed=5):
    """sparse ink stars: dots, a few small crosses"""
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), y0 + (y1 - y0) * rng.uniform(0, 1) ** 1.3
        r = rng.uniform(1.6, 3.0)
        if rng.random() < 0.2:
            r2 = r * 2.4
            flick(sk, seg((x - r2, y), (x + r2, y), 3), w=1.1, a=a * 0.8)
            flick(sk, seg((x, y - r2), (x, y + r2), 3), w=1.1, a=a * 0.8)
        sk.inkfill(ellpoly(x, y, r, r, 8), a=a * rng.uniform(0.55, 1.0), dur=0.2)
        pts.append((x, y))
    return pts


def tufts(sk, x0, x1, gy, n, h=26, a=0.7, w=1.3, seed=None, yjit=0.0):
    """grass tufts along a ground line gy (number or function of x)"""
    rng = sk.rng
    for _ in range(int(n)):
        x = rng.uniform(x0, x1)
        y = (gy(x) if callable(gy) else gy) + rng.uniform(-yjit, yjit)
        hh = h * rng.uniform(0.6, 1.2)
        for k in range(rng.integers(2, 5)):
            lean = rng.uniform(-0.5, 0.5)
            flick(sk, quad((x + k * 3, y), (x + k * 3 + lean * hh * 0.3, y - hh * 0.6), (x + k * 3 + lean * hh, y - hh)),
                  w=w, a=a)


def blades(x, y, h, u, n=5, phase=0.0, amp=0.18, L=FG_LAYER, a=0.75, w=1.6):
    """dynamic swaying grass blades (foreground wind)"""
    out = []
    for k in range(n):
        sway = amp * math.sin(u * 1.4 + phase + k * 0.7) + 0.08 * math.sin(u * 3.1 + k)
        lean = (k - n / 2) * 0.12 + sway
        hh = h * (0.7 + 0.3 * math.sin(k * 2.1 + phase) ** 2)
        P = quad((x + k * 4, y), (x + k * 4 + lean * hh * 0.25, y - hh * 0.55), (x + k * 4 + lean * hh, y - hh), 10)
        out.append(('s', P, w, a, L))
    return out


def rock(sk, x, y, rx, ry, a=0.9, col=STONE, wa=0.35, cracks=2, seed=None, w=2.4):
    """a rock: a lumpy outline flat at the base, a crack or two, shade on the right"""
    rng = sk.rng
    n = 9
    pts = []
    for i in range(n + 1):
        t = math.pi * (1 - i / n)
        rr = 1 + rng.uniform(-0.12, 0.12)
        pts.append((x + math.cos(t) * rx * rr, y - math.sin(t) * ry * rr))
    P = smooth(*pts)
    body = np.vstack([P, [(x + rx, y + 2), (x - rx, y + 2)]])
    sk.occ(body)
    ln(sk, P, w=w, a=a)
    ln(sk, seg((x - rx, y), (x + rx, y)), w=w * 0.7, a=a * 0.6)
    for _ in range(cracks):
        cx = x + rng.uniform(-0.4, 0.4) * rx
        cy = y - rng.uniform(0.3, 0.8) * ry
        flick(sk, poly((cx, cy), (cx + rng.uniform(-8, 8), cy + ry * 0.25), (cx + rng.uniform(-10, 10), cy + ry * 0.45)), w=1.2, a=0.6)
    sh = np.array([p for p in P if p[0] > x + rx * 0.1])
    if len(sh) > 2:
        shp = np.vstack([sh, [(x + rx, y), (x + rx * 0.2, y)]])
        hatch_lines(sk, shp, ang=60, sp=7, w=1.1, a=0.45, total=0.15)
    wash(sk, body, col, wa)
    return body


# =================================================================== trees and plants
def olive(sk, x, y, h=420, f=1, a=1.0, wa=0.42, seed=None):
    """an olive tree: a stout, twisted, split trunk and broad rounded masses of grey-green foliage.
    (x, y) = the foot of the trunk; returns the point in its shade on the far side"""
    s = h / 420.0
    rng = sk.rng
    T1 = smooth((x - 14 * s, y), (x + f * 4 * s, y - 70 * s), (x - f * 20 * s, y - 140 * s), (x + f * 4 * s, y - 205 * s))
    T2 = smooth((x + 40 * s, y), (x + f * 26 * s + 14 * s, y - 60 * s), (x + f * 44 * s, y - 130 * s), (x + f * 34 * s, y - 200 * s))
    trunk = np.vstack([T1, T2[::-1]])
    sk.occ(trunk)
    pen(sk, T1, 3.8, a)
    pen(sk, T2, 3.6, a)
    ln(sk, smooth((x - 30 * s, y + 2), (x + 10 * s, y - 6 * s), (x + 60 * s, y + 2)), w=2.2, a=a * 0.8)
    mid = smooth((x + 12 * s, y - 20 * s), (x + 6 * s, y - 90 * s), (x + 16 * s, y - 160 * s))
    ln(sk, mid, w=1.4, a=a * 0.6)
    for k in range(4):
        yy = y - (34 + k * 40) * s
        xx = x + (10 + rng.uniform(-4, 10)) * s
        flick(sk, arc(xx, yy, 8 * s, 12 * s, 200, 380, 10), w=1.3, a=0.6)
    sh = np.vstack([T2, (T2 + (-f * 14 * s, 0))[::-1]])
    hatch_lines(sk, sh, ang=78, sp=5, w=1.1, a=0.5, total=0.2)
    for b in [((x, y - 196 * s), (x - f * 70 * s, y - 250 * s), (x - f * 140 * s, y - 262 * s)),
              ((x + 30 * s, y - 196 * s), (x + f * 90 * s, y - 246 * s), (x + f * 160 * s, y - 270 * s)),
              ((x + 10 * s, y - 200 * s), (x + 4 * s, y - 280 * s), (x - f * 20 * s, y - 330 * s))]:
        pen(sk, quad(*b), 2.6, a)
    masses = [(-150, -280, 115, 70), (-30, -350, 135, 80), (110, -300, 130, 72), (200, -245, 80, 48),
              (-215, -225, 70, 42), (40, -255, 105, 52)]
    polys = []
    for (mx, my, rx, ry) in masses:
        cx, cy = x + f * mx * s + 15 * s, y + my * s
        polys.append(_foliage(sk, cx, cy, rx * s, ry * s, s, a, leaves=int(8 + rx / 14)))
    for Q in polys:
        sk.occ(Q, t=sk.t - 0.3)
        wash(sk, Q, OLIVE, wa)
        c = Q.mean(axis=0)
        ry_ = (Q[:, 1].max() - Q[:, 1].min()) / 2
        lo = c + (Q - c) * (0.82, 0.55) + (0, ry_ * 0.4)
        wash(sk, lo, OLIVE, wa * 0.5, delay=0.4, k=1)
    wash(sk, trunk, UMBERW, 0.4)
    return (x - f * 70 * s, y)


def cypress(sk, x, y, h=300, a=1.0, wa=0.5):
    """a cypress: a tall dark flame with a lumpy edge, a little trunk at the foot"""
    s = h / 300.0
    rng = sk.rng
    m = 16
    left, right = [], []
    for i in range(m + 1):
        t = i / m
        wd = 30 * s * math.sin(math.pi * min(1.0, t * 1.15) ** 0.8) * (1 - t) ** 0.35 + 3 * s
        bump = (4 * s if i % 2 else -2 * s) * (1 - t)
        yy = y - 18 * s - t * (h - 18 * s)
        left.append((x - wd - bump + rng.uniform(-1.5, 1.5), yy))
        right.append((x + wd + bump * 0.7 + rng.uniform(-1.5, 1.5), yy))
    left[-1] = right[-1] = (x + 2 * s, y - h)
    Lp, Rp = smooth(*left), smooth(*right)
    body = np.vstack([Lp, Rp[::-1]])
    sk.occ(body)
    sk.occ(rect(x - 4 * s, y - 20 * s, x + 4 * s, y))
    ln(sk, seg((x - 3 * s, y), (x - 3 * s, y - 20 * s)), w=1.6, a=a)
    ln(sk, seg((x + 3 * s, y), (x + 3 * s, y - 20 * s)), w=1.6, a=a)
    pen(sk, Lp, 2.4, a)
    pen(sk, Rp, 2.4, a)
    for k in range(int(9 * s) + 3):
        t = rng.uniform(0.1, 0.8)
        yy = y - 18 * s - t * (h - 18 * s)
        xx = x + rng.uniform(-12, 16) * s * (1 - t)
        flick(sk, quad((xx, yy), (xx + 6 * s, yy - 6 * s), (xx + 4 * s, yy - 16 * s)), w=1.2, a=0.55)
    wash(sk, body, OLIVE, wa)
    wash(sk, np.vstack([Rp, [(x + 2, y - 18 * s)]]), OLIVE, wa * 0.6, delay=0.3, k=1)
    return body


def flower(sk, kind, x, y, s=1.0, a=0.9, stem=True, lean=0.0, wa=0.5, h=None):
    """a meadow flower (earth washes only): rose (wild rose), crocus, violet, iris, hyacinth, lily, poppy, daisy.
    (x, y) is where the stem meets the ground; returns the head point"""
    hgt = (h if h is not None else {'rose': 46, 'crocus': 26, 'violet': 18, 'iris': 54, 'hyacinth': 40, 'lily': 58,
                                    'poppy': 44, 'daisy': 30}[kind]) * s
    top = (x + lean * hgt, y - hgt)
    if stem:
        flick(sk, quad((x, y), (x + lean * hgt * 0.2, y - hgt * 0.55), top), w=1.15 * s ** 0.4, a=a * 0.75)
    tx, ty = top
    lw = 1.15 * s ** 0.45
    if kind == 'rose':
        r = 6.5 * s
        pts = []
        for i in range(5):
            t = 2 * math.pi * i / 5 - 1.2
            pts.append(arc(tx + math.cos(t) * r * 0.55, ty + math.sin(t) * r * 0.5, r * 0.55, r * 0.5, math.degrees(t) - 80, math.degrees(t) + 80, 7))
        flick(sk, np.vstack(pts), w=lw, a=a)
        sk.inkfill(ellpoly(tx, ty, 1.6 * s, 1.6 * s, 6), a=0.7, dur=0.2)
        wash(sk, ellpoly(tx, ty, r * 1.2, r * 1.1, 10), TERRA, wa)
    elif kind == 'crocus':
        r = 5.0 * s
        flick(sk, quad((tx - r * 0.2, ty + r * 0.6), (tx - r * 1.1, ty - r * 0.6), (tx - r * 0.5, ty - r * 1.7)), w=lw, a=a)
        flick(sk, quad((tx + r * 0.2, ty + r * 0.6), (tx + r * 1.1, ty - r * 0.6), (tx + r * 0.5, ty - r * 1.7)), w=lw, a=a)
        flick(sk, quad((tx - r * 0.3, ty + r * 0.3), (tx, ty - r * 2.0), (tx + r * 0.3, ty + r * 0.3)), w=lw, a=a)
        wash(sk, np.array([(tx - r, ty - r * 1.6), (tx + r, ty - r * 1.6), (tx + r * 0.4, ty + r * 0.6), (tx - r * 0.4, ty + r * 0.6)]), OCHRE, wa + 0.1)
    elif kind == 'violet':
        r = 3.6 * s
        for t in (-2.2, -0.9, 0.5, 1.6, 2.7):
            flick(sk, arc(tx + math.cos(t) * r * 0.9, ty + math.sin(t) * r * 0.8, r * 0.75, r * 0.65, 0, 330, 8), w=lw * 0.9, a=a)
        wash(sk, ellpoly(tx, ty, r * 2.1, r * 1.9, 10), WINE, wa)
    elif kind == 'iris':
        r = 8 * s
        flick(sk, bez((tx - r * 0.2, ty), (tx - r * 1.3, ty - r * 0.2), (tx - r * 1.2, ty + r * 0.7), (tx - r * 0.7, ty + r * 1.0)), w=lw, a=a)
        flick(sk, bez((tx + r * 0.2, ty), (tx + r * 1.3, ty - r * 0.2), (tx + r * 1.2, ty + r * 0.7), (tx + r * 0.7, ty + r * 1.0)), w=lw, a=a)
        flick(sk, bez((tx - r * 0.35, ty), (tx - r * 0.5, ty - r * 1.4), (tx + r * 0.5, ty - r * 1.4), (tx + r * 0.35, ty)), w=lw, a=a)
        wash(sk, ellpoly(tx, ty - r * 0.05, r * 1.25, r * 1.2, 10), WINE, wa)
    elif kind == 'hyacinth':
        for k in range(7):
            yy = ty + k * 4.0 * s
            xx = tx + (2.2 if k % 2 else -2.2) * s
            flick(sk, arc(xx, yy, 2.7 * s, 2.2 * s, 200, 520, 8), w=lw * 0.85, a=a)
        wash(sk, ellpoly(tx, ty + 12 * s, 6 * s, 16 * s, 10), WINE, wa * 0.8)
    elif kind == 'lily':
        r = 8 * s
        Lc = bez((tx - r * 0.15, ty + r * 0.6), (tx - r * 0.3, ty - r * 0.2), (tx - r * 0.9, ty - r * 0.7), (tx - r * 1.3, ty - r * 0.6))
        Rc = bez((tx + r * 0.15, ty + r * 0.6), (tx + r * 0.3, ty - r * 0.2), (tx + r * 0.9, ty - r * 0.7), (tx + r * 1.3, ty - r * 0.6))
        flick(sk, Lc, w=lw, a=a)
        flick(sk, Rc, w=lw, a=a)
        flick(sk, arc(tx, ty - r * 0.72, r * 0.95, r * 0.28, 160, 380, 12), w=lw * 0.9, a=a)
        flick(sk, seg((tx, ty - r * 0.6), (tx + r * 0.1, ty - r * 1.2), 3), w=lw * 0.8, a=a * 0.8)
        wash(sk, np.vstack([Lc, Rc[::-1]]), CREAMW, 0.75)
    elif kind == 'poppy':
        r = 7 * s
        flick(sk, arc(tx, ty, r, r * 0.8, 170, 370, 12), w=lw, a=a)
        sk.inkfill(ellpoly(tx, ty - 1, 1.8 * s, 1.8 * s, 6), a=0.8, dur=0.2)
        wash(sk, ellpoly(tx, ty, r * 1.2, r, 10), TERRA, wa * 0.8)
    else:   # daisy
        r = 5.5 * s
        for k in range(9):
            t = 2 * math.pi * k / 9
            flick(sk, seg((tx + math.cos(t) * 1.6 * s, ty + math.sin(t) * 1.3 * s), (tx + math.cos(t) * r, ty + math.sin(t) * r * 0.7), 3), w=lw * 0.85, a=a)
        wash(sk, ellpoly(tx, ty, 2.4 * s, 2.2 * s, 8), OCHRE, wa + 0.1)
    return top


def wheat_ear(sk, x, y, h=120, lean=0.1, a=0.9, w=1.3, grains=7, droop=0.0):
    """a stalk of wheat with its ear (chevron grains and a few awns). (x, y) = base of the stalk."""
    tip = (x + lean * h, y - h)
    mid = (x + lean * h * 0.35, y - h * 0.55)
    flick(sk, quad((x, y), mid, tip), w=w, a=a * 0.8)
    if h > 50:
        flick(sk, quad((x, y - h * 0.3), (x + 8, y - h * 0.38), (x + 14, y - h * 0.34)), w=w * 0.8, a=a * 0.5)
    ex, ey = tip
    el = h * 0.28
    ang = math.atan2(-1, lean + droop)
    dx, dy = math.cos(ang), math.sin(ang)
    for g in range(grains):
        f = g / max(1, grains - 1)
        px, py = ex + dx * el * f, ey + dy * el * f
        gl = max(3.0, h * 0.045 * (1 - 0.5 * f))
        for sd in (-1, 1):
            q = np.array([(px, py), (px + sd * dy * gl * 0.9 + dx * gl, py - sd * dx * gl * 0.9 + dy * gl)])
            flick(sk, q, w=w, a=a)
    if h > 60:
        top = (ex + dx * el, ey + dy * el)
        for sd in (-0.3, 0.0, 0.3):
            flick(sk, seg(top, (top[0] + dx * h * 0.14 + sd * 8, top[1] + dy * h * 0.14)), w=0.9, a=a * 0.6)
    return (ex + dx * el * 0.5, ey + dy * el * 0.5)


# =================================================================== architecture
def column(sk, x, yb, h, r=26, order='doric', a=1.0, wa=0.32, flutes=4, broken=None, shade=True, col=STONE, w=2.6):
    """a column standing on yb: shaft with a slight entasis, flutes, capital. broken=fraction of height left (ruin)"""
    top = yb - h
    hb = h if broken is None else h * broken
    ys = np.linspace(yb, yb - hb, 8)
    def rad(y):
        f = (yb - y) / h
        return r * (1.0 - 0.18 * f + 0.06 * math.sin(math.pi * f))
    Lp = np.array([(x - rad(y), y) for y in ys])
    Rp = np.array([(x + rad(y), y) for y in ys])
    shaft = np.vstack([Lp, Rp[::-1]])
    if broken is not None:
        # jagged break line
        rng = sk.rng
        yt = yb - hb
        brk = [(x - rad(yt), yt)] + [(x - rad(yt) + k * 2 * rad(yt) / 5, yt + rng.uniform(-10, 8)) for k in range(1, 5)] + [(x + rad(yt), yt)]
        shaft = np.vstack([Lp, np.array(brk[1:-1])[::-1][::-1] if False else Rp[::-1]])
        shaft = np.vstack([Lp, np.array(brk[1:-1]), Rp[::-1]])
    sk.occ(shaft)
    pen(sk, Lp, w, a)
    pen(sk, Rp, w, a)
    for k in range(1, flutes):
        fx = -1 + 2 * k / flutes
        P = np.array([(x + fx * rad(y) * 0.92, y) for y in ys])
        flick(sk, P, w=1.0, a=0.45 * a)
    if broken is not None:
        ln(sk, np.array(brk), w=w * 0.8, a=a)
        if shade:
            hatch_lines(sk, np.vstack([Rp[:, :] - (rad(yb) * 0.55, 0), Rp[::-1]]), ang=80, sp=6, w=1.0, a=0.45, total=0.12)
        wash(sk, shaft, col, wa)
        return shaft
    if order == 'doric':
        ech = np.array([(x - r * 0.86, top + 2), (x - r * 1.22, top - r * 0.38), (x + r * 1.22, top - r * 0.38), (x + r * 0.86, top + 2)])
        aba = rect(x - r * 1.32, top - r * 0.38 - r * 0.36, x + r * 1.32, top - r * 0.38)
        cap = np.vstack([ech])
        sk.occ(aba)
        sk.occ(ech)
        ln(sk, quad((x - r * 0.86, top + 2), (x - r * 1.18, top - r * 0.1), (x - r * 1.22, top - r * 0.38)), w=w * 0.8, a=a)
        ln(sk, quad((x + r * 0.86, top + 2), (x + r * 1.18, top - r * 0.1), (x + r * 1.22, top - r * 0.38)), w=w * 0.8, a=a)
        ln(sk, np.vstack([aba, aba[:1]]), w=w * 0.8, a=a)
        flick(sk, seg((x - r * 0.9, top + 6), (x + r * 0.9, top + 6)), w=1.1, a=0.6)
        captop = top - r * 0.74
    else:   # ionic: volutes
        aba = rect(x - r * 1.5, top - r * 0.5, x + r * 1.5, top - r * 0.22)
        sk.occ(aba)
        ln(sk, np.vstack([aba, aba[:1]]), w=w * 0.8, a=a)
        for sd in (-1, 1):
            vx = x + sd * r * 1.25
            flick(sk, arc(vx, top - r * 0.05, r * 0.42, r * 0.42, 0, 400, 22) if sd > 0 else arc(vx, top - r * 0.05, r * 0.42, r * 0.42, 180, -220, 22), w=1.5, a=a)
            flick(sk, arc(vx, top - r * 0.05, r * 0.16, r * 0.16, 0, 360, 10), w=1.2, a=a)
        ln(sk, seg((x - r * 1.1, top + r * 0.25), (x + r * 1.1, top + r * 0.25)), w=1.4, a=a)
        if True:
            base = rect(x - r * 1.25, yb - r * 0.35, x + r * 1.25, yb)
            sk.occ(base)
            ln(sk, np.vstack([base, base[:1]]), w=w * 0.8, a=a)
        captop = top - r * 0.5
    if shade:
        hatch_lines(sk, np.vstack([Rp - (rad(yb) * 0.5, 0), Rp[::-1]]), ang=80, sp=6, w=1.0, a=0.42, total=0.12)
    wash(sk, shaft, col, wa)
    wash(sk, np.vstack([Rp - (rad(yb) * 0.6, 0), Rp[::-1]]), UMBERW, wa * 0.55, delay=0.3, k=1)
    return captop


def steps(sk, x0, x1, y, n=3, rise=16, inset=14, a=1.0, wa=0.3, col=STONE, w=2.4):
    """stylobate steps from y (top) downward: returns the bottom y"""
    for k in range(n):
        yy = y + k * rise
        xa, xb = x0 - k * inset, x1 + k * inset
        sk.occ(rect(xa, yy, xb, yy + rise))
        pen(sk, seg((xa, yy), (xb, yy)), w, a)
        ln(sk, seg((xa, yy), (xa, yy + rise)), w=1.4, a=a * 0.8)
        ln(sk, seg((xb, yy), (xb, yy + rise)), w=1.4, a=a * 0.8)
        wash(sk, rect(xa, yy, xb, yy + rise), col, wa * (0.7 + 0.2 * k))
        wash(sk, rect(xa, yy + rise * 0.55, xb, yy + rise), UMBERW, wa * 0.4, delay=0.3, k=1)
    yb = y + n * rise
    pen(sk, seg((x0 - n * inset, yb), (x1 + n * inset, yb)), w, a)
    return yb


def entablature(sk, x0, x1, y, h=70, triglyphs=True, a=1.0, wa=0.3, pediment=0.0, w=2.6):
    """architrave, frieze (with triglyphs), cornice from y (bottom of architrave) upward; pediment = its height"""
    ya, yf, yc = y - h * 0.38, y - h * 0.78, y - h
    body = rect(x0, yc, x1, y)
    sk.occ(body)
    pen(sk, seg((x0, y), (x1, y)), w, a)
    ln(sk, seg((x0, ya), (x1, ya)), w=1.8, a=a)
    ln(sk, seg((x0 - 8, yf), (x1 + 8, yf)), w=1.8, a=a)
    pen(sk, seg((x0 - 14, yc), (x1 + 14, yc)), w, a)
    ln(sk, seg((x0, y), (x0, yc)), w=1.6, a=a)
    ln(sk, seg((x1, y), (x1, yc)), w=1.6, a=a)
    if triglyphs:
        n = max(3, int((x1 - x0) / (h * 0.75)))
        for k in range(n + 1):
            tx = x0 + (x1 - x0) * k / n
            tw = h * 0.16
            tx = min(max(tx, x0 + tw), x1 - tw)
            for d in (-1, 0, 1):
                flick(sk, seg((tx + d * tw * 0.5, ya - 2), (tx + d * tw * 0.5, yf + 2)), w=1.2, a=0.75)
    wash(sk, body, STONE, wa)
    wash(sk, rect(x0, yf, x1, yc), UMBERW, wa * 0.4, delay=0.2, k=1)
    if pediment > 0:
        cx = (x0 + x1) / 2
        tri = np.array([(x0 - 14, yc), (cx, yc - pediment), (x1 + 14, yc)])
        sk.occ(tri)
        pen(sk, poly(tri[0], tri[1], tri[2]), w, a)
        ln(sk, poly((x0 + 20, yc - 4), (cx, yc - pediment + 16), (x1 - 20, yc - 4)), w=1.4, a=a * 0.8)
        wash(sk, tri, STONE, wa)
        return yc - pediment
    return yc


def meander(sk, x0, x1, y, h=24, w=2.0, a=1.0, step=None):
    """a running Greek key (meander) band between y and y+h, drawn as one continuous line"""
    u = h / 4.0
    step = step or 4 * u
    pts = []
    x = x0
    while x + step <= x1 + 1e-6:
        # one unit of key: up, right, down, left, down, right ...
        pts += [(x, y + h), (x, y), (x + 3 * u, y), (x + 3 * u, y + 2 * u), (x + u, y + 2 * u), (x + u, y + u),
                (x + 2 * u, y + u), (x + 2 * u, y + 3 * u) if False else (x + 2 * u, y + u)]
        pts += [(x + 2 * u, y + h), (x + 4 * u, y + h)]
        x += step
    P = np.array(pts, float)
    # drop consecutive duplicates
    keep = np.r_[True, np.any(np.abs(np.diff(P, axis=0)) > 1e-6, axis=1)]
    P = P[keep]
    D = np.vstack([seg(P[i], P[i + 1], 3) for i in range(len(P) - 1)])
    ln(sk, D, w=w, a=a, wob=0.15)
    ln(sk, seg((x0, y - u * 0.8), (x, y - u * 0.8)), w=w * 0.8, a=a, wob=0.2)
    ln(sk, seg((x0, y + h + u * 0.8), (x, y + h + u * 0.8)), w=w * 0.8, a=a, wob=0.2)
    return x


# =================================================================== light, fire, smoke (dynamic)
def flame_poly(x, y, s=1.0, u=0.0, ph=0.0, lean=0.0):
    """one flame tongue standing on (x, y)"""
    fl = 0.12 * math.sin(u * 9 + ph) + 0.08 * math.sin(u * 13.7 + ph * 2)
    h = 40 * s * (1 + 0.15 * math.sin(u * 7.3 + ph))
    tip = (x + (lean + fl) * h, y - h)
    Lf = bez((x - 11 * s, y), (x - 13 * s, y - h * 0.4), (tip[0] - 6 * s, tip[1] + h * 0.35), tip, 10)
    Rf = bez(tip, (tip[0] + 3 * s, tip[1] + h * 0.45), (x + 13 * s, y - h * 0.35), (x + 11 * s, y), 10)
    return np.vstack([Lf, Rf, arc(x, y, 11 * s, 5 * s, 0, 180, 8)])


def fire_items(x, y, u, s=1.0, k=1.0, L=FG_LAYER, tongues=3, glow=True, seed=0, ink=True):
    """FILM 2: redirected to flame_items (ochre/umber washes with ink lines): fire is never the accent ink"""
    return flame_items(x, y, u, s=s, k=k, L=L, tongues=tongues, glow=glow, seed=seed)


def _fire_items_film1(x, y, u, s=1.0, k=1.0, L=FG_LAYER, tongues=3, glow=True, seed=0, ink=True):
    """film 1's flames (the accent ink): NOT for film 2"""
    out = []
    if k <= 0.01:
        return out
    rng = np.random.default_rng(seed)
    if glow:
        out.append(('w', ellpoly(x, y - 30 * s, 180 * s * (0.5 + 0.5 * k), 150 * s * (0.5 + 0.5 * k), 24), GLOW,
                    0.85 * min(1, k * 1.3) * (0.92 + 0.08 * math.sin(u * 11)), L))
        out.append(('w', ellpoly(x, y - 14 * s, 34 * s, 26 * s, 16), FIRE, 0.3 * k, L))
    hs = [1.0, 0.72, 0.86, 0.58, 0.66]
    for i in range(tongues):
        off = (i - (tongues - 1) / 2) * 11 * s
        ss_ = s * (0.55 + 0.45 * k) * hs[(i + seed) % len(hs)] * rng.uniform(0.85, 1.05)
        P = flame_poly(x + off, y, ss_, u, ph=i * 1.9 + seed, lean=off / (45 * s) + 0.05 * math.sin(u * 2 + i))
        out.append(('q', P, 0.92, L))
        if ink:
            out.append(('s', np.vstack([P[:20]]), 1.3 * s ** 0.5, 0.8, L))
    return out


def smoke_items(x, y, u, h=320, k=1.0, L=FG_LAYER, n=2, a=0.45, w=1.4, drift=0.25, seed=0):
    """offering smoke: slow wavy ink threads rising from (x, y); k = 0..1 how much smoke (0 = none)"""
    out = []
    if k <= 0.02:
        return out
    for i in range(n):
        ph = i * 2.2 + seed
        hh = h * (0.55 + 0.45 * k) * (1 - 0.15 * i)
        ys = np.linspace(0, 1, 26)
        xs = x + i * 6 + np.sin(ys * 6.5 - u * 1.3 + ph) * (6 + 22 * ys) + ys * drift * hh
        P = np.stack([xs, y - ys * hh], 1)
        # the thread breaks into a few pieces higher up
        cut1 = int(len(P) * (0.62 + 0.1 * math.sin(u * 0.7 + ph)))
        out.append(('s', P[:cut1], w, a * k, L))
        if cut1 + 4 < len(P):
            out.append(('s', P[cut1 + 3:], w * 0.8, a * k * 0.6, L))
    return out


def rays_items(cx, cy, r0, r1, u, n=24, k=1.0, L=FG_LAYER, a=0.5, w=1.2, ang0=0.0, ang1=360.0, glow=False):
    """radiating light lines (a slow shimmer); glow=True also lifts the night"""
    out = []
    for i in range(n):
        t = math.radians(ang0 + (ang1 - ang0) * (i + 0.5) / n)
        sh = 0.5 + 0.5 * math.sin(u * 1.1 + i * 2.3)
        rr0 = r0 * (1 + 0.04 * sh)
        rr1 = r0 + (r1 - r0) * (0.75 + 0.25 * sh)
        P = np.array([(cx + math.cos(t) * rr0, cy + math.sin(t) * rr0), (cx + math.cos(t) * rr1, cy + math.sin(t) * rr1)])
        out.append(('s', P, w, a * k * (0.6 + 0.4 * sh), L))
    if glow and k > 0:
        out.append(('w', ellpoly(cx, cy, r1 * 0.9, r1 * 0.9, 30), GLOW, 0.8 * k, L))
    return out


def parallax_items(items, shifts):
    """shift visible dynamic items by layer: shifts = {layer: dx} (or {layer: (dx, dy)})"""
    out = []
    for it in items:
        L = it[-1]
        if L in shifts and it[0] != 't':
            d = shifts[L]
            d = (d, 0.0) if not isinstance(d, tuple) else d
            out.append((it[0], np.asarray(it[1]) + d) + tuple(it[2:]))
        else:
            out.append(it)
    return out


def _light_shape(shape, x, y, rx, ry):
    if shape == 'oval':
        return ellpoly(x, y, rx, ry, 30)
    if shape == 'room':
        # the light of a hearth or an opening filling a room: a wide, soft-cornered field, not a spotlight
        w, h = rx * 1.45, ry * 0.95
        rr = min(w, h) * 0.55
        return np.vstack([arc(x + w - rr, y - h + rr, rr, rr, 270, 360, 8), arc(x + w - rr, y + h - rr, rr, rr, 0, 90, 8),
                          arc(x - w + rr, y + h - rr, rr, rr, 90, 180, 8), arc(x - w + rr, y - h + rr, rr, rr, 180, 270, 8)])
    if shape == 'band':
        return np.array([(x - rx * 3, y - ry * 0.6), (x + rx * 3, y - ry * 0.6), (x + rx * 3, y + ry * 0.6),
                         (x - rx * 3, y + ry * 0.6)], float)
    raise ValueError('light shape: ' + shape)


def _glow(sk, x, y, r, a=0.8, shape=None):
    """a pool of light with a gentle falloff: three stacked glows (on this layer and the next two; light ignores layers).
    shape: 'oval' (a lamp's small pool) | 'room' (a wide soft field: a hearth or an opening lighting the room) | 'band'.
    Default (fix round 2, no spotlight ovals): 'room' for big lights (r >= 380), 'oval' for small ones."""
    shape = shape or ('room' if r >= 380 else 'oval')
    L = sk.layer
    for k, (f, fa) in enumerate([(1.35, 0.35), (1.0, 0.45), (0.6, 0.55)]):
        sk.on(L + k)
        sk.glow(_light_shape(shape, x, y, r * f, r * f * 0.85), a=1 - (1 - a) ** fa if a < 1 else a * fa, dur=0.8)
    sk.on(L)


def _transform(sk, i0, fn):
    """apply fn(P) -> P to the geometry of items i0.. (to rotate or move a drawn piece)"""
    for i in range(i0, len(sk.items)):
        it = sk.items[i]
        if it[0] == 't':
            continue
        sk.items[i] = (it[0], fn(np.asarray(it[1], float))) + tuple(it[2:])


def _rotated(sk, center, ang, draw):
    i0 = len(sk.items)
    draw()
    _transform(sk, i0, lambda P: rot(P, center, ang))


# =================================================================== small props
def basket(sk, x, y, s=1.0, tipped=False, a=1.0):
    """a wicker flower basket; tipped=True lies on its side, mouth to the right"""
    def draw():
        r = 34 * s
        body = np.vstack([arc(x, y - r * 1.1, r, r * 0.3, 180, 0, 14)[::-1][::-1], [(x + r * 0.8, y), (x - r * 0.8, y)]])
        rim = ellpoly(x, y - r * 1.1, r, r * 0.3, 20)
        sk.occ(np.vstack([[(x - r, y - r * 1.1)], [(x - r * 0.8, y)], [(x + r * 0.8, y)], [(x + r, y - r * 1.1)]]))
        sk.occ(rim)
        ln(sk, ell(x, y - r * 1.1, r, r * 0.3), w=1.9, a=a)
        ln(sk, poly((x - r, y - r * 1.1), (x - r * 0.8, y), (x + r * 0.8, y), (x + r, y - r * 1.1)), w=1.9, a=a)
        for k in range(1, 5):
            yy = y - r * 1.1 + k * r * 0.22
            hw = r - (r * 0.2) * k / 5
            flick(sk, quad((x - hw, yy), (x, yy + 5 * s), (x + hw, yy)), w=1.1, a=0.6)
        for k in range(-3, 4):
            flick(sk, seg((x + k * r * 0.25, y - r * 0.95), (x + k * r * 0.2, y - 2)), w=1.0, a=0.45)
        ln(sk, arc(x, y - r * 1.1, r * 0.95, r * 1.0, 180, 360, 18), w=1.7, a=a)
        wash(sk, np.vstack([[(x - r, y - r * 1.1)], [(x - r * 0.8, y)], [(x + r * 0.8, y)], [(x + r, y - r * 1.1)]]), OCHRE, 0.45)
    if tipped:
        _rotated(sk, (x, y), -1.35, draw)
    else:
        draw()


def kykeon_bowl(sk, x, y, s=1.0, view='side', a=1.0):
    """the plain clay bowl of the house of Celeus. view='side' (y = foot) or 'top' (centre)"""
    r = 70 * s
    if view == 'top':
        sk.occ(ellpoly(x, y, r, r, 36))
        pen(sk, ell(x, y, r, r), 2.8, a)
        ln(sk, ell(x, y, r * 0.82, r * 0.82), w=1.6, a=a * 0.8)
        wash(sk, ellpoly(x, y, r, r, 36), TERRA, 0.4)
        wash(sk, ellpoly(x + r * 0.15, y + r * 0.1, r * 0.8, r * 0.8, 30), UMBERW, 0.25, delay=0.3)
        return (x, y)
    body = np.vstack([arc(x, y - r * 0.62, r, r * 0.62, 180, 0, 20)[::-1][::-1]])
    bowl = np.vstack([[(x - r, y - r * 0.62)], arc(x, y - r * 0.62, r, r * 0.6, 180, 0, 24)[::-1] if False else arc(x, y - r * 0.62, r, r * 0.58, 180, 360, 24)[::-1]])
    outline = np.vstack([arc(x, y - r * 0.62, r, r * 0.55, 180, 0, 24)])
    shape = np.vstack([seg((x - r, y - r * 0.62), (x + r, y - r * 0.62)), arc(x, y - r * 0.62, r, r * 0.55, 0, 180, 24)])
    sk.occ(shape)
    pen(sk, arc(x, y - r * 0.62, r, r * 0.55, 180, 0, 24)[::-1], 2.6, a)
    ln(sk, ell(x, y - r * 0.62, r, r * 0.16), w=2.0, a=a)
    ln(sk, poly((x - r * 0.3, y - r * 0.1), (x - r * 0.34, y), (x + r * 0.34, y), (x + r * 0.3, y - r * 0.1)), w=1.8, a=a)
    flick(sk, arc(x, y - r * 0.5, r * 0.9, r * 0.3, 20, 160, 16), w=1.1, a=0.5)
    wash(sk, shape, TERRA, 0.45)
    return (x, y - r * 0.62)


def cradle(sk, x, y, s=1.0, a=1.0):
    """a wicker winnowing-basket cradle (liknon) on the floor; returns the bed point"""
    r = 90 * s
    body = np.vstack([quad((x - r, y - r * 0.55), (x - r * 0.9, y), (x, y)), quad((x, y), (x + r * 0.95, y), (x + r * 1.05, y - r * 0.2))])
    rim = quad((x - r, y - r * 0.55), (x, y - r * 0.32), (x + r * 1.05, y - r * 0.2))
    shape = np.vstack([body, rim[::-1]])
    sk.occ(shape)
    pen(sk, body, 2.6, a)
    pen(sk, rim, 2.2, a)
    for k in range(1, 6):
        f = k / 6
        flick(sk, quad((x - r + 2 * r * f * 1.0, y - r * (0.5 - 0.3 * f)), (x - r * 0.9 + 1.9 * r * f, y - r * 0.1), (x - r * 0.8 + 1.8 * r * f, y - 2)), w=1.0, a=0.5)
    wash(sk, shape, OCHRE, 0.42)
    return (x + r * 0.05, y - r * 0.34)


# =================================================================== S1 meadow of Nysa
def _meadow(sk, R, x0, W, horizon=430, edge=600, dens=1.0, clear=(), far=True, seaside=True, trees=True,
            kinds=None, seed=11):
    """the meadow body shared by S1 and S2.
    Layers: +0 sky and sea, +1 hills, +2 meadow ground, +3 trees on the far edge, +4 flowers; returns fedge(x)"""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    x1 = x0 + W
    gap0, gap1 = x0 + W * 0.40, x0 + W * 0.76
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -400, horizon + 20, SKYW, 0.42)
    for (fx, fy, s) in [(0.14, 170, 1.0), (0.5, 110, 0.75), (0.86, 200, 1.1), (1.2, 140, 0.9), (1.5, 190, 0.8)]:
        if fx * 1920 < W + 300:
            cloud(sk, x0 + fx * 1920 * (W / 1920.0) ** 0.5, fy, s, a=0.55, n=4 + int(s > 0.95))
    if far and seaside:
        sea(sk, gap0 - 60, gap1 + 60, horizon, edge + 40, a=0.6, wa=0.26)
    if far:
        ridge(sk, [(x0 - 200, 410), (x0 + W * 0.15, 372), (x0 + W * 0.3, 330), (x0 + W * 0.45, 368), (x0 + W * 0.62, 318),
                   (x0 + W * 0.8, 352), (x1 + 200, 330)], STONE, 0.2, w=2.2, base=horizon, shade=0.15, a=0.7)
    R.L(1)
    if far:
        L1 = [(x0 - 200, 470), (x0 + W * 0.08, 400), (x0 + W * 0.2, 352), (x0 + W * 0.31, 392), (gap0, horizon + 26), (gap0 + 80, horizon + 62)]
        ridge(sk, L1, OLIVE, 0.28, w=3.6, base=edge + 80, shade=0.35)
        L2 = [(gap1 - 60, horizon + 62), (gap1, horizon + 20), (x0 + W * 0.85, 372), (x0 + W * 0.95, 340), (x1 + 200, 420)]
        ridge(sk, L2, OLIVE, 0.28, w=3.6, base=edge + 80, shade=0.35)
        if seaside:
            ridge(sk, [(gap0 - 60, horizon + 74), (gap0 + 140, horizon + 48), (gap0 + (gap1 - gap0) * 0.45, horizon + 64),
                       (gap1 - 120, horizon + 86), (gap1 + 80, horizon + 70)], OLIVE, 0.32, w=3.0, base=edge + 80, shade=0.2)
    R.L(2)
    def fedge(x):
        return edge + 14 * math.sin((x - x0) / 290.0) + 8 * math.sin((x - x0) / 97.0 + 1.3)
    xs = np.linspace(x0 - 200, x1 + 200, 70)
    E = np.array([(x, fedge(x)) for x in xs])
    meadow = np.vstack([E, [(x1 + 200, 1500), (x0 - 200, 1500)]])
    sk.occ(meadow)
    pen(sk, E, 3.8)
    wash(sk, meadow, SAGE, 0.24)
    soft_band(sk, x0 - 200, x1 + 200, edge + 110, 1300, SAGE, 0.22, n=4, amp=22, seed=seed)
    soft_band(sk, x0 - 200, x1 + 200, edge + 5, edge + 60, OLIVE, 0.12, n=1, amp=8, seed=seed + 1)
    if trees:
        R.L(3)
        k = 0
        for tx in np.arange(x0 + 140, x1 - 60, 330):
            tx = tx + rng.uniform(-70, 70)
            if any(abs(tx - c[0]) < 140 + c[2] * 0.5 and c[1] < 900 for c in clear):
                continue
            if k % 3 == 1:
                olive(sk, tx, fedge(tx) + 8, h=150 + rng.uniform(-20, 30), f=1 if rng.random() < 0.5 else -1, wa=0.36)
            else:
                cypress(sk, tx, fedge(tx) + 8, h=180 + rng.uniform(-30, 60), wa=0.48)
                if rng.random() < 0.5:
                    cypress(sk, tx + 34, fedge(tx + 34) + 10, h=120 + rng.uniform(-20, 30), wa=0.48)
            k += 1
    # flowers in clumps by depth rows, bigger toward us
    R.L(4)
    kinds = kinds or ['rose', 'crocus', 'violet', 'iris', 'hyacinth', 'lily', 'daisy', 'crocus', 'violet', 'daisy', 'rose']
    def mask(x, yy):
        return math.sin(x / 230.0 + 0.7) + math.sin(x / 131.0 + yy / 90.0) + 0.6 * math.sin(yy / 50.0 - x / 400.0)
    y = edge + 16
    while y < 1110:
        f = (y - edge) / (1080 - edge)
        s = 0.5 + 1.9 * f ** 1.3
        x = x0 - 60 + rng.uniform(0, 90 * s)
        while x < x1 + 60:
            gy = max(fedge(x) + 10, y + rng.uniform(-8, 8))
            m = mask(x, y)
            ok = m > (0.4 - dens * 1.2)
            for (cx, cy, cr) in clear:
                if (x - cx) ** 2 + ((gy - cy) * 1.7) ** 2 < cr * cr:
                    ok = False
            if ok and rng.random() < 0.75 * min(1.0, dens):
                kd = kinds[int(rng.integers(0, len(kinds)))]
                if rng.random() < 0.45:
                    flower_clump(sk, kd, x, gy, s=s * rng.uniform(0.85, 1.15), n=int(rng.integers(2, 4)))
                else:
                    flower(sk, kd, x, gy, s=s * rng.uniform(0.85, 1.15), lean=rng.uniform(-0.15, 0.15), a=0.85)
            elif rng.random() < 0.55:
                grass(sk, x, gy, h=20 * s, a=0.55, w=1.0 + 0.2 * s)
            x += rng.uniform(75, 150) * s / max(0.45, dens ** 0.5)
        y += 20 * s + 6
    # the near grass, heavier
    for _ in range(int(W / 55)):
        x = rng.uniform(x0 - 40, x1 + 40)
        y = rng.uniform(930, 1090)
        if any((x - cx) ** 2 + ((y - cy) * 1.7) ** 2 < cr * cr for (cx, cy, cr) in clear):
            continue
        grass(sk, x, y, h=rng.uniform(30, 52), a=0.65, w=1.4)
    return fedge


def _ground_fn(stand, x0, amp=14):
    return lambda x: stand + amp * math.sin((x - x0) / 420.0)


def set_meadow(sk, variant='spring', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=11):
    """S1 the meadow of Nysa. World: x0..x0+width, y -400..1080 (sky to the near grass).
    variants: 'spring' (rich flowers; the narcissus spot left clear for the cast), 'empty' (after the abduction: a dropped
    basket, scattered flowers), 'split' (the ground torn open at the narcissus spot: S2's chasm), 'cutaway' (the surface
    as a strip high in the frame and the earth below it down to y=2100, darkening: tilt down along the root).
    anchors: narcissus (ground point where the flower stands), basket, horizon, sea (x, y), hills (x, y), chasm, chasm_left,
    chasm_right (split), root_top, root_bottom, night_at (cutaway: function of camera y -> night), dyn: wind(u),
    ripples(u, k) (the wonder ripple through sky, hills and sea), sea(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    nx = x0 + W * 0.62
    an = {'horizon': 430}
    if variant == 'cutaway':
        return _meadow_cutaway(sk, R, x0, W, nx, an)
    ny = 870
    clear = [(nx, ny, 90)]
    if variant == 'split':
        clear = [(nx, ny - 20, 330)]
    if variant == 'empty':
        clear = [(nx, ny, 60)]
    fedge = _meadow(sk, R, x0, W, clear=clear, dens=1.0 if variant != 'empty' else 0.75, seed=seed)
    an.update(narcissus=(nx, ny), sea=(x0 + W * 0.58, 440), hills=(x0 + W * 0.2, 350))
    if variant == 'empty':
        R.L(5)
        bx, by = nx - 150, ny + 40
        basket(sk, bx, by, 1.1, tipped=True)
        rng = sk.rng
        for k in range(9):
            fx = bx + 60 + k * 32 + rng.uniform(-14, 14)
            fy = by + rng.uniform(-30, 26)
            kd = ['rose', 'crocus', 'iris', 'violet', 'lily', 'hyacinth'][k % 6]
            _rotated(sk, (fx, fy), rng.uniform(-1.75, -1.3) if k % 2 else rng.uniform(1.3, 1.7),
                     lambda kd=kd, fx=fx, fy=fy: flower(sk, kd, fx, fy, s=1.15, a=0.85))
        an['basket'] = (bx, by)
    if variant == 'split':
        ch = _chasm(sk, R, nx, ny - 20, 320, 105, seed=seed + 3)
        an.update(chasm=ch['chasm'], chasm_left=ch['left'], chasm_right=ch['right'], mouth=ch['mouth'])
    ground = _ground_fn(890, x0)
    an['ground'] = ground
    an['bounds'] = (x0, x0 + W, -400, 1080)
    an['dyn'] = {'wind': _wind_fn(x0, W, ground, layer),
                 'ripples': _ripple_fn(nx, ny - 40, layer),
                 'sea': lambda u, L=layer: sea_ripples(x0 + W * 0.40, x0 + W * 0.76, 430, 500, u, L, a=0.35)}
    return R.finish(an)


def _wind_fn(x0, W, ground, layer, n=None, h=46, ys=(1030, 1078)):
    """foreground wind: tufts swaying along the bottom edge (ys: the y range of their roots)"""
    rng = np.random.default_rng(7)
    n = n or int(W / 150)
    spots = [(x0 + rng.uniform(0, W), rng.uniform(*ys), rng.uniform(0, 6), rng.uniform(0.7, 1.3)) for _ in range(n)]
    def wind(u, L=layer + FG_LAYER, strength=1.0):
        out = []
        for (x, y, ph, s) in spots:
            out += blades(x, y, h * s, u, n=4, phase=ph + x / 300.0, amp=0.16 * strength, L=L, a=0.7)
        return out
    return wind


def _ripple_fn(cx, cy, layer):
    """the wonder of the narcissus: thin concentric ripple lines spreading through sky, hills and sea"""
    def ripples(u, k=1.0, L=layer + 5):
        out = []
        for i in range(4):
            r = ((u * 140 + i * 260) % 1040)
            al = 0.45 * k * (1 - r / 1040.0)
            if al > 0.03 and r > 30:
                P = arc(cx, cy, r * 1.6, r * 0.55, 180, 360, 60)
                out.append(('s', P, 1.3, al, L))
        return out
    return ripples


def _meadow_cutaway(sk, R, x0, W, nx, an):
    """surface at y=520 (sky and hills above), earth below darkening to umber at y 2100"""
    rng = sk.rng
    x1 = x0 + W
    gy = 520
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, -200, 360, SKYW, 0.4)
    cloud(sk, x0 + W * 0.25, 120, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.78, 90, 0.7, a=0.5)
    ridge(sk, [(x0 - 100, 380), (x0 + W * 0.25, 300), (x0 + W * 0.5, 350), (x0 + W * 0.75, 290), (x1 + 100, 360)], OLIVE, 0.24, w=3.2, base=gy + 10, shade=0.3)
    R.L(1)
    S = smooth(*[(x, gy + 6 * math.sin((x - x0) / 160.0)) for x in np.linspace(x0 - 100, x1 + 100, 14)])
    earth = np.vstack([S, [(x1 + 100, 2200), (x0 - 100, 2200)]])
    sk.occ(earth)
    pen(sk, S, 4.2)
    wash(sk, earth, UMBERW, 0.36)
    soft_band(sk, x0 - 100, x1 + 100, gy + 260, 2200, UMBERW, 0.3, n=4, amp=26, seed=5)
    soft_band(sk, x0 - 100, x1 + 100, gy + 700, 2200, DARK, 0.6, n=5, amp=30, seed=6)
    # strata: broken wavy lines, pebbles, roots
    for k, yy in enumerate([gy + 110, gy + 260, gy + 450, gy + 680, gy + 940, gy + 1220]):
        P = smooth(*[(x, yy + rng.uniform(-18, 18)) for x in np.linspace(x0 - 100, x1 + 100, 11)])
        for Q in _clip_out(P, lambda x, y: abs(x - nx) < 30 or rng.random() < 0.0):
            ln(sk, Q, w=1.6 + 0.2 * k, a=0.55)
    for _ in range(int(W / 18)):
        sx, sy = rng.uniform(x0, x1), gy + 30 + rng.uniform(0, 1) ** 0.9 * 1550
        if abs(sx - nx) < 50:
            continue
        r = rng.uniform(5, 24)
        P = ellpoly(sx, sy, r, r * rng.uniform(0.5, 0.8), 12)
        P = rot(P, (sx, sy), rng.uniform(-0.6, 0.6))
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=1.4, a=0.7)
        wash(sk, P, STONE, 0.35)
    for _ in range(int(W / 30)):
        rx = rng.uniform(x0, x1)
        if abs(rx - nx) < 40:
            continue
        L = rng.uniform(30, 120)
        P = smooth((rx, gy + 4), (rx + rng.uniform(-10, 10), gy + L * 0.4), (rx + rng.uniform(-20, 20), gy + L * 0.75), (rx + rng.uniform(-30, 30), gy + L))
        flick(sk, P, w=1.1, a=0.6)
        if L > 70:
            flick(sk, quad(P[len(P) // 2], P[len(P) // 2] + (rng.uniform(-20, 20), 16), P[len(P) // 2] + (rng.uniform(-30, 30), 34)), w=1.0, a=0.5)
    R.L(2)
    tufts(sk, x0 - 50, x1 + 50, gy + 2, n=W / 30, h=26, a=0.7)
    for x in np.arange(x0 + 40, x1, 100):
        x += rng.uniform(-40, 40)
        if abs(x - nx) < 70:
            continue
        flower(sk, ['crocus', 'violet', 'rose', 'daisy', 'iris', 'hyacinth'][int(rng.integers(0, 6))], x, gy + 2, s=1.3)
    an.update(root_top=(nx, gy), root_bottom=(nx, gy + 1250), narcissus=(nx, gy), ground=lambda x: gy,
              bounds=(x0, x1, -200, 2100), night=0.0,
              night_at=lambda cy: float(min(0.78, max(0.0, (cy - 700) / 900.0 * 0.78))))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: gy, R.L0, h=30, ys=(gy - 2, gy + 2))}
    return R.finish(an)


# =================================================================== S2 the chasm
def _jag(rng, xs, ys, amp):
    return np.array([(x, y + (rng.uniform(-amp, amp) if 0 < i < len(xs) - 1 else 0)) for i, (x, y) in enumerate(zip(xs, ys))])


def _chasm(sk, R, cx, cy, rx, ry, seed=5, roots=True):
    """a torn rift in the turf seen from a little above: cracks run out, the far lip and the rock face under it,
    the umber dark below, the near lip with heaved turf. Layers +5 (+6 near lip)."""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    n = 17
    t = np.linspace(0, 1, n)
    xs = cx - rx + 2 * rx * t + np.r_[0, rng.uniform(-rx * 0.03, rx * 0.03, n - 2), 0]
    s = np.sin(np.pi * t) ** 0.8
    asym = 1 + 0.25 * np.sin(np.pi * t * 2 + 0.6)
    far = _jag(rng, xs, cy - ry * 0.62 * s * asym, ry * 0.07)
    for i in range(2, n - 2, 3):          # rock teeth on the far lip
        far[i][1] += ry * 0.08 * s[i]
    near = _jag(rng, xs, cy + ry * 0.55 * s, ry * 0.07)
    F, N = smooth(*far, n=12), smooth(*near, n=12)
    sF = np.interp(np.linspace(0, 1, len(F)), t, s)
    Dp = F + np.stack([np.zeros(len(F)), ry * 0.5 * sF], 1)          # where the face falls into the dark
    Dp[:, 1] = np.minimum(Dp[:, 1], N[:, 1] - ry * 0.12 * sF)
    R.L(5)
    # 1 cracks run out from both ends and from the lips
    for end, d in ((far[0], -1), (far[-1], 1)):
        P = [tuple(end)]
        for k in range(5):
            P.append((P[-1][0] + d * rng.uniform(35, 75) * (1 - k * 0.12), P[-1][1] + rng.uniform(-12, 12)))
        pen(sk, np.array(P), 3.2)
        for j in (1, 3):
            flick(sk, poly(P[j], (P[j][0] + d * 26, P[j][1] + rng.choice([-1, 1]) * 22), (P[j][0] + d * 40, P[j][1] + rng.choice([-1, 1]) * 30)), w=1.4, a=0.7)
    for k in range(9):
        i = int(rng.integers(2, n - 2))
        src = far[i] if k % 2 else near[i]
        dd = -1 if k % 2 else 1
        P = [tuple(src)]
        for j in range(3):
            P.append((P[-1][0] + rng.uniform(-26, 26), P[-1][1] + dd * rng.uniform(14, 30) * (1.0 if dd > 0 else 0.6)))
        flick(sk, np.array(P), w=1.5, a=0.75)
    # 2 the opening
    hole = np.vstack([F, N[::-1]])
    sk.occ(hole)
    pen(sk, F, 4.8)
    # the far face: strata following the lip, roots, hatching
    face = np.vstack([F, Dp[::-1]])
    for k in (0.22, 0.45, 0.7):
        P = F + (Dp - F) * k
        P = P + np.stack([np.zeros(len(P)), rng.uniform(-2, 2, len(P))], 1)
        lo, hi = int(len(P) * rng.uniform(0.05, 0.2)), int(len(P) * rng.uniform(0.8, 0.95))
        ln(sk, P[lo:hi], w=1.3, a=0.55)
    for i in range(3, len(F) - 3, 5):     # vertical fissures in the face
        x, y = F[i]
        yb = Dp[i][1]
        if yb - y > 20:
            flick(sk, poly((x, y + 4), (x + rng.uniform(-6, 6), (y + yb) / 2), (x + rng.uniform(-8, 8), yb)), w=1.3, a=0.6)
    if roots:
        for i in range(2, len(F) - 2, 3):
            x, y = F[i]
            L = rng.uniform(18, 50) * (0.4 + sF[i])
            flick(sk, quad((x, y + 2), (x + rng.uniform(-8, 8), y + L * 0.6), (x + rng.uniform(-14, 14), y + L)), w=1.1, a=0.75)
    hatch_lines(sk, np.vstack([(F + Dp) / 2, Dp[::-1]]), ang=80, sp=7, w=1.1, a=0.5, total=0.4)
    abyss = np.vstack([Dp, N[::-1]])
    hatch_lines(sk, abyss, ang=15, sp=6, w=1.4, a=0.65, total=0.5)
    R.L(6)
    pen(sk, N, 5.4)
    # grass hanging over the near lip, clods broken off
    for i in range(1, len(N) - 1, 4):
        x, y = N[i]
        for j in range(int(rng.integers(2, 5))):
            lean = rng.uniform(-0.5, 0.5)
            hh = rng.uniform(10, 22)
            flick(sk, quad((x + j * 3, y + 2), (x + j * 3 + lean * 6, y - hh * 0.5), (x + j * 3 + lean * hh * 0.8, y - hh)), w=1.2, a=0.75)
    # turf along the far lip: the meadow continues behind it
    for i in range(1, len(F) - 1, 3):
        x, y = F[i]
        grass(sk, x, y + 1, h=rng.uniform(8, 16), a=0.6, n=3)
    R.L(5)
    wash(sk, face, UMBERW, 0.55)
    wash(sk, np.vstack([F, (F + (0, 14))[::-1]]), DARK, 0.4, delay=0.3, k=1)
    wash(sk, np.vstack([(F + Dp) / 2, Dp[::-1]]), DARK, 0.45, delay=0.4, k=2)
    wash(sk, abyss, DARK, 0.95, delay=0.6, k=3)
    wash(sk, abyss, DARK, 0.7, dur=1.6, delay=1.0, k=4)
    core = np.vstack([Dp[2:-2] + (0, 5), (N[2:-2] - (0, 6))[::-1]])
    core = core + np.stack([rng.uniform(-3, 3, len(core)), rng.uniform(-3, 3, len(core))], 1)
    sk.inkfill(core, a=0.62, dur=1.6)
    return {'chasm': (cx, cy), 'left': (cx - rx, cy), 'right': (cx + rx, cy), 'mouth': (cx, cy + ry * 0.2),
            'far': F, 'near': N}


def _scar(sk, R, cx, cy, rx, seed=5):
    """the sealed ground: a seam of raw earth, turf ridged along it, a few flattened tufts"""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    R.L(5)
    n = 15
    xs = np.linspace(cx - rx, cx + rx, n)
    S = _jag(rng, xs, cy + 10 * np.sin(np.linspace(0, np.pi * 2, n)), 9)
    P = smooth(*S)
    w = 9 * np.sin(np.linspace(0, np.pi, len(P))) + 1
    up = P - np.stack([np.zeros(len(P)), w], 1)
    dn = P + np.stack([np.zeros(len(P)), w * 0.7], 1)
    seam = np.vstack([up, dn[::-1]])
    sk.occ(seam)
    pen(sk, up, 3.0)
    pen(sk, dn, 2.6)
    flick(sk, P[3:-3], w=1.3, a=0.7)
    for i in range(3, len(P) - 3, 4):
        x, y = P[i]
        flick(sk, poly((x, y - w[i]), (x + rng.uniform(-6, 6), y - w[i] - 14), (x + rng.uniform(-10, 10), y - w[i] - 24)), w=1.2, a=0.55)
        flick(sk, poly((x, y + w[i] * 0.7), (x + rng.uniform(-6, 6), y + w[i] + 12)), w=1.2, a=0.55)
    wash(sk, seam, UMBERW, 0.6)
    wash(sk, np.vstack([up - (0, 30), up[::-1]]), UMBERW, 0.15, delay=0.3, k=1)
    return {'scar': (cx, cy), 'left': (cx - rx, cy), 'right': (cx + rx, cy)}


def set_chasm(sk, variant='open', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, seed=21):
    """S2 the chasm. World x0..x0+width.
    'open'   the meadow torn open: cracks run out, rock lips, the far wall face with roots, the dark cleft (y -400..1080)
    'sealed' the closed ground: a seam of raw earth across the grass, fallen flowers; the sky runs up to y=-900 so the camera
             can tilt UP from the earth to the sky
    'way_up' a rising passage through the rock from umber dark (y 1080) to the light at the surface (y -1000);
             world y -1100..1080; use anchors night_at(cam_y) and path (points bottom to top) for the climbing chariot
    anchors: chasm, chasm_left, chasm_right, mouth (where the horses surge out), flowers (fallen flowers), opening (way_up),
             path (way_up), night_at (way_up), dyn: wind(u), dust(u, k) (grit falling from the lips, open)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    cx = x0 + W * 0.5
    an = {}
    if variant == 'way_up':
        return _way_up(sk, R, x0, W, an)
    if variant == 'open':
        _meadow(sk, R, x0, W, clear=[(cx, 760, W * 0.36)], dens=0.75, seed=seed, edge=590, trees=True)
        ch = _chasm(sk, R, cx, 780, min(W * 0.34, 660), 190, seed=seed + 1)
        an.update(chasm=ch['chasm'], chasm_left=ch['left'], chasm_right=ch['right'], mouth=ch['mouth'])
        F = ch['far']
        def dust(u, k=1.0, L=layer + 5):
            out = []
            rng = np.random.default_rng(3)
            for i in range(14):
                j = int(rng.integers(2, len(F) - 2))
                x, y = F[j]
                ph = (u * 0.9 + rng.uniform(0, 1)) % 1.0
                yy = y + ph * 90
                out.append(('s', seg((x, yy), (x + 1, yy + 6), 2), 1.6, 0.6 * k * (1 - ph), L))
            return out
        an['dyn'] = {'dust': dust}
        ground = _ground_fn(940, x0, 8)
    else:   # sealed
        R.L(0)
        band_wash(sk, x0 - 200, x0 + W + 200, -900, -200, SKYW, 0.12, n=2, up=False)
        cloud(sk, x0 + W * 0.3, -420, 1.2, a=0.5)
        cloud(sk, x0 + W * 0.72, -650, 1.0, a=0.5)
        cloud(sk, x0 + W * 0.15, -800, 0.8, a=0.45)
        _meadow(sk, R, x0, W, clear=[(cx, 790, 260)], dens=0.8, seed=seed, edge=590)
        sc = _scar(sk, R, cx, 800, min(W * 0.3, 560), seed=seed + 1)
        rng = sk.rng
        R.L(6)
        fl = []
        for k in range(7):
            fx = cx + rng.uniform(-0.8, 0.8) * min(W * 0.3, 560)
            fy = 800 + rng.uniform(26, 120)
            kd = ['rose', 'crocus', 'iris', 'lily', 'violet', 'hyacinth', 'daisy'][k]
            _rotated(sk, (fx, fy), rng.choice([-1, 1]) * rng.uniform(1.25, 1.7), lambda kd=kd, fx=fx, fy=fy: flower(sk, kd, fx, fy, s=1.1))
            fl.append((fx, fy))
        an.update(chasm=sc['scar'], chasm_left=sc['left'], chasm_right=sc['right'], flowers=fl)
        ground = _ground_fn(940, x0, 8)
    an['ground'] = ground
    an['bounds'] = (x0, x0 + W, -900 if variant == 'sealed' else -400, 1080)
    an['dyn'] = dict(an.get('dyn', {}), wind=_wind_fn(x0, W, ground, layer))
    return R.finish(an)


def _way_up(sk, R, x0, W, an):
    """a rising passage through the rock: rock walls of boulders either side, umber dark below, light at the top"""
    rng = sk.rng
    x1 = x0 + W
    ytop, ybot = -1100, 1080
    cx = x0 + W * 0.5
    path = [(cx - W * 0.12, ybot + 40), (cx + W * 0.05, 600), (cx - W * 0.04, 150), (cx + W * 0.06, -300), (cx, -720)]
    Pc = smooth(*path)
    def mid(y):
        return float(np.interp(y, Pc[::-1, 1], Pc[::-1, 0]))
    def half(y):
        f = (y - ytop) / (ybot - ytop)
        return W * (0.17 + 0.16 * f)
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, ytop - 100, -760, SKYW, 0.3, n=3, amp=16, seed=2)
    cloud(sk, cx - W * 0.2, -960, 0.9, a=0.5)
    cloud(sk, cx + W * 0.25, -1010, 0.7, a=0.45)
    # the passage floor: graded dark, wavy edges
    wash(sk, rect(x0 - 200, -760, x1 + 200, ybot + 100), UMBERW, 0.3)
    soft_band(sk, x0 - 200, x1 + 200, -300, ybot + 100, DARK, 0.8, n=5, amp=30, seed=3)
    for yy in np.arange(-640, ybot, 130):
        xx = mid(yy)
        flick(sk, quad((xx - half(yy) * 0.6, yy), (xx, yy + rng.uniform(-20, 20)), (xx + half(yy) * 0.6, yy + rng.uniform(-10, 10))), w=1.3, a=0.45)
    R.L(1)
    ys = np.linspace(-760, ybot + 60, 18)
    Lw = np.array([(mid(y) - half(y) + rng.uniform(-36, 36), y) for y in ys])
    Rw = np.array([(mid(y) + half(y) + rng.uniform(-36, 36), y) for y in ys])
    Ls, Rs = smooth(*Lw), smooth(*Rw)
    for S, sd in ((Ls, -1), (Rs, 1)):
        far = x0 - 200 if sd < 0 else x1 + 200
        body = np.vstack([[(far, -760)], S, [(far, ybot + 100)]])
        sk.occ(body)
        pen(sk, S, 5.2)
        def inside(x, y, S=S, sd=sd):
            xe = float(np.interp(y, S[:, 1], S[:, 0]))
            return (x - xe) * sd > 30
        rockface(sk, inside, x0 - 200, x1 + 200, -740, ybot + 60, cell=170, a=0.75, seed=11 if sd < 0 else 12)
        band = np.vstack([S, (S + (sd * 80, 0))[::-1]])
        hatch_lines(sk, band, ang=70 if sd < 0 else 110, sp=7, w=1.2, a=0.5, total=0.5)
        wash(sk, body, STONE, 0.4)
        for j, yk in enumerate((-200, 150, 450, 750)):
            part = clip_poly_below(body * (1, -1), -yk)
            if part is not None:
                wash(sk, part * (1, -1), DARK, 0.15, k=j + 1)
    R.L(2)
    pen(sk, smooth((x0 - 200, -760), (Ls[0][0], -762)), 3.4)
    pen(sk, smooth((Rs[0][0], -762), (x1 + 200, -760)), 3.4)
    tufts(sk, x0 - 150, Ls[0][0] + 10, -760, n=18, h=26, a=0.7)
    tufts(sk, Rs[0][0] - 10, x1 + 150, -760, n=18, h=26, a=0.7)
    for x in np.linspace(Ls[0][0] - 160, Rs[0][0] + 160, 26):
        if rng.random() < 0.4:
            continue
        L = rng.uniform(30, 110)
        flick(sk, quad((x, -756), (x + rng.uniform(-10, 10), -756 + L * 0.5), (x + rng.uniform(-20, 20), -756 + L)), w=1.1, a=0.6)
    wash(sk, rect(x0 - 200, -800, x1 + 200, -755), SAGE, 0.35)
    an.update(opening=(cx, -760), path=[tuple(p) for p in Pc], bounds=(x0, x1, ytop, ybot),
              ground=lambda x: float(ybot - 60), night=0.45, glows=[(cx, -760, 380)],
              night_at=lambda cy: float(min(0.78, max(0.0, (cy + 600) / 1300.0 * 0.78))))
    _glow(sk, cx, -820, 420, 0.9)
    an['dyn'] = {'light': lambda u, k=1.0, L=R.L0 + 5: [('w', ellpoly(cx, -820, W * 0.42, 420, 30), GLOW, 0.9 * k, L)]}
    return R.finish(an)


def soft_band(sk, x0, x1, ytop, ybot, col, a, n=3, amp=16, seed=0, delay=0.2, down=False):
    """a graded wash with wavy (wet) upper edges, strongest at the bottom (down=True: strongest at the top)"""
    rng = np.random.default_rng(seed)
    if down:
        for k in range(n):
            yb = ybot - (ybot - ytop) * k / n
            xs = np.linspace(x0, x1, max(24, int((x1 - x0) / 28)))
            bot = np.array([(x, yb + amp * math.sin(x / 170.0 + k * 1.7 + seed) + rng.uniform(-7, 7)) for x in xs])
            wash(sk, np.vstack([[(x0, ytop)], [(x1, ytop)], bot[::-1]]), col, a / n, delay=delay + 0.12 * k, k=k + 1)
        return
    for k in range(n):
        yt = ytop + (ybot - ytop) * k / n
        xs = np.linspace(x0, x1, max(24, int((x1 - x0) / 28)))
        top = np.array([(x, yt + amp * math.sin(x / 170.0 + k * 1.7 + seed) + rng.uniform(-7, 7)) for x in xs])
        wash(sk, np.vstack([top, [(x1, ybot), (x0, ybot)]]), col, a / n, delay=delay + 0.12 * k, k=k + 1)


def _foliage(sk, cx, cy, rx, ry, s, a=1.0, leaves=10):
    """one rounded foliage mass with a scalloped, broken outline and leaf flicks"""
    rng = sk.rng
    m = 14
    pts = []
    for i in range(m):
        t = 2 * math.pi * i / m
        rr = 1 + (0.13 if i % 2 else -0.07) + rng.uniform(-0.05, 0.05)     # lobed: no long straight side
        pts.append((cx + math.cos(t) * rx * rr, cy + math.sin(t) * ry * rr))
    Q = smooth(*(pts + pts[:3]), n=5)
    Q = Q[:5 * m + 1]
    k = 0
    while k < len(Q) - 3:
        L = int(rng.integers(5, 10))
        piece = Q[k:k + L]
        if len(piece) > 2 and (rng.random() < 0.85 or piece[:, 1].mean() < cy):
            flick(sk, piece, w=1.8, a=a * 0.9, wob=0.5)
        k += L + int(rng.integers(0, 3))
    for _ in range(leaves):
        px = cx + rng.uniform(-0.7, 0.7) * rx
        py = cy + rng.uniform(-0.6, 0.7) * ry
        ang = rng.uniform(-0.9, -0.2)
        q = np.array([(px, py), (px + 10 * s * math.cos(ang), py + 10 * s * math.sin(ang))])
        flick(sk, q, w=1.2, a=0.5)
    return Q


def flower_clump(sk, kind, x, y, s=1.0, n=3, a=0.9, wa=0.5):
    """a small clump: leaves fanning from one root and n flowers of one kind on stems of different heights"""
    rng = sk.rng
    for k in range(2 + n // 2):
        lean = rng.uniform(-0.6, 0.6)
        L = rng.uniform(12, 22) * s
        flick(sk, quad((x, y), (x + lean * L * 0.4, y - L * 0.6), (x + lean * L, y - L)), w=1.2 * s ** 0.4, a=a * 0.6)
    heads = []
    for i in range(n):
        lean = (i - (n - 1) / 2) * 0.18 + rng.uniform(-0.08, 0.08)
        heads.append(flower(sk, kind, x + (i - (n - 1) / 2) * 3 * s, y, s=s * rng.uniform(0.85, 1.1), lean=lean, a=a, wa=wa,
                            h=None if i == 0 else {'rose': 46, 'crocus': 26, 'violet': 18, 'iris': 54, 'hyacinth': 40,
                                                   'lily': 58, 'poppy': 44, 'daisy': 30}[kind] * rng.uniform(0.7, 1.05)))
    return heads


def grass(sk, x, y, h=26, a=0.6, w=1.2, n=None):
    """one grass tuft"""
    rng = sk.rng
    for k in range(n or int(rng.integers(3, 6))):
        lean = rng.uniform(-0.55, 0.55)
        hh = h * rng.uniform(0.55, 1.1)
        flick(sk, quad((x + k * 2.5, y), (x + k * 2.5 + lean * hh * 0.3, y - hh * 0.6), (x + k * 2.5 + lean * hh, y - hh)), w=w, a=a)


def throne(sk, x, y, s=1.0, view='side', f=1, a=1.0, col=UMBERW, wa=0.42, back=1.0):
    """a high-backed throne standing on y. view='side': profile, the sitter faces +x*f (back post behind them);
    view='front': frontal. Returns {'seat': (x, y), 'feet': (x, y), 'top': (x, y)}"""
    sh = 112 * s          # seat height
    if view == 'front':
        hw = 78 * s
        bt = y - sh - 230 * s * back
        backp = np.array([(x - hw * 0.9, y - sh), (x - hw * 0.95, bt + 20 * s), (x - hw * 0.6, bt), (x + hw * 0.6, bt), (x + hw * 0.95, bt + 20 * s), (x + hw * 0.9, y - sh)])
        sk.occ(backp)
        pen(sk, poly(*backp), 3.0, a)
        ln(sk, poly((x - hw * 0.62, y - sh - 10), (x - hw * 0.66, bt + 30 * s), (x + hw * 0.66, bt + 30 * s), (x + hw * 0.62, y - sh - 10)), w=1.6, a=a * 0.8)
        for d in (-1, 1):
            flick(sk, arc(x + d * hw * 0.78, bt + 2, 12 * s, 12 * s, 0, 360, 12), w=1.8, a=a)
        seat = rect(x - hw * 1.15, y - sh - 14 * s, x + hw * 1.15, y - sh + 8 * s)
        sk.occ(seat)
        pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
        for d in (-1, 1):
            arm = poly((x + d * hw * 1.15, y - sh - 14 * s), (x + d * hw * 1.2, y - sh - 70 * s), (x + d * hw * 0.92, y - sh - 76 * s))
            pen(sk, arm, 2.4, a)
            leg = smooth((x + d * hw * 1.05, y - sh + 8 * s), (x + d * hw * 1.0, y - sh * 0.5), (x + d * hw * 1.08, y - 16 * s), (x + d * hw * 1.0, y))
            pen(sk, leg, 2.8, a)
            flick(sk, ell(x + d * hw * 1.03, y - sh * 0.5, 8 * s, 6 * s, over=0), w=1.4, a=a)
        wash(sk, backp, col, wa)
        wash(sk, seat, col, wa)
        wash(sk, rect(x - hw * 0.6, bt + 30 * s, x + hw * 0.6, y - sh - 14), WINE, 0.35, delay=0.4)
        return {'seat': (x, y - sh - 10 * s), 'feet': (x, y), 'top': (x, bt)}
    # side view: the back post rises behind the sitter
    bx = x - f * 62 * s
    bt = y - sh - 250 * s * back
    post = smooth((bx, y), (bx - f * 4 * s, y - sh), (bx - f * 12 * s, bt + 40 * s), (bx - f * 24 * s, bt))
    post2 = post + (f * 16 * s, 0)
    body = np.vstack([post, post2[::-1]])
    sk.occ(body)
    pen(sk, post, 3.0, a)
    pen(sk, post2[1:], 2.6, a)
    fin = arc(bx - f * 30 * s, bt - 2 * s, 16 * s, 14 * s, 300 if f > 0 else 240, 600 if f > 0 else -60, 16)
    ln(sk, fin, w=2.2, a=a)
    seat = rect(min(bx, x + f * 72 * s), y - sh - 12 * s, max(bx, x + f * 72 * s), y - sh + 6 * s)
    sk.occ(seat)
    pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
    fl = x + f * 66 * s
    leg = smooth((fl, y - sh + 6 * s), (fl - f * 4 * s, y - sh * 0.55), (fl + f * 4 * s, y - 18 * s), (fl, y))
    pen(sk, leg, 2.8, a)
    flick(sk, ell(fl - f * 2 * s, y - sh * 0.55, 8 * s, 6 * s, over=0), w=1.4, a=a)
    arm = smooth((bx + f * 8 * s, y - sh - 74 * s), (x + f * 30 * s, y - sh - 78 * s), (x + f * 62 * s, y - sh - 70 * s), (x + f * 66 * s, y - sh - 12 * s))
    pen(sk, arm, 2.4, a)
    stool = rect(x + f * 70 * s - 46 * s, y - 22 * s, x + f * 70 * s + 46 * s, y)
    sk.occ(stool)
    ln(sk, np.vstack([stool, stool[:1]]), w=2.0, a=a)
    wash(sk, body, col, wa)
    wash(sk, seat, col, wa)
    wash(sk, stool, col, wa * 0.8)
    return {'seat': (x, y - sh - 10 * s), 'feet': (x + f * 70 * s, y - 22 * s), 'top': (bx, bt)}


def couch(sk, x, y, s=1.0, f=1, a=1.0, col=UMBERW, wa=0.4):
    """a kline (couch) on y, headrest at the -f end; returns {'seat': (x, y), 'head': (x, y)}"""
    L = 300 * s
    h = 92 * s
    x0, x1 = x - L / 2, x + L / 2
    top = y - h
    frame = rect(x0, top, x1, top + 18 * s)
    sk.occ(frame)
    pen(sk, poly(frame[0], frame[1], frame[2], frame[3], frame[0]), 2.6, a)
    hx = x0 if f > 0 else x1
    head = smooth((hx, top), (hx - f * 4 * s, top - 50 * s), (hx + f * 18 * s, top - 66 * s), (hx + f * 30 * s, top - 52 * s))
    pen(sk, head, 2.6, a)
    mat = smooth((x0 + 6 * s, top), (x0 + 30 * s, top - 22 * s), (x1 - 30 * s, top - 20 * s), (x1 - 6 * s, top))
    sk.occ(np.vstack([mat, [(x1 - 6 * s, top), (x0 + 6 * s, top)]]))
    ln(sk, mat, w=2.0, a=a)
    pil = ell(hx + f * 40 * s, top - 30 * s, 32 * s, 16 * s, over=0)
    ln(sk, pil, w=1.8, a=a)
    for lx in (x0 + 26 * s, x1 - 26 * s):
        leg = smooth((lx, top + 18 * s), (lx - 6 * s, top + 40 * s), (lx + 6 * s, y - 20 * s), (lx, y))
        pen(sk, leg, 2.6, a)
        flick(sk, ell(lx, top + 40 * s, 9 * s, 6 * s, over=0), w=1.4, a=a)
    flick(sk, seg((x0 + 40 * s, top + 9 * s), (x1 - 40 * s, top + 9 * s)), w=1.2, a=a * 0.6)
    wash(sk, frame, col, wa)
    wash(sk, np.vstack([mat, [(x1 - 6 * s, top), (x0 + 6 * s, top)]]), WINE, 0.38)
    wash(sk, ellpoly(hx + f * 40 * s, top - 30 * s, 32 * s, 16 * s, 16), LINEN, 0.5)
    return {'seat': (x, top - 14 * s), 'head': (hx + f * 40 * s, top - 30 * s), 'feet': (x, y)}


def tripod_lamp(sk, x, y, s=1.0, a=1.0):
    """a bronze tripod brazier standing on y; returns the flame point"""
    h = 150 * s
    bowl_y = y - h
    for d in (-1, 0, 1):
        pen(sk, smooth((x + d * 34 * s, y), (x + d * 22 * s, y - h * 0.5), (x + d * 16 * s, bowl_y + 6 * s)), 2.2 if d else 1.6, a)
    flick(sk, seg((x - 26 * s, y - h * 0.42), (x + 26 * s, y - h * 0.42)), w=1.4, a=a)
    bowl = np.vstack([arc(x, bowl_y, 36 * s, 22 * s, 0, 180, 14), seg((x - 36 * s, bowl_y), (x + 36 * s, bowl_y))])
    sk.occ(bowl)
    pen(sk, arc(x, bowl_y, 36 * s, 22 * s, 0, 180, 14), 2.4, a)
    ln(sk, ell(x, bowl_y, 36 * s, 7 * s, over=0), w=1.8, a=a)
    wash(sk, bowl, GOLDW, 0.5)
    return (x, bowl_y - 2 * s)


def altar(sk, x, y, s=1.0, a=1.0, col=STONE, wa=0.38):
    """a stone altar with volute ends standing on y; returns the point the smoke rises from"""
    w2, h = 90 * s, 110 * s
    base = rect(x - w2 - 10 * s, y - 16 * s, x + w2 + 10 * s, y)
    body = rect(x - w2, y - h, x + w2, y - 16 * s)
    for P in (base, body):
        sk.occ(P)
        pen(sk, poly(P[0], P[1], P[2], P[3], P[0]), 2.4, a)
    top = rect(x - w2 - 8 * s, y - h - 14 * s, x + w2 + 8 * s, y - h)
    sk.occ(top)
    pen(sk, poly(top[0], top[1], top[2], top[3], top[0]), 2.4, a)
    for d in (-1, 1):
        vx = x + d * (w2 - 8 * s)
        flick(sk, arc(vx, y - h - 22 * s, 12 * s, 12 * s, 0, 330, 14), w=1.8, a=a)
    flick(sk, seg((x - w2 + 10 * s, y - h * 0.55), (x + w2 - 10 * s, y - h * 0.55)), w=1.3, a=0.7)
    for k in range(5):
        xx = x - w2 * 0.6 + k * w2 * 0.3
        flick(sk, arc(xx, y - h * 0.38, 9 * s, 7 * s, 180, 360, 8), w=1.2, a=0.6)
    hatch_lines(sk, rect(x + w2 * 0.55, y - h, x + w2, y - 16 * s), ang=80, sp=6, w=1.0, a=0.45, total=0.1)
    wash(sk, np.vstack([top[:2], top[2:]]), col, wa)
    wash(sk, body, col, wa)
    wash(sk, base, col, wa * 1.1)
    # embers on top
    fl = np.vstack([arc(x, y - h - 14 * s, 40 * s, 12 * s, 180, 360, 12)])
    ln(sk, fl, w=1.6, a=a)
    wash(sk, np.vstack([fl, [(x + 40 * s, y - h - 14 * s)]]), FIRE, 0.4)
    return (x, y - h - 26 * s)


def pomegranate_tree(sk, x, y, s=1.0, a=1.0, fruit=7, seed=3):
    """a small pomegranate tree: a slim forked trunk, small-leaved crown, round crowned fruits (terracotta wash)"""
    rng = np.random.default_rng(seed)
    T1 = smooth((x - 8 * s, y), (x - 4 * s, y - 80 * s), (x - 20 * s, y - 150 * s))
    T2 = smooth((x + 8 * s, y), (x + 6 * s, y - 70 * s), (x + 26 * s, y - 140 * s))
    sk.occ(np.vstack([T1, T2[::-1]]))
    pen(sk, T1, 2.8, a)
    pen(sk, T2, 2.8, a)
    for b in [((x - 20 * s, y - 150 * s), (x - 70 * s, y - 190 * s), (x - 110 * s, y - 200 * s)),
              ((x + 26 * s, y - 140 * s), (x + 70 * s, y - 180 * s), (x + 110 * s, y - 190 * s)),
              ((x, y - 140 * s), (x + 6 * s, y - 200 * s), (x - 6 * s, y - 250 * s))]:
        ln(sk, quad(*b), w=2.0, a=a)
    crown = [(-60, -205, 90, 58), (40, -215, 95, 60), (-5, -265, 80, 50)]
    polys = [_foliage(sk, x + mx * s, y + my * s, rx * s, ry * s, s, a, leaves=16) for (mx, my, rx, ry) in crown]
    for Q in polys:
        wash(sk, Q, OLIVE, 0.4)
    fr = []
    for k in range(fruit):
        fx = x + rng.uniform(-130, 130) * s
        fy = y + rng.uniform(-290, -170) * s
        r = rng.uniform(10, 14) * s
        P = ellpoly(fx, fy, r, r, 18)
        sk.occ(P)
        ln(sk, ell(fx, fy, r, r, over=0), w=1.8, a=a)
        ln(sk, poly((fx - 4 * s, fy - r + 1), (fx - 3 * s, fy - r - 5 * s), (fx, fy - r - 2 * s), (fx + 3 * s, fy - r - 5 * s), (fx + 4 * s, fy - r + 1)), w=1.4, a=a)
        wash(sk, P, TERRA, 0.6)
        fr.append((fx, fy))
    return fr


def doorway(sk, x, y, w2=80, h=260, a=1.0, dark=0.7, col=DARK):
    """a doorway (posts and lintel) standing on y; the opening is washed dark. Returns the opening polygon"""
    op = rect(x - w2, y - h, x + w2, y)
    sk.occ(op)
    pen(sk, seg((x - w2, y), (x - w2, y - h)), 3.0, a)
    pen(sk, seg((x + w2, y), (x + w2, y - h)), 3.0, a)
    pen(sk, seg((x - w2 - 26, y - h), (x + w2 + 26, y - h)), 3.4, a)
    ln(sk, seg((x - w2 - 26, y - h - 18), (x + w2 + 26, y - h - 18)), w=2.0, a=a)
    ln(sk, seg((x - w2 - 26, y - h), (x - w2 - 26, y - h - 18)), w=1.6, a=a)
    ln(sk, seg((x + w2 + 26, y - h), (x + w2 + 26, y - h - 18)), w=1.6, a=a)
    if dark > 0:
        wash(sk, op, col, dark)
    return op


# =================================================================== S3 underworld hall


def set_underworld(sk, variant='hall', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=31, lamps=True):
    """S3 the hall of Hades. Night ~0.75, lit by lamps (set lamps=False to leave the lights to the shot).
    'hall'   back wall with a meander frieze, a row of dark columns, the throne on a dais (right of centre), the couch
             (left of centre), a stair at the left climbing to faint light, a pomegranate tree in a garden corner at the
             right, tripod lamps. World x0..x0+width (2400 recommended for a pan), y 0..1080.
    'stair'  the way down: a long stair falling from the light (top, y -1400) to the hall floor (y 1080), for a tilt down
             with Hermes or Persephone; world y -1500..1080; stair anchors stair_top, stair_bottom, stair (list of tread points)
    'gloom'  the dim plain of shades: low umber swells, asphodel stalks, a small lit group area at the right ('lit')
    anchors: throne (seat), throne_feet, throne_side (seat of a side-view throne), couch (seat), couch_head, stair_top,
             stair_bottom, tree, fruits, lamps [(x, y) flame points], doorway, floor y, lit, night, glows,
             dyn: flames(u, k=1), shades_mist(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    rng = sk.rng
    an = {'night': 0.75}
    if variant == 'stair':
        return _uw_stair(sk, R, x0, W, an, lamps)
    if variant == 'gloom':
        return _uw_gloom(sk, R, x0, W, an, lamps)
    floor = 760
    R.L(0)
    # back wall and frieze
    pen(sk, seg((x0 - 100, floor), (x1 + 100, floor)), 4.0)
    pen(sk, seg((x0 - 100, 120), (x1 + 100, 120)), 3.0)
    meander(sk, x0 - 60, x1 + 60, 136, h=28, w=1.8, a=0.85)
    wash(sk, rect(x0 - 100, 0, x1 + 100, floor), UMBERW, 0.45)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 120), DARK, 0.4, k=1)
    soft_band(sk, x0 - 100, x1 + 100, 420, floor, DARK, 0.3, n=3, amp=18, seed=seed)
    # stone courses on the back wall
    for yy in np.arange(220, floor - 20, 64):
        ln(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.0, a=0.3)
        for xx in np.arange(x0 - 100 + (yy % 128) * 0.9, x1 + 100, 150):
            flick(sk, seg((xx, yy), (xx, yy + 64)), w=1.0, a=0.28)
    # floor in perspective
    R.L(1)
    vp = (x0 + W * 0.55, 300)
    for k in range(-10, 13):
        xb = vp[0] + k * 210
        P = np.array([vp, (xb, 1100)])
        t = (floor - vp[1]) / (1100 - vp[1])
        a_ = P[0] + (P[1] - P[0]) * t
        flick(sk, np.array([a_, P[1]]), w=1.1, a=0.35)
    for yy in (800, 860, 940, 1040):
        flick(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.1, a=0.35)
    wash(sk, rect(x0 - 100, floor, x1 + 100, 1100), UMBERW, 0.4)
    # the stair at the left: rising to faint light
    sx0, sx1 = x0 + W * 0.02, x0 + W * 0.2
    st = _stair_side(sk, (x0 + W * 0.2, floor), (x0 + W * 0.04, 190), n=12, depth=110)
    # columns
    R.L(2)
    cols = []
    xs = np.linspace(x0 + W * 0.26, x1 - W * 0.04, 6)
    for i, cx in enumerate(xs):
        column(sk, cx, floor, 560, r=30, order='doric', wa=0.4, col=STONE)
        cols.append(cx)
    for cx in cols:
        wash(sk, rect(cx - 34, floor - 560, cx + 34, floor), DARK, 0.25, k=2)
    entablature(sk, x0 + W * 0.22, x1 + 100, floor - 600, h=64, a=0.95, wa=0.35)
    # dais and throne
    R.L(3)
    tx = x0 + W * 0.66
    dtop = steps(sk, tx - 200, tx + 200, floor - 44, n=3, rise=26, inset=22, wa=0.4)
    dais_y = floor - 44
    th = throne(sk, tx, dais_y, s=1.2, view='front', back=0.62, wa=0.5)
    cx_ = x0 + W * 0.4
    co = couch(sk, cx_, 900, s=1.15, f=1)
    lamp_pts = []
    if lamps:
        for lx in (x0 + W * 0.53, x0 + W * 0.8):
            lamp_pts.append(tripod_lamp(sk, lx, 930, 1.1))
    # garden corner with the pomegranate tree
    gx = x0 + W * 0.93
    bed = smooth((gx - 170, 1000), (gx - 120, 960), (gx + 120, 958), (gx + 200, 990))
    pen(sk, bed, 2.4)
    fr = pomegranate_tree(sk, gx, 975, 1.25)
    tufts(sk, gx - 150, gx + 170, 978, 10, h=18, a=0.6)
    an.update(throne=th['seat'], throne_feet=th['feet'], couch=co['seat'], couch_head=co['head'], couch_feet=co['feet'],
              stair_top=st['top'], stair_bottom=st['bottom'], stair=st['treads'], tree=(gx, 975), fruits=fr, lamps=lamp_pts,
              floor=floor, ground=lambda x: 940.0, bounds=(x0, x1, 0, 1080))
    glows = [(p[0], p[1] - 20, 260) for p in lamp_pts] + [(st['top'][0] + 40, st['top'][1] - 40, 220), (tx, 420, 420)]
    an['glows'] = glows
    if lamps:
        for (gx_, gy_, r) in glows[:-1]:
            _glow(sk, gx_, gy_, r, a=0.75)
        _glow(sk, tx, 460, 380, a=0.35)
    an['dyn'] = {'flames': lambda u, k=1.0, L=layer + 4: sum([fire_items(p[0], p[1], u, s=0.9, k=k, L=L, glow=False, seed=i)
                                                              for i, p in enumerate(lamp_pts)], [])}
    return R.finish(an)


def _stair_side(sk, bottom, top, n=12, depth=110, a=1.0, light=True):
    """a straight stair seen from the side climbing from bottom (x, y) to top (x, y), with its side wall; returns treads"""
    bx, by = bottom
    tx, ty = top
    pts = []
    for k in range(n + 1):
        f = k / n
        pts.append((bx + (tx - bx) * f, by + (ty - by) * f))
    prof = []
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        prof += [(xa, ya), (xa, yb)]
    prof.append(pts[-1])
    Pp = np.array(prof)
    side = np.vstack([Pp, [(tx, by), (bx, by)]]) if tx < bx else np.vstack([Pp, [(tx, by)]])
    sk.occ(np.vstack([Pp, [(min(bx, tx) - 400, by), (bx, by)]]))
    pen(sk, Pp, 3.0, a)
    # treads in depth (the stair runs back into the wall)
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        flick(sk, seg((xa, yb), (xa - depth * 0.35, yb - depth * 0.3)), w=1.3, a=0.6)
    back = np.array([(p[0] - depth * 0.35, p[1] - depth * 0.3) for p in prof])
    ln(sk, back, w=1.6, a=0.7)
    wash(sk, np.vstack([Pp, [(min(bx, tx) - 400, by), (bx, by)]]), STONE, 0.35)
    wash(sk, np.vstack([Pp, back[::-1]]), UMBERW, 0.3, k=1)
    if light:
        op = rect(tx - 140, ty - 230, tx + 60, ty)
        sk.occ(op)
        pen(sk, seg((tx - 140, ty - 230), (tx + 60, ty - 230)), 2.6, a)
        pen(sk, seg((tx + 60, ty - 230), (tx + 60, ty)), 2.6, a)
        wash(sk, op, SKYW, 0.4)
    return {'top': tuple(pts[-1]), 'bottom': tuple(pts[0]), 'treads': [tuple(p) for p in pts]}


def _uw_stair(sk, R, x0, W, an, lamps):
    """a long stair from the light (top) down into the umber dark, cut along a rock wall"""
    rng = sk.rng
    x1 = x0 + W
    ytop, ybot = -1500, 1080
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, ytop - 100, -1100, SKYW, 0.3, n=2, amp=14, seed=4, down=True)
    wash(sk, rect(x0 - 200, -1110, x1 + 200, ybot + 100), UMBERW, 0.36)
    soft_band(sk, x0 - 200, x1 + 200, -700, ybot + 100, DARK, 0.75, n=5, amp=30, seed=5)
    rockface(sk, lambda x, y: y > -1090, x0 - 150, x1 + 150, -1080, ybot, cell=190, a=0.6, seed=9)
    op = smooth((x0 - 200, -1100), (x0 + W * 0.3, -1130), (x0 + W * 0.62, -1120), (x1 + 200, -1100))
    pen(sk, op, 4.0)
    tufts(sk, x0 - 150, x1 + 150, lambda x: float(np.interp(x, op[:, 0], op[:, 1])), 26, h=24, a=0.65)
    R.L(1)
    A = np.array([x0 + W * 0.12, -1100.0])
    B = np.array([x0 + W * 0.72, 860.0])
    D = np.array([300.0, 70.0])
    n = 30
    ribbon = np.array([A, A + D, B + D, B])
    sk.occ(np.vstack([ribbon, [B + D + (0, 300), B + (0, 300)]]))
    treads = []
    for k in range(n):
        p = A + (B - A) * k / n
        q = A + (B - A) * (k + 1) / n
        tread_front = np.array([(q[0] - (q[0] - p[0]), p[1] + (q[1] - p[1])), q])
        flick(sk, seg((q[0], q[1]), (q[0] + D[0], q[1] + D[1])), w=1.8, a=0.85)
        flick(sk, seg((p[0], p[1]), (p[0], q[1])), w=1.6, a=0.8)
        flick(sk, seg((p[0], q[1]), (q[0], q[1])), w=1.6, a=0.8)
        treads.append((float(q[0] + D[0] * 0.5), float(q[1] + D[1] * 0.5)))
    pen(sk, seg(A + D, B + D), 2.6)
    side = np.vstack([[A], [B], [B + (0, 120)], [A + (0, 120)]])
    wash(sk, ribbon, STONE, 0.42)
    wash(sk, side, UMBERW, 0.45)
    hatch_lines(sk, side, ang=60, sp=7, w=1.1, a=0.5, total=0.4)
    pen(sk, seg(A + (0, 120), B + (0, 120)), 2.4)
    # the hall floor below
    pen(sk, seg((x0 - 100, 980), (x1 + 100, 980)), 3.6)
    lamp_pts = []
    if lamps:
        lamp_pts.append(tripod_lamp(sk, x0 + W * 0.3, 1050, 1.1))
        _glow(sk, lamp_pts[0][0], lamp_pts[0][1] - 20, 300, 0.75)
    glows = [(x0 + W * 0.3, -1150, 520)] + [(p[0], p[1] - 20, 300) for p in lamp_pts]
    _glow(sk, x0 + W * 0.25, -1150, 560, 0.9)
    an.update(stair_top=treads[0], stair_bottom=treads[-1], stair=treads, lamps=lamp_pts, floor=980,
              ground=lambda x: 1000.0, bounds=(x0, x1, ytop, ybot), glows=glows, night=0.6,
              night_at=lambda cy: float(min(0.78, max(0.15, (cy + 1100) / 1500.0 * 0.78))))
    an['dyn'] = {'flames': lambda u, k=1.0, L=R.L0 + 4: sum([fire_items(p[0], p[1], u, s=0.9, k=k, L=L, glow=False, seed=i)
                                                             for i, p in enumerate(lamp_pts)], [])}
    return R.finish(an)


def _uw_gloom(sk, R, x0, W, an, lamps):
    """the dim plain of the shades: swells of umber ground, asphodel stalks, a lit area at the right"""
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 1100), UMBERW, 0.4)
    soft_band(sk, x0 - 100, x1 + 100, -50, 520, DARK, 0.4, n=3, amp=20, seed=3, down=True)
    for k, (yb, amp) in enumerate([(520, 40), (640, 50), (780, 60)]):
        R.L(k)
        pts = [(x, yb + amp * math.sin((x - x0) / (300 + 90 * k) + k * 1.3) + rng.uniform(-12, 12)) for x in np.linspace(x0 - 100, x1 + 100, 9)]
        ridge(sk, pts, UMBERW if k < 2 else DARK, 0.22 + 0.06 * k, w=2.6 + 0.6 * k, base=1200, shade=0.25)
    R.L(3)
    # asphodel: tall stalks with star-flower spikes
    for k in range(int(W / 70)):
        x = rng.uniform(x0, x1)
        y = rng.uniform(820, 1080)
        hgt = 60 + (y - 820) * 0.5
        flick(sk, quad((x, y), (x + 4, y - hgt * 0.5), (x + rng.uniform(-8, 8), y - hgt)), w=1.3, a=0.6)
        for j in range(5):
            yy = y - hgt + j * hgt * 0.1
            flick(sk, seg((x - 4, yy), (x + 4, yy + 2), 3), w=1.1, a=0.55)
    lit = (x0 + W * 0.78, 900)
    lamp_pts = []
    if lamps:
        lamp_pts.append(tripod_lamp(sk, lit[0] - 120, 960, 0.9))
        lamp_pts.append(tripod_lamp(sk, lit[0] + 140, 980, 0.9))
        _glow(sk, lit[0], lit[1] - 120, 330, 0.85)
    an.update(lit=lit, lamps=lamp_pts, ground=lambda x: 930.0, bounds=(x0, x1, 0, 1080),
              glows=[(lit[0], lit[1] - 120, 330)], night=0.78)
    def mist(u, k=1.0, L=R.L0 + 5):
        out = []
        for i in range(6):
            y = 700 + i * 50
            ph = u * 0.15 + i
            P = np.array([(x0 + (j / 20.0) * W, y + 8 * math.sin(j * 0.7 + ph)) for j in range(21)])
            out.append(('s', P, 1.2, 0.18 * k, L))
        return out
    an['dyn'] = {'flames': lambda u, k=1.0, L=R.L0 + 4: sum([fire_items(p[0], p[1], u, s=0.8, k=k, L=L, glow=False, seed=i)
                                                             for i, p in enumerate(lamp_pts)], []), 'mist': mist}
    return R.finish(an)


def cloud_bank(sk, x0, x1, y, h=160, a=0.9, seed=0, rows=3, under=0.14, L0=None, scale=1.0):
    """a long bank of piled cloud. Each row is one scalloped outline (the union of its puffs); rows step forward and down,
    each on its own layer (L0, L0+1, ...) so the row in front hides the lower part of the row behind.
    Returns the list of row outlines"""
    rng = np.random.default_rng(seed)
    L0 = sk.layer if L0 is None else L0
    outs = []
    for r in range(rows):
        sk.on(L0 + r)
        yy = y + r * h * 0.38
        s = scale * (1.0 + 0.3 * r)
        circ = []
        x = x0 - 120 + rng.uniform(0, 60)
        while x < x1 + 120:
            rad = rng.uniform(55, 95) * s
            circ.append((x, yy + rng.uniform(-10, 10) * s, rad))
            x += rad * rng.uniform(1.05, 1.45)
        T = _envelope(circ, yy + 60 * s)
        body = np.vstack([T, [(T[-1][0], yy + 2000), (T[0][0], yy + 2000)]])
        sk.occ(body)
        ln(sk, T, w=(2.0 + 0.4 * r) * scale ** 0.5, a=a, wob=0.4)
        for (cx, cy, rad) in circ:
            if rng.random() < 0.45:
                flick(sk, arc(cx - rad * 0.1, cy - rad * 0.12, rad * 0.32, rad * 0.22, 170, 410, 14), w=1.2, a=a * 0.5)
        if under > 0:
            lo = T + (0, 34 * s)
            wash(sk, np.vstack([lo, (lo + (0, 70 * s))[::-1]]), UMBERW, under)
            wash(sk, np.vstack([T + (0, 8 * s), (T + (0, 40 * s))[::-1]]), SKYW, under * 1.2)
        outs.append(T)
    sk.on(L0)
    return outs


def temple_front(sk, x, y, w2=360, h=420, n=6, order='doric', a=1.0, wa=0.34, pediment=0.22, steps_n=3, door=False,
                 inner=0.0, col=STONE, r=None):
    """a temple front standing on y (bottom of the steps): steps, n columns, entablature, pediment.
    Returns {'stylobate': y, 'cols': [x...], 'top': y, 'door': (x, y), 'cella': poly}"""
    rise = max(10, h * 0.04)
    sy = y - steps_n * rise
    r = r or max(10, w2 / (n * 3.2))
    xs = np.linspace(x - w2 + r * 1.4, x + w2 - r * 1.4, n)
    ent_h = h * 0.16
    col_h = h - ent_h
    if inner > 0:     # the shadowed cella wall behind the columns
        cel = rect(x - w2 + r * 2, sy - col_h, x + w2 - r * 2, sy)
        sk.occ(cel)
        wash(sk, cel, UMBERW, inner)
        if door:
            dw = min(w2 * 0.22, 90)
            dh = col_h * 0.62
            op = rect(x - dw, sy - dh, x + dw, sy)
            pen(sk, poly(op[3], op[0], op[1], op[2]), 2.6, a)
            wash(sk, op, DARK, 0.6, k=1)
    for k in range(steps_n):
        yy = sy + k * rise
        xa, xb = x - w2 - k * rise, x + w2 + k * rise
        sk.occ(rect(xa, yy, xb, yy + rise))
        pen(sk, seg((xa, yy), (xb, yy)), 2.4, a)
        ln(sk, seg((xa, yy), (xa, yy + rise)), w=1.3, a=a * 0.8)
        ln(sk, seg((xb, yy), (xb, yy + rise)), w=1.3, a=a * 0.8)
    pen(sk, seg((x - w2 - steps_n * rise, y), (x + w2 + steps_n * rise, y)), 2.6, a)
    wash(sk, rect(x - w2 - steps_n * rise, sy, x + w2 + steps_n * rise, y), col, wa)
    for cx in xs:
        column(sk, cx, sy, col_h, r=r, order=order, wa=wa, flutes=3 if r < 18 else 4, w=2.0 + min(1.0, r / 30))
    top = entablature(sk, x - w2, x + w2, sy - col_h - (r * 0.74 if order == 'doric' else r * 0.5) + 2, h=ent_h,
                      wa=wa, pediment=h * pediment, w=2.2 + min(1.0, r / 30))
    return {'stylobate': sy, 'cols': list(xs), 'top': top, 'door': (x, sy), 'col_h': col_h, 'r': r}


def set_olympus(sk, variant='temple', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                seed=41):
    """S4 Olympus, Zeus's temple. Day.
    'temple'  a columned porch (Ionic) on a bank of cloud, Zeus's throne inside between the middle columns, an altar
              in front (left) and two smaller altars (right) for offering smoke, mountain peaks behind. World y 0..1080.
    'far'     the temple small on the summit of the cloud mountain, seen from far below; Zeus seated far off inside
              (anchor 'zeus'), an altar beside the temple with smoke
    anchors: throne (seat), throne_feet, zeus (far), altars [(x, y) smoke points], altar (main), left (where Demeter
             stands far left), steps (x, y) foot of the steps, ground, dyn: smoke(u, k=1 or [k per altar]), clouds(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    cx = x0 + W * 0.55
    an = {}
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -200, 700, SKYW, 0.35)
    if variant == 'far':
        ridge(sk, [(x0 - 200, 880), (x0 + W * 0.22, 700), (cx - 300, 600), (cx - 200, 470), (cx - 150, 440), (cx - 60, 392),
                   (cx + 130, 392), (cx + 200, 432), (cx + 260, 446), (cx + 330, 540), (x0 + W * 0.86, 640), (x1 + 200, 800)],
              STONE, 0.32, w=3.8, base=1200, shade=0.55)
        for (lx, ly, L_) in [(cx - 220, 520, 90), (cx + 260, 500, 110), (cx - 340, 640, 120), (cx + 380, 620, 100)]:
            pen(sk, quad((lx, ly), (lx + L_ * 0.5, ly - 12), (lx + L_, ly + 6)), 2.2, 0.8)
            hatch_lines(sk, np.array([(lx, ly + 2), (lx + L_, ly + 8), (lx + L_ * 0.9, ly + 40), (lx + 10, ly + 34)]), ang=15, sp=7, w=1.0, a=0.4, total=0.1)
        ridge(sk, [(x0 - 200, 760), (x0 + W * 0.12, 620), (x0 + W * 0.3, 700)], STONE, 0.2, w=2.4, base=1200, shade=0.3, a=0.7)
        R.L(1)
        tf = temple_front(sk, cx, 385, w2=110, h=130, n=6, order='ionic', inner=0.4, wa=0.3, steps_n=2)
        al = altar(sk, cx + 190, 420, 0.32)
        R.L(2)
        cloud(sk, x0 + W * 0.18, 300, 0.9, a=0.55)
        cloud(sk, x0 + W * 0.85, 250, 0.8, a=0.55)
        cloud_bank(sk, x0, x1, 640, h=260, seed=seed, under=0.12, rows=4, L0=layer + 3)
        an.update(zeus=(cx, tf['stylobate']), throne=(cx, tf['stylobate'] - 18), altars=[al], altar=al, left=(x0 + W * 0.12, 960),
                  steps=(cx, 385), ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'smoke': _smoke_fn([al], layer + 2, h=160, w=1.1)}
        return R.finish(an)
    # peaks behind
    ridge(sk, [(x0 - 200, 640), (x0 + W * 0.1, 420), (x0 + W * 0.2, 300), (x0 + W * 0.3, 380), (x0 + W * 0.42, 470)], STONE, 0.26, w=3.2, base=1200, shade=0.5)
    ridge(sk, [(x0 + W * 0.7, 480), (x0 + W * 0.82, 280), (x0 + W * 0.92, 340), (x1 + 200, 520)], STONE, 0.26, w=3.2, base=1200, shade=0.5)
    for (fx, fy, s) in [(0.08, 150, 0.9), (0.62, 90, 0.7), (0.95, 170, 0.8)]:
        cloud(sk, x0 + W * fx, fy, s, a=0.5)
    R.L(1)
    tf = temple_front(sk, cx, 790, w2=470, h=540, n=6, order='ionic', inner=0.42, wa=0.3, steps_n=3, r=30)
    # the throne between the middle columns, raised on a block
    R.L(2)
    th = throne(sk, cx, tf['stylobate'] - 4, s=1.05, view='front', back=0.75, wa=0.45, col=GOLDW)
    cloud_bank(sk, x0, x1, 790, h=220, seed=seed, under=0.12, rows=3, L0=layer + 3)
    R.L(6)
    alts = [altar(sk, x0 + W * 0.16, 960, 0.9)]
    for ax in (x0 + W * 0.8, x0 + W * 0.93):
        alts.append(altar(sk, ax, 975, 0.55))
    an.update(throne=th['seat'], throne_feet=th['feet'], altars=alts, altar=alts[0], left=(x0 + W * 0.06, 990),
              steps=(cx, 800), cols=tf['cols'], ground=lambda x: 990.0, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'smoke': _smoke_fn(alts, layer + 7), 'clouds': _drift_fn(x0, W, layer)}
    return R.finish(an)


def _smoke_fn(pts, L, h=360, w=1.4):
    def smoke(u, k=1.0, L=L):
        ks = k if isinstance(k, (list, tuple)) else [k] * len(pts)
        out = []
        for i, (p, kk) in enumerate(zip(pts, ks)):
            out += smoke_items(p[0], p[1], u, h=h * (1.0 if i == 0 else 0.7), k=kk, L=L, seed=i * 1.7, w=w)
        return out
    return smoke


def _drift_fn(x0, W, layer):
    """two thin cloud wisps drifting slowly across the sky"""
    def clouds(u, L=layer + 1, a=0.4):
        out = []
        for i, (y, sp) in enumerate([(210, 9), (120, 6)]):
            x = x0 + ((u * sp + i * W * 0.5) % (W + 400)) - 200
            P = smooth((x - 160, y), (x - 60, y - 6), (x + 60, y - 2), (x + 170, y + 2))
            out.append(('s', P, 1.4, a, L))
            out.append(('s', smooth((x - 90, y - 14), (x + 10, y - 20), (x + 90, y - 15)), 1.2, a * 0.7, L))
        return out
    return clouds


# =================================================================== S5 night road


def set_night_road(sk, variant='night', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=51):
    """S5 the night road over the hills by the sea, for Demeter's wandering. Night ~0.7.
    Parallax: each depth on its own layer - par = {'sky': L, 'far': L+1, 'sea': L+2, 'near': L+3, 'road': L+4};
    depth = {layer: k} (0 = sky, does not move ... 1 = road, moves with the camera); shift with parallax_items().
    variants: 'night' (stars), 'dawn' (the same, fewer stars; use dyn dawn(k) to lift the dawn behind the hills)
    World x0..x0+width (3400 recommended for the long pans), y 0..1080.
    anchors: ground (road y at x), road [(x, y)], peak (the high peak, for the cry), sea (a point on the sea),
             horizon, night, dyn: dawn(k), sea(u), wind(u) (grass at the roadside), stars_twinkle(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    hor = 600
    par = {'sky': layer, 'far': layer + 1, 'sea': layer + 2, 'near': layer + 3, 'road': layer + 4}
    R.L(0)
    st = stars(sk, x0 - 300, x1 + 300, 30, 520, n=int(W / 22) if variant == 'night' else int(W / 60), a=0.85, seed=seed)
    # a pale haze above the horizon (lifts the umber night): glows stacked on three layers
    for k, hh in enumerate((110, 220, 340)):
        sk.on(layer + k)
        top = np.array([(x, hor - hh + 18 * math.sin(x / 260.0 + k)) for x in np.linspace(x0 - 400, x1 + 400, 30)])
        sk.glow(np.vstack([top, [(x1 + 400, hor + 30), (x0 - 400, hor + 30)]]), a=0.13, dur=0.8)
    sk.on(layer)
    R.L(1)
    # far mountains: a long range with a high peak, darker than the sky
    pk = x0 + W * 0.3
    pts = [(x0 - 300, 520)]
    xs = np.linspace(x0 - 300, x1 + 300, int(W / 150) + 4)
    for i, x in enumerate(xs[1:-1]):
        y = 480 + 50 * math.sin((x - x0) / 330.0) + (rng.uniform(-40, 10) if i % 2 else rng.uniform(0, 30)) - 170 * math.exp(-((x - pk) / 240.0) ** 2)
        pts.append((x, y))
    pts.append((x1 + 300, 500))
    P_ = ridge(sk, pts, DARK, 0.42, w=3.4, base=hor + 20, shade=0.55, a=0.95)
    peak_y = min(p[1] for p in pts)
    peak_x = [p[0] for p in pts if p[1] == peak_y][0]
    R.L(2)
    sea(sk, x0 - 300, x1 + 300, hor, 760, a=0.7, wa=0.22)
    sk.glow(rect(x0 - 400, hor + 2, x1 + 400, 700), a=0.22, dur=0.8)
    R.L(3)
    near = [(x0 - 300, 720)]
    for x in np.linspace(x0 - 300, x1 + 300, int(W / 300) + 4)[1:-1]:
        near.append((x, 690 + 50 * math.sin((x - x0) / 420.0 + 1.0) + rng.uniform(-24, 24)))
    near.append((x1 + 300, 700))
    NP = ridge(sk, near, OLIVE, 0.5, w=4.0, base=1200, shade=0.5)
    def near_y(x):
        return float(np.interp(x, NP[:, 0], NP[:, 1]))
    for k in range(int(W / 380)):
        tx = rng.uniform(x0, x1)
        if rng.random() < 0.6:
            cypress(sk, tx, near_y(tx) + 26, h=rng.uniform(90, 150), wa=0.5)
        else:
            olive(sk, tx, near_y(tx) + 30, h=rng.uniform(110, 150), f=rng.choice([-1, 1]), wa=0.45)
    R.L(4)
    def road(x):
        return 850 + 22 * math.sin((x - x0) / 520.0) + 10 * math.sin((x - x0) / 170.0 + 0.4)
    xs = np.linspace(x0 - 300, x1 + 300, 90)
    Rd = np.array([(x, road(x)) for x in xs])
    ground_poly = np.vstack([Rd - (0, 26), [(x1 + 300, 1200), (x0 - 300, 1200)]])
    sk.occ(ground_poly)
    pen(sk, Rd - (0, 26), 4.8)
    ln(sk, Rd + (0, 30), w=2.2, a=0.7)
    for x in np.arange(x0 - 200, x1 + 200, 80):
        x += rng.uniform(-30, 30)
        flick(sk, seg((x, road(x) + 4), (x + rng.uniform(18, 50), road(x) + 6)), w=1.2, a=0.45)
    tufts(sk, x0 - 200, x1 + 200, lambda x: road(x) - 26, n=W / 35, h=24, a=0.7)
    for _ in range(int(W / 40)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        grass(sk, gx, rng.uniform(950, 1090), h=rng.uniform(34, 60), a=0.7, w=1.5)
    for k in range(int(W / 380)):
        rx = rng.uniform(x0, x1)
        rock(sk, rx, road(rx) + rng.uniform(90, 200), rng.uniform(40, 90), rng.uniform(22, 40), wa=0.35)
    wash(sk, ground_poly, UMBERW, 0.4)
    soft_band(sk, x0 - 300, x1 + 300, 930, 1200, DARK, 0.4, n=3, amp=14, seed=seed)
    wash(sk, np.vstack([Rd - (0, 24), (Rd + (0, 28))[::-1]]), OCHRE, 0.2, k=1)
    sk.glow(np.vstack([Rd - (0, 24), (Rd + (0, 28))[::-1]]), a=0.18, dur=0.8)
    an = {}
    an.update(par=par, depth={par['sky']: 0.0, par['far']: 0.12, par['sea']: 0.25, par['near']: 0.55, par['road']: 1.0},
              ground=road, road=[(x, road(x)) for x in np.linspace(x0, x1, 40)], peak=(peak_x, peak_y), sea=(x0 + W * 0.55, 680),
              horizon=hor, night=0.7, stars=st, bounds=(x0, x1, 0, 1080),
              glows=[])
    def dawn(k=1.0, L=layer):
        if k <= 0:
            return []
        return [('w', rect(x0 - 600, hor - 260 - 160 * k, x1 + 600, hor + 40), GLOW, 0.75 * k, L),
                ('w', rect(x0 - 600, hor - 200 * k, x1 + 600, hor + 20), OCHRE, 0.35 * k, L)]
    def twinkle(u, L=layer):
        out = []
        for i, (x, y) in enumerate(st[::5]):
            al = 0.5 + 0.5 * math.sin(u * 2.0 + i * 1.7)
            if al > 0.6:
                out.append(('s', seg((x - 5, y), (x + 5, y), 3), 1.0, 0.6 * al, L))
                out.append(('s', seg((x, y - 5), (x, y + 5), 3), 1.0, 0.6 * al, L))
        return out
    an['dyn'] = {'dawn': dawn, 'sea': lambda u, L=layer + 2: sea_ripples(x0 - 300, x1 + 300, hor, 700, u, L, a=0.3),
                 'wind': _wind_fn(x0, W, road, layer), 'stars_twinkle': twinkle}
    return R.finish(an)


# =================================================================== S6 Hecate's cave


def set_cave(sk, variant='night', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
             seed=61):
    """S6 Hecate's cave: a cave mouth in a rocky, ledged hillside under the night sky with a thin moon. Night ~0.72.
    variants: 'night' (default, wide), 'close' (the mouth larger, for busts and the two flames meeting)
    anchors: mouth (floor point at the cave mouth, where Hecate stands), inside (a point in the dark inside), path
             [(x, y)] leading out to the right, torch (suggested torch flame point), moon, ground, glows, dyn: wind(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    close = variant == 'close'
    sc = 1.5 if close else 1.0
    mx = x0 + W * (0.4 if not close else 0.42)
    my = 850 if not close else 1010
    R.L(0)
    stars(sk, x0 - 100, x1 + 100, 20, 520, n=int(W / 30), seed=seed)
    moon = (x0 + W * 0.84, 160)
    cres = crescent(moon[0], moon[1], 46)
    sk.occ(cres)
    ln(sk, np.vstack([cres, cres[:1]]), w=2.0)
    wash(sk, cres, OCHRE, 0.3)
    sk.glow(ellpoly(moon[0], moon[1], 90, 90, 20), a=0.45)
    if not close:
        ridge(sk, [(x0 + W * 0.45, 700), (x0 + W * 0.66, 560), (x0 + W * 0.82, 610), (x1 + 100, 530)], DARK, 0.3, w=2.8, base=1200, shade=0.3, a=0.8)
    R.L(1)
    # the hillside: a rock mass rising to the left, in ledges
    if close:
        hill = [(x0 - 100, -50), (x0 + W * 0.3, 40), (x0 + W * 0.62, 260), (x0 + W * 0.8, 520), (x1 + 100, 720)]
    else:
        hill = [(x0 - 100, 180), (x0 + W * 0.15, 240), (x0 + W * 0.33, 330), (x0 + W * 0.52, 450), (x0 + W * 0.7, 640), (x1 + 100, 790)]
    H_ = ridge(sk, hill, STONE, 0.38, w=5.0, base=1300, shade=0.6)
    def top_y(x):
        return float(np.interp(x, H_[:, 0], H_[:, 1]))
    mw, mh = 210 * sc, 320 * sc
    rockface(sk, lambda x, y: y > top_y(x) + 40 and y < my + 40, x0 - 60, x1 + 60, top_y(x1) * 0 + min(H_[:, 1]) + 60, my + 40,
             cell=175 * sc, a=0.7, seed=seed, avoid=lambda x, y: ((x - mx) / (mw * 1.15)) ** 2 + ((y - my + mh * 0.45) / (mh * 0.75)) ** 2 < 1)
    # a few bushes clinging to the ledges
    for k in range(7):
        bx = rng.uniform(x0, x1)
        by = top_y(bx) + rng.uniform(10, 60)
        for j in range(7):
            ang = -math.pi / 2 + rng.uniform(-1.1, 1.1)
            L = rng.uniform(18, 40)
            flick(sk, quad((bx, by), (bx + math.cos(ang) * L * 0.5, by + math.sin(ang) * L * 0.6), (bx + math.cos(ang) * L, by + math.sin(ang) * L)), w=1.3, a=0.7)
    # the cave mouth
    R.L(2)
    mouth = smooth((mx - mw, my), (mx - mw * 1.08, my - mh * 0.5), (mx - mw * 0.6, my - mh * 0.93), (mx + mw * 0.05, my - mh),
                   (mx + mw * 0.72, my - mh * 0.82), (mx + mw * 1.06, my - mh * 0.36), (mx + mw, my))
    inner = np.vstack([mouth, [(mx + mw, my + 10), (mx - mw, my + 10)]])
    sk.occ(inner)
    # the overhanging brow of rock above the opening
    brow = smooth((mx - mw * 1.35, my - mh * 0.75), (mx - mw * 0.8, my - mh * 1.18), (mx + mw * 0.2, my - mh * 1.22),
                  (mx + mw * 1.0, my - mh * 1.0), (mx + mw * 1.45, my - mh * 0.55))
    pen(sk, brow, 3.6, 0.9)
    hatch_lines(sk, np.vstack([brow, (brow + (0, 26 * sc))[::-1]]), ang=15, sp=6, w=1.1, a=0.5, total=0.2)
    for d in (-1, 1):
        flick(sk, quad((mx + d * mw * 1.0, my - mh * 0.35), (mx + d * mw * 1.25, my - mh * 0.15), (mx + d * mw * 1.3, my)), w=1.8, a=0.8)
    R.L(3)
    sk.occ(inner)
    pen(sk, mouth, 5.6)
    wash(sk, inner, DARK, 0.85, k=1)
    wash(sk, np.vstack([mouth[len(mouth) // 5: -len(mouth) // 5], [(mx + mw * 0.5, my + 10), (mx - mw * 0.5, my + 10)]]), DARK, 0.6, k=2)
    sk.inkfill(ellpoly(mx + mw * 0.1, my - mh * 0.45, mw * 0.5, mh * 0.36, 20), a=0.45, dur=1.2)
    R.L(4)
    # ground, path, shrubs
    def ground(x):
        return my + 20 + 0.07 * (x - mx) + 10 * math.sin((x - x0) / 200.0)
    G = np.array([(x, ground(x)) for x in np.linspace(x0 - 100, x1 + 100, 40)])
    gp = np.vstack([G, [(x1 + 100, 1300), (x0 - 100, 1300)]])
    sk.occ(gp)
    pen(sk, G, 3.8)
    path = smooth((mx, my + 26), (mx + 300 * sc, my + 70), (mx + 650 * sc, my + 140), (x1 + 100, 1120))
    ln(sk, path, w=2.0, a=0.7)
    ln(sk, path + (70, 30), w=1.6, a=0.55)
    tufts(sk, x0 - 50, x1 + 50, ground, n=W / 35, h=22, a=0.65)
    for _ in range(int(W / 60)):
        gx = rng.uniform(x0 - 50, x1 + 50)
        gy_ = ground(gx) + 50
        if gy_ < 1080:
            grass(sk, gx, rng.uniform(gy_, 1100), h=rng.uniform(26, 48), a=0.7, w=1.4)
    for k in range(3):
        rx = rng.uniform(x0, x1)
        if abs(rx - mx) < mw * 1.6:
            continue
        rock(sk, rx, ground(rx) + rng.uniform(60, 160), rng.uniform(50, 90), rng.uniform(26, 44), wa=0.35)
    wash(sk, gp, UMBERW, 0.42)
    an.update(mouth=(mx, my + 20), inside=(mx, my - mh * 0.3), path=[tuple(p) for p in path[::4]], torch=(mx + 70 * sc, my - 200 * sc),
              moon=moon, ground=ground, night=0.72, glows=[(mx + 70 * sc, my - 200 * sc, 300 * sc)], bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, ground, layer, h=36)}
    return R.finish(an)


# =================================================================== S7 the Sun's sky
def set_sun_sky(sk, variant='high', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                seed=71):
    """S7 the Sun's sky: high bright air, long ray lines from the sun, the edges of a cloud floor, the ground far below
    seen through a gap (coast, fields). Day.
    variants: 'high' (the chariot on the cloud floor), 'low' (looking up from the ground: the chariot high on its course,
              hills along the bottom - for the low-angle tilt up)
    anchors: sun (centre), chariot (where the chariot stands/runs on the cloud floor), cloud_floor y, ground,
             dyn: rays(u, k) (a slow shimmer), light(k) (ochre warmth, fade to 0 as the Sun leaves)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    low = variant == 'low'
    an = {}
    sun = (x0 + W * 0.78, 190 if not low else 220)
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, -200, 1100, OCHRE, 0.16, n=2, amp=30, seed=seed)
    # rays: long thin lines across the whole sky
    for i in range(34):
        ang = math.radians(100 + i * (230 / 34.0) + rng.uniform(-2, 2))
        r0 = 120
        r1 = 2600
        P = np.array([(sun[0] + math.cos(ang) * r0, sun[1] + math.sin(ang) * r0), (sun[0] + math.cos(ang) * r1, sun[1] + math.sin(ang) * r1)])
        P = seg(P[0], P[1], 40)
        ln(sk, P, w=1.1 if i % 3 else 1.6, a=0.32 if i % 3 else 0.45, wob=0.3, speed=9000)
    sk.occ(ellpoly(sun[0], sun[1], 92, 92, 40))
    pen(sk, ell(sun[0], sun[1], 92, 92), 3.4)
    ln(sk, ell(sun[0], sun[1], 74, 74), w=1.6, a=0.7)
    for i in range(16):
        ang = 2 * math.pi * i / 16
        flick(sk, seg((sun[0] + math.cos(ang) * 100, sun[1] + math.sin(ang) * 100), (sun[0] + math.cos(ang) * 124, sun[1] + math.sin(ang) * 124)), w=2.0, a=0.85)
    wash(sk, ellpoly(sun[0], sun[1], 92, 92, 40), GOLDW, 0.6)
    for k, (r_, a_) in enumerate([(560, 0.04), (470, 0.045), (390, 0.05), (320, 0.055), (250, 0.06), (180, 0.07)]):
        wash(sk, ellpoly(sun[0], sun[1], r_, r_ * 0.92, 40), OCHRE, a_, k=k + 1)
    R.L(1)
    if low:
        hills = [(x0 - 200, 900), (x0 + W * 0.2, 820), (x0 + W * 0.45, 870), (x0 + W * 0.7, 800), (x1 + 200, 880)]
        ridge(sk, hills, OLIVE, 0.34, w=4.0, base=1200, shade=0.45)
        cloud(sk, x0 + W * 0.2, 300, 1.2, a=0.6, wa=0.12)
        cloud(sk, x0 + W * 0.5, 520, 1.0, a=0.6, wa=0.12)
        an.update(chariot=(x0 + W * 0.45, 360), cloud_floor=None, ground=lambda x: 960.0)
    else:
        # the world far below, seen through a gap in the cloud floor
        gap = (x0 + W * 0.2, x0 + W * 0.62)
        far_y = 900
        pen(sk, smooth((gap[0] - 50, far_y + 10), (gap[0] + 160, far_y - 6), (gap[1] - 120, far_y + 4), (gap[1] + 40, far_y - 4)), 1.8, 0.7)
        for k in range(6):
            yy = far_y + 18 + k * 16
            flick(sk, seg((gap[0] + rng.uniform(0, 80), yy), (gap[1] - rng.uniform(0, 80), yy + rng.uniform(-3, 3))), w=1.0, a=0.35)
        for k in range(8):
            fx = rng.uniform(gap[0] + 40, gap[1] - 40)
            flick(sk, poly((fx, far_y + 20), (fx + 30, far_y + 26), (fx + 24, far_y + 40)), w=1.0, a=0.4)
        wash(sk, rect(gap[0] - 50, far_y - 6, gap[1] + 50, 1100), OLIVE, 0.22)
        R.L(2)
        cloud(sk, x0 + W * 0.12, 260, 0.8, a=0.5)
        cloud(sk, x0 + W * 0.42, 140, 0.6, a=0.5)
        cloud_bank(sk, x0 - 100, gap[0] + 60, 770, h=260, seed=seed, under=0.1, rows=2, L0=layer + 2)
        cloud_bank(sk, gap[1] - 60, x1 + 100, 760, h=260, seed=seed + 1, under=0.1, rows=2, L0=layer + 2)
        cloud_bank(sk, gap[0] - 100, gap[1] + 100, 1010, h=200, seed=seed + 2, under=0.08, rows=1, L0=layer + 4)
        an.update(chariot=(x0 + W * 0.78, 800), cloud_floor=800, ground=lambda x: 800.0)
    an.update(sun=sun, bounds=(x0, x1, 0, 1080), night=0.0)
    an['dyn'] = {'rays': lambda u, k=1.0, L=layer + 5: rays_items(sun[0], sun[1], 140, 520, u, n=30, k=k, L=L, a=0.4, w=1.3),
                 'light': lambda k=1.0, L=layer + 5: ([('w', ellpoly(sun[0], sun[1], 900, 800, 40), OCHRE, 0.25 * k, L)] if k > 0 else [])}
    return R.finish(an)


def _envelope(circ, y_base, k=0.62, n=None):
    xa = min(c[0] - c[2] for c in circ)
    xb = max(c[0] + c[2] for c in circ)
    xs = np.linspace(xa + 1, xb - 1, n or max(40, int((xb - xa) / 6)))
    T = []
    for xx in xs:
        ys = [cy - math.sqrt(max(0.0, r * r - (xx - cx) ** 2)) * k for (cx, cy, r) in circ if abs(xx - cx) < r]
        T.append((xx, min(ys) if ys else y_base))
    T = np.array(T)
    T[:, 1] = np.minimum(T[:, 1], y_base)
    return T


def rockface(sk, inside, x0, x1, y0, y1, cell=150, a=0.8, seed=0, avoid=None):
    """a natural rock face: lumpy boulder outlines (strong upper-left contour, broken lower-right), cracks, hatched shade.
    inside(x, y) -> bool limits it to the hill; avoid(x, y) -> bool keeps an area clear"""
    rng = np.random.default_rng(seed)
    y = y0
    row = 0
    while y < y1:
        x = x0 + (cell * 0.5 if row % 2 else 0) + rng.uniform(-30, 30)
        while x < x1:
            cx, cy = x + rng.uniform(-cell * 0.2, cell * 0.2), y + rng.uniform(-cell * 0.15, cell * 0.15)
            if inside(cx, cy) and not (avoid and avoid(cx, cy)):
                rx, ry = cell * rng.uniform(0.38, 0.6), cell * rng.uniform(0.25, 0.4)
                m = 10
                pts = []
                for i in range(m):
                    t = math.pi * 0.95 + 2 * math.pi * i / m
                    rr = 1 + rng.uniform(-0.18, 0.12)
                    pts.append((cx + math.cos(t) * rx * rr, cy + math.sin(t) * ry * rr))
                Q = smooth(*(pts + pts[:2]), n=5)
                n_ = len(Q)
                ln(sk, Q[: int(n_ * 0.55)], w=2.0, a=a, wob=0.8)
                if rng.random() < 0.6:
                    ln(sk, Q[int(n_ * 0.62): int(n_ * 0.85)], w=1.4, a=a * 0.7, wob=0.8)
                lo = Q[int(n_ * 0.5): int(n_ * 0.95)]
                if len(lo) > 3:
                    hatch_lines(sk, np.vstack([lo, [(cx, cy)]]), ang=rng.uniform(55, 75), sp=6, w=1.0, a=0.42, total=0.08)
                if rng.random() < 0.5:
                    flick(sk, poly((cx - rx * 0.2, cy - ry * 0.6), (cx - rx * 0.05, cy - ry * 0.1), (cx + rx * 0.1, cy + ry * 0.2)), w=1.2, a=0.55)
            x += cell * rng.uniform(0.85, 1.15)
        y += cell * 0.62
        row += 1


def crescent(cx, cy, r, phase=0.42, n=24):
    """a thin crescent moon polygon (lit side left)"""
    ic = (cx + r * phase, cy - r * 0.08)
    ir = r * 0.92
    def inside(t):
        x, y = cx + r * math.cos(t), cy + r * math.sin(t)
        return (x - ic[0]) ** 2 + (y - ic[1]) ** 2 < ir * ir
    ts = np.linspace(0, 2 * math.pi, 721)
    out = [t for t in ts if not inside(t)]
    # the outer arc is the contiguous run around pi
    t0, t1 = min(out, key=lambda t: abs(t - math.pi * 0.35)), max(out, key=lambda t: -abs(t - math.pi * 1.65))
    A = arc(cx, cy, r, r, math.degrees(t0), math.degrees(t1), n)
    pa, pb = A[0], A[-1]
    ia = math.degrees(math.atan2(pa[1] - ic[1], pa[0] - ic[0]))
    ib = math.degrees(math.atan2(pb[1] - ic[1], pb[0] - ic[0]))
    if ib < ia:
        ib += 360
    B = arc(ic[0], ic[1], ir, ir, ib, ia, n) if False else arc(ic[0], ic[1], ir, ir, ib, ia - 0.0001 if ia < ib else ia, n)
    return np.vstack([A, B])


def house_block(sk, x, y, w, h, roof='flat', a=0.9, wa=0.3, door=True, win=True, col=STONE):
    """a small Greek house seen from the front: walls, a flat roof with a parapet or a low tiled gable, door, window"""
    B = rect(x - w / 2, y - h, x + w / 2, y)
    sk.occ(B)
    ln(sk, np.vstack([B, B[:1]]), w=2.0, a=a)
    if roof == 'tile':
        rf = np.array([(x - w / 2 - 8, y - h), (x, y - h - h * 0.35), (x + w / 2 + 8, y - h)])
        sk.occ(rf)
        ln(sk, rf, w=2.0, a=a)
        wash(sk, rf, TERRA, 0.4)
    else:
        ln(sk, seg((x - w / 2 - 4, y - h - 6), (x + w / 2 + 4, y - h - 6)), w=1.6, a=a)
    if door:
        dw = w * 0.14
        ln(sk, poly((x - dw, y), (x - dw, y - h * 0.55), (x + dw, y - h * 0.55), (x + dw, y)), w=1.5, a=a)
        wash(sk, rect(x - dw, y - h * 0.55, x + dw, y), DARK, 0.45)
    if win and w > 50:
        wx = x + w * 0.28
        flick(sk, np.vstack([rect(wx - 6, y - h * 0.8, wx + 6, y - h * 0.62), rect(wx - 6, y - h * 0.8, wx + 6, y - h * 0.62)[:1]]), w=1.3, a=a)
    wash(sk, B, col, wa)


def town(sk, x0, x1, base, n=14, s=1.0, seed=0, a=0.85, rows=3, step=None):
    """a town of small houses: back rows first, each row on the next layer up so the front houses hide the back ones;
    houses in a row do not overlap. base = the front row's ground y; step = y rise per row back"""
    rng = np.random.default_rng(seed)
    L0 = sk.layer
    step = step if step is not None else 40 * s
    for r in range(rows):
        sk.on(L0 + r)
        yb = base - (rows - 1 - r) * step
        x = x0 + rng.uniform(0, 60 * s) + (r % 2) * 40 * s
        while x < x1:
            w = rng.uniform(62, 108) * s
            h = rng.uniform(42, 70) * s
            if rng.random() < 0.82:
                house_block(sk, x + w / 2, yb + rng.uniform(-5, 5), w, h, roof='tile' if rng.random() < 0.55 else 'flat', a=a, wa=0.32,
                            win=rng.random() < 0.6)
            elif rng.random() < 0.7:
                cypress(sk, x + w / 2, yb, h=h * 1.9, wa=0.45)
            x += w + rng.uniform(4, 40) * s
    sk.on(L0)


def set_well(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, seed=81):
    """S8 the Maiden Well at Eleusis: a round stone well-head with a rope frame, a great olive giving shade, a path
    coming down from the town, the bay and hills beyond. Day. World x0..x0+width, y 0..1080.
    anchors: well (rim centre), well_side (where a girl stands to draw water), seat (top of the stone where the old woman
             sits in the olive's shade), seat_feet, path [(x, y)] from the far town down to the well, path_in (where the girls
             enter, right), town, ground, dyn: leaves(u) (a slow shimmer in the olive), wind(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    hor = 520
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, hor, SKYW, 0.4)
    cloud(sk, x0 + W * 0.55, 140, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.85, 220, 0.7, a=0.5)
    # the bay runs the whole width behind the hills: the land in front (occluding) gives it its coastline, so it never
    # ends in a hard edge in the open
    sea(sk, x0 - 200, x1 + 200, hor, 668, a=0.55, wa=0.26)
    ridge(sk, [(x0 - 200, 506), (x0 + W * 0.2, 494), (x0 + W * 0.5, 540), (x0 + W * 0.7, 470), (x0 + W * 0.9, 500),
               (x1 + 200, 480)], STONE, 0.24, w=2.4, base=hor + 6, shade=0.2, a=0.7)
    R.L(1)
    # the town on its hill (right, far)
    hill = [(x0 + W * 0.28, 700), (x0 + W * 0.42, 632), (x0 + W * 0.55, 560), (x0 + W * 0.68, 470), (x0 + W * 0.8, 462),
            (x0 + W * 0.92, 520), (x1 + 200, 600)]       # rising from behind the meadow's edge, not from the open grass
    ridge(sk, hill, OLIVE, 0.28, w=3.0, base=720, shade=0.35)
    town(sk, x0 + W * 0.6, x0 + W * 0.95, 560, n=12, s=0.6, seed=seed)
    ridge(sk, [(x0 - 200, 520), (x0 + W * 0.1, 470), (x0 + W * 0.3, 540), (x0 + W * 0.45, 600)], OLIVE, 0.3, w=3.2, base=700, shade=0.4)
    R.L(2)
    def ground(x):
        return 905 + 14 * math.sin((x - x0) / 380.0)
    G = smooth(*[(x, 640 + 20 * math.sin((x - x0) / 300.0)) for x in np.linspace(x0 - 200, x1 + 200, 10)])
    gp = np.vstack([G, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(gp)
    pen(sk, G, 3.4)
    # the path down from the town to the well
    path = smooth((x0 + W * 0.74, 600), (x0 + W * 0.7, 680), (x0 + W * 0.8, 780), (x0 + W * 0.66, 880), (x0 + W * 0.56, 940), (x0 + W * 0.48, 1100))
    pl = path - (40, 0)
    pr = path + np.stack([np.linspace(6, 70, len(path)), np.zeros(len(path))], 1)
    ln(sk, pl, w=2.0, a=0.7)
    ln(sk, pr, w=2.0, a=0.7)
    for k in range(14):
        i = int(rng.integers(5, len(path) - 2))
        flick(sk, seg(path[i] + (rng.uniform(-10, 20), 0), path[i] + (rng.uniform(20, 40), 2)), w=1.1, a=0.4)
    wash(sk, gp, SAGE, 0.24)
    soft_band(sk, x0 - 200, x1 + 200, 800, 1300, OCHRE, 0.2, n=3, amp=16, seed=seed)
    wash(sk, np.vstack([pl, pr[::-1]]), OCHRE, 0.25, k=4)
    for _ in range(int(W / 40)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        gy = rng.uniform(680, 1090)
        grass(sk, gx, gy, h=10 + (gy - 640) * 0.08, a=0.6, w=1.0 + (gy - 640) / 400)
    # the olive (left) and its shade
    R.L(3)
    ox, oy = x0 + W * 0.2, 900
    wash(sk, ellpoly(ox + 40, oy + 20, 330, 60, 24), UMBERW, 0.3)
    olive(sk, ox, oy, h=640, f=1, wa=0.45)
    seat_x = ox + 150
    st = rect(seat_x - 70, oy - 64, seat_x + 70, oy + 6)
    sk.occ(st)
    pen(sk, poly((seat_x - 70, oy + 6), (seat_x - 72, oy - 60), (seat_x - 40, oy - 68), (seat_x + 60, oy - 66), (seat_x + 72, oy - 56), (seat_x + 70, oy + 6)), 2.6)
    hatch_lines(sk, rect(seat_x + 30, oy - 60, seat_x + 70, oy + 4), ang=75, sp=6, w=1.0, a=0.45, total=0.1)
    wash(sk, st, STONE, 0.4)
    # the well-head with its rope frame
    R.L(4)
    wx, wy = x0 + W * 0.5, 930
    wr, wh = 150, 140
    top_y = wy - wh
    body = np.vstack([arc(wx, top_y, wr, wr * 0.26, 180, 360, 30)[::-1][::-1], arc(wx, wy, wr, wr * 0.26, 0, 180, 30)])
    shape = np.vstack([seg((wx - wr, top_y), (wx - wr, wy)), arc(wx, wy, wr, wr * 0.26, 180, 0, 30)[::-1] if False else arc(wx, wy, wr, wr * 0.26, 180, 0, 30), seg((wx + wr, wy), (wx + wr, top_y)), arc(wx, top_y, wr, wr * 0.26, 0, -180, 30)])
    sk.occ(shape)
    pen(sk, seg((wx - wr, top_y), (wx - wr, wy)), 3.0)
    pen(sk, seg((wx + wr, top_y), (wx + wr, wy)), 3.0)
    pen(sk, arc(wx, wy, wr, wr * 0.26, 180, 0, 30)[::-1], 3.0)
    pen(sk, ell(wx, top_y, wr, wr * 0.26), 3.0)
    ln(sk, ell(wx, top_y + 4, wr * 0.8, wr * 0.19, over=0), w=1.8)
    for k, yy in enumerate(np.linspace(top_y + 40, wy - 10, 3)):
        P = arc(wx, yy, wr, wr * 0.26, 180, 0, 30)[::-1]
        ln(sk, P, w=1.3, a=0.6)
        for j in range(6):
            t = (j + 0.5 * (k % 2)) / 6
            ang = math.pi * (1 - t)
            bx = wx + math.cos(ang) * wr
            by = yy + math.sin(ang) * wr * 0.26
            flick(sk, seg((bx, by), (bx, by - 44)), w=1.2, a=0.5)
    hatch_lines(sk, np.array([(wx + wr * 0.5, top_y + 20), (wx + wr, top_y), (wx + wr, wy), (wx + wr * 0.5, wy + 30)]), ang=80, sp=6, w=1.0, a=0.45, total=0.15)
    inner = ellpoly(wx, top_y + 4, wr * 0.8, wr * 0.19, 30)
    wash(sk, shape, STONE, 0.42)
    wash(sk, inner, DARK, 0.7, k=1)
    # rope frame: two posts, a cross-beam, a wheel, the rope and a jar. Posts, beam and wheel are solid (occluding):
    # the hills and the town's slope pass behind them, never through them
    beam = rect(wx - wr + 2, top_y - 236, wx + wr - 2, top_y - 218)
    for d in (-1, 1):
        px = wx + d * (wr - 20)
        post = seg((px, top_y + 12), (px + d * 6, top_y - 230))
        sk.occ(strip(post, 9))
        pen(sk, post, 3.0)
        wash(sk, strip(post, 9), UMBERW, 0.35)
    sk.occ(beam)
    sk.occ(ellpoly(wx, top_y - 206, 22, 22, 20))
    pen(sk, seg((wx - wr + 4, top_y - 226), (wx + wr - 4, top_y - 226)), 3.0)
    ln(sk, seg((wx - wr + 4, top_y - 236), (wx + wr - 4, top_y - 236)), w=1.6, a=0.8)
    ln(sk, seg((wx - wr + 4, top_y - 218), (wx + wr - 4, top_y - 218)), w=1.6, a=0.8)
    ln(sk, ell(wx, top_y - 206, 22, 22, over=0), w=2.0)
    ln(sk, seg((wx + 20, top_y - 206), (wx + 20, top_y - 40)), w=1.4)
    ln(sk, seg((wx - 20, top_y - 206), (wx - 34, top_y + 10)), w=1.4, a=0.8)
    wash(sk, beam, UMBERW, 0.4)
    # a water jar set down beside it
    jx = wx + wr + 60
    jar = np.vstack([smooth((jx - 14, wy + 10), (jx - 38, wy - 30), (jx - 30, wy - 70), (jx - 12, wy - 86)),
                     smooth((jx + 12, wy - 86), (jx + 30, wy - 70), (jx + 38, wy - 30), (jx + 14, wy + 10))])
    sk.occ(jar)
    ln(sk, np.vstack([jar, jar[:1]]), w=2.2)
    ln(sk, arc(jx + 40, wy - 60, 14, 18, 270, 450, 10), w=1.6)
    wash(sk, jar, TERRA, 0.5)
    pathpts = [tuple(p) for p in path[::max(1, len(path) // 10)]]
    an.update(well=(wx, top_y), well_side=(wx + wr + 130, ground(wx + wr + 130)), seat=(seat_x, oy - 66), seat_feet=(seat_x + 80, oy + 10),
              path=pathpts, path_in=(x1 + 80, ground(x1)), town=(x0 + W * 0.78, 520), jar=(jx, wy), ground=ground,
              bounds=(x0, x1, 0, 1080))
    def leaves(u, L=layer + 5, a=0.5):
        out = []
        r_ = np.random.default_rng(9)
        for i in range(24):
            px = ox + r_.uniform(-260, 280)
            py = oy - r_.uniform(300, 620)
            ang = -0.6 + 0.35 * math.sin(u * 1.6 + i)
            out.append(('s', np.array([(px, py), (px + 12 * math.cos(ang), py + 12 * math.sin(ang))]), 1.2, a, L))
        return out
    an['dyn'] = {'leaves': leaves, 'wind': _wind_fn(x0, W, ground, layer)}
    return R.finish(an)


def klismos(sk, x, y, s=1.0, f=1, a=1.0, col=UMBERW, wa=0.5):
    """a klismos chair in profile standing on y, the sitter facing +x*f: sabre legs, a curved back with a broad
    top rail; returns {'seat', 'feet'}"""
    sh = 108 * s
    sx0, sx1 = x - f * 52 * s, x + f * 56 * s
    seat = np.array([(sx0, y - sh - 10 * s), (sx1, y - sh - 12 * s), (sx1, y - sh + 4 * s), (sx0, y - sh + 4 * s)])
    sk.occ(seat)
    pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
    fl = smooth((sx1 - f * 6 * s, y - sh + 4 * s), (sx1 + f * 6 * s, y - sh * 0.5), (sx1 + f * 30 * s, y))
    bl = smooth((sx0 + f * 6 * s, y - sh + 4 * s), (sx0 - f * 6 * s, y - sh * 0.5), (sx0 - f * 30 * s, y))
    for L in (fl, bl):
        sk.occ(strip(L, 9 * s))
        pen(sk, L + (f * 4 * s, 0), 2.4, a)
        pen(sk, L - (f * 4 * s, 0), 2.4, a)
        wash(sk, strip(L, 9 * s), col, wa)
    back = smooth((sx0 + f * 2 * s, y - sh - 10 * s), (sx0 - f * 8 * s, y - sh - 60 * s), (sx0 - f * 26 * s, y - sh - 104 * s))
    sk.occ(strip(back, 9 * s))
    pen(sk, back + (f * 4 * s, 0), 2.4, a)
    pen(sk, back - (f * 4 * s, 0), 2.4, a)
    rail = smooth((sx0 - f * 4 * s, y - sh - 86 * s), (sx0 - f * 24 * s, y - sh - 110 * s), (sx0 - f * 44 * s, y - sh - 112 * s))
    sk.occ(strip(rail, 18 * s))
    ln(sk, np.vstack([strip(rail, 18 * s), strip(rail, 18 * s)[:1]]), w=2.2, a=a)
    wash(sk, strip(back, 9 * s), col, wa)
    wash(sk, strip(rail, 18 * s), col, wa)
    wash(sk, seat, col, wa)
    wash(sk, np.array([(sx0 + f * 4 * s, y - sh - 16 * s), (sx1 - f * 4 * s, y - sh - 18 * s), (sx1 - f * 4 * s, y - sh - 8 * s), (sx0 + f * 4 * s, y - sh - 6 * s)]), WINE, 0.45)
    return {'seat': (x, y - sh - 12 * s), 'feet': (x + f * 70 * s, y)}


def stool(sk, x, y, s=1.0, fleece=True, a=1.0):
    """a low jointed stool with a fleece thrown over it; returns the seat point"""
    h = 62 * s
    top = rect(x - 52 * s, y - h, x + 52 * s, y - h + 10 * s)
    sk.occ(top)
    pen(sk, poly(top[0], top[1], top[2], top[3], top[0]), 2.4, a)
    for d in (-1, 1):
        pen(sk, seg((x + d * 44 * s, y - h + 10 * s), (x - d * 40 * s, y)), 2.4, a)
    if fleece:
        fl = []
        n = 9
        for i in range(n + 1):
            t = i / n
            xx = x - 62 * s + 124 * s * t
            fl.append((xx, y - h - 6 * s - 6 * s * math.sin(math.pi * t)))
        lo = [(x + 66 * s, y - h + 30 * s), (x - 66 * s, y - h + 30 * s)]
        fp = np.vstack([fl, lo])
        sk.occ(fp)
        top_ = smooth(*fl)
        ln(sk, top_, w=2.0, a=a)
        bot = np.array([(x - 66 * s + 132 * s * i / 12, y - h + 24 * s + (5 * s if i % 2 else -2 * s)) for i in range(13)])
        ln(sk, bot, w=1.8, a=a)
        ln(sk, seg(fl[0], (x - 66 * s, y - h + 24 * s)), w=1.8, a=a)
        ln(sk, seg(fl[-1], (x + 66 * s, y - h + 24 * s)), w=1.8, a=a)
        for k in range(10):
            cx = x + sk.rng.uniform(-50, 50) * s
            cy = y - h + sk.rng.uniform(-2, 18) * s
            flick(sk, arc(cx, cy, 5 * s, 4 * s, 180, 400, 8), w=1.1, a=0.6)
        wash(sk, fp, CREAMW, 0.6)
    wash(sk, top, UMBERW, 0.4)
    return (x, y - h - 8 * s)


def loom(sk, x, y, s=1.0, a=0.9):
    """an upright warp-weighted loom against the wall, standing on y"""
    h = 380 * s
    w2 = 120 * s
    for d in (-1, 1):
        pen(sk, seg((x + d * w2, y), (x + d * w2 * 0.92, y - h)), 2.8, a)
    pen(sk, seg((x - w2 * 1.1, y - h + 20 * s), (x + w2 * 1.1, y - h + 20 * s)), 3.2, a)
    ln(sk, seg((x - w2, y - h * 0.4), (x + w2, y - h * 0.4)), w=2.0, a=a)
    for k in range(13):
        xx = x - w2 * 0.85 + k * w2 * 1.7 / 12
        flick(sk, seg((xx, y - h + 26 * s), (xx, y - h * 0.2)), w=0.9, a=0.55)
        sk.inkfill(ellpoly(xx, y - h * 0.2 + 8 * s, 5 * s, 7 * s, 8), a=0.7, dur=0.2)
    cloth = rect(x - w2 * 0.85, y - h + 26 * s, x + w2 * 0.85, y - h * 0.62)
    wash(sk, cloth, WINE, 0.4)
    for k in range(4):
        yy = y - h + 40 * s + k * 18 * s
        flick(sk, seg((x - w2 * 0.85, yy), (x + w2 * 0.85, yy)), w=1.0, a=0.45)


def amphora(sk, x, y, s=1.0, a=1.0, col=TERRA):
    """an amphora on a ring stand standing on y"""
    h = 150 * s
    L = smooth((x - 10 * s, y), (x - 40 * s, y - h * 0.35), (x - 36 * s, y - h * 0.72), (x - 12 * s, y - h * 0.86), (x - 12 * s, y - h))
    Rr = L * np.array([-1, 1]) + (2 * x, 0)
    body = np.vstack([L, Rr[::-1]])
    sk.occ(body)
    pen(sk, L, 2.4, a)
    pen(sk, Rr, 2.4, a)
    ln(sk, seg((x - 16 * s, y - h), (x + 16 * s, y - h)), w=2.0, a=a)
    for d in (-1, 1):
        ln(sk, quad((x + d * 12 * s, y - h * 0.9), (x + d * 34 * s, y - h * 0.92), (x + d * 30 * s, y - h * 0.72)), w=1.8, a=a)
    flick(sk, seg((x - 34 * s, y - h * 0.45), (x + 34 * s, y - h * 0.45)), w=1.2, a=0.6)
    wash(sk, body, col, 0.5)


def set_house(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
              seed=91, lamps=True):
    """S9 the house of Celeus: the hearth room seen from the front. Back wall with a painted dado, ceiling beams, a
    doorway at the right, a loom, a lamp niche, an amphora; a wooden pillar left of centre; the round hearth in the floor;
    a klismos chair by the pillar and a low stool with a fleece.
    variants: 'day' (light from the door), 'night' (night 0.7, the hearth and the lamp lit; set lamps=False to light them
              yourself), 'table' (a wooden table top seen from above, for the kykeon close: anchor 'bowl')
    anchors: hearth (centre), fire (flame base), pillar (foot), chair (klismos seat), chair_feet, stool (seat with fleece),
             stool_feet, door (threshold centre), doorway (opening centre), cradle (floor spot), lamp, floor y, ground,
             dyn: fire(u, k=1) (k 0.15 = embers), smoke(u), rays(u, k, cx, cy) (light filling the room)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant == 'night'
    if variant == 'table':
        R.L(0)
        top = rect(x0 - 100, -100, x1 + 100, 1200)
        for k in range(9):
            y = -100 + k * 150
            pen(sk, smooth(*[(x, y + rng.uniform(-3, 3)) for x in np.linspace(x0 - 100, x1 + 100, 6)]), 2.4, 0.8)
            for j in range(6):
                gx = rng.uniform(x0, x1)
                flick(sk, smooth((gx, y + 40 + rng.uniform(0, 60)), (gx + 120, y + 46 + rng.uniform(0, 60)), (gx + 260, y + 40 + rng.uniform(0, 60))), w=1.0, a=0.35)
        wash(sk, top, UMBERW, 0.36)
        wash(sk, top, OCHRE, 0.2)
        an.update(bowl=(x0 + W * 0.5, 540), ground=lambda x: 1080.0, bounds=(x0, x1, 0, 1080), night=0.0)
        return R.finish(an)
    floor = 770
    R.L(0)
    # back wall, dado, beams
    wall = rect(x0 - 100, 0, x1 + 100, floor)
    pen(sk, seg((x0 - 100, floor), (x1 + 100, floor)), 4.0)
    pen(sk, seg((x0 - 100, 118), (x1 + 100, 118)), 3.2)
    for bx in np.arange(x0 + 60, x1, 230):
        sk.occ(ellpoly(bx, 96, 26, 24, 16))
        ln(sk, ell(bx, 96, 26, 24), w=2.2)
        flick(sk, arc(bx, 96, 12, 11, 0, 300, 10), w=1.1, a=0.6)
    ln(sk, seg((x0 - 100, 640), (x1 + 100, 640)), w=2.0, a=0.85)
    ln(sk, seg((x0 - 100, 652), (x1 + 100, 652)), w=1.2, a=0.6)
    wash(sk, wall, LINEN, 0.35)
    wash(sk, rect(x0 - 100, 652, x1 + 100, floor), TERRA, 0.32)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 118), UMBERW, 0.5)
    # the doorway (right)
    dx = x0 + W * 0.84
    op = doorway(sk, dx, floor, w2=95, h=430, dark=0.75 if night else 0.0)
    if not night:
        wash(sk, op, OCHRE, 0.18, k=1)
        ln(sk, seg((dx - 95, floor - 150), (dx + 95, floor - 160)), w=1.4, a=0.5)
        ln(sk, seg((dx + 30, floor - 160), (dx + 40, floor - 430)), w=1.6, a=0.45)
    # the loom (left) and the lamp niche, amphora
    loom(sk, x0 + W * 0.1, floor, 1.0)
    nx_, ny_ = x0 + W * 0.62, 400
    niche = np.vstack([arc(nx_, ny_ - 40, 46, 40, 180, 360, 14), [(nx_ + 46, ny_ + 50), (nx_ - 46, ny_ + 50)]])
    sk.occ(niche)
    ln(sk, np.vstack([niche, niche[:1]]), w=2.2)
    wash(sk, niche, UMBERW, 0.45, k=1)
    lamp = (nx_, ny_ + 32)
    ln(sk, np.vstack([arc(nx_, ny_ + 42, 22, 8, 0, 180, 10), [(nx_ - 22, ny_ + 42)]]), w=1.8)
    amphora(sk, x0 + W * 0.7, floor - 2, 1.0)
    amphora(sk, x0 + W * 0.74, floor - 2, 0.8, col=UMBERW)
    # floor
    R.L(1)
    fl = rect(x0 - 100, floor, x1 + 100, 1200)
    for yy in (820, 890, 980):
        flick(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.0, a=0.25)
    wash(sk, fl, UMBERW, 0.38)
    if not night:
        wash(sk, np.array([(dx - 95, floor), (dx + 95, floor), (dx + 260, 1100), (dx - 200, 1100)]), OCHRE, 0.2)
    # the hearth: a ring of stones in the floor, ash and logs
    hx, hy = x0 + W * 0.52, 900
    sk.occ(ellpoly(hx, hy, 170, 46, 30))
    pen(sk, ell(hx, hy, 170, 46), 3.2)
    ln(sk, ell(hx, hy - 4, 126, 30), w=1.8)
    for k in range(16):
        t = 2 * math.pi * k / 16
        px, py = hx + math.cos(t) * 148, hy + math.sin(t) * 38
        flick(sk, arc(px, py, 14, 8, 180, 360, 8), w=1.2, a=0.7)
    for d in (-1, 1):
        pen(sk, seg((hx - 80 * d, hy + 8), (hx + 60 * d, hy - 14)), 3.4)
    wash(sk, ellpoly(hx, hy, 170, 46, 30), STONE, 0.4)
    wash(sk, ellpoly(hx, hy - 4, 126, 30, 24), DARK if night else UMBERW, 0.5, k=1)
    R.L(2)
    # the wooden pillar, left of centre, with a capital block and a beam
    px = x0 + W * 0.3
    pl = rect(px - 30, 118, px + 30, floor + 30)
    sk.occ(pl)
    pen(sk, seg((px - 30, 150), (px - 26, floor + 30)), 3.4)
    pen(sk, seg((px + 30, 150), (px + 26, floor + 30)), 3.4)
    cap = rect(px - 52, 118, px + 52, 152)
    sk.occ(cap)
    pen(sk, poly(cap[0], cap[1], cap[2], cap[3], cap[0]), 2.6)
    for k in range(4):
        flick(sk, seg((px - 18 + k * 12, 170), (px - 16 + k * 12, floor + 20)), w=1.0, a=0.35)
    hatch_lines(sk, rect(px + 8, 152, px + 28, floor + 28), ang=88, sp=5, w=1.0, a=0.4, total=0.15)
    ln(sk, seg((px - 40, floor + 30), (px + 40, floor + 30)), w=2.4)
    wash(sk, pl, UMBERW, 0.55)
    wash(sk, cap, UMBERW, 0.55)
    R.L(3)
    ch = klismos(sk, px + 110, 940, 1.15, f=1)
    stl = stool(sk, x0 + W * 0.7, 980, 1.15)
    an.update(hearth=(hx, hy), fire=(hx, hy - 10), pillar=(px, floor + 30), chair=ch['seat'], chair_feet=ch['feet'],
              stool=stl, stool_feet=(x0 + W * 0.7 + 70, 990), door=(dx, floor + 20), doorway=(dx, floor - 215), cradle=(x0 + W * 0.4, 1000),
              lamp=lamp, floor=floor, ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080), night=0.7 if night else 0.0)
    if night:
        an['glows'] = [(hx, hy - 120, 520), (lamp[0], lamp[1] - 20, 160)]
        if lamps:
            _glow(sk, hx, hy - 130, 560, 0.8)
            _glow(sk, lamp[0], lamp[1] - 30, 160, 0.6)
    else:
        an['glows'] = [(dx, floor - 200, 400)]
    an['dyn'] = {'fire': lambda u, k=1.0, L=layer + 4: fire_items(hx, hy - 8, u, s=1.8, k=k, L=L, tongues=4, glow=night, seed=3),
                 'lamp': lambda u, k=1.0, L=layer + 4: fire_items(lamp[0], lamp[1], u, s=0.45, k=k, L=L, tongues=1, glow=False, seed=5),
                 'smoke': lambda u, k=1.0, L=layer + 4: smoke_items(hx, hy - 120, u, h=420, k=k, L=L, a=0.3, seed=2),
                 'rays': lambda u, k=1.0, cx=hx, cy=500, L=layer + 4: rays_items(cx, cy, 120, 900, u, n=28, k=k, L=L, a=0.45, w=1.3)}
    return R.finish(an)


def roof_edge(sk, x0, x1, y, depth=70, a=1.0):
    """the tiled roof edge of a near house seen from above-front (antefixes along the eave)"""
    body = np.array([(x0, y + depth), (x0 + 40, y), (x1 - 40, y), (x1, y + depth)])
    sk.occ(np.vstack([body, [(x1, y + 400), (x0, y + 400)]]))
    pen(sk, poly(*body), 3.0, a)
    for yy in np.linspace(y + depth * 0.3, y + depth * 0.75, 3):
        fx = 40 * (1 - (yy - y) / depth)
        flick(sk, seg((x0 + fx + 6, yy), (x1 - fx - 6, yy)), w=1.0, a=0.45)
    for xx in np.arange(x0 + 50, x1 - 40, 46):
        flick(sk, seg((xx, y + 2), (xx - (xx - (x0 + x1) / 2) * 0.05, y + depth - 4)), w=1.3, a=0.6)
        sk.occ(np.array([(xx - 10, y + depth + 2), (xx, y + depth - 16), (xx + 10, y + depth + 2)]))
        flick(sk, poly((xx - 10, y + depth + 2), (xx, y + depth - 16), (xx + 10, y + depth + 2)), w=1.4, a=0.85)
    wash(sk, body, TERRA, 0.45)
    wash(sk, rect(x0, y + depth, x1, y + 400), STONE, 0.35)


def set_temple(sk, variant='built', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=101):
    """S10 the temple at Eleusis. Day unless noted.
    'bare'      the empty hill above the town; the roof of the house of Celeus in the foreground (rise from the roof to the hill)
    'plan'      the same with the temple's ground plan ruled onto the hilltop in thin lines
    'built'     the Doric temple standing on the hill (columns ink one by one: draw it with t0 for the time-lapse build)
    'interior'  the tall dim cella, a shaft of light from the door, Demeter's seat apart in the shadow (night ~0.45)
    'hillside'  a wooded slope running down from the temple (upper left) to the open ground (lower right) for the run and the embrace
    'front'     the temple front close: steps, columns, the great door; open ground before it for the queue of gods and the lords
    anchors: hill (hilltop centre), temple (stylobate centre), door, seat (interior), slope [(x, y)] (hillside run path),
             meet (hillside, where they embrace), roof (bare/plan/built), town, ground, night, glows,
             plan [(x, y) corner points] (plan), cols [x] (built/front), dyn: wind(u), dust(u) (interior: motes in the light)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'interior':
        return _temple_interior(sk, R, x0, W, an)
    if variant == 'hillside':
        return _temple_hillside(sk, R, x0, W, an)
    if variant == 'front':
        return _temple_front_close(sk, R, x0, W, an)
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 640, SKYW, 0.4)
    cloud(sk, x0 + W * 0.2, 150, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.8, 110, 0.7, a=0.5)
    sea(sk, x0 - 200, x0 + W * 0.4, 600, 700, a=0.55, wa=0.25)
    R.L(1)
    hx = x0 + W * 0.58
    htop = 380
    hill = [(x0 - 200, 720), (x0 + W * 0.25, 640), (hx - 330, 470), (hx - 220, htop + 6), (hx + 200, htop), (hx + 300, 420), (x0 + W * 0.9, 560), (x1 + 200, 640)]
    H_ = ridge(sk, hill, OLIVE, 0.3, w=4.0, base=1300, shade=0.5)
    # rocky scarp on the hill face
    for k in range(7):
        rx = hx + rng.uniform(-300, 300)
        ry_ = float(np.interp(rx, H_[:, 0], H_[:, 1])) + rng.uniform(30, 140)
        pen(sk, quad((rx - 60, ry_), (rx, ry_ - 14), (rx + 70, ry_ + 6)), 2.0, 0.75)
        hatch_lines(sk, np.array([(rx - 50, ry_ + 2), (rx + 64, ry_ + 8), (rx + 50, ry_ + 34), (rx - 40, ry_ + 28)]), ang=15, sp=7, w=1.0, a=0.4, total=0.1)
    R.L(2)
    town(sk, x0 + W * 0.02, x1 - W * 0.02, 790, s=0.9, seed=seed, rows=3, step=48)
    R.L(5)
    if variant == 'plan':
        P0 = [(hx - 190, htop - 2), (hx + 170, htop - 6), (hx + 220, htop + 30), (hx - 150, htop + 36)]
        ln(sk, np.array(P0 + [P0[0]]), w=1.6, a=0.85, wob=0.2, speed=900)
        inner = [((P0[0][0] * 3 + P0[2][0]) / 4, (P0[0][1] * 3 + P0[2][1]) / 4), ((P0[1][0] * 3 + P0[3][0]) / 4, (P0[1][1] * 3 + P0[3][1]) / 4),
                 ((P0[2][0] * 3 + P0[0][0]) / 4, (P0[2][1] * 3 + P0[0][1]) / 4), ((P0[3][0] * 3 + P0[1][0]) / 4, (P0[3][1] * 3 + P0[1][1]) / 4)]
        ln(sk, np.array(inner + [inner[0]]), w=1.2, a=0.7, wob=0.2, speed=900)
        for t in np.linspace(0, 1, 7):
            for (A_, B_) in ((P0[3], P0[2]), (P0[0], P0[1])):
                px_, py_ = A_[0] + (B_[0] - A_[0]) * t, A_[1] + (B_[1] - A_[1]) * t
                sk.inkfill(ellpoly(px_, py_, 4, 2.5, 8), a=0.85, dur=0.2)
        ln(sk, seg((P0[3][0] - 40, P0[3][1] + 30), (P0[2][0] + 40, P0[2][1] + 24)), w=1.0, a=0.5, wob=0.1)
        an['plan'] = P0
    if variant == 'built':
        tf = temple_front(sk, hx + 10, htop + 14, w2=190, h=230, n=6, order='doric', inner=0.35, wa=0.32, steps_n=3, door=True)
        an.update(temple=(hx + 10, tf['stylobate']), door=tf['door'], cols=tf['cols'])
    R.L(6)
    roof_edge(sk, x0 + W * 0.1, x0 + W * 0.9, 900, depth=110)
    an.update(hill=(hx, htop), roof=(x0 + W * 0.5, 900), town=(x0 + W * 0.5, 740), ground=lambda x: 930.0,
              bounds=(x0, x1, 0, 1080))
    an.setdefault('temple', (hx + 10, htop + 14 - 3 * 9))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 930.0, layer, n=6, h=20)}
    return R.finish(an)


def _temple_interior(sk, R, x0, W, an):
    """the tall cella: side walls receding, two rows of columns, a high door at the left throwing a shaft of light"""
    rng = sk.rng
    x1 = x0 + W
    floor = 860
    vp = (x0 + W * 0.56, 470)
    R.L(0)
    back = rect(x0 + W * 0.36, 120, x0 + W * 0.76, floor - 160)
    ln(sk, np.vstack([back, back[:1]]), w=2.4)
    wash(sk, rect(x0 - 100, -100, x1 + 100, 1200), UMBERW, 0.4)
    wash(sk, back, DARK, 0.35, k=1)
    # receding wall/floor/ceiling lines
    for (px, py) in [(x0 - 100, -100), (x1 + 100, -100), (x0 - 100, 1180), (x1 + 100, 1180)]:
        ex = back[0][0] if px < vp[0] else back[1][0]
        ey = back[0][1] if py < vp[1] else back[2][1]
        pen(sk, seg((px, py), (ex, ey)), 2.8)
    for yy in np.linspace(200, floor - 200, 7):
        flick(sk, seg((x0 - 100, yy - (yy - vp[1]) * 0.2 - 160), back[0] + (0, yy - 120)), w=1.0, a=0.3)
    R.L(1)
    # two rows of columns receding toward the back wall
    for side in (-1, 1):
        for k in range(5):
            f = k / 5.0
            sc = 1.0 - f * 0.7
            cx = vp[0] + side * (W * 0.42 * (1 - f) + W * 0.12 * f)
            yb = floor + 180 * (1 - f) - 160 * f
            h_ = 900 * sc
            column(sk, cx, yb, h_, r=44 * sc, order='doric', wa=0.42, flutes=4, w=2.0 + sc)
    # the shaft of light from the door at the left
    door = (x0 + W * 0.08, floor + 60)
    shaft = np.array([(x0 - 100, 120), (x0 + W * 0.05, 60), (x0 + W * 0.62, floor + 140), (x0 + W * 0.3, floor + 220)])
    sk.glow(shaft, a=0.55)
    sk.on(R.L0 + 2)
    sk.glow(shaft * (1, 1) + (40, 20), a=0.25)
    sk.on(R.L0 + 1)
    # Demeter's seat in the shadow, right
    R.L(2)
    sx_, sy_ = x0 + W * 0.74, floor + 90
    bench = rect(sx_ - 110, sy_ - 80, sx_ + 110, sy_)
    sk.occ(bench)
    pen(sk, poly(bench[0], bench[1], bench[2], bench[3], bench[0]), 2.8)
    ln(sk, seg((sx_ - 120, sy_ - 80), (sx_ + 120, sy_ - 80)), w=2.2)
    wash(sk, bench, STONE, 0.4)
    wash(sk, bench, DARK, 0.3, k=1)
    an.update(seat=(sx_, sy_ - 82), seat_feet=(sx_, sy_), door=door, ground=lambda x: float(floor + 120), night=0.45,
              glows=[(x0 + W * 0.3, floor - 100, 500)], bounds=(x0, x1, 0, 1080))
    def dust(u, k=1.0, L=R.L0 + 5):
        out = []
        r_ = np.random.default_rng(4)
        for i in range(26):
            t = r_.uniform(0, 1)
            px = x0 + W * (0.05 + 0.4 * t) + r_.uniform(-80, 80)
            py = 120 + (floor - 40) * t + 30 * math.sin(u * 0.3 + i)
            out.append(('k', ellpoly(px + 10 * math.sin(u * 0.2 + i * 2), py, 1.8, 1.8, 6), 0.5 * k, L))
        return out
    an['dyn'] = {'dust': dust}
    return R.finish(an)


def _temple_hillside(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 520, SKYW, 0.38)
    ridge(sk, [(x0 + W * 0.45, 520), (x0 + W * 0.7, 440), (x0 + W * 0.9, 470), (x1 + 200, 430)], STONE, 0.22, w=2.4, base=900, shade=0.2, a=0.7)
    R.L(1)
    # the slope: from upper left down to lower right
    slope = smooth((x0 - 200, 260), (x0 + W * 0.2, 330), (x0 + W * 0.45, 560), (x0 + W * 0.7, 760), (x0 + W * 0.9, 830), (x1 + 200, 860))
    tf = temple_front(sk, x0 + W * 0.1, 300, w2=110, h=140, n=5, order='doric', inner=0.35, wa=0.3, steps_n=2)
    R.L(2)
    gp = np.vstack([slope, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(gp)
    pen(sk, slope, 4.4)
    run = smooth((x0 + W * 0.2, 360), (x0 + W * 0.36, 500), (x0 + W * 0.52, 660), (x0 + W * 0.66, 800), (x0 + W * 0.8, 900))
    ln(sk, run + (-30, 0), w=1.8, a=0.6)
    ln(sk, run + (40, 10), w=1.8, a=0.6)
    wash(sk, gp, SAGE, 0.28)
    soft_band(sk, x0 - 200, x1 + 200, 700, 1300, OCHRE, 0.18, n=3, amp=16, seed=7)
    R.L(3)
    for k in range(20):
        t = rng.uniform(0.0, 1.0)
        tx = x0 - 100 + t * (W * 1.05)
        ty = float(np.interp(tx, slope[:, 0], slope[:, 1])) + rng.uniform(40, 260)
        if abs(ty - float(np.interp(tx, run[:, 0], run[:, 1]))) < 110 or ty > 1150:
            continue
        if rng.random() < 0.5:
            olive(sk, tx, ty, h=rng.uniform(200, 300), f=rng.choice([-1, 1]), wa=0.4)
        else:
            cypress(sk, tx, ty, h=rng.uniform(200, 320), wa=0.48)
    for _ in range(int(W / 35)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        gy = float(np.interp(gx, slope[:, 0], slope[:, 1])) + rng.uniform(10, 500)
        if gy < 1090:
            grass(sk, gx, gy, h=18 + gy * 0.02, a=0.6)
    an.update(temple=(x0 + W * 0.1, 300), slope=[tuple(p) for p in run[::max(1, len(run) // 12)]], meet=(x0 + W * 0.8, 910),
              ground=lambda x: float(max(np.interp(x, run[:, 0], run[:, 1]), 380)), bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 1050.0, R.L0)}
    return R.finish(an)


def _temple_front_close(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 700, SKYW, 0.35)
    cloud(sk, x0 + W * 0.1, 140, 0.8, a=0.5)
    R.L(1)
    cx = x0 + W * 0.56
    tf = temple_front(sk, cx, 800, w2=560, h=700, n=6, order='doric', inner=0.42, wa=0.34, steps_n=3, door=True, r=40)
    R.L(2)
    G = rect(x0 - 200, 800, x1 + 200, 1300)
    sk.occ(G)
    pen(sk, seg((x0 - 200, 800), (x1 + 200, 800)), 3.4)
    for _ in range(int(W / 50)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        grass(sk, gx, rng.uniform(820, 1090), h=rng.uniform(16, 34), a=0.55)
    wash(sk, G, OCHRE, 0.28)
    wash(sk, G, SAGE, 0.18)
    an.update(temple=(cx, tf['stylobate']), door=tf['door'], cols=tf['cols'], ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 960.0, R.L0)}
    return R.finish(an)


# =================================================================== S11 the fields


def set_fields(sk, variant='wheat', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=111, temple=False, wash_k=1.0):
    """S11 the fields of the Rarian plain.
    'wheat'     rich standing wheat, ochre (the wheat wash is a separate dyn so a shot can drain it: wash_k=0 and dyn
                wheat_wash(k))
    'barren'    bare furrows, grey-brown and dry, cracked clods, a dead tree; temple=True puts the small temple on its far hill
    'blooming'  green shoots in the furrows, leaves and small flowers returning
    'cutaway'   below the soil line: the furrow above, a seed in the dark earth (anchor 'seed'), roots; y -300..1080
    'jars'      cutaway with tall storage jars (pithoi) sunk in the earth under a hard sun
    World x0..x0+width (2600 recommended for the long pans), y 0..1080. The plough furrow runs along ground(x).
    anchors: ground (the furrow line where oxen and people walk), furrow [(x, y)], horizon, temple, seed, seeds, jars,
             sun (jars), dyn: wind(u), wheat_wash(k), barren_wash(k), snow(u, k), heat(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant in ('cutaway', 'jars'):
        return _fields_cutaway(sk, R, x0, W, an, jars=variant == 'jars')
    hor = 470
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, hor, SKYW, 0.4 if variant != 'barren' else 0.3)
    for (fx, fy, s) in [(0.15, 150, 0.9), (0.6, 100, 0.7), (0.9, 190, 0.8)]:
        cloud(sk, x0 + W * fx, fy, s, a=0.5)
    ridge(sk, [(x0 - 200, 470), (x0 + W * 0.2, 420), (x0 + W * 0.4, 440), (x0 + W * 0.62, 400), (x0 + W * 0.8, 430), (x1 + 200, 410)],
          STONE, 0.22, w=2.4, base=hor + 30, shade=0.2, a=0.7)
    if temple:
        hx = x0 + W * 0.7
        ridge(sk, [(hx - 220, 470), (hx - 120, 392), (hx + 110, 388), (hx + 220, 470)], OLIVE, 0.28, w=2.6, base=hor + 30, shade=0.3)
        tf = temple_front(sk, hx, 392, w2=60, h=70, n=6, order='doric', inner=0.3, wa=0.3, steps_n=2)
        an['temple'] = (hx, 392)
    R.L(1)
    # the plain: furrows converging to a vanishing point on the horizon
    vp = (x0 + W * 0.5, hor - 40)
    field = rect(x0 - 200, hor, x1 + 200, 1300)
    sk.occ(field)
    pen(sk, seg((x0 - 200, hor), (x1 + 200, hor)), 3.0)
    nfur = int(W / 70)
    for k in range(-nfur, nfur + 1):
        xb = vp[0] + k * 150
        A = (vp[0] + (xb - vp[0]) * 0.04, hor + 4)
        P = seg(A, (xb, 1150), 30)
        ln(sk, P, w=1.4 if variant != 'barren' else 1.7, a=0.55 if variant != 'barren' else 0.7, wob=0.8)
    def ground(x):
        return 940.0 + 10 * math.sin((x - x0) / 400.0)
    fur = [(x, ground(x)) for x in np.linspace(x0 - 100, x1 + 100, 30)]
    if variant == 'barren':
        for yy in np.linspace(hor + 30, 1060, 14):
            f = (yy - hor) / (1080 - hor)
            for _ in range(int(W / 220 * (0.4 + f))):
                cx = rng.uniform(x0 - 100, x1 + 100)
                r = 4 + 18 * f
                flick(sk, arc(cx, yy, r * 1.5, r * 0.6, 190, 350, 8), w=1.0 + f, a=0.55)
        for _ in range(int(W / 120)):
            cx, cy = rng.uniform(x0, x1), rng.uniform(760, 1060)
            P = [(cx, cy)]
            for j in range(4):
                P.append((P[-1][0] + rng.uniform(-30, 30), P[-1][1] + rng.uniform(-8, 8)))
            flick(sk, np.array(P), w=1.2, a=0.55)
        # a dead tree
        tx, ty = x0 + W * 0.18, 720
        pen(sk, smooth((tx, ty), (tx + 6, ty - 120), (tx - 10, ty - 230)), 3.2)
        for (a_, b_) in [((tx + 2, ty - 120), (tx + 80, ty - 200)), ((tx - 6, ty - 180), (tx - 70, ty - 250)), ((tx + 50, ty - 170), (tx + 70, ty - 260)), ((tx - 10, ty - 230), (tx + 10, ty - 300))]:
            ln(sk, quad(a_, ((a_[0] + b_[0]) / 2 + 6, (a_[1] + b_[1]) / 2), b_), w=2.0)
        R.L(2)
        an['dyn_wash'] = None
    elif variant == 'blooming':
        R.L(2)
        for yy in np.linspace(hor + 20, 1080, 18):
            f = (yy - hor) / (1080 - hor)
            for k in range(-nfur, nfur + 1):
                xb = vp[0] + k * 150
                x = vp[0] + (xb - vp[0]) * (yy - hor + 4) / (1150 - hor) + (xb - vp[0]) * 0.04 * (1 - (yy - hor) / (1150 - hor))
                if rng.random() < 0.7:
                    hh = 6 + 34 * f
                    for d in (-1, 1):
                        flick(sk, quad((x, yy), (x + d * hh * 0.3, yy - hh * 0.6), (x + d * hh * 0.6, yy - hh)), w=1.0 + 0.6 * f, a=0.7)
                    if f > 0.4 and rng.random() < 0.25:
                        flower(sk, ['daisy', 'poppy', 'crocus'][int(rng.integers(0, 3))], x + 6, yy, s=0.6 + f, a=0.8)
        wash(sk, field, SAGE, 0.3)
        soft_band(sk, x0 - 200, x1 + 200, 640, 1300, OLIVE, 0.2, n=3, amp=18, seed=seed)
    else:   # wheat
        R.L(2)
        nrow = 22
        for j in range(nrow):
            f = j / (nrow - 1)
            yy = hor + 14 + (1110 - hor) * f ** 1.6
            hh = 14 + 210 * f ** 1.5
            spacing = 18 + 60 * f
            x = x0 - 120 + rng.uniform(0, spacing)
            while x < x1 + 120:
                if f < 0.25:
                    flick(sk, seg((x, yy), (x + rng.uniform(-2, 2), yy - hh)), w=1.0, a=0.5)
                    flick(sk, seg((x - 2, yy - hh), (x + 2, yy - hh - hh * 0.3)), w=2.0, a=0.6)
                else:
                    wheat_ear(sk, x, yy, h=hh * rng.uniform(0.85, 1.1), lean=rng.uniform(-0.05, 0.22), a=0.85, w=1.0 + 0.6 * f,
                              grains=6 if f < 0.6 else 8)
                x += spacing * rng.uniform(0.7, 1.3)
        if wash_k > 0:
            for it in _wheat_wash_items(x0, W, hor, layer + 2, wash_k):
                sk.wash(it[1], it[2], it[3], dur=1.2, delay=0.2)
    if variant == 'barren':
        wash(sk, field, STONE, 0.35)
        soft_band(sk, x0 - 200, x1 + 200, 640, 1300, UMBERW, 0.3, n=3, amp=18, seed=seed)
    an.update(ground=ground, furrow=fur, horizon=hor, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wheat_wind_fn(x0, W, layer) if variant == 'wheat' else _wind_fn(x0, W, ground, layer, h=30),
                 'wheat_wash': lambda k=1.0, L=layer + 2: _wheat_wash_items(x0, W, hor, L, k),
                 'barren_wash': lambda k=1.0, L=layer + 2: ([('w', rect(x0 - 200, hor, x1 + 200, 1300), tone(STONE, 7), 0.35 * k, L),
                                                             ('w', rect(x0 - 200, 700, x1 + 200, 1300), tone(UMBERW, 7), 0.22 * k, L)] if k > 0 else []),
                 'snow': lambda u, k=1.0, L=layer + 6: _snow_items(x0, W, u, k, L),
                 'heat': lambda u, k=1.0, L=layer + 6: [('s', wave(x0 - 100, x1 + 100, hor - 10 - i * 14, 3, 90, phase=u * 2 + i), 1.0, 0.25 * k, L) for i in range(3)]}
    return R.finish(an)


def _wheat_wash_items(x0, W, hor, L, k):
    if k <= 0:
        return []
    x1 = x0 + W
    return [('w', rect(x0 - 200, hor, x1 + 200, 1300), tone(OCHRE, 6), 0.42 * k, L),
            ('w', rect(x0 - 200, 760, x1 + 200, 1300), tone(GOLDW, 6), 0.22 * k, L)]


def _wheat_wind_fn(x0, W, layer):
    """wind through wheat: a soft light wave rolling across, and a fringe of near ears swaying at the bottom edge"""
    rng = np.random.default_rng(5)
    ears = [(x0 + rng.uniform(-50, W + 50), rng.uniform(1060, 1110), rng.uniform(0, 6)) for _ in range(int(W / 70))]
    def wind(u, L=layer + FG_LAYER, strength=1.0):
        out = []
        for (x, y, ph) in ears:
            sway = 0.12 * strength * math.sin(u * 1.3 + ph + x / 250.0)
            h = 230
            tip = (x + (0.1 + sway) * h, y - h)
            out.append(('s', quad((x, y), (x + (0.04 + sway * 0.4) * h, y - h * 0.55), tip, 12), 1.6, 0.85, L))
            ang = math.atan2(-1, 0.1 + sway)
            dx, dy = math.cos(ang), math.sin(ang)
            for g in range(7):
                f = g / 6
                px, py = tip[0] + dx * 60 * f, tip[1] + dy * 60 * f
                gl = 10 * (1 - 0.4 * f)
                for sd in (-1, 1):
                    out.append(('s', np.array([(px, py), (px + sd * dy * gl * 0.9 + dx * gl, py - sd * dx * gl * 0.9 + dy * gl)]), 1.5, 0.85, L))
        return out
    return wind


def _snow_items(x0, W, u, k, L):
    out = []
    if k <= 0:
        return out
    rng = np.random.default_rng(12)
    for i in range(int(90 * k)):
        x = x0 + (rng.uniform(0, W) + 20 * math.sin(u * 0.8 + i)) % W
        y = (rng.uniform(0, 1100) + u * rng.uniform(30, 60)) % 1100
        r = rng.uniform(1.5, 3.2)
        out.append(('s', seg((x - r, y), (x + r, y), 3), 1.1, 0.7, L))
        out.append(('s', seg((x, y - r), (x, y + r), 3), 1.1, 0.7, L))
    return out


def _fields_cutaway(sk, R, x0, W, an, jars=False):
    """the soil line at y=380 with the furrow above; dark earth below with a seed (or storage jars)"""
    rng = sk.rng
    x1 = x0 + W
    gy = 380
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -300, gy, SKYW, 0.35)
    if jars:
        sun = (x0 + W * 0.7, 110)
        sk.occ(ellpoly(sun[0], sun[1], 62, 62, 30))
        pen(sk, ell(sun[0], sun[1], 62, 62), 3.0)
        for i in range(16):
            ang = 2 * math.pi * i / 16
            flick(sk, seg((sun[0] + math.cos(ang) * 74, sun[1] + math.sin(ang) * 74), (sun[0] + math.cos(ang) * 104, sun[1] + math.sin(ang) * 104)), w=2.2, a=0.85)
        wash(sk, ellpoly(sun[0], sun[1], 62, 62, 30), GOLDW, 0.6)
        an['sun'] = sun
    R.L(1)
    S = np.array([(x, gy + 8 * math.sin((x - x0) / 90.0)) for x in np.linspace(x0 - 200, x1 + 200, 120)])
    earth = np.vstack([S, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(earth)
    pen(sk, S, 4.2)
    for k in range(int(W / 180)):
        x = x0 + k * 180 + rng.uniform(-20, 20)
        flick(sk, arc(x, gy - 2, 40, 14, 180, 360, 10), w=1.6, a=0.7)
    for k, yy in enumerate([gy + 120, gy + 300, gy + 480, gy + 640]):
        P = smooth(*[(x, yy + rng.uniform(-14, 14)) for x in np.linspace(x0 - 200, x1 + 200, 9)])
        ln(sk, P, w=1.5, a=0.5)
    for _ in range(int(W / 50)):
        sx, sy = rng.uniform(x0, x1), gy + 40 + rng.uniform(0, 700)
        r = rng.uniform(5, 16)
        ln(sk, ell(sx, sy, r, r * 0.6, start=rng.uniform(0, 360), over=0), w=1.2, a=0.5)
    wash(sk, earth, UMBERW, 0.45)
    soft_band(sk, x0 - 200, x1 + 200, gy + 200, 1300, DARK, 0.5, n=3, amp=18, seed=3)
    R.L(2)
    seeds = []
    if jars:
        jars_ = []
        for k, jx in enumerate(np.linspace(x0 + W * 0.18, x0 + W * 0.82, 4)):
            jy = gy + 20
            h = 560
            Lp = smooth((jx - 60, jy), (jx - 130, jy + h * 0.3), (jx - 120, jy + h * 0.7), (jx - 40, jy + h))
            Rp = Lp * (-1, 1) + (2 * jx, 0)
            body = np.vstack([Lp, Rp[::-1]])
            sk.occ(body)
            pen(sk, Lp, 3.2)
            pen(sk, Rp, 3.2)
            ln(sk, ell(jx, jy, 64, 14), w=2.4)
            sk.occ(ellpoly(jx, jy - 18, 70, 18, 20))
            ln(sk, ell(jx, jy - 18, 70, 18), w=2.6)
            for yy in (jy + h * 0.25, jy + h * 0.5):
                ln(sk, arc(jx, yy, 125, 18, 0, 180, 20), w=1.4, a=0.6)
            wash(sk, body, TERRA, 0.5)
            wash(sk, ellpoly(jx, jy - 18, 70, 18, 20), UMBERW, 0.5)
            jars_.append((jx, jy))
        an['jars'] = jars_
    else:
        for k in range(int(W / 240)):
            sx = x0 + 120 + k * 240 + rng.uniform(-30, 30)
            sy = gy + rng.uniform(70, 150)
            big = k == int(W / 240) // 2
            rs = 2.2 if big else 1.3
            if big:
                sx, sy = x0 + W * 0.5, gy + 170
            P = ellpoly(sx, sy, 13 * rs, 7 * rs, 18)
            P = rot(P, (sx, sy), rng.uniform(-0.5, 0.5))
            sk.occ(P)
            pen(sk, np.vstack([P, P[:1]]), 2.2 if big else 1.6)
            flick(sk, quad((sx - 9 * rs, sy), (sx, sy + 2 * rs), (sx + 9 * rs, sy)), w=1.1, a=0.7)
            wash(sk, P, OCHRE, 0.6)
            wash(sk, P, GOLDW, 0.25, k=1)
            seeds.append((sx, sy))
        seeds.sort()
        an['seed'] = (x0 + W * 0.5, gy + 170)
        an['seeds'] = seeds
    an.update(ground=lambda x: float(gy), furrow=[(x, gy) for x in np.linspace(x0, x1, 20)], horizon=gy,
              bounds=(x0, x1, -300, 1080), night_at=lambda cy: float(min(0.6, max(0.0, (cy - 500) / 800.0 * 0.6))))
    an['dyn'] = {}
    return R.finish(an)


def stele(sk, x, y, s=1.0, a=0.9, herm=False):
    """a roadside grave stele (or a herm) standing on y"""
    if herm:
        P = rect(x - 16 * s, y - 120 * s, x + 16 * s, y)
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=2.0, a=a)
        hd = ellpoly(x, y - 136 * s, 16 * s, 18 * s, 14)
        sk.occ(hd)
        ln(sk, ell(x, y - 136 * s, 16 * s, 18 * s, over=0), w=2.0, a=a)
        flick(sk, quad((x - 10 * s, y - 128 * s), (x, y - 112 * s), (x + 10 * s, y - 128 * s)), w=1.4, a=a)
        wash(sk, P, STONE, 0.4)
        return
    P = np.array([(x - 22 * s, y), (x - 20 * s, y - 130 * s), (x, y - 146 * s), (x + 20 * s, y - 130 * s), (x + 22 * s, y)])
    sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=2.0, a=a)
    flick(sk, seg((x - 16 * s, y - 118 * s), (x + 16 * s, y - 118 * s)), w=1.2, a=0.6)
    flick(sk, ell(x, y - 80 * s, 8 * s, 12 * s, over=0), w=1.1, a=0.5)
    wash(sk, P, STONE, 0.42)


def set_sacred_way(sk, variant='road', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=121, lights=True):
    """S12 the Sacred Way and the Telesterion.
    'road'      the road from Athens to Eleusis along the bay in autumn light: hills across the water, cypresses, olives,
                grave steles and a herm by the road. Parallax layers like S5: par {'sky','far','sea','near','road'}, depth.
                World x0..x0+width (3400 recommended for the long pan), y 0..1080.
    'exterior'  the Telesterion at night: a great square hall cut into the rock, its portico of columns, the door, torches
                on stands along the approach (night 0.75; lights=False leaves the torch glows to the shot)
    'interior'  the hall of initiation: a forest of columns and tiered steps along the walls; the CENTRE IS ALWAYS LEFT AS
                BARE PAPER (no line, no wash; a strong glow keeps it paper under the night). Night 0.7.
    'ruin'      the same place today in daylight: rock-cut tiers, broken column stumps and fallen drums, grass; centre blank
    anchors: ground, road (list), door, torches [(x, y) flame points], crowd (x, y) (where the crowd gathers/files),
             blank (x0, y0, x1, y1) (interior/ruin: the rectangle never drawn), par/depth (road), night, glows,
             dyn: torches(u, k), wind(u), sea(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'road':
        return _sw_road(sk, R, x0, W, an)
    if variant == 'exterior':
        return _sw_exterior(sk, R, x0, W, an, lights)
    return _sw_hall(sk, R, x0, W, an, ruin=variant == 'ruin', lights=lights)


def _sw_road(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    L = R.L0
    par = {'sky': L, 'far': L + 1, 'sea': L + 2, 'near': L + 3, 'road': L + 4}
    hor = 560
    R.L(0)
    sky(sk, x0 - 400, x1 + 400, 0, hor, OCHRE, 0.32)
    for k in range(int(W / 700) + 1):
        cloud(sk, x0 + k * 700 + rng.uniform(0, 300), rng.uniform(100, 230), rng.uniform(0.7, 1.0), a=0.5)
    R.L(1)
    pts = [(x0 - 400, 540)]
    for x in np.linspace(x0 - 400, x1 + 400, int(W / 320) + 4)[1:-1]:
        pts.append((x, 470 + 50 * math.sin((x - x0) / 500.0) + rng.uniform(-20, 20)))
    pts.append((x1 + 400, 520))
    ridge(sk, pts, STONE, 0.28, w=2.8, base=hor + 10, shade=0.35, a=0.8)
    R.L(2)
    sea(sk, x0 - 400, x1 + 400, hor, 740, a=0.6, wa=0.28)
    R.L(3)
    def shore(x):
        return 720 + 16 * math.sin((x - x0) / 340.0)
    S_ = np.array([(x, shore(x)) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    sp = np.vstack([S_, [(x1 + 400, 1300), (x0 - 400, 1300)]])
    sk.occ(sp)
    pen(sk, S_, 3.4)
    wash(sk, sp, SAGE, 0.24)
    xs = np.arange(x0 - 200, x1 + 200, 230)
    for i, tx in enumerate(xs):
        tx += rng.uniform(-60, 60)
        if rng.random() < 0.55:
            cypress(sk, tx, shore(tx) + 30, h=rng.uniform(170, 260), wa=0.5)
        elif rng.random() < 0.6:
            olive(sk, tx, shore(tx) + 34, h=rng.uniform(180, 240), f=rng.choice([-1, 1]), wa=0.42)
    R.L(4)
    def road(x):
        return 870 + 12 * math.sin((x - x0) / 600.0)
    top = np.array([(x, road(x) - 34) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    bot = np.array([(x, road(x) + 40) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    gp = np.vstack([top, [(x1 + 400, 1300), (x0 - 400, 1300)]])
    sk.occ(gp)
    pen(sk, top, 3.6)
    ln(sk, bot, w=2.4, a=0.8)
    for x in np.arange(x0 - 300, x1 + 300, 60):
        x += rng.uniform(-20, 20)
        flick(sk, seg((x, road(x) + rng.uniform(-20, 30)), (x + rng.uniform(16, 40), road(x) + rng.uniform(-20, 30))), w=1.1, a=0.4)
    for x in np.arange(x0 + 150, x1, 520):
        x += rng.uniform(-80, 80)
        stele(sk, x, road(x) - 40, 1.0, herm=rng.random() < 0.3)
    for _ in range(int(W / 30)):
        gx = rng.uniform(x0 - 200, x1 + 200)
        gy = rng.uniform(road(gx) + 60, 1100)
        grass(sk, gx, gy, h=rng.uniform(20, 44), a=0.65, w=1.3)
    wash(sk, gp, OCHRE, 0.26)
    wash(sk, np.vstack([top, bot[::-1]]), UMBERW, 0.2, k=1)
    an.update(par=par, depth={par['sky']: 0.0, par['far']: 0.15, par['sea']: 0.3, par['near']: 0.6, par['road']: 1.0},
              ground=road, road=[(x, road(x)) for x in np.linspace(x0, x1, 40)], horizon=hor, bounds=(x0, x1, 0, 1080), night=0.0)
    an['dyn'] = {'sea': lambda u, L=L + 2: sea_ripples(x0 - 400, x1 + 400, hor, 700, u, L, a=0.35),
                 'wind': _wind_fn(x0, W, road, L)}
    return R.finish(an)


def _sw_exterior(sk, R, x0, W, an, lights):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    stars(sk, x0 - 100, x1 + 100, 20, 300, n=int(W / 40), seed=7)
    # the rock of the acropolis behind
    ridge(sk, [(x0 - 100, 260), (x0 + W * 0.2, 200), (x0 + W * 0.45, 240), (x0 + W * 0.7, 180), (x1 + 100, 260)], DARK, 0.35, w=3.4, base=1200, shade=0.5)
    R.L(1)
    cx = x0 + W * 0.5
    fy = 780
    hall = rect(cx - W * 0.42, 300, cx + W * 0.42, fy - 40)
    sk.occ(hall)
    pen(sk, poly(hall[3], hall[0], hall[1], hall[2]), 3.6)
    pen(sk, seg((cx - W * 0.44, 300), (cx + W * 0.44, 300)), 3.6)
    ln(sk, seg((cx - W * 0.44, 286), (cx + W * 0.44, 286)), w=2.0)
    for yy in np.arange(340, fy - 60, 52):
        flick(sk, seg((cx - W * 0.42, yy), (cx + W * 0.42, yy)), w=1.0, a=0.35)
    wash(sk, hall, STONE, 0.4)
    wash(sk, hall, UMBERW, 0.25, k=1)
    # the portico across the front
    R.L(2)
    tf = temple_front(sk, cx, fy + 40, w2=W * 0.36, h=330, n=12, order='doric', inner=0.0, wa=0.34, steps_n=3, pediment=0.0, r=17)
    R.L(3)
    door = rect(cx - 70, fy - 250, cx + 70, fy - 8)
    sk.occ(door)
    pen(sk, poly(door[3], door[0], door[1], door[2]), 2.8)
    wash(sk, door, DARK, 0.85)
    # approach and torches on stands
    G = rect(x0 - 100, fy + 40, x1 + 100, 1200)
    sk.occ(G)
    pen(sk, seg((x0 - 100, fy + 40), (x1 + 100, fy + 40)), 3.4)
    ln(sk, poly((cx - 140, fy + 40), (cx - 420, 1100)), w=1.8, a=0.6)
    ln(sk, poly((cx + 140, fy + 40), (cx + 420, 1100)), w=1.8, a=0.6)
    wash(sk, G, UMBERW, 0.4)
    torches = []
    for d in (-1, 1):
        for k, f in enumerate((0.25, 0.6, 1.0)):
            tx = cx + d * (180 + 300 * f)
            ty = fy + 60 + 260 * f
            h = 120 + 120 * f
            pen(sk, seg((tx, ty), (tx, ty - h)), 2.4 + f)
            ln(sk, poly((tx - 14 * (0.6 + f), ty - h), (tx, ty - h - 16 * (0.6 + f)), (tx + 14 * (0.6 + f), ty - h)), w=2.0)
            torches.append((tx, ty - h - 12 * (0.6 + f)))
    if lights:
        for (tx, ty) in torches:
            sk.glow(ellpoly(tx, ty - 10, 150, 130, 20), a=0.55)
        _glow(sk, cx, fy - 120, 380, 0.45)
    an.update(door=(cx, fy - 8), torches=torches, crowd=(cx, fy + 160), ground=lambda x: float(fy + 160), night=0.75,
              glows=[(t[0], t[1] - 10, 150) for t in torches], bounds=(x0, x1, 0, 1080), cols=tf['cols'])
    an['dyn'] = {'torches': lambda u, k=1.0, L=R.L0 + 5: sum([fire_items(t[0], t[1], u, s=0.7 + 0.3 * (i % 3) / 2, k=k, L=L, tongues=2, glow=False, seed=i)
                                                              for i, t in enumerate(torches)], [])}
    return R.finish(an)


def _sw_hall(sk, R, x0, W, an, ruin=False, lights=True):
    """the Telesterion interior (or its ruin): rows of columns, tiered steps along both walls, the centre left blank"""
    rng = sk.rng
    x1 = x0 + W
    cx = x0 + W * 0.5
    bx0, bx1, by0, by1 = cx - W * 0.17, cx + W * 0.17, 330, 820      # the blank
    hor = 560
    R.L(0)
    if not ruin:
        # back wall and ceiling dark; the wash leaves an oval of bare paper at the centre (a polygon with a slit hole)
        for j, (gr, ga) in enumerate([(0, 0.25), (40, 0.12), (90, 0.08)]):
            wash(sk, _holed(rect(x0 - 100, -100, x1 + 100, 1200), (cx, (by0 + by1) / 2), (bx1 - bx0) / 2 + gr, (by1 - by0) / 2 + gr),
                 UMBERW, ga, k=j)
        pen(sk, seg((x0 - 100, 140), (bx0 - 40, 140)), 2.6)
        pen(sk, seg((bx1 + 40, 140), (x1 + 100, 140)), 2.6)
        for k in range(10):
            xx = x0 + k * W / 9.0
            if bx0 - 60 < xx < bx1 + 60:
                continue
            flick(sk, seg((xx, -20), (xx, 140)), w=2.0, a=0.6)
    else:
        sky(sk, x0 - 200, x1 + 200, -100, 420, SKYW, 0.35)
        cloud(sk, x0 + W * 0.12, 120, 0.8, a=0.5)
        cloud(sk, x0 + W * 0.88, 90, 0.7, a=0.5)
        inside = lambda x, y: ((x - cx) / ((bx1 - bx0) / 2 + 20)) ** 2 + ((y - (by0 + by1) / 2) / ((by1 - by0) / 2 + 20)) ** 2 < 1
        P_ = smooth((x0 - 200, 380), (x0 + W * 0.15, 300), (cx - 120, 330), (cx + 140, 316), (x0 + W * 0.85, 290), (x1 + 200, 350))
        for Q in _clip_out(P_, inside):
            pen(sk, Q, 3.2)
        ex, ey, erx, ery = cx, (by0 + by1) / 2, (bx1 - bx0) / 2 + 20, (by1 - by0) / 2 + 20
        th = np.array([90 * min(1.0, max(0.0, (math.sqrt(((p[0] - ex) / erx) ** 2 + ((p[1] + 60 - ey) / ery) ** 2) - 1.0) / 0.5)) for p in P_])
        band = np.vstack([P_, (P_ + np.stack([np.zeros(len(P_)), th], 1))[::-1]])
        wash(sk, band, STONE, 0.3)
    # tiered steps up both side walls: diagonal tiers rising toward the viewer's sides
    R.L(1)
    for side in (-1, 1):
        for k in range(8):
            f = k / 8.0
            xa = cx + side * (W * 0.2 + W * 0.33 * f)
            xb = cx + side * (W * 0.2 + W * 0.33 * (f + 1 / 8.0))
            ya = by1 - 10 + k * 34
            if ruin and rng.random() < 0.2:
                continue
            P = np.array([(xa, ya), (x1 + 200 if side > 0 else x0 - 200, ya)])
            ln(sk, P, w=2.2, a=0.85)
            ln(sk, seg((xa, ya), (xa, ya + 34)), w=1.6, a=0.7)
            hatch_lines(sk, np.array([(xa, ya + 2), (x1 + 200 if side > 0 else x0 - 200, ya + 2), (x1 + 200 if side > 0 else x0 - 200, ya + 14), (xa, ya + 14)]), ang=0, sp=5, w=1.0, a=0.3, total=0.05)
        st = np.array([(cx + side * W * 0.2, by1 - 10), (x1 + 200 if side > 0 else x0 - 200, by1 - 10), (x1 + 200 if side > 0 else x0 - 200, 1300), (cx + side * W * 0.53, 1300)])
        wash(sk, st, STONE, 0.35)
    # floor
    if ruin:
        G = np.vstack([[(bx0 - 30, by1)], [(bx1 + 30, by1)], [(x1 + 200, 1300)], [(x0 - 200, 1300)]])
        wash(sk, np.array([(cx - W * 0.2, by1 + 4), (cx + W * 0.2, by1 + 4), (cx + W * 0.53, 1300), (cx - W * 0.53, 1300)]), OCHRE, 0.25)
    # the forest of columns: rows receding, the central aisle (the blank) kept clear
    R.L(2)
    rows = 5
    colx = []
    for r in reversed(range(rows)):
        f = r / (rows - 1)
        sc = 1.0 - 0.62 * f
        yb = 1080 - 260 * f if not ruin else 1060 - 260 * f
        h = 980 * sc
        n = 8
        for k in range(n):
            u_ = (k + 0.5) / n
            xx = cx + (u_ - 0.5) * W * (1.3 - 0.55 * f)
            rr = 40 * sc
            if bx0 - rr * 2 < xx < bx1 + rr * 2:
                continue
            if ruin:
                bk = rng.uniform(0.08, 0.35)
                column(sk, xx, yb, h, r=rr, order='doric', wa=0.38, broken=bk, w=1.8 + sc)
            else:
                column(sk, xx, yb, h, r=rr, order='doric', wa=0.42, w=1.8 + sc)
                wash(sk, rect(xx - rr * 1.1, yb - h, xx + rr * 1.1, yb), DARK, 0.2 * (1 - f) + 0.1, k=3)
            colx.append((xx, yb))
    if ruin:
        R.L(3)
        for k in range(7):
            dx_ = rng.uniform(x0 + 60, x1 - 60)
            if bx0 - 120 < dx_ < bx1 + 120:
                continue
            dy_ = rng.uniform(900, 1060)
            r_ = rng.uniform(26, 40)
            L_ = rng.uniform(70, 120)
            drum = np.vstack([arc(dx_ + L_, dy_ - r_, r_ * 0.45, r_, -90, 90, 14), arc(dx_, dy_ - r_, r_ * 0.45, r_, 90, 270, 14)])
            sk.occ(drum)
            ln(sk, np.vstack([drum, drum[:1]]), w=2.0)
            ln(sk, ell(dx_ + L_, dy_ - r_, r_ * 0.45, r_, over=0), w=1.6)
            for j in range(3):
                flick(sk, seg((dx_ + 6, dy_ - r_ * (0.5 + 0.5 * j)), (dx_ + L_ - 6, dy_ - r_ * (0.5 + 0.5 * j))), w=1.0, a=0.45)
            wash(sk, drum, STONE, 0.42)
        for _ in range(int(W / 25)):
            gx = rng.uniform(x0 - 100, x1 + 100)
            gy = rng.uniform(by1 + 20, 1100)
            if bx0 - 40 < gx < bx1 + 40 and gy < by1 + 120:
                continue
            grass(sk, gx, gy, h=rng.uniform(14, 34), a=0.6)
    an.update(blank=(bx0, by0, bx1, by1), ground=lambda x: 1000.0, bounds=(x0, x1, 0, 1080), crowd=(cx, 1000),
              night=0.0 if ruin else 0.7)
    if not ruin:
        an['glows'] = [(cx, (by0 + by1) / 2, W * 0.2)]
        if lights:
            sk.on(R.L0)
            sk.glow(ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 - 20, (by1 - by0) / 2 - 20, 40), a=1.0, dur=1.0)
            sk.on(R.L0 + 1)
            sk.glow(ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 + 30, (by1 - by0) / 2 + 30, 40), a=0.6, dur=1.0)
            sk.on(R.L0 + 2)
            sk.glow(ellpoly(cx, (by0 + by1) / 2 + 80, W * 0.36, 360, 30), a=0.35, dur=1.0)
        an['dyn'] = {'blank_light': lambda u, k=1.0, L=R.L0 + 5: [('w', ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 - 20, (by1 - by0) / 2 - 20, 40), GLOW, k, L)]}
    return R.finish(an)


def set_frieze(sk, variant='band', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=131, y0=250, height=580):
    """S13 the vase frieze: a long horizontal terracotta band like the painted zone of a black-figure pot, a meander
    border above and below (black on terracotta), a ground line the figures stand on. Compose scenes in it with
    frieze_figure(sk, kind, x, fr=anchors, ...). World x0..x0+width (any length: 4000 for a long slide), band y0..y0+height.
    variants: 'band' (default), 'garden' (a pomegranate tree in black figure at the band's centre for Proserpina's garden)
    anchors: base (y of the figure ground line), top (y of the band's inner top), fig_layer (layer for the black figures;
             their incisions go on fig_layer + 1), band (x0, y0, x1, y1), scale (figure scale for frieze_figure),
             ground, tree (garden)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    an = {}
    yA, yB = y0, y0 + height
    bh = 34
    # paper outside, the band in terracotta (the band wash sits on layer+1, above the black figures, so incisions show clay)
    R.L(0)
    pen(sk, seg((x0 - 100, yA), (x1 + 100, yA)), 3.0)
    pen(sk, seg((x0 - 100, yB), (x1 + 100, yB)), 3.0)
    R.L(3)
    meander(sk, x0 - 80, x1 + 80, yA + 12, h=bh, w=2.4, a=1.0)
    meander(sk, x0 - 80, x1 + 80, yB - 12 - bh, h=bh, w=2.4, a=1.0)
    base = yB - 12 - bh - 26
    top = yA + 12 + bh + 26
    ln(sk, seg((x0 - 100, base), (x1 + 100, base)), w=3.0, wob=0.2)
    ln(sk, seg((x0 - 100, top), (x1 + 100, top)), w=2.0, wob=0.2)
    R.L(1)
    wash(sk, rect(x0 - 100, yA, x1 + 100, yB), TERRA, 0.62)
    wash(sk, rect(x0 - 100, yA, x1 + 100, yA + 40), TERRA, 0.15, k=1)
    wash(sk, rect(x0 - 100, yB - 40, x1 + 100, yB), TERRA, 0.15, k=2)
    # the black glaze bands just outside the meanders
    R.L(3)
    sk.inkfill(rect(x0 - 100, yA - 22, x1 + 100, yA - 6), a=0.92, dur=0.6)
    sk.inkfill(rect(x0 - 100, yB + 6, x1 + 100, yB + 22), a=0.92, dur=0.6)
    scale = (base - top) / 390.0
    an.update(base=base, top=top, fig_layer=layer + 0, band=(x0, yA, x1, yB), scale=scale, ground=lambda x: float(base),
              bounds=(x0, x1, yA - 40, yB + 40), night=0.0)
    if variant == 'garden':
        an['tree'] = (x0 + W * 0.5, base)
        frieze_figure(sk, 'tree', x0 + W * 0.5, fr=an)
    return R.finish(an)


def _incise(sk, P, w=2.4, L=None):
    """an incised line: an occluder strip on the layer above the black figure, so the terracotta shows through"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return
    Ls = sk.layer
    if L is not None:
        sk.on(L)
    sk.occ(strip(P, w), dur=0.2)
    sk.on(Ls)


def _limb(sk, P, w, a=1.0):
    """a black-figure limb: a thick ink stroke"""
    sk.add(np.asarray(P, float), w=w, a=a, wob=0.2, speed=2200)


def _head(sk, x, y, s, f=1, beard=False, hair='bun', helmet=False, L2=None, female=False):
    """a black-figure head in profile facing +x*f, centre (x, y); incised eye, ear, hair line"""
    r = 17 * s
    sk.inkfill(ellpoly(x, y, r, r * 1.08, 22), a=1.0, dur=0.3)
    nose = np.array([(x + f * r * 0.75, y - r * 0.4), (x + f * r * 1.32, y + r * 0.12), (x + f * r * 0.8, y + r * 0.35)])
    sk.inkfill(nose, a=1.0, dur=0.3)
    chin = np.array([(x + f * r * 0.3, y + r * 0.6), (x + f * r * 0.95, y + r * 0.55), (x + f * r * 0.7, y + r * 1.05), (x, y + r * 1.0)])
    sk.inkfill(chin, a=1.0, dur=0.3)
    if beard:
        sk.inkfill(np.array([(x - f * r * 0.2, y + r * 0.4), (x + f * r * 0.85, y + r * 0.6), (x + f * r * 0.6, y + r * 1.9), (x - f * r * 0.1, y + r * 1.5)]), a=1.0, dur=0.3)
    if hair == 'bun':
        sk.inkfill(ellpoly(x - f * r * 0.95, y - r * 0.25, r * 0.55, r * 0.5, 14), a=1.0, dur=0.3)
    if hair == 'long':
        sk.inkfill(np.array([(x - f * r * 0.6, y - r * 0.6), (x - f * r * 1.2, y + r * 0.3), (x - f * r * 1.0, y + r * 2.4), (x - f * r * 0.3, y + r * 2.2), (x - f * r * 0.1, y + r * 0.6)]), a=1.0, dur=0.3)
    L2 = L2 if L2 is not None else sk.layer + 1
    # incisions: eye, hairline, ear (black figure: women's skin was white over black - we keep the clay incision only)
    _incise(sk, ell(x + f * r * 0.45, y - r * 0.12, r * 0.22, r * 0.1, over=0), w=1.8, L=L2)
    _incise(sk, arc(x - f * r * 0.05, y - r * 0.05, r * 0.85, r * 0.9, 200 if f > 0 else -20, 290 if f > 0 else -110, 10), w=1.8, L=L2)
    if beard:
        _incise(sk, seg((x + f * r * 0.1, y + r * 0.8), (x + f * r * 0.5, y + r * 1.6)), w=1.6, L=L2)
    if helmet:
        sk.inkfill(np.array([(x - f * r * 1.1, y - r * 0.2), (x - f * r * 0.6, y - r * 1.5), (x + f * r * 0.6, y - r * 1.3), (x + f * r * 0.9, y - r * 0.5)]), a=1.0)
    if female:
        _incise(sk, seg((x - f * r * 0.7, y - r * 0.7), (x + f * r * 0.6, y - r * 0.95)), w=1.6, L=L2)


def _fr_limb(sk, pts, w0, w1, a=1.0):
    """a tapered black-figure limb (a filled shape, thick at the top, slim at the end) through pts"""
    S = smooth(*[tuple(p) for p in pts])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
    t = d / max(1e-6, d[-1])
    wv = (w0 + (w1 - w0) * t) / 2.0
    T = np.gradient(S, axis=0)
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    A, B = S + N * wv[:, None], S - N * wv[:, None]
    end = S[-1] + T[-1] * wv[-1] * 0.6
    sk.inkfill(np.vstack([A, [end], B[::-1]]), a=a, dur=0.25)


# one black-figure horse: (body outline, legs) in local coords facing +x, the band's base at y = 0
_FR_HORSE = [(-104, -164), (-100, -184), (-84, -198), (-40, -204), (20, -206), (40, -212), (62, -240), (80, -272),
             (94, -292), (96, -314), (106, -298), (118, -290), (134, -264), (144, -248), (138, -236), (122, -238),
             (106, -248), (94, -234), (86, -208), (84, -180), (76, -156), (62, -136), (10, -128), (-50, -130),
             (-86, -140)]
_FR_LEGS = {
    # (fore near, fore far, hind near, hind far): each a list of joint points, hoof last
    # chariot horses at full stretch as the painters drew them: fore legs raised and reaching, hind legs driving
    # off the ground line
    'gallop_a': ([(70, -150), (100, -124), (114, -96), (130, -88)], [(58, -146), (90, -140), (118, -128), (138, -122)],
                 [(-82, -150), (-96, -110), (-118, -60), (-126, -4)], [(-68, -146), (-74, -104), (-94, -58), (-96, -4)]),
    'gallop_b': ([(66, -150), (96, -136), (120, -114), (136, -108)], [(58, -146), (80, -112), (80, -80), (96, -70)],
                 [(-80, -150), (-90, -104), (-104, -58), (-108, -4)], [(-68, -146), (-84, -108), (-112, -72), (-130, -54)]),
    'walk': ([(64, -150), (72, -96), (68, -50), (74, -4)], [(54, -146), (46, -96), (48, -50), (40, -4)],
             [(-82, -150), (-76, -100), (-94, -54), (-88, -4)], [(-68, -146), (-58, -100), (-72, -52), (-62, -4)]),
}


def _fr_horse(sk, H, sc, gait='gallop_a', L2=None, mule=False, incise=True, far=False):
    """a black-figure horse (or mule) at the local->frame map H: the body and head as one silhouette, jointed legs
    (forearm thick, cannon slim, a hoof), a flowing tail; incised eye, mane, shoulder and harness lines"""
    legs = _FR_LEGS[gait]
    for k_, L in enumerate(legs):
        _fr_limb(sk, [H(*q) for q in L], 17 * sc if k_ in (0, 1) else 19 * sc, 7 * sc)
    body = smooth(*[H(*q) for q in _FR_HORSE + _FR_HORSE[:1]], n=4)
    sk.inkfill(body, a=1.0)
    if mule:
        sk.inkfill(np.array([H(100, -296), H(96, -336), H(110, -300)]), a=1.0)       # the long ear
    tail = smooth(H(-102, -180), H(-128, -184), H(-150, -160), H(-158, -126), H(-148, -132), H(-136, -152), H(-112, -164))
    sk.inkfill(tail, a=1.0)
    if incise:
        _incise(sk, ell(*H(118, -276), 4 * sc, 3 * sc, over=0), w=1.5, L=L2)                 # eye
        _incise(sk, smooth(H(92, -286), H(70, -252), H(50, -222)), w=1.5, L=L2)              # mane edge
        for j in range(4):
            _incise(sk, seg(H(86 - j * 9, -280 + j * 14), H(74 - j * 9, -276 + j * 14)), w=1.2, L=L2)
        _incise(sk, smooth(H(78, -186), H(66, -160), H(70, -140)), w=1.4, L=L2)              # shoulder
        _incise(sk, smooth(H(-70, -192), H(-88, -166), H(-80, -144)), w=1.4, L=L2)          # haunch
        _incise(sk, smooth(H(40, -208), H(70, -190), H(84, -170)), w=1.6, L=L2)              # breast band
        _incise(sk, smooth(H(110, -292), H(124, -258), H(138, -244)), w=1.2, L=L2)          # bridle
    if far:
        # the far horse's neck line stays readable where the near horse overlaps it
        _incise(sk, smooth(H(60, -232), H(82, -196), H(84, -170)), w=1.8, L=L2)


def frieze_figure(sk, kind, x, y=None, s=1.0, f=1, fr=None, t0=None, k=1.0):
    """a black-figure silhouette in the frieze, standing on y (default: the band's base line), facing +x*f.
    kinds: 'venus' (a goddess, arm out instructing), 'cupid' (a winged boy drawing his bow), 'jupiter' (enthroned with
    sceptre), 'dis_chariot' (Dis in his four-horse chariot carrying Proserpina), 'ceres' (striding with a torch),
    'proserpina' (a girl, arm raised, flowers spilling), 'proserpina_pick' (reaching up to the fruit), 'ascalaphus'
    (a man pointing), 'owl' ('ascalaphus' at k=1 turns into the owl: k 0..1 morph through a hunched figure),
    'tree' (a pomegranate tree in black figure, fruits incised), 'wedding' (a cart drawn by a mule with bride and groom),
    'torchbearer' (the bride's mother with two torches), 'dis_consoling' (the dark god wiping her tears with his cloak).
    Draw on fr['fig_layer']; incisions go one layer up. s multiplies fr['scale']. Returns key points (hand, torch, head...)."""
    sc = (fr['scale'] if fr else 1.0) * s
    yb = y if y is not None else (fr['base'] if fr else 900)
    Ls = sk.layer
    FL = fr['fig_layer'] if fr else Ls
    sk.on(FL)
    if t0 is not None:
        sk.at(t0)
    L2 = FL + 1
    out = {}

    def P(dx, dy):
        return (x + f * dx * sc, yb + dy * sc)

    def person(dress='long', head_y=-262, beard=False, hair='bun', stride=0.0, female=True, arms=()):
        # torso and dress
        neck = P(4, head_y + 22)
        sh_b, sh_f = P(-16, head_y + 46), P(18, head_y + 44)
        waist = (P(-14, -150), P(16, -150))
        torso = np.array([P(-17, head_y + 56), P(-14, head_y + 44), P(-8, head_y + 40), P(10, head_y + 39),
                          P(17, head_y + 42), P(21, head_y + 49), P(21, head_y + 56), waist[1], waist[0]])
        sk.inkfill(torso, a=1.0, dur=0.3)                # rounded shoulders (fix round 4)
        if dress == 'long':
            skirt = np.array([waist[0], waist[1], P(34 + stride * 40, -4), P(-30 - stride * 30, -4)])
            sk.inkfill(skirt, a=1.0, dur=0.3)
            for j in range(3):
                _incise(sk, seg(P(-6 + j * 12, -140), P(-12 + j * 18 + stride * 10, -14)), w=1.8, L=L2)
            sk.inkfill(np.array([P(28 + stride * 40, -6), P(54 + stride * 40, -6), P(50 + stride * 40, 0), P(26 + stride * 40, 0)]), a=1.0)
        else:   # short tunic and legs
            sk.inkfill(np.array([waist[0], waist[1], P(26, -96), P(-24, -96)]), a=1.0, dur=0.3)
            _limb(sk, [P(8, -100), P(28 + stride * 30, -52), P(34 + stride * 50, -4)], 13 * sc)
            _limb(sk, [P(-6, -100), P(-18 - stride * 20, -52), P(-30 - stride * 40, -4)], 13 * sc)
            sk.inkfill(np.array([P(30 + stride * 50, -8), P(52 + stride * 50, -6), P(50 + stride * 50, 0), P(28 + stride * 50, 0)]), a=1.0)
            _incise(sk, seg(P(-20, -100), P(22, -100)), w=1.8, L=L2)
        _limb(sk, [neck, P(4, head_y + 40)], 13 * sc)
        _head(sk, *P(6, head_y), sc, f=f, beard=beard, hair=hair, L2=L2, female=female)
        hands = []
        for (sh, pts) in arms:
            base_ = sh_f if sh == 'f' else sh_b
            Pl = [base_] + [P(*q) for q in pts]
            _limb(sk, Pl, 11 * sc)
            hands.append(Pl[-1])
        _incise(sk, seg(P(-12, head_y + 50), P(14, head_y + 48)), w=1.6, L=L2)
        return hands

    if kind == 'venus':
        h = person(arms=(('f', [(40, -190), (78, -214)]), ('b', [(-8, -170), (6, -150)])))
        out['hand'] = h[0]
        out['head'] = P(6, -262)
    elif kind == 'cupid':
        # a small winged boy, kneeling to draw the bow at +x
        sk.inkfill(np.array([P(-10, -150), P(22, -150), P(18, -80), P(-14, -80)]), a=1.0)
        _limb(sk, [P(10, -84), P(42, -60), P(40, -4)], 13 * sc)
        _limb(sk, [P(-6, -84), P(-30, -40), P(-56, -4)], 13 * sc)
        _head(sk, *P(6, -172), sc * 0.85, f=f, hair='none', L2=L2)
        wing = smooth(P(-6, -148), P(-30, -196), P(-70, -236), P(-104, -244), P(-96, -222), P(-112, -210), P(-98, -192),
                      P(-110, -176), P(-90, -162), P(-96, -146), P(-70, -136), P(-40, -118), P(-6, -120), n=4)
        sk.inkfill(wing, a=1.0)
        for j in range(4):
            _incise(sk, quad(P(-18, -136 + j * 2), P(-50 - j * 6, -170 + j * 8), P(-88 - j * 4, -226 + j * 22)), w=1.5, L=L2)
        _limb(sk, [P(18, -140), P(60, -130), P(96, -132)], 10 * sc)
        # the drawing hand at the string, the arm short and straight against the chest (fix round 4: no folded V)
        _limb(sk, [P(10, -140), P(26, -136), P(40, -132)], 10 * sc)
        bow = arc(*P(96, -132), 18 * sc, 70 * sc, -80, 80, 14)
        if f < 0:
            bow = arc(*P(96, -132), 18 * sc, 70 * sc, 100, 260, 14)
        sk.add(bow, w=4 * sc, a=1.0, wob=0.1)
        sk.add(np.array([bow[0], P(40, -132), bow[-1]]), w=1.6, a=1.0, wob=0.05)
        sk.add(np.array([P(40, -132), P(110, -132)]), w=2.4, a=1.0, wob=0.05)
        out['arrow'] = P(110, -132)
        out['head'] = P(6, -172)
    elif kind == 'jupiter':
        # enthroned: a block throne, seated figure, sceptre
        sk.inkfill(np.array([P(-60, -150), P(-40, -150), P(-40, 0), P(-60, 0)]), a=1.0)
        sk.inkfill(np.array([P(-70, -300), P(-50, -300), P(-46, -150), P(-66, -150)]), a=1.0)
        sk.inkfill(np.array([P(-60, -160), P(50, -160), P(50, -140), P(-60, -140)]), a=1.0)
        _limb(sk, [P(40, -150), P(46, -4)], 10 * sc)
        torso = np.array([P(-40, -270), P(-4, -272), P(10, -150), P(-46, -150)])
        sk.inkfill(torso, a=1.0)
        sk.inkfill(np.array([P(-46, -160), P(40, -160), P(60, -100), P(60, -6), P(30, -6), P(20, -110), P(-46, -130)]), a=1.0)
        _incise(sk, seg(P(-30, -150), P(50, -136)), w=1.8, L=L2)
        _incise(sk, seg(P(40, -110), P(42, -12)), w=1.6, L=L2)
        _limb(sk, [P(-20, -296), P(-20, -276)], 13 * sc)
        _head(sk, *P(-14, -310), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
        _limb(sk, [P(-4, -260), P(30, -232), P(54, -250)], 11 * sc)
        sk.add(np.array([P(54, -340), P(56, -4)]), w=4 * sc, a=1.0, wob=0.05)
        sk.inkfill(ellpoly(*P(54, -346), 7 * sc, 9 * sc, 10), a=1.0)
        _limb(sk, [P(-30, -250), P(-10, -200), P(20, -196)], 11 * sc)
        out['hand'] = P(54, -250)
        out['head'] = P(-14, -310)
    elif kind in ('dis_chariot', 'wedding'):
        # a pair of horses (far one set back and up, its stride different) or one mule, then the car with its wheel
        if kind == 'dis_chariot':
            team = [((196, -18), 'gallop_b', True), ((150, 0), 'gallop_a', False)]
        else:
            team = [((150, 0), 'walk', False)]
        mouths = []
        for (ox_, oy_), gait, far in team:
            def H(dx, dy, ox_=ox_, oy_=oy_):
                return P(dx + ox_, dy + oy_)
            _fr_horse(sk, H, sc, gait, L2=L2, mule=kind == 'wedding', far=far)
            mouths.append(H(140, -242))
        yoke = P(150 + 40, -206)
        sk.add(np.array([P(0, -130), yoke]), w=5 * sc, a=1.0, wob=0.05)
        # the car
        car = np.array([P(-80, -110), P(10, -110), P(14, -180), P(-6, -184), P(-20, -130), P(-80, -126)])
        sk.inkfill(car, a=1.0)
        wc = P(-40, -60)
        sk.add(ell(wc[0], wc[1], 56 * sc, 56 * sc), w=8 * sc, a=1.0, wob=0.1)
        for j in range(4):
            ang = j * math.pi / 4
            sk.add(np.array([(wc[0] - math.cos(ang) * 52 * sc, wc[1] - math.sin(ang) * 52 * sc), (wc[0] + math.cos(ang) * 52 * sc, wc[1] + math.sin(ang) * 52 * sc)]), w=4 * sc, a=1.0, wob=0.05)
        if kind == 'dis_chariot':
            # Dis standing, reins forward; Proserpina held, one arm raised
            sk.inkfill(np.array([P(-50, -290), P(-10, -294), P(0, -120), P(-64, -120)]), a=1.0)
            _limb(sk, [P(-30, -310), P(-30, -290)], 13 * sc)
            _head(sk, *P(-24, -326), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
            _limb(sk, [P(-10, -270), P(50, -244), P(110, -224)], 10 * sc)       # the rein arm, long and straight
            for m in mouths:
                sk.add(smooth(P(110, -224), ((P(110, -224)[0] + m[0]) / 2, (P(110, -224)[1] + m[1]) / 2 + 10 * sc), m),
                       w=1.6, a=1.0, wob=0.05)
            # Proserpina held at his side, leaning back
            sk.inkfill(np.array([P(-110, -280), P(-80, -284), P(-56, -160), P(-120, -150)]), a=1.0)
            sk.inkfill(np.array([P(-120, -170), P(-60, -170), P(-40, -120), P(-130, -116)]), a=1.0)
            _limb(sk, [P(-96, -300), P(-96, -284)], 12 * sc)
            _head(sk, *P(-100, -314), sc * 0.95, f=-f, hair='long', L2=L2, female=True)
            # her flung arm: one long, nearly straight line up and back (fix round 4: no kink at the elbow)
            _limb(sk, [P(-100, -270), P(-128, -330), P(-150, -390)], 10 * sc)
            _limb(sk, [P(-44, -260), P(-80, -220)], 10 * sc)
            out['hand_raised'] = P(-150, -390)
            out['head'] = P(-24, -326)
        else:
            # bride (veiled) and groom side by side on the cart
            for (dx, beard, veil) in ((-60, False, True), (-20, True, False)):
                sk.inkfill(np.array([P(dx - 20, -280), P(dx + 18, -282), P(dx + 24, -120), P(dx - 26, -120)]), a=1.0)
                _limb(sk, [P(dx, -300), P(dx, -280)], 12 * sc)
                _head(sk, *P(dx + 4, -314), sc * 0.95, f=f, beard=beard, hair='long' if veil else 'bun', L2=L2, female=veil)
                if veil:
                    sk.inkfill(np.array([P(dx - 10, -336), P(dx - 40, -300), P(dx - 46, -200), P(dx - 20, -210)]), a=1.0)
                    _incise(sk, seg(P(dx - 14, -330), P(dx - 40, -210)), w=1.6, L=L2)
            out['bride'] = P(-56, -314)
    elif kind == 'ceres':
        h = person(stride=0.5, arms=(('f', [(44, -200), (70, -250)]), ('b', [(-20, -190), (-36, -230)])))
        for hand in h:
            sk.add(np.array([hand, (hand[0] + f * 8 * sc, hand[1] - 60 * sc)]), w=6 * sc, a=1.0, wob=0.05)
        out['torch'] = (h[0][0] + f * 8 * sc, h[0][1] - 64 * sc)
        out['torch2'] = (h[1][0] + f * 8 * sc, h[1][1] - 64 * sc)
        for tp in (out['torch'], out['torch2']):
            sk.redfill(flame_poly(tp[0], tp[1] + 4 * sc, 0.6 * sc), a=0.95)
        out['head'] = P(6, -262)
    elif kind == 'torchbearer':
        h = person(stride=0.3, arms=(('f', [(40, -200), (60, -240)]), ('b', [(-14, -196), (-20, -236)])))
        for hand in h:
            sk.add(np.array([hand, (hand[0], hand[1] - 60 * sc)]), w=6 * sc, a=1.0, wob=0.05)
        out['torch'] = (h[0][0], h[0][1] - 64 * sc)
        out['torch2'] = (h[1][0], h[1][1] - 64 * sc)
        for tp in (out['torch'], out['torch2']):
            sk.redfill(flame_poly(tp[0], tp[1] + 4 * sc, 0.6 * sc), a=0.95)
    elif kind == 'proserpina':
        h = person(stride=0.4, hair='long', arms=(('b', [(-30, -240), (-44, -320)]), ('f', [(30, -190), (40, -150)])))
        out['hand_raised'] = h[0]
        out['flowers'] = P(40, -150)
        # flowers spilling from the fold of her tunic
        for j in range(6):
            fx, fy = P(46 + j * 10, -150 + j * 20)
            sk.inkfill(ellpoly(fx, fy, 6 * sc, 6 * sc, 10), a=1.0)
            _incise(sk, ell(fx, fy, 2.5 * sc, 2.5 * sc, over=0), w=1.4, L=L2)
    elif kind == 'proserpina_pick':
        h = person(hair='long', arms=(('f', [(40, -270), (60, -330)]), ('b', [(10, -200), (30, -190)])))
        out['hand'] = h[0]
    elif kind in ('ascalaphus', 'owl'):
        m = 1.0 if kind == 'owl' else min(1.0, max(0.0, k)) if kind == 'ascalaphus' and k < 1 else 0.0
        m = 1.0 if kind == 'owl' else 0.0
        if kind == 'ascalaphus' and 0 < k < 1:
            m = k
        if m < 0.5:
            hump = m * 2
            sk.inkfill(np.array([P(-22, -236 + 60 * hump), P(-16, -248 + 60 * hump), P(-6, -252 + 62 * hump),
                                 P(10, -252 + 66 * hump), P(20, -246 + 70 * hump), P(24, -234 + 70 * hump),
                                 P(26, -96), P(-24, -96)]), a=1.0)
            sk.inkfill(np.array([P(-22, -110), P(24, -110), P(28, -70), P(-26, -70)]), a=1.0)
            _limb(sk, [P(8, -76), P(14, -40), P(20, -4)], 12 * sc)
            _limb(sk, [P(-6, -76), P(-12, -40), P(-20, -4)], 12 * sc)
            _limb(sk, [P(2, -284 + 60 * hump), P(2, -262 + 60 * hump)], 12 * sc)
            _head(sk, *P(6, -298 + 70 * hump), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
            # pointing up at the tree in one straight line from the shoulder (fix round 4, build 10: the level arm
            # beside the upright neck read as a right angle)
            _limb(sk, [P(16, -236 + 60 * hump), P(58, -262 + 50 * hump), P(100 - 20 * hump, -290 + 60 * hump)], 10 * sc)
            out['hand'] = P(100 - 20 * hump, -290 + 60 * hump)
        else:
            g = (m - 0.5) * 2
            ob = ellpoly(*P(0, -110 - 40 * (1 - g)), 46 * sc, 80 * sc, 26)
            sk.inkfill(ob, a=1.0)
            hd = ellpoly(*P(4, -206 - 30 * (1 - g)), 40 * sc, 34 * sc, 20)
            sk.inkfill(hd, a=1.0)
            for d in (-1, 1):
                sk.inkfill(np.array([P(4 + d * 26, -232), P(4 + d * 36, -262), P(4 + d * 12, -238)]), a=1.0)
                _incise(sk, ell(*P(4 + d * 16, -210), 11 * sc, 11 * sc, over=0), w=2.0, L=L2)
            _incise(sk, poly(P(-2, -198), P(4, -186), P(10, -198)), w=1.8, L=L2)
            for j in range(4):
                _incise(sk, arc(*P(0, -140 + j * 22), 30 * sc, 10 * sc, 20, 160, 10), w=1.6, L=L2)
            for d in (-1, 1):
                _limb(sk, [P(d * 14, -36), P(d * 16, -2)], 7 * sc)
            out['head'] = P(4, -206)
    elif kind == 'tree':
        sk.add(smooth(P(0, 0), P(-6, -120), P(10, -220)), w=16 * sc, a=1.0, wob=0.1)
        for (a_, b_) in [((0, -150), (-90, -240)), ((6, -180), (100, -250)), ((8, -210), (-20, -320))]:
            sk.add(quad(P(*a_), P((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 20), P(*b_)), w=9 * sc, a=1.0, wob=0.1)
        rng = np.random.default_rng(4)
        fr_ = []
        crown = []
        m = 18
        for j in range(m):
            t = 2 * math.pi * j / m
            rr = 1 + (0.12 if j % 2 else -0.04)
            crown.append(P(math.cos(t) * 150 * rr, -300 + math.sin(t) * 72 * rr))
        Cr = smooth(*(crown + crown[:3]), n=4)
        sk.inkfill(Cr, a=1.0)
        for j in range(16):
            lx, ly = P(rng.uniform(-120, 120), rng.uniform(-340, -262))
            ang = rng.uniform(-0.8, 0.8)
            _incise(sk, np.array([(lx - 12 * sc * math.cos(ang), ly - 12 * sc * math.sin(ang)), (lx + 12 * sc * math.cos(ang), ly + 12 * sc * math.sin(ang))]), w=1.3, L=L2)
        for j in range(6):
            fx, fy = P(-120 + j * 48 + rng.uniform(-10, 10), -232 + rng.uniform(-6, 16))
            sk.inkfill(ellpoly(fx, fy, 15 * sc, 15 * sc, 16), a=1.0)
            sk.inkfill(np.array([(fx - 5 * sc, fy - 13 * sc), (fx, fy - 22 * sc), (fx + 5 * sc, fy - 13 * sc)]), a=1.0)
            _incise(sk, arc(fx, fy, 10 * sc, 10 * sc, 200, 340, 8), w=1.4, L=L2)
            fr_.append((fx, fy))
        out['fruits'] = fr_
    elif kind == 'dis_consoling':
        # Dis seated, drawing his cloak to the girl's face; she sits beside him, head bowed
        sk.inkfill(np.array([P(-120, -150), P(60, -150), P(60, -130), P(-120, -130)]), a=1.0)
        _limb(sk, [P(-110, -140), P(-110, -4)], 9 * sc)
        _limb(sk, [P(50, -140), P(50, -4)], 9 * sc)
        sk.inkfill(np.array([P(-90, -280), P(-50, -282), P(-30, -150), P(-100, -150)]), a=1.0)
        _limb(sk, [P(-70, -300), P(-70, -282)], 12 * sc)
        _head(sk, *P(-66, -314), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
        cloak = np.array([P(-50, -270), P(20, -240), P(40, -200), P(-20, -160)])
        sk.inkfill(cloak, a=1.0)
        _limb(sk, [P(-40, -260), P(-4, -254), P(28, -258)], 10 * sc)
        sk.inkfill(np.array([P(10, -250), P(46, -252), P(52, -150), P(0, -150)]), a=1.0)
        _limb(sk, [P(30, -268), P(32, -250)], 11 * sc)
        _head(sk, *P(40, -264), sc * 0.95, f=-f, hair='long', L2=L2, female=True)
        sk.inkfill(np.array([P(-20, -150), P(60, -150), P(70, -6), P(-10, -6)]), a=1.0)
        _incise(sk, seg(P(-40, -260), P(20, -236)), w=1.6, L=L2)
    sk.on(Ls)
    return out


def _holed(outer, c, rx, ry, n=48):
    """a polygon covering `outer` (4 corners) with an elliptical hole, joined by a hair-thin slit"""
    E = arc(c[0], c[1], rx, ry, 270, -90, n)          # from the top point round and back to it
    top = (c[0], outer[0][1])
    return np.vstack([[top], outer[1:2], outer[2:3], outer[3:4], outer[0:1], [(c[0] - 0.5, outer[0][1])],
                      [(c[0] - 0.5, c[1] - ry)], E, [(c[0] + 0.5, c[1] - ry)], [(c[0] + 0.5, outer[0][1])]])


def _clip_out(P, inside):
    """the pieces of polyline P that lie outside the region inside(x, y)"""
    out, cur = [], []
    for p in np.asarray(P, float):
        if inside(p[0], p[1]):
            if len(cur) > 1:
                out.append(np.array(cur))
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        out.append(np.array(cur))
    return out


# ###################################################################################################################
# ###################################################################################################################
#  FILM 2 (Ragnarok): the Norse sets S1-S12 and S14 of story-plan section 5c.  (S13, carved stone, is another module.)
#  Same calling convention as film 1's sets above:
#     set_xxx(sk, variant, t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False, **kw)
#  pale=True (or a number 0..1, the line strength; True = 0.42): the "memory, pale line" treatment of insets: lighter,
#  thinner line, washes almost gone, no light.  inset(sk, an, box) shrinks a drawn set into a box, clipped to it (call it right after building that set).
#  Accent ink (sk.red, here mistletoe green) is used ONLY by: the mistletoe (S2 'edge', sprig_items), the risen earth's
#  grass (S7 'new', S9 'daughter', S10 'wood', S11 'rising'/'cliffs'/'meadow'/'slope'/'dusk'); GREENW washes only there.
#  Fire is ochre/umber wash with ink lines (flame_items), never accent.  Night is the umber night of compose(night=...).
#  Layer rule: the set uses layer .. layer+8.  Figures normally go at layer+10 and above.  Where a figure must stand
#  BEHIND a part of the set (the Seeress in her mound, Balder behind Hel's bars), the set says which layer to use
#  (anchor 'behind_layer').
# ###################################################################################################################
from ink2 import at_time, cut, Sketch as _Sketch
from pal import GREENW, EMBER, IRON, GOLDH


def _pale_items(sk, i0, k=True):
    """the pale-line treatment of items i0..: line strength k (True -> 0.42), washes nearly gone, no lights"""
    k = 0.42 if k is True else float(k)
    out = []
    for it in sk.items[i0:]:
        kind = it[0]
        if kind in ('s', 'r'):
            out.append((kind, it[1], it[2] * 0.8, it[3] * k) + tuple(it[4:]))
        elif kind in ('k', 'q'):
            out.append((kind, it[1], it[2] * k * 0.6) + tuple(it[3:]))
        elif kind == 'w':
            if it[2] == GLOW:
                continue
            out.append(('w', it[1], it[2], it[3] * 0.22) + tuple(it[4:]))
        else:
            out.append(it)
    sk.items[i0:] = out


def _clip_seg(p, q, r):
    """Liang-Barsky: the part of segment pq inside rect r = (x0, y0, x1, y1), or None"""
    x0, y0, x1, y1 = r
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return None
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t0 > t1:
        return None
    return (p[0] + dx * t0, p[1] + dy * t0), (p[0] + dx * t1, p[1] + dy * t1), t0 > 0, t1 < 1


def clip_line_rect(P, r):
    """the pieces of polyline P inside rect r"""
    out, cur = [], []
    for k in range(len(P) - 1):
        c = _clip_seg(P[k], P[k + 1], r)
        if c is None:
            if len(cur) > 1:
                out.append(np.array(cur))
            cur = []
            continue
        a, b, cut_a, cut_b = c
        if not cur:
            cur = [a]
        cur.append(b)
        if cut_b:
            out.append(np.array(cur))
            cur = []
    if len(cur) > 1:
        out.append(np.array(cur))
    return out


def clip_poly_rect(P, r):
    """Sutherland-Hodgman: polygon P clipped to rect r, or None"""
    x0, y0, x1, y1 = r
    Q = np.asarray(P, float)
    for sx, sy, lim in ((1, 1, y1), (1, -1, -y0)):
        Q = clip_poly_below(Q * (1, sy), lim * 1.0)
        if Q is None:
            return None
        Q = Q * (1, sy)
    for sx, lim in ((1, x1), (-1, -x0)):
        R_ = clip_poly_below(Q[:, ::-1] * (1, sx), lim * 1.0)
        if R_ is None:
            return None
        Q = (R_ * (1, sx))[:, ::-1]
    return Q


def inset(sk, an, box, frame=True, w_scale=None):
    """shrink the set drawn in an['items'] (world area an['bounds']) into box (x0, y0, x1, y1): geometry is scaled and
    CLIPPED to the box (lines, fills, washes), line widths scaled by s**0.6; frame=True adds a thin ink frame line.
    Use for the pale memory insets (shots 071, 097, 154) with pale=True on the set. Returns box."""
    i0, i1 = an['items']
    bx0, bx1, by0, by1 = an['bounds']
    X0, Y0, X1, Y1 = box
    s = min((X1 - X0) / (bx1 - bx0), (Y1 - Y0) / (by1 - by0))
    ox = X0 + ((X1 - X0) - (bx1 - bx0) * s) / 2
    oy = Y0 + ((Y1 - Y0) - (by1 - by0) * s) / 2
    ws = s ** 0.6 if w_scale is None else w_scale
    r = (X0, Y0, X1, Y1)
    new = []
    for it in sk.items[i0:i1]:
        if it[0] == 't':
            continue
        P = (np.asarray(it[1], float) - (bx0, by0)) * s + (ox, oy)
        if it[0] in ('s', 'r'):
            for q in clip_line_rect(P, r):
                new.append((it[0], q, max(0.7, it[2] * ws)) + tuple(it[3:]))
        else:
            Q = clip_poly_rect(P, r)
            if Q is not None and len(Q) >= 3:
                new.append((it[0], Q) + tuple(it[2:]))
    sk.items[i0:i1] = new
    an['items'] = (i0, i0 + len(new))
    if frame:
        ts = sk.t
        t0 = min((it[-2] for it in new), default=sk.t)
        sk.at(t0)
        Ls = sk.layer
        sk.on(an['layers'][1] + 1)
        sk.add(np.vstack([rect(X0, Y0, X1, Y1), [(X0, Y0)]]), w=1.6, a=0.55, wob=0.3, dur=0.6)
        sk.on(Ls)
        sk.t = ts
    an['inset'] = box
    return box


# =================================================================== Norse helpers: lines, dots, fire, vanishing
def dashed(P, dash=10.0, gap=8.0, phase=0.0):
    """split polyline P into dashes (a list of short polylines)"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return []
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Lt = d[-1]
    out = []
    per = dash + gap
    s = -(phase % per)
    while s < Lt:
        a, b = max(0.0, s), min(Lt, s + dash)
        if b - a > 0.8:
            xs = np.interp(np.concatenate([[a], d[(d > a) & (d < b)], [b]]), d, P[:, 0])
            ys = np.interp(np.concatenate([[a], d[(d > a) & (d < b)], [b]]), d, P[:, 1])
            out.append(np.stack([xs, ys], 1))
        s += per
    return out


def vanish_items(items, u, t_v, d_v):
    """static items -> the dynamic items visible at u while they thin to dotted line and vanish between t_v and
    t_v + d_v (Snorri's hall, shot 056). Before t_v: as drawn; after t_v + d_v: nothing."""
    vis = at_time(items, u)
    f = (u - t_v) / max(1e-6, d_v)
    if f <= 0:
        return vis
    if f >= 1:
        return []
    out = []
    fa = (1 - f) ** 1.4
    for it in vis:
        k = it[0]
        if k in ('s', 'r'):
            dash = 3.0 + 14.0 * (1 - f) ** 2
            gap = 5.0 + 34.0 * f
            for q in dashed(it[1], dash, gap, phase=7.0 * f):
                out.append((k, q, it[2] * (1 - 0.45 * f), it[3] * (0.25 + 0.75 * fa), it[4]))
        elif k in ('k', 'q'):
            out.append((k, it[1], it[2] * fa * fa, it[3]))
        elif k == 'f':
            out.append((k, it[1], it[2] * fa, it[3]))
        elif k == 'w':
            out.append(('w', it[1], it[2], it[3] * fa * fa, it[4]))
        elif k == 't':
            out.append(('t', it[1], it[2] * fa, it[3], it[4]))
    return out


def flame_items(x, y, u, s=1.0, k=1.0, L=FG_LAYER, tongues=3, glow=True, seed=0, a=1.0):
    """Norse fire: flame tongues as an ochre FIRE wash with an EMBER core and a broken ink outline, and a glow that lifts
    the night. Never the accent ink. k = 0..1 strength (0.15: embers). Dynamic items."""
    out = []
    if k <= 0.01:
        return out
    rng = np.random.default_rng(seed)
    if glow:
        out.append(('w', ellpoly(x, y - 34 * s, 190 * s * (0.5 + 0.5 * k), 160 * s * (0.5 + 0.5 * k), 24), GLOW,
                    0.85 * min(1, k * 1.3) * (0.92 + 0.08 * math.sin(u * 11)), L))
    hs = [1.0, 0.72, 0.86, 0.58, 0.66]
    for i in range(tongues):
        off = (i - (tongues - 1) / 2) * 12 * s
        ss_ = s * (0.55 + 0.45 * k) * hs[(i + seed) % len(hs)] * rng.uniform(0.85, 1.05) * 1.25
        P = flame_poly(x + off, y, ss_, u, ph=i * 1.9 + seed, lean=off / (45 * s) + 0.05 * math.sin(u * 2 + i))
        out.append(('w', P, FIRE, 0.75 * a, L))
        c = P.mean(0)
        out.append(('w', (P - c) * 0.55 + (c[0], c[1] + 6 * ss_), EMBER, 0.5 * a, L))
        n = len(P)
        out.append(('s', P[:n // 2 + 2], 1.5 * s ** 0.5, 0.85 * a, L))
        out.append(('s', P[n // 2 + 4: n - 6], 1.2 * s ** 0.5, 0.6 * a, L))
    return out


def flame(sk, x, y, s=1.0, tongues=3, seed=0, glow=0.0):
    """a still flame drawn into the sketch at the cursor (lamps, a hearth seen still): FIRE/EMBER wash, ink line"""
    for it in flame_items(x, y, 0.4 + seed, s=s, tongues=tongues, glow=glow > 0, seed=seed):
        if it[0] == 's':
            ln(sk, it[1], w=it[2], a=it[3], wob=0.2)
        elif it[0] == 'w' and it[2] == GLOW:
            sk.glow(it[1], a=glow)
        elif it[0] == 'w':
            sk.wash(it[1], it[2], it[3], dur=0.5)


def snow_items(x0, x1, y0, y1, u, k=1.0, L=FG_LAYER, n=110, wind=(1.0, 0.35), seed=4, edges=False, a=0.75):
    """driving snow: short slanted strokes streaming with the wind; edges=True: snow driving in from all four edges of
    the frame toward the middle (shot 057). k 0..1 how much."""
    rng = np.random.default_rng(seed)
    out = []
    m = int(n * k)
    W_, H_ = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for i in range(m):
        ph = rng.uniform(0, 1)
        spd = rng.uniform(0.25, 0.5)
        f = (ph + u * spd) % 1.0
        if edges:
            side = i % 4
            r = rng.uniform(0.05, 0.95)
            p0 = [(x0 + W_ * r, y0), (x1, y0 + H_ * r), (x0 + W_ * r, y1), (x0, y0 + H_ * r)][side]
            tgt = (cx + rng.normal(0, W_ * 0.2), cy + rng.normal(0, H_ * 0.2))
            x = p0[0] + (tgt[0] - p0[0]) * f * 0.8
            y = p0[1] + (tgt[1] - p0[1]) * f * 0.8
            dx, dy = (tgt[0] - p0[0]), (tgt[1] - p0[1])
            nn = math.hypot(dx, dy) + 1e-6
            dx, dy = dx / nn, dy / nn
            al = a * math.sin(math.pi * f)
        else:
            x = x0 + (rng.uniform(0, 1) * W_ + u * 260 * spd * wind[0] * 3) % W_
            y = y0 + (rng.uniform(0, 1) * H_ + u * 260 * spd * 3) % H_
            dx, dy = wind[0] * 0.7, 1.0
            nn = math.hypot(dx, dy)
            dx, dy = dx / nn, dy / nn
            al = a * rng.uniform(0.5, 1.0)
        Ls = rng.uniform(8, 22)
        if al > 0.05:
            out.append(('s', np.array([(x, y), (x + dx * Ls, y + dy * Ls)]), rng.uniform(1.3, 2.4), al, L))
    return out


def steam_items(x0, x1, y, u, k=1.0, L=FG_LAYER, n=9, h=200, seed=2):
    """steam where burning land meets the sea: curling pale threads rising from the waterline y"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(int(n * min(1, k) + 0.5)):
        x = rng.uniform(x0, x1)
        ph = rng.uniform(0, 6)
        ys = np.linspace(0, 1, 18)
        hh = h * rng.uniform(0.6, 1.2)
        xs = x + np.sin(ys * 5 - u * 1.6 + ph) * (5 + 26 * ys) + ys * 30
        P = np.stack([xs, y - ys * hh], 1)
        out.append(('s', P, 1.4, 0.5 * k, L))
        out.append(('w', strip(P, 30), SKYW, 0.18 * k, L))
    return out


def _soft_glow(sk, x, y, rx, ry, a=0.6):
    """three stacked glows (soft falloff), on this layer and the next two"""
    L = sk.layer
    for kk, (f, fa) in enumerate([(1.4, 0.35), (1.0, 0.45), (0.6, 0.55)]):
        sk.on(L + kk)
        sk.glow(ellpoly(x, y, rx * f, ry * f, 30), a=1 - (1 - a) ** fa, dur=0.8)
    sk.on(L)


def _gfn(pts):
    """ground function through points [(x, y)] (linear, extended flat)"""
    P = np.asarray(pts, float)
    return lambda x: float(np.interp(x, P[:, 0], P[:, 1]))


def _ground_band(sk, fn, x0, x1, col=UMBERW, wa=0.35, w=4.2, base=1300, n=60, occ=True, a=1.0):
    """the ground: an inked line along fn and its wash down to base"""
    G = np.array([(x, fn(x)) for x in np.linspace(x0, x1, n)])
    body = np.vstack([G, [(x1, base), (x0, base)]])
    if occ:
        sk.occ(body)
    pen(sk, G, w, a)
    if wa > 0:
        wash(sk, body, col, wa)
    return G, body


def _stones(sk, x0, x1, fn, n, s=1.0, dy=(10, 160), seed=None):
    rng = sk.rng
    for _ in range(int(n)):
        x = rng.uniform(x0, x1)
        y = fn(x) + rng.uniform(*dy)
        if y < 1075:
            rock(sk, x, y, rng.uniform(14, 34) * s, rng.uniform(8, 18) * s, a=0.8, wa=0.3, cracks=1, w=1.8)


def _turf_flicks(sk, inside, x0, x1, y0, y1, n, h=14, a=0.45, w=1.1):
    """short upright grass/turf flicks scattered inside a region (inside(x, y) -> bool)"""
    rng = sk.rng
    k = 0
    tries = 0
    while k < n and tries < n * 8:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not inside(x, y):
            continue
        k += 1
        hh = h * rng.uniform(0.6, 1.3)
        lean = rng.uniform(-0.45, 0.45)
        flick(sk, quad((x, y), (x + lean * hh * 0.3, y - hh * 0.6), (x + lean * hh, y - hh)), w=w, a=a)


def _inside_poly(P):
    """point-in-polygon test function for polygon P"""
    P = np.asarray(P, float)
    xs, ys = P[:, 0], P[:, 1]
    xj, yj = np.roll(xs, 1), np.roll(ys, 1)

    def f(x, y):
        c = ((ys > y) != (yj > y)) & (x < (xj - xs) * (y - ys) / (yj - ys + 1e-12) + xs)
        return bool(np.count_nonzero(c) % 2)
    return f


def _plank_rect(sk, x0, y0, x1, y1, col=UMBERW, wa=0.35, w=2.4, grain=2, occ=True, a=1.0):
    """a timber member: outlined rectangle with a little grain"""
    P = rect(x0, y0, x1, y1)
    if occ:
        sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=w, a=a)
    rng = sk.rng
    vert = (y1 - y0) > (x1 - x0)
    for _ in range(grain):
        if vert:
            gx = rng.uniform(x0 + 3, x1 - 3)
            ya, yb = sorted(rng.uniform(y0, y1, 2))
            if yb - ya > 20:
                flick(sk, seg((gx, ya), (gx + rng.uniform(-2, 2), yb)), w=0.9, a=0.4 * a)
        else:
            gy = rng.uniform(y0 + 3, y1 - 3)
            xa, xb = sorted(rng.uniform(x0, x1, 2))
            if xb - xa > 20:
                flick(sk, seg((xa, gy), (xb, gy + rng.uniform(-2, 2))), w=0.9, a=0.4 * a)
    if wa > 0:
        wash(sk, P, col, wa)
    return P


# =================================================================== S1 the grave at Hel's eastern door
def _hel_gate(sk, gx, gy, s=1.0, bars=9, a=1.0, open_dark=True, wall=None):
    """Hel's gate: two massive rough stone posts and a lintel, a grate of iron bars with crossbars and blunt spikes,
    darkness behind. (gx, gy) = middle of the threshold. wall=(x0, x1, ytop) adds a dark stone wall either side.
    Returns dict(opening=(x0, y0, x1, y1), top=y)."""
    rng = sk.rng
    hw, hh = 150 * s, 430 * s
    pw = 62 * s
    ox0, ox1, oy0 = gx - hw, gx + hw, gy - hh
    L = sk.layer
    if wall:
        wx0, wx1, wtop = wall
        xs = np.linspace(wx0, wx1, 40)
        top = np.array([(x, wtop + 14 * math.sin(x / 90.0) + rng.uniform(-6, 6)) for x in xs])
        body = np.vstack([top, [(wx1, gy + 4), (wx0, gy + 4)]])
        sk.occ(body)
        pen(sk, top, 3.4 * s ** 0.5, a * 0.9)
        inside = _inside_poly(body)
        rockface(sk, lambda x, y: inside(x, y) and y > wtop + 30 * s, wx0, wx1, wtop + 30 * s, gy - 10,
                 cell=110 * s, a=0.55 * a, seed=int(rng.integers(0, 999)),
                 avoid=lambda x, y: ox0 - pw * 1.6 < x < ox1 + pw * 1.6)
        wash(sk, body, DARK, 0.42)
        wash(sk, body, STONE, 0.2, k=1)
    # the darkness behind the bars
    op = rect(ox0, oy0, ox1, gy)
    sk.occ(op)
    if open_dark:
        wash(sk, op, DARK, 0.85, k=2)
        sk.inkfill(op, a=0.42, dur=0.8)
    sk.on(L + 1)
    # posts and lintel
    for side in (-1, 1):
        px = gx + side * (hw + pw / 2)
        P = smooth((px - pw / 2 - 4 * s, gy), (px - pw / 2 + 3 * s, gy - hh * 0.5), (px - pw / 2, oy0 - 50 * s))
        Q = smooth((px + pw / 2 + 4 * s, gy), (px + pw / 2 - 2 * s, gy - hh * 0.5), (px + pw / 2 + 2 * s, oy0 - 50 * s))
        body = np.vstack([P, Q[::-1]])
        sk.occ(body)
        pen(sk, P, 4.0 * s ** 0.5, a)
        pen(sk, Q, 4.0 * s ** 0.5, a)
        for j in range(4):
            yy = gy - hh * (0.15 + 0.22 * j) + rng.uniform(-10, 10) * s
            flick(sk, seg((px - pw / 2, yy), (px + pw / 2, yy + rng.uniform(-6, 6) * s)), w=1.4, a=0.6 * a)
        hatch_lines(sk, rect(px + pw * 0.1, oy0 - 40 * s, px + pw / 2, gy), ang=70, sp=7, w=1.0, a=0.4 * a, total=0.2)
        wash(sk, body, STONE, 0.4)
        wash(sk, body, UMBERW, 0.18, k=1)
    lin = smooth((ox0 - pw * 1.3, oy0 - 30 * s), (gx, oy0 - 44 * s), (ox1 + pw * 1.3, oy0 - 26 * s))
    lin2 = lin + (0, -64 * s)
    body = np.vstack([lin, lin2[::-1]])
    sk.occ(body)
    pen(sk, lin, 4.0 * s ** 0.5, a)
    pen(sk, lin2, 4.4 * s ** 0.5, a)
    ln(sk, seg(lin[0], lin2[0]), w=2.4, a=a)
    ln(sk, seg(lin[-1], lin2[-1]), w=2.4, a=a)
    wash(sk, body, STONE, 0.42)
    hatch_lines(sk, np.vstack([lin, (lin + (0, -18 * s))[::-1]]), ang=10, sp=6, w=1.0, a=0.4 * a, total=0.2)
    # the grate: iron bars (lighter than the dark behind them)
    sk.on(L + 2)
    bw = 13 * s
    for i in range(bars):
        bx = ox0 + (i + 0.5) * (2 * hw) / bars
        P = rect(bx - bw / 2, oy0 + 6 * s, bx + bw / 2, gy)
        sk.occ(P)
        ln(sk, seg((bx - bw / 2, oy0 + 8 * s), (bx - bw / 2, gy)), w=1.8, a=a)
        ln(sk, seg((bx + bw / 2, oy0 + 8 * s), (bx + bw / 2, gy)), w=1.8, a=a)
        tip = np.array([(bx - bw * 0.9, oy0 + 12 * s), (bx, oy0 - 14 * s), (bx + bw * 0.9, oy0 + 12 * s)])
        sk.occ(tip)
        ln(sk, tip, w=1.8, a=a)
        wash(sk, np.vstack([P, tip]), IRON, 0.55)
    for yy in (oy0 + hh * 0.18, gy - hh * 0.3):
        P = rect(ox0, yy - 9 * s, ox1, yy + 9 * s)
        sk.occ(P)
        ln(sk, seg((ox0, yy - 9 * s), (ox1, yy - 9 * s)), w=2.0, a=a)
        ln(sk, seg((ox0, yy + 9 * s), (ox1, yy + 9 * s)), w=2.0, a=a)
        wash(sk, P, IRON, 0.6)
        for i in range(bars):
            bx = ox0 + (i + 0.5) * (2 * hw) / bars
            sk.inkfill(ellpoly(bx, yy, 3.2 * s, 3.2 * s, 8), a=0.8 * a, dur=0.1)
    sk.on(L)
    return dict(opening=(ox0, oy0, ox1, gy), top=oy0 - 110 * s)


def _mound(sk, mx, my, rw, h, s=1.0, a=1.0, kerb=True):
    """a low, long grave mound: a soft bell outline, a rounded base, turf flicks, shade on the right, kerb stones.
    Returns (top polyline, body polygon)."""
    xs = np.linspace(mx - rw, mx + rw, 60)
    top = np.array([(x, my - h * max(0.0, 1 - ((x - mx) / rw) ** 2) ** 0.75) for x in xs])
    base = np.array([(x, my + 22 * s * max(0.0, 1 - ((x - mx) / rw) ** 2) ** 0.5) for x in xs])
    body = np.vstack([top, base[::-1]])
    sk.occ(body)
    pen(sk, top, 4.6 * s ** 0.5, a)
    ln(sk, base, w=2.0 * s ** 0.5, a=0.55 * a)
    inside = _inside_poly(body)
    _turf_flicks(sk, lambda x, y: inside(x, y) and inside(x, y - 10 * s), mx - rw, mx + rw, my - h, my + 20 * s,
                 n=int(80 * s ** 1.4), h=13 * s ** 0.8, a=0.5 * a, w=1.2)
    # turf seams: a few long contour strokes across the mound
    for f in (0.35, 0.62):
        C = np.array([(x, (1 - f) * np.interp(x, top[:, 0], top[:, 1]) + f * np.interp(x, base[:, 0], base[:, 1]))
                      for x in np.linspace(mx - rw * 0.75, mx + rw * 0.7, 30)])
        for q in dashed(C, 70 * s, 50 * s, phase=sk.rng.uniform(0, 80)):
            flick(sk, q, w=1.1, a=0.35 * a)
    sh = np.vstack([top[top[:, 0] > mx + rw * 0.15], [(mx + rw, my + 4), (mx + rw * 0.2, my + 16 * s)]])
    hatch_lines(sk, sh, ang=62, sp=8, w=1.0, a=0.38 * a, total=0.25)
    wash(sk, body, UMBERW, 0.42)
    wash(sk, body, OLIVE, 0.16, k=1)
    if kerb:
        rng = sk.rng
        for x in np.linspace(mx - rw * 0.92, mx + rw * 0.92, 9):
            y = float(np.interp(x, base[:, 0], base[:, 1])) + 6 * s
            rock(sk, x + rng.uniform(-10, 10) * s, y, rng.uniform(18, 28) * s, rng.uniform(10, 16) * s, a=0.85 * a,
                 wa=0.32, cracks=1, w=1.8)
    return top, body


def set_grave(sk, variant='night', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=201, **kw):
    """S1 the grave at Hel's eastern door: a low grave mound on bare ground before a dark stone wall with Hel's barred
    gate; umber night (~0.76), a few stars, no colour.
    variants: 'night' (wide: the opening frame; rider comes in from the right), 'close' (the mound big across the
              bottom, the gate's posts and bars upper left: Odin over the mound, the turf lifting, the Seeress close)
    anchors: mound (x, y) top of the mound where the Seeress rises; mound_top (polyline); behind_layer (put the
             Seeress on THIS layer: the mound, on layer+8, hides her below the turf line); odin (x, y) where Odin
             stands (left of the mound); horse (x, y) where Sleipnir waits; rider_in (x, y) entry point at the right
             edge; gate (x, y) threshold middle; gate_opening (x0, y0, x1, y1); ground(x); night; glows
             dyn: turf(u, k)  torn turf lifting at the top of the mound (k 0..1 open; reverse it to close)"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    close = variant == 'close'
    R.L(0)
    stars(sk, x0 - 60, x1 + 60, 30, 380, n=int(W / 55), a=0.55, seed=seed)
    if not close:
        ridge(sk, [(x0 - 100, 560), (x0 + W * 0.2, 520), (x0 + W * 0.45, 545), (x0 + W * 0.7, 505), (x1 + 100, 540)],
              DARK, 0.3, w=2.6, base=900, shade=0.25, a=0.7)
    R.L(1)
    if close:
        gx, gy, gs = x0 + W * 0.2, 690, 1.25
        wall = (x0 - 120, x1 + 120, 330)
    else:
        gx, gy, gs = x0 + W * 0.33, 700, 0.88
        wall = (x0 - 120, x1 + 120, 400)
    G = _hel_gate(sk, gx, gy, gs, wall=wall)
    R.L(4)
    if close:
        def ground(x):
            return 990 + 18 * math.sin((x - x0) / 260.0)
        gpts = lambda x: 700 + 6 * math.sin(x / 150.0)
    else:
        def ground(x):
            return 905 + 14 * math.sin((x - x0) / 230.0)
        gpts = lambda x: 705 + 6 * math.sin(x / 150.0)
    _ground_band(sk, gpts, x0 - 120, x1 + 120, col=UMBERW, wa=0.38, w=3.2)
    _turf_flicks(sk, lambda x, y: True, x0 - 60, x1 + 60, 740, 1075, n=W / 30, h=18, a=0.5)
    for _ in range(int(W / 130)):
        x = rng.uniform(x0, x1)
        y = rng.uniform(760, 1060)
        rock(sk, x, y, rng.uniform(10, 26) * (y / 900), rng.uniform(6, 13) * (y / 900), a=0.7, wa=0.3, cracks=0, w=1.5)
    # the mound (on layer+8, so a figure on layer+6 rises out of it)
    R.L(8)
    if close:
        mx, my, rw, h, ms = x0 + W * 0.56, 1040, W * 0.42, 330, 1.7
    else:
        mx, my, rw, h, ms = x0 + W * 0.53, 905, 330, 132, 1.0
    top, body = _mound(sk, mx, my, rw, h, s=ms)
    R.L(5)
    _soft_glow(sk, mx, my - h * 1.4, rw * 1.1, h * 2.6, a=0.42)
    an.update(mound=(mx, my - h), mound_top=top, mound_body=body, behind_layer=layer + 6,
              odin=(mx - rw - 120 * ms, ground(mx - rw - 120 * ms)) if not close else (mx - rw * 0.78, ground(mx - rw * 0.78)),
              horse=(mx + rw + 260, ground(mx + rw + 260)), rider_in=(x1 + 250, ground(x1)),
              gate=(gx, gy), gate_opening=G['opening'], ground=ground, night=0.76,
              glows=[(mx, my - h * 1.4, rw * 1.2)], bounds=(x0, x1, 0, 1080))

    def turf(u, k=1.0, L=layer + 9):
        """the turf torn open at the top of the mound: a dark gash and clods heaved up round its rim"""
        out = []
        if k <= 0.01:
            return out
        r = np.random.default_rng(seed)
        cx = mx
        cy = float(np.interp(cx, top[:, 0], top[:, 1]))
        gw = 95 * ms * k
        gash = np.vstack([arc(cx, cy + 4 * ms, gw, 9 * ms * k + 1, 180, 360, 16), arc(cx, cy + 4 * ms, gw, 15 * ms * k + 1, 0, 180, 16)])
        out.append(('w', gash, DARK, 0.85, L))
        out.append(('k', gash, 0.45, L))
        out.append(('s', gash[:16], 1.6 * ms ** 0.5, 0.9, L))
        for i in range(8):
            f = (i + 0.5) / 8 * 2 - 1
            px = cx + f * gw * 1.25
            py = float(np.interp(px, top[:, 0], top[:, 1])) + 6 * ms
            lift = k * 12 * ms * (1 - abs(f) * 0.5) * r.uniform(0.6, 1.2)
            rr = r.uniform(13, 20) * ms
            pts = [(math.cos(t) * rr * r.uniform(0.75, 1.15), math.sin(t) * rr * 0.55 * r.uniform(0.75, 1.15))
                   for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
            cl = rot(np.array(pts), (0, 0), f * 0.7 * k) + (px + f * 22 * ms * k, py - lift)
            out.append(('f', cl, 1.0, L))
            out.append(('w', cl, UMBERW, 0.6, L))
            out.append(('s', np.vstack([cl, cl[:1]]), 1.5 * ms ** 0.5, 0.9, L))
            top_pts = cl[cl[:, 1] < cl[:, 1].mean()]
            for q in top_pts[:3]:
                out.append(('s', np.array([q, q + (r.uniform(-5, 5), -10 * ms)]), 1.0, 0.65, L))
        return out
    an['dyn'] = {'turf': turf}
    return R.finish(an)


# =================================================================== S2 the assembly field of the gods
def sprig_geom(x, y, s=1.0, ang=0.0, hanging=True):
    """the mistletoe sprig as geometry: (stems [polylines], leaves [polys], berries [(x, y, r)]).
    (x, y) = where it is held / attached; hanging=True it hangs down from there, else it points along ang"""
    stems, leaves, berries = [], [], []
    rng = np.random.default_rng(13)

    def branch(p, d, L, depth):
        q = (p[0] + math.cos(d) * L, p[1] + math.sin(d) * L)
        mid = ((p[0] + q[0]) / 2 + math.cos(d + 1.57) * L * 0.08, (p[1] + q[1]) / 2 + math.sin(d + 1.57) * L * 0.08)
        stems.append(quad(p, mid, q, 8))
        if depth == 0:
            for side in (-1, 1):
                dd = d + side * 0.55
                ll = 46 * s * rng.uniform(0.85, 1.1)
                c = (q[0] + math.cos(dd) * ll * 0.5, q[1] + math.sin(dd) * ll * 0.5)
                leaf = rot(ellpoly(0, 0, ll * 0.5, ll * 0.15, 14), (0, 0), dd) + c
                leaves.append(leaf)
            berries.append((q[0], q[1], 5.0 * s))
            return
        for side in (-1, 1):
            branch(q, d + side * 0.48 + rng.uniform(-0.1, 0.1), L * 0.78, depth - 1)
        berries.append((q[0] + 3 * s, q[1] + 2 * s, 4.5 * s))
    d0 = math.pi / 2 + ang if hanging else ang
    branch((x, y), d0, 52 * s, 2)
    return stems, leaves, berries


def sprig_items(x, y, s=1.0, ang=0.0, L=FG_LAYER, a=1.0, hanging=True):
    """the mistletoe sprig (THE accent: stems and leaf outlines in accent ink, a thin accent fill on the leaves,
    berries as paper dots ringed in accent) as dynamic items, to move it: the hand pulls it (shot 026), it lies in Hod's
    palm (028), it flies (029: draw a single accent line instead)"""
    stems, leaves, berries = sprig_geom(x, y, s, ang, hanging)
    out = []
    for P in stems:
        out.append(('r', P, 2.6 * s ** 0.5, a, L))
    for Pl in leaves:
        out.append(('q', Pl, 0.32 * a, L))
        out.append(('r', np.vstack([Pl, Pl[:1]]), 1.5 * s ** 0.5, a, L))
    for bx, by, r in berries:
        out.append(('f', ellpoly(bx, by, r, r, 10), a, L))
        out.append(('r', ell(bx, by, r, r, 0, 20), 1.2, a, L))
    return out


def mistletoe(sk, x, y, s=1.0, ang=0.0, hanging=True):
    """draw the sprig into the sketch at the cursor (static)"""
    for it in sprig_items(x, y, s, ang, L=sk.layer, hanging=hanging):
        if it[0] == 'r':
            sk.red(it[1], w=it[2], a=it[3], wob=0.15)
        elif it[0] == 'q':
            sk.redfill(it[1], a=it[2], dur=0.5)
        elif it[0] == 'f':
            sk.occ(it[1], dur=0.1)


def oak(sk, x, y, h=520, a=1.0, wa=0.36, f=1, seed=None, bare=False):
    """an old oak: a short massive trunk, thick crooked limbs spreading wide, a broad crown of lobed leaf masses
    (olive-grey wash, never green). (x, y) = foot of the trunk. bare=True: winter limbs only.
    Returns dict(crown=(cx, cy, rx, ry), limbs=[end points])"""
    rng = np.random.default_rng(seed if seed is not None else int(sk.rng.integers(0, 9999)))
    s = h / 520.0
    tw = 46 * s
    trunk_top = (x + f * 10 * s, y - h * 0.42)
    Lp = smooth((x - tw * 1.5, y), (x - tw * 0.95, y - h * 0.12), (x - tw * 0.9, y - h * 0.3), (trunk_top[0] - tw * 0.8, trunk_top[1]))
    Rp = smooth((x + tw * 1.6, y), (x + tw * 1.0, y - h * 0.1), (x + tw * 0.85, y - h * 0.32), (trunk_top[0] + tw * 0.8, trunk_top[1]))
    body = np.vstack([Lp, Rp[::-1]])
    ends = []
    limbs = []
    for k, (dx, dy) in enumerate([(-1.0, -0.55), (-0.55, -1.0), (0.1, -1.1), (0.6, -0.9), (1.05, -0.5)]):
        dx *= f
        Lk = h * rng.uniform(0.4, 0.55)
        p0 = (trunk_top[0] + dx * tw * 0.4, trunk_top[1] + 10 * s)
        p2 = (p0[0] + dx * Lk * 0.75, p0[1] + dy * Lk * 0.75)
        p1 = ((p0[0] + p2[0]) / 2 + rng.uniform(-30, 30) * s, (p0[1] + p2[1]) / 2 + rng.uniform(-20, 30) * s)
        C = quad(p0, p1, p2, 14)
        wk = tw * 0.55 * (1 - 0.25 * abs(dx))
        limbs.append((C, wk))
        ends.append(p2)
    # limbs in front of the back of the crown, under the front masses: drawn after for clarity of the fork
    for C, wk in limbs:
        P1 = C + strip_offset(C, wk / 2)
        P2 = C - strip_offset(C, wk / 2) * 0.9
        poly_ = np.vstack([P1, P2[::-1]])
        if bare:
            sk.occ(poly_)
            pen(sk, P1, 2.6, a)
            pen(sk, P2, 2.2, a)
            wash(sk, poly_, UMBERW, wa)
            for j in range(3):
                q0 = C[int(len(C) * rng.uniform(0.4, 0.95))]
                d = rng.uniform(-2.6, -0.5)
                q1 = (q0[0] + math.cos(d) * 60 * s, q0[1] + math.sin(d) * 60 * s)
                ln(sk, quad(q0, ((q0[0] + q1[0]) / 2 + 6, (q0[1] + q1[1]) / 2), q1, 6), w=1.4, a=a)
        else:
            vis = C
            P1 = vis + strip_offset(vis, wk / 2)
            P2 = vis - strip_offset(vis, wk / 2) * 0.9
            sk.occ(np.vstack([P1, P2[::-1]]))
            pen(sk, P1, 2.4, a)
            pen(sk, P2, 2.0, a)
            wash(sk, np.vstack([P1, P2[::-1]]), UMBERW, wa)
    sk.occ(body)
    pen(sk, Lp, 4.2 * s ** 0.4, a)
    pen(sk, Rp, 4.2 * s ** 0.4, a)
    for j in range(7):      # bark: long broken furrows
        fx = x + rng.uniform(-0.7, 0.7) * tw
        fy0 = y - rng.uniform(0.02, 0.2) * h
        P = smooth((fx, fy0), (fx + rng.uniform(-6, 6), fy0 - h * 0.08), (fx + rng.uniform(-8, 8), fy0 - h * rng.uniform(0.12, 0.2)))
        flick(sk, P, w=1.2, a=0.55 * a)
    hatch_lines(sk, np.vstack([Rp, [(x + tw * 0.2, trunk_top[1]), (x + tw * 0.3, y)]]), ang=72, sp=6, w=1.0, a=0.45 * a, total=0.2)
    wash(sk, body, UMBERW, wa + 0.08)
    # roots flaring into the ground
    for d in (-1, 1):
        ln(sk, quad((x + d * tw * 1.4, y - 6 * s), (x + d * tw * 2.0, y), (x + d * tw * 2.6, y + 6 * s)), w=2.2, a=a)
    crown = None
    if not bare:
        cx, cy = trunk_top[0], y - h * 0.72
        rx, ry = h * 0.62, h * 0.33
        crown = (cx, cy, rx, ry)
        # lobed leaf masses, back ones first
        blobs = []
        for i in range(14):
            t = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.2, 0.85)
            bx, by = cx + math.cos(t) * rx * r, cy + math.sin(t) * ry * r * 0.9
            br = h * rng.uniform(0.13, 0.2)
            blobs.append((by, bx, br))
        blobs.sort()
        L0_ = sk.layer
        for ib, (by, bx, br) in enumerate(blobs):
            sk.on(L0_ + 0.05 + 0.02 * ib)
            n = 9
            pts = []
            for j in range(n):
                tt = 2 * math.pi * j / n
                rr = br * (1 + 0.12 * math.sin(j * 2.3 + bx))
                pts.append((bx + math.cos(tt) * rr, by + math.sin(tt) * rr * 0.72))
            # scalloped outline: small arcs between points
            sc_ = []
            for j in range(n):
                p, q = np.array(pts[j]), np.array(pts[(j + 1) % n])
                m = (p + q) / 2
                o = m + (m - (bx, by)) * 0.22
                sc_.append(quad(p, o, q, 6)[:-1])
            Q = np.vstack(sc_ + [sc_[0][:1]])
            sk.occ(Q)
            top_part = Q[(Q[:, 1] < by + br * 0.25)]
            ln(sk, Q[: int(len(Q) * 0.62)], w=2.0, a=a, wob=0.5)
            ln(sk, Q[int(len(Q) * 0.7):], w=1.3, a=0.6 * a, wob=0.5)
            for _ in range(3):
                lx, ly = bx + rng.uniform(-0.5, 0.5) * br, by + rng.uniform(-0.3, 0.4) * br
                flick(sk, arc(lx, ly, 7 * s, 5 * s, 200, 340, 6), w=1.0, a=0.5 * a)
            wash(sk, Q, OLIVE, wa)
            wash(sk, np.vstack([Q[Q[:, 1] > by], [(bx, by)]]), UMBERW, wa * 0.5, k=1)
        sk.on(L0_)
    return dict(crown=crown, limbs=ends, top=trunk_top)


def strip_offset(C, d):
    """normal offsets of length d along polyline C"""
    C = np.asarray(C, float)
    g = np.gradient(C, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], 1)
    n /= np.maximum(1e-9, np.hypot(n[:, 0], n[:, 1]))[:, None]
    return n * d


def ve_post(sk, x, y, h=420, a=1.0, wa=0.4):
    """a sanctuary post: a tall squared timber post with a rounded cap, carved bands (chevrons, a simple
    interlace of two lines), a little lean. (x, y) = its foot. No face, no runes."""
    s = h / 420.0
    w2 = 26 * s
    P = np.array([(x - w2, y), (x - w2 * 0.85, y - h), (x + w2 * 0.85, y - h), (x + w2, y)])
    sk.occ(P)
    pen(sk, seg(P[0], P[1]), 3.2 * s ** 0.5, a)
    pen(sk, seg(P[3], P[2]), 3.2 * s ** 0.5, a)
    cap = np.vstack([arc(x, y - h, w2 * 1.15, w2 * 1.0, 180, 360, 14), [(x + w2 * 1.15, y - h + 10 * s), (x - w2 * 1.15, y - h + 10 * s)]])
    sk.occ(cap)
    ln(sk, np.vstack([cap, cap[:1]]), w=2.4 * s ** 0.5, a=a)
    # bands
    for yb, kind in ((y - h * 0.86, 'chev'), (y - h * 0.62, 'knot'), (y - h * 0.3, 'chev')):
        hb = 34 * s
        ww = w2 * 0.9
        ln(sk, seg((x - ww, yb - hb / 2), (x + ww, yb - hb / 2)), w=1.4, a=a)
        ln(sk, seg((x - ww, yb + hb / 2), (x + ww, yb + hb / 2)), w=1.4, a=a)
        if kind == 'chev':
            Z = [(x - ww + 2 * ww * j / 4, yb + (hb * 0.3 if j % 2 else -hb * 0.3)) for j in range(5)]
            flick(sk, np.array(Z), w=1.2, a=0.85 * a)
        else:
            xs = np.linspace(x - ww, x + ww, 30)
            flick(sk, np.stack([xs, yb + hb * 0.3 * np.sin((xs - x) / ww * math.pi * 1.5)], 1), w=1.2, a=0.85 * a)
            flick(sk, np.stack([xs, yb - hb * 0.3 * np.sin((xs - x) / ww * math.pi * 1.5)], 1), w=1.2, a=0.85 * a)
    hatch_lines(sk, np.array([(x + w2 * 0.35, y), (x + w2 * 0.3, y - h), (x + w2 * 0.85, y - h), (x + w2, y)]), ang=80,
                sp=6, w=1.0, a=0.4 * a, total=0.15)
    wash(sk, np.vstack([P, cap]), UMBERW, wa)
    wash(sk, P, OCHRE, 0.15, k=1)


def set_field(sk, variant='ring', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=211, mistletoe_on=False, **kw):
    """S2 the gods' assembly field: a flat field of dry grass under a wide day sky, a judgement ring of low standing
    stones, four carved sanctuary posts at the corners, an old oak at the field edge. Day (night 0).
    variants: 'ring' (mid shot of the ring; near posts at the frame edges, the oak at the right edge),
              'wide' (pulled back: the whole ring small, all four posts, the oak whole),
              'edge' (close on an oak branch with the mistletoe sprig hanging from it: the film's FIRST GREEN; pass
                      sprig=False to leave the sprig to sprig_items for the hand that pulls it)
    mistletoe_on=True (ring/wide): a tiny accent tuft in the oak's crown (only from p13 on).
    anchors: ring (cx, cy, rx, ry) the ring ellipse on the ground; ring_pt(theta) -> (x, y) a stand point on the ring
             (theta 0 = right, 90 = near side); centre (x, y); posts [(x, y)] feet; oak (x, y) foot; hod (x, y) a
             spot outside the ring; sprig (x, y) attachment point (edge); ground(x); night 0"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'edge':
        return _field_edge(sk, R, x0, W, an, kw.get('sprig', True))
    wide = variant == 'wide'
    hor = 470 if wide else 520
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, hor, SKYW, 0.55)
    cloud(sk, x0 + W * 0.2, 170, s=0.9, a=0.6)
    cloud(sk, x0 + W * 0.66, 120, s=0.7, a=0.5, flip=-1)
    ridge(sk, [(x0 - 100, hor + 6), (x0 + W * 0.18, hor - 40), (x0 + W * 0.42, hor - 12), (x0 + W * 0.62, hor - 52),
               (x0 + W * 0.85, hor - 20), (x1 + 100, hor - 34)], OLIVE, 0.3, w=2.6, base=hor + 40, shade=0.3, a=0.75)
    R.L(1)
    gfn = lambda x: hor + 4 * math.sin(x / 210.0)
    G, gbody = _ground_band(sk, gfn, x0 - 120, x1 + 120, col=OCHRE, wa=0.22, w=3.0)
    band_wash(sk, x0 - 120, x1 + 120, hor, 1080, UMBERW, 0.18, n=3)
    _turf_flicks(sk, lambda x, y: True, x0 - 60, x1 + 60, hor + 30, 1075, n=W / 16, h=16, a=0.42)
    for yy in np.linspace(hor + 60, 1060, 7):
        for q in dashed(np.array([(x0 - 50, yy), (x1 + 50, yy + rng.uniform(-6, 6))]), rng.uniform(40, 90), rng.uniform(60, 160), rng.uniform(0, 100)):
            flick(sk, q, w=1.0, a=0.25)
    cx = x0 + W * 0.48
    if wide:
        cy, rx, ry = 700, 330, 70
        posts = [(cx - 470, 585, 130), (cx + 470, 585, 130), (cx - 680, 930, 290), (cx + 700, 930, 290)]
        oakp = (x0 + W * 0.86, 640, 420)
    else:
        cy, rx, ry = 790, 560, 125
        posts = [(cx - 700, 600, 190), (cx + 700, 600, 190), (x0 + W * 0.04, 1060, 600), (x0 + W * 0.97, 1060, 600)]
        oakp = (x1 - 30, 612, 640)
    # the oak at the field edge (behind)
    R.L(2)
    O = oak(sk, oakp[0], oakp[1], h=oakp[2], seed=seed + 3)
    if mistletoe_on and O['crown']:
        ccx, ccy, crx, cry = O['crown']
        mistletoe(sk, ccx - crx * 0.35, ccy + cry * 0.2, s=0.35 * oakp[2] / 520)
    # far posts
    R.L(3)
    for px, py, ph in posts[:2]:
        ve_post(sk, px, py, h=ph)
    # the ring: a trodden circle and low standing stones, far half first
    R.L(4)
    ring = ell(cx, cy, rx, ry, 0, 4)
    for q in dashed(ring, 26, 16):
        flick(sk, q, w=1.2, a=0.4)
    wash(sk, ellpoly(cx, cy, rx, ry, 60), OCHRE, 0.12, k=2)
    n = 22
    order = sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n))
    for i in order:
        t = 2 * math.pi * i / n + 0.07
        sx, sy = cx + math.cos(t) * rx, cy + math.sin(t) * ry
        sc_ = 0.55 + 0.45 * (sy - (cy - ry)) / (2 * ry)
        if wide:
            sc_ *= 0.6
        sw, sh_ = rng.uniform(16, 24) * sc_, rng.uniform(30, 52) * sc_
        if math.sin(t) > 0:
            R.L(6)
        tl = rng.uniform(-0.35, 0.35)
        Pst = poly((sx - sw, sy + 4), (sx - sw * 1.08, sy - sh_ * (0.55 + tl * 0.5)), (sx - sw * 0.45, sy - sh_ * (1 + tl * 0.3)),
                   (sx + sw * 0.35, sy - sh_ * (1 - tl * 0.4)), (sx + sw * 1.0, sy - sh_ * (0.45 - tl * 0.3)), (sx + sw * 0.95, sy + 4))
        sk.occ(np.vstack([Pst, [(sx, sy + 6)]]))
        ln(sk, Pst, w=2.0, a=0.9)
        flick(sk, seg((sx + sw * 0.2, sy - sh_ * 0.8), (sx + sw * 0.5, sy)), w=1.0, a=0.4)
        wash(sk, Pst, STONE, 0.4)
        wash(sk, ellpoly(sx + sw * 0.6, sy + 3, sw * 1.2, 4 * sc_ + 2, 10), UMBERW, 0.2)
    # near posts
    R.L(7)
    for px, py, ph in posts[2:]:
        ve_post(sk, px, py, h=ph)

    def ground(x):
        return gfn(x) + (cy - hor)

    def ring_pt(theta):
        t = math.radians(theta)
        return (cx + math.cos(t) * rx * 0.82, cy + math.sin(t) * ry * 0.82)
    an.update(ring=(cx, cy, rx, ry), ring_pt=ring_pt, centre=(cx, cy), posts=[(p[0], p[1]) for p in posts],
              oak=(oakp[0], oakp[1]), hod=(cx - rx - 260 if not wide else cx - rx - 160, cy + 40), ground=ground,
              horizon=hor, night=0.0, bounds=(x0, x1, 0, 1080))
    return R.finish(an)


def _field_edge(sk, R, x0, W, an, sprig=True):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, 820, SKYW, 0.6)
    R.L(1)
    _ground_band(sk, lambda x: 860 + 5 * math.sin(x / 150), x0 - 100, x1 + 100, col=OCHRE, wa=0.16, w=2.0, a=0.55)
    _turf_flicks(sk, lambda x, y: True, x0 - 60, x1 + 60, 880, 1075, n=W / 25, h=12, a=0.35)
    # two far sanctuary posts and the ring, small, out of focus (light line)
    for px in (x0 + W * 0.18, x0 + W * 0.42):
        ve_post(sk, px, 875, h=120, a=0.55, wa=0.2)
    R.L(3)
    # the branch: from the upper right, a thick crooked limb with twigs and a few oak leaves
    br = smooth((x1 + 80, 120), (x0 + W * 0.78, 230), (x0 + W * 0.62, 300), (x0 + W * 0.46, 330), (x0 + W * 0.3, 300),
                (x0 + W * 0.16, 330))
    widths = np.linspace(70, 16, len(br))
    off = strip_offset(br, 1.0) * widths[:, None] / 2
    P1, P2 = br + off, br - off
    body = np.vstack([P1, P2[::-1]])
    sk.occ(body)
    pen(sk, P1, 4.4)
    pen(sk, P2, 3.6)
    for j in range(10):
        k = int(rng.uniform(0.05, 0.6) * len(br))
        p = br[k]
        flick(sk, smooth(p + (rng.uniform(-20, 20), -widths[k] * 0.2), p + (rng.uniform(20, 60), rng.uniform(-8, 8)),
                         p + (rng.uniform(70, 130), rng.uniform(-6, 10))), w=1.2, a=0.55)
    hatch_lines(sk, np.vstack([br, P1[::-1]]), ang=20, sp=7, w=1.0, a=0.4, total=0.2)
    wash(sk, body, UMBERW, 0.45)
    twigs = []
    for k_ in (0.35, 0.55, 0.78, 0.92):
        p = br[int(k_ * (len(br) - 1))]
        d = rng.uniform(-2.4, -0.6) if k_ < 0.9 else rng.uniform(2.4, 3.4)
        q = (p[0] + math.cos(d) * 120, p[1] + math.sin(d) * 120)
        C = quad(p, ((p[0] + q[0]) / 2 + 15, (p[1] + q[1]) / 2 - 10), q, 10)
        pen(sk, C, 3.0)
        twigs.append(q)
    for q in twigs:
        for j in range(3):
            c = (q[0] + rng.uniform(-40, 40), q[1] + rng.uniform(-30, 20))
            leaf = _oak_leaf(c[0], c[1], rng.uniform(30, 42), rng.uniform(0, 6.28))
            sk.occ(leaf)
            ln(sk, np.vstack([leaf, leaf[:1]]), w=1.6, a=0.9)
            wash(sk, leaf, OLIVE, 0.38)
    sp = (x0 + W * 0.53, 322)
    R.L(5)
    if sprig:
        mistletoe(sk, sp[0], sp[1], s=1.25)
    an.update(sprig=sp, branch=br, ground=lambda x: 860 + 5 * math.sin(x / 150), night=0.0, bounds=(x0, x1, 0, 1080))
    return R.finish(an)


def _oak_leaf(x, y, L, ang):
    """an oak leaf outline (lobed), centre (x, y), length L"""
    t = np.linspace(0, 1, 40)
    half = 0.24 * L * np.sin(math.pi * t) ** 0.8 * (1 + 0.28 * np.sin(t * math.pi * 9))
    xs = (t - 0.5) * L
    up = np.stack([xs, -half], 1)
    dn = np.stack([xs[::-1], half[::-1]], 1)
    P = np.vstack([up, dn])
    return rot(P, (0, 0), ang) + (x, y)


# =================================================================== S3 the long hall
def _hall_shell(sk, R, x0, W, wall_top=250, bench_top=740, floor=860, platform=True, posts=(), wash_k=1.0, day=False,
                hearth=None, roof_dark=0.55):
    """the inside of a Norse long hall in elevation: stave back wall, wall plate and rafters under a smoke-dark roof,
    the raised side platform (pallr) along the wall, the earth floor, roof posts and a tie beam in front.
    Layers: L0 roof+wall, L1 platform, L2 floor, L3 hearth, L5 posts. Returns the floor stand y."""
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    # roof underside and rafters
    roof = rect(x0 - 120, -40, x1 + 120, wall_top)
    sk.occ(roof)
    wash(sk, roof, DARK, roof_dark * wash_k)
    for x in np.arange(x0 - 300, x1 + 300, 150):
        P = seg((x, wall_top - 30), (x + 380, -60))
        ln(sk, P, w=2.4, a=0.75)
        ln(sk, P + (16, 0), w=1.2, a=0.45)
    for yy in (wall_top - 120, wall_top - 220):
        ln(sk, seg((x0 - 120, yy), (x1 + 120, yy + rng.uniform(-3, 3))), w=2.2, a=0.6)
    _plank_rect(sk, x0 - 120, wall_top - 34, x1 + 120, wall_top, col=UMBERW, wa=0.4 * wash_k, w=2.8, grain=4)
    # stave wall
    wall = rect(x0 - 120, wall_top, x1 + 120, bench_top if platform else floor)
    sk.occ(wall)
    yb = bench_top if platform else floor
    x = x0 - 120
    while x < x1 + 120:
        sw = rng.uniform(42, 60)
        flick(sk, seg((x, wall_top + 2), (x + rng.uniform(-2, 2), yb - 2)), w=1.3, a=0.5)
        if rng.random() < 0.35:
            gy = rng.uniform(wall_top + 40, yb - 60)
            flick(sk, quad((x + sw * 0.3, gy), (x + sw * 0.45, gy + 30), (x + sw * 0.35, gy + 70)), w=0.9, a=0.35)
        x += sw
    wash(sk, wall, UMBERW, 0.32 * wash_k)
    if day:
        wash(sk, wall, OCHRE, 0.12, k=1)
    band_wash(sk, x0 - 120, x1 + 120, wall_top, wall_top + 140, UMBERW, 0.2 * wash_k, n=2, up=False)
    if platform:
        R.L(1)
        face = rect(x0 - 120, bench_top, x1 + 120, floor)
        sk.occ(face)
        pen(sk, seg((x0 - 120, bench_top), (x1 + 120, bench_top)), 3.6)
        ln(sk, seg((x0 - 120, bench_top + 12), (x1 + 120, bench_top + 12)), w=1.4, a=0.6)
        for yy in np.linspace(bench_top + 12, floor, 4)[1:-1]:
            ln(sk, seg((x0 - 120, yy), (x1 + 120, yy + rng.uniform(-2, 2))), w=1.1, a=0.45)
        for xx in np.arange(x0 - 60, x1 + 120, 260):
            ln(sk, seg((xx, bench_top + 12), (xx, floor)), w=1.6, a=0.6)
        wash(sk, face, UMBERW, 0.42 * wash_k)
    R.L(2)
    fl = rect(x0 - 120, floor, x1 + 120, 1200)
    sk.occ(fl)
    pen(sk, seg((x0 - 120, floor), (x1 + 120, floor)), 3.4)
    wash(sk, fl, UMBERW, 0.3 * wash_k)
    band_wash(sk, x0 - 120, x1 + 120, floor, 1080, UMBERW, 0.18 * wash_k, n=3)
    _turf_flicks(sk, lambda x, y: True, x0, x1, floor + 30, 1075, n=W / 40, h=4, a=0.3, w=1.0)
    for yy in np.linspace(floor + 40, 1060, 5):
        for q in dashed(np.array([(x0 - 50, yy), (x1 + 50, yy)]), rng.uniform(30, 80), rng.uniform(80, 200), rng.uniform(0, 100)):
            flick(sk, q, w=1.0, a=0.22)
    if hearth:
        R.L(3)
        hx0, hx1 = hearth
        hy0, hy1 = floor + 70, floor + 130
        for xx in np.arange(hx0, hx1, 46):
            rock(sk, xx + rng.uniform(-4, 4), hy1 + rng.uniform(-3, 3), 22, 14, a=0.85, wa=0.3, cracks=0, w=1.8)
        for xx in np.arange(hx0 + 20, hx1 - 10, 60):
            rock(sk, xx, hy0, 18, 9, a=0.6, wa=0.25, cracks=0, w=1.4)
        ash = rect(hx0, hy0 + 2, hx1, hy1 - 8)
        wash(sk, ash, STONE, 0.3)
    R.L(5)
    for px in posts:
        pw = 56
        P = rect(px - pw / 2, -60, px + pw / 2, floor + 50)
        sk.occ(P)
        pen(sk, seg((px - pw / 2, -60), (px - pw / 2 + 3, floor + 50)), 4.0)
        pen(sk, seg((px + pw / 2, -60), (px + pw / 2 - 2, floor + 50)), 4.0)
        for j in range(4):
            gx = px + rng.uniform(-0.3, 0.3) * pw
            ya = rng.uniform(0, floor - 200)
            flick(sk, seg((gx, ya), (gx + rng.uniform(-3, 3), ya + rng.uniform(80, 220))), w=1.0, a=0.4)
        hatch_lines(sk, rect(px + pw * 0.1, -60, px + pw / 2, floor + 50), ang=88, sp=6, w=1.0, a=0.35, total=0.2)
        wash(sk, P, UMBERW, 0.45 * wash_k)
        ln(sk, arc(px, floor + 50, pw / 2 + 8, 8, 0, 180, 10), w=1.6, a=0.7)
    if posts:
        _plank_rect(sk, x0 - 120, 120, x1 + 120, 168, col=UMBERW, wa=0.45 * wash_k, w=3.0, grain=5)
    return floor + 60


def high_seat(sk, x, y, s=1.0, a=1.0, pillars=True, wa=0.4, cushion=True):
    """a high seat: a boxed bench seat with a back board and, either side, a tall carved pillar ending in a round,
    spiral-carved knob. (x, y) = the middle of the seat's foot. Returns dict(seat=(x, y_seat), top=y)."""
    w2, sh, bh, ph = 120 * s, 120 * s, 240 * s, 420 * s
    ys = y - sh
    back = rect(x - w2, ys - bh, x + w2, ys)
    sk.occ(back)
    ln(sk, np.vstack([back, back[:1]]), w=2.4 * s ** 0.5, a=a)
    for k in range(1, 4):
        flick(sk, seg((x - w2 + 2 * w2 * k / 4, ys - bh + 6), (x - w2 + 2 * w2 * k / 4, ys - 4)), w=1.0, a=0.45 * a)
    ln(sk, seg((x - w2 + 10, ys - bh + 22 * s), (x + w2 - 10, ys - bh + 22 * s)), w=1.2, a=0.6 * a)
    wash(sk, back, UMBERW, wa)
    box = rect(x - w2 - 10 * s, ys, x + w2 + 10 * s, y)
    sk.occ(box)
    ln(sk, np.vstack([box, box[:1]]), w=2.6 * s ** 0.5, a=a)
    Z = [(x - w2 + 2 * w2 * j / 10, ys + sh * (0.35 if j % 2 else 0.65)) for j in range(11)]
    flick(sk, np.array(Z), w=1.2, a=0.7 * a)
    wash(sk, box, UMBERW, wa + 0.08)
    if cushion:
        c = np.vstack([arc(x, ys, w2 * 0.95, 16 * s, 180, 360, 16), [(x + w2 * 0.95, ys + 2), (x - w2 * 0.95, ys + 2)]])
        sk.occ(c)
        ln(sk, c[:16], w=1.8, a=a)
        wash(sk, c, OCHRE, 0.35)
    if pillars:
        for d in (-1, 1):
            px = x + d * (w2 + 26 * s)
            P = rect(px - 15 * s, y - ph, px + 15 * s, y)
            sk.occ(P)
            ln(sk, seg((px - 15 * s, y - ph), (px - 15 * s, y)), w=2.4 * s ** 0.5, a=a)
            ln(sk, seg((px + 15 * s, y - ph), (px + 15 * s, y)), w=2.4 * s ** 0.5, a=a)
            for yy in np.arange(y - ph + 60 * s, y - 20 * s, 46 * s):
                flick(sk, seg((px - 14 * s, yy), (px + 14 * s, yy - 12 * s)), w=1.0, a=0.6 * a)
            wash(sk, P, UMBERW, wa + 0.05)
            kn = ellpoly(px, y - ph - 16 * s, 22 * s, 22 * s, 16)
            sk.occ(kn)
            ln(sk, np.vstack([kn, kn[:1]]), w=2.2, a=a)
            th = np.linspace(0, 4 * math.pi, 40)
            sp = np.stack([px + np.cos(th) * th / (4 * math.pi) * 15 * s, y - ph - 16 * s + np.sin(th) * th / (4 * math.pi) * 15 * s], 1)
            flick(sk, sp, w=1.1, a=0.8 * a)
            wash(sk, kn, OCHRE, 0.3)
    return dict(seat=(x, ys), top=y - ph - 40 * s)


def set_hall(sk, variant='bed', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=231, vanish=None, bars=False, **kw):
    """S3 the long hall, in four dressings (elevation of the inside of a stave-walled long hall: smoke-dark roof and
    rafters, the raised side platform, the earth floor, roof posts and a tie beam in front).
    variants:
      'bed'     night (0.74): Balder's bed-closet: a boxed bed built into the wall, its sliding panel half open, the
                coverlet, a lamp on an iron stand at the bed's head (ochre wash flame, glow)
      'frigg'   day: Frigg's hall: an upright warp-weighted loom with its rows of loom weights (left), her high seat
                between carved pillars (right of centre), a woven band along the wall, a long hearth
      'hel'     night (0.72), best at width 2600: Hel's hall: the benches along the wall with rings hung above them,
                the high seat on a dais at the right, a mead vat with a shield laid over it. bars=True puts the bars
                of the gate across the foreground (shot 017: 'seen through the gate').
      'thrones' day: the hall of the three thrones set one above another (Gylfaginning), on a bare plain. vanish=(t, d):
                from shot time t the hall (walls, roof, posts, thrones) thins to dotted line and is gone by t+d,
                leaving the plain; it is then drawn by dyn['hall'](u) only (add it every frame).
    anchors: ground(x) floor stand y; floor; platform (y of the platform top); posts [x];
      bed: bed (x0, x1, y_mattress), pillow (x, y), foot (x, y) floor point at the foot of the bed, lamp (x, y)
      frigg: seat (x, y) seat point of the high seat, loom (x, y) floor point at the loom, strip_y (procession band)
      hel: seats [(x, y)] bench seat points for the dead (put them on behind_layer = layer+4, behind the posts),
           high_seat (x, y) seat point, hel (x, y) where Hel stands, vat (x, y), balance (x, y), behind_layer
      thrones: thrones [(x, y_seat)] lowest first, traveller (x, y); dyn hall(u) when vanish is set"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'thrones':
        return _hall_thrones(sk, R, x0, W, an, vanish, layer)
    if variant == 'bed':
        posts = [x0 + W * 0.12, x0 + W * 0.9]
        fy = _hall_shell(sk, R, x0, W, posts=posts, wash_k=1.0)
        R.L(3)
        bx0, bx1 = x0 + W * 0.33, x0 + W * 0.73
        bt, top = 740, 360
        # closet frame and its dark inside
        inside = rect(bx0, top + 40, bx1, bt - 70)
        sk.occ(inside)
        wash(sk, inside, DARK, 0.6, k=2)
        hatch_lines(sk, inside, ang=80, sp=9, w=1.0, a=0.3, total=0.2)
        for xx in (bx0 - 30, bx1):
            _plank_rect(sk, xx, top, xx + 30, bt, wa=0.45, w=2.6, grain=3)
        lint = smooth((bx0 - 60, top + 10), (bx0 - 40, top - 6), ((bx0 + bx1) / 2, top - 2), (bx1 + 40, top - 6), (bx1 + 60, top + 10))
        body = np.vstack([lint, (lint + (0, 44))[::-1]])
        sk.occ(body)
        pen(sk, lint, 3.2)
        pen(sk, lint + (0, 44), 2.6)
        for d, xx in ((-1, bx0 - 60), (1, bx1 + 60)):
            flick(sk, arc(xx - d * 14, top + 30, 14, 14, 0, 300, 14), w=1.4, a=0.8)
        Z = [(bx0 + (bx1 - bx0) * j / 16, top + 22 + (8 if j % 2 else -8)) for j in range(17)]
        flick(sk, np.array(Z), w=1.2, a=0.7)
        wash(sk, body, UMBERW, 0.45)
        # the bed: front board, coverlet, pillow
        R.L(4)
        board = rect(bx0, bt - 70, bx1, bt)
        sk.occ(board)
        pen(sk, np.vstack([board, board[:1]]), 3.0)
        ln(sk, seg((bx0 + 12, bt - 52), (bx1 - 12, bt - 52)), w=1.1, a=0.6)
        for xx in np.linspace(bx0 + 60, bx1 - 60, 4):
            flick(sk, arc(xx, bt - 30, 14, 10, 200, 520, 14), w=1.1, a=0.6)
        wash(sk, board, UMBERW, 0.48)
        cov = smooth((bx0 + 120, bt - 70), (bx0 + 170, bt - 104), ((bx0 + bx1) / 2, bt - 110), (bx1 - 80, bt - 100), (bx1 - 6, bt - 72))
        cb = np.vstack([cov, [(bx1 - 6, bt - 68), (bx0 + 120, bt - 68)]])
        sk.occ(cb)
        pen(sk, cov, 2.6)
        for f in (0.35, 0.55, 0.72):
            p = cov[int(f * (len(cov) - 1))]
            flick(sk, quad(p, (p[0] + 10, p[1] + 18), (p[0] - 4, bt - 72)), w=1.2, a=0.6)
        wash(sk, cb, OCHRE, 0.32)
        pil = np.vstack([arc(bx0 + 70, bt - 86, 62, 22, 180, 360, 16), arc(bx0 + 70, bt - 76, 62, 8, 0, 180, 10)])
        sk.occ(pil)
        ln(sk, np.vstack([pil, pil[:1]]), w=2.2)
        wash(sk, pil, LINEN, 0.45)
        # the sliding panel, half shut over the right of the opening
        R.L(6)
        pn = rect(bx1 - (bx1 - bx0) * 0.24, top + 40, bx1 + 4, bt - 70)
        _plank_rect(sk, *pn[0], *pn[2], wa=0.5, w=2.4, grain=4)
        for k in range(1, 3):
            xx = pn[0][0] + (pn[2][0] - pn[0][0]) * k / 3
            ln(sk, seg((xx, top + 44), (xx, bt - 74)), w=1.2, a=0.6)
        # the lamp on its iron stand at the bed's head
        lx, ly = bx0 - 170, 520
        ln(sk, seg((lx, ly + 20), (lx + 2, fy)), w=3.0)
        for d in (-1, 1):
            ln(sk, quad((lx + 1, fy - 40), (lx + d * 20, fy - 14), (lx + d * 34, fy)), w=2.4)
        bowl = np.vstack([arc(lx, ly + 6, 26, 14, 0, 180, 12), [(lx - 26, ly + 6)]])
        sk.occ(bowl)
        ln(sk, bowl, w=2.4)
        wash(sk, bowl, IRON, 0.5)
        flame(sk, lx, ly + 4, s=0.7, tongues=2, seed=3)
        R.L(7)
        _soft_glow(sk, lx + 260, ly + 80, 620, 420, a=0.62)
        an.update(bed=(bx0, bx1, bt - 70), pillow=(bx0 + 70, bt - 96), foot=(bx1 + 160, fy), lamp=(lx, ly),
                  ground=lambda x: fy, floor=fy, platform=740, posts=posts, night=0.74,
                  glows=[(lx, ly, 600)], bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'flames': lambda u, L=layer + 8: flame_items(lx, ly + 4, u, s=0.7, tongues=2, glow=False, seed=3)}
        return R.finish(an)
    if variant == 'frigg':
        posts = [x0 + W * 0.04, x0 + W * 0.45, x0 + W * 0.97]
        fy = _hall_shell(sk, R, x0, W, posts=posts, day=True, hearth=(x0 + W * 0.5, x0 + W * 0.85), wash_k=0.75,
                         roof_dark=0.45)
        R.L(4)
        # a woven band hung along the wall
        tb = rect(x0 - 120, 330, x1 + 120, 400)
        sk.occ(tb)
        ln(sk, seg((x0 - 120, 330), (x1 + 120, 330)), w=2.0)
        ln(sk, seg((x0 - 120, 400), (x1 + 120, 400)), w=2.0)
        for xx in np.arange(x0 - 100, x1 + 120, 64):
            flick(sk, poly((xx, 365), (xx + 32, 342), (xx + 64, 365), (xx + 32, 388), (xx, 365)), w=1.2, a=0.7)
        wash(sk, tb, OCHRE, 0.35)
        wash(sk, rect(x0 - 120, 330, x1 + 120, 342), UMBERW, 0.4, k=1)
        # the loom
        lx = x0 + W * 0.2
        _loom_norse(sk, lx, fy - 10, s=1.0)
        # the high seat on the platform
        R.L(6)
        HS = high_seat(sk, x0 + W * 0.68, 742, s=1.0)
        R.L(7)
        _soft_glow(sk, x0 + W * 0.5, 600, 900, 500, a=0.3)
        an.update(seat=HS['seat'], loom=(lx + 60, fy), strip_y=fy + 70, ground=lambda x: fy, floor=fy, platform=740,
                  posts=posts, night=0.0, bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    if variant == 'hel':
        posts = [x0 + W * f for f in (0.03, 0.26, 0.49, 0.72, 0.985)]
        fy = _hall_shell(sk, R, x0, W, posts=posts, wash_k=1.0)
        R.L(3)
        # rings hung on pegs above the benches, and the bench back rail
        ln(sk, seg((x0 - 120, 640), (x1 + 120, 640)), w=2.0, a=0.8)
        for xx in np.arange(x0 + 60, x0 + W * 0.62, 120):
            yy = 560 + rng.uniform(-8, 8)
            sk.inkfill(ellpoly(xx, yy - 10, 4, 4, 8), a=0.9, dur=0.1)
            r_ = rng.uniform(15, 22)
            ring_ = ell(xx, yy + r_ - 6, r_, r_, 270, 10)
            ln(sk, ring_, w=3.0, a=0.95)
            wash(sk, strip(ring_, 9), GOLDH, 0.5)
        seats = [(xx, 740) for xx in np.arange(x0 + 120, x0 + W * 0.62, 112)]
        # the dais and the high seat
        dx = x0 + W * 0.86
        R.L(4)
        for k in range(3):
            st = rect(dx - 300 + k * 30, fy - 30 - k * 34, dx + 300 - k * 30, fy - k * 34 + 4)
            _plank_rect(sk, *st[0], *st[2], wa=0.4, w=2.4, grain=3)
        HS = high_seat(sk, dx, fy - 102, s=1.05)
        # the vat with a shield over it
        vx, vy = x0 + W * 0.655, fy
        tub = np.array([(vx - 92, vy - 170), (vx + 92, vy - 170), (vx + 80, vy), (vx - 80, vy)])
        sk.occ(tub)
        ln(sk, seg(tub[0], tub[3]), w=3.0)
        ln(sk, seg(tub[1], tub[2]), w=3.0)
        ln(sk, arc(vx, vy, 80, 12, 0, 180, 14), w=2.4)
        for xx in np.linspace(vx - 70, vx + 70, 7):
            flick(sk, seg((xx * 1.0, vy - 166), (vx + (xx - vx) * 0.88, vy - 6)), w=1.0, a=0.5)
        for f in (0.22, 0.78):
            hy = vy - 170 + 170 * f
            hwid = 92 - 12 * f
            hp = arc(vx, hy, hwid, 12, 0, 180, 16)
            ln(sk, hp, w=4.0, a=0.9)
            wash(sk, strip(hp, 8), IRON, 0.6)
        wash(sk, tub, UMBERW, 0.45)
        sh = ellpoly(vx, vy - 176, 112, 28, 40)
        sk.occ(sh)
        ln(sk, np.vstack([sh, sh[:1]]), w=2.8)
        ln(sk, ell(vx, vy - 178, 26, 8, 0, 6), w=2.2)
        sk.inkfill(ellpoly(vx, vy - 179, 22, 6, 16), a=0.3)
        for k in range(-3, 4):
            if k:
                flick(sk, seg((vx + k * 30, vy - 176 - 26 * math.sqrt(max(0, 1 - (k * 30 / 112) ** 2))),
                              (vx + k * 30, vy - 176 + 26 * math.sqrt(max(0, 1 - (k * 30 / 112) ** 2)))), w=1.0, a=0.5)
        wash(sk, sh, UMBERW, 0.4)
        wash(sk, sh, OCHRE, 0.2, k=1)
        R.L(7)
        _soft_glow(sk, x0 + W * 0.45, 700, W * 0.42, 330, a=0.32)
        _soft_glow(sk, dx, fy - 300, 300, 330, a=0.3)
        if bars:
            R.L(8)
            for xx in np.arange(x0 + 60, x1, 230):
                bw = 22
                P = rect(xx - bw / 2, -60, xx + bw / 2, 1140)
                sk.occ(P)
                ln(sk, seg((xx - bw / 2, -60), (xx - bw / 2, 1140)), w=2.6)
                ln(sk, seg((xx + bw / 2, -60), (xx + bw / 2, 1140)), w=2.6)
                wash(sk, P, IRON, 0.6)
                wash(sk, P, DARK, 0.3, k=1)
            for yy in (200, 860):
                P = rect(x0 - 100, yy - 14, x1 + 100, yy + 14)
                sk.occ(P)
                ln(sk, seg((x0 - 100, yy - 14), (x1 + 100, yy - 14)), w=2.6)
                ln(sk, seg((x0 - 100, yy + 14), (x1 + 100, yy + 14)), w=2.6)
                wash(sk, P, IRON, 0.6)
                wash(sk, P, DARK, 0.3, k=1)
        an.update(seats=seats, high_seat=HS['seat'], hel=(dx - 230, fy), vat=(vx, vy - 176), balance=(dx + 260, fy),
                  behind_layer=layer + 4, ground=lambda x: fy, floor=fy, platform=740, posts=posts, night=0.72,
                  glows=[(x0 + W * 0.45, 700, 700), (dx, fy - 300, 300)], bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    raise ValueError('set_hall variant: ' + variant)


def _loom_norse(sk, x, y, s=1.0, a=1.0):
    """an upright warp-weighted loom leaning back against the wall: two uprights, the cloth beam with woven cloth
    rolled at the top, the warp hanging to rows of doughnut loom weights, the shed rod"""
    rng = sk.rng
    top = y - 600 * s
    lean = 40 * s
    w = 300 * s
    for d in (0, 1):
        bx = x + d * w
        P = np.array([(bx - 10 * s, y), (bx - 10 * s + lean, top - 30 * s), (bx + 10 * s + lean, top - 30 * s), (bx + 10 * s, y)])
        sk.occ(P)
        ln(sk, seg(P[0], P[1]), w=2.6, a=a)
        ln(sk, seg(P[3], P[2]), w=2.6, a=a)
        wash(sk, P, UMBERW, 0.45)
    cb = np.vstack([arc(x + lean * 0.95 - 30 * s, top + 14 * s, 14 * s, 14 * s, 90, 270, 8),
                    arc(x + w + lean * 0.95 + 30 * s, top + 14 * s, 14 * s, 14 * s, -90, 90, 8)])
    sk.occ(cb)
    ln(sk, np.vstack([cb, cb[:1]]), w=2.4, a=a)
    wash(sk, cb, UMBERW, 0.5)
    # the woven cloth
    cy0, cy1 = top + 30 * s, top + 220 * s
    cl = np.array([(x + lean * 0.95, cy0), (x + w + lean * 0.95, cy0), (x + w + lean * 0.62, cy1), (x + lean * 0.62, cy1)])
    sk.occ(cl)
    ln(sk, np.vstack([cl, cl[:1]]), w=1.8, a=a)
    for yy in np.arange(cy0 + 14 * s, cy1, 16 * s):
        f = (yy - cy0) / (cy1 - cy0)
        xa = x + lean * (0.95 - 0.33 * f)
        Z = [(xa + w * j / 14, yy + (4 * s if j % 2 else -4 * s)) for j in range(15)]
        flick(sk, np.array(Z), w=0.9, a=0.5 * a)
    wash(sk, cl, OCHRE, 0.35)
    wash(sk, rect(cl[3][0], cy1 - 40 * s, cl[2][0], cy1), UMBERW, 0.25, k=1)
    # warp threads
    wy1 = y - 120 * s
    for j in range(22):
        f = j / 21
        xa = x + lean * 0.62 + w * f
        xb = x + lean * 0.18 + w * f + (6 * s if j % 2 else -6 * s)
        flick(sk, seg((xa, cy1), (xb, wy1)), w=0.8, a=0.5 * a)
    # shed rod and heddle rod
    for yy, ww in ((cy1 + 170 * s, 2.8), (cy1 + 90 * s, 2.2)):
        f = (yy - top) / (y - top)
        ln(sk, seg((x - 20 * s + lean * (1 - f), yy), (x + w + 30 * s + lean * (1 - f), yy)), w=ww, a=a)
    # the loom weights (doughnuts) in two rows
    for row in (0, 1):
        for j in range(11):
            wx = x + lean * 0.18 + w * (j + 0.5 * row) / 10.5
            wy = wy1 + 22 * s + row * 30 * s
            P = ellpoly(wx, wy, 13 * s, 15 * s, 14)
            sk.occ(P)
            ln(sk, np.vstack([P, P[:1]]), w=1.6, a=a)
            sk.inkfill(ellpoly(wx, wy - 2 * s, 3 * s, 3 * s, 8), a=0.8 * a, dur=0.05)
            wash(sk, P, STONE, 0.45)


def _hall_thrones(sk, R, x0, W, an, vanish, layer):
    rng = sk.rng
    x1 = x0 + W
    # the bare plain that remains
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, 700, SKYW, 0.5)
    ridge(sk, [(x0 - 100, 700), (x0 + W * 0.3, 670), (x0 + W * 0.6, 690), (x1 + 100, 665)], OLIVE, 0.25, w=2.2, base=760, shade=0.2, a=0.6)
    R.L(1)
    _ground_band(sk, lambda x: 712 + 4 * math.sin(x / 200), x0 - 120, x1 + 120, col=OCHRE, wa=0.2, w=2.6)
    _turf_flicks(sk, lambda x, y: True, x0, x1, 740, 1075, n=W / 28, h=14, a=0.4)
    i_hall = len(sk.items)
    # the hall (removable)
    floor = 860
    posts = [x0 + W * 0.06, x0 + W * 0.94]
    fy = _hall_shell(sk, R, x0, W, wall_top=230, floor=floor, platform=False, posts=posts, wash_k=0.8, day=True,
                     roof_dark=0.4)
    cx = x0 + W * 0.6
    thrones = [None, None, None]
    tiers = [(floor + 20, 0.72), (floor - 260, 0.64), (floor - 520, 0.56)]
    for k in (2, 1, 0):         # the highest (furthest back) first, so each lower throne stands in front
        base, sc = tiers[k]
        R.L(6 + (2 - k) * 0.3)
        if k:
            st = rect(cx - 230 * sc, base, cx + 230 * sc, floor + 20)
            _plank_rect(sk, *st[0], *st[2], wa=0.38, w=2.6, grain=4)
            for j_ in np.arange(base + 46, floor, 46):
                ln(sk, seg((cx - 230 * sc, j_), (cx + 230 * sc, j_)), w=1.0, a=0.45)
            for j_ in range(int((floor + 20 - base) / 46)):
                stp = rect(cx + 230 * sc, base + j_ * 46, cx + 230 * sc + 26 + j_ * 20, base + j_ * 46 + 46)
                ln(sk, np.vstack([stp, stp[:1]]), w=1.6, a=0.8)
        HS = high_seat(sk, cx, base, s=sc, pillars=True, cushion=True)
        thrones[k] = HS['seat']
    i_end = len(sk.items)
    an.update(thrones=thrones, traveller=(x0 + W * 0.27, fy), ground=lambda x: fy, floor=fy, night=0.0,
              bounds=(x0, x1, 0, 1080))
    out = R.finish(an)
    if vanish:
        t_v, d_v = vanish
        hall = sk.items[i_hall:i_end]
        del sk.items[i_hall:i_end]
        an['items'] = (an['items'][0], len(sk.items))
        an['hall_items'] = hall
        an['dyn'] = {'hall': lambda u: vanish_items(hall, u, t_v, d_v)}
    return out


# =================================================================== S4 the shore and the funeral ship
def pyre(sk, x, y, s=1.0, a=1.0, tiers=5):
    """a funeral pyre of cut wood built as a crib: tiers of log ends alternating with long logs, brushwood on top.
    (x, y) = middle of its foot (amidships on the ship's deck). Returns dict(top=(x, y_top))."""
    rng = sk.rng
    wd = 300 * s
    yy = y
    L0 = sk.layer
    for t in range(tiers):
        w_ = wd * (1 - 0.06 * t)
        sk.on(L0 + 0.02 * t)
        if t % 2 == 0:
            r = 15 * s
            n = int(w_ / (2 * r))
            for j in range(n):
                cx = x - w_ / 2 + r + j * (w_ - 2 * r) / max(1, n - 1)
                P = ellpoly(cx, yy - r, r, r, 12)
                sk.occ(P)
                ln(sk, np.vstack([P, P[:1]]), w=1.6 * s ** 0.5, a=a)
                flick(sk, ell(cx, yy - r, r * 0.45, r * 0.45, 0, 10), w=0.9, a=0.5 * a)
                wash(sk, P, OCHRE, 0.38)
            yy -= 2 * r
        else:
            hh = 22 * s
            for j in range(2):
                P = rect(x - w_ / 2 - 14 * s + j * 6 * s, yy - hh, x + w_ / 2 + 14 * s - j * 6 * s, yy)
                sk.occ(P)
                ln(sk, np.vstack([P, P[:1]]), w=1.8 * s ** 0.5, a=a)
                flick(sk, seg((P[0][0] + 20 * s, yy - hh * 0.5), (P[1][0] - 30 * s, yy - hh * 0.45)), w=0.9, a=0.45 * a)
                wash(sk, P, UMBERW, 0.42)
            yy -= hh
    sk.on(L0 + 0.2)
    for j in range(14):
        bx = x + rng.uniform(-0.4, 0.4) * wd
        L = rng.uniform(30, 70) * s
        ang = -math.pi / 2 + rng.uniform(-1.0, 1.0)
        flick(sk, quad((bx, yy + 4), (bx + math.cos(ang) * L * 0.5 + 4, yy + math.sin(ang) * L * 0.5), (bx + math.cos(ang) * L, yy + math.sin(ang) * L)), w=1.3, a=0.8 * a)
    sk.on(L0)
    return dict(top=(x, yy))


def set_shore(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=241, **kw):
    """S4 the shore of the funeral: a grey sea, a far headland, a long beach with a dune and marram grass at the left,
    a row of rollers (log ends) at the water's edge where the ship is launched, spare logs on the sand.
    The SHIP is beasts.py's: put it at anchor 'ship' (middle of the keel); its pyre: pyre(sk, x, y) or anchor 'pyre'.
    variants: 'day' (overcast day), 'awash' (the same beach dark (night 0.7) and awash: the sea has run up over the
              sand, the rollers scattered and floating, foam lines; the ship anchor is afloat)
    anchors: ship (x, y) keel middle; pyre (x, y) suggested foot of the pyre (amidships, deck level; adjust to the
             ship rig's deck); path [(x, y)] the procession's way down the dune to the ship; ground(x) beach stand y;
             nanna (x, y) a spot at the ship's side; waterline y; dyn: waves(u) moving foam lines"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    awash = variant == 'awash'
    hor = 400
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, hor, SKYW, 0.5 if not awash else 0.3)
    if not awash:
        cloud(sk, x0 + W * 0.7, 150, s=1.0, a=0.55)
        cloud(sk, x0 + W * 0.35, 90, s=0.7, a=0.45, flip=-1)
    else:
        stars(sk, x0, x1, 20, 300, n=int(W / 70), a=0.5, seed=seed)
    ridge(sk, [(x0 - 100, hor - 70), (x0 + W * 0.12, hor - 95), (x0 + W * 0.26, hor - 40), (x0 + W * 0.36, hor)],
          OLIVE, 0.32, w=2.8, base=hor + 2, shade=0.4, a=0.8)
    R.L(1)
    shore = (lambda x: 660 + 70 * (x - x0) / W + 10 * math.sin((x - x0) / 120.0)) if not awash else \
        (lambda x: 930 + 30 * (x - x0) / W + 12 * math.sin((x - x0) / 110.0))
    sea(sk, x0 - 100, x1 + 100, hor, 800 if not awash else 1080, a=0.75, wa=0.34, seed=seed)
    # the beach
    R.L(2)
    S_ = np.array([(x, shore(x)) for x in np.linspace(x0 - 120, x1 + 120, 60)])
    beach = np.vstack([S_, [(x1 + 120, 1300), (x0 - 120, 1300)]])
    sk.occ(beach)
    pen(sk, S_, 2.8)
    wash(sk, beach, OCHRE, 0.28)
    wash(sk, np.vstack([S_, (S_ + (0, 60))[::-1]]), UMBERW, 0.25, k=1)
    for k in range(3):     # foam lines at the edge
        F = S_ + (0, -10 - k * 16)
        for q in dashed(F, rng.uniform(80, 160), rng.uniform(40, 120), rng.uniform(0, 200)):
            flick(sk, q + (0, rng.uniform(-3, 3)), w=1.2, a=0.55 - 0.12 * k)
    for _ in range(int(W / 18)):
        x = rng.uniform(x0, x1)
        y = rng.uniform(shore(x) + 30, 1070)
        flick(sk, seg((x, y), (x + rng.uniform(6, 16), y + rng.uniform(-1, 1))), w=1.0, a=0.3)
    if awash:
        # sheets of water run over the sand: long flat foam lines and a sea wash over the beach
        for yy in np.linspace(700, 1040, 6):
            P = np.array([(x, yy + 14 * math.sin(x / 140.0 + yy)) for x in np.linspace(x0 - 100, x1 + 100, 50)])
            for q in dashed(P, rng.uniform(140, 260), rng.uniform(60, 160), rng.uniform(0, 300)):
                flick(sk, q, w=1.4, a=0.55)
        soft_band(sk, x0 - 120, x1 + 120, 660, 1100, SEA, 0.45, n=3, amp=18, seed=seed)
    # the dune at the left with marram grass
    R.L(3)
    dune = ridge(sk, [(x0 - 120, 560), (x0 + W * 0.1, 540), (x0 + W * 0.22, 600), (x0 + W * 0.34, 760), (x0 + W * 0.42, 1000),
                      (x0 + W * 0.45, 1200)], OCHRE, 0.34, w=4.0, base=1400, shade=0.5)
    for _ in range(int(W / 60)):
        x = rng.uniform(x0 - 60, x0 + W * 0.38)
        y0d = float(np.interp(x, dune[:, 0], dune[:, 1]))
        y = y0d + rng.uniform(6, 300)
        if y < 1075:
            for j in range(rng.integers(3, 6)):
                lean = rng.uniform(-0.6, 0.5)
                hh = rng.uniform(30, 60)
                flick(sk, quad((x + j * 3, y), (x + j * 3 + lean * hh * 0.2, y - hh * 0.6), (x + j * 3 + lean * hh, y - hh)), w=1.3, a=0.7)
    wash(sk, np.vstack([dune, [(x0 + W * 0.45, 1300), (x0 - 120, 1300)]]), UMBERW, 0.15, k=1)
    # rollers: log ends under where the keel will sit, and spare logs lying on the sand
    R.L(4)
    sx = x0 + W * 0.63
    sy = shore(sx) + (90 if not awash else -170)
    for j in range(7):
        cx_ = sx - 330 + j * 110 + (rng.uniform(-30, 30) if awash else 0)
        cy_ = sy + 22 + (rng.uniform(-14, 14) if awash else 0)
        P = ellpoly(cx_, cy_, 22, 20, 14)
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=2.0)
        flick(sk, ell(cx_, cy_, 9, 8, 0, 10), w=1.0, a=0.6)
        wash(sk, P, OCHRE, 0.4)
        if not awash:
            wash(sk, ellpoly(cx_ + 10, cy_ + 20, 30, 6, 10), UMBERW, 0.25)
    for (lx, ly, ang) in ((x0 + W * 0.66, 990, -0.12), (x0 + W * 0.84, 900, 0.18), (x0 + W * 0.52, 1040, 0.05)):
        if awash:
            ly -= 0
        Lg = 260
        c = (lx, ly)
        P = rot(np.vstack([seg((-Lg / 2, -16), (Lg / 2, -16)), arc(Lg / 2, 0, 8, 16, -90, 90, 8), seg((Lg / 2, 16), (-Lg / 2, 16))]), (0, 0), ang) + c
        endc = rot(ellpoly(-Lg / 2, 0, 8, 16, 12), (0, 0), ang) + c
        sk.occ(np.vstack([P, endc]))
        ln(sk, P, w=2.0)
        ln(sk, np.vstack([endc, endc[:1]]), w=1.8)
        wash(sk, P, OCHRE, 0.35)
        flick(sk, rot(seg((-Lg * 0.3, -4), (Lg * 0.3, -2)), (0, 0), ang) + c, w=1.0, a=0.45)
    def ground(x):
        return shore(x) + 140 if not awash else min(1040.0, shore(x) + 60)
    path = smooth((x0 + W * 0.08, 560), (x0 + W * 0.2, 640), (x0 + W * 0.33, 760), (sx - 420, sy + 80), (sx - 200, sy + 120))
    an.update(ship=(sx, sy), pyre=(sx, sy - 120), path=[tuple(p) for p in path[::3]], ground=ground,
              nanna=(sx - 520, ground(sx - 520)), waterline=sy if awash else shore(sx), night=0.7 if awash else 0.0,
              bounds=(x0, x1, 0, 1080))

    def waves(u, L=layer + 9):
        out = []
        r = np.random.default_rng(seed)
        for k in range(5 if awash else 3):
            yb = (shore(x0) - 14 - k * 18) if not awash else 720 + k * 70
            ph = u * (0.6 + 0.2 * k) + k
            P = np.array([(x, (shore(x) if not awash else yb) - (14 + k * 16 if not awash else 0)
                           + 5 * math.sin(x / 90.0 + ph * 2)) for x in np.linspace(x0 - 50, x1 + 50, 60)])
            for q in dashed(P, 120, 90, phase=(u * 40 + k * 70) % 210):
                out.append(('s', q, 1.3, 0.5, L))
        return out
    an['dyn'] = {'sea': waves}
    return R.finish(an)


# =================================================================== S5 the Hel-road
def set_helroad(sk, variant='ridges', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
                seed=251, light=False, **kw):
    """S5 the Hel-road, down under the world: umber dark, no sky colour.
    variants:
      'ridges'  nine overlapping ridgelines stepping down to the lower left, each a deeper umber, a pale road zig-
                zagging down across them (best at width 3000-3400 for the long pan). light=True: a thin grey light at
                the top right (the way back up: shots 042, 163). Each ridge is on its own layer: 'par' {i: layer}
                and 'depth' {layer: k} for parallax_items. dyn: ticks(n) the nine small tally strokes, n 0..9
      'bridge'  the black river Gjoll and the covered bridge roofed in ochre-gold across it; beyond, Hel's high barred
                gate in its wall. Anchors: deck [(x, y)] along the bridge, gate (x, y), gate_top y, leap [(x, y)]
      'gate'    the gate close: posts, bars; behind the bars in the dark, far off, a small lit high seat (anchor
                'seat'; put Balder on behind_layer = layer+2: the bars are on layer+3..)
      'cave'    Garm's cave mouth (Gnipahellir) in a cliff, a rock before it where the hound stands (anchor 'hound'),
                an iron ring in the rock for the chain (anchor 'ring'), the road below (anchor 'road')
    common anchors: ground(x), road [(x, y)] (the rider's way), night (0.62-0.74), glows"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'ridges':
        R.L(0)
        n = 9
        par, depth = {}, {}
        road_pts = []
        for i in range(n):
            R.L(i)
            f = i / (n - 1)
            yb = 150 + i * 88
            pts = []
            ph = rng.uniform(0, 6)
            for xx in np.linspace(x0 - 150, x1 + 150, int(W / 110)):
                g = (xx - x0) / W
                hump = 150 * (0.5 + 0.5 * math.sin(g * 11 + ph)) ** 1.5 + 50 * (0.5 + 0.5 * math.sin(g * 29 + ph * 2))
                pts.append((xx, yb + 120 * (1 - g) * (0.5 + 0.5 * f) - hump * (0.7 + 0.3 * f) + rng.uniform(-10, 10)))
            Pr = ridge(sk, pts, DARK if i > 2 else UMBERW, 0.1 + 0.075 * i, w=2.4 + 0.4 * i, base=1500, shade=0.45,
                       crest=0.6, a=0.6 + 0.05 * i)
            # the road: one switchback across this ridge's face
            rx_ = x1 - W * (0.06 + 0.105 * i) + rng.uniform(-40, 40)
            ry_ = float(np.interp(rx_, Pr[:, 0], Pr[:, 1]))
            road_pts.append((rx_, ry_))
            nxt_x = rx_ - W * 0.105
            C = smooth((rx_, ry_ + 4), (rx_ + 70, ry_ + 50), ((rx_ + nxt_x) / 2 + 40, ry_ + 92), (nxt_x - 30, ry_ + 170))
            wroad = 24 + 6 * i
            # the strip narrows to nothing at its lower end (it runs on round the hill, out of sight): a square cut
            # end read as a dark block
            tq = np.linspace(0, 1, len(C))[:, None]
            half = (wroad / 2) * np.clip((1 - tq) / 0.22, 0, 1) ** 0.6
            off = strip_offset(C, 1.0)
            body = np.vstack([C + off * half, (C - off * half)[::-1]])
            sk.occ(body)
            ln(sk, C + off * half, w=1.6 + 0.1 * i, a=0.75)
            ln(sk, C - off * half, w=1.6 + 0.1 * i, a=0.75)
            wash(sk, body, STONE, 0.18)
            wash(sk, body, DARK, 0.04 + 0.05 * i, k=1)
            for _ in range(2 + i // 2):
                q = C[int(rng.uniform(0.1, 0.9) * len(C))]
                flick(sk, seg(q + (-5, 0), q + (5, 1)), w=1.0, a=0.5)
            par[i] = layer + i
            depth[layer + i] = f
        if light:
            R.L(0)
            _soft_glow(sk, x1 - W * 0.14, 30, W * 0.32, 220, a=0.6)
        road = sorted(road_pts, key=lambda p: -p[0])
        an.update(road=road, par=par, depth=depth, ground=_gfn(sorted(road_pts)), night=0.66,
                  glows=[(x1 - W * 0.12, 40, 500)] if light else [], bounds=(x0, x1, 0, 1080))

        def ticks(n_, L=layer + 30, x=None, y=None):
            xx = x0 + 90 if x is None else x
            yy = 120 if y is None else y
            return [('s', seg((xx + j * 22, yy), (xx + j * 22 + 4, yy + 46), 3), 2.6, 0.9, L) for j in range(int(min(9, n_)))]
        an['dyn'] = {'ticks': ticks}
        return R.finish(an)
    if variant == 'bridge':
        R.L(0)
        stars(sk, x0, x1, 20, 260, n=int(W / 90), a=0.35, seed=seed)
        G = _hel_gate(sk, x0 + W * 0.82, 560, 0.9, wall=(x0 - 120, x1 + 120, 330))
        R.L(3)
        fb = lambda x: 560 + 3 * math.sin(x / 80)
        _ground_band(sk, fb, x0 + W * 0.5, x1 + 120, col=UMBERW, wa=0.4, w=3.0, base=700)
        # the river
        R.L(4)
        rv = rect(x0 - 120, 640, x1 + 120, 900)
        top_ = np.array([(x, 640 + 6 * math.sin(x / 70)) for x in np.linspace(x0 - 120, x1 + 120, 50)])
        bot_ = np.array([(x, 900 + 10 * math.sin(x / 90 + 1)) for x in np.linspace(x0 - 120, x1 + 120, 50)])
        body = np.vstack([top_, bot_[::-1]])
        sk.occ(body)
        pen(sk, top_, 2.6)
        pen(sk, bot_, 3.4)
        wash(sk, body, DARK, 0.8)
        sk.inkfill(body, a=0.35, dur=0.8)
        for yy in np.linspace(660, 880, 9):
            for q in dashed(np.array([(x0 - 100, yy), (x1 + 100, yy + 4)]), rng.uniform(40, 110), rng.uniform(60, 150), rng.uniform(0, 100)):
                flick(sk, q, w=1.1, a=0.35)
        # far bank left
        R.L(2)
        ridge(sk, [(x0 - 120, 560), (x0 + W * 0.2, 520), (x0 + W * 0.42, 600), (x0 + W * 0.55, 620)], DARK, 0.4, w=3.0, base=700, shade=0.3)
        # near bank
        R.L(5)
        _ground_band(sk, lambda x: 905 + 12 * math.sin(x / 140), x0 - 120, x1 + 120, col=UMBERW, wa=0.45, w=4.0)
        _stones(sk, x0, x1, lambda x: 905, W / 160)
        # the bridge: piers, a gently arched deck, plank parapets, posts and the steep gold roof
        R.L(6)
        bx0, bx1 = x0 + W * 0.04, x0 + W * 0.66
        dy0 = 650
        arch = lambda x: dy0 - 34 * math.sin(math.pi * min(1, max(0, (x - bx0) / (bx1 - bx0))))
        for px in np.linspace(bx0 + 90, bx1 - 70, 4):
            pr = rect(px - 26, arch(px) + 30, px + 26, 880)
            _plank_rect(sk, *pr[0], *pr[2], col=STONE, wa=0.45, w=2.6, grain=2)
            sk.inkfill(ellpoly(px, 880, 44, 6, 12), a=0.3)
        xs = np.linspace(bx0 - 40, bx1 + 30, 30)
        dtop = np.array([(x, arch(x)) for x in xs])
        deck = np.vstack([dtop, (dtop + (0, 30))[::-1]])
        sk.occ(deck)
        pen(sk, dtop, 3.0)
        pen(sk, dtop + (0, 30), 2.6)
        wash(sk, deck, UMBERW, 0.5)
        rf0 = dy0 - 250
        par_ = np.vstack([dtop, (dtop + (0, -90))[::-1]])
        sk.occ(par_)
        ln(sk, dtop + (0, -90), w=2.4)
        for x in np.arange(bx0, bx1, 22):
            flick(sk, seg((x, arch(x) - 88), (x, arch(x) - 2)), w=1.0, a=0.5)
        wash(sk, par_, UMBERW, 0.42)
        for px in np.linspace(bx0, bx1, 8):
            pp = rect(px - 9, rf0 + 40, px + 9, arch(px) - 90)
            _plank_rect(sk, *pp[0], *pp[2], col=UMBERW, wa=0.5, w=2.0, grain=1)
            ln(sk, quad((px - 9, rf0 + 90), (px - 22, rf0 + 52), (px - 50, rf0 + 44)), w=1.6, a=0.8)
            ln(sk, quad((px + 9, rf0 + 90), (px + 22, rf0 + 52), (px + 50, rf0 + 44)), w=1.6, a=0.8)
        wash(sk, rect(bx0, rf0 + 40, bx1, dy0 - 120), DARK, 0.35, k=1)
        roof = np.array([(bx0 - 90, rf0 + 50), (bx0 - 10, rf0 - 90), (bx1 + 10, rf0 - 90), (bx1 + 90, rf0 + 50)])
        sk.occ(roof)
        pen(sk, np.vstack([roof, roof[:1]]), 3.4)
        pen(sk, seg((bx0 - 20, rf0 - 96), (bx1 + 20, rf0 - 96)), 3.0)
        for xx in np.arange(bx0 - 50, bx1 + 60, 30):
            flick(sk, seg((xx + 8, rf0 - 86), (xx - 10, rf0 + 46)), w=1.1, a=0.55)
        for yy in np.linspace(rf0 - 60, rf0 + 30, 4):
            fr = (yy - (rf0 - 90)) / 140
            flick(sk, seg((bx0 - 10 - 80 * fr, yy), (bx1 + 10 + 80 * fr, yy)), w=1.0, a=0.5)
        wash(sk, roof, GOLDH, 0.68)
        wash(sk, roof, OCHRE, 0.3, k=1)
        R.L(7)
        _soft_glow(sk, (bx0 + bx1) / 2, rf0 - 10, (bx1 - bx0) * 0.6, 140, a=0.5)
        deckp = [(x, arch(x)) for x in np.linspace(bx0, bx1, 8)]
        gx = x0 + W * 0.82
        an.update(deck=deckp, gate=(gx, 560), gate_top=G['top'], gate_opening=G['opening'],
                  leap=[(bx1 + 20, dy0), (gx - 200, G['top'] - 60), (gx, G['top'] - 120), (gx + 220, 560)],
                  road=deckp + [(gx - 120, 560)], ground=lambda x: arch(x) if x < bx1 else 560, night=0.7,
                  glows=[((bx0 + bx1) / 2, rf0, 500)], bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    if variant == 'gate':
        R.L(0)
        # beyond the bars: the dark hall far off with a small lit high seat
        sk.occ(rect(x0 - 120, -40, x1 + 120, 1120))
        wash(sk, rect(x0 - 120, -40, x1 + 120, 1120), DARK, 0.7)
        sx, sy = x0 + W * 0.5, 640
        R.L(1)
        ln(sk, seg((x0 - 120, 650), (x1 + 120, 650)), w=1.6, a=0.5)
        for xx in np.arange(x0 + 300, x1 - 200, 180):
            ln(sk, seg((xx, 650), (xx, 380)), w=1.6, a=0.45)
        HS = high_seat(sk, sx, 650, s=0.42, a=0.8)
        R.L(2)
        _soft_glow(sk, sx, 560, 260, 200, a=0.55)
        R.L(3)
        G = _hel_gate(sk, x0 + W * 0.5, 1040, 2.05, bars=8, open_dark=False, wall=(x0 - 120, x1 + 120, 120))
        an.update(seat=HS['seat'], behind_layer=layer + 2, gate=(x0 + W * 0.5, 1040), ground=lambda x: 1040, night=0.72,
                  glows=[(sx, 560, 260)], bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    if variant == 'cave':
        R.L(0)
        ridge(sk, [(x0 - 120, 520), (x0 + W * 0.12, 470), (x0 + W * 0.3, 540), (x0 + W * 0.5, 600), (x0 + W * 0.75, 650)], DARK, 0.3, w=2.6, base=900, shade=0.3, a=0.7)
        # the cliff with the cave mouth (right)
        cl = ridge(sk, [(x0 + W * 0.3, -60), (x0 + W * 0.38, 200), (x0 + W * 0.45, 520), (x0 + W * 0.52, 760)], DARK, 0.0, w=4.4,
                   base=1500, shade=0.0)
        body = np.vstack([cl, [(x1 + 120, 1500), (x1 + 120, -60)]])
        sk.occ(body)
        inside = _inside_poly(body)
        mx, my = x0 + W * 0.7, 760
        mw, mh = 230, 330
        rockface(sk, lambda x, y: inside(x, y) and y < my + 40, x0 + W * 0.3, x1 + 120, -40, my + 40, cell=150, a=0.6, seed=seed,
                 avoid=lambda x, y: ((x - mx) / (mw * 1.2)) ** 2 + ((y - my + mh * 0.45) / (mh * 0.8)) ** 2 < 1)
        wash(sk, body, STONE, 0.3)
        wash(sk, body, DARK, 0.3, k=1)
        R.L(1)
        mouth = smooth((mx - mw, my), (mx - mw * 1.05, my - mh * 0.55), (mx - mw * 0.4, my - mh), (mx + mw * 0.4, my - mh * 0.95),
                       (mx + mw * 1.02, my - mh * 0.45), (mx + mw, my))
        inn = np.vstack([mouth, [(mx + mw, my + 10), (mx - mw, my + 10)]])
        sk.occ(inn)
        pen(sk, mouth, 5.4)
        wash(sk, inn, DARK, 0.85, k=2)
        c_ = np.array([mx, my])
        sk.inkfill((inn - c_) * 0.92 + c_ + (0, 6), a=0.22, dur=1.0)
        sk.inkfill((inn - c_) * 0.7 + c_ + (0, 20), a=0.22, dur=1.0)
        R.L(2)
        gfn = lambda x: 770 + 0.05 * (x - x0) + 10 * math.sin(x / 160)
        _ground_band(sk, gfn, x0 - 120, x1 + 120, col=UMBERW, wa=0.42, w=3.6)
        # the hound's rock
        R.L(3)
        hx, hy = x0 + W * 0.4, 700
        rk = smooth((hx - 330, 960), (hx - 220, hy + 60), (hx - 120, hy - 4), (hx + 60, hy - 14), (hx + 200, hy + 30), (hx + 330, 960))
        rkb = np.vstack([rk, [(hx + 330, 1000), (hx - 330, 1000)]])
        sk.occ(rkb)
        pen(sk, rk, 4.4)
        rockface(sk, _inside_poly(rkb), hx - 330, hx + 330, hy + 40, 870, cell=90, a=0.65, seed=seed + 1)
        hatch_lines(sk, np.vstack([rk[len(rk) // 2:], [(hx + 240, 870), (hx + 60, 870)]]), ang=65, sp=7, w=1.0, a=0.4, total=0.3)
        wash(sk, rkb, STONE, 0.4)
        # the road below
        R.L(5)
        _ground_band(sk, lambda x: 885 + 14 * math.sin(x / 130), x0 - 120, x1 + 120, col=UMBERW, wa=0.42, w=3.4)
        _turf_flicks(sk, lambda x, y: True, x0, x1, 900, 1075, n=W / 35, h=16, a=0.45)
        rd = smooth((x1 + 120, 990), (x0 + W * 0.6, 950), (x0 + W * 0.3, 925), (x0 - 120, 915))
        ln(sk, rd, w=1.8, a=0.7)
        ln(sk, rd + (0, 70), w=1.8, a=0.6)
        wash(sk, np.vstack([rd, (rd + (0, 70))[::-1]]), STONE, 0.2)
        ring_p = (hx + 150, hy + 80)
        R.L(4)
        ln(sk, ell(ring_p[0], ring_p[1] + 12, 12, 14, 270, 14), w=3.0)
        sk.inkfill(ellpoly(ring_p[0], ring_p[1] - 4, 6, 5, 8), a=0.9)
        R.L(7)
        _soft_glow(sk, hx, hy - 60, 520, 360, a=0.4)
        an.update(hound=(hx - 20, hy - 12), ring=ring_p, mouth=(mx, my), road=[tuple(p) for p in rd[::3]],
                  ground=lambda x: float(np.interp(x, rd[::-1, 0], rd[::-1, 1])) + 35, night=0.7,
                  glows=[(hx, hy - 60, 500)], bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    raise ValueError('set_helroad variant: ' + variant)


# =================================================================== S6 the cave (Thokk's cave; Loki bound)
def side_shade(sk, x0, x1, reach, a=0.5, col=DARK, n=4, y0=-60, y1=1140, seed=3):
    """darkness gathering at the left and right edges (cave walls, vignettes): n stacked washes with wavy inner edges"""
    rng = np.random.default_rng(seed)
    ys = np.linspace(y0, y1, 24)
    for d in (-1, 1):
        for k in range(n):
            r = reach * (k + 1) / n
            xs = [(x0 + r if d < 0 else x1 - r) + 12 * math.sin(y / 260.0 + k * 1.3 + d) + rng.uniform(-4, 4) for y in ys]
            edge = np.stack([xs, ys], 1)
            outer = x0 - 140 if d < 0 else x1 + 140
            P = np.vstack([[(outer, y0)], edge, [(outer, y1)]])
            wash(sk, P, col, a / n, k=k + 1 + (n if d > 0 else 0))


def flat_stone(sk, x, y, h=170, w=72, depth=40, a=1.0):
    """a flat stone slab set on its edge, seen a little from the side: a narrow front face and the long side
    receding to the right. (x, y) = middle of its front foot. Returns the top point (x, y_top)."""
    rng = sk.rng
    jt = [rng.uniform(-10, 10) for _ in range(4)]
    front = np.array([(x - w / 2, y), (x - w / 2 - 4, y - h * 0.55), (x - w / 2 + 6, y - h + jt[0]), (x + 4, y - h - 6 + jt[3] * 0.5),
                      (x + w / 2, y - h + jt[1]), (x + w / 2 + 3, y - h * 0.5), (x + w / 2, y)])
    side = np.array([(x + w / 2, y), (x + w / 2 + 3, y - h * 0.5), (x + w / 2, y - h + jt[1]),
                     (x + w / 2 + depth * 1.2, y - h - depth * 0.6 + jt[2]), (x + w / 2 + depth * 2.2, y - h - depth + jt[2] * 0.5),
                     (x + w / 2 + depth * 2.3, y - depth - h * 0.4), (x + w / 2 + depth * 2.2, y - depth)])
    for P, col, wa in ((side, UMBERW, 0.42), (front, STONE, 0.45)):
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=2.6, a=a)
        wash(sk, P, col, wa)
    hatch_lines(sk, side, ang=70, sp=8, w=1.0, a=0.4 * a, total=0.2)
    flick(sk, poly((x - 8, y - h * 0.7), (x + 4, y - h * 0.45), (x - 2, y - h * 0.3)), w=1.1, a=0.6 * a)
    wash(sk, ellpoly(x + depth, y + 4, w + depth, 9, 16), UMBERW, 0.3)
    return (x + depth * 0.4, y - h - depth * 0.3)


def set_cavern(sk, variant='mouth', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=261, **kw):
    """S6 the cave.
    variants:
      'mouth'  Thokk's cave: a broad low cave mouth in a rough, ledged hillside under a grey sky (night 0.3); inside, a
               seat-rock where the giantess sits (anchor 'seat'); outside on the right the slope where the messengers
               stand (anchor 'outside' [(x, y)])
      'bound'  inside the cave (night 0.72): rough rock walls, an overhang above with a knob of rock from which the
               snake hangs (anchor 'snake'), three flat stones set on edge where Loki lies (anchors 'shoulders',
               'hips', 'knees' = the stones' top points; 'face' (x, y) where his face is), Sigyn's place at his head
               ('sigyn'); a thin light falling from a crack above
      'wide'   the same cave, wider and darker: the group small in the dark (anchors as 'bound')
    anchors: ground(x), night, glows"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'mouth':
        R.L(0)
        sky(sk, x0 - 100, x1 + 100, 0, 600, SKYW, 0.35)
        cloud(sk, x0 + W * 0.72, 140, s=1.0, a=0.5)
        cloud(sk, x0 + W * 0.9, 250, s=0.6, a=0.4, flip=-1)
        ridge(sk, [(x0 + W * 0.5, 600), (x0 + W * 0.7, 470), (x0 + W * 0.86, 520), (x1 + 100, 440)], OLIVE, 0.3, w=2.6,
              base=900, shade=0.3, a=0.7)
        R.L(1)
        hill = [(x0 - 120, 120), (x0 + W * 0.18, 160), (x0 + W * 0.36, 260), (x0 + W * 0.55, 430), (x0 + W * 0.7, 640), (x1 + 120, 780)]
        Hh = ridge(sk, hill, STONE, 0.36, w=5.0, base=1400, shade=0.6, crest=0.5)
        top_y = lambda x: float(np.interp(x, Hh[:, 0], Hh[:, 1]))
        mx, my, mw, mh = x0 + W * 0.36, 860, 330, 420
        rockface(sk, lambda x, y: top_y(x) + 40 < y < my + 30, x0 - 60, x1 + 60, min(Hh[:, 1]) + 60, my + 30, cell=165,
                 a=0.65, seed=seed, avoid=lambda x, y: ((x - mx) / (mw * 1.12)) ** 2 + ((y - my + mh * 0.45) / (mh * 0.72)) ** 2 < 1)
        R.L(2)
        mouth = smooth((mx - mw * 1.05, my), (mx - mw * 1.0, my - mh * 0.45), (mx - mw * 0.75, my - mh * 0.8), (mx - mw * 0.3, my - mh * 0.98),
                       (mx + mw * 0.25, my - mh * 0.96), (mx + mw * 0.7, my - mh * 0.72), (mx + mw * 0.98, my - mh * 0.4),
                       (mx + mw * 1.12, my - mh * 0.1), (mx + mw * 1.15, my))
        inn = np.vstack([mouth, [(mx + mw * 1.15, my + 10), (mx - mw * 1.05, my + 10)]])
        sk.occ(inn)
        pen(sk, mouth, 5.4)
        brow = smooth((mx - mw * 0.9, my - mh * 1.02), (mx - mw * 0.3, my - mh * 1.12), (mx + mw * 0.4, my - mh * 1.08),
                      (mx + mw * 0.95, my - mh * 0.85))
        pen(sk, brow, 3.0, 0.8)
        hatch_lines(sk, np.vstack([mouth[2:-2], (mouth[2:-2] - (0, -26))[::-1]]), ang=15, sp=6, w=1.1, a=0.5, total=0.2)
        wash(sk, inn, DARK, 0.62, k=2)
        c_ = np.array([mx, my])
        sk.inkfill((inn - c_) * 0.75 + c_ + (30, 10), a=0.18, dur=1.0)
        hatch_lines(sk, (inn - c_) * 0.92 + c_, ang=80, sp=11, w=1.0, a=0.3, total=0.3)
        # the seat-rock inside, lit a little
        R.L(3)
        rb = rock(sk, mx - 30, my - 8, 150, 70, a=0.8, wa=0.35, cracks=2, w=2.4)
        wash(sk, rb, DARK, 0.45, k=3)
        R.L(4)
        gfn = lambda x: my + 20 + (0.1 * (x - mx) if x > mx else 0.03 * (x - mx)) + 8 * math.sin(x / 170)
        _ground_band(sk, gfn, x0 - 120, x1 + 120, col=UMBERW, wa=0.4, w=3.8)
        _turf_flicks(sk, lambda x, y: True, x0, x1, my + 40, 1075, n=W / 30, h=20, a=0.55)
        for kx in (0.06, 0.62, 0.92):
            xx = x0 + W * kx
            rock(sk, xx, gfn(xx) + rng.uniform(70, 160), rng.uniform(40, 70), rng.uniform(22, 36), wa=0.35)
        R.L(5)
        _soft_glow(sk, mx, my - 120, mw * 0.9, mh * 0.55, a=0.32)
        an.update(seat=(mx - 30, my - 78), mouth=(mx, my), inside=(mx, my - mh * 0.4),
                  outside=[(x0 + W * f, gfn(x0 + W * f)) for f in (0.66, 0.74, 0.82, 0.9)], ground=gfn, night=0.3,
                  glows=[(mx, my - 120, 360)], bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    wide = variant == 'wide'
    sc = 0.6 if wide else 1.0
    cx = x0 + W * 0.5
    R.L(0)
    back = rect(x0 - 120, -40, x1 + 120, 1120)
    sk.occ(back)
    rockface(sk, lambda x, y: True, x0 - 120, x1 + 120, -20, 900, cell=190 * (0.8 if wide else 1.0), a=0.55, seed=seed)
    wash(sk, back, STONE, 0.3)
    wash(sk, back, DARK, 0.35, k=1)
    R.L(1)
    fy = 820 if not wide else 800
    _ground_band(sk, lambda x: fy + 10 * math.sin(x / 190), x0 - 120, x1 + 120, col=UMBERW, wa=0.45, w=3.6)
    for _ in range(int(W / 120)):
        xx = rng.uniform(x0, x1)
        rock(sk, xx, rng.uniform(fy + 60, 1070), rng.uniform(16, 40), rng.uniform(8, 18), a=0.7, wa=0.3, cracks=0, w=1.6)
    # the overhang with its knob of rock
    R.L(2)
    kx = cx - 260 * sc
    oh = smooth((x0 - 120, 420), (x0 + W * 0.12, 330), (kx - 120 * sc, 300 * sc + 60), (kx, 330 * sc + 60 * (1 - sc) + 30),
                (kx + 140 * sc, 250 * sc + 40), (x0 + W * 0.7, 190), (x1 + 120, 280))
    ob = np.vstack([oh, [(x1 + 120, -60), (x0 - 120, -60)]])
    sk.occ(ob)
    pen(sk, oh, 5.0)
    rockface(sk, _inside_poly(ob), x0 - 120, x1 + 120, -40, 420, cell=150, a=0.55, seed=seed + 2)
    hatch_lines(sk, np.vstack([oh, (oh + (0, -40))[::-1]]), ang=10, sp=6, w=1.0, a=0.45, total=0.3)
    wash(sk, ob, DARK, 0.7)
    sk.inkfill(ob, a=0.18, dur=0.8)
    knob = smooth((kx - 60 * sc, snake_y0 := float(np.interp(kx - 60 * sc, oh[:, 0], oh[:, 1])) - 4), (kx - 30 * sc, snake_y0 + 40 * sc),
                  (kx + 10 * sc, snake_y0 + 52 * sc), (kx + 50 * sc, snake_y0 + 20 * sc), (kx + 70 * sc, snake_y0 - 10))
    kb = np.vstack([knob, [(kx + 70 * sc, snake_y0 - 40), (kx - 60 * sc, snake_y0 - 40)]])
    sk.occ(kb)
    pen(sk, knob, 3.6)
    wash(sk, kb, DARK, 0.7)
    hatch_lines(sk, kb, ang=70, sp=6, w=1.0, a=0.45, total=0.15)
    side_shade(sk, x0, x1, W * (0.3 if not wide else 0.36), a=0.6, n=7)
    snake = (kx + 5 * sc, snake_y0 + 50 * sc)
    # the crack of light above
    R.L(3)
    _soft_glow(sk, cx - 80 * sc, fy - 220 * sc, 620 * sc, 380 * sc, a=0.55 if not wide else 0.4)
    # the three stones
    R.L(4)
    tops = []
    for f in (-0.18, 0.0, 0.17):
        tops.append(flat_stone(sk, cx + f * 1000 * sc, fy + 20 * sc, h=170 * sc, w=74 * sc, depth=36 * sc))
    an.update(shoulders=tops[0], hips=tops[1], knees=tops[2], face=(tops[0][0] - 150 * sc, tops[0][1] - 20 * sc),
              snake=snake, sigyn=(tops[0][0] - 300 * sc, fy + 40 * sc), ground=lambda x: fy + 40 * sc, night=0.72 if not wide else 0.78,
              glows=[(cx - 80 * sc, fy - 220 * sc, 520 * sc)], bounds=(x0, x1, 0, 1080))

    def drip(u, L=layer + 30, period=2.4):
        """one drop forming at the fang point fang=(x, y) and falling; call drip(u)(fang, to_y)"""
        def f(fang, to_y):
            ph = (u % period) / period
            x, y = fang
            if ph < 0.6:
                r = 2 + 5 * ph / 0.6
                return [('k', ellpoly(x, y + r, r * 0.8, r, 10), 0.9, L)]
            yy = y + (to_y - y) * ((ph - 0.6) / 0.4) ** 2
            return [('k', ellpoly(x, yy, 4, 7, 10), 0.9, L)]
        return f
    an['dyn'] = {'drip': drip}
    return R.finish(an)


# =================================================================== S7 river and waterfall
def green_tufts(sk, x0, x1, gy, n, dy=(0, 0), s=1.0, a=0.9):
    """grass tufts in the ACCENT ink (the risen green earth only, p60 on): 3-5 fanned blades each"""
    rng = sk.rng
    for _ in range(int(n)):
        x = rng.uniform(x0, x1)
        y = (gy(x) if callable(gy) else gy) + rng.uniform(*dy)
        if y > 1078:
            continue
        hh = 26 * s * rng.uniform(0.6, 1.2) * (0.6 + 0.4 * min(1.0, y / 900))
        for k in range(int(rng.integers(3, 6))):
            lean = (k - 2) * 0.28 + rng.uniform(-0.15, 0.15)
            sk.red(quad((x + k * 2.5, y), (x + k * 2.5 + lean * hh * 0.25, y - hh * 0.6), (x + k * 2.5 + lean * hh * 0.8, y - hh)),
                   w=1.3, a=a, wob=0.15, dur=0.04, adv=0.2)


def set_river(sk, variant='fall', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=271, **kw):
    """S7 the river and the waterfall (Franang's falls): a rock cliff at the left, a fall pouring from a notch in its
    lip into a round pool, the river running away to the right between a far bank and a stony near bank. Day.
    variants: 'fall' (shot 049: the net sweeps the pool), 'new' (the same fall on the new earth: green banks: GREENW
              wash and accent-ink grass, a brighter sky; shots 126-127)
    width 2600 suits the pan downstream.
    anchors: fall_top (x, y) lip of the fall, fall_base (x, y), pool (cx, cy, rx, ry), salmon (x, y) under the fall,
             wade (x, y) where Thor wades (pool middle), net (left (x, y), right (x, y)) a line across the pool,
             river_y, eagle [(x, y)] a flight path left to right, ground(x) near bank; dyn: water(u) the falling water
             and ripples (add every frame)"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    new = variant == 'new'
    hor = 560
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, hor, OCHRE if new else SKYW, 0.4 if new else 0.5)
    cloud(sk, x0 + W * 0.62, 150, s=0.9, a=0.5)
    ridge(sk, [(x0 + W * 0.3, hor), (x0 + W * 0.5, hor - 70), (x0 + W * 0.72, hor - 30), (x1 + 100, hor - 80)], OLIVE, 0.3,
          w=2.6, base=hor + 200, shade=0.3, a=0.7)
    if new:
        wash(sk, np.array([(x0 + W * 0.3, hor), (x0 + W * 0.5, hor - 70), (x0 + W * 0.72, hor - 30), (x1 + 100, hor - 80),
                           (x1 + 100, hor + 100), (x0 + W * 0.3, hor + 100)]), GREENW, 0.25, k=2)
    # the far bank
    R.L(1)
    fb = lambda x: 690 + 8 * math.sin(x / 140)
    G, body = _ground_band(sk, fb, x0 + W * 0.25, x1 + 120, col=GREENW if new else OLIVE, wa=0.3, w=2.8, base=760)
    for xx in np.arange(x0 + W * 0.35, x1, 160):
        xx += rng.uniform(-50, 50)
        if new:
            green_tufts(sk, xx - 20, xx + 20, fb, n=1, dy=(1, 3), s=0.8)
        else:
            _turf_flicks(sk, lambda x, y: True, xx - 30, xx + 30, fb(xx) + 2, fb(xx) + 4, n=4, h=22, a=0.6)
    # the river water
    R.L(2)
    rv = rect(x0 + W * 0.2, 740, x1 + 120, 900)
    sk.occ(rv)
    wash(sk, rv, SEA, 0.36)
    for yy in np.linspace(760, 890, 8):
        for q in dashed(np.array([(x0 + W * 0.25, yy), (x1 + 100, yy + 3)]), rng.uniform(40, 100), rng.uniform(50, 140), rng.uniform(0, 120)):
            flick(sk, q, w=1.1, a=0.45)
    # the cliff
    R.L(3)
    cliff = smooth((x0 - 120, 60), (x0 + W * 0.08, 110), (x0 + W * 0.16, 150), (x0 + W * 0.2, 200), (x0 + W * 0.255, 190),
                   (x0 + W * 0.3, 240), (x0 + W * 0.33, 520), (x0 + W * 0.35, 760), (x0 + W * 0.37, 1150))
    cb = np.vstack([cliff, [(x0 - 120, 1150)]])
    sk.occ(cb)
    pen(sk, cliff, 5.0)
    lip = (x0 + W * 0.228, 196)
    fw = W * 0.05
    rockface(sk, _inside_poly(cb), x0 - 120, x0 + W * 0.37, 160, 1080, cell=150, a=0.6, seed=seed,
             avoid=lambda x, y: abs(x - lip[0]) < fw * 0.75 and y < 800)
    wash(sk, cb, STONE, 0.4)
    wash(sk, cb, UMBERW, 0.15, k=1)
    if new:
        ct = cliff[cliff[:, 1] < 250]
        cap = np.vstack([ct, (ct + (0, 34))[::-1]])
        wash(sk, cap, GREENW, 0.5, k=2)
        green_tufts(sk, x0 - 60, lip[0] - fw * 0.6, lambda x: float(np.interp(x, ct[:, 0], ct[:, 1])), n=12, dy=(1, 4))
    # the fall
    R.L(4)
    pool = (x0 + W * 0.3, 800, W * 0.13, 58)
    fall = np.array([(lip[0] - fw / 2, lip[1]), (lip[0] + fw / 2, lip[1] - 4), (lip[0] + fw * 0.62, pool[1] - 10), (lip[0] - fw * 0.62, pool[1] - 10)])
    sk.occ(fall)
    ln(sk, seg(fall[0], fall[3]), w=2.2)
    ln(sk, seg(fall[1], fall[2]), w=2.2)
    wash(sk, fall, SEA, 0.18)
    for k in range(9):
        f = (k + 0.5) / 9
        xa = fall[0][0] + (fall[1][0] - fall[0][0]) * f
        xb = fall[3][0] + (fall[2][0] - fall[3][0]) * f
        for q in dashed(seg((xa, lip[1] + 6), (xb, pool[1] - 14)), rng.uniform(60, 140), rng.uniform(16, 40), rng.uniform(0, 100)):
            flick(sk, q, w=1.1, a=0.5)
    # the pool and its foam
    pe = ellpoly(pool[0], pool[1], pool[2], pool[3], 40)
    wash(sk, pe, HIC, 0.3)
    wash(sk, ellpoly(lip[0], pool[1] - 8, fw * 1.1, 16, 20), HIC, 0.5, k=1)
    for r_ in (0.3, 0.55, 0.8):
        for q in dashed(ell(pool[0] - pool[2] * 0.4, pool[1] - 8, pool[2] * r_ * 0.6, pool[3] * r_ * 0.6, 0, 0), 30, 22):
            flick(sk, q, w=1.0, a=0.45)
    # the near bank
    R.L(5)
    nb = lambda x: 905 + 10 * math.sin(x / 120)
    _ground_band(sk, nb, x0 - 120, x1 + 120, col=GREENW if new else UMBERW, wa=0.26 if new else 0.35, w=3.6)
    if new:
        wash(sk, rect(x0 - 120, 900, x1 + 120, 1100), OCHRE, 0.12, k=1)
    for _ in range(int(W / 110)):
        xx = rng.uniform(x0 + W * 0.36, x1)
        rock(sk, xx, nb(xx) + rng.uniform(20, 160), rng.uniform(26, 60), rng.uniform(12, 26), a=0.85, wa=0.32, cracks=1, w=2.0)
    if new:
        green_tufts(sk, x0 - 60, x1 + 60, nb, n=W / 45, dy=(15, 170))
    else:
        _turf_flicks(sk, lambda x, y: True, x0 + W * 0.36, x1, 930, 1075, n=W / 40, h=18, a=0.5)
    for _ in range(4):
        xx = rng.uniform(x0 + W * 0.45, x1 - 100)
        rock(sk, xx, rng.uniform(800, 870), rng.uniform(26, 44), rng.uniform(10, 18), a=0.8, wa=0.3, cracks=0, w=1.8)
    an.update(fall_top=lip, fall_base=(lip[0], pool[1] - 10), pool=pool, salmon=(lip[0] + 40, pool[1] + 10),
              wade=(pool[0] + 40, pool[1] + 30), net=((pool[0] - pool[2] * 0.4, pool[1] + 40), (pool[0] + pool[2] * 1.6, pool[1] + 20)),
              river_y=800, eagle=[(x0 + W * 0.05, 300), (x0 + W * 0.3, 240), (x0 + W * 0.6, 280), (x1 - 100, 220)],
              ground=nb, night=0.0, bounds=(x0, x1, 0, 1080))

    def water(u, L=layer + 9):
        out = []
        r = np.random.default_rng(seed)
        for k in range(7):
            f = (k + 0.5) / 7
            xa = fall[0][0] + (fall[1][0] - fall[0][0]) * f
            xb = fall[3][0] + (fall[2][0] - fall[3][0]) * f
            P = seg((xa, lip[1] + 6), (xb, pool[1] - 14), 30)
            for q in dashed(P, 70, 50, phase=-(u * 520 + r.uniform(0, 120)) % 120):
                out.append(('s', q, 1.4, 0.55, L))
        for j in range(3):
            ph = ((u * 0.5 + j / 3) % 1.0)
            out.append(('s', arc(lip[0], pool[1] - 6, fw * (0.6 + 1.6 * ph), 8 + 20 * ph, 200, 340, 16), 1.2, 0.6 * (1 - ph), L))
        return out
    an['dyn'] = {'water': water}
    return R.finish(an)


# =================================================================== S8 a Midgard farmstead
def longhouse(sk, x, y, L=900, s=1.0, snow=False, icicles=False, a=1.0, door=True, wa=1.0):
    """a Viking-age farm longhouse seen from the side: bowed turf-and-stone walls, a boat-shaped turf roof (low at the
    ends, high in the middle) with a smoke hole, a door with a timber frame. snow=True: snow lies on the roof (a white
    lifted wash and a lumpy outline); icicles=True: icicles along the eave. (x, y) = middle of the foot of the long
    wall. Returns dict(door=(x, y), eave=[(x, y)], roof_top=y, ends=(x0, x1))."""
    rng = sk.rng
    hw = L / 2
    wh = 110 * s
    eave = np.array([(xx, y - wh + 12 * s * ((xx - x) / hw) ** 2) for xx in np.linspace(x - hw - 30 * s, x + hw + 30 * s, 40)])
    ridge_ = np.array([(xx, y - wh - 190 * s + 70 * s * ((xx - x) / hw) ** 2) for xx in np.linspace(x - hw + 40 * s, x + hw - 40 * s, 40)])
    roof = np.vstack([eave, ridge_[::-1]])
    wall = np.vstack([eave[2:-2], [(x + hw, y), (x - hw, y)]])
    sk.occ(wall)
    ln(sk, seg((x - hw, y), (x + hw, y)), w=2.6 * s ** 0.5, a=a)
    ln(sk, seg(eave[2], (x - hw, y)), w=2.6 * s ** 0.5, a=a)
    ln(sk, seg(eave[-3], (x + hw, y)), w=2.6 * s ** 0.5, a=a)
    # turf blocks in herring-bone courses with a stone footing
    for r_, yy in enumerate(np.arange(y - wh + 26 * s, y - 24 * s, 22 * s)):
        for xx in np.arange(x - hw + 16 * s, x + hw - 16 * s, 34 * s):
            d = 1 if r_ % 2 else -1
            flick(sk, seg((xx, yy), (xx + d * 12 * s, yy + 14 * s)), w=1.0, a=0.45 * a)
    for xx in np.arange(x - hw + 20 * s, x + hw - 10 * s, 52 * s):
        P = ellpoly(xx + rng.uniform(-4, 4) * s, y - 12 * s, 24 * s, 11 * s, 10)
        ln(sk, np.vstack([P[:7], ]), w=1.2, a=0.6 * a)
    wash(sk, wall, UMBERW, 0.38 * wa)
    out = {}
    if door:
        dx = x + hw * 0.12
        dr = rect(dx - 34 * s, y - wh + 18 * s, dx + 34 * s, y)
        sk.occ(dr)
        ln(sk, np.vstack([dr, dr[:1]]), w=2.4 * s ** 0.5, a=a)
        for xx in (dx - 34 * s, dx + 34 * s):
            pp = rect(xx - 7 * s, y - wh + 8 * s, xx + 7 * s, y)
            sk.occ(pp)
            ln(sk, np.vstack([pp, pp[:1]]), w=1.8 * s ** 0.5, a=a)
            wash(sk, pp, UMBERW, 0.5 * wa)
        wash(sk, dr, DARK, 0.6 * wa)
        out['door'] = (dx, y)
    sk.occ(roof)
    pen(sk, eave, 3.2 * s ** 0.5, a)
    pen(sk, ridge_, 3.6 * s ** 0.5, a)
    ln(sk, seg(eave[0], ridge_[0]), w=2.4 * s ** 0.5, a=a)
    ln(sk, seg(eave[-1], ridge_[-1]), w=2.4 * s ** 0.5, a=a)
    if not snow:
        inside = _inside_poly(roof)
        _turf_flicks(sk, inside, x - hw - 30 * s, x + hw + 30 * s, ridge_[:, 1].min(), y - wh + 12 * s, n=int(L / 9), h=12 * s, a=0.5 * a)
        wash(sk, roof, OLIVE, 0.36 * wa)
        wash(sk, np.vstack([eave, (eave + (0, -30 * s))[::-1]]), UMBERW, 0.25 * wa, k=1)
    else:
        cap = np.array([(px, py - 18 * s + 6 * s * math.sin(px / 23.0)) for px, py in ridge_])
        sn = np.vstack([cap, eave[::-1] + (0, -4 * s)])
        sk.occ(sn)
        ln(sk, cap, w=2.0, a=a)
        for k in range(len(eave) // 4):
            p = eave[k * 4]
            flick(sk, arc(p[0], p[1] - 4 * s, 12 * s, 6 * s, 0, 180, 6), w=1.2, a=0.6 * a)
        wash(sk, sn, HIC, 0.55)
        wash(sk, np.vstack([eave, (eave + (0, -26 * s))[::-1]]), STONE, 0.15, k=1)
    # smoke hole
    sh = (x - hw * 0.2, float(np.interp(x - hw * 0.2, ridge_[:, 0], ridge_[:, 1])))
    hole = rect(sh[0] - 18 * s, sh[1] - 16 * s, sh[0] + 18 * s, sh[1] + 4 * s)
    sk.occ(hole)
    ln(sk, np.vstack([hole, hole[:1]]), w=1.8 * s ** 0.5, a=a)
    wash(sk, hole, DARK, 0.5 * wa)
    if icicles:
        for px, py in eave[1:-1:1]:
            for j in range(int(rng.integers(1, 3))):
                xx = px + rng.uniform(-6, 6) * s
                hh = rng.uniform(16, 52) * s
                P = np.array([(xx - 3.5 * s, py), (xx + 0.5 * s, py + hh), (xx + 3.5 * s, py)])
                sk.occ(P)
                ln(sk, P, w=1.2, a=0.85 * a)
                wash(sk, P, HIC, 0.5)
    out.update(eave=[tuple(p) for p in eave], roof_top=float(ridge_[:, 1].min()), ends=(x - hw, x + hw),
               smoke=sh)
    return out


def iron_pot(sk, x, y, s=1.0, a=1.0):
    """a three-legged iron cooking pot on the ground. (x, y) = its foot"""
    b = np.vstack([arc(x, y - 44 * s, 40 * s, 34 * s, 0, 180, 18)])
    rim = ellpoly(x, y - 46 * s, 40 * s, 9 * s, 18)
    body = np.vstack([b, rim[::-1]])
    sk.occ(np.vstack([b, [(x - 40 * s, y - 46 * s)]]))
    ln(sk, b, w=2.2, a=a)
    ln(sk, np.vstack([rim, rim[:1]]), w=1.8, a=a)
    for d in (-1, 0, 1):
        ln(sk, seg((x + d * 22 * s, y - 16 * s), (x + d * 28 * s, y)), w=2.2, a=a)
    ln(sk, arc(x, y - 46 * s, 46 * s, 40 * s, 200, 340, 14), w=1.4, a=0.8 * a)
    wash(sk, np.vstack([b, [(x - 40 * s, y - 46 * s)]]), IRON, 0.6)
    return (x + 30 * s, y - 40 * s)


def standing_stone(sk, x, y, h=150, a=1.0):
    P = smooth((x - 30, y + 2), (x - 34, y - h * 0.6), (x - 14, y - h), (x + 16, y - h * 0.94), (x + 30, y - h * 0.4), (x + 28, y + 2))
    sk.occ(np.vstack([P, [(x, y + 6)]]))
    ln(sk, P, w=2.6, a=a)
    hatch_lines(sk, np.vstack([P[len(P) // 2:], [(x + 4, y)]]), ang=70, sp=6, w=1.0, a=0.4 * a, total=0.15)
    wash(sk, P, STONE, 0.45)
    flick(sk, poly((x - 8, y - h * 0.8), (x + 2, y - h * 0.55), (x - 6, y - h * 0.3)), w=1.1, a=0.6 * a)
    return (x + 26, y - h * 0.7)


def set_farm(sk, variant='thaw', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=281, **kw):
    """S8 a Midgard farmstead: a turf-roofed longhouse and a smaller byre, wattle fences, a bare tree, a standing stone,
    an iron pot by the door, tracks running out to the four edges of the frame across stone-walled fields.
    variants:
      'thaw'    grey day: icicles on the eaves, puddles on the tracks; dyn drips(u) water running and dropping from
                the eaves and from the things that weep (anchor 'weepers' [(x, y)]: stone, tree, pot)
      'eave'    close: the turf eave with long icicles, the wall below, a wet stone on the ground; dyn drips(u)
      'winter'  deep winter: snow on the roofs and fields, drifts against the walls, fence-tops showing, a pale sun
                disc with no ochre in it; dyn snow(u, k, edges=True) snow driving in from all four edges
      'yard'    the doorway close in the snow: threshold, frame posts, the eave above; anchors left, right (the two
                men face each other across the threshold)
      'flooded' the sea run over the fields: the house standing in water, fence-tops and the tree in the flood, waves;
                anchor 'serpent' (x, y) where the serpent's head rises far right (night 0.45)
      'hall'    a summer hall inside at night, plain line: the long hearth with a fire (ochre wash, glow), the benches,
                a carved post; anchors speaker (x, y), listeners [(x, y)] bench seat points (behind_layer)
    common anchors: door (x, y), roads [polylines], ground(x), weepers, night; dyn crack(u, k): a crack running across
    the field (k 0..1), for shot 052"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'hall':
        posts = [x0 + W * 0.08, x0 + W * 0.62]
        fy = _hall_shell(sk, R, x0, W, posts=posts, wash_k=0.55, hearth=(x0 + W * 0.3, x0 + W * 0.56))
        R.L(6)
        # the carved post: spirals and a knot band on the right-hand roof post
        px = posts[1]
        for yy in np.arange(300, 820, 110):
            th = np.linspace(0, 3 * math.pi, 30)
            flick(sk, np.stack([px + np.cos(th) * th * 1.8, yy + np.sin(th) * th * 1.8], 1), w=1.2, a=0.8)
        fx, fyy = x0 + W * 0.43, fy + 40
        R.L(7)
        _soft_glow(sk, fx, fyy - 160, 700, 420, a=0.65)
        listeners = [(xx, 740) for xx in np.arange(x0 + 140, x1 - 80, 120) if abs(xx - px) > 70 and abs(xx - posts[0]) > 70]
        an.update(speaker=(x0 + W * 0.22, fy), listeners=listeners, fire=(fx, fyy), behind_layer=layer + 4,
                  ground=lambda x: fy, floor=fy, posts=posts, night=0.55, glows=[(fx, fyy - 160, 700)],
                  bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'fire': lambda u, k=1.0, L=layer + 8: flame_items(fx - 60, fyy, u, s=2.0, k=k, seed=1, glow=False)
                     + flame_items(fx + 50, fyy + 4, u, s=1.7, k=k, seed=4, glow=False)}
        # a still fire for frames without dyn
        R.L(4)
        flame(sk, fx - 60, fyy, s=2.0, seed=1)
        flame(sk, fx + 50, fyy + 4, s=1.7, seed=4)
        return R.finish(an)
    if variant in ('eave', 'yard'):
        return _farm_close(sk, R, x0, W, an, variant, seed, layer)
    winter = variant == 'winter'
    flooded = variant == 'flooded'
    thaw = variant == 'thaw'
    hor = 500
    R.L(0)
    if flooded:
        stars(sk, x0, x1, 20, 300, n=int(W / 80), a=0.4, seed=seed)
    sky(sk, x0 - 100, x1 + 100, 0, hor, STONE if not winter else SKYW, 0.35)
    if winter:
        sun = ell(x0 + W * 0.76, 190, 58, 58, 0, 6)
        ln(sk, sun, w=1.6, a=0.55)
        wash(sk, ellpoly(x0 + W * 0.76, 190, 56, 56, 30), HIC, 0.4)
    else:
        cloud(sk, x0 + W * 0.25, 140, s=1.0, a=0.5)
        cloud(sk, x0 + W * 0.7, 210, s=0.8, a=0.45, flip=-1)
    hl = ridge(sk, [(x0 - 100, hor + 10), (x0 + W * 0.2, hor - 60), (x0 + W * 0.45, hor - 20), (x0 + W * 0.7, hor - 80),
                    (x1 + 100, hor - 30)], OLIVE if not winter else STONE, 0.3 if not winter else 0.12, w=2.6, base=hor + 100,
               shade=0.3, a=0.75)
    if winter:
        wash(sk, np.vstack([hl, [(x1 + 100, hor + 100), (x0 - 100, hor + 100)]]), HIC, 0.3, k=3)
    R.L(1)
    gfn0 = lambda x: hor + 40 + 6 * math.sin(x / 200)
    _ground_band(sk, gfn0, x0 - 120, x1 + 120, col=UMBERW if not winter else STONE, wa=0.25 if not winter else 0.1, w=2.8)
    if winter:
        wash(sk, rect(x0 - 120, hor + 30, x1 + 120, 1100), HIC, 0.4, k=2)
    # fields with stone walls (dykes) and the tracks
    yard = (x0 + W * 0.47, 720)
    roads = [smooth(yard, (x0 + W * 0.25, 760), (x0 - 120, 800)), smooth(yard, (x0 + W * 0.75, 745), (x1 + 120, 770)),
             smooth(yard, (x0 + W * 0.36, 900), (x0 + W * 0.22, 1120)), smooth(yard, (x0 + W * 0.6, 900), (x0 + W * 0.78, 1120))]
    for rd in roads:
        wd = np.interp(rd[:, 1], [700, 1100], [10, 60])
        ln(sk, rd + strip_offset(rd, 1) * wd[:, None], w=1.6, a=0.65)
        ln(sk, rd - strip_offset(rd, 1) * wd[:, None], w=1.6, a=0.65)
        if not winter:
            wash(sk, np.vstack([rd + strip_offset(rd, 1) * wd[:, None], (rd - strip_offset(rd, 1) * wd[:, None])[::-1]]), STONE, 0.22)
    for yy in (640, 820, 1000):
        P = np.array([(x, yy + 30 * math.sin(x / 400.0 + yy)) for x in np.linspace(x0 - 100, x1 + 100, 40)])
        for q in dashed(P, rng.uniform(300, 600), rng.uniform(40, 90), rng.uniform(0, 300)):
            for p in q[::2]:
                sk.inkfill(ellpoly(p[0] + rng.uniform(-3, 3), p[1], 8 * (yy / 800), 5 * (yy / 800), 8), a=0.5, dur=0.05)
            flick(sk, q + (0, -6), w=1.0, a=0.4)
    if thaw:
        for rd in roads:
            for f in (0.35, 0.7):
                p = rd[int(f * (len(rd) - 1))]
                pd = ellpoly(p[0], p[1], 40 * p[1] / 800, 8 * p[1] / 800, 16)
                wash(sk, pd, SEA, 0.4)
                flick(sk, seg((p[0] - 18, p[1]), (p[0] + 16, p[1])), w=1.0, a=0.5)
    if not winter and not flooded:
        _turf_flicks(sk, lambda x, y: True, x0, x1, hor + 60, 1075, n=W / 22, h=14, a=0.4)
    # the bare tree, the byre, the house, the fences
    R.L(2)
    tree = oak(sk, x0 + W * 0.1, 690, h=420, bare=True, seed=seed + 1)
    by = longhouse(sk, x0 + W * 0.79, 650, L=360, s=0.75, snow=winter, icicles=thaw, door=True)
    H_ = longhouse(sk, x0 + W * 0.44, 680, L=820, s=1.0, snow=winter, icicles=thaw)
    R.L(3)
    for (fa, fb_) in (((x0 + W * 0.18, 700), (x0 + W * 0.3, 760)), ((x0 + W * 0.6, 690), (x0 + W * 0.7, 700))):
        for f in np.linspace(0, 1, 7):
            px = fa[0] + (fb_[0] - fa[0]) * f
            py = fa[1] + (fb_[1] - fa[1]) * f
            ln(sk, seg((px, py), (px + rng.uniform(-2, 2), py - 60)), w=2.0, a=0.85)
        for dy in (-18, -38):
            ln(sk, smooth((fa[0], fa[1] + dy), ((fa[0] + fb_[0]) / 2, (fa[1] + fb_[1]) / 2 + dy + 4), (fb_[0], fb_[1] + dy)), w=1.4, a=0.7)
    stone_p = standing_stone(sk, x0 + W * 0.63, 860, h=170)
    pot_p = iron_pot(sk, H_['door'][0] + 120, 700, s=0.9)
    if winter:
        R.L(4)
        hx0, hx1 = H_['ends']
        for (da, db_, hh) in ((hx0 - 90, hx0 + 260, 70), (hx0 + 330, hx0 + 560, 34), (hx1 - 260, hx1 + 90, 62),
                              (by['ends'][0] - 60, by['ends'][1] + 60, 40)):
            yb = 684 if da < hx1 + 100 else 654
            xs = np.linspace(da, db_, 24)
            drift = np.array([(x, yb - hh * math.sin(math.pi * (x - da) / (db_ - da)) ** 0.7 + 3 * math.sin(x / 17.0)) for x in xs])
            dbp = np.vstack([drift, [(db_, yb + 6), (da, yb + 6)]])
            sk.occ(dbp)
            ln(sk, drift, w=2.0)
            wash(sk, dbp, HIC, 0.5)
            for p in drift[4:-4:6]:
                flick(sk, arc(p[0], p[1] + 12, 18, 5, 200, 340, 8), w=1.0, a=0.4)
    if flooded:
        R.L(5)
        wl = 700
        water = np.vstack([np.array([(x, wl + 6 * math.sin(x / 60.0)) for x in np.linspace(x0 - 120, x1 + 120, 60)]),
                           [(x1 + 120, 1120), (x0 - 120, 1120)]])
        sk.occ(water)
        pen(sk, water[:60], 2.4)
        wash(sk, water, SEA, 0.45)
        for yy in np.linspace(wl + 20, 1060, 12):
            P = np.array([(x, yy + 8 * math.sin(x / 70.0 + yy)) for x in np.linspace(x0 - 100, x1 + 100, 50)])
            for q in dashed(P, rng.uniform(60, 140), rng.uniform(40, 120), rng.uniform(0, 100)):
                flick(sk, q, w=1.2, a=0.5)
        for xx in np.linspace(x0 + W * 0.15, x0 + W * 0.33, 6):
            ln(sk, seg((xx, wl + 40), (xx, wl - 10)), w=2.0)
        an['serpent'] = (x0 + W * 0.86, 300)
    def ground(x):
        return 720 + 0.06 * abs(x - yard[0])
    an.update(door=H_['door'], house=H_, byre=by, yard=yard, roads=roads, ground=ground,
              weepers=[stone_p, pot_p, (x0 + W * 0.1, 560)], tree=(x0 + W * 0.1, 690),
              night=0.45 if flooded else (0.08 if thaw else 0.0), bounds=(x0, x1, 0, 1080))
    eaves = H_['eave'] + by['eave']
    an['dyn'] = {'drips': lambda u, L=layer + 9: _drip_items(eaves if thaw else [], an['weepers'], u, L),
                 'snow': lambda u, k=1.0, edges=True, L=layer + 30: snow_items(x0, x1, 0, 1080, u, k=k, L=L, edges=edges),
                 'crack': lambda u, k=1.0, L=layer + 9: _crack_items(x0 + W * 0.2, 960, x0 + W * 0.85, 880, k, L, seed)}
    return R.finish(an)


def _drip_items(eaves, weepers, u, L, seed=5):
    """drops falling from eave points and single drops running down the things that weep"""
    rng = np.random.default_rng(seed)
    out = []
    for i, (x, y) in enumerate(eaves[1:-1:3]):
        per = rng.uniform(1.2, 2.2)
        ph = ((u + rng.uniform(0, per)) % per) / per
        yy = y + 40 + 260 * ph ** 2
        out.append(('k', ellpoly(x, yy, 2.4, 4.2, 8), 0.8 * (1 - ph * 0.5), L))
    for (x, y) in weepers:
        ph = (u * 0.25 + x * 0.001) % 1.0
        out.append(('s', seg((x, y), (x + 1, y + 70 * ph), 6), 1.4, 0.7, L))
        out.append(('k', ellpoly(x + 1, y + 70 * ph + 4, 3.2, 5, 8), 0.85, L))
    return out


def _crack_items(xa, ya, xb, yb, k, L, seed):
    if k <= 0.01:
        return []
    rng = np.random.default_rng(seed)
    pts = [(xa + (xb - xa) * f, ya + (yb - ya) * f + rng.uniform(-14, 14)) for f in np.linspace(0, 1, 18)]
    P = cut(np.array(pts), k)
    out = [('s', P, 2.6, 0.95, L)]
    for i in range(2, len(P) - 1, 3):
        q = P[i]
        out.append(('s', np.array([q, q + (rng.uniform(-20, 20), rng.uniform(8, 22))]), 1.4, 0.8, L))
    return out


def _farm_close(sk, R, x0, W, an, variant, seed, layer):
    rng = sk.rng
    x1 = x0 + W
    yard = variant == 'yard'
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, 600, STONE, 0.25)
    R.L(1)
    gy = 900
    # the wall
    wall = rect(x0 - 120, 300, x1 + 120, gy)
    sk.occ(wall)
    if yard:
        for r_, yy in enumerate(np.arange(330, gy - 40, 34)):
            for xx in np.arange(x0 - 100, x1 + 100, 56):
                d = 1 if r_ % 2 else -1
                flick(sk, seg((xx, yy), (xx + d * 20, yy + 24)), w=1.2, a=0.45)
    else:
        x = x0 - 120
        while x < x1 + 120:
            flick(sk, seg((x, 300), (x + rng.uniform(-2, 2), gy)), w=1.3, a=0.55)
            x += rng.uniform(46, 64)
    wash(sk, wall, UMBERW, 0.38)
    # the eave: thick turf above
    R.L(2)
    eave = np.array([(x, 300 + 10 * math.sin(x / 300.0)) for x in np.linspace(x0 - 120, x1 + 120, 40)])
    tb = np.vstack([eave, [(x1 + 120, -60), (x0 - 120, -60)]])
    sk.occ(tb)
    pen(sk, eave, 4.4)
    _turf_flicks(sk, _inside_poly(tb), x0 - 120, x1 + 120, 0, 300, n=W / 8, h=18, a=0.5)
    for yy in (120, 210):
        ln(sk, np.array([(x, yy + 12 * math.sin(x / 200.0 + yy)) for x in np.linspace(x0 - 120, x1 + 120, 30)]), w=1.4, a=0.5)
    wash(sk, tb, OLIVE, 0.36 if not yard else 0.1)
    if yard:
        cap = np.array([(x, 300 - 30 - 8 * math.sin(x / 41.0)) for x in np.linspace(x0 - 120, x1 + 120, 40)])
        wash(sk, np.vstack([cap, [(x1 + 120, -60), (x0 - 120, -60)]]), HIC, 0.5)
    icp = []
    if not yard:
        for p in eave[1:-1]:
            for j in range(int(rng.integers(1, 4))):
                xx = p[0] + rng.uniform(-14, 14)
                hh = rng.uniform(40, 170)
                P = np.array([(xx - 7, p[1]), (xx + 1, p[1] + hh), (xx + 7, p[1])])
                sk.occ(P)
                ln(sk, P, w=1.6)
                flick(sk, seg((xx - 2, p[1] + 6), (xx, p[1] + hh * 0.6)), w=0.9, a=0.5)
                wash(sk, P, HIC, 0.5)
                icp.append((xx + 1, p[1] + hh))
    R.L(3)
    gfn = lambda x: gy + 8 * math.sin(x / 160)
    _ground_band(sk, gfn, x0 - 120, x1 + 120, col=UMBERW if not yard else STONE, wa=0.35 if not yard else 0.12, w=3.6)
    if yard:
        wash(sk, rect(x0 - 120, gy, x1 + 120, 1100), HIC, 0.4, k=2)
        dx = x0 + W * 0.5
        R.L(4)
        dr = rect(dx - 110, 380, dx + 110, gy)
        sk.occ(dr)
        wash(sk, dr, DARK, 0.75)
        sk.inkfill(dr, a=0.25)
        for xx in (dx - 130, dx + 110):
            _plank_rect(sk, xx, 340, xx + 20, gy + 6, wa=0.5, w=2.6, grain=3)
        _plank_rect(sk, dx - 150, 330, dx + 150, 380, wa=0.5, w=2.8, grain=3)
        th = rect(dx - 140, gy - 4, dx + 140, gy + 22)
        _plank_rect(sk, *th[0], *th[2], wa=0.45, w=2.6, grain=2)
        for p in np.linspace(x0, x1, 10):
            flick(sk, arc(p + rng.uniform(-40, 40), gy + rng.uniform(30, 150), 40, 8, 200, 340, 10), w=1.1, a=0.45)
        an.update(door=(dx, gy), left=(dx - 330, gy + 60), right=(dx + 330, gy + 60), ground=lambda x: gy + 60,
                  night=0.1, bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'snow': lambda u, k=1.0, edges=False, L=layer + 30: snow_items(x0, x1, 0, 1080, u, k=k, L=L, edges=edges)}
        return R.finish(an)
    R.L(4)
    rb = rock(sk, x0 + W * 0.62, 990, 120, 60, a=0.9, wa=0.4, cracks=2, w=2.6)
    wash(sk, ellpoly(x0 + W * 0.62, 1000, 200, 20, 20), SEA, 0.35)
    for _ in range(int(W / 70)):
        xx = rng.uniform(x0, x1)
        wash(sk, ellpoly(xx, rng.uniform(930, 1070), rng.uniform(30, 70), 6, 12), SEA, 0.35, k=1)
    an.update(icicles=icp, stone=(x0 + W * 0.62, 930), ground=gfn, weepers=[(x0 + W * 0.62, 935)], night=0.08,
              bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'drips': lambda u, L=layer + 9: _drip_items([(p[0], p[1] - 40) for p in icp[::2]], an['weepers'], u, L)}
    return R.finish(an)


# =================================================================== S9 the sky
def haze_band(sk, x0, x1, y, h, col=UMBERW, a=0.3, n=3, seed=0):
    """a soft horizontal band of haze or smoke: n stacked washes with wavy upper AND lower edges, densest in the middle"""
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, max(24, int((x1 - x0) / 30)))
    for k in range(n):
        f = 1 - k / n
        top = np.array([(x, y - h * f / 2 + 18 * math.sin(x / 150.0 + k + seed) + rng.uniform(-6, 6)) for x in xs])
        bot = np.array([(x, y + h * f / 2 + 18 * math.sin(x / 130.0 + 2 * k + seed) + rng.uniform(-6, 6)) for x in xs])
        wash(sk, np.vstack([top, bot[::-1]]), col, a / n, k=k + 1 + seed % 7)


def dotted_throne(sk, x, y, s=1.0, a=0.8, dash=9.0, gap=9.0):
    """the 'mighty one' (shot 141): an empty high seat begun in dotted line only. (x, y) = its foot"""
    w2, sh, bh, ph = 120 * s, 120 * s, 240 * s, 420 * s
    ys = y - sh
    shapes = [rect(x - w2, ys - bh, x + w2, ys), rect(x - w2 - 10 * s, ys, x + w2 + 10 * s, y)]
    for d in (-1, 1):
        px = x + d * (w2 + 26 * s)
        shapes.append(rect(px - 15 * s, y - ph, px + 15 * s, y))
    for k, P in enumerate(shapes):
        Q = np.vstack([P, P[:1]])
        if k == 0:
            Q = Q[:4]       # left unfinished: the back's top-left corner never closes
        for q in dashed(np.vstack([seg(Q[i], Q[i + 1]) for i in range(len(Q) - 1)]), dash * s ** 0.5, gap * s ** 0.5):
            ln(sk, q, w=2.0, a=a, wob=0.1)


def set_sky(sk, variant='chase', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
            seed=291, **kw):
    """S9 the sky: open composition space for the sun, the wolves and the riders (their rigs come from beasts.py and
    cast.py), with a low strip of land far below.
    variants:
      'chase'    day: a high ochre-washed sky with long strata of cloud (best at width 2600); anchor arc(f) -> (x, y)
                 the sun's path, f 0..1 left to right. The ochre draining at p31 is the chapter's night value going up.
      'dark'     umber (night 0.8): the emptied sky over a dark land strip; dyn stars(u, k): the stars, k 0..1 of them
                 gone out one by one (each lifted from the paper)
      'split'    night: the southern sky torn along a jagged line, bare bright paper showing through the tear (anchor
                 'gap' (x, y) where the riders pour through, 'tear' polyline), smoke-dark bands
      'bifrost'  night: the bridge drawn in fine parallel ink lines with pale washes between them (no rainbow colours):
                 dyn bridge(u, k): k=0 whole; k>0 it breaks near anchor 'break' and the strands fall (k 1: gone)
      'daughter' day over the green earth: ochre back in the sky, green hills (GREENW, accent grass); anchor arc(f)
      'dim'      536: a sun over a northern coast and a field of thin grain; dyn veil(k): horizontal grey-brown strokes
                 veil the disc until (k=1) only a dim ring is left
    anchors: arc, horizon, ground(x), night"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    hor = 960

    def arcf(f, top=230, bot=860):
        return (x0 + 120 + (W - 240) * f, bot - (bot - top) * math.sin(math.pi * f))
    if variant in ('chase', 'daughter'):
        R.L(0)
        soft_band(sk, x0 - 120, x1 + 120, 0, hor, OCHRE, 0.38 if variant == 'chase' else 0.3, n=3, amp=20, seed=seed)
        wash(sk, rect(x0 - 120, -40, x1 + 120, hor), OCHRE, 0.12, k=5)
        for k in range(7):
            yy = rng.uniform(150, 800)
            xa = rng.uniform(x0 - 100, x1 - 600)
            Lc = rng.uniform(500, 1100)
            P = np.array([(x, yy + 10 * math.sin((x - xa) / 160.0)) for x in np.linspace(xa, xa + Lc, 30)])
            ln(sk, P, w=1.6, a=0.45)
            ln(sk, P[3:-6] + (40, 12), w=1.1, a=0.3)
        cloud(sk, x0 + W * 0.2, 820, s=0.8, a=0.45)
        cloud(sk, x0 + W * 0.78, 760, s=0.7, a=0.4, flip=-1)
        R.L(1)
        green = variant == 'daughter'
        hl = ridge(sk, [(x0 - 120, hor), (x0 + W * 0.2, hor - 40), (x0 + W * 0.4, hor - 10), (x0 + W * 0.65, hor - 50),
                        (x1 + 120, hor - 15)], GREENW if green else OLIVE, 0.4 if green else 0.32, w=2.8, base=1200, shade=0.3)
        if green:
            green_tufts(sk, x0, x1, lambda x: float(np.interp(x, hl[:, 0], hl[:, 1])), n=W / 60, dy=(4, 40), s=0.7)
        an.update(arc=arcf, horizon=hor, ground=lambda x: float(np.interp(x, hl[:, 0], hl[:, 1])), night=0.0,
                  bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    if variant == 'dark':
        R.L(1)
        hl = ridge(sk, [(x0 - 120, hor), (x0 + W * 0.3, hor - 30), (x0 + W * 0.7, hor - 10), (x1 + 120, hor - 40)], DARK, 0.6,
                   w=2.6, base=1200, shade=0.2)
        r = np.random.default_rng(seed)
        S_ = [(r.uniform(x0, x1), 40 + (hor - 120) * r.uniform(0, 1) ** 1.2, r.uniform(2.6, 4.8), r.uniform(0, 1)) for _ in range(int(W / 18))]

        def stars_dyn(u, k=0.0, L=layer + 9):
            out = []
            for x, y, rr, th in S_:
                if th < k:
                    continue
                tw_ = 0.75 + 0.25 * math.sin(u * 2 + x)
                out.append(('k', ellpoly(x, y, rr, rr, 8), tw_, L))
                if rr > 3.8:
                    out.append(('s', seg((x - rr * 2.4, y), (x + rr * 2.4, y), 3), 1.0, 0.7 * tw_, L))
                    out.append(('s', seg((x, y - rr * 2.4), (x, y + rr * 2.4), 3), 1.0, 0.7 * tw_, L))
            return out
        an.update(arc=arcf, horizon=hor, ground=lambda x: float(np.interp(x, hl[:, 0], hl[:, 1])), night=0.8,
                  bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'stars': stars_dyn}
        return R.finish(an)
    if variant in ('split', 'bifrost'):
        R.L(0)
        for i_, yy in enumerate((330, 560, 760)):
            haze_band(sk, x0 - 120, x1 + 120, yy, 150, UMBERW, 0.3, n=3, seed=i_ * 3)
        R.L(1)
        big = variant == 'split'
        ya, yb_ = (230, 170) if big else (110, 80)
        xs = np.linspace(x0 + W * (0.06 if big else 0.25), x0 + W * (0.94 if big else 0.75), 26)
        upper = np.array([(x, ya + (yb_ - ya) * (x - xs[0]) / (xs[-1] - xs[0]) + rng.uniform(-22, 22) - (0 if i % 2 else 14))
                          for i, x in enumerate(xs)])
        open_ = (np.sin(np.linspace(0, math.pi, len(xs))) ** 0.8) * (130 if big else 40)
        lower = upper + np.stack([rng.uniform(-6, 6, len(xs)), open_ + rng.uniform(-8, 8, len(xs))], 1)
        gap = np.vstack([upper, lower[::-1]])
        sk.occ(gap)
        wash(sk, gap, HIC, 0.6)
        pen(sk, upper, 3.4)
        pen(sk, lower, 3.4)
        for i in range(2, len(xs) - 2, 2):
            for P_, d in ((upper, -1), (lower, 1)):
                p = P_[i]
                q = p + (rng.uniform(-30, 30), d * rng.uniform(30, 90))
                flick(sk, poly(p, (p + q) / 2 + (rng.uniform(-8, 8), 0), q), w=1.3, a=0.7)
        R.L(2)
        _soft_glow(sk, (xs[0] + xs[-1]) / 2, (ya + yb_) / 2 + 40, (xs[-1] - xs[0]) * 0.55, 160 if big else 80, a=0.75)
        R.L(3)
        hl = ridge(sk, [(x0 - 120, hor), (x0 + W * 0.25, hor - 70), (x0 + W * 0.5, hor - 20), (x0 + W * 0.8, hor - 80),
                        (x1 + 120, hor - 30)], DARK, 0.55, w=3.0, base=1200, shade=0.3)
        mid = len(xs) // 2
        an.update(tear=upper, gap=tuple(lower[mid]), gap_poly=gap, horizon=hor,
                  ground=lambda x: float(np.interp(x, hl[:, 0], hl[:, 1])), night=0.66, glows=[(lower[mid][0], lower[mid][1], 500)],
                  bounds=(x0, x1, 0, 1080))
        if variant == 'bifrost':
            cx, cy, rx, ry = x0 + W * 0.5, 1180, W * 0.6, 900
            brk = 100.0       # degrees on the arc (screen: 90 = bottom; the top is 270)

            def bridge(u, k=0.0, L=layer + 9, n=9):
                out = []
                gw = 0.0 if k <= 0 else 6 + 50 * k
                for j in range(n):
                    rr = 1 - j * 0.018
                    segs_ = [(190, 270 + brk - 90 - gw / 2), (270 + brk - 90 + gw / 2, 350)] if gw > 0 else [(190, 350)]
                    for a0, a1 in segs_:
                        if a1 - a0 < 1:
                            continue
                        P = arc(cx, cy, rx * rr, ry * rr, a0, a1, 90)
                        out.append(('s', P, 2.0 if j in (0, n - 1) else 1.5, 0.9, L))
                    if j < n - 1:
                        for a0, a1 in segs_:
                            if a1 - a0 < 1:
                                continue
                            o = arc(cx, cy, rx * rr, ry * rr, a0, a1, 60)
                            i_ = arc(cx, cy, rx * (rr - 0.018), ry * (rr - 0.018), a0, a1, 60)
                            col = (STONE, SKYW, OCHRE)[j % 3]
                            out.append(('w', np.vstack([o, i_[::-1]]), tone(col, j), 0.4, L))
                    if gw > 0:
                        # the strands that fall from the gap
                        for m in range(3):
                            a0 = 270 + brk - 90 - gw / 2 + gw * m / 3
                            P = arc(cx, cy, rx * rr, ry * rr, a0, a0 + gw / 3 * 0.8, 12)
                            c = P.mean(0)
                            fall_ = 900 * k ** 1.6 * (0.6 + 0.15 * m + 0.05 * j)
                            P = rot(P, c, (m - 1) * 0.6 * k + 0.2 * j * k) + (20 * m * k, fall_)
                            out.append(('s', P, 1.4, 0.85 * (1 - k * 0.6), L))
                return out
            bpt = arc(cx, cy, rx, ry, 270 + brk - 90, 270 + brk - 90, 2)[0]
            an['break'] = (float(bpt[0]), float(bpt[1]))
            an['dyn'] = {'bridge': bridge}
            an['night'] = 0.6
        return R.finish(an)
    if variant == 'dim':
        R.L(0)
        wash(sk, rect(x0 - 120, -40, x1 + 120, 700), STONE, 0.32)
        soft_band(sk, x0 - 120, x1 + 120, 300, 700, UMBERW, 0.25, n=3, amp=16, seed=seed)
        sx_, sy_, sr = x0 + W * 0.6, 300, 82
        R.L(1)
        sk.occ(ellpoly(sx_, sy_, sr, sr, 40))
        ln(sk, ell(sx_, sy_, sr, sr, 0, 6), w=2.4)
        wash(sk, ellpoly(sx_, sy_, sr, sr, 40), OCHRE, 0.45)
        R.L(2)
        # the coast: sea at the left, land to the right
        hor2 = 690
        sea(sk, x0 - 120, x0 + W * 0.44, hor2, 830, a=0.7, wa=0.3, seed=seed)
        R.L(3)
        land = ridge(sk, [(x0 + W * 0.28, 840), (x0 + W * 0.36, 760), (x0 + W * 0.42, hor2 - 2), (x0 + W * 0.48, hor2 + 4), (x0 + W * 0.6, hor2 - 40), (x0 + W * 0.8, hor2 - 20),
                          (x1 + 120, hor2 - 50)], OLIVE, 0.3, w=3.0, base=1200, shade=0.4)
        R.L(4)
        gfn = lambda x: 830 + 6 * math.sin(x / 200)
        _ground_band(sk, gfn, x0 - 120, x1 + 120, col=OCHRE, wa=0.2, w=2.6)
        # the field of thin grain
        R.L(5)
        for _ in range(int(W / 6)):
            x = rng.uniform(x0 - 40, x1 + 40)
            yb = rng.uniform(860, 1110)
            h = rng.uniform(70, 150) * (yb / 1000)
            lean = rng.uniform(-0.12, 0.08)
            P = quad((x, yb), (x + lean * h * 0.3, yb - h * 0.6), (x + lean * h, yb - h))
            flick(sk, P, w=1.0, a=0.55)
            if rng.random() < 0.6:
                tip = P[-1]
                flick(sk, seg(tip, tip + (lean * 14 + 1, -14)), w=2.2, a=0.6)
        wash(sk, rect(x0 - 120, 840, x1 + 120, 1100), OCHRE, 0.12, k=1)

        def veil(k=1.0, L=layer + 9, u=0.0):
            out = []
            if k <= 0:
                return out
            r = np.random.default_rng(seed)
            n_ = int(18 * k)
            for i in range(n_):
                yy = sy_ - sr * 1.4 + (2.8 * sr) * r.uniform(0, 1)
                xa = sx_ - sr * r.uniform(1.6, 3.2)
                xb = sx_ + sr * r.uniform(1.6, 3.2)
                P = np.array([(x, yy + 3 * math.sin(x / 40.0 + i)) for x in np.linspace(xa, xb, 20)])
                out.append(('s', P, 1.6, 0.55, L))
                out.append(('w', strip(P, 18), UMBERW, 0.22, L))
            out.append(('w', ellpoly(sx_, sy_, sr * 0.96, sr * 0.96, 40), STONE, 0.6 * k, L))
            out.append(('w', ellpoly(sx_, sy_, sr * 0.8, sr * 0.8, 40), UMBERW, 0.35 * k, L))
            out.append(('s', ell(sx_, sy_, sr, sr, 0, 6), 2.0, 0.8, L))
            return out
        an.update(sun=(sx_, sy_, sr), ground=gfn, horizon=hor2, night=0.12, bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'veil': veil}
        return R.finish(an)
    raise ValueError('set_sky variant: ' + variant)


# =================================================================== S10 Yggdrasil's surroundings
def _root(sk, P, w0, w1, a=1.0, col=UMBERW, wa=0.42):
    """a great root: a tapering ribbon along P with bark furrows"""
    P = np.asarray(P, float)
    rng0 = np.random.default_rng(len(P) + abs(int(P[0][0])))
    t_ = np.linspace(0, 1, len(P))
    wd = (w0 + (w1 - w0) * t_) * (1 + 0.12 * np.sin(t_ * 17 + rng0.uniform(0, 6)) + 0.08 * np.sin(t_ * 41))
    wd[-4:] *= np.array([1.15, 1.3, 1.5, 1.8])           # flaring where it enters the ground
    off = strip_offset(P, 1.0) * wd[:, None] / 2
    A, B = P + off, P - off
    body = np.vstack([A, B[::-1]])
    sk.occ(body)
    pen(sk, A, 4.0, a)
    pen(sk, B, 3.4, a)
    rng = sk.rng
    for j in range(int(len(P) / 3)):
        i = int(rng.uniform(0.05, 0.9) * (len(P) - 6))
        f = rng.uniform(-0.35, 0.35)
        Q = P[i:i + 6] + strip_offset(P[i:i + 6], 1.0) * (wd[i:i + 6, None] * f)
        flick(sk, Q, w=1.2, a=0.5 * a)
    hatch_lines(sk, np.vstack([B, (B + strip_offset(B, 1.0) * (wd[:, None] * 0.3))[::-1]]), ang=60, sp=7, w=1.0, a=0.4 * a,
                total=0.2)
    wash(sk, body, col, wa)
    wash(sk, np.vstack([B, (B + strip_offset(B, 1.0) * (wd[:, None] * 0.35))[::-1]]), DARK, 0.3, k=1)
    for j in range(3):          # rootlets
        i = int(rng.uniform(0.3, 0.85) * len(P))
        p = B[i]
        d = strip_offset(B[i:i + 2], 1.0)[0]
        q = p + d * rng.uniform(40, 90) + (rng.uniform(-30, 30), rng.uniform(10, 40))
        ln(sk, quad(p, (p + q) / 2 + (rng.uniform(-10, 10), 10), q, 8), w=1.8, a=0.8 * a)
    return body


def dew_leaf(sk, x, y, s=1.0, ang=-0.4):
    """a leaf of the green wood (ACCENT outline and a thin accent fill) with a bead of dew on it (shot 134).
    Returns the dew bead's centre."""
    t = np.linspace(0, 1, 30)
    half = 0.28 * np.sin(math.pi * t) ** 0.9
    L = 300 * s
    P = np.vstack([np.stack([(t - 0.5) * L, -half * L], 1), np.stack([(t[::-1] - 0.5) * L, half[::-1] * L], 1)])
    P = rot(P, (0, 0), ang) + (x, y)
    sk.occ(P)
    sk.redfill(P, a=0.3)
    sk.red(np.vstack([P, P[:1]]), w=2.4, wob=0.2)
    mid = rot(seg((-0.55 * L, 0), (0.5 * L, 0)), (0, 0), ang) + (x, y)
    sk.red(mid, w=1.8, wob=0.2)
    for f in (-0.25, 0.0, 0.25):
        for d in (-1, 1):
            q = rot(np.array([(f * L, 0), (f * L + 0.12 * L, d * 0.17 * L)]), (0, 0), ang) + (x, y)
            sk.red(q, w=1.1, a=0.8, wob=0.1, dur=0.05, adv=0.3)
    b = rot(np.array([(0.08 * L, -0.06 * L)]), (0, 0), ang)[0] + (x, y)
    sk.occ(ellpoly(b[0], b[1], 18 * s, 16 * s, 20))
    ln(sk, ell(b[0], b[1], 18 * s, 16 * s, 0, 6), w=1.8)
    wash(sk, ellpoly(b[0], b[1], 18 * s, 16 * s, 20), HIC, 0.6)
    flick(sk, arc(b[0] - 5 * s, b[1] - 5 * s, 6 * s, 5 * s, 190, 280, 6), w=1.6, a=0.8)
    return tuple(b)


def set_tree(sk, variant='roots', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=301, roots=None, **kw):
    """S10 Yggdrasil's surroundings. THE TREE ITSELF is beasts.py's rig: these sets leave anchors for it.
    variants:
      'roots'  the ground at the foot of the ash: great roots arching out of the earth (roots=False leaves them to the
               rig), Heimdall's stone seat beneath one (anchors 'seat', 'stand'); dusk (night 0.35)
      'well'   Mimir's well under an arching root: a stone-ringed round of dark water; anchors 'kneel', 'water' (cx, cy,
               rx, ry); dyn head(k): a head suggested in the water by three strokes only; eye(k): an eye-shape sinking
               into the dark water (k 0..1) for shot 154
      'whole'  open ground and a wide sky for the whole tree: anchors 'tree_base' (x, y) and 'crown' (x0, y0, x1, y1);
               night 0.35 (Ragnarok: the tree shakes)
      'wood'   Hoddmimir's wood (p64-65, green allowed): close trunks, green leaf masses (GREENW wash, accent leaves),
               a hollow in the middle where Lif and Lifthrasir crouch (anchor 'pair'); dyn outside(u, k): fire tongues at
               the left edge and snow at the right, passing and not entering
    anchors: tree_base, ground(x), night"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'wood':
        return _hoddmimir(sk, R, x0, W, an, seed, layer)
    if roots is None:
        roots = variant in ('roots', 'well')
    R.L(0)
    hor = 760 if variant != 'whole' else 930
    sky(sk, x0 - 100, x1 + 100, 0, hor, SKYW, 0.4)
    soft_band(sk, x0 - 120, x1 + 120, 0, hor, UMBERW, 0.22, n=3, amp=20, seed=seed, down=True)
    ridge(sk, [(x0 - 120, hor), (x0 + W * 0.25, hor - 50), (x0 + W * 0.55, hor - 20), (x0 + W * 0.8, hor - 60), (x1 + 120, hor - 10)],
          OLIVE, 0.3, w=2.6, base=hor + 120, shade=0.3, a=0.7)
    R.L(1)
    gy = hor + 70 if variant != 'whole' else hor + 10
    gfn = lambda x: gy + 10 * math.sin(x / 170)
    _ground_band(sk, gfn, x0 - 120, x1 + 120, col=UMBERW, wa=0.38, w=3.6)
    _turf_flicks(sk, lambda x, y: True, x0, x1, gy + 20, 1075, n=W / 30, h=16, a=0.45)
    an.update(ground=gfn, night=0.35, bounds=(x0, x1, 0, 1080))
    if variant == 'whole':
        tb = (x0 + W * 0.5, gy + 4)
        for _ in range(5):
            xx = rng.uniform(x0, x1)
            if abs(xx - tb[0]) > 250:
                rock(sk, xx, gfn(xx) + rng.uniform(30, 110), rng.uniform(30, 60), rng.uniform(14, 26), wa=0.32)
        an.update(tree_base=tb, crown=(x0 + W * 0.12, -200, x1 - W * 0.12, gy - 350))
        return R.finish(an)
    if variant == 'roots':
        R.L(2)
        tb = (x0 - W * 0.12, gy - 520)
        if roots:
            _root(sk, smooth((x0 - 200, gy - 640), (x0 + W * 0.12, gy - 480), (x0 + W * 0.3, gy - 260), (x0 + W * 0.42, gy + 30)), 230, 90)
            _root(sk, smooth((x0 - 200, gy - 300), (x0 + W * 0.08, gy - 180), (x0 + W * 0.18, gy + 40)), 200, 80)
            _root(sk, smooth((x0 - 100, gy - 900), (x0 + W * 0.3, gy - 700), (x0 + W * 0.6, gy - 420), (x0 + W * 0.78, gy - 120),
                             (x0 + W * 0.86, gy + 40)), 240, 100)
        R.L(4)
        sx_ = x0 + W * 0.64
        standing_stone(sk, sx_ - 110, gy + 4, h=250)
        rock(sk, sx_ + 10, gy + 8, 140, 70, a=1.0, wa=0.42, cracks=2, w=2.6)
        for xx in (sx_ - 70, sx_ + 90):
            flick(sk, poly((xx, gy - 50), (xx + 12, gy - 30), (xx + 4, gy - 10)), w=1.1, a=0.6)
        an.update(seat=(sx_ + 10, gy - 62), stand=(sx_ + 240, gfn(sx_ + 240)), tree_base=tb)
        return R.finish(an)
    if variant == 'well':
        R.L(2)
        wx, wy, wrx, wry = x0 + W * 0.52, gy + 40, 270, 62
        if roots:
            _root(sk, smooth((x0 - 200, gy - 700), (x0 + W * 0.2, gy - 520), (x0 + W * 0.52, gy - 470), (x0 + W * 0.78, gy - 330),
                             (x0 + W * 0.9, gy - 80), (x0 + W * 0.94, gy + 50)), 220, 110)
            _root(sk, smooth((x0 - 150, gy - 200), (x0 + W * 0.08, gy - 80), (x0 + W * 0.16, gy + 40)), 170, 70)
        R.L(4)
        water = ellpoly(wx, wy, wrx, wry, 50)
        sk.occ(water)
        wash(sk, water, DARK, 0.85)
        sk.inkfill(water, a=0.35)
        ln(sk, ell(wx, wy, wrx, wry, 0, 6), w=2.4)
        R.L(5)
        for t in np.linspace(0, 2 * math.pi, 22, endpoint=False):
            px, py = wx + math.cos(t) * (wrx + 26), wy + math.sin(t) * (wry + 14)
            if math.sin(t) > -0.2:
                rock(sk, px, py + 16, rng.uniform(26, 36), rng.uniform(14, 20), a=0.9, wa=0.38, cracks=0, w=2.0)
            else:
                rock(sk, px, py + 8, rng.uniform(22, 30), rng.uniform(9, 13), a=0.8, wa=0.34, cracks=0, w=1.8)
        R.L(6)
        _soft_glow(sk, wx, wy - 80, 520, 220, a=0.35)
        an.update(kneel=(wx - wrx - 120, gfn(wx - wrx - 120) + 30), water=(wx, wy, wrx, wry), tree_base=(x0 - W * 0.1, gy - 600))

        def head(k=1.0, L=layer + 9):
            if k <= 0:
                return []
            a_ = min(1, k)
            out = []
            for P in (arc(wx - 10, wy - 12, 62, 18, 200, 340, 14), seg((wx - 40, wy + 4), (wx - 8, wy + 6), 6),
                      arc(wx - 6, wy + 26, 30, 7, 20, 160, 10)):
                out.append(('f', strip(P, 3.2), a_ * 0.9, L))
            return out

        def eye(k=0.0, L=layer + 9):
            yy = wy - 6 + 36 * k
            a_ = max(0.0, 1 - k)
            if a_ <= 0.02:
                return []
            up = arc(wx, yy + 26, 60, 34, 220, 320, 14)
            dn = arc(wx, yy - 26, 60, 34, 40, 140, 14)
            return [('f', strip(up, 3.2), a_, L), ('f', strip(dn, 3.2), a_, L), ('f', ellpoly(wx, yy, 10, 10, 12), a_, L)]
        an['dyn'] = {'head': head, 'eye': eye}
        return R.finish(an)
    raise ValueError('set_tree variant: ' + variant)


def _stone_block(sk, P, a=1.0):
    sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=2.6, a=a)
    hatch_lines(sk, np.array([P[1], P[2], P[2] + (-18, 0), P[1] + (-18, 0)]), ang=80, sp=6, w=1.0, a=0.4, total=0.1)
    flick(sk, poly(P[0] + (20, 14), P[0] + (34, 34), P[0] + (28, 50)), w=1.1, a=0.6)
    wash(sk, P, STONE, 0.45)


def _clump(cx, cy, r, rng, n=9):
    """a scalloped leaf clump polygon"""
    pts = []
    for j in range(n):
        tt = 2 * math.pi * j / n
        rr = r * rng.uniform(0.8, 1.1)
        pts.append((cx + math.cos(tt) * rr, cy + math.sin(tt) * rr * 0.62))
    sc_ = []
    for j in range(n):
        p, q = np.array(pts[j]), np.array(pts[(j + 1) % n])
        m = (p + q) / 2
        sc_.append(quad(p, m + (m - (cx, cy)) * 0.25, q, 6)[:-1])
    return np.vstack(sc_)


def _hoddmimir(sk, R, x0, W, an, seed, layer):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    back = rect(x0 - 120, -40, x1 + 120, 1120)
    sk.occ(back)
    wash(sk, back, DARK, 0.35)
    wash(sk, back, GREENW, 0.2, k=1)
    gy = 860
    cx = x0 + W * 0.5
    for depth_, (n, wmin, wmax, a, wa) in enumerate(((11, 16, 30, 0.5, 0.45), (8, 30, 56, 0.75, 0.5), (4, 80, 140, 1.0, 0.55))):
        R.L(1 + depth_ * 2)
        for i in range(n):
            if depth_ == 2:
                x = (x0 + rng.uniform(-0.05, 0.22) * W) if i % 2 == 0 else (x1 - rng.uniform(-0.05, 0.22) * W)
            else:
                x = rng.uniform(x0 - 60, x1 + 60)
                gapw = (200, 380)[depth_]
                if abs(x - cx) < gapw:
                    x += 2 * gapw * (1 if x > cx else -1)
            tw_ = rng.uniform(wmin, wmax)
            lean = rng.uniform(-0.06, 0.06)
            yb = gy - 40 + depth_ * 60 + rng.uniform(-10, 10)
            P = np.array([(x - tw_ / 2 * 1.4, yb), (x - tw_ / 2 + lean * 400, yb - 500), (x - tw_ / 2 + lean * 1100, -60),
                          (x + tw_ / 2 + lean * 1100, -60), (x + tw_ / 2 + lean * 400, yb - 500), (x + tw_ / 2 * 1.4, yb)])
            sk.occ(P)
            pen(sk, smooth(P[0], P[1], P[2]), 2.2 + depth_, a)
            pen(sk, smooth(P[5], P[4], P[3]), 2.2 + depth_, a)
            if depth_ > 0:
                for j in range(3 + depth_ * 2):
                    gx = x + rng.uniform(-0.3, 0.3) * tw_
                    ya = rng.uniform(0, yb - 120)
                    flick(sk, seg((gx + lean * (1100 - ya), ya), (gx + lean * (1100 - ya - 100), ya + rng.uniform(60, 140))), w=1.0, a=0.45 * a)
                hatch_lines(sk, np.array([P[3], P[4], P[5], (x + tw_ * 0.15, yb), (x + tw_ * 0.15 + lean * 1100, -60)]), ang=86,
                            sp=7, w=1.0, a=0.35 * a, total=0.1)
            wash(sk, P, UMBERW, wa)
            if depth_ == 0:
                wash(sk, P, DARK, 0.25, k=1)
        # leaf masses at the top of this depth
        for i in range(int(W / (230 - depth_ * 40))):
            lx = rng.uniform(x0 - 60, x1 + 60)
            ly = rng.uniform(-40, 130 + 50 * depth_)
            Q = _clump(lx, ly, rng.uniform(70, 140), rng)
            wash(sk, Q, GREENW, 0.24 + 0.08 * depth_, k=depth_ + 2)
            if depth_ == 2 or rng.random() < 0.5:
                sk.red(Q[: int(len(Q) * 0.55)], w=1.3, a=0.45 + 0.15 * depth_, wob=0.3, dur=0.1, adv=0.3)
            for _ in range(4):
                q = (lx + rng.uniform(-70, 70), ly + rng.uniform(-30, 40))
                sk.red(arc(q[0], q[1], 11, 7, 200, 340, 6), w=1.2, a=0.55 + 0.15 * depth_, wob=0.1, dur=0.04, adv=0.2)
    R.L(6)
    gfn = lambda x: gy + 8 * math.sin(x / 150)
    _ground_band(sk, gfn, x0 - 120, x1 + 120, col=GREENW, wa=0.3, w=3.2)
    green_tufts(sk, x0, x1, gfn, n=W / 40, dy=(10, 200), s=0.9)
    green_tufts(sk, x0, x1, gfn, n=W / 14, dy=(-6, 14), s=1.5)       # undergrowth along the trunks' feet
    R.L(7)
    _soft_glow(sk, cx, gy - 120, 420, 260, a=0.4)
    an.update(pair=(cx, gfn(cx) + 20), leaf=(cx + 260, gy - 240), ground=gfn, night=0.3, glows=[(cx, gy - 120, 400)],
              bounds=(x0, x1, 0, 1080))

    def outside(u, k=1.0, L=layer + 30):
        out = []
        for i, yy in enumerate(np.linspace(260, 1000, 5)):
            out += flame_items(x0 + 40 + 30 * math.sin(u + i), yy, u, s=1.4, k=k, L=L, glow=False, seed=i)
        out += snow_items(x1 - 280, x1 + 40, 0, 1080, u, k=k, L=L, n=60, wind=(-1.0, 0.3))
        return out
    an['dyn'] = {'outside': outside}
    return R.finish(an)


# =================================================================== S11 the sea and the new earth
def playing_pieces(sk, x, y, s=1.0, n=5, seed=6):
    """small gold playing pieces lying in the grass (Voluspa 61): domed pegs, one larger 'king' with a knob, ochre-gold
    wash. (x, y) = the middle of the group. Returns their centres."""
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        px = x + (i - (n - 1) / 2) * 62 * s + rng.uniform(-14, 14) * s
        py = y + rng.uniform(-16, 16) * s
        big = i == n // 2
        r = (24 if big else 18) * s
        h = (40 if big else 30) * s
        tipped = (not big) and rng.random() < 0.4
        P = np.vstack([smooth((px - r, py), (px - r * 0.92, py - h * 0.35), (px - r * 0.5, py - h * 0.8), (px, py - h),
                              (px + r * 0.5, py - h * 0.8), (px + r * 0.92, py - h * 0.35), (px + r, py)),
                       arc(px, py, r, r * 0.3, 0, 180, 10)])
        if tipped:
            P = rot(P, (px, py), 1.35 if i % 2 else -1.35)
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=2.0, a=1.0)
        wash(sk, P, GOLDH, 0.6)
        flick(sk, arc(px - r * 0.3, py - h - r * 0.3, r * 0.4, r * 0.3, 190, 280, 6), w=1.4, a=0.7)
        if big:
            kn = ellpoly(px, py - h - r * 1.05, 7 * s, 7 * s, 10)
            sk.occ(kn)
            ln(sk, np.vstack([kn, kn[:1]]), w=1.6)
            wash(sk, kn, GOLDH, 0.6)
        pts.append((px, py))
    return pts


def _land_mass(cx, base, w, h, seed=3):
    """a hill-and-farm silhouette polygon (the burning land of shot 104)"""
    rng = np.random.default_rng(seed)
    xs = np.linspace(cx - w / 2, cx + w / 2, 26)
    top = []
    for x in xs:
        f = (x - (cx - w / 2)) / w
        top.append((x, base - h * (math.sin(math.pi * f) ** 0.7) * (0.75 + 0.25 * math.sin(f * 9 + seed)) + rng.uniform(-8, 8)))
    return np.vstack([top, [(cx + w / 2, base + 600), (cx - w / 2, base + 600)]])


def set_sea(sk, variant='empty', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
            seed=311, pieces=False, **kw):
    """S11 the sea and the new earth.
    variants:
      'empty'    day: a bare horizon and a few wave strokes (shot 006; the Serpent's coils and Naglfar go on it)
      'dark'     umber (night 0.78): empty water under a dark sky; dyn swell(u)
      'sinking'  night 0.62: dyn land(u, k): the burning land tilting and sliding under the waterline (k 0..1), steam
                 where it meets the water
      'rising'   night 0.6: dyn rise(u, k, g): a dark hill breaks the surface running with water (k 0..1), then the
                 GREEN arrives, spreading up the slope (g 0..1): the second green of the film
      'cliffs'   day, the new earth: a green headland with a waterfall pouring off it into the sea
      'meadow'   day: Idavoll, green rolling grass, a rise at the right where the young gods come in (anchor 'rise');
                 pieces=True: the gold playing pieces in the grass (anchor 'pieces')
      'slope'    day: the edge of the green wood at the left and a long green slope to the horizon (shot 135: the pair
                 walk out, the crowd widening behind them); anchors 'wood_edge', 'crowd' [(x, y)] far points
      'dusk'     night 0.45: green hills at dusk under a far dark ridge (anchor 'ridge_top' (x, y) where the dragon
                 rises)
    anchors: horizon, ground(x), night"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant in ('empty', 'dark', 'sinking', 'rising'):
        hor = 560
        dark = variant != 'empty'
        R.L(0)
        sky(sk, x0 - 100, x1 + 100, 0, hor, SKYW if not dark else UMBERW, 0.5 if not dark else 0.3)
        if not dark:
            cloud(sk, x0 + W * 0.28, 200, s=0.9, a=0.45)
        R.L(1)
        sea(sk, x0 - 120, x1 + 120, hor, 1100, a=0.75, wa=0.36 if not dark else 0.42, seed=seed)
        an.update(horizon=hor, ground=lambda x: hor, night={'empty': 0.0, 'dark': 0.78, 'sinking': 0.62, 'rising': 0.6}[variant],
                  bounds=(x0, x1, 0, 1080))

        def sea_front(L, a=1.0):
            """the sea surface as a dynamic occluder in front of a rising/sinking land (its own dashes and wash)"""
            body = rect(x0 - 120, hor, x1 + 120, 1120)
            out = [('f', body, 1.0, L), ('w', body, SEA, 0.42, L), ('s', seg((x0 - 120, hor), (x1 + 120, hor)), 2.6, a, L)]
            r = np.random.default_rng(seed + 9)
            y, k = hor + 9, 0
            while y < 1090:
                x = x0 + r.uniform(0, 80)
                while x < x1:
                    Lk = r.uniform(30, 90) * (1 + k * 0.18)
                    if r.random() < 0.62:
                        out.append(('s', seg((x, y), (x + Lk, y), 3), 1.1 + 0.08 * k, 0.4 * a, L))
                    x += Lk + r.uniform(40, 140)
                y += 6 + k * 3.5
                k += 1
            return out

        def swell(u, L=layer + 9):
            out = []
            for i in range(6):
                yy = hor + 40 + i * 80 + 12 * math.sin(u * 0.5 + i)
                P = np.array([(x, yy + 6 * math.sin(x / 200.0 + u * 0.6 + i)) for x in np.linspace(x0 - 100, x1 + 100, 50)])
                for q in dashed(P, 180, 140, phase=(u * 20 + i * 50) % 320):
                    out.append(('s', q, 1.3, 0.35, L))
            return out
        dyn = {'swell': swell}
        if variant == 'sinking':
            Lpoly = _land_mass(x0 + W * 0.52, hor + 10, W * 0.62, 300, seed=seed)
            ridge_pts = Lpoly[:26]

            def land(u, k=0.0, L=layer + 20):
                ang = -0.22 * k
                piv = (x0 + W * 0.82, hor)
                dy = 470 * k ** 1.3
                P = rot(Lpoly, piv, ang) + (0, dy)
                T = rot(ridge_pts, piv, ang) + (0, dy)
                out = [('f', P, 1.0, L), ('w', P, DARK, 0.6, L), ('s', T, 4.0, 1.0, L),
                       ('w', ellpoly(T[13][0], T[13][1] + 40, 700, 300, 30), GLOW, 0.22, L)]
                for i in range(2, 24, 3):
                    p = T[i]
                    if p[1] < hor - 10:
                        out += flame_items(p[0], p[1] + 6, u, s=1.4, k=1.0, L=L, glow=False, seed=i)
                for hx in (0.4, 0.55):
                    hp = rot(np.array([(x0 + W * hx, hor - 140)]), piv, ang)[0] + (0, dy)
                    hut = np.array([(hp[0] - 40, hp[1]), (hp[0] - 40, hp[1] - 30), (hp[0], hp[1] - 60), (hp[0] + 40, hp[1] - 30), (hp[0] + 40, hp[1])])
                    out.append(('k', hut, 0.8, L))
                out += sea_front(L + 1)
                xs_ = T[:, 0][T[:, 1] < hor + 2]
                if len(xs_):
                    out += steam_items(xs_.min(), xs_.max(), hor, u, k=min(1, 3 * k), L=L + 2, seed=seed)
                return out
            dyn['land'] = land
        if variant == 'rising':
            cxh = x0 + W * 0.5
            Hpoly = _land_mass(cxh, hor + 4, W * 0.7, 240, seed=seed + 1)
            crest = Hpoly[:26]
            tuft_pts = []
            r2 = np.random.default_rng(seed + 3)
            for i in range(60):
                x = r2.uniform(cxh - W * 0.3, cxh + W * 0.3)
                ytop = float(np.interp(x, crest[:, 0], crest[:, 1]))
                tuft_pts.append((x, ytop + r2.uniform(6, hor - ytop + 2) if hor - ytop > 10 else ytop + 4))

            def rise(u, k=1.0, g=0.0, L=layer + 20):
                dy = 360 * (1 - k)
                P = Hpoly + (0, dy)
                C = crest + (0, dy)
                out = [('f', P, 1.0, L), ('w', P, DARK if g < 1 else UMBERW, 0.55 * (1 - 0.5 * g), L), ('s', C, 4.0, 1.0, L)]
                # water running down its flanks
                if k > 0.05:
                    r3 = np.random.default_rng(seed + 5)
                    for i in range(16):
                        x = r3.uniform(cxh - W * 0.28, cxh + W * 0.28)
                        ytop = float(np.interp(x, C[:, 0], C[:, 1]))
                        if ytop > hor - 8:
                            continue
                        Lr = (hor - ytop) * r3.uniform(0.3, 0.9)
                        ph = (u * 0.8 + r3.uniform(0, 1)) % 1.0
                        ya = ytop + 6 + Lr * ph * 0.5
                        out.append(('s', seg((x, ya), (x + r3.uniform(-6, 6), min(hor, ya + Lr * 0.5)), 5), 1.2, 0.6 * (1 - g), L))
                if g > 0:
                    top_ = C[:, 1].min()
                    ythr = hor - (hor - top_) * g - 2
                    Q = clip_poly_below(P * (1, -1), -ythr)
                    if Q is not None:
                        out.append(('w', Q * (1, -1), GREENW, 0.55, L))
                    for (tx, ty) in tuft_pts:
                        ty2 = ty + dy
                        if ty2 >= ythr and ty2 < hor:
                            for j in range(3):
                                lean = (j - 1) * 0.3
                                out.append(('r', quad((tx + j * 3, ty2), (tx + j * 3 + lean * 5, ty2 - 10), (tx + j * 3 + lean * 14, ty2 - 22), 6), 1.3, 0.9, L))
                out += sea_front(L + 1)
                return out
            dyn['rise'] = rise
        an['dyn'] = dyn
        return R.finish(an)
    # the green earth
    hor = 560 if variant != 'dusk' else 600
    R.L(0)
    if variant == 'dusk':
        sky(sk, x0 - 100, x1 + 100, 0, hor, UMBERW, 0.35)
        far = ridge(sk, [(x0 - 120, hor - 40), (x0 + W * 0.3, hor - 160), (x0 + W * 0.55, hor - 110), (x0 + W * 0.75, hor - 200),
                         (x1 + 120, hor - 90)], DARK, 0.55, w=3.2, base=hor + 200, shade=0.3)
        rt = far[np.argmin(far[:, 1])]
        an['ridge_top'] = (float(rt[0]), float(rt[1]))
    else:
        sky(sk, x0 - 100, x1 + 100, 0, hor, OCHRE, 0.32)
        cloud(sk, x0 + W * 0.7, 170, s=0.9, a=0.45)
    R.L(1)
    if variant == 'cliffs':
        sea(sk, x0 - 120, x1 + 120, hor, 1100, a=0.75, wa=0.34, seed=seed)
        R.L(2)
        cl = smooth((x0 - 120, 420), (x0 + W * 0.15, 430), (x0 + W * 0.28, 455), (x0 + W * 0.36, 480))
        face = smooth((x0 + W * 0.36, 480), (x0 + W * 0.38, 640), (x0 + W * 0.37, 860), (x0 + W * 0.4, 1150))
        body = np.vstack([cl, face[1:], [(x0 - 120, 1150)]])
        sk.occ(body)
        pen(sk, cl, 4.4)
        pen(sk, face, 5.0)
        rockface(sk, _inside_poly(body), x0 - 120, x0 + W * 0.4, 500, 1080, cell=150, a=0.6, seed=seed,
                 avoid=lambda x, y: abs(x - (x0 + W * 0.22)) < 50 + (y - 450) * 0.05)
        wash(sk, body, STONE, 0.4)
        cap = np.vstack([cl, (cl + (0, 60))[::-1]])
        wash(sk, cap, GREENW, 0.55, k=2)
        green_tufts(sk, x0 - 60, x0 + W * 0.35, lambda x: float(np.interp(x, cl[:, 0], cl[:, 1])), n=W / 60, dy=(1, 4))
        R.L(3)
        fx = x0 + W * 0.22
        fy0 = float(np.interp(fx, cl[:, 0], cl[:, 1]))
        fall = np.array([(fx - 30, fy0), (fx + 30, fy0), (fx + 70, 1100), (fx - 70, 1100)])
        sk.occ(fall)
        ln(sk, seg(fall[0], fall[3]), w=2.0)
        ln(sk, seg(fall[1], fall[2]), w=2.0)
        for k in range(6):
            f = (k + 0.5) / 6
            for q in dashed(seg((fx - 30 + 60 * f, fy0 + 6), (fx - 70 + 140 * f, 1100)), rng.uniform(60, 140), 24, rng.uniform(0, 80)):
                flick(sk, q, w=1.0, a=0.5)
        wash(sk, fall, HIC, 0.14)
        wash(sk, fall, SEA, 0.12)
        an.update(horizon=hor, ground=lambda x: float(np.interp(x, cl[:, 0], cl[:, 1])), fall=(fx, fy0), night=0.0,
                  bounds=(x0, x1, 0, 1080))
        return R.finish(an)
    far = ridge(sk, [(x0 - 120, hor), (x0 + W * 0.25, hor - 60), (x0 + W * 0.5, hor - 25), (x0 + W * 0.78, hor - 70),
                     (x1 + 120, hor - 30)], GREENW, 0.3, w=2.6, base=1300, shade=0.3, a=0.75)
    R.L(2)
    if variant == 'meadow':
        pts = [(x0 - 120, hor + 120), (x0 + W * 0.3, hor + 90), (x0 + W * 0.6, hor + 110), (x0 + W * 0.85, hor + 60), (x1 + 120, hor - 10)]
    elif variant == 'slope':
        pts = [(x0 - 120, 900), (x0 + W * 0.3, 800), (x0 + W * 0.6, 690), (x1 + 120, hor + 30)]
    else:
        pts = [(x0 - 120, hor + 90), (x0 + W * 0.35, hor + 40), (x0 + W * 0.65, hor + 100), (x1 + 120, hor + 50)]
    G = ridge(sk, pts, GREENW, 0.42, w=3.6, base=1300, shade=0.35)
    gfn = lambda x: float(np.interp(x, G[:, 0], G[:, 1]))
    wash(sk, np.vstack([G, [(x1 + 120, 1300), (x0 - 120, 1300)]]), OCHRE, 0.12, k=1)
    green_tufts(sk, x0 - 60, x1 + 60, gfn, n=W / 18, dy=(8, 520), s=1.0)
    for _ in range(int(W / 70)):
        xx = rng.uniform(x0, x1)
        yy = gfn(xx) + rng.uniform(30, 500)
        if yy < 1070:
            flick(sk, seg((xx, yy), (xx + rng.uniform(20, 50), yy + rng.uniform(-2, 2))), w=1.0, a=0.3)
    an.update(horizon=hor, ground=gfn, night=0.45 if variant == 'dusk' else 0.0, bounds=(x0, x1, 0, 1080))
    if variant == 'meadow':
        an['rise'] = (x1 - 80, gfn(x1 - 80))
        if pieces:
            R.L(4)
            an['pieces'] = playing_pieces(sk, x0 + W * 0.5, 950, s=1.7)
            green_tufts(sk, x0 + W * 0.36, x0 + W * 0.64, 990, n=14, dy=(0, 50), s=1.8)
        else:
            an['pieces'] = [(x0 + W * 0.5, 950)]
    if variant == 'slope':
        R.L(4)
        for i, xx in enumerate((x0 + 30, x0 + 150, x0 + 260)):
            tw_ = 70 - i * 14
            P = np.array([(xx - tw_ / 2, 1120), (xx - tw_ / 2 + 10, -60), (xx + tw_ / 2 + 10, -60), (xx + tw_ / 2, 1120)])
            sk.occ(P)
            pen(sk, seg(P[0], P[1]), 3.2)
            pen(sk, seg(P[3], P[2]), 3.2)
            wash(sk, P, UMBERW, 0.45)
        for i in range(7):
            Q = _clump(x0 + rng.uniform(-40, 380), rng.uniform(-20, 220), rng.uniform(80, 140), rng)
            wash(sk, Q, GREENW, 0.38, k=2 + i % 3)
            sk.red(Q[: int(len(Q) * 0.5)], w=1.3, a=0.7, wob=0.3, dur=0.1, adv=0.3)
        an['wood_edge'] = (x0 + 330, gfn(x0 + 330))
        an['crowd'] = [(x0 + W * f, gfn(x0 + W * f)) for f in (0.35, 0.5, 0.65, 0.8, 0.95)]
    return R.finish(an)


# =================================================================== S12 the plain of Vigrid
def _warrior_sil(x, y, sc, f, rng, kind='gods', rider=False, banner=False):
    """one figure of a host as silhouette shapes (polygons to ink-fill) and lines ((P, w) to stroke), standing at
    (x, y) facing f: helmeted head, cloaked body, legs; a round shield on the near arm; a spear rising above the
    heads (the forest of spear points is what reads as an army); rider=True on a horse; banner=True carries a pole
    with a swallow-tailed cloth. kind 'giants': taller, broader, bare shaggy heads, clubs and axes."""
    fills, lines = [], []
    big = kind == 'giants'
    k = sc * (1.32 if big else 1.0)
    hh = 100 * k
    if rider:
        # the horse: barrel, neck and head toward f, four legs in a walk, tail; the rider sits above its back
        by = y - 0.62 * hh
        barrel = ellpoly(x, by, 34 * k, 14 * k, 16)
        neck = np.array([(x + f * 22 * k, by - 8 * k), (x + f * 40 * k, by - 34 * k), (x + f * 52 * k, by - 30 * k),
                         (x + f * 56 * k, by - 20 * k), (x + f * 44 * k, by - 16 * k), (x + f * 32 * k, by + 4 * k)])
        fills += [barrel, neck]
        for dx, sw in ((-24, -4), (-16, 5), (18, -5), (26, 4)):
            lines.append((np.array([(x + f * dx * k, by + 8 * k), (x + f * (dx + sw) * k, y)]), 4.2 * k ** 0.6))
        lines.append((np.array([(x - f * 32 * k, by - 4 * k), (x - f * 42 * k, by + 18 * k)]), 3.0 * k ** 0.6))
        sy = by - 10 * k
        fills.append(np.array([(x - 9 * k, sy), (x - 7 * k, sy - 0.34 * hh), (x + 7 * k, sy - 0.34 * hh), (x + 9 * k, sy)]))
        fills.append(ellpoly(x, sy - 0.42 * hh, 7 * k, 8 * k, 10))
        fills.append(np.vstack([arc(x, sy - 0.43 * hh, 8 * k, 8.5 * k, 180, 360, 8), [(x + 8 * k, sy - 0.41 * hh)]]))
        lines.append((np.array([(x - f * 4 * k, sy - 0.1 * hh), (x + f * 10 * k, sy - 1.05 * hh)]), 1.6 * k ** 0.5))
        fills.append(np.array([(x + f * 9 * k, sy - 1.05 * hh), (x + f * 13 * k, sy - 1.16 * hh),
                               (x + f * 12 * k, sy - 0.98 * hh)]))
        return fills, lines
    if sc < 0.45 and not banner:
        # far ranks: one shape (body and legs), the head, the spear: they mass into the host
        bw = (17 if big else 12) * k
        fills.append(np.array([(x - bw * 0.9, y), (x - bw, y - 0.8 * hh), (x - bw * 0.4, y - 0.86 * hh),
                               (x + bw * 0.4, y - 0.86 * hh), (x + bw, y - 0.8 * hh), (x + bw * 0.9, y)]))
        fills.append(ellpoly(x, y - 0.92 * hh, 8 * k, 9 * k, 8))
        lines.append((np.array([(x - f * 6 * k, y - 0.3 * hh), (x + f * 3 * k, y - (1.6 if not big else 1.3) * hh)]),
                      1.4 * k ** 0.5))
        return fills, lines
    # legs (a slight stride), tunic and cloak, head and helmet
    st = rng.uniform(4, 9) * k
    fills.append(np.array([(x - 9 * k, y - 0.46 * hh), (x - st - 4 * k, y), (x - st + 3 * k, y), (x, y - 0.26 * hh),
                           (x + st - 3 * k, y), (x + st + 4 * k, y), (x + 9 * k, y - 0.46 * hh)]))
    bw = (17 if big else 12) * k
    fills.append(np.array([(x - bw * 1.15, y - 0.4 * hh), (x - bw, y - 0.8 * hh), (x - bw * 0.5, y - 0.86 * hh),
                           (x + bw * 0.5, y - 0.86 * hh), (x + bw, y - 0.8 * hh), (x + bw * 1.15, y - 0.4 * hh)]))
    hr = (9.5 if big else 7.5) * k
    fills.append(ellpoly(x + f * 1.5 * k, y - 0.91 * hh, hr, hr * 1.08, 12))
    if big:
        for j in range(4):                                       # shaggy hair, no helmet
            a_ = math.pi * (1.1 + 0.25 * j)
            p0 = np.array([x + math.cos(a_) * hr, y - 0.91 * hh + math.sin(a_) * hr])
            lines.append((np.array([p0, p0 + (-f * 5 * k, -4 * k)]), 1.6 * k ** 0.5))
    else:
        fills.append(np.vstack([arc(x + f * 1.5 * k, y - 0.92 * hh, hr * 1.12, hr * 1.15, 180, 360, 10),
                                [(x + f * 1.5 * k + hr * 1.12, y - 0.9 * hh)]]))
    if big:
        if rng.random() < 0.5:                                   # a club over the shoulder, or an axe held up
            lines.append((np.array([(x + f * 8 * k, y - 0.55 * hh), (x + f * 26 * k, y - 1.25 * hh)]), 5.0 * k ** 0.6))
            fills.append(ellpoly(x + f * 27 * k, y - 1.28 * hh, 7 * k, 9 * k, 10))
        else:
            lines.append((np.array([(x + f * 10 * k, y - 0.5 * hh), (x + f * 14 * k, y - 1.3 * hh)]), 2.4 * k ** 0.6))
            fills.append(np.array([(x + f * 13 * k, y - 1.3 * hh), (x + f * 30 * k, y - 1.36 * hh),
                                   (x + f * 30 * k, y - 1.1 * hh), (x + f * 14 * k, y - 1.16 * hh)]))
        return fills, lines
    # the round shield on the near arm (seen a little from the side), its boss left as a hint
    fills.append(ellpoly(x + f * 11 * k, y - 0.6 * hh, 10 * k, 15 * k, 14))
    # the spear, leaning forward a little, its leaf-shaped head above the helmets
    top = np.array([x + f * (2 + rng.uniform(0, 6)) * k, y - (1.55 + rng.uniform(-0.08, 0.08)) * hh])
    lines.append((np.array([(x - f * 6 * k, y - 0.25 * hh), top]), 1.6 * k ** 0.5))
    d = top - np.array([x - f * 6 * k, y - 0.25 * hh])
    d = d / (np.hypot(*d) + 1e-9)
    nr = np.array([-d[1], d[0]])
    fills.append(np.array([top - d * 2 * k, top + nr * 3.2 * k + d * 6 * k, top + d * 15 * k, top - nr * 3.2 * k + d * 6 * k]))
    if banner:
        pole_top = np.array([x - f * 4 * k, y - 2.1 * hh])
        lines.append((np.array([(x - f * 4 * k, y - 0.4 * hh), pole_top]), 2.0 * k ** 0.5))
        cloth = np.array([pole_top + (0, 4 * k), pole_top + (-f * 46 * k, 10 * k), pole_top + (-f * 34 * k, 22 * k),
                          pole_top + (-f * 46 * k, 34 * k), pole_top + (0, 36 * k)])
        fills.append(cloth)
    return fills, lines


def _host(sk, xa, xb, rows, kind='gods', seed=0, a=1.0, inner='right'):
    """massed silhouettes in ranks (back rows small and pale, front rows larger and nearer the middle): 'gods' (the
    gods and the dead: helmeted warriors with round shields and a forest of upright spears, a few riders and raven
    banners) or 'giants' (bigger, shaggy-headed figures with clubs and axes, a few fire-riders with ochre flames).
    Each figure is a readable silhouette (head, body, legs, shield, spear), spaced so the front ranks read as men
    and the back ranks mass into a host. inner: the side facing the enemy, where each rank reaches further
    forward."""
    rng = np.random.default_rng(seed)
    f = 1 if inner == 'right' else -1
    nrow = len(rows)
    for r_, (y, s, al) in enumerate(rows):
        reach = 60 * r_
        xa_, xb_ = (xa, xb + reach) if inner == 'right' else (xa - reach, xb)
        gap = (30 if r_ >= nrow - 2 else 24) * s
        x = xa_ + rng.uniform(0, gap)
        i = 0
        while x < xb_:
            edge = min(x - xa_, xb_ - x) / (60 * s + 1)
            if edge < 1 and rng.random() > edge:
                x += gap
                continue
            sc = s * rng.uniform(0.92, 1.08)
            yy = y + rng.uniform(-8, 8) * s * (1 + r_ * 0.2)
            rider = (r_ in (1, 2, 3)) and rng.random() < (0.1 if kind == 'gods' else 0.07)
            banner = kind == 'gods' and r_ <= 2 and rng.random() < 0.06
            fills, lines = _warrior_sil(x, yy, sc, f, rng, kind, rider=rider, banner=banner)
            aa = al * a
            for P in fills:
                sk.inkfill(P, a=aa, dur=0.06)
            for P, w in lines:
                sk.add(P, w=w, a=aa, dur=0.04, adv=0.2, wob=0.05)
            if kind == 'giants' and rider:
                flame(sk, x, yy - 120 * sc * 1.32, s=0.5 * sc * 1.32, tongues=2, seed=int(x) % 7)
            x += gap * (2.2 if rider else 1.0) * rng.uniform(0.75, 1.2)
            i += 1


def fire_band(x0, x1, y, h, u=0.0, k=1.0, L=FG_LAYER, seed=0, a=1.0, ink=True):
    """a running line of fire along the ground from x0 to x1 at y, as dynamic items (u animates it): separate
    rising flame TONGUES of uneven height (ochre FIRE washes with an EMBER core, curving and flickering, their tips
    leaning with the wind, a broken ink line on the taller ones) over a low burning ground band, and umber SMOKE
    rising from them and spreading over the land behind (dark washes that drift and widen with u). No accent ink."""
    if x1 - x0 < 4 or k <= 0:
        return []
    rng = np.random.default_rng(seed)
    out = []
    ph0 = rng.uniform(0, 6)
    dens = lambda x: 0.5 + 0.5 * math.sin(x / (h * 2.7) + ph0) * math.cos(x / (h * 6.1) + ph0 * 2)
    # smoke: plumes rising off the thickest burning, leaning with the wind, widening and thinning as they climb and
    # spreading into a low umber pall over the land behind (they drift with u)
    nplume = max(1, int((x1 - x0) / (h * 3.2)))
    for j in range(nplume):
        r_ = np.random.default_rng(seed * 77 + j)
        xb = x0 + (j + r_.uniform(0.2, 0.8)) * (x1 - x0) / nplume
        if dens(xb) < 0.35:
            continue
        H_ = h * k * r_.uniform(2.2, 3.4)
        ys = np.linspace(y - h * k * 0.3, y - H_, 12)
        g = (ys[0] - ys) / max(1.0, ys[0] - ys[-1])
        drift = (h * 0.9 + 25 * math.sin(u * 0.3 + j)) * g ** 1.3
        half = h * (0.25 + 0.9 * g) * (1 + 0.12 * np.sin(g * 8 + u * 0.8 + j))
        xc = xb - drift + h * 0.12 * np.sin(g * 6 + u * 0.6 + j)
        tt = np.linspace(math.pi, 0, 9)
        cap = np.stack([xc[-1] + half[-1] * np.cos(tt), ys[-1] - half[-1] * 0.7 * np.sin(tt) *
                        (1 + 0.15 * np.sin(tt * 5 + u + j))], 1)            # a rounded, billowing top
        P = np.vstack([np.stack([xc - half, ys], 1), cap[1:-1], np.stack([xc + half, ys], 1)[::-1]])
        out.append(('w', P, DARK if j % 2 else UMBERW, (0.2 if j % 2 else 0.28) * a * min(1.0, k * 1.5), L))
    # embers on the ground under the burning stretches (ragged patches, never one long stripe)
    xs = np.linspace(x0, x1, max(8, int((x1 - x0) / (h * 0.5))))
    for i in range(len(xs) - 1):
        xm = 0.5 * (xs[i] + xs[i + 1])
        if dens(xm) < 0.3:
            continue
        r_ = np.random.default_rng(seed * 31 + i)
        yo = h * r_.uniform(-0.38, 0.3)
        P = ellpoly(xm, y + yo, (xs[1] - xs[0]) * 0.75, h * k * r_.uniform(0.08, 0.16) + 2, 10)
        out.append(('w', P, EMBER, 0.38 * a, L))
    # the tongues
    sp = max(h * 0.34, (x1 - x0) / 70.0, 10.0)
    n = max(2, int((x1 - x0) / sp))
    for i in range(n):
        r_ = np.random.default_rng(seed * 1000 + i)
        xc = x0 + (i + r_.uniform(0.1, 0.9)) * (x1 - x0) / n
        dn = dens(xc)
        if dn < 0.22 and r_.random() < 0.8:
            continue                                   # an unburnt gap: the fire runs in fronts, not a hedge
        th = h * k * r_.uniform(0.45, 1.15) * (0.55 + 0.6 * dn) * (0.85 + 0.25 * math.sin(u * (5 + r_.uniform(0, 3)) + i * 1.7))
        bw = sp * r_.uniform(1.0, 1.6)
        lean = h * 0.25 * (0.6 + 0.4 * math.sin(u * 1.3 + i * 0.4)) * r_.choice((-1, 1)) * 0.6 + h * 0.12
        t = np.linspace(0, 1, 11)
        wob = h * 0.07 * np.sin(t * 5 + u * (6 + i % 3) + i)
        cxs = xc + lean * t ** 1.6 + wob * t
        half = bw / 2 * (1 - t) ** 0.75 * (1 + 0.25 * np.sin(t * 7 + i))
        yb_ = y + h * r_.uniform(-0.42, 0.38)          # each tongue stands a little nearer or farther
        ys = yb_ - th * t
        P = np.vstack([np.stack([cxs - half, ys], 1), np.stack([cxs + half, ys], 1)[::-1]])
        out.append(('w', P, FIRE, 0.62 * a, L))
        if th > h * 0.55:
            core = np.vstack([np.stack([cxs - half * 0.45, yb_ - th * 0.6 * t], 1),
                              np.stack([cxs + half * 0.45, yb_ - th * 0.6 * t], 1)[::-1]])
            out.append(('w', core, OCHRE, 0.55 * a, L))
            if ink and r_.random() < 0.55:
                side = np.stack([cxs + half, ys], 1)[2:]
                out.append(('s', side, 1.3, 0.75 * a, L))
                if r_.random() < 0.5:
                    out.append(('s', np.stack([cxs - half, ys], 1)[4:], 1.1, 0.55 * a, L))
        # a loose flame licking above some tongues
        if r_.random() < 0.25:
            ph_ = (u * 0.9 + r_.uniform(0, 1)) % 1.0
            cy_ = yb_ - th * (1.05 + 0.5 * ph_)
            cx_ = xc + lean * (1.1 + 0.4 * ph_)
            q = ellpoly(cx_, cy_, bw * 0.12 * (1 - ph_), th * 0.12 * (1 - ph_) + 1, 8)
            out.append(('w', q, FIRE, 0.6 * a * (1 - ph_), L))
    return out


def set_vigrid(sk, variant='empty', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=321, **kw):
    """S12 the plain of Vigrid, 'a hundred leagues each way': a vast flat plain under a huge sky, a very low horizon,
    faint measuring lines running away to a vanishing point and little cairns along them for scale.
    variants:
      'empty'    the measured plain: a surveyor's line inked along the near edge and ticked (shot 084)
      'armies'   two masses of silhouettes in ranks closing from left (gods and the dead) and right (giants, a few
                 fire-riders): each host on its own layer: 'par' {'left': layer+5, 'right': layer+6} for parallax_items
      'duel'     the plain during the battle: smoke bands, broken spears and shields lying about (night 0.35)
      'burning'  night 0.6: the plain on fire: rows of ochre/umber flames running out to the edges, smoke; still flames
                 are drawn in; dyn fire(u, k): flames spreading outward from the middle (k 0..1)
    anchors: horizon, vp (vanishing point), ground(x) (stand line of the duel figures), centre, night"""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    hor = 470
    vp = (x0 + W * 0.5, hor)
    burning = variant == 'burning'
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, 0, hor, SKYW if not burning else UMBERW, 0.45 if not burning else 0.3)
    if variant in ('duel', 'burning'):
        for i_, yy in enumerate((180, 330)):
            haze_band(sk, x0 - 120, x1 + 120, yy, 170, UMBERW, 0.35, n=3, seed=10 + i_ * 3)
    else:
        for k in range(5):
            yy = rng.uniform(90, hor - 120)
            xa = rng.uniform(x0 - 100, x1 - 700)
            P = np.array([(x, yy + 8 * math.sin((x - xa) / 200.0)) for x in np.linspace(xa, xa + rng.uniform(600, 1200), 30)])
            ln(sk, P, w=1.4, a=0.4)
    ridge(sk, [(x0 - 120, hor), (x0 + W * 0.3, hor - 16), (x0 + W * 0.6, hor - 6), (x1 + 120, hor - 20)], OLIVE, 0.25, w=2.0,
          base=hor + 30, shade=0.0, a=0.6)
    R.L(1)
    plain = rect(x0 - 120, hor, x1 + 120, 1120)
    sk.occ(plain)
    pen(sk, seg((x0 - 120, hor), (x1 + 120, hor)), 2.6)
    wash(sk, plain, OCHRE, 0.22)
    band_wash(sk, x0 - 120, x1 + 120, hor, 1100, UMBERW, 0.25, n=4)
    # measuring lines to the vanishing point, and level lines closing up toward the horizon
    for k in range(-9, 10):
        xb = vp[0] + k * 260
        P = seg(vp, (xb, 1140), 40)
        for q in dashed(P[3:], 18, 22):
            flick(sk, q, w=1.0, a=0.18)
    for j in range(1, 12):
        yy = hor + 640 / (1 + 12.0 / j)
        if yy > 1075:
            break
        for q in dashed(seg((x0 - 100, yy), (x1 + 100, yy)), 30, 40, phase=j * 9):
            flick(sk, q, w=1.0, a=0.16)
    # little cairns along one measuring line, shrinking with distance
    for j in range(1, 9):
        f = 1.0 / (1 + j * 0.9)
        cx_ = vp[0] - 4 * 260 * f
        cy_ = hor + (1140 - hor) * f
        rock(sk, cx_, cy_, 26 * f * 3, 16 * f * 3, a=0.8, wa=0.35, cracks=0, w=max(1.0, 2.2 * f * 2))
    _turf_flicks(sk, lambda x, y: True, x0, x1, hor + 80, 1075, n=W / 30, h=12, a=0.35)
    def ground(x):
        return 880.0
    an.update(horizon=hor, vp=vp, ground=ground, centre=(x0 + W * 0.5, 880), bounds=(x0, x1, 0, 1080))
    if variant == 'empty':
        R.L(3)
        yl = 1005
        pen(sk, seg((x0 + 60, yl), (x1 - 60, yl + 2)), 3.0)
        for i, xx in enumerate(np.arange(x0 + 60, x1 - 40, 96)):
            hh = 26 if i % 5 == 0 else 13
            ln(sk, seg((xx, yl), (xx, yl - hh)), w=2.0 if i % 5 == 0 else 1.4, a=0.9, dur=0.06, adv=0.4)
        an.update(night=0.0, survey=(x0 + 60, x1 - 60, yl))
        return R.finish(an)
    if variant == 'armies':
        R.L(5)
        rows_ = [(545, 0.32, 0.32), (575, 0.42, 0.4), (615, 0.54, 0.48), (665, 0.68, 0.56), (730, 0.84, 0.64), (815, 1.0, 0.72)]
        _host(sk, x0 - 140, x0 + W * 0.3, rows_, 'gods', seed=seed, inner='right')
        R.L(6)
        _host(sk, x0 + W * 0.7, x1 + 140, rows_, 'giants', seed=seed + 1, inner='left')
        an.update(night=0.15, par={'left': layer + 5, 'right': layer + 6})
        return R.finish(an)
    if variant == 'duel':
        R.L(3)
        for _ in range(9):
            xx, yy = rng.uniform(x0, x1), rng.uniform(800, 1060)
            ang = rng.uniform(-0.3, 0.3)
            Ls = rng.uniform(140, 260) * yy / 1000
            ln(sk, rot(seg((xx - Ls / 2, yy), (xx + Ls / 2, yy)), (xx, yy), ang), w=2.0, a=0.85)
            if rng.random() < 0.5:
                P = ellpoly(xx + rng.uniform(-60, 60), yy + 10, 34 * yy / 1000, 12 * yy / 1000, 16)
                sk.occ(P)
                ln(sk, np.vstack([P, P[:1]]), w=1.6)
                wash(sk, P, UMBERW, 0.4)
        an.update(night=0.35)
        return R.finish(an)
    if variant == 'burning':
        R.L(2)
        rows = [(530, 34, 0.55), (600, 52, 0.7), (690, 78, 0.85), (800, 110, 1.0), (950, 150, 1.0)]
        cx_ = x0 + W * 0.5
        for i, f in enumerate((0.12, 0.38, 0.61, 0.86)):
            xx = x0 + W * f + rng.uniform(-60, 60)
            # smoke plumes billowing up and leaning with the wind, wider as they rise
            for k_, ww in enumerate((1.0, 0.6)):
                ys = np.linspace(560, -120, 18)
                g = (560 - ys) / 680
                half = (70 + 260 * g ** 1.2) * ww
                xc = xx - g * 260 + 26 * np.sin(ys / 70.0 + i)
                lf = np.stack([xc - half + 18 * np.sin(ys / 45.0 + i * 2), ys], 1)
                rt = np.stack([xc + half + 18 * np.sin(ys / 40.0 + i * 3), ys], 1)
                wash(sk, np.vstack([lf, rt[::-1]]), DARK, 0.16, k=i * 2 + k_ + 1)
                if k_ == 0:
                    flick(sk, lf[1:8], w=1.1, a=0.35)
        R.L(3)
        for j_, (yy, hh, al) in enumerate(rows):
            for it in fire_band(x0 - 120, x1 + 120, yy, hh, u=0.3, seed=seed + j_, a=al):
                if it[0] == 's':
                    ln(sk, it[1], w=it[2], a=it[3], wob=0.2)
                else:
                    wash(sk, it[1], it[2], it[3], k=j_ + (1 if it[2] == EMBER else 0))
        R.L(7)
        _soft_glow(sk, cx_, 760, W * 0.5, 260, a=0.45)

        def fire(u, k=1.0, L=layer + 9):
            out = []
            for j_, (yy, hh, al) in enumerate(rows):
                half = (W * 0.62 + 120) * min(1.0, k * (1.25 - 0.05 * j_))
                out += fire_band(cx_ - half, cx_ + half, yy, hh, u=u, seed=seed + 10 + j_, a=al)
            return out
        an.update(night=0.6, glows=[(cx_, 760, 900)], fire_rows=rows)
        an['dyn'] = {'fire': fire}
        return R.finish(an)
    raise ValueError('set_vigrid variant: ' + variant)


# =================================================================== S14 the desk (Norse): set_desk and its objects
# The paper table seen from above and in front, as in film 1 (objects on bare paper with soft shadows). Lettering
# (captions, tags) is the cards builder's: these functions draw objects only and return anchors for the lettering.
def _xf(P, c, ang):
    return rot(np.asarray(P, float), (0, 0), ang) + c


def _script(sk, x0, y0, x1, rows, lh, rng, c=(0, 0), ang=0.0, amp=2.0, per=5.5, w=1.15, a=0.85, indent=None, skip=()):
    """dense minuscule as wavy ink words (no real letters), in a frame rotated by ang about c. skip: rows left blank"""
    for r in range(rows):
        if r in skip:
            continue
        y = y0 + r * lh
        x = x0 + (indent[r] if indent and r < len(indent) else 0)
        xe = x1 - (rng.uniform(0, (x1 - x0) * 0.5) if r == rows - 1 else rng.uniform(0, 6))
        while x < xe - 8:
            L = rng.uniform(14, 52)
            xb = min(xe, x + L)
            P = wave(x, xb, y, amp * rng.uniform(0.7, 1.2), per * rng.uniform(0.8, 1.2), rng.uniform(0, 6), step=2.0)
            sk.add(_xf(P, c, ang), w=w, a=a * rng.uniform(0.8, 1.0), wob=0.05, dur=0.03, adv=0.25)
            if rng.uniform() < 0.25:
                px = rng.uniform(x, xb)
                sk.add(_xf(seg((px, y - amp * 2.6 * rng.choice([1, -1])), (px + 1.5, y)), c, ang), w=w * 0.9, a=a, wob=0.02,
                       dur=0.02, adv=0.2)
            x = xb + rng.uniform(5, 9)


def _shadow_(sk, x, y, rx, ry, a=0.2):
    wash(sk, ellpoly(x, y, rx, ry, 24), UMBERW, a)


def set_desk_leaf(sk, x, y, s=1.0, ang=-0.04, cross=True, rows=24, seed=8, written=None, vellum=True):
    """a vellum leaf: worn edges, drypoint ruling, a single column of dense minuscule, a tiny cross in the outer margin
    (cross=True). written: number of rows written (None = all; the rest ruled and blank, for the writing hand).
    Returns dict(leaf=poly, cross=(x, y), text=(x0, y0, x1, y1) frame-aligned box, row_y(r) -> world (x0, y), (x1, y),
    pen=(x, y) where the writing stops)"""
    rng = np.random.default_rng(seed)
    w, h = 520 * s, 700 * s
    pts = []
    for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        for u in np.linspace(0, 1, 9, endpoint=False):
            pts.append(((ax + (bx - ax) * u) * w / 2 + rng.normal(0, 3 * s), (ay + (by - ay) * u) * h / 2 + rng.normal(0, 3 * s)))
    leaf = _xf(np.array(pts), (x, y), ang)
    _shadow_(sk, x + 18 * s, y + h / 2 + 6 * s, w * 0.55, 16 * s, a=0.18)
    sk.occ(leaf, dur=0.2)
    ln(sk, np.vstack([leaf, leaf[:1]]), w=2.0, wob=0.5)
    wash(sk, leaf, SKYW, 0.65)
    wash(sk, leaf, OCHRE, 0.16, k=1)
    wash(sk, _xf(ellpoly(-w * 0.28, h * 0.33, 70 * s, 50 * s, 18), (x, y), ang), UMBERW, 0.14)
    tx0, tx1, ty0 = -w * 0.36, w * 0.3, -h * 0.36
    lh = (h * 0.72) / rows
    for r in range(rows + 1):
        sk.add(_xf(seg((tx0, ty0 + r * lh + 4 * s), (tx1, ty0 + r * lh + 4 * s)), (x, y), ang), w=0.6, a=0.18, wob=0.05, dur=0.02, adv=0.1)
    nw = rows if written is None else written
    _script(sk, tx0, ty0, tx1, nw, lh, rng, c=(x, y), ang=ang, amp=1.9 * s, per=5.2 * s, indent=[60 * s] * 3)
    cxy = _xf(np.array([(tx1 + 50 * s, ty0 + lh * 6)]), (x, y), ang)[0]
    if cross:
        sk.add(seg(cxy + (0, -9 * s), cxy + (0, 9 * s)), w=1.4, a=0.9, wob=0.05, dur=0.05)
        sk.add(seg(cxy + (-6 * s, -3 * s), cxy + (6 * s, -3 * s)), w=1.4, a=0.9, wob=0.05, dur=0.05)
    pen_ = _xf(np.array([(tx0 + (tx1 - tx0) * 0.55, ty0 + (nw - 1) * lh)]), (x, y), ang)[0] if nw > 0 else \
        _xf(np.array([(tx0, ty0)]), (x, y), ang)[0]

    def row_y(r):
        return tuple(_xf(np.array([(tx0, ty0 + r * lh)]), (x, y), ang)[0]), tuple(_xf(np.array([(tx1, ty0 + r * lh)]), (x, y), ang)[0])
    return dict(leaf=leaf, cross=tuple(cxy), text=(x + tx0, y + ty0, x + tx1, y + ty0 + rows * lh), row_y=row_y, pen=tuple(pen_),
                lh=lh)


def set_desk_codex(sk, x, y, s=1.0, open=False, gap=False, seed=11, cover=None):
    """THE SMALL CODEX (Codex Regius): a small, thick vellum book with worn, rounded corners. Closed: seen a little
    from above, its thick page block showing. Open: two pages of dense single-column minuscule; gap=True leaves a short
    blank space in the right page (shot 142: the place where Hauksbok has a stanza). (x, y) = centre.
    Returns dict(rect, gap=(x, y) centre of the blank, pages=(left box, right box))"""
    rng = np.random.default_rng(seed)
    col = cover or SKYW
    if not open:
        w, h, th = 290 * s, 370 * s, 46 * s
        x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
        _shadow_(sk, x + th, y1 + th * 0.8, w * 0.6, 18 * s)
        blk = np.array([(x1 - 10 * s, y0 + 6 * s), (x1 + th * 0.5, y0 + th * 0.5), (x1 + th * 0.5, y1 + th * 0.6), (x0 + th * 0.4, y1 + th * 0.6),
                        (x0 + 6 * s, y1)])
        sk.occ(np.vstack([blk, [(x1, y1)]]))
        ln(sk, blk, w=2.0)
        for k in range(1, 6):
            f = k / 6
            ln(sk, seg((x1 + th * 0.5 * f, y0 + 6 * s + th * 0.5 * f), (x1 + th * 0.5 * f, y1 + th * 0.6 * f)), w=0.8, a=0.5, dur=0.03, adv=0.2)
            ln(sk, seg((x0 + 6 * s + th * 0.4 * f, y1 + th * 0.6 * f), (x1 + th * 0.5 * f, y1 + th * 0.6 * f)), w=0.8, a=0.5, dur=0.03, adv=0.2)
        wash(sk, np.vstack([blk, [(x1, y1)]]), CREAMW, 0.6)
        wash(sk, np.vstack([blk, [(x1, y1)]]), UMBERW, 0.15, k=1)
        r = 34 * s
        cov = np.vstack([arc(x1 - r, y0 + r, r, r, -90, 0, 8), arc(x1 - r * 0.6, y1 - r * 0.6, r * 0.6, r * 0.6, 0, 90, 8),
                         arc(x0 + r * 1.2, y1 - r * 1.2, r * 1.2, r * 1.2, 90, 180, 8), arc(x0 + r * 0.7, y0 + r * 0.7, r * 0.7, r * 0.7, 180, 270, 8)])
        sk.occ(cov)
        pen(sk, np.vstack([cov, cov[:1]]), 2.8)
        wash(sk, cov, col, 0.6)
        wash(sk, cov, OCHRE, 0.22, k=1)
        for k in range(4):     # wear and stains
            c = (rng.uniform(x0 + 30, x1 - 30), rng.uniform(y0 + 30, y1 - 30))
            wash(sk, ellpoly(c[0], c[1], rng.uniform(20, 60) * s, rng.uniform(14, 40) * s, 14), UMBERW, 0.14, k=2 + k)
        for c in ((x0 + 10 * s, y0 + 10 * s), (x1 - 12 * s, y1 - 12 * s)):
            flick(sk, arc(c[0], c[1], 18 * s, 18 * s, 0, 360, 12)[:6], w=1.0, a=0.5)
        ln(sk, seg((x0 + 20 * s, y0 + 6 * s), (x0 + 20 * s, y1 - 6 * s)), w=1.2, a=0.55)
        for yy in (y0 + h * 0.3, y0 + h * 0.7):
            ln(sk, seg((x0 + 4 * s, yy), (x0 + 22 * s, yy)), w=1.6, a=0.8)
        return dict(rect=(x0, y0, x1, y1), gap=None, pages=None)
    pw, ph = 250 * s, 340 * s
    _shadow_(sk, x + 10 * s, y + ph / 2 + 16 * s, pw * 1.1, 18 * s)
    cov = rect(x - pw - 10 * s, y - ph / 2 - 6 * s, x + pw + 10 * s, y + ph / 2 + 14 * s)
    ln(sk, np.vstack([cov, cov[:1]]), w=2.2)
    wash(sk, cov, col, 0.45)
    wash(sk, cov, UMBERW, 0.18, k=1)
    pages = []
    gap_c = None
    L0 = sk.layer
    sk.on(math.floor(L0) + 0.4)
    for side in (-1, 1):
        xo = x + side * pw
        top = bez((xo, y - ph / 2), (xo - side * pw * 0.4, y - ph / 2 - 6 * s), (x + side * 26 * s, y - ph / 2 - 4 * s), (x + side * 3 * s, y - ph / 2 + 10 * s))
        bot = bez((xo, y + ph / 2), (xo - side * pw * 0.4, y + ph / 2 - 4 * s), (x + side * 26 * s, y + ph / 2 - 2 * s), (x + side * 3 * s, y + ph / 2 + 12 * s))
        page = np.vstack([top, bot[::-1]])
        sk.occ(page)
        ln(sk, top, w=1.8)
        ln(sk, bot, w=1.8)
        ln(sk, seg((xo, y - ph / 2), (xo, y + ph / 2)), w=1.8)
        wash(sk, page, SKYW, 0.6)
        wash(sk, page, OCHRE, 0.12, k=1)
        for gw, ga in ((34, 0.1), (16, 0.12)):
            wash(sk, np.array([(x, y - ph / 2 + 10 * s), (x + side * gw * s, y - ph / 2 + 6 * s), (x + side * gw * s, y + ph / 2 + 6 * s),
                               (x, y + ph / 2 + 12 * s)]), UMBERW, ga, k=2)
        bx0, bx1 = (x - pw + 34 * s, x - 34 * s) if side < 0 else (x + 34 * s, x + pw - 34 * s)
        by0 = y - ph / 2 + 36 * s
        lh = 13.5 * s
        rows = int((ph - 70 * s) / lh)
        skip = ()
        if gap and side > 0:
            skip = (9, 10, 11)
            gap_c = ((bx0 + bx1) / 2, by0 + 10 * lh)
        _script(sk, bx0, by0, bx1, rows, lh, rng, amp=1.6 * s, per=4.6 * s, w=1.0, skip=skip)
        pages.append((bx0, by0, bx1, by0 + rows * lh))
    ln(sk, seg((x, y - ph / 2 + 10 * s), (x, y + ph / 2 + 12 * s)), w=1.6)
    sk.on(L0)
    return dict(rect=tuple(cov[0]) + tuple(cov[2]), gap=gap_c, pages=tuple(pages))


def set_desk_volume(sk, x, y, s=1.0, open=False, cross=False, seed=12, written=None):
    """THE LARGER VOLUME (Snorri's Edda; also 'a larger closed book with a cross on its cover' at shot 159 with
    cross=True): a big leather-bound book. Closed: cover with tooled frame and raised bands, a clasp; open: two pages
    of two-column script (written = rows written on the right page, the rest blank for the writing hand).
    Returns dict(rect, pages, pen=(x, y) where the right page's writing stops)"""
    rng = np.random.default_rng(seed)
    if not open:
        w, h, th = 430 * s, 560 * s, 40 * s
        x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
        _shadow_(sk, x + th, y1 + th, w * 0.6, 20 * s)
        blk = np.array([(x1, y0 + 4 * s), (x1 + th, y0 + th * 0.7), (x1 + th, y1 + th * 0.7), (x0 + th, y1 + th * 0.7), (x0, y1)])
        sk.occ(np.vstack([blk, [(x1, y1)]]))
        ln(sk, blk, w=2.0)
        for k in range(1, 4):
            ln(sk, seg((x1 + th * k / 4, y0 + th * 0.7 * k / 4), (x1 + th * k / 4, y1 + th * 0.7 * k / 4)), w=0.8, a=0.5, dur=0.03, adv=0.2)
        wash(sk, np.vstack([blk, [(x1, y1)]]), CREAMW, 0.5)
        cov = rect(x0, y0, x1, y1)
        sk.occ(cov)
        pen(sk, np.vstack([cov, cov[:1]]), 3.0)
        wash(sk, cov, UMBERW, 0.55)
        wash(sk, rect(x0, y0, x0 + w * 0.09, y1), DARK, 0.25, k=1)
        m = 0.1 * w
        ln(sk, np.vstack([rect(x0 + m, y0 + m, x1 - m, y1 - m), [(x0 + m, y0 + m)]]), w=1.6, a=0.8)
        ln(sk, np.vstack([rect(x0 + m + 10 * s, y0 + m + 10 * s, x1 - m - 10 * s, y1 - m - 10 * s), [(x0 + m + 10 * s, y0 + m + 10 * s)]]), w=1.0, a=0.6)
        for yy in (y0 + h * 0.2, y0 + h * 0.4, y0 + h * 0.6, y0 + h * 0.8):
            ln(sk, seg((x0 + 2 * s, yy), (x0 + w * 0.09, yy)), w=2.0, a=0.85)
        cl = rect(x1 - 14 * s, y - 30 * s, x1 + 26 * s, y + 30 * s)
        sk.occ(cl)
        ln(sk, np.vstack([cl, cl[:1]]), w=1.8)
        wash(sk, cl, IRON, 0.55)
        if cross:
            cx_, cy_ = x + w * 0.02, y - h * 0.04
            for P in (rect(cx_ - 14 * s, cy_ - 120 * s, cx_ + 14 * s, cy_ + 150 * s), rect(cx_ - 90 * s, cy_ - 50 * s, cx_ + 90 * s, cy_ - 22 * s)):
                sk.occ(P)
                ln(sk, np.vstack([P, P[:1]]), w=2.0)
                wash(sk, P, GOLDH, 0.55)
        return dict(rect=(x0, y0, x1, y1), pages=None, pen=None)
    pw, ph = 360 * s, 480 * s
    _shadow_(sk, x + 14 * s, y + ph / 2 + 18 * s, pw * 1.1, 20 * s)
    cov = rect(x - pw - 14 * s, y - ph / 2 - 8 * s, x + pw + 14 * s, y + ph / 2 + 18 * s)
    ln(sk, np.vstack([cov, cov[:1]]), w=2.4)
    wash(sk, cov, UMBERW, 0.55)
    pages = []
    pen_ = None
    L0 = sk.layer
    sk.on(math.floor(L0) + 0.4)
    for side in (-1, 1):
        xo = x + side * pw
        top = bez((xo, y - ph / 2), (xo - side * pw * 0.4, y - ph / 2 - 6 * s), (x + side * 30 * s, y - ph / 2 - 4 * s), (x + side * 4 * s, y - ph / 2 + 12 * s))
        bot = bez((xo, y + ph / 2), (xo - side * pw * 0.4, y + ph / 2 - 4 * s), (x + side * 30 * s, y + ph / 2 - 2 * s), (x + side * 4 * s, y + ph / 2 + 14 * s))
        page = np.vstack([top, bot[::-1]])
        sk.occ(page)
        ln(sk, top, w=2.0)
        ln(sk, bot, w=2.0)
        ln(sk, seg((xo, y - ph / 2), (xo, y + ph / 2)), w=2.0)
        wash(sk, page, SKYW, 0.55)
        wash(sk, page, OCHRE, 0.1, k=1)
        wash(sk, np.array([(x, y - ph / 2 + 12 * s), (x + side * 36 * s, y - ph / 2 + 8 * s), (x + side * 36 * s, y + ph / 2 + 8 * s),
                           (x, y + ph / 2 + 14 * s)]), UMBERW, 0.12, k=2)
        bx0, bx1 = (x - pw + 40 * s, x - 40 * s) if side < 0 else (x + 40 * s, x + pw - 40 * s)
        by0 = y - ph / 2 + 44 * s
        lh = 15 * s
        rows = int((ph - 90 * s) / lh)
        cw = (bx1 - bx0 - 24 * s) / 2
        for c_ in range(2):
            cx0 = bx0 + c_ * (cw + 24 * s)
            nr = rows
            if side > 0 and written is not None:
                nr = max(0, min(rows, written - c_ * rows))
            _script(sk, cx0, by0, cx0 + cw, nr, lh, rng, amp=1.7 * s, per=4.8 * s, w=1.0)
            if side > 0 and written is not None and 0 < nr < rows and pen_ is None:
                pen_ = (cx0 + cw * 0.6, by0 + (nr - 1) * lh)
        pages.append((bx0, by0, bx1, by0 + rows * lh))
    ln(sk, seg((x, y - ph / 2 + 12 * s), (x, y + ph / 2 + 14 * s)), w=1.8)
    sk.on(L0)
    return dict(rect=tuple(cov[0]) + tuple(cov[2]), pages=tuple(pages), pen=pen_)


def set_desk_quill(sk, x, y, s=1.0, ang=-0.9):
    """a goose quill: (x, y) = the nib; the feather runs up and back along ang (radians from +x, screen)"""
    L = 420 * s
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    p = np.array([x, y], float)
    shaft = np.array([p, p + d * L])
    nib = np.array([p, p + d * 24 * s + n * 5 * s, p + d * 24 * s - n * 5 * s, p])
    sk.occ(nib)
    ln(sk, nib, w=1.4)
    sk.inkfill(np.array([p, p + d * 10 * s + n * 2 * s, p + d * 10 * s - n * 2 * s]), a=0.9, dur=0.1)
    vane = []
    for t in np.linspace(0.25, 1.0, 16):
        wv = 34 * s * math.sin(math.pi * min(1, (t - 0.25) / 0.75 * 0.9 + 0.1)) ** 0.7
        vane.append(p + d * L * t + n * wv)
    vane2 = [p + d * L * t - n * 20 * s * math.sin(math.pi * min(1, (t - 0.3) / 0.7 * 0.9 + 0.1)) ** 0.7 for t in np.linspace(0.3, 1.0, 14)]
    V1 = np.vstack([[p + d * L * 0.25], vane, [p + d * L]])
    V2 = np.vstack([[p + d * L * 0.3], vane2, [p + d * L]])
    for V in (V1, V2):
        sk.occ(V)
        ln(sk, V, w=1.6)
        wash(sk, V, CREAMW, 0.6)
        wash(sk, V, STONE, 0.18, k=1)
    for t in np.linspace(0.32, 0.95, 12):
        a0 = p + d * L * t
        flick(sk, seg(a0, a0 + n * 26 * s * math.sin(math.pi * t) + d * 26 * s), w=0.8, a=0.45)
    ln(sk, shaft, w=1.8)
    return dict(nib=(x, y), top=tuple(p + d * L))


def set_desk_knife(sk, x, y, s=1.0, ang=0.15, kind='small'):
    """a small knife lying on the table (kind 'small': a pen-knife; 'cobbler': a short broad round-ended blade).
    (x, y) = blade tip. Returns dict(tip, edge=[(x, y)], handle)"""
    c = (x, y)
    if kind == 'cobbler':
        bl = np.vstack([arc(36 * s, 0, 40 * s, 30 * s, 90, 270, 14), [(150 * s, -24 * s), (150 * s, 14 * s)]])
        bl = np.vstack([[(150 * s, 14 * s)], bl])
    else:
        bl = np.array([(0, 0), (40 * s, -14 * s), (160 * s, -16 * s), (160 * s, 6 * s), (30 * s, 6 * s)])
    hd = np.vstack([[(155 * s, -18 * s)], arc(305 * s, -4 * s, 22 * s, 16 * s, -90, 90, 10), [(155 * s, 10 * s)]])
    B, Hn = _xf(bl, c, ang), _xf(hd, c, ang)
    _shadow_(sk, x + 160 * s * math.cos(ang), y + 26 * s, 170 * s, 9 * s, a=0.15)
    for P, col, wa in ((B, IRON, 0.45), (Hn, UMBERW, 0.5)):
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=1.8)
        wash(sk, P, col, wa)
    flick(sk, _xf(seg((30 * s, -2 * s), (150 * s, -6 * s)), c, ang), w=1.0, a=0.5)
    for k in range(2):
        sk.inkfill(_xf(ellpoly(200 * s + k * 80 * s, -5 * s, 4 * s, 4 * s, 8), c, ang), a=0.85, dur=0.05)
    return dict(tip=(x, y), handle=tuple(_xf(np.array([(250 * s, 0)]), c, ang)[0]))


def set_desk_parings(sk, x, y, n=5, s=1.0, seed=4):
    """a few crescent nail parings on the table (shot 075). Returns their centres"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        px, py = x + rng.uniform(-90, 90) * s, y + rng.uniform(-50, 50) * s
        a0 = rng.uniform(0, 360)
        o = arc(px, py, 22 * s, 22 * s, a0, a0 + 150, 14)
        i_ = arc(px + 9 * s * math.cos(math.radians(a0 + 75)), py + 9 * s * math.sin(math.radians(a0 + 75)), 19 * s, 17 * s, a0 + 165, a0 - 15, 14)
        P = np.vstack([o, i_])
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=1.3)
        wash(sk, P, LINEN, 0.55)
        out.append((px, py))
    return out


def set_desk_ruler(sk, x, y, L=700, s=1.0, ang=0.0):
    """a wooden ruler with tick marks. (x, y) = left end of its near edge"""
    c = (x, y)
    P = _xf(rect(0, -40 * s, L, 0), c, ang)
    _shadow_(sk, x + L / 2 * math.cos(ang), y + 14 * s, L * 0.5, 8 * s, a=0.15)
    sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=2.0)
    wash(sk, P, OCHRE, 0.45)
    for i, xx in enumerate(np.arange(16 * s, L - 8, 20 * s)):
        hh = 18 * s if i % 5 == 0 else 9 * s
        sk.add(_xf(seg((xx, 0), (xx, -hh)), c, ang), w=1.0, a=0.8, wob=0.02, dur=0.02, adv=0.15)
    return dict(ends=(tuple(P[3]), tuple(P[2])))


def _sole(L, w):
    """a shoe sole outline, heel at -x, toe at +x"""
    u = np.linspace(0.04, 0.96, 30)
    prof = np.interp(u, [0, 0.12, 0.3, 0.45, 0.62, 0.75, 0.88, 1.0], [0.3, 0.46, 0.44, 0.38, 0.47, 0.5, 0.42, 0.18])
    xs = (u - 0.5) * L
    up = np.stack([xs, -prof * w - 0.04 * w * np.sin(u * math.pi)], 1)
    dn = np.stack([xs, prof * w * 0.92], 1)[::-1]
    toe = arc(xs[-1], (up[-1][1] + dn[0][1]) / 2, 0.04 * L + 6, (dn[0][1] - up[-1][1]) / 2, -90, 90, 8)
    heel = arc(xs[0], (up[0][1] + dn[-1][1]) / 2, 0.05 * L, (dn[-1][1] - up[0][1]) / 2, 90, 270, 8)
    return np.vstack([up, toe, dn, heel])


def set_desk_shoe(sk, x, y, s=1.0, cut=True, knife=False):
    """a leather shoe sole seen from above with (cut=True) a toe-piece and a heel-piece trimmed off and lying beside it
    (shot 100); the cobbler's knife goes with set_desk_knife(kind='cobbler'). Returns dict(sole, toe, heel)"""
    P = _sole(420 * s, 150 * s) + (x, y)
    _shadow_(sk, x + 10 * s, y + 70 * s, 200 * s, 14 * s, a=0.15)
    if cut:
        # fix round 1: the cobbler's sole with its stitch holes, the toe-piece just cut away and curling off the fresh
        # edge, the heel-piece lying by (beasts.cobbler_trim; knife=True lays the knife on the cut too)
        import beasts as _B
        A = _B.cobbler_trim(sk, x, y, s * 1.0, knife=knife)
        return dict(sole=A['sole'], toe=A['scrap'], heel=A['heel'])
    if False:
        keep = P[(P[:, 0] > x - 170 * s) & (P[:, 0] < x + 170 * s)]
        sk.occ(keep)
        ln(sk, np.vstack([keep, keep[:1]]), w=2.2)
        wash(sk, keep, UMBERW, 0.45)
        toe = P[P[:, 0] >= x + 170 * s] + (60 * s, -40 * s)
        heel = P[P[:, 0] <= x - 170 * s] + (-70 * s, 50 * s)
        for Q in (toe, heel):
            Q = np.vstack([Q, Q[:1]])
            sk.occ(Q)
            ln(sk, Q, w=1.8)
            wash(sk, Q, UMBERW, 0.45)
        return dict(sole=(x, y), toe=tuple(toe.mean(0)), heel=tuple(heel.mean(0)))
    sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=2.2)
    wash(sk, P, UMBERW, 0.45)
    return dict(sole=(x, y), toe=None, heel=None)


def thick_shoe(sk, x, y, s=1.0, pieces=True, a=1.0):
    """the outline of one very thick shoe (Vidar's), side view, its sole built up of many stacked scraps (pieces=True
    draws the layers). (x, y) = the middle of its foot. Returns dict(top=(x, y))"""
    if pieces:
        # fix round 1: a turnshoe on a sole of stitched leather offcuts (beasts.shoe_layers, all layers at once)
        import beasts as _B
        _B.shoe_layers(sk, x, y, s, sk.t, [sk.t + 0.1 * k for k in range(7)], layer=sk.layer)
        return dict(top=(x, y - 268 * s))
    upper = smooth((x - 170 * s, y - 150 * s), (x - 160 * s, y - 260 * s), (x - 60 * s, y - 280 * s), (x - 20 * s, y - 200 * s),
                   (x + 80 * s, y - 180 * s), (x + 190 * s, y - 150 * s))
    sk.occ(np.vstack([upper, [(x + 190 * s, y - 140 * s), (x - 170 * s, y - 140 * s)]]))
    ln(sk, upper, w=2.4, a=a)
    wash(sk, np.vstack([upper, [(x + 190 * s, y - 140 * s), (x - 170 * s, y - 140 * s)]]), UMBERW, 0.4)
    n = 7
    for k in range(n):
        y0_ = y - 150 * s + k * 150 * s / n
        P = np.array([(x - 180 * s + k * 2 * s, y0_), (x + 200 * s - k * 3 * s, y0_ + 2 * s), (x + 196 * s - k * 3 * s, y0_ + 150 * s / n),
                      (x - 178 * s + k * 2 * s, y0_ + 150 * s / n)])
        if pieces:
            sk.occ(P)
            ln(sk, np.vstack([P, P[:1]]), w=1.6, a=a)
            wash(sk, P, UMBERW if k % 2 else OCHRE, 0.4)
    return dict(top=(x, y - 280 * s))


def set_desk_stitched(sk, x, y, s=1.0, seed=21):
    """leaves from different books laid edge to edge and stitched with a visible thread; the edges and the lines of
    script do not line up (shot 106). (x, y) = centre. Returns dict(seams=[(x, y0, y1)])"""
    rng = np.random.default_rng(seed)
    specs = [(-560, -20, 0.04, 360, 520, SKYW), (-180, 30, -0.03, 390, 470, CREAMW), (200, -40, 0.06, 340, 560, SKYW),
             (560, 10, -0.02, 360, 500, LINEN)]
    seams = []
    prev = None
    for i, (dx, dy, ang, w, h, col) in enumerate(specs):
        c = (x + dx * s, y + dy * s)
        P = _xf(rect(-w * s / 2, -h * s / 2, w * s / 2, h * s / 2), c, ang)
        _shadow_(sk, c[0] + 10, c[1] + h * s / 2 + 8, w * s * 0.5, 12 * s, a=0.12)
        sk.on(sk.layer)
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=1.8)
        wash(sk, P, col, 0.6)
        wash(sk, P, OCHRE, 0.1, k=1)
        lh = rng.uniform(13, 19) * s
        rows = int(h * s * 0.8 / lh)
        _script(sk, -w * s * 0.4, -h * s * 0.4, w * s * 0.4, rows, lh, rng, c=c, ang=ang, amp=1.7 * s, per=5 * s, w=1.0)
        if prev is not None:
            xm = (prev[1][0] + P[0][0]) / 2
            y0_, y1_ = max(prev[1][1], P[0][1]) + 20 * s, min(prev[2][1], P[3][1]) - 20 * s
            ys = np.arange(y0_, y1_, 26 * s)
            st = []
            for j, yy in enumerate(ys):
                st.append((xm + (14 if j % 2 else -14) * s, yy))
            ln(sk, np.array(st), w=1.6, a=0.95)
            for p in st:
                sk.inkfill(ellpoly(p[0], p[1], 2.4 * s, 2.4 * s, 8), a=0.9, dur=0.03)
            seams.append((xm, y0_, y1_))
        prev = P
    return dict(seams=seams)


def set_desk(sk, variant='books', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=331, **kw):
    """S14 the desk (Norse): objects on the bare paper table, soft shadows, no table edge (as film 1's desk).
    variants (and their main anchors in the returned dict):
      'books'      the small codex (left) and the larger volume (right), closed (shot 007): codex, volume
      'leaf'       a vellum leaf being written, the quill at the end of the last line, a tiny cross in the margin
                   (shots 010, 138): leaf (dict with 'cross', 'pen'), quill
      'codex_open' the small codex open, room at the right for ink tags (shot 032): codex, tags [(x, y)]
      'knife'      top-down: a small knife and a few crescent parings (shot 075): knife, parings
      'shoe'       a shoe sole with toe and heel pieces trimmed off, the cobbler's knife, and (faint, dotted) the place
                   where the scraps gather into the thick shoe (shot 100): shoe, knife, thick (x, y); also thick_shoe()
      'stitched'   leaves laid edge to edge and stitched, edges not lining up (shot 106): stitched
      'ruler'      the small codex closed with a ruler beside it for scale (shot 108): codex, ruler
      'copy'       the larger volume open, the small codex open beside it; the right page half written (shot 109):
                   volume ('pen' = where the writing hand is), codex
      'two'        the small codex open with a blank gap and the larger volume open (shot 142): codex ('gap'), volume
      'divide'     a page of verse with a ruler laid across between two stanzas (shot 148): leaf, ruler, line=(x0, x1, y)
                   where the unfinished dividing line goes
      'wide'       the stitched leaves, the two codices (shot 149): stitched, codex, volume, marks [(x, y)] for the
                   pencilled question marks
      'scribe'     the vellum leaf and quill, the small codex, and further off a larger closed book with a cross on its
                   cover (shot 159): leaf, quill, codex, volume
    anchors also: night 0.0, bounds."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    an = {}
    X = lambda f: x0 + width * f
    R.L(2)
    if variant == 'books':
        an['codex'] = set_desk_codex(sk, X(0.3), 560, s=1.0)
        an['volume'] = set_desk_volume(sk, X(0.66), 540, s=1.0)
    elif variant == 'leaf':
        an['leaf'] = L_ = set_desk_leaf(sk, X(0.48), 540, s=1.2, written=20, rows=26)
        R.L(4)
        an['quill'] = set_desk_quill(sk, L_['pen'][0], L_['pen'][1], s=1.1, ang=-0.85)
    elif variant == 'codex_open':
        an['codex'] = set_desk_codex(sk, X(0.36), 560, s=1.3, open=True)
        an['tags'] = [(X(0.74), 360), (X(0.74), 540), (X(0.74), 720)]
    elif variant == 'knife':
        an['knife'] = set_desk_knife(sk, X(0.36), 520, s=1.6, ang=0.2)
        an['parings'] = set_desk_parings(sk, X(0.7), 640, n=7, s=2.0)
    elif variant == 'shoe':
        an['shoe'] = set_desk_shoe(sk, X(0.42), 560, s=1.4)
        an['knife'] = set_desk_knife(sk, X(0.2), 820, s=1.2, ang=-0.1, kind='cobbler')
        an['thick'] = (X(0.78), 760)
    elif variant == 'stitched':
        an['stitched'] = set_desk_stitched(sk, X(0.5), 540, s=1.0)
    elif variant == 'ruler':
        an['codex'] = set_desk_codex(sk, X(0.45), 520, s=1.35)
        an['ruler'] = set_desk_ruler(sk, X(0.25), 900, L=width * 0.5, s=1.2)
    elif variant == 'copy':
        an['volume'] = set_desk_volume(sk, X(0.63), 560, s=1.15, open=True, written=34)
        R.L(4)
        an['codex'] = set_desk_codex(sk, X(0.2), 640, s=0.85, open=True)
    elif variant == 'two':
        an['codex'] = set_desk_codex(sk, X(0.26), 560, s=0.95, open=True, gap=True)
        an['volume'] = set_desk_volume(sk, X(0.7), 540, s=0.95, open=True)
    elif variant == 'divide':
        an['leaf'] = L_ = set_desk_leaf(sk, X(0.5), 540, s=1.35, rows=24, cross=False, ang=0.0)
        a_, b_ = L_['row_y'](12)
        yy = a_[1] - L_['lh'] * 0.5
        R.L(4)
        an['ruler'] = set_desk_ruler(sk, X(0.12), yy + 40, L=width * 0.76, s=1.0)
        an['line'] = (a_[0], b_[0], yy)
    elif variant == 'wide':
        an['stitched'] = set_desk_stitched(sk, X(0.5), 330, s=0.72)
        an['codex'] = set_desk_codex(sk, X(0.26), 800, s=0.75, open=True, gap=True)
        an['volume'] = set_desk_volume(sk, X(0.72), 800, s=0.62, open=True)
        an['marks'] = [(X(0.2), 130), (X(0.46), 120), (X(0.75), 110), (X(0.12), 980)]
    elif variant == 'scribe':
        an['leaf'] = L_ = set_desk_leaf(sk, X(0.4), 560, s=1.05, written=18, rows=24)
        an['codex'] = set_desk_codex(sk, X(0.12), 820, s=0.7)
        an['volume'] = set_desk_volume(sk, X(0.8), 520, s=0.75, cross=True)
        R.L(4)
        an['quill'] = set_desk_quill(sk, L_['pen'][0], L_['pen'][1], s=1.0, ang=-0.85)
    else:
        raise ValueError('set_desk variant: ' + variant)
    an.update(night=0.0, bounds=(x0, x0 + width, 0, 1080))
    return R.finish(an)


# =================================================================== sets that open partly drawn (fix round 1)
def partly_drawn(sk, an, k=0.6, t0=None):
    """make a set that was inked from t0 open PARTLY DRAWN: the share k of its inking (its main lines and the
    washes under them: a set inks big forms first) is already down at the shot's first frame, and only the rest
    inks in, starting at t0 (default: the set's own first stroke time) at its own pace. an: the set's anchors (its
    'items' slice and 't_end' are updated in place). Returns an. Use it (or pass ink_from=k to any set_xxx) so a
    shot never opens on blank paper while the voice runs."""
    i0, i1 = an['items']
    its = sk.items[i0:i1]
    if not its or k <= 0:
        return an
    t_s = min(it[-2] for it in its)
    t_e = max(it[-2] + it[-1] for it in its)
    if t_s <= PRE_T + 1:
        return an                                  # already pre-drawn
    T = max(1e-6, t_e - t_s)
    cut = t_s + min(1.0, k) * T
    start = t_s if t0 is None else t0
    out = []
    for it in its:
        if it[-2] < cut:
            out.append(it[:-2] + (PRE_T, min(it[-1], 0.5)))
        else:
            out.append(it[:-2] + (start + (it[-2] - cut), it[-1]))
    sk.items[i0:i1] = out
    an['t_end'] = max([start] + [it[-2] + it[-1] for it in out if it[-2] > PRE_T + 1])
    an['ink_from'] = k
    return an


def _with_ink_from(fn):
    import functools

    @functools.wraps(fn)
    def wrapped(sk, *a, ink_from=None, **kw):
        an = fn(sk, *a, **kw)
        if ink_from and not kw.get('pre', False) and isinstance(an, dict) and 'items' in an:
            partly_drawn(sk, an, ink_from, kw.get('t0', None))
        return an
    wrapped.__doc__ = (fn.__doc__ or '') + '\n    ink_from=k (0..1): open with the share k of the set already drawn ' \
                                           '(see partly_drawn).'
    return wrapped


for _nm in [n for n in list(globals()) if n.startswith('set_') and callable(globals()[n])
            and not n.startswith('set_desk_')]:
    globals()[_nm] = _with_ink_from(globals()[_nm])
del _nm

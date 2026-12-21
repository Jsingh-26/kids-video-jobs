"""Lost Worlds film 2 (The Bronze Age Collapse): THE CASE BOARD and the film's CARDS.

The board is the film's running device: a cork board filling the frame, a paper map of the eastern Mediterranean
pinned to it (inking itself), brass pins with label slips for the six scenes (each leaves a small burn mark), a lapis
survivor pin for Egypt, four SUSPECT CARDS (objects drawn in ink, never faces), coloured thread run from cards to pins
(solid, dotted, cut and falling slack, re-strung between cards), EXHIBIT TAGS A-L and the red AUDITED stamp.

HOW IT RENDERS (read this first)
  The ink engine has one ink and one accent, so the board adds two things of its own, both kept on the Sketch:
    sk.papers  paper patches (map sheet, cards, label slips): inside them the ground is the cream paper, outside it is
               CORK (a fine granular texture, world-anchored so it moves with the camera).
    sk.colour  COLOUR entries drawn crisp over the inked frame: thread (four suspect colours), pin heads, tags, the
               stamp, card colour bands, verdigris lines. Each entry is drawn by a function of the shot time u.
    sk.dyns    extra dynamic ink items (u -> items), e.g. the rainfall wash changing colour.
    sk.outs    removals: (i0, i1, t, d) ink items i0..i1 fade out from t over d (the board emptying).
  So shots that show board pieces must render through this module:
    BoardShot(start, draw, name, seed)          a myth.Shot whose frame() does all of the above (use it like Shot)
    frame(sk, u, cam=(1, 960, 540), night=0.0, dyn=None, cork=None) -> float RGB array (H, W, 3)
    enable_colour_in_myth()                     optional: patch myth.Shot so EVERY shot renders sk.colour/papers
  The cards (chapter, title, quote, name, end) use cards.accent_rule (sk.red, ink2.RED): this film's accent must be
  VERDIGRIS (ink2.RED = (62, 138, 120)); demo_board.py sets it for the sheets. (ink2.py is not this kit's file.)

LAYOUT (world px = frame px at cam (1, 960, 540))
  SHEET = the map sheet (470, 112, 1450, 968); the map panel inside it; the projection PROJ (lon, lat) -> (x, y)
  CARD_POS {1..4: card rect}: 1 upper left (ships), 2 lower left (earth), 3 upper right (sky), 4 lower right (system)
  PINS {key: (lon, lat, label, label place)}: pylos, mycenae, tiryns, troy, hattusa, ugarit (scenes), egypt (survivor)
  SUSPECT colours THREAD[1..4]: madder #B0413E, umber #7A5230, ochre-straw #C9A23A, verdigris #3E8A78
  Layers used: 0 cork shadows, 1 sheet + ground, 2 map ink, 3 map overlays, 4 burn marks, 5 label slips,
  6-7 cards, 9 tags' ink; colour entries sit above all ink (pin heads above thread).

PUBLIC API (t0 = shot-local start; pre=True draws the piece already there at the first frame; every piece returns a
handle dict usable with remove())
  Board
    board(sk, t0=0, dur=4.0, pre=False, ground=None, pins=(), cards=(), regions=True) -> an
        everything at once: the sheet and map (map_sheet), the given pins (keys), the given cards (1..4).
        an = {'m': map anchors, 'pins': {key: (x, y)}, 'cards': {n: card anchors}, 'parts': [handles]}
    map_sheet(sk, t0=0, dur=3.0, pre=False, ground=None, regions=True, coast=True) -> m
        the paper sheet pinned at its corners and the map inking itself (coast from the north, sea lines, land wash).
        ground: None (cream) | 'stone' | 'earth' | 'straw' | 'clay' | 'cork' (no sheet: the bare board).
        m = {'P': proj, 'panel', 'sheet', 'pts': {pin key: (x, y)}, 'land': [rings in px]}
    ground_wash(sk, ground, t0=0, dur=1.2, pre=False)  tint the sheet later (a chapter changing ground in shot)
    pin(sk, key, t0=0, pre=False, burn=None, label=True) -> handle  a pin pushed in (drops, presses), its burn mark
        spreading (scenes; burn=False for egypt, which is the lapis survivor pin) and its label slip
    card(sk, n, t0=0, dur=1.6, pre=False) -> anchors {'rect', 'anchor': (x, y) thread pin, 'corners', 'centre'}
        a suspect card pinned at both top corners: coloured top band, the ink object, 'SUSPECT ONE' / its name
    thread(sk, a, b, t0=0, dur=1.2, suspect=1, style='solid'|'dotted', pre=False, sag=None) -> th
        thread run from a to b along a gentle sag, drawn over dur. a, b: a pin key ('pylos'), a card ('c1', or a
        corner 'c1.tl' / 'c1.tr' / 'c1.bl' / 'c1.br'), or a point (x, y). th = {'P': path, 'a', 'b', ...}
    cut(sk, th, t, at=0.5, fall=1.3)        the thread is cut at fraction `at` at time t: both halves fall slack
    verdict_loop(sk, t0=0, dur=4.0, order=(3, 1, 2, 4), pre=False) -> [th]   cards re-strung into a closed chain
    tag(sk, letter, x, y, t0=0, pre=False, tie=None, s=1.0, ang=0.0, dur=0.9) -> handle   EXHIBIT TAG (A..L):
        tie=None: pinned to the board at (x, y) (the pin goes through its hole); tie=(ox, oy): tied by its string
        to an object point, tag hanging at (x, y) and swinging in to rest.
    stamp(sk, x, y, t0=0, pre=False, ang=-0.12, s=1.0, word='AUDITED') -> handle   the rubber stamp thumping down
    thump_cam(cam, t_hit, amp=3.0) -> cam(u)  a camera that jolts a few px when the stamp lands
    remove(sk, handle, t, d=0.5)            fade a piece off the board from t
    empty_to(sk, an, keep=('troy',), t0=0, dur=3.0)  the board empties piece by piece to the kept pins
  Cameras (return (zoom, cx, cy); push(c0, c1, t0, d) -> cam(u) eased; all kept inside the cork)
    cam_full() ; cam_pin(key, z=2.6) ; cam_card(n, z=2.3) ; cam_thread(th, z=None) ; cam_point(x, y, z)
    push(c0, c1, t0=0.0, d=3.0, hold=None)
  Map overlays (m = map_sheet's or paper_map's anchors; work on the board or on a clean paper map)
    paper_map(sk, t0=0, dur=3.0, pre=False) -> m      a clean full-frame paper map (same projection style, larger)
    trade_routes(sk, m, t0=0, dur=4.0, pre=False, labels=True, colour=False) -> handle   seven sources -> Uluburun
    fault_lines(sk, m, t0=0, dur=4.0, pre=False, keys=FAULT_ORDER) -> handle   faults inking and lighting in turn
    rain_wash(sk, m, t0=0, dur=3.0, k0=0.0, k1=1.0, pre=False) -> handle     land wash paling green -> straw
    grain_routes(sk, m, t0=0, dur=3.0, pre=False) -> handle   grain ships' route from the Nile to Ura
  Cards (plain cream paper unless said; the accent rule is sk.red = verdigris)
    file_card(sk, n, t0=0, dur=3.5) ; file_shot(start, n, end=None)   'FILE 1  The Victim' ... on a manila folder
        on the cork; the tab letters on, then the title. FILES = {1: (None, 'The Victim'), 3: ('Suspect One',
        'The Strangers in Ships'), ...}. Use BoardShot / file_shot (the folder sits on cork).
    title_card(sk, t0=0, dur=3.6)     THE BRONZE AGE COLLAPSE / Who Were the Sea Peoples? / Lost Worlds, with the four
                                      suspect objects in a row
    quote_card(sk, lines, ref, t0=0, dur=4.0, note=None)    short PD lines (Breasted 1906), source line lower right
    name_card(sk, rows, t0=0, dur=3.0, rect=None, title=None)  rows [(NAME, gloss)] names in capitals, italic gloss
    end_card(sk, t0=0, dur=3.0, rect=END_RECT)   'Next in Lost Worlds: Troy: was there a real Trojan War?' /
                                                 'Subscribe for more' panel; lower right left clear for YouTube
  Suspect objects (ink, usable anywhere): prow(sk, x, y, s), lintel(sk, x, y, s), grain_ear(sk, x, y, s),
    cargo_knot(sk, x, y, s); SUSPECTS {n: (numeral word, name, drawer)}
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import ink2
from ink2 import W, H, Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, at_time, render_items, plen
import cards as K
from cards import _text, label, fit_size, tw, accent_rule, _rect, _close, _fit, _t, LEAD
import geo_emed as GEO

# ===================================================================== colours
MADDER = (176, 65, 62)
UMBERT = (122, 82, 48)
STRAW = (201, 162, 58)
VERDIGRIS = (62, 138, 120)
THREAD = {1: MADDER, 2: UMBERT, 3: STRAW, 4: VERDIGRIS}
STAMP_RED = (184, 48, 42)
BRASS = ((190, 146, 66), (248, 226, 158), (96, 66, 30))      # base, highlight, rim
LAPIS = ((50, 80, 146), (156, 182, 228), (24, 34, 74))
CORK = (166, 128, 90)
MANILA = (226, 200, 146)
MANILA_W = (214, 182, 120)       # manila as a wash colour
SHADOW_W = (70, 52, 40)
BURN_OUT = (150, 96, 56)
BURN_IN = (74, 50, 36)
GROUNDS = {'stone': (180, 172, 156), 'earth': (176, 132, 92), 'straw': (222, 200, 140), 'clay': (190, 128, 92)}
GROUND_A = {'stone': 0.42, 'earth': 0.38, 'straw': 0.42, 'clay': 0.36}
GREEN_W = (128, 150, 96)
STRAW_W = (218, 192, 120)
INK_RGB = (43, 29, 20)
TWINE = (112, 84, 52)

# ===================================================================== layout
SHEET = (470, 112, 1450, 968)
MAP_LON = (19.4, 38.0)
MAP_LAT = (29.2, 42.2)
PAPER_LON = (18.0, 42.0)      # paper_map: the wider view that fills a full card
PAPER_LAT = (29.4, 41.6)
CARD_W, CARD_H = 300, 380
CARD_POS = {1: (105, 110), 2: (105, 590), 3: (1515, 110), 4: (1515, 590)}     # top-left corners
SUSPECT_WORD = {1: 'ONE', 2: 'TWO', 3: 'THREE', 4: 'FOUR'}
SUSPECT_NAME = {1: 'Strangers in Ships', 2: 'The Earth', 3: 'The Sky', 4: 'The Inside Job'}
# label place: (dx, dy, anchor) from the pin in px; nudge: (dx, dy) applied to the pin itself (Mycenae and Tiryns are
# 15 km apart: drawn a little apart so both pins read)
PINS = {
    'pylos':   (21.69, 37.03, 'PYLOS', (-26, 22, 'rm'), (0, 0)),
    'mycenae': (22.756, 37.731, 'MYCENAE', (24, -32, 'lm'), (-4, -9)),
    'tiryns':  (22.80, 37.60, 'TIRYNS', (24, 22, 'lm'), (6, 9)),
    'troy':    (26.24, 39.96, 'TROY', (-26, 0, 'rm'), (0, 0)),
    'hattusa': (34.62, 40.02, 'HATTUSA', (0, -44, 'mm'), (0, 0)),
    'ugarit':  (35.78, 35.60, 'UGARIT', (22, -42, 'lm'), (0, 0)),
    'egypt':   (31.25, 30.10, 'EGYPT', (26, 0, 'lm'), (0, 0)),
}
SCENES = ('pylos', 'mycenae', 'tiryns', 'hattusa', 'ugarit', 'troy')
REGIONS = [('Crete', 24.9, 35.05, 'serif_i'), ('Cyprus', 33.1, 34.95, 'serif_i'), ('Anatolia', 31.6, 38.9, 'serif_i')]
PLACES = {'uluburun': (29.68, 36.13), 'ura': (33.93, 36.34), 'nile_mouth': (31.85, 31.55)}


class Proj:
    """equirectangular (cos of the mid latitude) fitted, centred, inside a box"""

    def __init__(self, lon, lat, box):
        self.lon0, self.lat1 = lon[0], lat[1]
        self.cl = math.cos(math.radians((lat[0] + lat[1]) / 2))
        wd, hd = (lon[1] - lon[0]) * self.cl, lat[1] - lat[0]
        bx0, by0, bx1, by1 = box
        self.k = min((bx1 - bx0) / wd, (by1 - by0) / hd)
        pw, ph = wd * self.k, hd * self.k
        self.x0 = (bx0 + bx1) / 2 - pw / 2
        self.y0 = (by0 + by1) / 2 - ph / 2
        self.panel = (self.x0, self.y0, self.x0 + pw, self.y0 + ph)

    def __call__(self, lon, lat):
        return (self.x0 + (lon - self.lon0) * self.cl * self.k, self.y0 + (self.lat1 - lat) * self.k)

    def P(self, pts):
        return np.array([self(a, b) for a, b in pts], float)


PROJ = Proj(MAP_LON, MAP_LAT, (SHEET[0] + 40, SHEET[1] + 40, SHEET[2] - 40, SHEET[3] - 40))


def pin_xy(key, proj=None):
    lon, lat, _, _, nud = PINS[key]
    x, y = (proj or PROJ)(lon, lat)
    return (x + nud[0], y + nud[1])


def card_rect(n):
    x, y = CARD_POS[n]
    return (x, y, x + CARD_W, y + CARD_H)


def card_anchor(n, corner=None):
    """the thread pin of card n: the top corner nearest the map (or a named corner tl/tr/bl/br)"""
    x0, y0, x1, y1 = card_rect(n)
    if corner is None:
        corner = 'tr' if n in (1, 2) else 'tl'
    xs = x0 + 24 if corner[1] == 'l' else x1 - 24
    ys = y0 + 26 if corner[0] == 't' else y1 - 26
    return (xs, ys)


# ===================================================================== sketch side tables
def _side(sk):
    for k in ('papers', 'colour', 'dyns', 'outs'):
        if not hasattr(sk, k):
            setattr(sk, k, [])
    return sk


def _mark(sk):
    _side(sk)
    return (len(sk.items), len(sk.colour), len(sk.papers))


def _handle(sk, m0, **kw):
    h = dict(rng=(m0[0], len(sk.items), m0[1], len(sk.colour), m0[2], len(sk.papers)))
    h.update(kw)
    return h


def _make_pre(sk, m0):
    """everything added since mark m0 is already there at the first frame"""
    for k in range(m0[0], len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    for k in range(m0[1], len(sk.colour)):
        sk.colour[k]['t0'] -= 1000.0
    for k in range(m0[2], len(sk.papers)):
        sk.papers[k]['t0'] = -1000.0
        sk.papers[k]['d'] = 0.0


def add_colour(sk, fn, t0, L=50.0, out=None):
    """a colour entry: fn(v) -> prims, v = u - t0 (seconds since the entry began; < 0 means not yet). prims:
       ('line', P, w, rgb, a, style, shadow)  style 'thread' | 'dotted' | 'plain' | 'glow'
       ('poly', P, rgb, a, shadow)
       ('sprite', key, x, y, scale, ang, a, shadow)  (sprite drawn with its anchor at x, y)"""
    _side(sk)
    sk.colour.append(dict(fn=fn, t0=t0, L=L, out=out))


def add_paper(sk, P, t0, d=0.3, shadow=True, L=None, off=(5, 8)):
    """a paper patch: ground is paper inside P from t0 (fading in over d), with an occluder and a soft cork shadow"""
    _side(sk)
    P = np.asarray(P, float)
    L0 = sk.layer
    if shadow:
        sk.on(math.floor(L0) - 0.2 if L is None else L - 0.2)
        sk.items.append(('w', P + off, SHADOW_W, 0.42, sk.layer, t0, d))
    sk.on(math.floor(L0) + 0.05 if L is None else L)
    sk.items.append(('f', P, 1.0, sk.layer, t0, d))
    sk.on(L0)
    sk.papers.append(dict(P=P, t0=t0, d=d, out=None))


def remove(sk, handle, t, d=0.5):
    """fade a piece (a handle from any board function) off the board from time t over d seconds"""
    _side(sk)
    i0, i1, c0, c1, p0, p1 = handle['rng']
    sk.outs.append((i0, i1, t, d))
    for k in range(c0, c1):
        sk.colour[k]['out'] = (t, d)
    for k in range(p0, p1):
        sk.papers[k]['out'] = (t, d)


def _fade(out, u):
    if out is None:
        return 1.0
    t, d = out
    if u <= t:
        return 1.0
    return max(0.0, 1.0 - (u - t) / max(1e-6, d))


# ===================================================================== rendering
_C = {}


def _cork_tile():
    if 'cork' not in _C:
        from scipy.ndimage import gaussian_filter
        rng = np.random.default_rng(21)
        N = 1024
        a = rng.standard_normal((N, N)).astype(np.float32)
        fine = gaussian_filter(a, 1.1, mode='wrap')
        mid = gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 4.0, mode='wrap')
        big = gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 40.0, mode='wrap')
        fine /= fine.std(); mid /= mid.std(); big /= big.std()
        specks = (rng.random((N, N)) < 0.004).astype(np.float32)
        specks = gaussian_filter(specks, 1.2, mode='wrap')
        specks /= specks.max()
        tone = 1 + 0.055 * fine + 0.05 * mid + 0.035 * big - 0.35 * specks
        light = np.clip(gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 1.6, mode='wrap'), 0, None)
        tone += 0.06 * light / light.max()
        col = np.array(CORK, np.float32)
        _C['cork'] = (col[None, None, :] * tone[..., None]).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _C['vig'] = (1 - 0.16 * np.clip(r - 0.35, 0, None) ** 1.6).astype(np.float32)
    return _C['cork']


def cork_view(cam):
    """the cork texture seen through camera cam (world-anchored, 2 texels per world px)"""
    T = _cork_tile()
    z, cx, cy = cam
    xs = ((np.arange(W) - W / 2) / z + cx) * 2.0
    ys = ((np.arange(H) - H / 2) / z + cy) * 2.0
    ix = np.floor(xs).astype(np.int64) % T.shape[1]
    iy = np.floor(ys).astype(np.int64) % T.shape[0]
    return T[iy[:, None], ix[None, :]] * _C['vig'][..., None]


def _tf(P, cam, s=1.0):
    z, cx, cy = cam
    return ((np.asarray(P, float) - (cx, cy)) * z + (W / 2, H / 2)) * s


def paper_mask(sk, u, cam):
    pp = getattr(sk, 'papers', [])
    if not pp:
        return None
    im = Image.new('L', (W * 2, H * 2), 0)
    d = ImageDraw.Draw(im)
    for p in pp:
        if u < p['t0']:
            continue
        f = 1.0 if p['d'] <= 0 else min(1.0, (u - p['t0']) / p['d'])
        f *= _fade(p['out'], u)
        if f <= 0.01:
            continue
        Q = _tf(p['P'], cam, 2.0)
        if f >= 0.99:
            d.polygon([tuple(q) for q in Q], fill=255)
        else:                                   # a patch fading in or out over paper already there keeps the paper:
            one = Image.new('L', im.size, 0)    # take the max, never overwrite (overwriting showed cork through)
            ImageDraw.Draw(one).polygon([tuple(q) for q in Q], fill=int(255 * f))
            im = ImageChops.lighter(im, one)
            d = ImageDraw.Draw(im)
    return np.asarray(im.reduce(2), np.float32) / 255.0


def board_items(sk, u, dyn=None):
    """visible ink items at u: at_time + sk.dyns + dyn, with sk.outs fades applied"""
    _side(sk)
    items = sk.items
    if sk.outs:
        fac = np.ones(len(items), np.float32)
        for i0, i1, t, d in sk.outs:
            if u > t:
                fac[i0:i1] = np.minimum(fac[i0:i1], max(0.0, 1 - (u - t) / max(1e-6, d)))
        sel = []
        for k, it in enumerate(items):
            f = fac[k]
            if f <= 0.0:
                continue
            if f < 1.0:
                if it[0] in ('s', 'r', 'p'):
                    it = it[:3] + (it[3] * f,) + it[4:]
                elif it[0] == 'w':
                    it = it[:3] + (it[3] * f,) + it[4:]
                else:
                    it = it[:2] + (it[2] * f,) + it[3:]
            sel.append(it)
        items = sel
    its = at_time(items, u)
    for f in sk.dyns:
        its += list(f(u))
    if dyn is not None:
        its += list(dyn(u))
    return its


def compose_board(D, WF, R, LT, night, M, cam, cork=True):
    """ink2.compose with CORK as the ground outside the paper mask M"""
    P, G = ink2.paper()
    if cork:
        C = cork_view(cam)
        if M is None:
            src = C
        else:
            m = M[..., None]
            src = P * m + C * (1 - m)
    else:
        src = P
    base = src * WF
    n = night or 0.0
    if n > 0.001:
        nf = n * (1 - 0.92 * LT) if LT is not None else n + np.zeros(D.shape, np.float32)
        tint = (ink2.UMBER / ink2.PAPER)[None, None, :]
        base = base * (1 - nf[..., None]) + base * tint * nf[..., None]
    d = np.clip(D * G, 0, 1)[..., None]
    out = base * (1 - d) + ink2.INK[None, None, :] * d
    if R is not None:
        r = np.clip(R * (0.75 + 0.25 * G), 0, 1)[..., None]
        out = out * (1 - r) + np.asarray(ink2.RED, np.float32)[None, None, :] * r
    PLA = ink2._LAST.get('pale')
    ink2._LAST['pale'] = None
    if PLA is not None and PLA.shape == D.shape:
        p = np.clip(PLA * (0.8 + 0.2 * G), 0, 1)[..., None]
        out = out * (1 - p) + ink2.PALE[None, None, :] * p
    return out


def colour_prims(sk, u):
    out = []
    for e in sorted(getattr(sk, 'colour', []), key=lambda e: e['L']):
        v = u - e['t0']
        if v < 0:
            continue
        f = _fade(e['out'], u)
        if f <= 0:
            continue
        for p in e['fn'](v):
            if f < 1:
                p = _alpha(p, f)
            out.append(p)
    return out


def _alpha(p, f):
    if p[0] == 'line':
        return p[:4] + (p[4] * f,) + p[5:]
    if p[0] == 'poly':
        return p[:3] + (p[3] * f,) + p[4:]
    return p[:6] + (p[6] * f,) + p[7:]


def _dashes(Q, dash, gap):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
    out, s = [], 0.0
    while s < d[-1]:
        e = min(d[-1], s + dash)
        k0, k1 = np.searchsorted(d, s), np.searchsorted(d, e)
        pa = np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])
        pb = np.interp(e, d, Q[:, 0]), np.interp(e, d, Q[:, 1])
        out.append(np.vstack([[pa], Q[k0:k1], [pb]]))
        s = e + gap
    return out


def _seg_draw(dr, Q, w, fill):
    xy = [tuple(p) for p in Q]
    if len(xy) < 2:
        return
    wi = max(1, int(round(w)))
    dr.line(xy, fill=fill, width=wi, joint='curve')
    r = w / 2
    for p in (xy[0], xy[-1]):
        dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def _twist(dr, Q, w, rgb, a):
    """the thread's twist: short slanted strokes along it, a shade darker"""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
    if d[-1] < 4:
        return
    step = max(5.0, w * 0.75)
    col = tuple(int(c * 0.72) for c in rgb) + (int(150 * a),)
    hi = tuple(min(255, int(c * 1.25 + 30)) for c in rgb) + (int(110 * a),)
    for s in np.arange(step * 0.5, d[-1] - 1, step):
        k = min(len(Q) - 2, int(np.searchsorted(d, s)) - 1)
        k = max(0, k)
        t = Q[k + 1] - Q[k]
        n = np.hypot(*t)
        if n < 1e-6:
            continue
        t = t / n
        nrm = np.array([-t[1], t[0]])
        p = np.array([np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])])
        h = w * 0.42
        a0 = p - nrm * h - t * h * 0.7
        a1 = p + nrm * h + t * h * 0.7
        dr.line([tuple(a0), tuple(a1)], fill=col, width=max(1, int(w * 0.16)))
        dr.line([tuple(a0 + t * w * 0.25), tuple(a1 + t * w * 0.25)], fill=hi, width=max(1, int(w * 0.1)))


def render_colour(out, prims, cam):
    """draw colour prims over the frame `out` (float RGB, modified and returned)"""
    if not prims:
        return out
    z = cam[0]
    SSC = 2
    # soft shadows first
    sh = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sh)
    any_sh = False
    for p in prims:
        if p[0] == 'line' and p[6] > 0:
            Q = _tf(p[1], cam) + np.array([3.0, 5.0]) * z
            wv = p[2] * z
            parts = _dashes(Q, 22 * z, 14 * z) if p[5] == 'dotted' else [Q]
            for q in parts:
                _seg_draw(ds, q, wv, int(255 * p[6] * p[4]))
            any_sh = True
        elif p[0] == 'poly' and p[4] > 0:
            Q = _tf(p[1], cam) + np.array([3.0, 5.0]) * z
            ds.polygon([tuple(q) for q in Q], fill=int(255 * p[4] * p[3]))
            any_sh = True
        elif p[0] == 'sprite' and p[7] > 0:
            im, ox, oy = _sprite_xf(p, cam, 1)
            if im is not None:
                a = im.getchannel('A').point(lambda v, k=p[7] * (p[6] if p[6] > 0 else 1.0): int(v * k))
                sh.paste(255, (int(ox + 3 * z * p[4] * 1.2), int(oy + 6 * z * p[4] * 1.2)), a)
                any_sh = True
    if any_sh:
        S = np.asarray(sh.filter(ImageFilter.GaussianBlur(max(1.5, 2.6 * z))), np.float32) / 255.0
        out = out * (1 - 0.5 * S[..., None])
    lay = Image.new('RGBA', (W * SSC, H * SSC), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay, 'RGBA')
    for p in prims:
        if p[0] == 'line':
            _, P, w, rgb, a, style, _s = p
            Q = _tf(P, cam, SSC)
            wv = w * z * SSC
            A = int(255 * max(0, min(1, a)))
            if A <= 2 or len(Q) < 2:
                continue
            if style == 'glow':
                _seg_draw(dr, Q, wv, tuple(rgb) + (A,))
                continue
            dark = tuple(int(c * 0.55) for c in rgb) + (A,)
            parts = _dashes(Q, 22 * z * SSC, 14 * z * SSC) if style == 'dotted' else [Q]
            for q in parts:
                if style in ('thread', 'dotted'):
                    _seg_draw(dr, q, wv + 2.2 * z * SSC, dark)
                _seg_draw(dr, q, wv, tuple(rgb) + (A,))
                if style in ('thread', 'dotted') and wv > 5:
                    _twist(dr, q, wv, rgb, a)
        elif p[0] == 'poly':
            Q = _tf(p[1], cam, SSC)
            dr.polygon([tuple(q) for q in Q], fill=tuple(p[2]) + (int(255 * max(0, min(1, p[3]))),))
        elif p[0] == 'sprite':
            im, ox, oy = _sprite_xf(p, cam, SSC)
            if im is not None:
                if p[6] < 0.999:
                    al = im.getchannel('A').point(lambda v, k=p[6]: int(v * k))
                    im = im.copy()
                    im.putalpha(al)
                lay.alpha_composite(im, (int(ox), int(oy))) if ox >= 0 and oy >= 0 else _paste_clip(lay, im, int(ox), int(oy))
    L = lay.reduce(SSC)
    A = np.asarray(L, np.float32)
    a = A[..., 3:4] / 255.0
    return out * (1 - a) + A[..., :3] * a


def _paste_clip(dst, im, ox, oy):
    x0, y0 = max(0, -ox), max(0, -oy)
    if x0 >= im.size[0] or y0 >= im.size[1]:
        return
    im = im.crop((x0, y0, im.size[0], im.size[1]))
    dst.alpha_composite(im, (ox + x0, oy + y0))


# ----------------------------------------------------------------- sprites
RES = 4.0          # sprite pixels per world px
STAMP_RES = 2.0    # the stamp is big: fewer pixels per world px


def _sprite(key):
    if key not in _C:
        kind = key[0]
        _C[key] = {'pin': _sp_pin, 'tag': _sp_tag, 'stamp': _sp_stamp}[kind](*key[1:])
    return _C[key]


def _sprite_xf(p, cam, ssc):
    """sprite prim -> (transformed RGBA image, left, top) in the ssc-scaled screen"""
    _, key, x, y, s, ang, a, _sh = p
    im = _sprite(key)            # square canvas, anchor at its centre
    z = cam[0]
    k = s * z * ssc / (STAMP_RES if key[0] == 'stamp' else RES)
    n = max(2, int(round(im.size[0] * k)))
    if n > 4000:
        return None, 0, 0
    sx, sy = _tf([(x, y)], cam, ssc)[0]
    if sx + n < 0 or sy + n < 0 or sx - n > W * ssc or sy - n > H * ssc:
        return None, 0, 0
    ck = (key, n, round(ang, 3))
    r = _XF.get(ck)
    if r is None:
        r = im.resize((n, n), Image.BICUBIC if k > 0.5 else Image.LANCZOS)
        if abs(ang) > 1e-4:
            r = r.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=False)
        if len(_XF) > 400:
            _XF.clear()
        _XF[ck] = r
    return r, sx - n / 2, sy - n / 2


_XF = {}


def _sp_pin(kind):
    base, hi, rim = BRASS if kind == 'brass' else LAPIS
    R = 12.0 * RES
    N = int(R * 2 + 8)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) - N / 2 + 0.5
    r = np.hypot(xx, yy) / R
    # domed head lit from the upper left
    lx, ly = xx / R + 0.38, yy / R + 0.42
    hl = np.clip(1 - np.hypot(lx, ly) / 0.75, 0, 1) ** 1.6
    edge = np.clip((r - 0.62) / 0.38, 0, 1) ** 1.5
    c = np.array(base, np.float32)[None, None, :] * (1 - 0.55 * edge[..., None]) \
        + (np.array(hi, np.float32) - np.array(base, np.float32))[None, None, :] * hl[..., None]
    rimc = np.array(rim, np.float32)
    ring = np.clip(1 - np.abs(r - 0.96) / 0.06, 0, 1)
    c = c * (1 - ring[..., None]) + rimc[None, None, :] * ring[..., None]
    spec = np.clip(1 - np.hypot(xx / R + 0.36, yy / R + 0.40) / 0.16, 0, 1)
    c = c + (255 - c) * spec[..., None] * 0.85
    al = np.clip((1.0 - r) * R / 1.5, 0, 1)
    A = np.dstack([np.clip(c, 0, 255), al * 255]).astype(np.uint8)
    return Image.fromarray(A, 'RGBA')


TAG_W, TAG_H = 92, 140


def _sp_tag(letter, ink_only=False):
    """a manila tag, portrait, hole at the top; anchor (canvas centre) = the hole"""
    s = RES
    w, h = TAG_W * s, TAG_H * s
    hole_y = 20 * s
    N = int(2 * (h - hole_y) + 20 * s)
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    ox, oy = N / 2 - w / 2, N / 2 - hole_y
    c = 16 * s
    shape = [(ox + c, oy), (ox + w - c, oy), (ox + w, oy + c), (ox + w, oy + h), (ox, oy + h), (ox, oy + c)]
    m = Image.new('L', (N, N), 0)
    ImageDraw.Draw(m).polygon(shape, fill=255)
    rng = np.random.default_rng(ord(letter[0]))
    tex = 1 + 0.035 * np.asarray(Image.fromarray((rng.standard_normal((N // 8, N // 8)) * 40 + 128).clip(0, 255)
                                                 .astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32) / 128 - 0.035
    col = np.array(MANILA, np.float32)[None, None, :] * tex[..., None]
    base = Image.fromarray(np.dstack([col.clip(0, 255), np.asarray(m)]).astype(np.uint8), 'RGBA')
    im.alpha_composite(base)
    d = ImageDraw.Draw(im, 'RGBA')
    inkc = INK_RGB + (235,)
    d.line(shape + [shape[0]], fill=inkc, width=int(2.0 * s), joint='curve')
    hx, hy = N / 2, N / 2
    d.ellipse([hx - 11 * s, hy - 11 * s, hx + 11 * s, hy + 11 * s], fill=(196, 160, 98, 255), outline=INK_RGB + (200,),
              width=int(1.2 * s))
    d.ellipse([hx - 5 * s, hy - 5 * s, hx + 5 * s, hy + 5 * s], fill=(0, 0, 0, 0))
    # punch the hole through
    A = np.array(im)
    yy, xx = np.mgrid[0:N, 0:N]
    A[((xx - hx) ** 2 + (yy - hy) ** 2) < (5 * s) ** 2, 3] = 0
    im = Image.fromarray(A, 'RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    f = ink2.font('serif_b', int(74 * s))
    d.text((N / 2, oy + h * 0.6), letter, font=f, fill=INK_RGB + (245,), anchor='mm')
    d.line([(ox + 22 * s, oy + h - 24 * s), (ox + w - 22 * s, oy + h - 24 * s)], fill=INK_RGB + (160,), width=int(1.4 * s))
    return im


def _sp_stamp(word):
    s = STAMP_RES * 0.75      # drawn at STAMP_RES px per world px; lettering 69 world px
    f = ink2.font('serif_b', int(92 * s))
    tw_ = f.getbbox(word)[2] + int(0.14 * 92 * s) * (len(word) - 1)
    bw, bh = tw_ + 70 * s, 150 * s
    N = int(bw + 40 * s)
    im = Image.new('L', (N, N), 0)
    d = ImageDraw.Draw(im)
    x0, y0 = (N - bw) / 2, (N - bh) / 2
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=14 * s, outline=255, width=int(8 * s))
    d.rounded_rectangle([x0 + 16 * s, y0 + 16 * s, x0 + bw - 16 * s, y0 + bh - 16 * s], radius=8 * s, outline=255,
                        width=int(3 * s))
    x = N / 2 - tw_ / 2
    for ch in word:
        d.text((x, N / 2 + 4 * s), ch, font=f, fill=255, anchor='lm')
        x += f.getlength(ch) + 0.14 * 92 * s
    rng = np.random.default_rng(5)
    A = np.asarray(im, np.float32) / 255.0
    from scipy.ndimage import gaussian_filter
    n1 = gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 2.0)
    n2 = gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), 18.0)
    n1 /= n1.std(); n2 /= n2.std()
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    lean = 0.12 * (xx / N - 0.5)              # pressed a little harder on one side
    k = np.clip(0.86 + 0.12 * n1 + 0.10 * n2 + lean, 0, 1)
    k[(n1 > 1.9)] *= 0.25                     # tiny pinholes where the rubber missed
    A = A * k
    rgb = np.zeros((N, N, 3), np.float32) + np.array(STAMP_RED, np.float32)
    return Image.fromarray(np.dstack([rgb, A * 235]).astype(np.uint8), 'RGBA')


def frame(sk, u, cam=(1.0, W / 2, H / 2), night=0.0, dyn=None, cork=None):
    """the full board frame at shot time u: ink (with fades), cork/paper ground, colour on top"""
    cam = tuple(float(c) for c in cam)          # numpy floats break the PIL colour pass
    its = board_items(sk, u, dyn)
    D, WF, R, LT = render_items(its, cam)
    if cork is None:
        cork = getattr(sk, 'cork', bool(getattr(sk, 'papers', [])))
    M = paper_mask(sk, u, cam) if cork else None
    out = compose_board(D, WF, R, LT, night, M, cam, cork=cork)
    return render_colour(out, colour_prims(sk, u), cam)


def _myth():
    import myth
    return myth


class _BoardShotMixin:
    def frame(self, u):
        S = self.build()
        cam = S.cam(u) if callable(S.cam) else S.cam
        night = S.night(u) if callable(S.night) else S.night
        return frame(S.sk, u, cam, night, S.dyn)


def BoardShot(start, draw, name='', seed=7, speed=1500.0):
    """a myth.Shot that renders the board (cork, paper patches, colour thread/pins/tags/stamp, fades)"""
    myth = _myth()
    cls = type('BoardShot', (_BoardShotMixin, myth.Shot), {})
    return cls(start, draw, name=name, seed=seed, speed=speed)


def enable_colour_in_myth():
    """patch myth.Shot.frame so any shot whose sketch carries board parts renders them (cork only when it has
    paper patches)"""
    myth = _myth()
    myth.Shot.frame = _BoardShotMixin.frame


# ===================================================================== map
def _land_pieces(proj, panel):
    LAND, BOX = GEO.EMED, GEO.EMED_BOX
    rings = [proj.P(R) for R in LAND]
    pieces = []
    for R, Q in zip(LAND, rings):
        Rr = np.vstack([np.asarray(R), np.asarray(R)[:1]])
        C = np.vstack([Q, Q[:1]])
        art = np.zeros(len(C) - 1, bool)
        for ax, v in ((0, BOX[0]), (0, BOX[2]), (1, BOX[1]), (1, BOX[3])):
            on = np.abs(Rr[:, ax] - v) < 1e-6
            art |= on[:-1] & on[1:]
        runs, a_ = [], 0
        for j in np.where(art)[0]:
            if j + 1 - a_ >= 2:
                runs.append(C[a_:j + 1])
            a_ = j + 1
        if len(C) - a_ >= 2:
            runs.append(C[a_:])
        span = max(np.ptp(Q[:, 0]), np.ptp(Q[:, 1]))
        for Rn in runs:
            for S in K._clip_line_rect(Rn, panel):
                pieces.append((S, 2.5 if span > 160 else (1.9 if span > 40 else 1.3)))
    return rings, pieces


def _nile(proj):
    trunk = proj.P([(31.30, 29.20), (31.25, 29.6), (31.22, 30.0), (31.15, 30.2)])
    ros = proj.P([(31.15, 30.2), (30.95, 30.55), (30.70, 30.90), (30.45, 31.25), (30.37, 31.45)])
    dam = proj.P([(31.15, 30.2), (31.25, 30.6), (31.45, 31.0), (31.70, 31.30), (31.82, 31.50)])
    return [trunk, ros, dam]


def _sheet_poly(rect, rng, jag=1.2):
    x0, y0, x1, y1 = rect
    P = np.vstack([seg((x0, y0), (x1, y0), 30), seg((x1, y0), (x1, y1), 30)[1:], seg((x1, y1), (x0, y1), 30)[1:],
                   seg((x0, y1), (x0, y0), 30)[1:-1]])
    return P + rng.normal(0, jag, P.shape)


def map_sheet(sk, t0=0.0, dur=3.0, pre=False, ground=None, regions=True, coast=True, rect=SHEET, proj=None,
              corner_pins=True):
    """the map sheet pinned to the cork and the map inking itself (see module docstring)"""
    _side(sk)
    sk.cork = True
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    rng = np.random.default_rng(31)
    pr = proj or (PROJ if rect == SHEET else Proj(MAP_LON, MAP_LAT, (rect[0] + 40, rect[1] + 40, rect[2] - 40, rect[3] - 40)))
    panel = pr.panel
    L0 = sk.layer
    m = dict(P=pr, proj=pr, panel=panel, sheet=rect, pts={k: pin_xy(k, pr) for k in PINS})
    if ground != 'cork':
        sp = _sheet_poly(rect, rng)
        sk.on(1)
        add_paper(sk, sp, T0, 0.4, L=1.0, off=(7, 11))
        if ground:
            sk.on(1.1)
            sk.items.append(('w', sp, GROUNDS[ground], GROUND_A[ground], sk.layer, T0 + 0.1, 0.6))
            _ground_marks(sk, ground, rect, T0 + 0.2, rng)
        if corner_pins:
            for (cx, cy) in ((rect[0] + 22, rect[1] + 22), (rect[2] - 22, rect[1] + 22), (rect[0] + 22, rect[3] - 22),
                             (rect[2] - 22, rect[3] - 22)):
                _pin_sprite(sk, cx, cy, T0 + 0.2, kind='brass', s=0.8)
    rings, pieces = _land_pieces(pr, panel)
    m['land'] = rings
    if ground == 'cork':
        coast = False          # the bare board: the map sheet is down, only pins, slips, cards and thread remain
    sk.on(2)
    tc = T0 + min(dur * 0.12, 0.35)
    if coast:
        pieces.sort(key=lambda p: p[0][:, 1].min())
        totlen = sum(plen(Q) for Q, _ in pieces) or 1
        t = tc
        for Q, ww in pieces:
            d = dur * 0.42 * plen(Q) / totlen
            sk.items.append(('s', sk.wobble(Q, 0.3), ww, 0.92, sk.layer, t, max(0.03, d)))
            t += d * 0.9
        for Q in _nile(pr):
            sk.items.append(('s', sk.wobble(Q, 0.3), 1.5, 0.8, sk.layer, T0 + dur * 0.5, 0.3))
        for Q in rings:
            C = K._clip_poly_rect(Q, panel)
            if C is not None:
                sk.items.append(('w', C, (206, 172, 112), 0.2 if ground in (None, 'straw') else 0.12, sk.layer,
                                 T0 + dur * 0.5, dur * 0.25))
        for Q in K._sea_lines(rings, panel, rng, sp=11.0, gap=7.0):
            f = (Q[0][1] - panel[1]) / max(1, panel[3] - panel[1])
            sk.items.append(('s', sk.wobble(Q, 0.25), 0.9, 0.24, sk.layer, T0 + dur * 0.5 + dur * 0.25 * f, 0.12))
        # the panel's own thin rule
        sk.items.append(('s', sk.wobble(_close(_rect(*panel)), 0.25), 1.3, 0.7, sk.layer, T0 + 0.1, dur * 0.12))
    if regions and coast:
        sk.at(T0 + dur * 0.8)
        for name, lon, lat, f in REGIONS:
            x, y = pr(lon, lat)
            _text(sk, name, x, y, size=36, font=f, a=0.62)
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    else:
        _fit(sk, m0[0], T0, dur, stretch=False)
    m['handle'] = _handle(sk, m0)
    return m


def _ground_marks(sk, ground, rect, t, rng):
    """faint marks of a chapter's ground on the sheet"""
    x0, y0, x1, y1 = rect
    if ground == 'stone':      # wall stone: faint block courses
        for k, y in enumerate(np.arange(y0 + 90, y1 - 30, 118)):
            sk.items.append(('s', sk.wobble(seg((x0 + 12, y), (x1 - 12, y), 40), 0.6), 1.2, 0.16, sk.layer, t, 0.4))
            off = 90 if k % 2 else 0
            for x in np.arange(x0 + 160 + off, x1 - 20, 210):
                sk.items.append(('s', sk.wobble(seg((x, y), (x, y - 118 if y - 118 > y0 else y0 + 10), 6), 0.4), 1.1, 0.14,
                                 sk.layer, t, 0.2))
    elif ground == 'earth':    # cracked earth: a net of faint cracks
        for _ in range(16):
            p = np.array([rng.uniform(x0 + 20, x1 - 20), rng.uniform(y0 + 20, y1 - 20)])
            ang = rng.uniform(0, 2 * math.pi)
            pts = [p.copy()]
            for _ in range(int(rng.integers(5, 10))):
                ang += rng.normal(0, 0.5)
                p = p + 22 * np.array([math.cos(ang), math.sin(ang)])
                p = np.clip(p, (x0 + 8, y0 + 8), (x1 - 8, y1 - 8))
                pts.append(p.copy())
            sk.items.append(('s', np.array(pts), 1.3, 0.2, sk.layer, t, 0.4))
    elif ground == 'clay':     # clay: a few faint wedge marks in rows
        for y in np.arange(y0 + 60, y1 - 40, 140):
            for x in np.arange(x0 + 60 + (y % 3) * 20, x1 - 40, 170):
                P = np.array([(x, y), (x + 16, y + 5), (x, y + 10)])
                sk.items.append(('k', P, 0.08, sk.layer, t, 0.3))


def ground_wash(sk, ground, t0=0.0, dur=1.2, pre=False, rect=SHEET):
    """tint the map sheet with a chapter's ground (stone, earth, straw, clay) from t0"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    L0 = sk.layer
    sk.on(1.1)
    sp = _sheet_poly(rect, np.random.default_rng(31))
    sk.items.append(('w', sp, GROUNDS[ground], GROUND_A[ground], sk.layer, T0, dur))
    _ground_marks(sk, ground, rect, T0 + dur * 0.3, np.random.default_rng(3))
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0)


def paper_map(sk, t0=0.0, dur=3.0, pre=False, regions=True, frame_rule=True):
    """a clean paper map filling the frame (no cork, no pins): the same map larger, for overlays on their own"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    box = (120, 112, 1800, 968)
    pr = Proj(PAPER_LON, PAPER_LAT, box)
    rng = np.random.default_rng(33)
    panel = pr.panel
    rings, pieces = _land_pieces(pr, panel)
    L0 = sk.layer
    sk.on(2)
    if frame_rule:
        bz_frame(sk, K.CARD_RECT, T0, dur * 0.2)
    sk.at(T0 + 0.1)
    sk.add(_close(_rect(*panel)), w=1.6, a=0.85, wob=0.2, dur=dur * 0.1)
    pieces.sort(key=lambda p: p[0][:, 1].min())
    totlen = sum(plen(Q) for Q, _ in pieces) or 1
    t = T0 + 0.3
    for Q, ww in pieces:
        d = dur * 0.42 * plen(Q) / totlen
        sk.items.append(('s', sk.wobble(Q, 0.35), ww * 1.15, 0.92, sk.layer, t, max(0.03, d)))
        t += d * 0.9
    for Q in _nile(pr):
        sk.items.append(('s', sk.wobble(Q, 0.3), 1.8, 0.8, sk.layer, T0 + dur * 0.5, 0.3))
    for Q in rings:
        C = K._clip_poly_rect(Q, panel)
        if C is not None:
            sk.items.append(('w', C, (206, 172, 112), 0.2, sk.layer, T0 + dur * 0.5, dur * 0.25))
    for Q in K._sea_lines(rings, panel, rng, sp=12.0, gap=7.0):
        sk.items.append(('s', sk.wobble(Q, 0.25), 1.0, 0.26, sk.layer, T0 + dur * 0.6, 0.12))
    if regions:
        sk.at(T0 + dur * 0.8)
        for name, lon, lat, f in REGIONS:
            x, y = pr(lon, lat)
            _text(sk, name, x, y, size=42, font=f, a=0.62)
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    else:
        _fit(sk, m0[0], T0, dur, stretch=False)
    return dict(P=pr, proj=pr, panel=panel, sheet=box, pts={k: pin_xy(k, pr) for k in PINS}, land=rings,
                handle=_handle(sk, m0), scale=pr.k / PROJ.k)


# ===================================================================== pins, burn marks, label slips
def _pin_sprite(sk, x, y, t, kind='brass', s=1.0, drop=True, L=60.0):
    def fn(v, x=x, y=y):
        if not drop:
            return [('sprite', ('pin', kind), x, y, s, 0.0, 1.0, 0.6)]
        k = min(1.0, v / 0.22)
        e = 1 - (1 - k) ** 3
        sc = s * (1.35 - 0.35 * e) if k < 1 else s * (1.0 - 0.06 * math.sin(min(1.0, (v - 0.22) / 0.14) * math.pi))
        a = min(1.0, v / 0.1)
        return [('sprite', ('pin', kind), x, y - (1 - e) * 26, sc, 0.0, a, 0.6 * e + 0.15)]
    add_colour(sk, fn, t, L=L)


def _burn(sk, x, y, t, rng, r=24.0):
    L0 = sk.layer
    sk.on(4)
    for k, (rr, col, a) in enumerate(((r * 1.25, BURN_OUT, 0.34), (r * 0.8, BURN_OUT, 0.42), (r * 0.45, BURN_IN, 0.5))):
        P = K._rpoly(x + rng.normal(0, 1.5), y + rng.normal(0, 1.5), rr, rr * 0.9, rng, n=11, jit=0.18)
        sk.items.append(('w', P, col, a, sk.layer, t + 0.08 * k, 0.5 + 0.2 * k))
    # a ragged, half-drawn scorch edge in ink
    a0 = rng.uniform(0, 360)
    ring = arc(x, y, r * 0.95, r * 0.85, a0, a0 + 250, 20)
    ring = ring + rng.normal(0, 1.4, ring.shape)
    sk.items.append(('s', ring, 1.3, 0.55, sk.layer, t + 0.2, 0.35))
    for _ in range(5):
        ang = rng.uniform(0, 2 * math.pi)
        p0 = np.array([x + math.cos(ang) * r * 0.9, y + math.sin(ang) * r * 0.8])
        sk.items.append(('s', np.array([p0, p0 + rng.normal(0, 2.5, 2) + np.array([math.cos(ang), math.sin(ang)]) * 6]),
                         1.1, 0.45, sk.layer, t + 0.25, 0.1))
    sk.on(L0)


def slip(sk, txt, x, y, anchor='mm', t=None, size=36, L=5.0):
    """a small paper label slip with lettering (film 1's map-label capitals), on the board; returns its box"""
    _side(sk)
    T = sk.t if t is None else t
    tr = size * 0.14
    b = K.text_box_world(txt, x, y, size, 'serif', anchor, tr)
    pad_x, pad_y = 12, 8
    r = (b[0] - pad_x, b[1] - pad_y, b[2] + pad_x, b[3] + pad_y + 2)
    rng = np.random.default_rng(abs(hash(txt)) % 1000)
    P = _rect(*r) + rng.normal(0, 0.7, (4, 2))
    L0 = sk.layer
    sk.on(L)
    add_paper(sk, P, T, 0.15, L=L + 0.1, off=(3, 4))
    sk.on(L + 0.2)
    sk.at(T + 0.05)
    _text(sk, txt, x, y, size=size, anchor=anchor, track=tr, dur=0.12)
    sk.on(L0)
    return r


def pin(sk, key, t0=0.0, pre=False, burn=None, label=True, proj=None, size=36):
    """push a pin in: it drops and presses (0.35 s); a scene pin's burn mark spreads under it (0.2-0.9 s); its label
    slip appears (0.3 s). Egypt is the lapis survivor pin (no burn)."""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    x, y = pin_xy(key, proj)
    survivor = key == 'egypt'
    if burn is None:
        burn = not survivor
    rng = np.random.default_rng(len(key) * 7 + 3)
    if burn:
        _burn(sk, x, y, T0 + 0.22, rng)
    _pin_sprite(sk, x, y, T0, kind='lapis' if survivor else 'brass', s=1.0, L=65.0)
    if survivor:
        L0 = sk.layer
        sk.on(4)
        sk.at(T0 + 0.3)
        sk.add(ell(x, y, 25, 25, 0, 10), w=1.6, a=0.7, wob=0.3, dur=0.3)
        sk.on(L0)
    if label:
        _, _, txt, (dx, dy, anc), _ = PINS[key]
        slip(sk, txt, x + dx, y + dy, anc, t=T0 + 0.3, size=size)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0, xy=(x, y), key=key)


# ===================================================================== suspect objects (ink)
def prow(sk, x, y, s=1.0, a=1.0):
    """a ship's prow ending in a bird's head (the strangers in ships): hull, planks, the stem post rising into a
    long neck and a beaked head looking outward, a light rail, a few waves"""
    def P(*pts):
        return np.array([(x + px * s, y + py * s) for px, py in pts], float)
    keel = smooth(*P((-118, 34), (-40, 46), (28, 40), (64, 12), (74, -34), (70, -62)))
    gun = smooth(*P((-118, -4), (-30, 6), (32, 0), (52, -24), (56, -58)))
    hull = np.vstack([keel, gun[::-1]])
    sk.wash(hull, pal_wood(), 0.5)
    sk.add(keel, w=3.0 * s, a=a, wob=0.4)
    sk.add(gun, w=2.6 * s, a=a, wob=0.4)
    for k in (0.33, 0.66):
        pl = smooth(*P((-116, -4 + 38 * k), (-34, 6 + 40 * k), (30, 1 + 37 * k), (50 + 12 * k, -20 + 30 * k)))
        sk.add(pl, w=1.3 * s, a=0.8 * a, wob=0.3)
    # neck and head
    neck_o = smooth(*P((70, -62), (74, -86), (86, -104), (102, -110)))
    neck_i = smooth(*P((56, -58), (60, -88), (72, -112), (92, -124)))
    sk.wash(np.vstack([neck_o, neck_i[::-1]]), pal_wood(), 0.5)
    sk.add(neck_o, w=2.6 * s, a=a, wob=0.3)
    sk.add(neck_i, w=2.6 * s, a=a, wob=0.3)
    head = K._rpoly(x + 104 * s, y - 120 * s, 15 * s, 12 * s, np.random.default_rng(3), n=12, jit=0.05, ang=0.3)
    sk.wash(head, pal_wood(), 0.5)
    sk.add(_close(head), w=2.4 * s, a=a, wob=0.2)
    beak = P((116, -126), (140, -118), (115, -112))
    sk.inkfill(beak, a=0.9 * a)
    sk.add(_close(beak), w=1.8 * s, a=a, wob=0.1)
    sk.inkfill(ellpoly(x + 106 * s, y - 122 * s, 2.6 * s, 2.6 * s, 10), a=a)
    # the rail along the gunwale
    for k in range(6):
        px = -100 + k * 28
        g = np.interp(px, [-118, -30, 32], [-4, 6, 0])
        sk.add(P((px, g), (px + 2, g - 20)), w=1.6 * s, a=0.85 * a, wob=0.1)
    sk.add(smooth(*P((-100, -24), (-30, -15), (40, -20))), w=1.6 * s, a=0.85 * a, wob=0.2)
    sk.hatch(np.vstack([keel, smooth(*P((-118, 22), (-40, 34), (28, 28), (58, 4)))[::-1]]), ang=60, sp=7 * s,
             w=1.0, a=0.45, total=0.3)
    for k, (ax, ay, ln) in enumerate(((-130, 62, 90), (-10, 66, 110), (60, 54, 70))):
        sk.add(np.array([(x + (ax + i * 5) * s, y + (ay + 3.5 * math.sin(i * 0.9)) * s) for i in range(int(ln / 5))]),
               w=1.4 * s, a=0.7 * a, wob=0.2)


def pal_wood():
    return (150, 112, 76)


def lintel(sk, x, y, s=1.0, a=1.0):
    """a stone doorway whose lintel has cracked through (the earth): two jambs, the split lintel with its right half
    dropped, a dark doorway, chips on the ground"""
    def R(x0, y0, x1, y1):
        return np.array([(x + x0 * s, y + y0 * s), (x + x1 * s, y + y0 * s), (x + x1 * s, y + y1 * s),
                         (x + x0 * s, y + y1 * s)], float)
    rng = np.random.default_rng(8)
    stone = (176, 164, 144)
    door = R(-58, -38, 58, 92)
    sk.wash(door, (82, 66, 56), 0.45)
    for r in (R(-92, -38, -58, 92), R(58, -38, 92, 92)):
        sk.wash(r, stone, 0.5)
        sk.add(_close(r), w=2.6 * s, a=a, wob=0.5)
        for k in range(3):
            yy = -10 + k * 34 + rng.uniform(-4, 4)
            sk.add(np.array([(r[0][0] + 2, y + yy * s), (r[1][0] - 2, y + (yy + rng.uniform(-2, 2)) * s)]),
                   w=1.0 * s, a=0.5 * a, wob=0.3)
    # the lintel in two pieces: crack from (6,-82) down to (-4,-38)
    crack = np.array([(x + px * s, y + py * s) for px, py in ((6, -84), (1, -72), (9, -63), (0, -52), (5, -46), (-3, -38))])
    left = np.vstack([np.array([(x - 120 * s, y - 84 * s)]), crack, np.array([(x - 120 * s, y - 38 * s)])])
    rc = rot(crack + (0, 7 * s), (x + 6 * s, y - 38 * s), 0.06)
    right = np.vstack([rc, np.array([(x + 122 * s, y - 31 * s), (x + 122 * s, y - 77 * s)])])
    for Pp in (left, right):
        sk.wash(Pp, stone, 0.55)
        sk.add(_close(Pp), w=2.8 * s, a=a, wob=0.4)
    sk.add(crack, w=1.6 * s, a=a, wob=0.1)
    sk.hatch(left, ang=35, sp=9 * s, w=1.0, a=0.35, total=0.3)
    sk.add(np.array([(x + 60 * s, y - 60 * s), (x + 74 * s, y - 52 * s), (x + 90 * s, y - 58 * s)]), w=1.1 * s, a=0.7 * a, wob=0.2)
    # ground and chips
    sk.add(seg((x - 140 * s, y + 92 * s), (x + 140 * s, y + 92 * s)), w=2.2 * s, a=a, wob=0.4)
    for cx_, cy_, rr in ((16, 84, 7), (34, 87, 5), (-8, 88, 4)):
        c = K._rpoly(x + cx_ * s, y + cy_ * s, rr * s, rr * 0.7 * s, rng, n=6, jit=0.25)
        sk.wash(c, stone, 0.6)
        sk.add(_close(c), w=1.4 * s, a=a, wob=0.1)


def grain_ear(sk, x, y, s=1.0, a=1.0):
    """a dry ear of grain (the sky): a thin bent stalk, the ear drooping with sparse grains and long awns, a curled
    dry leaf, two shed grains on the ground"""
    straw = (214, 190, 120)
    stalk = smooth((x - 40 * s, y + 100 * s), (x - 22 * s, y + 20 * s), (x + 6 * s, y - 50 * s), (x + 40 * s, y - 88 * s))
    sk.add(stalk, w=2.6 * s, a=a, wob=0.3)
    sk.add(stalk + (5 * s, 1 * s), w=1.2 * s, a=0.6 * a, wob=0.2)
    axis = smooth((x + 40 * s, y - 88 * s), (x + 74 * s, y - 96 * s), (x + 100 * s, y - 70 * s), (x + 112 * s, y - 30 * s))
    sk.add(axis, w=1.6 * s, a=a, wob=0.1)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(axis, axis=0).T))])
    rng = np.random.default_rng(4)
    n = 9
    for i in range(n):
        if i in (3, 6):          # gaps: grains already shed
            continue
        f = 0.08 + 0.88 * i / (n - 1)
        L_ = d[-1] * f
        px, py = np.interp(L_, d, axis[:, 0]), np.interp(L_, d, axis[:, 1])
        k = min(len(axis) - 2, int(np.searchsorted(d, L_)))
        tdir = axis[k + 1] - axis[max(0, k)]
        tdir = tdir / (np.hypot(*tdir) + 1e-9)
        side = 1 if i % 2 else -1
        nrm = np.array([-tdir[1], tdir[0]]) * side
        sz = (13 - 5 * f) * s
        c = np.array([px, py]) + nrm * sz * 0.55 + tdir * sz * 0.3
        ang = math.atan2(*(tdir + nrm * 0.8)[::-1])
        g = ellpoly(0, 0, sz, sz * 0.45, 14)
        g = rot(g, (0, 0), ang) + c
        sk.wash(g, straw, 0.7)
        sk.add(_close(g), w=1.5 * s, a=a, wob=0.05)
        tip = c + (tdir + nrm * 0.8) / np.hypot(*(tdir + nrm * 0.8)) * sz
        awn = tip + (tdir * 0.6 + nrm * 0.9) / np.hypot(*(tdir * 0.6 + nrm * 0.9)) * (60 - 25 * f) * s
        sk.add(quad(tip, (tip + awn) / 2 + rng.normal(0, 3, 2), awn), w=1.0 * s, a=0.85 * a, wob=0.2)
    leaf = smooth((x - 26 * s, y + 40 * s), (x - 62 * s, y + 16 * s), (x - 84 * s, y + 24 * s), (x - 92 * s, y + 46 * s),
                  (x - 80 * s, y + 52 * s))
    leaf2 = smooth((x - 24 * s, y + 48 * s), (x - 58 * s, y + 30 * s), (x - 80 * s, y + 52 * s))
    sk.wash(np.vstack([leaf, leaf2[::-1]]), straw, 0.5)
    sk.add(leaf, w=1.8 * s, a=a, wob=0.2)
    sk.add(leaf2, w=1.4 * s, a=a, wob=0.2)
    sk.add(seg((x - 120 * s, y + 100 * s), (x + 130 * s, y + 100 * s)), w=2.0 * s, a=a, wob=0.4)
    for gx, ga in ((52, 0.3), (78, -0.5)):
        g = rot(ellpoly(0, 0, 8 * s, 3.6 * s, 12), (0, 0), ga) + (x + gx * s, y + 94 * s)
        sk.wash(g, straw, 0.7)
        sk.add(_close(g), w=1.3 * s, a=a, wob=0.05)


def cargo_knot(sk, x, y, s=1.0, a=1.0):
    """a knot of cargo lines (the inside job): a rope tied in a trefoil knot, over and under, two tails running off
    to a small oxhide ingot and a jar's neck"""
    t = np.linspace(0, 2 * math.pi, 241)
    R = 30 * s
    X = x + R * (np.sin(t) + 2 * np.sin(2 * t))
    Y = y - 10 * s + R * (np.cos(t) - 2 * np.cos(2 * t)) * 0.92
    Z = -np.sin(3 * t)
    # open the loop at its lowest point into two tails
    k0 = int(np.argmax(Y))
    order = np.r_[k0:len(t) - 1, 0:k0 + 1]
    X, Y, Z = X[order], Y[order], Z[order]
    tailA = smooth((X[0], Y[0]), (x - 60 * s, y + 70 * s), (x - 118 * s, y + 92 * s))[::-1]
    tailB = smooth((X[-1], Y[-1]), (x + 64 * s, y + 66 * s), (x + 112 * s, y + 96 * s))
    body = np.stack([X, Y], 1)
    path = np.vstack([tailA, body[1:-1], tailB])
    zz = np.concatenate([np.zeros(len(tailA)), Z[1:-1], np.zeros(len(tailB))])
    rope_w = 13 * s
    L0 = sk.layer
    wood = (196, 170, 120)
    n = len(path)
    step = 4
    for i in range(0, n - 1, step):
        j = min(n - 1, i + step + 1)
        q = path[i:j + 1]
        if len(q) < 2:
            continue
        over = zz[i] > 0.05
        sk.on(math.floor(L0) + (0.3 if over else 0.2))
        tg = np.gradient(q, axis=0)
        tg /= (np.hypot(tg[:, 0], tg[:, 1])[:, None] + 1e-9)
        nm = np.stack([-tg[:, 1], tg[:, 0]], 1)
        A, B = q + nm * rope_w / 2, q - nm * rope_w / 2
        band = np.vstack([A, B[::-1]])
        sk.occ(band, dur=0.02)
        sk.wash(band, wood, 0.55, dur=0.05)
        sk.add(A, w=1.7 * s, a=a, wob=0.0, dur=0.02)
        sk.add(B, w=1.7 * s, a=a, wob=0.0, dur=0.02)
        mid = q[len(q) // 2]
        tm, nmm = tg[len(q) // 2], nm[len(q) // 2]
        sk.add(np.array([mid - nmm * rope_w * 0.42 - tm * 3 * s, mid + nmm * rope_w * 0.42 + tm * 3 * s]), w=1.0 * s,
               a=0.7 * a, wob=0.0, dur=0.02)
    sk.on(L0)
    # frayed ends
    for e, dvec in ((path[0], path[0] - path[3]), (path[-1], path[-1] - path[-4])):
        dvec = dvec / (np.hypot(*dvec) + 1e-9)
        nmv = np.array([-dvec[1], dvec[0]])
        for k in (-1, 0, 1):
            p0 = e + nmv * k * rope_w * 0.3
            sk.add(np.array([p0, p0 + dvec * 10 * s + nmv * k * 4 * s]), w=1.2 * s, a=0.8 * a, wob=0.0)


SUSPECT_DRAW = {1: prow, 2: lintel, 3: grain_ear, 4: cargo_knot}
SUSPECTS = {n: (SUSPECT_WORD[n], SUSPECT_NAME[n], SUSPECT_DRAW[n]) for n in (1, 2, 3, 4)}


# ===================================================================== suspect cards
def card(sk, n, t0=0.0, dur=1.6, pre=False):
    """suspect card n (1..4) pinned to the board (see module docstring)"""
    _side(sk)
    sk.cork = True
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    x0, y0, x1, y1 = card_rect(n)
    rng = np.random.default_rng(40 + n)
    P = _rect(x0, y0, x1, y1) + rng.normal(0, 0.8, (4, 2))
    L0 = sk.layer
    sk.on(7)
    add_paper(sk, P, T0, 0.25, L=7.0, off=(6, 10))
    col = THREAD[n]
    band = _rect(x0 + 2, y0 + 2, x1 - 2, y0 + 16)
    add_colour(sk, lambda v, band=band, col=col: [('poly', band, col, min(1.0, v / 0.2) * 0.92, 0.0)], T0 + 0.1, L=40.0)
    cx = (x0 + x1) / 2
    sk.on(7.2)
    sk.at(T0 + 0.25)
    i_d = len(sk.items)
    SUSPECT_DRAW[n](sk, cx + (-6 if n == 1 else 0), y0 + 170 + (14 if n == 1 else 0), s=0.88 if n != 4 else 0.86)
    _fit(sk, i_d, T0 + 0.25, dur * 0.6, stretch=False)
    sk.at(T0 + dur * 0.62)
    cap = 'SUSPECT ' + SUSPECT_WORD[n]
    trk = 34 * 0.14
    while tw(cap, 34, 'serif', trk) > CARD_W - 30 and trk > 0.5:
        trk -= 0.5
    label(sk, cap, cx, y1 - 78, size=34, min_size=34, track=trk)
    nm = SUSPECT_NAME[n]
    _text(sk, nm, cx, y1 - 36, size=fit_size(nm, 42, CARD_W - 34, 'serif_i'), font='serif_i')
    sk.on(L0)
    tl, tr = card_anchor(n, 'tl'), card_anchor(n, 'tr')
    _pin_sprite(sk, *tl, T0 + 0.15, L=66.0)
    _pin_sprite(sk, *tr, T0 + 0.2, L=66.0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0, rect=(x0, y0, x1, y1), anchor=card_anchor(n), centre=(cx, (y0 + y1) / 2),
                   corners={c: card_anchor(n, c) for c in ('tl', 'tr', 'bl', 'br')})


# ===================================================================== thread
def _end(e, proj=None):
    if isinstance(e, str):
        if e.startswith('c') and len(e) >= 2 and e[1].isdigit():
            n = int(e[1])
            return card_anchor(n, e[3:5] if '.' in e else None)
        return pin_xy(e, proj)
    return tuple(e)


def thread_path(a, b, sag=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L_ = np.hypot(*(b - a))
    sag = min(70.0, 0.06 * L_ + 6) if sag is None else sag
    mid = (a + b) / 2 + (0, sag)
    n = max(12, int(L_ / 6))
    return quad(a, mid, b, n)


def _ease(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 2.2


def thread(sk, a, b, t0=0.0, dur=1.2, suspect=1, style='solid', pre=False, sag=None, w=9.0, proj=None, colour=None):
    """run a thread from a to b (see module docstring); returns th (pass to cut / cam_thread / remove)"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    pa, pb = _end(a, proj), _end(b, proj)
    P = thread_path(pa, pb, sag)
    col = colour or THREAD[suspect]
    sty = 'dotted' if style == 'dotted' else 'thread'
    th = dict(P=P, a=pa, b=pb, col=col, style=sty, w=w, t0=T0, dur=dur, cut=None)

    def fn(v, th=th):
        if th['cut'] is not None and v >= th['cut'][0] - th['t0']:
            return _cut_prims(th, v - (th['cut'][0] - th['t0']))
        k = _ease(v / max(1e-6, th['dur']))
        Q = _cut_path(th['P'], max(0.002, k))
        out = [('line', Q, th['w'], th['col'], 1.0, th['style'], 0.55)]
        if k < 1:     # the free end is held by a fingertip-sized brass needle while it runs
            out.append(('sprite', ('pin', 'brass'), Q[-1][0], Q[-1][1], 0.55, 0.0, 0.9, 0.4))
        return out
    add_colour(sk, fn, T0, L=55.0 + 0.01 * len(sk.colour))
    # a pin head over each end (the thread wraps round it)
    _pin_sprite(sk, *pa, T0 - 0.001, drop=False, L=67.0, kind='lapis' if a == 'egypt' else 'brass')
    _pin_sprite(sk, *pb, T0 + dur, drop=False, L=67.0, kind='lapis' if b == 'egypt' else 'brass')
    if pre:
        _make_pre(sk, m0)
        th['t0'] -= 1000.0
    th['handle'] = _handle(sk, m0)
    return th


def _hang(anchor, tangent, length, n=40):
    """a slack thread hanging from anchor: leaves along `tangent`, bends down under its weight"""
    th0 = math.atan2(tangent[1], tangent[0])
    pts = [np.array(anchor, float)]
    ds = length / (n - 1)
    for i in range(1, n):
        s = i * ds
        # angle relaxes toward straight down (pi/2), slight curl
        th = math.pi / 2 + (th0 - math.pi / 2) * math.exp(-s / (0.22 * length + 1e-6))
        pts.append(pts[-1] + ds * np.array([math.cos(th), math.sin(th)]))
    return np.array(pts)


def _resample_n(P, n):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


def _cut_prims(th, v):
    tc, at, fall = th['cut']
    P = th['P']
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Lc = d[-1] * at
    k = int(np.searchsorted(d, Lc))
    cp = np.array([np.interp(Lc, d, P[:, 0]), np.interp(Lc, d, P[:, 1])])
    A = np.vstack([P[:k], [cp]])
    B = np.vstack([[cp], P[k:]])[::-1]          # from the b end to the cut
    out = []
    for half in (A, B):
        if len(half) < 2:
            continue
        n = 40
        H0 = _resample_n(half, n)
        tang = H0[1] - H0[0]
        Hf = _hang(H0[0], tang / (np.hypot(*tang) + 1e-9), plen(half) * 0.96, n)
        x = min(1.0, v / fall)
        # fall with a little swing past and back
        e = 1 - math.exp(-5.5 * x) * math.cos(7.0 * x) if x < 1 else 1.0
        e = e * (1 - x) + 1.0 * x if x > 0.85 else e
        # points further from the anchor move first and furthest (a thread drops from its loose end)
        f = np.linspace(0, 1, n)[:, None]
        lag = np.clip(e * (0.6 + 0.4 * f) / 1.0, 0, 1.15)
        Q = H0 + (Hf - H0) * lag
        out.append(('line', Q, th['w'], th['col'], 1.0, th['style'], 0.45))
    return out


def cut(sk_or_th, th=None, t=None, at=0.5, fall=1.3, **_):
    """cut(sk, th, t, at=0.5, fall=1.3): the thread is cut at fraction `at` at time t; both halves fall slack over
    `fall` s and hang from their pins. (ink2.cut, the path trimmer, is still used inside this module as _icut.)"""
    if th is None:
        raise TypeError('cut(sk, th, t, at=0.5, fall=1.3)')
    th['cut'] = (t, at, fall)
    return th


def _icut(P, f):
    return ink2.cut(P, f)


# the thread draw-over-time uses ink2's path trimmer
def _cut_path(P, f):
    return ink2.cut(P, f)


def verdict_loop(sk, t0=0.0, dur=4.0, order=(3, 1, 2, 4), pre=False, w=9.0):
    """the cards re-strung into one chain: each thread leaves card order[i] in that card's colour for the next card,
    and the last closes the loop. Uses the card corners so no thread runs over a card's drawing."""
    ths = []
    n = len(order)
    per = dur / n
    for i in range(n):
        a_, b_ = order[i], order[(i + 1) % n]
        ca, cb = _corner_pair(a_, b_)
        ths.append(thread(sk, f'c{a_}.{ca}', f'c{b_}.{cb}', t0=t0 + i * per, dur=per * 0.9, suspect=a_, pre=pre, w=w,
                          sag=None))
    return ths


def _corner_pair(a, b):
    """which corners of cards a and b to string between (facing each other)"""
    ra, rb = card_rect(a), card_rect(b)
    cax, cay = (ra[0] + ra[2]) / 2, (ra[1] + ra[3]) / 2
    cbx, cby = (rb[0] + rb[2]) / 2, (rb[1] + rb[3]) / 2
    dx, dy = cbx - cax, cby - cay

    def corner(dx, dy):
        v = 't' if dy < -100 else ('b' if dy > 100 else 't')
        h = 'r' if dx > 100 else ('l' if dx < -100 else 'r')
        if abs(dx) < 100:             # straight above / below: use the inner edge
            h = 'r' if cax < 960 else 'l'
        return v + h
    return corner(dx, dy), corner(-dx, -dy)


# ===================================================================== tags and stamp
def tag(sk, letter, x, y, t0=0.0, pre=False, tie=None, s=1.0, ang=0.0, dur=0.9):
    """EXHIBIT TAG `letter` (A..L). Pinned (tie=None): its hole at (x, y) with a brass pin through it, hanging at
    `ang` (radians, + = clockwise). Tied (tie=(ox, oy)): a string from the object point to the hole at (x, y); the
    string draws, a small loop closes round the tie point, the tag swings in and settles."""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    key = ('tag', letter)
    if tie is None:
        def fn(v, x=x, y=y):
            k = min(1.0, v / 0.3)
            e = 1 - (1 - k) ** 3
            sw = ang + (0.35 * math.exp(-4 * max(0, v - 0.3)) * math.sin(9 * max(0, v - 0.3)) if v > 0.3 else 0.0)
            return [('sprite', key, x, y - (1 - e) * 30, s * (1.12 - 0.12 * e), sw, min(1.0, v / 0.12), 0.7)]
        add_colour(sk, fn, T0, L=70.0)
        _pin_sprite(sk, x, y, T0 + 0.3, s=0.85 * s, L=71.0)
    else:
        ox, oy = tie
        hole = np.array([x, y], float)
        o = np.array([ox, oy], float)
        string = quad(o, (o + hole) / 2 + (0, 0.12 * np.hypot(*(hole - o))), hole, 24)
        loop = ell(ox, oy, 10 * s, 6 * s, 200, 14)
        rest = ang if ang else math.atan2(-(hole - o)[0], (hole - o)[1]) * 0.25

        def fn(v, string=string, loop=loop):
            out = []
            k1 = min(1.0, v / (dur * 0.35))
            out.append(('line', _cut_path(loop, max(0.01, k1)), 2.6 * s, TWINE, 1.0, 'plain', 0.4))
            if v > dur * 0.25:
                k2 = _ease((v - dur * 0.25) / (dur * 0.35))
                out.append(('line', _cut_path(string, max(0.01, k2)), 2.6 * s, TWINE, 1.0, 'plain', 0.4))
            if v > dur * 0.5:
                w_ = v - dur * 0.5
                sw = rest + 0.9 * math.exp(-3.2 * w_) * math.cos(7.5 * w_)
                out.append(('sprite', key, x, y, s, sw, min(1.0, w_ / 0.1), 0.7))
            return out
        add_colour(sk, fn, T0, L=70.0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0, xy=(x, y), letter=letter)


def stamp(sk, x, y, t0=0.0, pre=False, ang=-0.12, s=1.0, word='AUDITED'):
    """the red rubber stamp thumping down at (x, y): it lands over 0.12 s (from a little larger, ink half-on), presses
    in (a 4 % squash) and stays, the ink slightly uneven"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)

    def fn(v):
        if v < 0.1:          # the stamp block coming down: only its shadow, sharpening
            k = v / 0.1
            return [('sprite', ('stamp', word), x + 10 * (1 - k), y + 16 * (1 - k), s * 1.05, ang, 0.0, 0.25 * k)]
        w_ = v - 0.1         # contact: full ink at once, a small squash and settle
        sq = 1 + 0.035 * math.exp(-16 * w_) * math.cos(22 * w_)
        return [('sprite', ('stamp', word), x, y, s * sq, ang, 0.92, 0.0)]
    add_colour(sk, fn, T0, L=90.0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0, xy=(x, y), t_hit=T0 + 0.1)


def thump_cam(cam, t_hit, amp=3.0):
    """a camera (tuple or function) that jolts down a few px when the stamp lands at t_hit"""
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        v = u - t_hit
        if 0 <= v < 0.5:
            cy -= amp * math.exp(-9 * v) * math.cos(30 * v) / z
        return (z, cx, cy)
    return c


# ===================================================================== whole board, emptying
def board(sk, t0=0.0, dur=4.0, pre=False, ground=None, pins=(), cards=(), regions=True):
    """the board with the map sheet, the given pins and cards (all inking in over dur, or pre)"""
    T0 = _t(sk, t0)
    m = map_sheet(sk, T0, dur * 0.6, pre=pre, ground=ground, regions=regions)
    an = dict(m=m, pins={}, cards={}, parts=[m['handle']], hpins={})
    for i, k in enumerate(pins):
        h = pin(sk, k, T0 + dur * 0.6 + i * 0.12, pre=pre)
        an['pins'][k] = h['xy']
        an['hpins'][k] = h
        an['parts'].append(h)
    for i, n in enumerate(cards):
        c = card(sk, n, T0 + dur * 0.5 + i * 0.25, dur * 0.4, pre=pre)
        an['cards'][n] = c
        an['parts'].append(c)
    return an


def empty_to(sk, an, keep=('troy',), t0=0.0, dur=3.0, threads=()):
    """the board empties: threads first, then cards, then the other pins (each fading as if lifted off), leaving the
    kept pins on the map"""
    T0 = t0
    ths = list(threads)
    k = 0
    for th in ths:
        remove(sk, th['handle'], T0 + 0.15 * k, 0.4)
        k += 1
    tc = T0 + dur * 0.3
    for i, (n, c) in enumerate(sorted(an.get('cards', {}).items())):
        remove(sk, c, tc + 0.2 * i, 0.5)
    tp = T0 + dur * 0.6
    others = [kk for kk in an.get('hpins', {}) if kk not in keep]
    for i, kk in enumerate(others):
        remove(sk, an['hpins'][kk], tp + dur * 0.35 * i / max(1, len(others)), 0.45)


# ===================================================================== cameras
WORLD = (-40, -40, 1960, 1120)        # how far the cork reaches (cameras keep inside it)


def cam_full():
    return (1.0, 960.0, 540.0)


def _clamp(z, cx, cy):
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, WORLD[0] + hw), WORLD[2] - hw) if WORLD[2] - WORLD[0] > 2 * hw else (WORLD[0] + WORLD[2]) / 2
    cy = min(max(cy, WORLD[1] + hh), WORLD[3] - hh) if WORLD[3] - WORLD[1] > 2 * hh else (WORLD[1] + WORLD[3]) / 2
    return (z, cx, cy)


def cam_point(x, y, z=2.0):
    return _clamp(z, x, y)


def cam_pin(key, z=2.6, proj=None):
    x, y = pin_xy(key, proj)
    return _clamp(z, x, y + 8)


def cam_card(n, z=2.3):
    x0, y0, x1, y1 = card_rect(n)
    return _clamp(z, (x0 + x1) / 2, (y0 + y1) / 2)


def cam_thread(th, z=None):
    P = th['P']
    x0, y0 = P.min(0)
    x1, y1 = P.max(0)
    if z is None:
        z = min(3.0, max(1.0, 0.8 * min(W / max(1, x1 - x0 + 160), H / max(1, y1 - y0 + 160))))
    return _clamp(z, (x0 + x1) / 2, (y0 + y1) / 2)


def push(c0, c1, t0=0.0, d=3.0, hold=None):
    """an eased camera move from c0 to c1 between t0 and t0 + d (zoom eased in log space)"""
    def cam(u):
        k = min(1.0, max(0.0, (u - t0) / max(1e-6, d)))
        k = k * k * (3 - 2 * k)
        z = math.exp(math.log(c0[0]) + (math.log(c1[0]) - math.log(c0[0])) * k)
        # keep the target point steady on screen as the zoom changes
        a = (1 / c0[0] - 1 / z) / max(1e-9, (1 / c0[0] - 1 / c1[0])) if abs(c1[0] - c0[0]) > 1e-6 else k
        cx = c0[1] + (c1[1] - c0[1]) * a
        cy = c0[2] + (c1[2] - c0[2]) * a
        return _clamp(z, cx, cy)
    return cam


# ===================================================================== map overlays
TRADE = [   # source, commodity, waypoints (lon, lat) from the source to the wreck
    ('cyprus', 'copper', [(32.9, 34.9), (31.6, 35.6), (30.4, 36.0)]),
    ('east', 'tin', [(38.0, 36.9), (36.4, 36.6), (34.6, 36.2), (32.2, 36.1), (30.5, 36.1)]),
    ('egypt', 'gold', [(31.25, 30.9), (31.5, 32.4), (30.6, 34.6), (29.95, 35.9)]),
    ('nubia', 'ebony', [(32.4, 29.2), (32.1, 30.6), (32.4, 32.6), (31.2, 34.8), (30.1, 35.95)]),
    ('canaan', 'resin', [(34.85, 32.8), (33.6, 33.6), (31.5, 35.2), (30.2, 36.0)]),
    ('greece', 'pottery', [(22.85, 37.55), (24.0, 37.0), (26.5, 36.3), (28.4, 36.15), (29.4, 36.13)]),
    ('baltic', 'amber', [(19.4, 41.6), (21.0, 40.0), (23.0, 39.0), (25.2, 38.2), (27.0, 36.8), (28.8, 36.2), (29.45, 36.15)]),
]
TRADE_LABEL = {'cyprus': (24, 30, 'lm'), 'east': (-10, -36, 'rm'), 'egypt': (-24, 14, 'rm'), 'nubia': (20, -30, 'lm'),
               'canaan': (-20, 34, 'rm'), 'greece': (-10, 44, 'mm'), 'baltic': (34, 6, 'lm')}


def _arrowhead(P, size=14.0):
    tip = P[-1]
    k = max(0, len(P) - 4)
    d = tip - P[k]
    d = d / (np.hypot(*d) + 1e-9)
    nrm = np.array([-d[1], d[0]])
    return np.array([tip - d * size + nrm * size * 0.55, tip, tip - d * size - nrm * size * 0.55])


def trade_routes(sk, m, t0=0.0, dur=4.0, pre=False, labels=True, colour=False, keys=None):
    """seven cargo lines drawing themselves from their sources to the Uluburun wreck (ink; colour=True in verdigris),
    a commodity label at each source, the wreck marked and labelled"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    pr = m['P']
    sc = getattr(pr, 'k', 1) / PROJ.k
    wx, wy = pr(*PLACES['uluburun'])
    L0 = sk.layer
    sk.on(3)
    rows = [r for r in TRADE if keys is None or r[0] in keys]
    per = dur * 0.8 / max(1, len(rows))
    for i, (key, what, wps) in enumerate(rows):
        P = smooth(*[pr(*p) for p in wps])
        P = P[np.hypot(P[:, 0] - wx, P[:, 1] - wy) > 16]
        if len(P) < 2:
            continue
        ti = T0 + i * per * 0.75
        if colour:
            def fn(v, P=P, d=per):
                k = _ease(v / d)
                Q = _cut_path(P, max(0.01, k))
                out = [('line', Q, 4.0, VERDIGRIS, 0.95, 'plain', 0.3)]
                if k >= 1:
                    out.append(('poly', _arrowhead(P, 12), VERDIGRIS, 0.95, 0.3))
                return out
            add_colour(sk, fn, ti, L=45.0)
        else:
            sk.at(ti)
            sk.add(P, w=2.6, a=0.95, wob=0.4, dur=per)
            sk.inkfill(_arrowhead(P, 11), a=0.95, dur=0.1)
        if labels:
            sx, sy = P[0]
            dx, dy, anc = TRADE_LABEL[key]
            sk.at(ti + 0.05)
            sk.on(5)
            sk.inkfill(ellpoly(sx, sy, 5, 5, 12), dur=0.1)
            K._halo(sk, what, sx + dx * sc, sy + dy * sc, 38, 'serif_i', anc)
            _text(sk, what, sx + dx * sc, sy + dy * sc, size=38, font='serif_i', anchor=anc)
            sk.on(3)
    sk.at(T0 + dur * 0.85)
    sk.on(5)
    sk.add(seg((wx - 11, wy - 11), (wx + 11, wy + 11)), w=3.2, dur=0.08)
    sk.add(seg((wx - 11, wy + 11), (wx + 11, wy - 11)), w=3.2, dur=0.08)
    sk.add(ell(wx, wy, 19, 19, 0, 8), w=1.6, a=0.9, dur=0.15)
    K._halo(sk, 'ULUBURUN', wx - 10 * sc, wy - 44, 36, 'serif', 'mm', 36 * 0.14)
    _text(sk, 'ULUBURUN', wx - 10 * sc, wy - 44, size=36, track=36 * 0.14)
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0, wreck=(wx, wy))


FAULTS = {
    'hellenic': [(20.3, 38.6), (20.9, 37.2), (21.9, 35.9), (23.6, 34.85), (25.6, 34.55), (27.3, 35.05), (28.4, 35.9)],
    'corinth': [(21.7, 38.4), (22.5, 38.15), (23.1, 38.02)],
    'naf': [(26.1, 40.45), (27.6, 40.72), (29.9, 40.72), (31.8, 40.95), (34.2, 41.0), (36.4, 40.45), (38.0, 39.75)],
    'eaf': [(36.1, 36.4), (36.9, 37.3), (37.9, 38.0)],
    'dst': [(34.95, 29.6), (35.4, 31.0), (35.55, 32.6), (35.9, 34.2), (36.15, 35.7)],
    'cyprus': [(28.9, 35.6), (30.6, 34.5), (32.6, 34.0), (34.6, 34.5)],
}
FAULT_ORDER = ('hellenic', 'corinth', 'cyprus', 'dst', 'eaf', 'naf')


def _jag(P, rng, amp=3.0, step=9.0):
    Q = _resample_n(P, max(3, int(plen(P) / step)))
    nrm = np.gradient(Q, axis=0)
    nrm = np.stack([-nrm[:, 1], nrm[:, 0]], 1) / (np.hypot(nrm[:, 0], nrm[:, 1])[:, None] + 1e-9)
    j = rng.normal(0, amp, len(Q))
    j[::2] *= -1
    j[0] = j[-1] = 0
    return Q + nrm * j[:, None]


def fault_lines(sk, m, t0=0.0, dur=4.0, pre=False, keys=FAULT_ORDER, glow=True):
    """fault lines inking one after another, each lighting up (an umber-ochre glow along it that flares and settles)"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    pr = m['P']
    rng = np.random.default_rng(12)
    L0 = sk.layer
    sk.on(3)
    per = dur / max(1, len(keys))
    for i, k in enumerate(keys):
        P = _jag(smooth(*[pr(*p) for p in FAULTS[k]]), rng)
        ti = T0 + i * per
        if glow:
            def fn(v, P=P, d=per):
                k_ = _ease(v / (d * 0.7))
                Q = _cut_path(P, max(0.01, k_))
                flare = math.exp(-max(0.0, v - d * 0.7) * 1.8)
                return [('line', Q, 14.0, (214, 150, 70), 0.35 + 0.35 * flare, 'glow', 0.0),
                        ('line', Q, 4.5, UMBERT, 0.95, 'plain', 0.0)]
            add_colour(sk, fn, ti, L=44.0)
        else:
            sk.at(ti)
            sk.add(P, w=3.2, a=0.95, wob=0.2, dur=per * 0.7)
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0)


def rain_wash(sk, m, t0=0.0, dur=3.0, k0=0.0, k1=1.0, pre=False, a=0.5):
    """a wash over the land that pales from green (k = 0) to straw (k = 1) between t0 and t0 + dur"""
    _side(sk)
    m0 = _mark(sk)
    pr = m['P']
    panel = m['panel']
    polys = [C for C in (K._clip_poly_rect(Q, panel) for Q in m['land']) if C is not None]
    T0 = sk.t if t0 is None else t0
    st = dict(T0=T0 - (1000 if pre else 0))

    def dyn(u, polys=polys, st=st):
        if u < st['T0']:
            return []
        f = min(1.0, (u - st['T0']) / max(1e-6, dur))
        f = f * f * (3 - 2 * f)
        k = k0 + (k1 - k0) * f
        col = tuple(int(g + (s_ - g) * k) for g, s_ in zip(GREEN_W, STRAW_W))
        return [('w', P, col, a, 3.0) for P in polys]
    sk.dyns.append(dyn)
    return _handle(sk, m0)


GRAIN = [(31.85, 31.55), (32.9, 31.7), (34.2, 32.2), (34.85, 33.3), (35.35, 34.7), (35.2, 35.9), (34.3, 36.35),
         (33.95, 36.33)]


def grain_routes(sk, m, t0=0.0, dur=3.0, pre=False, label=True):
    """the grain ships' route from the Nile mouth up the Levant coast to Ura on the Hittite coast: a dashed straw
    line drawing itself, an arrowhead, a small grain-sack mark at the start, URA labelled"""
    _side(sk)
    T0 = _t(sk, t0)
    m0 = _mark(sk)
    pr = m['P']
    P = smooth(*[pr(*p) for p in GRAIN])
    ux, uy = pr(*PLACES['ura'])
    P = P[np.hypot(P[:, 0] - ux, P[:, 1] - uy) > 12]

    def fn(v, P=P):
        k = _ease(v / (dur * 0.85))
        Q = _cut_path(P, max(0.01, k))
        out = [('line', Q, 7.0, STRAW, 1.0, 'dotted', 0.35)]
        if k >= 1:
            out.append(('poly', _arrowhead(P, 22), (150, 116, 36), 1.0, 0.3))
        return out
    add_colour(sk, fn, T0, L=45.0)
    L0 = sk.layer
    sk.on(5)
    sk.at(T0 + dur * 0.85)
    sk.inkfill(ellpoly(ux, uy, 6, 6, 12), dur=0.1)
    if label:
        K._halo(sk, 'URA', ux - 14, uy - 40, 36, 'serif', 'mm', 36 * 0.14)
        _text(sk, 'URA', ux - 14, uy - 40, size=36, track=36 * 0.14)
    sx, sy = P[0]
    sack = np.array([(sx - 10, sy + 14), (sx - 12, sy - 2), (sx - 6, sy - 12), (sx, sy - 8), (sx + 6, sy - 12),
                     (sx + 12, sy - 2), (sx + 10, sy + 14)])
    sk.at(T0)
    sk.wash(sack, STRAW_W, 0.7, dur=0.2)
    sk.add(_close(sack), w=1.8, dur=0.15, wob=0.2)
    sk.on(L0)
    if pre:
        _make_pre(sk, m0)
    return _handle(sk, m0)


# ===================================================================== cards
FILES = {1: (None, 'The Victim'), 2: (None, 'The Scenes'), 3: ('Suspect One', 'The Strangers in Ships'),
         4: ('Suspect Two', 'The Earth'), 5: ('Suspect Three', 'The Sky'), 6: ('Suspect Four', 'The Inside Job'),
         7: (None, 'The Verdict')}
TITLE = ('THE BRONZE AGE COLLAPSE', 'Who Were the Sea Peoples?', 'Lost Worlds')
END_RECT = (1090, 130, 1830, 560)
FOLDER = (250, 210, 1670, 960)


def _folder_poly(r, tab, rng):
    x0, y0, x1, y1 = r
    tx0, tx1, th = tab
    pts = [(x0, y0), (tx0 - 10, y0), (tx0 + 18, y0 - th), (tx1 - 18, y0 - th), (tx1 + 10, y0), (x1, y0), (x1, y1), (x0, y1)]
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        out.append(seg(a, b, max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 40)))[:-1])
    P = np.vstack(out)
    return P + rng.normal(0, 0.8, P.shape)


def file_card(sk, n, t0=0.0, dur=3.5, rect=FOLDER):
    """the chapter card: a manila case-file folder on the cork; the back leaf with its tab ('FILE n') and a sheet
    peeking out, the front cover with a printed rule; the tab letters on, then the title inks on (suspect files: a
    small 'SUSPECT ONE' line above). Returns {'rect', 'tab'}. Render through BoardShot (file_shot does)."""
    _side(sk)
    sk.cork = True
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(60 + n)
    x0, y0, x1, y1 = rect
    tab = (x0 + 70, x0 + 470, 92)
    L0 = sk.layer
    back = _folder_poly((x0, y0, x1, y1), tab, rng)
    sk.on(10)
    add_paper(sk, back, T0, 0.2, L=10.0, off=(9, 14))
    sk.on(10.1)
    sk.items.append(('w', back, MANILA_W, 0.62, sk.layer, T0, 0.2))
    sk.items.append(('s', np.vstack([back, back[:1]]), 1.8, 0.85, sk.layer, T0 + 0.05, 0.4))
    # a sheet of paper peeking out
    sh = _rect(x0 + 640, y0 - 34, x1 - 80, y0 + 60) + rng.normal(0, 0.6, (4, 2))
    sk.on(10.4)
    add_paper(sk, sh, T0 + 0.1, 0.2, L=10.4, off=(3, 4))
    sk.on(10.5)
    for k in range(2):
        sk.items.append(('s', sk.wobble(seg((x0 + 680, y0 - 8 + k * 18), (x1 - 150 - k * 140, y0 - 8 + k * 18), 20), 0.4),
                         1.1, 0.35, sk.layer, T0 + 0.3, 0.2))
    # the front cover, a little lower than the back, a slight shadow on its top edge
    front = _rect(x0 + 4, y0 + 34, x1 + 6, y1 + 6) + rng.normal(0, 0.7, (4, 2))
    sk.on(11)
    add_paper(sk, front, T0 + 0.05, 0.2, L=11.0, off=(0, -5))
    sk.on(11.1)
    sk.items.append(('w', front, MANILA_W, 0.55, sk.layer, T0 + 0.05, 0.2))
    sk.items.append(('s', np.vstack([front, front[:1]]), 1.8, 0.85, sk.layer, T0 + 0.1, 0.4))
    sk.items.append(('w', _rect(x0 + 6, y0 + 34, x1 + 4, y0 + 46), SHADOW_W, 0.18, sk.layer, T0 + 0.1, 0.3))
    # printed rules on the cover (the case-file form)
    for k, yy in enumerate((y1 - 150, y1 - 100)):
        sk.items.append(('s', sk.wobble(seg((x0 + 120, yy), (x0 + 620, yy), 20), 0.3), 1.2, 0.5, sk.layer, T0 + 0.3, 0.3))
    sk.at(T0 + 0.35)
    tab_cx = (tab[0] + tab[1]) / 2
    sk.on(11.2)
    label(sk, f'FILE {n}', tab_cx, y0 - 44, size=46, min_size=42)
    sup, title = FILES[n]
    cx = (x0 + x1) / 2 + 3
    sk.at(T0 + 0.9)
    if sup:
        label(sk, sup.upper(), cx, y0 + 250, size=44)
    size = fit_size(title, 112, x1 - x0 - 200, 'serif')
    _text(sk, title, cx, y0 + 380, size=size, dur=0.9)
    accent_rule(sk, cx, y0 + 470, w=140, dur=0.3)
    _text(sk, 'The Bronze Age Collapse', x0 + 130, y1 - 176, size=40, font='serif_i', anchor='lm', a=0.9)
    _text(sk, 'Lost Worlds', x0 + 130, y1 - 126, size=40, font='serif_i', anchor='lm', a=0.9)
    sk.on(L0)
    _fit(sk, i0, T0, dur * 0.75, stretch=False)
    return dict(rect=rect, tab=(tab_cx, y0 - 44))


def file_shot(start, n, end=None, seed=None):
    """a BoardShot for chapter card n: file_card inks in on the cork; the camera drifts in slowly"""
    def draw(S):
        file_card(S.sk, n, 0.0, 3.0)
        S.cam = K.card_cam(S.dur, z1=1.05, c1=(960, 560))
    sh = BoardShot(start, draw, name=f'file card {n}', seed=seed if seed is not None else 700 + n)
    if end is not None:
        sh.end = end
    return sh


def ingot_glyph(sk, x, y, s=1.0, a=1.0, wash=True):
    """an oxhide ingot seen from above (four drawn-out corners): the film's small emblem"""
    P = smooth((x - 34 * s, y - 20 * s), (x, y - 12 * s), (x + 34 * s, y - 20 * s), (x + 26 * s, y), (x + 34 * s, y + 20 * s),
               (x, y + 12 * s), (x - 34 * s, y + 20 * s), (x - 26 * s, y), (x - 34 * s, y - 20 * s), n=6)
    if wash:
        sk.wash(P, (184, 134, 76), 0.55)
    sk.add(P, w=2.0 * s, a=a, wob=0.15)


def bz_frame(sk, rect=K.CARD_RECT, t0=None, dur=1.0, gap=12, w=2.2):
    """this film's card frame: the plain double rule broken at the lower left by a small oxhide ingot"""
    T0 = _t(sk, t0)
    x0, y0, x1, y1 = rect
    x0 += 30; y0 += 30; x1 -= 30; y1 -= 30
    nx, nr = x0 + 110, 40
    for k, ww in ((0, w), (1, w * 0.6)):
        d = gap * k
        P = np.array([(nx + nr + 8, y1 - d), (x1 - d, y1 - d), (x1 - d, y0 + d), (x0 + d, y0 + d), (x0 + d, y1 - d),
                      (nx - nr - 8, y1 - d)])
        P = np.vstack([seg(P[i], P[i + 1]) if i == 0 else seg(P[i], P[i + 1])[1:] for i in range(len(P) - 1)])
        sk.items.append(('s', sk.wobble(P, 0.3), ww, 1.0, sk.layer, T0 + 0.1 * k, dur * 0.8))
    sk.at(T0 + dur * 0.6)
    ingot_glyph(sk, nx, y1 - gap / 2, s=0.95)
    sk.t = T0 + dur
    return dict(inner=(x0 + gap + 20, y0 + gap + 20, x1 - gap - 20, y1 - gap - 20))


def title_card(sk, t0=0.0, dur=3.6):
    """the 4-second title card: THE BRONZE AGE COLLAPSE (spaced capitals), the verdigris rule, 'Who Were the Sea
    Peoples?' in italic, the four suspect objects in a row beneath, 'Lost Worlds' small above"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    bz_frame(sk, K.CARD_RECT, T0, dur * 0.3)
    cx = 960
    sk.at(T0 + LEAD)
    label(sk, TITLE[2].upper(), cx, 205, size=42)
    size = fit_size(TITLE[0], 116, 1500, 'serif_b', 0.1)
    _text(sk, TITLE[0], cx, 330, size=size, font='serif_b', track=size * 0.1, dur=0.9)
    accent_rule(sk, cx, 420, w=150, dur=0.3)
    _text(sk, TITLE[1], cx, 500, size=72, font='serif_i', dur=0.7)
    sk.at(T0 + dur * 0.45)
    i1 = len(sk.items)
    for k, n in enumerate((1, 2, 3, 4)):
        x = 960 + (k - 1.5) * 330
        SUSPECT_DRAW[n](sk, x + (-6 if n == 1 else 0), 760 + (14 if n == 1 else 0), s=0.72)
    _fit(sk, i1, T0 + dur * 0.45, dur * 0.5, stretch=False)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(inner=(120, 110, 1800, 970))


def quote_card(sk, lines, ref, t0=0.0, dur=4.0, note=None, rect=K.CARD_RECT, size=66):
    """a short public-domain quotation, lettered line by line in italic inside quotation marks; the source line lower
    right like a footnote with the verdigris rule under it; note: an italic line under the source (e.g. 'rendering
    of 1906; the bracketed words are his')"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    bz_frame(sk, rect, T0, dur * 0.25)
    lines = list(lines)
    lines[0] = '\u201c' + lines[0]
    lines[-1] = lines[-1] + '\u201d'
    maxw = rect[2] - rect[0] - 300
    sz = min(size, min(fit_size(l, size, maxw, 'serif_i') for l in lines))
    sz = max(sz, K.Q_MIN)
    n = len(lines)
    y0 = 470 - (n - 1) * sz * 0.65
    sk.at(T0 + LEAD)
    for k, l in enumerate(lines):
        _text(sk, l, 960, y0 + k * sz * 1.3, size=sz, font='serif_i', dur=max(0.6, 0.04 * len(l)))
    yr = min(y0 + n * sz * 1.3 + 110, 860)
    _text(sk, ref, rect[2] - 150, yr, size=40, font='serif', anchor='rm')
    accent_rule(sk, rect[2] - 150 - 60, yr + 40, w=110, dur=0.3)
    if note:
        _text(sk, note, rect[2] - 150, yr + 90, size=36, font='serif_i', anchor='rm', a=0.9)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(lines_y=[y0 + k * sz * 1.3 for k in range(n)], size=sz)


def name_card(sk, rows, t0=0.0, dur=3.0, rect=None, title=None, card=True):
    """names in capitals (Breasted's spellings) each with a one-line italic gloss: rows [(NAME, gloss)], one to six.
    rect: the panel (default: a full card); title: a small capitals line above (e.g. 'MEDINET HABU, YEAR 8').
    Names are lettered in turn, each gloss straight after its name."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    r = rect or K.CARD_RECT
    if card:
        bz_frame(sk, r, T0, dur * 0.25)
    x0, y0, x1, y1 = r
    n = len(rows)
    rh = min(130, (y1 - y0 - 260) / max(1, n))
    yc = (y0 + y1) / 2 + (30 if title else 0)
    ytop = yc - (n - 1) * rh / 2
    nsz = min(76, max(48, int(rh * 0.55)))
    names_w = max(tw(nm.upper(), nsz, 'serif', nsz * 0.14) for nm, _ in rows)
    gsz = 44
    gw = max(tw(g, gsz, 'serif_i') for _, g in rows)
    total = names_w + 70 + gw
    xa = (x0 + x1) / 2 - total / 2
    sk.at(T0 + LEAD)
    if title:
        label(sk, title, (x0 + x1) / 2, ytop - rh * 0.9 - 10, size=40)
    per = dur * 0.7 / max(1, n)
    for k, (nm, gl) in enumerate(rows):
        y = ytop + k * rh
        sk.at(T0 + LEAD + k * per)
        _text(sk, nm.upper(), xa, y, size=nsz, anchor='lm', track=nsz * 0.14, dur=0.4)
        sk.at(T0 + LEAD + k * per + 0.3)
        _text(sk, gl, xa + names_w + 70, y + 4, size=gsz, font='serif_i', anchor='lm')
    sk.at(T0 + dur * 0.8)
    accent_rule(sk, (x0 + x1) / 2, ytop + n * rh - rh * 0.3, w=110, dur=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(rows_y=[ytop + k * rh for k in range(n)], name_x=xa, gloss_x=xa + names_w + 70)


def end_card(sk, t0=0.0, dur=3.0, rect=END_RECT, layer=90):
    """the end card panel on the right over the last picture (the board with the Troy pin): 'Lost Worlds', the
    verdigris rule, 'Next in Lost Worlds:' / 'Troy: was there a real Trojan War?', 'SUBSCRIBE FOR MORE'. The lower
    right stays clear for YouTube's end-screen elements. Returns {'panel', 'clear'}"""
    _side(sk)
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    L0 = sk.layer
    sk.on(layer)
    x0, y0, x1, y1 = rect
    P = _rect(x0 - 30, y0 - 30, x1 + 30, y1 + 30)
    add_paper(sk, P, T0, 0.3, L=layer, off=(7, 11))
    sk.on(layer + 0.1)
    bz_frame(sk, (x0 - 30, y0 - 30, x1 + 30, y1 + 30), T0, dur * 0.4)
    cx = (x0 + x1) / 2
    sk.at(T0 + LEAD)
    _text(sk, 'Lost Worlds', cx, y0 + 90, size=84, dur=0.8)
    accent_rule(sk, cx, y0 + 150, w=100, dur=0.3)
    _text(sk, 'Next in Lost Worlds:', cx, y0 + 215, size=44, font='serif_i')
    l2 = 'Troy: was there a real Trojan War?'
    _text(sk, l2, cx, y0 + 272, size=fit_size(l2, 50, x1 - x0 - 60, 'serif_i'), font='serif_i')
    sk.at(T0 + min(dur * 0.5, 1.4))
    label(sk, 'Subscribe for more', cx, y1 - 50, size=40)
    sk.on(L0)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(panel=rect, clear=(1090, 600, 1840, 1030))

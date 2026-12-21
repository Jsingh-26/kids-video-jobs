"""Lost Worlds film 2 (The Bronze Age Collapse): chapter 1 = FILE 1: THE VICTIM (p6-p15).
The file card at TM.card_start(6); the chapter's pictures from TM.card_end(6); the last shot runs to FILE 2's card.
Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.

Shots (plan numbers in brackets)
  101 p6  (012) the merchant ship alive under its square sail on a calm sea off a mountain coast; drift alongside.
  102 p6  (013) 'Off the south coast of Turkey': the squall: the sky darkens, rain, the ship pitches and its sail
          flogs; caption 'off southern Turkey, about 1320 BCE'.
  103 p6  (014) 'a merchant ship went down': under the sea the hull sinks past the light to a slope of sand and rock,
          bubbles rising, silt puffing up as it lands; caption 'about 50 m deep'.
  104 p7  (015) 'A sponge diver': 3,300 years later, the wreck site; a diver's silhouette (fins, mask, air hose) swims
          down and reaches with a softly bent arm toward the copper ingots; '1982'.
  105 p7  (016) 'It is called the Uluburun wreck': the excavation: string grid lines laid over the site, two divers
          lifting finds into a basket; THE ULUBURUN WRECK; exhibit TAG B tied to an ingot; crane up.
  106 p8  (017+018) 'In its hold lay': the ship in cutaway; the copper slabs ink in course by course on 'copper', an
          inset shows one slab from above on 'stretched ox-hides', the tin ingots on 'tin'; labels on their words.
  107 p8  (019) 'Melt them together': nine copper squares and one tin square (9 + 1), copper and tin melt into one glowing
          lump that draws out into a bronze blade; on 'thousands of swords' the blades multiply across the paper.
  108 p9  (020) 'Copper could be found in many places': the wide map card pinned to the cork: copper ingot marks bloom
          at five copper sources; a legend: copper (many) / tin (rare).
  109 p9  'When scientists traced this ship's tin': one tin ingot large; a magnifier passes over it; 'tin isotopes:
          study of 2022'.
  110 p9  (021) 'about two thirds': the Taurus line (thick) from Kestel to the wreck; then the camera pulls back as a long
          thin line runs in from Central Asia, off the edge of the map across a strip of paper pinned beside it,
          kilometre marks ticking past; labels 'about 2/3 Taurus Mountains', 'about 1/3 Central Asia'.
  111 p10 (023) 'Packed around the metal': back in the cutaway the rest of the cargo inks in on its words: glass,
          ebony, ivory, jars of resin, each labelled.
  112 p10 (024) 'and a small gold scarab': the scarab large, turning; it flips to its base where a name-ring is drawn;
          'gold scarab: name of Nefertiti'.
  113 p10 (025) 'One count finds goods': board.trade_routes on the wide map: seven lines draw back to the wreck;
          'goods from at least 7 lands'.
  114 p11 (026) 'Now pull back to the map': EGYPT and HATTI wash in on their names.
  115 p11 (026) 'the palaces of Mycenaean Greece': MYCENAE, ASSYRIA, BABYLON wash in on their names.
  116 p11 (027) 'And in the sea between them': Cyprus washes copper-green, an ingot mark stamps on it,
          'CYPRUS = ALASHIYA' on 'Alashiya'.
  117 p12 (028) 'On the Syrian coast': Ugarit harbour, porters with jars and ingots walking the mole; UGARIT.
  118 p12 (029) 'The great kings wrote': a clay letter (cuneiform tablet) inks in on clay; 'Akkadian, in cuneiform'
          on 'one shared diplomatic language'; a second letter answers it; 'my brother' on 'brother'.
  119 p13 (030) 'Inside every palace': the storeroom, ranks of tall jars; a scribe seated on his stool, pressing signs.
  120 p13 (031) 'sheep': a tablet close: the stylus presses a sign for each thing as it is named (sheep, wool, oil,
          bronze, rations), a tally beside each, labels.
  121 p13 (032) 'In Greece they wrote': a Linear B tablet fills the frame; LINEAR B; pencil ticks count its lines;
          'palace accounts'.
  122 p14 (033) 'So this was not a scatter': the powers as separate gear wheels, still; on 'one great machine' they
          slide together, drive belts loop between them and the whole machine turns.
  123 p14 (034) 'and every owner needed parts': along the belts to the thinnest, TIN, running in from a far wheel.
  124 p15 (035) 'Hold on to that': the case board: SUSPECT FOUR's cargo knot re-inks in verdigris and its card jolts.
  125 p15 (036) 'A little more than a century': the machine slows and grinds to a stop on 'stop'; an ember catches at
          the paper's edge on 'the fires began' and burns through.

Helpers (prefixed ch1_): ch1_wide_map (the wide map card, 18-47.5 E, pinned to the cork), ch1_ll (lon/lat -> world),
ch1_label (a map label on a paper halo), ch1_cutaway (the wreck cutaway with its cargo groups re-timeable),
ch1_diver_items (a diver silhouette), ch1_aff (affine transform of dynamic items), ch1_machine_items (the machine of
the powers: gears, belts, labels), ch1_sign (the counted things: sheep, wool, oil, bronze, rations), ch1_seabed (the
water and slope for the sinking), ch1_title_hud (a heading in spaced capitals on a paper band).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, quad, bez, GLOW
import myth
from myth import Shot, env, ss
import cards as K
import board as B
import sets_ba as SB
import sets as S0
import props_ba as PB
import cast_ba as CB
import geo_emed as GEO
from pal import CREAMW, GOLDW, SEA, SKYW, OLIVE, STONE, UMBERW, DARK, ASH, OCHRE, LINEN, WOOD, BRONZE, TERRA
from ch0 import (ch0_keys, ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_cap, ch0_full_board, _pre_all,
                 NAME_ROW_Y)

WATER = (120, 146, 138)
DEEP = (78, 98, 96)
SANDW = (214, 196, 150)
COPPER_W = (184, 112, 72)
TIN_W = (124, 122, 120)
VERD_W = (62, 138, 120)
EMBER_W = (222, 128, 66)


# =================================================================== small helpers
def ch1_aff(items, M, c=(0.0, 0.0), t=(0.0, 0.0)):
    """dynamic items through a 2x2 matrix M about c, then moved by t (lettering is moved, not skewed)"""
    M = np.asarray(M, float)
    c = np.asarray(c, float)
    t = np.asarray(t, float)
    sc = abs(np.linalg.det(M)) ** 0.5
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1])
            q = M @ (np.array([p['x'], p['y']]) - c) + c + t
            p['x'], p['y'] = float(q[0]), float(q[1])
            out.append(('t', p) + tuple(it[2:]))
            continue
        P = (np.asarray(it[1], float) - c) @ M.T + c + t
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], P, it[2] * max(0.35, sc) ** 0.5) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def ch1_clamp(cam, box=(-30, -30, 1950, 1110)):
    """a camera (function of u) kept so the frame never shows past box (x0, y0, x1, y1) in world px"""
    def c(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        hw, hh = 960 / z, 540 / z
        x0, y0, x1, y1 = box
        cx = min(max(cx, x0 + hw), x1 - hw) if x1 - x0 > 2 * hw else (x0 + x1) / 2
        cy = min(max(cy, y0 + hh), y1 - hh) if y1 - y0 > 2 * hh else (y0 + y1) / 2
        return (float(z), float(cx), float(cy))
    return c


def ch1_timed(items, t, d):
    """dynamic items -> timed sketch items (appear from t over d)"""
    out = []
    for it in items:
        if it[0] == 't':
            out.append(('t', it[1], it[2], it[4], t, d))
        else:
            out.append(tuple(it) + (t, d))
    return out


def ch1_title_hud(txt, t0, y=118, size=56, sub=None):
    """hud items: a heading in spaced capitals on a soft paper band across the top"""
    def fn(sk):
        trk = size * 0.16
        wq = K.tw(txt, size, 'serif', trk)
        h = size * (2.5 if sub else 1.6)
        P = K._rrect(960 - wq / 2 - 60, y - size * 0.95, 960 + wq / 2 + 60, y - size * 0.95 + h, 20, 6)
        sk.items.append(('f', P, 1.0, sk.layer - 0.5, t0 - 0.1, 0.3))
        sk.items.append(('w', P, CREAMW, 0.6, sk.layer - 0.4, t0 - 0.1, 0.3))
        sk.at(t0)
        K._text(sk, txt + '\u2003', 960 - wq / 2, y, size=size, anchor='lm', track=trk, dur=0.4)
        if sub:
            sk.at(t0 + 0.3)
            K._text(sk, sub + '\u2003', 960, y + size * 0.95, size=40, font='serif_i', dur=0.3)
    return ch0_hud(fn)


def ch1_label(sk, txt, x, y, size=40, caps=True, t=None, anchor='mm', a=1.0, font=None, dur=0.15):
    """a map label on a paper halo (capitals spaced, or italic)"""
    if t is not None:
        sk.at(t)
    font = font or ('serif' if caps else 'serif_i')
    trk = size * 0.14 if caps else 0.0
    K._halo(sk, txt, x, y, size, font, anchor, trk)
    K._text(sk, txt, x, y, size=size, font=font, anchor=anchor, track=trk, a=a, dur=dur)


# =================================================================== the wide map card
WPROJ = B.Proj((18.0, 47.5), (29.4, 41.6), (150, 130, 1770, 950))
WCARD = (52, 40, 1868, 1040)


def ch1_ll(lon, lat):
    return WPROJ(lon, lat)


def _ext_ring(R):
    """a land ring with its artificial east edge (42 E) pushed out past the panel (Mesopotamia is all land here)"""
    return [(47.8 if abs(lon - GEO.EMED_BOX[2]) < 1e-6 else lon, lat) for lon, lat in R]


RIVERS = [
    [(39.4, 38.9), (38.7, 37.9), (38.05, 36.95), (38.3, 36.1), (39.4, 35.6), (40.5, 34.9), (41.5, 34.45), (42.6, 33.9),
     (43.7, 33.3), (44.4, 32.5), (45.3, 31.9), (46.3, 31.1), (47.6, 30.95)],      # Euphrates
    [(40.2, 38.2), (41.1, 37.7), (42.1, 37.25), (43.1, 36.35), (43.3, 35.4), (43.8, 34.4), (44.45, 33.35),
     (45.4, 32.45), (46.6, 31.4), (47.6, 30.95)],                                   # Tigris
]


def ch1_wide_map(sk, t0=0.0, dur=3.0, pre=False):
    """THE WIDE MAP CARD: a paper card pinned to the cork at its corners, inked with the eastern Mediterranean and
    Mesopotamia (18-47.5 E, 29.4-41.6 N): coast (Natural Earth), Nile, Euphrates and Tigris, land wash, sea lines.
    Layers 1-3; renders through BoardShot. Returns {'P', 'panel', 'xy'}"""
    B._side(sk)
    sk.cork = True
    m0 = B._mark(sk)
    rng = np.random.default_rng(41)
    L0 = sk.layer
    sk.on(1)
    sheet = B._sheet_poly(WCARD, rng, 1.0)
    B.add_paper(sk, sheet, t0, 0.3, L=1.0, off=(8, 12))
    for (cx, cy) in ((WCARD[0] + 24, WCARD[1] + 24), (WCARD[2] - 24, WCARD[1] + 24), (WCARD[0] + 24, WCARD[3] - 24),
                     (WCARD[2] - 24, WCARD[3] - 24)):
        B._pin_sprite(sk, cx, cy, t0 + 0.15, kind='brass', s=0.8)
    pr = WPROJ
    panel = pr.panel
    sk.on(2)
    rings, pieces = B._land_pieces(pr, panel)
    ext = [pr.P(_ext_ring(R)) for R in GEO.EMED]
    pieces.sort(key=lambda p: p[0][:, 1].min())
    totlen = sum(ink2.plen(Q) for Q, _ in pieces) or 1
    t = t0 + 0.3
    for Q, ww in pieces:
        d = dur * 0.45 * ink2.plen(Q) / totlen
        sk.items.append(('s', sk.wobble(Q, 0.3), ww * 1.1, 0.92, sk.layer, t, max(0.03, d)))
        t += d * 0.9
    for Q in B._nile(pr):
        sk.items.append(('s', sk.wobble(Q, 0.3), 1.8, 0.85, sk.layer, t0 + dur * 0.5, 0.3))
    for R in RIVERS:
        sk.items.append(('s', sk.wobble(smooth(*[pr(*p) for p in R]), 0.4), 1.6, 0.7, sk.layer, t0 + dur * 0.55, 0.5))
    for Q in ext:
        C = K._clip_poly_rect(Q, panel)
        if C is not None:
            sk.items.append(('w', C, (206, 172, 112), 0.2, sk.layer, t0 + dur * 0.5, dur * 0.25))
    for Q in K._sea_lines(ext, panel, rng, sp=12.0, gap=7.0):
        sk.items.append(('s', sk.wobble(Q, 0.25), 1.0, 0.26, sk.layer, t0 + dur * 0.6, 0.12))
    sk.items.append(('s', sk.wobble(K._close(K._rect(*panel)), 0.25), 1.5, 0.8, sk.layer, t0 + 0.1, dur * 0.12))
    sk.on(L0)
    if pre:
        B._make_pre(sk, m0)
    else:
        K._fit(sk, m0[0], t0, dur, stretch=False)
    return dict(P=pr, proj=pr, panel=panel, xy=ch1_ll, pts={k: B.pin_xy(k, pr) for k in B.PINS}, land=rings,
                handle=B._handle(sk, m0))


ULU = ch1_ll(*B.PLACES['uluburun'])


def ch1_wreck_mark(sk, t, s=1.0, label=True):
    wx, wy = ULU
    sk.on(5)
    sk.at(t)
    sk.add(seg((wx - 11 * s, wy - 11 * s), (wx + 11 * s, wy + 11 * s)), w=3.2, dur=0.08)
    sk.add(seg((wx - 11 * s, wy + 11 * s), (wx + 11 * s, wy - 11 * s)), w=3.2, dur=0.08)
    sk.add(ell(wx, wy, 19 * s, 19 * s, 0, 8), w=1.6, a=0.9, dur=0.15)
    if label:
        ch1_label(sk, 'ULUBURUN', wx - 10, wy - 46 * s, size=int(36 * s))


# the powers of p11: (name, wash polygon in lon/lat or ellipse, colour, label (lon, lat))
def _blob(lon, lat, rx, ry, rng, n=16, ang=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + rng.uniform(-0.12, 0.12)
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        ca, sa = math.cos(ang), math.sin(ang)
        pts.append(ch1_ll(lon + x * ca - y * sa, lat + x * sa + y * ca))
    return np.array(pts)


def ch1_powers():
    rng = np.random.default_rng(12)
    nile = [ch1_ll(*p) for p in [(31.0, 29.4), (30.85, 30.1), (30.15, 31.0), (29.9, 31.35), (31.0, 31.6), (32.4, 31.3),
                                 (31.9, 30.6), (31.4, 30.0), (31.6, 29.4)]]
    return {
        'egypt': (np.array(nile), (196, 160, 92), 'EGYPT', (28.7, 30.2)),
        'hatti': (_blob(33.6, 39.3, 3.6, 1.5, rng, ang=-0.12), (172, 128, 96), 'HATTI', (33.4, 39.6)),
        'mycenae': (_blob(22.6, 38.1, 1.35, 1.25, rng), (150, 150, 112), 'MYCENAE', (21.2, 36.35)),
        'assyria': (_blob(43.3, 36.0, 1.8, 1.0, rng, ang=0.3), (170, 140, 104), 'ASSYRIA', (43.6, 37.3)),
        'babylon': (_blob(44.7, 32.4, 1.7, 1.0, rng, ang=0.5), (190, 156, 102), 'BABYLON', (44.9, 31.0)),
    }


def ch1_power(sk, key, t, pre=False):
    P, col, name, (lo, la) = ch1_powers()[key]
    i0 = len(sk.items)
    sk.on(3)
    sk.items.append(('w', P, col, 0.55, sk.layer, t, 0.8))
    sk.items.append(('s', sk.wobble(np.vstack([P, P[:1]]), 0.6), 1.3, 0.45, sk.layer, t + 0.1, 0.6))
    sk.on(5)
    x, y = ch1_ll(lo, la)
    ch1_label(sk, name, x, y, size=46, t=t + 0.05)
    if pre:
        for k in range(i0, len(sk.items)):
            sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)


def ch1_cyprus_ring():
    rings = [WPROJ.P(R) for R in GEO.EMED]
    cx, cy = ch1_ll(33.2, 35.05)
    best = min(rings, key=lambda Q: np.hypot(Q[:, 0].mean() - cx, Q[:, 1].mean() - cy))
    return best


# =================================================================== the sea, the squall, the sinking
SEA_Y = 560


def ch1_seascape(sk, t0=0.0, dur=1.2, pre=False, dark=False):
    """open sea off a mountain coast: sky, a far coast of Lycian mountains, the sea with dashes (world 3000 wide)"""
    i0 = len(sk.items)
    sk.at(t0)
    sk.on(0)
    S0.wash(sk, S0.rect(-600, -100, 3600, SEA_Y), SKYW, 0.42)
    sk.on(1)
    S0.ridge(sk, [(-600, SEA_Y - 40), (-200, SEA_Y - 120), (200, SEA_Y - 70), (600, SEA_Y - 160), (1000, SEA_Y - 90),
                  (1500, SEA_Y - 140), (2000, SEA_Y - 60), (2600, SEA_Y - 110), (3600, SEA_Y - 50)],
             col=OLIVE, wa=0.24, w=2.0, base=SEA_Y + 2, shade=0.15, a=0.5)
    sk.on(2)
    S0.sea(sk, -600, 3600, SEA_Y, 1180, a=0.8, wa=0.3)
    sk.on(0.5)
    S0.soft_band(sk, -600, 3600, SEA_Y + 200, 1180, (110, 128, 120), 0.2, n=3, amp=12, seed=3)
    if pre:
        for k in range(i0, len(sk.items)):
            sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    else:
        K._fit(sk, i0, t0, dur, stretch=False)


class ch1_ShipCache:
    """ship items cached by quantised (u, sail): the bob and wake update ~12 times a second"""

    def __init__(self, kind='merchant', q=12.0, **kw):
        self.kind, self.q, self.kw = kind, q, kw
        self._c = {}

    def items(self, u, x, y, s, f=1, speed=0.0, bob=1.0, wake=1.0, L=60, **kw):
        uq = round(u * self.q) / self.q
        key = (uq, round(x, 0), round(y, 0), round(bob, 2), tuple(sorted((k, round(v, 2)) for k, v in kw.items())))
        if key not in self._c:
            if len(self._c) > 300:
                self._c.clear()
            kk = dict(self.kw)
            kk.update(kw)
            its, an = PB.ship_items(self.kind, x, y, s, f, uq, L, bob=bob, wake=wake, speed=speed, **kk)
            self._c[key] = its
        return self._c[key]


def d101_ship(TM):
    def draw(S):
        sk = S.sk
        ch1_seascape(sk, 0.0, 0.6)
        ship = ch1_ShipCache('merchant')
        v = 22.0
        x0 = 800

        def dyn(u):
            out = S0.sea_glints(-600, 3600, SEA_Y, 1100, u, 2.6, a=0.35)
            out += ship.items(u, x0 + v * u, 760, 1.15, 1, bob=1.0, wake=1.0, L=60, sail=1.0)
            for j, (gx, gy, sp) in enumerate(((600, 250, 34), (760, 210, 28), (1500, 300, 40))):
                x = gx + sp * u
                y = gy + 12 * math.sin(u * 0.9 + j)
                f = 9 * (0.8 + 0.4 * abs(math.sin(u * 3.2 + j * 1.7)))
                out.append(('s', smooth((x - 22, y - f * 0.4), (x - 10, y - f), (x, y)), 2.0, 0.8, 30))
                out.append(('s', smooth((x, y), (x + 10, y - f), (x + 22, y - f * 0.4)), 2.0, 0.8, 30))
            return out
        S.dyn = dyn
        S.cam = ch0_keys([(0.0, (1.2, x0 + 60, 590)), (S.dur, (1.28, x0 + v * S.dur + 140, 600))])
        S.night = 0.0
    return draw


def ch1_rain(u, x0, x1, y0, y1, n=110, a=0.35, L=90, seed=4):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = (rng.uniform(y0, y1) + u * 900 + i * 37) % (y1 - y0) + y0
        x = x - (y - y0) * 0.25
        ln_ = rng.uniform(26, 50)
        out.append(('s', np.array([(x, y), (x - ln_ * 0.25, y + ln_)]), 1.2, a * rng.uniform(0.5, 1.0), L))
    return out


def d102_squall(TM):
    def draw(S):
        sk = S.sk
        ch1_seascape(sk, pre=True)
        ship = ch1_ShipCache('merchant', q=16.0)
        t_bce = S.t(TM.w(6, 'in about thirteen'))
        cap = ch0_cap('off southern Turkey, about 1320 BCE', t_bce - 0.1)
        x0 = 800 + 22 * 7.6

        def dyn(u):
            k = ss(u / 1.6)
            out = [('w', S0.rect(-600, -100, 3600, SEA_Y + 30), (96, 92, 88), 0.42 * k, 0.2),
                   ('w', S0.rect(-600, SEA_Y, 3600, 1200), (90, 104, 100), 0.3 * k, 2.2)]
            # heavy swell: long dark wave lines rolling under the ship
            for j in range(9):
                yy = SEA_Y + 40 + j * 62
                amp = (6 + j * 2.5) * k
                ph = u * 1.3 + j * 0.8
                xs = np.linspace(-600, 3600, 120)
                out.append(('s', np.stack([xs, yy + amp * np.sin(xs / (180 + j * 30) + ph)], 1), 1.4 + 0.15 * j,
                            0.45 * k, 2.4))
            sail = 0.78 + 0.18 * math.sin(u * 5.3) * k
            out += ship.items(u, x0 + 14 * u, 770, 1.15, 1, bob=1.0 + 2.6 * k, wake=0.6, L=60, sail=round(sail, 2))
            out += ch1_rain(u, -200, 2600, -200, 1200, a=0.3 * k)
            return out
        S.cam = ch0_keys([(0.0, (1.25, x0 + 120, 560)), (S.dur, (1.38, x0 + 140, 650))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = lambda u: 0.12 * ss(u / 1.6)
    return draw


SB_Y = 2050      # the sea floor under the sinking ship (world)


def ch1_seabed_slope(x):
    return SB_Y + 0.12 * (x - 960) + 30 * math.sin(x / 260)


def ch1_underwater(sk, pre=True):
    """the water column from the surface (y 0) down to a sand-and-rock slope at SB_Y, light rays from above"""
    i0 = len(sk.items)
    sk.at(-1)
    sk.on(0)
    S0.wash(sk, S0.rect(-400, -200, 2400, 2700), SEA, 0.38)
    for k in range(6):
        y0 = 300 + k * 380
        S0.wash(sk, S0.rect(-400, y0, 2400, 2700), (92, 116, 112), 0.13, k=k % 3)
    sk.on(0.5)
    S0.ln(sk, ink2.wave(-400, 2400, 40, 5, 170), w=1.6, a=0.55)
    S0.ln(sk, ink2.wave(-400, 2400, 54, 4, 120, 1.0), w=1.0, a=0.35)
    S0.wash(sk, S0.rect(-400, -200, 2400, 40), CREAMW, 0.5)
    for k in range(6):
        x = -200 + k * 420
        S0.ln(sk, seg((x + 40, 70), (x + 360, 1400)), w=1.0, a=0.16)
    sk.on(1)
    xs = np.linspace(-400, 2400, 60)
    slope = np.stack([xs, [ch1_seabed_slope(x) for x in xs]], 1)
    Sp = np.vstack([slope, [(2400, 2800), (-400, 2800)]])
    sk.occ(Sp)
    S0.pen(sk, slope, 2.6)
    S0.wash(sk, Sp, SANDW, 0.5)
    S0.wash(sk, Sp, WATER, 0.25, k=1)
    rng = np.random.default_rng(6)
    for k in range(16):
        x = rng.uniform(-300, 2300)
        r = rng.uniform(24, 80)
        Rk = arc(x, ch1_seabed_slope(x) + 12, r, r * 0.55, 180, 360, 12)
        sk.occ(np.vstack([Rk, Rk[:1]]))
        S0.ln(sk, Rk, w=1.8, a=0.85)
        S0.wash(sk, np.vstack([Rk, Rk[:1]]), (200, 190, 168), 0.45, k=2)
    if pre:
        for k in range(i0, len(sk.items)):
            sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)


def d103_sink(TM):
    def draw(S):
        sk = S.sk
        ch1_underwater(sk)
        t_down = S.t(TM.w(6, 'went down'))
        t_fifty = S.t(TM.w(6, 'fifty metres'))
        cap = ch0_cap('about 50 m deep', t_fifty - 0.1)
        land = S.dur - 1.4
        x_land = 1000
        y_land = ch1_seabed_slope(x_land) - 22
        hull_cache = {}

        def hull_y(u):
            return 330 + (y_land - 330) * ss(min(1.0, u / land)) ** 0.9

        def hull(u):
            uq = round(u * 12) / 12
            if uq not in hull_cache:
                k = min(1.0, uq / land)
                y = hull_y(uq)
                ang = 2 + 9 * ss(k) + (0.8 * math.sin(uq * 1.7) if k < 1 else 0)
                its = PB.items('ship', x_land - 60 * (1 - k), y, 0.95, ang, 60, 1, kind='merchant', sail=0.0, crew=False)
                hull_cache[uq] = its
            return hull_cache[uq]
        rng = np.random.default_rng(3)
        bub = [(rng.uniform(-260, 260), rng.uniform(0, 3), rng.uniform(3, 8)) for _ in range(26)]

        def bubbles(u):
            out = []
            y = hull_y(u)
            for dx, ph, r in bub:
                v = (u * 0.9 + ph) % 3.0
                if u < 0.3:
                    continue
                by = y - 80 - v * 260
                bx = x_land + dx + 14 * math.sin(v * 3 + ph)
                a = 0.6 * (1 - v / 3.0)
                out.append(('p', ellpoly(bx, by, r, r, 10), 1.6, a, 70))
            return out

        def silt(u):
            if u < land - 0.1:
                return []
            k = min(1.0, (u - land + 0.1) / 1.3)
            out = []
            for j, dx in enumerate((-340, -160, 40, 220, 380)):
                r = (60 + 140 * k) * (0.8 + 0.1 * j % 3)
                out.append(('w', ellpoly(x_land + dx, y_land + 20 - 40 * k, r, r * 0.45, 18), SANDW, 0.5 * (1 - 0.5 * k), 75))
            return out
        S.cam = lambda u: (1.0, 980.0, float(max(540.0, min(hull_y(u) - 60, y_land - 120))))
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: hull(u) + bubbles(u) + silt(u) + hud(u)
        S.night = 0.05
    return draw


# =================================================================== the diver, the excavation
def ch1_diver_items(x, y, s=1.0, ang=0.0, kick=0.0, reach=0.0, L=70, a=0.92, hose=True):
    """a diver's silhouette swimming head-down to the right (fins, mask, a softly bent reaching arm, an air hose):
    (x, y) the hips; ang tilts the body (degrees, + head down); kick 0..1 the fin beat; reach 0..1 the near arm"""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    th = math.radians(20 + ang)
    d = np.array([math.cos(th), math.sin(th)])     # hips -> head
    n = np.array([-d[1], d[0]])
    P = lambda a_, b_: np.array([x, y]) + s * (d * a_ + n * b_)
    parts = []
    parts.append(LineString([P(0, 0), P(70, -4), P(118, 0)]).buffer(27 * s, cap_style=1))       # torso
    parts.append(Point(*P(158, -2)).buffer(23 * s))                                             # head
    sw = math.sin(kick * 2 * math.pi)
    for side, off in ((1, 0.0), (-1, 0.5)):
        k2 = math.sin((kick + off) * 2 * math.pi)
        knee = P(-70, side * 14 + 10 * k2)
        foot = P(-128, side * 4 + 34 * k2 + 18)
        parts.append(LineString([P(-6, side * 10), knee, foot]).buffer(10 * s, cap_style=1))
        tip = foot + s * (-d * 52 + n * (10 + 22 * k2))
        fin = np.array([foot + s * (n * 11 + d * 4), tip + s * n * 13, tip - s * n * 11, foot - s * (n * 9 - d * 4)])
        from shapely.geometry import Polygon
        parts.append(Polygon(fin))
    # the far arm tucked, the near arm reaching forward with a soft bend at the elbow
    parts.append(LineString([P(110, 18), P(70, 46), P(100, 70)]).buffer(10 * s, cap_style=1))
    r = reach
    sh = P(112, -20)
    elbow = P(150 + 30 * r, -48 - 14 * r)
    hand = P(150 + 110 * r, -40 - 24 * r) if r > 0 else P(120, -70)
    parts.append(LineString([sh, elbow, hand]).buffer(10 * s, cap_style=1))
    parts.append(Point(*hand).buffer(12 * s))
    g = unary_union(parts).simplify(1.2)
    geoms = getattr(g, 'geoms', [g])
    out = []
    for G in geoms:
        Q = np.array(G.exterior.coords)
        out.append(('f', Q, 1.0, L))
        out.append(('w', Q, (64, 58, 54), 0.85 * a, L))
        out.append(('s', Q, 2.0 * s ** 0.5, 0.9 * a, L + 0.1))
    # the mask: a pale glint on the head
    mx, my = P(170, -14)
    out.append(('p', ellpoly(mx, my, 8 * s, 6 * s, 10), 2.0, 0.7 * a, L + 0.2))
    if hose:
        hx, hy = P(90, 24)
        out.append(('s', smooth((hx, hy), (hx - 60 * s, hy - 200 * s), (hx + 40 * s, hy - 520 * s), (hx + 10 * s, hy - 1400 * s)),
                    1.6, 0.55 * a, L - 0.5))
    return out


def d104_diver(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_wreck(sk, 'seabed', pre=True)
        cx, cy = A['copper']
        t_82 = S.t(TM.w(7, 'nineteen eighty-two'))
        cap = ch0_cap('1982', t_82 - 0.1, size=52)
        tr = cx - 210, cy - 120

        def diver(u):
            k = ss(min(1.0, u / (S.dur - 0.9)))
            x = tr[0] - 520 * (1 - k)
            y = tr[1] - 420 * (1 - k)
            rch = ss(max(0.0, (u - (S.dur - 1.9)) / 1.4))
            return ch1_diver_items(x, y, 1.0, ang=18 * (1 - k) + 6, kick=(u * 0.9) % 1.0, reach=rch)
        S.cam = ch1_clamp(ch0_keys([(0.0, (1.35, tr[0] - 360, tr[1] - 260)), (S.dur, (1.75, tr[0] + 120, tr[1] - 20))]))
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: diver(u) + hud(u)
        S.night = 0.0
    return draw


def d105_excavation(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_wreck(sk, 'seabed', pre=True)
        sl = A['ground']
        t_ulu = S.t(TM.w(7, 'Uluburun'))
        t_called = S.t(TM.w(7, 'It is called'))
        # the excavation grid: string lines laid over the site, square by square
        sk.on(30)
        sk.at(0.1)
        gx = np.arange(520, 1520, 120)
        for i, x in enumerate(gx):
            sk.add(seg((x, sl(x) - 60), (x, sl(x) + 150)), w=1.4, a=0.6, wob=0.2, dur=0.12, adv=0.6)
        for j in range(4):
            P = np.array([(x, sl(x) - 40 + j * 55) for x in np.linspace(500, 1540, 30)])
            sk.add(P, w=1.4, a=0.6, wob=0.2, dur=0.25, adv=0.6)
        cx, cy = A['copper']
        B.tag(sk, 'B', cx + 150, cy - 140, t0=t_ulu + 0.2, tie=(cx + 60, cy + 2), s=1.0)
        title = ch1_title_hud('THE ULUBURUN WRECK', t_ulu - 0.05, y=120, sub='off southern Turkey')

        def divers(u):
            out = []
            out += ch1_diver_items(760 + 18 * u, 560 + 10 * math.sin(u * 0.8), 0.6, ang=-12, kick=(u * 0.8) % 1, reach=0.4,
                                   L=72)
            x2, y2 = 1300 - 10 * u, 430 + 8 * math.sin(u * 0.7 + 1)
            out += ch1_diver_items(x2, y2, 0.55, ang=-40, kick=(u * 0.7 + 0.3) % 1, reach=0.0, L=73)
            # the lifting basket on a line
            bx, by = 1060, 300 + 34 * u
            out.append(('s', seg((bx, -100), (bx, by - 30)), 1.4, 0.6, 71))
            Bk = np.array([(bx - 34, by - 30), (bx + 34, by - 30), (bx + 26, by + 22), (bx - 26, by + 22)])
            out += [('f', Bk, 1.0, 71), ('w', Bk, (170, 150, 110), 0.55, 71), ('s', np.vstack([Bk, Bk[:1]]), 1.8, 0.9, 71.1)]
            for k in range(3):
                out.append(('s', seg((bx - 26 + k * 4, by - 18 + k * 14), (bx + 26 - k * 4, by - 18 + k * 14)), 1.0, 0.6, 71.1))
            return out
        S.cam = ch0_keys([(0.0, (1.55, cx - 40, cy - 40)), (t_called, (1.5, cx - 20, cy - 70)),
                          (S.dur, (1.04, 960, 520))])
        hud = ch0_hud_dyn(title, S.cam)
        S.dyn = lambda u: divers(u) + hud(u)
        S.night = 0.0
    return draw


# =================================================================== the hold
def ch1_cutaway(sk, pre=True):
    """the wreck cutaway with its cargo groups recorded: returns (an, groups) where groups maps 'copper', 'tin',
    'pithoi', 'jars', 'glass' to lists of item indices (so a shot can hide or re-time each)"""
    rec = {'copper': [], 'pithoi': [], 'jars': []}
    orig = (SB.oxhide_ingot, SB.pithos, SB.canaanite_jar)

    def wrap(fn, key):
        def w(s_, *a, **k):
            i0 = len(sk.items)
            r = fn(s_, *a, **k)
            rec[key].append((i0, len(sk.items)))
            return r
        return w
    SB.oxhide_ingot, SB.pithos, SB.canaanite_jar = wrap(orig[0], 'copper'), wrap(orig[1], 'pithoi'), wrap(orig[2], 'jars')
    try:
        i_start = len(sk.items)
        an = SB.set_wreck(sk, 'cutaway', pre=pre)
    finally:
        SB.oxhide_ingot, SB.pithos, SB.canaanite_jar = orig
    groups = {k: [i for a, b in v for i in range(a, b)] for k, v in rec.items()}
    c_end = rec['copper'][-1][1]
    p_start = rec['pithoi'][0][0]
    groups['tin'] = list(range(c_end, p_start))
    j_end = rec['jars'][-1][1]
    L6 = sk.items[c_end][4] if c_end < len(sk.items) else 6
    glass = []
    for i in range(j_end, len(sk.items)):
        if abs(sk.items[i][-3 if sk.items[i][0] != 't' else -3] - L6) < 1e-6 or sk.items[i][4] == L6:
            glass.append(i)
    groups['glass'] = glass
    return an, groups


def ch1_retime(sk, idx, t, d=None, spread=0.0):
    """items idx appear from t (spread over `spread` s in order); d: each item's own duration (default kept)"""
    n = max(1, len(idx))
    for j, i in enumerate(idx):
        it = sk.items[i]
        dd = it[-1] if d is None else d
        sk.items[i] = it[:-2] + (t + spread * j / n, max(0.02, min(dd, 0.3)))


def ch1_hide(sk, idx):
    for i in idx:
        sk.items[i] = sk.items[i][:-2] + (1e6, 0.0)


def ch1_inset_ingot(t0, x=330, y=270, r=200):
    """hud: a round paper inset with one copper slab seen from above (the stretched ox-hide shape)"""
    its = PB.ingot_copper_items(x, y + 4, s=1.15, L=301)

    def fn(sk):
        C = ellpoly(x, y, r, r * 0.86, 48)
        sk.items.append(('f', C, 1.0, 299, t0, 0.25))
        sk.items.append(('w', C, CREAMW, 0.7, 299.1, t0, 0.25))
        sk.items.append(('s', np.vstack([C, C[:1]]), 2.0, 0.85, 300, t0, 0.3))
        sk.items.extend(ch1_timed(its, t0 + 0.2, 0.5))
        sk.at(t0 + 0.6)
        K._text(sk, 'one slab, from above\u2003', x, y + r * 0.86 + 44, size=38, font='serif_i')
    return ch0_hud(fn)


def d106_hold(TM):
    def draw(S):
        sk = S.sk
        an, G = ch1_cutaway(sk)
        t_cu = S.t(TM.w(8, 'ten tons'))
        t_slab = S.t(TM.w(8, 'flat slabs'))
        t_tin = S.t(TM.w(8, 'a ton of tin'))
        ch1_retime(sk, G['copper'], t_cu - 0.9, spread=1.8)
        ch1_retime(sk, G['tin'], t_tin - 0.2, spread=0.5)
        for k in ('pithoi', 'jars', 'glass'):
            ch1_hide(sk, G[k])
        cx, cy = an['copper']
        tx, ty = an['tin']
        sk.on(80)
        K.margin_note(sk, 'about 10 tons of copper', cx - 120, cy - 250, size=46, t0=t_cu - 0.1, dur=0.3,
                      point=(cx, cy - 120), a=0.95)
        K.margin_note(sk, 'about 1 ton of tin', tx - 230, cy + 190, size=46, t0=t_tin + 0.1, dur=0.3,
                      point=(tx - 10, ty + 14), a=0.95)
        inset = ch1_inset_ingot(t_slab - 0.1)
        S.cam = ch0_keys([(0.0, (1.3, 980, 520)), (t_slab, (1.42, 930, 530)), (t_tin - 0.5, (1.45, 900, 560)),
                          (S.dur, (1.55, 820, 580))])
        hud = ch0_hud_dyn(inset, S.cam)
        S.dyn = lambda u: hud(u) if u < t_tin - 0.3 else ch0_alpha(hud(u), max(0.0, 1 - (u - t_tin + 0.3) / 0.4))
        S.night = 0.0
    return draw


# =================================================================== bronze
def ch1_square(x, y, w, col, L=60, a=1.0):
    P = np.array([(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)])
    return [('f', P, 1.0, L), ('w', P, col, 0.6 * a, L), ('s', np.vstack([P, P[:1]]), 2.2, 0.9 * a, L + 0.1)]


def d107_bronze(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        t_melt = S.t(TM.w(8, 'Melt them'))
        t_nine = S.t(TM.w(8, 'nine parts'))
        t_one = S.t(TM.w(8, 'to one'))
        t_br = S.t(TM.w(8, 'enough bronze'))
        t_thou = S.t(TM.w(8, 'thousands of swords'))
        # the recipe across the top: nine copper squares, one tin square
        y_sq = 230
        sq = [(590 + i * 70, y_sq) for i in range(9)] + [(590 + 8 * 70 + 120, y_sq)]
        for i, (x, y) in enumerate(sq):
            t_in = (0.02 + max(0.0, t_melt - 0.1) * 0.0 + 0.11 * i) if i < 9 else t_one - 0.2
            sk.items.extend(ch1_timed(ch1_square(x, y, 54, COPPER_W if i < 9 else TIN_W, L=60 + 0.01 * i), t_in, 0.2))
        sk.on(80)
        sk.at(0)
        K._text(sk, '+', 590 + 8 * 70 + 62, y_sq, size=52, dur=0.1)
        sk.items[-1] = sk.items[-1][:-2] + (t_one - 0.25, 0.2)
        K._text(sk, '9 parts copper', 590 + 4 * 70, y_sq + 74, size=46, font='serif_i')
        sk.items[-1] = sk.items[-1][:-2] + (t_nine - 0.1, 0.3)
        K._text(sk, '1 part tin', 590 + 8 * 70 + 120, y_sq + 74, size=46, font='serif_i')
        sk.items[-1] = sk.items[-1][:-2] + (t_one - 0.1, 0.3)
        sk.items.append(('t', dict(txt='= bronze', x=960, y=770, size=60, font='serif', anchor='mm', red=False,
                                   track=60 * 0.12), 1.0, 80, t_br, 0.4))
        cx, cy = 960, 600
        k0, k1 = t_melt + 0.8, t_br + 0.9

        def melt(u):
            if u < k0 - 0.4:
                return []
            k = max(0.0, min(1.0, (u - k0) / (k1 - k0)))
            a = min(1.0, (u - k0 + 0.4) / 0.4)
            return ch0_alpha(PB.bronze_items(k, cx, cy, 1.3, L=62), a)

        # the blades multiply out to the frame's edges (below the recipe, around the first blade)
        blades = []
        for r in range(5):
            for c in range(9):
                bx, by = 140 + c * 205 + (r % 2) * 100, 440 + r * 125
                if abs(by - cy) < 110 and abs(bx - cx) < 420:
                    continue
                if abs(by - 770) < 50 and abs(bx - 960) < 200:
                    continue
                blades.append((bx, by, math.hypot(bx - cx, (by - cy) * 1.6)))
        blades.sort(key=lambda b: b[2])
        blade_its = PB.bronze_blade_items(0, 0, 0.42, L=64)

        def many(u):
            if u < t_thou - 0.4:
                return []
            out = []
            for i, (bx, by, dd) in enumerate(blades):
                ti = t_thou - 0.4 + dd / 900.0
                if u < ti:
                    continue
                a = min(1.0, (u - ti) / 0.25)
                out += ch0_alpha(ch0_shift(blade_its, bx, by), a)
            return out
        S.cam = ch0_keys([(0.0, (1.12, 960, 380)), (t_one + 0.4, (1.12, 960, 430)), (t_br, (1.25, 960, 580)),
                          (t_thou - 0.3, (1.22, 960, 560)), (S.dur, (1.0, 960, 540))])
        S.dyn = lambda u: melt(u) + many(u)
        S.night = 0.0
    return draw


# =================================================================== maps: copper, tin, cargo
COPPER_SITES = [(33.0, 34.95), (24.42, 37.40), (35.45, 30.65), (34.95, 29.78), (39.72, 38.25)]   # Cyprus, Kythnos,
#                                                                       Faynan, Timna, Ergani: copper in many places


def d108_copper(TM):
    def draw(S):
        sk = S.sk
        ch1_wide_map(sk, pre=True)
        t_cu = S.t(TM.w(9, 'Copper could'))
        t_many = S.t(TM.w(9, 'many places'))
        t_tin = S.t(TM.w(9, 'but tin'))
        sk.on(5)
        for i, (lo, la) in enumerate(COPPER_SITES):
            x, y = ch1_ll(lo, la)
            sk.at(t_many - 0.5 + 0.22 * i)
            B.ingot_glyph(sk, x, y, s=0.7)
        lx, ly = 300, 880
        sk.on(6)
        Pl = K._rrect(lx - 70, ly - 92, lx + 330, ly + 66, 14, 5)
        sk.items.append(('f', Pl, 1.0, sk.layer, t_cu, 0.2))
        sk.items.append(('s', Pl, 1.4, 0.6, sk.layer, t_cu, 0.3))
        sk.on(6.1)
        sk.at(t_cu + 0.05)
        B.ingot_glyph(sk, lx - 18, ly - 44, s=0.55)
        K._text(sk, 'copper: many sources', lx + 26, ly - 44, size=40, font='serif_i', anchor='lm')
        sk.at(t_tin + 0.1)
        P = smooth((lx - 36, ly + 18), (lx - 18, ly + 8), (lx, ly + 18), (lx - 4, ly + 28), (lx - 32, ly + 28), (lx - 36, ly + 18))
        sk.wash(P, TIN_W, 0.6)
        sk.add(P, w=1.6)
        K._text(sk, 'tin: rare', lx + 26, ly + 20, size=40, font='serif_i', anchor='lm')
        S.cam = ch0_keys([(0.0, (1.05, 960, 540)), (t_tin, (1.12, 900, 560)), (S.dur, (1.2, 760, 640))])
        S.night = 0.0
    return draw


def d109_tin(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        t_tr = S.t(TM.w(9, 'traced'))
        t_22 = S.t(TM.w(9, 'twenty twenty-two'))
        an = PB.ingot_tin(sk, 900, 560, s=2.6, t0=0.0, dur=0.8, layer=40)
        sk.on(80)
        K._text(sk, 'tin isotopes: study of 2022', 960, 880, size=50, font='serif_i')
        sk.items[-1] = sk.items[-1][:-2] + (t_22 - 0.1, 0.3)

        def lens(u):
            if u < t_tr - 0.4:
                return []
            k = ss((u - t_tr + 0.4) / 2.6)
            a = min(1.0, (u - t_tr + 0.4) / 0.3)
            x = 640 + 520 * k
            y = 520 + 40 * math.sin(k * 3)
            C = ellpoly(x, y, 120, 120, 40)
            out = [('w', C, GLOW, 0.0, 90), ('w', C, (250, 244, 230), 0.25 * a, 90), ('s', np.vstack([C, C[:1]]), 5.0, a, 91),
                   ('s', ell(x, y, 108, 108, 200, 0), 1.4, 0.5 * a, 91)]
            h0 = np.array([x + 85, y + 85])
            out.append(('s', np.array([h0, h0 + (110, 110)]), 14.0, a, 91))
            out.append(('p', arc(x, y, 92, 92, 200, 250, 10), 3.0, 0.8 * a, 92))
            return out
        S.cam = ch0_keys([(0.0, (1.0, 940, 560)), (S.dur, (1.12, 960, 580))])
        S.dyn = lens
        S.night = 0.0
    return draw


KESTEL = (34.70, 37.55)
MUSH = (68.4, 39.15)          # Mušiston, Zeravshan valley: about one third of the tin (Powell et al. 2022)
TAURUS_ROUTE = [KESTEL, (34.2, 37.05), (33.2, 36.55), (31.9, 36.45), (30.4, 36.2), (29.85, 36.14)]
ASIA_ROUTE = [MUSH, (64.0, 38.6), (59.0, 37.6), (54.0, 36.6), (50.0, 35.6), (47.0, 35.4), (44.0, 35.6), (41.5, 36.4),
              (38.6, 36.6), (36.6, 36.45), (35.9, 36.3), (34.5, 36.0), (32.2, 36.0), (30.4, 36.1), (29.85, 36.14)]
STRIP = (1890, 170, 3240, 700)


def ch1_km_ticks(P, every_px, n_max=4):
    """points every `every_px` along P measured from its START, with the unit tangent there"""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    out = []
    for k in range(1, n_max + 1):
        s = k * every_px
        if s >= d[-1]:
            break
        i = int(np.searchsorted(d, s))
        a = (s - d[i - 1]) / max(1e-9, d[i] - d[i - 1])
        p = P[i - 1] + (P[i] - P[i - 1]) * a
        tg = P[i] - P[i - 1]
        tg = tg / (np.hypot(*tg) + 1e-9)
        out.append((p, tg, s / d[-1]))
    return out


def d110_routes(TM):
    def draw(S):
        sk = S.sk
        ch1_wide_map(sk, pre=True)
        ch1_wreck_mark(sk, -1.0, label=True)
        for i in range(len(sk.items) - 12, len(sk.items)):
            pass
        t_two = S.t(TM.w(9, 'about two thirds'))
        t_tau = S.t(TM.w(9, 'Taurus Mountains'))
        t_asia = S.t(TM.w(9, 'Central Asia'))
        t_km = S.t(TM.w(9, 'thousands of kilometres'))
        # the extra strip of paper pinned beside the map: the map ran out
        rng = np.random.default_rng(8)
        t_strip = t_two + 0.6
        sk.on(1.2)
        Ps = B._sheet_poly(STRIP, rng, 1.0)
        B.add_paper(sk, Ps, t_strip, 0.3, L=1.2, off=(8, 12))
        for (cx, cy) in ((STRIP[0] + 22, STRIP[1] + 22), (STRIP[2] - 22, STRIP[1] + 22), (STRIP[0] + 22, STRIP[3] - 22),
                         (STRIP[2] - 22, STRIP[3] - 22)):
            B._pin_sprite(sk, cx, cy, t_strip + 0.1, s=0.8)
        sk.on(1.3)
        sk.items.append(('s', sk.wobble(np.array([(STRIP[0] + 50, STRIP[3] - 50), (STRIP[2] - 50, STRIP[3] - 50)]), 0.4),
                         1.2, 0.4, sk.layer, t_strip + 0.3, 0.4))
        sk.on(4)
        # the Taurus line: thick, two thirds
        Pt = smooth(*[ch1_ll(*p) for p in TAURUS_ROUTE])
        sk.at(t_tau - 0.3)
        kx, ky = ch1_ll(*KESTEL)
        sk.inkfill(ellpoly(kx, ky, 9, 9, 12), dur=0.1)
        sk.add(Pt, w=9.0, a=0.95, wob=0.3, dur=1.2)
        sk.inkfill(B._arrowhead(Pt, 22), dur=0.1)
        sk.on(5)
        ch1_label(sk, 'about 2/3', kx + 40, ky - 96, size=64, caps=False, t=t_tau, anchor='lm')
        ch1_label(sk, 'Taurus Mountains', kx + 40, ky - 34, size=52, caps=False, t=t_tau + 0.1, anchor='lm')
        # the Central Asia line: long, thin, dashed, from far off the map
        Pa = smooth(*[ch1_ll(*p) for p in ASIA_ROUTE], n=400)
        sk.on(4)
        t_a0 = t_asia - 0.2
        da = max(2.4, t_km + 1.0 - t_a0)
        n_d = 120
        seglen = len(Pa) // n_d
        for k in range(n_d):
            Q = Pa[k * seglen: k * seglen + max(2, int(seglen * 0.6))]
            if len(Q) > 1:
                sk.items.append(('s', Q, 7.0, 0.92, sk.layer, t_a0 + da * k / n_d, da / n_d))
        sk.at(t_a0 + da)
        sk.inkfill(B._arrowhead(Pa, 30), dur=0.1)
        mx, my = ch1_ll(*MUSH)
        sk.at(t_a0 - 0.05)
        sk.inkfill(ellpoly(mx, my, 12, 12, 12), dur=0.1)
        sk.on(5)
        ch1_label(sk, 'about 1/3', mx - 80, my + 210, size=84, caps=False, t=t_asia)
        ch1_label(sk, 'CENTRAL ASIA', mx - 80, my + 126, size=64, t=t_asia + 0.1)
        # kilometre marks along the long line (0.63 px per km on this map)
        pxkm = ch1_ll(30.0, 35.0)[1] - ch1_ll(30.0, 36.0)[1]
        pxkm = -pxkm / 111.0 if pxkm < 0 else pxkm / 111.0
        for j, (p, tg, f) in enumerate(ch1_km_ticks(Pa, 1000 * pxkm, 2)):
            nrm = np.array([-tg[1], tg[0]])
            tt = t_a0 + da * f
            sk.on(4.5)
            sk.at(tt)
            sk.add(np.array([p - nrm * 34, p + nrm * 34]), w=5.0, dur=0.1)
            sk.on(5)
            ch1_label(sk, f'{(j + 1) * 1000:,} km', p[0] + nrm[0] * 90, p[1] + nrm[1] * 90 - 40, size=78, caps=False,
                      t=tt + 0.05)
        S.cam = ch0_keys([(0.0, (1.3, 1020, 500)), (t_tau + 0.8, (1.42, 900, 470)), (t_asia - 0.6, (0.9, 1300, 420)),
                          (t_asia + 0.3, (0.6, 1680, 470)), (S.dur, (0.58, 1690, 480))])
        S.night = 0.0
    return draw


def ch1_ebony_ivory(sk, an, t_eb, t_iv, L=6.5):
    """ebony logs laid on the copper courses and two ivory tusks against the jars (shot 111)"""
    cx, cy = an['copper']
    sk.on(L)
    sk.at(t_eb)
    for k, (dy, dx) in enumerate(((-128, 0), (-146, 40))):
        x0, x1 = cx - 140 + dx, cx + 110 + dx
        y = cy + dy
        P = np.array([(x0, y - 9), (x1, y - 9), (x1 + 6, y), (x1, y + 9), (x0, y + 9), (x0 - 6, y)])
        sk.occ(P, dur=0.1)
        sk.wash(P, (70, 54, 46), 0.85)
        sk.add(np.vstack([P, P[:1]]), w=1.8, dur=0.15)
        sk.add(ell(x1, y, 5, 8, 0, 0), w=1.2, dur=0.05)
    px, py = an['pithoi']
    sk.at(t_iv)
    for k in range(2):
        x = px - 105 + k * 26
        T = smooth((x, cy + 4), (x - 18, cy - 50), (x - 4, cy - 110), (x + 22, cy - 136))
        T2 = smooth((x + 22, cy - 136), (x + 8, cy - 106), (x + 8, cy - 50), (x + 22, cy + 4))
        Pv = np.vstack([T, T2])
        sk.occ(Pv, dur=0.1)
        sk.wash(Pv, (238, 228, 200), 0.8)
        sk.add(np.vstack([Pv, Pv[:1]]), w=1.8, dur=0.2)


def d111_cargo(TM):
    def draw(S):
        sk = S.sk
        an, G = ch1_cutaway(sk)
        t_gl = S.t(TM.w(10, 'blue glass'))
        t_eb = S.t(TM.w(10, 'ebony'))
        t_iv = S.t(TM.w(10, 'ivory'))
        t_re = S.t(TM.w(10, 'jars of resin'))
        ch1_retime(sk, G['glass'], t_gl - 0.15, spread=0.4)
        ch1_retime(sk, G['jars'], t_re - 0.25, spread=0.7)
        ch1_retime(sk, G['pithoi'], t_re + 0.2, spread=0.5)
        ch1_ebony_ivory(sk, an, t_eb - 0.1, t_iv - 0.1)
        gx, gy = an['glass']
        cx, cy = an['copper']
        px, py = an['pithoi']
        jx, jy = an['jars']
        wl = 690
        sk.on(80)
        for txt, x, pt, t in (('glass', gx - 120, (gx, gy + 6), t_gl), ('ebony', cx - 20, (cx - 10, cy - 135), t_eb),
                              ('ivory', px - 120, (px - 92, cy - 60), t_iv), ('resin', jx + 30, (jx, jy + 10), t_re)):
            sk.at(t)
            K._halo(sk, txt, x, wl, 46, 'serif_i', 'mm')
            K._text(sk, txt, x, wl, size=46, font='serif_i', dur=0.15)
            sk.add(quad((x, wl - 30), ((x + pt[0]) / 2, (wl + pt[1]) / 2 - 10), pt), w=1.3, a=0.7, dur=0.2)
        S.cam = ch0_keys([(0.0, (1.3, 760, 560)), (t_eb, (1.35, 880, 560)), (t_iv, (1.36, 1000, 560)),
                          (S.dur, (1.36, 1130, 560))])
        S.night = 0.0
    return draw


def ch1_scarab_base_items(x, y, s=1.0, L=60):
    """the scarab seen from below: an oval base with a name-ring of signs (our own abstract signs)"""
    def fn(sk):
        sk.on(L)
        O = ellpoly(x, y, 70 * s, 98 * s, 40)
        sk.occ(O)
        sk.wash(O, (214, 176, 92), 0.7)
        sk.add(np.vstack([O, O[:1]]), w=2.6 * s ** 0.5)
        sk.add(ell(x, y, 60 * s, 88 * s, 200, 10), w=1.2, a=0.5)
        sk.on(L + 0.2)
        SB.cartouche(sk, x, y, 30 * s, 84 * s, seed=903, w=2.0, wa=0.2)
    return ch0_static(fn, seed=9)


def d112_scarab(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        t_sc = S.t(TM.w(10, 'small gold scarab'))
        t_name = S.t(TM.w(10, 'carrying the name'))
        t_nef = S.t(TM.w(10, 'Nefertiti'))
        cx, cy = 960, 520
        tmp = Sketch(5)
        PB.scarab(tmp, cx, cy, s=3.0, t0=0.0, dur=0.6, layer=40)
        ink = myth.soften_fades(tmp.items)
        top = at_time(ink, 1e9)
        base = ch1_scarab_base_items(cx, cy, s=2.6, L=40)
        cap = ch0_cap('gold scarab: name of Nefertiti', t_nef - 0.1, x=960, y=960, anchor='mm')
        t_turn = t_name + 0.1
        flip = 0.8
        t_rot = 0.7

        def dyn(u):
            if u < t_rot:
                return at_time(ink, u)
            if u < t_turn:
                ang = math.radians(14 * math.sin((u - t_rot) * 1.6)) * min(1.0, (u - t_rot) / 0.6)
                M = [[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]
                return ch1_aff(top, M, (cx, cy))
            k = (u - t_turn) / flip
            if k < 0.5:
                sx = math.cos(k * math.pi)
                return ch1_aff(top, [[max(0.04, sx), 0], [0, 1]], (cx, cy))
            k2 = min(1.0, k)
            sx = -math.cos(k2 * math.pi)
            return ch1_aff(base, [[max(0.04, sx), 0], [0, 1]], (cx, cy))

        def hide(u):
            return u >= t_turn
        # hide the timed scarab once the dynamic one takes over (an occluder on a layer above it covers it)
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (t_turn, (1.08, 960, 530)), (S.dur, (1.3, 960, 525))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = 0.0
    return draw


def d113_seven(TM):
    def draw(S):
        sk = S.sk
        m = ch1_wide_map(sk, pre=True)
        t_one = S.t(TM.w(10, 'One count'))
        t_seven = S.t(TM.w(10, 'seven different'))
        B.trade_routes(sk, m, t0=t_one - 0.1, dur=max(2.6, t_seven + 0.6 - t_one))
        cap = ch0_cap('goods from at least 7 lands', t_seven - 0.1, x=1802, anchor='rm')
        S.cam = ch0_keys([(0.0, (1.5, ULU[0] + 60, ULU[1] + 30)), (t_seven - 0.6, (1.12, 760, 520)),
                          (S.dur, (1.05, 800, 540))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = hud
        S.night = 0.0
    return draw


# =================================================================== the powers
def d114_powers(TM):
    def draw(S):
        sk = S.sk
        ch1_wide_map(sk, pre=True)
        t_eg = S.t(TM.w(11, 'Egypt on'))
        t_ha = S.t(TM.w(11, 'the Hittite'))
        ch1_power(sk, 'egypt', t_eg - 0.1)
        ch1_power(sk, 'hatti', t_ha)
        ex, ey = ch1_ll(30.8, 30.4)
        hx, hy = ch1_ll(33.6, 39.2)
        S.cam = ch0_keys([(0.0, (1.25, 760, 640)), (t_eg, (1.35, ex + 40, ey - 60)), (t_ha - 0.2, (1.2, 920, 520)),
                          (S.dur, (1.28, hx, hy + 60))])
        S.night = 0.0
    return draw


def d115_powers(TM):
    def draw(S):
        sk = S.sk
        ch1_wide_map(sk, pre=True)
        ch1_power(sk, 'egypt', 0, pre=True)
        ch1_power(sk, 'hatti', 0, pre=True)
        t_my = S.t(TM.w(11, 'the palaces of'))
        t_as = S.t(TM.w(11, 'Assyria'))
        t_ba = S.t(TM.w(11, 'Babylon'))
        ch1_power(sk, 'mycenae', t_my + 0.4)
        ch1_power(sk, 'assyria', t_as - 0.1)
        ch1_power(sk, 'babylon', t_ba - 0.1)
        mx, my = ch1_ll(22.6, 38.1)
        S.cam = ch0_keys([(0.0, (1.3, mx + 260, my + 40)), (t_my + 0.6, (1.3, mx + 300, my + 20)),
                          (t_as - 0.3, (1.15, 1180, 440)), (S.dur, (1.02, 1080, 520))])
        S.night = 0.0
    return draw


def d116_cyprus(TM):
    def draw(S):
        sk = S.sk
        ch1_wide_map(sk, pre=True)
        for k in ('egypt', 'hatti', 'mycenae', 'assyria', 'babylon'):
            ch1_power(sk, k, 0, pre=True)
        t_cu = S.t(TM.w(11, 'copper-rich'))
        t_al = S.t(TM.w(11, 'Alashiya'))
        Q = ch1_cyprus_ring()
        sk.on(3.5)
        sk.items.append(('w', Q, (118, 160, 132), 0.7, sk.layer, t_cu - 0.1, 0.6))
        sk.items.append(('r', np.vstack([Q, Q[:1]]), 3.0, 0.95, sk.layer, t_cu, 0.7))
        cx, cy = Q[:, 0].mean(), Q[:, 1].mean()
        sk.on(5)
        sk.at(t_cu + 0.7)
        B.ingot_glyph(sk, cx + 4, cy + 4, s=0.75)
        ch1_label(sk, 'CYPRUS = ALASHIYA', cx + 10, cy + 80, size=44, t=t_al - 0.15)
        S.cam = ch0_keys([(0.0, (1.15, 1000, 560)), (t_cu, (1.5, cx + 20, cy + 20)), (S.dur, (2.0, cx + 10, cy + 40))])
        S.night = 0.0
    return draw


# =================================================================== Ugarit, the letters
def ch1_porters(u, path, s0, speed, L=50):
    """porters walking out along the mole: path [(x, y)] far end last, s0 the scale at the near end"""
    P = np.asarray(path, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    loads = [('shoulder_jar', 'jar'), ('shoulder', 'ingot'), ('shoulder', 'sack'), ('shoulder_jar', 'jar')]
    out = []
    for i, (pose, held) in enumerate(loads):
        dist = 40 + i * 230 + speed * u
        if dist > d[-1] - 40:
            continue
        j = int(np.searchsorted(d, dist))
        a = (dist - d[j - 1]) / max(1e-9, d[j] - d[j - 1])
        x, y = P[j - 1] + (P[j] - P[j - 1]) * a
        s = s0 * (0.4 + 0.6 * (1 - dist / d[-1]) ** 1.2)
        F = CB.fig('porter', pose, 0.0, held)
        bob = 3 * s * abs(math.sin(dist / (CB.STRIDE * s) * math.pi * 2))
        out += CB.fig_items(F, x, y - bob, s, 1, 'wash', L + i * 0.2)
    return out


def d117_ugarit(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_ugarit(sk, 'harbour', t0=0.0, dur=1.4, ink_from=0.5)
        t_ug = S.t(TM.w(12, 'Ugarit'))
        cap = ch0_cap('UGARIT', t_ug - 0.1, sub='port of the Syrian coast', x=1802, y=150, anchor='rm')
        path = smooth((380, 892), (900, 752), (1300, 682), (1500, 662))

        def dyn(u):
            return ch1_porters(u, path, 0.58, 38.0, L=50)
        S.cam = ch0_keys([(0.0, (1.12, 760, 600)), (S.dur, (1.18, 1080, 560))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: dyn(u) + hud(u)
        S.night = A['night']
    return draw


def d118_letters(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True)
        t_wr = S.t(TM.w(12, 'wrote to each other'))
        t_lang = S.t(TM.w(12, 'one shared'))
        t_bro = S.t(TM.w(12, 'brother'))
        PB.tablet_cuneiform(sk, 700, 520, s=2.0, t0=0.0, dur=1.2, layer=40)
        PB.tablet_cuneiform(sk, 1330, 560, s=1.5, t0=t_wr - 0.1, dur=1.0, layer=44, seed=11)
        sk.on(80)
        K.margin_note(sk, 'Akkadian, written in cuneiform', 960, 900, size=48, t0=t_lang - 0.1, dur=0.3, anchor='mm',
                      a=0.95)
        K.margin_note(sk, '\u2018my brother\u2019', 1330, 310, size=64, t0=t_bro - 0.2, dur=0.35, font='hand', anchor='mm',
                      a=0.95, point=(1300, 430))
        S.cam = ch0_keys([(0.0, (1.18, 760, 540)), (t_wr, (1.1, 900, 540)), (S.dur, (1.06, 1000, 560))])
        S.night = 0.0
    return draw


# =================================================================== the scribes
def d119_store(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_storeroom_ba(sk, 'wide', t0=0.0, dur=1.6, ink_from=0.45)
        F = CB.fig('scribe', 'press')
        sk.on(A.get('fig', 60) if isinstance(A.get('fig'), (int, float)) else 60)
        sk.at(0.2)
        CB.put(sk, F, 330, 1060, s=1.7, f=1, mode='wash', dur=0.5)
        S.cam = ch0_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.22, 860, 600))])
        S.night = A['night']
    return draw


def ch1_sign(sk, kind, x, y, s=1.0, w=3.0):
    """a counted thing pressed into clay, in our own simple pictograms (not real signs): sheep, wool, oil, bronze,
    rations; (x, y) the centre, about 90 px at s=1"""
    P = lambda *pts: np.array([(x + a * s, y + b * s) for a, b in pts], float)
    if kind == 'sheep':
        sk.add(smooth(*P((-36, 6), (-30, -16), (0, -22), (26, -14), (34, 4), (20, 14), (-24, 14), (-36, 6))), w=w)
        sk.add(smooth(*P((30, -12), (42, -22), (50, -12), (42, -4))), w=w)
        for dx in (-22, -8, 10, 22):
            sk.add(P((dx, 14), (dx, 36)), w=w * 0.9)
    elif kind == 'wool':
        for k in range(3):
            sk.add(smooth(*P((-30 + k * 18, 30), (-40 + k * 18, 0), (-22 + k * 18, -30), (-8 + k * 18, 0), (-16 + k * 18, 30))), w=w * 0.9)
    elif kind == 'oil':
        sk.add(smooth(*P((-12, -34), (-26, -10), (-28, 16), (-12, 36), (12, 36), (28, 16), (26, -10), (12, -34))), w=w)
        sk.add(P((-14, -34), (14, -34)), w=w)
        sk.add(smooth(*P((14, -26), (30, -30), (34, -16))), w=w * 0.8)
    elif kind == 'bronze':
        sk.add(smooth(*P((-36, -24), (0, -16), (36, -24), (28, 0), (36, 24), (0, 16), (-36, 24), (-28, 0), (-36, -24))), w=w)
    elif kind == 'rations':
        sk.add(arc(x, y - 4 * s, 34 * s, 26 * s, 0, 180, 18), w=w)
        sk.add(P((-36, -4), (36, -4)), w=w)
        for k in range(5):
            sk.inkfill(ellpoly(x + (-20 + k * 10) * s, y - (14 + (k % 2) * 6) * s, 5 * s, 3.5 * s, 8), a=0.9)


def d120_count(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True, x0=-400, width=2720)
        # a big page-shaped tablet of damp clay
        T = K._rrect(160, 250, 1760, 860, 60, 8)
        sk.on(10)
        sk.at(0.0)
        sk.occ(T, dur=0.2)
        sk.wash(T, (196, 150, 112), 0.55)
        sk.wash(T, (170, 124, 90), 0.18)
        sk.add(T, w=3.0, dur=0.5)
        for yy in (470, 650):
            sk.add(seg((210, yy), (1710, yy)), w=1.2, a=0.45, dur=0.3)
        words = [('sheep', 'sheep,'), ('wool', 'wool,'), ('oil', 'oil,'), ('bronze', 'bronze handed'), ('rations', 'rations')]
        xs = [330 + k * 320 for k in range(5)]
        stylus_pts = []
        for k, (kind, w) in enumerate(words):
            t = S.t(TM.w(13, w)) - 0.15
            x = xs[k]
            sk.on(12)
            sk.at(t)
            ch1_sign(sk, kind, x, 370, s=1.25)
            # a tally: short strokes pressed beside it
            n = (5, 3, 4, 2, 6)[k]
            sk.at(t + 0.35)
            for j in range(n):
                xx = x - 60 + j * 22
                sk.add(seg((xx, 520), (xx, 590)), w=3.2, dur=0.05, adv=1.0)
            sk.on(14)
            sk.at(t + 0.1)
            lab = {'rations': 'rations'}.get(kind, kind)
            K._text(sk, lab, x, 760, size=48, font='serif_i', dur=0.2)
            stylus_pts.append((t, x, 370))

        def stylus(u):
            # a reed stylus pressing at each sign as it is named
            cur = None
            for t, x, y in stylus_pts:
                if u >= t - 0.3:
                    cur = (t, x, y)
            if cur is None:
                t, x, y = stylus_pts[0][0], stylus_pts[0][1] - 200, 300
                k = 0.0
            else:
                t, x, y = cur
                k = max(0.0, min(1.0, (u - t + 0.3) / 0.3))
            press = 18 * abs(math.sin((u - t) * 9)) if 0 < u - t < 0.6 else 0.0
            tip = np.array([x + 50, y - 20 + press])
            back = tip + (240, -260)
            P = np.array([tip, back])
            out = [('s', P, 11.0, 0.95, 60), ('p', P + (2, -2), 3.0, 0.5, 61)]
            return out
        S.cam = ch1_clamp(ch0_keys([(0.0, (1.25, 560, 500)), (S.dur, (1.25, 1360, 500))]), (-420, -30, 2300, 1110))
        S.dyn = stylus
        S.night = 0.0
    return draw


def d121_linearb(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True)
        t_lb = S.t(TM.w(13, 'Linear B'))
        t_used = S.t(TM.w(13, 'they used it'))
        t_acc = S.t(TM.w(13, 'palace accounts'))
        an = PB.tablet_linearb(sk, 920, 520, s=4.2, t0=0.0, dur=1.6, layer=40)
        b = an['box']
        sk.on(80)
        sk.at(t_lb - 0.1)
        K.label(sk, 'LINEAR B', 960, 150, size=58)
        rows = np.linspace(b[1] + 90, b[3] - 110, 3)
        for k, y in enumerate(rows):
            sk.at(t_used + 0.3 * k)
            x = b[2] + 30
            sk.add(np.array([(x - 14, y + 4), (x - 2, y + 18), (x + 22, y - 16)]), w=4.5, a=0.7, dur=0.18)
        K.margin_note(sk, 'palace accounts', 960, 920, size=54, t0=t_acc - 0.1, dur=0.3, anchor='mm', a=0.95)
        S.cam = ch0_keys([(0.0, (1.05, 920, 470)), (S.dur, (1.18, 960, 560))])
        S.night = 0.0
    return draw


# =================================================================== the machine
GEARS = [  # name, home (x, y), radius, colour
    ('MYCENAE', (290, 430), 96, (170, 164, 128)),
    ('HATTI', (720, 330), 124, (184, 140, 104)),
    ('EGYPT', (470, 790), 134, (206, 172, 104)),
    ('CYPRUS', (850, 760), 72, (126, 160, 134)),
    ('UGARIT', (1110, 590), 84, (176, 150, 120)),
    ('ASSYRIA', (1300, 300), 100, (176, 148, 112)),
    ('BABYLON', (1590, 650), 118, (196, 164, 110)),
]
FAR = ('', (2380, 240), 62, (150, 148, 140))
BELTS = [(0, 1, ''), (1, 4, ''), (2, 3, ''), (3, 4, 'copper'), (0, 2, ''), (4, 5, ''), (5, 6, ''), (7, 5, 'tin')]
SCATTER = [(-140, -60), (-60, -160), (-200, 120), (40, 150), (70, -90), (210, -120), (230, 130), (300, 0)]


def ch1_gear_poly(cx, cy, r, n, ang):
    return PB._gear_pts(cx, cy, r, n, ang)


def _tangents(c1, r1, c2, r2):
    """the two outer tangent lines of circles (c1, r1), (c2, r2): [(p1, p2), (q1, q2)]"""
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    d = c2 - c1
    L = np.hypot(*d)
    u = d / L
    a = (r1 - r2) / L
    a = max(-0.99, min(0.99, a))
    h = math.sqrt(1 - a * a)
    out = []
    for sg in (1, -1):
        nrm = np.array([u[0] * a - sg * u[1] * h, u[1] * a + sg * u[0] * h])
        out.append((c1 + nrm * r1, c2 + nrm * r2))
    return out


def ch1_machine_items(u, pos, angs, belt_k, belt_run, L=40, labels=True, thin_tin=True, labels_a=1.0):
    """the machine at one moment: gears at pos[i] turned by angs[i], belts drawn to share belt_k[j] (0..1), their
    dashes moving by belt_run (px)"""
    out = []
    allg = GEARS + [FAR]
    for i, (name, home, r, col) in enumerate(allg):
        cx, cy = pos[i]
        n = max(10, int(r / 9))
        P = ch1_gear_poly(cx, cy, r, n, angs[i])
        out += [('f', P, 1.0, L + i * 0.01), ('w', P, col, 0.55, L + i * 0.01), ('s', np.vstack([P, P[:1]]), 2.6, 0.95, L + 0.005 + i * 0.01)]
        out.append(('s', ell(cx, cy, r * 0.62, r * 0.62, 0, 0), 1.4, 0.6, L + 0.005 + i * 0.01))
        for k in range(5):
            a = angs[i] + k * 2 * math.pi / 5
            out.append(('s', seg((cx + r * 0.2 * math.cos(a), cy + r * 0.2 * math.sin(a)),
                                 (cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a)), 4), 2.2, 0.85, L + 0.006 + i * 0.01))
        H = ellpoly(cx, cy, r * 0.3, r * 0.3, 20)
        out += [('w', H, (120, 96, 72), 0.5, L + 0.007 + i * 0.01), ('s', np.vstack([H, H[:1]]), 2.0, 0.9, L + 0.007 + i * 0.01)]
        if labels and name:
            up = name in ('MYCENAE', 'HATTI', 'ASSYRIA')
            out.append(('t', dict(txt=name, x=cx, y=cy - r * 1.14 - 30 if up else cy + r * 1.14 + 34, size=40, font='serif', anchor='mm', red=False,
                                  track=40 * 0.14), 0.95 * labels_a, 1.0, L + 3))
    for j, (a, b, what) in enumerate(BELTS):
        k = belt_k[j]
        if k <= 0:
            continue
        ra, rb = allg[a][2] * 0.3, allg[b][2] * 0.3
        tin = what == 'tin'
        w = 2.4 if tin else 5.0
        for (p1, p2) in _tangents(pos[a], ra, pos[b], rb):
            P = seg(p1, p2, 30)
            P = ink2.cut(P, max(0.01, k))
            out.append(('s', P, w, 0.95, L + 2))
            if k >= 1 and not tin:
                # moving belt marks
                Ln = ink2.plen(P)
                for m in np.arange((belt_run % 60), Ln, 60):
                    q = P[0] + (P[-1] - P[0]) * (m / Ln)
                    tg = (P[-1] - P[0]) / Ln
                    nr = np.array([-tg[1], tg[0]])
                    out.append(('s', np.array([q - nr * 4, q + nr * 4]), 1.6, 0.7, L + 2.1))
        if k >= 1 and labels and what:
            mid = (np.asarray(pos[a]) + np.asarray(pos[b])) / 2
            dv = np.asarray(pos[b], float) - np.asarray(pos[a], float)
            nv = np.array([dv[1], -dv[0]]) / (np.hypot(*dv) + 1e-9)
            if nv[1] > 0:
                nv = -nv
            mid = mid + nv * 46
            out.append(('t', dict(txt=what, x=float(mid[0]), y=float(mid[1]), size=42 if not tin else 48,
                                  font='serif_i', anchor='mm', red=False, track=0), 0.95 * labels_a, 1.0, L + 3.1))
    return out


def ch1_machine_state(u, t_join, d_join, scatter=True):
    """gear positions and the share of each belt at shot time u (the gears slide in from scattered places)"""
    allg = GEARS + [FAR]
    k = ss((u - t_join) / d_join) if scatter else 1.0
    pos = []
    for i, (_, home, r, _) in enumerate(allg):
        dx, dy = SCATTER[i]
        pos.append((home[0] + dx * 1.3 * (1 - k), home[1] + dy * 1.3 * (1 - k)))
    return pos, k


def d122_machine(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        t_sep = S.t(TM.w(14, 'separate kingdoms'))
        t_one = S.t(TM.w(14, 'one great machine'))
        t_own = S.t(TM.w(14, 'many owners'))
        allg = GEARS + [FAR]
        cache = {}

        def dyn(u):
            uq = round(u * 24) / 24
            if uq in cache:
                return cache[uq]
            pos, k = ch1_machine_state(uq, t_one - 0.3, 1.3)
            k = ss((uq - t_one + 0.3) / 1.3)
            run = max(0.0, uq - t_own + 0.4)
            v = 40.0 * min(1.0, run / 1.2)
            dist = 40.0 * (run - 0.6 if run > 1.2 else run * run / 2.4)
            # before they join, each wheel turns on its own, at its own pace (separate kingdoms)
            own = max(0.0, 1.0 - k)
            angs = [0.3 * i + dist / (g[2] * 0.3) + own * uq * (0.35 + 0.12 * (i % 3)) * (1 if i % 2 else -1)
                    + (1 - own) * (t_one - 0.3) * (0.35 + 0.12 * (i % 3)) * (1 if i % 2 else -1)
                    for i, g in enumerate(allg)]
            bk = [ss((uq - (t_one + 0.6) - 0.12 * j) / 0.5) for j in range(len(BELTS))]
            its = ch1_machine_items(uq, pos, angs, bk, dist * 1.0)
            cache[uq] = its
            return its
        sk.on(80)
        K._text(sk, 'ONE MACHINE, MANY OWNERS', 1000, 40, size=50, track=50 * 0.14, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (t_own - 0.1, 0.4)
        S.cam = ch0_keys([(0.0, (0.84, 1020, 520)), (t_one, (0.86, 1010, 520)), (S.dur, (0.9, 1000, 520))])
        S.dyn = dyn
        S.night = 0.0
    return draw


def ch1_running_machine(stop_at=None, grind=None):
    """dyn of the assembled machine running (from shot time 0), optionally slowing to a stop at stop_at"""
    allg = GEARS + [FAR]
    cache = {}
    t0 = 0.0

    def dist_at(u):
        if stop_at is None or u < stop_at - 3.0:
            return 40.0 * u
        a = stop_at - 3.0
        x = min(u, stop_at) - a
        return 40.0 * a + 40.0 * (x - x * x / 6.0)

    def dyn(u):
        uq = round(u * 24) / 24
        if uq in cache:
            return cache[uq]
        pos, _ = ch1_machine_state(uq, -10, 1, scatter=False)
        d = dist_at(uq)
        jit = 0.0
        if grind is not None and grind[0] < uq < grind[1]:
            jit = 0.02 * math.sin(uq * 70)
        angs = [0.3 * i + d / (g[2] * 0.3) + jit * (1 if i % 2 else -1) for i, g in enumerate(allg)]
        its = ch1_machine_items(uq, pos, angs, [1.0] * len(BELTS), d)
        cache[uq] = its
        return its
    return dyn


def d123_tin(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True, width=3000, x0=-200)
        t_sup = S.t(TM.w(14, 'others could'))
        dyn = ch1_running_machine()
        fx, fy = FAR[1]
        ax, ay = GEARS[5][1]
        sk.on(80)
        K.margin_note(sk, 'the thinnest belt: tin', (fx + ax) / 2 + 40, fy - 150, size=52, t0=t_sup - 0.6, dur=0.3,
                      anchor='mm', a=0.95)
        K._text(sk, 'far to the east', fx, fy + FAR[2] * 1.14 + 40, size=42, font='serif_i')
        sk.items[-1] = sk.items[-1][:-2] + (1.5, 0.3)
        S.cam = ch0_keys([(0.0, (1.25, 900, 560)), (S.dur * 0.45, (1.2, 1350, 400)), (S.dur, (1.15, (fx + ax) / 2 + 80, 330))])
        S.dyn = lambda u: dyn(u + 6.0)
        S.night = 0.0
    return draw


def d124_board(TM):
    def draw(S):
        sk = S.sk
        off = S.shot.start
        ch0_full_board(sk, TM, off, pre=True)
        S.night = 0.3
        t_hide = S.t(TM.w(15, 'hiding inside'))
        x0, y0, x1, y1 = B.card_rect(4)
        cx = (x0 + x1) / 2
        tmp = Sketch(4)
        tmp.at(0)
        B.cargo_knot(tmp, cx, y0 + 170, s=0.86)
        sk.on(7.6)
        k = 0
        for it in tmp.items:
            if it[0] == 's':
                sk.items.append(('r', it[1], it[2] * 1.15, 0.95, sk.layer, t_hide - 0.1 + 0.04 * k, 0.25))
                k += 1
        sk.at(t_hide + 0.4)
        sk.red(ell(cx, y0 + 170, 150, 120, 220, 14), w=3.0, a=0.9, dur=0.5)
        c4 = B.cam_card(4, 2.0)
        base = ch0_keys([(0.0, (1.15, 1300, 640)), (t_hide - 0.3, (1.9, c4[1] - 30, c4[2] - 10)), (S.dur, (2.05, c4[1], c4[2]))])
        S.cam = B.thump_cam(base, t_hide + 0.05, amp=6.0)
    return draw


def d125_stop(TM):
    def draw(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True, width=2600, x0=-300)
        t_stop = S.t(TM.w(15, 'to stop'))
        t_fire = S.t(TM.w(15, 'the fires began'))
        dyn = ch1_running_machine(stop_at=t_stop + 0.2, grind=(t_stop - 1.6, t_stop + 0.3))
        # an ember catches at the paper's lower right and burns through
        ex, ey = 1880, 990
        rng = np.random.default_rng(14)
        i0 = len(sk.items)
        B._burn(sk, ex, ey, t_fire + 0.3, rng, r=70.0)

        def ember(u):
            if u < t_fire - 0.2:
                return []
            k = min(1.0, (u - t_fire + 0.2) / 0.9)
            fl = 0.85 + 0.15 * math.sin(u * 17)
            r = 30 + 120 * k
            return [('w', ellpoly(ex, ey, r * 1.6, r * 1.2, 24), EMBER_W, 0.45 * fl, 95),
                    ('w', ellpoly(ex, ey, r * 0.8, r * 0.6, 20), (240, 176, 96), 0.6 * fl * (1 - 0.4 * k), 96)]
        S.cam = ch0_keys([(0.0, (0.9, 1000, 520)), (t_stop, (0.86, 1010, 525)), (S.dur, (0.82, 1060, 540))])
        S.dyn = lambda u: dyn(u + 12.0) + ember(u)
        S.night = lambda u: 0.12 * ss((u - t_stop + 0.5) / 1.5)
    return draw


def shots(TM):
    BS = B.BoardShot
    k0 = 6
    return [
        B.file_shot(TM.card_start(k0), 1),
        Shot(TM.card_end(k0), d101_ship(TM), name='101 the ship alive', seed=101),
        Shot(TM.w(6, 'Off the south') - 0.25, d102_squall(TM), name='102 the squall', seed=102),
        Shot(TM.w(6, 'a merchant ship') - 0.25, d103_sink(TM), name='103 the ship sinks', seed=103),
        Shot(TM.ps(7) - 0.25, d104_diver(TM), name='104 the diver', seed=104),
        BS(TM.w(7, 'It is called') - 0.25, d105_excavation(TM), name='105 the excavation', seed=105),
        Shot(TM.ps(8) - 0.25, d106_hold(TM), name='106 the hold', seed=106),
        Shot(TM.w(8, 'Melt them') - 0.25, d107_bronze(TM), name='107 bronze', seed=107),
        BS(TM.ps(9) - 0.25, d108_copper(TM), name='108 copper everywhere', seed=108),
        Shot(TM.w(9, 'When scientists') - 0.25, d109_tin(TM), name='109 the tin traced', seed=109),
        BS(TM.w(9, 'about two thirds') - 0.25, d110_routes(TM), name='110 the tin routes', seed=110),
        Shot(TM.ps(10) - 0.25, d111_cargo(TM), name='111 the cargo', seed=111),
        Shot(TM.w(10, 'and a small gold') - 0.25, d112_scarab(TM), name='112 the scarab', seed=112),
        BS(TM.w(10, 'One count') - 0.25, d113_seven(TM), name='113 seven lands', seed=113),
        BS(TM.ps(11) - 0.25, d114_powers(TM), name='114 Egypt and Hatti', seed=114),
        BS(TM.w(11, 'the palaces of') - 0.25, d115_powers(TM), name='115 Greece and the east', seed=115),
        BS(TM.w(11, 'And in the sea') - 0.25, d116_cyprus(TM), name='116 Cyprus', seed=116),
        Shot(TM.ps(12) - 0.25, d117_ugarit(TM), name='117 Ugarit', seed=117),
        Shot(TM.w(12, 'The great kings') - 0.25, d118_letters(TM), name='118 the letters', seed=118),
        Shot(TM.ps(13) - 0.25, d119_store(TM), name='119 the storeroom', seed=119),
        Shot(TM.w(13, 'sheep,') - 0.25, d120_count(TM), name='120 counting on clay', seed=120),
        Shot(TM.w(13, 'In Greece') - 0.25, d121_linearb(TM), name='121 Linear B', seed=121),
        Shot(TM.ps(14) - 0.25, d122_machine(TM), name='122 the machine', seed=122),
        Shot(TM.w(14, 'and every owner') - 0.25, d123_tin(TM), name='123 the tin belt', seed=123),
        BS(TM.ps(15) - 0.25, d124_board(TM), name='124 suspect four', seed=124),
        Shot(TM.w(15, 'A little more') - 0.25, d125_stop(TM), name='125 the machine stops', seed=125),
    ]

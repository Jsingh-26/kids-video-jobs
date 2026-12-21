"""Lost Worlds film 2 (The Bronze Age Collapse): chapter 0 = the COLD OPEN (p1-p5) and the 4 s TITLE card.
Starts at film time 0.0. Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.

Shots (numbers follow script 5e; some plan shots merged or re-framed, see RESULT notes in the chapter report)
  001 p1  OPENING FRAME: dark cork, the desk lamp comes on; the map sheet inks itself and, from the first word, ember
          dots bloom one after another at a dozen palace sites round the eastern Mediterranean; on 'burned' they char
          into burn holes like a fuse running round the sea. Slow push-in to the cluster.
  002 p1  ('and only one ancient text') close on the coast: the camera runs down the Levant to the Nile, which stays
          clean: it is re-inked in verdigris and an EGYPT slip is pinned beside it on 'who did it'.
  003 p2  the temple wall at Medinet Habu in raking light inks block by block, sign columns drawing down it; a tiny
          figure walks at its foot for scale; tilt up. MEDINET HABU / Thebes, Egypt.
  004 p2  ('It accuses strangers') the wall close, a band of low light sliding across the signs; on 'names them' the
          name-rings are ringed in verdigris.
  005 p3  ('In an old translation') the five name-rings lift off the stone one by one, each on its own name, and fly
          toward the camera; the quoted line letters itself word by word on a paper strip, Breasted's reference under it.
  006 p3  ('Five names') five paper cards drop onto the cork, pinned, PELESET ... WESHESH; a pencil question mark is
          written under each as 'nobody has been quite sure'. Push in along the row.
  007 p4  ('But look closely') the relief registers ink in over the wall (sea battle above, land battle below); the
          camera travels along the land frieze to the lower right corner by 'carts pulled by oxen'.
  008 p4  ('and in the carts sit') the ox-cart corner close: women and children in the carts are ringed as they are
          named; a hand note 'children?' in the margin on 'Invaders do not usually bring their children'.
  009 p5  ('So we will treat') from the five name cards the camera pulls up and back to the whole board: CASE FILE
          slip; 1 VICTIM / 6 SCENES / 4 SUSPECTS slips on their words; six pins drop into the burn marks; the four
          suspect cards pin themselves and draw their objects.
  010 p5  ('And by the end') close on SUSPECT ONE (the bird-head prow); on 'people running' a second card lands over
          its corner: an ox-cart with a family; pull back to both cards and the burned coast.
  TITLE   board.title_card at TM.title_start() (4 s).

Helpers (prefixed ch0_; ch1 imports them): ch0_keys (camera from keys), ch0_hud + ch0_hud_dyn (screen-fixed lettering
over a moving camera), ch0_static (finished items of a drawing), ch0_shift / ch0_alpha (move / fade dynamic items),
ch0_cap (a lower-left caption on a paper wash, screen-fixed), ch0_burn_board (the lamp-lit board with the burned
coast, built to film time so 001, 002, 009 and 010 agree), ch0_name_cards (the five name cards on the cork).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, quad, GLOW
import myth
from myth import Shot, env, ss
import cards as K
import board as B
import sets_ba as SB
import cast_ba as CB
from pal import CREAMW, GOLDW

NAMES = ('PELESET', 'THEKEL', 'SHEKELESH', 'DENYEN', 'WESHESH')
WALL_SEED = 101
EMBER_W = (222, 128, 66)
CHAR_W = (92, 60, 42)


# =================================================================== helpers (shared with ch1)
def ch0_keys(keys):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys (plain floats: PIL's blur refuses numpy scalars)"""
    return lambda u: tuple(float(v) for v in env(float(u), keys))


def ch0_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws (for things that move as dynamic items)"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch0_shift(items, dx=0.0, dy=0.0, k=1.0, c=(0.0, 0.0), L=None):
    """dynamic items moved by (dx, dy), scaled by k about c (optionally moved to layer offset L)"""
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
            out.append((it[0], P, it[2] * (k ** 0.7)) + tuple(it[3:]))
        else:
            out.append((it[0], P) + tuple(it[2:]))
    return out


def ch0_alpha(items, a):
    """dynamic items with their strength multiplied by a (occluders are dropped when a is small)"""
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


def ch0_hud(fn, seed=3, layer=300):
    """timed items drawn by fn(sk) in SCREEN coordinates (a caption, a strip) for ch0_hud_dyn"""
    sk = Sketch(seed)
    sk.at(0.0)
    sk.on(layer)
    fn(sk)
    return myth.soften_fades(sk.items)


def ch0_scr(items, cam):
    """dynamic items laid out in SCREEN coordinates -> world items for the camera (zoom, cx, cy)"""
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


def ch0_hud_dyn(items, cam):
    """u -> the screen-space items at shot time u carried into the world for the camera at u (they stay put on screen)"""
    def dyn(u):
        return ch0_scr(at_time(items, u), cam(u) if callable(cam) else cam)
    return dyn


def ch0_cap(txt, t0, sub=None, x=118, y=962, size=46, paper=True, anchor='lm'):
    """a screen-fixed caption (lower left by default) on a soft paper wash so it reads over any picture; it inks
    fast and whole at shot time t0. Returns hud items."""
    def fn(sk):
        if paper:
            wq = K.tw(txt, size, 'serif_i')
            if sub:
                wq = max(wq, K.tw(sub, max(K.SUB_MIN, size * 0.72), 'serif_i'))
            xa = x if anchor[0] == 'l' else (x - wq if anchor[0] == 'r' else x - wq / 2)
            yb = y + (size * 1.55 if sub else size * 0.6)
            P = K._rrect(xa - 34, y - size * 1.45, xa + wq + 34, yb + 16, 18, 6)
            sk.at(t0 - 0.05)
            sk.items.append(('f', P, 1.0, sk.layer - 0.5, t0 - 0.05, 0.25))
            sk.items.append(('w', P, CREAMW, 0.55, sk.layer - 0.4, t0 - 0.05, 0.25))
        K.caption(sk, txt, x, y, size=size, t0=t0, dur=0.35 if not sub else 0.55, sub=sub, anchor=anchor)
    return ch0_hud(fn)


# the palace sites that burn in the opening (lon, lat): a dozen, round the sea like a fuse (no labels on screen)
BURN_SITES = [('pylos', None), ('mycenae', None), ('tiryns', None), ('thebes_gr', (23.32, 38.32)),
              ('iolkos', (22.95, 39.36)), ('troy', None), ('hattusa', None), ('tarsus', (34.90, 36.92)),
              ('alalakh', (36.38, 36.24)), ('ugarit', None), ('emar', (37.75, 35.98)), ('enkomi', (33.90, 35.17))]


def ch0_site_xy(key, ll):
    if ll is None:
        return B.pin_xy(key)
    return B.PROJ(*ll)


def ch0_burn_times(TM):
    """film times: (bloom, char) for each site"""
    t1 = TM.ps(1) + 0.05
    t_end = TM.w(1, 'burned') - 0.4
    t_ch = TM.w(1, 'burned') - 0.05
    n = len(BURN_SITES)
    out = []
    for i in range(n):
        tb = t1 + (t_end - t1) * (i / (n - 1)) ** 0.9
        out.append((tb, t_ch + i * 0.2))
    return out


def ch0_lamp_night(u_on, base=0.6, lit=0.30):
    """the night value: dark cork until the lamp clicks on at u_on, then the lit room"""
    def n(u):
        if u < u_on:
            return base
        return base - (base - lit) * ss((u - u_on) / 0.22)
    return n


def ch0_lamp(sk, t, cx=960, cy=560, a=0.9):
    """the desk lamp's pool of light: stacked soft GLOW ellipses (brightest at the centre)"""
    L0 = sk.layer
    sk.on(200)
    for k, (rx, ry, aa) in enumerate(((1350, 900, 0.3), (1100, 720, 0.4), (860, 580, 0.5), (620, 430, 0.6), (420, 300, 0.5))):
        sk.items.append(('w', ellpoly(cx, cy, rx, ry, 48), GLOW, a * aa, sk.layer, t, 0.25))
    sk.on(L0)


def ch0_burns(sk, TM, off, pre=False):
    """the burn marks of the opening (film times shifted by off = the shot's start); same marks every time"""
    for i, ((key, ll), (tb, tc)) in enumerate(zip(BURN_SITES, ch0_burn_times(TM))):
        x, y = ch0_site_xy(key, ll)
        rng = np.random.default_rng(500 + i)
        i0 = len(sk.items)
        B._burn(sk, x, y, tc - off, rng, r=19.0)
        if pre:
            for k in range(i0, len(sk.items)):
                sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)


def ch0_embers(TM, off):
    """dyn: the ember dots blooming at each site and dying into the char (film times shifted by off)"""
    sites = [ch0_site_xy(k, ll) for k, ll in BURN_SITES]
    tms = [(tb - off, tc - off) for tb, tc in ch0_burn_times(TM)]

    def dyn(u):
        out = []
        for i, ((x, y), (tb, tc)) in enumerate(zip(sites, tms)):
            if u < tb or u > tc + 1.0:
                continue
            g = min(1.0, (u - tb) / 0.5)
            die = 1.0 - max(0.0, min(1.0, (u - tc) / 1.0))
            fl = 0.85 + 0.15 * math.sin(u * 13 + i * 2.1) * math.sin(u * 7.3 + i)
            r = (7 + 12 * g) * (0.9 + 0.1 * fl)
            out.append(('w', ellpoly(x, y, r * 3.4, r * 3.0, 20), GLOW, 0.9 * g * die, 210))
            out.append(('w', ellpoly(x, y, r * 2.2, r * 1.9, 20), EMBER_W, 0.25 * g * die, 4.4))
            out.append(('w', ellpoly(x, y, r * 1.25, r * 1.1, 18), EMBER_W, 0.75 * g * die * fl, 4.6))
            out.append(('w', ellpoly(x, y, r * 0.6, r * 0.55, 14), (236, 170, 90), 0.8 * g * die, 4.7))
        return out
    return dyn


def ch0_burn_board(sk, TM, off, map_t0=None, map_dur=3.6, lamp_t=None, pre=False):
    """the board as the opening leaves it: the map sheet (inking from map_t0, or already there), the lamp, the burns.
    Times are film times minus off. Returns the map anchors."""
    if pre or map_t0 is None:
        m = B.map_sheet(sk, 0.0, pre=True)
    else:
        m = B.map_sheet(sk, map_t0, map_dur)
        for p in sk.papers:          # the sheet is pinned there in the dark before the lamp comes on
            p['t0'], p['d'] = -1000.0, 0.0
        for k in range(len(sk.items)):
            it = sk.items[k]
            if it[0] == 'f' or (it[0] == 'w' and abs(it[4] - 0.8) < 0.01):
                sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
        for c in sk.colour:
            c['t0'] -= 1000.0
    ch0_lamp(sk, -1.0 if lamp_t is None else lamp_t)
    ch0_burns(sk, TM, off, pre=pre)
    return m


# the five name cards on the cork, in a loose row below the map sheet (world y ~1300)
NAME_ROW_Y = 1330


def ch0_name_cards(sk, t0=0.0, pre=False, gap=0.16, qmarks=None):
    """the five name cards pinned on the cork below the map: paper, a pin, the name in spaced capitals; qmarks:
    [shot times] a pencil question mark under each name. Returns [(x, y)] card centres."""
    B._side(sk)
    sk.cork = True
    rng = np.random.default_rng(77)
    out = []
    xs = [330 + k * 315 for k in range(5)]
    for k, nm in enumerate(NAMES):
        x = xs[k] + rng.uniform(-14, 14)
        y = NAME_ROW_Y + rng.uniform(-26, 26)
        ang = rng.uniform(-0.05, 0.05)
        w2, h2 = 150, 108
        P = np.array([(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)], float)
        P = ink2.rot(P, (0, 0), ang) + (x, y) + rng.normal(0, 0.8, (4, 2))
        T = -1000.0 if pre else t0 + gap * k
        L0 = sk.layer
        sk.on(8)
        B.add_paper(sk, P, T, 0.12, L=8.0, off=(6, 10))
        sk.on(8.2)
        sk.at(T + 0.06)
        sz = K.fit_size(nm, 52, 2 * w2 - 40, 'serif', 0.14)
        K._text(sk, nm, x, y - 34, size=sz, track=sz * 0.14, dur=0.1)
        sk.items.append(('s', sk.wobble(seg((x - 60, y + 2), (x + 60, y + 2)), 0.3), 1.3, 0.55, sk.layer, T + 0.1, 0.1))
        if pre:
            for q in range(len(sk.items) - 3, len(sk.items)):
                pass
        sk.on(L0)
        B._pin_sprite(sk, x, y - h2 + 22, T, s=0.95, L=66.0)
        if qmarks is not None and qmarks[k] is not None:
            sk.on(8.3)
            sk.at(qmarks[k])
            K._text(sk, '?', x, y + 56, size=96, font='hand', a=0.62, dur=0.35)
            sk.on(L0)
        out.append((x, y))
    if pre:
        for k in range(len(sk.items)):
            pass
    return out


def _pre_all(sk, i0, c0=0, p0=0):
    """everything from item i0 (colour c0, paper p0) on is already there at the shot's first frame"""
    for k in range(i0, len(sk.items)):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)
    for k in range(c0, len(getattr(sk, 'colour', []))):
        sk.colour[k]['t0'] -= 1000.0
    for k in range(p0, len(getattr(sk, 'papers', []))):
        sk.papers[k]['t0'] = -1000.0
        sk.papers[k]['d'] = 0.0


# =================================================================== p1: the opening frame
def d001_sea(TM):
    def draw(S):
        sk = S.sk
        off = S.shot.start
        u_lamp = 0.12
        m = ch0_burn_board(sk, TM, off, map_t0=0.2, map_dur=3.0, lamp_t=u_lamp)
        S.night = ch0_lamp_night(u_lamp, base=0.74, lit=0.36)
        S.dyn = ch0_embers(TM, off)
        t_one = S.t(TM.w(1, 'one great palace'))
        cx, cy = 1000, 430
        S.cam = ch0_keys([(0.0, (1.06, 960, 548)), (t_one, (1.14, 975, 515)), (S.dur, (1.42, cx, cy))])
    return draw


def d002_nile(TM):
    def draw(S):
        sk = S.sk
        off = S.shot.start
        m = ch0_burn_board(sk, TM, off, pre=True)
        S.night = 0.36
        S.dyn = ch0_embers(TM, off)
        t_text = S.t(TM.w(1, 'only one ancient text'))
        t_who = S.t(TM.w(1, 'who did it'))
        # the Nile, clean, re-inked in verdigris
        sk.on(3)
        sk.at(t_text + 0.2)
        for Q in B._nile(B.PROJ):
            sk.red(Q, w=3.2, a=0.95, wob=0.3, dur=0.5, adv=0.6)
        ex, ey = B.pin_xy('egypt')
        B.slip(sk, 'EGYPT', ex + 92, ey - 40, 'lm', t=t_who - 0.15, size=40)
        u = B.pin_xy('ugarit')
        S.cam = ch0_keys([(0.0, (2.05, u[0] - 70, u[1] + 30)), (t_text + 0.3, (2.05, u[0] - 160, u[1] + 160)),
                          (S.dur, (2.25, ex + 40, ey - 70))])
    return draw


# =================================================================== p2: the wall
class ch0_Walker:
    """one small figure walking at the wall's foot (cached per quantised phase)"""

    def __init__(self, kind, s, L, mode='wash', f=1):
        self.kind, self.s, self.L, self.mode, self.f = kind, s, L, mode, f
        self._c = {}

    def items(self, x, y, phase, pose='walk'):
        q = int(round((phase % 1.0) * 16)) % 16 if pose == 'walk' else 0
        key = (pose, q)
        if key not in self._c:
            F = CB.fig(self.kind, pose, q / 16)
            self._c[key] = CB.fig_items(F, 0.0, 0.0, 1.0, self.f, self.mode, self.L)
        return ch0_shift(self._c[key], x, y, 1.0, (0.0, 0.0)) if self.s == 1 else \
            ch0_shift(ch0_shift(self._c[key], 0, 0, self.s, (0.0, 0.0)), x, y)


def d003_wall(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_thebes_wall(sk, 'text', t0=0.0, dur=4.4, ink_from=0.35, seed=WALL_SEED, tod='raking')
        t_mh = S.t(TM.w(2, 'Medinet Habu'))
        gy = A['ground'](800)
        wk = ch0_Walker('eg_soldier', 0.36, 70)
        t_in = 0.4

        def walker(u):
            if u < t_in:
                return []
            x = 520 + 26 * (u - t_in)
            return ch0_alpha(wk.items(x, gy + 4, (u - t_in) * 0.55), min(1.0, (u - t_in) / 0.5))
        cap = ch0_cap('MEDINET HABU', t_mh - 0.1, sub='Thebes, Egypt', x=1802, anchor='rm')
        S.cam = ch0_keys([(0.0, (1.75, 650, 840)), (t_mh - 0.8, (1.42, 760, 700)), (S.dur, (1.12, 930, 470))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: walker(u) + hud(u)
        S.night = A['night']
    return draw


def ch0_light_band(x, w=260, slant=0.45, a=0.32, L=30):
    """a band of low gold light across the wall at x (dynamic wash)"""
    P = np.array([(x - w / 2, -60), (x + w / 2, -60), (x + w / 2 + 1200 * slant, 1140), (x - w / 2 + 1200 * slant, 1140)])
    return [('w', P, GLOW, a * 0.0, L), ('w', P, (236, 206, 140), a, L)]


def d004_close(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_thebes_wall(sk, 'text_close', pre=True, seed=WALL_SEED, tod='raking')
        t_names = S.t(TM.w(2, 'names them'))
        t_sea = S.t(TM.w(2, 'came from the sea'))
        sk.on(40)
        z1, cx1, cy1 = 1.13, 1060, 520
        for k, (x, y, s) in enumerate(A['cartouches']):
            if not (cx1 - 960 / z1 + 70 < x < cx1 + 960 / z1 - 70 and cy1 - 540 / z1 + 130 < y < cy1 + 540 / z1 - 130):
                continue
            sk.at(t_names - 0.05 + 0.12 * k)
            sk.red(ell(x, y, 52 * s, 112 * s, 250, 16), w=3.4, a=0.95, wob=0.6, dur=0.4)

        def band(u):
            x = -400 + 2600 * ss(u / S.dur)
            return ch0_light_band(x, w=340, a=0.22)
        S.dyn = band
        S.cam = ch0_keys([(0.0, (1.04, 860, 545)), (S.dur, (1.13, 1060, 520))])
        S.night = A['night']
    return draw


# =================================================================== p3: the names lift off
QUOTE_SEGS = [('\u201cTheir main support was', 'their'), ('Peleset,', 'peleset'), ('Thekel,', 'thekel'),
              ('Shekelesh,', 'shekelesh'), ('Denyen,', 'denyen'), ('and Weshesh.\u201d', 'and weshesh')]
QUOTE_REF = 'J. H. Breasted, Ancient Records of Egypt IV \u00a764 (1906)'


def ch0_quote_strip(times, y=930, size=50):
    """hud items: a paper strip across the lower third; the quote lettered segment by segment at `times`
    (shot times), the reference under it at times[0]"""
    def fn(sk):
        t0 = times[0] - 0.35
        P = np.array([(-20, y - 70), (1940, y - 70), (1940, y + 112), (-20, y + 112)], float)
        sk.items.append(('f', P, 1.0, sk.layer - 0.5, t0, 0.3))
        sk.items.append(('w', P, CREAMW, 0.5, sk.layer - 0.4, t0, 0.3))
        for yy in (y - 62, y + 104):
            sk.items.append(('s', sk.wobble(seg((40, yy), (1880, yy), 60), 0.5), 1.6, 0.8, sk.layer, t0 + 0.05, 0.35))
        full = ' '.join(s for s, _ in QUOTE_SEGS)
        wf = K.tw(full, size, 'serif_i')
        x = 960 - wf / 2
        for (txt, _), t in zip(QUOTE_SEGS, times):
            sk.at(t)
            K._text(sk, txt + '\u2003', x, y, size=size, font='serif_i', anchor='lm', dur=0.25)
            x += K.tw(txt + ' ', size, 'serif_i')
        sk.at(times[0] + 0.2)
        K._text(sk, QUOTE_REF + '\u2003\u2003', 1830 - K.tw(QUOTE_REF, 36, 'serif'), y + 66, size=36, anchor='lm', dur=0.14)
    return ch0_hud(fn)


def d005_lift(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_thebes_wall(sk, 'text', pre=True, seed=WALL_SEED, tod='raking', lifted=(0, 1, 2, 3, 4))
        carts = sorted(A['cartouches'], key=lambda c: c[0])
        times = [S.t(TM.w(3, w)) - 0.12 for _, w in QUOTE_SEGS]
        t_lift = times[1:]
        dest = [(380 + k * 290, -330) for k in range(5)]

        def lift(u):
            out = []
            for k, (x, y, s) in enumerate(carts):
                tk = t_lift[k]
                if u < tk:
                    out += SB.cartouche_items(0, k, x, y, s, L=60)
                    continue
                v = (u - tk) / 1.9
                if v >= 1:
                    continue
                e = v * v * (3 - 2 * v) * 0.6 + v * 0.4
                # rises off the stone (a shadow left behind) and flies up toward the camera
                xx = x + (dest[k][0] - x) * e
                yy = y + (dest[k][1] - y) * e - 30 * math.sin(min(1, v * 3) * math.pi / 2)
                sc = s * (1.0 + 2.4 * e)
                sh = min(1.0, v * 5)
                out.append(('w', ellpoly(x + 10, y + 12, 34 * s, 86 * s, 24), (70, 52, 40), 0.3 * sh * (1 - v), 61))
                out += SB.cartouche_items(0, k, xx, yy, sc, L=62 + k)
            return out
        strip = ch0_quote_strip(times)
        S.cam = ch0_keys([(0.0, (1.36, 960, 430)), (S.dur, (1.2, 960, 470))])
        hud = ch0_hud_dyn(strip, S.cam)
        S.dyn = lambda u: lift(u) + hud(u)
        S.night = A['night']
    return draw


def d006_names(TM):
    def draw(S):
        sk = S.sk
        t_five = S.t(TM.w(3, 'Five names'))
        t_sure = S.t(TM.w(3, 'nobody has been'))
        q = [t_sure + 0.32 * k for k in range(5)]
        xy = ch0_name_cards(sk, t0=0.0, gap=0.2, qmarks=q)
        y = NAME_ROW_Y
        S.cam = ch0_keys([(0.0, (1.12, 960, y - 10)), (t_five + 1.0, (1.14, 960, y - 6)),
                          (t_sure, (1.4, 780, y + 10)), (S.dur, (1.55, 1260, y + 16))])
        S.night = 0.0
    return draw


# =================================================================== p4: the reliefs, the carts
def d007_reliefs(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_thebes_wall(sk, 'reliefs', t0=0.0, dur=3.6, seed=WALL_SEED, tod='raking', wall_pre=True, ink_from=0.3)
        t_war = S.t(TM.w(4, 'among the warriors'))
        t_carts = S.t(TM.w(4, 'carts pulled'))
        z, ox, oy = A['cam_oxcart']
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (1.6, (1.05, 920, 560)), (t_war, (1.6, 760, 770)),
                          (t_carts, (1.7, 1260, 790)), (S.dur, (2.1, ox - 40, oy - 10))])
        S.night = A['night']
    return draw


def d008_carts(TM):
    def draw(S):
        sk = S.sk
        A = SB.set_thebes_wall(sk, 'oxcarts', pre=True, seed=WALL_SEED, tod='raking')
        t_w = S.t(TM.w(4, 'women'))
        t_c = S.t(TM.w(4, 'children', after=TM.w(4, 'women')))
        t_inv = S.t(TM.w(4, 'Invaders'))
        cx, cy = A['child']
        sk.on(40)
        sk.at(t_c - 0.1)
        sk.red(ell(cx + 10, cy + 6, 74, 92, 230, 16), w=3.6, a=0.95, wob=0.8, dur=0.45)
        K.margin_note(sk, 'children?', cx - 150, cy - 190, size=60, t0=t_inv - 0.1, dur=0.5, font='hand',
                      point=(cx - 40, cy - 70), a=0.92)
        S.cam = ch0_keys([(0.0, (1.0, 960, 560)), (t_w, (1.06, 930, 540)), (t_inv, (1.2, cx + 40, cy + 40)),
                          (S.dur, (1.28, cx + 30, cy + 30))])
        S.night = A['night']
    return draw


# =================================================================== p5: the case file opens
SLIP_Y = 1022


def ch0_full_board(sk, TM, off, t_case=None, t_vic=None, t_six=None, t_four=None, pre=False):
    """the board of 009/010: burned map, the five name cards below, CASE FILE slip, the count slips, six pins, four
    suspect cards (times are shot times; pre=True: all there)"""
    m = ch0_burn_board(sk, TM, off, pre=True)
    ch0_name_cards(sk, pre=True, qmarks=[-1.0] * 5)
    i0, c0, p0 = len(sk.items), len(sk.colour), len(sk.papers)
    T = (lambda t: -5.0) if pre else (lambda t: t)
    B.slip(sk, 'CASE FILE: THE BRONZE AGE COLLAPSE', 960, 62, t=T(t_case), size=40)
    B.slip(sk, '1 VICTIM', 700, SLIP_Y, t=T(t_vic), size=36)
    vx = 700 - K.tw('1 VICTIM', 36, 'serif', 36 * 0.14) / 2 - 58
    sk.on(5.5)
    sk.at(T(t_vic) + 0.1)
    B.ingot_glyph(sk, vx, SLIP_Y, s=0.62)
    B.slip(sk, '6 SCENES', 960, SLIP_Y, t=T(t_six), size=36)
    B.slip(sk, '4 SUSPECTS', 1225, SLIP_Y, t=T(t_four), size=36)
    for i, key in enumerate(B.SCENES):
        B.pin(sk, key, T(t_six) + 0.14 * i, burn=False)
    for i, n in enumerate((1, 3, 2, 4)):
        B.card(sk, n, T(t_four) + 0.18 * i, dur=1.0)
    if pre:
        _pre_all(sk, i0, c0, p0)
    return m


def d009_case(TM):
    def draw(S):
        sk = S.sk
        off = S.shot.start
        t_case = S.t(TM.w(5, 'open a case file'))
        t_vic = S.t(TM.w(5, 'one victim'))
        t_six = S.t(TM.w(5, 'six crime scenes'))
        t_four = S.t(TM.w(5, 'four suspects'))
        ch0_full_board(sk, TM, off, t_case, t_vic, t_six, t_four)
        S.night = 0.3
        S.cam = ch0_keys([(0.0, (1.3, 960, NAME_ROW_Y - 60)), (t_case - 0.6, (1.0, 960, 820)),
                          (t_case + 0.4, (0.95, 960, 560)), (S.dur, (0.97, 960, 556))])
    return draw


def d010_accused(TM):
    def draw(S):
        sk = S.sk
        off = S.shot.start
        ch0_full_board(sk, TM, off, pre=True)
        S.night = 0.3
        t_run = S.t(TM.w(5, 'people running'))
        t_acc = S.t(TM.w(5, 'the accused'))
        t_less = S.t(TM.w(5, 'less like'))
        cx1 = (B.card_rect(1)[0] + B.card_rect(1)[2]) / 2
        sk.on(8.5)
        sk.at(t_acc)
        sk.add(seg((cx1 - 110, B.card_rect(1)[3] - 14), (cx1 + 110, B.card_rect(1)[3] - 16), 12), w=3.0, a=0.8, dur=0.35)
        K._text(sk, '?', B.card_rect(1)[0] + 56, B.card_rect(1)[1] + 96, size=110, font='hand', a=0.7, dur=0.35)
        sk.items[-1] = sk.items[-1][:-2] + (t_less, 0.35)
        # a second card lands over SUSPECT ONE's corner: an ox-cart carrying a family
        rng = np.random.default_rng(9)
        x0, y0, x1, y1 = 478, 520, 790, 752
        P = ink2.rot(K._rect(x0, y0, x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2), 0.06) + rng.normal(0, 0.7, (4, 2))
        T = t_run - 0.35
        sk.on(9.0)
        B.add_paper(sk, P, T, 0.18, L=9.0, off=(7, 12))
        sk.on(9.1)
        sk.items.append(('w', P, (236, 222, 190), 0.5, sk.layer, T, 0.18))
        sk.items.append(('s', np.vstack([P, P[:1]]), 1.4, 0.55, sk.layer, T + 0.05, 0.2))
        fam = CB.family_cart_items(0.0, 0.0, 0.0, s=0.5, f=1, L=9.3, speed=0.0)
        P_ = np.vstack([np.asarray(it[1], float) for it in fam if it[0] in ('s', 'w', 'k', 'f')])
        c = (P_[:, 0].min() + P_[:, 0].max()) / 2, P_[:, 1].max()
        fam = ch0_shift(fam, (x0 + x1) / 2 + 6 - c[0], y1 - 46 - c[1])
        for it in fam:
            sk.items.append(it[:-1] + (9.3 + (it[-1] - 9.3) * 0.01, T + 0.15, 0.3))
        sk.on(9.4)
        sk.items.append(('s', sk.wobble(seg((x0 + 40, y1 - 42), (x1 - 40, y1 - 42), 20), 0.3), 1.4, 0.7, sk.layer, T + 0.2,
                         0.2))
        B._pin_sprite(sk, (x0 + x1) / 2 + 8, y0 + 24, T, s=0.95, L=68.0)
        c1 = B.cam_card(1, 2.15)
        S.cam = ch0_keys([(0.0, c1), (t_run - 0.6, (2.2, c1[1] + 10, c1[2] + 10)),
                          (t_run + 0.6, (1.7, 450, 450)), (S.dur, (1.55, 455, 478))])
    return draw


# =================================================================== the title card
def d_title(TM):
    def draw(S):
        B.title_card(S.sk, 0.0, 3.2)
        S.cam = K.card_cam(S.dur, z1=1.04)
        S.night = 0.0
    return draw


def shots(TM):
    BS = B.BoardShot
    return [
        BS(0.0, d001_sea(TM), name='001 the sea burns', seed=11),
        BS(TM.w(1, 'and only one ancient') - 0.25, d002_nile(TM), name='002 the clean Nile', seed=11),
        Shot(TM.ps(2) - 0.25, d003_wall(TM), name='003 the wall', seed=12),
        Shot(TM.w(2, 'It accuses') - 0.25, d004_close(TM), name='004 the wall close', seed=13),
        Shot(TM.ps(3) - 0.25, d005_lift(TM), name='005 the names lift', seed=14),
        BS(TM.w(3, 'Five names') - 0.25, d006_names(TM), name='006 five name cards', seed=15),
        Shot(TM.ps(4) - 0.25, d007_reliefs(TM), name='007 the reliefs', seed=16),
        Shot(TM.w(4, 'and in the carts') - 0.25, d008_carts(TM), name='008 the ox-carts', seed=17),
        BS(TM.ps(5) - 0.25, d009_case(TM), name='009 the case file', seed=18),
        BS(TM.w(5, 'And by the end') - 0.25, d010_accused(TM), name='010 the accused', seed=19),
        Shot(TM.title_start(), d_title(TM), name='TITLE', seed=20),
    ]

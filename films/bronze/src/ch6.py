"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 6 "Suspect Four, the Inside Job", voice parts p81-p91.
Ground: clay. Every time comes from TM (ps / w); cuts fall on sentence ends (one on the comma's long pause in p82,
'needed tin, | and the tin came').

Shots
  card  FILE 6 (board.file_shot)
  8101 p81  the board (clay): FILE 5's sky threads still strung; close on the knot card; slips 'no face', 'no ships',
            'no weapon' pinned and struck through as named
  8102 p81  ('It is the system') the machine of FILE 1 returns on clay, gears turning; ONE MACHINE, MANY OWNERS
  8201 p82  Exhibit L: the tin ingot large, ringed in pencil; tag L tied on; on 'Every bronze blade' copper slides in,
            the two melt and a bronze blade draws out of them
  8202 p82  ('and the tin came') FILE 1's wide map: the tin routes redraw, long and thin; borders cross them, a small
            crown at each; 'no single king controlled them'
  8301 p83  the palace in plan at the centre, roads from field, harbour and mine converging; then its rooms fill as
            named: grain stores, workshops, soldiers, craftsmen, scribes
  8401 p84  the palace machine (TIN far left on a thin sea-lane belt, BRONZE, GUARDS, GRAIN, WORKERS, ROWERS,
            SOLDIERS): running; the sea-lane belt snaps, then each gear stops and the next cargo line snaps, one by
            one, as named; the camera tracks the failure along the chain
  8402 p84  ('Each failure') pull back: the whole machine stalled, every line slack; EACH FAILURE FEEDS THE NEXT
  8501 p85  a card: SYSTEMS COLLAPSE, then 'a recognisable pattern': four empty boxes
  8502 p85  ('The central government') the four lines letter and tick as named, each with a small ink sign
  8503 p86  the board on Greece: LINEAR B pinned by the palace pins; a ring
  8601 p86  ('Linear B was') a Linear B tablet large; its numerals, then its signs, fade to blank clay; the edges crumble
  8701 p87  Mycenae at dusk, a watch-fire on the wall
  8702 p87  ('At Mycenae') cutaway: the wall corner in new stone (about 1200 BCE), a hidden stairway down through the
            rock, the underground cistern with a lamp's glint; the camera descends with the stairs
  8801 p88  the DEFENCE sheet pinned on the board: 'a strong one'
  8802 p88  ('Saying that') the stalled machine: 'how it died' ... a pencil arrow from nowhere, rubbed out: 'what
            pushed it?'
  8901 p89  FILE 1's wide map: survivors' lapis pins as named: EGYPT, ASSYRIA, CYPRUS, TYRE, SIDON, BYBLOS; ships set
            out west from the Phoenician coast on 'soon grew rich'
  9001 p90  the board: the knot card, 'killed no one on its own'
  9002 p90  ('But it explains') the machine running; one hard blow on one gear and a shudder runs to every wheel,
            growing; AN AMPLIFIER
  9101 p91  the machine with every belt taut and cross-belts added: TOO CONNECTED TO FAIL SLOWLY
  9102 p91  ('Which brings us') the board: the sky threads wind back onto their card; verdigris threads run from the
            knot card to the other three; loose ends from the spools twist round them: the threads begin to tangle

Helpers (ch6_*): ch6_board (the clay board in FILE 5's end state), ch6_gear / ch6_machine_items (the palace machine:
gears that run, stop and drive belts that snap), ch6_crown, ch6_icon_*, ch6_coil (a loose thread wound round another).
From ch4: ch4_keys, ch4_wind, ch4_spool, ch4_defence, ch4_rings, ch4_shake. From ch1: the FILE 1 machine
(ch1_machine_items, ch1_running_machine) and its wide map (ch1_wide_map, ch1_ll, ch1_label, the tin routes).
"""
import math
import numpy as np
import ink2
from ink2 import seg, arc, ell, ellpoly, poly, quad, bez, smooth, rot
import myth
from myth import Shot, env, ss
import board as B
import cards as K
import sets_ba as SB
import props_ba as PB
import cast_ba as CB
import ch1
import ch4
from ch4 import ch4_keys, ch4_wind, ch4_spool, ch4_spool_prims, ch4_defence, ch4_rings, ch4_shake, _rect, _closed
from pal import OCHRE, TERRA, STONE, UMBERW, LINEN, WOOD, DARK, SKYW, GOLDW, DUSK, BRONZE

ink2.RED = np.array(B.VERDIGRIS, np.float32)

ALL = B.SCENES + ('egypt',)
INK = (43, 29, 20)
VERD = (62, 138, 120)
CLAYW = (190, 150, 112)
SKY_TH = [('hattusa', 12.0), ('ugarit', 7.0)]      # FILE 5: a thick thread to Hattusa, a thinner one to Ugarit


# ------------------------------------------------------------------ the board in FILE 6
def ch6_sky_threads(sk, wind_t=None, dur=1.3):
    """FILE 5's sky (ochre) threads: card 3 to Hattusa (thick) and Ugarit (thinner), and card 3 to card 1 (the dry
    ear to the prow). Already there; with wind_t they wind back onto card 3 from that time."""
    col = B.THREAD[3]
    a = B.card_anchor(3)
    ends = [(B._end('hattusa'), 12.0, None), (B._end('ugarit'), 7.0, None), (B.card_anchor(1, 'tr'), 9.0, 30.0)]
    for i, (b, w, sag) in enumerate(ends):
        P = B.thread_path(a, b, sag)

        def fn(v, P=P, w=w, i=i):
            u = v - 1000.0
            k = 0.0 if wind_t is None else B._ease((u - wind_t - 0.25 * i) / dur)
            if k >= 1:
                return []
            return [('line', ink2.cut(P, max(0.01, 1 - k)), w, col, 1.0, 'thread', 0.55)]
        B.add_colour(sk, fn, -1000.0, L=55.0 + 0.01 * i)
        B._pin_sprite(sk, *b, -1000.0, drop=False, L=67.0)
    if wind_t is not None:
        def spool(v):
            u = v - 1000.0
            tot = sum(B._ease((u - wind_t - 0.25 * i) / dur) for i in range(3)) / 3
            return ch4_spool_prims(3, col, tot, 4.0) if tot > 0 else []
        B.add_colour(sk, spool, -1000.0, L=56.0)


def ch6_board(sk, sky=True, defence=False, def_t=-1.0):
    """the clay board: map, pins, four cards, tags F and I, spools on cards 1 and 2 (ships, earth), FILE 5's sky
    threads (sky=True)"""
    an = B.board(sk, 0, 3, pre=True, ground='clay', pins=ALL, cards=(1, 2, 3, 4))
    B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
    B.tag(sk, 'I', 452, 548, pre=True, ang=-0.12)
    ch4_spool(sk, 1)
    ch4_spool(sk, 2)
    if sky:
        ch6_sky_threads(sk)
    if defence:
        ch6_defence(sk, def_t, pre=def_t < 0)
    return an


DEF6 = [('1.', 'describes how,'), ('2.', 'not what pushed it'), ('3.', '')]


def ch6_defence(sk, t0, pre=False, lines=0):
    return ch4_defence(sk, t0, pre=pre, lines=lines, rows=DEF6)


# ------------------------------------------------------------------ the palace machine
# name, centre, radius, colour
PG = [('TIN', (330, 560), 62, (170, 172, 168)),
      ('BRONZE', (1080, 560), 120, (196, 160, 100)),
      ('GUARDS', (1560, 380), 92, (176, 150, 120)),
      ('GRAIN', (2080, 600), 138, (214, 190, 120)),
      ('WORKERS', (2560, 330), 72, (184, 140, 104)),
      ('ROWERS', (2720, 760), 74, (160, 170, 150)),
      ('SOLDIERS', (2990, 470), 80, (176, 148, 112))]
# belts: a, b, width, label
PBELT = [(0, 1, 3.6, 'sea lane'), (1, 2, 5.0, ''), (2, 3, 5.0, ''), (3, 4, 5.0, ''), (3, 5, 5.0, ''), (3, 6, 5.0, '')]
EXTRA = [(1, 3, 4.0), (4, 6, 4.0), (5, 6, 4.0), (2, 4, 4.0), (6, 2, 4.0)]     # the tighter web (9101)


def ch6_gear(cx, cy, r, ang, col, L, a=1.0, jit=(0.0, 0.0)):
    cx, cy = cx + jit[0], cy + jit[1]
    n = max(10, int(r / 9))
    P = PB._gear_pts(cx, cy, r, n, ang)
    out = [('f', P, a, L), ('w', P, col, 0.55 * a, L), ('s', np.vstack([P, P[:1]]), 2.8, a, L + 0.005)]
    out.append(('s', ell(cx, cy, r * 0.62, r * 0.62, 0, 0), 1.4, 0.6 * a, L + 0.005))
    for k in range(5):
        aa = ang + k * 2 * math.pi / 5
        out.append(('s', seg((cx + r * 0.2 * math.cos(aa), cy + r * 0.2 * math.sin(aa)),
                             (cx + r * 0.6 * math.cos(aa), cy + r * 0.6 * math.sin(aa)), 4), 2.2, 0.85 * a, L + 0.006))
    H = ellpoly(cx, cy, r * 0.3, r * 0.3, 20)
    out += [('w', H, (120, 96, 72), 0.5 * a, L + 0.007), ('s', np.vstack([H, H[:1]]), 2.0, 0.9 * a, L + 0.007)]
    return out


def _spin(u, t_stop, d=0.8):
    """running time of a gear that stops (eased) at t_stop"""
    if t_stop is None or u <= t_stop:
        return u
    x = min(u, t_stop + d) - t_stop
    return t_stop + x - x * x / (2 * d)


def _belt_segs(pa, ra, pb, rb):
    return ch1._tangents(pa, ra, pb, rb)


def _hang_half(p_anchor, p_free, v, n=24):
    """one half of a snapped belt line, falling from its anchor: v seconds since the snap"""
    H0 = B._resample_n(seg(p_anchor, p_free, n), n)
    tang = H0[1] - H0[0]
    L_ = ink2.plen(H0)
    Hf = B._hang(H0[0], tang / (np.hypot(*tang) + 1e-9), min(L_ * 0.95, 60 + L_ * 0.35), n)
    x = min(1.0, v / 0.7)
    e = 1 - math.exp(-6 * x) * math.cos(8 * x) if x < 1 else 1.0
    f = np.linspace(0, 1, n)[:, None]
    lag = np.clip(e * (0.5 + 0.5 * f), 0, 1.1)
    Q = H0 + (Hf - H0) * lag
    # the line recoils: it shortens toward its anchor as it falls
    Q = ink2.cut(Q, max(0.05, 1 - 0.5 * min(1.0, x * 1.5)))
    return Q


def ch6_machine_items(u, stops=None, snaps=None, L=40, labels=True, jolts=None, extra=0.0, run=40.0, la=1.0,
                      belts=PBELT):
    """the palace machine at shot time u. stops {gear i: t}; snaps {belt j: t}; jolts f(i, u) -> (dx, dy) per gear;
    extra 0..1 draws the extra cross-belts of the tight web"""
    stops = stops or {}
    snaps = snaps or {}
    out = []
    angs = []
    for i, (nm, (cx, cy), r, col) in enumerate(PG):
        sp = _spin(u, stops.get(i))
        ang = 0.4 * i + (1 if i % 2 else -1) * run * sp / (r * 0.3) * 0.2
        angs.append(ang)
        jit = jolts(i, u) if jolts else (0.0, 0.0)
        out += ch6_gear(cx, cy, r, ang, col, L + i * 0.01, jit=jit)
        if labels:
            up = cy < 540
            out.append(('t', dict(txt=nm, x=cx, y=cy - r * 1.14 - 34 if up else cy + r * 1.14 + 40, size=44, font='serif',
                                  anchor='mm', red=False, track=44 * 0.14), 0.95 * la, 1.0, L + 3))
    allb = list(belts) + [(a, b, w, '') for (a, b, w) in EXTRA]
    for j, (a, b, w, what) in enumerate(allb):
        if j >= len(belts):
            k = min(1.0, max(0.0, extra * len(EXTRA) - (j - len(belts))))
            if k <= 0:
                continue
        else:
            k = 1.0
        pa, pb = np.array(PG[a][1], float), np.array(PG[b][1], float)
        ja = jolts(a, u) if jolts else (0.0, 0.0)
        jb = jolts(b, u) if jolts else (0.0, 0.0)
        pa, pb = pa + ja, pb + jb
        ra, rb = PG[a][2] * 0.3, PG[b][2] * 0.3
        ts = snaps.get(j)
        for (p1, p2) in _belt_segs(pa, ra, pb, rb):
            if ts is not None and u >= ts:
                v = u - ts
                mid = (p1 + p2) / 2
                fa = max(0.0, 1.0 - max(0.0, v - 1.2) / 1.0)
                for pe in (p1, p2):
                    Q = _hang_half(pe, mid, v)
                    if fa > 0:
                        out.append(('s', Q, w, 0.95 * fa, L + 2))
                    # a frayed stub stays at the pulley
                    st = ink2.cut(seg(pe, mid, 20), min(1.0, 26.0 / max(1.0, np.hypot(*(mid - pe)))))
                    out.append(('s', st, w, 0.95, L + 2))
                continue
            P = ink2.cut(seg(p1, p2, 30), max(0.01, k))
            out.append(('s', P, w, 0.95, L + 2))
            # moving belt marks while the driving gear turns
            running = stops.get(a) is None or u < stops[a] + 0.8
            if k >= 1 and w > 3 and running:
                Ln = ink2.plen(P)
                tg = (P[-1] - P[0]) / max(1e-6, Ln)
                nr = np.array([-tg[1], tg[0]])
                d = run * _spin(u, stops.get(a))
                for m in np.arange(d % 60, Ln, 60):
                    q = P[0] + tg * m
                    out.append(('s', np.array([q - nr * 4, q + nr * 4]), 1.6, 0.7, L + 2.1))
        if labels and what:
            mid = (pa + pb) / 2
            out.append(('t', dict(txt=what, x=float(mid[0]), y=float(mid[1]) - 46, size=44, font='serif_i', anchor='mm',
                                  red=False, track=0), 0.95 * la, 1.0, L + 3.1))
    return out


def ch6_machine_dyn(**kw):
    cache = {}

    def dyn(u):
        uq = round(u * 24) / 24
        if uq not in cache:
            cache[uq] = ch6_machine_items(uq, **kw)
        return cache[uq]
    return dyn


def ch6_clay(sk, x0=-700, width=4600):
    """the clay ground for the wide machine shots: set_ground's band plus plain clay wash above and below it (the
    camera pulls back to 0.6)"""
    SB.set_ground(sk, 'clay', pre=True, x0=x0, width=width)
    sk.on(0)
    sk.at(-1)
    sk.wash(_rect(x0 - 100, -1400, x0 + width + 100, -30), (190, 150, 112), a=0.45, dur=0.0)
    sk.wash(_rect(x0 - 100, 1110, x0 + width + 100, 2600), (190, 150, 112), a=0.45, dur=0.0)


# ------------------------------------------------------------------ small ink signs
def ch6_crown(sk, x, y, s=1.0, a=0.9):
    P = np.array([(x - 20 * s, y + 10 * s), (x - 22 * s, y - 10 * s), (x - 10 * s, y), (x, y - 16 * s), (x + 10 * s, y),
                  (x + 22 * s, y - 10 * s), (x + 20 * s, y + 10 * s)])
    sk.wash(np.vstack([P, P[:1]]), GOLDW, a=0.6)
    sk.add(np.vstack([P, P[:1]]), w=2.0 * s, a=a, wob=0.2)


def ch6_icon(sk, kind, x, y, s=1.0):
    """small ink signs for the checklist and the palace rooms"""
    if kind == 'crown':
        ch6_crown(sk, x, y, 1.4 * s)
    elif kind == 'jewel':
        sk.add(arc(x, y - 10 * s, 26 * s, 20 * s, 10, 170, 16), w=2.0, a=0.9)
        for k in range(5):
            a_ = math.radians(30 + 30 * k)
            px, py = x + 26 * s * math.cos(a_), y - 10 * s + 20 * s * math.sin(a_)
            sk.wash(ellpoly(px, py, 5 * s, 5 * s, 10), GOLDW, a=0.7)
            sk.add(_closed(ellpoly(px, py, 5 * s, 5 * s, 10)), w=1.4, a=0.9)
    elif kind == 'houses':
        for k, (dx, h) in enumerate(((-26, 26), (0, 34), (26, 20))):
            Bx = _rect(x + dx * s - 12 * s, y - h * s, x + dx * s + 12 * s, y + 12 * s)
            sk.wash(Bx, (226, 210, 176), a=0.5)
            sk.add(_closed(Bx), w=1.6, a=0.9)
    elif kind == 'tablet':
        T = smooth((x - 34 * s, y), (x - 20 * s, y - 14 * s), (x + 24 * s, y - 14 * s), (x + 36 * s, y), (x + 24 * s, y + 13 * s),
                   (x - 20 * s, y + 13 * s), (x - 34 * s, y))
        sk.wash(T, (204, 170, 128), a=0.6)
        sk.add(T, w=1.8, a=0.9)
        for k in range(4):
            sk.add(seg((x - 20 * s + 12 * k * s, y - 5 * s), (x - 16 * s + 12 * k * s, y + 5 * s)), w=1.3, a=0.85)
    elif kind == 'jar':
        J = smooth((x - 10 * s, y - 30 * s), (x - 22 * s, y - 10 * s), (x - 18 * s, y + 20 * s), (x, y + 28 * s), (x + 18 * s, y + 20 * s),
                   (x + 22 * s, y - 10 * s), (x + 10 * s, y - 30 * s))
        sk.wash(J, TERRA, a=0.5)
        sk.add(J, w=1.8, a=0.9)
        sk.add(seg((x - 12 * s, y - 30 * s), (x + 12 * s, y - 30 * s)), w=1.8, a=0.9)
    elif kind == 'anvil':
        Pv = np.array([(x - 30 * s, y - 14 * s), (x + 34 * s, y - 14 * s), (x + 20 * s, y - 2 * s), (x + 10 * s, y), (x + 14 * s, y + 18 * s),
                       (x - 14 * s, y + 18 * s), (x - 10 * s, y), (x - 22 * s, y - 4 * s)])
        sk.wash(Pv, (120, 110, 100), a=0.5)
        sk.add(_closed(Pv), w=1.8, a=0.9)
        sk.add(seg((x + 20 * s, y - 40 * s), (x + 4 * s, y - 22 * s)), w=3.0, a=0.9)
        sk.add(_closed(_rect(x + 14 * s, y - 50 * s, x + 32 * s, y - 38 * s)), w=1.8, a=0.9)
    elif kind == 'spear':
        for dx in (-10, 10):
            sk.add(seg((x + dx * s, y + 30 * s), (x + dx * s + 6 * s, y - 30 * s)), w=2.0, a=0.9)
            tip = np.array([(x + dx * s + 6 * s, y - 44 * s), (x + dx * s + 1 * s, y - 28 * s), (x + dx * s + 11 * s, y - 28 * s)])
            sk.inkfill(tip)
        sh = ellpoly(x - 18 * s, y + 6 * s, 16 * s, 16 * s, 16)
        sk.wash(sh, (176, 150, 110), a=0.6)
        sk.add(_closed(sh), w=1.8, a=0.9)
    elif kind == 'pot':
        Pp = smooth((x - 22 * s, y - 20 * s), (x - 26 * s, y + 4 * s), (x - 12 * s, y + 22 * s), (x + 12 * s, y + 22 * s), (x + 26 * s, y + 4 * s),
                    (x + 22 * s, y - 20 * s))
        sk.wash(Pp, (200, 150, 100), a=0.55)
        sk.add(Pp, w=1.8, a=0.9)
        sk.add(ell(x, y - 20 * s, 22 * s, 5 * s, 0, 4), w=1.6, a=0.9)


# ------------------------------------------------------------------ a loose thread wound round another (9102)
def ch6_coil(base, f0, f1, amp, turns, n=240):
    """a path that coils round the polyline `base` between fractions f0 and f1 of its length"""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(base, axis=0).T))])
    s = np.linspace(d[-1] * f0, d[-1] * f1, n)
    x = np.interp(s, d, base[:, 0])
    y = np.interp(s, d, base[:, 1])
    P = np.stack([x, y], 1)
    tg = np.gradient(P, axis=0)
    tg /= (np.hypot(tg[:, 0], tg[:, 1])[:, None] + 1e-9)
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    t = np.linspace(0, 1, n)
    A = amp * np.minimum(1.0, t * 4)
    return P + nr * (A * np.sin(t * turns * 2 * math.pi))[:, None]


# ------------------------------------------------------------------ the shots
def shots(TM):
    S_ = []
    BS = B.BoardShot

    def T(k, ph):
        return TM.w(k, ph) - 0.25

    S_.append(B.file_shot(TM.card_start(81), 6))

    # 8101 ---------------------------------------------------------------- no face, no ships, no weapon
    t8102 = T(81, 'It is the')

    def d8101(S):
        sk = S.sk
        ch6_board(sk)
        x0, y0, x1, y1 = B.card_rect(4)
        rows = [('no face', 'face', 600), ('no ships', 'ships', 675), ('no weapon', 'weapon', 750)]
        for txt, ph, y in rows:
            tt = S.t(TM.w(81, ph))
            b = B.slip(sk, txt, 1250, y, t=tt - 0.35, size=40, L=9.0)
            sk.on(9.5)
            sk.at(tt + 0.15)
            sk.add(seg((b[0] - 6, (b[1] + b[3]) / 2 + 4), (b[2] + 6, (b[1] + b[3]) / 2 - 2)), w=4.0, a=0.95, wob=0.5, dur=0.25)
        S.cam = ch4_keys([(0.0, (1.25, 1350, 600)), (1.0, (1.4, 1480, 730)), (S.dur, (1.6, 1520, 760))])
    S_.append(BS(TM.card_end(81), d8101, '8101 suspect four: no face, no ships, no weapon', seed=8101))

    # 8102 ---------------------------------------------------------------- the machine of many owners
    t8201 = TM.ps(82) - 0.25

    def d8102(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True, x0=-500, width=3000)
        t_own = S.t(TM.w(81, 'many owners'))
        t_sys = S.t(TM.w(81, 'system itself'))
        dyn = ch1.ch1_running_machine()
        sk.on(80)
        K._halo(sk, 'ONE MACHINE, MANY OWNERS', 1000, 46, 52, 'serif', 'mm', track=52 * 0.14, pad=10)
        K._text(sk, 'ONE MACHINE, MANY OWNERS', 1000, 46, size=52, track=52 * 0.14, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (t_own - 0.2, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (t_own - 0.25, 0.2)
        K._halo(sk, 'the system itself', 1000, 1040, 44, 'serif_i', 'mm', pad=8)
        K._text(sk, 'the system itself', 1000, 1040, size=44, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (t_sys - 0.1, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (t_sys - 0.15, 0.2)
        S.dyn = lambda u: dyn(u + 3.0)
        S.cam = ch4_keys([(0.0, (1.15, 820, 560)), (t_own - 0.6, (0.95, 960, 540)), (S.dur, (0.86, 1010, 540))])
    S_.append(Shot(t8102, d8102, '8102 the machine with many owners', seed=8102))

    # 8201 ---------------------------------------------------------------- Exhibit L: tin, then bronze
    t8202 = T(82, 'and the tin came')
    XB, YB, SB_ = 900, 560, 1.6

    def d8201(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True, x0=-500, width=3000)
        tl = S.t(TM.w(82, 'Exhibit L'))
        tb = S.t(TM.w(82, 'Every bronze'))
        tn = S.t(TM.w(82, 'needed tin'))
        tx = XB + 210 * SB_
        # the pencil ring from FILE 1, round the tin
        sk.on(70)
        sk.at(-1)
        ring = ell(tx, YB, 150, 104, 200, 26)
        sk.items.append(('s', sk.wobble(ring, 1.0), 2.2, 0.55, 70, -1.0, 0.0))
        i_ring = len(sk.items) - 1
        k0, k1 = tb + 0.2, tn + 0.5

        def forge(u):
            k = 0.0 if u < k0 else min(1.0, (u - k0) / (k1 - k0))
            return PB.bronze_items(k, XB, YB, SB_, L=40, labels=True)
        h = B.tag(sk, 'L', tx + 150, YB + 150, t0=tl - 0.1, tie=(tx + 105 * 0.62 * SB_, YB - 40 * 0.62 * SB_), s=1.3,
                  dur=1.0)
        B.remove(sk, h, k0 - 0.1, 0.4)
        sk.outs.append((i_ring, i_ring + 1, k0 - 0.1, 0.4))
        sk.on(80)
        K._text(sk, 'every bronze blade needed tin', XB, 900, size=48, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tn - 0.6, 0.4)
        S.dyn = forge
        S.cam = ch4_keys([(0.0, (2.0, tx, YB + 30)), (tl + 1.2, (1.9, tx - 20, YB + 40)), (k0, (1.15, XB + 60, YB + 80)),
                          (S.dur, (1.1, XB, YB + 100))])
    S_.append(BS(TM.ps(82) - 0.25, d8201, '8201 Exhibit L: tin, then bronze', seed=8201))

    # 8202 ---------------------------------------------------------------- the tin routes: no single king
    t8301 = TM.ps(83) - 0.25

    def d8202(S):
        sk = S.sk
        ch1.ch1_wide_map(sk, pre=True)
        rng = np.random.default_rng(8)
        sk.on(1.2)
        Ps = B._sheet_poly(ch1.STRIP, rng, 1.0)
        B.add_paper(sk, Ps, -1.0, 0.0, L=1.2, off=(8, 12))
        for (cx, cy) in ((ch1.STRIP[0] + 22, ch1.STRIP[1] + 22), (ch1.STRIP[2] - 22, ch1.STRIP[1] + 22),
                         (ch1.STRIP[0] + 22, ch1.STRIP[3] - 22), (ch1.STRIP[2] - 22, ch1.STRIP[3] - 22)):
            B._pin_sprite(sk, cx, cy, -1.0, s=0.8, drop=False)
        ch1.ch1_wreck_mark(sk, -1.0, label=True)
        myth.predrawn(sk, 0)
        tm = S.t(TM.w(82, 'mines'))
        th = S.t(TM.w(82, 'hundreds'))
        tt = S.t(TM.w(82, 'thousands'))
        tr = S.t(TM.w(82, 'along routes'))
        tk = S.t(TM.w(82, 'no single king'))
        sk.on(4)
        Pt = smooth(*[ch1.ch1_ll(*p) for p in ch1.TAURUS_ROUTE])
        kx, ky = ch1.ch1_ll(*ch1.KESTEL)
        sk.at(tm - 0.2)
        sk.inkfill(ellpoly(kx, ky, 10, 10, 12), dur=0.1)
        sk.add(Pt, w=6.0, a=0.95, wob=0.3, dur=0.9)
        sk.inkfill(B._arrowhead(Pt, 20), dur=0.1)
        sk.on(5)
        ch1.ch1_label(sk, 'hundreds of km', kx + 30, ky - 70, size=64, caps=False, t=th, anchor='lm')
        Pa = smooth(*[ch1.ch1_ll(*p) for p in ch1.ASIA_ROUTE], n=400)
        sk.on(4)
        da = max(2.0, tr - tt + 0.6)
        n_d = 110
        seglen = len(Pa) // n_d
        for k in range(n_d):
            Q = Pa[k * seglen: k * seglen + max(2, int(seglen * 0.6))]
            if len(Q) > 1:
                sk.items.append(('s', Q, 8.0, 0.92, sk.layer, tt - 0.3 + da * k / n_d, da / n_d))
        sk.at(tt - 0.3 + da)
        sk.inkfill(B._arrowhead(Pa, 26), dur=0.1)
        mx, my = ch1.ch1_ll(*ch1.MUSH)
        sk.at(tt - 0.35)
        sk.inkfill(ellpoly(mx, my, 12, 12, 12), dur=0.1)
        sk.on(5)
        ch1.ch1_label(sk, 'thousands of km', mx - 120, my + 120, size=76, caps=False, t=tt)
        # borders crossing the long route, a small crown at each: many owners along the way
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Pa, axis=0).T))])
        fr = [0.1, 0.27, 0.42, 0.57, 0.72, 0.86]
        for i, f in enumerate(fr):
            s0 = d[-1] * (1 - f)
            j = int(np.searchsorted(d, s0))
            j = min(len(Pa) - 2, max(1, j))
            p = Pa[j]
            tg = Pa[j + 1] - Pa[j - 1]
            tg = tg / (np.hypot(*tg) + 1e-9)
            nr = np.array([-tg[1], tg[0]])
            tb_ = tr + 0.15 * i
            sk.on(4.6)
            for q in range(5):
                a_ = p + nr * (-100 + 44 * q)
                sk.items.append(('s', sk.wobble(seg(a_, a_ + nr * 24, 6), 0.3), 3.6, 0.85, 4.6, tb_ + 0.04 * q, 0.06))
            sk.at(tb_ + 0.2)
            ch6_crown(sk, *(p + nr * 130), s=2.2)
        sk.on(6)
        ch1.ch1_label(sk, 'no single king controlled them', 2560, 800, size=88, caps=False, t=tk - 0.1)
        # build 1 QC: the pull-back ran in under a second between 'hundreds' and 'thousands'; spread it out
        S.cam = ch4_keys([(0.0, (1.3, 1060, 450)), (max(0.5, th - 0.4), (1.2, 1180, 430)),
                          (tt + 1.3, (0.68, 1820, 480)), (S.dur, (0.58, 1930, 540))])
    S_.append(BS(t8202, d8202, '8202 the tin routes: no single king', seed=8202))

    # 8301 ---------------------------------------------------------------- the palace at the centre
    t8401 = TM.ps(84) - 0.25

    def d8301(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True, x0=-400, width=2800)
        tc = S.t(TM.w(83, 'centre of'))
        # outer world: field strips, a harbour, a mine, with roads converging on the palace
        sk.on(3)
        sk.at(0.1)
        rng = np.random.default_rng(83)
        for (x, y) in ((170, 200), (240, 260), (150, 330)):
            Q = rot(_rect(x - 70, y - 22, x + 70, y + 22), (x, y), 0.2)
            sk.wash(Q, (176, 168, 110), a=0.4, dur=0.3)
            sk.add(_closed(Q), w=1.6, a=0.7, dur=0.2)
            for k in range(5):
                sk.add(rot(seg((x - 60, y - 14 + 7 * k), (x + 60, y - 14 + 7 * k), 6), (x, y), 0.2), w=0.9, a=0.4, dur=0.05)
        K._text(sk, 'fields', 200, 390, size=38, font='serif_i', dur=0.2)
        # harbour: a quay and a ship
        sk.add(smooth((1600, 900), (1700, 860), (1880, 870)), w=2.0, a=0.8, dur=0.3)
        sk.wash(smooth((1600, 900), (1700, 860), (1880, 870), (1960, 880), (1960, 1100), (1600, 1100)), (150, 170, 166), a=0.25, dur=0.3)
        for wy in (930, 970, 1010):
            sk.add(seg((1660, wy), (1760, wy)), w=1.0, a=0.4, dur=0.05)
        K._text(sk, 'harbour', 1760, 1000, size=38, font='serif_i', dur=0.2)
        # mine: a hill with a shaft
        sk.add(smooth((1560, 260), (1660, 150), (1760, 120), (1860, 230)), w=2.2, a=0.8, dur=0.3)
        sk.add(_closed(_rect(1690, 190, 1720, 230)), w=1.8, a=0.9, dur=0.1)
        K._text(sk, 'mines', 1720, 290, size=38, font='serif_i', dur=0.2)
        K._text(sk, 'villages', 300, 960, size=38, font='serif_i', dur=0.2)
        for hx_ in (250, 300, 350):
            sk.add(_closed(_rect(hx_ - 18, 880, hx_ + 18, 910)), w=1.8, a=0.8, dur=0.1)
        myth.predrawn(sk, 0)
        # the palace plan
        cx, cy = 960, 540
        rooms = {'hall': (cx - 130, cy - 110, cx + 130, cy + 110),
                 'grain': (cx - 460, cy - 260, cx - 210, cy - 40),
                 'work': (cx + 210, cy - 260, cx + 460, cy - 40),
                 'soldiers': (cx - 460, cy + 40, cx - 210, cy + 260),
                 'craft': (cx + 210, cy + 40, cx + 460, cy + 260),
                 'scribes': (cx - 120, cy + 170, cx + 120, cy + 300)}
        sk.on(8)
        outer = _rect(cx - 500, cy - 300, cx + 500, cy + 330)
        sk.at(1.5)
        sk.occ(outer, dur=0.4)
        sk.wash(outer, (226, 206, 170), a=0.4, dur=0.6)
        sk.at(0.3)
        sk.add(_closed(outer), w=3.4, a=0.95, wob=0.4, dur=0.6)
        for nm, r in rooms.items():
            sk.add(_closed(_rect(*r)), w=2.6 if nm != 'hall' else 3.6, a=0.95, wob=0.4, dur=0.25)
        # the hearth in the hall, four columns
        sk.add(ell(cx, cy, 44, 44, 0, 6), w=2.4, a=0.9, dur=0.2)
        sk.wash(ellpoly(cx, cy, 36, 36, 20), (232, 168, 92), a=0.5, dur=0.4)
        for dx in (-70, 70):
            for dy in (-60, 60):
                sk.inkfill(ellpoly(cx + dx, cy + dy, 10, 10, 12), a=0.85, dur=0.1)
        # corridors to the hall (double lines)
        for (a_, b_) in (((cx - 210, cy - 150), (cx - 130, cy - 60)), ((cx + 210, cy - 150), (cx + 130, cy - 60)),
                         ((cx - 210, cy + 150), (cx - 130, cy + 60)), ((cx + 210, cy + 150), (cx + 130, cy + 60)),
                         ((cx, cy + 170), (cx, cy + 110))):
            a_, b_ = np.array(a_, float), np.array(b_, float)
            dvec = (b_ - a_) / np.hypot(*(b_ - a_))
            nr = np.array([-dvec[1], dvec[0]]) * 12
            sk.add(seg(a_ + nr, b_ + nr), w=1.6, a=0.8, dur=0.1)
            sk.add(seg(a_ - nr, b_ - nr), w=1.6, a=0.8, dur=0.1)
        
        # roads from the world converging on the palace on 'centre of everything'
        for (p, q) in (((300, 300), (cx - 500, cy - 200)), ((1700, 260), (cx + 500, cy - 200)),
                       ((1700, 880), (cx + 500, cy + 250)), ((330, 870), (cx - 500, cy + 250))):
            sk.at(tc - 0.3)
            P = quad(p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 40), q)
            sk.add(P, w=3.0, a=0.9, wob=0.5, dur=0.6)
            sk.inkfill(B._arrowhead(P, 18), dur=0.1)
        # the rooms fill as named
        named = [('grain', 'grain stores', 'grain stores', 'jar'), ('work', 'workshops', 'workshops', 'anvil'),
                 ('soldiers', 'soldiers', 'soldiers', 'spear'), ('craft', 'craftsmen', 'craftsmen', 'pot'),
                 ('scribes', 'read and write', 'scribes', 'tablet')]
        for key, ph, lab, icon in named:
            tt = S.t(TM.w(83, ph))
            x0, y0, x1, y1 = rooms[key]
            sk.on(9)
            sk.at(tt - 0.15)
            sk.wash(_rect(x0 + 4, y0 + 4, x1 - 4, y1 - 4), VERD, a=0.18, dur=0.4)
            ix, iy = (x0 + x1) / 2, (y0 + y1) / 2 - (14 if key != 'scribes' else 22)
            if icon == 'jar':
                for dx in (-60, 0, 60):
                    ch6_icon(sk, 'jar', ix + dx, iy - 10, 1.2)
            else:
                ch6_icon(sk, icon, ix, iy - 6, 1.4)
            K._text(sk, lab, ix, y1 - 28, size=38, font='serif_i', dur=0.2)
        S.cam = ch4_keys([(0.0, (0.95, 960, 560)), (tc + 0.8, (1.0, 960, 550)), (S.t(TM.w(83, 'grain stores')), (1.35, 760, 430)),
                          (S.t(TM.w(83, 'soldiers')), (1.3, 960, 520)), (S.t(TM.w(83, 'read and')), (1.25, 960, 640)),
                          (S.dur, (1.2, 960, 640))])
    S_.append(Shot(TM.ps(83) - 0.25, d8301, '8301 the palace at the centre of everything', seed=8301))

    # 8401 ---------------------------------------------------------------- lose a sea lane: the machine fails link by link
    t8402 = T(84, 'Each failure')

    def p84(S):
        return dict(
            lane=S.t(TM.w(84, 'lose a sea')), tin=S.t(TM.w(84, 'tin stops')), notin=S.t(TM.w(84, 'no tin')),
            bronze=S.t(TM.w(84, 'no bronze')), guard=S.t(TM.w(84, 'guard the')), grain=S.t(TM.w(84, 'no grain')),
            workers=S.t(TM.w(84, 'workers')), rowers=S.t(TM.w(84, 'rowers')), soldiers=S.t(TM.w(84, 'soldiers')))

    def fail_plan(t):
        stops = {0: t['tin'], 1: t['bronze'], 2: t['guard'], 3: t['grain'], 4: t['workers'] + 0.1,
                 5: t['rowers'] + 0.1, 6: t['soldiers'] + 0.1}
        snaps = {0: t['lane'] + 0.2, 1: t['bronze'] + 0.5, 2: t['guard'] + 0.4, 3: t['workers'] - 0.1,
                 4: t['rowers'] - 0.1, 5: t['soldiers'] - 0.1}
        return stops, snaps

    def d8401(S):
        sk = S.sk
        ch6_clay(sk)
        t = p84(S)
        stops, snaps = fail_plan(t)
        mdyn = ch6_machine_dyn(stops=stops, snaps=snaps)
        pops = []
        for j, ts_ in snaps.items():
            a_, b_ = PBELT[j][0], PBELT[j][1]
            m_ = (np.array(PG[a_][1], float) + np.array(PG[b_][1], float)) / 2
            pops.append(ch4_rings(m_[0], m_[1], ts_, r1=70, n=2, L=45, life=0.9, w=3.0, sy=1.0))
        S.dyn = lambda u: mdyn(u) + [it for f in pops for it in f(u)]
        sk.on(80)
        notes = [('no tin', 0, t['notin']), ('no bronze', 1, t['bronze']), ('no guards', 2, t['guard'] + 0.3),
                 ('no grain', 3, t['grain']), ('no workers', 4, t['workers'] + 0.2), ('no rowers', 5, t['rowers'] + 0.2),
                 ('no soldiers', 6, t['soldiers'] + 0.2)]
        for txt, i, tt in notes:
            nm, (cx, cy), r, _ = PG[i]
            up = cy < 540
            y = cy + r * 1.14 + 44 if up else cy - r * 1.14 - 40
            K._halo(sk, txt, cx, y, 46, 'serif_i', 'mm', pad=8)
            K._text(sk, txt, cx, y, size=46, font='serif_i', dur=0.2)
            sk.items[-1] = sk.items[-1][:-2] + (tt, 0.2)
            sk.items[-2] = sk.items[-2][:-2] + (tt - 0.05, 0.15)
        K._halo(sk, 'efficient while it works', 700, 200, 50, 'serif_i', 'mm', pad=10)
        K._text(sk, 'efficient while it works', 700, 200, size=50, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (0.2, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (0.15, 0.2)
        S.cam = ch4_keys([(0.0, (0.8, 1150, 520)), (t['lane'] - 0.3, (0.85, 820, 540)), (t['notin'], (0.85, 820, 560)),
                          (t['bronze'], (0.85, 1120, 520)), (t['guard'], (0.85, 1500, 500)), (t['grain'], (0.82, 1900, 540)),
                          (t['workers'], (0.8, 2300, 520)), (t['rowers'], (0.8, 2450, 560)), (S.dur, (0.8, 2550, 540))])
    S_.append(Shot(TM.ps(84) - 0.25, d8401, '8401 lose a sea lane: the machine fails link by link', seed=8401))

    # 8402 ---------------------------------------------------------------- each failure feeds the next
    t8501 = TM.ps(85) - 0.25
    ALLSTOP = ({i: -10.0 for i in range(len(PG))}, {j: -10.0 for j in range(len(PBELT))})

    def d8402(S):
        sk = S.sk
        ch6_clay(sk)
        S.dyn = ch6_machine_dyn(stops=ALLSTOP[0], snaps=ALLSTOP[1])
        tf = S.t(TM.w(84, 'Each failure'))
        sk.on(80)
        K._halo(sk, 'EACH FAILURE FEEDS THE NEXT', 1660, 1060, 76, 'serif', 'mm', track=76 * 0.12, pad=14)
        K._text(sk, 'EACH FAILURE FEEDS THE NEXT', 1660, 1060, size=76, track=76 * 0.12, dur=0.5)
        sk.items[-1] = sk.items[-1][:-2] + (tf + 0.1, 0.5)
        sk.items[-2] = sk.items[-2][:-2] + (tf, 0.3)
        # a chain of small arrows along the machine, link to link
        sk.on(81)
        for i, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 6))):
            pa, pb = np.array(PG[a][1], float), np.array(PG[b][1], float)
            q0 = pa + (pb - pa) * 0.25 + (0, -150)
            q1 = pa + (pb - pa) * 0.75 + (0, -150)
            P = quad(q0, (q0 + q1) / 2 + (0, -50), q1)
            sk.at(tf + 0.3 + 0.25 * i)
            sk.red(P, w=5.0, dur=0.3)
            sk.redfill(B._arrowhead(P, 22), dur=0.1)
        S.cam = ch4_keys([(0.0, (0.72, 1600, 560)), (S.dur, (0.6, 1660, 600))])
    S_.append(Shot(t8402, d8402, '8402 each failure feeds the next', seed=8402))

    # 8501 / 8502 ---------------------------------------------------------- the checklist
    t8502 = T(85, 'The central')
    CL = [('central rule gone', 'central government', 'crown'), ('the rich and their luxuries gone', 'the rich', 'jewel'),
          ('towns shrink', 'towns shrink', 'houses'), ('writing dies', 'the writing', 'tablet')]
    CARD = (360, 110, 1560, 980)

    def checklist(sk, S, head_t, box_t, line_ts):
        SB.set_ground(sk, 'clay', pre=True, x0=-400, width=2800)
        x0, y0, x1, y1 = CARD
        sk.on(4)
        sk.at(-1)
        sk.wash(_rect(x0 + 10, y0 + 14, x1 + 10, y1 + 14), (70, 52, 40), a=0.3, dur=0.0)
        sk.on(5)
        sk.occ(_rect(x0, y0, x1, y1), dur=0.0)
        sk.wash(_rect(x0, y0, x1, y1), (250, 244, 230), a=0.35, dur=0.0)
        sk.add(_closed(_rect(x0, y0, x1, y1)), w=1.8, a=0.85, dur=0.0)
        sk.add(_closed(_rect(x0 + 22, y0 + 22, x1 - 22, y1 - 22)), w=1.0, a=0.45, dur=0.0)
        sk.on(6)
        K._text(sk, 'SYSTEMS COLLAPSE', 960, y0 + 110, size=70, track=70 * 0.14, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (head_t, 0.4)
        sk.items.append(('r', sk.wobble(seg((700, y0 + 162), (1220, y0 + 162)), 0.4), 3.2, 0.95, 6, head_t + 0.4, 0.3))
        for i in range(4):
            y = y0 + 280 + i * 155
            bx = x0 + 110
            sk.items.append(('s', sk.wobble(_closed(_rect(bx - 28, y - 28, bx + 28, y + 28)), 0.3), 2.2, 0.9, 6, box_t + 0.15 * i, 0.2))
            sk.items.append(('s', sk.wobble(seg((bx + 60, y + 40), (x1 - 90, y + 40)), 0.3), 1.0, 0.35, 6, box_t + 0.15 * i, 0.2))
            if line_ts is None:
                continue
            txt, ph, icon = CL[i]
            tt = line_ts[i]
            K._text(sk, txt, bx + 80, y, size=54, font='serif_i', anchor='lm', dur=0.3)
            sk.items[-1] = sk.items[-1][:-2] + (tt - 0.1, 0.3)
            sk.at(tt + 0.2)
            ch6_icon(sk, icon, x1 - 150, y, 1.2)
            sk.at(tt + 0.35)
            sk.red(np.array([(bx - 18, y + 2), (bx - 4, y + 18), (bx + 26, y - 26)]), w=5.0, dur=0.25)

    def d8501(S):
        sk = S.sk
        checklist(sk, S, S.t(TM.w(85, 'call this')) - 0.2, S.t(TM.w(85, 'recognisable')) - 0.1, None)
        S.cam = ch4_keys([(0.0, (1.3, 960, 300)), (S.t(TM.w(85, 'recognisable')), (1.15, 960, 420)), (S.dur, (1.1, 960, 470))])
    S_.append(Shot(TM.ps(85) - 0.25, d8501, '8501 a systems collapse: a recognisable pattern', seed=8501))

    t8503 = TM.ps(86) - 0.25

    def d8502(S):
        sk = S.sk
        lts = [S.t(TM.w(85, ph)) for _, ph, _ in CL]
        checklist(sk, S, -1.0, -1.0, lts)
        S.cam = ch4_keys([(0.0, (1.1, 960, 470)), (lts[0], (1.18, 960, 430)), (lts[2], (1.18, 960, 560)),
                          (S.dur, (1.22, 960, 640))])
    S_.append(Shot(t8502, d8502, '8502 rule, riches, towns, writing', seed=8502))

    # 8503 ---------------------------------------------------------------- Greece: Linear B
    t8601 = T(86, 'Linear B was')

    def d8503(S):
        sk = S.sk
        ch6_board(sk)
        tg = S.t(TM.w(86, 'Greece'))
        sk.on(9)
        mx, my = B.pin_xy('mycenae')
        B.slip(sk, 'LINEAR B', 760, 560, t=tg - 0.2, size=40, L=9.0)
        sk.at(tg + 0.2)
        sk.red(ell(648, 440, 64, 48, 200, 20), w=4.0, dur=0.5)
        S.cam = ch4_keys([(0.0, (1.8, 700, 470)), (S.dur, (2.15, 690, 480))])
    S_.append(BS(t8503, d8503, '8503 it fits Greece: Linear B', seed=8503))

    # 8601 ---------------------------------------------------------------- the tablet fades to blank clay
    t8701 = TM.ps(87) - 0.25
    TX, TY, TS = 960, 520, 3.4

    def d8601(S):
        sk = S.sk
        SB.set_ground(sk, 'clay', pre=True, x0=-400, width=2800)
        full = PB.tablet_linearb_items(TX, TY, s=TS, L=40, broken=False)
        n0 = len(PB.tablet_linearb_items(TX, TY, s=TS, L=40, broken=False, rows=0))
        base = full[:n0 - 1] + full[n0 - 1:n0 + 1] + full[-1:]
        signs = full[n0 + 1:-1]
        for it in base:
            sk.items.append(it + (-1.0, 0.0))
        P_all = np.vstack([it[1] for it in base if it[0] in ('s', 'w', 'f', 'k')])
        x0, y0 = P_all.min(0)
        x1, y1 = P_all.max(0)
        tbk = S.t(TM.w(86, "bookkeeper's"))
        tc = S.t(TM.w(86, 'nothing left'))
        tsc = S.t(TM.w(86, 'nobody left'))
        tg = S.t(TM.w(86, 'simply let'))
        sk.on(80)
        K._halo(sk, "LINEAR B: a bookkeeper's script", 960, 200, 52, 'serif_i', 'mm', pad=10)
        K._text(sk, "LINEAR B: a bookkeeper's script", 960, 200, size=52, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tbk - 0.2, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (tbk - 0.25, 0.2)
        # each sign fades in its turn: the right end (the counts) first, then the rest from right to left
        rng = np.random.default_rng(86)
        when = []
        for it in signs:
            cxs = float(np.mean(it[1][:, 0])) if it[0] in ('s', 'w', 'f', 'k', 'p') else x1
            f = (cxs - x0) / max(1.0, x1 - x0)
            if f > 0.72:
                t = tc + (1 - f) * 2.0 + rng.uniform(0, 0.3)
            else:
                t = tsc + (tg - tsc + 0.6) * (0.72 - f) / 0.72 + rng.uniform(0, 0.3)
            when.append(t)

        def fade(u):
            out = []
            for it, t in zip(signs, when):
                k = 1.0 - min(1.0, max(0.0, (u - t) / 0.7))
                if k <= 0:
                    continue
                if it[0] in ('s', 'r', 'p'):
                    out.append(it[:3] + (it[3] * k,) + it[4:])
                elif it[0] == 'w':
                    out.append(it[:3] + (it[3] * k,) + it[4:])
                elif it[0] == 't':
                    out.append(it[:2] + (it[2] * k,) + it[3:])
                else:
                    out.append(it[:2] + (it[2] * k,) + it[3:])
            return out
        h = y1 - y0
        # the edges crumble a little at the end
        crumbs = [(x0 + (x1 - x0) * f, y0 + h * (0.2 + 0.6 * rng.random()), rng.uniform(8, 16)) for f in (0.03, 0.06, 0.95, 0.97, 0.5)]

        def crumble(u):
            out = []
            for i, (x, y, rr) in enumerate(crumbs):
                v = u - tg - 0.1 * i
                if v <= 0:
                    continue
                yy = y + 300 * v * v
                if yy > 1200:
                    continue
                P = ellpoly(x + (i - 2) * 20 * v, yy, rr, rr * 0.7, 8)
                out += [('w', P, PB.CLAY2, 0.7, 50), ('s', _closed(P), 1.6, 0.9, 50.1)]
            return out
        S.dyn = lambda u: fade(u) + crumble(u)
        sk.on(80)
        K._text(sk, 'nothing left to count', 960, 880, size=46, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tc - 0.1, 0.3)
        S.cam = ch4_keys([(0.0, (1.0, 960, 500)), (tc, (1.08, 1060, 520)), (tsc, (1.1, 920, 520)), (S.dur, (1.15, 900, 540))])
    S_.append(Shot(t8601, d8601, '8601 Linear B fades to blank clay', seed=8601))

    # 8701 ---------------------------------------------------------------- Mycenae: trouble coming
    t8702 = T(87, 'At Mycenae')

    def d8701(S):
        sk = S.sk
        an = SB.set_citadel(sk, 'wide', pre=True, state='lived', tod='dusk')
        S.night = 0.3
        gx, gy = an['gate']

        def fire(u):
            fl = 0.8 + 0.2 * math.sin(u * 13) * math.sin(u * 7 + 1)
            out = []
            for (x, y) in ((560, 520), (1580, 470)):
                out.append(('w', ellpoly(x, y - 10, 70 * fl, 54 * fl, 16), ink2.GLOW, 0.9, 50))
                out.append(('w', ellpoly(x, y - 10, 34 * fl, 26 * fl, 14), (240, 190, 110), 0.5, 50.5))
                out.append(('w', ellpoly(x, y - 16, 18, 34 * fl, 12), (240, 150, 70), 0.9, 51))
                out.append(('s', smooth((x - 14, y + 4), (x - 10, y - 30 * fl), (x, y - 52 * fl), (x + 8, y - 26), (x + 14, y + 4)), 2.0, 0.8, 51.1))
                for q in range(3):
                    v = (u * 0.5 + q / 3) % 1.0
                    out.append(('w', ellpoly(x + 10 * math.sin(v * 6 + q), y - 30 - v * 140, 8 + 16 * v, 6 + 12 * v, 10),
                                (150, 140, 130), 0.3 * (1 - v), 52))
            return out
        S.dyn = fire
        sk.on(80)
        K.caption(sk, 'MYCENAE', x=260, y=960, safe=False, font='serif', t0=0.3, dur=0.3)
        S.cam = myth.drift(1.02, (960, 560), 1.12, (gx + 120, 520), S.dur)
    S_.append(Shot(TM.ps(87) - 0.25, d8701, '8701 Mycenae: trouble coming', seed=8701))

    # 8702 ---------------------------------------------------------------- the hidden stairway and the cistern
    t8801 = TM.ps(88) - 0.25

    def d8702(S):
        sk = S.sk
        t12 = S.t(TM.w(87, 'twelve hundred'))
        ts = S.t(TM.w(87, 'hidden stairway'))
        tr_ = S.t(TM.w(87, 'the rock'))
        tc = S.t(TM.w(87, 'underground cistern'))
        tw = S.t(TM.w(87, 'their water'))
        tsg = S.t(TM.w(87, 'a siege'))
        GY = 430
        sk.on(0)
        sk.at(-1)
        sk.wash(_rect(-600, -600, 3600, GY), SKYW, a=0.25, dur=0.0)
        # rock in section below the ground line
        rock = _rect(-600, GY, 3600, 2400)
        sk.wash(rock, (176, 150, 120), a=0.5, dur=0.0)
        rng = np.random.default_rng(87)
        for _ in range(200):
            x, y = rng.uniform(-550, 3550), rng.uniform(GY + 40, 2350)
            sk.add(arc(x, y, rng.uniform(20, 60), rng.uniform(8, 20), rng.uniform(0, 180), rng.uniform(200, 340), 10),
                   w=1.2, a=0.35, dur=0.0)
        sk.add(seg((-600, GY), (3600, GY), 80), w=3.0, a=0.95, dur=0.0)
        # the old wall, big blocks in courses
        WX0, WX1, WH = 150, 950, 280
        sk.on(2)
        sk.occ(_rect(WX0, GY - WH, WX1, GY), dur=0.0)
        sk.wash(_rect(WX0, GY - WH, WX1, GY), (200, 190, 168), a=0.55, dur=0.0)
        sk.add(_closed(_rect(WX0, GY - WH, WX1, GY)), w=2.6, a=0.95, dur=0.0)
        for yy in (GY - 94, GY - 188):
            sk.add(seg((WX0, yy), (WX1, yy), 20), w=1.6, a=0.6, dur=0.0)
        for r in range(3):
            x = WX0 + rng.uniform(20, 90)
            while x < WX1 - 50:
                sk.add(seg((x, GY - 94 * r), (x + rng.uniform(-8, 8), GY - 94 * (r + 1)), 6), w=1.4, a=0.55, dur=0.0)
                x += rng.uniform(90, 150)
        myth.predrawn(sk, 0)
        # the new stretch of wall, around 1200 BCE: lighter stone, inking in
        sk.on(3)
        sk.at(t12 - 0.6)
        NX0, NX1 = WX1, 1320
        sk.occ(_rect(NX0, GY - WH, NX1, GY), dur=0.3)
        sk.wash(_rect(NX0, GY - WH, NX1, GY), (230, 220, 194), a=0.55, dur=0.5)
        sk.add(np.array([(NX0, GY - WH), (NX1, GY - WH), (NX1, GY)]), w=2.6, a=0.95, dur=0.5)
        for yy in (GY - 94, GY - 188):
            sk.add(seg((NX0, yy), (NX1, yy), 20), w=1.6, a=0.6, dur=0.15)
        for x in (1040, 1150, 1250):
            sk.add(seg((x, GY), (x, GY - 94), 4), w=1.4, a=0.55, dur=0.05)
        sk.on(80)
        K._halo(sk, 'about 1200 BCE', 1135, GY - WH - 50, 48, 'serif_i', 'mm', pad=8)
        K._text(sk, 'about 1200 BCE', 1135, GY - WH - 50, size=48, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (t12, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (t12 - 0.05, 0.2)
        # the stairway: a narrow corbelled passage stepping down through the rock from inside the new wall
        sx, sy = 1180.0, GY
        flo = [(sx, sy)]
        while flo[-1][1] < GY + 760:
            x_, y_ = flo[-1]
            flo += [(x_ + 44, y_), (x_ + 44, y_ + 38)]
        flo = np.array(flo, float)
        ceil = flo + (-34.0, -140.0)
        passage = np.vstack([flo, ceil[::-1]])
        sk.on(4)
        sk.at(ts - 0.2)
        sk.occ(passage, dur=0.4)
        sk.wash(passage, (96, 80, 66), a=0.5, dur=1.2)
        sk.add(flo, w=2.8, a=0.95, dur=max(1.0, tc - ts))
        sk.at(ts)
        sk.add(ceil, w=2.2, a=0.85, dur=max(1.0, tc - ts))
        P = flo
        sk.on(80)
        K._halo(sk, 'a hidden stairway', 1500, 900, 50, 'serif_i', 'rm', pad=8)
        K._text(sk, 'a hidden stairway', 1500, 900, size=50, font='serif_i', anchor='rm', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (ts + 0.3, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (ts + 0.25, 0.2)
        # the cistern chamber at the foot of the stairs
        ex, ey = P[-1]
        cx0, cx1, cy0, cy1 = ex + 40, ex + 520, ey - 230, ey + 160
        sk.on(4.5)
        sk.at(tc - 0.3)
        ch = np.vstack([np.array([(cx0, cy1), (cx0, cy0 + 80)]), arc((cx0 + cx1) / 2, cy0 + 80, (cx1 - cx0) / 2, 80, 180, 360, 24),
                        np.array([(cx1, cy1)])])
        sk.occ(ch, dur=0.3)
        sk.wash(ch, (96, 80, 66), a=0.5, dur=0.6)
        sk.add(np.vstack([ch, ch[:1]]), w=2.8, a=0.95, dur=0.6)
        wl = ey + 30
        water = _rect(cx0 + 3, wl, cx1 - 3, cy1 - 3)
        sk.wash(water, (70, 96, 104), a=0.75, dur=0.8)
        sk.add(seg((cx0, wl), (cx1, wl), 30), w=2.0, a=0.9, dur=0.4)
        sk.add(seg((ex, ey), (cx0, ey), 6), w=2.4, a=0.9, dur=0.15)
        sk.on(80)
        K._halo(sk, 'an underground cistern', (cx0 + cx1) / 2, cy1 + 60, 50, 'serif_i', 'mm', pad=8)
        K._text(sk, 'an underground cistern', (cx0 + cx1) / 2, cy1 + 60, size=50, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tc + 0.3, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (tc + 0.25, 0.2)

        def lamp(u):
            if u < tc:
                return []
            a = min(1.0, (u - tc) / 0.6)
            fl = 0.85 + 0.15 * math.sin(u * 11)
            lx, ly = ex + 20, ey - 50
            out = [('w', ellpoly(lx, ly, 90 * fl, 70 * fl, 18), (236, 196, 120), 0.4 * a, 60),
                   ('w', ellpoly(lx, ly + 4, 8, 12 * fl, 10), (240, 170, 80), 0.9 * a, 61)]
            for k in range(3):
                gx_ = cx0 + 150 + 110 * k + 12 * math.sin(u * 2 + k)
                out.append(('p', seg((gx_ - 34, wl + 24 + 16 * k), (gx_ + 34, wl + 24 + 16 * k), 6), 2.6, 0.7 * a, 62))
            return out
        S.dyn = lamp
        S.cam = ch4_keys([(0.0, (1.0, 760, 400)), (t12 + 0.4, (1.0, 900, 420)), (ts, (0.9, 1250, 640)),
                          (tc, (0.92, 1600, 960)), (tw, (1.0, 1760, 1060)), (S.dur, (1.05, 1800, 1100))])
    S_.append(Shot(t8702, d8702, '8702 the hidden stairway to the cistern', seed=8702))

    # 8801 ---------------------------------------------------------------- the defence: a strong one
    t8802 = T(88, 'Saying that')

    def d8801(S):
        sk = S.sk
        ch6_board(sk)
        td = S.t(TM.w(88, 'the defence'))
        tsg = S.t(TM.w(88, 'strong one'))
        box = ch6_defence(sk, max(0.35, td - 0.4))
        x0, y0, x1, y1 = box
        sk.on(9)
        sk.at(tsg)
        sk.add(seg((x0 + 70, y0 + 108), (x1 - 70, y0 + 106)), w=2.4, a=0.9, wob=0.5, dur=0.25)
        K._text(sk, 'a strong one', (x0 + x1) / 2, y1 - 40, size=36, font='serif_i', dur=0.25)
        S.cam = ch4_keys([(0.0, (1.2, 800, 640)), (td, (1.5, 760, 740)), (S.dur, (1.7, 750, 760))])
    S_.append(BS(TM.ps(88) - 0.25, d8801, '8801 the defence: a strong one', seed=8801))

    def d8802(S):
        sk = S.sk
        ch6_clay(sk)
        S.dyn = ch6_machine_dyn(stops=ALLSTOP[0], snaps=ALLSTOP[1], la=0.8)
        th = S.t(TM.w(88, 'describes how'))
        tp = S.t(TM.w(88, 'what pushed'))
        sk.on(80)
        K._halo(sk, 'describes how it died', 1500, 1060, 70, 'serif_i', 'mm', pad=12)
        K._text(sk, 'describes how it died', 1500, 1060, size=70, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (th - 0.1, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (th - 0.15, 0.2)
        # a pencil arrow from nowhere toward the first link, drawn and then rubbed out; a question mark stays
        a0 = np.array([-260.0, 40.0])
        a1 = np.array([600.0, 470.0])
        Pa = quad(a0, (a0 + a1) / 2 + (40, -160), a1)

        def arrow(u):
            if u < tp - 0.9:
                return []
            k = min(1.0, (u - tp + 0.9) / 0.7)
            fade = max(0.0, 1 - max(0.0, u - tp - 0.4) / 0.7)
            if fade <= 0:
                return []
            Q = ink2.cut(Pa, max(0.02, k))
            out = [('s', Q, 7.0, 0.95 * fade, 82)]
            if k >= 1:
                out.append(('k', B._arrowhead(Pa, 40), 0.95 * fade, 82))
            return out
        S.dyn = (lambda d1: lambda u: d1(u) + arrow(u))(S.dyn)
        K._halo(sk, 'what pushed it?', 420, 660, 80, 'serif_i', 'mm', pad=12)
        K._text(sk, 'what pushed it?', 420, 660, size=80, font='serif_i', dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tp + 0.2, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (tp + 0.15, 0.2)
        S.cam = ch4_keys([(0.0, (0.78, 1300, 560)), (tp - 1.0, (0.8, 1150, 540)), (S.dur, (0.84, 1050, 520))])
    S_.append(Shot(t8802, d8802, '8802 what pushed it?', seed=8802))

    # 8901 ---------------------------------------------------------------- the survivors
    t9001 = TM.ps(90) - 0.25

    def d8901(S):
        sk = S.sk
        ch1.ch1_wide_map(sk, pre=True)
        myth.predrawn(sk, 0)
        surv = [('EGYPT', (31.25, 30.1), 'Egypt', (36, 6, 'lm')), ('ASSYRIA', (43.2, 36.0), 'Assyria', (0, -50, 'mm')),
                ('CYPRUS', (33.2, 35.0), 'Cyprus', (0, -46, 'mm')), ('TYRE', (35.2, 33.27), 'Tyre', (130, 40, 'lm')),
                ('SIDON', (35.37, 33.56), 'Sidon', (130, -4, 'lm')), ('BYBLOS', (35.65, 34.12), 'Byblos', (110, -50, 'lm'))]
        for nm, ll, ph, (dx, dy, anc) in surv:
            x, y = ch1.ch1_ll(*ll)
            tt = S.t(TM.w(89, ph))
            B._pin_sprite(sk, x, y, tt - 0.2, kind='lapis', s=1.0, L=65.0)
            sk.on(5)
            if abs(dx) > 100:
                sk.at(tt)
                sk.add(seg((x + dx - 12, y + dy), (x + 10, y)), w=1.4, a=0.7, dur=0.2)
            ch1.ch1_label(sk, nm, x + dx, y + dy, size=40, t=tt, anchor=anc)
        tw = S.t(TM.w(89, 'weakened'))
        tr = S.t(TM.w(89, 'grew rich'))
        ex, ey = ch1.ch1_ll(31.25, 30.1)
        ch1.ch1_label(sk, 'weakened, survived', ex + 36, ey + 46, size=36, caps=False, t=tw + 0.2, anchor='lm')
        sk.on(5)
        sk.at(S.t(TM.w(89, 'not total')))
        K._halo(sk, 'not total', 960, 110, 54, 'serif_i', 'mm', pad=10)
        K._text(sk, 'not total', 960, 110, size=54, font='serif_i', dur=0.3)
        # ships set out west from the coast
        bx, by = ch1.ch1_ll(35.3, 33.6)
        route = smooth((bx - 30, by + 10), (bx - 200, by + 60), (bx - 500, by + 80), (bx - 820, by + 60), n=80)

        def ships(u):
            out = []
            for i in range(3):
                v = u - tr - 0.5 * i
                if v <= 0:
                    continue
                f = min(1.0, v / 4.0)
                d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(route, axis=0).T))])
                s0 = d[-1] * f * (1 - 0.15 * i)
                x = np.interp(s0, d, route[:, 0])
                y = np.interp(s0, d, route[:, 1]) + 40 * (i - 1)
                out += PB.ship_items('merchant', x, y, 0.16, f=-1, u=u, L=70 + i, bob=0.5, wake=0.4, a=min(1.0, v / 0.3))[0]
            return out
        S.dyn = ships
        S.cam = ch4_keys([(0.0, (1.1, 900, 620)), (S.t(TM.w(89, 'Egypt was')), (1.25, 900, 820)),
                          (S.t(TM.w(89, 'Assyria')), (1.05, 1250, 600)), (S.t(TM.w(89, 'Cyprus')), (1.25, 1050, 620)),
                          (S.t(TM.w(89, 'Phoenician')), (1.5, 1040, 660)), (tr, (1.4, 960, 640)), (S.dur, (1.3, 900, 620))])
    S_.append(BS(TM.ps(89) - 0.25, d8901, '8901 the survivors', seed=8901))

    # 9001 ---------------------------------------------------------------- killed no one on its own
    t9002 = T(90, 'But it explains')

    def d9001(S):
        sk = S.sk
        ch6_board(sk, defence=True)
        tk = S.t(TM.w(90, 'killed no'))
        x0, y0, x1, y1 = B.card_rect(4)
        B.slip(sk, 'killed no one', 1290, 760, t=tk - 0.2, size=40, L=9.0)
        B.slip(sk, 'on its own', 1290, 820, t=tk + 0.6, size=40, L=9.0)
        S.cam = ch4_keys([(0.0, (1.2, 1400, 640)), (S.dur, (1.5, 1470, 760))])
    S_.append(BS(TM.ps(90) - 0.25, d9001, '9001 suspect four killed no one on its own', seed=9001))

    # 9002 ---------------------------------------------------------------- a few hard blows did not stay small
    t9101 = TM.ps(91) - 0.25
    HOPS = {3: 0, 2: 1, 5: 1, 4: 1, 6: 1, 1: 2, 0: 3}      # belt-hops from the struck gear (GRAIN)

    def d9002(S):
        sk = S.sk
        ch6_clay(sk)
        tb = S.t(TM.w(90, 'hard blows'))
        tc = S.t(TM.w(90, 'tightly connected'))
        tsm = S.t(TM.w(90, 'not stay'))
        hits = [tb - 0.1, tb + 0.35]

        def jolt(i, u):
            dx = dy = 0.0
            for h in hits:
                v = u - h - 0.18 * HOPS[i]
                if 0 < v < 1.6:
                    amp = (5 + 7 * HOPS[i]) * math.exp(-2.2 * v)
                    dx += amp * math.sin(v * 41 + i)
                    dy += amp * 0.6 * math.sin(v * 37 + 2 * i)
            return (dx, dy)
        S.dyn = ch6_machine_dyn(jolts=jolt)
        gx, gy = PG[3][1]
        rings = [ch4_rings(gx, gy, h, r1=240, n=2, L=60, life=1.0, w=4.0, sy=1.0) for h in hits]
        far = [ch4_rings(PG[i][1][0], PG[i][1][1], hits[0] + 0.18 * HOPS[i], r1=120 + 40 * HOPS[i], n=1, L=60, life=1.2,
                         w=3.0, sy=1.0) for i in range(len(PG)) if i != 3]
        S.dyn = (lambda d1: lambda u: d1(u) + [it for f in rings + far for it in f(u)])(S.dyn)
        sk.on(80)
        K._halo(sk, 'a few hard blows', gx, gy - 260, 56, 'serif_i', 'mm', pad=10)
        K._text(sk, 'a few hard blows', gx, gy - 260, size=56, font='serif_i', dur=0.3)
        sk.items[-1] = sk.items[-1][:-2] + (tb, 0.3)
        sk.items[-2] = sk.items[-2][:-2] + (tb - 0.05, 0.2)
        K._halo(sk, 'AN AMPLIFIER', 1660, 1080, 84, 'serif', 'mm', track=84 * 0.14, pad=14)
        K._text(sk, 'AN AMPLIFIER', 1660, 1080, size=84, track=84 * 0.14, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tsm - 0.1, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (tsm - 0.15, 0.25)
        sk.items.append(('r', sk.wobble(seg((1330, 1140), (1990, 1140), 30), 0.4), 4.0, 0.95, 80, tsm + 0.4, 0.4))
        base = ch4_keys([(0.0, (0.8, 1900, 560)), (tb, (0.85, 2000, 560)), (tc, (0.68, 1700, 580)), (S.dur, (0.62, 1660, 600))])
        S.cam = ch4_shake(base, [(h, 6.0, 0.8) for h in hits])
    S_.append(Shot(t9002, d9002, '9002 a few hard blows did not stay small', seed=9002))

    # 9101 ---------------------------------------------------------------- too connected to fail slowly
    t9102 = T(91, 'Which brings')

    def d9101(S):
        sk = S.sk
        ch6_clay(sk)
        tt = S.t(TM.w(91, 'too connected'))
        cache = {}

        def dyn(u):
            uq = round(u * 24) / 24
            if uq not in cache:
                cache[uq] = ch6_machine_items(uq + 5.0, extra=min(1.0, max(0.0, (uq - 0.3) / 2.6)), run=55.0)
            return cache[uq]
        S.dyn = dyn
        sk.on(80)
        K._halo(sk, 'TOO CONNECTED TO FAIL SLOWLY', 1660, 1070, 76, 'serif', 'mm', track=76 * 0.12, pad=14)
        K._text(sk, 'TOO CONNECTED TO FAIL SLOWLY', 1660, 1070, size=76, track=76 * 0.12, dur=0.4)
        sk.items[-1] = sk.items[-1][:-2] + (tt - 0.1, 0.4)
        sk.items[-2] = sk.items[-2][:-2] + (tt - 0.15, 0.25)
        S.cam = ch4_keys([(0.0, (0.62, 1660, 600)), (S.dur, (0.7, 1700, 580))])
    S_.append(Shot(TM.ps(91) - 0.25, d9101, '9101 too connected to fail slowly', seed=9101))

    # 9102 ---------------------------------------------------------------- back to the board: the threads tangle
    def d9102(S):
        sk = S.sk
        B.board(sk, 0, 3, pre=True, ground='clay', pins=ALL, cards=(1, 2, 3, 4))
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        B.tag(sk, 'I', 452, 548, pre=True, ang=-0.12)
        ch6_defence(sk, -1.0, pre=True, lines=2)
        ch4_spool(sk, 1)
        ch4_spool(sk, 2)
        tb = S.t(TM.w(91, 'back to the board'))
        ttg = S.t(TM.w(91, 'started to tangle'))
        ch6_sky_threads(sk, wind_t=0.25, dur=1.1)
        # the system's threads: from the knot card to each of the other three cards
        a4 = B.card_anchor(4)
        ends = [(B.card_anchor(3, 'bl'), 20.0), (B.card_anchor(1, 'br'), None), (B.card_anchor(2, 'tr'), 40.0)]
        paths = []
        for i, (b, sag) in enumerate(ends):
            th = B.thread(sk, 'c4', b, tb - 0.2 + 0.35 * i, 0.9, 4, sag=sag)
            paths.append(th['P'])
        # loose ends from the spools (and the sky spool) twist round the verdigris threads
        loose = [(1, paths[1], 0.92, 0.55), (2, paths[2], 0.96, 0.62), (3, paths[0], 0.9, 0.3)]
        for i, (n, base, f0, f1) in enumerate(loose):
            col = B.THREAD[n]
            C = ch6_coil(base[::-1], 1 - f0, 1 - f1 if f1 < 1 - f0 else 1 - f0 + 0.3, 20, 5 + 2 * i)
            src = np.array(B.card_anchor(n), float)
            lead = quad(src, (src + C[0]) / 2 + (0, 60), C[0], 20)
            Pc = np.vstack([lead, C])
            t0 = ttg - 0.9 + 0.3 * i

            def fn(v, Pc=Pc, col=col):
                k = B._ease(v / 1.4)
                return [('line', ink2.cut(Pc, max(0.01, k)), 8.0, col, 1.0, 'thread', 0.5)]
            B.add_colour(sk, fn, t0, L=57.0 + 0.01 * i)
        S.cam = ch4_keys([(0.0, (1.5, 1450, 380)), (tb - 0.3, (1.3, 1350, 450)), (ttg - 0.8, (1.05, 1000, 540)),
                          (S.dur, (1.0, 960, 540))])
    S_.append(BS(t9102, d9102, '9102 the threads begin to tangle', seed=9102))
    return S_

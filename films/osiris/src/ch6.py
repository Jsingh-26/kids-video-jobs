"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER VI "The Judge of the Dead", voice parts p69-p78.

The Contendings end on the painted papyrus (tag PAPYRUS CHESTER BEATTY I): Isis leads Set in bound and he kneels,
the white crown comes down on Horus (p69), then Horus on the throne and Isis's arms raised in joy. Set in Ra's sky boat
as the storm breaks (p70, S10 thunder), the two lands divided HORUS / SET (tag SHABAKA STONE: the version that splits
the land), and the film's own voice on the late Set: the old relief of Set spearing the serpent at the prow, his figure
hacked out on 'simply evil'. The verdict on earth (p71): a living king cut in relief labelled HORUS, a dead one behind
him labelled OSIRIS; the succession card (father to son; the brother's arrow struck out). Down through the soil into
the Duat (p72): OSIRIS ENTHRONED in his kiosk, umber-black face, crook and flail; then the bust, a god who stays dead.
Three burials in a row (p73): a king's chamber, an official's coffin, a papyrus with 'the Osiris' and a blank for the
name. The Hall of Two Truths on the neater papyrus (tag BOOK OF THE DEAD): heart and feather on the balance (p74), the
forty-two judges inking left to right, Thoth's verdict over Ani (Budge's words on a slip), Ammit waiting (p75), Horus
leading Ani by the hand to Osiris with Isis and Nephthys behind (p76). Then the film's own voice: the wall with THE
EMPTY REGISTER (p77), 'felled', 'on his side', 'drowned' on a slip, the camera hurrying down to the kites over the bier
(the waking); and the tomb in section under the black field (p78): a coffin, a tomb wall with a band left blank, the
barley tray shaped like Osiris sprouting in the dark while the ONE BLUE FLOOD BAND rises over the field above (the
accent's last flood use). The last shot holds that frame and cuts clean to ch7's desk insets at TM.ps(79) - 0.25.

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers (prefixed ch6_): ch6_hud / ch6_hud_dyn (screen-fixed overlay: tag, slips, word strip), ch6_slip (a quote on a
paper slip), ch6_static / ch6_move (finished drawings as dynamic items), ch6_split (a wall.py figure split by part
role / tag), ch6_hall (the Hall of Two Truths papyrus, each piece inked at its own time), ch6_relief (a one-register
limestone panel), ch6_chamber (the tomb cut in the soil section), ch6_coffin, ch6_sarcophagus, ch6_wood_coffin,
ch6_roll (the papyrus with the name blank), ch6_scar (the hacked-out patch over a relief figure).
"""
import math
import numpy as np
import ink2
from ink2 import seg, arc, ellpoly, smooth, at_time, Sketch
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets_eg as SE
import cast_eg as CA
import props_eg as PR
import wall as WL
from pal import (OCHRE, SAND, SIENNA, UMBERW, STONE, LIMESTONE, OSIRISW, LINENW, PAPYRUS)

TAU = 2 * math.pi
HUD_L = 400
WOOD = (150, 108, 72)
SHAB = 'SHABAKA STONE, c. 710 BCE'


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def _pre(sk, i0, i1=None):
    myth.predrawn(sk, i0, i1)


def ch6_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws, as dynamic items"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch6_move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1]); p['x'] += dx; p['y'] += dy
            out.append(('t', p) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def _txt(sk, txt, x, y, size, t, font='serif', a=1.0, anchor='mm', track=0.0, L=None, d=0.3):
    pay = dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, red=False, track=track)
    sk.items.append(('t', pay, a, sk.layer if L is None else L, t, d))


def ch6_split(fig, keep):
    """(the part of a wall.py figure whose parts pass keep(role, tag), the rest); details stay with the rest"""
    a = [p for p in fig['parts'] if keep(p[2], p[3])]
    b = [p for p in fig['parts'] if not keep(p[2], p[3])]
    return dict(fig, parts=a, details=[]), dict(fig, parts=b)


# ======================================================================= the overlay (tag, slips)
def ch6_hud(tag=None, night=False, slips=(), extra=None, seed=3):
    """timed items in SCREEN coordinates: the source tag (whole from the first frame) and quote slips"""
    sk = Sketch(seed)
    sk.on(HUD_L)
    if tag:
        if night:
            sk.at(-1.0)
            sk.glow(ellpoly(300, 992, 250, 62, 28), a=0.75, dur=0.01)
        sk.at(0.0)
        CE.ink_tag(sk, tag, t0=0.0)
    for sl in slips:
        ch6_slip(sk, **sl)
    if extra:
        extra(sk)
    return myth.soften_fades(sk.items)


def ch6_hud_dyn(items, cam, fade=None):
    """u -> the overlay items at u, mapped into the world for the camera at u (fixed on the screen).
    fade: optional f(u) -> 0..1 multiplier for every item's alpha except the tag's (index-free: by layer > HUD_L+1)"""
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        k = 1.0 if fade is None else fade(u)
        out = []
        for it in at_time(items, u):
            L = it[-1]
            if fade is not None and L >= HUD_L + 1:
                if k <= 0.01:
                    continue
                it = _alpha(it, k)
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


def _alpha(it, k):
    if it[0] in ('s', 'r'):
        return it[:3] + (it[3] * k,) + it[4:]
    if it[0] == 'w':
        return it[:3] + (it[3] * k,) + it[4:]
    if it[0] in ('k', 't', 'q', 'f'):
        return it[:2] + (it[2] * k,) + it[3:]
    return it


def ch6_slip(sk, lines, ref, times, translator=CE.TR_BD, y0=58, size=58, t_on=None, quotes=True, L=None):
    """a quotation on a small paper slip (screen coords): the slip at t_on, each line whole and fast at its time;
    reference + translator lower right with the blue rule under them"""
    lines = list(lines)
    if quotes:
        lines[0] = '\u2018' + lines[0]
        lines[-1] = lines[-1] + '\u2019'
    t_on = times[0] - 0.15 if t_on is None else t_on
    ws = [C.tw(l, size, 'serif_i') for l in lines]
    rs = 34
    rtxt = ref + ', ' + translator
    rw = C.tw(rtxt, rs, 'serif_i')
    W_ = max(max(ws), rw * 1.12) + 120
    lh = size * 1.22
    Hh = len(lines) * lh + 34 + rs + 34
    x0, x1 = 960 - W_ / 2, 960 + W_ / 2
    y1 = y0 + Hh
    L = HUD_L + 1 if L is None else L
    sk.items.append(('f', _rect(x0, y0, x1, y1), 1.0, L, t_on, 0.3))
    sk.items.append(('w', _rect(x0, y0, x1, y1), tuple(LINENW), 0.35, L, t_on, 0.3))
    for a, w in ((0, 1.6), (7, 0.9)):
        sk.items.append(('s', _closed(_rect(x0 + a, y0 + a, x1 - a, y1 - a)), w, 0.9, L + 0.2, t_on, 0.25))
    for k, (l, t) in enumerate(zip(lines, times)):
        y = y0 + 30 + lh * (k + 0.5)
        pay = dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', red=False, track=0)
        sk.items.append(('t', pay, 1.0, L + 0.5, t, 0.3))
    yr = y1 - 34 - rs / 2
    tr = times[-1] + 0.2
    pay = dict(txt=rtxt, x=x1 - 40, y=yr, size=rs, font='serif_i', anchor='rm', red=False, track=0)
    sk.items.append(('t', pay, 0.95, L + 0.5, tr, 0.3))
    L0 = sk.layer
    sk.on(L + 0.6)
    CE.blue_rule(sk, x1 - 40 - rw / 2, yr + 26, w=min(160, rw * 0.5), t0=tr + 0.2, dur=0.3)
    sk.on(L0)
    return (x0, y0, x1, y1)


def _finish(S, hud, *dyns, fade=None):
    hd = ch6_hud_dyn(hud, S.cam, fade=fade)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            out = out + list(d(u))
        return out
    S.dyn = dyn


# ======================================================================= papyrus helpers
def _paint(sk, fig, t, d, L, neat=True, line=2.4):
    sk.on(L)
    WL.paint(sk, fig, t, d, line=line, neat=neat)


def _fig_dyn(fig, L, dx=0.0, dy=0.0, line=2.4):
    its = WL.fig_items(fig, L, line, neat=True)
    return ch6_move(its, dx, dy) if (dx or dy) else its


# ======================================================================= the Hall of Two Truths (BD papyrus)
HALL = dict(x0=-260, x1=5300, y0=60, h=860, umber=0.42, seed=6)


def ch6_hall_geo():
    y0, h = HALL['y0'], HALL['h']
    iy0, iy1 = y0 + 30, y0 + h - 30            # inside the painted borders
    jb = iy0 + 150
    base = iy1 - 18
    H = (base - jb - 40) / 1.25
    sx = 1500.0
    kx = 4300.0
    return dict(jb=jb, base=base, H=H, ani=700.0, scale=sx, anubis=sx - H * 0.66, thoth=sx + H * 1.05,
                ammit=sx + H * 2.2, kiosk=kx, osiris=kx - H * 0.12, isis=kx + H * 0.35, neph=kx + H * 0.6,
                horus_end=kx - H * 1.0, ani_end=kx - H * 1.38, cy=y0 + h / 2)


def ch6_hall(sk, when, L=0):
    """the hall on the umber papyrus. when: {piece: ink time (shot time; <= -5 = drawn before the shot)}; pieces
    left out are not drawn. pieces: ground, judges, ani, anubis, scale, heart, feather, thoth, ammit, kiosk, osiris,
    isis, nephthys. Returns the geometry (ch6_hall_geo)."""
    G = ch6_hall_geo()
    H, base = G['H'], G['base']
    x0, x1, y0, h = HALL['x0'], HALL['x1'], HALL['y0'], HALL['h']
    pre_ranges = []

    def run(name, fn):
        if name not in when:
            return
        t = when[name]
        i0 = len(sk.items)
        fn(max(t, -4.0))
        if t <= -5:
            pre_ranges.append((i0, len(sk.items)))

    def ground(t):
        sk.on(L)
        WL.papyrus_ground(sk, x0, x1, y0, y0 + h, t, 1.2, seed=HALL['seed'], umber=HALL['umber'])
        sk.on(L + 2)
        ix0, ix1 = x0 + 20, x1 - 20
        for yy in (G['jb'], base):
            sk.items.append(('s', sk.wobble(seg((ix0 + 10, yy), (ix1 - 10, yy)), 0.3), 1.8, 0.85, L + 2, t + 0.3, 0.6))
    run('ground', ground)

    def judges(t):
        xs = np.linspace(x0 + 120, x1 - 120, 42)
        jH = 120
        figs = [WL.judge(xj, G['jb'], jH, -1, z=k) for k, xj in enumerate(xs)]
        sk.on(L + 4)
        WL.paint(sk, figs, t, 4.2, line=1.8, neat=True)
    run('judges', judges)

    ani = WL.eg_figure(G['ani'], base, H * 0.96, 1, 'human', None, 'm', 'adore', z=0)
    run('ani', lambda t: _paint(sk, ani, t, 1.2, L + 10))
    anb = WL.eg_figure(G['anubis'], base, H, 1, 'jackal', None, 'm', 'offer', seat='kneel', z=20,
                       hands=((0.3, 0.62), (0.24, 0.56)))
    run('anubis', lambda t: _paint(sk, anb, t, 1.0, L + 20))
    sc = WL.scale_fig(G['scale'], base, H * 0.95, 0.0, z=30)
    heart, rest = ch6_split(sc, lambda r, tg: tg == 'heart')
    feather, body = ch6_split(rest, lambda r, tg: tg == 'feather')
    feather['details'] = rest['details'][-1:]
    body['details'] = rest['details'][:-1]
    run('scale', lambda t: _paint(sk, body, t, 1.1, L + 30))
    run('heart', lambda t: _paint(sk, heart, t, 0.5, L + 32))
    run('feather', lambda t: _paint(sk, feather, t, 0.5, L + 33))
    th = WL.eg_figure(G['thoth'], base, H, -1, 'ibis', None, 'm', 'write', hold='palette', z=40)
    run('thoth', lambda t: _paint(sk, th, t, 1.1, L + 40))

    def ammit(t):
        PR.ammit(sk, G['ammit'], base, s=1.18, f=-1, t0=t, dur=1.1, layer=L + 50)
    run('ammit', ammit)
    ks = WL.kiosk(G['kiosk'], base, H * 1.5, H * 1.18, z=60)
    run('kiosk', lambda t: _paint(sk, ks, t, 1.0, L + 60))
    osi = WL.mummy(G['osiris'], ks['floor'], H * 0.95, -1, seated=True, crown='atef', z=70)
    run('osiris', lambda t: _paint(sk, osi, t, 1.1, L + 70))
    isi = WL.eg_figure(G['isis'], ks['floor'], H * 0.86, -1, 'human', 'isis', 'f', 'adore', z=80,
                       hands=((0.26, 0.8), (-0.12, 0.47)))
    run('isis', lambda t: _paint(sk, isi, t, 0.9, L + 80))
    nep = WL.eg_figure(G['neph'], ks['floor'], H * 0.86, -1, 'human', 'nephthys', 'f', 'adore', z=90,
                       hands=((0.26, 0.8), (-0.12, 0.47)))
    run('nephthys', lambda t: _paint(sk, nep, t, 0.9, L + 90))
    for a, b in pre_ranges:
        _pre(sk, a, b)
    sk.on(L)
    G['floor'] = ks['floor']
    return G


def ch6_lead_figs(G, xh):
    """Horus (falcon, double crown) leading Ani by the hand; Horus's feet at xh"""
    H, base = G['H'], G['base']
    hor = WL.eg_figure(xh, base, H, 1, 'falcon', 'double', 'm', 'lead', z=10, hands=((0.32, 0.55), (-0.2, 0.5)))
    ani = WL.eg_figure(xh - H * 0.4, base, H * 0.96, 1, 'human', None, 'm', 'stand', z=0,
                       hands=((0.2, 0.52), (-0.14, 0.47)))
    return ani, hor


# ======================================================================= the wall pieces
def ch6_relief(sk, rect, t0, dur, seed=7, cols=True):
    """a one-register limestone panel (slab, joints, ruled band); returns (top, base) of the band"""
    WL.wall_slab(sk, rect, t0, dur * 0.4, seed=seed)
    regs = WL.registers(sk, rect, 1, t0 + dur * 0.3, dur * 0.2)
    top, base = regs[0]
    if cols:
        x0, x1 = rect[0], rect[2]
        WL.text_columns(sk, x1 - 60 - 58 * 3, top + 14, x1 - 60, base - 14, 3, 'empty', t0 + dur * 0.4, dur * 0.2)
    return top, base


def ch6_scar(sk, cx, cy, rx, ry, t0, dur=0.9, seed=3):
    """a rough hacked-out patch over a relief figure: a jagged outline, the stone below broken and paler, pick marks"""
    rng = np.random.default_rng(seed)
    n = 22
    ang = np.linspace(0, TAU, n, endpoint=False)
    rr = rng.uniform(0.82, 1.1, n)
    P = np.stack([cx + rx * rr * np.cos(ang), cy + ry * rr * np.sin(ang)], 1)
    L = sk.layer
    sk.items.append(('f', P, 1.0, L, t0, 0.15))
    sk.items.append(('w', P, tuple(LIMESTONE), 0.95, L, t0, dur * 0.3))
    sk.items.append(('w', P, tuple(SAND), 0.3, L + 0.1, t0 + dur * 0.1, dur * 0.4))
    sk.items.append(('w', P + (8, 10), tuple(UMBERW), 0.18, L + 0.05, t0 + dur * 0.2, dur * 0.4))
    sk.items.append(('s', _closed(P), 2.2, 0.9, L + 0.3, t0, dur * 0.5))
    for k in range(70):
        a = rng.uniform(0, TAU)
        r = math.sqrt(rng.uniform(0, 0.85))
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        b = rng.uniform(0, TAU)
        l = rng.uniform(8, 18)
        sk.items.append(('s', seg((x, y), (x + l * math.cos(b), y + l * math.sin(b))), rng.uniform(1.4, 2.4),
                         rng.uniform(0.55, 0.85), L + 0.3, t0 + dur * (0.15 + 0.8 * k / 70), 0.05))
    return P


# ======================================================================= burials (p73) and the tomb (p78)
def ch6_sarcophagus(sk, x, yb, Lb, t0, dur=1.0):
    """a king's stone sarcophagus, side view: box and lid, plain"""
    L = sk.layer
    h = Lb * 0.32
    box = _rect(x - Lb / 2, yb - h, x + Lb / 2, yb)
    lid = np.array([(x - Lb / 2 - 8, yb - h), (x + Lb / 2 + 8, yb - h), (x + Lb / 2 + 2, yb - h - Lb * 0.09),
                    (x - Lb / 2 - 2, yb - h - Lb * 0.09)])
    for P, k in ((box, 0), (lid, 1)):
        t = t0 + dur * 0.3 * k
        sk.items.append(('f', P, 1.0, L + k * 0.1, t, 0.1))
        sk.items.append(('w', P, tuple(STONE), 0.6, L + k * 0.1, t, dur * 0.5))
        sk.items.append(('s', _closed(P), 2.2, 1.0, L + 0.3, t, dur * 0.5))
    sk.items.append(('w', _rect(x - Lb / 2, yb - 16, x + Lb / 2, yb), tuple(UMBERW), 0.35, L + 0.2, t0 + dur * 0.6,
                     dur * 0.3))
    for k in range(5):           # a panel of plain recessed niches (palace facade), no writing
        xa = x - Lb / 2 + Lb * (0.08 + 0.18 * k)
        sk.items.append(('s', _closed(_rect(xa, yb - h * 0.82, xa + Lb * 0.12, yb - h * 0.2)), 1.3, 0.7, L + 0.3,
                         t0 + dur * (0.55 + 0.08 * k), 0.15))


def ch6_wood_coffin(sk, x, yb, Lb, t0, dur=1.2):
    """an official's rectangular wooden coffin, side view: planks, a painted band, columns of plain dashes"""
    L = sk.layer
    h = Lb * 0.3
    box = _rect(x - Lb / 2, yb - h, x + Lb / 2, yb)
    lid = np.array([(x - Lb / 2 - 6, yb - h), (x + Lb / 2 + 6, yb - h), (x + Lb / 2 + 6, yb - h - 20),
                    (x - Lb / 2 - 6, yb - h - 20)])
    for P, k in ((box, 0), (lid, 1)):
        t = t0 + dur * 0.25 * k
        sk.items.append(('f', P, 1.0, L + k * 0.1, t, 0.1))
        sk.items.append(('w', P, tuple(WOOD), 0.62, L + k * 0.1, t, dur * 0.4))
        sk.items.append(('s', _closed(P), 2.2, 1.0, L + 0.3, t, dur * 0.4))
    band = _rect(x - Lb / 2, yb - h * 0.86, x + Lb / 2, yb - h * 0.72)
    sk.items.append(('w', band, tuple(OCHRE), 0.7, L + 0.2, t0 + dur * 0.4, dur * 0.3))
    sk.items.append(('s', _closed(band), 1.3, 0.8, L + 0.3, t0 + dur * 0.4, dur * 0.3))
    rng = np.random.default_rng(4)
    for k in range(14):          # columns of short dashes (the spells, not written out)
        xc = x - Lb / 2 + Lb * (0.06 + 0.064 * k)
        for j in range(5):
            y = yb - h * 0.62 + j * h * 0.11
            sk.items.append(('s', seg((xc - 9, y), (xc + 9 + rng.uniform(-3, 3), y)), 2.0, 0.85, L + 0.3,
                             t0 + dur * (0.55 + 0.03 * k), 0.06))
        sk.items.append(('s', seg((xc + 16, yb - h * 0.68), (xc + 16, yb - h * 0.08)), 0.9, 0.5, L + 0.3,
                         t0 + dur * (0.55 + 0.03 * k), 0.08))
    return dict(top=yb - h - 20)


def ch6_roll(sk, x0, y0, x1, y1, t0, dur, t_name, t_blank):
    """a papyrus partly unrolled: the roll at the left, ruled columns of dashes, and one line lettered
    'the Osiris' with a ruled blank after it (where the owner's name goes). Returns the blank's (x0, x1, y)."""
    L = sk.layer
    WL.papyrus_ground(sk, x0, x1, y0, y1, t0, dur * 0.4, seed=9, joins=True)
    sk.on(L + 3)
    # the roll itself at the left end
    rx = x0 - 10
    cyl = _rect(rx - 46, y0 - 18, rx + 14, y1 + 18)
    sk.items.append(('f', cyl, 1.0, L + 3, t0, 0.1))
    sk.items.append(('w', cyl, tuple(PAPYRUS), 0.95, L + 3, t0, dur * 0.3))
    sk.items.append(('w', _rect(rx - 46, y0 - 18, rx - 26, y1 + 18), tuple(UMBERW), 0.35, L + 3.1, t0, dur * 0.3))
    for yy in (y0 - 18, y1 + 18):
        sk.items.append(('s', ink2.ell(rx - 16, yy, 30, 10), 1.6, 0.9, L + 3.2, t0, dur * 0.3))
    sk.items.append(('s', seg((rx - 46, y0 - 18), (rx - 46, y1 + 18)), 1.8, 0.9, L + 3.2, t0, dur * 0.3))
    sk.items.append(('s', seg((rx + 14, y0 - 18), (rx + 14, y1 + 18)), 1.8, 0.9, L + 3.2, t0, dur * 0.3))
    # ruled columns of dashes
    xs = np.arange(x0 + 70, x1 - 60, 52)
    rng = np.random.default_rng(5)
    for k, xc in enumerate(xs):
        t = t0 + dur * (0.4 + 0.45 * k / len(xs))
        sk.items.append(('s', seg((xc, y0 + 40), (xc, y1 - 150)), 1.0, 0.55, L + 3.2, t, 0.12))
        for j in range(int((y1 - 190 - y0) / 30)):
            y = y0 + 58 + 30 * j
            sk.items.append(('s', seg((xc + 12, y), (xc + 34 + rng.uniform(-4, 4), y)), 2.2, 0.85, L + 3.3, t, 0.05))
    # the name line
    yl = y1 - 80
    sk.items.append(('s', seg((x0 + 60, yl - 58), (x1 - 60, yl - 58)), 1.0, 0.55, L + 3.2, t0 + dur * 0.8, 0.2))
    _txt(sk, 'the Osiris', x0 + 90, yl, 62, t_name, font='serif_i', anchor='lm', L=L + 4)
    bx0 = x0 + 90 + C.tw('the Osiris', 62, 'serif_i') + 30
    bx1 = bx0 + 360
    sk.items.append(('s', sk.wobble(seg((bx0, yl + 22), (bx1, yl + 22)), 0.4), 2.4, 1.0, L + 4, t_blank, 0.5))
    sk.on(L)
    return bx0, bx1, yl


def ch6_coffin(sk, x, yb, Lb, t0, dur=0.9, f=1):
    """an ordinary anthropoid coffin lying on the floor, side view (head toward f): wig band, collar, plain"""
    L = sk.layer
    h = Lb * 0.2
    pts = [(-0.5, 0), (0.42, 0), (0.5, -0.18), (0.5, -0.62), (0.44, -0.95), (0.33, -1.06), (0.22, -1.0),
           (0.18, -0.72), (-0.42, -0.74), (-0.5, -0.5)]
    P = np.array([(x + f * u * Lb, yb + v * h) for u, v in pts])
    P = smooth(*np.vstack([P, P[:2]]))[:-1]
    sk.items.append(('f', P, 1.0, L, t0, 0.1))
    sk.items.append(('w', P, tuple(WOOD), 0.55, L, t0, dur * 0.4))
    sk.items.append(('s', _closed(P), 2.2, 1.0, L + 0.3, t0, dur * 0.5))
    wig = np.array([(x + f * u * Lb, yb + v * h) for u, v in
                    [(0.3, -0.98), (0.45, -0.9), (0.48, -0.5), (0.43, -0.2), (0.33, -0.22), (0.26, -0.72)]])
    sk.items.append(('w', wig, (70, 56, 48), 0.6, L + 0.2, t0 + dur * 0.5, dur * 0.3))
    col = np.array([(x + f * u * Lb, yb + v * h) for u, v in [(0.18, -0.72), (0.27, -0.75), (0.25, -0.1),
                                                             (0.14, -0.08)]])
    sk.items.append(('w', col, tuple(OCHRE), 0.8, L + 0.2, t0 + dur * 0.6, dur * 0.3))
    sk.items.append(('s', _closed(col), 1.2, 0.8, L + 0.3, t0 + dur * 0.6, dur * 0.3))
    for k in range(4):
        u = -0.3 + 0.12 * k
        sk.items.append(('s', seg((x + f * u * Lb, yb - h * 0.72), (x + f * u * Lb, yb - h * 0.04)), 1.1, 0.6,
                         L + 0.3, t0 + dur * 0.7, 0.15))


CH = dict(x0=380.0, x1=800.0, y0=732.0, y1=902.0)      # the tomb chamber, cut in the soil under the left field


def ch6_chamber(sk, t0, dur=1.2):
    """the tomb in section: a shaft down from the desert shelf, a short passage, the chamber (dark umber), its back
    wall with one painted band whose middle is left blank. Returns the floor y."""
    L = sk.layer
    x0, x1, y0, y1 = CH['x0'], CH['x1'], CH['y0'], CH['y1']
    shaft = np.array([(250, 472), (296, 472), (296, 862), (x0 + 2, 862), (x0 + 2, y1), (250, y1)])
    room = _rect(x0, y0, x1, y1)
    for P, k in ((shaft, 0), (room, 1)):
        t = t0 + dur * 0.25 * k
        sk.items.append(('f', P, 1.0, L, t, 0.15))
        sk.items.append(('w', P, tuple(UMBERW), 0.72, L, t, dur * 0.5))
        sk.items.append(('s', _closed(P), 2.2, 0.95, L + 0.3, t, dur * 0.5))
    sk.items.append(('w', _rect(x0, y1 - 14, x1, y1), tuple(SAND), 0.35, L + 0.1, t0 + dur * 0.5, dur * 0.3))
    return y1


def ch6_chamber_band(sk, t0, dur=0.8):
    """the chamber's back wall: a painted register, two figures at the ends and the middle left blank"""
    L = sk.layer
    x0, x1, y0 = CH['x0'], CH['x1'], CH['y0']
    ya, yb = y0 + 22, y0 + 82
    band = _rect(x0 + 14, ya, x1 - 14, yb)
    sk.items.append(('w', band, tuple(LIMESTONE), 0.85, L, t0, dur * 0.4))
    for yy in (ya, yb):
        sk.items.append(('s', seg((x0 + 14, yy), (x1 - 14, yy)), 1.4, 0.9, L + 0.2, t0, dur * 0.5))
    for k, (xx, f) in enumerate(((x0 + 40, 1), (x1 - 40, -1))):
        fig = WL.eg_figure(xx, yb - 2, 56, f, 'human', None, 'f' if k else 'm', 'adore', z=0)
        sk.on(L + 0.4)
        WL.paint(sk, fig, t0 + dur * (0.3 + 0.3 * k), dur * 0.35, line=1.2, neat=True)
    sk.on(L)


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, draw, name=name, seed=seed))

    # ------------------------------------------------------------------ card
    out.append(CE.chapter_shot(T.card_start(69), None, 'VI', 'The Judge of the Dead'))

    # ------------------------------------------------------------------ p69 Set led in bound; the crown comes down
    TRI = dict(x0=0, y0=250, width=3600, h=580)

    def d601(S):
        sk = S.sk
        sk.on(0)
        i0 = len(sk.items)
        A = WL.tribunal(sk, 'bench', t0=-12.0, dur=4.0, litigants=False, seed=3, **TRI)
        base = A['base']
        lit = A['litigants']
        H = lit['isis'][2]
        xth, xho = lit['thoth'][0], lit['horus'][0]
        sk.on(300)
        WL.paint(sk, A['builders']['thoth'](), -6.0, 1.0, neat=True)
        _pre(sk, i0)
        t_bound = S.t(W_(69, 'brought in bound'))
        t_give = S.t(W_(69, 'gives way'))
        t_crown = S.t(W_(69, 'crowned with'))
        xi1, xs1 = xho + H * 0.62, xho + H * 1.12
        xi0, xs0 = xi1 + 980, xs1 + 980
        tw0, tw1 = 0.15, max(1.2, t_give - 0.35)
        sp = (xi0 - xi1) / (tw1 - tw0)
        isis_b = WL.rig(x=xi0, yb=base, H=H * 0.95, face=-1, head='human', crown='isis', sex='f', pose='lead', z=0)
        isis = WL.puppet(isis_b, 330, 'walk', t_on=tw0, t_off=tw1, amp=sp, period=1.0)
        set_b = WL.rig(x=xs0, yb=base, H=H, face=-1, head='set', pose='bound', z=0)
        set_w = WL.puppet(set_b, 350, 'walk', t_on=tw0, t_off=tw1, amp=sp, period=1.0)
        kneel = WL.eg_figure(xs1, base, H, -1, 'set', None, 'm', 'bound', seat='kneel', head_tilt=0.22)

        def setd(u):
            if u < t_give + 0.15:
                return set_w(u)
            return WL.fig_items(kneel, 350, neat=True)
        # Horus: uncrowned, then the white crown comes down onto his head
        hfig = WL.eg_figure(xho, base, H, -1, 'falcon', 'white', 'm', 'stand', z=0)
        crown, body = ch6_split(hfig, lambda r, tg: r == 'crown_w')
        body_its = WL.fig_items(body, 320, neat=True)
        crown_its = WL.fig_items(crown, 321, neat=True)

        def horus(u):
            q = ss(min(1.0, max(0.0, (u - t_crown) / 1.1)))
            if u < t_crown:
                return body_its
            return body_its + ch6_move(crown_its, 0, -130 * (1 - q))
        hx = xho
        hy = base - H * 0.95
        S.cam = _cam([(0.0, (1.22, xho + 420, 540)), (t_give, (1.26, xho + 330, 545)),
                      (t_crown - 0.3, (1.3, xho + 200, 540)), (t_crown + 1.6, (1.55, hx + 40, hy + 120)),
                      (S.dur, (1.58, hx + 40, hy + 125))])
        hud = ch6_hud('CB')
        _finish(S, hud, horus, isis, setd)
    add(T.card_end(69), d601, '601 Set brought in bound; the white crown comes down', 61)

    # ------------------------------------------------------------------ p69 Horus on the throne; Isis's joy
    def d602(S):
        sk = S.sk
        sk.on(0)
        i0 = len(sk.items)
        x0, x1, y0, y1 = 60, 1860, 120, 920
        WL.papyrus_ground(sk, x0, x1, y0, y1, -8.0, 1.0, seed=12)
        base = y1 - 74
        sk.on(2)
        sk.items.append(('s', sk.wobble(seg((x0 + 40, base), (x1 - 40, base)), 0.4), 2.0, 0.85, 2, -7.0, 0.3))
        H = 560.0
        th = WL.eg_figure(420, base, H * 0.95, 1, 'ibis', None, 'm', 'write', hold='palette', z=0)
        sk.on(10)
        WL.paint(sk, th, -6.0, 0.8, neat=True)
        ho = WL.eg_figure(820, base, H * 1.08, 1, 'falcon', 'white', 'm', 'stand', seat='throne', hold='crook_flail',
                          hands=((0.22, 0.6), (0.18, 0.55)), z=0)
        sk.on(20)
        WL.paint(sk, ho, -6.0, 0.8, neat=True)
        st = WL.eg_figure(1580, base, H * 0.98, -1, 'set', None, 'm', 'bound', seat='kneel', head_tilt=0.22)
        sk.on(40)
        WL.paint(sk, st, -6.0, 0.8, neat=True)
        _pre(sk, i0)
        tj = S.t(W_(69, 'cries out'))
        stand_h = WL.POSES['stand']
        adore_h = ((0.3, 0.95), (0.25, 0.9))

        def isis(u):
            q = ss(min(1.0, max(0.0, (u - tj + 0.1) / 0.6)))
            hf = (stand_h[0][0] + (adore_h[0][0] - stand_h[0][0]) * q, stand_h[0][1] + (adore_h[0][1] - stand_h[0][1]) * q)
            hb = (stand_h[1][0] + (adore_h[1][0] - stand_h[1][0]) * q, stand_h[1][1] + (adore_h[1][1] - stand_h[1][1]) * q)
            bob = -6 * math.sin(min(1.0, max(0.0, (u - tj) / 0.8)) * math.pi) if u > tj else 0.0
            f = WL.eg_figure(1210, base + bob, H * 0.92, -1, 'human', 'isis', 'f', 'stand', hands=(hf, hb), z=0)
            return WL.fig_items(f, 30, neat=True)
        te = S.t(W_(69, 'After eighty years'))
        S.cam = _cam([(0.0, (1.02, 980, 530)), (te, (1.08, 960, 520)), (S.dur, (1.4, 800, 505))])
        hud = ch6_hud('CB')
        _finish(S, hud, isis)
    add(W_(69, 'Isis cries out') - 0.25, d602, "602 Horus on his father's throne; Isis's joy", 62)

    # ------------------------------------------------------------------ p70 Ra takes Set into the sky; the thunder
    def d603(S):
        sk = S.sk
        an = SE.set_skyboat(sk, 'thunder', pre=True)
        bx, by = an['boat']
        sk.on(20); sk.at(-1)
        sk.glow(ellpoly(bx + 40, by - 190, 900, 420, 40), a=0.5, dur=0.01)
        sk.glow(ellpoly(bx + 40, by - 190, 600, 280, 40), a=0.3, dur=0.01)
        _pre(sk, len(sk.items) - 2)
        i0 = len(sk.items)
        b = PR.sun_boat(sk, bx, by, s=1.6, f=1, t0=-6, layer=40)
        CA.place(sk, 'ra', 'stand', x=b['helm'][0] + 90, y=b['deck'][1], s=1.15, face=1, t0=-6, layer=30)
        _pre(sk, i0)
        tt = S.t(W_(70, 'becomes the thunder'))
        setd = lambda u: CA.place_dyn(u, 'set', 'stand' if u < tt - 0.3 else 'argue', b['prow'][0] - 40,
                                      b['deck'][1] + 2, s=1.2, face=1, layer=60, period=1.6)   # on the deck
        storm = an['dyn']['storm']
        tw = an['dyn']['twinkle']
        bolts = an.get('bolts', [])

        def st(u):
            # fix (build 1 QC pops 1158.5-1159.9): the rain comes in over 0.6 s and the lightning is a soft, brief
            # glow that swells and fades (about half a second) instead of a hard on/off flash
            if u <= tt - 0.1:
                return []
            k = min(1.0, (u - tt + 0.1) / 0.6)
            out = [it[:3] + (it[3] * k,) + it[4:] for it in storm(u) if it[0] == 's']
            fl = max(0.0, (math.sin(u * 3.1) - 0.7) / 0.3)
            fl = fl * fl * (3 - 2 * fl) * k
            if fl > 0.01:
                L_ = storm.__defaults__[0] if storm.__defaults__ else 9
                for (bx_, by_) in bolts:
                    out.append(('w', ellpoly(bx_, by_ + 160, 380, 260, 20), ink2.GLOW, 0.4 * fl, L_))
            return out
        S.cam = _cam([(0.0, (1.3, 960, 820)), (S.t(W_(70, 'into the sky')) + 0.6, (1.22, 990, 560)),
                      (S.dur, (1.15, 990, 540))])
        S.night = 0.74
        hud = ch6_hud('CB', night=True)
        _finish(S, hud, setd, st)
    add(T.ps(70) - 0.25, d603, '603 Set in the sky boat; his voice the thunder', 63)

    # ------------------------------------------------------------------ p70 the land split: Horus / Set
    def d604(S):
        sk = S.sk
        an = SE.set_lands(sk, 'day', pre=True)
        sk.on(60)
        th = S.t(W_(70, 'black land to'))
        ts_ = S.t(W_(70, 'the desert to'))
        fl, fr = an['field_l'], an['field_r']
        # the black land, edged and named
        for (a, b) in (fl, fr):
            sk.items.append(('s', sk.wobble(seg((a, 622), (b, 622)), 0.6), 3.0, 0.9, 61, th - 0.2, 0.5))
        _txt(sk, 'HORUS', 960, 560, 72, th + 0.3, track=10, L=62)
        _txt(sk, 'the black land', 960, 620, 44, th + 0.5, font='serif_i', L=62)
        # the desert both sides
        for x in (210, 1710):
            _txt(sk, 'SET', x, 400, 72, ts_ + 0.3, track=10, L=62)
        _txt(sk, 'the desert', 1710, 452, 44, ts_ + 0.5, font='serif_i', L=62)
        for xa, xb, ya, yb_ in ((60, 330, 470, 470), (1590, 1860, 470, 470)):
            sk.items.append(('s', sk.wobble(seg((xa, ya + 14), (xb, yb_ + 14)), 0.8), 3.0, 0.9, 61, ts_ - 0.2, 0.5))
        S.cam = _cam([(0.0, (1.12, 960, 560)), (th, (1.08, 960, 560)), (ts_, (1.0, 960, 540)),
                      (S.dur, (0.98, 960, 535))])
        hud = ch6_hud(None)    # Astra fix (Dec 23): the Shabaka Stone splits Upper and Lower Egypt, not this
        _finish(S, hud)
    add(W_(70, 'Other Egyptian versions') - 0.25, d604, '604 the two lands split: Horus, Set', 64)

    # ------------------------------------------------------------------ p70 the late Set: the old relief hacked out
    def d605(S):
        sk = S.sk
        rect = (-40, 60, 1960, 1020)
        sk.on(0)
        i0 = len(sk.items)
        top, base = ch6_relief(sk, rect, -8, 1.0, seed=9)
        Hf = (base - top) * 0.62
        boat = WL._boat(980, base - 70, 1280, 1, z=0)
        shrine = dict(parts=[WL._part(_rect(900, boat['deck'] - 150, 1040, boat['deck']), 2, 'plain', 'body')],
                      details=[])
        ra = WL.eg_figure(820, boat['deck'], Hf * 0.92, 1, 'ra', None, 'm', 'staff', hold='staff', z=10)
        se = WL.eg_figure(1380, boat['deck'], Hf, 1, 'set', None, 'm', 'spear', hold='spear', z=20,
                          hands=((0.36, 0.55), (0.18, 0.68)))
        snake = dict(parts=[], details=[np.array([(x, base - 22 + 14 * math.sin((x - 1100) / 55.0))
                                                  for x in np.linspace(1100, 1900, 80)])])
        WL.sink(sk, [boat, shrine, ra, se, snake], -6, 1.2)
        _pre(sk, i0)
        t_ev = S.t(W_(70, 'simply evil'))
        sk.on(30)
        sx, sy = 1385, boat['deck'] - Hf * 0.52
        ch6_scar(sk, sx, sy, Hf * 0.24, Hf * 0.58, t_ev - 0.2, 1.0)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (t_ev - 0.8, (1.18, 1150, 500)), (S.dur, (1.32, 1330, 480))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(W_(70, 'Only in the last') - 0.25, d605, '605 the old Set at the prow, hacked out', 65)

    # ------------------------------------------------------------------ p71 every living king Horus, every dead Osiris
    def d606(S):
        sk = S.sk
        rect = (40, 40, 1880, 1040)
        sk.on(0)
        i0 = len(sk.items)
        top, base = ch6_relief(sk, rect, -8, 1.0, seed=10)
        _pre(sk, i0)
        Hf = (base - top) * 0.8
        tk = S.t(W_(71, 'Every living pharaoh'))
        td = S.t(W_(71, 'every dead one'))
        king = WL.eg_figure(1120, base, Hf, 1, 'human', 'double', 'm', 'offer', beard=True, z=0)
        WL.sink(sk, king, tk - 0.3, 1.4)
        mum = WL.mummy(620, base, Hf * 0.98, 1, crown='atef', z=0)
        WL.sink(sk, mum, td - 0.2, 1.3)
        sk.on(20)
        _txt(sk, 'HORUS', 1120, top + 46, 58, S.t(W_(71, 'was Horus')) + 0.1, track=8, L=20)
        _txt(sk, 'OSIRIS', 620, top + 46, 58, S.t(W_(71, 'became Osiris')) + 0.1, track=8, L=20)
        S.cam = _cam([(0.0, (1.16, 1100, 540)), (td - 0.6, (1.12, 1020, 545)), (S.dur, (1.0, 900, 540))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(T.ps(71) - 0.25, d606, '606 the living king Horus, the dead king Osiris', 66)

    # ------------------------------------------------------------------ p71 father to son, not brother to brother
    def d607(S):
        sk = S.sk
        sk.on(0)
        CE.lotus_border(sk, t0=0.0, dur=0.9)
        tf = S.t(W_(71, 'father to son'))
        tb = S.t(W_(71, 'brother to brother'))
        tk = S.t(W_(71, 'a killer'))
        sk.on(10)
        _txt(sk, 'OSIRIS', 760, 300, 70, 0.4, track=10, L=10)
        _txt(sk, 'father', 760, 362, 42, 0.5, font='serif_i', L=10)
        sk.items.append(('s', sk.wobble(seg((760, 400), (760, 610)), 0.5), 3.0, 1.0, 10, tf, 0.5))
        sk.items.append(('s', sk.wobble(np.array([(735, 582), (760, 615), (785, 582)]), 0.3), 3.0, 1.0, 10,
                         tf + 0.45, 0.2))
        _txt(sk, 'HORUS', 760, 680, 70, tf + 0.55, track=10, L=10)
        _txt(sk, 'son', 760, 742, 42, tf + 0.65, font='serif_i', L=10)
        _txt(sk, 'SET', 1300, 300, 70, tb - 0.1, track=10, L=10)
        _txt(sk, 'brother', 1300, 362, 42, tb, font='serif_i', L=10)
        sk.items.append(('s', sk.wobble(seg((1240, 420), (920, 612)), 0.5), 3.0, 1.0, 10, tb + 0.1, 0.5))
        sk.items.append(('s', sk.wobble(np.array([(950, 578), (915, 616), (963, 620)]), 0.3), 3.0, 1.0, 10,
                         tb + 0.55, 0.2))
        # struck out: the brother's way to the throne
        sk.items.append(('s', sk.wobble(seg((1020, 450), (1140, 580)), 0.6), 5.0, 1.0, 11, tk - 0.1, 0.25))
        sk.items.append(('s', sk.wobble(seg((1140, 450), (1020, 580)), 0.6), 5.0, 1.0, 11, tk + 0.1, 0.25))
        _txt(sk, 'the throne passes', 1240, 820, 46, tf - 0.3, font='serif_i', L=10)
        sk.on(12)
        CE.blue_rule(sk, 1240, 860, w=120, t0=tf, dur=0.3)
        S.cam = drift(1.0, (960, 540), 1.06, (960, 545), S.dur)
        hud = ch6_hud(None)
        _finish(S, hud)
    add(W_(71, 'The throne passes') - 0.25, d607, '607 father to son, not brother to brother', 67)

    # ------------------------------------------------------------------ p72 down into the Duat: Osiris enthroned
    DUAT_TOP = 120.0

    def duat_world(sk, t0, pre):
        """the surface far above, the soil, then the umber Duat with Osiris's kiosk"""
        i0 = len(sk.items)
        sk.on(0)
        sk.items.append(('w', _rect(-200, -1100, 2120, -560), tuple(SAND), 0.28, 0, t0, 0.5))
        sk.items.append(('s', sk.wobble(seg((-200, -560), (2120, -560)), 0.8), 2.4, 0.9, 0.5, t0, 0.6))
        rng = np.random.default_rng(3)
        ys = [-560, -470, -380, -270, -150, -40, DUAT_TOP]
        cols = [SAND, (176, 150, 112), SIENNA, (150, 120, 92), UMBERW, UMBERW]
        for k in range(6):
            P = np.array([(-200, ys[k]), (2120, ys[k]), (2120, ys[k + 1]), (-200, ys[k + 1])])
            sk.items.append(('w', P, tuple(cols[k]), 0.35 + 0.08 * k, 0.2, t0 + 0.1 * k, 0.5))
            yy = ys[k + 1]
            line = np.array([(x, yy + rng.uniform(-6, 6)) for x in np.linspace(-200, 2120, 30)])
            sk.items.append(('s', line, 1.6, 0.7, 0.5, t0 + 0.1 * k, 0.6))
        for k in range(40):
            x, y = rng.uniform(-150, 2070), rng.uniform(-540, DUAT_TOP - 20)
            sk.items.append(('k', ellpoly(x, y, rng.uniform(4, 10), rng.uniform(3, 6), 8), 0.55, 0.6, t0 + 0.5, 0.3))
        # the Duat: umber, a ruled floor, the kiosk on its dais
        sk.items.append(('w', _rect(-200, DUAT_TOP, 2120, 1180), tuple(UMBERW), 0.62, 0.3, t0, 0.6))
        sk.items.append(('w', _rect(-200, DUAT_TOP, 2120, 1180), tuple(OSIRISW), 0.25, 0.35, t0, 0.6))
        sk.on(4)
        fy = 980
        sk.items.append(('s', sk.wobble(seg((-200, fy), (2120, fy)), 0.5), 2.4, 0.9, 4, t0 + 0.4, 0.5))
        dais = _rect(560, fy - 40, 1360, fy)
        sk.items.append(('f', dais, 1.0, 5, t0 + 0.5, 0.1))
        sk.items.append(('w', dais, tuple(STONE), 0.55, 5, t0 + 0.5, 0.4))
        sk.items.append(('s', _closed(dais), 2.0, 1.0, 5.3, t0 + 0.5, 0.4))
        back = _rect(640, 380, 1280, fy - 40)
        sk.items.append(('w', back, tuple(LINENW), 0.55, 5, t0 + 0.6, 0.5))
        for x in (640, 1280):
            sk.on(6)
            SE.papyrus_column(sk, x, fy - 40, 560, r=26)
        sk.on(7)
        SE.cavetto(sk, 590, 1330, 380, h=50)
        if pre:
            _pre(sk, i0)
        return fy - 40

    def d608(S):
        sk = S.sk
        fy = duat_world(sk, -8, True)
        CA.place(sk, 'osiris_dead', 'enthroned', x=950, y=fy, s=2.05, face=1, t0=-6, layer=20)
        i1 = len(sk.items)
        _pre(sk, 0, i1)
        tw = S.t(W_(72, 'Wrapped like'))
        tc = S.t(W_(72, 'crook and flail'))
        S.cam = _cam([(0.0, (1.0, 960, -380)), (0.8, (1.0, 960, -360)), (tw - 0.2, (1.0, 960, 540)),
                      (tc - 0.6, (1.22, 980, 520)), (S.dur, (1.3, 1010, 500))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(T.ps(72) - 0.25, d608, '608 down into the Duat: Osiris enthroned', 68)

    # ------------------------------------------------------------------ p72 a god who stays dead, and reigns
    def d609(S):
        sk = S.sk
        sk.on(0)
        sk.items.append(('w', _rect(-200, -200, 2120, 1280), tuple(UMBERW), 0.62, 0, -5, 0.1))
        sk.items.append(('w', _rect(-200, -200, 2120, 1280), tuple(OSIRISW), 0.25, 0.1, -5, 0.1))
        sk.items.append(('w', ellpoly(980, 520, 560, 470, 48), tuple(LINENW), 0.45, 0.2, -5, 0.1))
        _pre(sk, 0)
        sk.on(10)
        CA.place(sk, 'osiris_bust', x=960, y=1110, s=1.35, face=1, t0=-6, dur=1.0, layer=10)
        _pre(sk, 0)
        tr = S.t(W_(72, 'and reigns'))
        S.cam = _cam([(0.0, (1.0, 960, 560)), (tr - 1.0, (1.12, 970, 520)), (S.dur, (1.2, 975, 500))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(W_(72, 'Not a god') - 0.25, d609, '609 a god who stays dead, and reigns', 69)

    # ------------------------------------------------------------------ p73 the king, the official, anyone
    def d610(S):
        sk = S.sk
        sk.on(0)
        sk.items.append(('w', _rect(-300, -200, 4800, 1300), tuple(SAND), 0.22, 0, -5, 0.1))
        _pre(sk, 0)
        tk = S.t(W_(73, 'only the king'))
        to = S.t(W_(73, "officials' coffins"))
        tp = S.t(W_(73, 'buy a papyrus'))
        tn = S.t(W_(73, 'as the Osiris'))
        tb = S.t(W_(73, 'their own name'))
        # 1. a king's burial chamber: the walls covered with columns, the sarcophagus
        sk.on(2)
        rect = (300, 150, 1620, 900)
        i0 = len(sk.items)
        WL.wall_slab(sk, rect, -6, 0.7, seed=14)
        _pre(sk, i0)
        # fix (build 1 QC: frozen 4 s): the columns of spells fill in one after another through the whole hold
        WL.text_columns(sk, 340, 190, 1580, 560, 22, 'dash', tk - 0.3, max(1.2, to - 2.4 - tk), seed=3)
        sk.on(10)
        ch6_sarcophagus(sk, 960, 860, 760, tk + 0.4, 1.0)
        _txt(sk, "a king's burial chamber, c. 2350 BCE", 960, 970, 44, tk + 0.6, font='serif_i', L=12)
        # 2. an official's coffin
        sk.on(20)
        ch6_wood_coffin(sk, 2320, 800, 860, to - 1.4, 1.3)
        _txt(sk, "an official's coffin, c. 2000 BCE", 2320, 900, 44, to - 0.6, font='serif_i', L=22)
        # 3. a papyrus with the name blank
        sk.on(30)
        bx0, bx1, yl = ch6_roll(sk, 3240, 220, 4300, 820, tp - 1.0, 1.4, tn, tb)
        _txt(sk, 'a Book of the Dead, from c. 1550 BCE', 3770, 910, 44, tp - 0.2, font='serif_i', L=32)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (to - 2.2, (1.09, 960, 520)), (to - 1.2, (1.0, 2320, 540)),
                      (tp - 1.8, (1.0, 2320, 540)), (tp - 0.8, (1.0, 3720, 520)), (tn, (1.05, 3740, 520)),
                      (S.dur, (1.22, 3600, 600))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(T.ps(73) - 0.25, d610, '610 the king, the official, anyone with a papyrus', 70)

    # ------------------------------------------------------------------ p74 the hall: heart and feather
    G = ch6_hall_geo()

    def d611(S):
        sk = S.sk
        th = S.t(W_(74, 'The heart goes'))
        tf = S.t(W_(74, 'the feather of'))
        g = ch6_hall(sk, dict(ground=-8, ani=-8, scale=0.2, anubis=0.9, heart=th + 0.2, feather=tf + 0.2))
        sx = g['scale']
        S.cam = _cam([(0.0, (1.0, 1080, 500)), (th - 0.6, (1.05, 1250, 520)), (th + 0.4, (1.5, sx - 120, 600)),
                      (tf + 0.3, (1.5, sx + 160, 600)), (S.dur, (1.45, sx + 40, 590))])
        hud = ch6_hud('BD')
        _finish(S, hud)
    add(T.ps(74) - 0.25, d611, '611 the hall: heart and feather', 71)

    def d612(S):
        sk = S.sk
        tj = S.t(W_(74, 'Forty-two judges'))
        ts_ = S.t(W_(74, 'I have not stolen'))
        g = ch6_hall(sk, dict(ground=-8, ani=-8, scale=-8, anubis=-8, heart=-8, feather=-8, judges=tj - 0.1))
        jy = g['jb'] - 40
        S.cam = _cam([(0.0, (1.75, -60, jy + 60)), (tj + 0.3, (1.75, -60, jy + 60)), (tj + 3.8, (1.75, 2000, jy + 60)),
                      (ts_ - 0.6, (1.3, 1100, 470)), (S.dur, (1.3, 1000, 480))])
        hud = ch6_hud('BD')
        _finish(S, hud)
    add(W_(74, 'Forty-two judges') - 0.25, d612, '612 the forty-two judges; the dead deny', 72)

    # ------------------------------------------------------------------ p75 Thoth's verdict over Ani
    def d613(S):
        sk = S.sk
        tt = S.t(W_(75, 'Thoth gives'))
        tq = S.t(W_(75, 'the heart of Osiris'))
        g = ch6_hall(sk, dict(ground=-8, judges=-8, ani=-8, scale=-8, anubis=-8, heart=-8, feather=-8,
                              thoth=tt - 0.3))
        S.cam = _cam([(0.0, (1.08, 1060, 560)), (tt - 0.5, (1.12, 1250, 560)), (S.dur, (1.18, 1450, 600))])
        hud = ch6_hud('BD', slips=[dict(lines=['The heart of Osiris hath in very truth been weighed'],
                                        ref='Book of the Dead (Papyrus of Ani)', times=[tq], size=56, y0=40)])
        _finish(S, hud)
    add(T.ps(75) - 0.25, d613, "613 Thoth's verdict over Ani", 73)

    # ------------------------------------------------------------------ p75 Ammit waits
    def d614(S):
        sk = S.sk
        ta = S.t(W_(75, 'the devourer'))
        tm = S.t(W_(75, 'Ammit shall'))
        tc_ = S.t(W_(75, 'part crocodile'))
        tl = S.t(W_(75, 'part lion'))
        tp = S.t(W_(75, 'part hippopotamus'))
        g = ch6_hall(sk, dict(ground=-8, judges=-8, ani=-8, scale=-8, anubis=-8, heart=-8, feather=-8,
                              thoth=-8, ammit=tm - 0.2))
        ax, base = g['ammit'], g['base']
        hy = base - 200
        S.cam = _cam([(0.0, (1.12, 1950, 600)), (tm, (1.18, 2250, 620)), (tc_ - 0.3, (1.85, ax - 120, hy + 30)),
                      (tl - 0.1, (1.85, ax + 10, hy + 50)), (tp - 0.1, (1.85, ax + 130, hy + 70)),
                      (S.dur, (1.8, ax + 90, hy + 60))])
        hud = ch6_hud('BD', slips=[dict(lines=['The devourer Am-mit shall not be permitted to prevail over him.'],
                                        ref='Book of the Dead (Papyrus of Ani)', times=[ta], size=52, y0=40)])
        hd = ch6_hud_dyn(hud, S.cam, fade=lambda u: 1.0 - ss(min(1.0, max(0.0, (u - tc_ + 0.6) / 0.5))))
        S.dyn = hd
    add(W_(75, 'The gods add') - 0.25, d614, '614 Ammit waits by the scale', 74)

    # ------------------------------------------------------------------ p76 Horus leads Ani to Osiris
    def d615(S):
        sk = S.sk
        to = S.t(W_(76, 'to Osiris'))
        ti = S.t(W_(76, 'with Isis'))
        g = ch6_hall(sk, dict(ground=-8, judges=-8, scale=-8, anubis=-8, heart=-8, feather=-8, thoth=-8,
                              ammit=-8, kiosk=to - 0.5, osiris=to - 0.1, isis=ti - 0.1, nephthys=ti + 0.3))
        xa, xb = g['ammit'] + g['H'] * 0.9, g['horus_end']
        t1 = S.dur - 0.3

        def pair(u):
            q = min(1.0, max(0.0, u / t1))
            xh = xa + (xb - xa) * q
            ani, hor = ch6_lead_figs(g, xh)
            bob = -abs(math.sin(u * math.pi / 0.55)) * 4 if q < 1 else 0.0
            return ch6_move(WL.fig_items(ani, 200, neat=True) + WL.fig_items(hor, 210, neat=True), 0, bob)
        cxs = lambda u: xa + (xb - xa) * min(1.0, max(0.0, u / t1))
        def cam(u):
            k = min(1.0, max(0.0, (u - to + 1.0) / 2.2))
            cx = cxs(u) * (1 - ss(k)) + (g['kiosk'] - 300) * ss(k)
            z = 1.25 - 0.17 * ss(k)
            return (z, cx, 520)
        S.cam = cam
        hud = ch6_hud('BD')
        _finish(S, hud, pair)
    add(T.ps(76) - 0.25, d615, '615 Horus leads Ani to Osiris', 75)

    def d616(S):
        sk = S.sk
        g = ch6_hall(sk, dict(ground=-8, judges=-8, scale=-8, anubis=-8, heart=-8, feather=-8, thoth=-8, ammit=-8,
                              kiosk=-8, osiris=-8, isis=-8, nephthys=-8))
        ani, hor = ch6_lead_figs(g, g['horus_end'])
        sk.on(200)
        WL.paint(sk, ani, -6, 0.5, neat=True)
        sk.on(210)
        WL.paint(sk, hor, -6, 0.5, neat=True)
        _pre(sk, 0)
        te = S.t(W_(76, 'Every Egyptian hoped'))
        kx = g['kiosk']
        S.cam = _cam([(0.0, (1.12, kx - 280, 520)), (te, (1.2, kx - 380, 540)), (S.dur, (1.45, g['ani_end'] + 60,
                                                                                         560))])
        hud = ch6_hud('BD')
        _finish(S, hud)
    add(W_(76, 'The family from') - 0.25, d616, '616 the family from the story is the court', 76)

    # ------------------------------------------------------------------ p77 the wall again: why not write the death?
    WR = (40, 30, 1880, 1050)

    def the_wall(sk):
        sk.on(0)
        i0 = len(sk.items)
        A = WL.wall(sk, 'empty', t0=-12.0, dur=4.5, rect=WR, seed=1)
        _pre(sk, i0)
        return A

    def d617(S):
        sk = S.sk
        A = the_wall(sk)
        e = A['empty']
        ex, ey = (e[0] + e[2]) / 2, (e[1] + e[3]) / 2
        tm = S.t(W_(77, 'A tomb is'))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (tm, (1.02, 960, 540)), (S.dur, (1.28, ex, ey))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(T.ps(77) - 0.25, d617, '617 the wall: why not write the death?', 77)

    def d618(S):
        sk = S.sk
        A = the_wall(sk)
        e = A['empty']
        ey = (e[1] + e[3]) / 2
        S.cam = drift(1.6, (e[0] + 640, ey + 10), 1.66, (e[2] - 660, ey + 10), S.dur)
        hud = ch6_hud(None)
        _finish(S, hud)
    add(W_(77, 'You do not carve') - 0.25, d618, '618 the blank band: not in the place built to undo death', 78)

    def d619(S):
        sk = S.sk
        A = the_wall(sk)
        e = A['empty']
        ey = (e[1] + e[3]) / 2
        lo = A['registers'][-1]
        ly = min((lo[0] + lo[1]) / 2, 700.0)
        t1, t2, t3 = S.t(W_(77, 'felled')), S.t(W_(77, 'on his side')), S.t(W_(77, 'drowned'))
        th = S.t(W_(77, 'hurry on'))
        tw = S.t(W_(77, 'the waking'))

        def strip(sk_):
            y = 990
            words = ["\u2018felled\u2019", "\u2018on his side\u2019", "\u2018drowned\u2019"]
            xs = [760, 1120, 1480]
            x0, x1 = 600, 1640
            sk_.items.append(('f', _rect(x0, y - 44, x1, y + 44), 1.0, HUD_L + 1, t1 - 0.2, 0.2))
            sk_.items.append(('w', _rect(x0, y - 44, x1, y + 44), tuple(LINENW), 0.45, HUD_L + 1, t1 - 0.2, 0.2))
            sk_.items.append(('s', _closed(_rect(x0, y - 44, x1, y + 44)), 1.4, 0.9, HUD_L + 1.2, t1 - 0.2, 0.2))
            for w, x, t in zip(words, xs, (t1, t2, t3)):
                pay = dict(txt=w, x=x, y=y, size=54, font='serif_i', anchor='mm', red=False, track=0)
                sk_.items.append(('t', pay, 1.0, HUD_L + 1.5, t, 0.2))
        S.cam = _cam([(0.0, (1.18, 960, ey + 60)), (th - 0.1, (1.24, 960, ey + 70)), (th + 0.9, (1.55, 960, ly - 20)),
                      (tw, (1.6, 960, ly - 10)), (S.dur, (1.66, 960, ly - 5))])
        hud = ch6_hud(None, extra=strip)
        _finish(S, hud, fade=lambda u: 1.0 - ss(min(1.0, max(0.0, (u - th) / 0.5))))
    add(W_(77, 'You write') - 0.25, d619, "619 'felled', 'on his side', 'drowned'; hurry on to the waking", 79)

    # ------------------------------------------------------------------ p78 the tomb under the black field
    def tomb_world(sk, t_ch, t_cof, t_band, pre):
        an = SE.set_lands(sk, 'day', pre=True)
        i0 = len(sk.items)
        sk.on(40)
        fl = ch6_chamber(sk, t_ch, 1.2)
        sk.on(44)
        ch6_coffin(sk, 482, fl - 14, 172, t_cof, 0.9, f=-1)
        sk.on(42)
        ch6_chamber_band(sk, t_band, 1.0)
        if pre:
            _pre(sk, i0)
        return an, fl

    def d620(S):
        sk = S.sk
        tc = S.t(W_(78, 'the dead hoped'))
        to = S.t(W_(78, 'become Osiris'))
        tw = S.t(W_(78, 'to write his'))
        an, fl = tomb_world(sk, tc - 0.2, to, tw, False)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (tc, (1.05, 860, 600)), (to + 0.4, (2.0, 595, 790)),
                      (S.dur, (2.1, 600, 800))])
        hud = ch6_hud(None)
        _finish(S, hud)
    add(T.ps(78) - 0.25, d620, '620 the tomb: every dead Egyptian became Osiris', 80)

    def d621(S):
        sk = S.sk
        tu = S.t(W_(78, 'the getting up'))
        tb = S.t(W_(78, 'planted barley'))
        ts_ = S.t(W_(78, 'to sprout'))
        an, fl = tomb_world(sk, -6, -6, -6, True)
        bx, by, bs = 676, fl - 30, 0.36
        bed_t0 = tb + 0.1
        flood = an['dyn']['flood']

        def bed(u):
            if u < bed_t0:
                return []
            its = PR.osiris_bed_dyn(u, 0, 0, s=bs, t0=ts_, dur=3.0, layer=46)
            out = []
            for it in its:
                if it[0] == 't':
                    continue
                P = np.asarray(it[1], float) * (1.0, 0.62) + (bx, by)
                out.append((it[0], P) + tuple(it[2:]))
            if u < bed_t0 + 0.6:            # inks in: grow it from the middle out
                k = (u - bed_t0) / 0.6
                out = [it for it in out if it[0] != 's' or k > 0.5]
            return out

        def fl_d(u):
            k = ss(min(1.0, max(0.0, (u - tu + 0.2) / 3.2)))
            return flood(u, k) if k > 0 else []
        S.cam = _cam([(0.0, (2.1, 600, 800)), (tb, (2.05, 620, 790)), (ts_ + 0.5, (1.75, 640, 730)),
                      (S.dur, (1.7, 640, 724))])
        hud = ch6_hud(None)
        _finish(S, hud, fl_d, bed)
    add(W_(78, 'So they wrote') - 0.25, d621, '621 the barley sprouts in the dark; the flood returns', 81)

    return out

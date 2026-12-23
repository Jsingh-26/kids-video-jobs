"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER III "The Pillar at Byblos", voice parts p30-p43.

Plutarch on paper (tag PLUTARCH, Greek key strip): Isis cuts a lock of her hair by the river, walks asking everyone,
children point the way (p30). The Egyptian voice on the wall (tag HYMN TO OSIRIS): a kite cut over the marsh, the
Louvre stela named, Budge's lines on a slip (p31); the Pyramid Texts: two kites at the bier, Isis with the throne sign,
Nephthys with the house-and-basket sign, then the two women mourners of a funeral (p32). The chest reaches Byblos on the
map, then on the shore with the BLUE LINE under it, set down by a clump of heather (p33); the bush becomes a trunk
round the chest, the king's pillar, Isis at the spring and the queen's baby (p34); the night nursery fire (ochre),
the swallow round the pillar, the queen's scream (p35); the snatch and the cross-link card to the Persephone film
(p36); the pillar cut open and the chest freed, the wrapped wood honoured, the trade route, the djed with its '?'
(p37); the open chest in the marsh (linen only), Set by moonlight, fourteen marks spreading on the map (p38); the
versions table and the tombs up the river (p39); the papyrus skiff, the three fish card (ad-safe: three fish and
their names, nothing else) and the body whole on the wall (p40); the gathering, Anubis, Thoth, the first mummy and
its copies (p41); the kite over the bier at night, then the same on the wall (p42, ad-safe: the kite and the bier,
nothing else); the EMPTY REGISTER again, Osiris down in the dark, Isis into the papyrus, Set on the throne (p43, REV).

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers made here (prefixed ch3_): ch3_hud / ch3_hud_dyn (screen-fixed overlay: source tag, key strip, quote slips),
ch3_slip, ch3_static / ch3_move, ch3_baby (a swaddled infant), ch3_sign (the throne / house-and-basket signs as wall
parts), ch3_tomb (a small tomb mark for the map), ch3_wall_bier (bier + lying Osiris for the wall), ch3_card_paper
(a plain paper ground for a card that carries a tag).
"""
import math
import numpy as np
import ink2
from ink2 import seg, arc, ellpoly, smooth, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets as S2
import sets_eg as SE
import cast_eg as CA
import props_eg as PR
import wall as WL
import cast as CAST
from pal import (OCHRE, SAND, SIENNA, UMBERW, DARK, LIMESTONE, OSIRISW, LINENW, STONE, SKIN, CREAMW)

TAU = 2 * math.pi
HUD_L = 400

# ---- natural arms in this chapter (the owner's standing rule; Gemini flagged ch3's arms on build 3)
# The kit's arm solve only bans elbows of 70-124 deg, so a 'soft' 125-140 deg bend (a hanging arm with the forearm held
# forward, a speaking hand, a wall figure's raised arm opened to 140 deg) still read as a bent, stiff arm. Inside this
# chapter every arm either hangs or reaches nearly straight (>= CH3_OPEN_CAST deg) or folds close against the body (the
# kit's near-body rule), and every wall figure's arm opens to CH3_OPEN_WALL deg: one long smooth line from the shoulder.
CH3_OPEN_CAST = 150.0
CH3_OPEN_WALL = 162.0


class _ch3_arms:
    """context: the chapter's stricter arm limits on the cast kit and the wall reliefs (restored on exit)"""
    def __enter__(self):
        self.old = (CAST.BAND_HI, WL.ARM_OPEN, WL.ARM_OPEN_WRITE, WL._arm)
        CAST.BAND_HI = CH3_OPEN_CAST
        WL.ARM_OPEN = CH3_OPEN_WALL
        WL.ARM_OPEN_WRITE = CH3_OPEN_CAST
        WL._arm = _ch3_wall_arm
        return self

    def __exit__(self, *a):
        CAST.BAND_HI, WL.ARM_OPEN, WL.ARM_OPEN_WRITE, WL._arm = self.old
        return False


_WALL_ARM = WL._arm


def _ch3_wall_arm(S, Hd, l1, l2, w0, w1, tight=False):
    """the wall's arm, with a carrier's free (lower) hand also let down long: the kit leaves a bearer's or bound
    figure's arms as posed (tight=True), which bent the hanging arm forward at ~140 deg"""
    if tight is True and Hd[1] > S[1]:          # the hand below the shoulder (screen y down): hang it nearly straight
        import stone
        Hd = stone.open_hand(S, Hd, l1, l2, CH3_OPEN_WALL, raised_only=False)
    return _WALL_ARM(S, Hd, l1, l2, w0, w1, tight)


def ch3_natural(draw):
    """wrap a shot's draw (and the per-frame dyn it sets) in the chapter's arm limits"""
    def d(S):
        with _ch3_arms():
            draw(S)
        dyn = S.dyn
        if dyn is not None:
            def dyn2(u):
                with _ch3_arms():
                    return dyn(u)
            S.dyn = dyn2
    return d


def ch3_paddle_arms(period=2.0):
    """per-frame arms for the kneeling paddler (CA.place_dyn 'paddle' dressing): both arms long and nearly straight
    through the whole stroke, the upper hand forward at shoulder height, the lower hand forward and down (the kit's
    paddle folded the far elbow up to the face, the oar across it). Targets lie past the arm's reach, so the solve
    leaves each arm at its natural straight limit along that direction."""
    def hand(u, sh, a0, amp, lag, kind):
        ph = TAU * ((u / period) % 1.0)
        a = math.radians(a0 + amp * math.sin(ph + lag))
        return CAST._A((sh[0] + 112 * math.cos(a), sh[1] + 112 * math.sin(a)), kind)
    return dict(arm_f=lambda u: hand(u, (-6.0, -146.0), -12.0, 10.0, 0.0, 'grip'),
                arm_n=lambda u: hand(u, (6.0, -143.0), 38.0, 12.0, 0.6, 'grip'))


def wall_reach(ang_deg, front=True, elbow=166.0, l1=0.165, l2=0.15):
    """a wall figure's hand (H units, as eg_figure's hands=) for an arm reaching from its shoulder at ang_deg above
    the forward horizontal (negative: below), the elbow opened to `elbow` deg: a long, almost straight line"""
    d = math.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * math.cos(math.radians(elbow)))
    sx = 0.135 if front else -0.135
    a = math.radians(ang_deg)
    return (sx + d * math.cos(a), 0.8 + d * math.sin(a))


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def _pre(sk, i0):
    myth.predrawn(sk, i0)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def ch3_static(fn, seed=5):
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch3_move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1]); p['x'] += dx; p['y'] += dy
            out.append(('t', p) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def _txt(sk, txt, x, y, t, size=44, font='serif_i', anchor='mm', L=None, a=1.0):
    pay = dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, red=False, track=0)
    sk.items.append(('t', pay, a, sk.layer if L is None else L, t, 0.3))


# soft arms for a figure standing at rest: the hands hang by the thighs (the kit's 'stand' folds the forearm forward)
STAND_ARMS = dict(arm_n=CAST._A((10, -106)), arm_f=CAST._A((-2, -108)))
# a child's pointing arm: one near-straight line from the shoulder, a little above level (the kit's point folded it)
CHILD_POINT = dict(arm_n=CAST._A((98, -218), 'point'))
# kneeling in grief: the near arm reaching down to the sand in front, the far hand resting long on the thigh (the kit's
# kneel_mourn lifted the elbow level with the hand at the face)
KNEEL_GRIEF = dict(arm_n=CAST._A((64, -72), 'open', wrist=0.2), arm_f=CAST._A((50, -72), 'open'))
# kneeling at the chest: the near arm reaching forward to it, nearly straight
KNEEL_REACH = dict(arm_n=CAST._A((98, -114), 'open', wrist=0.15), arm_f=CAST._A((50, -72), 'open'))
# the queen's alarm: both arms flung out toward the fire, long and open (the kit's mourn lifted the elbow to the face)
ALARM_ARMS = dict(arm_n=CAST._A((95, -216), 'open', wrist=-0.2), arm_f=CAST._A((90, -152), 'open'))


def ch3_shadow(items, x, y, rx, t0, L, ry=None, a=0.22):
    """a soft contact shadow on the ground under feet / a seat / a prop (so nothing reads as floating)"""
    items.append(('w', ellpoly(x, y + 2, rx, ry or max(6.0, rx * 0.16), 24), tuple(UMBERW), a, L, t0, 0.3))


def ch3_wash_with_fill(items, i0):
    """a figure / prop drawn stroke by stroke: give each colour wash its paper fill's start, so nothing is ever a
    blank white shape while the outline inks"""
    first = {}
    for it in items[i0:]:
        if it[0] == 'f':
            L = it[-3]
            first[L] = min(first.get(L, 1e9), it[-2])
    t_any = min(first.values()) if first else None
    for k in range(i0, len(items)):
        it = items[k]
        if it[0] == 'w' and t_any is not None:
            t = min(it[-2], first.get(it[-3], t_any))
            P = np.asarray(it[1], float)
            area = float(np.ptp(P[:, 0]) * np.ptp(P[:, 1])) if len(P) > 2 else 0.0
            need = 0.6 if area > 150000 else 0.3 if area > 20000 else 0.08    # myth.soften_fades stretches big washes
            items[k] = it[:-2] + (t - need + 0.02, need)          # complete the moment the paper fill lands


def ch3_rot(items, ang, piv):
    """rotate built items (no text) by ang radians about piv"""
    c, s_ = math.cos(ang), math.sin(ang)
    R = np.array([[c, -s_], [s_, c]])
    pv = np.asarray(piv, float)
    out = []
    for it in items:
        P = (np.asarray(it[1], float) - pv) @ R.T + pv
        out.append((it[0], P) + tuple(it[2:]))
    return out


# ======================================================================= the overlay (tag, key strip, slips)
def ch3_hud(tag=None, key=False, night=False, slips=(), seed=3, halo=False):
    sk = Sketch(seed)
    sk.on(HUD_L)
    if tag:
        if night:
            sk.at(-1.0)
            sk.glow(ellpoly(300, 992, 250, 62, 28), a=0.75, dur=0.01)
        sk.at(0.0)
        n0 = len(sk.items)
        CE.ink_tag(sk, tag, t0=0.0)
        if halo:     # on a map, the tag sits on a small paper halo like the map's own labels (no text over text)
            bx = [C.text_box(q[1]) for q in sk.items[n0:] if q[0] == 't']
            x0_ = min(b[0] for b in bx) - 16
            y0_ = min(b[1] for b in bx) - 42
            x1_ = max(b[2] for b in bx) + 18
            y1_ = max(b[3] for b in bx) + 12
            P = _rect(x0_, y0_, x1_, y1_)
            sk.items.insert(n0, ('w', P, tuple(CREAMW), 0.9, HUD_L - 0.3, 0.0, 0.01))
            sk.items.insert(n0, ('f', P, 1.0, HUD_L - 0.4, 0.0, 0.01))
    if key:
        sk.at(-5.0)
        i0 = len(sk.items)
        if night:
            sk.glow(_rect(40, 1030, 1880, 1076), a=0.55, dur=0.01)
        S2.meander(sk, 60, 1860, 1040, h=18, w=1.6, a=0.85)
        _pre(sk, i0)
    for sl in slips:
        ch3_slip(sk, **sl, night=night)
    return myth.soften_fades(sk.items)


def ch3_hud_dyn(items, cam):
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        out = []
        for it in at_time(items, u):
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


def ch3_caption(txt, t, x=1430, y=1012, size=40):
    """a small screen-fixed caption (lower right, clear of the source tag), whole and fast"""
    sk = Sketch(6)
    sk.on(HUD_L)
    _txt(sk, txt, x, y, t, size=size, L=HUD_L)
    return sk.items


def ch3_slip(sk, lines, ref, times, translator=CE.TR_PLU, y0=58, size=60, t_on=None, night=False, quotes=True,
             xc=960):
    """a quotation on a small paper slip (screen coords), each line whole and fast at its time; reference lower
    right with the blue rule under it"""
    lines = list(lines)
    if quotes:
        lines[0] = '\u2018' + lines[0]
        lines[-1] = lines[-1] + '\u2019'
    t_on = times[0] - 0.15 if t_on is None else t_on
    ws = [C.tw(l, size, 'serif_i') for l in lines]
    rs = 34
    rtxt = ref + ', ' + translator
    rw = C.tw(rtxt, rs, 'serif_i')
    W_ = max(max(ws), rw) + 110
    lh = size * 1.22
    Hh = len(lines) * lh + 34 + rs + 34
    x0, x1 = xc - W_ / 2, xc + W_ / 2
    y1 = y0 + Hh
    L = sk.layer
    sk.at(t_on)
    if night:
        sk.glow(_rect(x0 - 30, y0 - 24, x1 + 30, y1 + 24), a=0.92, dur=0.3)
    sk.items.append(('f', _rect(x0, y0, x1, y1), 1.0, L, t_on, 0.3))
    sk.items.append(('w', _rect(x0, y0, x1, y1), tuple(LINENW), 0.35, L, t_on, 0.3))
    for a, w in ((0, 1.6), (7, 0.9)):
        sk.items.append(('s', _closed(_rect(x0 + a, y0 + a, x1 - a, y1 - a)), w, 0.9, L + 0.2, t_on, 0.25))
    for k, (l, t) in enumerate(zip(lines, times)):
        y = y0 + 30 + lh * (k + 0.5)
        pay = dict(txt=l, x=xc, y=y, size=size, font='serif_i', anchor='mm', red=False, track=0)
        sk.items.append(('t', pay, 1.0, L + 0.5, t, 0.3))
    yr = y1 - 34 - rs / 2
    tr = times[-1] + 0.2
    pay = dict(txt=rtxt, x=x1 - 40, y=yr, size=rs, font='serif_i', anchor='rm', red=False, track=0)
    sk.items.append(('t', pay, 0.95, L + 0.5, tr, 0.3))
    sk.at(tr + 0.2)
    CE.blue_rule(sk, x1 - 40 - rw / 2, yr + 26, w=min(160, rw * 0.5), t0=tr + 0.2, dur=0.3)
    sk.on(L)
    return (x0, y0, x1, y1)


def _finish(S, hud, *dyns):
    hd = ch3_hud_dyn(hud, S.cam)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            if d is not None:
                out = out + list(d(u))
        return out
    S.dyn = dyn


def _setdyn(an, name, *args):
    f = an.get('dyn', {}).get(name)
    return (lambda u: f(u, *args)) if f else None


# ======================================================================= small drawings of this chapter
def ch3_baby(sk, x, y, s, t0, L, f=1):
    """a swaddled infant lying on its back: linen bundle with binding bands, a round head; (x, y) = under the middle"""
    body = ellpoly(x - 8 * s * f, y - 15 * s, 46 * s, 15 * s, 24)
    hx = x + 46 * s * f
    head = ellpoly(hx, y - 19 * s, 15 * s, 14 * s, 18)
    sk.items.append(('f', body, 1.0, L, t0, 0.2))
    sk.items.append(('w', body, tuple(LINENW), 0.7, L, t0, 0.3))
    sk.items.append(('s', _closed(body), 1.6, 0.95, L + 0.2, t0, 0.3))
    sk.items.append(('f', head, 1.0, L + 0.1, t0 + 0.1, 0.2))
    sk.items.append(('w', head, tuple(SKIN), 0.6, L + 0.1, t0 + 0.1, 0.3))
    sk.items.append(('s', _closed(head), 1.6, 0.95, L + 0.3, t0 + 0.1, 0.3))
    for k in (-26, -6, 14):
        xx = x + k * s * f
        sk.items.append(('s', seg((xx, y - 29 * s), (xx + 4 * s * f, y - 2 * s)), 1.1, 0.8, L + 0.25, t0 + 0.2, 0.2))


def ch3_sign(kind, x, yb, h, z=0):
    """a hieroglyph-like object sign as wall parts (drawn as an OBJECT over a goddess's head, not as writing):
    'throne' = Isis's seat sign (a block seat with a low back); 'nephthys' = house enclosure with a basket on top"""
    if kind == 'throne':
        P = np.array([(x - 0.5 * h, yb), (x - 0.5 * h, yb - 0.45 * h), (x + 0.12 * h, yb - 0.45 * h),
                      (x + 0.12 * h, yb - 1.0 * h), (x + 0.5 * h, yb - 1.0 * h), (x + 0.5 * h, yb)])
        parts = [WL._part(P, z, 'wood', 'body')]
    else:
        house = np.array([(x - 0.5 * h, yb), (x - 0.5 * h, yb - 0.55 * h), (x + 0.5 * h, yb - 0.55 * h),
                          (x + 0.5 * h, yb)])
        bas = np.vstack([np.array([(x - 0.42 * h, yb - 0.6 * h), (x + 0.42 * h, yb - 0.6 * h)]),
                         arc(x, yb - 0.6 * h, 0.42 * h, 0.4 * h, 0, 180)])
        parts = [WL._part(house, z, 'wood', 'body'), WL._part(bas, z + 1, 'wood', 'body')]
    return dict(parts=parts, details=[])


def ch3_wall_bier(x, base, Lb, z=0, face=1):
    bi = WL.bier(x, base, Lb, face, z=z)
    mu = WL.mummy(x, bi['top'] - 1, Lb * 0.8, face, lying=True, crown=None, z=z + 5)
    return bi, mu


def ch3_tomb(sk, x, y, t, L, s=1.0):
    """a small tomb mark on the map: a round-topped stela outline with a dot"""
    P = np.vstack([arc(x, y - 16 * s, 9 * s, 8 * s, 180, 360), np.array([(x + 9 * s, y), (x - 9 * s, y)])])
    sk.items.append(('f', P, 1.0, L, t, 0.15))
    sk.items.append(('w', P, tuple(SAND), 0.7, L, t, 0.2))
    sk.items.append(('s', _closed(P), 1.8, 1.0, L + 0.2, t, 0.25))


def ch3_card_paper(sk, t0=-5.0, L=0):
    """plain paper ground for a card that carries a tag: a faint sand wash and a thin ruled frame, no lotus border"""
    sk.items.append(('w', _rect(-200, -200, 2120, 1280), tuple(CREAMW), 0.35, L, t0, 0.1))
    sk.items.append(('s', _closed(_rect(70, 50, 1850, 1010)), 1.2, 0.5, L + 0.2, t0, 0.1))


def ch3_trunk_window(sk, items_from, cx, cy, t, L, rng_seed=9):
    """the cutaway in the Byblos trunk, made plain: the kit's own window and chest (items from items_from on) are
    dropped; in their place an opaque cut: a ring of pale cut wood, a dark hollow (paper-filled, so no scenery shows
    through), and the chest standing inside it, drawn in front of everything in the hollow; bark grain round it"""
    rx, ry = 96.0, 206.0
    keep = []
    for it in sk.items[items_from:]:
        if it[0] == 't':
            keep.append(it)
            continue
        P = np.asarray(it[1], float)
        inside = (((P[:, 0] - cx) / rx) ** 2 + ((P[:, 1] - cy) / ry) ** 2) <= 1.0
        if inside.mean() >= 0.6:
            continue
        keep.append(it)
    sk.items[items_from:] = keep
    rng = np.random.default_rng(rng_seed)
    tt = np.linspace(0, TAU, 44, endpoint=False)
    rr = 1.0 + 0.05 * np.sin(tt * 7 + 1) + 0.02 * np.sin(tt * 13)
    ring = np.stack([cx + 92 * rr * np.cos(tt), cy + 200 * rr * np.sin(tt)], 1)
    hol = np.stack([cx + 74 * rr * np.cos(tt), cy + 178 * rr * np.sin(tt)], 1)
    it = sk.items
    it.append(('f', ring, 1.0, L, t, 0.2))
    it.append(('w', ring, (196, 156, 112), 0.7, L, t, 0.3))
    it.append(('s', _closed(ring), 2.4, 1.0, L + 0.3, t, 0.4))
    for k in range(10):                                   # growth rings on the cut face
        a0 = rng.uniform(0, TAU)
        arc_ = np.stack([cx + 83 * np.cos(a0 + np.linspace(0, 0.5, 6)), cy + 189 * np.sin(a0 + np.linspace(0, 0.5, 6))], 1)
        it.append(('s', arc_, 0.9, 0.5, L + 0.35, t + 0.2, 0.2))
    it.append(('f', hol, 1.0, L + 0.5, t + 0.1, 0.2))
    it.append(('w', hol, tuple(DARK), 0.62, L + 0.5, t + 0.1, 0.3))
    it.append(('s', _closed(hol), 1.6, 0.9, L + 0.7, t + 0.1, 0.3))
    # the chest, upright, inside the hollow
    sk2 = Sketch(5)
    sk2.on(L + 2)
    PR.chest(sk2, 0.0, 0.0, s=0.5, f=1, ang=-math.pi / 2, t0=t + 0.35, dur=0.5, layer=L + 2, state='sealed')
    pts = np.vstack([np.asarray(q[1], float) for q in sk2.items if q[0] != 't'])
    lo, hi = pts.min(0), pts.max(0)
    sc = min(1.4, 120.0 / max(1.0, hi[0] - lo[0]), 320.0 / max(1.0, hi[1] - lo[1]))
    out = []
    for q in sk2.items:
        if q[0] == 't':
            continue
        P = (np.asarray(q[1], float) - (lo + hi) / 2) * sc + (cx, cy + 6)
        if q[0] in ('s', 'r'):
            out.append((q[0], P, q[2] * max(0.6, sc)) + tuple(q[3:]))
        else:
            out.append((q[0], P) + tuple(q[2:]))
    n0 = len(it)
    it.extend(out)
    ch3_wash_with_fill(it, n0)


def ch3_spring_set(sk, seed=305):
    """the spring at Byblos, rebuilt so everything sits on the ground plainly (the kit's version left a stone basin
    and an oval pool floating in the lower frame): the far hills, a sand plain, a rock outcrop standing on its own
    ground line at the right, water falling from a cleft into a stone-ringed pool at the outcrop's foot, the low rock
    Isis sits on, a heath tree; soft contact shadows under every base. Drawn pre (a place already seen).
    Returns dict(seat, pool, ground, behind_layer)"""
    R = SE._Run(sk, 0.0, True, 0, None, None, False, seed, False)
    W, x0, x1 = 1920.0, 0.0, 1920.0
    hor = 470.0
    rng = sk.rng
    R.L(0)
    SE.soft_band(sk, x0 - 80, x1 + 80, 200, hor + 4, SE.SKYW, 0.35, n=3, amp=14, seed=seed)
    mts = SE.ridge(sk, [(x0 + W * 0.3, hor), (x0 + W * 0.48, hor - 150), (x0 + W * 0.62, hor - 120),
                        (x0 + W * 0.78, hor - 230), (x0 + W * 0.92, hor - 180), (x1 + 80, hor - 210)], SE.OLIVE, 0.36,
                   w=3.0, base=hor + 2, shade=0.45, a=0.85, seed=seed)
    for k in range(14):
        cx = x0 + W * rng.uniform(0.5, 1.0)
        top = float(np.interp(cx, mts[:, 0], mts[:, 1]))
        SE.cedar(sk, cx, top + rng.uniform(30, 90), h=rng.uniform(40, 70), a=0.7)
    R.L(1)
    G = SE.rect(x0 - 80, hor + 20, x1 + 80, 1140)
    sk.occ(G)
    SE.pen(sk, seg((x0 - 80, hor + 20), (x1 + 80, hor + 40)), 2.4, 0.8)
    SE.wash(sk, G, SAND, 0.4)
    SE.soft_band(sk, x0 - 80, x1 + 80, hor + 20, 760, SE.OLIVE, 0.25, n=3, amp=16, seed=seed)
    # ground tufts and pebbles scattered over the plain (depth: smaller and paler further back)
    for k in range(40):
        y = rng.uniform(560, 1060)
        x = rng.uniform(x0, x1)
        if 1180 < x < 1760 and y < 900:
            continue
        sc = 0.4 + 0.6 * (y - 560) / 500
        SE.flick(sk, seg((x - 9 * sc, y), (x + 9 * sc, y)), w=1.0, a=0.35 + 0.3 * sc)
    # the outcrop: one mass standing on its ground line yb
    R.L(2)
    yb = 860.0
    for (rx_, ry_, a_, b_) in ((1640, yb, 300, 330), (1830, yb, 200, 400), (1420, yb, 170, 170), (1980, yb, 160, 260)):
        _shadow = ellpoly(rx_, yb + 6, a_ * 1.05, 16, 24)
        SE.wash(sk, _shadow, UMBERW, 0.22)
        S2_ = __import__('sets')
        S2_.rock(sk, rx_, ry_, a_, b_, seed=int(rx_) % 31, cracks=3)
    # the cleft and the falling water
    sx, sy = 1520.0, 640.0
    SE.flick(sk, seg((sx - 6, sy - 40), (sx + 4, sy + 10)), w=2.2, a=0.9)
    R.L(3)
    px, py, prx, pry = 1470.0, 892.0, 230.0, 34.0
    pool = ellpoly(px, py, prx, pry, 32)
    SE.wash(sk, ellpoly(px, py + 6, prx + 26, pry + 12, 32), UMBERW, 0.25)          # the damp rim
    sk.occ(pool)
    SE.ln(sk, _closed(pool), w=2.2, a=0.9)
    SE.wash(sk, pool, SE.SEA, 0.55)
    for k in range(4):
        yy = py - pry * 0.5 + k * pry * 0.33
        hw = prx * (0.7 - 0.12 * abs(k - 1.5))
        SE.flick(sk, seg((px - hw + rng.uniform(-20, 20), yy), (px + hw * 0.6 + rng.uniform(-20, 20), yy)), w=1.0, a=0.4)
    for k in range(3):
        SE.flick(sk, SE.quad((sx + k * 7, sy + 6), (sx + k * 7 - 10, sy + 120), (sx - 30 + k * 12, py - 8)), w=1.4, a=0.75)
    for k in range(11):                                   # stones ringing the near rim, each on the rim line
        a_ = math.pi * (0.05 + 0.9 * k / 10)
        stx, sty = px + (prx + 6) * math.cos(a_), py + (pry + 4) * math.sin(a_)
        st = np.vstack([arc(stx, sty, 20 + 6 * (k % 3), 12 + 3 * (k % 2), 180, 360, 10), [(stx - 20, sty)]])
        sk.occ(st)
        SE.ln(sk, st, w=1.5, a=0.9)
        SE.wash(sk, st, STONE, 0.5)
    SE.reeds(sk, px - prx - 40, px - prx + 70, py + 6, n=7, h=56)
    SE.reeds(sk, px + prx - 60, px + prx + 40, py + 4, n=5, h=44)
    # Isis's low rock seat and the heath tree, with their shadows
    R.L(4)
    SE.wash(sk, ellpoly(576, 902, 140, 14, 24), UMBERW, 0.24)
    S2_ = __import__('sets')
    S2_.rock(sk, 576, 900, 120, 44, seed=seed + 4, cracks=1)
    SE.wash(sk, ellpoly(230, 884, 70, 9, 20), UMBERW, 0.2)
    SE.heath_tree(sk, 230, 880, h=280, seed=3)
    an = dict(seat=(576, 860), pool=(px, py), ground=lambda x: 905.0, night=0.0, bounds=(x0, x1, 0, 1080),
              behind_layer=2)
    return R.finish(an)


def _wall_world(sk, rect, t0, dur, seed, n=1):
    WL.wall_slab(sk, rect, t0, dur * 0.6, seed=seed)
    return WL.registers(sk, rect, n, t0 + dur * 0.5, dur * 0.4)


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, ch3_natural(draw), name=name, seed=seed))

    out.append(CE.chapter_shot(T.card_start(30), None, 'III', 'The Pillar at Byblos'))

    # ------------------------------------------------------------------ p30 the lock of hair
    def d301(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True, x0=0, width=1920)
        g = an['ground']
        x = 700
        y = g(x) + 36                   # on the open sand, clear of the bank's edge
        tl = S.t(W_(30, 'she cuts off'))
        ch3_shadow(sk.items, x, y, 80, -30, 39)
        CA.place(sk, 'isis', 'kneel_mourn', x=x, y=y, s=1.05, face=1, t0=-30, layer=40, dress='mourning', **KNEEL_GRIEF)
        sk.on(60)
        PR.hair_lock(sk, x + 120, y - 8, s=0.9, ang=0.4, t0=tl + 0.5, dur=0.5, layer=60)
        S.cam = _cam([(0.0, (1.5, 780, y - 230)), (tl, (1.6, 790, y - 220)), (S.dur, (1.8, 800, y - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'ripples'))
    add(T.card_end(30), d301, '301 Isis cuts a lock of her hair', 31)

    # ------------------------------------------------------------------ p30 she wanders, questioning everyone
    def d302(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True, x0=0, width=3400)
        g0 = an['ground']
        g = lambda x: g0(x) + 36         # everyone on the open sand, clear of the bank's edge
        for x_, L_ in ((1350, 39), (2500, 49), (2420, 59)):
            ch3_shadow(sk.items, x_, g(x_), 56 if L_ < 59 else 40, -30, L_)
        CA.place(sk, 'man', 'stand', x=1350, y=g(1350), s=0.95, face=-1, t0=-30, layer=40, **STAND_ARMS)
        CA.place(sk, 'maid', 'stand', x=2500, y=g(2500), s=0.92, face=-1, t0=-30, layer=50, variant=1, **STAND_ARMS)
        sk.on(60)
        SE.jar(sk, 2420, g(2420), h=70)
        _pre(sk, 0)
        xk = lambda u: 500 + 1850 * (u / max(1.0, S.dur))
        walk = lambda u: ([('w', ellpoly(xk(u), g(xk(u)) + 2, 56, 9, 20), tuple(UMBERW), 0.22, 79)] +
                          CA.place_dyn(u, 'isis', 'walk', xk(u), g(xk(u)), s=1.0, face=1, layer=80, dress='mourning'))
        S.cam = lambda u: (1.15, min(2700, max(1010, xk(u) + 250)), 600)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, walk, _setdyn(an, 'ripples'))
    add(W_(30, 'She wanders everywhere') - 0.25, d302, '302 she wanders, questioning everyone', 32)

    # ------------------------------------------------------------------ p30 the children point
    def d303(S):
        sk = S.sk
        an = SE.set_desert(sk, 'river', pre=True)
        g = an['ground']
        tc = S.t(W_(30, 'some little children'))
        gy = lambda x: g(x) + 36           # on the open sand, clear of the bank's edge
        ch3_shadow(sk.items, 560, gy(560), 70, -30, 39)
        CA.place(sk, 'isis', 'speak', x=560, y=gy(560), s=1.05, face=1, t0=-30, layer=40, dress='mourning')
        for k, x in enumerate((860, 1010, 1160)):
            t_ = tc - 0.2 + 0.25 * k
            ch3_shadow(sk.items, x, gy(x), 40, t_, 59 + 12 * k)
            i0 = len(sk.items)
            CA.place(sk, 'child', 'point', x=x, y=gy(x), s=0.62 + 0.03 * k, face=1, t0=t_, dur=0.7,
                     layer=60 + 12 * k, variant=k, **CHILD_POINT)
            ch3_wash_with_fill(sk.items, i0)
        y0 = gy(860)
        S.cam = _cam([(0.0, (1.3, 860, y0 - 230)), (tc + 0.6, (1.35, 880, y0 - 220)), (S.dur, (1.6, 980, y0 - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'ripples'))
    add(W_(30, 'In the end') - 0.25, d303, '303 the children point downstream', 33)

    # ------------------------------------------------------------------ p31 the hymn: a kite over the marsh
    HY_RECT = (40, 140, 1880, 960)

    def hymn_wall(sk, t0, dur):
        regs = _wall_world(sk, HY_RECT, t0, dur * 0.3, seed=21)
        top, base = regs[0]
        H = base - top
        figs = []
        for k, x in enumerate((240, 480, 1400, 1640)):
            figs.append(WL.papyrus_clump(x, base, H * 0.5, z=10 + k, seed=k + 3))
        wl = dict(parts=[], details=WL.water(700, 1220, base - H * 0.1, base - 6, amp=6, per=26))
        kite = WL.kite(960, top + H * 0.38, H * 0.48, 1, 'spread', z=40)
        WL.sink(sk, figs + [wl], t0 + dur * 0.3, dur * 0.35)
        WL.sink(sk, kite, t0 + dur * 0.6, dur * 0.4)
        return top, base

    def d311(S):
        sk = S.sk
        tk = S.t(W_(31, 'tells the same'))
        top, base = hymn_wall(sk, 0.0, max(2.0, min(4.0, tk)))
        sk.on(30)
        t_cap = S.t(W_(31, 'now in the'))
        S.cam = drift(1.0, (960, 560), 1.12, (960, 520), S.dur)
        S.night = 0.0
        hud = ch3_hud('HYMN') + ch3_caption('Stela of Amenmose, Louvre C 286', t_cap)
        _finish(S, hud)
    add(T.ps(31) - 0.25, d311, '311 the hymn: a kite cut over the marsh', 34)

    def d312(S):
        sk = S.sk
        i0 = len(sk.items)
        top, base = hymn_wall(sk, -8, 3)
        _pre(sk, i0)
        t1 = S.t(W_(31, 'she went about'))
        t2 = S.t(W_(31, 'She flew round'))
        S.cam = _cam([(0.0, (1.05, 960, 560)), (S.dur, (1.4, 960, 600))])
        S.night = 0.0
        hud = ch3_hud('HYMN', slips=[dict(
            lines=['She went about seeking for him untiringly.',
                   'She flew round and round over this earth', 'uttering wailing cries of grief,'],
            ref='Hymn to Osiris', translator=CE.TR_HY, times=[t1, t2, t2 + 1.6], size=56, y0=40)])
        hud = hud + ch3_caption('Stela of Amenmose, Louvre C 286', -4)
        _finish(S, hud)
    add(W_(31, "In Budge's translation") - 0.25, d312, "312 Budge's lines over the kite", 35)

    # ------------------------------------------------------------------ p32 two kites at the bier (PT)
    def d321(S):
        sk = S.sk
        rect = (40, 300, 1880, 1050)
        regs = _wall_world(sk, rect, -6, 1.5, seed=22)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.0, z=0)
        tn = S.t(W_(32, 'Her sister Nephthys'))
        ti = S.t(W_(32, 'Isis comes'))
        ky = top + H * 0.42
        ks = H * 0.4
        neph = WL.kite(420, ky, ks, 1, 'spread', z=20)
        isis = WL.kite(1500, ky, ks, -1, 'spread', z=30)
        sn = ch3_sign('nephthys', 420 - ks * 0.06, ky - ks * 0.16, H * 0.12, z=24)
        si = ch3_sign('throne', 1500 + ks * 0.06, ky - ks * 0.16, H * 0.12, z=34)
        WL.sink(sk, [bi, mu], -4.0, 1.2)
        _pre(sk, 0)
        WL.sink(sk, [neph, sn], tn + 0.2, 1.2)
        WL.sink(sk, [isis, si], max(tn + 1.6, ti - 1.4), 1.2)
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.06, 960, 600))])
        S.night = 0.0
        hud = ch3_hud('PT', slips=[dict(lines=['Isis comes, Nephthys comes,',
                                               'one of them on the right, one of them on the left'],
                                        ref='Pyramid Texts \u00a7\u00a71255\u20136', translator=CE.TR_BR,
                                        times=[ti, S.t(W_(32, 'one of them'))], size=54, y0=24)])
        _finish(S, hud)
    add(T.ps(32) - 0.25, d321, '321 the wall: two kites at the bier', 36)

    def d322(S):
        sk = S.sk
        rect = (-300, 160, 2220, 960)
        regs = _wall_world(sk, rect, -6, 1.5, seed=23)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.05, z=0)
        # the classic mourning gesture: the front arm raised in one long near-straight line, the back arm hanging
        mh = (wall_reach(62, elbow=172), WL.POSES['stand'][1])
        ml = WL.eg_figure(960 - H * 0.82, base, H * 0.86, 1, 'human', None, 'f', 'mourn', z=20, hands=mh)
        mr = WL.eg_figure(960 + H * 0.82, base, H * 0.86, -1, 'human', None, 'f', 'mourn', z=30, hands=mh)
        tm = S.t(W_(32, 'two women mourners'))
        WL.sink(sk, [bi, mu], -4.0, 1.0)
        _pre(sk, 0)
        WL.sink(sk, [ml, mr], tm - 0.3, 1.2)
        S.cam = lambda u: (1.12, 860 + 200 * ss(u / max(1.0, S.dur)), 560)
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(W_(32, 'Egyptian funerals cast') - 0.25, d322, '322 the wall: two women mourners at a bier', 37)

    # ------------------------------------------------------------------ p33 the map: the chest reaches Byblos
    def d331(S):
        sk = S.sk
        A = CE.map_card(sk, 'emed', t0=-6, dur=3.0, labels=True, drift=False, border=False)
        _pre(sk, 0)
        sk.on(70)
        tb = S.t(W_(33, 'to Byblos'))
        P = CE.drift_line(sk, -0.2, max(1.0, tb - 0.2), A['proj'])
        bx, by = A['pts']['byblos']
        PR.chest(sk, bx - 34, by + 4, s=0.12, f=1, t0=tb, dur=0.4, layer=80, state='closed')
        sk.items.append(('r', ink2.wave(bx - 62, bx - 4, by + 5, 1.4, 30), 2.2, 1.0, 85, tb + 0.2, 0.4))
        _txt(sk, '(Lebanon today)', bx + 22, by + 46, S.t(W_(33, 'what is now')), size=40, anchor='lm', L=90)
        # Astra fix (Dec 23): the whole map stays in frame (a push cut the title and the Delta labels in half)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.dur, (1.05, 990, 540))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, halo=True)
        _finish(S, hud)
    add(T.ps(33) - 0.25, d331, '331 the map: the chest reaches Byblos', 38)

    # ------------------------------------------------------------------ p33 the shore: set down in the heather
    def d332(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'shore', pre=True, tree=False)
        tx, ty = an['tree']
        tq = S.t(W_(33, 'the waves had'))
        A = PR.tree_pillar(sk, 'bush', tx, ty, s=0.9, t0=-30, layer=40)
        cy = A['chest'][1] + 18
        line = lambda u: PR.flood_line_dyn(u, tx - 260, tx + 120, cy, layer=38)
        tt = S.t(W_(33, 'a tamarisk'))
        sk.on(90)
        S.cam = _cam([(0.0, (1.15, tx - 200, 640)), (tq, (1.3, tx - 60, 700)), (S.dur, (1.4, tx - 20, 700))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, slips=[dict(
            lines=['the waves had gently set it down', 'in the midst of a clump of heather'],
            ref='Plutarch, Isis and Osiris 15', times=[tq, tq + 1.6], size=58)])
        sk2 = Sketch(4)
        sk2.on(HUD_L)
        _txt(sk2, 'or, in other retellings, a tamarisk', 1420, 960, tt - 0.1, size=44, L=HUD_L)
        hud = hud + sk2.items
        _finish(S, hud, line, _setdyn(an, 'sea'))
    add(W_(33, 'There, Plutarch says') - 0.25, d332, '332 the shore: the chest in the heather (blue line)', 39)

    # ------------------------------------------------------------------ p33-34 it grows into a great trunk
    def d341(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'shore', pre=True, tree=False)
        tx, ty = an['tree']
        tg = 0.3
        dg = max(2.5, S.t(W_(34, 'with the chest')) - 0.2)
        i0 = len(sk.items)
        A = PR.tree_pillar(sk, 'trunk', tx, ty, s=1.0, t0=tg, dur=dg, layer=40)
        ch3_wash_with_fill(sk.items, i0)      # the trunk is bark-washed wood from its first stroke, never white paper
        wx, wy = A['window'] if 'window' in A else A['chest']
        ch3_trunk_window(sk, i0, wx, wy, tg - 0.05, 52)   # the chest is never out of sight as the trunk covers the bush
        bush = ch3_static(lambda s_: PR.tree_pillar(s_, 'bush', tx, ty, s=0.9, t0=-40, layer=30))
        t_sw = tg + 0.35 * dg
        bushd = lambda u: bush if u < t_sw else []
        S.cam = _cam([(0.0, (1.3, tx, 700)), (S.t(W_(34, 'with the chest')), (1.05, tx - 40, 520)),
                      (S.dur, (1.25, tx, A['chest'][1]))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, bushd, _setdyn(an, 'sea'))
    add(W_(33, 'And it grows') - 0.25, d341, '341 the bush grows into a trunk round the chest', 40)

    # ------------------------------------------------------------------ p34 the king's pillar
    def d342(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        px, py = an['pillar']
        top = an['pillar_top'][1]
        s = (py - top) / 630.0
        A = PR.tree_pillar(sk, 'pillar', px, py, s=s, t0=-30, layer=30)
        tk = S.t(W_(34, 'The king of'))
        ch3_shadow(sk.items, px + 330, py + 6, 60, tk, 59)
        i0 = len(sk.items)
        CA.place(sk, 'king_byblos', 'point', x=px + 330, y=py + 6, s=1.0, face=-1, t0=tk, dur=0.8, layer=60)
        ch3_wash_with_fill(sk.items, i0)
        # the floor and the king's feet stay in view above the key strip (floor at screen y <= ~930)
        S.cam = _cam([(0.0, (1.3, px + 120, 380)), (tk + 0.3, (1.25, px + 150, py - 330)),
                      (S.dur, (1.1, px + 220, py - 320))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(W_(34, 'The king of') - 0.25, d342, "342 the king's pillar holds the roof", 41)

    # ------------------------------------------------------------------ p34 Isis at the spring; the queen's baby
    def d343(S):
        sk = S.sk
        an = ch3_spring_set(sk)
        sx, sy = an['seat']
        CA.place(sk, 'isis', 'seated', x=sx, y=sy, s=1.0, face=1, t0=-30, layer=40, dress='mourning')
        tq = S.t(W_(34, 'nurse to the'))
        tm = S.t(W_(34, 'and soon she'))
        gy = an['ground'](0)
        xm = lambda u: 1700 - 720 * ss(min(1.0, max(0.0, (u - tm + 1.4) / 2.2)))
        stand_m = lambda u: not (0 < u - tm + 1.4 < 2.2)

        def maid(u):
            if u <= tm - 1.4:
                return []
            sh = [('w', ellpoly(xm(u), gy + 2, 52, 9, 20), tuple(UMBERW), 0.22, 59)]
            kw = STAND_ARMS if stand_m(u) else {}
            return sh + CA.place_dyn(u, 'maid', 'stand' if stand_m(u) else 'walk', xm(u), gy, s=0.95, face=-1,
                                     layer=60, variant=2, **kw)
        sk.on(80)
        ch3_shadow(sk.items, 1250, gy, 60, tq, 79)
        i0 = len(sk.items)
        CA.place(sk, 'queen_byblos', 'hold_child', x=1250, y=gy, s=1.0, face=-1, t0=tq, dur=0.8, layer=80)
        ch3_wash_with_fill(sk.items, i0)
        S.cam = _cam([(0.0, (1.3, sx + 120, 640)), (tm - 1.0, (1.3, sx + 150, 640)), (tq + 0.5, (1.02, 960, 560)),
                      (S.dur, (1.05, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, maid)
    add(W_(34, 'Isis arrives, sits') - 0.25, d343, '343 Isis at the spring; the queen and her baby', 42)

    # ------------------------------------------------------------------ p35 the nursery fire
    def d351(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        tb = S.t(W_(35, 'lays the child'))
        ch3_baby(sk, hx, hy - 14, 1.0, tb + 0.2, 70)
        yi = hy - 6                       # Isis stands on the same floor plane as the hearth, not on the wall line
        ch3_shadow(sk.items, hx - 290, yi, 64, -30, 39)
        CA.place(sk, 'isis', 'arm_out', x=hx - 290, y=yi, s=1.0, face=1, t0=-30, layer=40, dress='mourning')
        S.cam = _cam([(0.0, (1.15, hx - 160, 700)), (S.dur, (1.4, hx - 80, 760))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(T.ps(35) - 0.25, d351, '351 the nursery fire: the child on the embers', 43)

    # ------------------------------------------------------------------ p35 the swallow round the pillar
    def d352(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        px, py = an['pillar']
        cy = an['pillar_top'][1] + 170
        sw = lambda u: PR.swallow_circle_dyn(u, px, cy, rx=170, ry=46, period=2.6, s=1.5, layer=60,
                                             behind_layer=an.get('behind_layer', 2) - 0.5)
        tq = S.t(W_(35, 'turn into a swallow'))
        S.cam = _cam([(0.0, (1.5, max(px + 120, 645), cy + 120)), (S.dur, (1.4, max(px + 160, 690), cy + 150))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True, slips=[dict(
            lines=['she herself would turn into a swallow', 'and flit about the pillar with a wailing lament'],
            ref='Plutarch, Isis and Osiris 16', times=[tq - 0.6, S.t(W_(35, 'and flit about'))], size=50,
            y0=700)])
        _finish(S, hud, sw, _setdyn(an, 'fire'))
    add(W_(35, 'she herself would') - 0.25, d352, '352 the swallow round the pillar', 44)

    # ------------------------------------------------------------------ p35 the queen sees, and screams
    def d353(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        ch3_baby(sk, hx, hy - 14, 1.0, -30, 70)
        dx = an['door'][0]
        tq = S.t(W_(35, 'the queen sees'))
        yq = an['floor'] + 26             # just inside the room, in front of the doorway
        ch3_shadow(sk.items, dx - 50, yq, 56, tq - 0.1, 49)
        i0 = len(sk.items)
        CA.place(sk, 'queen_byblos', 'mourn', x=dx - 50, y=yq, s=1.0, face=-1, t0=tq - 0.1, dur=0.7, layer=50,
                 **ALARM_ARMS)
        ch3_wash_with_fill(sk.items, i0)
        cxm = lambda z: min((hx + dx) / 2 + 40, 1975 - 960 / z)    # never past the room's right edge
        S.cam = _cam([(0.0, (1.2, cxm(1.2), 700)), (S.dur, (1.4, cxm(1.4), 690))])
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(W_(35, 'One night the') - 0.25, d353, '353 the queen sees her baby in the flames', 45)

    # ------------------------------------------------------------------ p36 the snatch; the child stays mortal
    def d361(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'nursery', pre=True)
        hx, hy = an['hearth']
        fl = an['floor']
        yf = hy - 6
        ch3_shadow(sk.items, hx + 260, yf, 58, -30, 49)
        ch3_shadow(sk.items, hx - 330, yf, 58, -30, 39)
        CA.place(sk, 'queen_byblos', 'hold_child', x=hx + 260, y=yf, s=1.0, face=-1, t0=-30, layer=50)
        CA.place(sk, 'isis', 'stand', x=hx - 330, y=yf, s=1.02, face=1, t0=-30, layer=40, dress='mourning',
                 **STAND_ARMS)
        S.cam = drift(1.2, (hx - 30, 640), 1.3, (hx - 10, 650), S.dur)
        S.night = an.get('night', 0.74)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, _setdyn(an, 'fire'))
    add(T.ps(36) - 0.25, d361, '361 the queen snatches the child; Isis stands', 46)

    # ------------------------------------------------------------------ p36 the cross-link card
    def d362(S):
        sk = S.sk
        CE.crosslink_card(sk, t0=0.0, dur=2.2)
        tq = S.t(W_(36, 'it is Demeter'))
        # a small inset: a veiled nurse holding a baby over a little fire (the scene of film 1, in miniature)
        sk.on(50)
        bx0, by0, bx1, by1 = 690, 660, 1230, 935
        fr = _rect(bx0, by0, bx1, by1)
        sk.items.append(('f', fr, 1.0, 48, tq - 0.4, 0.2))
        sk.items.append(('s', _closed(fr), 1.6, 0.9, 48.3, tq - 0.4, 0.3))
        sk.items.append(('w', _rect(bx0 + 150, by1 - 62, bx1 - 70, by1 - 30), tuple(SAND), 0.6, 49, tq, 0.2))
        fx, fy = bx1 - 170, by1 - 60
        for k, (dx, h) in enumerate(((-26, 46), (0, 70), (24, 40))):
            fl = smooth((fx + dx - 16, fy), (fx + dx - 12, fy - h * 0.5), (fx + dx, fy - h), (fx + dx + 12, fy - h * 0.5),
                        (fx + dx + 16, fy))
            sk.items.append(('f', fl, 1.0, 49.1, tq, 0.2))
            sk.items.append(('w', fl, tuple(OCHRE), 0.8, 49.2, tq, 0.3))
            sk.items.append(('s', fl, 1.4, 0.9, 49.3, tq, 0.3))
        CA.place(sk, 'isis', 'hold_child', x=bx0 + 200, y=by1 - 16, s=0.8, face=1,
                 t0=tq - 0.2, dur=1.0, layer=52, dress='old')
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(36, 'If you saw') - 0.25, d362, '362 cross-link: Demeter at Eleusis', 47)

    # ------------------------------------------------------------------ p37 the pillar cut open, the chest freed
    def d371(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        px, py = an['pillar']
        top = an['pillar_top'][1]
        s = (py - top) / 630.0
        A = PR.tree_pillar(sk, 'pillar', px, py, s=s, t0=-30, layer=30)
        tr = S.t(W_(37, 'Isis reveals herself'))
        tc = S.t(W_(37, 'cuts the chest'))
        yf = py + 30                      # everyone on the floor in front of the wall line
        ch3_shadow(sk.items, px + 290, yf, 66, -30, 69)
        CA.place(sk, 'isis', 'stand', x=px + 290, y=yf, s=1.15, face=-1, t0=-30, layer=70, **STAND_ARMS)
        # the court already bowed low before her (whole figures from the first frame: no white half-drawn shapes)
        for k, (who, x) in enumerate((('king_byblos', 1380), ('maid', 1580), ('man', 1760))):
            ch3_shadow(sk.items, x, yf, 54, -30, 89 + 12 * k)
            CA.place(sk, who, 'bow', x=x, y=yf, s=0.95, face=-1, t0=-30, layer=90 + 12 * k, variant=k)
        cx, cyc = A['chest']
        slot = smooth((cx - 30 * s, cyc - 120 * s), (cx, cyc - 140 * s), (cx + 30 * s, cyc - 120 * s),
                      (cx + 32 * s, cyc + 130 * s), (cx - 32 * s, cyc + 130 * s), (cx - 30 * s, cyc - 120 * s))
        sk.items.append(('w', slot, tuple(OSIRISW), 0.8, 36, tc, 0.4))
        sk.items.append(('s', slot, 1.8, 1.0, 36.3, tc, 0.4))
        PR.chest(sk, px + 40, py + 40, s=0.5, f=1, t0=tc + 0.5, dur=0.8, layer=120, state='sealed')
        S.cam = _cam([(0.0, (1.05, 1000, 560)), (tc, (1.1, 900, 600)), (S.dur, (1.3, px + 60, 720))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(T.ps(37) - 0.25, d371, '371 Isis revealed; the pillar cut open, the chest freed', 48)

    # ------------------------------------------------------------------ p37 the wood wrapped in linen, honoured
    def d372(S):
        sk = S.sk
        an = SE.set_byblos(sk, 'hall', pre=True, pillar=False)
        fl = an['floor']
        x = 1060
        sk.on(20)
        pl = _rect(x - 140, fl - 70, x + 140, fl)
        sk.items.append(('f', pl, 1.0, 20, 0.0, 0.2))
        sk.items.append(('w', pl, tuple(STONE), 0.45, 20, 0.0, 0.4))
        sk.items.append(('s', _closed(pl), 2.0, 1.0, 20.3, 0.0, 0.5))
        i0 = len(sk.items)
        PR.tree_pillar(sk, 'wrapped', x, fl - 70, s=0.95, t0=0.4, dur=1.8, layer=30)
        ch3_wash_with_fill(sk.items, i0)          # wood and linen washed from the first stroke (no white shape)
        sk.on(60)
        sk.at(1.5)
        SE.lamp_stand(sk, x - 330, fl, h=210)
        sk.at(1.9)
        SE.lamp_stand(sk, x + 330, fl, h=210)
        S.cam = drift(1.15, (x, 560), 1.25, (x, 520), S.dur)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud)
    add(W_(37, 'The wood stays') - 0.25, d372, '372 the wood wrapped in linen and honoured', 49)

    # ------------------------------------------------------------------ p37 the trade route (film's voice)
    def d373(S):
        sk = S.sk
        A = CE.map_card(sk, 'emed', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        P = np.array(A['pts']['tanitic'], float)
        Q = np.array(A['pts']['byblos'], float)
        sk.on(70)
        for k in range(14):
            a = P + (Q - P) * (k / 14.0 + 0.02)
            b = P + (Q - P) * (k / 14.0 + 0.045)
            sk.items.append(('s', seg(a + (30, 0), b + (30, 0)), 2.0, 0.75, 70, 0.2 + 0.08 * k, 0.1))

        def ships(u):
            o = []
            for k, ph in enumerate((0.0, 0.5)):
                q = ((u / 9.0) + ph) % 1.0
                p = P + (Q - P) * (0.08 + 0.84 * q) + (60 if k else 10, 0)
                o += PR.ship_dyn(u, p[0], p[1], s=0.2, f=1 if k == 0 else -1, layer=80 + 10 * k, heave=1.5)
            return o
        # the whole map with its title cartouche in view (a tighter frame cut the title mid-word)
        S.cam = drift(1.0, (960, 540), 1.06, (1000, 545), S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud, ships)
    add(W_(37, 'No Egyptian version') - 0.25, d373, '373 Egypt traded with Byblos', 50)

    # ------------------------------------------------------------------ p37 the djed, with a question mark
    def d374(S):
        sk = S.sk
        CE.lotus_border(sk, t0=0.0, dur=0.8)
        sk.on(20)
        PR.djed(sk, 960, 800, s=2.2, t0=0.3, dur=1.4, layer=20, label=True, size=110)
        _txt(sk, 'djed pillar?  (a modern suggestion)', 960, 900, 1.6, size=46, L=30)
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(37, 'Some see an') - 0.25, d374, '374 the djed pillar, with a question mark', 51)

    # ------------------------------------------------------------------ p38 home: the open chest in the marsh
    def d381(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'thicket', pre=True)
        bx, by = an['bank']
        g = an['ground']
        PR.skiff(sk, 1250, an['waterline'], s=0.9, f=-1, t0=-30, layer=30)
        x = 820
        PR.chest(sk, x, g(x), s=0.85, f=1, t0=-30, layer=50, state='opened', contents='linen')
        to = S.t(W_(38, 'lays her face'))
        CA.place(sk, 'isis', 'kneel_mourn', x=x - 240, y=g(x), s=1.0, face=1, t0=-30, layer=70, **KNEEL_REACH)
        S.cam = _cam([(0.0, (1.15, 960, g(x) - 260)), (to, (1.35, 800, g(x) - 220)), (S.dur, (1.45, 760, g(x) - 200))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, _setdyn(an, 'water'), _setdyn(an, 'reeds'))
    add(T.ps(38) - 0.25, d381, '381 home in the marsh: the opened chest', 52)

    # ------------------------------------------------------------------ p38 Set, hunting by moonlight
    def d382(S):
        sk = S.sk
        an = SE.set_nile(sk, 'river', pre=True)
        g = an['ground']
        # the chest lies washed up on the sloping bank, tilted to the slope (its whole base on the mud), reeds round it
        cx = 470.0
        x_a, x_b = cx - 150, cx + 150
        ang = math.atan2(g(x_b) - g(x_a), x_b - x_a)
        sk.items.append(('w', ch3_rot([('w', ellpoly(cx, g(cx) + 4, 175, 14, 24))], ang, (cx, g(cx)))[0][1],
                         tuple(DARK), 0.3, 39, -30, 0.1))
        PR.chest(sk, cx, g(cx) + 6, s=0.6, f=-1, ang=ang, t0=-30, layer=40, state='closed')
        sk.on(48)
        SE.reeds(sk, cx - 200, cx - 60, g(cx - 130) + 8, n=9, h=64, seed=5)
        SE.reeds(sk, cx + 70, cx + 230, g(cx + 150) + 8, n=9, h=60, seed=6)
        _pre(sk, 0)
        tf = S.t(W_(38, 'finds it'))
        x_stop = cx - 290
        xs = lambda u: x_stop - 900 * (1 - ss(min(1.0, u / max(0.5, tf - 0.3))))
        walking = lambda u: u < tf - 0.3

        def setf(u):
            x = xs(u)
            sh = [('w', ellpoly(x, g(x) + 3, 56, 9, 20), tuple(DARK), 0.3, 69)]
            kw = {} if walking(u) else STAND_ARMS
            return sh + CA.place_dyn(u, 'set', 'walk' if walking(u) else 'stand', x, g(x) + 2, s=0.95, face=1,
                                     layer=70, **kw)
        z0 = 1.35
        S.cam = lambda u: (z0, max(-75 + 960 / z0, xs(u) + 300), g(cx) - 200)
        S.night = an.get('night', 0.72)
        hud = ch3_hud('PLU', key=True, night=True)
        _finish(S, hud, setf, _setdyn(an, 'water'))
    add(W_(38, 'But Set, hunting') - 0.25, d382, '382 Set, hunting by moonlight, finds the chest', 53)

    # ------------------------------------------------------------------ p38 fourteen marks spread on the map
    def d383(S):
        sk = S.sk
        A = CE.map_card(sk, 'egypt', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        tq = S.t(W_(38, 'recognizing the body'))
        tm = S.t(W_(38, 'fourteen parts'))
        sk.on(80)
        CE.fourteen_marks(sk, tm - 0.6, 2.4, view='egypt', proj=A['proj'])
        S.cam = _cam([(0.0, (1.5, 930, 440)), (tm - 0.6, (1.4, 940, 460)), (S.dur, (1.0, 960, 560))])
        S.night = 0.0
        # the slip sits to the right of the Nile, over the empty desert, clear of every map label
        hud = ch3_hud('PLU', key=True, halo=True, slips=[dict(lines=['Recognizing the body', 'he divided it into fourteen parts'],
                                                   ref='Plutarch, Isis and Osiris 18', times=[tq, tq + 0.8], size=50,
                                                   y0=420, xc=1470)])
        _finish(S, hud)
    add(W_(38, "In Plutarch's flat") - 0.25, d383, '383 the map: fourteen marks spreading', 54)

    # ------------------------------------------------------------------ p39 the versions table
    def d391(S):
        sk = S.sk
        rows = [('Plutarch', 'c. 100 CE', '14'), ('Diodorus', 'c. 50 BCE', '26'), ('some Egyptian lists', '', '42')]
        rt = [W_(39, 'fourteen pieces'), W_(39, 'twenty-six'), W_(39, 'forty-two')]
        CE.versions_table(sk, 'pieces', t0=0.0, dur=2.0, rows=rows, row_times=[S.t(t) - 0.1 for t in rt])
        S.cam = C.card_cam(S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(T.ps(39) - 0.25, d391, '391 versions: how many pieces', 55)

    # ------------------------------------------------------------------ p39 a tomb of Osiris in many towns
    def d392(S):
        sk = S.sk
        A = CE.map_card(sk, 'egypt', t0=-6, dur=3.0, labels=True, border=False)
        _pre(sk, 0)
        pts = A['pts']
        keys = ['buto', 'sais', 'heliopolis', 'memphis', 'abydos', 'thebes', 'philae']
        sk.on(90)
        t0 = 0.3
        for k, kk in enumerate(keys):
            x, y = pts[kk]
            ch3_tomb(sk, x + 22, y - 4, t0 + 0.45 * k, 90, s=1.2)
        ax, ay = pts['abydos']
        _txt(sk, '\u2018a tomb of Osiris\u2019', ax + 60, ay - 50, S.t(W_(39, 'a tomb of')), size=44, anchor='lm',
             L=95)
        S.cam = _cam([(0.0, (1.45, 930, 330)), (t0 + 2.0, (1.4, 980, 560)), (S.dur, (1.35, 1060, 720))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(39, 'That is why') - 0.25, d392, '392 the map: a tomb of Osiris in many towns', 56)

    # ------------------------------------------------------------------ p40 the papyrus boat in the marsh
    def d401(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'channel', pre=True, x0=0, width=3200)
        wl = an['waterline']
        PR.crocodile(sk, 2350, wl + 40, s=0.8, f=-1, t0=-30, layer=40)
        _pre(sk, 0)
        sk_f = PR._afloat(PR.skiff_fig(), 12, -190, 190, True)
        xk = lambda u: 500 + 1300 * (u / max(1.0, S.dur))
        boat = lambda u: PR.dyn(sk_f, xk(u), wl, s=0.95, f=1, layer=60, u=u)
        isis = lambda u: CA.place_dyn(u, 'isis', 'paddle', xk(u), wl, s=0.95, face=1, layer=70, **ch3_paddle_arms())
        S.cam = lambda u: (1.2, xk(u) + 200, 640)
        S.night = 0.0
        hud = ch3_hud('PLU', key=True)
        _finish(S, hud, boat, isis, _setdyn(an, 'water'), _setdyn(an, 'reeds'))
    add(T.ps(40) - 0.25, d401, '401 Isis searches the marsh in a papyrus boat', 57)

    # ------------------------------------------------------------------ p40 the three fish (ad-safe)
    def d402(S):
        sk = S.sk
        ch3_card_paper(sk)
        tf = S.t(W_(40, 'three kinds of'))
        sk.on(20)
        A = PR.fish_row(sk, 960, 560, s=2.0, gap=280, t0=min(tf - 0.3, 0.3), dur=1.4, layer=20)   # no empty card
        for k, lab in (('lepidotus', 'the lepidotus'), ('oxyrhynchus', 'the pike'), ('phagrus', 'the sea-bream')):
            lx, ly = A['label_' + k]
            _txt(sk, lab, lx, ly + 60, tf + 1.2, size=50, L=30)
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.dur, (1.08, 960, 560))])
        S.night = 0.0
        hud = ch3_hud('PLU', key=True, slips=[dict(lines=['the lepidotus, the sea-bream, and the pike had fed upon it'],
                                                   ref='Plutarch, Isis and Osiris 18', times=[tf + 1.6], size=54,
                                                   y0=40)])
        _finish(S, hud)
    add(W_(40, 'Plutarch says three') - 0.25, d402, '402 the three fish (card)', 58)

    # ------------------------------------------------------------------ p40 on the wall the body is whole
    def d403(S):
        sk = S.sk
        rect = (40, 200, 1880, 960)
        regs = _wall_world(sk, rect, 0.0, 1.0, seed=24)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.3, z=0)
        WL.text_columns(sk, 120, top + 20, 330, base - 20, 4, 'empty', 0.6, 0.6)
        WL.sink(sk, [bi, mu], S.t(W_(40, 'the body is')) - 0.6, 1.2)
        S.cam = drift(1.0, (960, 560), 1.15, (960, 600), S.dur)
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(40, 'Egyptian texts know') - 0.25, d403, '403 the wall: the body whole', 59)

    # ------------------------------------------------------------------ p41 the gathering (PT)
    def d411(S):
        sk = S.sk
        rect = (-200, 150, 2600, 1000)
        regs = _wall_world(sk, rect, -6, 1.5, seed=25)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(1200, base, H * 0.85, z=0)
        ti = S.t(W_(41, 'Isis and Nephthys'))
        ta = S.t(W_(41, 'the jackal god'))
        tt = S.t(W_(41, 'the ibis god'))
        hk = H * 0.86
        kb = base + 0.028 * hk            # kneelers: the dress hem (not just the toe) rests on the baseline
        raised = (wall_reach(58, elbow=172), (0.12, 0.5))    # the mourning arm lifted in one long near-straight line
        isis = WL.eg_figure(280, kb, hk, 1, 'human', 'isis', 'f', 'mourn', seat='kneel', z=20, hands=raised)
        neph = WL.eg_figure(700, kb, hk, 1, 'human', 'nephthys', 'f', 'mourn', seat='kneel', z=30, hands=raised)
        # Anubis stands clear of the bier's lion head, reaching over the mummy's head with a long, near-straight arm
        anub = WL.eg_figure(1200 + H * 0.72, base, hk, -1, 'jackal', None, 'm', 'offer', z=50,
                            hands=(wall_reach(-30), WL.POSES['stand'][1]))      # one arm reaching over the mummy, one hanging
        thot = WL.eg_figure(1200 + H * 1.42, base, hk, -1, 'ibis', None, 'm', 'offer', hold='palette', z=60,
                            hands=(wall_reach(-36), (-0.1, 0.47)))   # reed held out, palette at his side
        WL.sink(sk, [bi, mu], -4.0, 1.0)
        _pre(sk, 0)
        WL.sink(sk, [isis, neph], ti - 0.4, 1.0)
        WL.sink(sk, anub, ta - 1.1, 0.6)          # whole (head included) before the camera arrives
        WL.sink(sk, thot, tt - 1.0, 0.6)
        cy = base - 345                           # the baseline stays above the source tag
        S.cam = _cam([(0.0, (1.15, 1150, cy)), (ti, (1.15, 720, cy)), (ta + 0.3, (1.15, 1480, cy)),
                      (tt + 0.3, (1.15, 1700, cy)), (S.dur, (1.1, 1660, cy - 10))])
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(T.ps(41) - 0.25, d411, '411 the wall: the gathering, Anubis, Thoth', 60)

    # ------------------------------------------------------------------ p41 the first mummy, and every copy
    def d412(S):
        sk = S.sk
        rect = (40, 120, 1880, 1000)
        regs = _wall_world(sk, rect, -6, 1.5, seed=26)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        tf = S.t(W_(41, 'This is the'))
        tc = S.t(W_(41, 'Every mummy after'))
        first = WL.mummy(470, base, H * 0.9, 1, crown='atef', plinth=True, z=0)    # clear of the source tag
        WL.sink(sk, first, max(0.0, tf), 1.2)
        n = 8
        for k in range(n):
            x = 740 + 145 * k
            m = WL.mummy(x, base, H * 0.62, 1, crown=None, plinth=True, z=10 + 5 * k)
            WL.sink(sk, m, tc + 0.15 * k, 0.6)
        S.cam = _cam([(0.0, (1.06, 860, base - 400)), (tc, (1.06, 880, base - 400)), (S.dur, (1.0, 960, base - 410))])
        S.night = 0.0
        hud = ch3_hud('PT')
        _finish(S, hud)
    add(W_(41, 'This is the') - 0.25, d412, '412 the wall: the first mummy and its copies', 61)

    # ------------------------------------------------------------------ p42 the kite over the bier (ad-safe)
    def d421(S):
        sk = S.sk
        an = SE.set_embalm(sk, 'night', pre=True)
        bx, by = an['bier']
        CA.place(sk, 'osiris_dead', 'lie', x=bx, y=by, s=0.85, face=-1, t0=-30, layer=40)
        kx, ky = an['kite']
        kite = lambda u: PR.kite_dyn(u, kx, ky + 20, s=0.95, f=1, pose='hover', rate=0.35, layer=80)
        tq = S.t(W_(42, 'she made air'))
        S.cam = _cam([(0.0, (1.05, 960, 520)), (S.dur, (1.18, 960, 500))])
        S.night = an.get('night', 0.72)
        hud = ch3_hud('HYMN', night=True, slips=[dict(
            lines=['she made air to come into being', 'by means of her two wings,'], ref='Hymn to Osiris',
            translator=CE.TR_HY, times=[tq, S.t(W_(42, 'by means of'))], size=54, y0=24, quotes=True)])
        _finish(S, hud, kite, _setdyn(an, 'flames'))
    add(T.ps(42) - 0.25, d421, '421 the kite hovers over the bier', 62)

    def d422(S):
        sk = S.sk
        rect = (40, 300, 1880, 1050)
        regs = _wall_world(sk, rect, -6, 1.5, seed=27)
        _pre(sk, 0)
        top, base = regs[0]
        H = base - top
        bi, mu = ch3_wall_bier(960, base, H * 1.15, z=0)
        k = WL.kite(960, top + H * 0.37, H * 0.4, 1, 'spread', z=30)
        # the bier stands on a plain incised ground line (a cut rule with a shaded strip under it)
        Lg = math.floor(sk.layer) + 2
        gl = seg((470, base), (1450, base))
        sk.items.append(('s', gl, 3.2, 0.9, Lg + 0.3, -5, 0.1))
        sk.items.append(('w', _rect(470, base, 1450, base + 9), tuple(DARK), 0.3, Lg + 0.1, -5, 0.1))
        WL.sink(sk, [bi, mu], -4, 1.0)
        WL.sink(sk, k, 0.0, 1.0)
        tq = S.t(W_(42, 'She drew from'))
        S.cam = drift(1.0, (960, 530), 1.05, (960, 540), S.dur)
        S.night = 0.0
        hud = ch3_hud('HYMN', slips=[dict(lines=['she drew from him his essence,', 'and she made therefrom an heir.'],
                                          ref='Hymn to Osiris', translator=CE.TR_HY,
                                          times=[tq, S.t(W_(42, 'and she made'))], size=54, y0=24)])
        _finish(S, hud)
    add(W_(42, 'She drew from') - 0.25, d422, '422 the wall: the kite over the bier', 63)

    # ------------------------------------------------------------------ p43 THE EMPTY REGISTER returns
    def d431(S):
        sk = S.sk
        rect = (40, 30, 1880, 1050)
        A = WL.empty_register(sk, t0=-12.0, dur=3.4, rect=rect, seed=1)
        _pre(sk, 0)
        regs = A['registers']
        yk = (regs[0][0] + regs[0][1]) / 2
        e = A['empty']
        ye = (e[1] + e[3]) / 2
        yb = (regs[-1][0] + regs[-1][1]) / 2
        tk = S.t(W_(43, 'the glorious king'))
        ts = S.t(W_(43, 'his sister searching'))
        td = S.t(W_(43, 'The death falls'))
        S.cam = _cam([(0.0, (1.6, 960, yk)), (tk + 0.6, (1.6, 960, yk)), (ts + 0.2, (1.6, 960, yb)),
                      (td, (1.6, 960, ye)), (S.dur - 0.5, (1.3, 960, ye)), (S.dur, (1.28, 960, ye))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(T.ps(43) - 0.25, d431, '431 THE EMPTY REGISTER returns', 64)

    # ------------------------------------------------------------------ p43 he goes down to rule the dead
    def d432(S):
        sk = S.sk
        sk.on(0)
        bg = _rect(-200, -200, 2120, 1400)
        sk.items.append(('w', bg, tuple(UMBERW), 0.8, 0, -5, 0.1))
        sk.at(-5)
        sk.glow(ellpoly(960, 700, 330, 420, 40), a=0.55, dur=0.01)
        _pre(sk, 0)
        sk.on(20)
        i0 = len(sk.items)
        CA.place(sk, 'osiris_dead', 'stand', x=960, y=1010, s=2.1, face=1, t0=0.0, dur=1.6, layer=20)
        ch3_wash_with_fill(sk.items, i0)
        S.cam = _cam([(0.0, (1.25, 960, 380)), (S.dur, (1.0, 960, 560))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud)
    add(W_(43, 'Osiris does not') - 0.25, d432, '432 Osiris goes down to rule the dead', 65)

    # ------------------------------------------------------------------ p43 Isis carries his child; Set is king
    def d433(S):
        sk = S.sk
        an = SE.set_marsh(sk, 'thicket', pre=True)
        g = an['ground']
        bx, by = an['bank']
        tsk = S.t(W_(43, 'And Set is'))
        i0 = len(sk.items)
        # the was-sceptre held out on a long sloping arm, the ankh hand resting long on the knee (no folded elbow)
        CA.place(sk, 'set', 'enthroned', x=330, y=g(330), s=0.8, face=1, t0=tsk - 0.1, dur=0.8, layer=30,
                 arm_f=CAST._A((72, -122), 'grip'), arm_n=CAST._A((62, -100), 'grip'))
        ch3_wash_with_fill(sk.items, i0)
        xk = lambda u: 1760 - 320 * (u / max(1.0, S.dur))
        walk = lambda u: CA.place_dyn(u, 'isis', 'walk', xk(u), g(xk(u)), s=0.9, face=-1,
                                      layer=an.get('behind_layer', 2) + 0.5)
        S.cam = _cam([(0.0, (1.5, 1280, 560)), (tsk - 0.3, (1.45, 1260, 560)), (tsk + 1.2, (1.08, 900, 560)),
                      (S.dur, (1.1, 890, 560))])
        S.night = 0.0
        hud = ch3_hud(None)
        _finish(S, hud, walk, _setdyn(an, 'reeds'))
    add(W_(43, 'Isis carries his') - 0.25, d433, '433 Isis carries his child; far off, Set is king (REV)', 66)

    return out

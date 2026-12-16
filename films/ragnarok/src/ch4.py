"""Myths in Ink, film 2 (Ragnarok): CHAPTER IV, The Field of Vigrid (parts p41-p50).

The armies on the measured plain; Odin in the gold helmet at the head of the dead, riding at the wolf; Thor cut off
by the Serpent; the duels card, built as the pairs are named (and returned to when the Snorri-only pairs are named);
Freyr and Surt and the sword he gave away (a pale memory at the desk); Tyr and Garm; Thor's nine steps and the quote;
Odin swallowed (the jaw closing is the cut); the one short sentence and the lifetime of questions; Vidar's three
accounts (the sword to the heart; the stone panel of the giant's poem; Snorri's shoe of scraps at the desk, then the
shoe on the jaw); Surt's fire over the earth and the stanza: the sun turns black.

The sun was taken at p31: every picture here is umber (night 0.5-0.7) and only fire, Surt's bare-paper sword and
Odin's gold helmet give light. Cards stay on cream paper (as the chapter cards do).
Every time inside a shot follows the voice through TM (ps / w / we / sent_end); nothing is fixed in seconds. Each
part p41-p50 is a single long sentence, so most cuts fall on the clause starts after its semicolons and commas.

Helpers defined here (prefix ch4_):
  ch4_figitems(F, x, y, s, f, layer, t0, dur, kind)  a figure's timed items (cast or beasts rig), inked from t0
  ch4_vis(items, u, t_on, t_off)        items visible at shot time u (between t_on and t_off)
  ch4_shift(vis, dx, dy)                visible items moved by (dx, dy) (a cached figure carried along a path)
  ch4_rider(u, x, y, s, f, phase, pose, layer)   Odin (battle dress) on galloping Sleipnir, as dynamic items
  ch4_glow(x, y, rx, ry, a, L)          a soft light (three stacked glows) as dynamic items
  ch4_plain(sk, variant, ...)           the Vigrid plain already seen (pre=True), without the surveyor's line
  ch4_sword(P0, P1, w)                  a plain sword outline (blade, guard, grip, pommel) as closed polys
  ch4_footprint(x, y, s, ang)           one turnshoe print (Thor's nine steps)
  ch4_coil_items(x0, x1, y, h, ...)     the Serpent's coil arching up out of the plain (dynamic items)
  ch4_star_streaks(u, ...)              the hot stars whirled down from heaven (falling ink streaks)
  ch4_rise / ch4_far_host               a foreground rise of ground; a host seen as a line of ink on the horizon
  ch4_alpha / ch4_relayer / ch4_clip_above   per-frame item tools (fade, slot between layers, cut at the ground)
  ch4_surt_items                        Surt (cast.surt) as timed items, so his sword can change between shots
  ch4_duel_blanks / ch4_card_*_mark / ch4_snorri_note   additions to the duels card (empty rows, emblems, notes)
  ch4_hands_memory / ch4_scabbard       the pale hands passing the sword; the empty scabbard with a dotted hilt
  ch4_thick_shoe / ch4_scrap_flights / ch4_scraps_dyn   Vidar's shoe built up layer by layer from flying scraps
  ch4_stanza                            a two-line quote band, each line lettered when it is spoken
"""
import math
import numpy as np
import ink2
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, at_time, clip_below,
                  clip_poly_below, GLOW, HIC)
import myth
from myth import Shot, drift, env, ss
import cast
import beasts
import sets
import cards
import stone
from pal import (OCHRE, GOLDW, OLIVE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, FIRE, EMBER, IRON,
                 GOLDH)


# =================================================================== helpers
def ch4_figitems(F, x, y, s=1.0, f=1, layer=20, t0=-100.0, dur=None, seed=7, kind='cast', ang=0.0, lw=None):
    """the timed items of a placed figure (cast rig: kind='cast'; beasts rig: kind='beast'), inked from shot time t0
    (squeezed into dur seconds when given); t0 < 0 gives the complete figure. The figure's paper (occluders) is
    down with its first stroke, so nothing shows through its lines while it inks."""
    sk = Sketch(seed, speed=2600.0)
    sk.on(layer)
    sk.at(t0)
    if kind == 'beast':
        beasts.put(sk, F, x, y, s, f, ang, lw=lw)
    else:
        cast.put(sk, F, x, y, s, f)
    if dur is not None and t0 >= 0:
        sk.squeeze(0, t0, t0 + dur)
    if t0 >= 0:
        sk.items = [it[:-2] + (t0, 0.05) if it[0] == 'f' else it for it in sk.items]
    return sk.items


def ch4_vis(items, u, t_on=-1e9, t_off=1e9):
    if u < t_on or u >= t_off:
        return []
    return at_time(items, u)


def ch4_shift(vis, dx, dy=0.0):
    out = []
    d = np.array([dx, dy], float)
    for it in vis:
        if it[0] == 't':
            pay = dict(it[1])
            pay['x'] += dx
            pay['y'] += dy
            out.append(('t', pay) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + d) + tuple(it[2:]))
    return out


def ch4_glow(x, y, rx, ry, a=0.6, L=9):
    out = []
    for kk, (f, fa) in enumerate([(1.4, 0.35), (1.0, 0.45), (0.6, 0.55)]):
        out.append(('w', ellpoly(x, y, rx * f, ry * f, 30), GLOW, 1 - (1 - a) ** fa, L + kk))
    return out


_RIDER_CACHE = {}


def ch4_rider(u, x, y, s=1.0, f=1, speed=1.7, pose='ride_spear', layer=40, n=12):
    """Odin in battle dress (the gold helmet) riding galloping Sleipnir, as dynamic items at (x, y) = ground under the
    horse; the gallop cycle is cached in n phases at the origin and carried to (x, y)"""
    k = int(((u * speed) % 1.0) * n) % n
    key = (k, s, f, pose, layer, n)
    if key not in _RIDER_CACHE:
        H = beasts.sleipnir(k / n, 'gallop')
        its = beasts.items(H, 0, 0, s, f, layer)
        sa = beasts.anchor(H, 'saddle', 0, 0, s, f)
        R = cast.odin(pose, battle=True)
        its += cast._fig_items(R, sa[0], sa[1], s, f, layer + 10)
        _RIDER_CACHE[key] = its
    return ch4_shift(_RIDER_CACHE[key], x, y)


def ch4_plain(sk, variant='empty', x0=0, width=1920, layer=0, survey=False, pale=False):
    """the Vigrid plain, already seen (pre=True). survey=False leaves out the surveyor's line of shot 084."""
    an = sets.set_vigrid(sk, variant, pre=True, x0=x0, width=width, layer=layer, pale=pale)
    if not survey and variant == 'empty':
        i0, i1 = an['items']
        keep = [it for it in sk.items[i0:i1] if it[-3] != layer + 3]
        sk.items[i0:i1] = keep
        an['items'] = (i0, i0 + len(keep))
    return an


def ch4_sword(p0, p1, w=12.0):
    """a plain sword from hilt end p0 (pommel) to tip p1: blade, cross-guard, grip and pommel as closed polygons"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = math.hypot(*d)
    d = d / L
    n = np.array([-d[1], d[0]])
    g = p0 + d * L * 0.2          # the guard
    blade = np.array([g + n * w / 2, p1 - d * w * 1.6 + n * w / 2, p1, p1 - d * w * 1.6 - n * w / 2, g - n * w / 2])
    guard = np.array([g + n * w * 1.6 - d * w * 0.25, g + n * w * 1.6 + d * w * 0.25, g - n * w * 1.6 + d * w * 0.25,
                      g - n * w * 1.6 - d * w * 0.25])
    grip = np.array([p0 + d * w * 0.5 + n * w * 0.3, g + n * w * 0.3, g - n * w * 0.3, p0 + d * w * 0.5 - n * w * 0.3])
    pommel = ellpoly(*(p0 + d * w * 0.4), w * 0.55, w * 0.55, 14)
    return dict(blade=blade, guard=guard, grip=grip, pommel=pommel, fuller=np.array([g + d * w, p1 - d * w * 3]))


def ch4_draw_sword(sk, p0, p1, w=12.0, a=1.0, lw=1.8, blade_col=IRON, wa=0.45, bright=False):
    S = ch4_sword(p0, p1, w)
    for key in ('grip', 'pommel', 'guard', 'blade'):
        P = S[key]
        sk.occ(P)
        sk.add(np.vstack([P, P[:1]]), w=lw, a=a, wob=0.2)
        if key == 'blade':
            if bright:
                sk.wash(P, HIC, 0.9)
            else:
                sk.wash(P, blade_col, wa * a)
        else:
            sk.wash(P, UMBERW, 0.5 * a)
    sk.add(S['fuller'], w=lw * 0.6, a=0.5 * a, wob=0.1)
    return S


def ch4_footprint(x, y, s=1.0, ang=0.0):
    """one turnshoe print seen from above: an elongated sole outline (toe to +x)"""
    u = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    r = 1 + 0.18 * np.cos(u)
    P = np.stack([44 * s * np.cos(u) * r, 15 * s * np.sin(u) * (1 - 0.25 * np.cos(u))], 1)
    return rot(P, (0, 0), ang) + (x, y)


def ch4_coil_spine(x0, x1, y, h, n=40):
    """an arch: the Serpent's body bulging up out of the ground between x0 and x1 to height h"""
    t = np.linspace(0, 1, n)
    xs = x0 + (x1 - x0) * t
    ys = y + 30 - (h + 30) * np.sin(np.pi * t) ** 0.9
    return np.stack([xs, ys], 1)


def ch4_coil_items(x0, x1, y, h, thick, layer, ground=True, seed=4):
    """the coil as dynamic items: a dark serpent arch with pale scale strokes, cut off at the ground y"""
    G = beasts.serpent_body(ch4_coil_spine(x0, x1, y, h), [thick * 1.05, thick, thick * 0.95, thick], lo=0, seed=seed,
                            belly=False, cap_tail=False)
    G = beasts.silhouette(G, 'ink', scales=True)
    H = beasts.BFig()
    for p in G.parts:
        P = p['P']
        if p['k'] in ('s', 'r'):
            for Q in clip_below(P, y):
                H.parts.append(dict(p, P=Q))
        else:
            Q = clip_poly_below(P, y)
            if Q is not None:
                H.parts.append(dict(p, P=Q))
    its = beasts.items(H, 0, 0, 1.0, 1, layer)
    if ground:
        for e in (x0, x1):
            for j in range(3):
                Lk = 40 + 22 * j
                yy = y + 4 + 6 * j
                its.append(('s', seg((e - Lk / 2, yy), (e + Lk / 2, yy), 6), 1.6, 0.75 - 0.15 * j, layer + 6))
    return its


def ch4_slow_band(items, lead=0.5, dur=1.0):
    """fix round 2: a quote band drawn as dynamic items skips soften_fades; its paper (fill) and light (wash) fade in
    over `dur` s starting `lead` s earlier, so the band washes in instead of jumping in"""
    out = []
    for it in items:
        if it[0] in ('f', 'w', 'k', 'q') and it[-1] < dur:
            it = it[:-2] + (it[-2] - lead, dur)
        out.append(it)
    return out


def ch4_star_streaks(u, t0, x0, x1, y0, y1, n=14, L=60, seed=3):
    """the hot stars whirled down from heaven: short bright points falling on slanting curved streaks, one after
    another from t0 (each lives 1.6 s; dots of paper with an ink tail)"""
    if u < t0:
        return []
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        ts = t0 + i * 0.2 + rng.uniform(0, 0.25)
        k = (u - ts) / 1.6
        if k < 0 or k > 1:
            continue
        sx, sy = rng.uniform(x0, x1), rng.uniform(y0, y0 + (y1 - y0) * 0.3)
        dx, dy = rng.uniform(-260, -120), rng.uniform(420, 620)
        sw = rng.uniform(-80, 80)
        pts = [(sx + dx * q + sw * q * q, sy + dy * q * q) for q in np.linspace(max(0, k - 0.35), k, 10)]
        P = np.array(pts)
        a = 0.85 * (1 - max(0.0, k - 0.75) / 0.25)
        out.append(('s', P, 3.0, a, L))
        out.append(('w', np.vstack([P + (0, -5), P[::-1] + (0, 5)]), GLOW, 0.45 * a, L))
        hx, hy = P[-1]
        out.append(('f', ellpoly(hx, hy, 9, 9, 12), 1.0, L + 1))
        out.append(('w', ellpoly(hx, hy, 9, 9, 12), HIC, 0.95, L + 1))
        out.append(('s', ell(hx, hy, 9, 9), 1.4, 0.85 * a, L + 1))
        out.append(('w', ellpoly(hx, hy, 46, 46, 16), GLOW, 0.65 * a, L))
    return out


def ch4_rise(sk, x0, x1, y, layer=30, a=1.0, seed=7):
    """a low rise of ground in the foreground (paper, an umber wash, a few turf flicks): the near edge of the plain,
    in front of a host's feet"""
    L0 = sk.layer
    sk.on(layer)
    xs = np.linspace(x0, x1, 60)
    top = np.stack([xs, y + 10 * np.sin(xs / 230.0) + 6 * np.sin(xs / 71.0 + 1.3)], 1)
    P = np.vstack([top, [(x1, 1200), (x0, 1200)]])
    sk.occ(P)
    sk.add(top, w=2.6, a=a)
    sk.wash(P, UMBERW, 0.42)
    sk.wash(np.vstack([top, top[::-1] + (0, 60)]), DARK, 0.18)
    rng = np.random.default_rng(seed)
    for x in rng.uniform(x0, x1, int((x1 - x0) / 40)):
        yy = float(np.interp(x, top[:, 0], top[:, 1])) + rng.uniform(16, 200)
        sk.add(seg((x, yy), (x + rng.uniform(-6, 6), yy - rng.uniform(10, 22))), w=1.1, a=0.45, dur=0.03, adv=0.2)
    sk.on(L0)


def ch4_far_host(sk, xa, xb, y, h=14, seed=1, fire=False, a=0.85):
    """a host seen at the far edge of the plain: a ragged dark band of tiny heads and spear points on the horizon"""
    rng = np.random.default_rng(seed)
    xs = np.arange(xa, xb, 7.0)
    top = []
    for x in xs:
        hh = h * rng.uniform(0.6, 1.0) * min(1.0, (x - xa) / 60.0 + 0.3, (xb - x) / 60.0 + 0.3)
        top.append((x, y - hh))
    top = np.array(top)
    P = np.vstack([top, [(xb, y + 2), (xa, y + 2)]])
    sk.inkfill(P, a=a, dur=0.4)
    for x in xs[::5]:
        if rng.random() < 0.6:
            hh = h * rng.uniform(1.4, 2.4)
            sk.add(seg((x, y - h * 0.5), (x + rng.uniform(-2, 2), y - hh)), w=1.0, a=a * 0.8, dur=0.05, adv=0.1)
    if fire:
        for x in xs[::17]:
            sk.wash(ellpoly(x, y - h, 10, 7, 10), FIRE, 0.8, dur=0.4)


def ch4_alpha(vis, k):
    """visible items with their ink and wash strength multiplied by k (occluders untouched)"""
    out = []
    for it in vis:
        t = it[0]
        if t in ('s', 'r', 'w'):
            out.append(it[:3] + (it[3] * k,) + tuple(it[4:]))
        elif t in ('k', 'q', 't'):
            out.append(it[:2] + (it[2] * k,) + tuple(it[3:]))
        else:
            out.append(it)
    return out


def ch4_relayer(vis, lo, hi):
    """squeeze the layers of visible items into [lo, hi] keeping their order (to slot a whole figure between two
    layers of another drawing, e.g. inside Fenrir's mouth)"""
    Ls = [it[-1] for it in vis]
    if not Ls:
        return vis
    a, b = min(Ls), max(Ls)
    sc = (hi - lo) / max(1e-6, b - a)
    return [it[:-1] + (lo + (it[-1] - a) * sc,) for it in vis]


def ch4_clip_above(vis, ycut):
    """visible items cut off below ycut (only what is above the ground line stays)"""
    out = []
    for it in vis:
        k = it[0]
        if k == 't':
            out.append(it)
            continue
        P = np.asarray(it[1], float)
        if k in ('s', 'r'):
            for q in clip_below(P, ycut):
                out.append((k, q) + tuple(it[2:]))
        else:
            Q = clip_poly_below(P, ycut)
            if Q is not None and len(Q) >= 3:
                out.append((k, Q) + tuple(it[2:]))
    return out


def ch4_surt_items(x, y, s, f, sword, layer):
    """Surt (a tall ink silhouette, his sword bare paper) as complete timed items"""
    sk = Sketch(181)
    sk.on(layer).at(-100)
    cast.surt(sk, x, y, s, f, sword=sword, layer=layer)
    return sk.items


def ch4_head(sk, i0, i1=None, k=0.6):
    """fix round 1: items i0..i1 moved earlier, keeping order and pace, so a share k of their inking is done at the
    shot's first frame (no shot opens on bare paper)"""
    its = sk.items
    i1 = len(its) if i1 is None else i1
    if i1 <= i0:
        return
    beg = min(it[-2] for it in its[i0:i1])
    end = max(it[-2] + it[-1] for it in its[i0:i1])
    sh = beg + k * (end - beg)
    for j in range(i0, i1):
        its[j] = its[j][:-2] + (its[j][-2] - sh, its[j][-1])


def ch4_fix(items, cam):
    """items laid out in SCREEN coordinates (1920x1080 at zoom 1) -> world items that stay put on screen under cam
    (labels and quote strips stay whole inside the title-safe area while the camera moves)"""
    z, cx, cy = cam

    def tf(P):
        return (np.asarray(P, float) - (960.0, 540.0)) / z + (cx, cy)
    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            out.append((k, tf(it[1]), it[2] / z) + tuple(it[3:]))
        elif k == 't':
            pay = dict(it[1])
            x, y = tf([(pay['x'], pay['y'])])[0]
            pay.update(x=x, y=y, size=pay['size'] / z)
            out.append(('t', pay) + tuple(it[2:]))
        else:
            out.append((k, tf(it[1])) + tuple(it[2:]))
    return out


def ch4_cam(S, u):
    return S.cam(u) if callable(S.cam) else S.cam


NIGHT_CARD = 0.42       # the umber rule (p31 to p66): cards, desk and stone under the umber too, lettering legible


def ch4_umber_card(shot, night=NIGHT_CARD):
    """a kit Shot (the chapter card) with the umber laid over it"""
    d0 = shot.draw

    def draw(S):
        d0(S)
        S.night = night
    shot.draw = draw
    return shot


def ch4_stakes(sk, vp, p0, n, t0, step, h0=150.0, depth=0.55, flag=True, a=1.0):
    """surveyor's stakes marching from the near point p0 to the vanishing point vp in perspective, one every step s
    from t0: a stake, a small pennant, a tick on the ground; returns their foot points"""
    vp, p0 = np.asarray(vp, float), np.asarray(p0, float)
    feet = []
    for i in range(n):
        z = 1.0 + depth * i
        p = vp + (p0 - vp) / z
        h = h0 / z
        sk.at(t0 + step * i)
        sk.add(seg(p, p + (0, -h)), w=max(1.0, 3.2 / z ** 0.5), a=a, dur=0.12, wob=0.1)
        if flag:
            fl = np.array([p + (0, -h), p + (h * 0.32, -h * 0.86), p + (0, -h * 0.74)])
            sk.inkfill(fl, a=0.85 * a, dur=0.1)
        sk.add(seg(p + (-h * 0.18, 0), p + (h * 0.18, 0)), w=max(0.8, 2.0 / z ** 0.5), a=0.8 * a, dur=0.06)
        feet.append(tuple(p))
    return feet


DUEL_X = (900, 1020)


def ch4_duel_blanks(sk, rows, t):
    """faint short dashes for duel rows not yet named"""
    L0 = sk.layer
    sk.on(12)
    for i, r in enumerate(rows):
        y = cards.DUEL_Y0 + r * cards.DUEL_DY + 2
        sk.at(t + 0.18 * i)
        sk.add(seg((928, y), (992, y - 1)), w=3.0, a=0.38, dur=0.2, wob=0.2)
    sk.on(L0)


def ch4_card_sword_mark(sk, row, x=600):
    """the missing sword beside FREYR: a sword outline in dotted line, empty"""
    y = cards.DUEL_Y0 + row * cards.DUEL_DY
    S = ch4_sword((x - 150, y + 10), (x + 70, y - 24), w=14)
    L0 = sk.layer
    sk.on(14)
    for key in ('pommel', 'grip', 'guard', 'blade'):
        P = S[key]
        for q in sets.dashed(np.vstack([P, P[:1]]), 7, 6):
            sk.add(q, w=1.8, a=0.9, wob=0.05, dur=0.04, adv=0.3)
    sk.on(L0)


def ch4_snorri_note(sk, row, x=1380):
    y = cards.DUEL_Y0 + row * cards.DUEL_DY
    cards._text(sk, 'Snorri only', x, y + 4, size=36, font='serif_i', anchor='lm', a=0.8)


def ch4_card_band_mark(sk, row, x=1222):
    """beside LOKI, the escaped prisoner: two links of chain, the last one broken open"""
    y = cards.DUEL_Y0 + row * cards.DUEL_DY
    L0 = sk.layer
    sk.on(14)
    for k, (cx, ang, op) in enumerate(((x + 4, 0.0, False), (x + 52, 0.0, True))):
        a0, a1 = (25, 335) if op else (0, 360)
        o = arc(cx, y, 26, 14, a0, a1, 22)
        i_ = arc(cx, y, 17, 6, a1, a0, 18)
        P = np.vstack([o, i_])
        sk.occ(P)
        sk.add(np.vstack([P, P[:1]]), w=1.7, dur=0.2)
        sk.wash(P, IRON, 0.75)
    sk.add(seg((x + 80, y - 8), (x + 90, y - 16)), w=1.3, a=0.7, dur=0.05)
    sk.add(seg((x + 80, y + 8), (x + 90, y + 16)), w=1.3, a=0.7, dur=0.05)
    sk.on(L0)


def ch4_card_horn_mark(sk, row, x=520):
    """beside HEIMDALL, the watchman: his long curved horn"""
    y = cards.DUEL_Y0 + row * cards.DUEL_DY
    L0 = sk.layer
    sk.on(14)
    beasts.horn(sk, x - 60, y + 22, s=0.32, f=1, ang=-0.15)
    sk.on(L0)


def ch4_hands_memory(t0=0.2, dur=2.0, y=420):
    """two close-up hands in the pale memory line: one offering (palm up, from the left), one taking (from the
    right): returns (items of the giving hand and the open receiving hand, items of the receiving hand closed,
    palm point of the giver, palm point of the receiver). Alpha is applied by the shot."""
    sk = Sketch(9, speed=2600.0)
    sk.on(10).at(t0)
    pl = cast.big_hand_norse(sk, 330, y + 40, s=1.0, pose='palm_up', ang=-0.05, f=1, flip=-1, L=420, holding=None,
                             sleeve='wool', layer=10)
    i1 = len(sk.items)
    sk.on(20).at(t0 + dur * 0.4)
    pr = cast.big_hand_norse(sk, 1600, y, s=1.0, pose='open', ang=math.pi + 0.06, f=1, flip=1, L=420, holding=None,
                             sleeve='dark', layer=20)
    sk.squeeze(0, t0, t0 + dur)
    sk2 = Sketch(9)
    sk2.on(20).at(-50)
    cast.big_hand_norse(sk2, 1600, y, s=1.0, pose='grasp', ang=math.pi + 0.06, f=1, flip=1, L=420, holding=None,
                        sleeve='dark', layer=20)
    return sk.items[:i1], sk.items[i1:], sk2.items, np.asarray(pl, float), np.asarray(pr, float)


def ch4_scabbard(sk, x, y, s=1.0, ang=-0.06):
    """an empty scabbard lying on the table (fix round 1: it read as a rolling pin): a long leather sheath tapering
    from a wide throat to a pointed bronze chape, a bronze throat-band and two locket bands, the belt strap curling
    away from the throat; the throat's dark mouth open and empty, and where the sword should stand out of it, its
    whole hilt (pommel, grip, guard) and the first of its blade in dotted line"""
    L, w0, w1 = 640 * s, 46 * s, 18 * s
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    a = np.array([x, y]) - d * L / 2          # the throat
    b = np.array([x, y]) + d * L / 2          # the tip of the chape
    t_ = np.linspace(0, 1, 24)
    wd = w0 + (w1 - w0) * t_ ** 1.2
    spine = a[None] + d[None] * (L * 0.9 * t_)[:, None]
    up = spine + n * (wd / 2)[:, None]
    lo = spine - n * (wd / 2)[:, None]
    body = np.vstack([up, lo[::-1]])
    sk.occ(body)
    sk.wash(body, UMBERW, 0.55)
    sk.add(up, w=2.6)
    sk.add(lo, w=2.6)
    sk.add(seg(a + n * w0 / 2, a - n * w0 / 2), w=2.2)
    sk.add(seg(a + d * 20 * s + n * w0 * 0.12, a + d * L * 0.86 - n * w1 * 0.05), w=1.0, a=0.45)   # the leather's seam
    # the chape: a rounded bronze cap over the end of the sheath
    c0 = a + d * L * 0.86
    capP = np.vstack([c0 + n * (w1 / 2 + 3), c0 + d * L * 0.07 + n * (w1 / 2 + 2),
                      arc(*(c0 + d * L * 0.07), L * 0.05, w1 / 2 + 2, math.degrees(ang) - 90, math.degrees(ang) + 90, 12),
                      c0 + d * L * 0.07 - n * (w1 / 2 + 2), c0 - n * (w1 / 2 + 3)])
    sk.occ(capP)
    sk.wash(capP, GOLDH, 0.5)
    sk.wash(capP, UMBERW, 0.3)
    sk.add(np.vstack([capP, capP[:1]]), w=1.8)
    sk.add(seg(c0 + d * 12 * s, c0 + d * L * 0.1), w=1.0, a=0.6)
    # the throat-band and two locket bands
    for f_, ww in ((0.0, w0), (0.16, w0 * 0.96 + (w1 - w0) * 0.1), (0.3, w0 * 0.9 + (w1 - w0) * 0.2)):
        p = a + d * L * f_
        hw = ww / 2 + 4
        P = np.array([p + n * hw, p + d * 16 * s + n * hw, p + d * 16 * s - n * hw, p - n * hw])
        sk.occ(P)
        sk.wash(P, GOLDH, 0.55)
        sk.add(np.vstack([P, P[:1]]), w=1.6)
    # the open mouth, empty
    m = rot(ellpoly(*(a - d * 2), 8 * s, w0 / 2 + 2, 16), tuple(a), ang)
    sk.inkfill(m, a=0.9)
    # where the sword should be: its hilt, dotted, resting in the empty throat (the guard across the mouth)
    S = ch4_sword(a - d * 120 * s, a + d * 480 * s, w=24 * s)
    for key in ('pommel', 'grip', 'guard'):
        P = S[key]
        for q in sets.dashed(np.vstack([P, P[:1]]), 9, 7):
            sk.add(q, w=2.0, a=0.85, wob=0.05, dur=0.04, adv=0.3)


def ch4_thick_shoe(sk, cx, cy, s, t_upper, lands, layer=30):
    """Vidar's shoe, side view (fix round 1: the old block read as a piano): a low leather ankle-shoe, heel to the left
    and rounded toe to the right, its ankle opening, a strap over the instep and a stitched seam, inked at t_upper; then
    its thick sole built up of leather scraps, one ragged layer at each time in lands (from under the upper down to
    the ground at cy), each with its own stitches"""
    L0 = sk.layer
    sk.on(layer)
    x, y = cx, cy
    sb = y - 150 * s                      # the bottom of the upper (the top of the sole)
    upper = smooth((x - 178 * s, sb), (x - 190 * s, sb - 70 * s), (x - 160 * s, sb - 170 * s), (x - 120 * s, sb - 182 * s),
                   (x - 70 * s, sb - 178 * s), (x - 40 * s, sb - 110 * s), (x + 60 * s, sb - 78 * s),
                   (x + 150 * s, sb - 52 * s), (x + 205 * s, sb - 18 * s), (x + 208 * s, sb))
    sk.at(t_upper)
    Pu = np.vstack([upper, [(x - 178 * s, sb)]])
    sk.occ(Pu)
    sk.add(upper, w=2.8)
    sk.add(seg((x - 178 * s, sb), (x + 208 * s, sb)), w=1.8, a=0.8)
    sk.wash(Pu, UMBERW, 0.45)
    # the ankle opening, the strap over the instep, the seam with its stitches
    sk.add(smooth((x - 158 * s, sb - 168 * s), (x - 112 * s, sb - 150 * s), (x - 72 * s, sb - 168 * s)), w=1.8, a=0.9)
    sk.add(smooth((x - 66 * s, sb - 150 * s), (x - 30 * s, sb - 60 * s), (x - 22 * s, sb - 4 * s)), w=1.6, a=0.85)
    sk.add(smooth((x - 48 * s, sb - 100 * s), (x - 4 * s, sb - 92 * s)), w=1.4, a=0.8)
    for q in sets.dashed(smooth((x - 18 * s, sb - 82 * s), (x + 90 * s, sb - 54 * s), (x + 190 * s, sb - 14 * s)), 6, 6):
        sk.add(q, w=1.1, a=0.75, dur=0.03, adv=0.2)
    # dotted guide where the sole will be
    for q in sets.dashed(np.array([(x - 186 * s, sb), (x - 186 * s, y), (x + 212 * s, y), (x + 212 * s, sb)]), 9, 8):
        sk.add(q, w=1.2, a=0.45, wob=0.05, dur=0.04, adv=0.2)
    n = len(lands)
    hh = 150 * s / n
    rng = np.random.default_rng(23)
    for k, tk in enumerate(lands):
        y0_ = sb + k * hh
        xa = x - 182 * s + rng.uniform(-8, 10) * s
        xb = x + 210 * s - rng.uniform(-6, 16) * s
        top = np.array([(xx, y0_ + rng.uniform(-1.5, 1.5) * s) for xx in np.linspace(xa, xb, 9)])
        bot = np.array([(xx, y0_ + hh + rng.uniform(-1.5, 1.5) * s) for xx in np.linspace(xb - 6 * s, xa + 4 * s, 9)])
        P = np.vstack([top, smooth(tuple(top[-1]), (xb + 8 * s, y0_ + hh * 0.5), tuple(bot[0])), bot,
                       smooth(tuple(bot[-1]), (xa - 7 * s, y0_ + hh * 0.5), tuple(top[0]))])
        sk.at(tk)
        sk.occ(P, dur=0.05)
        sk.add(np.vstack([P, P[:1]]), w=1.6, dur=0.2)
        sk.wash(P, UMBERW if k % 2 else STONE, 0.5, dur=0.3)
        # the joins between the offcuts of this layer, and a stitch or two
        for xx in rng.uniform(xa + 40 * s, xb - 40 * s, 2):
            sk.add(seg((xx, y0_ + 2), (xx + rng.uniform(-6, 6) * s, y0_ + hh - 2)), w=1.1, a=0.7, dur=0.05)
        for xx in np.arange(xa + 20 * s, xb - 10 * s, 34 * s):
            sk.add(seg((xx, y0_ + hh * 0.5 - 2), (xx + 6 * s, y0_ + hh * 0.5 + 2)), w=0.9, a=0.6, dur=0.02, adv=0.1)
    sk.on(L0)


def ch4_scrap_shape(s=1.0, kind=0):
    """a toe- or heel-piece of leather: a small crescent"""
    a0, a1 = (-70, 70) if kind == 0 else (110, 250)
    o = arc(0, 0, 34 * s, 22 * s, a0, a1, 12)
    i_ = arc(-12 * s if kind == 0 else 12 * s, 0, 26 * s, 16 * s, a1, a0, 12)
    return np.vstack([o, i_])


def ch4_scrap_flights(lands, cx, cy, s=1.0, seed=8):
    rng = np.random.default_rng(seed)
    n = len(lands)
    hh = 150 * s / n
    out = []
    for k, tk in enumerate(lands):
        if False:
            pass
        else:
            p0 = np.array([rng.uniform(-260, 900), rng.uniform(-260, -120)]) if k % 2 else \
                np.array([rng.uniform(-260, -120), rng.uniform(80, 900)])
        p1 = np.array([cx + rng.uniform(-60, 60) * s, cy - 150 * s + (k + 0.5) * hh])
        out.append(dict(t0=tk - 1.0, t1=tk, p0=p0, p1=p1, spin=rng.uniform(-6, 6), kind=k % 2,
                        mid=(p0 + p1) / 2 + np.array([0, -rng.uniform(120, 320)])))
    return out


def ch4_scraps_dyn(u, flights, L=50):
    out = []
    for fl in flights:
        if u < fl['t0'] or u > fl['t1']:
            continue
        k = ss((u - fl['t0']) / (fl['t1'] - fl['t0']))
        p = (1 - k) ** 2 * fl['p0'] + 2 * (1 - k) * k * fl['mid'] + k * k * fl['p1']
        P = rot(ch4_scrap_shape(1.0, fl['kind']), (0, 0), fl['spin'] * (1 - k)) + p
        out.append(('f', P, 1.0, L))
        out.append(('w', P, UMBERW, 0.55, L))
        out.append(('s', np.vstack([P, P[:1]]), 1.6, 0.9, L))
    return out


def ch4_stanza(sk, lines, ref, times, y_top=70, size=66, x0=96, x1=1824, layer=80, lift=0.6):
    """a quote across the top of a night picture, each line lettered at its own time (as it is spoken): a paper
    band with thin rules, the italic lines, the reference lower right after the short green rule"""
    L0 = sk.layer
    sk.on(layer)
    lh = size * 1.25
    rs = cards.SUB_MIN
    h = len(lines) * lh + rs * 1.6 + 46
    by0, by1 = y_top, y_top + h
    sk.at(times[0] - 0.5)
    sk.occ(cards._rect(x0, by0, x1, by1), dur=0.3)
    sk.glow(cards._rect(x0 + 34, by0 + 22, x1 - 34, by1 - 22), a=lift, dur=0.4)
    sk.add(seg((x0, by0), (x1, by0)), w=1.6, a=0.85, dur=0.35, wob=0.2)
    sk.add(seg((x0, by0 + 6), (x1, by0 + 6)), w=1.0, a=0.6, dur=0.35, wob=0.2)
    sk.add(seg((x0, by1), (x1, by1)), w=1.6, a=0.85, dur=0.35, wob=0.2)
    for k, (l, t) in enumerate(zip(lines, times)):
        sk.at(t)
        q = ('“' if k == 0 else '') + l + ('”' if k == len(lines) - 1 else '')
        cards._text(sk, q, (x0 + x1) / 2, by0 + 22 + lh * (k + 0.5), size=size, font='serif_i', dur=0.8)
    sk.at(times[-1] + 0.9)
    yr = by1 - rs * 0.8 - 6
    cards.accent_rule(sk, x1 - 50 - cards.tw(ref, rs, 'serif_i') - 60, yr, w=50, dur=0.25, lw=2.6)
    cards._text(sk, ref, x1 - 50, yr, size=rs, font='serif_i', anchor='rm', a=0.85)
    sk.on(L0)
    return (x0, by0, x1, by1)


# =================================================================== the shots
def shots(TM):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    def cut(k, phrase):
        """a cut 0.25 s before the first word of a sentence or clause"""
        return w(k, phrase) - 0.25

    out = []
    # fix round 1: the chapter card sits under the umber like everything else from p31 to the daughter-sun
    out.append(ch4_umber_card(cards.chapter_shot(TM.card_start(41), None, 'IV', 'The Field of Vigrid')))

    # ------------------------------------------------------------------ p41
    # 084 The measured plain (fix round 1: it was ten seconds of horizon line): the plain under the dark sky, the two
    # hosts a line of ink at its far edges; VIGRID large as it is named; at 'both measure' a surveyor's stakes march off
    # from our feet to the vanishing point, one by one; at 'a hundred leagues in each direction' a measuring rule runs
    # out from the middle both ways along the near edge, ticked as it goes, and the measure is lettered large.
    def d_measure(S):
        sk = S.sk
        D = S.dur
        t_v = S.t(w(41, 'Vigrid'))
        t_meas = S.t(w(41, 'which Snorri'))
        t_hund = S.t(w(41, 'a hundred leagues'))
        t_dir = S.t(w(41, 'in each direction'))
        an = sets.set_vigrid(sk, 'empty', t0=-1.3, dur=2.0, x0=-200, width=2320, layer=0, seed=321)
        i0, i1 = an['items']
        sk.items[i0:i1] = [it for it in sk.items[i0:i1] if it[-3] != 3]      # the set's own survey line: ours instead
        hor = an['horizon']
        vp = an['vp']
        # the two hosts at the far edges, inked at once and edging in toward each other ('the armies meet')
        hl, hr_ = Sketch(31), Sketch(32)
        hl.on(4).at(0.0)
        ch4_far_host(hl, 60, 420, hor + 1, h=12, seed=3)
        hr_.on(4).at(0.2)
        ch4_far_host(hr_, 1500, 1860, hor + 1, h=15, seed=4, fire=True)
        kh = lambda u: ss(u / D)
        S.dyn = lambda u: (ch4_shift(at_time(hl.items, u), 140 * kh(u)) + ch4_shift(at_time(hr_.items, u), -140 * kh(u)))
        sk.on(7).at(0.3)
        sets._soft_glow(sk, 1640, hor - 10, 420, 150, a=0.5)
        # the stakes, marching off
        sk.on(20)
        n = 13
        step = max(0.14, min(0.3, (t_hund - t_meas - 0.2) / n))
        ch4_stakes(sk, vp, (720, 1000), n, t_meas + 0.05, step, h0=220, depth=0.42)
        # the rule along the near edge, out from the middle both ways, ticked
        yr = 985
        sk.on(22)
        t_r = min(t_hund + 0.1, t_dir - 0.3)
        for sgn in (-1, 1):
            sk.at(t_r)
            sk.add(seg((960, yr), (960 + sgn * 880, yr)), w=2.6, a=0.95, dur=1.2, wob=0.15)
            for q in range(1, 23):
                x = 960 + sgn * 40 * q
                sk.at(t_r + 1.2 * q / 22)
                hh = 26 if q % 5 == 0 else 13
                sk.add(seg((x, yr), (x, yr - hh)), w=1.8 if q % 5 == 0 else 1.2, a=0.9, dur=0.05)
        sk.at(t_r)
        sk.add(seg((960, yr + 12), (960, yr - 38)), w=2.4, a=1.0, dur=0.2)
        # VIGRID, and the measure, large, in the empty sky
        sk.on(60).at(t_v)
        sk.glow(ellpoly(960, 165, 300, 80, 24), a=0.55, dur=0.5)
        cards.label(sk, 'Vigrid', 960, 165, size=66, dur=0.4)
        sk.at(t_hund)
        sk.glow(ellpoly(960, 285, 560, 90, 30), a=0.55, dur=0.5)
        cards._text(sk, 'a hundred leagues each way', 960, 272, size=58, font='serif_i', dur=0.6)
        sk.at(t_hund + 0.6)
        ref = 'Vafthruthnismol 18; Snorri, Gylfaginning 51'
        cards._text(sk, ref, 960, 334, size=34, font='serif_i', a=0.85, dur=0.3)
        cards.accent_rule(sk, 960 - cards.tw(ref, 34, 'serif_i') / 2 - 50, 334, w=40, dur=0.25, lw=2.6)
        S.cam = drift(1.0, (960, 540), 1.06, (960, 548), D)
        S.night = 0.55
    out.append(Shot(TM.card_end(41), d_measure, name='084 the measured plain of Vigrid', seed=401))

    # 085 '... as if the size of the place where everything ends were a matter of record': the hosts close from
    # left and right, so small on that plain; pull back until both are in frame.
    def d_armies(S):
        sk = S.sk
        D = S.dur
        bg = Sketch(402)
        an = sets.set_vigrid(bg, 'armies', pre=True, x0=0, width=1920, layer=0, seed=321)
        par = an['par']
        host_layers = set(par.values())
        sk.items.extend([it for it in bg.items if it[-3] not in host_layers])
        hosts = [it for it in bg.items if it[-3] in host_layers]
        sk.on(7).at(-50)
        sets._soft_glow(sk, 1640, 620, 520, 220, a=0.5)
        ch4_rise(sk, -200, 2120, 798, layer=30)
        S.dyn = lambda u: sets.parallax_items(at_time(hosts, 1e9), {par['left']: -260 + 230 * ss(u / D),
                                                                    par['right']: 260 - 230 * ss(u / D)})
        S.cam = drift(1.3, (960, 640), 1.0, (960, 560), D)
        S.night = 0.5
    out.append(Shot(cut(41, 'as if the size'), d_armies, name='085 the hosts close on the plain', seed=402))

    # ------------------------------------------------------------------ p42
    # 086 Odin rides out first, the gold helmet and the spear; at 'the dead warriors' the ranks of Valhalla's dead
    # come on behind him in grey; the camera tracks the charge left to right.
    def d_charge(S):
        sk = S.sk
        D = S.dur
        an = ch4_plain(sk, 'empty', x0=-500, width=5600, layer=0)
        gy = 930
        hor = an['horizon']
        t_dead = S.t(w(42, 'the dead warriors'))
        xf = lambda u: 700 + 2500 * (u / D)
        rs = 1.3
        # the enemy ahead on the horizon, with the fire-riders' glow
        sk.on(4).at(-50)
        ch4_far_host(sk, 3000, 5000, hor + 1, h=16, seed=9, fire=True)
        sk.on(7).at(-50)
        sets._soft_glow(sk, 3900, hor - 10, 700, 200, a=0.5)
        warriors = []
        rng = np.random.default_rng(5)
        for i in range(18):
            rank = i % 3
            dx = -430 - 130 * (i // 3) * 1.5 - 70 * rank + rng.uniform(-30, 30)
            dy = (-50, -12, 26)[rank] + rng.uniform(-5, 5)
            sc = (0.78, 0.9, 1.02)[rank]
            warriors.append((dx, dy, sc, i % 6, rng.uniform(0, 1), rank))
        warriors.sort(key=lambda q: q[1])
        # fix round 1 (a stronger framing than the recap's): the rider larger and lower in the frame, a dark near bank
        # of turf racing past in the foreground faster than the plain (parallax), the fire-glow of the enemy ahead
        fg = Sketch(9)
        ch4_rise(fg, -600, 9000, 1004, layer=80, seed=11)
        FG = at_time(fg.items, 1e9)

        def dyn(u):
            x = xf(u)
            its = ch4_rider(u, x, gy, s=rs, f=1, speed=1.7, layer=60)
            hx, hy = x + 40 * rs, gy - 330 * rs
            its += ch4_glow(hx, hy, 80, 70, a=0.55, L=52)
            if u >= t_dead:
                k = min(1.0, (u - t_dead) / 1.6)
                for (dx, dy, sc, v, ph, rank) in warriors:
                    st, lf = cast.walk_params(u + ph, 0.72, run=True)
                    F = cast.crowd('warrior', 'run', variant=v, mode='grey', stride=st, lift=lf)
                    xx = x + dx - (1 - ss(k)) * 460
                    its += cast._fig_items(F, xx, gy + dy, sc, 1, 22 + 10 * rank)
            its += ch4_shift(FG, -0.45 * (x - xf(0)), 0)
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.05, xf(u) + 150, 640)
        S.night = 0.55
    out.append(Shot(ps(42) - 0.25, d_charge, name='086 Odin rides out first, the dead behind him', seed=403))

    # 087 '... and he goes straight for the wolf Fenrir': Odin's helmeted head and the spear-point at the left,
    # filling the right edge the wolf's open jaw; push in along the spear toward it.
    def d_spear(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'empty', x0=0, width=1920, layer=0)
        gy = 1010
        sk.on(20).at(-50)
        J = beasts.fenrir_jaws(sk, 1180, gy, f=-1, jaw=0.85, layer=20)
        xf = lambda u: 330 + 230 * ss(u / D)

        def dyn(u):
            x = xf(u)
            its = ch4_rider(u, x, gy, s=1.6, f=1, speed=1.5, layer=60)
            its += ch4_glow(x + 64, gy - 530, 110, 90, a=0.6, L=52)
            return its
        S.dyn = dyn
        t_f = S.t(w(42, 'Fenrir'))
        sk.on(90).at(t_f)
        cards.caption(sk, 'Odin – Fenrir', x=300, y=250, size=42, lift=0.6, t0=t_f)     # clear of the top edge
        S.cam = drift(1.0, (960, 560), 1.12, (1060, 600), D)
        S.night = 0.55
    out.append(Shot(cut(42, 'and he goes straight'), d_spear, name='087 he goes straight for the wolf', seed=404))

    # ------------------------------------------------------------------ p43
    # 088 Thor is beside him and cannot help: Thor stands looking after Odin (a small rider far off, riding at the
    # wolf); at 'the Midgard Serpent' a coil rears out of the plain between them, cutting him off; he turns on it
    # with the hammer raised.
    def d_thor_cut(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 905
        t_serp = S.t(w(43, 'Midgard Serpent'))
        t_come = S.t(w(43, 'has come for'))
        tx = 1380
        coil = {}

        def coil_h(u):
            return 300 * ss((u - t_serp) / 1.8) if u > t_serp else 0.0

        def dyn(u):
            its = []
            # Odin far off, small, riding left at the wolf (a dark jaw on the horizon at the far left)
            ox = 760 - 420 * (u / D)
            its += ch4_rider(u, ox, 640, s=0.42, f=-1, speed=1.7, layer=12)
            its += ch4_glow(ox - 18, 640 - 140, 40, 34, a=0.5, L=9)
            h = coil_h(u)
            if h > 8:
                k = round(h / 20) * 20
                if k not in coil:
                    coil[k] = (ch4_coil_items(560, 1200, gy - 30, k, 96, 40, seed=6) +
                               ch4_coil_items(240, 470, gy - 90, k * 0.42, 58, 30, seed=7))
                its += coil[k]
            if u < t_come:
                F = cast.thor('turn_head')
                its += cast._fig_items(F, tx, gy, 1.25, 1, 60)
            else:
                F = cast.thor('raise')
                its += cast._fig_items(F, tx, gy, 1.25, -1, 60)
            its += ch4_glow(tx, gy - 200, 260, 260, a=0.3, L=9)
            return its
        S.dyn = dyn
        t_t = t_come
        sk.on(90).at(t_t)
        cards.caption(sk, 'Thor – the Serpent', x=130, y=990, size=42, lift=0.6, t0=t_t)
        S.cam = lambda u: env(u, [(0, (1.12, 1180, 560)), (t_serp, (1.12, 1180, 560)), (t_come + 1.0, (1.0, 1000, 560)),
                                  (max(D, t_come + 1.6), (1.04, 1040, 570))])
        S.night = 0.55
    out.append(Shot(ps(43) - 0.25, d_thor_cut, name='088 Thor cut off by the Serpent', seed=405))

    # 089 '... a set of single combats in which each god meets the enemy long prepared for him': the duels card (fix
    # round 1: the cut moves to the clause after the comma, so the Thor picture carries 'this is the pattern of the
    # whole battle'; each pair is lettered as the words reach it, and no empty dashes wait on the card).
    def d_duels1(S):
        sk = S.sk
        D = S.dur
        t_each = S.t(w(43, 'each god meets'))
        cards.duels_card(sk, t0=-0.7, dur=4.0, n=2, pair_times=[0.15, max(1.2, t_each - 0.1)])
        S.cam = drift(1.0, (960, 540), 1.025, (960, 530), D)
        S.night = NIGHT_CARD
    out.append(Shot(cut(43, 'a set of single'), d_duels1, name='089 card: the duels (the pattern)', seed=406))

    # ------------------------------------------------------------------ p44
    # 090 Freyr, the god of harvests, faces Surt with an empty scabbard; Surt's bare-paper sword comes down and
    # Freyr falls, one plain movement.
    def d_freyr(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 900
        t_surt = S.t(w(44, 'fights Surt'))
        t_fall = S.t(w(44, 'falls'))
        fx = 720
        SA = ch4_surt_items(1360, gy + 30, 1.25, -1, 'raised', 60)
        SB = ch4_surt_items(1360, gy + 30, 1.25, -1, 'swing', 60)

        def dyn(u):
            its = ch4_vis(SA, u, t_off=t_fall - 0.35) + ch4_vis(SB, u, t_on=t_fall - 0.35)
            k = ss((u - t_fall + 0.1) / 0.55) if u > t_fall - 0.1 else 0.0
            F = cast.young_god('fall' if k > 0 else 'stand', as_='freyr', t=k)
            its += cast._fig_items(F, fx, gy, 1.2, 1, 40)
            its += ch4_glow(fx, gy - 160, 220, 220, a=0.28, L=9)
            return its
        S.dyn = dyn
        sk.on(90).at(t_surt)
        cards.caption(sk, 'Freyr – Surt', x=130, y=990, size=42, lift=0.6, t0=t_surt)
        S.cam = lambda u: env(u, [(0, (1.1, 1120, 430)), (t_surt, (1.1, 1080, 460)), (D, (1.06, 820, 600))])
        S.night = 0.6
    out.append(Shot(ps(44) - 0.25, d_freyr, name='090 Freyr faces Surt and falls', seed=407))

    # 091 '... and Snorri gives the reason: long ago he gave away his sword to win a bride': in pale memory line, a
    # sword is handed from one hand to another; 'and today he misses it': the memory fades and an empty scabbard is
    # inked in full, the sword's place in it dotted.
    def d_gave(S):
        sk = S.sk
        D = S.dur
        t_gave = S.t(w(44, 'gave away'))
        t_today = S.t(w(44, 'and today'))
        # fix round 1: the memory lies under the umber too (no lifting glow over the whole picture)
        giver, recv_open, recv_shut, pl, pr = ch4_hands_memory(t0=-0.6, dur=2.0, y=420)
        # the sword lies across the giver's palm, hilt toward the taker; it slides across into the taker's hand
        L_ = 560.0
        c0 = pl + np.array([40.0, -26.0])
        c1 = pr + np.array([-L_ * 0.36, 6.0])
        t_arr = t_gave + 1.7

        def sword_c(u):
            k = ss((u - t_gave) / 1.7) if u > t_gave else 0.0
            return c0 + (c1 - c0) * k

        def fade(u):
            return 1.0 - 0.72 * ss((u - t_today) / 0.9) if u > t_today else 1.0
        sw_cache = {}

        def dyn(u):
            a = fade(u)
            its = ch4_alpha(at_time(giver, u), 0.5 * a)
            its += ch4_alpha(at_time(recv_open if u < t_arr else recv_shut, u if u < t_arr else 1e9), 0.5 * a)
            if u > 0.6:
                ks = min(1.0, (u - 0.6) / 0.6)
                c = sword_c(u)
                key = (round(c[0]), round(c[1]))
                if key not in sw_cache:
                    sk2 = Sketch(3)
                    sk2.on(15).at(-10)
                    # fix round 2: the kit's Viking sword (beasts.sword), hilt toward the taker, point to the left
                    beasts.sword(sk2, c[0] + L_ * 0.38 - 92, c[1] - 10, s=1.15, f=-1, ang=0.0, L=520.0)
                    sw_cache[key] = at_time(sk2.items, 1e9)
                its += ch4_alpha(sw_cache[key], 0.55 * a * ks)
            return its
        S.dyn = dyn
        # the empty scabbard, in full ink, as 'today he misses it'
        sk.on(40).at(t_today + 0.25)
        beasts.scabbard_empty(sk, 1060 - 336, 790 + 30, s=1.6, f=1, ang=-0.1)     # fix round 2: the kit's scabbard
        sk.on(90).at(1.0)
        cards.caption(sk, 'the sword he gave away', x=130, y=975, size=42, sub='Snorri, Gylfaginning 51', lift=0.45)
        S.cam = drift(1.0, (960, 540), 1.04, (960, 560), D)
        S.night = 0.45
    out.append(Shot(cut(44, 'and Snorri gives'), d_gave, name='091 the sword he gave away (pale memory)', seed=408))

    # ------------------------------------------------------------------ p45
    # 092 Garm, the hound that howled, broken loose, chain trailing, runs in at one-handed Tyr (his sword in his
    # left hand); at 'kill each other' both go down together.
    def d_tyr(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=-200, width=2500, layer=0)
        gy = 900
        t_kill = S.t(w(45, 'kill each other'))
        t_tyr = S.t(w(45, 'one-handed'))
        gx_stop = 1150
        gxf = lambda u: 1900 - (1900 - gx_stop) * ss(u / 3.2)
        tx = 640
        sk.at(-50)
        ch4_rise(sk, -300, 2400, 872, layer=80)

        def dyn(u):
            its = []
            k = ss((u - t_kill) / 0.8) if u > t_kill else 0.0
            gxx = gxf(u)
            if u < 3.2:
                G = beasts.wolf('gallop', phase=(u * 1.6) % 1.0, kind='garm')
            elif k <= 0:
                G = beasts.wolf('snarl', kind='garm', jaw=0.55)
            else:
                G = beasts.wolf('stalk', kind='garm', jaw=0.2 * (1 - k))
            ang = 0.18 * k
            gyy = gy + 250 * k
            its += beasts.items(G, gxx, gyy, 1.3, -1, 50, ang=ang)
            col = beasts.anchor(G, 'collar', gxx, gyy, 1.3, -1, ang)
            sk2 = Sketch(2)
            sk2.on(56).at(-10)
            beasts.chain(sk2, col, (gxx + 260 + 30 * math.sin(u * 3), gy + 10), link=16, sag=0.3, open_end=True)
            its += at_time(sk2.items, 1e9)
            F = cast.young_god('fall' if k > 0 else 'duel', as_='tyr', t=k)
            its += cast._fig_items(F, tx, gy + 110 * k, 1.25, 1, 60)
            its += ch4_glow((tx + gxx) / 2, gy - 160, 520, 260, a=0.25, L=9)
            return its
        S.dyn = dyn
        sk.on(90).at(t_tyr)
        cards.caption(sk, 'Tyr – Garm', x=130, y=990, size=42, sub='in Snorri only', lift=0.6, t0=t_tyr)
        S.cam = lambda u: env(u, [(0, (1.05, 1240, 560)), (3.4, (1.0, 1000, 560)), (D, (1.06, 900, 600))])
        S.night = 0.58
    out.append(Shot(ps(45) - 0.25, d_tyr, name='092 Tyr and Garm', seed=409))

    # 093 '... so do Loki and Heimdall, the escaped prisoner and the watchman, each the other's death': back to the
    # duels card, its rows filled as the pairs were named (FREYR - SURT with the missing sword, TYR - GARM); HEIMDALL
    # - LOKI is lettered now, with a broken wrist-band and a horn, and both late pairs marked Snorri only.
    def d_duels2(S):
        sk = S.sk
        D = S.dur
        t_loki = S.t(w(45, 'Loki and Heimdall'))
        t_pris = S.t(w(45, 'the escaped prisoner'))
        t_watch = S.t(w(45, 'the watchman'))
        cards.duels_card(sk, t0=0.0, dur=4.0, n=4, pair_times=[0.0, 0.0, 0.0, 0.0])
        myth.predrawn(sk, 0)          # the card as it stood, every named pair on it (fix round 1: no empty dash)
        i1 = len(sk.items)
        ch4_card_sword_mark(sk, 2)
        ch4_snorri_note(sk, 3)
        myth.predrawn(sk, i1)
        sk.on(20)
        cards.duel_pair(sk, 4, t_loki - 0.1)
        sk.at(t_pris)
        ch4_card_band_mark(sk, 4)
        sk.at(t_watch)
        ch4_card_horn_mark(sk, 4)
        sk.at(t_watch + 0.6)
        ch4_snorri_note(sk, 4)
        S.cam = drift(1.0, (960, 540), 1.025, (960, 540), D)
        S.night = NIGHT_CARD
    out.append(Shot(cut(45, 'so do Loki'), d_duels2, name='093 card: the duels, Heimdall - Loki', seed=410))

    # ------------------------------------------------------------------ p46
    # 094 Thor's hammer comes down on the Serpent's head and it sinks; Thor turns and walks: nine footprints are
    # inked one at a time and counted; the venom's dark breath hangs on him; at 'brings him down' he falls.
    def d_nine(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=3000, layer=0)
        gy = 900
        t_kill = S.t(w(46, 'kills'))
        t_walk = S.t(w(46, 'walks nine'))
        t_down = S.t(w(46, 'brings him down'))
        hx = 420
        step = (t_down - 0.3 - (t_walk + 0.3)) / 9.0
        x_start = 720
        stride_px = 92
        prints = []
        for i in range(9):
            ti = t_walk + 0.3 + step * (i + 1)
            px = x_start + stride_px * (i + 0.7)
            py = gy + 28 + (12 if i % 2 else -6)
            prints.append((ti, px, py))
        sk.on(30)
        for i, (ti, px, py) in enumerate(prints):
            sk.at(ti - 0.15)
            P = ch4_footprint(px, py, s=0.7, ang=0.06 * (1 if i % 2 else -1))
            sk.add(np.vstack([P, P[:1]]), w=1.6, a=0.85, dur=0.15)
            sk.wash(P, DARK, 0.5, dur=0.3)
            cards._text(sk, str(i + 1), px, py + 44, size=34, font='serif_i', a=0.9, dur=0.12)
        sh = {}

        def thor_x(u):
            if u < t_walk + 0.3:
                return x_start - 40
            k = min(9.0, (u - (t_walk + 0.3)) / step)
            return x_start - 40 + stride_px * k

        def dyn(u):
            its = []
            # the serpent's head: up until the hammer falls, then sinking into the ground
            ks = ss((u - t_kill - 0.15) / 1.0) if u > t_kill + 0.15 else 0.0
            key = round(ks * 10)
            if key not in sh:
                sk2 = Sketch(4)
                sk2.on(40).at(-10)
                beasts.serpent_head(sk2, hx, gy + 560 * key / 10, s=1.0, f=1, mouth=0.42 - 0.3 * key / 10,
                                    vapour=False, water=False, layer=40)
                sh[key] = [it for it in at_time(sk2.items, 1e9)]
            its += ch4_clip_above(sh[key], gy + 2)
            # the venom: dark stipple drifting from the mouth after Thor
            if u > t_kill - 0.6:
                sk3 = Sketch(5)
                sk3.on(80).at(-10)
                tx = thor_x(u)
                k_v = min(1.0, (u - t_kill + 0.6) / 1.5)
                beasts.vapour_items(sk3, (hx + 150 + (tx - 40 - hx - 150) * k_v, gy - 300), u, s=1.0, f=1,
                                    n=int(60 + 60 * k_v), rise=200)
                its += ch4_alpha(at_time(sk3.items, 1e9), 0.8 * (1 - ss((u - t_down) / 1.5)) if u > t_down else 0.8)
            x = thor_x(u)
            if u < t_kill:
                F = cast.thor('raise')
                its += cast._fig_items(F, x, gy, 1.2, -1, 60)
            elif u < t_walk + 0.3:
                F = cast.thor('strike')
                its += cast._fig_items(F, x, gy, 1.2, -1, 60)
            elif u < t_down:
                st, lf = cast.walk_params(u - t_walk, step * 2)
                pose = 'walk' if (u - t_walk) < step * 4 else 'stagger'
                F = cast.thor(pose, stride=st, lift=lf) if pose == 'walk' else cast.thor('stagger', stride=st * 0.6)
                its += cast._fig_items(F, x, gy, 1.2, 1, 60)
            else:
                kf = ss((u - t_down) / 0.9)
                F = cast.thor('fall', t=kf)
                its += cast._fig_items(F, x, gy, 1.2, 1, 60)
            its += ch4_glow(x, gy - 160, 240, 240, a=0.3, L=9)
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.08, min(2200, max(820, thor_x(u) + 140)), 600)
        S.night = 0.56
    out.append(Shot(ps(46) - 0.25, d_nine, name='094 Thor kills the Serpent; nine steps', seed=411))

    # 095 '... the poem's words are: slain by the serpent, fearless he sinks': the quote card.
    def d_nine_q(S):
        sk = S.sk
        D = S.dur
        cards.quote_from_plan(sk, '095', t0=-0.5, dur=min(4.4, D - 0.8))     # the band half run at the cut
        S.cam = drift(1.0, (960, 540), 1.025, (960, 535), D)
        S.night = NIGHT_CARD
    out.append(Shot(cut(46, "the poem's words"), d_nine_q, name="095 card: 'Nine paces fares the son of Fjorgyn'",
                    seed=412))

    # ------------------------------------------------------------------ p47
    # 096 The wolf swallows Odin: the rider with the gold helmet goes into the open jaw; the jaw closes over him and
    # the closing is the cut. No detail.
    def d_swallow(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 1000
        t_sw = S.t(w(47, 'swallows'))
        t_end = D
        jaw = lambda u: 0.88 - 0.88 * ss((u - t_sw) / max(0.4, t_end - t_sw - 0.05)) if u > t_sw else 0.88
        xf = lambda u: 420 + 600 * ss(min(1.0, u / (t_sw + 0.7)))
        jc = {}

        def dyn(u):
            j = round(jaw(u), 2)
            if j not in jc:
                jc[j] = beasts.fenrir_jaws_dyn(0, 700, gy, f=-1, jaw=j, layer=20, furrow=True)
            its = list(jc[j])
            x = xf(u)
            rid = ch4_rider(u, x, gy - 50, s=0.72, f=1, speed=1.5, layer=60)
            its += ch4_relayer(rid, 21.0, 21.9)
            its += ch4_glow(x + 28, gy - 50 - 240, 56, 48, a=0.6, L=21.95)
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 560), 1.1, (1000, 600), D)
        S.night = 0.6
    out.append(Shot(ps(47) - 0.25, d_swallow, name='096 the wolf swallows Odin (the jaw is the cut)', seed=413))

    # 097 '... and that is his death, told in one short sentence': Snorri's sentence, alone on the dark plain;
    # '... after a lifetime of riding to graves and giants and wells': the camera rises to three pale insets
    # inked as they are named: the grave, the giant's hall (in stone), the well.
    def d_sentence(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        t_told = S.t(w(47, 'told in one'))
        t_life = S.t(w(47, 'after a lifetime'))
        t_gr = S.t(w(47, 'graves'))
        t_gi = S.t(w(47, 'giants'))
        t_we = S.t(w(47, 'wells'))
        # fix round 2: the sentence is lettered from the cut ('and that is his death' opens the shot), not after
        # two seconds of empty plain
        sk.on(80).at(0.15)
        sets._soft_glow(sk, 960, 720, 820, 150, a=0.6)
        cards._text(sk, 'The wolf swallows Odin; that is his death.', 960, 690, size=66, font='serif_i', dur=0.9)
        sk.at(1.3)
        cards._text(sk, 'after Snorri, Gylfaginning 51', 1500, 770, size=34, font='serif_i', anchor='rm', a=0.85)
        cards.accent_rule(sk, 1500 - cards.tw('after Snorri, Gylfaginning 51', 34, 'serif_i') - 60, 770, w=40)
        # the three insets, high above (the camera rises to them)
        yi = -560
        boxes = [(170, yi - 170, 690, yi + 140), (700, yi - 170, 1220, yi + 140), (1230, yi - 170, 1750, yi + 140)]
        sk.on(100)
        sk.at(-50)
        sets._soft_glow(sk, 960, yi + 30, 1050, 380, a=0.5)
        b = boxes[0]
        # fix round 2: the three insets are inked as the camera starts to rise, so it never arrives on empty sky;
        # each is named (its label lettered) as it is spoken
        t_gr_, t_gi_, t_we_ = t_life - 0.1, t_life + 0.5, t_life + 1.1
        an = sets.set_grave(sk, 'night', t0=t_gr_, dur=0.9, layer=110, pale=0.6)
        sets.inset(sk, an, b)
        stone.PALE[0] = 0.55
        sk.on(130)
        stone.giants_hall(sk, (boxes[1][0] + boxes[1][2]) / 2, yi - 10, s=0.36, t0=t_gi_, dur=0.9)
        stone.PALE[0] = 1.0
        an = sets.set_tree(sk, 'well', t0=t_we_, dur=0.9, layer=150, pale=0.6)
        sets.inset(sk, an, boxes[2])
        sk.on(170)
        for (bx0, by0, bx1, by1), txt, tt in zip(boxes, ('the grave', 'the giant', 'the well'), (t_gr, t_gi, t_we)):
            sk.at(tt + 0.5)
            cards._text(sk, txt, (bx0 + bx1) / 2, by1 + 46, size=40, font='serif_i', a=0.9)
        S.cam = lambda u: env(u, [(0, (1.0, 960, 560)), (t_life - 0.2, (1.0, 960, 540)),
                                  (t_gr + 0.6, (1.0, 960, yi + 60)), (D, (1.04, 960, yi + 40))])
        S.night = 0.6
    out.append(Shot(cut(47, 'and that is his death'), d_sentence, name='097 one short sentence; graves, giants, wells',
                    seed=414))

    # ------------------------------------------------------------------ p48
    # 098 His son Vidar strides in under the wolf; 'in the Seeress's poem he drives a sword into the wolf's heart'
    # (fix round 1: reframed): Fenrir large, his head (the one canid head) whole in the frame; Vidar stands in under the
    # jaw and thrusts upward, and the blade goes into the wolf's chest just under the jaw and stays there: the thrust
    # held as the cut, no blood. The quote strip is fixed on the screen.
    def d_vidar(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 735                    # the ground stands above the quote strip, so Vidar is seen whole
        t_vid = S.t(w(48, 'Veedar'))
        t_poem = S.t(w(48, "in the Seeress's"))
        t_drive = S.t(w(48, 'drives a sword'))
        t_heart = S.t(w(48, "the wolf's heart"))
        ws, wx = 3.6, 1500
        W_ = beasts.wolf('snarl', kind='fenrir', jaw=0.4)
        WI = ch4_figitems(W_, wx, gy, ws, -1, 30, kind='beast', lw=1.7)
        T = np.array([wx - 104 * ws, gy - 100 * ws])          # the chest, just under the jaw
        sv = 1.15
        ang = math.radians(58)
        Fd = cast.young_god('duel', as_='vidar', arm_n=cast._A((85, -205), 'grip'), hold_n=None)
        hr = np.array(Fd.anchors['hand_n'], float)
        hy = gy + hr[1] * sv
        xv = T[0] - (hy - T[1]) / math.tan(ang) - hr[0] * sv
        d = np.array([math.cos(ang), -math.sin(ang)])
        t_th = t_drive + 0.25
        vxf = lambda u: (-160 + (xv + 160) * ss((u - t_vid + 0.4) / 2.8)) if u > t_vid - 0.4 else -200
        sw_cache = {}

        def sword(k):
            key = round(k, 2)
            if key not in sw_cache:
                hand = np.array([xv, gy]) + hr * sv
                tip = hand + d * (140 + ((np.hypot(*(T - hand)) + 95) - 140) * k)
                q = Sketch(3)
                q.on(25).at(-10)
                ch4_draw_sword(q, hand - d * 52, tip, w=12, lw=1.8, wa=0.5)
                sw_cache[key] = at_time(q.items, 1e9)
            return sw_cache[key]

        def dyn(u):
            its = at_time(WI, 1e9)
            x = vxf(u)
            if u < t_vid + 2.4:
                st, lf = cast.walk_params(u, 0.9)
                F = cast.young_god('stride_in', as_='vidar', stride=st, lift=lf)
                its += cast._fig_items(F, x, gy, sv, 1, 60)
            elif u < t_th:
                F = cast.young_god('duel', as_='vidar')
                its += cast._fig_items(F, xv, gy, sv, 1, 60)
            else:
                k = ss((u - t_th) / 0.45)
                its += cast._fig_items(Fd, xv, gy, sv, 1, 60)
                its += sword(k)
            its += ch4_glow(min(x, xv) + 60, gy - 200, 300, 280, a=0.32, L=9)
            its += ch4_fix(at_time(Q, u), ch4_cam(S, u))
            return its
        q = Sketch(5)
        q.on(80)
        cards.quote_from_plan(q, '098', t0=t_poem - 0.2, dur=2.2, lift=0.55)
        Q = ch4_slow_band(q.items, lead=0.5, dur=1.0)       # fix round 2: the band washes in, no jump
        S.dyn = dyn
        # fix round 2: the picture never holds still while Vidar waits for the thrust: a slow push in from his arrival
        # to the end (the quote strip is fixed on the screen)
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_vid + 1.4, (1.0, 960, 540)),
                                  (t_th + 0.6, (1.05, 990, 548)), (D, (1.065, 1000, 550))])
        S.night = 0.6
    out.append(Shot(ps(48) - 0.25, d_vidar, name="098 Vidar: the sword to the wolf's heart (Voluspa)", seed=415))

    # 099 '... and in the giant's poem he tears its jaws apart' + 'Snorri follows the second': the other telling,
    # in carved stone: a figure with one foot in the beast's lower jaw, a hand forcing the upper; tilt up the panel.
    def d_stone(S):
        sk = S.sk
        D = S.dur
        t_tear = S.t(w(48, 'tears its jaws'))
        sk.on(2).at(-50)
        sets._soft_glow(sk, 960, 470, 900, 520, a=0.15)        # fix round 1: the stone stays under the umber
        sk.on(10)
        i0 = len(sk.items)
        stone.vidar_panel(sk, 960, 430, s=0.8, t0=0.0, dur=2.4)
        ch4_head(sk, i0, k=0.5)               # the panel half cut at the cut
        cards.quote_from_plan(sk, '099', t0=max(0.3, t_tear - 0.4), dur=1.6, lift=0.5)
        S.cam = drift(1.0, (960, 548), 1.0, (960, 536), D)     # fix round 1: panel and strip whole for the whole shot
        S.night = 0.42
    out.append(Shot(cut(48, "and in the giant's"), d_stone, name="099 stone: he tears the jaws apart", seed=416))

    # ------------------------------------------------------------------ p49
    # 100 '... and adds a shoe, pieced together through all of time from the scraps cobblers trim at toe and heel':
    # the desk: Vidar's thick shoe outlined, and scraps flying in from every age, each one a layer of its sole; then
    # the sole on the table with the toe- and heel-piece the cobbler's knife has just trimmed.
    def d_shoe(S):
        sk = S.sk
        D = S.dur
        t_add = S.t(w(49, 'a shoe'))
        t_pie = S.t(w(49, 'pieced together'))
        t_trim = S.t(w(49, 'cobblers trim'))
        sk.on(1).at(-50)
        sets._soft_glow(sk, 960, 580, 900, 450, a=0.12)        # fix round 1: the desk stays under the umber
        # the sole being trimmed (left) and the cobbler's knife
        sk.on(10)
        sk.at(0.1)
        i0 = len(sk.items)
        sets.set_desk_shoe(sk, 560, 470, s=1.15, cut=True)
        sk.at(0.6)
        sets.set_desk_knife(sk, 330, 760, s=1.1, ang=-0.12, kind='cobbler')
        sk.squeeze(i0, 0.1, 1.6)
        ch4_head(sk, i0, k=0.6)               # the sole and the knife mostly there at the cut
        # the thick shoe: its upper as 'a shoe' is named, then its sole layer by layer as the scraps land
        n = 8
        lands = [t_pie + 0.3 + i * (t_trim + 0.9 - t_pie - 0.3) / n for i in range(n)]
        cx, cy = 1360, 760
        beasts.shoe_layers(sk, cx, cy, s=1.15, t_upper=t_add, lands=lands, layer=30)   # fix round 2: the kit's shoe
        flights = ch4_scrap_flights(lands, cx, cy, s=1.15)
        S.dyn = lambda u: ch4_scraps_dyn(u, flights, 50)
        sk.on(90)
        sk.at(t_add + 0.6)
        cards.caption(sk, "Vidar's shoe", x=130, y=975, size=42, sub='Snorri, Gylfaginning 51', lift=0.4)
        S.cam = drift(1.04, (960, 560), 1.0, (1000, 560), D)
        S.night = 0.42
    out.append(Shot(cut(49, 'and adds a shoe'), d_shoe, name='100 desk: the shoe of scraps', seed=417))

    # 101 '... which is why, he says, anyone who wants to help the gods should throw such scraps away': on the plain,
    # the thick shoe planted on the wolf's lower jaw; tilt up the leg to the hand forcing the upper jaw.
    def d_jaw(S):
        sk = S.sk
        D = S.dur
        ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 900
        sk.on(20).at(-50)
        J = beasts.fenrir_jaws(sk, 760, gy, f=-1, jaw=0.62, layer=20)
        lj = J['lower_jaw']
        fx, fy = J['jaw_tip']
        V = cast.young_god('foot_on_jaw', as_='vidar', hold_n=None, arm_n=cast._A((92, -262), 'open', wrist=-0.6))
        s_v = 2.2
        fn = V.anchors['foot_n']
        vx = fx + 140 - fn[0] * s_v
        vy = fy - 34 - fn[1] * s_v
        sk.on(60).at(-50)
        cast.put(sk, V, vx, vy, s_v, 1)
        sk.on(9).at(-50)
        sets._soft_glow(sk, vx + 80, vy - 300, 520, 560, a=0.35)
        S.cam = lambda u: env(u, [(0, (1.3, fx + 260, fy - 120)), (D * 0.3, (1.3, fx + 260, fy - 120)),
                                  (D, (1.05, fx + 300, fy - 420))])
        S.night = 0.6
    out.append(Shot(cut(49, 'which is why'), d_jaw, name="101 the shoe on the wolf's jaw", seed=418))

    # ------------------------------------------------------------------ p50
    # 102 Then Surt throws fire over the earth: his bare-paper sword swings and rows of ochre and umber fire run out
    # from him to the edges of the plain; pull back as it spreads.
    def d_fire(S):
        sk = S.sk
        D = S.dur
        an = ch4_plain(sk, 'duel', x0=0, width=1920, layer=0)
        gy = 880
        t_thr = S.t(w(50, 'throws fire'))
        t_burn = S.t(w(50, 'burns'))
        SA = ch4_surt_items(960, gy, 1.15, 1, 'raised', 60)
        SB = ch4_surt_items(960, gy, 1.15, 1, 'down', 60)
        rows = [(560, 40, 0.6), (640, 60, 0.75), (740, 88, 0.9), (860, 120, 1.0), (1000, 150, 1.0)]

        def dyn(u):
            its = ch4_vis(SA, u, t_off=t_thr + 0.3) + ch4_vis(SB, u, t_on=t_thr + 0.3)
            k = ss((u - t_thr - 0.2) / max(0.6, t_burn - t_thr + 0.6)) if u > t_thr + 0.2 else 0.0
            if k > 0:
                for j, (yy, hh, al) in enumerate(rows):
                    half = 1500 * min(1.0, k * (1.25 - 0.06 * j))
                    its += sets.fire_band(960 - half, 960 + half, yy, hh, u=u, seed=40 + j, a=al, L=70 + j)
                its += ch4_glow(960, 760, 1100 * k + 100, 330, a=0.45 * k, L=10)
                for i, xx in enumerate((300, 700, 1250, 1650)):
                    kk = min(1.0, max(0.0, k * 1.6 - abs(xx - 960) / 900))
                    if kk > 0:
                        ys = np.linspace(560, 560 - 600 * kk, 14)
                        g = (560 - ys) / 600
                        half_ = 60 + 200 * g
                        xc = xx - g * 200 + 20 * np.sin(ys / 70.0 + i + u * 0.6)
                        P = np.vstack([np.stack([xc - half_, ys], 1), np.stack([xc + half_, ys], 1)[::-1]])
                        its.append(('w', P, DARK, 0.18 * kk, 2 + i * 0.1))
            return its
        S.dyn = dyn
        S.cam = drift(1.22, (960, 560), 1.0, (960, 540), D)
        S.night = 0.62
    out.append(Shot(ps(50) - 0.25, d_fire, name='102 Surt throws fire over the earth', seed=419))

    # 103/104 '... and the Seeress has the stanza everyone remembers': the burning land; as the stanza is spoken it
    # is lettered across the dark sky, line by line; the land tilts and slides under the sea at 'earth sinks in the
    # sea', and at 'the hot stars down from heaven are whirled' bright points fall on curved streaks.
    def d_sink(S):
        sk = S.sk
        D = S.dur
        an = sets.set_sea(sk, 'sinking', pre=True, x0=0, width=1920, layer=0)
        t_sun = S.t(w(50, 'the sun turns'))
        t_sink = S.t(w(50, 'earth sinks'))
        t_hot = S.t(w(50, 'the hot stars'))
        kf = lambda u: ss((u - t_sink + 0.2) / 4.0) if u > t_sink - 0.2 else 0.0
        ch4_stanza(sk, ['The sun turns black, earth sinks in the sea,', 'The hot stars down from heaven are whirled'],
                   'Voluspa 57, tr. Bellows', [t_sun - 0.1, t_hot - 0.1], y_top=70)

        def dyn(u):
            k = kf(u)
            # fix round 2: the land's light fades out as it goes under (it used to vanish in one frame at k 0.45)
            gk = 1.0 - ss((k - 0.2) / 0.4)
            its = [(it[:3] + (it[3] * gk,) + it[4:]) if (it[0] == 'w' and it[2] == GLOW) else it
                   for it in an['dyn']['land'](u, k)]
            its = [it for it in its if not (it[0] == 'w' and it[2] == GLOW and it[3] <= 0.01)]
            its += an['dyn']['swell'](u)
            its += ch4_star_streaks(u, t_hot - 0.3, 160, 1760, 300, 560, n=30, L=12)
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.04, (960, 560), D)
        S.night = 0.6
    out.append(Shot(cut(50, 'and the Seeress has'), d_sink, name='103 the stanza: the sun turns black; the land sinks',
                    seed=420))

    return out

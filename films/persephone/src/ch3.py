"""Myths in Ink, film 1 (Persephone and Hades): CHAPTER III, The Stranger at the Well (parts p20-p33).

Demeter's search (night road, nine days of torches), Hecate, the Sun, Helios's answer and the film's comment on it
(p24), the old nurse at the Maiden Well, the house of Celeus (Iambe, the kykeon, Demophon in the fire, Metaneira's
scream, the goddess revealed) and the comment on the episode (p33).

Every time inside a shot follows the voice through TM (ps / w / we / sent_end); nothing is fixed in seconds.
Helpers defined here (prefix ch3_):
  ch3_build(fig, ...)       a figure's items, inked from t0 over dur (or complete), for use in S.dyn (pose snaps)
  ch3_show(items, u, ...)   items visible at shot time u (between t_on and t_off)
  ch3_wipe(A, B, y_of_u)    a figure redrawn line by line: B above a moving line, A below it (the disguise)
  ch3_cloak / ch3_torn_veil_bust / ch3_open_arms  small drawing pieces the kit lacks
"""
import math
import numpy as np
import ink2
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, at_time, clip_below, clip_poly_below,
                  GLOW, HIC)
import myth
from myth import Shot, drift, env, ss
import cast
from cast import _A
import sets
import cards
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, WINE, FIRE)


# =================================================================== helpers
def ch3_build(fig, x, y, s=1.0, f=1, layer=20, t0=-100.0, dur=None, seed=7, speed=2600.0):
    """the items of a placed figure (with its red accents), inked from shot time t0 (squeezed into dur seconds when
    given); t0 < 0 gives the complete figure. Use the list with ch3_show in S.dyn so a pose can snap to another."""
    sk = Sketch(seed, speed=speed)
    sk.on(layer)
    sk.at(t0)
    cast.put(sk, fig, x, y, s, f)
    if dur is not None and t0 >= 0:
        sk.squeeze(0, t0, t0 + dur)
    if t0 >= 0:     # inking in: the figure's paper (occluders) is down at once, so nothing shows through its lines
        sk.items = [it[:-2] + (t0, 0.05) if it[0] == 'f' else it for it in sk.items]
    return sk.items


def ch3_items_into(sk, items):
    """copy built items into a shot's sketch (they keep their own times)"""
    sk.items.extend(items)


def ch3_show(items, u, t_on=-1e9, t_off=1e9):
    if u < t_on or u >= t_off:
        return []
    return at_time(items, u)


def ch3_phases(u, phases):
    """phases = [(t_start, items), ...] in time order: the items of the latest phase begun by u"""
    cur = None
    for t, its in phases:
        if u >= t:
            cur = its
    return [] if cur is None else at_time(cur, u)


def ch3_static(sk, fig, x, y, s=1.0, f=1, layer=20, t0=-100.0, dur=None, seed=7):
    """a figure drawn into the shot's own sketch (stays for the whole shot)"""
    its = ch3_build(fig, x, y, s, f, layer, t0, dur, seed)
    sk.items.extend(its)
    return its


def _flipy(P):
    P = np.asarray(P, float).copy()
    P[:, 1] = -P[:, 1]
    return P


def _clip_items(items, ycut, keep='below'):
    """visible (dynamic-form) items clipped to y >= ycut (keep='below') or y <= ycut (keep='above')"""
    out = []
    for it in items:
        k = it[0]
        if k == 't':
            out.append(it)
            continue
        P = np.asarray(it[1], float)
        if k in ('s', 'r'):
            if keep == 'above':
                pieces = clip_below(P, ycut)
            else:
                pieces = [_flipy(q) for q in clip_below(_flipy(P), -ycut)]
            for q in pieces:
                out.append((k, q) + tuple(it[2:]))
        else:
            if keep == 'above':
                Q = clip_poly_below(P, ycut)
            else:
                Q = clip_poly_below(_flipy(P), -ycut)
                Q = None if Q is None else _flipy(Q)
            if Q is not None and len(Q) >= 3:
                out.append((k, Q) + tuple(it[2:]))
    return out


def ch3_wipe(A, B, u, t0, t1, y_top, y_bot, edge=True, layer=90, up=False):
    """a figure redrawn line by line: before t0 all of A; after t1 all of B; between, a line falls from y_top to
    y_bot - B above it, A below it, a thin glowing seam on the line. No blending: each point shows one figure."""
    if u < t0:
        return at_time(A, 1e9)
    if u >= t1:
        return at_time(B, 1e9)
    k = ss((u - t0) / (t1 - t0))
    a_ = at_time(A, 1e9)
    b_ = at_time(B, 1e9)
    if up:      # the line rises from y_bot to y_top: B below it, A above it (a figure growing taller)
        return ch3_wipe_vis(b_, a_, y_bot + (y_top - y_bot) * k, layer=layer, edge=edge)
    yc = y_top + (y_bot - y_top) * k
    xs = [float(np.min(it[1][:, 0])) for it in a_ + b_ if it[0] != 't' and len(it[1])]
    xe = [float(np.max(it[1][:, 0])) for it in a_ + b_ if it[0] != 't' and len(it[1])]
    out = _clip_items(a_, yc, 'below') + _clip_items(b_, yc, 'above')
    if edge and xs:
        x0, x1 = min(xs) - 20, max(xe) + 20
        out.append(('w', np.array([(x0, yc - 26), (x1, yc - 26), (x1, yc + 26), (x0, yc + 26)]), GLOW, 0.8, layer))
        out.append(('s', np.array([(x0 + 30, yc), (x1 - 30, yc)]), 1.2, 0.35, layer))
    return out


def ch3_wipe_vis(a_, b_, yc, layer=90, edge=True):
    """the wipe on already visible items (e.g. two dynfig figures at the same instant): b_ above yc, a_ below"""
    out = _clip_items(a_, yc, 'below') + _clip_items(b_, yc, 'above')
    if edge:
        # a band of light inside the figure's own outline hides the seam where the two drawings meet
        h = 12.0
        for it in a_ + b_:
            if it[0] == 'f':
                Q = _clip_items([it], yc - h, 'below')
                Q = _clip_items(Q, yc + h, 'above')
                out += [('f', q[1], 1.0, layer + 1) for q in Q]
        xs = [float(np.min(it[1][:, 0])) for it in a_ + b_ if it[0] != 't' and len(it[1])]
        xe = [float(np.max(it[1][:, 0])) for it in a_ + b_ if it[0] != 't' and len(it[1])]
        if xs:
            x0, x1 = min(xs) - 20, max(xe) + 20
            xm = (x0 + x1) / 2
            out.append(('w', ellpoly(xm, yc, (x1 - x0) * 0.55, 60, 30), GLOW, 0.85, layer))
    return out


def ch3_lane(sk, pre=True, layer=0, seed=33):
    """a country lane near Eleusis (the kit has no plain day road): sky, hills and the bay, a village on a rise,
    olives, the lane across the foreground. Returns ground(x)."""
    t0 = -900.0 if pre else 0.0
    sk.on(layer).at(t0)
    rng = np.random.default_rng(seed)
    sets.sky(sk, -200, 2120, 0, 560, SKYW, 0.4)
    sets.cloud(sk, 400, 150, 0.9, a=0.5)
    sets.cloud(sk, 1500, 220, 0.7, a=0.5)
    sets.sea(sk, -200, 2120, 560, 640, a=0.5, wa=0.24)
    sk.on(layer + 1)
    sets.ridge(sk, [(-200, 600), (300, 520), (700, 560), (1100, 500), (1500, 540), (2120, 520)], STONE, 0.24, w=2.4,
               base=600, shade=0.2, a=0.7)
    sets.ridge(sk, [(-200, 720), (400, 660), (900, 690), (1400, 640), (2120, 690)], OLIVE, 0.34, w=3.2, base=1200,
               shade=0.4)
    sets.town(sk, 1180, 1760, 690, n=9, s=0.75, seed=seed)
    sk.on(layer + 2)
    for x, h in ((160, 300), (520, 220), (1620, 260)):
        sets.olive(sk, x, 760 + (x % 7), h=h, f=1 if x % 2 else -1, wa=0.42, seed=int(x))
    sk.on(layer + 3)
    lane = lambda x: 910 + 18 * math.sin(x / 400.0)
    Rd = np.array([(x, lane(x)) for x in np.linspace(-200, 2120, 50)])
    sets.pen(sk, Rd - (0, 28), 4.0)
    sets.ln(sk, Rd + (0, 34), w=2.0, a=0.7)
    sets.wash(sk, np.vstack([Rd - (0, 26), (Rd + (0, 32))[::-1]]), OCHRE, 0.22)
    sets.wash(sk, np.vstack([Rd + (0, 30), [(2120, 1200), (-200, 1200)]]), SAGE, 0.3)
    sets.tufts(sk, -200, 2120, lambda x: lane(x) - 28, n=60, h=22, a=0.6)
    for _ in range(30):
        sets.grass(sk, rng.uniform(-100, 2020), rng.uniform(980, 1080), h=rng.uniform(30, 52), a=0.6, w=1.4)
    sk.on(layer)
    return lane


def ch3_seated_at(fig, seat, s, f=1):
    """(x, y) to place a seated figure so its seat anchor lands on a set's seat point"""
    sx, sy = fig.anchors.get('seat', (0.0, -66.0))
    return seat[0] - f * sx * s, seat[1] - sy * s


def ch3_strip_seat(fig):
    """drop the figure's own seat (layer -3) so it can sit on a seat the set already drew"""
    fig.parts = [p for p in fig.parts if p['lo'] != -3]
    return fig


def ch3_prop(fn, *a, **kw):
    """a kit prop (cast.cradle, cast.cup ...) drawn complete into its own list of items"""
    sk = Sketch(kw.pop('seed', 5))
    sk.at(-100)
    sk.on(kw.pop('layer', 30))
    fn(sk, *a, **kw)
    return sk.items


def ch3_items_tf(items, fn):
    """built items with their geometry passed through fn(P) -> P"""
    return [(it[0], fn(np.asarray(it[1], float))) + tuple(it[2:]) if it[0] != 't' else it for it in items]


def ch3_bowl_contents(sk, x, y, s, what, t0, layer=40):
    """the kykeon going into the bowl of cast.bowl(x, y, s), one ingredient at a time (barley, water, mint)"""
    sk.on(layer).at(t0)
    P = lambda pts: np.stack([x + np.asarray(pts, float)[:, 0] * s, y + np.asarray(pts, float)[:, 1] * s], 1)
    if what == 'water':
        sk.wash(P(ellpoly(0, -46, 54, 6.5, 30)), SEA, 0.55, dur=0.8)
        sk.add(P(arc(0, -46, 40, 4, 200, 340)), w=1.4, a=0.7)
        sk.add(P(arc(0, -46, 26, 2.6, 190, 330)), w=1.1, a=0.5)
    elif what == 'barley':
        rng = np.random.default_rng(4)
        for k in range(16):
            px, py = rng.uniform(-40, 40), -46 + rng.uniform(-4, 3)
            sk.add(P(ell(px, py, 2.8, 1.6)), w=1.3, dur=0.06, adv=0.5)
            sk.wash(P(ellpoly(px, py, 2.8, 1.6, 8)), OCHRE, 0.85, dur=0.3)
    else:
        for k, (px, a) in enumerate(((-18, -0.5), (4, 0.1), (24, 0.6))):
            st = np.array([px, -48])
            d = np.array([math.sin(a), -math.cos(a)])
            sk.add(P(seg(st, st + d * 34)), w=1.8)
            for j in range(3):
                q = st + d * (10 + 9 * j)
                for sg in (-1, 1):
                    nn = np.array([-d[1], d[0]]) * sg
                    leaf = P(smooth(tuple(q), tuple(q + nn * 7 + d * 3), tuple(q + nn * 10 + d * 8), tuple(q + d * 4), tuple(q)))
                    sk.occ(leaf, dur=0.1)
                    sk.add(leaf, w=1.4, dur=0.1)
                    sk.wash(leaf, cast.LEAF, 0.65, dur=0.4)


def ch3_table(sk, x0, x1, y, t0=-100.0, layer=30, legs=True):
    """a plain wooden table seen from the side (plank top at y)"""
    sk.on(layer).at(t0)
    top = np.array([(x0, y), (x1, y), (x1 - 10, y + 34), (x0 + 10, y + 34)])
    sk.occ(top, dur=0.2)
    sets.pen(sk, np.vstack([top, top[:1]]), 3.2)
    sets.ln(sk, seg((x0 + 14, y + 12), (x1 - 14, y + 12)), w=1.2, a=0.5)
    sets.wash(sk, top, cast.WOOD, 0.5)
    if legs:
        for lx in (x0 + 50, x1 - 80):
            leg = np.array([(lx, y + 34), (lx + 30, y + 34), (lx + 26, 1200), (lx + 4, 1200)])
            sk.occ(leg, dur=0.2)
            sets.pen(sk, np.vstack([leg, leg[:1]]), 2.8)
            sets.wash(sk, leg, cast.WOOD, 0.45)


def ch3_open_arms(form='goddess', **kw):
    """Demeter revealed, arms open: the kit's 'radiant' pose holds square L elbows; here the hands go wide and only a
    little above the shoulders, so each arm is nearly straight with a soft, downward elbow"""
    return cast.demeter('radiant', form=form, arm_n=_A((118, -214), 'open', wrist=-0.15),
                        arm_f=_A((-96, -212), 'open', wrist=0.15), **kw)


def ch3_glow(x, y, r, a=0.6, L=5, ry=None):
    return ('w', ellpoly(x, y, r, ry or r * 0.9, 30), GLOW, a, L)


def ch3_bust(who, x, y, s, f=1, layer=20, t0=-100.0, dur=None, seed=7, **kw):
    """a bust's items (see cast.bust); kw: expr, angle, crown, gesture, eye_dir, veil. A bust is a cut-in close-up:
    it is there whole from its shot's first frame (inking it over a drawn place shows a blank paper silhouette first)"""
    return ch3_build(cast.bust(who, seed=seed, **kw), x, y, s, f, layer, -100.0, None, seed)


def ch3_clamp(S, x0=0.0, x1=1920.0, y0=0.0, y1=1080.0):
    """keep the camera's view inside the drawn world"""
    cam = S.cam

    def f(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        hw, hh = 960.0 / z, 540.0 / z
        cx = min(max(cx, x0 + hw), x1 - hw) if x1 - x0 > 2 * hw else (x0 + x1) / 2
        cy = min(max(cy, y0 + hh), y1 - hh) if y1 - y0 > 2 * hh else (y0 + y1) / 2
        return (z, cx, cy)
    S.cam = f


def ch3_bust_pts(x, y, s, f, pts):
    """bust-local points -> frame"""
    P = np.asarray(pts, float)
    return np.stack([x + f * P[:, 0] * s, y + P[:, 1] * s], 1)


def ch3_cloak(x, y, s, f, t0, layer=30, seed=4):
    """the dark cloak thrown over the shoulders (p20): an ink edge and a DARK wash spreading down over a bust"""
    sk = Sketch(seed, speed=900)
    sk.on(layer)
    sk.at(t0)
    edge = smooth((-12, -322), (-96, -300), (-170, -246), (-212, -150), (-226, 10))
    front = smooth((-12, -322), (40, -296), (96, -232), (150, -150), (196, -60), (214, 10))
    body = np.vstack([edge, [(-226, 40), (214, 40)], front[::-1]])
    sk.occ(ch3_bust_pts(x, y, s, f, body), dur=0.9)
    sk.add(ch3_bust_pts(x, y, s, f, edge), w=3.2)
    sk.at(t0 + 0.15)
    sk.add(ch3_bust_pts(x, y, s, f, front), w=3.2)
    for k in range(4):
        sk.add(ch3_bust_pts(x, y, s, f, smooth((-60 + 44 * k, -280 + 30 * k), (-90 + 70 * k, -160 + 10 * k),
                                                 (-120 + 90 * k, 20))), w=1.3, a=0.55)
    sk.wash(ch3_bust_pts(x, y, s, f, body), DARK, 0.62, dur=1.3)
    return sk.items


def ch3_cam(z, cx, cy):
    return (z, cx, cy)


def _pan(u, keys):
    return env(u, keys)


WIDE = {'043': (0, 3400), '044': (0, 3000), '077': (0, 3400)}     # shots whose world is wider than the frame


def _clamped(draw, xr):
    def d(S):
        draw(S)
        ch3_clamp(S, xr[0], xr[1])
    return d


# =================================================================== the shots
def shots(TM):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    def cut(k, phrase):
        """a cut 0.25 s before the first word of a sentence (or clause)"""
        return w(k, phrase) - 0.25

    out = []
    out.append(cards.chapter_shot(TM.card_start(20), None, 'III', 'The Stranger at the Well'))

    # ------------------------------------------------------------------ p20
    # 042 Pain seizes Demeter's heart; she tears the veil from her hair; a dark cloak spreads over her shoulders.
    def d_tear(S):
        sk = S.sk
        sets.set_night_road(sk, 'night', pre=True, layer=0)
        t_tear = S.t(w(20, 'She tears'))
        t_cloak = S.t(w(20, 'throws a dark cloak'))
        bx, by, bs = 700, 1190, 1.32
        A = ch3_bust('demeter', bx, by, bs, 1, 20, t0=0.1, dur=1.6, expr='grief', angle='profile')
        B = ch3_bust('demeter', bx, by, bs, 1, 20, expr='grief', angle='profile', gesture='tear_veil')
        C = ch3_cloak(bx, by, bs, 1, t_cloak, layer=31)
        sk.on(8)
        sk.at(-50).glow(ellpoly(bx + 60, by - 560, 380, 330, 30), a=0.3, dur=0.1)
        S.dyn = lambda u: ch3_phases(u, [(0, A), (t_tear, B)]) + at_time(C, u)
        S.cam = drift(1.0, (960, 560), 1.07, (900, 560), S.dur)
        S.night = 0.62
    out.append(Shot(TM.card_end(20), d_tear, name='042 Demeter tears her veil', seed=301))

    # 043 She speeds over land and sea like a bird, searching: a long pan; a seabird keeps pace with her.
    def d_speed(S):
        sk = S.sk
        an = sets.set_night_road(sk, 'night', pre=True, x0=0, width=3400, layer=0)
        gr = an['ground']
        D = S.dur
        xf = lambda u: 260 + 2700 * (u / D) ** 0.92
        yf = lambda u: gr(xf(u)) + 4
        bird_x = lambda u: xf(u) + 150 + 30 * math.sin(u * 1.3)
        bird_y = lambda u: gr(xf(u)) - 250 + 14 * math.sin(u * 0.9)

        def dyn(u):
            x = xf(u)
            its = []
            its += cast.dynfig(u, cast.demeter, xf, yf, s=0.62, f=1, layer=20, walk=(0.52, 'run'), pose='run',
                               expr='grief')
            its += cast.seabird_dyn(u, bird_x, bird_y, s=0.9, f=1, layer=40, flap=2.2)
            its += an['dyn']['sea'](u)
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.0, min(3400 - 960, max(960, xf(u) + 220)), 540)
        S.night = 0.66
    out.append(Shot(cut(20, 'and speeds over land'), d_speed, name='043 over land and sea like a bird', seed=302))

    # 043b No one, god or mortal, will tell her the truth: two villagers with a lamp turn away from her.
    def d_noone(S):
        sk = S.sk
        an = sets.set_night_road(sk, 'night', pre=True, layer=0)
        gr = an['ground']
        t_turn = S.t(w(20, 'will tell her'))
        dx, vx1, vx2 = 640, 1150, 1290
        D = ch3_static(sk, cast.demeter('speak', expr='grief'), dx, gr(dx) + 4, s=0.95, f=1, layer=20, t0=-50)
        V1a = ch3_build(cast.girl('torch', role='villager', variant=1), vx1, gr(vx1) + 4, 0.9, -1, 40)
        V2a = ch3_build(cast.girl('stand', role='villager', variant=3, expr='calm'), vx2, gr(vx2) + 4, 0.9, -1, 30)
        V1b = ch3_build(cast.girl('torch', role='villager', variant=1, stride=0.3, lift=(0, 4)), vx1 + 30, gr(vx1) + 4,
                        0.9, 1, 40)
        V2b = ch3_build(cast.girl('walk', role='villager', variant=3, stride=-0.4, lift=(4, 0)), vx2 + 40, gr(vx2) + 4,
                        0.9, 1, 30)
        Fv = cast.girl('torch', role='villager', variant=1)

        def dyn(u):
            its = ch3_phases(u, [(-1, V1a + V2a), (t_turn, V1b + V2b)])
            fx = vx1 if u < t_turn else vx1 + 30
            ff = -1 if u < t_turn else 1
            its += cast.torch_flames(u, Fv, fx, gr(vx1) + 4, 0.9, ff, 40, light=0.85)
            its.append(ch3_glow(820, 700, 420, 0.4, L=9))
            return its
        S.dyn = dyn
        S.cam = drift(1.12, (960, 640), 1.2, (980, 650), S.dur)
        S.night = 0.64
    out.append(Shot(cut(20, 'No one, god or mortal'), d_noone, name='043b no one will tell her the truth', seed=303))

    # ------------------------------------------------------------------ p21
    # 044 For nine days she wanders with burning torches; nine moons are ticked off in the sky.
    def d_nine(S):
        sk = S.sk
        an = sets.set_night_road(sk, 'night', pre=True, x0=0, width=3000, layer=0)
        gr = an['ground']
        D = S.dur
        xf = lambda u: 760 + 900 * u / D
        yf = lambda u: gr(xf(u)) + 4
        sk.on(12)
        cards.moons_strip(sk, 620, 150, n=9, gap=165, ticked=9, t0=S.t(w(21, 'nine days')), dur=S.t(we(21, 'in her hands')) - S.t(w(21, 'nine days')), r=26)
        S.dyn = lambda u: cast.dynfig(u, cast.demeter, xf, yf, s=0.78, f=1, layer=20, walk=1.25, pose='torches',
                                      light=0.9) + an['dyn']['sea'](u)
        S.cam = lambda u: (1.0, 960 + 520 * ss(u / D), 520)
        S.night = 0.68
    out.append(Shot(ps(21) - 0.25, d_nine, name='044 nine days with burning torches', seed=304))

    # 045 She does not eat, drink or wash: Demeter on a stone by the road, the bowl, the cup and the jar untouched.
    def d_fast(S):
        sk = S.sk
        an = sets.set_night_road(sk, 'night', pre=True, layer=0)
        gr = an['ground']
        dx = 760
        Fd = cast.demeter('seated_grieve', expr='down')
        ch3_static(sk, Fd, dx, gr(dx) + 30, s=1.25, f=1, layer=20, t0=-50)
        # two torches planted in the ground behind her
        tor = [(560, gr(560) + 6, -0.05), (1030, gr(1030) + 6, 0.06)]
        sk.on(14).at(-50)
        for x, y, tl in tor:
            sk.add(seg((x, y), (x + tl * 300, y - 300)), w=4.2)
            sk.add(seg((x + 5, y), (x + 5 + tl * 300, y - 300)), w=1.6, a=0.6)
        props = [(S.t(w(21, 'She does not eat')), 'bowl', 1130), (S.t(w(21, 'She does not drink')), 'cup', 1290),
                 (S.t(w(21, 'She does not wash')), 'jar', 1440)]
        for t, kind, x in props:
            sk.at(t + 0.15)
            y = gr(x) + 40
            if kind == 'bowl':
                cast.bowl(sk, x, y, s=1.2, layer=32)
            elif kind == 'cup':
                cast.cup(sk, x, y, s=1.3, kind='skyphos', layer=32)
            else:
                cast.water_jar(sk, x, y, s=1.5, layer=32)

        def dyn(u):
            its = []
            for i, (x, y, tl) in enumerate(tor):
                its += cast.flame(u, x + tl * 300, y - 300, s=1.3, layer=44, light=0.62, glow_r=210, seed=i)
            return its
        S.dyn = dyn
        S.cam = drift(1.15, (960, 640), 1.24, (1010, 650), S.dur)
        S.night = 0.7
    out.append(Shot(cut(21, 'She does not eat'), d_fast, name='045 she does not eat, drink or wash', seed=305))

    # 046 On the tenth day Hecate comes out of her cave to meet her, with a torch of her own; the two flames meet.
    def d_hecate_meets(S):
        sk = S.sk
        an = sets.set_cave(sk, 'night', pre=True, layer=0)
        gr = an['ground']
        mx = an['mouth'][0]
        t_h = S.t(w(21, 'Hecate comes'))
        D = S.dur
        hx = lambda u: mx + 10 + 300 * ss((u - t_h) / 3.2) if u > t_h else mx + 10
        dxf = lambda u: 2080 - 760 * ss(min(1.0, u / (t_h + 3.4)))
        hmove = lambda u: t_h < u < t_h + 3.2
        dmove = lambda u: u < t_h + 3.2

        def dyn(u):
            its = []
            if u >= t_h:
                x = hx(u)
                if hmove(u):
                    its += cast.dynfig(u, cast.hecate, x, gr(x) + 4, s=0.95, f=1, layer=30, walk=1.2, pose='walk_torch')
                else:
                    its += cast.dynfig(u, cast.hecate, x, gr(x) + 4, s=0.95, f=1, layer=30, pose='stand_torch')
            x = dxf(u)
            if dmove(u):
                its += cast.dynfig(u, cast.demeter, x, gr(x) + 4, s=0.95, f=-1, layer=50, walk=1.25, pose='torches')
            else:
                its += cast.dynfig(u, cast.demeter, x, gr(x) + 4, s=0.95, f=-1, layer=50, pose='torches', stride=0.0)
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 1060, 560)), (t_h + 2.0, (1.0, 1060, 560)), (D, (1.22, 1120, 520))])
        S.night = 0.72
    out.append(Shot(cut(21, 'On the tenth day'), d_hecate_meets, name='046 Hecate comes to meet her', seed=306))

    # ------------------------------------------------------------------ p22
    # 047 Hecate heard the cry (hand to her ear) but did not see who took the girl (a hand across her eyes).
    def d_hecate_bust(S):
        sk = S.sk
        sets.set_cave(sk, 'close', pre=True, layer=0)
        t_see = S.t(w(22, 'but did not see'))
        bx, by, bs = 700, 1170, 1.28
        A = ch3_bust('hecate', bx, by, bs, 1, 20, t0=0.05, dur=1.2, expr='calm', gesture='hand_ear')
        B = ch3_bust('hecate', bx, by, bs, 1, 20, expr='closed', gesture='hand_eyes')
        tx, ty = 1210, 420
        sk.on(12).at(-50)
        sk.add(seg((tx + 40, 1120), (tx, ty + 30)), w=6.0)
        sk.add(seg((tx + 46, 1120), (tx + 7, ty + 30)), w=2.0, a=0.5)
        sk.add(ell(tx + 2, ty + 34, 16, 7), w=2.4)
        S.dyn = lambda u: ch3_phases(u, [(0, A), (t_see, B)]) + cast.flame(u, tx, ty + 30, s=1.6, layer=40, light=0.7,
                                                                         glow_r=300, seed=4)
        S.cam = drift(1.0, (960, 560), 1.06, (930, 560), S.dur)
        S.night = 0.7
    out.append(Shot(ps(22) - 0.25, d_hecate_bust, name='047 Hecate heard, did not see', seed=307))

    # 048 The two goddesses go to the Sun and stand in front of his horses; Demeter asks him.
    def d_to_sun(S):
        sk = S.sk
        an = sets.set_sun_sky(sk, 'low', t0=0.0, dur=2.2, layer=0)
        gr = an['ground']
        t_stop = S.t(w(22, 'and stand in front'))
        t_ask = S.t(w(22, 'and Demeter asks'))
        cx, cy = 1230, 560
        sk.at(0.4)
        cast.chariot(sk, cx, cy, s=1.05, f=-1, team=4, gold=True, gait='stand', horse_col=GOLDW,
                     driver=cast.helios('rein_in'), layer=40)
        sk.squeeze(an['items'][1], 0.4, 2.4)
        hold_torch = lambda F, g, a, s_: cast._torch_shaft(F, g, -0.14, lo=-1, name='torch_f')
        torch_f = dict(arm_f=_A((-8, -138), 'grip'), hold_f=lambda u: hold_torch)   # dynfig calls callables with u
        dx1, hx1 = 600, 430
        dxf = lambda u: dx1 - 760 * (1 - ss(min(1.0, u / t_stop)))
        hxf = lambda u: hx1 - 760 * (1 - ss(min(1.0, u / (t_stop + 0.4))))

        def dyn(u):
            its = []
            x = hxf(u)
            if u < t_stop + 0.4:
                its += cast.dynfig(u, cast.hecate, x, 962, s=0.95, f=1, layer=20, walk=1.2, pose='walk_torch')
            else:
                its += cast.dynfig(u, cast.hecate, x, 962, s=0.95, f=1, layer=20, pose='stand_torch')
            x = dxf(u)
            if u < t_stop:
                its += cast.dynfig(u, cast.demeter, x, 966, s=1.0, f=1, layer=30, walk=1.25, pose='walk', **torch_f)
            elif u < t_ask:
                its += cast.dynfig(u, cast.demeter, x, 966, s=1.0, f=1, layer=30, pose='stand', **torch_f)
            else:
                its += cast.dynfig(u, cast.demeter, x, 966, s=1.0, f=1, layer=30, pose='speak', expr='grief',
                                   arm_n=_A((70, -196), 'open', wrist=-0.3), **torch_f)
            its += an['dyn']['rays'](u, 0.8)
            return its
        S.dyn = dyn
        S.cam = drift(1.08, (900, 700), 1.0, (960, 540), S.dur)
        S.night = 0.0
    out.append(Shot(cut(22, 'So the two goddesses'), d_to_sun, name='048 the two goddesses before the Sun', seed=308))

    # 049 Helios answers her honestly: no one is to blame but Zeus (pointing up to Olympus). Quote strip, Hymn 77-78.
    def d_helios(S):
        sk = S.sk
        an = sets.set_sun_sky(sk, 'low', pre=True, layer=0)
        t_zeus = S.t(w(23, 'but Zeus'))
        bx, by, bs = 1180, 1150, 1.22
        A = ch3_bust('helios', bx, by, bs, -1, 20, t0=0.05, dur=1.3, expr='speak')
        B = ch3_bust('helios', bx, by, bs, -1, 20, expr='speak', gesture='point_up')
        sk.on(80)
        cards.quote_strip(sk, 'None other of the deathless gods is to blame, but only cloud-gathering Zeus',
                          'Hymn to Demeter 77-78, tr. Evelyn-White', t0=S.t(ps(23)), dur=2.6, y=950, layer=80)
        S.dyn = lambda u: ch3_phases(u, [(0, A), (t_zeus, B)]) + an['dyn']['rays'](u, 0.9)
        S.cam = drift(1.0, (960, 540), 1.05, (990, 545), S.dur)
        S.night = 0.0
    out.append(Shot(cut(22, 'Helios answers'), d_helios, name='049 Helios: no one is to blame but Zeus', seed=309))

    # 049b Then he adds that she should stop her weeping: Demeter listens, grieving.
    def d_weep(S):
        sk = S.sk
        sets.set_sun_sky(sk, 'low', pre=True, layer=0)
        bx, by, bs = 820, 1170, 1.25
        ch3_items_into(sk, ch3_bust('demeter', bx, by, bs, 1, 20, t0=0.05, dur=1.2, expr='grief', angle='three_quarter'))
        S.cam = drift(1.0, (960, 560), 1.08, (900, 580), S.dur)
        S.night = 0.0
    out.append(Shot(cut(23, 'Then he adds'), d_weep, name='049b stop her weeping', seed=310))

    # 050 The lord of the dead is no unfitting husband: a roundel of Hades enthroned; outside it Demeter does not move.
    def d_roundel(S):
        sk = S.sk
        cx, cy, r = 660, 500, 360
        t_q = S.t(w(23, 'is no unfitting husband'))
        sk.on(0).at(0.1)
        # the roundel's own little picture: a dark hall, a column, a lamp, Hades enthroned
        inside = ellpoly(cx, cy, r, r, 60)
        sk.wash(inside, UMBERW, 0.45, dur=0.6)
        sk.wash(inside, DARK, 0.42, dur=0.8, delay=0.2)
        sk.add(seg((cx - r, cy + 230), (cx + r, cy + 230)), w=2.6)
        sk.on(2)
        sets.column(sk, cx - 230, cy + 230, 520, r=24, wa=0.3)
        sets.column(sk, cx + 250, cy + 230, 520, r=24, wa=0.3)
        lamp = sets.tripod_lamp(sk, cx - 120, cy + 230, s=0.9)
        sk.on(10)
        Fh = cast.hades('enthroned', expr='calm')
        sk.at(0.5)
        cast.put(sk, Fh, cx + 30, cy + 230, 1.32, 1)
        i_hall = 0
        sk.squeeze(i_hall, 0.1, 2.6)
        # paper outside the roundel, and its ink rings
        sk.on(60).at(0.0)
        sk.occ(sets._holed(np.array([(-400, -300), (2400, -300), (2400, 1400), (-400, 1400)]), (cx, cy), r, r), dur=0.01)
        sk.add(ell(cx, cy, r, r, -90, 4), w=3.4, dur=0.8)
        sk.add(ell(cx, cy, r + 16, r + 16, -90, 4), w=1.6, dur=0.8)
        # Demeter, outside the roundel, unmoved
        sk.on(70).at(0.6)
        Bd = cast.bust('demeter', expr='grief', angle='profile', seed=5)
        cast.put(sk, Bd, 1500, 1130, 1.1, -1)
        sk.squeeze(len(sk.items) - 200 if len(sk.items) > 200 else 0, 0.6, 2.8)
        sk.on(80)
        cards.quote_strip(sk, 'Aidoneus, the Ruler of Many, is no unfitting husband among the deathless gods for your child',
                          'Hymn to Demeter 83-87, tr. Evelyn-White', t0=t_q, dur=2.6, y=955, layer=80, size=34)
        S.dyn = lambda u: cast.flame(u, lamp[0], lamp[1], s=0.8, layer=12, light=0.0, seed=2) if u > 2.0 else []
        S.cam = drift(1.0, (960, 540), 1.04, (980, 540), S.dur)
        S.night = 0.0
    out.append(Shot(cut(23, 'The lord of the dead'), d_roundel, name='050 roundel: no unfitting husband', seed=311))

    # ------------------------------------------------------------------ p24
    # 051 The case for Hades as a match is in the oldest version: Helios drives on and the light leaves with him.
    def d_sun_leaves(S):
        sk = S.sk
        an = sets.set_sun_sky(sk, 'low', pre=True, layer=0)
        D = S.dur
        hold_torch = lambda F, g, a, s_: cast._torch_shaft(F, g, -0.14, lo=-1, name='torch_f')
        ch3_static(sk, cast.hecate('stand_torch'), 430, 962, 0.95, 1, 20)
        Fd = cast.demeter('stand', expr='grief', arm_f=_A((-8, -138), 'grip'), hold_f=hold_torch)
        ch3_static(sk, Fd, 600, 966, 1.0, 1, 30)
        xf = lambda u: 1230 + 1700 * ss(min(1.0, u / (D * 0.75))) ** 1.3
        yf = lambda u: 560 - 140 * ss(min(1.0, u / (D * 0.75)))
        kf = lambda u: 1.0 - ss(min(1.0, u / D))
        Fh = cast.helios('drive')

        def dyn(u):
            its = cast.chariot_dyn(u, xf, yf, s=1.05, f=1, team=4, gold=True, layer=50, speed=1.8, horse_col=GOLDW,
                                   driver=Fh)
            its += cast.torch_flames(u, Fd, 600, 966, 1.0, 1, 30, light=0.35, glow_r=110)
            its += cast.torch_flames(u, cast.hecate('stand_torch'), 430, 962, 0.95, 1, 20, light=0.35, glow_r=110)
            its += an['dyn']['rays'](u, 0.8 * kf(u))
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.06, (880, 560), D)
        S.night = lambda u: 0.42 * ss(min(1.0, u / D))
    out.append(Shot(ps(24) - 0.25, d_sun_leaves, name='051 Helios drives on, the light leaves', seed=312))

    # 052a But it is made to a grieving mother, as a reason to stop.
    def d_grieving(S):
        sk = S.sk
        sets.set_sun_sky(sk, 'low', pre=True, layer=0)
        ch3_items_into(sk, ch3_bust('demeter', 640, 1180, 1.3, 1, 20, t0=0.05, dur=1.1, expr='grief', angle='profile'))
        S.cam = drift(1.24, (660, 600), 1.32, (680, 610), S.dur)
        S.night = 0.42
    out.append(Shot(cut(24, 'But it is made'), d_grieving, name='052a made to a grieving mother', seed=313))

    # 052b And the poem says it only makes her grief more savage: night, jaw set, the torch flames flare.
    def d_savage(S):
        sk = S.sk
        sets.set_night_road(sk, 'night', pre=True, layer=0)
        ch3_items_into(sk, ch3_bust('demeter', 930, 1190, 1.3, 1, 20, t0=0.05, dur=1.1, expr='stern',
                                    angle='three_quarter'))
        t_sav = S.t(w(24, 'more savage'))
        tors = [(470, 470, -0.08), (1450, 450, 0.08)]
        sk.on(12).at(-50)
        for x, y, tl in tors:
            sk.add(seg((x - tl * 700, 1120), (x, y + 30)), w=6.0)
            sk.add(seg((x - tl * 700 + 6, 1120), (x + 6, y + 30)), w=2.0, a=0.5)
            sk.add(ell(x, y + 34, 15, 6), w=2.4)
        gk = lambda u: 1.0 + 0.7 * ss((u - t_sav + 0.6) / 1.4)

        def dyn(u):
            its = []
            for i, (x, y, tl) in enumerate(tors):
                its += cast.flame(u, x, y + 30, s=1.5, size=gk(u), layer=40, light=0.5,
                                  glow_r=200 * (1 + 0.25 * (gk(u) - 1)), seed=i + 7)
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 560), 1.08, (950, 560), S.dur)
        S.night = lambda u: 0.66 + 0.1 * ss((u - t_sav + 0.6) / 1.4)
    out.append(Shot(cut(24, 'And the poem says'), d_savage, name='052b her grief more savage', seed=314))

    # ------------------------------------------------------------------ p25
    # 053-054 She leaves Olympus, and on the way down takes the shape of an old woman, redrawn line by line.
    def d_leave(S):
        sk = S.sk
        an = sets.set_olympus(sk, 'temple', pre=True, layer=0)
        D = S.dur
        t0 = S.t(w(25, 'She takes the shape'))
        t1 = t0 + 2.2
        yb = 990
        xf = lambda u: 1000 - 640 * u / D
        sc = 0.95

        def dyn(u):
            x = xf(u)
            a_ = cast.dynfig(u, cast.demeter, x, yb, s=sc, f=-1, layer=20, walk=1.3, pose='walk', expr='calm')
            if u < t0:
                return a_
            b_ = cast.dynfig(u, cast.demeter, x, yb, s=sc, f=-1, layer=20, walk=1.3, pose='walk', form='nurse')
            if u >= t1:
                return b_
            yc = (yb - 266 * sc) + 272 * sc * ss((u - t0) / (t1 - t0))
            return ch3_wipe_vis(a_, b_, yc, layer=60)
        S.dyn = lambda u: dyn(u) + an['dyn']['smoke'](u)
        S.cam = lambda u: (1.12, 820 - 260 * ss(u / D), 640)
        S.night = 0.0
    out.append(Shot(ps(25) - 0.25, d_leave, name='053 she leaves Olympus, becomes an old woman', seed=315))

    # 054b ...and walks unrecognised among mortals: a lane near Eleusis; a woman with a basket passes, not looking.
    def d_unrecognised(S):
        sk = S.sk
        lane = ch3_lane(sk, pre=True, layer=0)
        D = S.dur
        nx = lambda u: 1500 - 520 * u / D
        gx = lambda u: 200 + 760 * u / D
        S.dyn = lambda u: (cast.dynfig(u, cast.demeter, nx, lambda uu: lane(nx(uu)) + 4, s=1.0, f=-1, layer=20,
                                       walk=1.3, pose='walk', form='nurse')
                           + cast.dynfig(u, cast.girl, gx, lambda uu: lane(gx(uu)) + 10, s=1.0, f=1, layer=40,
                                         walk=1.05, pose='carry_basket', role='villager', variant=2))
        S.cam = drift(1.05, (1000, 600), 1.05, (900, 600), D)
        S.night = 0.0
    out.append(Shot(cut(25, 'the kind who nurses'), d_unrecognised, name='054b walks unrecognised among mortals',
                    seed=316))

    # 055 She comes to Eleusis and sits down in the shade beside a well.
    def d_well_sit(S):
        sk = S.sk
        an = sets.set_well(sk, 'day', t0=0.0, dur=2.6, layer=0)
        t_sit = S.t(w(25, 'sits down'))
        seat = an['seat']
        Fs = cast.demeter('sit_well', form='nurse')
        sx, sy = ch3_seated_at(Fs, seat, 0.95, 1)
        Sit = ch3_build(Fs, sx, sy, 0.95, 1, 20)
        gr = an['ground']
        x_end = sx - 40
        t_w = min(2.2, t_sit - 2.0)
        xf = lambda u: -120 + (x_end + 120) * min(1.0, max(0.0, u - t_w) / max(0.5, t_sit - t_w))

        def dyn(u):
            if u >= t_sit:
                return at_time(Sit, u) + an['dyn']['leaves'](u)
            if u < t_w:
                return an['dyn']['leaves'](u)
            return cast.dynfig(u, cast.demeter, xf, lambda uu: gr(xf(uu)) + 6, s=0.95, f=1, layer=20, walk=1.3,
                               pose='walk', form='nurse') + an['dyn']['leaves'](u)
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.1, (860, 600), S.dur)
        S.night = 0.0
    out.append(Shot(cut(25, 'until she comes to Eleusis'), d_well_sit, name='055 she sits by the well', seed=317))

    # ------------------------------------------------------------------ p26
    # 056 The Maiden Well. Four girls come down from the town to draw water, the daughters of Celeus.
    def d_girls(S):
        sk = S.sk
        an = sets.set_well(sk, 'day', pre=True, layer=0)
        seat = an['seat']
        Fs = cast.demeter('sit_well', form='nurse')
        sx, sy = ch3_seated_at(Fs, seat, 0.95, 1)
        ch3_static(sk, Fs, sx, sy, 0.95, 1, 20)
        sk.on(90)
        cards.caption(sk, 'the Maiden Well, Eleusis', x=110, y=995, size=34, t0=0.6, dur=1.4)
        t_g = S.t(w(26, 'Four girls')) - 1.2
        path = np.array(an['path'], float)
        dd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
        ends = [(1180, 0.9), (1330, 0.92), (1480, 0.9), (1640, 0.93)]

        def girl_at(i, u):
            tt = u - t_g - i * 0.75
            if tt < 0:
                return []
            T = 4.0
            if tt < T:
                k = tt / T
                d = dd[-1] * 0.72 * k
                p = np.array([np.interp(d, dd, path[:, 0]), np.interp(d, dd, path[:, 1])])
                q = np.array([np.interp(d + 8, dd, path[:, 0]), np.interp(d + 8, dd, path[:, 1])])
                f = 1 if q[0] >= p[0] else -1
                s = 0.42 + 0.44 * k
                return cast.dynfig(u, cast.girl, p[0], p[1] + 4, s=s, f=f, layer=30 + 10 * i, walk=1.0,
                                   pose='carry_jar', role='daughter', variant=i)
            ex, es = ends[i]
            k2 = min(1.0, (tt - T) / 1.6)
            x0, y0 = np.interp(dd[-1] * 0.72, dd, path[:, 0]), np.interp(dd[-1] * 0.72, dd, path[:, 1])
            x = x0 + (ex - x0) * k2
            y = y0 + (an['ground'](ex) + 6 - y0) * k2
            if k2 < 1:
                return cast.dynfig(u, cast.girl, x, y, s=0.86 + 0.04 * k2, f=1 if ex > x0 else -1, layer=30 + 10 * i,
                                   walk=1.0, pose='carry_jar', role='daughter', variant=i)
            return cast.dynfig(u, cast.girl, ex, y, s=es, f=-1, layer=30 + 10 * i, pose='jar_hip', role='daughter',
                               variant=i)
        S.dyn = lambda u: sum((girl_at(i, u) for i in range(4)), []) + an['dyn']['leaves'](u)
        S.cam = drift(1.0, (960, 540), 1.04, (990, 560), S.dur)
        S.night = 0.0
    out.append(Shot(ps(26) - 0.25, d_girls, name='056 four girls come to draw water', seed=318))

    # 057 A false name and a story about pirates (a ship sketched in a thought-roundel); work as a nurse; she is hired.
    def d_pirates(S):
        sk = S.sk
        an = sets.set_well(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        seat = an['seat']
        t_pir = S.t(w(26, 'a story about pirates'))
        t_ask = S.t(w(26, 'and asks for work'))
        t_hired = S.t(w(26, 'She is hired'))
        Fs = cast.demeter('sit_well', form='nurse')
        sx, sy = ch3_seated_at(Fs, seat, 1.0, 1)
        A = ch3_build(Fs, sx, sy, 1.0, 1, 20)
        Fk = cast.demeter('sit_well', form='nurse', expr='speak', arm_n=_A((74, -128), 'open', wrist=-0.25))
        B = ch3_build(Fk, sx, sy, 1.0, 1, 20)
        gx = [1180, 1320, 1460, 1600]
        G1 = sum((ch3_build(cast.girl('jar_hip' if i % 2 else 'stand', role='daughter', variant=i), x, gr(x) + 8, 0.95,
                            -1, 40 + 10 * i) for i, x in enumerate(gx)), [])
        G2 = sum((ch3_build(cast.girl('offer' if i in (0, 2) else 'jar_hip', role='daughter', variant=i), x, gr(x) + 8,
                            0.95, -1, 40 + 10 * i) for i, x in enumerate(gx)), [])
        # the pirate tale, sketched in a thought-roundel above her (a drawing of a story, not a figure)
        bx, by = 600, 370
        sk.on(80).at(t_pir)
        rim = smooth(*[(bx + 230 * math.cos(a) + 8 * math.sin(5 * a), by + 130 * math.sin(a)) for a in
                       np.linspace(0, 2 * math.pi, 26)])
        sk.occ(rim, dur=0.5)
        sk.add(rim, w=1.8, a=0.7, dur=0.5)
        for k, (dx, dy, r) in enumerate(((-120, 160, 14), (-150, 200, 9), (-170, 232, 6))):
            sk.add(ell(bx + dx, by + dy, r, r), w=1.4, a=0.6)
        hull = smooth((bx - 140, by + 20), (bx - 90, by + 52), (bx + 80, by + 54), (bx + 150, by + 10))
        sk.add(hull, w=2.0, a=0.75)
        sk.add(seg((bx - 130, by + 22), (bx + 140, by + 18)), w=1.6, a=0.7)
        sk.add(seg((bx, by + 20), (bx + 4, by - 100)), w=1.8, a=0.75)
        sail = np.array([(bx - 60, by - 90), (bx + 66, by - 92), (bx + 58, by - 10), (bx - 54, by - 8), (bx - 60, by - 90)])
        sk.add(sail, w=1.6, a=0.7)
        sk.wash(sail[:-1], STONE, 0.35)
        sk.add(smooth((bx + 150, by + 10), (bx + 172, by - 14), (bx + 160, by - 30)), w=1.6, a=0.7)
        for k in range(7):
            ox = bx - 100 + 30 * k
            sk.add(seg((ox, by + 40), (ox - 18, by + 80)), w=1.2, a=0.6, dur=0.05)
        sk.add(ink2.wave(bx - 180, bx + 180, by + 82, 5, 60), w=1.3, a=0.55)
        S.dyn = lambda u: ch3_phases(u, [(-1, A), (t_ask, B)]) + ch3_phases(u, [(-1, G1), (t_hired, G2)])
        S.cam = drift(1.1, (1000, 600), 1.15, (980, 600), S.dur)
        S.night = 0.0
    out.append(Shot(cut(26, 'She gives them a false name'), d_pirates, name='057 a false name, a tale of pirates', seed=319))

    # ------------------------------------------------------------------ p27
    # 058 In the house of Celeus the goddess will not take the fine chair Metaneira offers her.
    def d_house(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', t0=0.0, dur=3.2, layer=0)
        gr = an['ground']
        t_ref = S.t(w(27, 'will not take'))
        sk.at(1.2)
        ch3_static(sk, cast.matron('speak'), 900, gr(900) + 4, 1.6, 1, 20, t0=1.6, dur=1.6)
        nx = 1610
        A = ch3_build(cast.demeter('stand', form='nurse', expr='down'), nx, gr(nx) + 4, 1.6, -1, 40, t0=2.0, dur=1.6)
        B = ch3_build(cast.demeter('refuse', form='nurse', expr='down', arm_n=_A((70, -196), 'palm_out')),
                      nx, gr(nx) + 4, 1.6, -1, 40)
        S.dyn = lambda u: ch3_phases(u, [(0, A), (t_ref, B)])
        S.cam = drift(1.0, (960, 540), 1.07, (1000, 560), S.dur)
        S.night = 0.0
    out.append(Shot(ps(27) - 0.25, d_house, name='058 house of Celeus: not the fine chair', seed=320))

    # 059 She sits on a low stool and holds her veil before her face.
    def d_stool(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        t_sit = S.t(w(27, 'She sits on'))
        t_veil = S.t(w(27, 'holds her veil'))
        seat = an['stool']
        F1 = ch3_strip_seat(cast.demeter('seated', form='nurse', expr='down'))
        F2 = ch3_strip_seat(cast.demeter('sit_stool_veil', form='nurse'))
        NS = 1.5
        x1, y1 = ch3_seated_at(F1, seat, NS, -1)
        x2, y2 = ch3_seated_at(F2, seat, NS, -1)
        A = ch3_build(cast.demeter('stand', form='nurse', expr='down'), seat[0] - 190, gr(seat[0] - 190) + 4, NS, -1, 40)
        B = ch3_build(F1, x1, y1, NS, -1, 40)
        C = ch3_build(F2, x2, y2, NS, -1, 40)
        S.dyn = lambda u: ch3_phases(u, [(-1, A), (t_sit, B), (t_veil, C)])
        S.cam = drift(1.2, (1220, 680), 1.36, (1270, 670), S.dur)
        S.night = 0.0
    out.append(Shot(cut(27, 'She sits on'), d_stool, name='059 a low stool, the veil before her face', seed=321))

    # 060 ...silent, without food or drink, until a servant named Iambe begins to joke.
    def d_iambe_in(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        seat = an['stool']
        F2 = ch3_strip_seat(cast.demeter('sit_stool_veil', form='nurse'))
        x2, y2 = ch3_seated_at(F2, seat, 1.5, -1)
        ch3_static(sk, F2, x2, y2, 1.5, -1, 40)
        sk.at(-50)
        cast.bowl(sk, 1120, gr(1120) + 40, s=1.3, layer=60)
        cast.cup(sk, 1210, gr(1210) + 44, s=1.4, kind='skyphos', layer=60)
        t_in = S.t(w(27, 'a servant named')) - 2.2
        t_joke = S.t(w(27, 'begins to joke'))
        xe = 880
        xf = lambda u: -160 + (xe + 160) * min(1.0, max(0.0, (u - t_in) / (t_joke - t_in)))

        def dyn(u):
            if u < t_in:
                return []
            if u < t_joke:
                return cast.dynfig(u, cast.girl, xf, lambda uu: gr(xf(uu)) + 4, s=1.6, f=1, layer=20, walk=1.0,
                                   pose='walk', role='iambe', variant=2)
            return cast.dynfig(u, cast.girl, xe, gr(xe) + 4, s=1.6, f=1, layer=20, pose='joke', role='iambe', variant=2)
        S.dyn = dyn
        S.cam = drift(1.08, (1040, 600), 1.1, (1010, 610), S.dur)
        S.night = 0.0
    out.append(Shot(cut(27, 'without food or drink'), d_iambe_in, name='060 Iambe begins to joke', seed=322))

    # ------------------------------------------------------------------ p28
    # 061 Iambe keeps at it until the goddess smiles, and then laughs.
    def d_laugh(S):
        sk = S.sk
        sets.set_house(sk, 'day', pre=True, layer=0)
        t_sm = S.t(w(28, 'smiles'))
        t_la = S.t(w(28, 'and then laughs'))
        ch3_items_into(sk, ch3_bust('iambe', 560, 1150, 1.15, 1, 20, t0=0.05, dur=1.0, expr='smile',
                                    angle='three_quarter'))
        nx, ny, ns = 1360, 1170, 1.2
        A = ch3_bust('nurse', nx, ny, ns, -1, 40, t0=0.1, dur=1.0, expr='down')
        B = ch3_bust('nurse', nx, ny, ns, -1, 40, expr='smile')
        piv = np.array([nx + 0.0, ny - 300 * ns])
        C = ch3_items_tf(B, lambda P: rot(P, piv, 0.07))
        S.dyn = lambda u: ch3_phases(u, [(0, A), (t_sm, B), (t_la, C)])
        S.cam = drift(1.0, (960, 560), 1.05, (980, 570), S.dur)
        S.night = 0.0
    out.append(Shot(ps(28) - 0.25, d_laugh, name='061 the goddess smiles, then laughs', seed=323))

    # 062 Offered wine, she refuses; she asks for barley meal and water, mixed with mint.
    def d_kykeon_make(S):
        sk = S.sk
        sets.set_house(sk, 'day', pre=True, layer=0)
        ch3_table(sk, 560, 1860, 760, t0=-100, layer=12)
        t_wine = S.t(w(28, 'Offered wine'))
        t_ref = S.t(w(28, 'Demeter refuses'))
        t_ask = S.t(w(28, 'She asks instead'))
        cx, cy = 1000, 762
        cup_its = ch3_prop(cast.cup, cx, cy, s=2.6, kind='kylix', layer=30)
        sk2 = Sketch(3)
        sk2.on(31).at(-100)
        sk2.wash(ellpoly(cx, cy - 26 * 2.6, 30 * 2.6, 3.6 * 2.6, 24), WINE, 0.75)
        cup_its += sk2.items
        sk.on(30).at(t_wine)          # the cup is inked as it is offered
        ink_cup = ch3_items_tf(cup_its, lambda P: P)
        ink_cup = [it[:-2] + (t_wine + 0.6 * i / max(1, len(ink_cup)), 0.25) for i, it in enumerate(ink_cup)]
        dx = lambda u: -180 * ss((u - t_ref - 0.3) / 1.0) if u > t_ref else 0.0
        hk = Sketch(4)
        hk.at(-100)
        cast.big_hand(hk, 1520, 560, s=1.0, pose='open', ang=math.pi * 0.92, L=300, sleeve='chiton', layer=50)
        hand_its = hk.items
        bx, by, bs = 1340, 762, 2.6
        sk.at(t_ask)
        cast.bowl(sk, bx, by, s=bs, layer=34)
        for what, ph in (('barley', 'barley meal'), ('water', 'and water'), ('mint', 'with mint')):
            ch3_bowl_contents(sk, bx, by, bs, what, S.t(w(28, ph)) + 0.1, layer=40)

        def dyn(u):
            its = []
            if u >= t_wine:
                d = dx(u)
                its += [(it[0], np.asarray(it[1]) + (d, 0)) + tuple(it[2:]) for it in at_time(ink_cup, u)]
            its += ch3_show(hand_its, u, t_ref, t_ask - 0.2)
            return its
        S.dyn = dyn
        S.cam = drift(1.32, (1180, 640), 1.36, (1200, 650), S.dur)
        S.night = 0.0
    out.append(Shot(cut(28, 'Offered wine'), d_kykeon_make, name='062 wine refused; barley, water, mint', seed=324))

    # 063 Remember that drink. The Greeks called it kykeon, and it returns.
    def d_kykeon(S):
        sk = S.sk
        sets.set_house(sk, 'day', pre=True, layer=0)
        ch3_table(sk, 200, 1720, 800, t0=-100, layer=12)
        bx, by, bs = 960, 802, 3.3
        sk.at(-100)
        cast.bowl(sk, bx, by, s=bs, contents='kykeon', layer=30)
        t_name = S.t(w(28, 'The Greeks called it'))
        sk.on(70)
        sk.at(t_name + 0.3)
        sk.text('kykeon', 1080, 190, size=100, font='serif_i', dur=1.0)
        sk.on(71)
        cards.red_rule(sk, 1080, 246, w=90, t0=t_name + 1.2, dur=0.35)
        sk.on(72).at(t_name + 1.4)
        sk.text('barley meal, water and mint', 1080, 292, size=32, font='serif_i', dur=0.9, a=0.85)
        sk.on(73).at(t_name + 2.2)
        sk.text('Hymn to Demeter 208-210', 1560, 1000, size=26, font='serif_i', anchor='rm', dur=0.6, a=0.8)
        S.dyn = lambda u: sets.smoke_items(bx - 60, by - 220, u, h=300, k=0.7, L=60, n=3, a=0.35, w=1.6, drift=0.1, seed=3)
        S.cam = drift(1.0, (960, 560), 1.08, (960, 540), S.dur)
        S.night = 0.0
    out.append(Shot(cut(28, 'Remember that drink'), d_kykeon, name='063 remember that drink: kykeon', seed=325))

    # ------------------------------------------------------------------ p29
    # 064 Metaneira gives the stranger her late-born son to nurse.
    def d_hand_over(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        sk.at(-50)
        cast.hand_over_pair(sk, 1080, gr(1080) + 4, s=1.6, layer=20)
        S.cam = drift(1.12, (1060, 600), 1.24, (1080, 580), S.dur)
        S.night = 0.0
    out.append(Shot(ps(29) - 0.25, d_hand_over, name='064 Metaneira gives her son to the nurse', seed=326))

    # 065 His name is Demophon. And the child thrives strangely (a pale gold light round him).
    def d_demophon(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        Fn = cast.demeter('hold_infant', form='nurse')
        nx, ns = 860, 1.75
        ch3_static(sk, Fn, nx, gr(nx) + 4, ns, 1, 20)
        ix, iy = nx + 40 * ns, gr(nx) + 4 - 168 * ns
        t_th = S.t(w(29, 'thrives strangely'))
        sk.on(8).at(t_th)
        sk.glow(ellpoly(ix, iy, 190, 150, 30), a=0.8, dur=1.6)
        sk.on(60).at(t_th)
        sk.wash(ellpoly(ix, iy, 120, 90, 30), GOLDW, 0.25, dur=1.6)
        sk.on(90)
        cards.caption(sk, 'Demophon', x=1200, y=520, size=42, t0=S.t(w(29, 'His name is')) + 0.6, dur=0.9)
        S.cam = drift(1.15, (1000, 620), 1.26, (1010, 600), S.dur)
        S.night = lambda u: 0.0
    out.append(Shot(cut(29, 'His name is'), d_demophon, name='065 Demophon; the child thrives', seed=327))

    # 066 He grows like a god, though he takes no milk and eats no food: the cradle, redrawn larger and larger.
    def d_grows(S):
        sk = S.sk
        an = sets.set_house(sk, 'day', pre=True, layer=0)
        gr = an['ground']
        t1 = S.t(w(29, 'grows like a god'))
        t2 = S.t(w(29, 'though he takes'))
        cx, cy = an['cradle'][0] - 120, an['cradle'][1]
        ph = [(-1, ch3_prop(cast.cradle, cx, cy, s=1.5, glow=0.7, layer=30)),
              (t1, ch3_prop(cast.cradle, cx, cy, s=1.85, glow=0.85, layer=30)),
              (t2, ch3_prop(cast.cradle, cx, cy, s=2.2, glow=1.0, layer=30))]
        sk.at(t2 + 0.4)
        cast.cup(sk, cx + 330, cy + 4, s=1.4, kind='skyphos', layer=50)
        sk.at(S.t(w(29, 'eats no food')) + 0.1)
        cast.bowl(sk, cx + 470, cy + 6, s=1.2, layer=50)
        S.dyn = lambda u: ch3_phases(u, ph)
        S.cam = drift(1.35, (820, 820), 1.42, (840, 810), S.dur)
        S.night = 0.0
    out.append(Shot(cut(29, 'He grows like'), d_grows, name='066 he grows like a god', seed=328))

    # ------------------------------------------------------------------ p30
    # 067 By day Demeter anoints him with ambrosia: a close, a hand letting golden drops fall on the child.
    def d_anoint(S):
        sk = S.sk
        sk.on(0).at(-100)
        sk.wash(np.array([(-300, -300), (2300, -300), (2300, 1400), (-300, 1400)]), OCHRE, 0.2)
        sk.wash(ellpoly(940, 700, 520, 150, 40), cast.FLEECE, 0.6)
        sk.on(1).at(0.05)
        fl = smooth(*[(940 + 520 * math.cos(a) * (1 + 0.04 * math.sin(7 * a)), 700 + 150 * math.sin(a)) for a in
                      np.linspace(0, 2 * math.pi, 40)])
        sk.add(fl, w=2.6, dur=0.8)
        for k in range(9):
            a = 2 * math.pi * k / 9
            sk.add(arc(940 + 420 * math.cos(a), 700 + 110 * math.sin(a), 24, 12, 180, 360, 10), w=1.2, a=0.5, dur=0.05)
        sk.at(0.4)
        cast.infant(sk, 900, 640, s=6.5, ang=-0.05, layer=10)
        sk.squeeze(0, 0.05, 1.6)
        hk = Sketch(4)
        hk.at(0.9)
        pal = cast.big_hand(hk, 1440, 300, s=1.0, pose='half', ang=math.radians(150), L=300, sleeve='chiton', layer=40)
        hk.squeeze(0, 0.9, 1.8)
        sk.items.extend(hk.items)
        dx0, dy0 = 1230, 380
        sk.on(55).at(0.9)
        fl_ = np.array([(dx0 - 22, dy0 - 70), (dx0 + 22, dy0 - 70), (dx0 + 18, dy0 + 10), (dx0 + 6, dy0 + 34),
                        (dx0 - 6, dy0 + 34), (dx0 - 18, dy0 + 10)])
        sk.occ(fl_, dur=0.3)
        sk.add(np.vstack([fl_, fl_[:1]]), w=2.4, dur=0.6)
        sk.wash(fl_, STONE, 0.5)
        t_d = S.t(w(30, 'anoints him')) - 0.2

        def dyn(u):
            its = []
            if u < t_d:
                return its
            for k in range(6):
                ph = ((u - t_d) * 0.9 + k / 6) % 1.0
                x = dx0 - 6 - 300 * ph ** 1.1
                y = dy0 + 40 + 230 * ph ** 1.6
                its.append(('w', ellpoly(x, y, 9, 12, 10), GOLDW, 0.9 * (1 - ph * 0.5), 60))
                its.append(('s', ell(x, y, 8, 11), 1.4, 0.7, 60))
            its.append(('w', ellpoly(1000, 600, 160, 90, 20), GOLDW, 0.25 * min(1, (u - t_d) / 1.5), 9))
            return its
        S.dyn = dyn
        S.cam = drift(1.12, (1020, 520), 1.2, (1040, 540), S.dur)
        S.night = 0.0
    out.append(Shot(ps(30) - 0.25, d_anoint, name='067 by day: ambrosia', seed=329))

    # 068 By night, in secret, she hides him in the heart of the fire, like a burning log.
    def d_fire(S):
        sk = S.sk
        an = sets.set_house(sk, 'night', pre=True, layer=0)
        gr = an['ground']
        hx, hy = an['hearth']
        t_hide = S.t(w(30, 'she hides him'))
        nx, ns = hx - 88 * 1.6 - 30, 1.6
        A = ch3_build(cast.demeter('lower_infant', form='nurse'), nx, gr(nx) + 4, ns, 1, 30)
        B = ch3_build(cast.demeter('stand_over', form='nurse', expr='calm'), nx - 40, gr(nx) + 4, ns, 1, 30)
        Inf = ch3_prop(cast.infant, hx, hy - 30, s=3.0, ang=-0.04, layer=44)

        def dyn(u):
            its = an['dyn']['fire'](u, 1.0) + an['dyn']['lamp'](u)
            its += ch3_phases(u, [(-1, A), (t_hide, B)])
            if u >= t_hide:
                its += at_time(Inf, u)
                its += sets.fire_items(hx, hy - 4, u, s=1.2, k=0.7, L=50, tongues=5, glow=False, seed=8)
                its.append(ch3_glow(hx, hy - 60, 160, 0.6, L=51))
            return its
        S.dyn = dyn
        S.cam = drift(1.12, (930, 700), 1.4, (980, 780), S.dur)
        S.night = 0.72
    out.append(Shot(cut(30, 'By night'), d_fire, name='068 by night: in the heart of the fire', seed=330))

    # 069 She means to make him deathless and ageless, for ever: the child calm in the glow of the flames.
    def d_deathless(S):
        sk = S.sk
        sk.on(0).at(-100)
        sk.wash(np.array([(-200, -200), (2200, -200), (2200, 1300), (-200, 1300)]), DARK, 0.35)
        ring = ellpoly(960, 790, 560, 130, 50)
        sk.on(2)
        sk.occ(ring)
        sets.pen(sk, ell(960, 790, 560, 130), 3.0)
        sets.ln(sk, ell(960, 790, 470, 100), w=1.8, a=0.8)
        rng = np.random.default_rng(3)
        for k in range(22):
            a = 2 * math.pi * k / 22
            px, py = 960 + 515 * math.cos(a), 790 + 115 * math.sin(a)
            sk.add(ell(px, py, 34 + rng.uniform(-6, 6), 14, rng.uniform(0, 360)), w=1.4, a=0.7, dur=0.02)
        sets.wash(sk, ring, UMBERW, 0.35)
        sk.on(3)
        sets.wash(sk, ellpoly(960, 790, 460, 96, 40), FIRE, 0.4)
        sk.on(30).at(-100)
        cast.infant(sk, 960, 752, s=5.6, ang=-0.02, layer=30)
        t_d = S.t(w(30, 'deathless'))
        sk.on(6).at(t_d)
        cast.radiance(sk, 960, 700, r0=200, r1=640, n=30, s=1.0, a=0.6, layer=6, glow=0.5)

        def dyn(u):
            its = []
            for i, x in enumerate((660, 790, 1130, 1260)):
                its += cast.flame(u, x, 800, s=1.0, size=2.6, layer=20, light=0.0, seed=i, tongues=5)
            for i, x in enumerate((760, 1160)):
                its += cast.flame(u, x, 850, s=1.0, size=1.7, layer=40, light=0.0, seed=i + 5, tongues=3)
            its.append(ch3_glow(960, 720, 560, 0.75, L=8, ry=330))
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 600), 1.08, (960, 640), S.dur)
        S.night = 0.74
    out.append(Shot(cut(30, 'She means to make'), d_deathless, name='069 deathless and ageless', seed=331))

    # ------------------------------------------------------------------ p31
    def house_night_base(S):
        an = sets.set_house(S.sk, 'night', pre=True, layer=0)
        return an, an['ground'], an['hearth']

    # 070 One night Metaneira keeps watch and sees her son in the flames.
    def d_watch(S):
        sk = S.sk
        an, gr, (hx, hy) = house_night_base(S)
        nx = hx - 88 * 1.6 - 70
        ch3_static(sk, cast.demeter('stand_over', form='nurse', expr='calm'), nx, gr(nx) + 4, 1.6, 1, 30)
        Inf = ch3_prop(cast.infant, hx, hy - 30, s=3.0, ang=-0.04, layer=44)
        sk.items.extend(Inf)
        mx = an['door'][0]
        A = ch3_build(cast.matron('stand'), mx + 30, gr(mx) + 4, 1.6, -1, 60)

        def dyn(u):
            its = an['dyn']['fire'](u, 1.0) + an['dyn']['lamp'](u)
            its += sets.fire_items(hx, hy - 4, u, s=1.2, k=0.7, L=50, tongues=5, glow=False, seed=8)
            its += at_time(A, u)
            its.append(ch3_glow(mx - 20, 560, 220, 0.35, L=59))
            return its
        S.dyn = dyn
        S.cam = drift(1.05, (1100, 560), 1.12, (1240, 560), S.dur)
        S.night = 0.74
    out.append(Shot(ps(31) - 0.25, d_watch, name='070 Metaneira keeps watch', seed=332))

    # 070b ...and screams.
    def d_scream(S):
        sk = S.sk
        house_night_base(S)
        t_scr = S.t(w(31, 'and screams'))
        A = ch3_bust('metaneira', 1240, 1150, 1.3, -1, 40, t0=0.05, dur=0.8, expr='calm')
        B = ch3_bust('metaneira', 1240, 1150, 1.3, -1, 40, expr='fear')
        S.dyn = lambda u: [ch3_glow(1000, 620, 560, 0.75, L=12, ry=520)] + ch3_phases(u, [(0, A), (t_scr, B)])
        S.cam = lambda u: env(u, [(0, (1.0, 1160, 560)), (t_scr, (1.03, 1170, 560)), (t_scr + 0.4, (1.12, 1190, 560)),
                                  (S.dur, (1.15, 1190, 560))])
        S.night = 0.7
    out.append(Shot(cut(31, 'sees her son'), d_scream, name='070b sees her son, and screams', seed=333))

    # 071 The goddess, furious, takes the child from the fire and sets him on the ground.
    def d_sets_down(S):
        sk = S.sk
        an, gr, (hx, hy) = house_night_base(S)
        t_set = S.t(w(31, 'and sets him'))
        nx = hx - 88 * 1.6 - 30
        A = ch3_build(cast.demeter('lower_infant', form='nurse', expr='stern'), nx, gr(nx) + 4, 1.6, 1, 30)
        B = ch3_build(cast.demeter('stand_over', form='nurse', expr='stern'), nx - 60, gr(nx) + 4, 1.6, 1, 30)
        Inf = ch3_prop(cast.infant, nx + 120, gr(nx) + 50, s=3.0, ang=0.0, layer=44)
        mx = an['door'][0]
        ch3_static(sk, cast.matron('hands_to_face'), mx - 10, gr(mx) + 4, 1.6, -1, 60)

        def dyn(u):
            its = an['dyn']['fire'](u, 0.75) + an['dyn']['lamp'](u)
            its += ch3_phases(u, [(-1, A), (t_set, B + Inf)])
            return its
        S.dyn = dyn
        S.cam = drift(1.3, (900, 820), 1.12, (980, 600), S.dur)
        S.night = 0.72
    out.append(Shot(cut(31, 'The goddess, furious'), d_sets_down, name='071 she sets him on the ground', seed=334))

    # 072 Witless mortals, she says. Now he cannot escape death.
    def d_witless(S):
        sk = S.sk
        house_night_base(S)
        ch3_items_into(sk, ch3_bust('nurse', 760, 1170, 1.3, 1, 40, t0=0.05, dur=0.9, expr='stern'))
        S.dyn = lambda u: [ch3_glow(780, 640, 520, 0.7, L=12, ry=480)]
        S.cam = drift(1.0, (960, 560), 1.08, (900, 580), S.dur)
        S.night = 0.7
    out.append(Shot(cut(31, 'Witless mortals'), d_witless, name='072 witless mortals', seed=335))

    # ------------------------------------------------------------------ p32
    # 073 Then she drops the disguise: old age falls from her, line by line, and the goddess stands there.
    def d_reveal(S):
        sk = S.sk
        an, gr, (hx, hy) = house_night_base(S)
        nx, ns = 860, 1.6
        t0 = S.t(w(32, 'Old age falls'))
        t1 = t0 + 2.4
        A = ch3_build(cast.demeter('stand', form='nurse', expr='stern'), nx, gr(nx) + 4, ns, 1, 30)
        B = ch3_build(ch3_open_arms(expr='stern'), nx, gr(nx) + 4, ns, 1, 30)
        sk.items.extend(ch3_prop(cast.infant, hx - 20, gr(hx) + 60, s=3.0, layer=44))
        mx = an['door'][0]
        ch3_static(sk, cast.matron('hands_to_face'), mx - 10, gr(mx) + 4, 1.6, -1, 60)
        ytop = gr(nx) + 4 - 330 * ns
        ybot = gr(nx) + 14

        def dyn(u):
            its = an['dyn']['fire'](u, 0.5) + an['dyn']['lamp'](u)
            its += ch3_wipe(A, B, u, t0, t1, ytop, ybot, layer=80, up=True)
            k = ss((u - t0) / (t1 - t0 + 1.0))
            if k > 0:
                its.append(ch3_glow(nx + 20, gr(nx) - 250, 300, 0.7 * k, L=9, ry=420))
            return its
        S.dyn = dyn
        S.cam = drift(1.15, (980, 620), 1.24, (940, 600), S.dur)
        S.night = 0.72
    out.append(Shot(ps(32) - 0.25, d_reveal, name='073 she drops the disguise', seed=336))

    # 074 ...and the house fills with a brightness like lightning. I am Demeter, she says.
    def d_bright(S):
        sk = S.sk
        an, gr, (hx, hy) = house_night_base(S)
        nx, ns = 860, 1.6
        t_fl = S.t(w(32, 'brightness'))
        t_am = S.t(w(32, 'I am Demeter'))
        A = ch3_build(ch3_open_arms(expr='stern'), nx, gr(nx) + 4, ns, 1, 30)
        B = ch3_build(cast.demeter('speak', expr='stern', arm_n=_A((92, -186), 'open', wrist=-0.25)), nx, gr(nx) + 4, ns, 1, 30)
        sk.items.extend(ch3_prop(cast.infant, hx - 20, gr(hx) + 60, s=3.0, layer=44))
        mx = an['door'][0]
        ch3_static(sk, cast.matron('hands_to_face'), mx - 10, gr(mx) + 4, 1.6, -1, 60)
        ch3_static(sk, cast.girl('shield_eyes', role='daughter', variant=1), 1340, gr(1340) + 4, 1.6, -1, 70)
        cx, cy = nx + 20, gr(nx) - 300
        flash = lambda u: env(u, [(t_fl - 0.3, 0.0), (t_fl, 1.0), (t_fl + 0.5, 0.75), (S.dur, 0.6)])

        def dyn(u):
            k = flash(u)
            its = ch3_phases(u, [(-1, A), (t_am, B)])
            its += an['dyn']['fire'](u, 0.4)
            if k > 0:
                its += sets.rays_items(cx, cy, 160, 1100, u, n=30, k=k, L=8, a=0.5, w=1.4)
                its.append(('w', ellpoly(cx, cy, 700, 560, 30), GOLDW, 0.2 * k, 7))
            return its
        S.dyn = dyn
        S.cam = drift(1.0, (960, 540), 1.06, (940, 540), S.dur)
        S.night = lambda u: 0.72 * (1 - ss((u - t_fl + 0.3) / 0.35))
    out.append(Shot(cut(32, 'and the house fills'), d_bright, name='074 a brightness like lightning', seed=337))

    # 075 Build me a temple here, and I will teach you my rites: a ground plan ruled onto the bare hill.
    def d_plan(S):
        sk = S.sk
        an = sets.set_temple(sk, 'bare', t0=0.0, dur=2.4, layer=0)
        hxx, hyy = an['hill']
        t_pl = S.t(w(32, 'a temple here'))
        sk.on(20).at(t_pl)
        q = [(hxx - 190, hyy - 2), (hxx + 170, hyy - 12), (hxx + 200, hyy + 12), (hxx - 160, hyy + 24)]
        for a, b in zip(q, q[1:] + q[:1]):
            sk.add(seg(a, b), w=2.4, a=0.95, dur=0.45)
        q2 = [(hxx - 120, hyy + 2), (hxx + 110, hyy - 6), (hxx + 128, hyy + 10), (hxx - 100, hyy + 18)]
        for a, b in zip(q2, q2[1:] + q2[:1]):
            sk.add(seg(a, b), w=1.6, a=0.8, dur=0.3)
        for k in range(1, 6):
            f = k / 6
            p = (q[0][0] + (q[1][0] - q[0][0]) * f, q[0][1] + (q[1][1] - q[0][1]) * f)
            sk.add(ell(p[0], p[1] + 4, 3, 2), w=1.4, dur=0.05)
            p = (q[3][0] + (q[2][0] - q[3][0]) * f, q[3][1] + (q[2][1] - q[3][1]) * f)
            sk.add(ell(p[0], p[1] - 4, 3, 2), w=1.4, dur=0.05)
        S.cam = drift(1.15, (960, 820), 1.5, (hxx, hyy + 60), S.dur)
        S.night = 0.0
    out.append(Shot(cut(32, 'Build me a temple'), d_plan, name='075 build me a temple here', seed=338))

    # ------------------------------------------------------------------ p33
    # 076 A strange episode, left out of the popular version: embers, and his sister gathering the child up.
    def d_embers(S):
        sk = S.sk
        an, gr, (hx, hy) = house_night_base(S)
        t_up = S.t(w(33, 'leaves it out'))
        A = ch3_build(cast.girl('stand', role='daughter', variant=0, expr='down'), hx + 200, gr(hx) + 4, 1.6, -1, 40)
        B = ch3_build(cast.girl('hold_infant', role='daughter', variant=0), hx + 200, gr(hx) + 4, 1.6, -1, 40)
        Inf = ch3_prop(cast.infant, hx + 60, gr(hx) + 60, s=3.0, layer=44)
        S.dyn = lambda u: (an['dyn']['fire'](u, 0.2) + an['dyn']['smoke'](u, 0.5)
                           + ch3_phases(u, [(-1, A + Inf), (t_up, B)]))
        S.cam = drift(1.15, (1060, 700), 1.3, (1040, 760), S.dur)
        S.night = 0.76
    out.append(Shot(ps(33) - 0.25, d_embers, name='076 embers; the child gathered up', seed=339))

    # 077 Diptych: a goddess who has lost her child, arms empty; another woman holding her son.
    def d_diptych(S):
        sk = S.sk
        D = S.dur
        L_, R_ = (100, 90, 1620, 990), (1780, 90, 3300, 990)
        sk.on(0).at(-100)
        for (x0, y0, x1, y1), col, a in ((L_, DARK, 0.5), (R_, OCHRE, 0.32)):
            box = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
            sk.wash(box, col, a)
            sets.pen(sk, np.vstack([box, box[:1]]), 3.2)
            sets.ln(sk, np.array([(x0 + 14, y0 + 14), (x1 - 14, y0 + 14), (x1 - 14, y1 - 14), (x0 + 14, y1 - 14),
                                  (x0 + 14, y0 + 14)]), w=1.2, a=0.6)
        sk.on(1)
        sets.pen(sk, np.array([(L_[0], 820), (L_[2], 830)]), 2.6)
        sets.stars(sk, L_[0] + 60, L_[2] - 60, L_[1] + 60, 500, n=40, seed=7)
        sk.wash(np.array([(L_[0], 820), (L_[2], 830), (L_[2], L_[3]), (L_[0], L_[3])]), UMBERW, 0.4)
        sk.wash(np.array([(R_[0], 640), (R_[2], 640), (R_[2], 760), (R_[0], 760)]), TERRA, 0.35)
        sets.pen(sk, np.array([(R_[0], 640), (R_[2], 640)]), 2.0)
        sets.pen(sk, np.array([(R_[0], 820), (R_[2], 820)]), 2.6)
        sk.wash(ellpoly(2300, 860, 420, 200, 30), FIRE, 0.3)
        sets.pen(sk, ell(2300, 900, 170, 34), 2.4)
        sk.add(np.array([(R_[0] + 260, 820), (R_[0] + 260, R_[1])]), w=4.0)
        sk.add(np.array([(R_[0] + 300, 820), (R_[0] + 300, R_[1])]), w=2.0)
        sk.wash(np.array([(R_[0] + 260, 820), (R_[0] + 300, 820), (R_[0] + 300, R_[1]), (R_[0] + 260, R_[1])]), cast.WOOD, 0.5)
        sets.pen(sk, ridge_pts := np.array([(L_[0], 700), (400, 600), (700, 650), (1050, 560), (1400, 640), (L_[2], 610)]), 2.4)
        sk.wash(np.vstack([ridge_pts, [(L_[2], 830), (L_[0], 820)]]), DARK, 0.35)
        cr = sets.crescent(1360, 260, 40)
        sk.add(np.vstack([cr, cr[:1]]), w=2.0)
        sk.wash(cr, OCHRE, 0.4)
        ch3_static(sk, cast.demeter('stand', expr='down', arm_n=_A((46, -124), 'open', wrist=0.6),
                                    arm_f=_A((36, -122), 'open', wrist=0.6)), 860, 826, 2.2, 1, 20)
        ch3_static(sk, cast.matron('hold_infant'), 2540, 822, 2.2, -1, 40)
        S.dyn = lambda u: cast.flame(u, 2300, 900, s=1.0, size=1.3, layer=10, light=0.0, seed=3, tongues=4)
        S.cam = lambda u: (1.0, 860 + 1680 * ss((u - 1.5) / max(1.0, D - 3.0)), 540)
        S.night = 0.0
    out.append(Shot(cut(33, 'A goddess who has lost'), d_diptych, name='077 diptych: empty arms, the son held', seed=340))

    # 078 In this poem, even a goddess cannot.
    def d_cannot(S):
        sk = S.sk
        sets.set_night_road(sk, 'night', pre=True, layer=0)
        ch3_items_into(sk, ch3_bust('demeter', 820, 1190, 1.3, 1, 20, t0=0.05, dur=1.0, expr='down', angle='profile'))
        tx, ty = 1330, 480
        sk.on(12).at(-50)
        sk.add(seg((tx + 60, 1120), (tx, ty + 30)), w=6.0)
        sk.add(ell(tx + 2, ty + 34, 15, 6), w=2.4)
        S.dyn = lambda u: cast.flame(u, tx, ty + 30, s=1.5, layer=40, light=0.55, glow_r=200, seed=9)
        S.cam = drift(1.0, (960, 560), 1.07, (920, 570), S.dur)
        S.night = 0.72
    out.append(Shot(cut(33, 'In this poem'), d_cannot, name='078 even a goddess cannot', seed=341))

    # @@END
    for sh in out[1:]:
        sh.draw = _clamped(sh.draw, WIDE.get(sh.name[:4].strip(), (0, 1920)))
    return out

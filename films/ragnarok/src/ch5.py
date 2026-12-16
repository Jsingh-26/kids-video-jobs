"""Myths in Ink, film 2 (Ragnarok): CHAPTER V 'Three Tellings' (parts p51-p59).

The pause after the fire, where the sources split: the empty umber water; leaves of different books stitched edge to
edge; the history timeline (the Seeress's Prophecy, date uncertain, 'often placed c. 1000', against its earliest copy,
the Codex Regius, c. 1270); Snorri copying the poem into his larger book and filling its gaps; the card 'Only in
Snorri' lettered item by item on the words; the giant's hall (Vafthrudnismal) and Saxo's telling as carved stone; the
mighty-winter quote; the Irish Sea map; the Gosforth Cross whole, then its panels (the bound figure, the snake and the
bowl; the horn; the jaws) and the crucifixion, always on separate panels labelled with their faces (the Loki panel is
on the west face, the crucifixion on the east: they are never put on one face); the Kirk Andreas slab, face A, then
the slab turns over to face B; the four panels with question-marked names; the timeline once more, the stone marker
'some three centuries' before Snorri.

Light: the film is umber from p31 to p66, so the sea is umber night and the desk is lamp-lit umber; the cards, the
maps, the timeline and the carved stone use the plain paper light (stone a touch warm, night 0.05) so they read.

Helpers made here (the kit lacked them), all prefixed ch5_:
  ch5_w(TM, k, *phrases)          the first of several spellings found in part k (the voice text says 'Teer', 'Veedar')
  ch5_retime(sk, i0, i1, t0, dur) retime a slice of items to run from t0 over dur
  ch5_screen / ch5_overlay        screen-fixed lettering (captions that stay put while the camera moves)
  ch5_caption(ov, ...)            a caption on a small paper plate (an occluder), lettered fast and whole
  ch5_tl_base(sk, ...)            the history timeline as part 5 left it (bands, axis, Iceland, Snorri, Codex Regius)
  ch5_tl_seeress(sk, t)           the 'often placed c. 1000 (uncertain)' marker, named as the narration names it
                                  ('the Seeress's Prophecy', with 'Voluspa' under it); the kit's marker says only 'Voluspa'
  ch5_snorri_list(...)            the 'Only in Snorri' card timed row by row to the narration, with the narration's own
                                  five items (the kit's list ends 'Loki in the cave as Thokk'; the voice says 'most of
                                  Loki's guilt')
  ch5_quill_dyn(...)              a goose quill that moves along the line it is writing
  ch5_turn_dyn(...)               a slab turning over about its vertical axis (face A narrows to its edge, face B opens)
"""
import math
import numpy as np
import ink2
import cards as C
import sets as St
import stone as SN
import myth
from myth import Shot, env, drift, predrawn
from ink2 import Sketch, seg, poly, ell, ellpoly, smooth, quad, at_time, W, H, GLOW
from pal import OCHRE, UMBERW, STONE, IRON, EMBER, CREAMW

STONE_NIGHT = 0.05     # carved stone, cards, maps: the plain paper light (a breath of warmth)
DESK_NIGHT = 0.42      # the desk, lamp-lit, in the umber of the burned world
SEA_NIGHT = 0.7        # the empty water after the fire (the set suggests 0.78: a shade lighter so it reads)


# =================================================================== small tools
def ch5_w(TM, k, *phrases, end=False):
    """film time of the first of `phrases` found in part k (start of its first word, or end of its last: end=True)"""
    for p in phrases:
        try:
            return TM.we(k, p) if end else TM.w(k, p)
        except KeyError:
            continue
    raise KeyError(f'none of {phrases} in p{k}')


def ch5_retime(sk, i0, i1, t0, dur):
    """retime items i0..i1 (a slice) to run from t0 over dur (start times follow; durations shrink, never grow)"""
    S = sk.items[i0:i1]
    if not S:
        return
    a = min(it[-2] for it in S)
    b = max(it[-2] + it[-1] for it in S)
    k = dur / max(1e-6, b - a)
    sk.items[i0:i1] = [it[:-2] + (t0 + (it[-2] - a) * k, it[-1] * min(1.0, k)) for it in S]


def ch5_cam(keys):
    def f(u):
        return env(u, keys)
    return f


def ch5_dyns(*fns):
    fns = [f for f in fns if f is not None]

    def f(u):
        res = []
        for g in fns:
            res += list(g(u))
        return res
    return f


def ch5_screen(items, cam, a=1.0):
    """dynamic items laid out for the frame at cam (1, 960, 540) -> world items that land on the same screen spot
    under camera cam (strokes and lettering scaled by 1/zoom)."""
    z, cx, cy = cam

    def T(P):
        return (np.asarray(P, float) - (W / 2, H / 2)) / z + (cx, cy)
    res = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            res.append((k, T(it[1]), it[2] / z, it[3] * a, it[4]))
        elif k in ('k', 'q', 'f'):
            res.append((k, T(it[1]), it[2] * a, it[3]))
        elif k == 'w':
            res.append(('w', T(it[1]), it[2], it[3] * a, it[4]))
        elif k == 't':
            p = dict(it[1])
            x, y = T([(p['x'], p['y'])])[0]
            p['x'], p['y'] = float(x), float(y)
            p['size'] = float(math.ceil(p['size'] / z))
            p['track'] = p.get('track', 0) / z
            res.append(('t', p, it[2] * a, it[3], it[4]))
    return res


def ch5_overlay(ov, cam_fn):
    """S.dyn piece: the overlay Sketch ov (lettered at shot time, screen layout) kept fixed on screen"""
    def f(u):
        its = at_time(ov.items, u)
        if not its:
            return []
        cam = cam_fn(u) if callable(cam_fn) else cam_fn
        return ch5_screen(its, cam)
    return f


def ch5_caption(ov, txt, t, x=110, y=990, sub=None, t_sub=None, size=40, plate=True, layer=90):
    """a lower-third caption in screen layout on the overlay sketch: a small paper plate (an occluder with a fine
    ink edge) so it reads over stone, then a short rule and the words, lettered fast and whole. sub: a second, smaller
    italic line, lettered at t_sub (default with the first)."""
    ov.on(layer)
    wq = C.tw(txt, size, 'serif_i')
    ss = max(C.SUB_MIN, size * 0.72)
    if sub:
        wq = max(wq, C.tw(sub, ss, 'serif_i'))
    y0 = y - size * 1.35
    y1 = y + size * 0.55 + (size * 1.08 if sub else 0)
    if plate:
        ov.at(t - 0.05)
        R = np.array([(x - 26, y0), (x + wq + 26, y0), (x + wq + 26, y1), (x - 26, y1)], float)
        ov.occ(R, dur=0.25)
        ov.add(np.vstack([R, R[:1]]), w=1.0, a=0.45, wob=0.15, dur=0.2)
    ov.at(t)
    C.caption(ov, txt, x, y, size=size, t0=t, dur=0.3, safe=False)
    if sub:
        ov.at(t if t_sub is None else t_sub)
        C._text(ov, sub, x, y + size * 1.08, size=ss, font='serif_i', anchor='lm', a=0.85)
    return dict(box=(x - 26, y0, x + wq + 26, y1))


def ch5_plain_label(sk, txt, x, y, t, size=40, a=0.85, font='serif_i', anchor='mm'):
    sk.at(t)
    C._text(sk, txt, x, y, size=size, font=font, anchor=anchor, a=a)


# =================================================================== the timeline
TY = C.TL_Y


def ch5_tl_base(sk, snorri=True, seeress=False, x0=None, x1=None):
    """the history timeline as part 5 left it, fully drawn at the shot's first frame: the runestone bands, the axis,
    Iceland adopts Christianity, Snorri, Codex Regius (seeress=True: also the 'c. 1000 (uncertain)' marker of p52)"""
    i0 = len(sk.items)
    a = C.TL_X0 if x0 is None else x0
    b = C.TL_X1 if x1 is None else x1
    C._tl_bands(sk, a - 160, b + 160, 0.0, 1.0)
    C.tl_line(sk, a, b, 0.0, 1.0)
    C.tl_mark(sk, 'iceland', 0.0, 0.5)
    if snorri:
        C.tl_mark(sk, 'snorri', 0.0, 0.5)
    C.tl_mark(sk, 'codex', 0.0, 0.5)
    if seeress:
        ch5_tl_seeress(sk, 0.0, 0.5)
    predrawn(sk, i0)


def ch5_tl_seeress(sk, t, dur=1.4, y=TY):
    """the soft bracket with its question mark at the year 1000, lettered as the narration names the poem"""
    T0 = sk.at(t).t
    i0 = len(sk.items)
    x = C._tl_cx('voluspa')
    C._tl_glyph(sk, 'soft', x, y)
    y1 = y - 118
    sk.add(seg((x, y - 104), (x, y1)), w=1.2, a=0.7)
    C._text(sk, 'The Seeress’s Prophecy', x, y1 - 34 - 46 * 2, size=44, font='serif')
    C._text(sk, 'Voluspa', x, y1 - 34 - 46, size=C.SUB_MIN + 4, font='serif_i', a=0.9)
    C._text(sk, 'often placed c. 1000 (uncertain)', x, y1 - 34, size=C.SUB_MIN + 4, font='serif_i', a=0.9)
    C._fit(sk, i0, T0, dur, stretch=False)
    return x


# =================================================================== moving things
def ch5_items_of(build):
    """build(sk) on a fresh sketch; its items as dynamic items, fully drawn"""
    sk = Sketch(5)
    build(sk)
    return at_time(sk.items, 1e9)


def ch5_shift_items(items, dx, dy, sx=1.0, cx=0.0):
    """translate dynamic items by (dx, dy); sx squeezes x about cx first (a slab turning)"""
    res = []
    off = np.array([dx, dy])

    def T(P):
        P = np.asarray(P, float).copy()
        if sx != 1.0:
            P[:, 0] = cx + (P[:, 0] - cx) * sx
        return P + off
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            res.append((k, T(it[1]), it[2], it[3], it[4]))
        elif k in ('k', 'q', 'f'):
            res.append((k, T(it[1]), it[2], it[3]))
        elif k == 'w':
            res.append(('w', T(it[1]), it[2], it[3], it[4]))
        elif k == 't':
            p = dict(it[1])
            p['x'] = cx + (p['x'] - cx) * sx + dx
            p['y'] += dy
            res.append(('t', p, it[2], it[3], it[4]))
    return res


def ch5_quill_dyn(path_fn, s=1.0, ang=-0.85, layer=30):
    """a goose quill whose nib follows path_fn(u) -> (x, y) or None (hidden)"""
    def b(sk):
        sk.on(layer)
        St.set_desk_quill(sk, 0.0, 0.0, s=s, ang=ang)
    Q = ch5_items_of(b)

    def f(u):
        p = path_fn(u)
        if p is None:
            return []
        return ch5_shift_items(Q, p[0], p[1])
    return f


def ch5_turn_dyn(A, B, cx, t0, t_mid, t1, edge_rect, half_w, layer=40):
    """the slab turns over about the vertical line x = cx: until t0 face A (items A, dynamic, fully drawn); from t0 to
    t_mid face A narrows to its edge; from t_mid to t1 face B opens out; after t1 face B. While it is narrow the
    slab's thickness shows as a stone band along its leading side (edge_rect = (y0, y1); half_w = half the slab's
    width)."""
    def edge(k, side):
        w = 34 * math.sqrt(max(0.0, 1 - k * k))
        if w < 2:
            return []
        y0, y1 = edge_rect
        xe = cx + side * half_w * k
        xa, xb = (xe, xe + w) if side > 0 else (xe - w, xe)
        R = np.array([(xa, y0 + 30), (xb, y0 + 10), (xb, y1), (xa, y1)], float)
        return [('f', R, 1.0, layer), ('w', R, tuple(IRON), 0.55, layer + 0.1),
                ('s', np.vstack([R, R[:1]]), 2.0, 0.9, layer + 0.2)]

    def f(u):
        if u < t0:
            return A
        if u < t_mid:
            k = math.cos(0.5 * math.pi * (u - t0) / (t_mid - t0))
            return ch5_shift_items(A, 0, 0, sx=max(0.02, k), cx=cx) + edge(k, 1)
        if u < t1:
            k = math.sin(0.5 * math.pi * (u - t_mid) / (t1 - t_mid))
            return ch5_shift_items(B, 0, 0, sx=max(0.02, k), cx=cx) + edge(k, -1)
        return B
    return f


# =================================================================== the shots
def shots(TM):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe
    out = [C.chapter_shot(TM.card_start(51), None, 'V', 'Three Tellings')]

    # ------------------------------------------------------------- p51: the empty water after the fire
    t_because = ch5_w(TM, 51, 'because the story so far') - 0.25

    def s105(S):
        sk = S.sk
        an = St.set_sea(sk, 'dark', pre=True, layer=0, seed=311)
        hor = an['horizon']
        swell = an['dyn'].get('swell')
        rng = np.random.default_rng(51)
        wisps = [(rng.uniform(560, 1380), rng.uniform(0, 0.55), rng.uniform(60, 120)) for _ in range(7)]
        D = S.dur

        def steam(u):
            res = []
            # the last of the fire: a low ochre-umber glow along the horizon, going out
            k = max(0.0, 1.0 - u / (D * 0.85))
            if k > 0.01:
                res.append(('w', ellpoly(960, hor - 4, 520, 26, 30), tuple(EMBER), 0.22 * k, 8.5))
                res.append(('w', ellpoly(960, hor - 10, 380, 60, 30), GLOW, 0.18 * k, 8.4))
            # steam rising off the water where the land went down, thinning and fading
            for x, ph, r in wisps:
                for j in range(2):
                    q = (u / D * 0.9 + ph + j * 0.5) % 1.0
                    a = 0.2 * math.sin(math.pi * q) * (0.4 + 0.6 * k)
                    if a < 0.01:
                        continue
                    yy = hor - 30 - q * 200
                    xx = x + 30 * math.sin(q * 3 + ph * 7)
                    res.append(('w', SN.ellp(xx, yy, r * 0.22 * (0.7 + q), r * 0.9 * (0.6 + 0.6 * q), 18,
                                             ang=0.25 * math.sin(ph * 9 + q)), GLOW, a, 8.6))
            return res
        S.dyn = ch5_dyns(swell, steam)
        S.cam = drift(1.0, (960, 540), 1.08, (960, hor + 20), S.dur)
        S.night = SEA_NIGHT
    out.append(Shot(TM.card_end(51), s105, name='105 the empty water after the fire', seed=105))

    # ------------------------------------------------------------- p51: the stitched leaves
    def s106(S):
        sk = S.sk
        t_st = S.t(ch5_w(TM, 51, 'stitched', end=True))
        t_seam = S.t(ch5_w(TM, 51, 'the seams show'))
        an = St.set_desk(sk, 'stitched', t0=0.0, dur=max(2.5, t_st + 0.5), layer=0, seed=331)
        seams = an['stitched']['seams']
        # the lamp
        sk.on(9)
        sk.at(0.0)
        sk.glow(ellpoly(960, 540, 900, 430, 40), a=0.75, dur=0.8)
        sk.glow(ellpoly(960, 530, 640, 300, 40), a=0.6, dur=0.8)
        sx, sy0, sy1 = seams[len(seams) // 2]
        S.cam = ch5_cam([(0.0, (1.18, 700, 540)), (max(1.0, t_seam - 2.5), (1.05, 1060, 540)),
                         (t_seam + 0.4, (1.7, sx, (sy0 + sy1) / 2)), (S.dur, (1.78, sx, (sy0 + sy1) / 2 + 8))])
        S.night = DESK_NIGHT
    out.append(Shot(t_because, s106, name='106 leaves of different books stitched together', seed=106))

    # ------------------------------------------------------------- p52: the timeline returns
    def s107(S):
        sk = S.sk
        sk.on(0)
        ch5_tl_base(sk)
        t_1000 = S.t(ch5_w(TM, 52, 'around the year one thousand'))
        t_chr = S.t(ch5_w(TM, 52, 'the first Christian one'))
        t_but = S.t(ch5_w(TM, 52, 'but its earliest copy'))
        t_1270 = S.t(ch5_w(TM, 52, 'twelve seventy'))
        xs = ch5_tl_seeress(sk, t_1000 - 0.3, 1.3)
        xi = C._tl_cx('iceland')
        xc = C._tl_cx('codex')
        sk.on(2)
        sk.at(t_chr)
        sk.add(ell(xi, TY + 48, 34, 34, 200, 18), w=1.8, a=0.85, wob=0.3, dur=0.45)
        sk.at(t_1270 - 0.1)
        sk.add(ell(xc, TY - 48, 44, 44, 210, 20), w=1.9, a=0.9, wob=0.3, dur=0.45)
        C._text(sk, 'the earliest copy', xc, TY + 70 + 32 + 46 + 56, size=40, font='serif_i', a=0.85)
        S.cam = ch5_cam([(0.0, (0.86, 2250, 540)), (max(0.8, t_1000 - 2.2), (1.06, 1350, 520)),
                         (t_chr + 1.2, (1.08, 1370, 545)), (t_but + 0.2, (1.07, 1380, 545)),
                         (t_1270 + 0.6, (0.86, 2030, 560)), (S.dur, (0.88, 2050, 560))])
        S.night = 0.0
    out.append(Shot(ps(52) - 0.25, s107, name='107 the timeline: c. 1000 (uncertain), copied c. 1270', seed=107))

    # ------------------------------------------------------------- p53: Snorri copies and fills the gaps
    t_some = ch5_w(TM, 53, 'and some of the best-known') - 0.25

    def s109(S):
        sk = S.sk
        t_gaps = S.t(ch5_w(TM, 53, 'filling its gaps'))
        R = St._Run(sk, 0.0, False, 0, None, 1.6, False, 331, False)
        R.L(2)
        vs = 1.15
        vx, vy = 1920 * 0.63, 560
        vol = St.set_desk_volume(sk, vx, vy, s=vs, open=True, written=30)
        R.L(4)
        St.set_desk_codex(sk, 1920 * 0.2, 640, s=0.85, open=True)
        R.finish({})
        # the right page's second column: rows 4.. are written now, on the words
        pw, ph, lh = 360 * vs, 480 * vs, 15 * vs
        bx0, bx1 = vx + 40 * vs, vx + pw - 40 * vs
        by0 = vy - ph / 2 + 44 * vs
        cw = (bx1 - bx0 - 24 * vs) / 2
        cx0 = bx0 + cw + 24 * vs
        rng = np.random.default_rng(53)
        rows = list(range(4, 16))
        ta, tb = 1.7, S.dur - 0.4
        per = (tb - ta) / len(rows)
        sk.on(4.6)
        for j, r in enumerate(rows):
            i0 = len(sk.items)
            sk.at(0.0)
            St._script(sk, cx0, by0 + r * lh, cx0 + cw, 1, lh, rng, amp=1.7 * vs, per=4.8 * vs, w=1.0)
            ch5_retime(sk, i0, len(sk.items), ta + j * per, per * 0.92)

        def nib(u):
            if u < ta - 0.6:
                return None
            if u < ta:
                k = (u - (ta - 0.6)) / 0.6
                return (cx0 - 40 + 40 * k, by0 + 3 * lh - 60 * (1 - k))
            j = min(len(rows) - 1, int((u - ta) / per))
            f = min(1.0, ((u - ta) - j * per) / (per * 0.92))
            return (cx0 + cw * f, by0 + rows[j] * lh + 1.5 * math.sin(u * 22))
        sk.on(0)
        ov = Sketch(9)
        ch5_caption(ov, 'Snorri Sturluson, Edda, c. 1220', 0.5, x=110, y=150)
        sk.on(8)
        sk.at(0.0)
        sk.glow(ellpoly(960, 560, 980, 440, 40), a=0.75, dur=0.6)
        sk.glow(ellpoly(cx0 + cw / 2, by0 + 8 * lh, 420, 300, 30), a=0.5, dur=0.6)
        S.cam = drift(1.0, (960, 560), 1.32, (cx0 + cw * 0.2, by0 + 10 * lh), S.dur)
        S.dyn = ch5_dyns(ch5_quill_dyn(nib, s=0.9, layer=30), ch5_overlay(ov, S.cam))
        S.night = DESK_NIGHT
    out.append(Shot(ps(53) - 0.25, s109, name='109 Snorri copies the poem and fills its gaps', seed=109))

    # ------------------------------------------------------------- p53: only in Snorri
    def s110(S):
        sk = S.sk
        sk.on(0)
        C.runestone_band(sk, C.CARD_RECT, 0.0, 1.2)
        sk.at(0.6)
        C.label(sk, 'Only in Snorri', 960, 190, size=50)
        C.accent_rule(sk, 960, 246, w=110, t0=0.9, dur=0.3)
        items = [(('Tyr against Garm', 'Teer against Garm'), 'Tyr against Garm'),
                 (('Heimdall against Loki',), 'Heimdall against Loki'),
                 (("the dead men's nails",), 'the dead men’s nails (Naglfar)'),
                 (('the shoe',), 'Vidar’s shoe'),
                 (("most of Loki's guilt",), 'most of Loki’s guilt')]
        for k, (ph, txt) in enumerate(items):
            t = S.t(ch5_w(TM, 53, *ph))
            y = 350 + k * 112
            sk.at(t - 0.05)
            sk.add(seg((600, y + 4), (634, y + 4)), w=2.2, dur=0.08)
            C._text(sk, txt, 662, y, size=60, font='serif_i', anchor='lm', dur=0.3)
        sk.at(0.4)
        C._text(sk, 'Snorri’s Edda, Gylfaginning 49–51', 1780, 925, size=36, font='serif_i', anchor='rm', a=0.85)
        S.cam = drift(1.03, (960, 500), 1.06, (960, 575), S.dur)
        S.night = 0.0
    out.append(Shot(t_some, s110, name='110 only in Snorri', seed=110))

    # ------------------------------------------------------------- p54: the giant's hall in stone
    t_winter = ch5_w(TM, 54, 'the great winter') - 0.25

    def s111(S):
        sk = S.sk
        sk.on(0)
        SN.giants_hall(sk, 960, 490, s=1.0, t0=0.1, dur=3.6, stake=True)
        ov = Sketch(11)
        ch5_caption(ov, 'Vafthrudnismal, ‘the Lay of Vafthrudnir’', S.t(ch5_w(TM, 54, 'the Lay of')) - 0.1,
                    x=110, y=1000)
        S.cam = drift(1.14, (830, 520), 1.2, (1090, 505), S.dur)
        S.dyn = ch5_overlay(ov, S.cam)
        S.night = STONE_NIGHT
    out.append(Shot(ps(54) - 0.25, s111, name="111 the giant's hall, cut in stone", seed=111))

    # ------------------------------------------------------------- p54: the mighty winter (quote)
    def s112(S):
        sk = S.sk
        sk.on(0)
        q = C.quote_from_plan(sk, '112', t0=0.0, dur=3.6, highlight='mighty winter')
        ly = q['lines'][-1][1] + 120
        sk.at(3.0)
        C._text(sk, 'the great winter: Fimbulvetr', 960, ly, size=42, font='serif_i', a=0.8)
        S.cam = drift(1.0, (960, 540), 1.045, (960, 530), S.dur)
        S.night = 0.0
    out.append(Shot(t_winter, s112, name='112 quote: the mighty winter (Vafthrudnismal 44)', seed=112))

    # ------------------------------------------------------------- p55: Saxo's telling in stone
    def s113(S):
        sk = S.sk
        sk.on(0)
        PX, PY, PSX = 960, 460, 0.95
        an = SN.saxo_panel(sk, PX, PY, s=PSX, t0=0.1, dur=3.8)
        x0, y0, x1, y1 = an['rect']
        t_saxo = S.t(ch5_w(TM, 55, 'Saxo'))
        t_riv = S.t(ch5_w(TM, 55, 'two rivals'))
        t_wom = S.t(ch5_w(TM, 55, 'the same woman'))
        t_sw = S.t(ch5_w(TM, 55, 'a magic sword'))
        t_mis = S.t(ch5_w(TM, 55, 'no mistletoe'))
        t_lok = S.t(ch5_w(TM, 55, 'no Loki'))
        sk.on(3)
        ly = y1 + 46
        ch5_plain_label(sk, 'Hotherus', PX - 300 * PSX, ly, t_riv)
        ch5_plain_label(sk, 'Balderus', PX + 300 * PSX, ly, t_riv + 0.35)
        ch5_plain_label(sk, 'Nanna', PX, ly, t_wom)
        # the sword: the left man's raised blade (saxo_panel: hand at (x - 170 s, fl - 330 s), tip 230 s above it)
        fl = y1 - 70 * PSX
        tip = (PX - 130 * PSX, fl - 560 * PSX)
        sk.at(t_sw)
        C.margin_note(sk, 'a magic sword', tip[0] - 70, y0 - 40, size=42, point=(tip[0] - 2, tip[1] - 8),
                      halo=True, anchor='rm')
        xr = 1810
        w2 = C.tw('no Loki', 42, 'serif_i')
        sk.at(t_mis)
        C._text(sk, 'no mistletoe,', xr - w2 - 14, 995, size=42, font='serif_i', anchor='rm', a=0.9)
        sk.at(t_lok)
        C._text(sk, 'no Loki', xr, 995, size=42, font='serif_i', anchor='rm', a=0.9)
        ov = Sketch(13)
        ch5_caption(ov, 'Saxo Grammaticus, Gesta Danorum', t_saxo - 0.1, x=110, y=975, sub='Denmark, c. 1200')
        S.cam = ch5_cam([(0.0, (1.3, 760, 470)), (max(1.0, t_riv - 0.8), (1.0, 960, 540)),
                         (S.dur, (1.02, 960, 540))])
        S.dyn = ch5_overlay(ov, S.cam)
        S.night = STONE_NIGHT
    out.append(Shot(ps(55) - 0.25, s113, name="113 Saxo's telling, cut in stone", seed=113))

    # ------------------------------------------------------------- p56: the Irish Sea
    t_stands = ch5_w(TM, 56, 'stands a sandstone cross') - 0.25

    def s115(S):
        sk = S.sk
        sk.on(0)
        t_g = S.t(ch5_w(TM, 56, 'at Gosforth'))
        t_c = S.t(ch5_w(TM, 56, 'Cumbria'))
        m = C.map_card(sk, 'irish', t0=0.05, dur=min(6.5, max(3.0, t_g - 0.6)),
                       labels=('ireland', 'scotland', 'england', 'irishsea'), dots=())
        gx, gy = m['pts']['gosforth']
        cx_, cy_ = m['pts']['cumbria']
        sk.on(3)
        sk.at(t_g)
        C._dot(sk, gx, gy, r=7)
        sk.add(ell(gx, gy, 24, 24, 200, 16), w=2.0, a=0.95, wob=0.3, dur=0.3)
        C._mlabel(sk, 'Gosforth', gx + 34, gy + 6, size=44, caps=True, anchor='lm', safe=(1.0, 960, 540))
        sk.at(t_c)
        C._mlabel(sk, 'Cumbria', cx_ + 60, cy_ - 70, size=40, caps=True, anchor='mm', a=0.85,
                  safe=(1.0, 960, 540))
        zc = (gx + 120, gy - 20)
        S.cam = ch5_cam([(0.0, (1.0, 960, 540)), (max(1.0, t_g - 2.5), (1.08, 1020, 520)),
                         (t_g + 0.8, (1.45, zc[0], zc[1])), (S.dur, (1.52, zc[0], zc[1]))])
        S.night = 0.0
    out.append(Shot(ps(56) - 0.25, s115, name='115 the Irish Sea: Gosforth, Cumbria', seed=115))

    # ------------------------------------------------------------- p56: the cross, whole
    def s116(S):
        sk = S.sk
        sk.on(0)
        an = SN.gosforth_cross(sk, x=820, y_base=1000, s=1.0, t0=0.0, dur=2.6, face='west', figure=True)
        top, base = an['top'], an['base']
        t_m = S.t(ch5_w(TM, 56, 'four metres'))
        t_c = S.t(ch5_w(TM, 56, 'carved between'))
        ov = Sketch(16)
        ov.on(90)
        ch5_caption(ov, 'The Gosforth Cross', 0.4, x=1180, y=820, sub='red sandstone, 4.4 m', t_sub=t_m)
        ov.at(t_c + 0.4)
        C._text(ov, 'c. 920–950', 1180, 820 + 40 * 1.08 + 50, size=C.SUB_MIN + 2, font='serif_i', anchor='lm', a=0.85)
        bx, by = (base[0], base[1]) if isinstance(base, tuple) else (820, 1000)
        tx, ty = (top[0], top[1]) if isinstance(top, tuple) else (820, 160)
        t_up = max(t_m + 1.0, t_c + 0.3)
        S.cam = ch5_cam([(0.0, (1.45, bx + 90, by - 250)), (1.5, (1.45, bx + 90, by - 260)),
                         (t_up, (1.45, tx + 90, ty + 250)), (t_up + 0.6, (1.42, tx + 90, ty + 255)),
                         (S.dur, (1.0, 960, 560))])
        S.dyn = ch5_overlay(ov, S.cam)
        S.night = STONE_NIGHT
    out.append(Shot(t_stands, s116, name='116 the Gosforth Cross, whole', seed=116))

    # ------------------------------------------------------------- p57: bound figure, snake, bowl
    t_horn = ch5_w(TM, 57, 'a man holds a horn') - 0.25
    t_same = ch5_w(TM, 57, 'and on the same cross') - 0.25
    PS = 1.05                       # panel scale: 630 x 903

    def s117(S):
        sk = S.sk
        sk.on(0)
        SN.gosforth_panel(sk, 'loki', 960, 540, s=PS, t0=0.05, dur=2.4)
        t_sn = S.t(ch5_w(TM, 57, 'beneath a snake'))
        t_wo = S.t(ch5_w(TM, 57, 'while a woman'))
        t_bo = S.t(ch5_w(TM, 57, 'a bowl'))
        ov = Sketch(17)
        ch5_caption(ov, 'Gosforth Cross, west face', 0.6, x=110, y=975, sub='usually read as Loki and Sigyn?',
                    t_sub=t_wo + 0.4)
        # gosforth_parts('loki'): the bound figure along the foot, the snake upper right, the kneeling woman with
        # her bowl at the left
        S.cam = ch5_cam([(0.0, (1.0, 960, 560)), (2.0, (1.45, 1010, 800)), (max(2.6, t_sn - 0.2), (1.45, 1010, 790)),
                         (t_sn + 0.9, (1.5, 1080, 420)), (t_wo + 0.3, (1.5, 1060, 470)),
                         (t_bo + 0.8, (1.62, 900, 560)), (S.dur, (1.66, 900, 565))])
        S.dyn = ch5_overlay(ov, S.cam)
        S.night = STONE_NIGHT
    out.append(Shot(ps(57) - 0.25, s117, name='117 Gosforth: a bound figure, a snake, a woman with a bowl', seed=117))

    # ------------------------------------------------------------- p57: horn (west face) and jaws (east face)
    ps2 = 0.9                       # 540 x 774 each

    def s118(S):
        sk = S.sk
        t_ho = S.t(ch5_w(TM, 57, 'a man holds a horn'))
        t_ja = S.t(ch5_w(TM, 57, 'and another forces'))
        xa, xb, yc = 610, 1310, 470
        sk.on(0)
        SN.gosforth_panel(sk, 'heimdall', xa, yc, s=ps2, t0=0.0, dur=min(1.8, max(0.8, t_ja - 0.6)))
        sk.on(2)
        SN.gosforth_panel(sk, 'vidar', xb, yc, s=ps2, t0=max(0.3, t_ja - 0.3), dur=1.6)
        yl = yc + 774 / 2 + 46
        sk.on(4)
        ch5_plain_label(sk, 'west face', xa, yl, 0.4, size=40, a=0.9)
        ch5_plain_label(sk, 'usually read as Heimdall?', xa, yl + 52, max(0.6, t_ho + 0.5), size=38, a=0.7)
        ch5_plain_label(sk, 'east face', xb, yl, t_ja + 0.3, size=40, a=0.9)
        ch5_plain_label(sk, 'usually read as Vidar?', xb, yl + 52, t_ja + 0.9, size=38, a=0.7)
        S.cam = ch5_cam([(0.0, (1.0, 900, 545)), (S.dur, (1.03, 1000, 540))])
        S.night = STONE_NIGHT
    out.append(Shot(t_horn, s118, name='118 Gosforth: the horn (west) and the jaws (east)', seed=118))

    # ------------------------------------------------------------- p57: the same cross, two faces
    def s119(S):
        sk = S.sk
        t_cr = S.t(ch5_w(TM, 57, 'a crucifixion'))
        xa, xb, yc = 610, 1310, 470
        sk.on(0)
        i0 = len(sk.items)
        SN.gosforth_panel(sk, 'loki', xa, yc, s=ps2, t0=0.0, dur=0.5)
        sk.on(4)
        yl = yc + 774 / 2 + 46
        ch5_plain_label(sk, 'west face', xa, yl, 0.0, size=40, a=0.9)
        ch5_plain_label(sk, 'usually read as Loki and Sigyn?', xa, yl + 52, 0.0, size=38, a=0.7)
        predrawn(sk, i0)
        sk.on(2)
        SN.gosforth_panel(sk, 'crucifixion', xb, yc, s=ps2, t0=0.25, dur=max(1.2, min(2.2, t_cr - 0.1)))
        sk.on(4)
        ch5_plain_label(sk, 'east face', xb, yl, 0.4, size=40, a=0.9)
        ch5_plain_label(sk, 'the Crucifixion', xb, yl + 52, t_cr + 0.2, size=38, a=0.8)
        S.cam = ch5_cam([(0.0, (1.06, 820, 540)), (S.dur, (1.0, 960, 545))])
        S.night = STONE_NIGHT
    out.append(Shot(t_same, s119, name='119 the same cross: west face and east face', seed=119))

    # ------------------------------------------------------------- p58: Kirk Andreas, face A
    t_other = ch5_w(TM, 58, 'and on its other face') - 0.25
    KX, KY, KS = 960, 560, 1.0

    def s120(S):
        sk = S.sk
        sk.on(0)
        an = SN.kirk_andreas(sk, 'A', KX, KY, s=KS, t0=0.05, dur=2.6)
        t_man = S.t(ch5_w(TM, 58, 'a man with a spear'))
        t_bi = S.t(ch5_w(TM, 58, 'a bird'))
        t_ft = S.t(ch5_w(TM, 58, 'his foot'))
        t_im = S.t(ch5_w(TM, 58, 'Isle of Man'))
        bx, by = an['bird']
        fx, fy = an['foot']
        ov = Sketch(20)
        ch5_caption(ov, 'Kirk Andreas, Isle of Man (‘Thorwald’s Cross’)', t_im, x=110, y=975,
                    sub='10th or 11th century', t_sub=t_im + 0.6)
        S.cam = ch5_cam([(0.0, (0.98, 960, 560)), (max(2.8, t_man - 0.4), (1.0, 980, 560)),
                         (t_man + 0.9, (1.45, bx - 60, by + 160)), (t_bi + 0.8, (1.85, bx - 20, by + 60)),
                         (t_ft + 1.0, (1.6, fx, fy - 40)), (S.dur, (1.68, fx, fy - 30))])
        S.dyn = ch5_overlay(ov, S.cam)
        S.night = STONE_NIGHT
    out.append(Shot(ps(58) - 0.25, s120, name='120 Kirk Andreas, face A: spear, bird, foot in the wolf', seed=120))

    # ------------------------------------------------------------- p58: the slab turns: face B
    def s121(S):
        t_cb = S.t(ch5_w(TM, 58, 'cross and book'))
        t_se = S.t(ch5_w(TM, 58, 'treading on a serpent'))
        holder = {}

        def bA(sk):
            sk.on(40)
            holder['A'] = SN.kirk_andreas(sk, 'A', KX, KY, s=KS, t0=0.0, dur=1.0)

        def bB(sk):
            sk.on(40)
            holder['B'] = SN.kirk_andreas(sk, 'B', KX, KY, s=KS, t0=0.0, dur=1.0)
        A = ch5_items_of(bA)
        B = ch5_items_of(bB)
        r = holder['A']['rect']
        S.dyn = ch5_turn_dyn(A, B, KX, 0.15, 0.75, 1.4, (r[1] + 60, r[3]), (r[2] - r[0]) / 2, layer=46)
        fB = holder['B']['foot']
        sxB = holder['B']['shaft_x']
        S.cam = ch5_cam([(0.0, (0.98, 960, 560)), (1.4, (0.98, 960, 560)), (max(1.8, t_cb - 0.3), (1.05, 930, 520)),
                         (t_cb + 1.0, (1.3, (fB[0] + sxB) / 2 - 40, 470)),
                         (t_se + 0.9, (1.35, fB[0] - 30, r[3] - 230)), (S.dur, (1.38, fB[0] - 30, r[3] - 225))])
        S.night = STONE_NIGHT
    out.append(Shot(t_other, s121, name='121 the slab turns: face B, cross and book, the serpent', seed=121))

    # ------------------------------------------------------------- p59: the four panels, names with question marks
    t_right = ch5_w(TM, 59, 'if that is right') - 0.25

    def s122(S):
        sk = S.sk
        sk.on(0)
        i0 = len(sk.items)
        an = SN.four_panels(sk, 960, 460, s=0.56, t0=0.0, dur=1.0, labels=False)
        predrawn(sk, i0)
        rects, ly = an['rects'], an['label_y']
        names = [(('Loki',), 'Loki?'), (('Heimdall',), 'Heimdall?'), (('Vidar', 'Veedar'), 'Vidar?'),
                 (('Odin',), 'Odin?')]
        sk.on(3)
        ts = []
        for (ph, txt), rc in zip(names, rects):
            t = S.t(ch5_w(TM, 59, *ph))
            ts.append(t)
            ch5_plain_label(sk, txt, (rc[0] + rc[2]) / 2, ly, t, size=48, a=0.62)
        t_no = S.t(ch5_w(TM, 59, 'though no inscription'))
        sk.at(t_no + 0.1)
        C._text(sk, 'no inscription names them', 960, ly + 92, size=40, font='serif_i', a=0.8)
        cxs = [(rc[0] + rc[2]) / 2 for rc in rects]
        S.cam = ch5_cam([(0.0, (1.42, cxs[0] + 180, 540)), (ts[0], (1.42, cxs[0] + 200, 540)),
                         (ts[2] + 0.3, (1.42, (cxs[2] + cxs[3]) / 2 - 60, 540)),
                         (ts[3] + 0.6, (1.38, cxs[3] - 150, 540)),
                         (t_no + 0.9, (1.0, 960, 560)), (S.dur, (1.02, 960, 562))])
        S.night = STONE_NIGHT
    out.append(Shot(ps(59) - 0.25, s122, name='122 the four panels: Loki? Heimdall? Vidar? Odin?', seed=122))

    # ------------------------------------------------------------- p59: some three centuries before Snorri
    def s123(S):
        sk = S.sk
        sk.on(0)
        ch5_tl_base(sk, seeress=True)
        t_carv = S.t(ch5_w(TM, 59, 'were carving'))
        t_three = S.t(ch5_w(TM, 59, 'some three centuries'))
        t_sn = S.t(ch5_w(TM, 59, 'before Snorri'))
        sk.on(2)
        xg = C.tl_mark(sk, 'gosforth', t_carv - 0.2, dur=1.2)
        C.tl_span(sk, 'gosforth', 'snorri', 'some three centuries', t0=t_three - 0.3, dur=1.0)
        xs = C._tl_cx('snorri')
        sk.at(t_sn + 0.3)
        sk.add(ell(xs, TY - 48, 44, 44, 210, 20), w=1.9, a=0.9, wob=0.3, dur=0.45)
        S.cam = ch5_cam([(0.0, (1.0, 1180, 560)), (max(0.5, t_carv - 0.6), (1.0, 1180, 560)),
                         (t_three + 0.6, (0.84, 1640, 600)), (t_sn + 0.8, (0.82, 1720, 600)),
                         (S.dur, (0.8, 1730, 600))])
        S.night = 0.0
    out.append(Shot(t_right, s123, name='123 the timeline: Gosforth, some three centuries before Snorri', seed=123))
    return out

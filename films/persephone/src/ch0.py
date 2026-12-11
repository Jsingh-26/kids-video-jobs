"""Myths in Ink, film 1 (Persephone and Hades): chapter 0 = the cold open (p1-p2) and 'what this film does' (p3-p5).
Starts at film time 0.0, no chapter card. Shots:
  001 p1  the split pomegranate inks on the dark desk (the film's opening frame), slow push-in to the cut face
  002 p1  'Six seeds, six months': six seeds laid in a row and numbered; on 'It says one' five fade, seed 1 stays red
  003 p2  the night road: Demeter, small, walks the dark with a torch in each hand (parallax pan)
  004 p2  'It is about her mother ...': the barren field, the wheat's ochre drains away; Demeter grieving on a rock;
          the small title 'Persephone and Hades / the oldest version' inks in lower left
  005 p3  the two tellings on the desk: a picture book (left) and an unrolled papyrus (right); push in to the book
  006 p3  'Then slowly ...': the Hymn's Greek title card; 'the oldest full telling that survives'
  007 p4  the timeline: the Hymn's marker, its facts inked as they are said (495 lines, the date, author unknown)
  008 p4  the 1914 volume on the desk, push in on the spine; caption 'Lines quoted: tr. Hugh G. Evelyn-White, 1914'
  009 p5  the timeline runs on to Ovid; bracket 'about six hundred years'
  010 p5  'And then Eleusis': map of Greece, the Eleusis dot in red, push in to the Bay of Eleusis
Helpers (prefixed ch0_): ch0_scr (screen-fixed items over a moving camera), ch0_set_items (a set drawn once as
items, for parallax), ch0_cam (camera keys -> function).
"""
import math
import numpy as np
import ink2
from ink2 import W, H, Sketch, seg, poly, ell, ellpoly, at_time, GLOW
import myth
from myth import Shot, drift, env
import cards
import cast
import sets
from pal import OCHRE, UMBERW, STONE, DARK

PRE = -60.0


# ------------------------------------------------------------------ helpers
def ch0_scr(items, cam):
    """items drawn in screen coordinates (as if cam = (1, 960, 540)) -> world items for camera cam, so they stay
    fixed on screen while the camera moves (titles, captions)"""
    z, cx, cy = cam

    def P(p):
        return (np.asarray(p, float) - (W / 2, H / 2)) / z + (cx, cy)

    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            out.append((k, P(it[1]), it[2] / z, it[3], it[4]))
        elif k == 't':
            pay = dict(it[1])
            x, y = P((pay['x'], pay['y']))
            pay.update(x=float(x), y=float(y), size=pay['size'] / z, track=pay.get('track', 0) / z)
            out.append(('t', pay, it[2], it[3], it[4]))
        elif k == 'w':
            out.append(('w', P(it[1]), it[2], it[3], it[4]))
        else:
            out.append((k, P(it[1]), it[2], it[3]))
    return out


SAFE = (96, 54, 1824, 1026)


def ch0_safe_text(items, cam, margin=36.0):
    """fade lettering out as the camera carries it toward the edge of the 5% safe area, so no word is ever cut by
    the frame (labels on a map or a long strip that the camera pushes past)"""
    z, cx, cy = cam
    out = []
    for it in items:
        if it[0] != 't':
            out.append(it)
            continue
        p = dict(it[1])
        p['x'] = (p['x'] - cx) * z + W / 2
        p['y'] = (p['y'] - cy) * z + H / 2
        p['size'] = p['size'] * z
        p['track'] = p.get('track', 0) * z
        x0, y0, x1, y1 = ink2.text_box(p)
        m = min(x0 - SAFE[0], SAFE[2] - x1, y0 - SAFE[1], SAFE[3] - y1)
        k = min(1.0, max(0.0, m / margin))
        if k <= 0.0:
            continue
        out.append(('t', it[1], it[2] * k) + tuple(it[3:]))
    return out


def ch0_dyn_items(S, extra=None):
    """move the shot's drawn items into S.dyn so ch0_safe_text can fade lettering near the frame edge"""
    its = cards_soft(S.sk.items)
    S.sk.items = []

    def dyn(u):
        cam = S.cam(u) if callable(S.cam) else S.cam
        out = at_time(its, u) + (list(extra(u)) if extra is not None else [])
        return ch0_safe_text(out, cam)
    S.dyn = dyn


def cards_soft(items):
    import myth
    return myth.soften_fades(items)


def ch0_retime(sk, i0, i1, a, b):
    """re-time sk.items[i0:i1] so they ink between shot times a and b, keeping their order (b - a may be tiny: the
    main forms of a card are up at the cut and only the named element inks on its word)"""
    items = sk.items
    i1 = len(items) if i1 is None else i1
    if i1 <= i0:
        return
    beg = min(it[-2] for it in items[i0:i1])
    end = max(it[-2] + it[-1] for it in items[i0:i1])
    k = (b - a) / max(1e-6, end - beg)
    for j in range(i0, i1):
        t0, d = items[j][-2], items[j][-1]
        items[j] = items[j][:-2] + (a + (t0 - beg) * k, max(0.02, d * k))


def ch0_cam(keys):
    """camera from keys [(u, (z, cx, cy))] (eased between keys)"""
    def cam(u):
        return env(u, keys)
    return cam


def ch0_camval(S, u):
    return S.cam(u) if callable(S.cam) else S.cam


# ------------------------------------------------------------------ 001 the pomegranate
def s001(TM):
    def draw(S):
        sk = S.sk
        # strokes are already under way on the first frame: the opening frame shows the fruit being inked
        # the light is a slanting shaft from high right (a window over the desk), not an oval spotlight
        ch0_shaft(sk, (1070, 620))
        sk.on(10)
        cards.pomegranate_split(sk, 980, 660, s=1.45, t0=-1.6, dur=7.6, glow=0.0)
        S.night = 0.68
        S.cam = drift(1.0, (960, 545), 1.38, (915, 590), S.dur)
    return Shot(0.0, draw, name='001 the split pomegranate (opening frame)', seed=101)


def ch0_shaft(sk, c, ang=0.5, widths=(700, 520, 350), alphas=(0.26, 0.24, 0.26)):
    """a shaft of light falling from the upper right onto point c (three nested slanted bands, soft edged by the
    night renderer's light blur): the opening's light, shaped unlike a spotlight oval"""
    cx, cy = c
    d = np.array([math.sin(ang), -math.cos(ang)])         # unit vector from the fruit up toward the window (up-right)
    n = np.array([-d[1], d[0]])
    L0, L1 = 520, 2200
    for k, (w, a) in enumerate(zip(widths, alphas)):
        sk.on(k)
        sk.at(-1.0)
        p0 = np.array([cx, cy]) - d * L0
        p1 = np.array([cx, cy]) + d * L1
        w1 = w * 1.35                                      # the shaft widens a little toward the window
        P = [p0 + n * w * 0.5, p1 + n * w1 * 0.5, p1 - n * w1 * 0.5, p0 - n * w * 0.5]
        sk.glow(np.array(P), a=a, dur=0.5)


def ch0_band(sk, y, halfs=(250, 170, 105), alphas=(0.3, 0.32, 0.36)):
    """a level band of lamplight across the whole table (edges run off both sides of the frame)"""
    for k, (h, a) in enumerate(zip(halfs, alphas)):
        sk.on(k)
        sk.at(-0.5)
        sk.glow(cards._rect(-900, y - h, 2900, y + h), a=a, dur=0.6)


# ------------------------------------------------------------------ 002 six seeds, then one
def s002(TM):
    t_start = TM.w(1, 'Six seeds') - 0.25

    def draw(S):
        sk = S.sk
        X0, Y, GAP = 560, 520, 160
        t_lay = 0.1
        t_one = S.t(TM.w(1, 'It says one'))
        # a soft light on the table under the row
        ch0_band(sk, Y + 40)
        sk.on(10)
        seeds = cards.seed_row(sk, X0, Y, n=6, gap=GAP, s=1.35, t0=t_lay, dur=3.0, red_mask=[False] * 6, ticks=False,
                               ghost_a=0.35)
        appear = [t_lay + 0.4 * k + 0.08 for k in range(6)]
        fade = cards.seed_dyn(seeds, appear, fade_at=t_one + 0.15, fade_d=1.3, keep=(0,), L=30, ghost_a=0.32)
        # tick marks under each seed; the numbers are dynamic so the five faded seeds' numbers fade with them
        for k in range(6):
            cx = X0 + k * GAP
            sk.at(appear[k])
            sk.add(seg((cx, Y + 70), (cx, Y + 88)), w=1.6, a=0.85, wob=0.1, dur=0.12)
        sk.at(t_one + 0.9)
        sk.red(seg((X0 - 34, Y + 150), (X0 + 34, Y + 152)), w=3.2, dur=0.35)      # the one seed's red rule

        def dyn(u):
            out = fade(u)
            for k in range(6):
                if u < appear[k]:
                    continue
                g = 0.0 if k == 0 else min(1.0, max(0.0, (u - t_one - 0.15) / 1.3))
                pay = dict(txt=str(k + 1), x=X0 + k * GAP, y=Y + 122, size=44, font='serif_i', anchor='mm', red=False,
                           track=0)
                out.append(('t', pay, 0.9 * (1 - 0.65 * g), min(1.0, (u - appear[k]) / 0.25), 31 + k / 100.0))
            return ch0_safe_text(out, S.cam(u))
        S.dyn = dyn
        S.night = 0.6
        c_last = X0 + 5 * GAP
        S.cam = ch0_cam([(0.0, (1.45, X0 + 60, Y + 40)), (t_lay + 2.3, (1.3, c_last - 140, Y + 40)),
                         (t_one - 1.6, (1.12, X0 + 2.5 * GAP, Y + 45)), (t_one + 0.4, (1.12, X0 + 2.5 * GAP, Y + 45)),
                         (t_one + 2.2, (1.5, X0 + 1.0 * GAP, Y + 50)), (S.dur, (1.58, X0 + 0.9 * GAP, Y + 50))])
    return Shot(t_start, draw, name='002 six seeds, then one', seed=102)


# ------------------------------------------------------------------ 003 the night road
def ch0_set_items(fn, **kw):
    """a set drawn complete into its own sketch -> (static dynamic-form items, anchors)"""
    sk = Sketch(kw.pop('seed_sk', 3))
    an = fn(sk, pre=True, **kw)
    return at_time(sk.items, 0.0), an


def s003(TM):
    t_start = TM.ps(2) - 0.25

    def draw(S):
        base, an = ch0_set_items(sets.set_night_road, variant='night', x0=-200, width=3600, layer=0, seed=51)
        road = an['ground']
        depth = an['depth']
        v = 62.0
        xd = lambda u: 470 + v * u
        cx0 = 820

        def camf(u):
            return (1.22, cx0 + v * u * 0.92, 690)
        S.cam = camf
        wind, sea, tw = an['dyn']['wind'], an['dyn']['sea'], an['dyn']['stars_twinkle']

        def dyn(u):
            dx = camf(u)[1] - cx0
            shifts = {L: dx * (1 - k) for L, k in depth.items() if k < 1}
            its = ink2_par(base + sea(u) + tw(u), shifts)
            its += wind(u)
            x = xd(u)
            its += cast.dynfig(u, cast.demeter, x, road(x) + 4, 0.9, f=1, pose='torches', walk=1.2, layer=20,
                               light=0.85)
            return its
        S.dyn = dyn
        S.night = 0.72
    return Shot(t_start, draw, name='003 the night road: Demeter with two torches', seed=103)


def ink2_par(items, shifts):
    return sets.parallax_items(items, shifts)


# ------------------------------------------------------------------ 004 the barren field and the title
def s004(TM):
    t_start = TM.w(2, 'It is about her mother') - 0.25

    def draw(S):
        sk = S.sk
        an = sets.set_fields(sk, 'barren', pre=True, x0=-240, width=2400, layer=0)
        t_grief = S.t(TM.w(2, "about what a mother's grief"))
        # Demeter on a rock at the field's edge, right foreground, looking out over the field
        sk.on(20)
        sk.at(PRE)
        F = cast.demeter('seated_grieve')
        cast.put(sk, F, 1390, 1040, 1.5, f=-1)
        S.night = 0.0
        ww, bw, wind = an['dyn']['wheat_wash'], an['dyn']['barren_wash'], an['dyn']['wind']

        def kdrain(u):
            return 1.0 - min(1.0, max(0.0, (u - (t_grief - 0.6)) / 3.2))

        # the title, fixed to the screen, lower left
        tsk = Sketch(14)
        tsk.on(60)
        t_title = min(1.0, S.dur - 5.5)
        ch0_title(tsk, t_title, 1.8)
        S.cam = drift(1.16, (930, 650), 1.24, (960, 590), S.dur)

        def dyn(u):
            k = kdrain(u)
            out = ww(0.95 * k) + bw(1.0 - k) + wind(u, strength=0.8)
            out += ch0_scr(at_time(tsk.items, u), S.cam(u))
            return out
        S.dyn = dyn
    return Shot(t_start, draw, name="004 the barren field; title 'Persephone and Hades / the oldest version'", seed=104)


def ch0_title(sk, t0, dur):
    """the film's title, large, centred in the clean sky of shot 004 (screen space): 'Persephone and Hades' over
    'the oldest version', a short red rule between"""
    i0 = len(sk.items)
    sk.at(t0)
    cards._text(sk, 'Persephone and Hades', 960, 128, size=92, font='serif_i', dur=1.1)
    cards.red_rule(sk, 960, 196, w=110, t0=t0 + 0.9, dur=0.3, lw=2.8)
    sk.at(t0 + 1.0)
    cards._text(sk, 'the oldest version', 960, 250, size=56, font='serif_i', a=0.9, dur=0.7)
    cards._fit(sk, i0, t0, dur)


# ------------------------------------------------------------------ 005 the two tellings
def ch0_page_doodles(sk, rect, who, t0, dur):
    """a tiny storybook picture on a picture-book page: who = 'girl' (Persephone among flowers) | 'king' (Hades)"""
    x0, y0, x1, y1 = rect
    cx, gy = (x0 + x1) / 2, y1 - 40
    i0 = len(sk.items)
    sk.at(t0)
    sk.add(seg((x0 + 16, gy), (x1 - 16, gy)), w=1.4, a=0.7, wob=0.4)
    L = sk.layer
    if who == 'girl':
        for k, fx in enumerate((x0 + 40, x0 + 70, x1 - 60, x1 - 36)):
            sets.flower(sk, ['rose', 'crocus', 'violet', 'iris'][k], fx, gy, s=0.55, a=0.8)
        sk.on(L + 10)
        cast.put(sk, cast.persephone('stand', expr='smile'), cx - 10, gy, 0.62, f=1)
        sk.at(t0 + dur * 0.2)
        sk.add(ell(x1 - 50, y0 + 46, 18, 18, 0, 10), w=1.4, a=0.8)        # a little sun
    else:
        sk.on(L + 10)
        cast.put(sk, cast.hades('stand', expr='calm'), cx + 10, gy, 0.56, f=-1)
    sk.on(L)
    cards._fit(sk, i0, t0, dur)


def s005(TM):
    t_start = TM.ps(3) - 0.25

    def draw(S):
        sk = S.sk
        t_twice = S.t(TM.w(3, 'twice'))
        t_first = S.t(TM.w(3, 'First, briefly'))
        t_pers = S.t(TM.w(3, 'Persephone'))
        # the picture book is on the desk at the cut (framed close); the girl inks on her name, the papyrus on
        # 'twice' as the camera pulls back to show both tellings, the king on 'First, briefly'
        sk.on(0)
        bk = cards.picture_book(sk, 600, 560, s=1.0, t0=-0.5, dur=0.8)
        sk.on(4)
        ch0_page_doodles(sk, bk['left'], 'girl', min(0.25, t_pers - 0.3), 1.5)
        ch0_page_doodles(sk, bk['right'], 'king', max(t_twice + 1.2, t_first + 0.1), 2.0)
        sk.on(0)
        t_pap = max(0.5, t_twice - 0.45)
        cards.papyrus_roll(sk, 1500, 560, s=1.0, open_w=560, t0=t_pap, dur=1.3)
        S.cam = ch0_cam([(0.0, (1.34, 610, 565)), (max(0.4, t_twice - 0.5), (1.32, 630, 565)),
                         (t_twice + 1.0, (1.0, 965, 560)), (max(t_twice + 1.6, t_first + 0.2), (1.0, 960, 560)),
                         (max(t_twice + 3.6, t_first + 2.2), (1.42, 640, 575)), (S.dur, (1.5, 620, 580))])
    return Shot(t_start, draw, name='005 the two tellings: picture book and papyrus', seed=105)


# ------------------------------------------------------------------ 006 the Hymn's title
def s006(TM):
    t_start = TM.w(3, 'Then slowly') - 0.25

    def draw(S):
        sk = S.sk
        tE = S.t(TM.w(3, 'Homeric Hymn'))
        i0 = len(sk.items)
        cards.hymn_title_card(sk, t0=0.0, dur=4.0)
        its = sk.items
        ig = next(i for i in range(i0, len(its)) if its[i][0] == 't')            # the Greek title
        ie = next(i for i in range(ig + 1, len(its)) if its[i][0] == 't')        # the English title
        # the card's frame is there at the cut; the Greek letters write themselves from the first frame, slowly;
        # the red rule, then the English title on 'Homeric Hymn'
        myth.predrawn(sk, i0, ig)
        tg1 = max(1.3, min(2.0, tE - 0.4))
        its[ig] = its[ig][:-2] + (0.0, tg1)
        ch0_retime(sk, ig + 1, ie, tg1 + 0.05, tg1 + 0.4)
        its[ie] = its[ie][:-2] + (max(tg1 + 0.45, tE - 0.2), 0.9)
        sk.at(max(tE + 1.0, S.t(TM.w(3, 'the oldest full'))))
        cards._text(sk, 'the oldest full telling that survives', 960, 716, size=44, font='serif_i', a=0.88, dur=1.2)
        S.cam = drift(1.0, (960, 540), 1.07, (960, 548), S.dur)
    return Shot(t_start, draw, name="006 the Hymn's Greek title", seed=106)


# ------------------------------------------------------------------ 007 / 009 the timeline
X_A = 1180          # where the axis stops in shot 007


def ch0_hymn_mark(sk, times):
    """the Hymn's timeline marker with its facts lettered at their own times: times = dict(bar, name, lines, date,
    author)"""
    y = cards.TL_Y
    xa, xb = cards.TL_X(-650), cards.TL_X(-550)
    x = (xa + xb) / 2
    sk.at(times['bar'])
    sk.inkfill(cards._rect(xa, y - 6, xb, y + 6), dur=0.3)
    sk.add(seg((xa, y - 14), (xa, y + 14)), w=2.0)
    sk.add(seg((xb, y - 14), (xb, y + 14)), w=2.0)
    sk.add(seg((x, y - 20), (x, y - 70)), w=1.4, a=0.8)
    cards.red_rule(sk, x, y + 36, w=70, dur=0.3, lw=2.8)
    sk.at(times['name'])
    cards._text(sk, 'Homeric Hymn to Demeter', x, 380, size=48, font='serif', dur=0.9)
    a, b = '495 lines', ' · author unknown'
    wa, wb = cards.tw(a, 42, 'serif_i'), cards.tw(b, 42, 'serif_i')
    xl = x - (wa + wb) / 2
    sk.at(times['lines'])
    cards._text(sk, a, xl, 498, size=42, font='serif_i', anchor='lm', a=0.9, dur=0.5)
    sk.at(times['date'])
    cards._text(sk, 'c. 650–550 BCE', x, 440, size=42, font='serif_i', a=0.9, dur=0.6)
    sk.at(times['author'])
    cards._text(sk, b, xl + wa, 498, size=42, font='serif_i', anchor='lm', a=0.9, dur=0.6)
    return x


def ch0_timeline_base(sk, t0, dur):
    cards.frieze_bands(sk, cards.TL_X0 - 160, 2720, t0, dur)
    cards.tl_line(sk, cards.TL_X0, X_A, t0 + 0.2, dur * 0.7)


def s007(TM):
    t_start = TM.ps(4) - 0.25

    def draw(S):
        sk = S.sk
        # the frieze and the axis are up within a third of a second of the cut; the Hymn's marker at once
        ch0_timeline_base(sk, -0.5, 0.8)
        ch0_hymn_mark(sk, dict(bar=0.3, name=0.55, lines=S.t(TM.w(4, 'four hundred')) + 0.3,
                               date=S.t(TM.w(4, 'composed in the seventh')) + 0.5,
                               author=S.t(TM.w(4, 'Its author'))))
        S.cam = drift(1.1, (900, 520), 1.12, (1010, 520), S.dur)
    return Shot(t_start, draw, name="007 the timeline: the Hymn's marker", seed=107)


def s009(TM):
    t_start = TM.ps(5) - 0.25

    def draw(S):
        sk = S.sk
        ch0_timeline_base(sk, PRE, 1.0)
        ch0_hymn_mark(sk, dict(bar=PRE, name=PRE, lines=PRE, date=PRE, author=PRE))
        t_ovid = S.t(TM.w(5, 'Roman poet Ovid'))
        x_ovid = cards.TL_X(8)
        cards.tl_line(sk, X_A, x_ovid + 260, t0=0.2, dur=max(1.0, t_ovid - 0.4))
        cards.tl_mark(sk, 'ovid', t0=max(1.2, t_ovid - 0.2), dur=1.6)
        cards.tl_span(sk, 'hymn', 'ovid', 'about six hundred years', t0=S.t(TM.w(5, 'some six hundred')), dur=1.4)
        S.cam = drift(0.92, (1185, 540), 0.93, (1200, 540), S.dur)
        ch0_dyn_items(S)
    return Shot(t_start, draw, name='009 the timeline runs on to Ovid', seed=109)


# ------------------------------------------------------------------ 008 the 1914 volume
def s008(TM):
    t_start = TM.w(4, 'The lines quoted') - 0.25

    def draw(S):
        sk = S.sk
        XV, YV = 1160, 985
        cards.book_volume(sk, XV, YV, s=1.25, t0=-0.45, dur=0.95)
        tsk = Sketch(8)
        tsk.on(60)
        cards.caption(tsk, 'Lines quoted: tr. Hugh G. Evelyn-White, 1914', x=1810, y=990, size=40, t0=1.4, dur=1.6, anchor='rm')
        S.cam = drift(1.0, (960, 560), 1.42, (1130, 600), S.dur)
        S.dyn = lambda u: ch0_scr(at_time(tsk.items, u), S.cam(u))
    return Shot(t_start, draw, name='008 the 1914 volume', seed=108)


# ------------------------------------------------------------------ 010 the map
def s010(TM):
    t_start = TM.w(5, 'And then Eleusis') - 0.25

    def draw(S):
        sk = S.sk
        i0 = len(sk.items)
        M = cards.map_card(sk, 'greece', t0=0.0, dur=2.6, eleusis_red=True)
        ex, ey = M['pts']['eleusis']
        # the frame and the coasts are up at the cut; land and sea wash in; Eleusis (named on the first word) and
        # its red dot first, then the other names
        its = sk.items
        iw = next(i for i in range(i0, len(its)) if its[i][0] == 'w')
        isea = next(i for i in range(iw, len(its)) if its[i][0] == 's')
        ik = next(i for i in range(isea, len(its)) if its[i][0] == 'k')
        ch0_retime(sk, i0, iw, -0.35, 0.3)
        ch0_retime(sk, iw, isea, 0.1, 0.7)
        ch0_retime(sk, isea, ik, 0.2, 0.9)
        ch0_retime(sk, ik, None, 0.9, 1.9)
        el = [i for i in range(ik, len(its)) if its[i][0] == 't' and its[i][1]['txt'] == 'ELEUSIS']
        for i in el + [i - 1 for i in el] + list(range(ik, ik + 4)):
            its[i] = its[i][:-2] + (0.45 + 0.05 * (i - ik if i < ik + 4 else 4), its[i][-1])
        S.cam = ch0_cam([(0.0, (1.0, 960, 540)), (3.2, (1.0, 960, 540)), (S.dur, (2.0, ex + 30, ey + 12))])
        ch0_dyn_items(S)
    return Shot(t_start, draw, name='010 map of Greece: Eleusis', seed=110)


def shots(TM):
    return [s001(TM), s002(TM), s003(TM), s004(TM), s005(TM), s006(TM), s007(TM), s008(TM), s009(TM), s010(TM)]

"""Lost Worlds film 1 (Pompeii): CHAPTER VI "The Boy on the Road" (the same night and morning, at Misenum), voice
parts p76-p86.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds, so the cuts follow the real voice.
Cuts fall on sentence ends or clause joins.

The boy (Pliny the Younger) and his mother are only ever seen from behind or small; the friend from Spain is an
unnamed side silhouette. Nobody is drawn hurt. The Darkness (p82-p83) is near-black umber with drifting pale ash; the
voices and the raised hands are pale marks; the clock strip stays faint at the top.

Shots (script 5e, 215-250):
  HOUR VI  cards.hour_shot at TM.card_start(76)
  7601 p76  the bay map at night: the camera leaves Stabiae and Pompeii and travels back across the water to MISENUM
            (a dotted course draws with it; Misenum ringed on 'the boy who stayed at home')
  7602 p76  ('because everything') the clock strip full: the SEEN lane is wound back to the evening before; the GROUND
            lane stays inked to 8 am
  7603 p76  ('He had his own night') the house at Misenum at night: one lit window, the boy's back at his table inside;
            'Pliny the Younger, Letters 6.20'; SEEN on 'wrote down'
  7701 p77  four small panels ink on their words: a tablet (worked), a basin (bathed), a tray (ate), a rumpled bed
  7702 p77  ('The tremors grew') the courtyard: the whole frame shakes; mother and son come out and sit on the bench
  7703 p77  ('where he called') close: the scroll across his knees, the hand making notes on a tablet, dust sifting
            down; SEEN 'reading Livy'
  7801 p78  the friend from Spain strides in, arms spread, rounds on the mother, then the boy; 'the friend from Spain'
  7802 p78  ('and the boy too careless') close: the friend's shadow sweeps over the scroll; the hand stays on it
  7803 p78  ('Looking back') the desk decades later: the older hand stops over two words: 'courage or foolishness'
            (our paraphrase) / 'he was seventeen'
  7901 p79  first light: tall fronts leaning in over a narrow street, the frame swaying; mother and son hurry away down
            it, a crowd pressing behind them
  7902 p79  ('Outside it, the carts') the road outside the town: carts roll one way, stop, roll back on a ground ruled
            dead level
  7903 p79  ('and the sea is sucked back') the shore: the waterline drawn back down the beach in three steps; fish
            and small creatures left on the sand; SEEN
  8001 p80  the road looking back over the bay: a black bank low over the water, ember cracks and pale flashes in it;
            mother and son small in front of it
  8002 p80  ('This is almost certainly') the map at dawn: the widest tongue runs out across the bay toward the cape;
            'about 8 am' (after Sigurdsson et al.); '30 km' on 'thirty kilometres'
  8003 p80  ('seen from thirty') the clock strip full: one marker lights both lanes; 'the same hour, 30 km apart'
  8101 p81  the road: the mother stops and pushes the boy on with both hands
  8102 p81  ('he takes her hand') close on the two of them hand in hand, moving right quickly; SEEN
  8103 p81  ('Then the cloud comes down') the dark comes down over the road from above; the crowd's lamps go out
  8104 p81  ('and he pulls her') the roadside: two small figures step off the road and sit as the crowd's feet pass
  8201 p82  the Darkness: a pale sketched room with a lamp; the lamp is pinched out on 'put out' and the room fades;
            'a sealed room, the lamp put out' (our paraphrase)
  8202 p82  ('He hears women') voices as pale marks: three kinds of short strokes in clusters, on their words
  8203 p82  ('families calling') dotted lines reach from cluster to cluster: 'knowing each other by voice'
  8301 p83  one pale kneeling figure, hands raised
  8302 p83  ('Many raise their hands') many small pale figures raise their hands; some lower them; SEEN
  8303 p83  ('decide that there are no gods') they fade; stipple and the strip only: 'no gods left' (our paraphrase)
  8401 p84  the roadside in the dark: the two stand, shake the ash off, sit again; the drift at their feet rises
  8402 p84  ('Then, slowly') the black thins to smoke; a flat dull sun disc behind the haze; tilt up to it
  8403 p84  ('over a landscape') the grey day: everything rounded over with pale grey like snow; two small figures
  8501 p85  the courtyard in the grey day: the two from behind, ash on the wall and the floor, looking out to sea
  8502 p85  ('And then, as far as we know') the desk: the tablet put away in a chest; year notches inked along the
            desk edge, the camera travelling along them: 79 ... about 106 to 108
  8503 p85  ('until the historian Tacitus') a folded letter slides in and opens: 'a letter from TACITUS'
  8601 p86  the older hand writes; a pale ghost of the boy on the terrace hovers over the page, redrawn a little
            differently each time; 'written 27 to 29 years on'
  8602 p86  ('it is precious') two letters, sealed: 'Letters 6.16 and 6.20'; SEEN stamped, 'and remembered'

The two-clock strip (top, faint in the Darkness) runs over every Misenum scene (house, courtyard, street, road,
shore, roadside, the Darkness, the grey day); cards, maps, panels, close-ups and the desk keep the whole frame.

Shared helpers (prefixed c6_; ch7 and chend import them): c6_keys (eased camera, clamped inside the picture),
c6_strip, c6_seal, c6_cap, c6_note (screen-space lettering), c6_cat, c6_hud (screen items -> world for a camera),
c6_Figs (cached cast figures), c6_dotted (a dotted copy of stroke items).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, poly
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from ch0 import ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_Fig
from pal import (ASH, OCHRE, UMBERW, LINEN, PUMICE_W, PUMICE_G, DARK, TERRA, STONE, WOOD, PLASTER, CREAMW, SMOKE,
                 SURGE, OLIVE)

LANES = ('terrace', 'doorstep')       # SEEN: from Misenum; GROUND: the Pompeii doorstep (full by now)
NIGHT_PAPER = (236, 226, 204)


# =================================================================== helpers (shared with ch7, chend)
def c6_clamp(z, cx, cy):
    if z < 1.0:
        return (z, cx, cy)
    hw, hh = 960.0 / z, 540.0 / z
    return (z, min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh))


def c6_keys(keys, clamp=True):
    """camera from keys [(u, (zoom, cx, cy))], eased; clamp keeps the view inside the 1920x1080 picture"""
    if not clamp:
        return lambda u: env(u, keys)
    return lambda u: c6_clamp(*env(u, keys))


def c6_cat(*parts):
    out = []
    for p in parts:
        out += p
    return out


def c6_hud(cam, *parts, a=1.0):
    """screen-space timed items -> u -> world items for the camera (they stay put on screen); a < 1 dims them"""
    h = ch0_hud_dyn(c6_cat(*parts), cam)
    if a >= 0.999:
        return h
    return lambda u: ch0_alpha(h(u), a)


def c6_strip(hour, night=False, deposit=1.0, lanes=LANES):
    """the two-clock strip along the top edge, already in place (screen space)"""
    return ch0_hud(lambda s_: cards.clock_strip(s_, 'top', t0=-2.0, dur=0.3, hour=hour, deposit=deposit, night=night,
                                                lanes=lanes), seed=12, layer=290)


def c6_seal(kind, t0, note=None, x=1690, y=None, r=88):
    """an evidence seal stamped lower right in screen space (raised when it carries a note, so the note stays in the
    title-safe area)"""
    y = (880 if not note else 800) if y is None else y
    return ch0_hud(lambda s_: cards.seal(s_, kind, x=x, y=y, r=r, t0=t0, ang=-0.08, note=note), seed=7)


def c6_cap(txt, t0, x=120, y=985, size=48, sub=None, anchor='lm', lift=0.0):
    return ch0_hud(lambda s_: cards.caption(s_, txt, x=x, y=y, size=size, t0=t0, dur=0.5, sub=sub, anchor=anchor,
                                            lift=lift))


def c6_note(txt, t0, x, y, size=50, font='serif_i', anchor='mm', halo=True, a=1.0, sub=None, col=NIGHT_PAPER, ha=0.6,
            glow=0.0):
    """lettered words in screen space on a soft paper patch (they read over any picture); sub: a smaller line;
    glow > 0 lifts the night under them (for lettering in the Darkness)"""
    def fn(s_):
        s_.at(t0)
        if halo or glow > 0:
            w = cards.tw(txt, size, font)
            if sub:
                w = max(w, cards.tw(sub, 40, 'serif_i'))
            xa = x - w / 2 if anchor[0] == 'm' else (x if anchor[0] == 'l' else x - w)
            yb = y + size * 0.7 + (54 if sub else 0)
            R = cards._rect(xa - 28, y - size * 0.8, xa + w + 28, yb)
            if glow > 0:
                s_.glow(cards._rect(xa - 60, y - size * 1.1, xa + w + 60, yb + 30), a=glow, dur=0.5)
            if halo:
                s_.occ(R, dur=0.2)
                s_.wash(R, col, ha, dur=0.3)
        cards._text(s_, txt, x, y, size=size, font=font, anchor=anchor, a=a, dur=0.5)
        if sub:
            s_.at(t0 + 0.35)
            cards._text(s_, sub, x, y + 54, size=40, font='serif_i', anchor=anchor, a=0.92, dur=0.4)
    return ch0_hud(fn, seed=9)


def c6_cut(TM, k, phrase):
    return TM.w(k, phrase) - 0.15


def c6_rise(u, t0, d=0.6):
    return ss((u - t0) / max(1e-6, d))


def c6_dotted(items, dash=10.0, gap=8.0, w=1.8, a=0.85, L=None, kind='s'):
    """a dotted copy of the stroke items (memory, ghosts)"""
    out = []
    for it in items:
        if it[0] not in ('s', 'p'):
            continue
        P = np.asarray(it[1], float)
        if len(P) < 2:
            continue
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for k in range(int(d[-1] // (dash + gap)) + 1):
            a0, b0 = k * (dash + gap), min(d[-1], k * (dash + gap) + dash)
            if b0 - a0 < 2:
                continue
            ts = np.linspace(a0, b0, 3)
            out.append((kind, np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1), w, a,
                        it[-1] if L is None else L))
    return out


class c6_Figs(ch0_Fig):
    """ch0_Fig with a pose-change helper (several figures share one cache)"""
    pass


def _fig_static(who, pose, view, x, y, s, f=1, mode='wash', L=60, held=None, phase=0.0):
    F = cast.figure(who, pose, view=view, held=held, phase=phase)
    return cast.figure_items(F, x, y, s, f, mode, L)


def _lane_marker(X, ya, yb, x, L=300.8, a=1.0, tri_y=None):
    """the ember marker on ONE lane of a strip (the rewound SEEN lane)"""
    out = [('r', np.array([(x, ya - 4), (x, yb + 4)]), 5.0, a, L)]
    if tri_y is not None:
        out.append(('q', np.array([(x - 12, tri_y - 18), (x + 12, tri_y - 18), (x, tri_y)]), a, L))
    return out


# =================================================================== p76: back across the bay
def d7601_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.4, dur=1.5, night=True, seed=3)
        P = m['pts']
        t_boy = S.t(TM.w(76, 'to the boy'))
        sk.on(60)
        # a dotted course back across the water: Stabiae -> mid-bay -> Misenum, drawn as the camera travels
        sx, sy = P['stabiae']
        mx, my = P['misenum']
        mid = ((sx + mx) / 2 + 20, (sy + my) / 2 + 70)
        cards.map_track(sk, m, [(sx - 10, sy - 6), mid, (mx + 14, my + 10)], t0=0.3, dur=max(1.0, t_boy - 0.4), w=3.0)
        ring = cards.map_ring(sk, m, 'misenum', t0=t_boy, r=30)
        vx, vy = P['vesuvius']
        cap = c6_cap('to MISENUM', t_boy + 0.2, x=120, y=985, lift=0.5)
        S.cam = cards.safe_cam(c6_keys([(0.0, (1.55, sx - 40, sy - 20)), (t_boy - 0.2, (1.45, mx + 120, my + 40)),
                                        (S.dur, (1.6, mx + 60, my + 20))]), [], area=cards.SAFE)
        hud = c6_hud(S.cam, cap)
        glow = [(vx, vy + 6, 14)]
        S.dyn = lambda u: (fx.slope_fire_items(u, glow, k=0.8, L=55) + ring['pulse'](u, t_boy + 0.3) + hud(u))
    return draw


def d7602_rewind(TM):
    """the strip full: the SEEN lane wound back from 8 am to the evening before; GROUND stays inked to 8 am"""
    def draw(S):
        sk = S.sk
        st = cards.clock_strip(sk, 'full', t0=-1.0, dur=0.9, hour=32.0, upto=13.0, deposit=1.0, lanes=LANES)
        sk.items = [it for it in sk.items if it[0] not in ('r', 'q')]       # the markers are drawn live below
        X = st['x']
        (ya0, yb0), (ya1, yb1) = st['lanes']
        hx1 = X(32.0)
        t_ev = S.t(TM.w(76, 'happened where'))
        t_back = 0.2

        def hour(u):
            return 32.0 - 12.5 * ss((u - t_back) / max(1.2, t_ev - t_back))
        cap = c6_note('SEEN: at Misenum, the evening before', t_ev - 0.2, 960, 930, size=50)
        S.cam = c6_keys([(0.0, (1.12, X(30.5), 560)), (t_ev, (1.12, X(21.0), 560)), (S.dur, (1.05, 960, 560))])
        hud = c6_hud(S.cam, cap)
        L = 2.5

        def dyn(u):
            h = hour(u)
            items = [('w', cards._rect(X(13.0), ya1, hx1, yb1), (120, 108, 96), 0.55, L),
                     ('w', cards._rect(X(13.0), ya0, X(h), yb0), (180, 166, 146), 0.45, L)]
            # the rewound span: a faint trace of where the marker was
            if h < 31.9:
                items.append(('s', np.array([(X(h) + 6, (ya0 + yb0) / 2), (hx1 - 4, (ya0 + yb0) / 2)]), 1.2, 0.35, L))
            items += _lane_marker(X, ya0, yb0, X(h), L=L + 0.6, tri_y=ya0 - 4)
            items += [('r', np.array([(hx1, ya1 - 4), (hx1, yb1 + 4)]), 4.0, 0.7, L + 0.6)]
            return items + hud(u)
        S.dyn = dyn
    return draw


def d7603_window(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'house', pre=True, tod='lamp', seed=121)
        x0, y0, x1, y1 = A['window']
        dx, dy = A['desk']
        t_own = S.t(TM.w(76, 'his own night'))
        t_wrote = S.t(TM.w(76, 'wrote down'))
        boy = ch0_Fig('boy', 'back', s=0.62, L=40, held=None)
        sk.on(38)
        sets.table(sk, dx, y1 - 6, w=240, h=70)
        lamp = (dx + 120, y1 - 86)
        cap = c6_cap('Pliny the Younger', t_own + 0.3, sub='Letters 6.20', lift=0.5)
        seal = c6_seal('seen', t_wrote - 0.2)
        strip = c6_strip(20.0, night=True)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (t_own, (1.18, 960, 560)), (S.dur, (1.45, dx, (y0 + y1) / 2 + 10))])
        hud = c6_hud(S.cam, strip, cap, seal)

        def dyn(u):
            # he writes: the near arm moves between two poses every second or so
            pose = 'seated_write' if int(u * 1.3) % 3 else 'seated'
            return (boy.items(dx - 40, y1 - 40, pose=pose) + fx.lamp_items(u, lamp[0], lamp[1], r=90, L=45)
                    + hud(u))
        S.dyn = dyn
        S.night = A['night']
    return draw


# =================================================================== p77: the night; the courtyard; Livy
def _panel_tablet(sk, x, y):
    sets.tablet_prop(sk, x, y + 20, s=1.5, written=0.8, stylus=False, seed=4)


def _panel_bath(sk, x, y):
    B = smooth((x - 150, y - 10), (x - 130, y + 70), (x, y + 96), (x + 130, y + 70), (x + 150, y - 10))
    sk.occ(np.vstack([B, B[:1]]))
    sk.add(B, w=2.6)
    sk.add(ell(x, y - 10, 150, 30, 0, 14), w=2.4)
    sk.wash(np.vstack([B, B[:1]]), (176, 150, 116), 0.5)
    sk.wash(ellpoly(x, y - 10, 140, 24, 30), (150, 170, 170), 0.45)
    for j in range(3):
        xx = x - 60 + j * 60
        sk.add(smooth((xx, y - 40), (xx - 12, y - 80), (xx + 10, y - 120), (xx - 6, y - 160)), w=1.4, a=0.6)


def _panel_tray(sk, x, y):
    sets.table(sk, x, y + 90, w=300, h=70, round_=True)
    sk.add(ell(x - 60, y + 14, 46, 14, 0, 10), w=2.0)
    sk.wash(ellpoly(x - 60, y + 14, 46, 14, 20), TERRA, 0.5)
    sk.add(smooth((x + 30, y + 16), (x + 40, y - 20), (x + 70, y - 24), (x + 96, y - 8), (x + 100, y + 16)), w=2.0)
    sk.wash(smooth((x + 30, y + 16), (x + 40, y - 20), (x + 70, y - 24), (x + 96, y - 8), (x + 100, y + 16), (x + 30, y + 16)),
            OCHRE, 0.5)
    sk.add(ell(x + 120, y + 4, 18, 22, 0, 8), w=1.8)


def _panel_bed(sk, x, y):
    sets.bed(sk, x, y + 80, w=300)
    # rumpled: a twisted blanket line and a pillow knocked askew
    sk.add(smooth((x - 140, y + 10), (x - 70, y - 20), (x - 10, y + 16), (x + 50, y - 26), (x + 140, y + 4)), w=2.2)
    sk.add(smooth((x - 120, y + 30), (x - 40, y + 4), (x + 40, y + 34), (x + 120, y + 14)), w=1.4, a=0.7)
    P = ellpoly(x + 110, y - 30, 50, 22, 20)
    sk.occ(P)
    sk.add(ell(x + 110, y - 30, 50, 22, 0, 10), w=2.0)
    sk.wash(P, LINEN, 0.6)


def d7701_panels(TM):
    def draw(S):
        sk = S.sk
        words = [('worked', _panel_tablet, 'worked'), ('bathed', _panel_bath, 'bathed'), ('ate', _panel_tray, 'ate'),
                 ('and slept', _panel_bed, 'slept badly')]
        xs = [330, 750, 1170, 1590]
        sk.at(-0.6)
        sk.on(2)
        sk.wash(cards._rect(-40, -40, 1960, 1120), (190, 170, 140), 0.35, dur=0.3)
        ts = []
        sk.on(10)
        for j, x in enumerate(xs):
            # the four frames are already ruled when the shot opens; each fills on its word
            sk.at(-0.5 + 0.1 * j)
            R = cards._rect(x - 190, 300, x + 190, 760)
            sk.occ(R, dur=0.1)
            sk.add(sets.closed(R), w=2.4, wob=0.2, dur=0.2)
            sk.wash(R, NIGHT_PAPER, 0.7, dur=0.2)
        for (w_, fn, lab), x in zip(words, xs):
            t = S.t(TM.w(77, w_)) - 0.35
            ts.append(t)
            i0 = len(sk.items)
            sk.at(t)
            sk.on(12)
            fn(sk, x, 520)
            cards._fit(sk, i0, t, 0.9, stretch=False)
            sk.at(t + 0.5)
            cards._text(sk, lab, x, 830, size=50, font='serif_i', dur=0.4)
        sk.on(14)
        # 'badly': the bed panel's frame trembles once (a second, offset rule)
        tb = S.t(TM.w(77, 'badly'))
        S.cam = c6_keys([(0.0, (1.3, xs[0] + 40, 560)), (ts[1] + 0.4, (1.3, xs[1], 560)), (ts[2] + 0.4, (1.2, xs[2] - 120, 560)),
                         (ts[3] + 0.6, (1.05, 1050, 555)), (S.dur, (1.02, 960, 550))])

        def dyn(u):
            k = c6_rise(u, tb, 0.3) * (1 - c6_rise(u, tb + 0.8, 0.6))
            if k <= 0.01:
                return []
            return [('s', np.array([(xs[3] - 186 + 6 * math.sin(u * 30), 304), (xs[3] + 186, 304 + 4 * math.sin(u * 40))]), 1.6,
                     0.6 * k, 20)]
        S.dyn = dyn
        S.night = 0.18
    return draw


def d7702_courtyard(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'courtyard', pre=True, tod='lamp', seed=122)
        (sxm, sym), (sxb, syb) = A['seats']
        dxo, dyo = A['stride']
        t_trem = 0.0
        t_out = 0.3
        t_sit = max(t_out + 2.5, S.t(TM.w(77, 'to sit')) + 0.4)
        mom = ch0_Fig('mother', 'back', s=0.78, L=60)
        boy = ch0_Fig('boy', 'back', s=0.74, L=61, held='scroll')
        door_x = dxo + 30
        strip = c6_strip(25.0, night=True)
        base = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.18, (sxm + sxb) / 2, 760))])
        S.cam = lambda u: fx.shake(base, u, t_trem, max(2.4, S.t(TM.w(77, 'he and his mother'))), amp=9.0)
        hud = c6_hud(S.cam, strip)

        def walker(F, x_end, y_end, u, dt):
            # from the door to the bench, then seated
            ua, ub = t_out + dt, t_sit + dt
            if u < ua:
                return []
            k = ss((u - ua) / max(0.5, ub - ua))
            x = door_x + (x_end - door_x) * k
            y = (dyo - 10) + (y_end - (dyo - 10)) * k
            s = 0.6 + 0.18 * k
            if k < 0.98:
                return F.items(x, y + 20 * (1 - k), pose='walk', phase=u * 1.6, s=s)
            return F.items(x_end, y_end - 30, pose='seated', s=0.78)

        def dyn(u):
            lean = fx.lean_angle(u, 0.012, 1.1) * (1 - c6_rise(u, t_out + 0.8, 1.0))
            lamp = fx.lamp_items(u, door_x, dyo - 150, r=110, k=0.8, flame=False, L=50)
            return lamp + walker(mom, sxm, sym, u, 0.0) + walker(boy, sxb, syb, u, 0.45) + hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


def _scroll_close(sk, cx=900, cy=640):
    """the scroll across his knees, close: a long sheet with ruled writing rows and two rolled ends"""
    sk.on(20)
    rows = sets.written_leaf(sk, cx, cy, 980, 330, rows=7, seed=17, col=CREAMW)
    for xe in (cx - 500, cx + 500):
        Rr = ellpoly(xe, cy, 34, 180, 24)
        sk.occ(Rr)
        sk.add(sets.closed(Rr), w=2.6)
        sk.wash(Rr, OCHRE, 0.5)
    return rows


def d7703_livy(TM):
    def draw(S):
        sk = S.sk
        sk.at(-1.0)
        sk.on(1)
        # his lap in the lamplight: a dark tunic fold under the scroll, the bench edge
        lap = smooth((-40, 1100), (300, 860), (900, 820), (1500, 860), (1960, 1100))
        sk.wash(cards._rect(-40, -40, 1960, 1120), (96, 78, 62), 0.6, dur=0.2)
        sk.wash(np.vstack([lap, [(1960, 1120), (-40, 1120)]]), LINEN, 0.45, dur=0.2)
        sk.add(lap, w=2.4, a=0.8, dur=0.2)
        rows = _scroll_close(sk, 820, 600)
        cards._fit(sk, 0, -1.0, 0.8, stretch=False)
        t_liv = S.t(TM.w(77, 'Livy'))
        t_notes = S.t(TM.w(77, 'taking notes'))
        # the tablet on the right, the hand writing on it; the written line grows
        tx, ty = 1300, 760
        sk.on(30)
        sk.at(-0.4)
        sets.tablet_prop(sk, tx, ty, s=2.0, written=0.3, seed=7, ang=-0.08)
        sk.on(40)
        h = cast.big_hand(sk, tx + 40, ty + 10, s=1.1, pose='write', dressing='young', tool='stylus', ang=-0.3, dur=0.3)
        sk.on(35)
        for j in range(5):
            sk.at(max(0.3, t_liv - 1.0) + j * 0.9)
            yy = ty - 40 + j * 22
            sk.pale(smooth((tx - 120, yy), (tx - 60, yy - 3), (tx, yy + 2), (tx + 30 - 10 * j, yy)), w=1.4, a=0.85, dur=0.7)
        seal = c6_seal('seen', t_notes - 0.4, note='reading Livy', x=1720, y=320)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (t_liv, (1.08, 1000, 580)), (S.dur, (1.18, 1080, 600))])
        hud = c6_hud(S.cam, seal)
        dust = lambda u: fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.35, drift=0.15, pale=True, seed=8, L=60, speed=45)
        S.dyn = lambda u: dust(u) + fx.lamp_items(u, 260, 240, r=420, k=0.7, flame=False, L=3) + hud(u)
        S.night = 0.45
    return draw


# =================================================================== p78: the friend from Spain
def d7801_friend(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'courtyard', pre=True, tod='lamp', seed=122)
        (sxm, sym), (sxb, syb) = A['seats']
        dxo, dyo = A['stride']
        mom = ch0_Fig('mother', 'back', s=0.78, L=60)
        boy = ch0_Fig('boy', 'back', s=0.78, L=61, held='scroll')
        fr = ch0_Fig('friend', 'side', s=0.84, L=64)
        t_in = 0.1
        t_mom = S.t(TM.w(78, 'told the mother'))
        t_boy = S.t(TM.w(78, 'the boy too'))
        stop_x = sxm - 250
        lab = c6_note('the friend from Spain', S.t(TM.w(78, 'visiting from')) + 0.2, 560, 210, size=50)
        strip = c6_strip(25.5, night=True)
        S.cam = c6_keys([(0.0, (1.05, 820, 600)), (t_mom, (1.15, sxm - 60, 690)), (t_boy, (1.18, sxb - 40, 690)),
                         (S.dur, (1.2, sxb - 60, 690))])
        hud = c6_hud(S.cam, strip, lab)

        def dyn(u):
            k = ss((u - t_in) / max(0.8, t_mom - 0.4 - t_in))
            x = dxo + 40 + (stop_x - dxo - 40) * k
            if k < 0.98:
                fi = fr.items(x, sym + 30, pose='walk', phase=u * 1.7)
            else:
                pose = 'arms_spread' if u < t_mom + 1.2 else 'point'
                fi = fr.items(x, sym + 30, pose=pose)
            return (fx.lamp_items(u, dxo + 30, dyo - 150, r=110, k=0.8, flame=False, L=50) + fi
                    + mom.items(sxm, sym - 30, pose='seated') + boy.items(sxb, syb - 30, pose='seated_write') + hud(u))
        S.dyn = dyn
        S.night = A['night']
    return draw


def d7802_hand(TM):
    def draw(S):
        sk = S.sk
        sk.at(-1.0)
        sk.on(1)
        sk.wash(cards._rect(-40, -40, 1960, 1120), (96, 78, 62), 0.6, dur=0.2)
        rows = _scroll_close(sk, 960, 620)
        sk.on(40)
        cast.big_hand(sk, 1180, 700, s=1.3, pose='hold', dressing='young', ang=0.1, dur=0.3)
        cards._fit(sk, 0, -1.0, 0.8, stretch=False)
        S.cam = c6_keys([(0.0, (1.1, 1000, 620)), (S.dur, (1.22, 1080, 640))])

        def shadow(u):
            # the friend's pointing arm passes over the page as a soft shadow, left to right, and back a little
            k = ss(u / max(1.2, S.dur * 0.8))
            x = 200 + 900 * k
            out = []
            arm = smooth((x - 700, 380), (x - 300, 470), (x, 520), (x + 160, 540), (x + 200, 600), (x - 20, 620),
                         (x - 320, 600), (x - 720, 520))
            out.append(('w', np.vstack([arm, arm[:1]]), (50, 38, 30), 0.22, 30))
            return out
        S.dyn = lambda u: shadow(u) + fx.lamp_items(u, 1700, 200, r=500, k=0.6, flame=False, L=3)
        S.night = 0.4
    return draw


def d7803_desk(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'letter', t0=-1.0, pre=False, dur=1.2, ink_from=0.6, seed=141)
        lx, ly = A['letter']
        rows = A['rows']
        t_c = S.t(TM.w(78, 'courage'))
        t_f = S.t(TM.w(78, 'foolishness'))
        t_17 = S.t(TM.w(78, 'he was seventeen'))
        y_r = rows[4] if len(rows) > 4 else ly
        sk.on(40)
        h = cast.big_hand(sk, lx + 260, y_r + 30, s=1.0, pose='write', dressing='old', tool='pen', ang=-0.2, dur=0.3)
        # the two words he weighs, lettered over the page, then one is not chosen: both stay
        sk.on(60)
        n1 = c6_note('\u2018courage or foolishness\u2019', t_c - 0.1, 960, 220, size=58, sub='(our paraphrase)')
        n2 = c6_note('he was seventeen', t_17, 960, 930, size=56)
        S.cam = c6_keys([(0.0, (1.15, lx, ly - 40)), (t_c, (1.3, lx + 120, y_r)), (S.dur, (1.38, lx + 160, y_r + 10))])
        hud = c6_hud(S.cam, n1, n2)

        def dyn(u):
            # the pen hovers: a small pause bob over the row while he decides
            k = c6_rise(u, t_c, 0.4)
            out = []
            for j, tt in enumerate((t_c, t_f)):
                a = c6_rise(u, tt + 0.1, 0.5)
                if a > 0:
                    x0 = lx - 240 + j * 250
                    out.append(('s', np.array([(x0, y_r + 18), (x0 + 200, y_r + 18)]), 2.2, 0.8 * a, 70))
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


# =================================================================== p79: first light; carts; the sea drawn back
def d7901_street(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'street', pre=True, tod='dawn', seed=123)
        vx = 960
        t_crowd = S.t(TM.w(79, 'with a panicking'))
        mom = ch0_Fig('mother', 'back', s=1.0, L=60)
        boy = ch0_Fig('boy', 'back', s=1.0, L=61)
        crowd = [ch0_Fig(w, 'back', s=1.0, L=62 + j * 0.1, held=hd) for j, (w, hd) in
                 enumerate((('townsman', 'bundle'), ('townswoman', None), ('servant', 'lamp'), ('old', None),
                            ('townsman', None), ('townswoman', 'bundle'), ('child', None)))]
        rng = np.random.default_rng(5)
        cx_off = [(-1) ** j * rng.uniform(120, 380) for j in range(len(crowd))]

        def place(depth):
            # depth 0 = at the camera (y 1090), 1 = at the far end of the street (y 600)
            y = 1090 - 490 * depth
            s = 1.05 * (1 - 0.82 * depth)
            return y, s
        strip = c6_strip(30.3, night=False)
        base = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.12, 960, 600))])
        S.cam = lambda u: fx.shake(base, u, 0.0, S.dur, amp=4.0)
        hud = c6_hud(S.cam, strip)

        def dyn(u):
            out = []
            # mother and son ahead, hurrying away down the street
            dp = 0.28 + 0.38 * ss(u / max(2.0, S.dur))
            for F, dx, ph in ((mom, -40, 0.0), (boy, 40, 0.3)):
                y, s = place(dp)
                out += F.items(vx + dx * s, y, pose='walk', phase=u * 1.9 + ph, s=s)
            # the crowd behind them, closer to the camera, pressing on
            kc = c6_rise(u, t_crowd - 0.6, 1.2)
            for j, F in enumerate(crowd):
                d0 = -0.16 + 0.06 * (j % 3) + 0.01 * j
                dpc = min(dp - 0.1, d0 + 0.22 * ss(u / max(2.0, S.dur)))
                y, s = place(dpc)
                out += F.items(vx + cx_off[j] * (1 - dpc), y + 30 * (1 - kc), pose='walk', phase=u * 2.1 + j * 0.37, s=s,
                               a=kc)
            return out + hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


def d7902_carts(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'road', pre=True, tod='dawn', seed=124)
        ry = A['road_y']
        cx, cy = A['cart']
        t_lev = S.t(TM.w(79, 'on level ground'))
        sk.on(80)
        # a ruled level line under the carts with a spirit-level bubble: the ground is dead level
        sk.at(t_lev - 0.3)
        sets.dashed(sk, np.array([(220, ry + 84), (1700, ry + 84)]), dash=16, gap=10, w=2.0, dur=0.6)
        sk.at(t_lev + 0.2)
        V = cards._rect(900, ry + 100, 1020, ry + 130)
        sk.occ(V)
        sk.add(sets.closed(V), w=2.0, dur=0.3)
        sk.add(ell(960, ry + 115, 12, 8, 0, 8), w=1.6, dur=0.2)
        lab = c6_note('level ground', t_lev + 0.3, 1290, ry + 160, size=46, halo=True)
        strip = c6_strip(30.8, night=False)
        S.cam = c6_keys([(0.0, (1.1, 960, 640)), (S.dur, (1.16, 980, 660))])
        hud = c6_hud(S.cam, strip, lab)

        def dyn(u):
            return (fx.carts_items(u, cx - 420, ry + 70, s=1.5, amp=130, period=3.2, L=60)
                    + fx.carts_items(u + 1.1, cx + 380, ry + 76, s=1.6, amp=160, period=2.7, L=61) + hud(u))
        S.dyn = dyn
        S.night = A['night']
    return draw


def d7903_shore(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'shore', pre=True, tod='dawn', seed=125)
        sea_back = A['dyn']['sea']
        fish = A['fish']
        t_str = S.t(TM.w(79, 'leaving its creatures'))
        t_dry = S.t(TM.w(79, 'dry sand'))
        k_end = max(1.6, t_str - 0.2)
        figs = [cast.fish(j % 4) for j in range(len(fish))]
        fitems = [cast.figure_items(F, x, y, 0.9, 1 if j % 2 else -1, 'line', 60) for j, (F, (x, y)) in
                  enumerate(zip(figs, fish))]
        seal = c6_seal('seen', t_dry - 0.3)
        strip = c6_strip(31.0, night=False)
        S.cam = c6_keys([(0.0, (1.15, 960, 640)), (k_end, (1.2, 820, 820)), (S.dur, (1.3, 1260, 860))])
        hud = c6_hud(S.cam, strip, seal)

        def dyn(u):
            out = sea_back(u, min(1.0, u / k_end))
            for j, its in enumerate(fitems):
                a = c6_rise(u, t_str - 0.4 + 0.25 * j, 0.5)
                if a > 0:
                    # a small flap now and then
                    dy = -4 * max(0.0, math.sin(u * 3 + j * 1.7)) ** 8
                    out += ch0_alpha(ch0_shift(its, 0, dy), a)
            return out + hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


# =================================================================== p80: the black cloud; the map; both lanes
def _bank_items(u, k, x0=-80, x1=2000, y_base=700, h=420, L=30, cracks=1.0, seed=4):
    """the black bank low over the water, advancing (k 0..1: its height and darkness), ember cracks and pale flashes"""
    xs = np.linspace(x0, x1, 40)
    top = y_base - h * k * (0.75 + 0.25 * np.sin(xs / 160 + u * 0.7) * np.cos(xs / 90 - u * 0.4))
    P = np.vstack([np.stack([xs, top], 1), [(x1, y_base + 20), (x0, y_base + 20)]])
    out = [('w', P, (52, 42, 36), 0.8 * min(1.0, k * 1.4), L), ('w', P, SURGE, 0.35 * k, L + 0.01)]
    for j in range(5):
        xx = xs[4 + j * 7]
        out.append(('s', arc(xx, top[4 + j * 7] + 40, 60, 30, 190, 350, 10), 1.6, 0.6 * k, L + 0.02))
    if cracks > 0 and k > 0.3:
        box = (x0 + 200, y_base - h * k * 0.7, x1 - 200, y_base - 20)
        out += fx.cracks_items(u, box, k=cracks * k, seed=seed, L=L + 0.05)
        out += fx.lightning_items(u, (x0 + 300, y_base - h * k, x1 - 300, y_base - 40), k=0.8 * k, seed=seed, L=L + 0.06)
    return out


def d8001_bank(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'road', pre=True, tod='dawn', seed=124)
        ry = A['road_y']
        t_torn = S.t(TM.w(80, 'torn by'))
        mom = ch0_Fig('mother', 'back', s=0.9, L=60)
        boy = ch0_Fig('boy', 'back', s=0.86, L=61)
        strip = c6_strip(31.7, night=False)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.2, 1000, 500))])
        hud = c6_hud(S.cam, strip)

        def dyn(u):
            k = 0.25 + 0.75 * ss(u / max(2.0, S.dur))
            out = _bank_items(u, k, y_base=600, h=420, cracks=c6_rise(u, t_torn - 0.3, 0.8))
            out += mom.items(880, ry + 40, pose='stand') + boy.items(1010, ry + 40, pose='stand')
            return out + hud(u)
        S.dyn = dyn
        S.night = lambda u: A['night'] + 0.15 * ss(u / max(2.0, S.dur))
    return draw


def d8002_map(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.2, dur=1.4, seed=3)
        P = m['pts']
        t_8 = S.t(TM.w(80, "eight o'clock"))
        t_30 = S.t(TM.w(80, 'thirty kilometres'))
        vx, vy = P['vesuvius']
        mx, my = P['misenum']
        sk.on(70)
        cards.map_scale(sk, m, 'misenum', 'vesuvius', '30 km', t0=t_30 - 0.2)
        cap = c6_cap('about 8 am', t_8 + 0.1, sub='after Sigurdsson et al.: \u2018almost certainly\u2019', lift=0.3)
        S.cam = cards.safe_cam(c6_keys([(0.0, (1.2, vx - 40, vy + 40)), (S.dur, (1.3, (vx + mx) / 2, (vy + my) / 2 + 30))]),
                               [], area=cards.SAFE)
        hud = c6_hud(S.cam, cap)
        towards = (mx + 60, my + 80)

        def dyn(u):
            k = ss((u + 0.6) / max(2.5, S.dur - 0.5))
            # the broad far reach of the cloud: a wide, thinning tongue toward the cape, plus the fan over the south
            out = cards.map_fan(m, k=min(1.0, 0.6 + 0.4 * k), bearing=135, spread=60, length=360, L=58, dark=0.6)
            out += ch0_alpha(cards.map_tongue(m, k=k, to=towards, width=130, L=60), 0.5)
            return out + fx.slope_fire_items(u, [(vx, vy + 6, 12)], k=0.8, L=62) + hud(u)
        S.dyn = dyn
    return draw


def d8003_both(TM):
    def draw(S):
        sk = S.sk
        st = cards.clock_strip(sk, 'full', t0=-0.8, dur=0.8, hour=32.0, upto=13.0, deposit=1.0, lanes=LANES, both=True)
        sk.items = [it for it in sk.items if it[0] not in ('r', 'q')]       # the marker is drawn live below
        X = st['x']
        (ya0, yb0), (ya1, yb1) = st['lanes']
        marker = st['dyn']['marker']
        ink = st['dyn']['ink']
        n1 = c6_note('SEEN and GROUND: the same hour', 0.5, 960, 930, size=52, sub='30 km apart, about 8 am')
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.1, 1040, 560))])
        hud = c6_hud(S.cam, n1)

        def dyn(u):
            h = 30.6 + 1.4 * ss((u - 0.1) / 1.2)
            out = ink(h, 2.3)
            # the SEEN lane catches up with GROUND: one marker over both lanes
            return out + marker(u, h, 3.0) + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p81: her plea; the hands; the dark; off the road
def d8101_plea(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'road', pre=True, tod='dawn', seed=124)
        ry = A['road_y']
        t_run = S.t(TM.w(81, 'to run'))
        mom = ch0_Fig('mother', 'back', s=1.15, L=60)
        boy = ch0_Fig('boy', 'back', s=1.1, L=61)
        strip = c6_strip(31.85, night=False)
        S.cam = c6_keys([(0.0, (1.05, 960, 640)), (S.dur, (1.3, 940, 700))])
        hud = c6_hud(S.cam, strip)

        def dyn(u):
            out = _bank_items(u, 0.95, y_base=600, h=420, cracks=0.7)
            push = c6_rise(u, t_run - 0.4, 0.5)
            bx = 1000 + 70 * push
            out += mom.items(850, ry + 50, pose='hand_out' if push > 0.2 else 'stand')
            out += boy.items(bx, ry + 46, pose='turn' if push < 0.9 else 'stand')
            return out + hud(u)
        S.dyn = dyn
        S.night = A['night'] + 0.15
    return draw


def d8102_hands(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'road', pre=True, tod='dawn', seed=124)
        ry = A['road_y']
        t_f = S.t(TM.w(81, 'walk faster'))
        cache = {}

        def pair(q):
            if q not in cache:
                cache[q] = ch0_static(lambda s_: cast.hand_in_hand(s_, 0, 0, s=1.8, mode='wash', view='back', gap=150,
                                                                   pose='walk', phase=q / 12, layer=60), seed=11)
            return cache[q]
        seal = c6_seal('seen', t_f - 0.3)
        S.cam = c6_keys([(0.0, (2.0, 900, ry - 260)), (S.dur, (2.0, 1240, ry - 260))], clamp=True)
        hud = c6_hud(S.cam, seal)

        def dyn(u):
            sp = 60 + 120 * c6_rise(u, t_f - 0.3, 0.8)
            x = 820 + 60 * u + 120 * max(0.0, u - (t_f - 0.3)) * c6_rise(u, t_f - 0.3, 0.8)
            q = int(u * (1.6 + 1.4 * c6_rise(u, t_f - 0.3, 0.8)) * 12) % 12
            out = _bank_items(u, 0.95, y_base=600, h=560, cracks=0.6)
            return out + ch0_shift(pair(q), x, ry + 60) + hud(u)
        S.dyn = dyn
        S.night = A['night'] + 0.18
    return draw


def d8103_down(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'road', pre=True, tod='dawn', seed=124)
        ry = A['road_y']
        crowd = []
        rng = np.random.default_rng(3)
        for j in range(9):
            who = ('townsman', 'townswoman', 'servant', 'old')[j % 4]
            crowd.append((ch0_Fig(who, 'side', s=0.62, L=60 + j * 0.1, mode='sil', held='lamp' if j % 2 == 0 else None),
                          rng.uniform(0, 1), j))
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.0, 960, 640)), (S.dur, (1.1, 960, 420))])
        hud = c6_hud(S.cam, strip)
        T = max(2.0, S.dur)

        def dyn(u):
            k = ss(u / T)
            out = []
            # the bank comes down from behind and above: a curtain whose lower edge falls to the road
            xs = np.linspace(-80, 2000, 40)
            yb = -60 + (ry + 200) * k + 30 * np.sin(xs / 140 + u)
            P = np.vstack([[(-80, -100), (2000, -100)], np.stack([xs, yb], 1)[::-1]])
            out += [('w', P, (40, 32, 28), 0.85, 70), ('w', P, SURGE, 0.3, 70.01)]
            out += fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.4 + 0.8 * k, drift=0.3, pale=True, seed=9, L=72)
            for F, ph, j in crowd:
                x = (180 + 240 * j + 90 * u) % 2100 - 90
                out += F.items(x, ry + 50, pose='walk', phase=u * 1.8 + ph)
                if F.held == 'lamp':
                    lit = 1.0 - c6_rise(u, T * (0.25 + 0.12 * (j // 2)), 0.25)
                    if lit > 0.02:
                        out += fx.lamp_items(u, x + 30, ry - 110, r=70, k=lit, flame=True, L=63)
            return out + hud(u)
        S.dyn = dyn
        S.night = lambda u: 0.4 + 0.5 * ss(u / T)
    return draw


def d8104_off(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'roadside', pre=True, tod='black', seed=126)
        (s1x, s1y), (s2x, s2y) = A['seats']
        feet = A['feet']
        mom = ch0_Fig('mother', 'back', s=0.7, L=60)
        boy = ch0_Fig('boy', 'back', s=0.68, L=61)
        legs = [ch0_Fig(('townsman', 'townswoman', 'servant')[j % 3], 'side', s=0.95, L=70 + 0.1 * j, mode='sil')
                for j in range(6)]
        t_tr = S.t(TM.w(81, 'trampled'))
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.15, 960, 760)), (S.dur, (1.3, (s1x + s2x) / 2, 840))])
        hud = c6_hud(S.cam, strip, a=0.75)

        def dyn(u):
            out = []
            k = ss(u / max(1.5, t_tr - 0.4))
            for F, sx, sy, d in ((mom, s1x, s1y, 0.0), (boy, s2x, s2y, 0.2)):
                y = (feet + 10) + (sy - (feet + 10)) * k
                if k < 0.95:
                    out += F.items(sx + 60 * (1 - k), y, pose='walk', phase=u * 1.8 + d)
                else:
                    out += F.items(sx, sy - 24, pose='seated')
            # the crowd passing on the road behind them: legs and bodies as dark silhouettes, close and cut by the
            # top of the frame
            for j, F in enumerate(legs):
                x = (j * 360 + 260 * u) % 2400 - 240
                out += F.items(x, feet - 40, pose='walk', phase=u * 2.2 + j * 0.3, a=0.85)
            out += fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.8, drift=0.3, pale=True, seed=10, L=80)
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.88
    return draw


# =================================================================== p82: the Darkness; voices
def _dark_base(sk, room=False, seed=201):
    return sets.set_darkness(sk, 'black', pre=True, room_=room, seed=seed)


def d8201_room(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk, room=False)
        ash = A['dyn']['ash']
        cx, cy = 960, 600
        lx, ly = cx + 40, cy + 20
        # the small sealed room in pale line (dynamic, so it can fade once the lamp is out)
        room = [('p', sets.closed(cards._rect(cx - 260, cy - 180, cx + 260, cy + 180)), 2.0, 0.7, 50),
                ('p', seg((cx - 260, cy + 180), (cx - 360, cy + 260)), 1.6, 0.6, 50),
                ('p', seg((cx + 260, cy + 180), (cx + 360, cy + 260)), 1.6, 0.6, 50),
                ('p', seg((cx - 260, cy - 180), (cx - 360, cy - 260)), 1.6, 0.6, 50),
                ('p', seg((cx + 260, cy - 180), (cx + 360, cy - 260)), 1.6, 0.6, 50),
                ('p', sets.closed(cards._rect(cx - 60, cy - 10, cx + 60, cy + 180)), 1.6, 0.6, 50),
                ('p', smooth((cx - 30, cy + 40), (cx, cy + 30), (cx + 40, cy + 36)), 1.6, 0.7, 50)]
        t_moon = S.t(TM.w(82, 'moonless'))
        t_out = S.t(TM.w(82, 'put out'))
        # a cloudy, moonless night sky sketched in pale ink first, then struck: not that kind of dark
        sk.on(50)
        sk.at(0.2)
        for j in range(3):
            y = 240 + j * 40
            sk.pale(smooth((300 + j * 60, y), (600, y - 30), (900, y + 10), (1200, y - 20), (1560 - j * 40, y)), w=1.4,
                    a=0.6, dur=0.6)
        sk.at(t_moon + 0.3)
        sk.pale(seg((330, 330), (1540, 190)), w=2.4, a=0.8, dur=0.4)
        note = c6_note('\u2018a sealed room, the lamp put out\u2019', t_out - 0.6, 960, 930, size=52, sub='(our paraphrase)',
                       halo=False, glow=0.9)
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.1, 960, 580))])
        hud = c6_hud(S.cam, strip, a=0.5)
        hud_n = c6_hud(S.cam, note)

        def dyn(u):
            k = 1.0 - c6_rise(u, t_out - 0.1, 0.25)
            out = ash(u)
            ar = c6_rise(u, t_moon + 0.2, 0.8) * (1.0 - c6_rise(u, t_out + 0.3, 1.4))
            if ar > 0.01:
                out += ch0_alpha(room, ar)
            if k > 0.01:
                out += fx.lamp_items(u, lx, ly, r=150, k=k, flame=True, L=60)
            # the room itself fades after the lamp goes
            return out + hud(u) + hud_n(u)
        S.dyn = dyn
        S.night = lambda u: 0.93
        # pale layer of the room fades: compose takes pale strength from the items; fade by night is enough
    return draw


def _voice_marks(kind, x, y, s=1.0, seed=0):
    """a cluster of short pale strokes: 'tall' (women: long thin rising strokes), 'small' (children: short quick
    flicks, higher), 'broad' (men: thick low strokes)"""
    rng = np.random.default_rng(seed)
    out = []
    n = {'tall': 7, 'small': 9, 'broad': 5}[kind]
    for j in range(n):
        a = rng.uniform(-0.6, 0.6)
        r0 = rng.uniform(20, 40) * s
        L_ = {'tall': 90, 'small': 34, 'broad': 56}[kind] * s * rng.uniform(0.7, 1.2)
        w = {'tall': 2.2, 'small': 2.0, 'broad': 4.6}[kind]
        ang = -math.pi / 2 + a + (0 if kind != 'broad' else rng.uniform(-1.2, 1.2))
        p0 = (x + math.cos(ang) * r0, y + math.sin(ang) * r0)
        p1 = (x + math.cos(ang) * (r0 + L_), y + math.sin(ang) * (r0 + L_))
        out.append((p0, p1, w))
    return out


VOICES = [('tall', 420, 560, 'women'), ('small', 780, 760, 'children'), ('broad', 1180, 560, 'men'), ('tall', 1520, 800, None),
          ('small', 1300, 900, None), ('broad', 600, 920, None), ('small', 1650, 500, None)]


def _voices_items(u, t_on, L=60):
    out = []
    for j, (kind, x, y, _) in enumerate(VOICES):
        tj = t_on[j]
        if u < tj:
            continue
        a = c6_rise(u, tj, 0.3)
        # each cluster pulses as the voice rises and falls
        pulse = 0.6 + 0.4 * abs(math.sin(u * (2.2 + 0.3 * j) + j))
        for (p0, p1, w) in _voice_marks(kind, x, y, s=1.5, seed=j):
            P = np.array([p0, p1])
            mid = (P[0] + P[1]) / 2
            P = mid + (P - mid) * (0.7 + 0.3 * pulse)
            out.append(('p', P, w, 0.85 * a * pulse, L))
    return out


def d8202_voices(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk)
        ash = A['dyn']['ash']
        t_w = S.t(TM.w(82, 'women'))
        t_c = S.t(TM.w(82, 'children'))
        t_m = S.t(TM.w(82, 'men shouting'))
        t_on = [t_w, t_c, t_m, t_m + 0.5, t_m + 0.8, t_m + 1.1, t_m + 1.3]
        strip = c6_strip(32.0, night=True)
        labs = [c6_note(VOICES[j][3], tt + 0.1, VOICES[j][1], VOICES[j][2] + 70, size=46, halo=False, glow=0.85)
                for j, tt in enumerate((t_w, t_c, t_m))]
        S.cam = c6_keys([(0.0, (1.3, 480, 560)), (t_c, (1.3, 780, 680)), (t_m, (1.2, 1150, 600)), (S.dur, (1.05, 1000, 600))])
        hud = c6_hud(S.cam, strip, a=0.5)
        hud_l = c6_hud(S.cam, *labs)
        S.dyn = lambda u: ash(u) + _voices_items(u, t_on) + hud(u) + hud_l(u)
        S.night = 0.93
    return draw


def d8203_calling(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk)
        ash = A['dyn']['ash']
        t_on = [-5.0] * len(VOICES)
        t_v = S.t(TM.w(82, 'only by voice'))
        links = [(0, 5), (2, 4), (1, 3), (6, 2)]
        note = c6_note('knowing each other by voice', t_v - 0.2, 960, 960, size=52, halo=False, glow=0.9)
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.15, 520, 640)), (S.dur, (1.15, 1400, 580))])
        hud = c6_hud(S.cam, strip, a=0.5)
        hud_n = c6_hud(S.cam, note)
        T = max(2.0, S.dur - 0.6)

        def dyn(u):
            out = ash(u) + _voices_items(u, t_on)
            for j, (a, b) in enumerate(links):
                k = c6_rise(u, j * T / len(links) * 0.8, T / len(links))
                if k <= 0:
                    continue
                pa = np.array(VOICES[a][1:3], float)
                pb = np.array(VOICES[b][1:3], float)
                n = np.array([-(pb - pa)[1], (pb - pa)[0]]) / (np.hypot(*(pb - pa)) + 1e-9)
                C = smooth(pa, (pa + pb) / 2 + n * 90, pb)
                d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
                n_ = max(2, int(len(C) * k))
                out += c6_dotted([('s', C[:n_], 1.6, 0.8, 58)], dash=9, gap=9, w=1.8, a=0.8, kind='p')
                if k > 0.98:
                    out.append(('p', ell(pb[0], pb[1] - 40, 60, 60, 0, 10), 1.4, 0.5, 58))
            return out + hud(u) + hud_n(u)
        S.dyn = dyn
        S.night = 0.93
    return draw


# =================================================================== p83: prayers; raised hands; no gods
def d8301_kneel(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk)
        ash = A['dyn']['ash']
        kn = _fig_static('townswoman', 'kneel', 'side', 900, 820, 1.4, mode='pale', L=60)
        kr = _fig_static('townswoman', 'raise_hands', 'side', 900, 820, 1.4, mode='pale', L=60)
        t_d = S.t(TM.w(83, 'pray for death'))
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.0, 960, 600)), (S.dur, (1.25, 960, 640))])
        hud = c6_hud(S.cam, strip, a=0.5)

        def dyn(u):
            a = c6_rise(u, 0.1, 0.8)
            return ash(u) + ch0_alpha(kn, a * 0.9) + hud(u)
        S.dyn = dyn
        S.night = 0.93
    return draw


def d8302_hands(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk)
        ash = A['dyn']['ash']
        rng = np.random.default_rng(21)
        people = []
        for j in range(13):
            x = 160 + j * 135 + rng.uniform(-30, 30)
            y = 700 + rng.uniform(0, 260)
            s = 0.45 + (y - 700) / 260 * 0.25
            who = ('townsman', 'townswoman', 'old', 'servant')[j % 4]
            up = _fig_static(who, 'raise_hands', 'side', x, y, s, f=1 if j % 2 else -1, mode='pale', L=60)
            dn = _fig_static(who, 'stand', 'side', x, y, s, f=1 if j % 2 else -1, mode='pale', L=60)
            people.append((up, dn, rng.uniform(0, 1.2), j % 3 == 1))
        t_g = S.t(TM.w(83, 'to the gods'))
        seal = c6_seal('seen', t_g + 0.2)
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.15, 700, 760)), (S.dur, (1.15, 1220, 760))])
        hud = c6_hud(S.cam, strip, a=0.5)
        hud_s = c6_hud(S.cam, seal)

        def dyn(u):
            out = ash(u)
            for up, dn, d, lowers in people:
                a = c6_rise(u, d * 0.8, 0.6) * 0.85
                if a <= 0:
                    continue
                if lowers and u > t_g + 0.8 + d:
                    out += ch0_alpha(dn, a * 0.8)
                else:
                    out += ch0_alpha(up, a)
            return out + hud(u) + hud_s(u)
        S.dyn = dyn
        S.night = 0.93
    return draw


def d8303_empty(TM):
    def draw(S):
        sk = S.sk
        A = _dark_base(sk)
        ash = A['dyn']['ash']
        rng = np.random.default_rng(21)
        people = []
        for j in range(13):
            x = 160 + j * 135 + rng.uniform(-30, 30)
            y = 700 + rng.uniform(0, 260)
            s = 0.45 + (y - 700) / 260 * 0.25
            who = ('townsman', 'townswoman', 'old', 'servant')[j % 4]
            up = _fig_static(who, 'raise_hands', 'side', x, y, s, f=1 if j % 2 else -1, mode='pale', L=60)
            people.append((up, rng.uniform(0, 1.0)))
        t_ng = S.t(TM.w(83, 'no gods left'))
        t_last = S.t(TM.w(83, 'the last'))
        n1 = c6_note('\u2018no gods left\u2019', t_ng, 960, 470, size=60, sub='(our paraphrase)', halo=False, glow=0.9)
        n2 = c6_note('the last, endless night', t_last + 0.2, 960, 660, size=52, halo=False, glow=0.85)
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.1, 1220, 760)), (S.dur, (1.0, 960, 560))])
        hud = c6_hud(S.cam, strip, a=0.5)
        hud_n = c6_hud(S.cam, n1, n2)

        def dyn(u):
            out = ash(u)
            for j, (up, d) in enumerate(people):
                a = 0.85 * (1 - c6_rise(u, 0.3 + d * max(1.0, t_ng - 0.5), 0.8))
                if a > 0.01:
                    out += ch0_alpha(up, a)
            return out + hud(u) + hud_n(u)
        S.dyn = dyn
        S.night = 0.93
    return draw


# =================================================================== p84: shaking off the ash; the dull sun; snow
def d8401_shake(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'roadside', pre=True, tod='black', seed=126)
        (s1x, s1y), (s2x, s2y) = A['seats']
        mom = ch0_Fig('mother', 'back', s=0.8, L=60, mode='grey')
        boy = ch0_Fig('boy', 'back', s=0.78, L=61, mode='grey')
        t_up = S.t(TM.w(84, 'standing up'))
        t_bur = S.t(TM.w(84, 'or be buried'))
        strip = c6_strip(32.0, night=True)
        S.cam = c6_keys([(0.0, (1.3, (s1x + s2x) / 2, s1y - 120)), (S.dur, (1.4, (s1x + s2x) / 2, s1y - 100))])
        hud = c6_hud(S.cam, strip, a=0.6)
        gy = s1y + 10

        def drift_items(m):
            xs = np.linspace(-40, 1960, 50)
            top = gy - m * 135 + 4 * np.sin(xs * 0.05)
            P = np.vstack([np.stack([xs, top], 1), [(1960, 1120), (-40, 1120)]])
            return [('f', P, 1.0, 66), ('w', P, PUMICE_G, 0.75, 66), ('s', np.stack([xs, top], 1), 1.4, 0.5, 66.01)]

        def dyn(u):
            out = fx.ash_items(u, (-40, -40, 1960, 1120), dens=1.4, drift=0.25, pale=True, seed=11, L=80, speed=70)
            # stand at 'standing up', shake (alternate the arm), sit; again at 'buried'
            up = (t_up - 0.3 < u < t_up + 1.6) or (t_bur - 0.2 < u < t_bur + 1.4)
            for F, x, y, d in ((mom, s1x, s1y, 0.0), (boy, s2x, s2y, 0.15)):
                if up:
                    pose = 'gesture' if int((u + d) * 4) % 2 else 'stand'
                    out += F.items(x, y + 6, pose=pose)
                    # shaken grey falling from the shoulders
                    for j in range(5):
                        yy = y - 220 * F.s + ((u * 160 + j * 37) % 200)
                        out.append(('w', ellpoly(x - 40 + j * 20, yy, 5, 5, 6), PUMICE_W, 0.7, 70))
                else:
                    out += F.items(x, y - 24, pose='seated')
            m = 0.08 + 0.25 * ss(u / max(2.0, S.dur))
            out += drift_items(m)
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.86
    return draw


def d8402_sun(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'sky', pre=True, tod='greyday', seed=127)
        sx, sy = A['sun']
        t_day = S.t(TM.w(84, 'a real day'))
        t_ecl = S.t(TM.w(84, 'eclipse'))
        n1 = c6_note('a sun as dull as in an eclipse', t_ecl - 0.3, 960, 930, size=50)
        strip = c6_strip(32.0, night=False)
        S.cam = c6_keys([(0.0, (1.15, 960, 800)), (t_day, (1.12, 960, 640)), (S.dur, (1.25, sx, sy + 80))])
        hud = c6_hud(S.cam, strip, n1)
        T = max(2.0, t_day + 0.5)

        def dyn(u):
            k = ss(u / T)
            # smoke bands drifting across, thinning
            out = []
            for j in range(4):
                y = 300 + j * 150
                xs = np.linspace(-80, 2000, 30)
                top = y + 30 * np.sin(xs / 200 + u * 0.3 + j)
                P = np.vstack([np.stack([xs + 40 * u * (1 + j * 0.3), top], 1), np.stack([xs[::-1] + 40 * u * (1 + j * 0.3), top[::-1] + 120], 1)])
                out.append(('w', P, SMOKE, 0.35 * (1 - 0.6 * k), 40))
            return out + hud(u)
        S.dyn = dyn
        S.night = lambda u: 0.85 * (1 - ss(u / T)) + 0.08
    return draw


def d8403_snow(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'landscape', pre=True, tod='greyday', seed=128)
        px, py = A['pair']
        mom = ch0_Fig('mother', 'back', s=0.42, L=60)
        boy = ch0_Fig('boy', 'back', s=0.4, L=61)
        t_snow = S.t(TM.w(84, 'as if in snow'))
        n1 = c6_note('buried in ash as if in snow', t_snow - 0.4, 960, 930, size=50)
        strip = c6_strip(32.0, night=False)
        S.cam = c6_keys([(0.0, (1.6, px, py - 100)), (S.dur, (1.0, 960, 560))])
        hud = c6_hud(S.cam, strip, n1)

        def dyn(u):
            return (mom.items(px - 30, py + 10, pose='stand') + boy.items(px + 30, py + 10, pose='stand')
                    + fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.25, drift=0.2, pale=True, seed=12, L=80, speed=30) + hud(u))
        S.dyn = dyn
        S.night = A['night']
    return draw


# =================================================================== p85: home; the years; Tacitus
def d8501_home(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'courtyard', pre=True, tod='greyday', seed=122)
        (sxm, sym), (sxb, syb) = A['seats']
        sk.on(30)
        # ash on the sea wall's top and on the floor
        sets.pumice_heap(sk, -40, 1960, 622, 16)
        sets.deposit(sk, -40, 1960, 960, 0.12, 135.0, layer=9, seed=4, fill_to=1100)
        mom = ch0_Fig('mother', 'back', s=0.9, L=60)
        boy = ch0_Fig('boy', 'back', s=0.86, L=61)
        t_news = S.t(TM.w(85, 'news of his uncle'))
        strip = c6_strip(32.0, night=False)
        S.cam = c6_keys([(0.0, (1.0, 960, 560)), (S.dur, (1.22, (sxm + sxb) / 2, 700))])
        hud = c6_hud(S.cam, strip)

        def dyn(u):
            k = ss(u / max(1.5, t_news))
            x0 = sxm - 120 - 140 * (1 - k)
            out = mom.items(x0, 990, pose='walk' if k < 0.97 else 'stand', phase=u * 1.5)
            out += boy.items(x0 + 150, 992, pose='walk' if k < 0.97 else 'rail', phase=u * 1.5 + 0.4)
            out += fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.15, drift=0.2, pale=True, seed=13, L=80, speed=25)
            return out + hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


def d8502_years(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'chest', t0=-1.0, pre=False, dur=1.0, ink_from=0.7, seed=142)
        nts = A['notches']
        sk.on(60)
        # years under some notches: 79 at the first, then each tenth
        labels = [(0, '79'), (10, '89'), (20, '99'), (len(nts) - 1, 'about 106 to 108')]
        T = max(2.0, S.dur - 0.8)
        for j, lab in labels:
            x, y = nts[j]
            sk.at(0.2 + T * j / (len(nts) - 1))
            cards._text(sk, lab, x if j < len(nts) - 1 else x - 180, y - 40, size=44, font='serif_i', dur=0.4)
        S.cam = c6_keys([(0.0, (1.5, nts[0][0] + 300, 860)), (S.dur, (1.5, nts[-1][0] - 300, 860))])
        hud_lines = []

        def dyn(u):
            # a moving pointer under the notches as the years pass
            k = min(1.0, u / T)
            i = int(k * (len(nts) - 1))
            x, y = nts[i]
            return [('s', np.array([(x, y + 50), (x, y + 74)]), 3.0, 0.9, 70),
                    ('s', np.array([(nts[0][0], y + 50), (x, y + 50)]), 1.4, 0.6, 70)]
        S.dyn = dyn
        S.night = 0.0
    return draw


def _plain_desk(sk, y=360):
    """the desk surface and wall of S13 without a prop (sets._desk_surface needs a set run)"""
    sk.on(1)
    P = cards._rect(-40, y, 1960, 1110)
    sk.occ(P)
    sk.add(seg((-40, y), (1960, y)), w=3.0)
    for k in range(7):
        sk.add(ink2.wave(-40, 1960, y + 60 + 64 * k, 2, 240), w=0.9, a=0.28, dur=0.05)
    sk.wash(P, WOOD, 0.42)
    Wl = cards._rect(-40, -40, 1960, y)
    sk.wash(Wl, PLASTER, 0.35)


def d8503_letter(TM):
    def draw(S):
        sk = S.sk
        sk.at(-1.0)
        _plain_desk(sk)
        cards._fit(sk, 0, -1.0, 0.5, stretch=False)
        lx, ly = 900, 720
        t_tac = S.t(TM.w(85, 'Tacitus'))
        t_asks = S.t(TM.w(85, 'asks him'))
        t_25 = S.t(TM.w(85, 'twenty-five years'))
        # at 'asks him' the packet lies open: the letter's leaf inks where it lay
        sk.on(20)
        sk.at(t_asks)
        i0 = len(sk.items)
        sets.written_leaf(sk, lx, ly, 820, 520, rows=10, seed=31, col=CREAMW, ang=-0.02)
        cards._fit(sk, i0, t_asks, 1.2, stretch=False)
        sk.on(40)
        cap = c6_cap('a letter from TACITUS', t_tac + 0.1)
        n25 = c6_note('more than 25 years later', t_25, 1380, 200, size=50)
        S.cam = c6_keys([(0.0, (1.2, 1200, ly - 40)), (t_asks, (1.25, lx + 80, ly - 30)), (S.dur, (1.35, lx + 40, ly - 10))])
        hud = c6_hud(S.cam, cap, n25)

        def pk(s_):
            s_.on(60)
            Rr = cards._rect(-200, -80, 200, 80)
            s_.occ(Rr)
            s_.add(sets.closed(Rr), w=2.6)
            s_.wash(Rr, CREAMW, 0.85)
            s_.add(seg((-200, 0), (200, 0)), w=1.6)
            s_.add(seg((-40, -80), (-40, 80)), w=1.6)
            s_.wash(ellpoly(-40, 0, 20, 18, 14), (150, 110, 80), 0.85)
            s_.add(ell(-40, 0, 20, 18, 0, 8), w=1.4)
        fold = ch0_static(pk, seed=3)

        def dyn(u):
            k = ss(u / max(0.8, t_asks - 0.2))
            x = 2150 + (lx + 40 - 2150) * k
            a = 1.0 - c6_rise(u, t_asks, 0.5)
            out = []
            if a > 0.01:
                out += ch0_alpha(ch0_shift(fold, x, ly - 20 + 30 * (1 - k)), a)
            return out + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


# =================================================================== p86: memory, not a transcript
def d8601_ghost(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'letter', pre=True, seed=144)
        lx, ly = A['letter']
        rows = A['rows']
        sk.on(40)
        cast.big_hand(sk, lx + 300, rows[-2] + 30 if len(rows) > 1 else ly, s=1.0, pose='write', dressing='old', tool='pen',
                      ang=-0.2, dur=0.3)
        t_forty = S.t(TM.w(86, 'in his forties'))
        t_17 = S.t(TM.w(86, 'he was seventeen'))
        cap = c6_cap('written 27 to 29 years on', t_forty)
        t_wr = S.t(TM.w(86, 'writing about'))
        S.cam = c6_keys([(0.0, (1.1, lx + 120, ly - 20)), (t_wr, (1.3, lx, ly - 80)), (S.dur, (1.45, lx - 40, ly - 110))])
        hud = c6_hud(S.cam, cap)
        gx, gy = lx - 40, ly - 90
        cache = {}

        def ghost(q):
            # the remembered terrace: a parapet line, the far mountain, the boy from behind; each redraw differs a little
            if q not in cache:
                rng = np.random.default_rng(q)
                def fn(s_):
                    s_.on(70)
                    j = lambda: rng.uniform(-8, 8)
                    s_.add(smooth((gx - 340 + j(), gy + 110 + j()), (gx, gy + 104 + j()), (gx + 340 + j(), gy + 112 + j())), w=2.0, a=0.6)
                    s_.add(smooth((gx - 340, gy + 130 + j()), (gx + 340, gy + 134 + j())), w=1.4, a=0.45)
                    s_.add(smooth((gx + 30 + j(), gy + 20), (gx + 150 + j(), gy - 70 + j()), (gx + 290 + j(), gy + 16)), w=1.8, a=0.55)
                    s_.add(smooth((gx + 148 + j(), gy - 72), (gx + 140 + j(), gy - 160), (gx + 170 + j(), gy - 220)), w=1.4, a=0.45)
                    F = cast.figure('boy', 'stand', view='back', held='scroll')
                    cast.put(s_, F, gx - 120 + j(), gy + 120, s=0.72 + rng.uniform(-0.03, 0.03), mode='dotted', a=0.7, layer=71)
                cache[q] = ch0_static(fn, seed=q)
            return cache[q]

        def dyn(u):
            q = int(u / 1.4)
            a = c6_rise(u, 0.4, 0.8) * (0.55 + 0.45 * c6_rise(u, t_17 - 0.5, 0.8))
            return ch0_alpha(ghost(q), a) + hud(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


def d8602_letters(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'two_letters', pre=True, seed=145)
        lx, ly = A['left']
        rx, ry = A['right']
        t_tr = S.t(TM.w(86, 'not a transcript'))
        sk.on(60)
        for j, (x, y) in enumerate(((lx, ly), (rx, ry))):
            sk.at(0.3 + 0.5 * j)
            # a cord across, and a clay seal
            sk.add(seg((x - 300, y + 120), (x + 300, y + 110)), w=2.0, dur=0.3)
            sk.wash(ellpoly(x + 180, y + 116, 26, 22, 16), (150, 110, 80), 0.85, dur=0.3)
            sk.add(ell(x + 180, y + 116, 26, 22, 0, 8), w=1.6, dur=0.2)
        lab = c6_note('Letters 6.16 and 6.20', 0.6, 960, 230, size=54)
        seal = ch0_hud(lambda s_: cards.seal(s_, 'seen', x=1500, y=760, r=110, t0=t_tr - 0.5, ang=-0.08,
                                             note='and remembered'), seed=7)
        S.cam = c6_keys([(0.0, (1.15, lx + 80, ly)), (t_tr - 0.8, (1.12, rx - 80, ly)), (S.dur, (1.0, 960, 540))])
        hud = c6_hud(S.cam, lab, seal)
        S.dyn = hud
        S.night = 0.0
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph: c6_cut(TM, k, ph)
    return [
        cards.hour_shot(TM.card_start(76), 'VI'),
        Shot(TM.card_end(76), d7601_map(TM), name='7601 map: back across the bay to Misenum', seed=761),
        Shot(W_(76, 'because everything'), d7602_rewind(TM), name='7602 strip: SEEN wound back to the evening', seed=762),
        Shot(TM.sent_end(76, 1), d7603_window(TM), name='7603 the lit window: Letters 6.20', seed=763),
        Shot(TM.ps(77) - 0.3, d7701_panels(TM), name='7701 worked, bathed, ate, slept badly', seed=771),
        Shot(TM.sent_end(77, 1), d7702_courtyard(TM), name='7702 the tremors: out to the courtyard', seed=772),
        Shot(W_(77, 'where he called'), d7703_livy(TM), name='7703 reading Livy', seed=773),
        Shot(TM.ps(78) - 0.3, d7801_friend(TM), name='7801 the friend from Spain', seed=781),
        Shot(W_(78, 'and the boy too'), d7802_hand(TM), name='7802 the hand stays on the scroll', seed=782),
        Shot(TM.sent_end(78, 1), d7803_desk(TM), name='7803 courage or foolishness', seed=783),
        Shot(TM.ps(79) - 0.3, d7901_street(TM), name='7901 first light: out of the town', seed=791),
        Shot(W_(79, 'Outside it'), d7902_carts(TM), name='7902 carts on level ground', seed=792),
        Shot(W_(79, 'and the sea'), d7903_shore(TM), name='7903 the sea drawn back', seed=793),
        Shot(TM.ps(80) - 0.3, d8001_bank(TM), name='8001 the black cloud over the water', seed=801),
        Shot(TM.sent_end(80, 1), d8002_map(TM), name='8002 map: about 8 am, toward the cape', seed=802),
        Shot(W_(80, 'seen from'), d8003_both(TM), name='8003 strip: both lanes, the same hour', seed=803),
        Shot(TM.ps(81) - 0.3, d8101_plea(TM), name='8101 she pushes him on', seed=811),
        Shot(W_(81, 'he takes her hand'), d8102_hands(TM), name='8102 hand in hand, faster', seed=812),
        Shot(TM.sent_end(81, 1), d8103_down(TM), name='8103 the dark comes down', seed=813),
        Shot(W_(81, 'and he pulls'), d8104_off(TM), name='8104 off the road', seed=814),
        Shot(TM.ps(82) - 0.3, d8201_room(TM), name='8201 a sealed room, the lamp put out', seed=821),
        Shot(TM.sent_end(82, 1), d8202_voices(TM), name='8202 voices in the dark', seed=822),
        Shot(W_(82, 'families calling'), d8203_calling(TM), name='8203 knowing each other by voice', seed=823),
        Shot(TM.ps(83) - 0.3, d8301_kneel(TM), name='8301 some pray for death', seed=831),
        Shot(TM.sent_end(83, 1), d8302_hands(TM), name='8302 hands raised to the gods', seed=832),
        Shot(W_(83, 'decide that'), d8303_empty(TM), name='8303 no gods left', seed=833),
        Shot(TM.ps(84) - 0.3, d8401_shake(TM), name='8401 shaking off the ash', seed=841),
        Shot(TM.sent_end(84, 1), d8402_sun(TM), name='8402 the dull sun', seed=842),
        Shot(W_(84, 'over a landscape'), d8403_snow(TM), name='8403 ash like snow', seed=843),
        Shot(TM.ps(85) - 0.3, d8501_home(TM), name='8501 back at Misenum, waiting', seed=851),
        Shot(TM.sent_end(85, 1), d8502_years(TM), name='8502 the years pass', seed=852),
        Shot(W_(85, 'until the historian'), d8503_letter(TM), name='8503 a letter from Tacitus', seed=853),
        Shot(TM.ps(86) - 0.3, d8601_ghost(TM), name='8601 the memory over the page', seed=861),
        Shot(W_(86, 'it is precious'), d8602_letters(TM), name='8602 SEEN, and remembered', seed=862),
    ]

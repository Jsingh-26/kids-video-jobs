"""Myths in Ink, film 2 (Ragnarok): CHAPTER VI 'The Green Earth' (parts p60-p72; the card before p60).

The earth rises green from the waves (the accent green returns: the film's second and last colour), the eagle
fishing under the falls, the young gods finding the gold playing pieces on Idavoll, Balder and Hod coming back, Lif
and Lifthrasir in Hoddmimir's wood, the sun's daughter riding (the ochre comes back to the film here), then the
commentary: who held the pen, the four echoes of the Bible's last book, the 'mighty lord' stanza (card, then a dotted
empty outline), the two copies, the versions tables, the map of neighbours, Gosforth's two faces, the narrow middle
ground, and the dividing line nobody can draw.

Light: from p31 to p66 the film stays umber (no ochre). The new-earth pictures p60-p65 are a sunless, softly umber
day (night 0.24-0.3) in which the green is the only colour; at p66 the daughter-sun rides and the night lifts to 0 as
the ochre washes of her sky bleed in. Cards and desk are plain paper.

Shots (every time from TM; ids follow the plan's shot list where they match it):
  card VI        chapter card
  601 (124)      the dark empty water; one more thing she sees: land breaks the surface
  602 (124/125)  the earth rises, running with water; the GREEN spreads up its slopes; strip: Voluspa 59, 1-2
  603 (126)      the falls on the new earth; the eagle crosses; strip: Voluspa 59, 3-4
  604 (127)      under the fall: the eagle stoops, strikes the pool and rises with a fish
  605 (128)      Idavoll: Vidar, Vali, then Modi and Magni with Thor's hammer walk in; names lettered as spoken
  606 (129)      they talk; the camera goes down into the grass: the gold playing pieces; a hand lifts one
  607 (131)      quote card: Voluspa 62, 1-2
  608 (130)      Balder and Hod come over the rise, Balder's hand on Hod's arm
  609 (132)      Hoddmimir's wood: the pair crouched in the hollow; fire and snow pass outside; LIF / LIFTHRASIR
  610 (133)      quote card: Vafthrudnismal 45
  611 (134)      a leaf with a bead of dew; the bead runs off into a cupped hand
  612 (135)      the pair walk out onto the green slope and stand still; the many in lighter line behind them
  613 (136)      memory, umber: the sun and her driver, the wolf behind; a small bright disc beside hers
  614 (137)      the daughter drives her disc up her mother's road; the ochre returns; strip: Vafthrudnismal 47
  615 (138)      the desk: the quill and the tiny cross in the margin (who held the pen)
  616 (139)      four echoes inked as named: a world burned, a hall roofed with gold, a god returns, the last book
  617 (new)      three parts: I II III, the first lettered
  618 (140)      quote card: Voluspa 65 (Hauksbok only), the small H in the margin
  619 (141)      above the green earth an empty high seat begun in dotted line, never finished
  620 (142)      the two copies: the gap ringed in the Codex Regius, the stanza ringed in the later book
  621 (143)      versions: the mighty one (R no / H yes / Snorri not quoted)
  622 (new)      the dotted outline fades; the green earth stays (the rebirth does not depend on it)
  623 (144)      versions: the earth rises again (R yes / H yes / Vafthrudnismal yes), a green leaf each
  624 (146)      map: heathen and Christian neighbours (tracks and crosses inked as spoken)
  625 (147)      Gosforth, both faces side by side: the Loki panel, then the Crucifixion
  626 (new)      the narrow middle ground between two struck-out extremes
  627 (148)      the ruler on a page of verse: a pen starts the dividing line, wavers and stops (runs to ch7)

Helpers added here (the kit lacked them): ch6_retime (piecewise retiming of inked items onto the words),
ch6_shift (move dynamic items), ch6_Overlay (a strip / caption fixed to the screen under a moving camera),
ch6_Loop (cached walk cycles moved per frame), ch6_Earth (the rising green land: several masses, water running off,
the green bleeding up the slopes, accent grass and a green ridge line, the light lifting), ch6_emblem_* (the four
echoes), ch6_ground_front (a near hill in front of figures coming over a rise).
"""
import math
import numpy as np
import myth
import cast
import beasts
import sets
import cards
import stone
from ch5 import ch5_umber_shot, ch5_head, ch5_timber_items, ch5_sea_motion
from myth import Shot, drift, env, ss
from ink2 import (Sketch, at_time, seg, poly, arc, ell, ellpoly, smooth, quad, bez, rot, GLOW, HIC, cut,
                  clip_poly_below)
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, FIRE, EMBER, GREENW,
                 GOLDH, SKIN)

W, H = 1920, 1080
NIGHT_NEW = 0.48          # the new earth under the umber sky until the daughter rides (p60-p65; fix round 1)
UMBER_CARD = 0.4         # cards in the umber stretch (until shot 614)


# =================================================================== helpers
def ch6_retime(sk, i0, keys, i1=None):
    """retime items i0..i1 through a piecewise-linear map of times keys [(old, new), ...] (both ascending): the
    start and the end of each item are mapped, so inking that was laid out evenly lands on the words"""
    ko = np.array([k[0] for k in keys], float)
    kn = np.array([k[1] for k in keys], float)
    i1 = len(sk.items) if i1 is None else i1
    out = []
    for it in sk.items[i0:i1]:
        a, d = it[-2], it[-1]
        na = float(np.interp(a, ko, kn))
        nb = float(np.interp(a + d, ko, kn))
        out.append(it[:-2] + (na, max(0.0, nb - na)))
    sk.items[i0:i1] = out


def ch6_strip(sk, lines, ref, t_text, t_end, lift=0.0, y=930):
    """a quote strip whose band rules go down just before t_text, whose words are lettered from t_text to t_end
    (as they are spoken) and whose reference follows"""
    i0 = len(sk.items)
    D = 10.0
    cards.quote_strip(sk, lines, ref, t0=0.0, dur=D, lift=lift, y=y)
    # quote_strip's own layout at dur D: rules 0-0.2D, words 0.2D-0.7D, reference about 0.7D-0.8D
    a = max(0.0, t_text - 0.5)
    ch6_retime(sk, i0, [(0.0, a), (0.2 * D, t_text), (0.7 * D, max(t_text + 0.8, t_end)),
                        (D, max(t_text + 1.4, t_end + 0.8))])


def ch6_card(sk, shot, cues, t_ref, band=1.0, pre=False):
    """a quote card (cards.QUOTES[shot]) with the band inked in `band` s from 0, each quoted line lettered from its
    cue (shot times, one per line) and the reference, translator and green rule at t_ref"""
    i0 = len(sk.items)
    cards.quote_from_plan(sk, shot, t0=0.0, dur=10.0)
    items = sk.items[i0:]
    lines = cards.QUOTES[shot][1]
    out = []
    k = 0
    for it in items:
        if it[0] == 't':
            txt = it[1]['txt']
            if txt == 'H':                       # the margin letter of shot 140 comes with the first line
                out.append(it[:-2] + (cues[0], 0.2))
                continue
            if k < len(lines):
                n = len(txt)
                d = min(2.6, max(0.8, 0.055 * n))
                if k + 1 < len(cues):
                    d = min(d, max(0.6, cues[k + 1] - cues[k] - 0.1))
                out.append(it[:-2] + (cues[min(k, len(cues) - 1)], d))
                k += 1
                continue
            out.append(it[:-2] + (t_ref, min(0.4, it[-1])))
            continue
        if it[0] == 'r':                                # the green rule under the reference
            out.append(it[:-2] + (t_ref + 0.3, min(0.4, it[-1])))
            continue
        # band and furniture: squeezed into [0, band] (pre: already there at the cut)
        if pre:
            out.append(it[:-2] + (-1.0, 0.0))
            continue
        a, d = it[-2], it[-1]
        f = band / 3.2
        out.append(it[:-2] + (min(band, a * f), max(0.02, d * f)))
    sk.items[i0:] = out


def ch6_pre_before(sk, i0, T):
    """items i0.. that start before shot time T are there at the first frame (a card's band and heading)"""
    for k in range(i0, len(sk.items)):
        it = sk.items[k]
        if it[-2] < T:
            sk.items[k] = it[:-2] + (-1.0, 0.0)


def ch6_pre(sk, i0, i1=None):
    """items i0..i1 fully drawn at the shot's first frame"""
    myth.predrawn(sk, i0, i1)


def ch6_shift(items, dx, dy=0.0, k=1.0, c=(0.0, 0.0)):
    """move (and optionally scale by k about c) dynamic items"""
    out = []
    c = np.asarray(c, float)
    for it in items:
        if it[0] == 't':
            p = dict(it[1])
            p['x'] = (p['x'] - c[0]) * k + c[0] + dx
            p['y'] = (p['y'] - c[1]) * k + c[1] + dy
            p['size'] = p['size'] * k
            out.append(('t', p) + tuple(it[2:]))
        else:
            P = (np.asarray(it[1], float) - c) * k + c + (dx, dy)
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] * k) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
    return out


def ch6_fade(items, a):
    """dynamic items with their alpha multiplied by a"""
    out = []
    for it in items:
        if it[0] in ('s', 'r'):
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 'w':
            out.append(it[:3] + (it[3] * a,) + it[4:])
        elif it[0] == 't':
            out.append(it[:2] + (it[2] * a,) + it[3:])
        else:
            out.append(it[:2] + (it[2] * a,) + it[3:])
    return out


class ch6_Overlay:
    """lettering (a quote strip, a caption) laid out for the screen at cam (1, 960, 540) that stays fixed to the
    screen while the camera moves: its visible items are mapped back into world coords each frame"""

    def __init__(self, seed=3):
        self.sk = Sketch(seed)

    def items(self, u, cam):
        z, cx, cy = cam(u) if callable(cam) else cam
        out = []
        for it in at_time(self.sk.items, u):
            if it[0] == 't':
                p = dict(it[1])
                p['x'] = (p['x'] - W / 2) / z + cx
                p['y'] = (p['y'] - H / 2) / z + cy
                p['size'] = p['size'] / z
                p['track'] = p.get('track', 0) / z
                out.append(('t', p) + tuple(it[2:]))
                continue
            P = (np.asarray(it[1], float) - (W / 2, H / 2)) / z + (cx, cy)
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] / z) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return out


class ch6_Loop:
    """something whose look cycles (a walk): draw(sk, ph) inks it at the origin for phase ph (0..1); each of nph
    phases is built once and moved per frame (cheap for several walkers)"""

    def __init__(self, draw, nph=10, period=1.15, seed=7):
        self.draw, self.nph, self.per, self.seed = draw, nph, period, seed
        self.cache = {}

    def phase_items(self, k):
        if k not in self.cache:
            sk = Sketch(self.seed)
            sk.at(-50.0)
            self.draw(sk, k / self.nph)
            self.cache[k] = at_time(sk.items, 1e9)
        return self.cache[k]

    def items(self, u, x, y, phase0=0.0, still=None):
        """still: a phase index to hold (standing)"""
        k = still if still is not None else int(math.floor((u / self.per + phase0) * self.nph)) % self.nph
        return ch6_shift(self.phase_items(k), x, y)


def walker(fn, s, f, layer, period=1.15, nph=10, seed=7, **kw):
    """a ch6_Loop of a cast figure walking (stride / lift from cast.walk_params)"""
    def draw(sk, ph):
        sk.on(layer)
        st, lf = cast.walk_params(ph * period, period)
        F = fn('walk', stride=st, lift=lf, **kw)
        cast.put(sk, F, 0.0, 0.0, s, f)
    return ch6_Loop(draw, nph=nph, period=period, seed=seed)


def path_x(u, t0, t1, x0, x1):
    """eased position along x between t0 and t1"""
    k = ss((u - t0) / max(1e-6, t1 - t0))
    return x0 + (x1 - x0) * k


def tlabel(sk, txt, x, y, t, size=40, a=0.95, halo=True, font='serif', caps=True):
    """a small label lettered at shot time t, on a little paper halo so no line runs through it"""
    sk.at(t)
    if halo:
        cards._halo(sk, txt.upper() if caps else txt, x, y, size, font, 'mm', size * 0.16 if caps else 0, pad=8)
    if caps:
        cards.label(sk, txt, x, y, size=size, a=a)
    else:
        cards._text(sk, txt, x, y, size=size, font=font, a=a)


# =================================================================== the rising green earth
class ch6_Earth:
    """the earth rising green from the waves (shots 601-602): three land masses (a far low island at the right, a
    small one at the left, the main long hill in the middle) each rising (k 0..1) out of the sea, water running off
    their flanks in pale threads; then the green arrives (g 0..1): green washes bleeding up each slope from the
    waterline, accent grass appearing where the green has reached, the ridge itself inked again in the accent green,
    and the green earth's reflection shivering in short accent strokes on the water. The light (a soft lift of the
    night behind the land and along the water) grows with `light`. hor = the sea's horizon line."""

    def __init__(self, hor=560, seed=17, L=20):
        self.hor, self.L = hor, L
        rng = np.random.default_rng(seed)
        self.lands = []
        for (cx, w, h, sd) in ((1640, 380, 110, 3), (280, 360, 90, 5), (930, 1080, 300, 7)):
            P = sets._land_mass(cx, hor + 4, w, h, seed=seed + sd)
            crest = P[:26] if len(P) > 26 else P
            tufts = []
            for i in range(int(w / 12)):
                x = rng.uniform(cx - w * 0.45, cx + w * 0.45)
                ytop = float(np.interp(x, crest[:, 0], crest[:, 1]))
                if hor - ytop < 8:
                    continue
                tufts.append((x, ytop + 3 + rng.uniform(0, 1) ** 0.8 * (hor - ytop - 6), rng.uniform(0.7, 1.6)))
            trees = []
            for i in range(int(w / 150)):
                x = cx + w * rng.uniform(-0.36, 0.36)
                ytop = float(np.interp(x, crest[:, 0], crest[:, 1]))
                if hor - ytop < 40:
                    continue
                y = ytop + rng.uniform(0.15, 0.55) * (hor - ytop)
                trees.append((x, y, rng.uniform(0.7, 1.15) * min(1.0, (hor - ytop) / 200 + 0.4), rng.integers(0, 99)))
            runs = []
            for i in range(int(w / 55)):
                x = rng.uniform(cx - w * 0.42, cx + w * 0.42)
                runs.append((x, rng.uniform(0.35, 0.95), rng.uniform(0, 1), rng.uniform(-5, 5)))
            refl = []
            for i in range(int(w / 26)):
                x = rng.uniform(cx - w * 0.46, cx + w * 0.46)
                ytop = float(np.interp(x, crest[:, 0], crest[:, 1]))
                d = rng.uniform(4, max(6, (hor - ytop) * 0.8))
                refl.append((x, hor + d, rng.uniform(14, 46), rng.uniform(0, 6.28)))
            self.lands.append(dict(P=P, crest=crest, tufts=tufts, runs=runs, refl=refl, trees=sorted(trees, key=lambda q: q[1]),
                                   h=h, cx=cx, w=w))
        r = np.random.default_rng(seed + 9)
        body = sets.rect(-300, hor, 2220, 1200)
        sf = [('f', body, 1.0), ('w', body, SEA, 0.42), ('s', seg((-300, hor), (2220, hor)), 2.6, 1.0)]
        y, k = hor + 9, 0
        while y < 1190:
            x = -300 + r.uniform(0, 80)
            while x < 2220:
                Lk = r.uniform(30, 90) * (1 + k * 0.18)
                if r.random() < 0.62:
                    sf.append(('s', seg((x, y), (x + Lk, y), 3), 1.1 + 0.08 * k, 0.4))
                x += Lk + r.uniform(40, 140)
            y += 6 + k * 3.5
            k += 1
        self.sea_front = sf

    def items(self, u, ks, g=0.0, light=0.0, gs=None):
        """ks: rise of each land (far right, left, main) 0..1; g: the green 0..1 (gs: one per land)"""
        hor, L = self.hor, self.L
        out = []
        if light > 0.01:
            out.append(('w', ellpoly(960, hor - 60, 1250, 300, 40), GLOW, 0.5 * light, L - 3))
            out.append(('w', ellpoly(960, hor - 20, 1000, 150, 30), GLOW, 0.45 * light, L - 2))
        LS = L + 12                                         # the sea in front
        for i, (Ld, k) in enumerate(zip(self.lands, ks)):
            if k <= 0.001:
                continue
            gi = gs[i] if gs is not None else g
            Li = L + i * 3
            dy = (Ld['h'] + 70) * (1 - k)
            P = Ld['P'] + (0, dy)
            C = Ld['crest'] + (0, dy)
            out += [('f', P, 1.0, Li), ('w', P, DARK, 0.6 * (1 - 0.6 * gi), Li), ('s', C, 3.6, 1.0, Li)]
            top = float(C[:, 1].min())
            if gi < 0.95:
                for (x, lr, ph0, wob) in Ld['runs']:
                    ytop = float(np.interp(x, C[:, 0], C[:, 1]))
                    if ytop > hor - 10:
                        continue
                    span = (hor - ytop)
                    ph = (u * 0.7 + ph0) % 1.0
                    ya = ytop + 5 + span * lr * ph * 0.6
                    yb = min(hor - 1, ya + span * 0.32 * lr)
                    if yb > ya + 3:
                        Q = seg((x, ya), (x + wob, yb), 4)
                        out.append(('s', Q, 1.3, 0.55 * (1 - gi), Li))
                        out.append(('w', np.vstack([Q + (-3, 0), (Q + (3, 0))[::-1]]), HIC, 0.5 * (1 - gi), Li))
            if gi > 0.001:
                for j, (gg, a) in enumerate(((gi, 0.78), (min(1, gi * 1.2), 0.34), (max(0, gi - 0.2), 0.3))):
                    if gg <= 0:
                        continue
                    yth = hor - (hor - top + 6) * gg + 4 * math.sin(j * 2.1)
                    Q = clip_poly_below(P * (1, -1), -yth)
                    if Q is not None and len(Q) > 2:
                        out.append(('w', Q * (1, -1), GREENW, a, Li))
                yth = hor - (hor - top + 6) * gi
                for (tx, ty, sc) in Ld['tufts']:
                    ty2 = ty + dy
                    if yth <= ty2 < hor - 1:
                        hh = 20 * sc
                        for jj in range(3):
                            lean = (jj - 1) * 0.32
                            out.append(('r', quad((tx + jj * 3, ty2), (tx + jj * 3 + lean * 5, ty2 - hh * 0.5),
                                                  (tx + jj * 3 + lean * 13, ty2 - hh), 5), 1.2, 0.9, Li))
                for (tx, ty, sc, sd) in Ld['trees']:
                    ty2 = ty + dy
                    kk = ss((ty2 - yth) / 70.0) if ty2 > yth else 0.0
                    if kk > 0.02 and ty2 < hor:
                        out += ch6_tree_items(tx, ty2, sc * (0.35 + 0.65 * kk), sd, Li + 1)
                if gi > 0.7:
                    f = ss((gi - 0.7) / 0.3)
                    Q = cut(C + (0, 4), f)
                    if len(Q) > 1:
                        out.append(('r', Q, 2.6, 0.95, Li))
                # the green earth in the water: short shivering accent strokes under the land
                ra = 0.75 * ss((gi - 0.25) / 0.6)
                if ra > 0.02:
                    for (x, y, ln, ph) in Ld['refl']:
                        xx = x + 6 * math.sin(u * 1.3 + ph)
                        out.append(('r', seg((xx - ln / 2, y), (xx + ln / 2, y + 0.5), 3), 1.4, ra, LS + 1))
            # a dark reflection of the land under it (before the green replaces it)
            Rf = np.vstack([C[:, 0], hor + (hor - C[:, 1]) * 0.55]).T
            out.append(('w', np.vstack([Rf, [(Rf[-1][0], hor), (Rf[0][0], hor)]]), DARK if gi < 0.5 else GREENW,
                        0.22 * k * (1 - 0.3 * gi), LS + 1))
        out += [(it[0], it[1]) + tuple(it[2:]) + (LS,) for it in self.sea_front]
        if light > 0.01:
            out.append(('w', sets.rect(-300, hor + 2, 2220, hor + 160), GLOW, 0.35 * light, LS + 2))
        return out


_TREE = {}


def ch6_tree_items(x, y, sc, seed, L):
    """a small round tree clump of the new earth (dynamic items): a short trunk, three or four overlapping crowns
    filled with green wash and outlined in the accent ink"""
    key = seed % 6
    if key not in _TREE:
        rng = np.random.default_rng(100 + key)
        crowns = []
        for j in range(int(rng.integers(3, 5))):
            crowns.append((rng.uniform(-18, 18), rng.uniform(-62, -40) - 6 * j % 14, rng.uniform(15, 22)))
        _TREE[key] = crowns
    out = [('s', np.array([(x, y), (x + 1 * sc, y - 34 * sc)]), 2.2 * sc ** 0.5, 0.9, L)]
    for (cx, cy, r) in _TREE[key]:
        P = ellpoly(x + cx * sc, y + cy * sc, r * sc, r * 0.9 * sc, 18)
        out += [('f', P, 1.0, L), ('w', P, GREENW, 0.7, L), ('w', P, OLIVE, 0.15, L),
                ('r', ell(x + cx * sc, y + cy * sc, r * sc, r * 0.9 * sc, 160, -20)[:-6], 1.6, 0.95, L)]
    return out


def ch6_leaf(sk, base, L, ang):
    """one leaf of the green wood (accent outline, thin accent fill, midrib and veins) hanging from base along ang;
    no dew on it (the bead is drawn moving). Returns the tip."""
    t = np.linspace(0, 1, 34)
    half = 0.27 * np.sin(math.pi * t) ** 0.85 * (1 - 0.25 * t)
    P = np.vstack([np.stack([t * L, -half * L], 1), np.stack([t[::-1] * L, half[::-1] * L], 1)])
    P = rot(P, (0, 0), ang) + base
    sk.occ(P)
    sk.redfill(P, a=0.3)
    sk.wash(P, GREENW, 0.35)
    sk.red(np.vstack([P, P[:1]]), w=2.6, wob=0.2)
    sk.red(rot(seg((0, 0), (0.97 * L, 0)), (0, 0), ang) + base, w=1.9, wob=0.2)
    for f in (0.22, 0.42, 0.62):
        for d in (-1, 1):
            q = rot(np.array([(f * L, 0), (f * L + 0.13 * L, d * 0.17 * L)]), (0, 0), ang) + base
            sk.red(q, w=1.1, a=0.8, wob=0.1, dur=0.05, adv=0.3)
    return tuple(rot(np.array([(L, 0.0)]), (0, 0), ang)[0] + base)


def ch6_dotted_seat(sk, x, y, s=1.0, a=0.85):
    """the kit's dotted empty high seat (sets.dotted_throne) with the round knobs of its two pillars, also only
    dotted, so the outline reads as a high seat"""
    sets.dotted_throne(sk, x, y, s=s, a=a)
    for d in (-1, 1):
        px = x + d * (120 * s + 26 * s)
        for q in sets.dashed(ell(px, y - 420 * s - 20 * s, 20 * s, 20 * s, 90, 0), 9 * s ** 0.5, 9 * s ** 0.5):
            sk.add(q, w=2.0, a=a, wob=0.1)


def ch6_ground_front(sk, pts, layer, tufts=40, wash=0.42):
    """a near hill drawn in front of figures (they come up from behind it): occluder, green wash, ink crest, grass"""
    sk.on(layer)
    C = smooth(*pts)
    body = np.vstack([C, [(C[-1][0], 1300), (C[0][0], 1300)]])
    sk.occ(body)
    sk.wash(body, GREENW, wash)
    sk.wash(body, OCHRE, 0.08)
    sk.add(C, w=3.6, wob=0.4)
    fn = lambda x: float(np.interp(x, C[:, 0], C[:, 1]))
    sets.green_tufts(sk, C[0][0], C[-1][0], fn, n=tufts, dy=(4, 260), s=1.2)
    return fn


# =================================================================== small emblems (shot 616)
def ch6_emblem_burned(sk, x, y, s=1.0):
    """a world burned: a curve of earth with charred stumps and low flame tongues (ochre/umber, never accent)"""
    G = smooth((x - 170 * s, y), (x - 80 * s, y - 26 * s), (x + 20 * s, y - 34 * s), (x + 110 * s, y - 20 * s),
               (x + 170 * s, y))
    body = np.vstack([G, [(x + 170 * s, y + 30 * s), (x - 170 * s, y + 30 * s)]])
    sk.occ(body)
    sk.add(G, w=3.0)
    sk.add(seg((x - 175 * s, y + 2), (x + 175 * s, y + 2)), w=1.6, a=0.7)
    sk.wash(body, UMBERW, 0.45)
    rng = np.random.default_rng(5)
    for i, fx in enumerate((-120, -55, 15, 80, 135)):
        bx = x + fx * s
        gy = float(np.interp(bx, G[:, 0], G[:, 1]))
        h = rng.uniform(0.8, 1.25) * s
        fl = smooth((bx - 26 * h, gy + 2), (bx - 22 * h, gy - 26 * h), (bx - 8 * h, gy - 46 * h),
                    (bx - 14 * h, gy - 76 * h), (bx + 2 * h, gy - 52 * h), (bx + 10 * h, gy - 40 * h),
                    (bx + 18 * h, gy - 62 * h), (bx + 20 * h, gy - 30 * h), (bx + 28 * h, gy + 2))
        sk.wash(np.vstack([fl, fl[:1]]), FIRE, 0.55)
        sk.wash(ellpoly(bx, gy - 18 * h, 10 * h, 15 * h, 12), EMBER, 0.5)
        sk.add(fl, w=1.5, a=0.85)
        if i % 2 == 0:              # a charred stump inside the flame
            sk.add(poly((bx - 3 * s, gy), (bx - 2 * s, gy - 34 * s), (bx + 5 * s, gy - 28 * s)), w=2.6)
    for i in range(5):
        sx = x + rng.uniform(-150, 150) * s
        sk.add(smooth((sx, y - 70 * s), (sx + 10 * s, y - 110 * s), (sx - 6 * s, y - 150 * s), (sx + 8 * s, y - 190 * s)),
               w=1.2, a=0.45)


def ch6_emblem_hall(sk, x, y, s=1.0):
    """a hall roofed with gold on a hill (Voluspa 64): the longhouse, its roof washed gold"""
    G = smooth((x - 190 * s, y + 10 * s), (x - 90 * s, y - 20 * s), (x + 90 * s, y - 20 * s), (x + 190 * s, y + 10 * s))
    body = np.vstack([G, [(x + 190 * s, y + 40 * s), (x - 190 * s, y + 40 * s)]])
    sk.occ(body)
    sk.add(G, w=3.0)
    sk.wash(body, OLIVE, 0.3)
    an = sets.longhouse(sk, x, y - 16 * s, L=260 * s, s=0.55 * s, door=True)
    rt = an.get('roof_top', y - 120 * s)
    e0, e1 = an.get('ends', (x - 130 * s, x + 130 * s))
    roof = np.vstack([smooth((e0 - 6, y - 52 * s), (x - 60 * s, rt + 4), (x + 60 * s, rt + 4), (e1 + 6, y - 52 * s)),
                      smooth((e1, y - 40 * s), (x, y - 50 * s), (e0, y - 40 * s))])
    sk.wash(roof, GOLDH, 0.7)
    for k in range(5):
        xx = x - 90 * s + k * 45 * s
        sk.add(seg((xx, rt + 8 * s), (xx + 4 * s, y - 46 * s)), w=1.0, a=0.5)


def ch6_emblem_return(sk, x, y, s=1.0):
    """a god returning from the dead (Voluspa 62, Balder comes back): a low grassy burial mound and a plain young
    figure stepping up out of it, one foot still in the turf. No door, no tomb, no cross (fix round 1: the card cites
    Revelation, and an empty tomb is the Gospels' Easter picture)."""
    L = sk.layer
    M = smooth((x - 190 * s, y), (x - 130 * s, y - 62 * s), (x - 30 * s, y - 92 * s), (x + 70 * s, y - 84 * s),
               (x + 150 * s, y - 44 * s), (x + 190 * s, y))
    body = np.vstack([M, [(x + 190 * s, y + 20 * s), (x - 190 * s, y + 20 * s)]])
    # the mound behind (its back slope and the gap in the turf the figure comes up through)
    sk.on(L)
    sk.occ(body)
    sk.wash(body, UMBERW, 0.3)
    sk.wash(body, OLIVE, 0.18)
    sk.add(M, w=3.0)
    gx, gy = x + 10 * s, y - 88 * s
    sk.add(smooth((gx - 46 * s, gy + 6 * s), (gx, gy + 14 * s), (gx + 46 * s, gy + 4 * s)), w=2.0, a=0.8)
    # the figure, stepping up: the back foot still down in the mound, the front foot on its crest
    sk.on(L + 1)
    F = cast.balder('walk', stride=0.6, lift=(0, 16))
    cast.put(sk, F, gx, gy + 52 * s, 0.78 * s, 1)
    # the near lip of the turf in front of the figure's lower legs (above every layer the figure uses)
    sk.on(L + 30)
    lip = np.vstack([smooth((gx - 70 * s, gy + 8 * s), (gx - 20 * s, gy + 2 * s), (gx + 34 * s, gy + 6 * s),
                            (gx + 72 * s, gy + 12 * s)),
                     smooth((gx + 80 * s, gy + 40 * s), (gx, gy + 46 * s), (gx - 80 * s, gy + 40 * s))])
    sk.occ(lip)
    sk.wash(lip, UMBERW, 0.3)
    sk.wash(lip, OLIVE, 0.18)
    sk.add(smooth((gx - 70 * s, gy + 8 * s), (gx - 20 * s, gy + 2 * s), (gx + 34 * s, gy + 6 * s),
                  (gx + 72 * s, gy + 12 * s)), w=2.4)
    for k in range(9):                                     # turf tufts along the crest (ink, not the accent)
        tx = x - 160 * s + k * 40 * s
        ty = float(np.interp(tx, M[:, 0], M[:, 1]))
        if abs(tx - gx) < 70 * s:
            continue
        sk.add(np.array([(tx - 6 * s, ty + 2), (tx - 2 * s, ty - 12 * s), (tx + 1 * s, ty + 2), (tx + 6 * s, ty - 10 * s),
                         (tx + 8 * s, ty + 2)]), w=1.2, a=0.7)
    sk.add(seg((x - 200 * s, y + 2), (x + 200 * s, y + 2)), w=1.6, a=0.7)


def ch6_emblem_book(sk, x, y, s=1.0):
    """the Bible's last book: a closed book with a cross on its cover"""
    sets.set_desk_volume(sk, x, y - 90 * s, s=0.36 * s, cross=True)


# =================================================================== the shots
def shots(TM):
    k0 = 60
    out = [ch5_umber_shot(cards.chapter_shot(TM.card_start(k0), None, 'VI', 'The Green Earth'), UMBER_CARD)]
    out += _rising(TM)
    out += _falls(TM)
    out += _idavoll(TM)
    out += _balder(TM)
    out += _lif(TM)
    out += _daughter(TM)
    out += _pen(TM)
    out += _mighty(TM)
    out += _copies(TM)
    out += _neighbours(TM)
    out += _middle(TM)
    return out


# ------------------------------------------------------------------- p60: the earth rises
def _rising(TM):
    E = ch6_Earth(hor=560, seed=17, L=20)

    def empty(S):
        """601: the empty water after the fire, dark, the last steam lifting off it and thinning; on 'arrives without
        any explanation' a low far island breaks the surface, then the left one; on 'one more thing she sees' the
        crest of the long main hill"""
        sk = S.sk
        an = sets.set_sea(sk, 'rising', pre=True, layer=0)
        swell = an['dyn']['swell']
        t_far = min(1.2, S.t(TM.w(60, 'arrives without')) - 0.2)     # the far land breaks the surface early
        t_see = S.t(TM.w(60, 'one more thing')) - 0.3
        dur = S.dur

        def ks(u):
            return (ss((u - t_far) / 5.0), 0.9 * ss((u - t_far - 1.6) / 5.0),
                    0.2 * ss((u - t_see) / max(1.2, dur - t_see)))

        def steam(u):
            k = 1 - ss(u / 6.5)
            if k < 0.03:
                return []
            return sets.steam_items(200, 1720, 560, u, k=k, L=60, n=11, h=230, seed=3)
        motion, yat = ch5_sea_motion(560, seed=60, layer=44)

        def timber(u):
            # the burnt timber of shot 105 still drifting in the near water, a slow swell under it
            x = 1240 - 24 * (u + 8.0)
            y = 900 + yat(x, u, 1.0)
            out = ch5_timber_items(x, y, s=1.3, ang=-0.06 + 0.05 * math.sin(u * 0.55 + x / 420.0 + 0.8), layer=46,
                                   seed=105)
            out.append(('w', ellpoly(x, y + 29, 260, 13, 24), (60, 50, 42), 0.35, 46.3))
            out.append(('s', ell(x + 6, y + 25, 240, 13, 200, 10), 1.4, 0.55, 46.3))
            return out
        S.dyn = lambda u: swell(u) + steam(u) + E.items(u, ks(u), 0.0) + motion(u) + timber(u)
        S.cam = drift(1.0, (960, 560), 1.1, (980, 545), dur)
        S.night = 0.66

    def rise(S):
        """602: closer and low on the water: the long hill rises running with water; on 'rise all green' the green
        bleeds up every slope, grass comes, the ridge is inked green, its reflection shivers on the water and the light
        lifts behind it; the quote lettered on a strip as it is spoken"""
        sk = S.sk
        an = sets.set_sea(sk, 'rising', pre=True, layer=0)
        swell = an['dyn']['swell']
        t_green = S.t(TM.w(60, 'rise all green')) - 0.2
        t_end = S.t(TM.we(60, 'waves again'))
        dur = S.dur

        def kk(u):
            a = ss(u / max(1.0, t_green + 0.6))
            return (1.0, 0.9 + 0.1 * a, 0.2 + 0.8 * a)

        def gg(u):
            g = (u - t_green) / 3.6
            return [ss(g * 1.25 - 0.1), ss(g * 1.2 - 0.2), ss(g)]

        def light(u):
            return ss((u - t_green - 0.3) / 3.2)
        S.cam = lambda u: env(u, [(0.0, (1.3, 960, 600)), (t_green + 0.4, (1.2, 960, 540)), (dur, (1.15, 960, 520))])
        ov = ch6_Overlay(seed=12)
        ch6_strip(ov.sk, cards.QUOTES['125'][1], 'Voluspa 59, tr. Bellows', 0.35, t_end - 0.2, lift=0.85)
        S.dyn = lambda u: swell(u) + E.items(u, kk(u), gs=gg(u), light=0.25 * light(u)) + ov.items(u, S.cam)
        S.night = lambda u: 0.62 - 0.14 * ss((u - t_green) / 3.6)     # still umber: the green is the only colour

    return [Shot(TM.card_end(60), empty, name='601 the dark water: land breaks the surface', seed=601),
            Shot(TM.w(60, 'now do I see') - 0.25, rise, name='602 the earth rises all green', seed=602)]


# ------------------------------------------------------------------- p61: the falls and the eagle
def _falls(TM):
    def falls(S):
        """603: the waterfall of part 25 on the new ground (green banks); the eagle glides across above it"""
        sk = S.sk
        an = sets.set_river(sk, 'new', pre=True, width=2600, layer=0)
        water = an['dyn']['water']
        dur = S.dur
        path = [(-200, 330), (500, 250), (1200, 230), (1900, 270), (2700, 240)]
        t_e = S.t(TM.w(61, 'and the eagle')) - 1.2
        ov = ch6_Overlay(seed=13)
        ch6_strip(ov.sk, ['The cataracts fall, and the eagle flies,', 'And fish he catches beneath the cliffs'],
                  'Voluspa 59, tr. Bellows', 0.3, S.t(TM.we(61, 'the cliffs')) - 0.2, lift=0.4)
        S.cam = drift(1.05, (880, 470), 1.05, (1260, 470), dur)
        S.dyn = lambda u: (water(u) + beasts.bird_dyn(u, 'eagle', path, t0=t_e, dur=dur - t_e + 1.5, s=0.7, layer=60,
                                                      pose='glide' if (u * 0.5) % 1 < 0.6 else 'flap', flap_rate=1.3)
                           + ov.items(u, S.cam))
        S.night = NIGHT_NEW

    def stoop(S):
        """604: the pool under the fall: the eagle comes over from the right, stoops on 'a bird fishing', strikes the
        water under the fall and climbs away with a fish"""
        sk = S.sk
        an = sets.set_river(sk, 'new', pre=True, width=2600, layer=0)
        water = an['dyn']['water']
        pcx, pcy, prx, pry = an['pool']
        dur = S.dur
        t_b = S.t(TM.w(61, 'a bird fishing')) - 0.5
        t_hit = t_b + 1.3
        hit = (pcx + 90, pcy + 4)
        a0, a1 = (1560, 250), (1180, 300)
        r1 = (1420, 250)

        def eagle(u):
            if u < t_b:
                q = ss(u / max(0.1, t_b))
                x, y = a0[0] + (a1[0] - a0[0]) * q, a0[1] + (a1[1] - a0[1]) * q + 14 * math.sin(u * 1.4)
                return beasts.bird_dyn(u, 'eagle', lambda _u: (x, y, 0.0), pose='glide' if (u * 0.4) % 1 < 0.55 else
                                       'flap', s=0.72, f=-1, layer=60, flap_rate=1.2)
            if u < t_hit:
                q = (u - t_b) / (t_hit - t_b)
                x = a1[0] + (hit[0] - a1[0]) * ss(q)
                y = a1[1] + (hit[1] - 50 - a1[1]) * q ** 1.6
                return beasts.bird_dyn(u, 'eagle', lambda _u: (x, y, -1.0), pose='stoop', s=0.72, f=-1, layer=60)
            if u < t_hit + 0.5:
                return beasts.bird_dyn(u, 'eagle', lambda _u: (hit[0], hit[1] - 50, 0.0), pose='strike', s=0.72, f=-1,
                                       layer=60)
            q = min(1.0, (u - t_hit - 0.5) / max(1.0, dur - t_hit - 0.5))
            x = hit[0] + (r1[0] - hit[0]) * ss(q)
            y = hit[1] - 60 + (r1[1] - hit[1] + 60) * q ** 0.7
            return beasts.bird_dyn(u, 'eagle', lambda _u: (x, y, -0.2), pose='rise', fish=True, s=0.72, f=1,
                                   layer=60, flap_rate=1.5)

        def splash(u):
            out = []
            if u < t_hit:
                return out
            q = u - t_hit
            for j in range(3):
                r = 16 + q * (60 + 30 * j)
                a = max(0.0, 0.8 - q * 0.3 - j * 0.15)
                if a > 0.02:
                    out.append(('s', ell(hit[0], hit[1], r, r * 0.22, 200, 10), 1.6, a, 58))
            if q < 0.9:
                rng = np.random.default_rng(3)
                for j in range(10):
                    ang = rng.uniform(-2.7, -0.45)
                    L = (26 + rng.uniform(0, 44)) * (0.4 + q)
                    p0 = np.array(hit) + (math.cos(ang) * 12, math.sin(ang) * 6)
                    out.append(('s', seg(p0, p0 + (math.cos(ang) * L, math.sin(ang) * L)), 1.4, 0.8 * (1 - q / 0.9),
                                59))
            return out
        S.cam = lambda u: env(u, [(0.0, (1.3, 1000, 560)), (t_b, (1.3, 960, 580)), (t_hit, (1.35, 900, 640)),
                                  (t_hit + 1.0, (1.35, 920, 620)), (dur, (1.28, 1080, 520))])
        S.dyn = lambda u: water(u) + eagle(u) + splash(u)
        S.night = NIGHT_NEW

    return [Shot(TM.ps(61) - 0.25, falls, name='603 the falls on the new earth; the eagle flies', seed=603),
            Shot(TM.w(61, 'it is the most') - 0.25, stoop, name='604 the eagle fishing under the fall', seed=604)]


# ------------------------------------------------------------------- p62: Idavoll
S_IDA = 1.45                 # the sons' scale on Idavoll
Y_IDA = 930                  # where they stand
X_IDA = (620, 930, 1260)     # Vidar, Vali, Modi (Magni at Modi + 66 * s)


def _sons_loops(s, per=0.85):
    vid = walker(cast.young_god, s, -1, 40, as_='vidar', seed=21, period=per)
    val = walker(cast.young_god, s, -1, 52, as_='vali', seed=22, period=per * 1.04)

    def pair(sk, ph, standing=False):
        """Modi (far, ahead) and Magni (near, a step behind) carrying Thor's hammer between them"""
        st, lf = cast.walk_params(ph * per, per) if not standing else (0.0, (0.0, 0.0))
        A = cast.young_god('carry', as_='modi', stride=st, lift=lf)
        B = cast.young_god('carry', as_='magni', stride=-st, lift=(lf[1], lf[0]))
        sk.on(64)
        cast.put(sk, A, 0.0, 0.0, s, -1)
        sk.on(84)
        cast.put(sk, B, 66 * s, 6 * s, s * 1.03, -1)
        ga = cast.anchor(A, 'hand_f', 0.0, 0.0, s, -1)
        gb = cast.anchor(B, 'hand_f', 66 * s, 6 * s, s * 1.03, -1)
        mid = ((ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2)
        beasts.hammer(sk, mid[0], mid[1] + 4 * s, s=0.55 * s, f=-1, ang=-math.pi / 2, layer=76)
    pr = ch6_Loop(lambda sk, ph: pair(sk, ph), nph=10, period=per, seed=23)
    pr_st = ch6_Loop(lambda sk, ph: pair(sk, ph, True), nph=1, period=1.0, seed=24)
    return vid, val, pr, pr_st


_STAND = {}


def _stand_items(i):
    if i not in _STAND:
        sk = Sketch(30 + i)
        sk.at(-50).on(40 + 12 * i)
        cast.put(sk, cast.young_god('stand', as_=('vidar', 'vali')[i]), 0, 0, S_IDA, -1)
        _STAND[i] = at_time(sk.items, 1e9)
    return _STAND[i]


def _idavoll(TM):
    s = S_IDA

    def sons(S):
        """605: Idavoll, the plain where the gods' home stood, green; the sons walk in from the right and stop;
        their names lettered over them as each is spoken"""
        sk = S.sk
        sets.set_sea(sk, 'meadow', t0=0.0, dur=3.0, layer=0, x0=0, width=2400)
        ch5_head(sk, 0, None, frac=0.6, lead=1.2)
        dur = S.dur
        vid, val, pr, pr_st = _sons_loops(s)
        t_in = 2.4
        t_stop = max(t_in + 3.6, S.t(TM.w(62, 'Veedar')) - 0.3)
        stops = [(X_IDA[0], Y_IDA), (X_IDA[1], Y_IDA + 8), (X_IDA[2], Y_IDA)]
        starts = [(2250, Y_IDA - 4), (2450, Y_IDA + 4), (2700, Y_IDA - 6)]
        lay = [(S.t(TM.w(62, 'Veedar')), 'Vidar', 0), (S.t(TM.w(62, 'Vahli')), 'Vali', 1),
               (S.t(TM.w(62, "Thor's sons")), 'Modi and Magni', 2)]
        sk.on(150)
        for t, name, i in lay:
            x, y = stops[i]
            tlabel(sk, name, x + (36 * s if i == 2 else 0), y - 300 * s - 44, t, size=40)
        S.night = NIGHT_NEW

        def pos(u, i):
            a = t_in + 0.35 * i
            b = t_stop + 0.25 * i
            x = path_x(u, a, b, starts[i][0], stops[i][0])
            y = path_x(u, a, b, starts[i][1], stops[i][1])
            return x, y, u >= b

        def dyn(u):
            out = []
            for i, lp in enumerate((vid, val, None)):
                x, y, done = pos(u, i)
                if i < 2:
                    out += ch6_shift(_stand_items(i), x, y) if done else lp.items(u, x, y, phase0=0.3 * i)
                else:
                    out += (pr_st.items(u, x, y, still=0) if done else pr.items(u, x, y))
            return out
        S.dyn = dyn
        S.cam = drift(1.0, (1120, 545), 1.05, (1080, 560), dur)

    def _four(sk):
        """the four standing on Idavoll as they stopped (Vidar turned to the others), and Thor's hammer at rest"""
        sk.at(-50)
        for (x, y, as_, pose, f, L) in ((X_IDA[0] + 30, Y_IDA, 'vidar', 'stand', 1, 40),
                                        (X_IDA[1], Y_IDA + 8, 'vali', 'speak', -1, 52),
                                        (X_IDA[2], Y_IDA, 'modi', 'stand', -1, 64),
                                        (X_IDA[2] + 70 * s, Y_IDA + 6, 'magni', 'look_down', -1, 76)):
            sk.on(L)
            cast.put(sk, cast.young_god(pose, as_=as_), x, y, s, f)
        sk.on(88)
        beasts.hammer(sk, X_IDA[2] + 150 * s, Y_IDA + 6, s=0.5 * s, f=-1, ang=0.0)

    def pieces(S):
        """606: the four stand talking, whole; on 'in the grass they find' the camera drops quickly to the grass at
        their feet (heads out of frame on purpose), the grass parts and the gold playing pieces lie there; on 'gold
        playing pieces' a hand lifts one"""
        sk = S.sk
        sets.set_sea(sk, 'meadow', pre=True, layer=0, x0=0, width=2400)
        dur = S.dur
        _four(sk)
        t_find = S.t(TM.w(62, 'in the grass')) - 0.3
        px, py = 980, 1010
        sk.on(100).at(-50)
        beasts.playing_pieces(sk, px, py, n=6, s=1.1, spread=120, seed=4)
        sk.on(102).at(-50)
        sets.green_tufts(sk, px - 260, px + 260, py + 10, n=30, dy=(-36, 40), s=1.5)
        rng = np.random.default_rng(8)
        blades = [(px + rng.uniform(-150, 150), py + rng.uniform(-10, 34), rng.uniform(0.9, 1.4)) for _ in range(24)]

        def grass(u):
            k = ss((u - t_find) / 0.9)
            out = []
            for (bx, by, sc) in blades:
                side = -1 if bx < px else 1
                lean = side * (0.15 + 1.1 * k)
                hh = 46 * sc
                for j in range(3):
                    l2 = lean + (j - 1) * 0.15
                    out.append(('r', quad((bx + j * 4, by), (bx + j * 4 + l2 * hh * 0.35, by - hh * 0.6),
                                          (bx + j * 4 + l2 * hh * 0.9, by - hh * (1 - 0.35 * abs(l2)))), 1.5, 0.9, 106))
            return out
        hk = Sketch(9)
        hk.at(-50)
        t_hand = S.t(TM.w(62, 'gold playing')) - 0.5
        cast.big_hand_norse(hk, 0, 0, s=0.8, pose='half', ang=-0.95, f=1, flip=1, holding='piece', layer=120)
        hand_items = at_time(hk.items, 1e9)

        def hand(u):
            if u < t_hand:
                return []
            q = ss((u - t_hand) / 1.3)
            lift = ss((u - t_hand - 1.5) / 1.5)
            x = px + 60 - 120 * (1 - q)
            y = py + 10 + 330 * (1 - q) - 80 * lift
            return ch6_shift(hand_items, x, y)
        S.dyn = lambda u: grass(u) + hand(u)
        # the four whole while they talk; then one quick move down into the grass at their feet, where the frame
        # holds low, their heads out of it on purpose (never a slow tilt that leaves them cut at the neck)
        S.cam = lambda u: env(u, [(0.0, (1.0, 1080, 560)), (max(0.5, t_find - 0.5), (1.05, 1070, 570)),
                                  (t_find + 0.5, (2.35, 1000, 948)), (dur, (2.45, 1000, 952))])
        S.night = NIGHT_NEW

    return [Shot(TM.ps(62) - 0.25, sons, name="605 Idavoll: the sons return", seed=605),
            Shot(TM.w(62, 'they talk over') - 0.25, pieces, name='606 the gold playing pieces in the grass', seed=606)]


# ------------------------------------------------------------------- p63: Balder and Hod
def _balder(TM):
    def card(S):
        """607: Voluspa 62, lines 1-2, each lettered as it is spoken"""
        sk = S.sk
        dur = S.dur
        t1 = S.t(TM.w(63, 'then fields unsowed'))
        t2 = S.t(TM.w(63, 'all ills grow'))
        ch6_card(sk, '131', [t1 - 0.1, t2 - 0.1], 0.3, pre=True)
        S.cam = drift(1.0, (960, 540), 1.04, (960, 532), dur)
        S.night = UMBER_CARD

    def back(S):
        """608: Balder and Hod come up over the rise and down toward us, Hod's eyes closed, Balder's hand on his arm"""
        sk = S.sk
        sets.set_sea(sk, 'meadow', pre=True, layer=0, x0=0, width=2400)
        dur = S.dur
        sk.at(-50)
        fr = ch6_ground_front(sk, [(-300, 900), (500, 880), (1150, 800), (1650, 760), (2100, 800), (2700, 880)],
                              120, tufts=80)
        sk.at(-50)
        s = 1.4
        lp = ch6_Loop(lambda k, ph: _bh_draw(k, ph, s), nph=10, period=0.95, seed=31)
        t0, t1 = 0.0, dur - 0.2

        def pos(u):
            q = max(0.0, min(1.0, (u - t0) / (t1 - t0)))
            x = 1950 - 760 * q
            emerge = 460 * (1 - ss(q / 0.42))
            down = 120 * ss((q - 0.45) / 0.55)
            return x, fr(x) + 6 + emerge + down, q
        t_b = S.t(TM.w(63, 'Balder comes'))
        t_h = S.t(TM.w(63, 'with him Hod')) + 0.3

        def dyn(u):
            x, y, q = pos(u)
            its = lp.items(u, x, y)
            if q > 0.44:                     # over the crest: now in front of the near hill
                its = [it[:-1] + (it[-1] + 100,) for it in its]
            out = its
            yl = y - 300 * s - 40
            for t, name, xx in ((t_b, 'BALDER', x + 72 * s + 30), (t_h, 'HOD', x - 60)):
                if u >= t:
                    p = dict(txt=name, x=xx, y=yl, size=40, font='serif', anchor='mm', red=False, track=40 * 0.16)
                    out.append(('t', p, 0.95, min(1.0, (u - t) / 0.15), 240))
            return out
        S.dyn = dyn
        S.cam = drift(1.05, (1500, 560), 1.12, (1380, 590), dur)
        S.night = NIGHT_NEW

    # 606 holds on the hand and the pieces through 'And then the line that reverses the first chapter:'; the card
    # cuts in on the quote itself, so it never sits empty
    return [Shot(TM.w(63, 'then fields unsowed') - 0.25, card, name='607 quote: Voluspa 62', seed=607),
            Shot(TM.w(63, 'and Balder comes back') - 0.25, back, name='608 Balder and Hod come back', seed=608)]


def _bh_draw(sk, ph, s):
    per = 0.95
    st, lf = cast.walk_params(ph * per, per)
    sk.on(60)
    cast.balder_and_hod(sk, 0.0, 0.0, s, f=-1, stride=st, lift=lf, layer=60)


# ------------------------------------------------------------------- p64-p65: Lif and Lifthrasir
def _lif(TM):
    def wood(S):
        """609: Hoddmimir's wood: close trunks, green leaf masses, the two small cloaked figures crouched still in
        the hollow; at the frame edges fire and snow pass and do not enter; their names on the names"""
        sk = S.sk
        an = sets.set_tree(sk, 'wood', t0=0.0, dur=3.0, layer=0)
        ch5_head(sk, 0, None, frac=0.6, lead=1.2)
        out_ = an['dyn']['outside']
        px, py = an['pair']
        sk.at(2.2)
        i0 = len(sk.items)
        cast.lif_pair(sk, px, py, s=1.3, pose='crouch', layer=30)
        # fix round 2: the pair's pale silhouettes came in whole in one frame (a pop): they fade in over half a
        # second as their washes come in and their lines are drawn
        for k in range(i0, len(sk.items)):
            it = sk.items[k]
            if it[0] == 'f' and it[-1] < 0.5:
                sk.items[k] = it[:-1] + (0.5,)
        t_n = S.t(TM.w(64, 'Leef and'))
        t_l = S.t(TM.w(64, 'Life and something'))
        sk.on(150)
        tlabel(sk, 'Lif', px - 150, py - 290, t_n, size=40)
        tlabel(sk, 'Lifthrasir', px + 170, py - 290, t_n + 0.6, size=40)
        sk.at(t_l)
        cards._text(sk, 'Life', px - 150, py - 244, size=36, font='serif_i', a=0.85)
        sk.at(t_l + 0.9)
        cards._text(sk, 'Striving for Life?', px + 170, py - 244, size=36, font='serif_i', a=0.85)
        dur = S.dur
        S.dyn = lambda u: out_(u, min(1.0, u / 2.5))
        S.cam = drift(1.0, (960, 560), 1.5, (960, py - 130), dur)
        S.night = 0.5

    def card(S):
        """610: Vafthrudnismal 45, the three lines, lettered as spoken"""
        sk = S.sk
        dur = S.dur
        c = [S.t(TM.w(64, 'who hide in')), S.t(TM.w(64, 'while the world')), S.t(TM.w(64, 'with nothing to eat'))]
        ch6_card(sk, '133', [0.3, max(1.6, c[1] - 0.6), max(3.0, c[2] - 0.2)], 1.0, pre=True)
        S.cam = drift(1.0, (960, 540), 1.04, (960, 532), dur)
        S.night = UMBER_CARD

    def dew(S):
        """611: close in the wood: one leaf hangs from a twig with a bead of dew at its tip; a cupped hand comes up
        under it; the bead runs off the tip and falls into the palm. No faces, no words"""
        sk = S.sk
        sets.set_tree(sk, 'wood', pre=True, layer=0)
        dur = S.dur
        sk.on(60).at(-50)
        tw_ = smooth((-80, 150), (400, 210), (760, 250), (1010, 280))
        sk.occ(np.vstack([tw_ + (0, -7), (tw_ + (0, 7))[::-1]]))
        sk.add(tw_, w=6.0)
        sk.add(tw_ + (0, 6), w=2.0, a=0.5)
        sk.wash(np.vstack([tw_ + (0, -7), (tw_ + (0, 7))[::-1]]), UMBERW, 0.5)
        for (bx, by, ang, sc) in ((300, 212, 2.0, 1.4), (560, 240, 1.15, 1.6), (180, 186, 1.6, 1.1)):
            sets.dew_leaf(sk, bx, by, s=sc, ang=ang)
        sk.on(70).at(-50)
        base = (985, 236)
        sk.add(smooth((985, 250), (992, 236), (985, 222)), w=3.0)
        Lf, ang = 470.0, 1.3
        tip = ch6_leaf(sk, base, Lf, ang)
        dvec = np.array([math.cos(ang), math.sin(ang)])
        bead0 = np.array(base) + dvec * Lf * 0.42 + np.array([-math.sin(ang), math.cos(ang)]) * 6
        bead = tuple(np.array(tip) - dvec * 6)
        t_h = 0.8
        t_drop = max(t_h + 2.6, S.t(TM.w(65, 'not a word')) - 0.4)
        hk = Sketch(11)
        hk.at(-50)
        palm = cast.big_hand_norse(hk, 0, 0, s=1.1, pose='cup', ang=-0.35, f=1, flip=-1, holding=None, layer=90)
        hand_items = at_time(hk.items, 1e9)
        target = (bead[0] + 6, bead[1] + 190)
        off = (target[0] - palm[0], target[1] - palm[1])

        def hand(u):
            q = ss((u - t_h) / 2.2)
            return ch6_shift(hand_items, off[0] - 260 * (1 - q), off[1] + 420 * (1 - q))

        def drop(u):
            bx, by = bead
            LB = 130
            if u < t_drop:
                k = ss((u - t_drop + 2.4) / 2.2)            # the bead runs down the midrib to the tip
                cx_, cy_ = bead0 + (np.array(bead) - bead0) * k
                r = 19 + 4 * k
                return [('f', ellpoly(cx_, cy_, r, r * 1.1, 18), 1.0, LB),
                        ('w', ellpoly(cx_, cy_, r, r * 1.1, 18), HIC, 0.7, LB),
                        ('w', ellpoly(cx_ + 3, cy_ + 4, r * 0.8, r * 0.8, 14), GREENW, 0.25, LB),
                        ('s', ell(cx_, cy_, r, r * 1.1, 200, 10), 2.0, 0.9, LB),
                        ('s', arc(cx_ - r * 0.3, cy_ - r * 0.35, r * 0.35, r * 0.3, 190, 280, 6), 1.8, 0.8, LB)]
            q = min(1.0, (u - t_drop) / 0.45)
            y = by + (target[1] - by - 16) * q * q
            if q < 1:
                return [('f', ellpoly(bx + 4 * q, y, 18, 24, 16), 1.0, LB),
                        ('w', ellpoly(bx + 4 * q, y, 18, 24, 16), HIC, 0.7, LB),
                        ('s', ell(bx + 4 * q, y, 18, 24, 200, 10), 2.0, 0.9, LB)]
            k = ss((u - t_drop - 0.45) / 0.5)
            rx, ry = 22 + 14 * k, 12 + 2 * k
            return [('w', ellpoly(target[0], target[1] - 12, rx, ry, 18), HIC, 0.6, LB),
                    ('w', ellpoly(target[0], target[1] - 12, rx, ry, 18), SEA, 0.3, LB),
                    ('s', ell(target[0], target[1] - 12, rx, ry, 200, 10), 1.6, 0.85, LB)]
        S.dyn = lambda u: hand(u) + drop(u)
        S.cam = drift(1.0, (980, 520), 1.1, (1000, 560), dur)
        S.night = 0.48

    def many(S):
        """612: the pair walk out of the wood onto the green slope and stand still; behind them, in lighter line,
        more and more people, a crowd widening up the slope to the horizon; the camera pulls back and up"""
        sk = S.sk
        an = sets.set_sea(sk, 'slope', pre=True, layer=0)
        gfn = an['ground']
        dur = S.dur
        t_every = S.t(TM.w(65, 'every human'))
        rng = np.random.default_rng(5)
        spots = []
        while len(spots) < 56:
            x = rng.uniform(560, 1900)
            far = (x - 560) / 1340.0                      # up the slope = further away
            y = gfn(x) + 10 + rng.uniform(0, 1) ** 1.3 * (330 * (1 - far) + 20)
            if y > 1060:
                continue
            spots.append((x, y))
        spots.sort(key=lambda p: p[0])                    # nearest (left, low) first: the crowd widens away
        for i, (x, y) in enumerate(spots):
            depth = max(0.0, min(1.0, (y - gfn(x)) / 360.0))
            s = (0.2 + 0.35 * depth) * (1.15 - 0.55 * (x - 560) / 1340.0)
            F = cast.crowd('descendant', 'walk' if i % 3 else 'stand', variant=i % 6, stride=rng.uniform(-0.4, 0.4))
            F = cast.shade(F, col=UMBERW, a=0.42)
            sk.on(20 + int(y) // 40).at(t_every + 0.1 * i)
            cast.put(sk, F, x, y, s, 1 if rng.random() < 0.75 else -1)
        lp = ch6_Loop(lambda k, ph: _lif_draw(k, ph, False), nph=10, period=1.0, seed=41)
        st = ch6_Loop(lambda k, ph: _lif_draw(k, ph, True), nph=1, period=1.0, seed=42)
        t_out, t_still = 1.4, max(4.5, t_every - 0.8)
        x0_, x1_ = 250, 560

        def pair(u):
            if u >= t_still:
                return st.items(u, x1_, gfn(x1_) + 70, still=0)
            x = path_x(u, t_out, t_still, x0_, x1_)
            return lp.items(u, x, gfn(x) + 70)
        S.dyn = pair
        S.cam = lambda u: env(u, [(0.0, (1.5, 520, 700)), (t_every - 0.3, (1.35, 640, 690)), (dur, (1.0, 960, 560))])
        S.night = NIGHT_NEW

    return [Shot(TM.ps(64) - 0.25, wood, name="609 Hoddmimir's wood: Lif and Lifthrasir", seed=609),
            Shot(TM.w(64, 'who hide in') - 0.25, card, name='610 quote: Vafthrudnismal 45', seed=610),
            Shot(TM.ps(65) - 0.25, dew, name='611 the dew taken into a cupped hand', seed=611),
            Shot(TM.w(65, 'they are two names') - 0.25, many, name='612 the pair and the many', seed=612)]


def _lif_draw(sk, ph, standing):
    per = 1.0
    if standing:
        A = cast.lif('stand', 'lif')
        B = cast.lif('stand', 'lifthrasir')
    else:
        st, lf = cast.walk_params(ph * per, per)
        A = cast.lif('walk', 'lif', stride=st, lift=lf)
        B = cast.lif('walk', 'lifthrasir', stride=-st, lift=(lf[1], lf[0]))
    sk.on(160)
    cast.put(sk, B, 46, -6, 0.9, 1)
    sk.on(174)
    cast.put(sk, A, 0, 8, 0.9, 1)


# ------------------------------------------------------------------- p66: the sun's daughter
def _daughter(TM):
    def memory(S):
        """613: memory, umber: the sun and her driver of part 31, drained, the wolf running behind; on 'bore a
        daughter' a smaller disc, bright, rides beside hers: the first ochre back in the film"""
        sk = S.sk
        sets.set_sky(sk, 'chase', pre=True, pale=0.6, width=2600, layer=0)
        dur = S.dur
        t_d = S.t(TM.w(66, 'bore a daughter')) - 0.2
        mk = Sketch(51)
        mk.at(-50)
        beasts.sun_and_driver(mk, 0, 0, r=110, s=1.05, f=1, drain=0.85, kind='sun', layer=40)
        mom = at_time(mk.items, 1e9)
        dk = Sketch(52)
        dk.at(0.0)
        beasts.sun_and_driver(dk, 0, 0, r=66, s=0.7, f=1, drain=0.0, kind='daughter', layer=30)
        dk.squeeze(0, 0.0, 1.2)
        speed = 46.0

        def dyn(u):
            x = 1150 + speed * u
            y = 420 - 10 * math.sin(u * 0.3)
            out = ch6_shift(mom, x, y)
            if u >= t_d:
                out += ch6_shift(at_time(dk.items, u - t_d), x + 80, y + 220)
            out += beasts.wolf_dyn(u, x - 620, y + 170, s=0.85, f=1, gait='lope', speed=1.5, layer=20, sil='grey')
            return out
        S.dyn = dyn
        S.cam = lambda u: (1.0, 1080 + speed * u * 0.85, 540)
        S.night = 0.5

    def rides(S):
        """614: the daughter drives her bright disc alone up her mother's road over the green earth; the umber lifts
        off the ochre sky: the light returns to the film"""
        sk = S.sk
        an = sets.set_sky(sk, 'daughter', pre=True, width=2600, layer=0)
        arcf = an['arc']
        dur = S.dur
        dk = Sketch(53)
        dk.at(-50)
        beasts.sun_and_driver(dk, 0, 0, r=86, s=0.9, f=1, drain=0.0, kind='daughter', layer=30)
        dd = at_time(dk.items, 1e9)

        def fpos(u):
            return 0.07 + 0.19 * (0.8 * ss(u / dur) + 0.2 * u / dur)
        t_road = S.t(TM.w(66, "mother's road"))
        ov = ch6_Overlay(seed=14)
        ch6_strip(ov.sk, cards.QUOTES['137'][1], 'Vafthruthnismol 47, tr. Bellows', max(1.0, t_road - 0.6),
                  t_road + 1.6, y=150)

        def cam(u):
            k = ss(u / dur)
            return (0.92, 1080 + 120 * k, 680 - 30 * k)
        S.cam = cam
        S.dyn = lambda u: ch6_shift(dd, *arcf(fpos(u))) + ov.items(u, cam)
        S.night = lambda u: 0.52 * (1 - ss((u - 0.4) / 3.6))     # the umber lifts: the ochre is back

    return [Shot(TM.ps(66) - 0.25, memory, name="613 the sun, the wolf, and a daughter no less bright", seed=613),
            Shot(TM.w(66, 'and that the girl') - 0.25, rides, name="614 the daughter rides; the ochre returns",
                 seed=614)]


# ------------------------------------------------------------------- p67: who held the pen
def _pen(TM):
    def leaf(S):
        """615: the desk of part 5: the quill at the end of the line, the tiny cross in the margin; the camera moves
        from the quill to the cross and an ink ring is drawn round it on 'who held the pen'"""
        sk = S.sk
        an = sets.set_desk(sk, 'leaf', pre=True, layer=0)
        q = an['leaf']['pen']
        c = an['leaf']['cross']
        dur = S.dur
        t_p = S.t(TM.w(67, 'who held the pen'))
        sk.on(20).at(t_p)
        sk.add(ell(c[0], c[1] - 2, 34, 30, 200, 20), w=2.0, wob=0.5, dur=0.6)
        S.cam = lambda u: env(u, [(0.0, (1.6, q[0] - 40, q[1] - 40)), (t_p - 0.6, (2.3, c[0] - 30, c[1] + 10)),
                                  (dur, (2.5, c[0] - 20, c[1] + 4))])
        S.night = 0.0

    def echoes(S):
        """616: four small emblems in one row, all in the frame, each inked as it is named: a world burned, a hall
        roofed with gold for the righteous, a god stepping up out of a mound, and, last, a closed book with a cross:
        the Bible's last book; thin dotted lines from the three to the book"""
        sk = S.sk
        dur = S.dur
        xs = [330, 760, 1190, 1610]
        y = 560
        sc = 1.0
        cues = [min(0.1, S.t(TM.w(67, 'a burned world')) - 0.3), S.t(TM.w(67, 'a hall roofed')) - 0.3,
                S.t(TM.w(67, 'an innocent god')) - 0.3, S.t(TM.w(67, "Bible's last")) - 0.6]
        fns = [ch6_emblem_burned, ch6_emblem_hall, ch6_emblem_return, ch6_emblem_book]
        labs = [(('a world burned',), None), (('a hall roofed', 'with gold'), 'Voluspa 64'),
                (('a god returns', 'from the dead'), 'Voluspa 62'), (("the Bible's", 'last book'), 'Revelation 20–21')]
        for k, (x, t, fn, (lab, sub)) in enumerate(zip(xs, cues, fns, labs)):
            sk.on(10 + 4 * k)
            i0 = len(sk.items)
            sk.at(0.0)
            fn(sk, x, y, sc)
            sk.squeeze(i0, 0.0, 1.4)
            ch6_retime(sk, i0, [(0.0, t), (1.4, t + 1.4)])
            sk.on(13 + 4 * k).at(t + 0.6)
            for j, line in enumerate(lab):
                cards._text(sk, line, x, y + 110 + 54 * j, size=46, font='serif_i', a=0.95, dur=0.25)
            if sub:
                sk.at(t + 0.9)
                cards._text(sk, sub, x, y + 110 + 54 * len(lab) + 8, size=36, font='serif_i', a=0.8, dur=0.25)
        # dotted threads to the book
        sk.on(8)
        for k in range(3):
            P = quad((xs[k] + 40, y - 150), ((xs[k] + xs[3]) / 2, y - 330 + 50 * k), (xs[3] - 60, y - 190))
            for j, q in enumerate(sets.dashed(P, 12, 12)):
                sk.items.append(('s', q, 1.4, 0.6, 8, cues[3] + 0.5 + 0.02 * j + 0.15 * k, 0.05))
        S.cam = drift(1.0, (960, 560), 1.04, (965, 570), dur)
        S.night = 0.0

    return [Shot(TM.ps(67) - 0.25, leaf, name='615 who held the pen: the cross in the margin', seed=615),
            Shot(TM.w(67, 'and that a burned') - 0.25, echoes, name="616 four echoes of the Bible's last book",
                 seed=616)]


# ------------------------------------------------------------------- p68: the mighty lord
def _mighty(TM):
    def three(S):
        """617: the honest answer in three parts: I II III inked on 'three parts'; the first lettered"""
        sk = S.sk
        dur = S.dur
        cards.runestone_band(sk, cards.CARD_RECT, -5.0, 0.5)
        ch6_pre(sk, 0)
        t3 = S.t(TM.w(68, 'three parts')) - 0.2
        t1 = S.t(TM.w(68, 'one stanza')) - 0.2
        sk.at(0.0)
        cards.label(sk, 'The honest answer', 960, 200, size=46)
        cards.accent_rule(sk, 960, 252, w=110, dur=0.3)
        ch6_pre(sk, 0)                         # the card and its heading are there at the cut
        for k, num in enumerate(('I', 'II', 'III')):
            y = 420 + k * 170
            sk.at(t3 + 0.25 * k)
            cards._text(sk, num, 520, y, size=60, font='serif', anchor='rm')
            sk.add(seg((560, y + 40), (1420, y + 40)), w=1.1, a=0.5, dur=0.25)
        sk.at(t1)
        cards._text(sk, 'one stanza: very probably', 590, 420, size=58, font='serif_i', anchor='lm', dur=0.9)
        S.cam = drift(1.0, (960, 540), 1.06, (930, 500), dur)
        S.night = 0.0

    def card(S):
        """618: Voluspa 65 (Hauksbok only), with the small H in the margin"""
        sk = S.sk
        cards.quote_from_plan(sk, '140', t0=0.0, dur=min(5.0, S.dur - 0.5))
        ch5_head(sk, 0, None, frac=0.3, lead=1.4)
        S.cam = drift(1.0, (960, 540), 1.04, (960, 532), S.dur)
        S.night = 0.0

    def throne(S):
        """619: above the green earth an empty high seat is begun in dotted line only, and left unfinished"""
        sk = S.sk
        an = sets.set_sky(sk, 'daughter', pre=True, width=1920, layer=0)
        dur = S.dur
        sk.on(20)
        i0 = len(sk.items)
        sk.at(0.0)
        ch6_dotted_seat(sk, 960, 760, s=1.1, a=0.85)
        n = len(sk.items) - i0
        for j in range(n):
            it = sk.items[i0 + j]
            sk.items[i0 + j] = it[:-2] + (0.4 + 2.4 * j / max(1, n), 0.08)
        S.cam = lambda u: env(u, [(0.0, (1.15, 960, 820)), (dur, (1.05, 960, 520))])
        S.night = 0.0

    return [Shot(TM.ps(68) - 0.25, three, name='617 the honest answer in three parts', seed=617),
            Shot(TM.w(68, 'there comes on high') - 0.25, card, name='618 quote: Voluspa 65 (Hauksbok only)', seed=618),
            Shot(TM.w(68, 'a judge from above') - 0.25, throne, name='619 the empty dotted high seat', seed=619)]


# ------------------------------------------------------------------- p69-p70: the two copies, the tables
def _copies(TM):
    def two(S):
        """620: the two copies: the blank gap ringed in the small Codex Regius; then the later book, the stanza ringed"""
        sk = S.sk
        an = sets.set_desk(sk, 'two', t0=0.0, dur=2.2, layer=0)
        ch5_head(sk, 0, None, frac=0.6, lead=1.0)
        dur = S.dur
        gx, gy = an['codex']['gap']
        vr = an['volume']['rect']
        t_r = S.t(TM.w(69, 'missing from')) - 0.2
        t_c = S.t(TM.w(69, 'the Codex Regius'))
        t_l = S.t(TM.w(69, 'a later one')) - 0.2
        sk.on(20).at(t_r)
        sk.add(ell(gx, gy, 120, 44, 200, 20), w=2.4, wob=0.6, dur=0.7)
        tlabel(sk, 'Codex Regius, c. 1270: absent', gx, gy + 230, t_c, size=40, caps=False, font='serif_i')
        # the stanza in the larger book: a few lines on its right page, ringed
        vx = (vr[0] + vr[2]) / 2 + (vr[2] - vr[0]) * 0.25
        vy = (vr[1] + vr[3]) / 2 + 20
        sk.at(max(t_c + 1.5, t_l - 0.4))
        sk.add(ell(vx, vy, 150, 52, 200, 20), w=2.4, wob=0.6, dur=0.7)
        t_pan = max(t_c + 0.9, t_l - 2.2)
        S.cam = lambda u: env(u, [(0.0, (1.35, gx + 60, gy + 40)), (t_pan, (1.3, gx + 120, gy + 60)),
                                  (t_l - 0.3, (1.06, (gx + vx) / 2, 560)), (dur, (1.04, (gx + vx) / 2, 560))])
        S.night = 0.0

    def mighty(S):
        """621: versions table, the mighty one: R no, H yes on 'Hauksbok', Snorri not quoted"""
        sk = S.sk
        dur = S.dur
        i0 = len(sk.items)
        cards.versions_table(sk, 'mighty', t0=0.0, dur=6.0)
        # table layout at dur 6: band 0-1.2, title ~0.5, rows at 1.32, 2.72, 4.12
        tH = S.t(TM.w(69, 'Howksboke')) - 0.6
        ch6_retime(sk, i0, [(0.0, 0.0), (1.3, 0.9), (2.7, max(2.0, tH)), (4.1, max(3.0, tH + 1.6)),
                            (6.0, max(4.6, tH + 3.2))])
        ch6_pre_before(sk, i0, 0.95)          # band, title and header there at the cut
        S.cam = drift(1.0, (960, 540), 1.05, (960, 560), dur)
        S.night = 0.0

    def fades(S):
        """622: the dotted seat is there, then it fades away; the green earth stays: the rebirth does not depend
        on that stanza"""
        sk = S.sk
        an = sets.set_sky(sk, 'daughter', pre=True, width=1920, layer=0)
        dur = S.dur
        tk = Sketch(61)
        tk.on(20).at(-50)
        ch6_dotted_seat(tk, 960, 760, s=1.1, a=0.85)
        th = at_time(tk.items, 1e9)
        t_f = S.t(TM.w(70, 'does not depend')) - 0.3
        S.dyn = lambda u: ch6_fade(th, 1 - ss((u - t_f) / 1.8))
        S.cam = lambda u: env(u, [(0.0, (1.05, 960, 520)), (t_f + 0.5, (1.05, 960, 560)), (dur, (1.12, 960, 820))])
        S.night = 0.0

    def rebirth(S):
        """623: versions table, the earth rises again: R yes / H yes on 'both copies', Vafthrudnismal yes on 'the Lay
        of Vafthrudnir'; a push-in on that row at 'a plainer work'"""
        sk = S.sk
        dur = S.dur
        i0 = len(sk.items)
        cards.versions_table(sk, 'rebirth', t0=0.0, dur=6.0)
        tb = S.t(TM.w(70, 'both copies')) - 0.3
        tv = S.t(TM.w(70, 'the Lay of')) - 0.2
        ch6_retime(sk, i0, [(0.0, 0.0), (1.3, 0.9), (2.7, max(1.8, tb)), (4.1, max(2.6, tb + 1.0)),
                            (6.0, max(3.6, tv + 1.4))])
        ch6_pre_before(sk, i0, 0.95)
        t_p = S.t(TM.w(70, 'a plainer work'))
        # the push-in on the Vafthrudnismal row stops where the title still sits inside the title-safe frame
        S.cam = lambda u: env(u, [(0.0, (1.0, 960, 540)), (t_p, (1.01, 960, 542)), (dur, (1.03, 958, 556))])
        S.night = 0.0

    return [Shot(TM.ps(69) - 0.25, two, name='620 the two copies: absent, present', seed=620),
            Shot(TM.w(69, 'in a fourteenth-century') - 0.25, mighty, name='621 versions: the mighty one', seed=621),
            Shot(TM.ps(70) - 0.25, fades, name='622 the dotted seat fades; the green earth stays', seed=622),
            Shot(TM.w(70, 'since it stands') - 0.25, rebirth, name='623 versions: the earth rises again', seed=623)]


# ------------------------------------------------------------------- p71: neighbours
def _neighbours(TM):
    def mapc(S):
        """624: the North Atlantic map of parts 4 and 55, fully drawn; the ship tracks dotted in on 'lived among
        Christians', the small crosses set on the Christian lands, the note last"""
        sk = S.sk
        dur = S.dur
        M = cards.map_card(sk, 'natl', t0=-30.0, dur=4.0, tracks=False, crosses=False)
        ch6_pre(sk, 0)
        t_t = S.t(TM.w(71, 'the poet of')) - 0.2
        t_c = S.t(TM.w(71, 'among Christians')) - 0.3
        for k, Tr in enumerate(cards.TRACKS):
            P = smooth(*M['proj'].P(Tr))
            sk.at(t_t + 0.35 * k)
            cards._dotted(sk, P, red=False, dash=10, gap=9, w=3.2, dur=1.3)
        sk.at(t_c)
        for key in cards.CROSSES:
            cards._cross_mark(sk, *M['pts'][key], s=1.1)
            sk.t += 0.25
        px0, py0, px1, py1 = M['panel']
        sk.at(min(t_c + 0.6, S.dur - 1.2))
        # fix round 2: the label clears the scroll curl at the lower left; the camera is held so the card's band never
        # crosses the frame edge (it began at 1.12, past it) and the label stays title-safe
        lab = 'c. 900–1000: heathen and Christian neighbours'
        cards._mlabel(sk, lab, px0 + 90, py1 - 40, size=40, caps=False, anchor='lm', a=0.95)
        S.cam = cards.safe_cam(cards.safe_cam(drift(1.12, (980, 520), 1.0, (960, 540), dur), [cards.BAND_BOX],
                                              area=cards.FRAME_IN),
                               [cards.text_box_world(lab, px0 + 90, py1 - 40, 40, 'serif_i', 'lm', pad=12)])
        S.night = 0.0

    def gosforth(S):
        """625: the Gosforth cross twice, its west face and its east face side by side (one stone): the camera starts
        on the bound Loki under the snake and travels across to the Crucifixion, then pulls back to both"""
        sk = S.sk
        dur = S.dur
        sk.on(10)
        A = stone.gosforth_cross(sk, 700, 1000, s=1.0, t0=-20.0, dur=2.0, face='west', figure=False)
        sk.on(12)
        B = stone.gosforth_cross(sk, 1220, 1000, s=1.0, t0=-20.0, dur=2.0, face='east', figure=False, ground=False)
        ch6_pre(sk, 0)
        pl = A['panels']
        pe = B['panels']
        kl = 'loki' if 'loki' in pl else list(pl)[-1]
        kc = 'crucifixion' if 'crucifixion' in pe else list(pe)[-1]
        lb = pl[kl]
        cb = pe[kc]
        lc = ((lb[0] + lb[2]) / 2, (lb[1] + lb[3]) / 2)
        cc = ((cb[0] + cb[2]) / 2, (cb[1] + cb[3]) / 2)
        sk.on(30)
        sk.at(0.6)
        cards._text(sk, 'west face', 700, 1032, size=38, font='serif_i', a=0.85)
        cards._text(sk, 'east face', 1220, 1032, size=38, font='serif_i', a=0.85)
        t_m = S.t(TM.w(71, 'this myth')) - 0.2
        # two short lines (fix round 1: the one long line ran off the left edge under the close camera)
        sk.at(0.25)
        cards._text(sk, 'usually read as', lb[0] - 70, lc[1] - 42, size=34, font='serif_i', anchor='rm', a=0.85)
        cards.margin_note(sk, 'Loki and Sigyn', lb[0] - 70, lc[1] + 10, size=40, t0=0.35,
                          point=(lb[0] - 4, lc[1]), anchor='rm')
        cards.margin_note(sk, 'the Crucifixion', cb[2] + 70, cc[1], size=40, t0=max(2.5, t_m - 1.6),
                          point=(cb[2] + 4, cc[1]), anchor='lm')
        S.cam = lambda u: env(u, [(0.0, (1.9, lc[0] - 200, lc[1])), (max(2.0, t_m - 1.8), (1.9, cc[0] + 160, cc[1])),
                                  (t_m + 0.6, (1.8, cc[0] + 140, cc[1])), (dur, (0.98, 960, 560))])
        S.night = 0.0

    return [Shot(TM.ps(71) - 0.25, mapc, name='624 map: heathen and Christian neighbours', seed=624),
            Shot(TM.w(71, 'and the Gosforth carver') - 0.25, gosforth, name='625 Gosforth: both faces of one stone',
                 seed=625)]


# ------------------------------------------------------------------- p72: the middle ground; the line not drawn
def _middle(TM):
    def ground(S):
        """626: a long line between two extremes, 'a Christian allegory' and 'wholly heathen, untouched'; the narrow
        stretch in the middle bracketed: what scholars mostly agree on; each extreme struck through as it is denied"""
        sk = S.sk
        dur = S.dur
        cards.runestone_band(sk, cards.CARD_RECT, -5.0, 0.5)
        ch6_pre(sk, 0)
        y = 560
        x0, x1 = 300, 1620
        t_n = S.t(TM.w(72, 'is narrower')) - 0.2
        t_e = S.t(TM.w(72, 'either extreme')) - 0.2
        t_a = S.t(TM.w(72, 'not a Christian')) - 0.1
        t_u = S.t(TM.w(72, 'not untouched')) - 0.1
        sk.on(10).at(0.2)
        cards.label(sk, 'What scholars mostly agree on', 960, 230, size=44)
        cards.accent_rule(sk, 960, 282, w=110, dur=0.3)
        sk.at(0.6)
        sk.add(seg((x0, y), (x1, y)), w=2.4, dur=0.9)
        for x in (x0, x1):
            sk.add(seg((x, y - 22), (x, y + 22)), w=2.4, dur=0.1)
        sk.at(t_n)
        bx0, bx1 = 900, 1020
        sk.add(poly((bx0, y - 70), (bx0, y - 40), (bx1, y - 40), (bx1, y - 70)), w=2.6, dur=0.5)
        sk.wash(sets.rect(bx0, y - 40, bx1, y + 40), STONE, 0.35, dur=0.6)
        sk.add(seg((bx0, y - 40), (bx0, y + 40)), w=1.6, a=0.8, dur=0.15)
        sk.add(seg((bx1, y - 40), (bx1, y + 40)), w=1.6, a=0.8, dur=0.15)
        sk.at(t_e)
        cards._text(sk, 'a Christian allegory', x0 + 10, y + 90, size=46, font='serif_i', anchor='lm')
        sk.at(t_e + 0.5)
        cards._text(sk, 'wholly heathen, untouched', x1 - 10, y + 90, size=46, font='serif_i', anchor='rm')
        w_a = cards.tw('a Christian allegory', 46, 'serif_i')
        w_u = cards.tw('wholly heathen, untouched', 46, 'serif_i')
        sk.at(t_a + 0.3)
        sk.add(seg((x0 + 2, y + 92), (x0 + 18 + w_a, y + 86)), w=3.0, dur=0.45)
        cards._text(sk, 'not', x0 + 10 + w_a / 2, y + 160, size=40, font='serif_i', a=0.85)
        sk.at(t_u + 0.3)
        sk.add(seg((x1 - 18 - w_u, y + 92), (x1 - 2, y + 86)), w=3.0, dur=0.45)
        cards._text(sk, 'not', x1 - 10 - w_u / 2, y + 160, size=40, font='serif_i', a=0.85)
        S.cam = drift(1.0, (960, 540), 1.05, (960, 560), dur)
        S.night = 0.0

    def line(S):
        """627: the ruler laid across a page of verse between two stanzas; a pen starts the dividing line along it,
        wavers, and stops; the line is left unfinished; slow pull back (runs until the next chapter's first shot)"""
        sk = S.sk
        an = sets.set_desk(sk, 'divide', t0=0.0, dur=1.6, layer=0)
        ch5_head(sk, 0, None, frac=0.6, lead=0.8)
        dur = min(S.dur, S.t(TM.ps(73)) - 0.25) if TM.n >= 73 else S.dur
        lx0, lx1, ly = an['line']
        t_d = S.t(TM.w(72, 'draw the line')) - 0.3
        stop = lx0 + (lx1 - lx0) * 0.46
        # the stroke, its pace slowing and wavering, then stopping
        rng = np.random.default_rng(4)
        n = 60
        xs = np.linspace(lx0, stop, n)
        ys = ly - 13 + np.cumsum(rng.normal(0, 0.35, n)) + np.concatenate([np.zeros(n - 14), np.linspace(0, 3.5, 14) *
                                                                       np.sin(np.linspace(0, 9, 14))])
        P = np.stack([xs, ys], 1)
        qk = Sketch(71)
        qk.at(-50).on(30)
        sets.set_desk_quill(qk, 0, 0, s=1.0, ang=-0.85)
        quill = at_time(qk.items, 1e9)
        D = 2.6

        def pen(u):
            q = (u - t_d) / D
            if q <= 0:
                if u < 1.7:
                    return []
                k = ss((u - 1.7) / 0.6)
                return ch6_fade(ch6_shift(quill, lx0 - 40, ly - 30 - 40 * (1 - k)), k)
            f = min(1.0, 1 - (1 - min(1.0, q)) ** 1.6)
            Q = cut(P, f)
            x, y = Q[-1]
            lift = 26 * ss((u - t_d - D - 0.5) / 0.8)
            return [('s', Q, 3.6, 1.0, 25)] + ch6_shift(quill, x + lift * 0.4, y - lift)
        S.dyn = pen
        S.cam = lambda u: env(u, [(0.0, (1.0, 960, 540)), (t_d - 0.2, (1.55, lx0 + 260, ly)),
                                  (t_d + D + 1.0, (1.6, stop - 40, ly)), (dur, (1.15, 900, 560))])
        S.night = 0.0

    return [Shot(TM.ps(72) - 0.25, ground, name='626 the narrow middle ground', seed=626),
            Shot(TM.w(72, 'and nobody can') - 0.25, line, name='627 the line nobody can draw', seed=627)]

"""Myths in Ink, film 3 (Isis and Osiris): BEASTS, BIRDS, BOATS and PROPS (design.md section 5b).

Owned by the props builder. Built on film 2's rig container and placement (beasts.BFig, beasts.put, beasts.items,
beasts.anchor, beasts.balance_fig) by import; nothing in film 2's files is edited.

CONVENTIONS
  Every drawing is a BFig in local coords (side view facing +x, up is -y), with named anchors. Each public function
  takes  (sk, x, y, s=1, f=1, ang=0, t0=None, dur=None, layer=None, ...)  and writes the drawing into the Sketch:
    t0     start time (scene seconds; default: the sketch's current time sk.t)
    dur    the drawing is retimed to be fully inked in exactly dur seconds (default: its natural pen speed)
    layer  the base layer (default sk.layer). A drawing uses layer-2 .. layer+6; put overlapping things 10 apart.
    f      +1 faces right, -1 faces left;  ang rotates (radians, + clockwise) about the local origin.
  It returns a dict of anchors in frame px (tuples), plus 'end' = the time the drawing is complete.
  The paper (occluders) of a drawing goes down with its first stroke, so nothing is ever translucent.
  Every xxx() has a xxx_fig(...) -> BFig twin; dynamic versions xxx_dyn(u, ...) return the items of ONE frame
  (u = scene time) to append to a shot's dynamic list; pass t_rev=<time> to see them ink in from that time.
  Small props take the same (sk, x, y, s, f, ang, t0, dur, layer) plus the keywords shown.
  Generic: place(sk, F, x, y, ...) writes any fig; moved(F, dx, dy, ang, piv, sc) / merge(F, G) compose figs; dyn(F, x, y, s, f, ang, layer, t_rev, u) one frame of any fig.
  clip_water(F, wl=0) keeps only what is above the local waterline y = wl (half-submerged things).

COLOUR RULES: the accent ink (sk.red = EGYPTIAN BLUE) is used here ONLY by flood_line (the one blue line under the
  chest at p22/p26/p29/p33 and the flood over the Osiris bed at p78) and by the wedjat eye. Everything else is ink
  with earth washes (ochre, sienna, sand, olive-grey, umber). Molten lead, gold and the sun disc are ochre with an
  umber core. No blood colour anywhere.

PUBLIC API  (anchors listed after '->'; every function also returns 'end')
 BIRDS
  kite(sk, x, y, s, f, ang, t0, dur, layer, pose='fly'|'hover'|'perch', flap=0.0)   span ~330 px at s=1
       Isis / Nephthys as kites (black kite: long angled wings, five-fingered primaries, LONG UNFORKED tail with a
       straight end, hooked beak, ochre cere). fly: flap = phase 0..1 of the beat. hover: both wings raised and
       fanned, tail spread (over the bier). perch: wings folded, origin at the feet (put it on a branch point).
       -> beak, eye, body, feet, wing_tip, tail
  kite_dyn(u, x, y, s, f, pose, rate=1.2, path=None, t0=0, dur=4, layer, t_rev, bob=6)  wings beating (fly), or the
       fanned wings breathing slowly (hover, rate ~0.35); path = list of points flown along from t0 over dur
  swallow(sk, x, y, s, f, ang, t0, dur, layer, flap=0.0)  small dark bird, scythe wings, deep forked tail (~120 px)
       -> beak, body
  swallow_circle_dyn(u, cx, cy, rx=150, ry=40, period=3.0, s=1, layer=60, behind_layer=None, phase=0.0)
       circling a pillar: the bird faces its direction of travel, banks, and is drawn at behind_layer (if given)
       while it passes behind the pillar
 BEASTS
  hippo(sk, x, y, s, f, ang, t0, dur, layer, water=True, sink=0.0, mouth=0.0)  ~380 px long
       water=True: (x, y) is ON the waterline; only head (eyes, ears, nostrils) and back show; sink 0..1 takes it
       under (ripple rings drawn). water=False: whole animal standing, (x, y) at the feet (Set as hippo).
       -> eye, snout, back, ears
  hippo_dyn(u, x, y, s, f, t0, dur, layer, t_rev)  one hippo submerging from t0 over dur (ripples spread)
  crocodile(sk, x, y, s, f, ang, t0, dur, layer, water=True)  ~430 px; water=True half-submerged at the waterline
       (x, y): snout, eye knobs, scute ridge and tail crest above water.  -> snout, eye, tail
  ammit(sk, x, y, s, f, ang, t0, dur, layer)  papyrus skin: flat olive / ochre / sienna fills, ink outline;
       crocodile head, lion forebody with striped mane, hippo hindquarters, seated on the baseline (x, y).
       Height ~230 px.  -> jaw, eye, paw, rump
  fish(sk, kind, x, y, s, f, ang, t0, dur, layer)  kind: 'oxyrhynchus' (long down-curved snout, Mormyrus) |
       'lepidotus' (deep carp body, big scales, barbels: Barbus bynni) | 'phagrus' (slim striped tiger-fish with
       teeth and forked tail: Hydrocynus). ~180-200 px long. -> mouth, eye, label (a point 34 px below)
  fish_row(sk, x, y, s=1, gap=280, t0, dur, layer, labels=False, size=26)  the three in a row (oxyrhynchus
       centre); labels=True writes the names whole and fast (0.25 s each). -> label_<kind>, <kind> (centres)
  scorpion(sk, x, y, s, f, ang, t0, dur, layer, sting=0.0)  top view, ~110 px long, pincers forward (+x).
       -> sting, head
 THE CHEST (man-length, ~420 px, slightly coffin-shaped: taller and deeper at the head end; ornamented lid)
  chest(sk, x, y, s, f, ang, t0, dur, layer, state='closed', lid=None, contents=None)
       (x, y) = middle of the front bottom edge. state: 'open' | 'closing' (pass lid 0..1) | 'closed' | 'sealed'
       (ochre lead along every lid seam, a little glow) | 'floating' (sealed, sitting on ONE blue flood line) |
       'opened' (lid swung right back; contents='linen' shows a folded linen shroud inside, nothing else).
       lid: 1 = open (lid leaning back past upright), 0 = shut.
       -> lid_front, lid_mid, inside, head_end, foot_end, top, seam, waterline (floating)
  chest_dyn(u, x, y, s, f, t0, dur, layer, lid_from=1, lid_to=0, state='open', t_rev)  the lid coming down
       (the cut is on the close); after t0+dur it is shut.
  chest_float_dyn(u, x, y, s, f, layer, bob=5, rock=0.03, line=True, w_line=(-360, 360))  bobbing on the blue line
  flood_line(sk, x0, x1, y, t0=None, dur=0.8, amp=4, period=210, w=3.2, layer=None, phase=0)  the one blue line
  flood_line_dyn(u, x0, x1, y, layer, amp=4, period=210, speed=40, w=3.2)  the same, drifting
 TREE AND PILLAR (Byblos, p33-p37)
  tree_pillar(sk, stage, x, y, s, t0, dur, layer)  (x, y) = foot of the trunk / pillar on the ground line.
       stage 'bush' (a young tamarisk-like erica, chest lying against its roots) | 'trunk' (the great trunk with a
       cutaway window: the chest upright inside) | 'pillar' (the trunk dressed as a column holding up a hall roof)
       | 'wrapped' (the pillar wound in linen bands). Pillar ~620 px tall at s=1.
       -> top, base, chest (centre of the hidden chest), crown, window (trunk)
 BOATS  (x, y) = the middle of the waterline. water=True (default for skiff, ship, ferry) sets the hull 12-14 px
  deep (hidden below the line) with ripple strokes; draw the river itself in your set.
  skiff(sk, x, y, s, f, ang, t0, dur, layer, water=True)  papyrus skiff, ~360 px: bound bundles, umbel ends.
       -> seat (a seated paddler's seat point), stand, bow, stern, paddle_water
  ship(sk, x, y, s, f, ang, t0, dur, layer, sail=1.0, water=True)  sea-going ship, ~620 px, rectangular sail between two yards,
       hogging truss, steering oars, papyrus-umbel stern. sail 0 furled .. 1 full. -> deck, helm, bow, stern, mast_top
  ship_dyn(u, x, y, s, f, layer, rock=0.035, heave=6, period=4.0, sail=1.0, t_rev)  rocking on the swell
  sun_boat(sk, x, y, s, f, ang, t0, dur, layer, serpent=True, disc=True, glow=True, water=False)  Ra's barque, ~560 px: crescent hull,
       umbel ends, central shrine with the ochre disc above, steering oar; a wavy SERPENT LINE (ink, Apep as a line)
       below. -> prow (where Set stands), spear_tip (the point his spear aims at, on the serpent line), shrine,
       disc, helm, deck
  ferry(sk, x, y, s, f, ang, t0, dur, layer, water=True)  plank ferry, ~420 px, a raised stern deck for the
       ferryman, a mooring post. -> pole_hand, stand (ferryman), passenger, bow
  stone_boat(sk, x, y, s, f, ang, t0, dur, layer, sink=0.0, real=True)  the "stone" boats of p65; real=True is
       Set's true stone (heavy blocks), real=False Horus's cedar plastered to look like stone (joints painted on).
       sink 0..1 tilts it bow-up and takes it under with ripples. -> deck, bow, stern
  stone_boat_dyn(u, x, y, s, f, t0, dur, layer, t_rev)  Set's boat going down
 SIGNS AND THE JUDGEMENT
  wedjat(sk, x, y, s, f, ang, t0, dur, layer, fill=True)  the Eye of Horus in its standard form, accent blue:
       eye with iris, cosmetic line, brow, the falcon cheek-mark (vertical, with its foot) and the spiral tail.
       ~200 px wide at s=1; (x, y) = the iris. f=-1 mirrors (the left eye). -> iris, brow, mark, spiral
  wedjat_dyn(u, x0, y0, x1, y1, s0=1, s1=1, t0=0, dur=1.5, layer, f=1)  the eye lifted away (ease in-out)
  balance_eg(sk, x, y, s, t0, dur, layer, tilt=0.0, heart=True, feather=True)  the Egyptian standing balance:
       film 2's beam and pans hung on a post with a plummet; heart-jar on the left pan, Maat's plume on the right.
       (x, y) = foot of the post on the baseline; ~470 px tall. -> pan_l, pan_r, heart, feather, top, beam
  heart_jar(sk, x, y, s, ...) ; maat_feather(sk, x, y, s, ...)  (y = the bottom they stand on)
  djed(sk, x, y, s, t0, dur, layer, label=False)  the djed pillar (four bars), ~230 px; label=True: a "?" beside.
       -> top, base, label
  osiris_bed(sk, x, y, s, t0, dur, layer, grow=1.0)  shallow wooden tray in Osiris's outline (crown, crossed
       arms), seen from above, dark soil, barley shoots (ink + ochre) grown to `grow` 0..1. ~500 px long, head
       to the right. -> head, feet, centre, flood_y (where a flood line can pass, below the tray)
  osiris_bed_dyn(u, x, y, s, t0, dur, layer)  the shoots growing from t0 over dur
 SMALL PROPS (desk size; (x, y) = the centre unless noted)
  crook_flail(sk, x, y, s, crossed=True)  -> crook, flail
  white_crown(sk, x, y, s, plumes=False)  (y = brim; plumes=True: the atef)  -> brim, tip
  diadem(sk, x, y, s)  gold fillet with a cobra in front, streamers behind  -> rim, top
  cow_helmet(sk, x, y, s)  Egyptian wig-cap with lyre-shaped cow horns and a small ochre disc  (y = rim) -> rim, top
  gold_ring(sk, x, y, s) ; gold_disc(sk, x, y, s, glow=True)  (the glow only shows at night)
  harpoon(sk, x, y, s, f, ang, line=True)  (x, y) = barbed point; shaft to -x, a coiled line. -> point, butt, line_end
  lettuce_bed(sk, x, y, s, cols=4, rows=3)  garden plot of square basins with cos lettuces (x, y) = front centre
  letter(sk, x, y, s, ang)  rolled papyrus tied with cord and a clay seal -> seal
  hair_lock(sk, x, y, s, ang) ; bandage_roll(sk, x, y, s, tail=1.0) -> tail_end
  lead_ladle(sk, x, y, s, f, ang, glow=True, pour=False)  long handle, bowl of molten lead (ochre, umber core, glow)
       (x, y) = bowl. -> bowl, lip, handle
  headless_statue(sk, x, y, s, f)  standing flint figure on its base, the neck cut clean; (x, y) = base foot
       -> neck, base
  healing_statue(sk, x, y, s, f, pour=0.0)  a small statue on a stela base ruled with EMPTY columns, a stone water
       basin in front; pour 0..1 draws water running down into the basin. (x, y) = foot. -> top, basin, spout
  lotus_pair(sk, x, y, s, t0, dur, layer, grow=1.0)  two lotus flowers on stems from a little mound
       (y = ground). -> flower_l, flower_r
"""
import math
import numpy as np
import beasts as B
from beasts import BFig, _sm, _resample, _normals
from ink2 import (seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, wave, Sketch, at_time, GLOW, HIC,
                  clip_below, clip_poly_below)
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, LINEN, FIRE, EMBER, IRON, SAND, SIENNA,
                 LIMESTONE, PAPYRUS, OSIRISW, LINENW, CREAMW, SKIN2)

TAU = 2 * math.pi
WOOD = (156, 112, 74)       # cedar
WOODD = (120, 86, 60)
KITEC = (132, 104, 80)      # a black kite's warm dark brown (wash)
REED = (176, 164, 112)      # papyrus bundles
FLINT = (128, 122, 114)


# ======================================================================= placement and fig helpers
def _fit(sk, i0, ts, te):
    """retime items i0.. so they run exactly from ts to te (stretch or squeeze)"""
    S = sk.items[i0:]
    if not S:
        return
    end = max(it[-2] + it[-1] for it in S)
    k = (te - ts) / max(1e-6, end - ts)
    sk.items[i0:] = [it[:-2] + (ts + (it[-2] - ts) * k, it[-1] * k) for it in S]
    sk.t = te


def place(sk, F, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, lw=None, wash=True):
    """write any fig into sk (see module conventions). Returns anchors in frame px and 'end'."""
    base = sk.layer
    if layer is not None:
        sk.on(layer)
    if t0 is not None:
        sk.at(t0)
    ts, i0 = sk.t, len(sk.items)
    B.put(sk, F, x, y, s, f, ang, lw=lw, wash=wash)
    if dur is not None:
        _fit(sk, i0, ts, ts + dur)
    else:
        sk.t = max([it[-2] + it[-1] for it in sk.items[i0:]] + [ts])
    sk.layer = base if layer is not None else sk.layer
    A = {k: B.anchor(F, k, x, y, s, f, ang) for k, v in F.anchors.items() if isinstance(v, tuple)}
    A['end'] = sk.t
    return A


def dyn(F, x, y, s=1.0, f=1, ang=0.0, layer=50, t_rev=None, u=0.0, lw=None):
    """the items of one frame of fig F (complete, or inking in from t_rev)"""
    return B.items(F, x, y, s, f, layer, ang, t_rev, u, lw=lw)


def _cl(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def _shape(F, P, col=None, a=0.55, w=2.2, lo=0, g='body', line_a=1.0):
    """an opaque shape: paper, wash, closed outline"""
    P = np.asarray(P, float)
    F.occ(P, g=g, lo=lo)
    if col is not None:
        F.wash(P, col, a, g=g, lo=lo)
    if w:
        F.s(_cl(P), w=w, a=line_a, g=g, lo=lo)


def moved(F, dx=0.0, dy=0.0, ang=0.0, piv=(0.0, 0.0), sc=1.0):
    """a copy of F rotated about piv by ang, scaled by sc about piv, then shifted"""
    G = BFig()
    piv = np.asarray(piv, float)

    def m(P):
        P = np.asarray(P, float)
        if ang:
            P = rot(P.reshape(-1, 2), piv, ang).reshape(P.shape)
        if sc != 1.0:
            P = piv + (P - piv) * sc
        return P + np.array([dx, dy])
    for p in F.parts:
        G.parts.append(dict(p, P=m(p['P'])))
    G.anchors = {k: tuple(m(np.array(v, float))) for k, v in F.anchors.items() if isinstance(v, tuple)}
    return G


def merge(F, G):
    F.parts += G.parts
    F.anchors.update(G.anchors)
    return F


def clip_water(F, wl=0.0):
    """keep only the part of F above the local waterline y = wl"""
    G = BFig()
    G.anchors = dict(F.anchors)
    for p in F.parts:
        if p['k'] in ('s', 'r'):
            for q in clip_below(p['P'], wl):
                if len(q) > 1:
                    G.parts.append(dict(p, P=q))
        else:
            Q = clip_poly_below(p['P'], wl)
            if Q is not None and len(Q) >= 3:
                G.parts.append(dict(p, P=Q))
    return G


def _ripples(F, x0, x1, wl=0.0, n=3, lo=3, rng=None, a=0.75, spread=1.0):
    """short broken water strokes along the waterline"""
    rng = rng or np.random.default_rng(3)
    xs = np.linspace(x0, x1, n + 1)
    for i in range(n):
        a0 = xs[i] + rng.uniform(0, 8)
        a1 = xs[i + 1] - rng.uniform(4, 14)
        if a1 - a0 > 8:
            F.s(_sm((a0, wl + 1), ((a0 + a1) / 2, wl - 1.5), (a1, wl + 1)), w=1.5, a=a, lo=lo)
    for k in range(2):
        yy = wl + 9 + 9 * k
        c = (x0 + x1) / 2 + rng.uniform(-20, 20)
        hw = (x1 - x0) * (0.42 - 0.12 * k) * spread
        F.s(seg((c - hw, yy), (c + hw, yy), 6), w=1.1, a=0.45, lo=lo)


def _ease(q):
    q = min(1.0, max(0.0, q))
    return q * q * (3 - 2 * q)


# ======================================================================= BIRDS
def _wing(F, sh, ang, L, chord, lo, col=KITEC, nprim=5, spread=1.0, fs=1.0, lw=2.0, detail=1, tipcol=DARK):
    """a raptor's spread wing from the shoulder sh, axis at screen angle ang (radians), L long, chord wide, the
    trailing edge on the 'back' side for a bird facing +x. nprim fingered primaries fanned by `spread`.
    fs foreshortens the length. Returns the tip."""
    sh = np.asarray(sh, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([math.sin(ang), -math.cos(ang)])
    if n[0] > 0:                       # keep the trailing edge toward the tail
        n = -n
    L = L * fs

    def P(u, v):
        return sh + d * u * L + n * v * chord
    le = [P(0.0, -0.08), P(0.22, -0.2), P(0.45, -0.24), P(0.62, -0.2), P(0.8, -0.12), P(0.97, -0.02)]
    out = [np.array(_sm(*le))]
    fing = []
    for k in range(nprim):
        t = k / max(1, nprim - 1)
        tip = P(1.0 + 0.04 * spread - 0.28 * t, 0.02 + (0.5 + 0.12 * spread) * t)
        root = P(0.76 - 0.2 * t, 0.18 + 0.36 * t)
        notch = P(0.9 - 0.27 * t + 0.02, 0.1 + 0.48 * t + 0.07 * spread)
        if k == 0:
            out.append(np.array(_sm(tuple(le[-1]), tuple(tip))))
        out.append(np.array(_sm(tuple(out[-1][-1]), tuple(tip - d * L * 0.01 + n * chord * 0.02), tuple(tip))))
        if k < nprim - 1:
            out.append(np.array(_sm(tuple(tip), tuple((tip + notch) / 2 + n * chord * 0.04), tuple(notch))))
        fing.append((notch, root))
    last = out[-1][-1]
    sec = [tuple(last)]
    m = 5
    for j in range(1, m + 1):
        u = 0.7 - 0.66 * j / m
        sec.append(tuple(P(u + 0.06, 0.88 + 0.06 * math.sin(j))))
        sec.append(tuple(P(u, 0.8)))
    sec[-1] = tuple(P(0.02, 0.62))
    out.append(np.array(_sm(*sec)))
    O = np.vstack(out)
    F.occ(O, lo=lo)
    F.wash(O, col, 0.62, lo=lo)
    F.s(O, w=lw, lo=lo)
    if detail:
        # coverts, a darker hand, finger separations, secondary quills
        F.s(np.array(_sm(tuple(P(0.04, 0.3)), tuple(P(0.35, 0.26)), tuple(P(0.62, 0.18)), tuple(P(0.8, 0.08)))),
            w=1.1, a=0.75, lo=lo)
        F.s(np.array(_sm(tuple(P(0.06, 0.05)), tuple(P(0.3, -0.04)), tuple(P(0.5, -0.08)))), w=0.9, a=0.55, lo=lo)
        hand = np.vstack([np.array(_sm(tuple(P(0.72, -0.17)), tuple(P(0.76, 0.2)), tuple(P(0.56, 0.6)))),
                          [P(0.6, 0.75), P(0.95, 0.4), P(1.0, 0.0)]])
        F.wash(hand, tipcol, 0.35, lo=lo)
        for notch, root in fing[:-1]:
            F.s(seg(notch, root, 5), w=1.0, a=0.8, lo=lo)
        for j in range(1, 5):
            u = 0.62 - 0.14 * j
            F.s(seg(P(u, 0.32), P(u - 0.02, 0.82), 4), w=0.8, a=0.55, lo=lo)
    return P(1.0, 0.0)


def _kite_body(F, lo, tail_spread=0.0, lw=2.2, detail=1):
    """body, head and the long UNFORKED tail of a kite, facing +x, centre at the origin. Returns anchors."""
    ts = 1.0 + tail_spread
    top = _sm((80, -14), (66, -24), (46, -22), (20, -15), (-20, -9), (-52, -5))
    tail = [(-52, -5), (-100, -6 - 7 * tail_spread), (-152, -9 - 16 * tail_spread),
            (-155, -1 - 6 * tail_spread), (-156, 8 + 6 * tail_spread), (-152, 17 + 18 * tail_spread),
            (-100, 15 + 8 * tail_spread), (-50, 10)]
    bot = _sm((-50, 10), (-20, 16), (14, 18), (44, 10), (62, 2), (74, -2))
    body = np.vstack([top, _sm(*tail[:3]), seg(tail[2], tail[3], 3), _sm(*tail[3:6]), _sm(*tail[5:]), bot])
    F.occ(body, lo=lo)
    F.wash(body, KITEC, 0.6, lo=lo)
    F.s(_cl(body), w=lw, lo=lo)
    # pale head, ochre cere, hooked beak
    F.wash(ellpoly(62, -10, 20, 14, 20), CREAMW, 0.6, lo=lo)
    beak = np.vstack([_sm((78, -16), (88, -15), (95, -9), (94, -1)), _sm((94, -1), (90, -4), (85, -3)),
                      _sm((85, -3), (80, -2), (76, -6))])
    F.occ(beak, lo=lo + 1)
    F.wash(beak, DARK, 0.6, lo=lo + 1)
    F.s(_cl(beak), w=1.6, lo=lo + 1)
    F.wash(np.array([(76, -16), (82, -16), (82, -6), (76, -6)]), OCHRE, 0.7, lo=lo + 1)
    F.ink(ellpoly(66, -13, 3.6, 3.6, 10), lo=lo + 1)
    F.s(arc(66, -13, 6, 6, 160, 380), w=1.0, a=0.8, lo=lo + 1)
    if detail:
        F.s(_sm((58, -8), (40, -4), (22, 0)), w=0.8, a=0.5, lo=lo)
        for xx in range(-140, -60, 16):
            F.s(seg((xx, -5 - 8 * tail_spread * (xx + 52) / -100), (xx, 12 + 10 * tail_spread * (xx + 52) / -100), 3),
                w=0.9, a=0.55, lo=lo)
        for k in range(4):
            F.s(seg((26 - 10 * k, 4 + 2 * k), (18 - 10 * k, 10 + 2 * k), 3), w=0.8, a=0.5, lo=lo)
    return dict(beak=(94.0, -2.0), eye=(66.0, -13.0), body=(0.0, 0.0), tail=(-155.0, 3.0))


def kite_fig(pose='fly', flap=0.0, detail=1):
    """the kite rig (see kite)"""
    F = BFig()
    if pose == 'perch':
        G = BFig()
        A = _kite_body(G, 1, 0.0, detail=detail)
        # folded wing along the body side
        wingf = np.vstack([_sm((42, -12), (10, -20), (-40, -14), (-110, -2)),
                           _sm((-110, -2), (-60, 10), (-10, 12), (30, 6), (42, -12))])
        G.occ(wingf, lo=2)
        G.wash(wingf, KITEC, 0.5, lo=2)
        G.wash(np.vstack([_sm((-30, -12), (-110, -2)), _sm((-110, -2), (-40, 8))]), DARK, 0.4, lo=2)
        G.s(_cl(wingf), w=2.0, lo=2)
        if detail:
            G.s(_sm((34, -6), (0, -6), (-50, -2)), w=0.9, a=0.6, lo=2)
            for xx in (-60, -78, -94):
                G.s(seg((xx, -8), (xx + 26, 6), 3), w=0.8, a=0.55, lo=2)
        G = moved(G, ang=-0.85)
        # feathered thighs and legs to the feet at (0, 70) local, then shifted so feet are at the origin
        hip = np.array([2.0, 14.0])
        thigh = np.vstack([_sm((-14, 8), (-18, 30), (-8, 46)), _sm((-8, 46), (8, 44), (14, 20), (6, 6))])
        G.occ(thigh, lo=0)
        G.wash(thigh, KITEC, 0.6, lo=0)
        G.s(_cl(thigh), w=1.8, lo=0)
        for k in (-1, 1):
            G.s(seg((k * 2 + 0, 44), (k * 3 + 2, 66), 4), w=2.0, lo=0)
        for dx in (-10, 4, 14):
            G.s(_sm((2, 66), (dx * 0.7 + 2, 70), (dx + 2, 72)), w=1.6, lo=0)
        G.s(_sm((-2, 66), (-10, 70), (-14, 74)), w=1.6, lo=0)
        G.anchors.update(feet=(2.0, 72.0))
        G.anchors.update({k: tuple(rot(np.array([v]), (0, 0), -0.85)[0]) for k, v in A.items()})
        G.anchors['feet'] = (2.0, 72.0)
        F = moved(G, dy=-72.0, dx=-2.0)
        F.anchors['wing_tip'] = F.anchors['tail']
        return F
    if pose == 'hover':
        sh = (14.0, -10.0)
        far = _wing(F, (6, -14), -2.05, 190, 74, 0, spread=1.0, fs=0.92, detail=detail)
        A = _kite_body(F, 1, tail_spread=0.8, detail=detail)
        near = _wing(F, sh, -1.12, 200, 80, 3, spread=1.0, detail=detail)
        # dangling legs
        for dx in (0, 10):
            F.s(_sm((dx, 16), (dx - 4, 30), (dx - 2, 40)), w=1.8, lo=0)
            F.s(_sm((dx - 2, 40), (dx + 6, 44)), w=1.4, lo=0)
        F = moved(F, ang=-0.18)
        F.anchors.update({k: tuple(rot(np.array([v]), (0, 0), -0.18)[0]) for k, v in A.items()})
        F.anchors['wing_tip'] = tuple(rot(np.array([near]), (0, 0), -0.18)[0])
        F.anchors['feet'] = F.anchors['body']
        return F
    # fly: one beat, flap 0 = wings up, 0.5 = wings down
    c = math.cos(TAU * flap)
    a = -1.9 - 2.5 * (1 - c) / 2          # up (-1.9) .. back and short (-pi) .. down (+1.9)
    fs = 0.3 + 0.7 * abs(math.sin(a))
    sp = 0.4 + 0.6 * abs(math.sin(a))
    if a > -2.6:
        _wing(F, (4, -12), a - 0.2, 190, 74, 0, spread=sp, fs=fs * 0.9, detail=0)
    A = _kite_body(F, 1, tail_spread=0.15, detail=detail)
    near = _wing(F, (14, -8), a, 200, 80, 3, spread=sp, fs=fs, detail=detail)
    F.anchors.update(A)
    F.anchors['wing_tip'] = tuple(near)
    F.anchors['feet'] = (6.0, 18.0)
    return F


def kite(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, pose='fly', flap=0.0, detail=1):
    """a kite (Isis / Nephthys). See the module docstring."""
    return place(sk, kite_fig(pose, flap, detail), x, y, s, f, ang, t0, dur, layer)


def kite_dyn(u, x, y, s=1.0, f=1, pose='fly', rate=1.2, path=None, t0=0.0, dur=4.0, layer=60, t_rev=None, bob=6.0,
             ang=0.0):
    """one frame of a kite: wings beating (fly) or the fanned wings breathing (hover), bobbing gently;
    along `path` (frame points) from t0 over dur if given"""
    if path is not None:
        Pp = _resample(np.asarray(path, float), 2.0)
        q = _ease((u - t0) / dur)
        i = min(len(Pp) - 1, int(q * (len(Pp) - 1)))
        x, y = Pp[i]
        j = min(len(Pp) - 1, i + 3)
        if j > i:
            f = 1 if Pp[j][0] >= Pp[i][0] else -1
    ph = (u * rate) % 1.0
    if pose == 'hover':
        F = kite_fig('hover', detail=1)
        br = 0.06 * math.sin(TAU * ph)
        F = moved(F, ang=br, piv=(0, 0))
        y = y + bob * math.sin(TAU * ph + 1.0)
    elif pose == 'perch':
        F = kite_fig('perch')
    else:
        F = kite_fig('fly', ph, detail=0)
        y = y + bob * math.sin(TAU * ph + 2.2)
    return dyn(F, x, y, s, f, ang, layer, t_rev, u)


def swallow_fig(flap=0.0):
    """small dark swallow facing +x, centre at the origin; deep forked tail streamers; span ~120 px"""
    F = BFig()
    c = math.cos(TAU * flap)
    a = -1.2 + 1.5 * (1 - c) / 2

    def wing(sh, a, L, lo):
        d = np.array([math.cos(a), math.sin(a)])
        n = np.array([-d[1], d[0]])
        if n[0] > 0:
            n = -n
        sh = np.asarray(sh, float)
        tip = sh + d * L - n * L * 0.12
        Wp = np.vstack([_sm(tuple(sh + n * -2), tuple(sh + d * L * 0.5 - n * L * 0.1), tuple(tip)),
                        _sm(tuple(tip), tuple(sh + d * L * 0.55 + n * L * 0.12), tuple(sh + n * 10))])
        F.ink(Wp, lo=lo)
        F.occ(Wp, lo=lo)
        F.s(Wp, w=1.2, lo=lo)
        return tip
    fs = 0.55 + 0.45 * abs(math.sin(a))
    wing((0, -3), a - 0.25, 58 * fs * 0.9, 0)
    body = np.vstack([_sm((22, -3), (14, -7), (0, -6), (-14, -3)),
                      [(-30, -4), (-58, -14), (-34, 0), (-56, 8), (-28, 4)],
                      _sm((-14, 4), (0, 6), (14, 4), (22, 1))])
    F.occ(body, lo=1)
    F.ink(body, lo=1)
    F.s(_cl(body), w=1.2, lo=1)
    F.wash(ellpoly(17, 2, 5, 3, 10), SIENNA, 0.8, lo=2)
    F.occ(ellpoly(4, 3, 9, 2.5, 10), lo=2)
    F.wash(ellpoly(4, 3, 9, 2.5, 10), CREAMW, 0.6, lo=2)
    F.s(seg((22, -2), (27, -1), 3), w=1.4, lo=2)
    wing((2, -4), a, 62 * fs, 3)
    F.anchors.update(beak=(27.0, -1.0), body=(0.0, 0.0))
    return F


def swallow(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, flap=0.0):
    return place(sk, swallow_fig(flap), x, y, s, f, ang, t0, dur, layer)


def swallow_circle_dyn(u, cx, cy, rx=150.0, ry=40.0, period=3.0, s=1.0, layer=60, behind_layer=None, phase=0.0,
                       rate=5.0, t_rev=None):
    """the swallow circling a pillar centred at (cx, cy); faces its direction of travel; drawn at behind_layer
    (if given) while on the far side, and slightly smaller there"""
    th = TAU * (u / period + phase)
    x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
    vx = -math.sin(th)
    far = math.sin(th) < 0
    sc = s * (0.82 if far else 1.0)
    bank = 0.25 * math.cos(th) * (1 if vx > 0 else -1)
    L = behind_layer if (far and behind_layer is not None) else layer
    F = swallow_fig((u * rate) % 1.0)
    return dyn(F, x, y, sc, 1 if vx >= 0 else -1, bank, L, t_rev, u)


# ======================================================================= BEASTS
HIPPOC = (128, 112, 100)
CROCC = (124, 124, 96)


def hippo_fig(water=True, sink=0.0, mouth=0.0, detail=1):
    """the hippopotamus facing +x. water=False: whole, feet at y=0. water=True: the waterline at y=0 (local),
    only what shows above it; sink 0..1 takes it under."""
    F = BFig()
    body = np.vstack([
        _sm((-178, -112), (-170, -150), (-130, -172), (-60, -178), (10, -172), (60, -160), (92, -150)),
        _sm((92, -150), (112, -158), (136, -160), (160, -150), (186, -138), (204, -126), (210, -108), (204, -88)),
        _sm((204, -88), (188, -76), (150, -74), (118, -70), (98, -58), (84, -44)),
        [(80, -30), (80, 0), (46, 0), (44, -26)],
        _sm((44, -26), (0, -22), (-60, -22), (-92, -28)),
        [(-96, -20), (-100, 0), (-136, 0), (-142, -36)],
        _sm((-142, -36), (-168, -60), (-180, -90), (-178, -112))])
    lo = 1
    F.occ(body, lo=lo)
    F.wash(body, HIPPOC, 0.62, lo=lo)
    F.wash(np.vstack([_sm((-170, -140), (-60, -176), (60, -160), (140, -156), (200, -124)),
                      _sm((200, -124), (100, -138), (-60, -150), (-170, -126))]), DARK, 0.25, lo=lo)
    F.s(_cl(body), w=2.4, lo=lo)
    # ears, eye knob, nostril bumps, jaw line
    for ex, ey in ((112, -158), (100, -156)):
        E = _sm((ex - 6, ey + 2), (ex - 4, ey - 12), (ex + 4, ey - 12), (ex + 6, ey + 2))
        F.occ(np.vstack([E, [(ex, ey + 4)]]), lo=lo)
        F.s(E, w=1.8, lo=lo)
    F.s(_sm((124, -160), (132, -170), (144, -169), (150, -158)), w=1.8, lo=lo)
    F.ink(ellpoly(138, -163, 3.2, 3.0, 10), lo=lo)
    F.s(_sm((186, -138), (192, -146), (200, -142), (204, -128)), w=1.6, lo=lo)
    F.ink(ellpoly(197, -138, 2.6, 2.0, 8), lo=lo)
    F.s(_sm((206, -100), (180, -98 + 8 * mouth), (140, -102)), w=1.4, a=0.85, lo=lo)
    if detail:
        F.s(_sm((96, -150), (104, -120), (98, -84)), w=1.0, a=0.6, lo=lo)
        F.s(_sm((40, -150), (20, -110), (40, -60)), w=0.9, a=0.45, lo=lo)
        F.s(_sm((-110, -140), (-130, -100), (-120, -50)), w=0.9, a=0.45, lo=lo)
        for k in range(4):
            F.s(seg((150 + 8 * k, -126 + 2 * k), (154 + 8 * k, -118 + 2 * k), 3), w=0.8, a=0.5, lo=lo)
    F.anchors.update(eye=(138.0, -163.0), snout=(206.0, -112.0), back=(-60.0, -178.0), ears=(106.0, -168.0))
    if not water:
        return F
    wl = -100.0 - 84.0 * _ease(sink)
    G = clip_water(moved(F, dy=-wl), 0.0)
    rng = np.random.default_rng(5)
    exposed = sink < 0.98
    _ripples(G, -200, 230, 0.0, n=6, lo=3, rng=rng, spread=1.0 + 0.6 * sink)
    if sink > 0.3:
        for k in range(2):
            r = 60 + 90 * sink + 40 * k
            G.s(arc(40, 4, r * 1.6, r * 0.14, 10, 170), w=1.0, a=0.5 * (1.2 - sink * 0.5), lo=3)
    G.anchors = {k: (v[0], v[1] - wl) for k, v in F.anchors.items()}
    return G


def hippo(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, water=True, sink=0.0, mouth=0.0):
    """a hippopotamus in the river (water=True, (x, y) on the waterline) or standing (water=False)"""
    return place(sk, hippo_fig(water, sink, mouth), x, y, s, f, ang, t0, dur, layer)


def hippo_dyn(u, x, y, s=1.0, f=1, t0=0.0, dur=2.0, layer=50, t_rev=None):
    """one frame of a hippo submerging from t0 over dur"""
    return dyn(hippo_fig(True, _ease((u - t0) / dur)), x, y, s, f, 0.0, layer, t_rev, u)


def crocodile_fig(water=True, detail=1):
    """the Nile crocodile facing +x; water=True: half-submerged, the waterline at y=0"""
    F = BFig()
    top = [(232, -18), (210, -24), (170, -27), (128, -30), (112, -42), (96, -44), (84, -34), (64, -36)]
    ridge = [(64, -36)]
    for k in range(13):
        xx = 50 - k * 22
        h = -40 + 0.0 * k
        ridge += [(xx + 6, h - 2), (xx, h - 9 + 0.3 * k), (xx - 6, h - 2)]
    tail = [(-230, -28), (-300, -18), (-350, -8), (-356, -4)]
    bot = [(-350, 2), (-300, 0), (-230, -6), (-120, -2), (-40, 4), (40, 4), (110, -4), (180, -8), (232, -10)]
    body = np.vstack([_sm(*top), np.array(ridge), _sm(*tail), _sm(*bot), [(236, -14)]])
    F.occ(body, lo=1)
    F.wash(body, CROCC, 0.62, lo=1)
    F.wash(np.vstack([_sm(*top), np.array(ridge), _sm(*tail), _sm((-350, -4), (-120, -22), (60, -26), (232, -16))]),
           DARK, 0.3, lo=1)
    F.s(_cl(body), w=2.2, lo=1)
    F.ink(ellpoly(102, -40, 4.2, 3.0, 10), lo=1)
    F.s(_sm((92, -42), (100, -52), (110, -50), (114, -42)), w=1.8, lo=1)
    F.s(_sm((232, -12), (200, -12), (170, -14), (140, -16)), w=1.3, a=0.85, lo=1)
    for k in range(5):
        xx = 210 - 14 * k
        F.s(seg((xx, -13), (xx - 2, -8), 2), w=1.0, a=0.8, lo=1)
    F.ink(ellpoly(226, -21, 2.4, 1.8, 8), lo=1)
    if detail:
        for k in range(16):
            xx = 40 - 22 * k
            F.s(seg((xx, -30), (xx - 4, -14), 3), w=0.8, a=0.45, lo=1)
        F.s(_sm((60, -24), (-100, -20), (-260, -14)), w=0.8, a=0.45, lo=1)
    if not water:
        for lx, fr in ((70, 1), (-120, -1)):
            leg = np.vstack([_sm((lx - 14, -6), (lx - 20, 8), (lx - 10, 18)), [(lx + 14, 18)],
                             _sm((lx + 6, 14), (lx + 8, 2), (lx + 14, -6))])
            F.occ(leg, lo=0)
            F.wash(leg, CROCC, 0.6, lo=0)
            F.s(_cl(leg), w=1.8, lo=0)
        F.anchors.update(snout=(236.0, -16.0), eye=(102.0, -38.0), tail=(-356.0, -4.0))
        return moved(F, dy=-18.0)
    G = clip_water(moved(F, dy=30.0), 0.0)
    _ripples(G, -360, 250, 0.0, n=8, lo=3)
    G.s(_sm((236, 2), (250, 6), (262, 4)), w=1.2, a=0.7, lo=3)
    G.anchors.update(snout=(236.0, 14.0), eye=(102.0, -8.0), tail=(-356.0, 0.0))
    return G


def crocodile(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, water=True):
    return place(sk, crocodile_fig(water), x, y, s, f, ang, t0, dur, layer)


def ammit_fig(detail=1):
    """Ammit, papyrus skin: flat fills with a firm ink outline, seated on the baseline y=0, facing +x"""
    F = BFig()
    lw = 2.4
    # hippo hindquarters, seated (the haunch on the ground), short hind leg folded
    hind = np.vstack([_sm((-40, -120), (-90, -128), (-128, -108), (-140, -70), (-132, -28), (-118, -4)),
                      [(-118, 0), (-40, 0)],
                      _sm((-40, 0), (-30, -40), (-24, -80), (-40, -120))])
    _shape(F, hind, SIENNA, 0.75, lw, lo=0)
    F.s(_sm((-120, -40), (-80, -30), (-54, -10), (-60, 0)), w=1.6, lo=0)
    F.s(_sm((-138, -60), (-150, -44), (-148, -30)), w=1.6, lo=0)
    # lion forebody and straight forelegs, paws on the baseline
    fore = np.vstack([_sm((-40, -122), (0, -150), (40, -156), (58, -150)),
                      _sm((58, -150), (64, -100), (56, -40), (58, -8)), [(84, -8), (86, 0), (40, 0)],
                      _sm((40, 0), (36, -40), (24, -70), (-4, -86), (-26, -84))])
    _shape(F, fore, OCHRE, 0.8, lw, lo=1)
    F.s(_sm((40, -100), (38, -50), (30, -8)), w=1.4, lo=1)
    F.s(_sm((30, -8), (30, 0)), w=1.4, lo=1)
    for k in range(3):
        F.s(seg((64 + 7 * k, -8), (64 + 7 * k, 0), 2), w=1.0, lo=1)
    # striped mane (the lappets of a wig-like mane), draped over the shoulders
    mane = np.vstack([_sm((4, -146), (20, -190), (56, -206), (90, -196)),
                      _sm((90, -196), (98, -150), (84, -104), (60, -88)), _sm((60, -88), (22, -104), (4, -146))])
    _shape(F, mane, OCHRE, 0.55, lw, lo=2)
    for k in range(7):
        q = k / 6.0
        a = np.array([12 + 74 * q, -156 - 42 * math.sin(math.pi * (0.2 + 0.75 * q))])
        b = np.array([28 + 52 * q, -100 + 6 * q])
        F.s(seg(a, b, 6), w=1.3, lo=2)
        if k < 6 and k % 2 == 0:
            a2 = np.array([12 + 74 * (q + 1 / 6), -156 - 42 * math.sin(math.pi * (0.2 + 0.75 * (q + 1 / 6)))])
            b2 = np.array([28 + 52 * (q + 1 / 6), -100 + 6 * (q + 1 / 6)])
            F.wash(np.array([a, a2, b2, b]), UMBERW, 0.55, lo=2)
    # crocodile head: heavy jaws, teeth, eye knob (olive), coming forward out of the mane
    head = np.vstack([_sm((70, -196), (96, -214), (126, -212)),
                      _sm((126, -212), (170, -200), (210, -190), (222, -182), (218, -172)),
                      _sm((218, -172), (180, -166), (136, -160), (98, -150)),
                      _sm((98, -150), (92, -170), (90, -186))])
    _shape(F, head, OLIVE, 0.75, lw, lo=3)
    F.s(_sm((104, -170), (160, -176), (216, -178)), w=1.5, lo=3)
    for k in range(8):
        xx = 124 + 11 * k
        yy = -173.5 - 0.06 * (xx - 124)
        F.s(np.array([(xx, yy - 1), (xx + 3, yy + 5), (xx + 6, yy - 1)]), w=1.0, lo=3)
    F.ink(ellpoly(114, -196, 4.8, 3.8, 10), lo=3)
    F.s(_sm((102, -204), (114, -212), (128, -205)), w=1.8, lo=3)
    F.ink(ellpoly(212, -186, 2.4, 1.8, 8), lo=3)
    # baseline under it
    F.s(seg((-160, 1), (110, 1), 12), w=1.8, a=0.9, lo=0)
    F.anchors.update(jaw=(220.0, -176.0), eye=(114.0, -196.0), paw=(72.0, 0.0), rump=(-130.0, -60.0))
    return F


def ammit(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None):
    return place(sk, ammit_fig(), x, y, s, f, ang, t0, dur, layer)


FISH_NAMES = {'oxyrhynchus': 'oxyrhynchus', 'lepidotus': 'lepidotus', 'phagrus': 'phagrus'}


def fish_fig(kind='oxyrhynchus', detail=1):
    """one Nile fish facing +x, centre at the origin"""
    F = BFig()
    if kind == 'oxyrhynchus':        # Mormyrus: long body, long down-curved snout, long low dorsal fin
        body = np.vstack([_sm((60, -12), (30, -20), (-30, -20), (-70, -12), (-86, -6)),
                          [(-96, -18), (-104, -16), (-98, 0), (-104, 16), (-96, 18), (-86, 6)],
                          _sm((-86, 6), (-40, 16), (20, 16), (60, 8))])
        snout = np.vstack([_sm((60, -12), (84, -10), (100, -2), (106, 10)), _sm((106, 10), (100, 6), (82, 4), (60, 8))])
        col = (150, 142, 118)
        _shape(F, np.vstack([body, snout[::-1][:0]]), col, 0.55, 2.0, lo=0)
        _shape(F, snout, col, 0.55, 2.0, lo=1)
        F.s(_sm((-70, -13), (-20, -26), (40, -20)), w=1.4, lo=0)
        for k in range(10):
            xx = -66 + 11 * k
            F.s(seg((xx, -14 - 0.4 * (k if k < 6 else 10 - k)), (xx + 3, -22 - (k if k < 6 else 10 - k) * 0.4), 2),
                w=0.8, a=0.7, lo=0)
        eye = (58.0, -4.0)
        F.ink(ellpoly(*eye, 3.0, 3.0, 10), lo=1)
        F.s(_sm((46, -12), (40, 0), (46, 10)), w=1.2, a=0.85, lo=1)
        F.s(_sm((20, 10), (6, 22), (-6, 16)), w=1.2, a=0.8, lo=0)
        mouth = (106.0, 10.0)
        if detail:
            F.s(_sm((40, 0), (-20, 2), (-84, 0)), w=0.8, a=0.45, lo=0)
    elif kind == 'lepidotus':        # Barbus bynni: deep carp body, big scales, barbels, forked tail
        body = np.vstack([_sm((88, -2), (70, -24), (30, -42), (-20, -40), (-60, -22), (-78, -8)),
                          [(-108, -36), (-114, -30), (-98, 0), (-114, 30), (-108, 36), (-78, 8)],
                          _sm((-78, 8), (-40, 28), (20, 32), (66, 18), (88, 4))])
        col = (176, 156, 112)
        _shape(F, body, col, 0.55, 2.0, lo=0)
        F.wash(body, OCHRE, 0.25, lo=0)
        fin = np.vstack([_sm((4, -41), (-10, -66), (-24, -62), (-42, -36))])
        _shape(F, fin, col, 0.5, 1.6, lo=0)
        for k in range(4):
            F.s(seg((-2 - 10 * k, -42 + 2 * k), (-10 - 8 * k, -62 + 4 * k), 3), w=0.8, a=0.6, lo=0)
        F.s(_sm((54, -24), (46, -2), (54, 18)), w=1.3, a=0.9, lo=0)
        for r in range(4):
            for c in range(7):
                cx, cy = 34 - 15 * c + (7 if r % 2 else 0), -24 + 14 * r
                if (cx / 92) ** 2 + (cy / 36) ** 2 < 0.75 and cx < 44:
                    F.s(arc(cx, cy, 7, 7, 110, 250, 6), w=0.9, a=0.7, lo=0)
        eye = (68.0, -8.0)
        F.ink(ellpoly(*eye, 3.4, 3.4, 10), lo=0)
        F.s(_sm((86, 2), (94, 10), (92, 16)), w=1.2, lo=0)
        F.s(_sm((80, 6), (84, 16), (80, 22)), w=1.0, lo=0)
        mouth = (90.0, 2.0)
    else:                             # phagrus: tiger-fish (Hydrocynus): slim, teeth, stripes, deeply forked tail
        body = np.vstack([_sm((92, -4), (70, -18), (20, -24), (-40, -18), (-74, -8)),
                          [(-112, -34), (-116, -28), (-92, 0), (-116, 28), (-112, 34), (-74, 8)],
                          _sm((-74, 8), (-30, 16), (30, 18), (76, 10), (92, 2))])
        col = (156, 150, 130)
        _shape(F, body, col, 0.5, 2.0, lo=0)
        dor = np.vstack([_sm((4, -22), (-8, -44), (-24, -20))])
        F.occ(dor, lo=0)
        F.s(dor, w=1.5, lo=0)
        F.s(_sm((-48, -16), (-56, -26), (-62, -14)), w=1.2, lo=0)
        F.s(_sm((56, -16), (48, 0), (56, 14)), w=1.3, a=0.9, lo=0)
        for k in range(4):
            yy = -12 + 7 * k
            F.s(_sm((40, yy), (-10, yy - 1), (-62, yy * 0.5)), w=0.9, a=0.7, lo=0)
        for k in range(4):
            xx = 90 - 6 * k
            F.s(np.array([(xx, 0), (xx - 2, 6), (xx - 4, 0)]), w=1.0, lo=0)
        eye = (72.0, -7.0)
        F.ink(ellpoly(*eye, 3.2, 3.2, 10), lo=0)
        mouth = (92.0, 0.0)
    F.anchors.update(mouth=mouth, eye=eye, label=(0.0, 58.0))
    return F


def fish(sk, kind, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None):
    return place(sk, fish_fig(kind), x, y, s, f, ang, t0, dur, layer)


def fish_row(sk, x, y, s=1.0, gap=290.0, t0=None, dur=None, layer=None, labels=False, size=26):
    """the three fish of p40 in a row (lepidotus, oxyrhynchus centre, phagrus); returns label anchors"""
    if t0 is not None:
        sk.at(t0)
    ts = sk.t
    each = None if dur is None else dur / 3.0
    A = {}
    for i, k in enumerate(('lepidotus', 'oxyrhynchus', 'phagrus')):
        a = fish(sk, k, x + (i - 1) * gap * s, y, s, 1, 0.0, ts + i * (each or 0.6), each, layer)
        A[k] = (x + (i - 1) * gap * s, y)
        A['label_' + k] = a['label']
        if labels:
            sk.on(sk.layer + 6)
            sk.at(a['end'])
            sk.text(k, a['label'][0], a['label'][1], size=size * s ** 0.5, font='serif_i', dur=0.25)
            sk.on(sk.layer - 6)
    A['end'] = sk.t = max(sk.t, ts + (dur or 0))
    return A


def scorpion_fig(sting=0.0):
    """a scorpion seen from above, head toward +x, ~110 px; dark silhouette with pale segment lines"""
    F = BFig()
    body = ellpoly(0, 0, 28, 13, 24)
    ceph = np.vstack([_sm((18, -11), (34, -9), (40, 0), (34, 9), (18, 11))])
    for side in (-1, 1):
        for k in range(4):
            bx = 16 - 11 * k
            P = _sm((bx, side * 9), (bx + 6 - 4 * k, side * (24 + 2 * k)), (bx - 4 - 6 * k, side * (34 + k * 2)))
            F.s(P, w=1.8, lo=0)
        arm = _sm((34, side * 8), (46, side * 20), (60, side * 18))
        F.s(arm, w=2.4, lo=0)
        claw = np.vstack([_sm((58, side * 13), (72, side * 12), (80, side * 18), (70, side * 22)),
                          _sm((70, side * 22), (78, side * 26), (66, side * 28), (56, side * 22))])
        F.occ(claw, lo=1)
        F.ink(claw, lo=1)
        F.s(_cl(claw), w=1.4, lo=1)
    tailpts = [(-26, 0), (-44, 4), (-60, 2 - 6 * sting), (-70, -10 - 6 * sting), (-66, -24 - 4 * sting),
               (-54, -28 - 2 * sting)]
    S = _sm(*tailpts)
    A, Bb, T = B.beasts_limb_outline(tailpts, [12, 11, 10, 9, 8, 6])
    F.occ(T, lo=1)
    F.ink(T, lo=1)
    for P_ in (body, ceph):
        F.occ(P_, lo=2)
        F.ink(P_, lo=2)
        F.s(_cl(P_), w=1.4, lo=2)
    sting_p = np.array(tailpts[-1])
    st = np.vstack([_sm(tuple(sting_p + [-4, -4]), tuple(sting_p + [6, -8]), tuple(sting_p + [12, -2])),
                    [sting_p + [2, 4]]])
    F.ink(st, lo=2)
    F.occ(st, lo=2)
    for k in range(4):
        F.s(seg((14 - 10 * k, -11 + abs(k - 1.5)), (14 - 10 * k, 11 - abs(k - 1.5)), 3), w=0.9, a=0.5, lo=3)
    F.anchors.update(sting=tuple(sting_p + [12, -2]), head=(40.0, 0.0))
    return F


def scorpion(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, sting=0.0):
    return place(sk, scorpion_fig(sting), x, y, s, f, ang, t0, dur, layer)


# ======================================================================= THE CHEST
# 3-D box: x along the length (-210 foot .. +210 head), y up, z depth (0 front .. back). Oblique view from the front,
# a little above: X = x + 0.42 z, Y = -y - 0.30 z.
_CL, _CH0, _CH1, _CD0, _CD1, _LT = 210.0, 92.0, 116.0, 92.0, 120.0, 14.0


def _cproj(P3):
    P3 = np.asarray(P3, float)
    return np.stack([P3[..., 0] + 0.42 * P3[..., 2], -P3[..., 1] - 0.30 * P3[..., 2]], -1)


def _ch(x):
    t = (x + _CL) / (2 * _CL)
    return _CH0 + (_CH1 - _CH0) * t, _CD0 + (_CD1 - _CD0) * t


def _rodrigues(P, a, b, th):
    """rotate 3-D points P about the axis through a and b by th"""
    k = (b - a) / np.linalg.norm(b - a)
    v = P - a
    c, s_ = math.cos(th), math.sin(th)
    return a + v * c + np.cross(k, v) * s_ + np.outer(v @ k, k) * (1 - c)


def _area(P):
    P = np.asarray(P)
    return 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))


def _face_pts(c3, idx):
    return _cproj(np.array([c3[i] for i in idx]))


def _rosette(F, c, r, lo, col=GOLDW):
    F.wash(ellpoly(c[0], c[1], r, r * 0.8, 12), col, 0.7, lo=lo)
    F.s(ell(c[0], c[1], r, r * 0.8), w=1.1, a=0.9, lo=lo)
    for k in range(4):
        a = k * math.pi / 4
        F.s(seg((c[0] - r * 0.8 * math.cos(a), c[1] - r * 0.64 * math.sin(a)),
                (c[0] + r * 0.8 * math.cos(a), c[1] + r * 0.64 * math.sin(a)), 3), w=0.8, a=0.7, lo=lo)


def chest_fig(state='closed', lid=None, contents=None, detail=1):
    """the chest (see chest). Local origin = the middle of the front bottom edge."""
    F = BFig()
    if lid is None:
        lid = {'open': 1.0, 'opened': 1.15, 'closing': 0.5}.get(state, 0.0)
    xs = (-_CL, _CL)
    h0, d0 = _ch(-_CL)
    h1, d1 = _ch(_CL)
    # body corners: 0 front-bottom-foot, 1 front-bottom-head, 2 front-top-head, 3 front-top-foot,
    #               4 back-bottom-foot, 5 back-bottom-head, 6 back-top-head, 7 back-top-foot
    c3 = np.array([(-_CL, 0, 0), (_CL, 0, 0), (_CL, h1, 0), (-_CL, h0, 0),
                   (-_CL, 0, d0), (_CL, 0, d1), (_CL, h1, d1), (-_CL, h0, d0)], float)
    front = _face_pts(c3, (0, 1, 2, 3))
    head = _face_pts(c3, (1, 5, 6, 2))
    top = _face_pts(c3, (3, 2, 6, 7))
    open_ = lid > 0.02
    # --- the lid: a slab overhanging by 6, hinged on the back top edge
    o = 6.0
    l3 = np.array([(-_CL - o, h0, -o), (_CL + o, h1, -o), (_CL + o, h1, d1 + o), (-_CL - o, h0, d0 + o)], float)
    l3 = np.vstack([l3, l3 + [0, _LT, 0]])
    ha, hb = np.array([-_CL, h0 + 0.0, d0 + o]), np.array([_CL, h1, d1 + o])
    th = lid * 1.95                       # 1.0 = 112 degrees: leaning back past upright
    L3 = _rodrigues(l3, ha, hb, th) if open_ else l3
    lid_faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    lid_lo = 0 if lid > 0.45 else 4
    lid_top_face = None
    for fc in lid_faces:
        P2 = _face_pts(L3, fc)
        if _area(P2) <= 0:
            continue
        col = WOOD if fc != (4, 7, 6, 5) else WOOD
        F.occ(P2, lo=lid_lo)
        F.wash(P2, WOOD, 0.6, lo=lid_lo)
        if fc == (0, 1, 2, 3) and open_:
            F.wash(P2, DARK, 0.25, lo=lid_lo)          # the underside, in shade: plain planks
            for t in (0.34, 0.67):
                F.s(seg(P2[0] + (P2[3] - P2[0]) * t, P2[1] + (P2[2] - P2[1]) * t, 12), w=1.0, a=0.6, lo=lid_lo)
        F.s(_cl(P2), w=2.0, lo=lid_lo)
        if fc == (4, 7, 6, 5):
            lid_top_face = P2
    if lid_top_face is not None and detail:
        # ornament on the lid top: a gilded border band and a row of rosettes
        q = L3[[4, 5, 6, 7]]
        cen = q.mean(0)
        inner = cen + (q - cen) * np.array([0.9, 1.0, 0.72])
        P2 = _cproj(inner)
        F.s(_cl(P2), w=1.2, a=0.9, lo=lid_lo)
        band = _cproj(cen + (q - cen) * np.array([0.82, 1.0, 0.45]))
        F.wash(band, GOLDW, 0.5, lo=lid_lo)
        F.s(_cl(band), w=1.0, a=0.8, lo=lid_lo)
        for k in range(7):
            t = (k + 0.5) / 7
            p3 = q[0] + (q[1] - q[0]) * t
            p3b = q[3] + (q[2] - q[3]) * t
            m = (p3 + p3b) / 2
            _rosette(F, _cproj(m), 9.0, lid_lo)
    # --- the cavity when open
    if open_:
        F.occ(top, lo=1)
        F.wash(top, DARK, 0.55, lo=1)
        F.s(_cl(top), w=1.8, lo=1)
        wall = 9.0
        inner_back = _cproj(np.array([(-_CL + wall, h0, d0 - wall), (_CL - wall, h1, d1 - wall),
                                      (_CL - wall, h1 - 50, d1 - wall), (-_CL + wall, h0 - 50, d0 - wall)]))
        F.wash(inner_back, WOODD, 0.45, lo=1)
        F.s(_cproj(np.array([(-_CL + wall, h0, 0 + wall), (_CL - wall, h1, wall)])), w=1.0, a=0.7, lo=1)
        F.s(_cproj(np.array([(-_CL + wall, h0, wall), (-_CL + wall, h0, d0 - wall), (_CL - wall, h1, d1 - wall)])),
            w=1.0, a=0.7, lo=1)
        if contents == 'linen':
            lin = _cproj(np.array([(-_CL + 40, h0 - 4, 30), (_CL - 30, h1 - 4, 30), (_CL - 30, h1 - 4, d1 - 30),
                                   (-_CL + 40, h0 - 4, d0 - 30)]))
            F.occ(lin, lo=2)
            F.wash(lin, LINENW, 0.7, lo=2)
            F.s(_cl(lin), w=1.4, lo=2)
            for k in range(6):
                t = (k + 1) / 7
                a3 = np.array([-_CL + 40 + (2 * _CL - 70) * t, h0 + (h1 - h0) * t - 4, 30])
                F.s(_cproj(np.array([a3, a3 + [8, 0, 60]])), w=0.9, a=0.6, lo=2)
    # --- body: front and head end
    for P2, shade in ((front, 0.0), (head, 0.22)):
        F.occ(P2, lo=2 if open_ else 1)
        F.wash(P2, WOOD, 0.62, lo=2 if open_ else 1)
        if shade:
            F.wash(P2, DARK, shade, lo=2 if open_ else 1)
        F.s(_cl(P2), w=2.4, lo=2 if open_ else 1)
    blo = 2 if open_ else 1
    if not open_:
        F.occ(top, lo=1)
    if detail:
        # front: a gilded frieze under the rim, three framed panels with lozenge lattice, a plinth band
        def fp(x, y):
            return _cproj(np.array([(x, y, 0.0)]))[0]
        hh = lambda x: _ch(x)[0]
        fr = np.array([fp(x, hh(x) - 6) for x in np.linspace(-_CL, _CL, 12)] +
                      [fp(x, hh(x) - 22) for x in np.linspace(_CL, -_CL, 12)])
        F.wash(fr, GOLDW, 0.55, lo=blo)
        F.s(np.array([fp(x, hh(x) - 22) for x in np.linspace(-_CL, _CL, 12)]), w=1.2, a=0.9, lo=blo)
        for k in range(28):
            x = -_CL + 8 + k * (2 * _CL - 16) / 27
            F.s(seg(fp(x, hh(x) - 8), fp(x + 6, hh(x) - 20), 2), w=0.8, a=0.7, lo=blo)
        F.s(seg(fp(-_CL, 14), fp(_CL, 14), 10), w=1.2, a=0.9, lo=blo)
        F.wash(np.array([fp(-_CL, 0), fp(_CL, 0), fp(_CL, 14), fp(-_CL, 14)]), WOODD, 0.4, lo=blo)
        edges = np.linspace(-_CL + 14, _CL - 14, 4)
        for i in range(3):
            a_, b_ = edges[i] + 8, edges[i + 1] - 8
            y0, y1 = 24, min(hh(a_), hh(b_)) - 30
            R = np.array([fp(a_, y0), fp(b_, y0), fp(b_, y1), fp(a_, y1)])
            F.s(_cl(R), w=1.2, a=0.9, lo=blo)
            cx, cy = (a_ + b_) / 2, (y0 + y1) / 2
            dx, dy = (b_ - a_) / 2 - 6, (y1 - y0) / 2 - 6
            F.s(_cl(np.array([fp(cx - dx, cy), fp(cx, cy + dy), fp(cx + dx, cy), fp(cx, cy - dy)])), w=1.0, a=0.8,
                lo=blo)
            _rosette(F, fp(cx, cy), 7.0, blo)
        # head end: a framed panel
        hc = np.array([(_CL, 20, 14), (_CL, 20, d1 - 14), (_CL, h1 - 24, d1 - 14), (_CL, h1 - 24, 14)])
        F.s(_cl(_cproj(hc)), w=1.1, a=0.85, lo=blo)
        _rosette(F, _cproj(hc.mean(0)), 8.0, blo)
    # --- lead seal
    seam = None
    if state in ('sealed', 'floating') and not open_:
        e3 = [(l3[0], l3[1]), (l3[1], l3[2])]
        for a3, b3 in e3:
            P2 = _cproj(np.array([a3 + (b3 - a3) * t for t in np.linspace(0, 1, 16)]))
            N = np.array([0, 4.0])
            band = np.vstack([P2 - N, (P2 + N * 1.6)[::-1]])
            F.occ(band, lo=5)
            F.wash(band, OCHRE, 0.95, lo=5)
            F.wash(band, EMBER, 0.45, lo=5)
            F.s(P2 - N, w=1.2, a=0.9, lo=5)
            F.s(P2 + N * 1.6, w=1.2, a=0.9, lo=5)
            rng = np.random.default_rng(4)
            for k in range(6):
                q = P2[int(rng.uniform(1, len(P2) - 1))]
                drip = np.array([q + [-3, 2], q + [3, 2], q + [1, 9 + rng.uniform(0, 6)], q + [-1, 9]])
                F.wash(drip, OCHRE, 0.8, lo=5)
        seam = tuple(_cproj(l3[0] * 0.5 + l3[1] * 0.5))
    lf = _cproj(L3[[4, 5]].mean(0) if not open_ else L3[[0, 1]].mean(0))
    F.anchors.update(lid_front=tuple(_cproj(L3[[0, 1]].mean(0))), lid_mid=tuple(_cproj(L3[[4, 5, 6, 7]].mean(0))),
                     inside=tuple(_cproj(np.array([0, (h0 + h1) / 2, (d0 + d1) / 4]))),
                     head_end=tuple(_cproj(np.array([_CL, h1 / 2, d1 / 2]))),
                     foot_end=tuple(_cproj(np.array([-_CL, h0 / 2, 0]))),
                     top=tuple(_cproj(np.array([0, (h0 + h1) / 2 + _LT, (d0 + d1) / 4]))),
                     seam=seam or tuple(_cproj(l3[0] * 0.5 + l3[1] * 0.5)))
    return F


def flood_line(sk, x0, x1, y, t0=None, dur=0.8, amp=4.0, period=210.0, w=3.2, layer=None, phase=0.0):
    """THE ONE BLUE LINE (accent ink): the flood water that takes Osiris and brings him back"""
    base = sk.layer
    if layer is not None:
        sk.on(layer)
    if t0 is not None:
        sk.at(t0)
    sk.red(wave(x0, x1, y, amp, period, phase), w=w, dur=dur, wob=0.4)
    sk.layer = base
    return dict(end=sk.t + dur * 0.15, y=y)


def flood_line_dyn(u, x0, x1, y, layer=80, amp=4.0, period=210.0, speed=40.0, w=3.2):
    return [('r', wave(x0, x1, y, amp, period, u * speed / period * TAU), w, 1.0, layer)]


def chest(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, state='closed', lid=None, contents=None,
          line=(-380, 380)):
    """THE CHEST. state open | closing (lid=0..1) | closed | sealed | floating | opened. (x, y) = the middle of
    the front bottom edge (floating: y is the water line). Returns anchors (+ 'waterline' when floating)."""
    if state == 'floating':
        F = clip_water(moved(chest_fig('floating'), dy=22.0), 0.0)
        A = place(sk, F, x, y, s, f, ang, t0, dur, layer)
        base = sk.layer
        sk.on((layer if layer is not None else base) + 8)
        sk.at(A['end'] - 0.2)
        flood_line(sk, x + line[0] * s, x + line[1] * s, y, dur=0.7)
        sk.layer = base
        A['waterline'] = (x, y)
        A['end'] = sk.t + 0.6
        return A
    return place(sk, chest_fig(state, lid, contents), x, y, s, f, ang, t0, dur, layer)


def chest_dyn(u, x, y, s=1.0, f=1, t0=0.0, dur=1.2, layer=50, lid_from=1.0, lid_to=0.0, state='open', t_rev=None):
    """one frame of the lid coming down (or up): lid eases from lid_from to lid_to over [t0, t0+dur]"""
    q = (u - t0) / dur
    q = min(1.0, max(0.0, q)) ** 1.6       # it falls: slow, then fast
    lid = lid_from + (lid_to - lid_from) * q
    st = 'closed' if lid <= 0.02 else state
    return dyn(chest_fig(st, lid), x, y, s, f, 0.0, layer, t_rev, u)


def chest_float_dyn(u, x, y, s=1.0, f=1, layer=50, bob=5.0, rock=0.03, line=True, w_line=(-380, 380), period=3.6):
    """one frame of the sealed chest riding the blue line"""
    ph = TAU * u / period
    dy = bob * math.sin(ph)
    a = rock * math.sin(ph + 1.1)
    F = clip_water(moved(chest_fig('floating'), dy=22.0 + dy / s, ang=a, piv=(0, -40)), 0.0)
    its = dyn(F, x, y, s, f, 0.0, layer)
    if line:
        its += flood_line_dyn(u, x + w_line[0] * s, x + w_line[1] * s, y, layer + 6, speed=18.0)
    return its


# ======================================================================= TREE AND PILLAR (Byblos)
BARK = (138, 112, 86)


def _foliage(F, cx, cy, rx, ry, lo, rng, n=7, col=OLIVE):
    """a tamarisk-like crown: overlapping cloud-scalloped clumps (each hides the ones behind) with feathery strokes"""
    cl = []
    for k in range(n):
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.0, 0.6)
        cl.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r * 0.8, rx * rng.uniform(0.36, 0.5)))
    cl.sort(key=lambda c: c[1])                 # upper clumps behind, lower in front
    for k, (x0, y0, R) in enumerate(cl):
        Rq = R * 0.7
        m = 9
        t = np.linspace(0, TAU, m * 10, endpoint=False)
        bump = 1.0 + 0.1 * np.abs(np.sin(t * m / 2))
        Pc = np.stack([x0 + R * bump * np.cos(t), y0 + Rq * bump * np.sin(t)], 1)
        L = lo + 0.06 * k
        F.occ(Pc, lo=L)
        F.wash(Pc, col, 0.55, lo=L)
        F.wash(np.stack([x0 + R * 0.8 * np.cos(t), y0 + Rq * 0.3 + Rq * 0.65 * np.sin(t)], 1), DARK, 0.14, lo=L)
        F.s(_cl(Pc), w=1.6, a=0.85, lo=L)
        for j in range(8):
            p = (x0 + rng.uniform(-0.6, 0.6) * R, y0 + rng.uniform(-0.4, 0.5) * Rq)
            F.s(_sm(p, (p[0] + 6, p[1] + 7), (p[0] + 7, p[1] + 16)), w=0.8, a=0.45, lo=L)


def _fig_bbox(F):
    P = np.vstack([p['P'].reshape(-1, 2) for p in F.parts])
    return P.min(0), P.max(0)


def tree_pillar_fig(stage='trunk', detail=1):
    """see tree_pillar; foot at the origin"""
    F = BFig()
    rng = np.random.default_rng(11)
    if stage == 'bush':
        # the chest washed up, lying against the roots; a young bush grows over it
        ch = moved(chest_fig('sealed'), dx=-30.0, sc=0.5, piv=(0, 0))
        merge(F, ch)
        for p in ch.parts:
            p['lo'] = 3 + p['lo'] * 0.1
        for k, (bx, h) in enumerate(((-40, 190), (40, 230), (110, 170))):
            st = _sm((bx, 2), (bx + 6, -h * 0.4), (bx - 4 + 8 * k, -h))
            F.s(st, w=2.4, lo=0)
            for j in range(2):
                b0 = st[int(len(st) * (0.55 + 0.2 * j))]
                F.s(_sm(tuple(b0), (b0[0] + (20 if j % 2 else -20), b0[1] - 24), (b0[0] + (34 if j % 2 else -32), b0[1] - 34)),
                    w=1.4, lo=0)
        _foliage(F, 40, -210, 190, 100, 1, rng, n=7)
        F.s(seg((-260, 2), (240, 2), 12), w=1.6, a=0.8, lo=0)
        F.anchors.update(top=(40.0, -300.0), base=(0.0, 0.0), chest=(-30.0, -40.0), crown=(40.0, -210.0))
        return F
    if stage == 'trunk':
        Wt = 210.0
        L = _sm((-Wt / 2 - 70, 0), (-Wt / 2 - 6, -34), (-Wt / 2, -160), (-Wt / 2 + 14, -380), (-Wt / 2 - 10, -560))
        R = _sm((Wt / 2 + 10, -560), (Wt / 2 - 8, -380), (Wt / 2 + 4, -160), (Wt / 2 + 12, -34), (Wt / 2 + 80, 0))
        trunk = np.vstack([L, R])
        F.occ(trunk, lo=1)
        F.wash(trunk, BARK, 0.6, lo=1)
        F.s(L, w=2.6, lo=1)
        F.s(R, w=2.6, lo=1)
        for k in range(16):
            y0 = -rng.uniform(20, 520)
            x0 = rng.uniform(-Wt / 2 + 10, Wt / 2 - 10)
            if abs(x0) < 80 and -460 < y0 < -100:
                continue
            F.s(_sm((x0, y0), (x0 + rng.uniform(-6, 6), y0 - 30), (x0 + rng.uniform(-8, 8), y0 - 60)), w=1.0, a=0.55,
                lo=1)
        for sgn in (-1, 1):
            F.s(_sm((sgn * 60, -10), (sgn * 100, 0), (sgn * 150, 4)), w=1.8, lo=1)
            F.s(_sm((sgn * 60, -500), (sgn * 140, -570), (sgn * 240, -610)), w=3.0, lo=1)
        # the cutaway window: ragged bark edge, a ring of cut wood, the chest standing upright inside
        cyw = -280.0
        t = np.linspace(0, TAU, 40, endpoint=False)
        rr = 1.0 + 0.06 * np.sin(t * 7 + 1)
        win = np.stack([78 * rr * np.cos(t), cyw + 180 * rr * np.sin(t)], 1)
        F.occ(win * [1.14, 1.08] + [0, cyw * -0.08], lo=2)
        F.wash(win * [1.14, 1.08] + [0, cyw * -0.08], (196, 156, 112), 0.6, lo=2)
        F.s(_cl(win * [1.14, 1.08] + [0, cyw * -0.08]), w=2.2, lo=2)
        F.occ(win, lo=2.1)
        F.wash(win, DARK, 0.5, lo=2.1)
        F.s(_cl(win), w=1.4, a=0.8, lo=2.1)
        ch = moved(chest_fig('sealed', detail=1), ang=-math.pi / 2, sc=0.68, piv=(0, 0))
        lo_, hi_ = _fig_bbox(ch)
        ch = moved(ch, dx=-(lo_[0] + hi_[0]) / 2, dy=cyw - (lo_[1] + hi_[1]) / 2)
        for p in ch.parts:
            p['lo'] = 3 + p['lo'] * 0.1
        merge(F, ch)
        _foliage(F, 0, -640, 340, 150, 5, rng, n=9)
        F.s(seg((-320, 2), (320, 2), 14), w=1.6, a=0.8, lo=0)
        F.anchors.update(top=(0.0, -560.0), base=(0.0, 0.0), chest=(0.0, cyw), crown=(0.0, -640.0),
                         window=(0.0, cyw))
        return F
    # 'pillar' and 'wrapped': the dressed column in the king's hall
    Hc = 620.0
    Wc = 110.0
    # hall: floor, back wall line, roof beam
    F.s(seg((-300, 2), (300, 2), 16), w=1.8, lo=0)
    F.s(seg((-300, -40), (300, -40), 16), w=1.0, a=0.5, lo=0)
    beam = np.array([(-320, -Hc - 50), (320, -Hc - 50), (320, -Hc - 10), (-320, -Hc - 10)])
    _shape(F, beam, WOOD, 0.5, 2.2, lo=1)
    for k in range(-3, 4):
        F.s(seg((k * 90, -Hc - 50), (k * 90, -Hc - 70), 3), w=1.4, lo=1)
    base = np.array([(-Wc / 2 - 22, 0), (Wc / 2 + 22, 0), (Wc / 2 + 22, -28), (-Wc / 2 - 22, -28)])
    shaft = np.vstack([_sm((-Wc / 2, -28), (-Wc / 2 + 4, -Hc * 0.5), (-Wc / 2 + 8, -Hc + 50)),
                       _sm((Wc / 2 - 8, -Hc + 50), (Wc / 2 - 4, -Hc * 0.5), (Wc / 2, -28))])
    cap = np.vstack([_sm((-Wc / 2 + 8, -Hc + 50), (-Wc / 2 - 14, -Hc + 26), (-Wc / 2 - 26, -Hc - 6)),
                     [(-Wc / 2 - 26, -Hc - 10), (Wc / 2 + 26, -Hc - 10)],
                     _sm((Wc / 2 + 26, -Hc - 6), (Wc / 2 + 14, -Hc + 26), (Wc / 2 - 8, -Hc + 50))])
    _shape(F, base, STONE, 0.5, 2.2, lo=2)
    _shape(F, shaft, BARK, 0.5, 2.4, lo=2)
    F.wash(np.vstack([shaft[:len(shaft) // 2], [(-Wc / 2 + 30, -Hc + 50), (-Wc / 2 + 26, -28)]]), DARK, 0.18, lo=2)
    _shape(F, cap, WOOD, 0.55, 2.2, lo=3)
    for k in range(3):
        F.s(seg((-Wc / 2 - 10 + 6 * k, -Hc + 20 - 10 * k), (Wc / 2 + 10 - 6 * k, -Hc + 20 - 10 * k), 6), w=1.0, a=0.7,
            lo=3)
    for k in range(9):
        x0 = rng.uniform(-Wc / 2 + 12, Wc / 2 - 12)
        y0 = -rng.uniform(60, Hc - 80)
        F.s(seg((x0, y0), (x0 + rng.uniform(-3, 3), y0 - rng.uniform(40, 90)), 4), w=0.9, a=0.45, lo=2)
    if stage == 'wrapped':
        # linen bands wound up the shaft (diagonal), myrrh-dark ties
        n = 9
        for k in range(n):
            y0 = -60 - k * (Hc - 140) / n
            xs_ = np.linspace(-Wc / 2 + 2, Wc / 2 - 2, 12)
            cv = 7 * np.cos(xs_ / (Wc / 2) * math.pi / 2)
            e1 = np.stack([xs_, y0 - 30 * (xs_ + Wc / 2) / Wc + cv], 1)
            band = np.vstack([e1, (e1 + [0, -38])[::-1]])
            F.occ(band, lo=4)
            F.wash(band, LINENW, 0.85, lo=4)
            F.s(_cl(band), w=1.5, lo=4)
            F.s(e1[1:-1] + [0, -14], w=0.8, a=0.5, lo=4)
        tail = np.array([(Wc / 2 - 4, -Hc * 0.3), (Wc / 2 + 26, -Hc * 0.3 + 40), (Wc / 2 + 14, -Hc * 0.3 + 70),
                         (Wc / 2 - 4, -Hc * 0.3 + 30)])
        _shape(F, tail, LINENW, 0.85, 1.5, lo=4)
    F.anchors.update(top=(0.0, -Hc - 10), base=(0.0, 0.0), chest=(0.0, -Hc * 0.45), crown=(0.0, -Hc - 50))
    return F


def tree_pillar(sk, stage, x, y, s=1.0, t0=None, dur=None, layer=None, f=1):
    """the tree and the pillar at Byblos: stage bush | trunk | pillar | wrapped (see module docstring)"""
    return place(sk, tree_pillar_fig(stage), x, y, s, f, 0.0, t0, dur, layer)


# ======================================================================= BOATS
def _umbel(F, p, ang, r, lo, col=REED):
    """a papyrus umbel finial (a fan of fronds) at p, opening toward screen angle ang"""
    p = np.asarray(p, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    fan = np.vstack([[p], [p + d * r * 1.0 + n * r * 0.7 * (k - 2) / 2 for k in range(5)], [p]])
    outline = np.vstack([[p], _sm(tuple(p + d * r * 0.7 + n * r * 0.75), tuple(p + d * r * 1.08),
                                  tuple(p + d * r * 0.7 - n * r * 0.75)), [p]])
    F.occ(outline, lo=lo)
    F.wash(outline, col, 0.6, lo=lo)
    F.s(outline, w=1.6, lo=lo)
    for k in range(5):
        F.s(seg(p, p + d * r * (0.85 + 0.15 * (k % 2)) + n * r * 0.5 * (k - 2) / 2, 3), w=0.8, a=0.6, lo=lo)


def _papyrus_hull(F, L, Hh, rise_b, rise_s, lo, col=REED, bands=7, sag=12.0, umbels=True, lw=2.2):
    """a crescent hull of bound papyrus bundles, waterline at y=0, bow at +x. Returns (deck pts fn, bow, stern)"""
    bow = np.array([L / 2 + 30, -rise_b])
    stern = np.array([-L / 2 - 30, -rise_s])
    topl = _sm(tuple(stern), (-L / 2 + 10, -Hh - 10), (-L / 4, -Hh + sag * 0.3), (0, -Hh + sag * 0.5), (L / 4, -Hh + sag * 0.3),
               (L / 2 - 10, -Hh - 10), tuple(bow))
    botl = _sm(tuple(bow + [-8, 10]), (L / 2 - 30, -Hh * 0.4), (L / 4, 6), (0, 8), (-L / 4, 6), (-L / 2 + 30, -Hh * 0.4),
               tuple(stern + [8, 10]))
    hull = np.vstack([topl, botl])
    F.occ(hull, lo=lo)
    F.wash(hull, col, 0.6, lo=lo)
    F.s(_cl(hull), w=lw, lo=lo)
    F.s(_sm((-L / 2 + 40, -Hh * 0.55), (0, -Hh * 0.45 + 6), (L / 2 - 40, -Hh * 0.55)), w=1.0, a=0.6, lo=lo)
    for k in range(bands):
        t = (k + 0.5) / bands
        x = -L / 2 + 30 + (L - 60) * t
        ytop = float(np.interp(x, topl[:, 0], topl[:, 1])) if True else 0
        for dx in (-5, 0):
            F.s(seg((x + dx, ytop + 2), (x + dx + 3, 6 - abs(t - 0.5) * 10), 4), w=1.1, a=0.8, lo=lo)
    for e, sgn in ((bow, 1), (stern, -1)):
        for j in range(3):
            q = e + np.array([-sgn * (18 + 12 * j), 10 + 8 * j])
            F.s(seg(q + [0, -8], q + [sgn * 4, 8], 3), w=1.0, a=0.8, lo=lo)
    if umbels:
        _umbel(F, bow, -0.9, 24, lo)
        _umbel(F, stern, -math.pi + 0.9, 24, lo)
    return topl, bow, stern


def _afloat(F, draft, x0, x1, water=True):
    """sink a boat fig by `draft` px into the water line y=0 (hidden below it) and add ripples"""
    if not water:
        return F
    G = clip_water(moved(F, dy=draft), 0.0)
    G.anchors = {k: (v[0], v[1] + draft) for k, v in F.anchors.items()}
    _ripples(G, x0, x1, 0.0, n=5, lo=4)
    return G


def skiff_fig(detail=1):
    F = BFig()
    topl, bow, stern = _papyrus_hull(F, 300, 36, 70, 64, 1)
    F.anchors.update(seat=(-30.0, -36.0), stand=(20.0, -34.0), bow=tuple(bow), stern=tuple(stern),
                     paddle_water=(40.0, 6.0))
    return F


def skiff(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, water=True):
    """Isis's papyrus skiff; (x, y) on the waterline (water=True: sits 12 px deep, ripples)"""
    return place(sk, _afloat(skiff_fig(), 12, -190, 190, water), x, y, s, f, ang, t0, dur, layer)


def ship_fig(sail=1.0, detail=1):
    """the sea-going ship (Byblos voyage), waterline at y=0, bow at +x"""
    F = BFig()
    L, Hh = 560.0, 58.0
    bow = np.array([L / 2 + 20, -96.0])
    stern = np.array([-L / 2 - 40, -150.0])
    topl = _sm(tuple(stern), (-L / 2 + 6, -Hh - 30), (-L / 4, -Hh + 2), (L / 4, -Hh + 2), (L / 2 - 30, -Hh - 14), tuple(bow))
    botl = _sm(tuple(bow + [-6, 8]), (L / 2 - 40, -Hh * 0.3), (L / 4, 8), (-L / 4, 8), (-L / 2 + 20, -Hh * 0.5),
               tuple(stern + [10, 14]))
    hull = np.vstack([topl, botl])
    # mast, yards and sail behind the near gunwale; hogging truss over the deck
    mx = 10.0
    mtop = -Hh - 330
    F.s(seg((mx, -Hh + 4), (mx, mtop), 20), w=2.6, lo=0)
    F.s(seg((mx - 3, mtop + 10), (bow[0] - 30, bow[1] + 6), 30), w=0.9, a=0.7, lo=0)
    F.s(seg((mx + 3, mtop + 10), (stern[0] + 30, stern[1] + 6), 30), w=0.9, a=0.7, lo=0)
    yw = 230.0
    ytop = mtop + 22
    ybot = ytop + 30 + 230 * sail
    F.s(_sm((mx - yw, ytop + 6), (mx, ytop), (mx + yw, ytop + 6)), w=2.6, lo=1)
    if sail > 0.05:
        sl = np.vstack([_sm((mx - yw + 6, ytop + 8), (mx, ytop + 2), (mx + yw - 6, ytop + 8)),
                        _sm((mx + yw - 6, ytop + 8), (mx + yw - 2 - 10 * sail, (ytop + ybot) / 2), (mx + yw - 6, ybot)),
                        _sm((mx + yw - 6, ybot), (mx, ybot - 4), (mx - yw + 6, ybot)),
                        _sm((mx - yw + 6, ybot), (mx - yw + 2 + 20 * sail, (ytop + ybot) / 2), (mx - yw + 6, ytop + 8))])
        _shape(F, sl, LINENW, 0.7, 1.8, lo=1)
        F.wash(np.vstack([sl[:len(sl) // 2]]), CREAMW, 0.4, lo=1)
        for k in range(1, 6):
            xx = mx - yw + 2 * yw * k / 6
            F.s(seg((xx, ytop + 10), (xx + 6 * sail * (1 if xx > mx else -1), ybot - 4), 8), w=0.8, a=0.45, lo=1)
        F.s(_sm((mx - yw, ybot), (mx, ybot - 2), (mx + yw, ybot)), w=2.2, lo=1)
    for sgn in (-1, 1):
        F.s(seg((mx + sgn * yw, ytop + 6), (mx + sgn * 30, mtop), 6), w=0.9, a=0.7, lo=1)
    truss_y = -Hh - 40
    F.s(_sm((stern[0] + 60, -Hh - 10), (-L / 4, truss_y), (L / 4, truss_y), (bow[0] - 50, -Hh - 4)), w=1.4, a=0.85, lo=1)
    for xx in (-L / 4, 0, L / 4):
        F.s(seg((xx, truss_y + 1), (xx, -Hh + 2), 4), w=1.2, a=0.8, lo=1)
    # hull
    F.occ(hull, lo=2)
    F.wash(hull, WOOD, 0.6, lo=2)
    F.s(_cl(hull), w=2.4, lo=2)
    F.s(_sm((-L / 2 + 10, -Hh + 8), (0, -Hh + 16), (L / 2 - 20, -Hh + 2)), w=1.2, a=0.8, lo=2)
    F.s(_sm((-L / 2 + 30, -Hh * 0.45), (0, -Hh * 0.3), (L / 2 - 40, -Hh * 0.45)), w=1.0, a=0.6, lo=2)
    _umbel(F, stern, -math.pi + 0.7, 32, 2, col=WOOD)
    # steering oars at the stern quarter
    for dx in (0, 22):
        F.s(seg((-L / 2 + 40 + dx, -Hh - 30), (-L / 2 - 30 + dx, 30), 10), w=2.0, lo=3)
        bl = np.array([(-L / 2 - 30 + dx, 30), (-L / 2 - 36 + dx, 4), (-L / 2 - 20 + dx, 6), (-L / 2 - 20 + dx, 34)])
        _shape(F, bl, WOOD, 0.6, 1.4, lo=3)
    # eye-less plain bow, a few oar ports
    for k in range(6):
        F.ink(ellpoly(-150 + 60 * k, -Hh + 22, 3, 3, 8), lo=2)
    F.anchors.update(deck=(40.0, -Hh), helm=(-L / 2 + 50, -Hh - 14), bow=tuple(bow), stern=tuple(stern),
                     mast_top=(mx, mtop))
    return F


def ship(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, sail=1.0, water=True):
    return place(sk, _afloat(ship_fig(sail), 14, -330, 320, water), x, y, s, f, ang, t0, dur, layer)


def ship_dyn(u, x, y, s=1.0, f=1, layer=50, rock=0.035, heave=6.0, period=4.0, sail=1.0, t_rev=None):
    """one frame of the ship rocking on the swell (pitch about the waterline, a gentle heave)"""
    ph = TAU * u / period
    F = clip_water(moved(ship_fig(sail), dy=heave * math.sin(ph + 0.8) / s + 6.0, ang=rock * math.sin(ph)), 0.0)
    return dyn(F, x, y, s, f, 0.0, layer, t_rev, u)


def sun_boat_fig(serpent=True, disc=True, detail=1):
    """Ra's barque, waterline (or sky-line) at y=0, prow at +x"""
    F = BFig()
    topl, bow, stern = _papyrus_hull(F, 480, 40, 110, 110, 2, col=GOLDW, bands=9)
    # shrine (naos) amidships with the disc above it
    sh = np.array([(-70, -40), (30, -40), (30, -120), (24, -130), (-64, -130), (-70, -120)])
    _shape(F, sh, WOOD, 0.55, 2.2, lo=1)
    F.s(seg((-70, -120), (30, -120), 6), w=1.2, a=0.8, lo=1)
    for k in range(6):
        F.s(seg((-60 + 16 * k, -122), (-56 + 16 * k, -128), 2), w=0.9, a=0.7, lo=1)
    F.s(_cl(np.array([(-50, -48), (10, -48), (10, -108), (-50, -108)])), w=1.1, a=0.8, lo=1)
    if disc:
        F.occ(ellpoly(-20, -178, 40, 40, 30), lo=1)
        F.wash(ellpoly(-20, -178, 40, 40, 30), OCHRE, 0.85, lo=1)
        F.wash(ellpoly(-20, -178, 16, 16, 16), EMBER, 0.35, lo=1)
        F.s(ell(-20, -178, 40, 40), w=2.2, lo=1)
    # steering oar at the stern on its post
    F.s(seg((-200, -40), (-200, -96), 6), w=2.0, lo=3)
    F.s(seg((-206, -92), (-270, 30), 12), w=2.0, lo=3)
    _shape(F, np.array([(-270, 30), (-276, 0), (-258, 2), (-258, 32)]), WOOD, 0.6, 1.4, lo=3)
    # Apep: one wavy ink line below, with a small head at its front, nothing more
    spear_tip = (bow[0] - 40, 96.0)
    if serpent:
        Sx = np.arange(-300, 330, 6.0)
        Sy = 96 + 14 * np.sin(Sx / 46.0) * (0.6 + 0.4 * np.cos(Sx / 300.0))
        S = np.stack([Sx, Sy], 1)
        F.s(S, w=3.0, lo=0)
        hp = S[-1]
        F.s(_sm(tuple(hp), (hp[0] + 10, hp[1] - 6), (hp[0] + 22, hp[1] - 2), (hp[0] + 10, hp[1] + 6), tuple(hp)), w=2.0,
            lo=0)
        spear_tip = (float(Sx[-12]), float(Sy[-12]))
    F.anchors.update(prow=(bow[0] - 70, -60.0), spear_tip=spear_tip, shrine=(-20.0, -40.0), disc=(-20.0, -178.0),
                     helm=(-190.0, -44.0), deck=(100.0, -40.0))
    return F


def sun_boat(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, serpent=True, disc=True, glow=True,
             water=False):
    """Ra's sun boat (sailing the sky by default; water=True sets it in a river line); anchors prow (Set stands
    here, spearing down-forward) and spear_tip (on the serpent line)"""
    F = _afloat(sun_boat_fig(serpent, disc), 12, -300, 300, water)
    A = place(sk, F, x, y, s, f, ang, t0, dur, layer)
    if disc and glow:
        d = A['disc']
        sk.glow(ellpoly(d[0], d[1], 120 * s, 120 * s, 24), a=0.8, delay=0.0)
    return A


def ferry_fig(detail=1):
    F = BFig()
    L = 380.0
    hull = np.vstack([_sm((-L / 2, -46), (0, -40), (L / 2 + 30, -56)), _sm((L / 2 + 30, -56), (L / 2, -10), (L / 2 - 40, 6)),
                      [(-L / 2 + 20, 6)], _sm((-L / 2 + 20, 6), (-L / 2 - 4, -20), (-L / 2, -46))])
    _shape(F, hull, WOOD, 0.6, 2.4, lo=1)
    for k in range(1, 3):
        F.s(_sm((-L / 2 + 6, -46 + 16 * k), (0, -40 + 15 * k), (L / 2 + 10, -52 + 18 * k)), w=1.0, a=0.6, lo=1)
    for k in range(-3, 4):
        F.s(seg((k * 50, -42), (k * 50, -38), 2), w=1.2, lo=1)
    deck = np.array([(-L / 2 - 4, -46), (-L / 2 + 80, -44), (-L / 2 + 80, -58), (-L / 2 - 4, -60)])
    _shape(F, deck, WOODD, 0.55, 1.8, lo=2)
    for xx in (-L / 2 + 6, -L / 2 + 70):
        F.s(seg((xx, -58), (xx, -46), 2), w=1.2, lo=2)
    F.s(seg((L / 2 + 10, -54), (L / 2 + 14, -84), 4), w=2.4, lo=2)
    F.s(ell(L / 2 + 13, -80, 7, 3), w=1.2, lo=2)
    F.anchors.update(pole_hand=(-L / 2 + 40, -164.0), stand=(-L / 2 + 40, -60.0), passenger=(60.0, -42.0),
                     bow=(L / 2 + 30, -56.0))
    return F


def ferry(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, water=True):
    return place(sk, _afloat(ferry_fig(), 14, -220, 240, water), x, y, s, f, ang, t0, dur, layer)


def stone_boat_fig(sink=0.0, real=True, detail=1):
    """the 'stone' boats of the contest; waterline at y=0, bow at +x; sink 0..1 (bow lifts, stern goes under)"""
    F = BFig()
    L = 380.0
    hull = np.vstack([_sm((-L / 2 - 10, -66), (0, -54), (L / 2 + 20, -70)),
                      _sm((L / 2 + 20, -70), (L / 2 - 10, -20), (L / 2 - 50, 8)), [(-L / 2 + 40, 8)],
                      _sm((-L / 2 + 40, 8), (-L / 2 + 6, -24), (-L / 2 - 10, -66))])
    _shape(F, hull, STONE, 0.7, 2.6 if real else 2.2, lo=1)
    rng = np.random.default_rng(8 if real else 9)
    if real:
        F.wash(hull, DARK, 0.18, lo=1)
        for r in range(3):
            y0 = -54 + 20 * r
            F.s(_sm((-L / 2 + 10 + 10 * r, y0), (0, y0 + 8), (L / 2 - 6 * r, y0 - 6)), w=1.4, a=0.85, lo=1)
            for k in range(6):
                xx = -L / 2 + 40 + k * 62 + (30 if r % 2 else 0)
                if xx < L / 2 - 20 - 20 * r:
                    F.s(seg((xx, y0 + 6), (xx + 2, y0 + 22), 3), w=1.3, a=0.85, lo=1)
        for k in range(40):
            p = (rng.uniform(-L / 2 + 20, L / 2 - 30), rng.uniform(-50, 0))
            F.ink(ellpoly(p[0], p[1], 1.1, 1.1, 5), lo=1, a=0.6)
    else:
        F.wash(hull, LIMESTONE, 0.5, lo=1)
        for r in range(2):
            y0 = -46 + 22 * r
            F.s(_sm((-L / 2 + 20, y0), (0, y0 + 8), (L / 2 - 10, y0 - 6)), w=0.9, a=0.5, lo=1)
            for k in range(6):
                xx = -L / 2 + 50 + k * 60 + (30 if r % 2 else 0)
                F.s(seg((xx, y0 + 5), (xx + 1, y0 + 18), 2), w=0.8, a=0.45, lo=1)
        F.s(_sm((-L / 2 + 10, -60), (0, -48), (L / 2 + 10, -64)), w=0.9, a=0.6, lo=1)
    q = _ease(sink)
    G = moved(F, dy=q * q * 120.0, ang=-q * 0.38, piv=(L / 4, 0))
    G = clip_water(G, 0.0)
    _ripples(G, -L / 2 - 30, L / 2 + 40, 0.0, n=6, lo=3, spread=1 + q)
    if q > 0.2:
        for k in range(5):
            p = (-80 + 40 * k + rng.uniform(-10, 10), -10 - rng.uniform(4, 30) * q)
            G.s(ell(p[0], p[1], 4 + 2 * (k % 2), 4 + 2 * (k % 2)), w=1.0, a=0.7, lo=3)
    G.anchors.update(deck=tuple(rot(np.array([(0.0, -54.0)]), (L / 4, 0), -q * 0.38)[0] + [0, q * q * 120]),
                     bow=(L / 2 + 20, -70.0), stern=(-L / 2, -60.0))
    return G


def stone_boat(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, sink=0.0, real=True):
    return place(sk, stone_boat_fig(sink, real), x, y, s, f, ang, t0, dur, layer)


def stone_boat_dyn(u, x, y, s=1.0, f=1, t0=0.0, dur=2.5, layer=50, t_rev=None, real=True):
    """one frame of Set's stone boat going down from t0 over dur"""
    return dyn(stone_boat_fig((u - t0) / dur, real), x, y, s, f, 0.0, layer, t_rev, u)


# ======================================================================= SIGNS AND THE JUDGEMENT
def _band(P, w0, w1):
    """a filled band along polyline P, full width w0 at the start .. w1 at the end"""
    P = _resample(np.asarray(P, float), 3.0)
    N = _normals(P)
    w = np.linspace(w0, w1, len(P))[:, None] / 2
    return np.vstack([P + N * w, (P - N * w)[::-1]])


def wedjat_fig(fill=True):
    """the wedjat eye, standard form, all in the accent ink; iris at the origin, front (tear duct) toward -x"""
    F = BFig()
    up = _sm((-66, 6), (-40, -14), (-8, -25), (26, -22), (52, -10), (62, -4))
    lowl = _sm((-66, 6), (-36, 16), (0, 20), (34, 14), (62, -4))
    F.occ(np.vstack([up, lowl[::-1]]), lo=0)
    F.red(up, w=4.2, lo=1)
    F.red(lowl, w=3.0, lo=1)
    # the cosmetic line: the upper lid carried straight back as a band with a square end
    cos_ = np.array([(58, -8), (112, -10), (112, -1), (60, 1)])
    F.redfill(cos_, lo=1)
    F.red(_cl(cos_), w=1.4, lo=1)
    # iris touching the upper lid
    F.redfill(ellpoly(-2, -5, 16, 17, 24), lo=1)
    F.red(ell(-2, -5, 16, 17), w=1.6, lo=1)
    # the brow: a band over the eye, tapering at the front, square at the back
    br = _sm((-62, -36), (-30, -52), (10, -58), (60, -54), (110, -48))
    bb = _band(br, 5, 13)
    F.occ(bb, lo=1)
    F.redfill(bb, lo=1)
    F.red(_cl(bb), w=1.4, lo=1)
    # the falcon's cheek-mark: a vertical stroke under the front of the eye, ending in a small foot
    mk = _sm((-22, 20), (-24, 50), (-26, 78))
    mb = _band(mk, 9, 7)
    F.redfill(mb, lo=1)
    F.red(_cl(mb), w=1.2, lo=1)
    foot = np.vstack([_sm((-31, 74), (-38, 86), (-30, 92), (-20, 88), (-20, 76))])
    F.redfill(foot, lo=1)
    F.red(_cl(foot), w=1.4, lo=1)
    # the spiral tail: diagonal back and down from under the eye, curling up into a spiral
    a = np.radians(np.linspace(150, -250, 60))
    r = np.linspace(24, 6, 60)
    c = np.array([84.0, 64.0])
    sp = np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)
    tail = np.vstack([_sm((14, 20), (34, 44), (58, 70), tuple(sp[0])), sp[1:]])
    F.red(tail, w=4.0, lo=1)
    F.anchors.update(iris=(-2.0, -5.0), brow=(10.0, -58.0), mark=(-26.0, 86.0), spiral=tuple(c))
    return F


def wedjat(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, fill=True):
    """the Eye of Horus (accent blue); (x, y) = the iris"""
    return place(sk, wedjat_fig(fill), x, y, s, f, ang, t0, dur, layer)


def wedjat_dyn(u, x0, y0, x1, y1, s0=1.0, s1=1.0, t0=0.0, dur=1.5, layer=80, f=1, arc_h=0.0):
    """one frame of the eye lifted away (or returned): eased from (x0, y0, s0) to (x1, y1, s1), on an arc of
    height arc_h (px, + upward)"""
    q = _ease((u - t0) / dur)
    x = x0 + (x1 - x0) * q
    y = y0 + (y1 - y0) * q - arc_h * 4 * q * (1 - q)
    return dyn(wedjat_fig(), x, y, s0 + (s1 - s0) * q, f, 0.0, layer)


def heart_jar_fig():
    """the heart (ib) as a small jar with two lugs; bottom at the origin, ~46 px tall"""
    F = BFig()
    body = np.vstack([_sm((-8, -38), (-15, -30), (-17, -14), (-10, -2), (0, 0), (10, -2), (17, -14), (15, -30), (8, -38))])
    _shape(F, body, SIENNA, 0.75, 2.0, lo=0)
    rim = np.array([(-10, -38), (10, -38), (11, -44), (-11, -44)])
    _shape(F, rim, SIENNA, 0.6, 1.6, lo=1)
    for sg in (-1, 1):
        F.s(_sm((sg * 15, -30), (sg * 22, -32), (sg * 22, -24), (sg * 16, -22)), w=1.6, lo=1)
    F.anchors.update(top=(0.0, -44.0), base=(0.0, 0.0))
    return F


def maat_feather_fig():
    """Maat's ostrich plume, upright with its top curling over to the front; quill bottom at the origin, ~84 px"""
    F = BFig()
    q = _sm((0, 0), (2, -40), (8, -70), (20, -84))
    out = np.vstack([_sm((-2, -2), (-8, -40), (-6, -72), (6, -88), (24, -90)),
                     _sm((24, -90), (26, -80), (14, -68), (12, -40), (4, -4))])
    _shape(F, out, LINENW, 0.7, 1.8, lo=0)
    F.s(q, w=1.3, lo=0)
    for k in range(9):
        i = int(len(q) * (0.15 + 0.08 * k))
        p = q[min(i, len(q) - 1)]
        F.s(seg(p, p + [-6, -6], 2), w=0.8, a=0.6, lo=0)
    F.anchors.update(top=(20.0, -88.0), base=(0.0, 0.0))
    return F


def heart_jar(sk, x, y, s=1.0, t0=None, dur=None, layer=None):
    return place(sk, heart_jar_fig(), x, y, s, 1, 0.0, t0, dur, layer)


def maat_feather(sk, x, y, s=1.0, f=1, t0=None, dur=None, layer=None):
    return place(sk, maat_feather_fig(), x, y, s, f, 0.0, t0, dur, layer)


def balance_eg_fig(tilt=0.0, heart=True, feather=True):
    """the Egyptian standing balance: post on a stepped base, film 2's beam and pans hung from its top (x 1.4),
    a plummet beside the post; heart-jar left, plume right. Foot of the post at the origin."""
    F = BFig()
    Hp = 440.0
    base = np.array([(-60, 0), (60, 0), (60, -16), (40, -16), (40, -28), (-40, -28), (-40, -16), (-60, -16)])
    _shape(F, base, WOOD, 0.55, 2.2, lo=0)
    post = np.array([(-9, -28), (9, -28), (7, -Hp), (-7, -Hp)])
    _shape(F, post, WOOD, 0.6, 2.2, lo=0)
    bal = moved(B.balance_fig(tilt=tilt, tear=False), sc=1.4, piv=(0, 0))
    bal = moved(bal, dx=0.0, dy=-Hp - 50)
    for p in bal.parts:
        p['lo'] = p['lo'] + 1
    merge(F, bal)
    piv = np.array([0.0, -Hp - 50 + 56])
    F.s(_sm(piv + [6, 4], (22, -Hp + 6), (24, -Hp * 0.5)), w=1.0, a=0.85, lo=4)
    bob = np.array([(19, -Hp * 0.5), (29, -Hp * 0.5), (24, -Hp * 0.5 + 18)])
    _shape(F, bob, IRON, 0.6, 1.4, lo=4)
    pl, pr = np.array(F.anchors['pan_l']), np.array(F.anchors['pan_r'])
    if heart:
        h = moved(heart_jar_fig(), dx=pl[0], dy=pl[1] - 8)
        for p in h.parts:
            p['lo'] = 5
        F.parts += h.parts
    if feather:
        g = moved(maat_feather_fig(), dx=pr[0], dy=pr[1] - 8)
        for p in g.parts:
            p['lo'] = 5
        F.parts += g.parts
    F.anchors.update(heart=(pl[0], pl[1] - 30), feather=(pr[0], pr[1] - 50), top=(0.0, -Hp - 50),
                     beam=tuple(piv))
    return F


def balance_eg(sk, x, y, s=1.0, t0=None, dur=None, layer=None, tilt=0.0, heart=True, feather=True):
    """the balance of the judgement (p74-p76), (x, y) = foot of the post"""
    return place(sk, balance_eg_fig(tilt, heart, feather), x, y, s, 1, 0.0, t0, dur, layer)


def djed_fig():
    """the djed pillar: shaft, four bars, capital; foot at the origin, ~230 px"""
    F = BFig()
    base = np.array([(-30, 0), (30, 0), (26, -14), (-26, -14)])
    shaft = np.array([(-20, -14), (20, -14), (18, -150), (-18, -150)])
    _shape(F, shaft, OCHRE, 0.45, 2.4, lo=0)
    _shape(F, base, OCHRE, 0.45, 2.2, lo=1)
    for k in range(4):
        y0 = -150 - k * 18
        bar = np.array([(-42, y0), (42, y0), (42, y0 - 11), (-42, y0 - 11)])
        _shape(F, bar, OCHRE, 0.6, 2.2, lo=1)
        if k < 3:
            F.occ(np.array([(-18, y0 - 11), (18, y0 - 11), (18, y0 - 18), (-18, y0 - 18)]), lo=0)
            F.s(seg((-18, y0 - 11), (-18, y0 - 18), 2), w=2.0, lo=0)
            F.s(seg((18, y0 - 11), (18, y0 - 18), 2), w=2.0, lo=0)
    cap = np.array([(-24, -215), (24, -215), (20, -232), (-20, -232)])
    F.occ(np.array([(-18, -205), (18, -205), (18, -215), (-18, -215)]), lo=0)
    F.s(seg((-18, -205), (-18, -215), 2), w=2.0, lo=0)
    F.s(seg((18, -205), (18, -215), 2), w=2.0, lo=0)
    _shape(F, cap, OCHRE, 0.5, 2.2, lo=1)
    F.anchors.update(top=(0.0, -232.0), base=(0.0, 0.0), label=(80.0, -120.0))
    return F


def djed(sk, x, y, s=1.0, t0=None, dur=None, layer=None, label=False, size=64):
    """the djed pillar (p37); label=True writes a '?' beside it, whole and fast"""
    A = place(sk, djed_fig(), x, y, s, 1, 0.0, t0, dur, layer)
    if label:
        sk.at(A['end'])
        sk.text('?', A['label'][0], A['label'][1], size=size * s, font='serif', dur=0.2)
        A['end'] = sk.t + 0.2
    return A


def _osiris_outline():
    """plan outline of the mummiform king, feet at -x, crown at +x (y squashed for the oblique view)"""
    tab = [(-250, 0), (-247, 22), (-228, 30), (-140, 38), (-40, 48), (60, 58), (116, 70), (136, 64), (148, 30),
           (160, 26), (170, 40), (192, 46), (212, 38), (220, 24), (232, 26), (240, 40), (252, 40), (256, 24),
           (280, 22), (302, 13), (314, 0)]
    xs = [p[0] for p in tab]
    ws = [p[1] for p in tab]
    upper = _sm(*[(x, -w) for x, w in tab])
    lower = _sm(*[(x, w) for x, w in tab[::-1]])
    P = np.vstack([upper, lower])
    return P * [1.0, 0.72]


def osiris_bed_fig(grow=1.0, detail=1):
    F = BFig()
    rng = np.random.default_rng(12)
    O = _osiris_outline()
    cen = np.array([20.0, 0.0])
    outer = cen + (O - cen) * [1.08, 1.22]
    side = np.vstack([outer, (outer + [0, 16])[::-1]])
    lo_side = np.vstack([outer[outer[:, 1] >= -2], (outer[outer[:, 1] >= -2] + [0, 16])[::-1]])
    F.occ(outer + [0, 16], lo=0)
    F.wash(outer + [0, 16], WOODD, 0.6, lo=0)
    F.s(_cl(outer + [0, 16]), w=2.0, lo=0)
    F.occ(outer, lo=1)
    F.wash(outer, WOOD, 0.6, lo=1)
    F.s(_cl(outer), w=2.2, lo=1)
    F.occ(O, lo=2)
    F.wash(O, UMBERW, 0.5, lo=2)
    F.s(_cl(O), w=1.8, lo=2)
    # the figure in the soil: crossed arms, the collar line, the face
    F.s(_sm((40, -30), (90, 0), (124, 22)), w=1.2, a=0.7, lo=2)
    F.s(_sm((40, 30), (90, 0), (124, -22)), w=1.2, a=0.7, lo=2)
    F.s(_sm((122, -46), (110, 0), (122, 46)), w=1.2, a=0.7, lo=2)
    F.s(_sm((-246, 0), (-60, 2), (30, 0)), w=0.9, a=0.5, lo=2)
    # barley shoots standing up out of the soil
    g = max(0.0, min(1.0, grow))
    if g > 0.02:
        mn, mx = O.min(0), O.max(0)
        pts = []
        while len(pts) < 120:
            p = rng.uniform(mn, mx)
            if B._pip(p, O):
                pts.append(p)
        pts.sort(key=lambda p: p[1])
        for p in pts:
            h = g * rng.uniform(18, 34)
            lean = rng.uniform(-5, 5)
            F.s(_sm(tuple(p), (p[0] + lean * 0.4, p[1] - h * 0.5), (p[0] + lean, p[1] - h)), w=1.0, a=0.75, lo=3)
            if g > 0.5 and rng.uniform() < 0.5:
                F.s(_sm(tuple(p), (p[0] - lean - 3, p[1] - h * 0.5)), w=0.9, a=0.7, lo=3)
        cover = np.vstack([O + [0, -18 * g], (O + [0, -4])[::-1]])
        F.wash(O * [1, 0.85] + [0, -12 * g], OCHRE, 0.2 + 0.35 * g, lo=3)
        F.wash(O * [1, 0.7] + [0, -16 * g], SAGE, 0.3 * g, lo=3)
    F.anchors.update(head=(250.0, 0.0), feet=(-250.0, 0.0), centre=(20.0, 0.0), flood_y=(20.0, 80.0))
    return F


def osiris_bed(sk, x, y, s=1.0, t0=None, dur=None, layer=None, grow=1.0):
    """the Osiris bed (p78), (x, y) = its centre"""
    return place(sk, osiris_bed_fig(grow), x, y, s, 1, 0.0, t0, dur, layer)


def osiris_bed_dyn(u, x, y, s=1.0, t0=0.0, dur=3.0, layer=50):
    """one frame of the shoots growing from t0 over dur"""
    return dyn(osiris_bed_fig(_ease((u - t0) / dur)), x, y, s, 1, 0.0, layer)


# ======================================================================= SMALL PROPS
def _mk(fn):
    """turn a fig builder into a placing function fn(sk, x, y, s, f, ang, t0, dur, layer, **kw)"""
    def put_(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, **kw):
        return place(sk, fn(**kw), x, y, s, f, ang, t0, dur, layer)
    put_.__doc__ = fn.__doc__
    return put_


def crook_flail_fig(crossed=True):
    """the crook and flail of kingship, crossed (as held on the chest) or side by side; centre at the origin"""
    F = BFig()

    def crook(G):
        sh = np.array([(-5, 110), (5, 110), (5, -60), (-5, -60)])
        _shape(G, sh, GOLDW, 0.6, 1.8, lo=0)
        for k in range(10):
            G.s(seg((-5, 100 - 17 * k), (5, 96 - 17 * k), 2), w=1.0, a=0.8, lo=0)
            G.wash(np.array([(-5, 100 - 17 * k), (5, 96 - 17 * k), (5, 88 - 17 * k), (-5, 92 - 17 * k)]), UMBERW, 0.45,
                   lo=0)
        hk = _band(np.vstack([_sm((0, -58), (2, -90), (24, -104), (42, -88), (40, -70))]), 10, 8)
        _shape(G, hk, GOLDW, 0.6, 1.8, lo=0)
        return G

    def flail(G):
        sh = np.array([(-5, 110), (5, 110), (5, -50), (-5, -50)])
        _shape(G, sh, GOLDW, 0.6, 1.8, lo=1)
        for k in range(3):
            st = _sm((0, -50), (-14 - 12 * k, -64 + 4 * k), (-28 - 14 * k, -40 + 10 * k), (-34 - 14 * k, -14 + 14 * k))
            G.s(st, w=1.6, lo=1)
            for j in range(4):
                p = st[int(len(st) * (0.3 + 0.18 * j))]
                G.occ(ellpoly(p[0], p[1], 4, 5, 8), lo=1)
                G.wash(ellpoly(p[0], p[1], 4, 5, 8), GOLDW, 0.7, lo=1)
                G.s(ell(p[0], p[1], 4, 5), w=1.0, lo=1)
        return G
    c = crook(BFig())
    fl = flail(BFig())
    if crossed:
        c = moved(c, ang=0.42)
        fl = moved(fl, ang=-0.42, dx=0.0)
    else:
        c = moved(c, dx=-40)
        fl = moved(fl, dx=40)
    merge(F, c)
    merge(F, fl)
    F.anchors.update(crook=(0.0, -80.0), flail=(0.0, -60.0))
    return F


def white_crown_fig(plumes=False):
    """the white crown (hedjet); plumes=True: the atef. Brim centre at the origin, ~150 px tall"""
    F = BFig()
    if plumes:
        for sg in (-1, 1):
            pl = np.vstack([_sm((sg * 22, -8), (sg * 40, -60), (sg * 44, -120), (sg * 36, -146)),
                            _sm((sg * 36, -146), (sg * 30, -110), (sg * 26, -50), (sg * 16, -10))])
            _shape(F, pl, LINENW, 0.6, 1.8, lo=0)
            for k in range(5):
                F.s(seg((sg * (24 + 3 * k), -30 - 22 * k), (sg * (32 + 3 * k), -36 - 22 * k), 2), w=0.8, a=0.6, lo=0)
    cr = np.vstack([_sm((-26, 0), (-30, -40), (-24, -90), (-14, -124)), _sm((-14, -124), (-12, -136), (0, -146), (12, -136), (14, -124)),
                    _sm((14, -124), (24, -90), (30, -40), (26, 0))])
    _shape(F, cr, LINENW, 0.7, 2.2, lo=1)
    F.wash(np.vstack([cr[len(cr) // 2:], [(8, 0)]]), STONE, 0.25, lo=1)
    F.s(_sm((-26, -2), (0, 4), (26, -2)), w=1.6, lo=1)
    F.anchors.update(brim=(0.0, 0.0), tip=(0.0, -146.0))
    return F


def diadem_fig():
    """a royal diadem: a gold fillet seen in perspective, a rearing cobra at the front, two streamers hanging at
    the back (left)"""
    F = BFig()
    for k in range(2):
        st = _band(_sm((-50 + 10 * k, 0), (-58 + 8 * k, 26), (-54 + 10 * k, 54)), 7, 5)
        _shape(F, st, GOLDW, 0.6, 1.4, lo=0)
    back = np.vstack([arc(0, -6, 60, 11, 180, 360, 24), arc(0, -1, 60, 11, 360, 180, 24)])
    _shape(F, back, GOLDW, 0.5, 1.4, lo=0)
    front = np.vstack([arc(0, -6, 60, 11, 0, 180, 24), arc(0, -1, 60, 11, 180, 0, 24)])
    _shape(F, front, GOLDW, 0.8, 2.0, lo=1)
    for k in range(-4, 5):
        F.ink(ellpoly(k * 12, 6.5 - 0.004 * k * k * 60, 1.8, 1.8, 6), lo=1, a=0.7)
    cob = np.vstack([_sm((44, 8), (40, -14), (52, -34), (48, -48), (58, -54), (66, -44)), _sm((66, -44), (60, -32), (52, -14), (56, 8))])
    _shape(F, cob, GOLDW, 0.75, 1.6, lo=2)
    F.anchors.update(rim=(0.0, 8.0), top=(0.0, -28.0))
    return F


def cow_helmet_fig():
    """the cow-horned helmet Thoth gives Isis, drawn the Egyptian way (front view): a close tripartite wig-cap with
    a gold band, lyre-shaped cow horns rising from it with their tips turned in, a small ochre disc between them"""
    F = BFig()
    _shape(F, ellpoly(0, -112, 30, 30, 24), OCHRE, 0.8, 2.0, lo=0)
    for sg in (-1, 1):
        hn = _band(_sm((sg * 14, -58), (sg * 52, -76), (sg * 64, -112), (sg * 48, -150), (sg * 18, -160)), 14, 4)
        _shape(F, hn, CREAMW, 0.6, 2.0, lo=1)
        lap = np.vstack([_sm((sg * 30, -30), (sg * 44, 10), (sg * 46, 66)), [(sg * 22, 70)], _sm((sg * 22, 70), (sg * 22, 10), (sg * 14, -20))])
        _shape(F, lap, DARK, 0.45, 1.8, lo=2)
        for k in range(1, 7):
            F.s(seg((sg * (16 + k * 1.5), -20 + 13 * k), (sg * (40 + k * 0.8), -20 + 13 * k), 2), w=0.8, a=0.5, lo=2)
    cap = np.vstack([arc(0, -4, 42, 56, 180, 360, 30), [(42, -4), (-42, -4)]])
    _shape(F, cap, DARK, 0.45, 2.2, lo=3)
    for k in range(-3, 4):
        F.s(_sm((k * 10, -56), (k * 12, -30), (k * 13, -6)), w=0.8, a=0.5, lo=3)
    band = np.array([(-44, -4), (44, -4), (44, -16), (-44, -16)])
    _shape(F, band, GOLDW, 0.6, 1.6, lo=3)
    F.anchors.update(rim=(0.0, -4.0), top=(0.0, -160.0))
    return F


def gold_ring_fig():
    F = BFig()
    o = ellpoly(0, 0, 30, 22, 30)
    i = ellpoly(0, 1, 20, 13, 30)
    F.occ(np.vstack([o, o[:1], i[::-1], i[-1:]]), lo=0)
    F.wash(np.vstack([o, o[:1], i[::-1], i[-1:]]), GOLDW, 0.8, lo=0)
    F.s(ell(0, 0, 30, 22), w=2.0, lo=0)
    F.s(ell(0, 1, 20, 13), w=1.6, lo=0)
    F.wash(arc(-6, -6, 26, 16, 200, 260, 10), HIC, 0.6, lo=0)
    F.s(arc(0, 0, 25, 17, 200, 250, 8), w=1.0, a=0.5, lo=0)
    F.anchors.update(centre=(0.0, 0.0))
    return F


def gold_disc_fig():
    F = BFig()
    _shape(F, ellpoly(0, 0, 50, 50, 32), OCHRE, 0.85, 2.2, lo=0)
    F.wash(ellpoly(0, 0, 22, 22, 20), EMBER, 0.35, lo=0)
    F.s(ell(0, 0, 40, 40), w=1.0, a=0.5, lo=0)
    F.anchors.update(centre=(0.0, 0.0))
    return F


def gold_disc(sk, x, y, s=1.0, t0=None, dur=None, layer=None, glow=True):
    A = place(sk, gold_disc_fig(), x, y, s, 1, 0.0, t0, dur, layer)
    if glow:
        sk.glow(ellpoly(x, y, 130 * s, 130 * s, 24), a=0.8)
    return A


def harpoon_fig(line=True):
    """a copper-barbed harpoon, point at the origin, shaft toward -x, the line coiling below the butt"""
    F = BFig()
    sh = np.array([(-40, -3), (-320, -3), (-320, 3), (-40, 3)])
    _shape(F, sh, WOOD, 0.6, 1.8, lo=0)
    head = np.array([(0, 0), (-30, -7), (-26, -2), (-44, -4), (-44, 4), (-26, 2), (-30, 7)])
    _shape(F, head, (170, 120, 80), 0.7, 1.8, lo=1)
    F.s(_sm((-40, -10), (-30, -14), (-22, -10)), w=1.4, lo=1)
    end = (-320.0, 0.0)
    if line:
        P = [(-60, 4), (-80, 30), (-130, 50)]
        for k in range(3):
            c = (-200 - 22 * k, 70 + 4 * k)
            P += [(c[0] + 40, c[1] - 10), (c[0], c[1] + 22), (c[0] - 40, c[1]), (c[0] - 10, c[1] - 20)]
        P += [(-300, 60), (-330, 90)]
        L = _sm(*P)
        F.s(L, w=1.3, lo=0)
        end = tuple(L[-1])
    F.anchors.update(point=(0.0, 0.0), butt=(-320.0, 0.0), line_end=end)
    return F


def lettuce_bed_fig(cols=4, rows=3):
    """an Egyptian garden plot: square basins with earth ridges, a cos lettuce in each; front centre at origin"""
    F = BFig()
    cw, ch, dx = 90.0, 40.0, 30.0
    W_ = cols * cw
    rng = np.random.default_rng(6)
    plot = np.array([(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2 + dx * rows, -ch * rows), (-W_ / 2 + dx * rows, -ch * rows)])
    _shape(F, plot, UMBERW, 0.45, 2.0, lo=0)
    for r in range(1, rows):
        F.s(seg((-W_ / 2 + dx * r, -ch * r), (W_ / 2 + dx * r, -ch * r), 10), w=2.0, lo=0)
    for c in range(1, cols):
        F.s(seg((-W_ / 2 + cw * c, 0), (-W_ / 2 + cw * c + dx * rows, -ch * rows), 8), w=2.0, lo=0)
    for r in range(rows - 1, -1, -1):
        for c in range(cols):
            bx = -W_ / 2 + cw * (c + 0.5) + dx * (r + 0.5)
            by = -ch * (r + 0.5) + 6
            L = r * 0.1
            for k in (-1, 0, 1):
                lf = np.vstack([_sm((bx + k * 6, by), (bx + k * 16, by - 30), (bx + k * 10 + 2, by - 56)),
                                _sm((bx + k * 10 + 2, by - 56), (bx + k * 2, by - 30), (bx + k * 2, by))])
                F.occ(lf, lo=1 + (rows - r) * 0.1 + abs(k) * -0.02)
                F.wash(lf, SAGE, 0.75, lo=1 + (rows - r) * 0.1)
                F.s(_cl(lf), w=1.3, lo=1 + (rows - r) * 0.1 + abs(k) * -0.02)
            F.s(seg((bx, by), (bx, by - 44), 3), w=0.8, a=0.6, lo=1 + (rows - r) * 0.1)
    F.anchors.update(front=(0.0, 0.0), centre=(dx * rows / 2, -ch * rows / 2))
    return F


def letter_fig():
    """a rolled papyrus letter tied with cord and sealed with clay; centre at the origin, ~200 px long"""
    F = BFig()
    L = 100.0
    body = np.vstack([arc(L, 0, 9, 18, -90, 90, 12), arc(-L, 0, 9, 18, 90, 270, 12)])
    _shape(F, body, PAPYRUS, 0.75, 2.0, lo=0)
    F.occ(ellpoly(L, 0, 9, 18, 16), lo=1)
    F.wash(ellpoly(L, 0, 9, 18, 16), PAPYRUS, 0.9, lo=1)
    F.s(ell(L, 0, 9, 18), w=1.6, lo=1)
    F.s(arc(L, 0, 5, 11, 0, 300, 14), w=0.9, a=0.8, lo=1)
    for k in range(5):
        F.s(seg((-L + 20 + 34 * k, -17), (-L + 24 + 34 * k, 17), 3), w=0.6, a=0.35, lo=0)
    for dx in (-4, 4):
        F.s(_sm((dx, -18), (dx + 2, 0), (dx, 18)), w=1.4, lo=1)
    seal = ellpoly(0, 20, 14, 10, 16)
    _shape(F, seal, SIENNA, 0.8, 1.6, lo=2)
    F.s(ell(0, 20, 7, 5), w=0.9, a=0.7, lo=2)
    F.s(_sm((4, 26), (10, 38), (6, 48)), w=1.2, lo=2)
    F.anchors.update(seal=(0.0, 20.0), centre=(0.0, 0.0))
    return F


def hair_lock_fig():
    """a lock of hair tied at its root with a thread; root at the origin, falling to +x"""
    F = BFig()
    rng = np.random.default_rng(2)
    out = np.vstack([_sm((0, -8), (40, -16), (90, -8), (130, 6), (160, 20)), _sm((160, 20), (120, 18), (80, 12), (40, 10), (0, 8))])
    F.occ(out, lo=0)
    F.wash(out, DARK, 0.55, lo=0)
    for k in range(9):
        o = (k - 4) * 1.8
        F.s(_sm((0, o), (40, o - 6 + rng.uniform(-2, 2)), (90, o + 2), (130 + rng.uniform(-10, 10), 12 + o), (156 - abs(o) * 3, 20 + o * 0.5)),
            w=1.2, a=0.9, lo=0)
    F.s(seg((6, -10), (8, 10), 3), w=2.2, lo=1)
    F.s(_sm((8, 8), (2, 24), (10, 34)), w=1.0, lo=1)
    F.anchors.update(root=(0.0, 0.0), tip=(160.0, 20.0))
    return F


def bandage_roll_fig(tail=1.0):
    """a roll of linen bandage, the loose end unrolling to +x by `tail` (0..1); centre at the origin"""
    F = BFig()
    body = np.vstack([arc(36, 0, 14, 30, -90, 90, 12), arc(-36, 0, 14, 30, 90, 270, 12)])
    if tail > 0.02:
        tl = np.vstack([_sm((30, 30), (80, 38), (130 * tail + 40, 34), (170 * tail + 30, 40)),
                        _sm((170 * tail + 30, 40), (170 * tail + 36, 18)), _sm((170 * tail + 36, 18), (80, 16), (40, 18))])
        _shape(F, tl, LINENW, 0.7, 1.6, lo=0)
    _shape(F, body, LINENW, 0.75, 2.0, lo=1)
    _shape(F, ellpoly(36, 0, 14, 30, 20), LINENW, 0.9, 1.8, lo=2)
    a = np.radians(np.linspace(0, 900, 70))
    r = np.linspace(12, 2, 70)
    F.s(np.stack([36 + r * np.cos(a) * 0.45, r * np.sin(a)], 1), w=0.9, a=0.7, lo=2)
    for k in range(4):
        F.s(seg((-30 + 16 * k, -29), (-30 + 16 * k, 29), 4), w=0.6, a=0.3, lo=1)
    F.anchors.update(centre=(0.0, 0.0), tail_end=(170 * tail + 33, 30.0))
    return F


def lead_ladle_fig(pour=False):
    """a ladle of molten lead: long handle to -x, the bowl at the origin (side view), molten lead ochre with an
    umber core"""
    F = BFig()
    hd = np.array([(-20, -14), (-260, -40), (-262, -34), (-20, -6)])
    _shape(F, hd, IRON, 0.6, 1.8, lo=0)
    F.s(seg((-262, -37), (-290, -42), 3), w=4.0, lo=0)
    bowl = np.vstack([_sm((-34, -16), (-30, 10), (0, 22), (30, 10), (36, -16)), [(-34, -16)]])
    _shape(F, bowl, IRON, 0.65, 2.2, lo=1)
    top = ellpoly(1, -16, 35, 8, 24)
    _shape(F, top, OCHRE, 0.95, 1.4, lo=2)
    F.wash(ellpoly(1, -16, 18, 4, 16), EMBER, 0.5, lo=2)
    lip = (38.0, -18.0)
    if pour:
        st = np.vstack([_sm((34, -20), (48, -16), (54, 20), (56, 90)), _sm((60, 90), (60, 20), (52, -14), (38, -12))])
        _shape(F, st, OCHRE, 0.95, 1.2, lo=2)
        F.wash(st, EMBER, 0.3, lo=2)
    F.anchors.update(bowl=(0.0, -16.0), lip=lip, handle=(-280.0, -40.0))
    return F


def lead_ladle(sk, x, y, s=1.0, f=1, ang=0.0, t0=None, dur=None, layer=None, glow=True, pour=False):
    """molten lead (p21): ochre glow lifts the night around the bowl"""
    A = place(sk, lead_ladle_fig(pour), x, y, s, f, ang, t0, dur, layer)
    if glow:
        b = A['bowl']
        sk.glow(ellpoly(b[0], b[1], 110 * s, 80 * s, 24), a=0.85)
    return A


def _statue_body(F, col, lo, head=False):
    """a striding standing statue in side view (left leg forward, arms at the sides) with a back pillar, on its
    base; foot at the origin, ~250 px to the neck"""
    base = np.array([(-74, 0), (84, 0), (84, -26), (-74, -26)])
    _shape(F, base, col, 0.6, 2.2, lo=lo)
    pil = np.array([(-62, -26), (-38, -26), (-38, -226), (-62, -226)])
    _shape(F, pil, col, 0.55, 2.0, lo=lo)
    limb = B.beasts_limb_outline
    _, _, rear = limb([(-18, -128), (-22, -76), (-24, -32)], [34, 22, 16])
    _shape(F, rear, col, 0.6, 2.0, lo=lo + 0.1)
    foot_r = np.array([(-34, -26), (8, -26), (6, -36), (-30, -36)])
    _shape(F, foot_r, col, 0.6, 1.8, lo=lo + 0.1)
    _, _, front = limb([(-4, -128), (14, -76), (32, -32)], [34, 22, 16])
    _shape(F, front, col, 0.6, 2.0, lo=lo + 0.2)
    foot_f = np.array([(20, -26), (66, -26), (62, -36), (24, -38)])
    _shape(F, foot_f, col, 0.6, 1.8, lo=lo + 0.2)
    kilt = np.array([(-36, -170), (12, -170), (24, -118), (-34, -116)])
    _shape(F, kilt, col, 0.6, 2.0, lo=lo + 0.3)
    F.s(seg((-36, -160), (12, -160), 4), w=1.2, lo=lo + 0.3)
    for k in range(4):
        F.s(seg((-24 + 10 * k, -158), (-20 + 12 * k, -120), 3), w=0.8, a=0.55, lo=lo + 0.3)
    torso = np.vstack([_sm((-36, -170), (-38, -200), (-32, -228)), [(-26, -236), (10, -236)],
                       _sm((10, -236), (16, -214), (12, -190), (12, -170))])
    _shape(F, torso, col, 0.6, 2.2, lo=lo + 0.3)
    _, _, arm = limb([(-14, -226), (-12, -186), (-8, -150), (-6, -132)], [22, 18, 15, 16])
    _shape(F, arm, col, 0.6, 2.0, lo=lo + 0.4)
    F.occ(ellpoly(-6, -128, 9, 10, 12), lo=lo + 0.4)
    F.s(ell(-6, -128, 9, 10), w=1.6, lo=lo + 0.4)
    return (-8.0, -240.0)


def headless_statue_fig():
    """Isis as a headless flint statue (p62): the neck cut clean and flat, nothing more"""
    F = BFig()
    neck = _statue_body(F, FLINT, 0)
    cut = np.array([(-22, -234), (4, -234), (2, -246), (-20, -246)])
    _shape(F, cut, FLINT, 0.7, 2.0, lo=0.45)
    F.wash(ellpoly(-9, -246, 11, 3, 10), CREAMW, 0.6, lo=0.45)
    F.s(ell(-9, -246, 11, 3), w=1.4, lo=0.45)
    rng = np.random.default_rng(4)
    for k in range(14):
        p = (rng.uniform(-30, 30), -rng.uniform(40, 220))
        F.s(_sm(p, (p[0] + 5, p[1] + 3), (p[0] + 7, p[1] + 9)), w=0.8, a=0.5, lo=0.4)
    F.anchors.update(neck=(-9.0, -246.0), base=(0.0, 0.0))
    return F


def healing_statue_fig(pour=0.0):
    """a healing statue: a small standing figure on a stela-block ruled with EMPTY columns, a stone basin in front;
    pour 0..1 = water running down into the basin"""
    F = BFig()
    blk = np.array([(-80, 0), (80, 0), (80, -170), (-80, -170)])
    _shape(F, blk, LIMESTONE, 0.7, 2.2, lo=0)
    F.wash(blk, STONE, 0.3, lo=0)
    for k in range(7):
        x0 = -66 + 22 * k
        F.s(seg((x0, -160), (x0, -12), 10), w=0.9, a=0.6, lo=0)
        for j in range(6):
            yy = -150 + 22 * j + (k % 2) * 8
            F.s(seg((x0 + 6, yy), (x0 + 16, yy), 2), w=0.9, a=0.5, lo=0)
    G = BFig()
    _statue_body(G, LIMESTONE, 0, head=True)
    neck = np.array([(-20, -232), (2, -232), (2, -246), (-18, -246)])
    _shape(G, neck, LIMESTONE, 0.6, 1.8, lo=0.45)
    hd = np.vstack([_sm((-24, -250), (-20, -274), (0, -282), (14, -270), (16, -258), (22, -252), (12, -246), (8, -238), (-16, -240), (-24, -250))])
    _shape(G, hd, LIMESTONE, 0.6, 2.0, lo=0.5)
    G.ink(ellpoly(6, -262, 2.2, 2.0, 8), lo=0.5)
    G.s(_sm((-22, -256), (-30, -240), (-24, -222)), w=2.0, lo=0.5)       # the side-lock of youth
    G = moved(G, sc=0.62, piv=(0, 0), dy=-170)
    for p in G.parts:
        p['lo'] = 1 + p['lo']
    merge(F, G)
    bas = np.array([(-96, 0), (116, 0), (106, -38), (-86, -38)])
    _shape(F, bas, STONE, 0.6, 2.2, lo=2)
    F.s(ell(10, -38, 96, 9), w=1.4, lo=2)
    F.wash(ellpoly(10, -36, 88, 6, 20), SEA, 0.6, lo=2)
    if pour > 0.02:
        y1 = -150 + 112 * min(1.0, pour)
        for dx in (-30, 6, 40):
            F.s(seg((dx, -150), (dx + 4, y1), 12), w=1.0, a=0.8, lo=3)
        F.wash(np.array([(-40, -150), (50, -150), (54, y1), (-36, y1)]), SEA, 0.35, lo=3)
    F.anchors.update(top=(0.0, -345.0), basin=(10.0, -38.0), spout=(0.0, -150.0))
    return F


def lotus_pair_fig(grow=1.0):
    """two lotus flowers on stems rising from a little mound (p63); ground at the origin"""
    F = BFig()
    g = max(0.05, min(1.0, grow))
    mound = np.vstack([_sm((-90, 0), (-40, -24), (40, -24), (90, 0))])
    _shape(F, mound, UMBERW, 0.5, 2.0, lo=0)
    fl = {}
    for sg, h in ((-1, 210), (1, 170)):
        top = (sg * 50 * g, -24 - h * g)
        st = _sm((sg * 10, -20), (sg * 20 * g, -24 - h * g * 0.5), top)
        F.s(st, w=1.8, lo=1)
        c = np.array(top)
        k = 0.4 + 0.6 * g
        for a, L, wd in ((-0.0, 52, 14), (-0.5, 46, 13), (0.5, 46, 13), (-0.95, 36, 11), (0.95, 36, 11)):
            d = np.array([math.sin(a), -math.cos(a)])
            n = np.array([-d[1], d[0]])
            pt = np.vstack([[c], _sm(tuple(c + d * L * k * 0.5 + n * wd * k), tuple(c + d * L * k)),
                            _sm(tuple(c + d * L * k), tuple(c + d * L * k * 0.5 - n * wd * k)), [c]])
            F.occ(pt, lo=2 + abs(a) * -0.1)
            F.wash(pt, LINENW, 0.7, lo=2 + abs(a) * -0.1)
            F.s(pt, w=1.5, lo=2 + abs(a) * -0.1)
        F.wash(ellpoly(c[0], c[1] - 8, 8 * k, 6 * k, 10), OCHRE, 0.5, lo=2)
        fl['flower_' + ('l' if sg < 0 else 'r')] = (float(c[0]), float(c[1]) - 26 * k)
    F.anchors.update(fl)
    return F


def lotus_pair(sk, x, y, s=1.0, t0=None, dur=None, layer=None, grow=1.0):
    return place(sk, lotus_pair_fig(grow), x, y, s, 1, 0.0, t0, dur, layer)


crook_flail = _mk(crook_flail_fig)
white_crown = _mk(white_crown_fig)
diadem = _mk(diadem_fig)
cow_helmet = _mk(cow_helmet_fig)
gold_ring = _mk(gold_ring_fig)
harpoon = _mk(harpoon_fig)
lettuce_bed = _mk(lettuce_bed_fig)
letter = _mk(letter_fig)
hair_lock = _mk(hair_lock_fig)
bandage_roll = _mk(bandage_roll_fig)
headless_statue = _mk(headless_statue_fig)
healing_statue = _mk(healing_statue_fig)

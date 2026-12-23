"""Myths in Ink, film 3 (Isis and Osiris): the CAST (design.md 5a, F1-F8), built on film 2's figure rig in cast.py
(imported, never edited) and dressed as Egyptians: kilts, broad collars, sheath dresses, wigs with lappets, the
white crown with atef plumes, the double crown, crook and flail. Animal heads are drawn ~15% larger than a human
head, on a clear neck, the wig's back lappet behind; each reads in flat silhouette at 48 px head height.

COLOURS: Osiris's dark skin is OSIRISW (umber-black wash), never green; Set is SIENNA; nothing here is blue (the
accent ink is never used by the cast). Red crowns are a SIENNA wash, white crowns LINENW, gold OCHRE/GOLDW.

CONVENTIONS (as cast.py): every figure is a Fig in side view facing +x, built at local scale (an ordinary man is
~262 px sole to crown at s=1; crowns add 60-120 px). The point (x, y) given to place() is the GROUND point: the
feet, or the foot of the seat / plinth / bier / couch, which every figure draws itself FIRST (nobody floats).
Lying figures: the body centre over x, the bier or ground at y. A figure placed at layer L uses L-3 .. L+8; place
overlapping figures at least 10 layers apart (sets: figures at set layer + 10 or higher).

ENTRY POINTS
  place(sk, who, pose='stand', x=960, y=900, s=1.0, face=1, t0=None, dur=None, layer=None, mode='line', **dressing)
      build + write one figure; t0 = start time (default sk.t), dur = squeeze its drawing into dur seconds (only
      ever speeds up), layer (default sk.layer), face +1 right / -1 left, mode 'line' | 'grey' | 'ink' (silhouette).
      Returns dict(end=t, fig=the Fig, head=(x,y), hand_n, hand_f, top, seat, load, skiff, bier ... every point
      anchor the figure has, mapped to the frame).
  place_dyn(u, who, pose, x, y, s=1.0, face=1, layer=50, t_rev=None, period=None, mode='line', **dressing)
      per-frame items (a list for the shot's dyn) for the moving poses: walk / stride (walk cycle), argue (the
      speaking arm rises and falls), paddle (Isis in the skiff), pole (the ferryman), bend (Anubis over the bier,
      bowing in and out), turn (Ennead heads), rise (one god rising). x, y, s may be functions of u.
      period = cycle seconds (walk 1.15, argue 2.2, paddle 2.0, pole 3.0, bend 4.0). t_rev reveals stroke by stroke.
  figure(who, pose='stand', mode='line', **dressing) -> Fig (for chapter builders who place it themselves with
      cast.put(sk, F, x, y, s, f)). anchor(F, name, x, y, s, f) maps an anchor.
  WHO, POSES: the names below. POSES[who] lists that figure's poses.

WHO (figure functions; every one takes pose=, t= (0..1 progress for the poses that move), expr=, and **kw Spec
overrides for the film-2 rig such as hf=-1 to turn the head back, tilt=, bow=):
  F1 osiris(pose, skin='plain'|'dark', crook=True)        living king: white crown + atef plumes, curved beard,
        broad collar, kilt. Poses: stand, teach (open hand out), walk (stride/lift or t phase), enthroned (block
        throne drawn first, crook and flail crossed), recline (on a banquet couch, cup in hand), lower (t 0..1:
        stepping into the chest > sitting down in it; draw the chest IN FRONT, 10 layers up), lie (on the
        ground or a bier top: rest=), look_down, kneel, seated.  skin='dark' is the solid OSIRISW king of p48.
  F2 osiris_dead(pose, crook=True, plinth=True)           mummiform, one closed outline, OSIRISW face and hands,
        crook + flail, atef crown. Poses: stand (on a low plinth), enthroned (block throne), bier (lying on a
        lion bed), wake (on the bier, risen to an elbow; t 0..1), lie (no bier: on the ground).
        osiris_bust(expr) the same, head and chest, ~650 px tall at s=1, bottom edge at y=0.
  F3 goddess(pose, as_='isis'|'nephthys'|'hathor'|'neith'|'byblos', dress='plain'|'mourning'|'old'|'girl')
        shortcuts: isis, nephthys, hathor, neith, queen_byblos (who names) and dress= on isis.
        Isis: throne-sign headdress, sheath, tripartite wig. Nephthys: basket-on-house sign. Hathor: cow horns and
        sun disc. Neith: the red crown (SIENNA). Queen of Byblos: Levantine wrap and loose hair, no headdress.
        Dressings: mourning (the hair cut short and ragged, no headdress), old (bent, stick, hooded
        shawl), girl (small, short wig and fillet).
        Poses: stand, walk, mourn (standing, hand to brow), kneel_mourn (kneeling, the arm raised to the head at a
        soft angle), seated (block seat), nurse (seated, the child at the breast), hold_child (standing, the
        child in her arms), arm_out (the arm out over the bier), point, harpoon (throwing), paddle (seated in the
        skiff: draw the skiff first, figure 10 layers up; t = stroke phase 0..1; anchor 'skiff' = keel point),
        speak, lie.
  F4 god(pose, head='set'|'horus'|'anubis'|'thoth'|'ra'|'plain')   shortcuts: set, horus, anubis, thoth, ra,
        shu (plain, feather). Set: long down-curved snout, tall square-tipped ears, forked upright tail; sienna.
        Horus: falcon, hooked beak, cheek mark, double crown. Anubis: black jackal, sharp ears, straight muzzle.
        Thoth: ibis, long thin down-curved beak; palette. Ra: falcon, sun disc (ochre, umber core) and cobra.
        Poses: stand, stride, walk, argue (t: arm phase), speak, point, seated (block seat), kneel, bend (over a
        bier, t 0..1 depth), write (palette and reed: Thoth's attribute, any head), spear (from a boat prow,
        downward), bound (arms tied behind), crowned (was-sceptre and ankh), lead (hand back for a follower:
        anchor 'hand_n'), enthroned (block throne), look_down, lie, turn (seated, head turned back),
        rise (t 0..1: seated > standing beside the seat), lean_read (seated, leaning in).
  F5 horus_child(pose)   side-lock, finger to lips, small. Poses: stand, finger_lips, seated (on a papyrus clump,
        drawn first), lie (lying stung: eyes shut), in_arms is goddess(pose='hold_child' / 'nurse').
  F6 mortal(role, pose, variant=0)  roles: man (kilt, short wig), guest (pleated linen, wig, collar), maid
        (sheath, wig), child (side-lock, small), conspirator (use mode='ink'), king_byblos (bearded, long robe),
        ferryman (bald, kilt), bearer (bald, kilt), ani (scribe, long linen), ani_wife.
        Poses: stand, walk, cup (a cup raised), recline (on a couch, cup), run_lid (running with a long lid held at
        the chest), carry (shoulder under a pole: anchor 'load'), point, pole (the ferryman: t phase), bow,
        led (reaching forward to take a hand), speak, seated.
        plutarch / herodotus : busts (cast.bust, ~650 px at s=1; expr=).
  F7 ennead(sk, x, y, s=1.0, face=-1, who=None, poses=None, t0=None, dur=None, layer=None, read=0.0, rise=None)
        the bench of nine on one shared baseline (drawn first), each on a block seat, Ra at the head and larger
        (the front end, toward face). who: list of 9 heads/dressings (default Ra, Shu, Thoth, Geb, Hathor, Nut,
        Neith, Onuris, Tefnut); poses: list of 9 (seated | turn | lean_read | rise ...); read=1 makes all lean
        to read; rise=index of the one standing up. Returns anchors (end, seats=[(x,y)...], ra=head point).
  F8 judges(sk, x, y, s=1.0, n=42, rows=1, width=None, t0=None, dur=4.0, layer=None, face=1)
        forty-two identical squatting figures with a feather, on ruled baselines, inking left to right.
  groups: four_bearers(sk, x, y, s, face, t0, dur, layer, load=None|'chest'|callable) (two far, two near, the
        chest or load on the shoulders; returns anchors 'load' (top centre of the load)),
        conspirators(sk, x, y, s, n=12, radius=320, close=0.0, t0, dur, layer, cups=True) a ring of ink silhouettes
        round (x, y) (the far side smaller), lead_pair(sk, x, y, s, face, ...) Horus leading Ani by the hand.
  props used by figures: seat_block(sk, x, y, s, face, back=True, layer), bier(sk, ...), couch_eg(sk, ...),
        papyrus_clump(sk, ...), plinth(sk, ...) - the same shapes the figures draw under themselves.

Contact sheets: demo_cast_eg.py -> $KIT_OUT_DIR or /tmp/kit/cast_eg.
"""
import math
import numpy as np
import cast
import figs
from figs import Fig
from cast import Spec, _A, _apply_pose, _post, _rig, _limb_outline, _rod, _spear, _oar, _infant, _fig_xform, \
    _legs_seated, _legs_kneel, _legs_step_up, shade, HEAD_C, HEAD_R, ARMS_AT_SIDES
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot, clip_below, clip_poly_below
from pal import (OCHRE, GOLDW, UMBERW, DARK, STONE, LINEN, SKIN, SKIN2, SKIN3, SAND, SIENNA, OSIRISW, LINENW,
                 OLIVE, WINE)

WOODE = (150, 112, 76)      # wood: seats, couch, bier, poles
WIG = (70, 56, 48)          # black wig (a wash: reads near-black, never blue)
FALCON = (150, 112, 76)     # Horus / Ra head
COLLAR = (204, 160, 88)     # broad collar (gold-ochre; faience is NOT blue in this film)
SKIN_M = SKIN3              # men: red-brown (the Egyptian convention, softened)
SKIN_W = SKIN               # women: paler
ARM_KEYS = ('arm_n', 'arm_f')
TAU = 2 * math.pi


# ============================================================================== small helpers
def _sh(F, P, col=None, a=0.5, lo=0.0, w=2.0, hb=None, occ=True, line=True, closed=True, la=1.0):
    """a closed shape: paper (occluder), outline and wash, in figure-local posed coords (g='ground')"""
    P = np.asarray(P, float)
    def tag(d):
        if hb is not None:
            d['hb'] = hb
        F.parts.append(d)
    if occ:
        tag(dict(k='f', P=P, g='ground', lo=lo))
    if col is not None:
        tag(dict(k='w', P=P, col=col, a=a, g='ground', lo=lo))
    if line:
        Q = np.vstack([P, P[:1]]) if closed else P
        tag(dict(k='s', P=Q, w=w, a=la, g='ground', lo=lo, speed=None))


def _ln(F, P, w=1.4, a=1.0, lo=0.0, hb=None):
    d = dict(k='s', P=np.asarray(P, float), w=w, a=a, g='ground', lo=lo, speed=None)
    if hb is not None:
        d['hb'] = hb
    F.parts.append(d)


def _ink(F, P, a=1.0, lo=0.0, hb=None):
    d = dict(k='k', P=np.asarray(P, float), a=a, g='ground', lo=lo)
    if hb is not None:
        d['hb'] = hb
    F.parts.append(d)


def _closed(*pts):
    P = smooth(*pts, pts[0])
    return P[:-1]


def _lerp(a, b, t):
    if isinstance(a, dict):
        return {k: _lerp(a[k], b[k], t) if k in b and not isinstance(a[k], str) else a[k] for k in a}
    if a is None or b is None:
        return a if t < 0.5 else b
    if isinstance(a, (list, tuple)):
        return type(a)(_lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def _band(C, w0, w1):
    """a tapered band along centreline C (w0 at start, w1 at end) -> closed polygon"""
    C = cast._resample(np.asarray(C, float), 2.0)
    N = cast._normals(C)
    wv = np.linspace(w0, w1, len(C))[:, None] / 2
    return np.vstack([C + N * wv, (C - N * wv)[::-1]])


# ============================================================================== heads and headgear
class _HF:
    """head frame: (u, v) in head radii (u forward, v down) -> posed figure coords, at scale sc about the neck"""
    def __init__(self, hd, X=None, sc=1.0, dv=0.0):
        self.c = np.asarray(hd['c'], float)
        self.r = hd['r'] * sc
        self.hf = hd['hf']
        self.dv = dv
        self.X = X
        self.sc = sc

    def __call__(self, *uv):
        if len(uv) == 2 and np.isscalar(uv[0]):
            uv = [uv]
        P = np.array([(self.c[0] + self.hf * u * self.r, self.c[1] + (v + self.dv) * self.r) for (u, v) in uv], float)
        return self.X(P, 'head') if self.X is not None else P

    def P(self, P):
        return self(*[tuple(p) for p in np.asarray(P, float)])

    def sm(self, *uv):
        return self.P(smooth(*uv))

    def cl(self, *uv):
        return self.P(_closed(*uv))

    def el(self, u, v, ru, rv, n=24):
        return self.P(np.stack([u + ru * np.cos(np.linspace(0, TAU, n, endpoint=False)),
                                v + rv * np.sin(np.linspace(0, TAU, n, endpoint=False))], 1))


def _lw(H, k=0.11):
    return max(1.3, H.r * k)


def _wig_tripartite(F, H, lo=3.0, front=True, col=WIG):
    """the goddess's long wig: a mass down the back to below the shoulder, a lappet in front of the shoulder,
    leaving the face; a fillet at the brow. front=False: only the back mass (the gods' wig, behind an animal head)"""
    lw = _lw(H)
    if front:
        P = H.cl((0.62, -0.68), (0.25, -1.06), (-0.5, -1.12), (-1.0, -0.72), (-1.12, 0.3), (-1.06, 1.5), (-0.86, 2.45),
                 (-0.35, 2.55), (0.1, 2.75), (0.52, 2.62), (0.42, 1.8), (0.24, 1.0), (0.14, 0.4), (0.2, -0.1),
                 (0.38, -0.48))
        _sh(F, P, col, 0.8, lo, w=lw, hb=2)
        for k in range(5):
            u = -0.9 + 0.22 * k
            _ln(F, H.sm((u * 0.6 + 0.1, -0.95), (u, 0.0), (u - 0.02, 1.4), (u + 0.1, 2.35)), w=lw * 0.45, a=0.4, lo=lo, hb=2)
        _ln(F, H.sm((0.2, 0.3), (0.32, 1.3), (0.44, 2.5)), w=lw * 0.5, a=0.45, lo=lo, hb=2)
        _ln(F, H.sm((0.6, -0.7), (0.2, -0.98), (-0.4, -1.02), (-0.95, -0.66)), w=lw * 0.8, a=0.9, lo=lo + 0.1, hb=2)
        for v in (2.2, 2.4):
            _ln(F, H.sm((-0.9, v), (-0.4, v + 0.12)), w=lw * 0.5, a=0.5, lo=lo, hb=2)
    else:
        P = H.cl((0.1, -0.7), (-0.5, -0.9), (-1.05, -0.4), (-1.15, 0.6), (-1.05, 1.6), (-0.8, 2.15), (-0.3, 2.2),
                 (-0.05, 1.5), (0.1, 0.6))
        _sh(F, P, col, 0.8, lo, w=lw, hb=2)
        for k in range(4):
            u = -0.95 + 0.22 * k
            _ln(F, H.sm((u + 0.1, -0.4), (u, 0.8), (u + 0.05, 2.0)), w=lw * 0.45, a=0.4, lo=lo, hb=2)


def _wig_short(F, H, lo=3.0, col=WIG, ragged=False):
    """a man's short round wig (to the jaw), or (ragged=True) the mourner's hair cut short and uneven"""
    lw = _lw(H)
    if ragged:
        P = H.cl((0.58, -0.7), (0.2, -1.04), (-0.5, -1.06), (-0.95, -0.66), (-1.0, 0.05), (-0.82, 0.32), (-0.66, 0.12),
                 (-0.5, 0.42), (-0.32, 0.16), (-0.12, 0.36), (0.06, 0.0), (0.2, -0.4))
    else:
        P = H.cl((0.6, -0.68), (0.24, -1.08), (-0.5, -1.12), (-1.02, -0.62), (-1.06, 0.35), (-0.8, 0.66), (-0.2, 0.62),
                 (0.12, 0.42), (0.24, 0.0), (0.3, -0.42))
    _sh(F, P, col, 0.78, lo, w=lw, hb=2)
    rows = (-0.6, -0.25, 0.1, 0.45) if not ragged else (-0.6, -0.25)
    for v in rows:
        _ln(F, H.sm((0.25 - 0.1 * v, v), (-0.4, v + 0.06), (-0.95, v - 0.02)), w=lw * 0.4, a=0.35, lo=lo, hb=2)


def _side_lock(F, H, lo=3.0):
    """the child's side-lock: a plait from the side of the shaved head, curling at the end"""
    lw = _lw(H)
    C = H.sm((-0.25, -0.35), (-0.55, 0.4), (-0.52, 1.2), (-0.2, 1.5), (-0.05, 1.25))
    _sh(F, _band(C, H.r * 0.34, H.r * 0.16), WIG, 0.85, lo, w=lw * 0.8, hb=2)


def _beard_divine(F, H, lo=3.2, w=1.0):
    """the god's long plaited beard, curling forward at the tip"""
    lw = _lw(H)
    P = H.cl((0.72, 0.8), (0.96, 0.76), (1.04, 1.2), (1.18, 1.6), (1.32, 1.66), (1.3, 1.84), (1.06, 1.86), (0.86, 1.6),
             (0.74, 1.2))
    _sh(F, P, WIG, 0.85, lo, w=lw * 0.9, hb=2)
    for v in (1.05, 1.3, 1.55):
        _ln(F, H.sm((0.78 + (v - 1) * 0.15, v), (1.0 + (v - 1) * 0.3, v - 0.06)), w=lw * 0.45, a=0.55, lo=lo, hb=2)
    _ln(F, H.sm((0.74, 0.82), (0.3, 0.55), (-0.1, 0.1)), w=lw * 0.5, a=0.6, lo=lo, hb=2)    # the strap


def _white_crown(F, H, lo=4.0, atef=False, cap=True):
    lw = _lw(H)
    P = H.cl((0.64, -0.55), (0.72, -1.25), (0.55, -2.1), (0.3, -2.65), (0.2, -2.86), (0.24, -3.06), (0.0, -3.18),
             (-0.22, -3.02), (-0.18, -2.84), (-0.42, -2.6), (-0.72, -1.9), (-0.95, -1.0), (-1.0, -0.2), (-0.78, 0.32),
             (-0.45, 0.2), (-0.2, -0.25), (0.2, -0.5))
    if atef:
        for side in (1, -1):         # the two ostrich plumes, curling outward at the top (drawn first: behind)
            u0 = 0.62 if side > 0 else -0.92
            C = H.sm((u0, -0.9), (u0 + 0.12 * side, -1.9), (u0 + 0.16 * side, -2.8), (u0 + 0.36 * side, -3.25),
                     (u0 + 0.62 * side, -3.2))
            B = _band(C, H.r * 0.42, H.r * 0.2)
            _sh(F, B, LINENW, 0.7, lo - 0.1, w=lw * 0.8, hb=2)
            _ln(F, C, w=lw * 0.4, a=0.55, lo=lo - 0.1, hb=2)
            for k in range(4):
                v = -1.3 - 0.45 * k
                _ln(F, H.sm((u0 - 0.12 * side, v), (u0 + 0.22 * side, v - 0.16)), w=lw * 0.35, a=0.4, lo=lo - 0.1, hb=2)
        # the small ram horns, level at the base of the crown
        Rh = H.cl((-1.2, -0.9), (-0.6, -1.06), (0.4, -1.08), (1.15, -0.98), (1.3, -0.82), (1.1, -0.78), (0.3, -0.84),
                  (-0.6, -0.86), (-1.1, -0.72))
        _sh(F, Rh, OCHRE, 0.55, lo + 0.05, w=lw * 0.7, hb=2)
    _sh(F, P, LINENW, 0.85, lo, w=lw, hb=2)
    _ln(F, H.sm((0.5, -1.6), (0.25, -2.4)), w=lw * 0.4, a=0.35, lo=lo, hb=2)
    _ln(F, H.sm((-0.45, -1.6), (-0.3, -2.4)), w=lw * 0.4, a=0.35, lo=lo, hb=2)
    # the uraeus at the brow
    _ln(F, H.sm((0.62, -0.62), (0.82, -0.78), (0.78, -1.05), (0.88, -1.12)), w=lw * 0.9, lo=lo + 0.1, hb=2)


def _red_crown(F, H, lo=4.0, curl=True, col=SIENNA, a=0.6):
    lw = _lw(H)
    P = H.cl((0.68, -0.58), (0.72, -1.15), (0.7, -1.55), (-0.36, -1.55), (-0.38, -2.75), (-0.82, -2.78), (-0.92, -1.5),
             (-1.02, -0.4), (-0.8, 0.3), (-0.45, 0.18), (-0.2, -0.25), (0.2, -0.5))
    _sh(F, P, col, a, lo, w=lw, hb=2)
    if curl:
        C = H.sm((0.18, -1.55), (0.5, -1.9), (0.86, -2.3), (1.05, -2.4), (1.12, -2.2), (0.98, -2.12))
        _ln(F, C, w=lw * 0.8, lo=lo + 0.1, hb=2)


def _double_crown(F, H, lo=4.0):
    lw = _lw(H)
    W_ = H.cl((0.55, -1.4), (0.5, -2.1), (0.28, -2.65), (0.16, -2.92), (0.2, -3.12), (-0.02, -3.24), (-0.22, -3.06),
              (-0.2, -2.86), (-0.34, -2.5), (-0.36, -1.4))
    _sh(F, W_, LINENW, 0.85, lo - 0.05, w=lw, hb=2)
    _red_crown(F, H, lo)


def _feather(F, H, u=-0.15, lo=4.0, h=1.6):
    lw = _lw(H)
    C = H.sm((u, -0.95), (u - 0.05, -0.95 - h * 0.5), (u - 0.2, -0.95 - h), (u - 0.42, -1.0 - h * 1.06))
    _sh(F, _band(C, H.r * 0.4, H.r * 0.16), LINENW, 0.7, lo, w=lw * 0.8, hb=2)
    _ln(F, C, w=lw * 0.4, a=0.6, lo=lo, hb=2)
    _ln(F, H.sm((0.55, -0.72), (0.0, -1.02), (-0.9, -0.68)), w=lw * 0.8, lo=lo + 0.1, hb=2)   # the headband


def _throne_sign(F, H, lo=4.0):
    lw = _lw(H)
    _sh(F, H.cl((-0.5, -1.02), (0.4, -1.02), (0.4, -1.12), (-0.5, -1.12)), OCHRE, 0.5, lo, w=lw * 0.6, hb=2)
    P = np.vstack([H(-0.48, -1.1), H(-0.48, -2.3), H(-0.12, -2.3), H(-0.12, -1.62), H(0.46, -1.62), H(0.46, -1.1)])
    _sh(F, P, LINENW, 0.8, lo, w=lw * 0.9, hb=2)
    _ln(F, np.vstack([H(-0.12, -1.62), H(-0.12, -1.1)]), w=lw * 0.5, a=0.6, lo=lo, hb=2)
    sq = np.vstack([H(-0.4, -1.2), H(-0.4, -1.45), H(-0.2, -1.45), H(-0.2, -1.2), H(-0.4, -1.2)])
    _ln(F, sq, w=lw * 0.45, a=0.7, lo=lo, hb=2)


def _house_sign(F, H, lo=4.0):
    lw = _lw(H)
    P = np.vstack([H(-0.5, -1.08), H(0.48, -1.08), H(0.48, -1.86), H(-0.5, -1.86)])
    _sh(F, P, LINENW, 0.8, lo, w=lw * 0.9, hb=2)
    _ln(F, np.vstack([H(-0.36, -1.08), H(-0.36, -1.3), H(-0.1, -1.3)]), w=lw * 0.5, a=0.6, lo=lo, hb=2)
    B = H.P(np.vstack([[(-0.56, -1.92), (0.54, -1.92)], arc(-0.01, -1.92, 0.55, 0.42, 0, -180, 14)[::-1][::-1]]))
    Bk = H.P(np.vstack([[(-0.56, -1.92)], [(0.54, -1.92)], arc(-0.01, -1.92, 0.55, 0.42, 0, 180, 16)]))
    Bk = H.P(np.vstack([arc(-0.01, -2.3, 0.55, 0.42, 0, 180, 16)]))
    _sh(F, Bk, OCHRE, 0.55, lo, w=lw * 0.9, hb=2)


def _horns_disc(F, H, lo=4.0, cobra=True, big=False):
    """Hathor's cow horns holding the sun disc (on a low modius)"""
    lw = _lw(H)
    _sh(F, np.vstack([H(-0.5, -1.0), H(0.45, -1.0), H(0.4, -1.28), H(-0.45, -1.28)]), OCHRE, 0.5, lo, w=lw * 0.7, hb=2)
    R = 0.72
    _sh(F, H.el(-0.02, -2.05, R, R, 32), OCHRE, 0.7, lo, w=lw, hb=2)
    _sh(F, H.el(-0.02, -2.05, R * 0.45, R * 0.45, 20), UMBERW, 0.18, lo, line=False, occ=False, hb=2)
    for side in (1, -1):
        C = H.sm((0.0 + 0.2 * side, -1.22), (0.95 * side, -1.4), (1.05 * side, -2.3), (0.62 * side, -3.0))
        _sh(F, _band(C, H.r * 0.32, H.r * 0.08), DARK, 0.55, lo + 0.1, w=lw * 0.8, hb=2)
    if cobra:
        _ln(F, H.sm((0.58, -1.3), (0.72, -1.6), (0.65, -1.85), (0.78, -1.95)), w=lw * 1.0, lo=lo + 0.2, hb=2)


def _disc_cobra(F, H, lo=4.0):
    """Ra's great sun disc (ochre, umber core) with the cobra rearing at its front"""
    lw = _lw(H)
    R = 1.22
    c = (-0.15, -0.85 - R)
    _sh(F, H.el(c[0], c[1], R, R, 40), OCHRE, 0.78, lo - 0.1, w=lw * 1.1, hb=2)
    _sh(F, H.el(c[0], c[1], R * 0.5, R * 0.5, 24), UMBERW, 0.22, lo - 0.1, line=False, occ=False, hb=2)
    # cobra: tail along the disc's foot, the body rising at the front, the hood and the small head
    C = H.sm((-0.6, -0.86), (0.3, -0.9), (0.95, -1.05), (1.05, -1.45), (0.98, -1.8))
    _sh(F, _band(C, H.r * 0.16, H.r * 0.3), GOLDW, 0.7, lo, w=lw * 0.7, hb=2)
    hood = H.cl((0.88, -1.62), (1.16, -1.8), (1.14, -2.12), (1.02, -2.22), (0.9, -2.05), (0.86, -1.8))
    _sh(F, hood, GOLDW, 0.75, lo + 0.05, w=lw * 0.8, hb=2)
    _ln(F, H.sm((1.0, -2.22), (1.18, -2.26), (1.22, -2.16)), w=lw * 0.8, lo=lo + 0.05, hb=2)


# ---------------------------------------------------------------------------- animal heads (silhouette first)
HEAD_K = 1.15      # animal heads ~15% larger than a human head


def _eye(F, H, u, v, r=0.13, lo=2.6, light=False):
    lw = _lw(H)
    E = H.cl((u - r * 1.6, v), (u, v - r), (u + r * 1.6, v - r * 0.1), (u, v + r * 0.8))
    if light:
        _sh(F, E, LINENW, 0.85, lo, w=lw * 0.6, hb=1)
    else:
        _ln(F, np.vstack([E, E[:1]]), w=lw * 0.6, lo=lo, hb=1)
    _ink(F, H.el(u + r * 0.25, v - r * 0.1, r * 0.55, r * 0.55, 12), lo=lo + 0.01, hb=1)
    _ln(F, H.sm((u + r * 1.5, v), (u + r * 2.6, v + r * 0.25)), w=lw * 0.5, a=0.8, lo=lo, hb=1)   # the kohl line


def _head_set(F, H, lo=2.5, skin=SIENNA):
    lw = _lw(H)
    for k, a in enumerate((-0.62, -0.12)):                  # far ear, near ear: tall, upright, the tips cut square
        Ep = np.vstack([H(a, -0.5), H(a - 0.02, -1.5), H(a - 0.1, -2.24), H(a + 0.36, -2.3), H(a + 0.26, -1.5),
                        H(a + 0.3, -0.6)])
        _sh(F, Ep, skin, 0.75 if k else 0.5, lo - 0.2 + 0.1 * k, w=lw * 0.9, hb=1)
        if k:
            _ln(F, H.sm((a + 0.12, -0.9), (a + 0.1, -1.6), (a + 0.08, -2.1)), w=lw * 0.4, a=0.5, lo=lo, hb=1)
    P = H.cl((0.25, 0.78), (0.7, 0.52), (1.25, 0.42), (1.7, 0.56), (2.0, 0.78), (2.1, 0.66), (1.96, 0.3), (1.55, -0.05),
             (0.95, -0.35), (0.55, -0.6), (0.05, -0.82), (-0.55, -0.66), (-0.85, -0.1), (-0.65, 0.55))
    _sh(F, P, skin, 0.62, lo, w=lw * 1.05, hb=1)
    _eye(F, H, 0.42, -0.22, 0.13, lo + 0.1)
    _ln(F, H.sm((1.95, 0.66), (1.5, 0.45), (1.05, 0.38)), w=lw * 0.55, a=0.8, lo=lo + 0.1, hb=1)
    _ink(F, H.el(1.98, 0.48, 0.07, 0.07, 10), lo=lo + 0.1, hb=1)


def _head_anubis(F, H, lo=2.5):
    lw = _lw(H)
    for k, off in enumerate(((-0.28, 0.05), (0.0, 0.0))):     # ears: tall, sharp-pointed
        du, dv = off
        Ep = np.vstack([H(-0.52 + du, -0.55 + dv), H(-0.42 + du, -1.4 + dv), H(-0.22 + du, -2.25 + dv),
                        H(0.06 + du, -1.45 + dv), H(0.22 + du, -0.7 + dv)])
        _sh(F, Ep, DARK, 0.7 if k else 0.55, lo - 0.2 + 0.1 * k, w=lw * 0.9, hb=1)
    P = H.cl((0.25, 0.78), (0.75, 0.45), (1.35, 0.36), (1.92, 0.3), (2.1, 0.2), (2.08, 0.04), (1.55, -0.1),
             (0.9, -0.34), (0.5, -0.6), (0.0, -0.8), (-0.6, -0.62), (-0.86, -0.1), (-0.62, 0.58))
    _sh(F, P, DARK, 0.78, lo, w=lw * 1.05, hb=1)
    _eye(F, H, 0.45, -0.2, 0.13, lo + 0.1, light=True)
    _ink(F, H.cl((1.95, 0.0), (2.12, 0.06), (2.1, 0.22), (1.95, 0.22)), lo=lo + 0.1, hb=1)


def _head_falcon(F, H, lo=2.5, col=FALCON):
    lw = _lw(H)
    P = H.cl((0.2, 0.82), (0.6, 0.62), (0.86, 0.36), (1.02, 0.3), (1.2, 0.48), (1.24, 0.62), (1.34, 0.36),
             (1.3, 0.04), (1.08, -0.2), (0.78, -0.32), (0.55, -0.62), (0.0, -0.9), (-0.66, -0.66), (-0.92, -0.05),
             (-0.66, 0.6))
    _sh(F, P, col, 0.6, lo, w=lw * 1.05, hb=1)
    # the beak: cere line and hook, darker
    Bk = H.cl((0.82, -0.28), (1.1, -0.18), (1.3, 0.05), (1.34, 0.36), (1.24, 0.6), (1.18, 0.42), (1.0, 0.3), (0.86, 0.2))
    _sh(F, Bk, DARK, 0.45, lo + 0.05, w=lw * 0.7, occ=False, hb=1)
    _ln(F, H.sm((0.86, 0.18), (1.12, 0.28)), w=lw * 0.5, lo=lo + 0.1, hb=1)
    # big round eye and the falcon's cheek mark (a dark tear below the eye)
    _sh(F, H.el(0.45, -0.2, 0.19, 0.17, 18), LINENW, 0.8, lo + 0.1, w=lw * 0.6, hb=1)
    _ink(F, H.el(0.5, -0.2, 0.1, 0.1, 12), lo=lo + 0.12, hb=1)
    _ink(F, H.cl((0.38, -0.02), (0.5, -0.02), (0.46, 0.4), (0.4, 0.66), (0.3, 0.42)), lo=lo + 0.1, hb=1)


def _head_ibis(F, H, lo=2.5):
    lw = _lw(H)
    C = H.sm((0.5, -0.1), (1.3, 0.12), (2.05, 0.55), (2.6, 1.25), (2.72, 1.5))
    _sh(F, _band(C, H.r * 0.34, H.r * 0.07), DARK, 0.75, lo + 0.05, w=lw * 0.8, hb=1)
    P = H.cl((0.15, 0.78), (0.42, 0.38), (0.62, 0.12), (0.62, -0.25), (0.35, -0.6), (-0.15, -0.72), (-0.6, -0.5),
             (-0.75, 0.0), (-0.55, 0.6))
    _sh(F, P, UMBERW, 0.65, lo, w=lw * 1.05, hb=1)
    _eye(F, H, 0.22, -0.18, 0.11, lo + 0.1, light=True)


def _animal_head(F, sp, X, kind):
    """replace the human head the rig drew by an animal head (with the wig mass behind) and its headgear"""
    F.parts[:] = [p for p in F.parts if not p.get('hb')]
    H = _HF(F.hd, X, HEAD_K, dv=-0.12)
    _wig_tripartite(F, H, lo=1.5, front=False)
    if kind == 'set':
        _head_set(F, H, skin=sp.skin or SIENNA)
    elif kind == 'anubis':
        _head_anubis(F, H)
    elif kind in ('horus', 'ra'):
        _head_falcon(F, H)
        if kind == 'horus':
            _double_crown(F, H, lo=4.0) if sp.crown_eg != 'none' else None
        else:
            _disc_cobra(F, H, lo=4.0)
    elif kind == 'thoth':
        _head_ibis(F, H)
    F.anchors['top'] = tuple(H(0.0, -3.2 if kind in ('horus', 'ra') else -2.3 if kind in ('set', 'anubis') else -1.0)[0])


def _human_headgear(F, sp, X):
    """wig, beard and crown on a human head (the face drawn by the rig)"""
    if sp.wig is not None or not sp.hair:
        F.parts[:] = [p for p in F.parts if not (p.get('hb') == 2)]   # drop the rig's own hair (we draw a wig)
    H = _HF(F.hd, X)
    hg = sp.headgear
    if sp.wig == 'tripartite':
        _wig_tripartite(F, H, lo=3.0)
    elif sp.wig == 'short':
        _wig_short(F, H, lo=3.0)
    elif sp.wig == 'ragged':
        _wig_short(F, H, lo=3.0, ragged=True)
    elif sp.wig == 'sidelock':
        _side_lock(F, H, lo=3.0)
    elif sp.wig == 'loose':
        cast._hair(F, dict(c=H.c, r=H.r, hf=H.hf, H=lambda u, v: tuple(H(u, v)[0])), 'long', col=WIG, lo=3)
    if sp.beard_eg == 'divine':
        _beard_divine(F, H)
    elif sp.beard_eg == 'full':
        cast._beard(F, dict(c=H.c, r=H.r, hf=H.hf, H=lambda u, v: tuple(H(u, v)[0])), 'dark', col=WIG, lo=3)
    if hg == 'atef':
        _white_crown(F, H, atef=True)
    elif hg == 'white':
        _white_crown(F, H)
    elif hg == 'throne':
        _throne_sign(F, H)
    elif hg == 'house':
        _house_sign(F, H)
    elif hg == 'horns':
        _horns_disc(F, H)
    elif hg == 'red':
        _red_crown(F, H)
    elif hg == 'double':
        _double_crown(F, H)
    elif hg == 'feather':
        _feather(F, H)
    elif hg == 'fillet':
        _ln(F, H.sm((0.58, -0.72), (0.0, -1.06), (-0.95, -0.66)), w=_lw(H) * 0.8, lo=4.0, hb=2)
    top = {'atef': -3.3, 'white': -3.2, 'double': -3.25, 'red': -2.8, 'throne': -2.3, 'house': -2.75, 'horns': -3.05,
           'feather': -2.7}.get(hg, -1.1)
    F.anchors['top'] = tuple(H(0.0, top)[0])


# ============================================================================== body dressing
def _kilt(F, sp, X, o):
    """the kilt (shendyt): white linen from the belt to the hem over the rig's skirt, a belt, the pleated front flap"""
    back, front = F.anchors.get('dress_back'), F.anchors.get('dress_front')
    if back is None or front is None:
        return
    wy = -150.0 + o
    b = back[back[:, 1] >= wy - 2]
    fr = front[front[:, 1] >= wy - 6]
    if len(b) < 2 or len(fr) < 2:
        return
    hem = smooth(tuple(b[-1]), tuple((b[-1] + fr[-1]) / 2 + np.array([2, 4])), tuple(fr[-1]))
    P = np.vstack([b, hem, fr[::-1]])
    Xu = lambda Q: X(Q, 'upper')
    col = sp.kilt_col or LINENW
    _sh(F, Xu(P), col, sp.kilt_a or 0.75, 0.6, w=2.4)
    belt = np.vstack([b[:3], fr[:3][::-1]]) if len(b) > 3 and len(fr) > 3 else None
    if belt is not None:
        _sh(F, Xu(belt), OCHRE, 0.55, 0.62, w=1.6, occ=False)
    # the front flap: a diagonal edge from the belt front to the hem, with fine pleats
    p0 = fr[1] + np.array([-4, 0])
    p1 = hem[int(len(hem) * 0.55)]
    _ln(F, Xu(smooth(tuple(p0), tuple((p0 + p1) / 2 + np.array([4, 0])), tuple(p1))), w=1.5, a=0.9, lo=0.65)
    for k in range(4):
        t = (k + 1) / 5
        q0 = p0 + (fr[-1] - p0) * t * 0.2 + np.array([-2, 4 + 6 * k])
        q1 = p1 + (fr[-1] - p1) * t
        _ln(F, Xu(seg(q0, q1)), w=0.9, a=0.4, lo=0.65)


def _sheath_details(F, sp, X, o):
    """the sheath dress: a ruled hem line and a sash at the waist, ending in two short ties"""
    back, front = F.anchors.get('dress_back'), F.anchors.get('dress_front')
    if back is None or front is None:
        return
    Xu = lambda Q: X(Q, 'upper')
    wy = -156.0 + o
    kb = int(np.argmin(np.abs(back[:, 1] - wy)))
    kf = int(np.argmin(np.abs(front[:, 1] - wy)))
    a, b = back[kb], front[kf]
    _ln(F, Xu(smooth(tuple(a), tuple((a + b) / 2 + np.array([0, 3])), tuple(b))), w=1.6, a=0.85, lo=0.6)
    if sp.legs is None and sp.seat is None:
        for d in (0, 5):
            _ln(F, Xu(smooth(tuple(b + [-4 - d, 2]), tuple(b + [-2 - d, 26]), tuple(b + [-6 - d * 1.2, 48]))), w=1.3,
                a=0.75, lo=0.6)


def _collar(F, X, o, lo=1.8, big=1.0, sc=1.0):
    """the broad collar (wesekh) over the shoulders and chest, three bands"""
    def pts(r):
        return smooth((-10, -208 + o), (-8, -198 + o + 3 * r), (4, -190 + o + 8 * r), (18, -190 + o + 8 * r),
                      (27, -198 + o + 2 * r), (27, -206 + o))
    inner = smooth((-3, -213 + o), (6, -207 + o), (16, -208 + o), (22, -212 + o))
    outer = pts(1.0 * big)
    P = np.vstack([outer, inner[::-1]])
    _sh(F, X(P, 'upper'), COLLAR, 0.62, lo, w=1.8)
    for r in (0.35, 0.68):
        _ln(F, X(pts(r * big), 'upper'), w=1.0, a=0.6, lo=lo)
    for k in range(7):                                          # bead drops along the lower edge
        q = outer[int((k + 0.5) / 7 * (len(outer) - 1))]
        _ln(F, X(seg(q + [0, -4], q + [0, 0]), 'upper'), w=0.9, a=0.5, lo=lo)


def _tail_set(F, X, o):
    """Set's forked upright tail, from the back of the belt"""
    C = smooth((-12, -136 + o), (-26, -146 + o), (-32, -170 + o), (-32, -196 + o))
    _sh(F, X(_band(C, 6, 4.5), 'upper'), SIENNA, 0.7, -0.6, w=1.6)
    for d in (-1, 1):
        _sh(F, X(_band(smooth((-32, -194 + o), (-32 + 4 * d, -203 + o), (-32 + 7 * d, -208 + o)), 4.5, 2), 'upper'),
            SIENNA, 0.7, -0.6, w=1.4)


def _barefoot(F, skin):
    for p in F.parts:
        if p['k'] == 'w' and tuple(p['col']) == tuple(cast.SHOE):
            p['col'] = skin
            p['a'] = min(p['a'], 0.45)


# ============================================================================== seats, props drawn under figures
def _block_seat(F, sy=-84.0, back=True, lo=-3.0, x0=-34.0, x1=30.0, footrest=True):
    """the Egyptian block throne: a cube seat with a low back, the feather-pattern panel at the lower back,
    a reed footrest; drawn FIRST (behind the sitter)"""
    P = np.array([(x0, 0), (x0, sy), (x1, sy), (x1, 0)])
    _sh(F, P, LINENW, 0.6, lo, w=2.4)
    _sh(F, np.array([(x0, sy), (x1, sy), (x1, sy + 6), (x0, sy + 6)]), WOODE, 0.4, lo, w=1.2, occ=False)
    if back:
        Bk = np.array([(x0 - 2, sy + 2), (x0 - 2, sy - 40), (x0 + 9, sy - 40), (x0 + 9, sy + 2)])
        _sh(F, Bk, LINENW, 0.55, lo - 0.1, w=2.2)
    pn = np.array([(x0 + 6, -8), (x0 + 6, sy * 0.55), (x0 + 30, sy * 0.55), (x0 + 30, -8)])
    _ln(F, np.vstack([pn, pn[:1]]), w=1.2, a=0.7, lo=lo)
    for k in range(4):
        y = -10 + (sy * 0.55 + 10) * (k + 0.5) / 4
        _ln(F, seg((x0 + 8, y), (x0 + 28, y)), w=0.9, a=0.45, lo=lo)
    if footrest:
        _sh(F, np.array([(x1 - 2, 0), (x1 - 2, -7), (x1 + 66, -7), (x1 + 66, 0)]), WOODE, 0.35, lo, w=1.6)


def _plinth(F, lo=-3.0, w=110.0, h=16.0, x0=-46.0):
    P = np.array([(x0, h), (x0 + 6, 0), (x0 + w - 6, 0), (x0 + w, h)])
    _sh(F, P, LINENW, 0.55, lo, w=2.2)


def _couch(F, sy=-44.0, x0=-80.0, x1=150.0, lo=-3.0):
    """a banquet couch (bed with animal legs and a headrest), top at sy"""
    _sh(F, np.array([(x0, sy), (x1, sy), (x1, sy + 9), (x0, sy + 9)]), WOODE, 0.5, lo, w=2.2)
    M = smooth((x0, sy), (x0 + 6, sy - 10), (x1 - 4, sy - 10), (x1, sy))
    _sh(F, np.vstack([M, [(x1, sy), (x0, sy)]]), LINENW, 0.6, lo, w=1.8)
    cu = _closed((x0 - 2, sy - 8), (x0 - 6, sy - 26), (x0 + 12, sy - 34), (x0 + 34, sy - 22), (x0 + 30, sy - 8))
    _sh(F, cu, OCHRE, 0.45, lo + 0.1, w=1.8)
    for x in (x0 + 8, x1 - 14):            # lion legs with paws
        L = smooth((x, sy + 9), (x - 3, sy * 0.55), (x + 3, sy * 0.25), (x - 1, -6))
        _sh(F, _band(L, 11, 8), WOODE, 0.5, lo, w=1.8)
        _sh(F, _closed((x - 6, 0), (x - 6, -7), (x + 9, -7), (x + 11, 0)), WOODE, 0.5, lo, w=1.6)


def _bier_shape(F, top=-64.0, x0=-170.0, x1=150.0, lo=-3.0):
    """the lion bed: a slab on lion legs, the lion's head at the head end (-x), the tail curling at the foot end"""
    _sh(F, np.array([(x0, top), (x1, top), (x1, top + 12), (x0, top + 12)]), WOODE, 0.5, lo, w=2.4)
    _ln(F, seg((x0 + 4, top + 5), (x1 - 4, top + 5)), w=0.9, a=0.5, lo=lo)
    for x, d in ((x0 + 22, 1), (x1 - 26, -1)):
        L = smooth((x, top + 12), (x - 6 * d, top * 0.6), (x + 4 * d, top * 0.3), (x, -8))
        _sh(F, _band(L, 16, 10), WOODE, 0.5, lo, w=2.0)
        _sh(F, _closed((x - 9, 0), (x - 8, -9), (x + 12, -9), (x + 15, 0)), WOODE, 0.5, lo, w=1.8)
    Hd = _closed((x0 + 18, top + 2), (x0 + 16, top - 28), (x0 + 8, top - 44), (x0 + 2, top - 58), (x0 - 4, top - 48),
                 (x0 - 18, top - 48), (x0 - 30, top - 40), (x0 - 34, top - 28), (x0 - 24, top - 20), (x0 - 12, top - 16),
                 (x0 - 6, top + 2))
    _sh(F, Hd, WOODE, 0.55, lo + 0.1, w=2.2)
    _ln(F, smooth((x0 + 6, top - 42), (x0 + 2, top - 26), (x0 + 6, top - 6)), w=1.3, a=0.7, lo=lo + 0.1)   # mane
    _ln(F, smooth((x0 + 12, top - 36), (x0 + 9, top - 20), (x0 + 12, top - 4)), w=1.1, a=0.5, lo=lo + 0.1)
    _ink(F, ellpoly(x0 - 16, top - 38, 2.6, 2.2, 10), lo=lo + 0.15)
    _ln(F, smooth((x0 - 33, top - 28), (x0 - 22, top - 26)), w=1.1, a=0.8, lo=lo + 0.15)
    _ln(F, smooth((x1, top + 2), (x1 + 18, top - 8), (x1 + 24, top - 30), (x1 + 14, top - 36)), w=2.2, lo=lo)


def _papyrus_clump(F, lo=-3.0, w=70.0, h=48.0):
    """a clump of papyrus: a bundle of stems bent into a low seat, umbels at the sides"""
    top = -h
    P = _closed((-w / 2, 0), (-w / 2 - 4, top * 0.6), (-w / 2 + 6, top), (w / 2 - 6, top), (w / 2 + 4, top * 0.6),
                (w / 2, 0))
    _sh(F, P, OLIVE, 0.45, lo, w=2.0)
    for k in range(6):
        x = -w / 2 + 8 + (w - 16) * k / 5
        _ln(F, smooth((x, 0), (x + 2, top * 0.5), (x - 1, top + 2)), w=1.0, a=0.55, lo=lo)
    _ln(F, smooth((-w / 2 + 2, top * 0.45), (0, top * 0.38), (w / 2 - 2, top * 0.45)), w=1.4, a=0.8, lo=lo)
    for d in (-1, 1):
        for j in range(2):
            b = (d * (w / 2 + 6 + 10 * j), -8)
            tip = (d * (w / 2 + 24 + 14 * j), -h - 40 - 26 * j)
            _ln(F, smooth(b, ((b[0] + tip[0]) / 2, (b[1] + tip[1]) / 2), tip), w=1.4, lo=lo - 0.1)
            U = _closed((tip[0], tip[1] + 4), (tip[0] - 16, tip[1] - 14), (tip[0], tip[1] - 20), (tip[0] + 16, tip[1] - 14))
            _sh(F, U, OLIVE, 0.5, lo - 0.1, w=1.4)


# ============================================================================== held things
def _crook(F, grip, lo=6.8, L=70.0, ang=-1.9):
    """the crook: a short shaft from the fist up past the shoulder, the hook curling forward at the top"""
    g = np.asarray(grip, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    top = g + d * L
    bot = g - d * 14
    _sh(F, _band(np.vstack([bot, top]), 5, 4.5), GOLDW, 0.6, lo, w=1.5)
    n = np.array([-d[1], d[0]]) * (1 if d[0] < 0 else -1)
    hook = smooth(tuple(top), tuple(top + d * 9 + n * 2), tuple(top + d * 11 + n * 12), tuple(top + d * 2 + n * 15))
    _sh(F, _band(hook, 4.5, 4), GOLDW, 0.6, lo, w=1.5)
    for k in range(3):
        q = g + d * (L * (0.25 + 0.22 * k))
        _ln(F, seg(q - n * 2.5, q + n * 2.5), w=0.9, a=0.6, lo=lo)


def _flail(F, grip, lo=6.6, L=40.0, ang=-2.4):
    """the flail: a handle from the fist up and back, three beaded strands hanging from its top"""
    g = np.asarray(grip, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    top = g + d * L
    _sh(F, _band(np.vstack([g - d * 8, top]), 4.5, 4), GOLDW, 0.6, lo, w=1.4)
    for k in range(3):
        a = top + np.array([-2.0 - 3 * k, 0])
        C = smooth(tuple(a), tuple(a + [-4 - k * 2, 14]), tuple(a + [-2 - k * 3, 30]))
        _ln(F, C, w=2.2, lo=lo - 0.05)
        for j in range(3):
            q = C[int((j + 0.5) / 3 * (len(C) - 1))]
            _ln(F, seg(q + [-2, 0], q + [2, 0]), w=1.0, a=0.7, lo=lo - 0.05)


def _was(F, grip, lo=6.6, top=-268.0, bottom=0.0):
    """the was-sceptre: a straight staff, the forked foot, the slanted animal-head top"""
    g = np.asarray(grip, float)
    x = g[0] + 2
    _sh(F, _band(np.array([(x, bottom - 6), (x, top)]), 4, 4), GOLDW, 0.55, lo, w=1.4)
    _ln(F, poly((x - 6, bottom), (x, bottom - 8), (x + 6, bottom)), w=1.6, lo=lo)
    _sh(F, _closed((x - 2, top + 2), (x + 3, top - 8), (x + 16, top - 12), (x + 15, top - 6), (x + 2, top + 8)),
        GOLDW, 0.6, lo, w=1.5)


def _ankh(F, grip, lo=6.9, sc=1.0):
    g = np.asarray(grip, float) + np.array([0, 6]) * sc
    _ln(F, seg(g, g + np.array([0, 26]) * sc), w=2.4 * sc ** 0.5, lo=lo)
    _ln(F, seg(g + np.array([-8, 6]) * sc, g + np.array([8, 6]) * sc), w=2.4 * sc ** 0.5, lo=lo)
    _ln(F, ell(g[0], g[1] - 7 * sc, 5 * sc, 7 * sc), w=2.2 * sc ** 0.5, lo=lo)


def _palette(F, gn, gf, lo=6.6):
    """Thoth's scribe palette held in the far hand, the reed pen in the near hand"""
    c = np.asarray(gf, float)
    P = np.array([c + [-6, -5], c + [44, -9], c + [45, -2], c + [-5, 2]])
    _sh(F, P, LINENW, 0.6, lo, w=1.6)
    for k in range(2):
        _ink(F, ellpoly(c[0] + 34 + 5 * k, c[1] - 5.5, 1.8, 1.4, 8), lo=lo)
    g = np.asarray(gn, float)
    _ln(F, seg(g + [-10, 10], g + [12, -12]), w=1.5, lo=lo + 0.6)


def _cup(F, grip, lo=6.7, sc=1.0):
    g = np.asarray(grip, float)
    P = _closed((g[0] - 8 * sc, g[1] - 14 * sc), (g[0] + 9 * sc, g[1] - 14 * sc), (g[0] + 5 * sc, g[1] - 2 * sc),
                (g[0] + 2, g[1] + 6 * sc), (g[0] - 3, g[1] + 6 * sc), (g[0] - 5 * sc, g[1] - 2 * sc))
    _sh(F, P, OCHRE, 0.55, lo, w=1.6)


def _stick(F, grip, lo=6.6):
    g = np.asarray(grip, float)
    _ln(F, smooth((g[0] - 2, g[1] - 14), tuple(g), (g[0] + 10, 0)), w=2.6, lo=lo)


def _harpoon(F, grip, lo=6.8, ang=-0.35, L=150.0, back=60.0):
    g = np.asarray(grip, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    tip = g + d * L
    _ln(F, seg(g - d * back, tip), w=2.4, lo=lo)
    n = np.array([-d[1], d[0]])
    _ln(F, poly(tip - d * 12 + n * 5, tip, tip - d * 12 - n * 5), w=1.8, lo=lo)
    _ln(F, smooth(tuple(g - d * back), tuple(g - d * back + [-14, 30]), tuple(g - d * back + [4, 70])), w=1.0, a=0.7,
        lo=lo - 0.2)


def _rope_wrists(F, a, b, lo=6.9):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = (a + b) / 2
    for k in range(3):
        _ln(F, ell(m[0] + 3 * k - 3, m[1], 7, 9), w=1.3, a=0.9, lo=lo)
    _ln(F, smooth(tuple(m + [0, 8]), tuple(m + [-10, 40]), tuple(m + [-30, 70])), w=1.3, a=0.9, lo=lo)


# ============================================================================== the rig wrappers
GOD_BASE = dict(dress='short', hem=-94.0, head='man', hair=None, male=True, sleeve='bare', k=1.04, gx=1.04,
                expr='calm', wraps=False, shoe=True, seed=301)
GODDESS_BASE = dict(dress='long', head='woman', hair=None, sleeve='bare', k=1.0, gx=0.96, expr='calm', wraps=False,
                    shoe=True, seed=331)


def _o(sp):
    return (sp.dy or 0.0) + (sp.seat_dy or 0.0)


def _eg_extra(kind):
    """the Spec.extra hook: Egyptian dress and head over the film 2 rig body"""
    def extra(F, X):
        sp = F._sp
        o = _o(sp)
        skin = sp.skin or SKIN_M
        if sp.dress == 'short':
            _kilt(F, sp, X, o)
        elif sp.sheath:
            _sheath_details(F, sp, X, o)
        if sp.collar_eg:
            _collar(F, X, o)
        if sp.animal:
            _animal_head(F, sp, X, sp.animal)
        else:
            _human_headgear(F, sp, X)
        if sp.animal == 'set' and sp.tail is not False:
            _tail_set(F, X, o)
        if sp.block_seat is not None:
            F.parts[:] = [p for p in F.parts if p['lo'] != -3]
            _block_seat(F, sy=sp.block_seat, back=sp.seat_back is not False)
            F.anchors['seat'] = (0.0, sp.block_seat)
        if sp.under:
            sp.under(F)
        _barefoot(F, skin if not sp.sheath_legs else LINENW)
        for fn in (sp.extras or ()):
            fn(F, X)
    return extra


def _build_eg(sp, post=None, rest=0.0):
    """_rig with the Egyptian extra hook; the Fig remembers its Spec"""
    sp['extra'] = _eg_extra(sp.animal)
    F = _rig_with_spec(sp)
    return _post(F, post, rest, sp.k or 1.0, sp.fall_dx or 0.0)




def _rig_with_spec(sp):
    ex = sp['extra']

    def wrapped(F, X):
        F._sp = sp
        ex(F, X)
    sp['extra'] = wrapped
    return _rig(sp)


def _seated_legs(sp, sy=-84.0, knee_dx=0.0):
    L = _legs_seated(None, sy=sy, gx=sp.gx or 1.0, knee_dx=knee_dx)
    L['seat'] = None
    return L


def _common_pose(sp, p, t=1.0, stride=0.0, lift=(0.0, 0.0)):
    """poses shared by the god and the goddess rigs (Spec updates); returns the post tag or raises KeyError"""
    tt = max(0.0, min(1.0, t))
    if p == 'stand':
        sp.update(arm_n=_A((20, -114)), arm_f=_A((0, -116)))
    elif p in ('walk', 'stride'):
        if p == 'stride' and not stride:
            stride, lift = 0.6, (0.0, 4.0)
        sp.update(stride=stride, lift=lift)
        sw = -stride
        sp.update(arm_n=_A((14 + 24 * sw, -116)), arm_f=_A((4 - 22 * sw, -116)))
    elif p in ('teach', 'speak'):
        sp.update(arm_n=_A((82, -160), 'open', wrist=-0.35), arm_f=_A((2, -118)), expr='speak')
    elif p == 'argue':
        ph = math.sin(TAU * tt)
        sp.update(arm_n=_A((84 + 6 * ph, -156 - 26 * ph), 'open', wrist=-0.3 - 0.2 * ph), arm_f=_A((8, -120)),
                  lean=0.03 + 0.02 * ph, expr='speak', stride=0.25)
    elif p == 'point':
        sp.update(arm_n=_A((96, -196), 'point'), arm_f=_A((2, -118)))
    elif p == 'look_down':
        sp.update(arm_n=_A((20, -114)), arm_f=_A((0, -116)), tilt=0.3, expr='down')
    elif p in ('seated', 'turn', 'lean_read'):
        sp.update(legs=_seated_legs(sp), dy=28.0, arm_n=_A((44, -96), wrist=0.3), arm_f=_A((36, -92)), block_seat=-84.0)
        if p == 'turn':
            sp.update(hf=-1, tilt=0.05)
        if p == 'lean_read':
            sp.update(bow=0.26, tilt=0.22, expr='down', arm_n=_A((62, -118), 'open', wrist=0.2))
    elif p == 'enthroned':
        sp.update(legs=_seated_legs(sp), dy=28.0, block_seat=-84.0, arm_n=_A((34, -142), 'grip'),
                  arm_f=_A((28, -150), 'grip'))
    elif p == 'kneel':
        sp.update(legs=_legs_kneel(sp.gx or 1.0), dy=56.0, bow=0.12, tilt=0.12, arm_n=_A((74, -86), 'open', wrist=0.3),
                  arm_f=_A((62, -82), 'open'))   # fix (build 1, shot 122): hands lower and out, elbows ~140 deg
    elif p == 'bend':
        sp.update(stride=0.35, lift=(0, 0), bow=0.2 + 0.45 * tt, tilt=0.2 + 0.15 * tt,
                  arm_n=_A((70 + 10 * tt, -126 + 30 * tt), 'open', wrist=0.4), arm_f=_A((56 + 8 * tt, -120 + 28 * tt), 'open'),
                  expr='down')
    elif p == 'rise':
        if tt < 0.5:
            k = tt / 0.5
            sp.update(legs=_seated_legs(sp), dy=28.0, block_seat=-84.0, bow=0.35 * k, tilt=0.1 * k,
                      arm_n=_A((50, -96), 'open', wrist=0.3), arm_f=_A((40, -92)))
        else:
            sp.update(stride=0.3 * (1 - (tt - 0.5) * 2), bow=0.2 * (1 - (tt - 0.5) * 2), arm_n=_A((26, -118)),
                      arm_f=_A((6, -118)), extras=[lambda F, X: _block_seat(F, -84.0, x0=-92.0, x1=-28.0, footrest=False)])
    elif p == 'lie':
        sp.update(arm_n=_A(ARMS_AT_SIDES[0], 'relaxed', wrist=0.0), arm_f=_A(ARMS_AT_SIDES[1], 'relaxed', wrist=0.0),
                  expr='closed')
        return 'lie'
    else:
        raise KeyError(p)
    return None


def _finish(sp, kw, expr):
    if expr:
        sp['expr'] = expr
    ex = list(sp.extras or ())
    ex += list(kw.pop('extras', ()))
    sp.update(kw)
    sp['extras'] = ex


# ---------------------------------------------------------------------------------------------- F1 Osiris
def osiris(pose='stand', skin='plain', crook=True, t=1.0, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """F1 Osiris, the living king (see the module docstring for poses)"""
    sk_ = OSIRISW if skin == 'dark' else SKIN_M
    sp = Spec(GOD_BASE, col=sk_, col_a=0.45 if skin != 'dark' else 0.9, skin=sk_, trousers=sk_, k=1.1, gx=1.06,
              headgear='atef', beard_eg='divine', collar_eg=True, seed=311)
    post = None
    tt = max(0.0, min(1.0, t))
    ex = []
    if pose == 'enthroned':
        _common_pose(sp, 'enthroned')
        if crook:
            ex.append(lambda F, X: (_crook(F, F.anchors['hand_n'], ang=-1.62, L=58.0), _flail(F, F.anchors['hand_f'], ang=-2.5, L=34.0)))
    elif pose == 'recline':
        legs = dict(n=((2, -60), (62, -62), (124, -52)), toe_n=0.3, f=((-4, -62), (58, -70), (118, -58)), toe_f=0.3,
                    back=[(-17, -66), (-19, -50)], front=[(26, -72), (48, -74), (60, -56)], hem_mid=(20, -46))
        sp.update(legs=legs, dy=90.0, bow=-0.28, tilt=0.12, arm_n=_A((54, -110), 'grip', wrist=-0.3),
                  arm_f=_A((-40, -84), 'open'), under=lambda F: _couch(F, sy=-44.0))
        ex.append(lambda F, X: _cup(F, F.anchors['hand_n']))
    elif pose == 'lower':
        A = dict(n=((4, -122), (56, -150), (64, -56)), toe_n=-0.05, f=((-2, -122), (-4, -68), (-14, -12)),
                 back=[(-17, -124), (-22, -78)], front=[(26, -130), (40, -108), (52, -98)], hem_mid=(6, -76))
        B = dict(n=((2, -40), (60, -46), (118, -20)), toe_n=0.2, f=((-4, -42), (56, -54), (112, -24)),
                 back=[(-17, -46), (-19, -30)], front=[(26, -52), (48, -54), (60, -36)], hem_mid=(20, -26))
        sp.update(legs=_lerp(A, B, tt), dy=110.0 * tt, bow=0.25 - 0.15 * tt, tilt=0.15,
                  arm_n=_A((60 - 6 * tt, -110 + 60 * tt), 'grip'), arm_f=_A((50, -100 + 56 * tt), 'grip'), expr='calm')
    else:
        post = _common_pose(sp, pose, t, stride, lift)
    _finish(sp, dict(kw, extras=ex + list(kw.get('extras', ()))), expr)
    return _build_eg(sp, post, rest=kw.get('rest', 0.0))


POSES = {'osiris': 'stand teach walk stride enthroned recline lower lie look_down kneel seated'.split()}


# ---------------------------------------------------------------------------------------------- F2 Osiris dead
def _mummy_fig(pose='stand', crook=True, expr='calm', seated=False):
    """the mummiform Osiris standing (feet at y=0) or seated (on y=0 ground, seat drawn by the caller)"""
    F = Fig()
    F.anchors = {}
    o = 44.0 if seated else 0.0
    if not seated:
        front = [(14, -212), (31, -202), (43, -182), (44, -158), (36, -128), (30, -98), (26, -62), (22, -24), (36, -10),
                 (38, 0)]
        back = [(-14, 0), (-16, -40), (-18, -92), (-22, -130), (-27, -176), (-22, -200), (-8, -214)]
    else:
        front = [(14, -212 + o), (31, -202 + o), (43, -182 + o), (44, -160 + o), (38, -110), (62, -108), (72, -94),
                 (66, -50), (64, -16), (78, -8), (80, 0)]
        back = [(40, 0), (42, -44), (38, -80), (-22, -84), (-26, -130), (-27, -176 + o), (-22, -200 + o), (-8, -214 + o)]
    body = np.vstack([smooth(*front), smooth(*back)])
    _sh(F, body, LINENW, 0.62, 0.0, w=2.8)
    # bandage lines (a few soft diagonals) and the bound feet
    for k in range(6 if not seated else 3):
        y = -150 + 22 * k
        if seated:
            y = -150 + o + 20 * k
        _ln(F, smooth((-16, y + 4), (6, y - 2), (28, y - 8)), w=1.0, a=0.35, lo=0.1)
    if seated:
        for k in range(3):
            x = 46 + 8 * k
            _ln(F, smooth((x - 30, -100), (x, -96), (x + 18, -94)), w=1.0, a=0.35, lo=0.1)
    # the collar and the crossed fists with crook and flail
    X = lambda P, g: np.asarray(P, float)
    _collar(F, X, o, lo=1.0)
    fn = np.array([42.0, -162 + o])
    ff = np.array([36.0, -173 + o])
    _ln(F, smooth((2, -156 + o), (22, -160 + o), (36, -162 + o)), w=1.3, a=0.6, lo=1.1)
    _ln(F, smooth((-2, -168 + o), (16, -172 + o), (30, -173 + o)), w=1.3, a=0.6, lo=1.1)
    if crook:
        _flail(F, ff + [0, -2], lo=1.2, L=42, ang=-2.3)
    for c in (ff, fn):
        _sh(F, ellpoly(c[0], c[1], 9, 7.5, 16), OSIRISW, 0.9, 1.3, w=1.7)
    if crook:
        _crook(F, fn + [0, -1], lo=1.4, L=66, ang=-1.45)
    F.anchors['hand_n'] = tuple(fn)
    F.anchors['hand_f'] = tuple(ff)
    # the head (the rig's profile face, OSIRISW), beard, atef crown
    hc = HEAD_C + np.array([0, o])
    _ln(F, smooth((hc[0] - 10, hc[1] + 20), (hc[0] - 12, hc[1] + 34)), w=2.0, lo=2)
    _sh(F, np.array([(hc[0] - 12, hc[1] + 34), (hc[0] - 10, hc[1] + 18), (hc[0] + 8, hc[1] + 16), (hc[0] + 10, hc[1] + 32)]),
        OSIRISW, 0.85, 2, line=False)
    n0 = len(F.parts)
    hd = cast._head(F, hc[0], hc[1], HEAD_R, 1, 'man', expr, lo=2, g='ground', skin=OSIRISW)
    for p in F.parts[n0:]:
        p['hb'] = 1
        if p['k'] == 'w':
            p['a'] = max(p['a'], 0.8)
    H = _HF(hd)
    _beard_divine(F, H)
    _white_crown(F, H, atef=True)
    F.hd = hd
    F.anchors['head'] = tuple(hc)
    F.anchors['top'] = tuple(H(0.0, -3.3)[0])
    return F


def osiris_dead(pose='stand', crook=True, plinth=True, t=1.0, expr=None, **kw):
    """F2 Osiris, lord of the dead: mummiform (see the module docstring). Ground point = foot of the plinth /
    throne / bier. Anchors: head, top, hand_n, hand_f, seat (enthroned), bier (the bier top centre)."""
    expr = expr or ('closed' if pose in ('bier', 'lie') else 'calm')
    tt = max(0.0, min(1.0, t))
    if pose == 'stand':
        F = _mummy_fig('stand', crook, expr)
        if plinth:
            _fig_xform(F, lambda P: P - np.array([0.0, 16.0]))
            G = Fig()
            _plinth(G, lo=-3.0, h=16.0)
            _shift_ground(G, 16.0)
            F.parts = G.parts + F.parts
        return F
    if pose == 'enthroned':
        F = _mummy_fig('enthroned', crook, expr, seated=True)
        G = Fig()
        _block_seat(G, sy=-84.0, x0=-40.0, x1=34.0)
        F.parts = G.parts + F.parts
        F.anchors['seat'] = (0.0, -84.0)
        return F
    if pose in ('bier', 'wake', 'lie'):
        F = _mummy_fig('stand', crook and pose != 'wake', expr if pose != 'wake' else ('calm' if tt > 0.4 else 'closed'))
        top = -64.0 if pose != 'lie' else 0.0
        F.anchors["shoulder"] = (2.0, -196.0)
        if pose == 'wake':
            ang = 0.55 * tt
            _fig_xform(F, lambda P: figs._bend(P, -118.0, ang, np.array([0.0, -118.0])))
        _fig_xform(F, lambda P: rot(P, (0, 0), -math.pi / 2))
        # move: the hip (was (0, -120)) over x=0, the lowest body point on the bier top
        hip = rot(np.array([[0.0, -120.0]]), (0, 0), -math.pi / 2)[0]
        _fig_xform(F, lambda P: P - np.array([hip[0], 0.0]))
        low = max(float(np.max(p['P'][:, 1])) for p in F.parts if p['k'] == 'f')
        _fig_xform(F, lambda P: P + np.array([0.0, top - low]))
        if pose == 'wake' and tt > 0.05:
            # the near arm, wrapped, propping him: shoulder > elbow on the bier > forearm along it
            Sh = np.array(F.anchors['shoulder'])
            E = np.array([Sh[0] + 4, top - 7])
            Wr = E + np.array([-46.0, -1])
            A, B, Pl = _limb_outline([tuple(Sh), tuple((Sh + E) / 2), tuple(E), tuple((E + Wr) / 2), tuple(Wr)],
                                     [22, 19, 17, 15, 13])
            _sh(F, Pl, LINENW, 0.6, 1.5, w=2.2)
            _sh(F, ellpoly(Wr[0] - 6, Wr[1] - 1, 9, 6, 14), OSIRISW, 0.85, 1.6, w=1.6)
        if pose != 'lie':
            G = Fig()
            _bier_shape(G, top=top)
            F.parts = G.parts + F.parts
            F.anchors['bier'] = (0.0, top)
        return F
    raise KeyError(pose)


def _shift_ground(F, dy):
    for p in F.parts:
        p['P'] = p['P'] + np.array([0.0, -dy])


def osiris_bust(expr='calm', crook=True):
    """F2 as a bust: head, crown and the crossed fists, about 650 px tall at s=1, bottom edge at y=0, facing +x"""
    F = _mummy_fig('stand', crook, expr)
    cut_y = -122.0
    G = Fig()
    G.anchors = {}
    for p in F.parts:
        P = p['P']
        if p['k'] == 's':
            for Q in clip_below(P, cut_y):
                G.parts.append(dict(p, P=Q))
        else:
            Q = clip_poly_below(P, cut_y)
            if Q is not None and len(Q) > 2:
                G.parts.append(dict(p, P=Q))
    k = 650.0 / (340.0 - 122.0)
    for p in G.parts:
        p['P'] = (p['P'] - np.array([0.0, cut_y])) * k
    G.anchors = {n: tuple((np.array(v) - [0.0, cut_y]) * k) for n, v in F.anchors.items()}
    return G


POSES['osiris_dead'] = 'stand enthroned bier wake lie'.split()


# ---------------------------------------------------------------------------------------------- F3 goddess
GODDESSES = {
    'isis':     dict(headgear='throne', wig='tripartite', col=LINENW, col_a=0.5),
    'nephthys': dict(headgear='house', wig='tripartite', col=(214, 196, 160), col_a=0.5),
    'hathor':   dict(headgear='horns', wig='tripartite', col=(220, 198, 150), col_a=0.5),
    'neith':    dict(headgear='red', wig='tripartite', col=(222, 208, 176), col_a=0.5),
    'byblos':   dict(headgear=None, wig='loose', col=(196, 176, 150), col_a=0.5, himation='wrap', col2=WINE, col2_a=0.6,
                     sheath=False, collar_eg=False),
    'plain':    dict(headgear=None, wig='tripartite', col=LINENW, col_a=0.45),
}


def goddess(pose='stand', as_='isis', dress='plain', t=1.0, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """F3 the goddess rig (see the module docstring for dressings and poses)"""
    base = dict(GODDESS_BASE, skin=SKIN_W, sheath=True, collar_eg=True, trousers=LINENW, sheath_legs=True,
                seed=331 + len(as_))
    base.update(GODDESSES[as_])
    if dress == 'mourning':
        base.update(headgear=None, wig='ragged', col=(206, 196, 176))
    elif dress == 'old':
        base.update(headgear=None, wig=None, hair='veiled', hair_col=(168, 150, 128), head='old', himation='cloak', col2=(150, 128, 102), col2_a=0.6, veil='hood',
                    veil_col=(150, 128, 102), veil_a=0.6, collar_eg=False, bow=0.2, tilt=0.12, sleeve='cloak',
                    col=(196, 180, 150), sheath=False)
    elif dress == 'girl':
        base.update(headgear='fillet', wig='short', head='youth', k=0.8, gx=0.9, collar_eg=False)
    sp = Spec(base)
    post = None
    tt = max(0.0, min(1.0, t))
    ex = []
    p = pose
    if p == 'mourn':
        sp.update(arm_n=_A((40, -222), 'open', aim=(52, -238)), arm_f=_A((4, -118)), tilt=0.3, bow=0.1, expr='grief')
    elif p == 'kneel_mourn':
        sp.update(legs=_legs_kneel(sp.gx or 1.0), dy=56.0, bow=0.1, tilt=0.3, expr='grief',
                  arm_n=_A((40, -172), 'open', aim=(52, -186)), arm_f=_A((48, -84), 'open', wrist=0.3))
    elif p == 'nurse':
        _common_pose(sp, 'seated')
        sp.update(arm_n=_A((40, -128), 'cup'), arm_f=_A((30, -150), 'cup'), tilt=0.2, expr='down')
        ex.append(lambda F, X: _infant(F, (F.anchors['hand_n'][0] - 2, F.anchors['hand_n'][1] - 18), ang=-0.5, sc=1.0,
                                       lo=6.2, head_fwd=-1))
    elif p == 'hold_child':
        # film 3 ch3 fix (Gemini, build 3): the baby carried low in front on long, nearly straight arms, the forearms
        # sloping down from low elbows (the level forearm at the chest read as a square L); the bundle lies across the
        # forearms, its head raised toward the body
        sp.update(arm_n=_A((44, -120), 'cup'), arm_f=_A((40, -126), 'cup'), tilt=0.16, expr='calm')
        ex.append(lambda F, X: _infant(F, (F.anchors['hand_n'][0] - 12, F.anchors['hand_n'][1] - 12), ang=0.32, sc=1.0,
                                       lo=6.2, head_fwd=-1))
    elif p == 'arm_out':
        sp.update(arm_n=_A((96, -150), 'open', wrist=0.25), arm_f=_A((10, -124)), bow=0.08, tilt=0.18, expr='down')
    elif p == 'harpoon':
        sp.update(stride=0.7, lift=(0, 4), lean=-0.04, arm_n=_A((-14, -254), 'grip'), arm_f=_A((70, -178), 'open'),
                  expr='stern')
        ex.append(lambda F, X: _harpoon(F, F.anchors['hand_n'], ang=-0.18, L=130, back=40))
    elif p == 'paddle':
        ph = TAU * tt
        cx, cy = 46 + 30 * math.cos(ph), -112 + 18 * math.sin(ph)
        sp.update(legs=_legs_kneel(sp.gx or 1.0), dy=56.0, bow=0.12 + 0.08 * math.cos(ph), tilt=0.1,
                  arm_n=_A((cx + 10, cy + 20), 'grip'), arm_f=_A((cx - 8, cy - 40), 'grip'))
        ex.append(lambda F, X: _oar(F, F.anchors['hand_f'],
                                    ang=math.atan2(F.anchors['hand_n'][1] - F.anchors['hand_f'][1],
                                                   F.anchors['hand_n'][0] - F.anchors['hand_f'][0]), L=200.0))
        ex.append(lambda F, X: F.anchors.__setitem__('skiff', (0.0, 0.0)))
    elif p == 'stick' or dress == 'old' and p in ('stand', 'walk'):
        post = _common_pose(sp, 'walk' if p == 'walk' else 'stand', t, stride, lift)
        sp.update(arm_n=_A((44, -128), 'grip'), bow=0.24, tilt=0.14)
        ex.append(lambda F, X: _stick(F, F.anchors['hand_n']))
    else:
        post = _common_pose(sp, p, t, stride, lift)
    if dress == 'old' and p not in ('stick', 'stand', 'walk'):
        sp['bow'] = max(sp.bow or 0.0, 0.18)
    _finish(sp, dict(kw, extras=ex + list(kw.get('extras', ()))), expr)
    return _build_eg(sp, post, rest=kw.get('rest', 0.0))


def isis(pose='stand', dress='plain', **kw):
    return goddess(pose, 'isis', dress, **kw)


def nephthys(pose='stand', **kw):
    return goddess(pose, 'nephthys', **kw)


def hathor(pose='stand', **kw):
    return goddess(pose, 'hathor', **kw)


def neith(pose='stand', **kw):
    return goddess(pose, 'neith', **kw)


def queen_byblos(pose='stand', **kw):
    return goddess(pose, 'byblos', **kw)


G_POSES = 'stand walk mourn kneel_mourn seated nurse hold_child arm_out point harpoon paddle speak lie'.split()
for _n in ('goddess', 'isis', 'nephthys', 'hathor', 'neith', 'queen_byblos'):
    POSES[_n] = G_POSES


# ---------------------------------------------------------------------------------------------- F4 god
GODS = {
    'set':    dict(animal='set', skin=SIENNA, col=SIENNA, col_a=0.5, trousers=SIENNA),
    'horus':  dict(animal='horus'),
    'anubis': dict(animal='anubis'),
    'thoth':  dict(animal='thoth'),
    'ra':     dict(animal='ra', k=1.1),
    'plain':  dict(animal=None, headgear='feather', wig='short'),
    'geb':    dict(animal=None, headgear='fillet', wig='short', beard_eg='divine'),
    'onuris': dict(animal=None, headgear='feather', wig='short', beard_eg='divine'),
}


def god(pose='stand', head='set', t=1.0, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """F4 the god rig with six heads (see the module docstring for poses)"""
    base = dict(GOD_BASE, skin=SKIN_M, col=SKIN_M, col_a=0.45, trousers=SKIN_M, collar_eg=True, seed=341 + len(head))
    base.update(GODS[head])
    sp = Spec(base)
    post = None
    ex = []
    p = pose
    if p == 'write':
        sp.update(arm_n=_A((58, -160), 'grip', wrist=-0.2), arm_f=_A((44, -150), 'open'), tilt=0.2, expr='down')
        ex.append(lambda F, X: _palette(F, F.anchors['hand_n'], F.anchors['hand_f']))
    elif p == 'spear':
        sp.update(stride=0.75, lift=(0, 4), lean=0.06, bow=0.2, tilt=0.15, expr='stern',
                  arm_n=_A((70, -140), 'grip'), arm_f=_A((22, -196), 'grip'))
        ex.append(lambda F, X: _spear(F, F.anchors['hand_n'], 0.75, fwd=120.0, back=110.0, lo=7, head_col=GOLDW))
    elif p == 'bound':
        sp.update(arm_n=_A((-20, -132), 'fist'), arm_f=_A((-24, -136), 'fist'), tilt=0.22, expr='down', bow=0.06)
        ex.append(lambda F, X: _rope_wrists(F, F.anchors['hand_n'], F.anchors['hand_f']))
    elif p == 'crowned':
        sp.update(arm_n=_A((24, -118), 'grip'), arm_f=_A((30, -150), 'grip'))
        ex.append(lambda F, X: (_was(F, F.anchors['hand_f'], top=-262.0), _ankh(F, F.anchors['hand_n'])))
    elif p == 'lead':
        sp.update(stride=0.45, lift=(0, 4), arm_n=_A((-34, -122), 'open', wrist=0.2), arm_f=_A((30, -150), 'grip'),
                  hf=1)
        ex.append(lambda F, X: _was(F, F.anchors['hand_f'], top=-262.0))
    else:
        post = _common_pose(sp, p, t, stride, lift)
        if p == 'enthroned':
            sp.update(arm_n=_A((54, -112), 'grip'), arm_f=_A((40, -150), 'grip'))
            ex.append(lambda F, X: (_was(F, F.anchors['hand_f'], top=-232.0, bottom=-4.0), _ankh(F, F.anchors['hand_n'])))
    _finish(sp, dict(kw, extras=ex + list(kw.get('extras', ()))), expr)
    return _build_eg(sp, post, rest=kw.get('rest', 0.0))


def set_(pose='stand', **kw):
    return god(pose, 'set', **kw)


def horus(pose='stand', **kw):
    return god(pose, 'horus', **kw)


def anubis(pose='stand', **kw):
    return god(pose, 'anubis', **kw)


def thoth(pose='stand', **kw):
    return god(pose, 'thoth', **kw)


def ra(pose='stand', **kw):
    return god(pose, 'ra', **kw)


def shu(pose='stand', **kw):
    return god(pose, 'plain', **kw)


GOD_POSES = ('stand stride walk argue speak teach point seated kneel bend write spear bound crowned lead enthroned '
             'look_down lie turn rise lean_read').split()
for _n in ('god', 'set', 'horus', 'anubis', 'thoth', 'ra', 'shu'):
    POSES[_n] = GOD_POSES


# ---------------------------------------------------------------------------------------------- F5 Horus the child
def horus_child(pose='stand', t=1.0, expr=None, **kw):
    """F5 Horus the Child: shaved head with the side-lock, a finger at the lips, small (k 0.55, a big head)"""
    sp = Spec(GOD_BASE, skin=SKIN_M, col=SKIN_M, col_a=0.45, trousers=SKIN_M, k=0.56, gx=0.95, head='youth',
              head_k=1.3, hem=-112.0, wig='sidelock', headgear=None, collar_eg=False, kilt_a=0.6, seed=357,
              shade=False)   # a clean cheek: the finger-on-lips close-up (Dec 23)
    post = None
    ex = []
    if pose == 'finger_lips':
        sp.update(arm_n=_A((38, -202), 'point', aim=(31, -219)), arm_f=_A((2, -118)))
    elif pose == 'seated':
        sp.update(legs=_seated_legs(sp, sy=-84.0, knee_dx=-6), dy=28.0, arm_n=_A((40, -173), 'point', aim=(38, -191)),
                  arm_f=_A((36, -92)), under=lambda F: _papyrus_clump(F, h=84.0, w=86.0))
        ex.append(lambda F, X: F.anchors.__setitem__('seat', (0.0, -84.0)))
    elif pose == 'lie':
        post = _common_pose(sp, 'lie')
    else:
        post = _common_pose(sp, pose, t)
    _finish(sp, dict(kw, extras=ex + list(kw.get('extras', ()))), expr)
    return _build_eg(sp, post, rest=kw.get('rest', 0.0))


POSES['horus_child'] = 'stand finger_lips seated lie walk'.split()


# ---------------------------------------------------------------------------------------------- F6 mortals
MORTALS = {
    'man':         dict(sex='m', wig='short', skin=SKIN_M),
    'guest':       dict(sex='m', wig='short', skin=SKIN_M, hem=-40.0, kilt_a=0.55, collar_eg=True),
    'conspirator': dict(sex='m', wig='short', skin=SKIN_M),
    'ferryman':    dict(sex='m', wig=None, skin=SKIN_M, head='man'),
    'bearer':      dict(sex='m', wig=None, skin=SKIN_M),
    'child':       dict(sex='m', wig='sidelock', skin=SKIN_M, k=0.62, head='youth', head_k=1.2, hem=-108.0),
    'king_byblos': dict(sex='m', wig='loose', beard_eg='full', dress='long', col=(176, 150, 118), col_a=0.5,
                        himation='wrap', col2=OLIVE, col2_a=0.6, sheath=False, kilt=False, k=1.06),
    'ani':         dict(sex='m', wig='short', skin=SKIN_M, hem=-26.0, kilt_a=0.5, collar_eg=True),
    'maid':        dict(sex='f', wig='tripartite', col=LINENW),
    'ani_wife':    dict(sex='f', wig='tripartite', col=LINENW, collar_eg=True, headgear='fillet'),
}


def mortal(role='man', pose='stand', variant=0, t=1.0, stride=0.0, lift=(0.0, 0.0), mode='line', expr=None, **kw):
    """F6 the mortals (see the module docstring for roles and poses). mode 'line' | 'grey' | 'ink' (silhouette)."""
    R = dict(MORTALS[role])
    sex = R.pop('sex')
    if sex == 'm':
        base = dict(GOD_BASE, col=R.get('skin', SKIN_M), col_a=0.45, trousers=R.get('skin', SKIN_M), k=1.0, gx=1.0,
                    collar_eg=False, headgear=None, seed=371 + variant * 7 + len(role))
        if variant % 3 == 1:
            base.update(gx=1.08, k=0.97)
        elif variant % 3 == 2:
            base.update(gx=0.96, k=1.03)
    else:
        base = dict(GODDESS_BASE, skin=SKIN_W, sheath=True, collar_eg=False, trousers=LINENW, sheath_legs=True,
                    headgear=None, seed=391 + variant * 7)
    base.update(R)
    if R.get('dress') == 'long' and sex == 'm':
        base.update(trousers=R['col'])
    sp = Spec(base)
    if role == 'king_byblos':
        sp['dress'] = 'long'
    post = None
    ex = []
    tt = max(0.0, min(1.0, t))
    p = pose
    if p == 'cup':
        sp.update(arm_n=_A((44, -170), 'grip', wrist=-0.4), arm_f=_A((4, -118)), expr='smile')
        ex.append(lambda F, X: _cup(F, F.anchors['hand_n']))
    elif p == 'recline':
        legs = dict(n=((2, -60), (62, -62), (124, -52)), toe_n=0.3, f=((-4, -62), (58, -70), (118, -58)), toe_f=0.3,
                    back=[(-17, -66), (-19, -50)], front=[(26, -72), (48, -74), (60, -56)], hem_mid=(20, -46))
        sp.update(legs=legs, dy=90.0, bow=-0.28, tilt=0.12, arm_n=_A((54, -110), 'grip', wrist=-0.3),
                  arm_f=_A((-40, -84), 'open'), under=lambda F: _couch(F, sy=-44.0))
        ex.append(lambda F, X: _cup(F, F.anchors['hand_n']))
    elif p == 'run_lid':
        st, lf = (stride, lift) if (stride or any(lift)) else (0.9, (0, 22))
        sp.update(stride=st, lift=lf, lean=0.12, arm_n=_A((56, -168), 'grip'), arm_f=_A((44, -176), 'grip'))
        ex.append(lambda F, X: _lid(F, F.anchors['hand_n'], F.anchors['hand_f']))
    elif p == 'carry':
        sp.update(stride=stride, lift=lift, arm_n=_A((16, -222), 'grip', aim=(22, -232)),
                  arm_f=_A((4 - 18 * -stride, -118)))
        ex.append(lambda F, X: F.anchors.__setitem__('load', (8.0, -214.0)))
    elif p == 'pole':
        ph = TAU * tt
        push = 0.5 + 0.5 * math.sin(ph)
        sp.update(stride=0.5, lift=(0, 2), lean=0.03 + 0.08 * push, bow=0.08 + 0.16 * push,
                  arm_n=_A((34 - 22 * push, -146 + 22 * push), 'grip'), arm_f=_A((48 - 20 * push, -180 + 26 * push), 'grip'))
        ex.append(lambda F, X: _pole(F, F.anchors['hand_n'], F.anchors['hand_f']))
    elif p == 'bow':
        sp.update(bow=0.5, tilt=0.3, arm_n=_A((56, -104), 'open', wrist=0.3), arm_f=_A((44, -100), 'open'), expr='down')
    elif p == 'led':
        sp.update(stride=0.4, lift=(0, 4), arm_n=_A((60, -128), 'open', wrist=-0.1), arm_f=_A((0, -118)))
    else:
        post = _common_pose(sp, p, t, stride, lift)
    if role == 'conspirator' and p in ('stand', 'walk'):
        sp.update(arm_n=_A((40, -166), 'grip', wrist=-0.4))
        ex.append(lambda F, X: _cup(F, F.anchors['hand_n']))
    if p == 'point' and role == 'child':
        sp.update(arm_n=_A((70, -200), 'point'))
    _finish(sp, dict(kw, extras=ex + list(kw.get('extras', ()))), expr)
    F = _build_eg(sp, post, rest=kw.get('rest', 0.0))
    return _mode(F, mode)


def _mode(F, mode):
    if mode == 'grey':
        return shade(F, col=(118, 104, 92), a=0.72)
    if mode == 'ink':
        G = shade(F, col=DARK, a=0.9)
        G.parts = [dict(p, k='k', a=0.9) if p['k'] == 'w' else p for p in G.parts]
        return G
    return F


def _lid(F, a, b, lo=6.9):
    """the chest's long lid carried at the chest by a running conspirator"""
    m = (np.asarray(a, float) + np.asarray(b, float)) / 2
    P = np.array([m + [-120, -6], m + [60, -16], m + [62, -6], m + [-118, 4]])
    _sh(F, P, WOODE, 0.55, lo, w=2.0)
    _ln(F, seg(m + [-110, -2], m + [50, -11]), w=0.9, a=0.5, lo=lo)


def _pole(F, a, b, lo=6.8):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    d = d / (np.hypot(*d) + 1e-9)
    _ln(F, seg(b - d * 60, a + d * 230), w=2.4, lo=lo)


def plutarch(expr='calm'):
    """Plutarch: bearded, grey, the himation; ~650 px at s=1 (cast.bust)"""
    return cast.bust('plutarch', expr=expr)


def herodotus(expr='calm'):
    return cast.bust('herodotus', expr=expr)


cast.WHO.setdefault('plutarch', dict(kind='old', hair='man', hair_col=(176, 168, 156), beard='grey', dress='heavy',
                                     col=LINEN, col2=UMBERW, mantle=True))
cast.WHO.setdefault('herodotus', dict(kind='man', hair='curls', hair_col=(120, 104, 86), beard='curly', dress='heavy',
                                      col=LINEN, col2=OLIVE, mantle=True))

M_POSES = 'stand walk cup recline run_lid carry point pole bow led speak seated'.split()
for _n in ('mortal',) + tuple(MORTALS):
    POSES[_n] = M_POSES
POSES['plutarch'] = POSES['herodotus'] = ['bust']
POSES['osiris_bust'] = ['bust']


# ============================================================================== the registry and entry points
def _who_fn(who):
    if who in MORTALS:
        return lambda pose='stand', **kw: mortal(who, pose, **kw)
    if who in ('plutarch', 'herodotus', 'osiris_bust'):
        fn = {'plutarch': plutarch, 'herodotus': herodotus, 'osiris_bust': osiris_bust}[who]
        return lambda pose='bust', **kw: fn(**{k: v for k, v in kw.items() if k in ('expr', 'crook')})
    return {'osiris': osiris, 'osiris_dead': osiris_dead, 'goddess': goddess, 'isis': isis, 'nephthys': nephthys,
            'hathor': hathor, 'neith': neith, 'queen_byblos': queen_byblos, 'god': god, 'set': set_, 'horus': horus,
            'anubis': anubis, 'thoth': thoth, 'ra': ra, 'shu': shu, 'horus_child': horus_child,
            'mortal': mortal}[who]


WHO = sorted(['osiris', 'osiris_dead', 'osiris_bust', 'goddess', 'isis', 'nephthys', 'hathor', 'neith', 'queen_byblos',
              'god', 'set', 'horus', 'anubis', 'thoth', 'ra', 'shu', 'horus_child', 'mortal', 'plutarch', 'herodotus']
             + list(MORTALS))


def figure(who, pose='stand', mode='line', **dressing):
    """-> Fig for who/pose (see WHO, POSES)"""
    F = _who_fn(who)(pose=pose, **dressing)
    return _mode(F, mode)


def anchor(F, name, x, y, s=1.0, f=1):
    return cast.anchor(F, name, x, y, s, f)


def _anchors(F, x, y, s, f):
    out = {}
    for n, v in getattr(F, 'anchors', {}).items():
        if isinstance(v, tuple) and len(v) == 2:
            try:
                out[n] = cast.anchor(F, n, x, y, s, f)
            except Exception:
                pass
    return out


def place(sk, who, pose='stand', x=960.0, y=900.0, s=1.0, face=1, t0=None, dur=None, layer=None, mode='line',
          **dressing):
    """build and write one figure into sk (see the module docstring). Returns the frame anchors + 'end'."""
    if t0 is not None:
        sk.at(t0)
    if layer is not None:
        sk.on(layer)
    L = sk.layer
    ts = sk.t
    F = figure(who, pose, mode, **dressing)
    i0 = len(sk.items)
    end = cast.put(sk, F, x, y, s, face)
    if dur is not None:
        sk.squeeze(i0, ts, ts + dur)
        end = min(end, ts + dur)
    sk.on(L)
    A = _anchors(F, x, y, s, face)
    A['end'] = end
    A['fig'] = F
    return A


DYN_PERIOD = {'walk': 1.15, 'stride': 1.4, 'argue': 2.2, 'paddle': 2.0, 'pole': 3.0, 'bend': 4.0, 'turn': 3.0,
              'rise': 3.0, 'run_lid': 0.7}


def place_dyn(u, who, pose, x, y, s=1.0, face=1, layer=50, t_rev=None, period=None, mode='line', seed=7, **dressing):
    """per-frame items for a moving figure at shot time u (see the module docstring)"""
    per = period or DYN_PERIOD.get(pose, 2.0)
    V = lambda v: v(u) if callable(v) else v
    kw = {k: V(v) for k, v in dressing.items()}
    p = pose
    if p in ('walk', 'stride', 'run_lid') or (p == 'carry'):
        st, lf = cast.walk_params(u, per, run=(p == 'run_lid'))
        kw.setdefault('stride', st)
        kw.setdefault('lift', lf)
        if p == 'stride':
            p = 'walk'
    elif p in ('argue', 'paddle', 'pole'):
        kw['t'] = (u / per) % 1.0
    elif p == 'bend':
        kw['t'] = 0.5 - 0.5 * math.cos(TAU * u / per)
    elif p == 'rise':
        kw.setdefault('t', min(1.0, u / per))
    elif p == 'turn':
        p = 'turn' if (u / per) % 1.0 < 0.5 else 'seated'
    F = figure(who, p, mode, **kw)
    return cast._fig_items(F, V(x), V(y), V(s), face, layer, seed, t_rev, u)


# ============================================================================== groups
def four_bearers(sk, x, y, s=1.0, face=1, t0=None, dur=None, layer=None, load='chest', stride=0.0):
    """four bearers with poles on their shoulders, the load between them; two far (smaller, behind), two near.
    load: 'chest' (a plain long box on the poles: replace with beasts.chest by passing a callable
    load(sk, x, y, s, face, layer)), None, or a callable. Returns anchors: end, load (top centre of the load)."""
    if t0 is not None:
        sk.at(t0)
    L = sk.layer if layer is None else layer
    ts = sk.t
    i0 = len(sk.items)
    gap = 400 * s
    st = [stride, -stride]
    for row, (dy, sc, lay) in enumerate(((-16 * s, 0.94, L), (0.0, 1.0, L + 30))):
        for j, dx in enumerate((-gap / 2 + 46 * s * (1 - row), gap / 2 + 46 * s * (1 - row))):
            F = mortal('bearer', 'carry', variant=j + 2 * row, stride=st[j] * 0.6, lift=(0, 3 if st[j] > 0 else 0))
            if row == 0:
                F = _mode(F, 'grey')
            sk.on(lay + 10 * j)
            cast.put(sk, F, x + face * dx, y + dy, s * sc, face)
        if row == 0:
            # the poles and the load sit between the rows
            py = y - 214 * s - 2
            sk.on(L + 22)
            for k in (0, 1):
                yy = py + (k - 1) * 10 * s
                sk.add(seg((x - face * gap * 0.68, yy), (x + face * gap * 0.68, yy)), w=3.0 * s ** 0.5)
            top = py - 12 * s
            if callable(load):
                load(sk, x, top, s, face, L + 24)
            elif load == 'chest':
                sk.on(L + 24)
                Pc = np.array([(x - 150 * s, top), (x - 150 * s, top - 50 * s), (x + 150 * s, top - 54 * s),
                               (x + 150 * s, top)])
                sk.occ(Pc)
                sk.add(np.vstack([Pc, Pc[:1]]), w=2.6 * s ** 0.6)
                sk.wash(Pc, WOODE, 0.5)
                sk.add(seg((x - 150 * s, top - 40 * s), (x + 150 * s, top - 44 * s)), w=1.4, a=0.7)
                top = top - 54 * s
    if dur is not None:
        sk.squeeze(i0, ts, ts + dur)
    return dict(end=sk.end() if dur is None else ts + dur, load=(x, y - 280 * s))


def conspirators(sk, x, y, s=1.0, n=12, radius=320.0, close=0.0, t0=None, dur=None, layer=None, cups=True):
    """a ring of conspirators as ink silhouettes round (x, y) (the ground point of the centre), the far side smaller
    and higher, each facing the centre; close 0..1 draws the ring in to 45% of its radius"""
    if t0 is not None:
        sk.at(t0)
    L = sk.layer if layer is None else layer
    ts = sk.t
    i0 = len(sk.items)
    R = radius * (1 - 0.55 * close)
    pts = []
    for k in range(n):
        a = TAU * (k + 0.5) / n
        px, depth = math.cos(a), math.sin(a)          # depth -1 far .. +1 near
        pts.append((depth, px, k))
    pts.sort()
    for j, (depth, px, k) in enumerate(pts):
        sc = s * (0.78 + 0.22 * (depth + 1) / 2)
        xx = x + px * R * s
        yy = y + depth * R * 0.28 * s
        f = -1 if px > 0 else 1
        pose = ('stand', 'walk', 'point')[k % 3] if cups is False else ('stand', 'walk', 'stand')[k % 3]
        F = mortal('conspirator', pose, variant=k, stride=0.3 if pose == 'walk' else 0.0, mode='ink')
        sk.on(L + 10 * j)
        cast.put(sk, F, xx, yy, sc, f)
    if dur is not None:
        sk.squeeze(i0, ts, ts + dur)
    return dict(end=sk.end() if dur is None else ts + dur)


def lead_pair(sk, x, y, s=1.0, face=1, t0=None, dur=None, layer=None, follower='ani'):
    """Horus leading a follower (Ani by default) by the hand: Horus in front (toward face), the follower behind"""
    if t0 is not None:
        sk.at(t0)
    L = sk.layer if layer is None else layer
    ts = sk.t
    i0 = len(sk.items)
    Fh = horus('lead')
    hx, hy = cast.anchor(Fh, 'hand_n', x, y, s, face)
    Ff = mortal(follower, 'led') if follower in MORTALS else figure(follower, 'walk')
    fx = Ff.anchors['hand_n']
    xf = hx - face * fx[0] * s
    sk.on(L)
    cast.put(sk, Ff, xf, y, s, face)
    sk.on(L + 12)
    cast.put(sk, Fh, x, y, s, face)
    if dur is not None:
        sk.squeeze(i0, ts, ts + dur)
    return dict(end=sk.end() if dur is None else ts + dur, follower_x=xf)


ENNEAD_DEFAULT = [('god', 'ra'), ('god', 'plain'), ('god', 'thoth'), ('god', 'geb'), ('goddess', 'hathor'),
                  ('goddess', 'plain'), ('goddess', 'neith'), ('god', 'onuris'), ('goddess', 'nephthys')]


def ennead(sk, x, y, s=1.0, face=-1, who=None, poses=None, t0=None, dur=None, layer=None, read=0.0, rise=None,
           spacing=150.0, t_rise=1.0):
    """F7 the bench of nine (see the module docstring). x = the head of the bench (Ra's seat), the row runs away
    from face. Returns anchors: end, seats (list of ground x), ra (Ra's head point), baseline (x0, x1, y)."""
    if t0 is not None:
        sk.at(t0)
    L = sk.layer if layer is None else layer
    ts = sk.t
    i0 = len(sk.items)
    who = who or ENNEAD_DEFAULT
    n = len(who)
    xs = []
    for i in range(n):
        xs.append(x - face * (spacing * s * i + (30 * s if i else 0)))
    x0, x1 = min(xs) - 110 * s, max(xs) + 110 * s
    sk.on(L)
    sk.add(seg((x0, y), (x1, y)), w=3.0 * s ** 0.5)
    sk.add(seg((x0, y + 8 * s), (x1, y + 8 * s)), w=1.4 * s ** 0.5, a=0.7)
    out = dict(seats=[], baseline=(x0, x1, y))
    for i in range(n - 1, -1, -1):
        kind, nm = who[i]
        p = (poses[i] if poses else 'seated')
        if read:
            p = 'lean_read'
        kw = {}
        if rise is not None and i == rise:
            p = 'rise'
            kw['t'] = t_rise
        sc = s * (1.18 if i == 0 else 1.0)
        F = god(p, nm, **kw) if kind == 'god' else goddess(p, nm, **kw)
        sk.on(L + 10 + 12 * (n - 1 - i))
        cast.put(sk, F, xs[i], y, sc, face)
        out['seats'].append(xs[i])
        if i == 0:
            out['ra'] = cast.anchor(F, 'head', xs[i], y, sc, face)
    if dur is not None:
        sk.squeeze(i0, ts, ts + dur)
    out['end'] = sk.end() if dur is None else ts + dur
    out['seats'] = out['seats'][::-1]
    return out


def _judge_items(sk, x, y, s, f):
    """one tiny squatting judge (knees drawn up, wrapped in a cloak), a wig and a feather; ~46 px tall at s=1"""
    T = lambda pts: np.array([(x + f * px * s, y + py * s) for px, py in pts])
    body = T(_closed((-9, 0), (-11, -12), (-8, -24), (-2, -29), (5, -27), (12, -18), (15, -8), (13, 0)))
    sk.occ(body)
    sk.inkfill(body, a=0.86, dur=0.12)
    sk.add(np.vstack([body, body[:1]]), w=1.5 * s ** 0.5, dur=0.12)
    hd = T(_closed((-6, -31), (-6, -38), (-2, -43), (4, -42), (7, -37), (6, -33), (2, -30)))
    sk.occ(hd)
    sk.inkfill(hd, a=0.86, dur=0.1)
    fe = T(_band(smooth((-2, -42), (-3, -50), (-6, -57)), 4.0, 1.6))
    sk.occ(fe)
    sk.wash(fe, LINENW, 0.85, dur=0.2)
    sk.add(np.vstack([fe, fe[:1]]), w=1.0 * s ** 0.5, dur=0.1)


def judges(sk, x, y, s=1.0, n=42, rows=1, width=None, t0=None, dur=4.0, layer=None, face=1):
    """F8 the forty-two judges (see the module docstring). (x, y) = left end of the lowest baseline."""
    if t0 is not None:
        sk.at(t0)
    if layer is not None:
        sk.on(layer)
    ts = sk.t
    per = int(math.ceil(n / rows))
    step = (width / per) if width else 34 * s
    rh = 70 * s
    for r in range(rows):
        yy = y - (rows - 1 - r) * rh
        sk.at(ts + r * 0.15)
        sk.add(seg((x - 10 * s, yy), (x + step * per, yy)), w=2.2 * s ** 0.5, dur=0.6)
    for i in range(n):
        r, c = divmod(i, per)
        yy = y - (rows - 1 - r) * rh
        sk.at(ts + 0.3 + (dur - 0.6) * (c + r * 0.25) / max(1, per))
        _judge_items(sk, x + step * (c + 0.5), yy, s, face)
    sk.at(ts + dur)
    return dict(end=ts + dur, x1=x + step * per)


# ---- props as standalone calls (the same shapes the figures draw under themselves)
def _prop(sk, fn, x, y, s, face, layer, t0, **kw):
    if t0 is not None:
        sk.at(t0)
    if layer is not None:
        sk.on(layer)
    F = Fig()
    F.anchors = {}
    fn(F, **kw)
    return cast.put(sk, F, x, y, s, face, order=False)


def seat_block(sk, x, y, s=1.0, face=1, back=True, layer=None, t0=None):
    return _prop(sk, _block_seat, x, y, s, face, layer, t0, back=back)


def bier(sk, x, y, s=1.0, face=1, layer=None, t0=None):
    return _prop(sk, _bier_shape, x, y, s, face, layer, t0)


def couch_eg(sk, x, y, s=1.0, face=1, layer=None, t0=None):
    return _prop(sk, _couch, x, y, s, face, layer, t0)


def papyrus_clump(sk, x, y, s=1.0, face=1, layer=None, t0=None):
    return _prop(sk, _papyrus_clump, x, y, s, face, layer, t0)


def plinth(sk, x, y, s=1.0, face=1, layer=None, t0=None):
    def fn(F):
        _plinth(F, h=16.0)
        _shift_ground(F, 16.0)
    return _prop(sk, fn, x, y, s, face, layer, t0)

"""Myths in Ink, film 3 (Isis and Osiris): THE WALL (sunk relief on limestone, set S1) and THE PAPYRUS skin (S9, S11).

Who is speaking (design 4): Egyptian sources are drawn as the WALL (Pyramid Texts, the Hymn), the Contendings
(Papyrus Chester Beatty I) as the painted PAPYRUS strip, the Book of the Dead as the same papyrus, neater, umber.
Nothing false is written: text columns are ruled and EMPTY or hold plain short dashes. The only signs drawn are
objects (the Maat feather on the scale, the judges' feathers).

One figure kit serves both skins (strict Egyptian convention: head and legs in profile, shoulders frontal, soft
curved arms, every figure on a ruled baseline drawn first). A figure is a dict {'parts': [(poly, group, role, tag)],
'details': [Nx2], anchors...}; the wall CUTS it (sink), the papyrus PAINTS it (paint / puppet).

Public API ----------------------------------------------------------------------------------------------------------
Figures (pure geometry; x = the figure's centre line, yb = its baseline (feet / seat base), H = standing height to the
crown of the head; face +1 right / -1 left; z = depth group, give overlapping figures groups 10 apart):
  eg_figure(x, yb, H, face=1, head='human', crown=None, sex='m', pose='stand', seat=None, stride=None, beard=False,
            hold=None, z=0, wig=None)
      head : 'human' | 'set' | 'falcon' | 'jackal' | 'ibis' | 'ra' (falcon + sun disc + cobra)   (animal heads 15% larger)
      crown: None | 'atef' | 'double' | 'white' | 'red' | 'isis' | 'nephthys' | 'hathor' | 'feather' | 'judge'
      sex  : 'm' (kilt, broad shoulders) | 'f' (sheath dress)
      pose : 'stand' | 'walk' | 'offer' | 'adore' | 'argue' | 'point' | 'staff' | 'write' | 'mourn' | 'carry'
             | 'lead' | 'bound' | 'spear' | 'wave' (puppet) ; or pass hands=((ux, vy), (ux, vy)) in H units
      seat : None (standing) | 'throne' (block throne drawn under the figure) | 'bench' (sits, no seat drawn) | 'kneel'
      hold : None | 'crook_flail' | 'staff' | 'palette' | 'jar' | 'basket' | 'tray' | 'rope' | 'spear' | 'ankh_none'
      -> {'parts','details','head' (x, y), 'top' y, 'hand_f', 'hand_b', 'neck'}
  mummy(x, yb, H, face=1, seated=False, crown='atef', lying=False, plinth=True, z=0)   Osiris, lord of the dead (F2)
      lying=True: on his back, head toward `face` (x = the middle, yb = the surface he lies on)
  kite(x, y, s, face=1, wings='spread' | 'fold', z=0)    Isis / Nephthys as kites ((x, y) = body centre, s = length)
  bier(x, yb, L, face=1, z=0)                           lion bed (head end toward face); -> + 'top' (the board's y)
  judge(x, yb, H, face=-1, z=0)                         one of the 42 squatting judges, feather on the head
  scale_fig(x, yb, H, tilt=0.0, z=0)                    the balance (post, beam, pans, heart jar, Maat feather)
  kiosk(x, yb, w, h, z=0)                               Osiris's kiosk shrine (two papyrus columns, cornice)
  offering_table(x, yb, s, z=0) ; papyrus_clump(x, yb, s, z=0) ; water(x0, x1, y0, y1) (zigzag water lines)
Sunk relief (the wall):
  wall_slab(sk, rect, t0, dur, seed=1, joints=True)     limestone: wash, masonry joints, stains, raking light
  registers(sk, rect, n=3, t0, dur, ys=None) -> [(y_top, y_base)]  ruled register bands (incised double rules)
  sink(sk, fig, t0, dur, depth=1.0)                     cut a figure (or list of figures) into the wall: incised
      outline, the floor a shade below the surface, shadow inside the upper-left walls, light on the lower-right
  text_columns(sk, x0, y0, x1, y1, n, mode='empty' | 'dash', t0, dur, seed)   ruled columns: empty or plain dashes
  wall(sk, variant='empty', t0=0, dur=5, rect=(40, 30, 1880, 1050), seed=1, cols=True)
      variants: 'empty' (THE EMPTY REGISTER: king enthroned / dressed stone / two kites over the bier)
                'king' | 'kites' | 'nedyt' (Osiris lying at Nedyt's shore) | 'trial' (trial of Set) | 'offering'
                (one full-height register each)
      -> {'rect', 'registers': [(y0, y1)], 'empty' (the middle band's rect, variant 'empty'), 'figs': {name: fig}}
  empty_register(sk, t0=0, dur=5, rect=..., seed=1)    the named function for design 4's empty register (= wall 'empty')
  Layers: the wall uses sk.layer + 0 .. + 3 (call sk.on(L) first).  Draw time: dur (a full wall reads well at 4-6 s).
The papyrus skin (S9, S11):
  papyrus_ground(sk, x0, x1, y0, y1, t0, dur, seed=1, umber=0.0, borders=True, joins=True)   ground, crossed fibres,
      sheet joins, torn top / bottom edge and ragged ends, two painted border rules; umber > 0 darkens it (the Duat)
  paint(sk, fig, t0, dur, line=2.4, neat=False)        a flat ochre / sienna figure with an ink outline (paper fill first)
  fig_items(fig, L, line=2.4) -> dynamic items          the same figure for S.dyn (puppets)
  puppet(builder, L, motion='argue', t_on=0.0, period=1.6, amp=1.0) -> f(u) -> items     shadow-puppet motion: builder
      = a function(**overrides) -> fig (e.g. lambda **k: eg_figure(...)); motions 'argue' (forearm swings), 'nod'
      (head dips), 'lean' (whole figure rocks on its feet), 'walk' (slides forward; set amp = px/s), 'turn' (flips
      to face the other way at t_on), 'rise' (a seated god half-rises and sits); motions can be combined 'argue+nod'.
  tribunal(sk, variant='bench', t0, dur, x0=0, y0=250, width=3000, layer=None, litigants=True, seed=3)  S9
      variants: 'bench' (Ra's larger seat at the head + eight gods on one shared bench; Thoth, Horus, Isis, Set before
      them), 'island' (the island in the river with the gods' pavilion, the ferry with the ferryman and the old woman)
      -> {'strip': (x0, y0, x1, y1), 'base': y, 'gods': [(x, head_y)], 'ra': (x, y), 'litigants': {name: (x, yb, H)},
          'ferry', 'island', 'cam_path': [(x, y)] (centres for a travelling camera), 'builders': {name: f(**k)->fig}}
      litigants=False leaves the standing gods out so they can be puppets (use anchors['builders'][name]).
  duat(sk, variant='hall', t0, dur, x0=0, y0=200, width=3600, neat=True, layer=None, seed=4, h=None, umber=0.5)  S11
      (h default 680; 300 for 'judges')
      variants: 'hall' (judges' strip above; Horus leading Ani; the scale at centre with Anubis and Thoth; Osiris's
      kiosk throne), 'judges' (the strip of forty-two only, inking left to right), 'throne' (the kiosk alone)
      -> {'strip', 'base', 'scale' (x, yb, H), 'kiosk', 'osiris', 'judges_x0', 'judges_x1', 'cam_path', ...}
  Papyrus layers: ground at layer + 0..2, figures at layer + 4..8 (puppets at layer + 10 and up).
Render cost (one core): see RESULT.md (all frames well under 1 s).
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot, HIC
from pal import (OCHRE, SAND, SIENNA, UMBERW, DARK, LIMESTONE, PAPYRUS, OSIRISW, LINENW, STONE, SKYW, GOLDW)
import cards
import stone

_A = stone._A
capsule, ellp, tube, ik_elbow, open_hand, rounded = (stone.capsule, stone.ellp, stone.tube, stone.ik_elbow,
                                                     stone.open_hand, stone.rounded)
LIGHT = np.array([-0.6, -0.8])          # raking light from the upper left (unit vector toward the light)

# roles -> papyrus paint (colour, alpha); None = paper only (outline); 'ink' = ink filled
ROLE = {'skin_m': (SIENNA, 0.78), 'skin_f': (OCHRE, 0.82), 'osiris': (OSIRISW, 0.92), 'linen': (LINENW, 0.55),
        'wig': ('ink', 0.88), 'crown_w': (LINENW, 0.5), 'crown_r': (SIENNA, 0.8), 'gold': (OCHRE, 0.85),
        'falcon': ((150, 112, 72), 0.85), 'jackal': ('ink', 0.9), 'ibis': ((70, 60, 54), 0.9), 'set': (SIENNA, 0.9),
        'wood': ((150, 108, 70), 0.7), 'seat': ((196, 150, 100), 0.55), 'bird': ((120, 92, 68), 0.75),
        'sun': (OCHRE, 0.9), 'plant': ((150, 150, 118), 0.6), 'water': None, 'plain': None, 'feather': (LINENW, 0.4)}


# =================================================================== small geometry
def _L(pts, x, yb, H, face):
    """figure-local (u, v) in units of H (u forward, v up from the baseline) -> world"""
    P = _A(pts)
    return np.stack([x + face * P[:, 0] * H, yb - P[:, 1] * H], 1)


def _Hd(pts, ox, oy, h, face):
    """head-local (u forward, v down; crown at v = -1, chin near 0) in units of the head height h -> world"""
    P = _A(pts)
    return np.stack([ox + face * P[:, 0] * h, oy + P[:, 1] * h], 1)


def _sm(P, closed=True):
    P = _A(P)
    if closed:
        return smooth(*np.vstack([P, P[:2]]))[:-1]
    return smooth(*P)


ARM_OPEN = 140.0        # fix (build 1 review, Gemini): every bent arm opens to at least this elbow angle (deg)
ARM_OPEN_WRITE = 128.0  # a scribe's arms (palette and pen) and a king's (crook and flail) stay a little closer


def _arm(S, Hd, l1, l2, w0, w1, tight=False):
    """a soft curved arm: shoulder S to hand Hd, elbow bending down (never square). Returns (poly, hand_pt).
    tight: False (open to ARM_OPEN), 'write' (open to ARM_OPEN_WRITE) or True (bound / carrying: left as posed)"""
    S, Hd = _A(S), _A(Hd)
    if tight is not True:
        Hd = open_hand(S, Hd, l1, l2, ARM_OPEN_WRITE if tight == 'write' else ARM_OPEN, raised_only=False)
    E = ik_elbow(S, Hd, l1, l2)
    path = smooth(S, E, Hd, n=8)
    d = Hd - E
    d = d / (np.hypot(*d) + 1e-9)
    hand = ellp(Hd[0] + d[0] * w1 * 0.9, Hd[1] + d[1] * w1 * 0.9, w1 * 1.35, w1 * 0.8, 14, math.atan2(d[1], d[0]))
    return tube(path, w0, w1), Hd, hand


def _part(P, g=0, role='plain', tag='body'):
    return (_A(P), g, role, tag)


# =================================================================== heads (head-local units, facing +u)
def _head_shape(kind):
    """(silhouette, wig-or-None, details, eye_pt, top_v, beak_tip) for a head kind"""
    if kind == 'human':
        S = [(-0.05, 0.02), (0.22, 0.0), (0.34, -0.08), (0.40, -0.16), (0.43, -0.22), (0.40, -0.27), (0.47, -0.37),
             (0.49, -0.42), (0.41, -0.52), (0.41, -0.6), (0.36, -0.78), (0.12, -0.98), (-0.2, -0.92), (-0.36, -0.7),
             (-0.36, -0.35), (-0.22, -0.08)]
        W = [(0.36, -0.72), (0.24, -0.66), (0.12, -0.5), (0.1, -0.3), (0.0, -0.05), (-0.05, 0.35), (-0.22, 0.42),
             (-0.4, 0.2), (-0.44, -0.4), (-0.38, -0.82), (-0.12, -1.04), (0.2, -1.0)]
        return S, W, [], (0.3, -0.5), -1.02, None
    if kind in ('falcon', 'ra'):
        S = [(-0.2, 0.05), (0.24, 0.0), (0.34, -0.18), (0.44, -0.3), (0.5, -0.29), (0.55, -0.36), (0.57, -0.47),
             (0.47, -0.62), (0.32, -0.8), (0.05, -0.95), (-0.22, -0.88), (-0.36, -0.62), (-0.34, -0.25)]
        D = [_A([(0.3, -0.48), (0.26, -0.3), (0.3, -0.16)]), _A([(0.47, -0.38), (0.54, -0.40)])]
        return S, None, D, (0.3, -0.56), -0.95, (0.56, -0.38)
    if kind == 'jackal':
        S = [(-0.2, 0.05), (0.2, 0.0), (0.42, -0.24), (0.74, -0.32), (0.84, -0.38), (0.82, -0.46), (0.5, -0.56),
             (0.3, -0.66), (0.16, -0.78), (0.1, -1.32), (0.02, -1.36), (-0.1, -0.86), (-0.16, -1.32), (-0.24, -1.33),
             (-0.3, -0.8), (-0.36, -0.55), (-0.34, -0.22)]
        return S, None, [_A([(0.42, -0.3), (0.62, -0.34)])], (0.26, -0.6), -1.36, (0.84, -0.42)
    if kind == 'set':
        S = [(-0.2, 0.05), (0.2, 0.0), (0.38, -0.24), (0.58, -0.3), (0.76, -0.22), (0.86, -0.06), (0.92, -0.08),
             (0.86, -0.32), (0.66, -0.52), (0.38, -0.66), (0.17, -0.76), (0.15, -1.2), (0.21, -1.36), (0.03, -1.36),
             (0.04, -1.2), (0.0, -0.8), (-0.12, -0.84), (-0.13, -1.22), (-0.08, -1.38), (-0.27, -1.38),
             (-0.27, -1.22), (-0.3, -0.84), (-0.36, -0.56), (-0.34, -0.22)]
        return S, None, [], (0.24, -0.58), -1.38, (0.9, -0.08)
    if kind == 'ibis':
        S = [(-0.2, 0.05), (0.18, 0.0), (0.26, -0.36), (0.44, -0.4), (0.7, -0.32), (0.92, -0.16), (1.02, 0.02),
             (0.96, 0.02), (0.84, -0.1), (0.66, -0.4), (0.44, -0.52), (0.3, -0.62), (0.18, -0.84), (-0.12, -0.86),
             (-0.32, -0.64), (-0.34, -0.25)]
        return S, None, [], (0.16, -0.62), -0.86, (1.0, 0.0)
    raise ValueError(kind)


def _lappet():
    """the tripartite wig's lappet behind an animal head (head-local)"""
    return [(0.16, -0.84), (0.04, -0.72), (-0.02, -0.5), (0.0, -0.1), (0.04, 0.46), (-0.14, 0.5), (-0.34, 0.36),
            (-0.44, 0.0), (-0.44, -0.5), (-0.34, -0.8), (-0.1, -0.92)]


def _crown(kind, top):
    """crown polygons (head-local) sitting on v = top; returns [(poly, role)], details"""
    t = top + 0.06
    D = []
    if kind == 'atef':
        C = [(-0.22, t), (-0.2, t - 0.42), (-0.1, t - 0.72), (-0.02, t - 0.84), (0.06, t - 0.84), (0.1, t - 0.72),
             (0.2, t - 0.42), (0.24, t)]
        out = [(C, 'crown_w'),
               ([(-0.26, t - 0.05), (-0.36, t - 0.5), (-0.42, t - 0.86), (-0.34, t - 0.9), (-0.22, t - 0.5),
                 (-0.18, t - 0.08)], 'feather'),
               ([(0.2, t - 0.08), (0.26, t - 0.5), (0.36, t - 0.9), (0.44, t - 0.86), (0.38, t - 0.5),
                 (0.28, t - 0.05)], 'feather')]
        D = [_A([(-0.3, t - 0.2), (-0.36, t - 0.75)]), _A([(0.3, t - 0.2), (0.38, t - 0.75)])]
        return out, D
    if kind == 'double':
        out = [([(-0.36, t + 0.02), (-0.38, t - 0.66), (-0.22, t - 0.66), (-0.2, t - 0.28), (0.2, t - 0.28),
                 (0.36, t), (0.36, t + 0.02)], 'crown_r'),
               ([(-0.14, t - 0.26), (-0.12, t - 0.6), (-0.04, t - 0.86), (0.06, t - 0.86), (0.12, t - 0.62),
                 (0.16, t - 0.26)], 'crown_w')]
        D = [smooth((0.18, t - 0.3), (0.3, t - 0.5), (0.24, t - 0.62), (0.2, t - 0.56))]
        return out, D
    if kind == 'white':
        return [([(-0.24, t), (-0.2, t - 0.5), (-0.08, t - 0.86), (0.06, t - 0.88), (0.16, t - 0.56), (0.26, t)],
                 'crown_w')], D
    if kind == 'red':
        out = [([(-0.36, t + 0.02), (-0.38, t - 0.7), (-0.22, t - 0.7), (-0.2, t - 0.3), (0.3, t - 0.3), (0.36, t),
                 (0.36, t + 0.02)], 'crown_r')]
        D = [smooth((0.16, t - 0.32), (0.3, t - 0.56), (0.22, t - 0.7), (0.16, t - 0.6))]
        return out, D
    if kind == 'isis':          # her name-sign, the throne, worn as a headdress
        return [([(-0.2, t + 0.02), (-0.2, t - 0.52), (-0.06, t - 0.52), (-0.06, t - 0.26), (0.22, t - 0.26),
                  (0.22, t + 0.02)], 'gold')], [_A([(-0.06, t - 0.12), (0.22, t - 0.12)])]
    if kind == 'nephthys':      # basket on a house
        return [([(-0.18, t + 0.02), (-0.18, t - 0.3), (0.18, t - 0.3), (0.18, t + 0.02)], 'gold'),
                (arc(0, t - 0.3, 0.24, 0.2, 180, 360, 12).tolist() + [(0.24, t - 0.3)], 'gold')], \
               [_A([(-0.1, t - 0.16), (0.1, t - 0.16)])]
    if kind == 'hathor':
        Hn = [(-0.4, t - 0.1), (-0.5, t - 0.5), (-0.36, t - 0.9), (-0.3, t - 0.86), (-0.38, t - 0.5),
              (-0.26, t - 0.12), (0.26, t - 0.12), (0.38, t - 0.5), (0.3, t - 0.86), (0.36, t - 0.9), (0.5, t - 0.5),
              (0.4, t - 0.1)]
        return [(Hn, 'gold'), (ellpoly(0, t - 0.5, 0.3, 0.3, 22), 'sun')], D
    if kind == 'feather':
        return [([(-0.02, t), (-0.12, t - 0.5), (-0.1, t - 0.9), (0.0, t - 0.96), (0.06, t - 0.6), (0.06, t)],
                 'feather')], [_A([(-0.02, t - 0.05), (-0.05, t - 0.85)])]
    if kind == 'judge':
        return [([(-0.12, t + 0.04), (-0.22, t - 0.5), (-0.18, t - 0.9), (-0.08, t - 0.94), (0.0, t - 0.5),
                  (0.02, t + 0.04)], 'feather')], D
    if kind == 'disc':
        return [(ellpoly(-0.02, t - 0.42, 0.42, 0.42, 26), 'sun'),
                ([(0.36, t - 0.2), (0.42, t - 0.56), (0.56, t - 0.62), (0.58, t - 0.5), (0.48, t - 0.46),
                  (0.46, t - 0.1)], 'gold')], [_A([(0.42, t - 0.5), (0.52, t - 0.55)])]
    raise ValueError(kind)


def head_parts(head, ox, oy, h, face, crown=None, beard=False, g=0, sex='m', wig=None):
    """the head (silhouette + wig/lappet + crown + beard) at neck origin (ox, oy): -> parts, details, top_y, eye"""
    kind = 'falcon' if head == 'ra' else head
    S, Wg, Dd, eye, top, tip = _head_shape(kind)
    parts, det = [], []
    role = {'human': 'skin_f' if sex == 'f' else 'skin_m', 'falcon': 'falcon', 'jackal': 'jackal', 'set': 'set',
            'ibis': 'ibis'}[kind]
    if head != 'human' or (wig if wig is not None else True):
        Wp = Wg if head == 'human' else _lappet()
        if head == 'human' and sex == 'f':      # the long tripartite wig to the chest
            Wp = [(0.36, -0.72), (0.24, -0.66), (0.14, -0.5), (0.14, -0.2), (0.1, 0.25), (0.02, 0.7), (-0.2, 0.74),
                  (-0.46, 0.5), (-0.46, -0.4), (-0.38, -0.82), (-0.12, -1.04), (0.2, -1.0)]
        parts.append(_part(_Hd(_sm(Wp), ox, oy, h, face), g + 0.4, 'wig', 'head'))
    parts.append(_part(_Hd(_sm(S) if kind == 'human' else _A(S), ox, oy, h, face), g + 0.3, role, 'head'))
    if beard:
        B = tube(_A([(0.3, -0.06), (0.33, 0.12), (0.36, 0.3), (0.42, 0.36)]), 0.12, 0.08)
        parts.append(_part(_Hd(B, ox, oy, h, face), g + 0.3, 'wig', 'head'))
    # the eye: a long Egyptian eye (frontal eye in the profile face)
    ex, ey = eye
    E = [(ex - 0.1, ey), (ex - 0.02, ey - 0.05), (ex + 0.08, ey - 0.02), (ex - 0.02, ey + 0.035), (ex - 0.1, ey)]
    det.append(_Hd(E, ox, oy, h, face))
    det += [_Hd(d, ox, oy, h, face) for d in Dd]
    ytop = oy + top * h
    if head == 'ra':
        crown = 'disc'
    if crown:
        cps, cd = _crown(crown, top)
        for P, r in cps:
            parts.append(_part(_Hd(P, ox, oy, h, face), g + 0.35, r, 'head'))
        det += [_Hd(d, ox, oy, h, face) for d in cd]
        ytop = min(ytop, min(float(_Hd(P, ox, oy, h, face)[:, 1].min()) for P, r in cps))
    return parts, det, ytop, _Hd([eye], ox, oy, h, face)[0], (None if tip is None else _Hd([tip], ox, oy, h, face)[0])


# =================================================================== the body rig
POSES = {   # (front hand, back hand) in H units relative to the standing figure (u forward, v up)
    'stand': ((0.13, 0.47), (-0.14, 0.47)), 'walk': ((0.17, 0.5), (-0.17, 0.5)),
    'offer': ((0.34, 0.66), (0.28, 0.62)), 'adore': ((0.32, 0.92), (0.27, 0.86)),
    'argue': ((0.36, 0.8), (-0.14, 0.47)), 'point': ((0.38, 0.76), (-0.14, 0.47)),
    'staff': ((0.25, 0.64), (-0.14, 0.47)), 'write': ((0.27, 0.68), (0.2, 0.62)),
    'mourn': ((0.25, 0.97), (0.17, 0.52)), 'carry': ((0.13, 0.5), (0.1, 1.02)),
    'lead': ((0.3, 0.6), (-0.14, 0.47)), 'bound': ((-0.16, 0.72), (-0.18, 0.75)),
    'spear': ((0.36, 0.62), (0.2, 0.7)), 'wave': ((0.34, 0.96), (-0.14, 0.47)),
}
TORSO_M = [(-0.04, 0.862), (-0.1, 0.848), (-0.145, 0.825), (-0.152, 0.79), (-0.118, 0.74), (-0.082, 0.665),
           (-0.075, 0.6), (0.068, 0.6), (0.076, 0.665), (0.104, 0.725), (0.118, 0.752), (0.152, 0.79),
           (0.146, 0.825), (0.1, 0.848), (0.04, 0.862)]
TORSO_F = [(-0.035, 0.862), (-0.088, 0.848), (-0.122, 0.825), (-0.126, 0.79), (-0.098, 0.735), (-0.072, 0.64),
           (-0.07, 0.56), (0.06, 0.56), (0.066, 0.64), (0.086, 0.69), (0.108, 0.712), (0.084, 0.748),
           (0.122, 0.79), (0.12, 0.825), (0.09, 0.848), (0.035, 0.862)]


def _foot(ax, base):
    return [(ax - 0.035, base), (ax - 0.036, base + 0.03), (ax + 0.0, base + 0.048), (ax + 0.05, base + 0.026),
            (ax + 0.1, base + 0.008), (ax + 0.104, base)]


def eg_figure(x, yb, H, face=1, head='human', crown=None, sex='m', pose='stand', seat=None, stride=None, beard=False,
              hold=None, z=0, wig=None, hands=None, dy_head=0.0, head_tilt=0.0):
    """a standing / seated / kneeling figure in Egyptian convention (see the module docstring)"""
    parts, det = [], []
    hip = {None: 0.5, 'throne': 0.33, 'bench': 0.33, 'kneel': 0.2}[seat]
    dv = hip - 0.5                                  # the upper body moves down by this (H units)
    L = lambda pts, dv_=0.0: _L([(u, v + dv_) for u, v in pts], x, yb, H, face)
    skin = 'skin_f' if sex == 'f' else 'skin_m'
    # ---- the seat first (it is behind the figure)
    if seat == 'throne':
        parts.append(_part(L([(-0.19, 0.0), (0.1, 0.0), (0.1, 0.31), (-0.19, 0.31)]), z - 2, 'seat', 'seat'))
        parts.append(_part(L([(-0.19, 0.31), (-0.135, 0.31), (-0.135, 0.44), (-0.19, 0.44)]), z - 2, 'seat', 'seat'))
        det.append(L([(-0.17, 0.03), (-0.17, 0.12), (-0.07, 0.12)]))
    # ---- legs
    if seat is None:
        st = stride if stride is not None else (0.14 if sex == 'm' else 0.06)
        if pose == 'walk':
            st = max(st, 0.2)
        a_b, a_f = -0.05 - st * 0.4, 0.02 + st * 0.6
        if sex == 'm':
            parts.append(_part(L(capsule((-0.01, 0.48), (a_b, 0.04), 0.05, 0.03) / [1, 1]), z - 1, skin, 'leg'))
            parts.append(_part(L(capsule((0.02, 0.48), (a_f, 0.04), 0.05, 0.03)), z, skin, 'leg'))
        else:
            parts.append(_part(L([(a_b - 0.02, 0.03), (a_b + 0.03, 0.06), (a_f + 0.03, 0.06), (a_f + 0.02, 0.02)]),
                               z, skin, 'leg'))
        parts.append(_part(L(_foot(a_b, 0.0)), z - 1, skin, 'leg'))
        parts.append(_part(L(_foot(a_f, 0.0)), z, skin, 'leg'))
    elif seat in ('throne', 'bench'):
        parts.append(_part(L(capsule((-0.04, 0.35), (0.2, 0.36), 0.065, 0.05)), z, skin, 'leg'))
        parts.append(_part(L(capsule((0.205, 0.36), (0.19, 0.04), 0.045, 0.03)), z, skin, 'leg'))
        parts.append(_part(L(_foot(0.19, 0.0)), z, skin, 'leg'))
    else:   # kneeling, sitting back on the heels
        parts.append(_part(L(capsule((-0.04, 0.2), (0.15, 0.05), 0.07, 0.05)), z, skin, 'leg'))
        parts.append(_part(L(capsule((0.15, 0.04), (-0.08, 0.035), 0.04, 0.035)), z, skin, 'leg'))
        parts.append(_part(L([(-0.13, 0.0), (-0.08, 0.06), (-0.03, 0.02), (-0.03, 0.0)]), z, skin, 'leg'))
    # ---- torso and clothes
    parts.append(_part(L(TORSO_F if sex == 'f' else TORSO_M, dv), z, skin, 'body'))
    if sex == 'm':
        if seat is None:
            K = [(-0.082, 0.62), (0.072, 0.62), (0.09, 0.52), (0.18, 0.37), (0.08, 0.36), (-0.108, 0.36),
                 (-0.098, 0.5)]
            parts.append(_part(L(K), z + 0.2, 'linen', 'body'))
            det.append(L([(0.0, 0.58), (0.12, 0.39)]))
        elif seat == 'kneel':
            parts.append(_part(L([(-0.09, 0.33), (0.075, 0.33), (0.17, 0.12), (0.09, 0.07), (-0.1, 0.1)]), z + 0.2,
                               'linen', 'body'))
        else:
            parts.append(_part(L([(-0.085, 0.45), (0.075, 0.45), (0.23, 0.4), (0.24, 0.3), (-0.08, 0.3)]), z + 0.2,
                               'linen', 'body'))
        det.append(L([(-0.075, 0.6), (0.068, 0.6)], dv))
    else:
        if seat is None:
            D = [(-0.088, 0.75), (0.08, 0.725), (0.07, 0.62), (0.075, 0.5), (0.09, 0.28), (a_f + 0.05, 0.06),
                 (a_b - 0.03, 0.06), (-0.07, 0.28), (-0.078, 0.5), (-0.082, 0.62)]
        elif seat == 'kneel':
            D = [(-0.09, 0.45), (0.08, 0.425), (0.07, 0.34), (0.2, 0.1), (0.16, 0.03), (-0.13, 0.03), (-0.1, 0.2)]
        else:
            D = [(-0.088, 0.57), (0.08, 0.545), (0.07, 0.45), (0.23, 0.41), (0.245, 0.3), (0.225, 0.06),
                 (0.15, 0.06), (0.15, 0.29), (-0.08, 0.3)]
        parts.append(_part(L(D), z + 0.2, 'linen', 'body'))
    # broad collar
    C = [(-0.11, 0.84), (-0.06, 0.77), (0.0, 0.755), (0.07, 0.77), (0.11, 0.84), (0.05, 0.858), (-0.05, 0.858)]
    parts.append(_part(L(C, dv), z + 0.25, 'gold', 'body'))
    det.append(L(smooth((-0.085, 0.82), (0.0, 0.785), (0.085, 0.82)), dv))
    # ---- head (neck origin at chin height)
    animal = head != 'human'
    h = 0.135 * H * (1.15 if animal else 1.0)
    neck = L([(0.02, 0.878 + dy_head)], dv)[0]
    parts.append(_part(L(capsule((0.0, 0.84), (0.03, 0.9), 0.04 if not animal else 0.045), dv), z + 0.1, skin, 'head'))
    hp, hd, ytop, eye, tip = head_parts(head, neck[0], neck[1] + 0.01 * H, h, face, crown, beard, z, sex, wig)
    if head_tilt:
        hp = [(rot(P, neck, head_tilt * face), g, r, t) for P, g, r, t in hp]
        hd = [rot(d, neck, head_tilt * face) for d in hd]
    parts += hp
    det += hd
    # ---- arms (front arm in front of the body, back arm behind)
    hf, hb = hands if hands is not None else POSES[pose]
    out = {}
    for nm, (S, Hd_, g) in (('b', ((-0.135, 0.8), hb, z - 0.5)), ('f', ((0.135, 0.8), hf, z + 0.6))):
        if pose == 'bound':
            S = (0.0, 0.8) if nm == 'b' else (0.02, 0.8)
            g = z - 0.5 - (0.1 if nm == 'b' else 0)
        Sw, Hw = L([S], dv)[0], L([Hd_], dv)[0]
        tight = True if pose in ('bound', 'carry') else ('write' if (pose == 'write' or hold == 'crook_flail')
                                                         else False)
        A, Hp, hand = _arm(Sw, Hw, 0.165 * H, 0.15 * H, 0.042 * H, 0.026 * H, tight)
        parts.append(_part(A, g, skin, 'arm_' + nm))
        parts.append(_part(hand, g, skin, 'arm_' + nm))
        out['hand_' + nm] = tuple(Hp)
    # ---- held things
    hfp, hbp = _A(out['hand_f']), _A(out['hand_b'])
    fw = np.array([face, 0.0])
    if hold == 'staff':
        top_ = hfp[1] - (0.42 if seat is None else 0.3) * H
        parts.append(_part(tube(_A([(hfp[0] + face * 0.01 * H, yb), (hfp[0] + face * 0.005 * H, top_)]),
                                0.016 * H), z + 0.7, 'wood', 'arm_f'))
    elif hold == 'spear':
        parts.append(_part(tube(_A([hbp - fw * 0.2 * H + (0, -0.05 * H), hfp + fw * 0.35 * H + (0, 0.12 * H)]),
                                0.014 * H), z + 0.7, 'wood', 'arm_f'))
    elif hold == 'palette':
        P = rot(_A([(-0.08, -0.018), (0.08, -0.018), (0.08, 0.018), (-0.08, 0.018)]) * H, (0, 0), -0.6 * face) + hbp
        parts.append(_part(P, z + 0.7, 'wood', 'arm_b'))
        parts.append(_part(tube(_A([hfp, hfp + (face * 0.06 * H, -0.08 * H)]), 0.008 * H), z + 0.7, 'wood', 'arm_f'))
    elif hold == 'jar':      # on the shoulder behind the head, steadied by the raised hand
        c = np.array([x - face * 0.17 * H, yb - (0.86 + dv + 0.1) * H])
        parts.append(_part(_sm([c + (-0.05 * H, 0.05 * H), c + (-0.06 * H, -0.03 * H), c + (-0.025 * H, -0.08 * H),
                                c + (0.025 * H, -0.08 * H), c + (0.06 * H, -0.03 * H), c + (0.05 * H, 0.05 * H)]),
                           z + 0.7, 'seat', 'arm_b'))
    elif hold == 'basket':
        c = np.array([x - face * 0.02 * H, ytop - 0.075 * H])
        parts.append(_part(arc(c[0], c[1], 0.13 * H, 0.075 * H, 0, 180, 14), z + 0.7, 'plant', 'arm_b'))
        for k in range(3):
            parts.append(_part(ellpoly(c[0] + (k - 1) * 0.07 * H, c[1] - 0.02 * H, 0.04 * H, 0.035 * H, 10), z + 0.65,
                               'gold', 'arm_b'))
    elif hold == 'tray':
        c = (hfp + hbp) / 2 + (0, -0.02 * H)
        parts.append(_part(_A([c + (-0.1 * H, 0), c + (0.1 * H, 0), c + (0.1 * H, 0.015 * H),
                                c + (-0.1 * H, 0.015 * H)]), z + 0.7, 'wood', 'arm_f'))
        for k in range(3):
            parts.append(_part(ellpoly(c[0] + (k - 1) * 0.06 * H, c[1] - 0.035 * H, 0.03 * H, 0.035 * H, 10),
                               z + 0.65, 'gold', 'arm_f'))
    elif hold == 'rope':
        det.append(smooth(hfp, hfp + (face * 0.12 * H, 0.1 * H), hfp + (face * 0.3 * H, 0.08 * H)))
    elif hold == 'crook_flail':
        parts += _crook_flail(hfp, H, face, z + 0.8)
    return dict(parts=parts, details=det, head=(neck[0], neck[1] - h * 0.5), top=ytop, neck=tuple(neck),
                eye=tuple(eye), tip=tip, x=x, yb=yb, H=H, face=face, **out)


def _crook_flail(c, H, face, g=0.8):
    """crook (hooked forward over the shoulder) and flail (three strands behind), as parts"""
    c = _A(c)
    k = smooth(c + (face * 0.01 * H, 0.07 * H), c, c + (-face * 0.01 * H, -0.12 * H), c + (face * 0.02 * H, -0.17 * H),
               c + (face * 0.055 * H, -0.15 * H), c + (face * 0.05 * H, -0.12 * H))
    out = [_part(tube(k, 0.016 * H), g, 'gold', 'arm_f')]
    b = c + (-face * 0.07 * H, -0.13 * H)
    out.append(_part(tube(_A([c + (face * 0.015 * H, 0.03 * H), b]), 0.014 * H), g, 'gold', 'arm_f'))
    for j in range(3):
        out.append(_part(tube(smooth(b, b + (-face * (0.035 + 0.01 * j) * H, (0.03 + 0.025 * j) * H),
                                     b + (-face * (0.05 + 0.012 * j) * H, (0.06 + 0.03 * j) * H)), 0.014 * H, 0.008 * H),
                         g, 'gold', 'arm_f'))
    return out


def mummy(x, yb, H, face=1, seated=False, crown='atef', lying=False, plinth=True, z=0, beard=True):
    """Osiris, lord of the dead: one closed wrapped outline, dark face and hands, crook and flail crossed"""
    parts, det = [], []
    L = lambda pts: _L(pts, x, yb, H, face)
    if lying:
        f = mummy(0, 0, H, 1, crown=None, plinth=False, z=z, beard=beard)
        ang = -math.pi / 2
        out_p = [(rot(P, (0, 0), ang) * [-face, 1], g, r, t) for P, g, r, t in f['parts']
                 if not (r == 'gold' and t == 'arm_f')]       # lying: hands crossed, no crook and flail
        out_d = [rot(d, (0, 0), ang) * [-face, 1] for d in f['details']]
        # centre it: the rotated figure spans u in [-H, 0] (head at -H); move so its middle sits on x, back on yb
        allp = np.vstack([P for P, *_ in out_p])
        dx = x - (allp[:, 0].min() + allp[:, 0].max()) / 2
        dyy = yb - allp[:, 1].max()
        out_p = [(P + (dx, dyy), g, r, t) for P, g, r, t in out_p]
        out_d = [d + (dx, dyy) for d in out_d]
        hx = x + face * 0.5 * H * 0.95
        return dict(parts=out_p, details=out_d, head=(hx, yb - 0.1 * H), top=yb - 0.25 * H, x=x, yb=yb, H=H,
                    face=face)
    if plinth and not seated:
        parts.append(_part(L([(-0.16, 0.0), (0.18, 0.0), (0.18, 0.045), (-0.16, 0.045)]), z - 2, 'seat', 'seat'))
    b = 0.045 if (plinth and not seated) else 0.0
    if seated:
        parts.append(_part(L([(-0.19, 0.0), (0.12, 0.0), (0.12, 0.31), (-0.19, 0.31)]), z - 2, 'seat', 'seat'))
        parts.append(_part(L([(-0.19, 0.31), (-0.13, 0.31), (-0.13, 0.46), (-0.19, 0.46)]), z - 2, 'seat', 'seat'))
        det.append(L([(-0.17, 0.03), (-0.17, 0.12), (-0.07, 0.12)]))
        B = [(-0.05, 0.69), (-0.11, 0.675), (-0.126, 0.62), (-0.11, 0.46), (-0.1, 0.31), (0.09, 0.31), (0.15, 0.3),
             (0.14, 0.08), (0.13, 0.0), (0.27, 0.0), (0.245, 0.05), (0.235, 0.3), (0.215, 0.41), (0.1, 0.43),
             (0.105, 0.52), (0.125, 0.62), (0.115, 0.675), (0.05, 0.69)]
        dv = -0.17
    else:
        B = [(-0.05, 0.862), (-0.11, 0.845), (-0.126, 0.79), (-0.11, 0.55), (-0.09, 0.25), (-0.084, 0.045),
             (0.12, 0.045), (0.112, 0.08), (0.08, 0.13), (0.082, 0.3), (0.1, 0.55), (0.125, 0.75), (0.118, 0.84),
             (0.05, 0.862)]
        B = [(u, v if v > 0.05 else b) for u, v in B]
        dv = 0.0
    parts.append(_part(L(_sm(B)), z, 'linen', 'body'))
    parts.append(_part(L([(-0.11, 0.84 + dv), (-0.06, 0.77 + dv), (0.0, 0.755 + dv), (0.07, 0.77 + dv),
                          (0.11, 0.84 + dv), (0.05, 0.858 + dv), (-0.05, 0.858 + dv)]), z + 0.25, 'gold', 'body'))
    for k in range(3):      # wrapping bands
        v = (0.62 - 0.17 * k) if not seated else (0.6 - 0.12 * k)
        det.append(L([(-0.11, v + (0 if not seated else 0)), (0.1, v - 0.01)]))
    # the crossed hands with crook and flail
    c = L([(0.05, 0.74 + dv)])[0]
    parts.append(_part(ellp(c[0] - face * 0.02 * H, c[1], 0.035 * H, 0.025 * H, 12), z + 0.6, 'osiris', 'arm_f'))
    parts.append(_part(ellp(c[0] + face * 0.025 * H, c[1] + 0.03 * H, 0.035 * H, 0.025 * H, 12), z + 0.6, 'osiris',
                       'arm_f'))
    parts += _crook_flail(c, H, face, z + 0.8)
    h = 0.135 * H
    neck = L([(0.02, 0.878 + dv)])[0]
    parts.append(_part(L(capsule((0.0, 0.84 + dv), (0.03, 0.9 + dv), 0.04)), z + 0.1, 'osiris', 'head'))
    hp, hd, ytop, eye, tip = head_parts('human', neck[0], neck[1] + 0.01 * H, h, face, crown, beard, z, 'm')
    hp = [(P, g, 'osiris' if r == 'skin_m' else r, t) for P, g, r, t in hp]
    parts += hp
    det += hd
    return dict(parts=parts, details=det, head=(neck[0], neck[1] - h / 2), top=ytop, neck=tuple(neck), x=x, yb=yb,
                H=H, face=face, hands=tuple(c))


def kite(x, y, s, face=1, wings='spread', z=0):
    """a kite (Isis / Nephthys): body length s, (x, y) = the body's centre; wedge tail (no fork)"""
    L = lambda pts: _Hd(pts, x, y, s, face)
    parts, det = [], []
    body = [(0.5, -0.04), (0.44, -0.12), (0.34, -0.15), (0.22, -0.1), (0.05, -0.08), (-0.3, -0.02), (-0.5, 0.0),
            (-0.8, -0.04), (-0.82, 0.07), (-0.5, 0.1), (-0.2, 0.13), (0.14, 0.1), (0.3, 0.03), (0.42, 0.02),
            (0.46, 0.06), (0.52, 0.02)]
    if wings == 'spread':
        far = [(0.18, -0.08), (0.3, -0.4), (0.48, -0.66), (0.72, -0.8), (0.66, -0.62), (0.7, -0.58), (0.6, -0.44),
               (0.58, -0.36), (0.44, -0.24), (0.3, -0.02)]
        near = [(0.12, -0.06), (-0.02, -0.4), (-0.24, -0.7), (-0.56, -0.9), (-0.5, -0.74), (-0.6, -0.68),
                (-0.48, -0.56), (-0.56, -0.48), (-0.4, -0.36), (-0.44, -0.24), (-0.2, -0.08), (-0.1, 0.06)]
        parts.append(_part(L(_sm(far)), z - 0.5, 'bird', 'wing'))
        parts.append(_part(L(_sm(body)), z, 'bird', 'body'))
        parts.append(_part(L(_sm(near)), z + 0.5, 'bird', 'wing'))
        for k in range(4):
            a = -0.12 - 0.12 * k
            det.append(L([(-0.05 - 0.1 * k, -0.12 - 0.12 * k), (-0.26 - 0.08 * k, a - 0.4 + 0.06 * k)]))
    else:
        parts.append(_part(L(_sm(body)), z, 'bird', 'body'))
        parts.append(_part(L(_sm([(0.2, -0.08), (-0.1, -0.12), (-0.55, -0.05), (-0.7, 0.02), (-0.3, 0.08),
                                  (0.1, 0.06)])), z + 0.5, 'bird', 'wing'))
    for k in (0, 1):            # legs: tucked (flying) or down (perched)
        lx = 0.02 + 0.08 * k
        det.append(L([(lx, 0.1), (lx - 0.04, 0.24 if wings == 'fold' else 0.18)]))
    det.append(L([(0.38, -0.1), (0.4, -0.08)]))
    det.append(L([(-0.5, 0.02), (-0.78, 0.02)]))
    return dict(parts=parts, details=det, head=tuple(L([(0.4, -0.06)])[0]), x=x, y=y, s=s, face=face,
                top=float(L(far if wings == 'spread' else body)[:, 1].min()))


def bier(x, yb, Lb, face=1, z=0):
    """lion bed, length Lb, feet on yb, head end toward face; anchors 'top' (board y) and 'head_end' x"""
    L = lambda pts: _L([(u - 0.5, v) for u, v in pts], x, yb, Lb, face)
    parts, det = [], []
    parts.append(_part(L([(0.0, 0.2), (1.0, 0.2), (1.0, 0.24), (0.0, 0.24)]), z, 'wood', 'body'))
    for u0 in (0.06, 0.86):         # lion legs with paws
        parts.append(_part(L([(u0, 0.205), (u0 + 0.075, 0.205), (u0 + 0.06, 0.12), (u0 + 0.065, 0.04),
                              (u0 + 0.09, 0.025), (u0 + 0.09, 0.0), (u0 + 0.0, 0.0), (u0 + 0.01, 0.05),
                              (u0 + 0.02, 0.12)]), z, 'wood', 'body'))
    parts.append(_part(L(_sm([(0.95, 0.22), (0.97, 0.34), (1.02, 0.38), (1.08, 0.37), (1.1, 0.33), (1.07, 0.31),
                              (1.04, 0.27), (1.02, 0.2)])), z + 0.2, 'wood', 'body'))
    det.append(L([(1.04, 0.34), (1.06, 0.345)]))
    parts.append(_part(tube(L(smooth((0.0, 0.22), (-0.04, 0.26), (-0.06, 0.34), (-0.03, 0.37))), 0.012 * Lb, 0.008 * Lb),
                       z, 'wood', 'body'))
    return dict(parts=parts, details=det, top=yb - 0.24 * Lb, x=x, yb=yb, L=Lb, face=face,
                head_end=x + face * 0.45 * Lb, foot_end=x - face * 0.45 * Lb)


def judge(x, yb, H, face=-1, z=0):
    """one squatting judge (a closed wrapped silhouette, feather on the head); H = the standing scale"""
    L = lambda pts: _L(pts, x, yb, H, face)
    B = [(-0.12, 0.0), (0.18, 0.0), (0.2, 0.08), (0.17, 0.2), (0.1, 0.3), (0.11, 0.44), (0.05, 0.52), (-0.06, 0.52),
         (-0.12, 0.44), (-0.15, 0.2)]
    parts = [_part(L(_sm(B)), z, 'linen', 'body')]
    neck = L([(0.02, 0.53)])[0]
    hp, hd, ytop, eye, tip = head_parts('human', neck[0], neck[1], 0.135 * H, face, 'judge', True, z, 'm')
    parts += hp
    return dict(parts=parts, details=hd + [L([(0.0, 0.3), (0.15, 0.26)])], top=ytop, x=x, yb=yb, H=H, face=face)


def scale_fig(x, yb, H, tilt=0.0, z=0):
    """the balance: post on a stepped base, beam, two pans on cords, a heart jar (left) and the Maat feather (right).
    H = the post's height. tilt (radians) tips the beam (+ = the right pan lower)."""
    parts, det = [], []
    parts.append(_part([(x - 0.16 * H, yb), (x + 0.16 * H, yb), (x + 0.12 * H, yb - 0.05 * H),
                        (x - 0.12 * H, yb - 0.05 * H)], z, 'wood', 'body'))
    parts.append(_part([(x - 0.022 * H, yb - 0.05 * H), (x + 0.022 * H, yb - 0.05 * H), (x + 0.016 * H, yb - H),
                        (x - 0.016 * H, yb - H)], z, 'wood', 'body'))
    top = np.array([x, yb - H])
    hw = 0.42 * H
    A, B = rot(_A([top + (-hw, 0), top + (hw, 0)]), top, tilt)
    parts.append(_part(tube(_A([A, B]), 0.022 * H), z + 0.2, 'wood', 'body'))
    parts.append(_part(ellpoly(top[0], top[1] - 0.02 * H, 0.04 * H, 0.03 * H, 12), z + 0.3, 'gold', 'body'))
    det.append(_A([top + (0, 0.02 * H), top + (0, 0.2 * H)]))      # the plumb line
    pans = []
    for P in (A, B):
        pb = P + (0, 0.48 * H)
        det.append(_A([P, pb + (-0.1 * H, 0)]))
        det.append(_A([P, pb + (0.1 * H, 0)]))
        parts.append(_part(arc(pb[0], pb[1], 0.13 * H, 0.05 * H, 0, 180, 14), z + 0.2, 'gold', 'body'))
        pans.append(tuple(pb))
    hp = _A(pans[0])        # the heart, as a small jar (an object, not a sign)
    parts.append(_part(_sm([hp + (-0.035 * H, 0), hp + (-0.05 * H, -0.06 * H), hp + (-0.03 * H, -0.1 * H),
                            hp + (0.03 * H, -0.1 * H), hp + (0.05 * H, -0.06 * H), hp + (0.035 * H, 0)]),
                       z + 0.3, 'seat', 'heart'))
    parts.append(_part([hp + (-0.022 * H, -0.1 * H), hp + (0.022 * H, -0.1 * H), hp + (0.028 * H, -0.125 * H),
                        hp + (-0.028 * H, -0.125 * H)], z + 0.3, 'seat', 'heart'))
    fp = _A(pans[1])
    parts.append(_part(_sm([fp + (-0.01 * H, 0), fp + (-0.05 * H, -0.1 * H), fp + (-0.045 * H, -0.2 * H),
                            fp + (-0.005 * H, -0.23 * H), fp + (0.012 * H, -0.12 * H), fp + (0.012 * H, 0)]),
                       z + 0.3, 'feather', 'feather'))
    det.append(_A([fp + (0, 0), fp + (-0.03 * H, -0.2 * H)]))
    return dict(parts=parts, details=det, x=x, yb=yb, H=H, top=yb - H, pans=pans, beam=(tuple(A), tuple(B)))


def kiosk(x, yb, w, h, z=0):
    """Osiris's kiosk: a shrine of two slender papyrus columns on a dais, cavetto cornice with a row of small bumps"""
    parts, det = [], []
    parts.append(_part(cards._rect(x - w / 2 - 20, yb - 22, x + w / 2 + 20, yb), z, 'wood', 'seat'))
    for cx in (x - w / 2, x + w / 2):
        parts.append(_part([(cx - 9, yb - 22), (cx + 9, yb - 22), (cx + 7, yb - h + 40), (cx - 7, yb - h + 40)], z,
                           'wood', 'body'))
        parts.append(_part(_sm([(cx - 8, yb - h + 42), (cx - 24, yb - h + 16), (cx - 20, yb - h + 6),
                                (cx + 20, yb - h + 6), (cx + 24, yb - h + 16), (cx + 8, yb - h + 42)]), z + 0.1,
                           'plant', 'body'))
    y0 = yb - h + 6
    parts.append(_part([(x - w / 2 - 30, y0), (x + w / 2 + 30, y0), (x + w / 2 + 40, y0 - 34),
                        (x - w / 2 - 40, y0 - 34)], z + 0.2, 'gold', 'body'))
    n = int(w / 26)
    for k in range(n + 1):
        bx = x - w / 2 + k * w / n
        parts.append(_part(_sm([(bx - 8, y0 - 34), (bx - 7, y0 - 46), (bx, y0 - 54), (bx + 7, y0 - 46),
                                (bx + 8, y0 - 34)]), z + 0.25, 'gold', 'body'))
    det.append(_A([(x - w / 2 - 34, y0 - 12), (x + w / 2 + 34, y0 - 12)]))
    return dict(parts=parts, details=det, x=x, yb=yb, inner=(x - w / 2 + 12, y0, x + w / 2 - 12, yb - 22),
                floor=yb - 22, top=y0 - 54)


def offering_table(x, yb, s, z=0):
    """a pedestal stand with a tray of loaves, a jar and a lotus"""
    parts, det = [], []
    parts.append(_part([(x - 0.06 * s, yb), (x + 0.06 * s, yb), (x + 0.03 * s, yb - 0.4 * s), (x + 0.12 * s,
                        yb - 0.45 * s), (x - 0.12 * s, yb - 0.45 * s), (x - 0.03 * s, yb - 0.4 * s)], z, 'wood', 'body'))
    for k in range(4):
        parts.append(_part(ellpoly(x + (k - 1.5) * 0.06 * s, yb - 0.5 * s - (k % 2) * 0.05 * s, 0.035 * s, 0.05 * s,
                                   12), z + 0.2, 'gold', 'body'))
    parts.append(_part(_sm([(x - 0.02 * s, yb - 0.55 * s), (x - 0.1 * s, yb - 0.7 * s), (x, yb - 0.76 * s),
                            (x + 0.1 * s, yb - 0.7 * s), (x + 0.02 * s, yb - 0.55 * s)]), z + 0.3, 'plant', 'body'))
    return dict(parts=parts, details=det, top=yb - 0.76 * s)


def papyrus_clump(x, yb, s, z=0, n=5, seed=2):
    """papyrus stems with umbels (a plant, not a sign)"""
    rng = np.random.default_rng(seed)
    parts, det = [], []
    for k in range(n):
        dx = (k - (n - 1) / 2) * 0.09 * s
        top = (x + dx * 2.2, yb - s * rng.uniform(0.8, 1.0))
        parts.append(_part(tube(_A([(x + dx, yb), top]), 0.02 * s, 0.012 * s), z, 'plant', 'body'))
        a = math.atan2(top[1] - yb, top[0] - x - dx)
        U = _A([(0, 0), (0.1, -0.07), (0.115, -0.03), (0.12, 0.0), (0.115, 0.03), (0.1, 0.07)]) * s
        parts.append(_part(rot(U, (0, 0), a) + top, z + 0.1, 'plant', 'body'))
    return dict(parts=parts, details=det)


def water(x0, x1, y0, y1, amp=7, per=28, gap=18):
    """zigzag water lines (pictorial water, as in reliefs) filling the band"""
    out = []
    y = y0 + gap / 2
    k = 0
    while y < y1:
        xs = np.arange(x0 + (per / 2 if k % 2 else 0), x1 + 1, per / 2)
        ys = y + np.where(np.arange(len(xs)) % 2 == 0, -amp / 2, amp / 2)
        out.append(np.stack([xs, ys], 1))
        y += gap
        k += 1
    return out


def merge(*figs):
    """several figures as one (their parts keep their groups)"""
    return dict(parts=[p for f in figs for p in f['parts']], details=[d for f in figs for d in f['details']])


# =================================================================== outlines (shared by the wall and the papyrus)
def _outward(P):
    """per-point outward normals of a closed polygon (resampled)"""
    N = cards._normals(P)
    m = np.linspace(0, len(P) - 1, min(9, len(P))).astype(int)
    probe = P[m] + N[m] * 2.0
    if stone._inside(probe, P).mean() > 0.5:
        N = -N
    return N


def outline_runs(parts, step=3.0):
    """the visible outline runs of a figure: each part's edge except where it lies inside a part of its own or a
    nearer group. -> [(points, outward normals)]"""
    gp = [(_A(p[0]), p[1]) for p in parts if p is not None and len(p[0]) >= 3]
    runs = []
    for i, (P, g) in enumerate(gp):
        Q = cards._resample(np.vstack([P, P[:1]]), step)
        N = _outward(Q)
        keep = np.ones(len(Q), bool)
        b0 = Q.min(0) - 1
        b1 = Q.max(0) + 1
        for j, (Pj, gj) in enumerate(gp):
            if j == i or gj < g:
                continue
            if (Pj[:, 0].max() < b0[0] or Pj[:, 0].min() > b1[0] or Pj[:, 1].max() < b0[1] or
                    Pj[:, 1].min() > b1[1]):
                continue
            keep &= ~stone._inside(Q, Pj)
        for a_, b_ in cards._runs(keep):
            if b_ - a_ >= 3:
                runs.append((Q[a_:b_], N[a_:b_]))
    return runs


# =================================================================== THE WALL: sunk relief on limestone
def wall_slab(sk, rect, t0=None, dur=1.0, seed=1, joints=True):
    """the limestone wall: a pale wash, masonry joints (courses with staggered vertical joints), stains and pits,
    the raking light (lighter upper left, a shade darker lower right), a worn ink edge."""
    T0 = cards._t(sk, t0)
    L = sk.layer
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = rect
    O = stone.worn_rect(x0, y0, x1, y1, seed=seed, amp=4.0, r=6, step=40)
    sk.occ(O, dur=0.2)
    sk.add(np.vstack([O, O[:1]]), w=2.4, a=0.8, wob=0.4, dur=dur * 0.35)
    sk.wash(O, LIMESTONE, a=0.75, dur=dur * 0.5, delay=dur * 0.2)
    sk.wash(O, SAND, a=0.16, dur=dur * 0.5, delay=dur * 0.3)
    # raking light: a lift toward the upper left, a soft shade toward the lower right
    sk.wash(_A([(x0, y0), (x0 + (x1 - x0) * 0.62, y0), (x0, y0 + (y1 - y0) * 0.7)]), HIC, a=0.28, dur=dur * 0.5,
            delay=dur * 0.4)
    sk.wash(_A([(x1, y1), (x1 - (x1 - x0) * 0.55, y1), (x1, y1 - (y1 - y0) * 0.6)]), UMBERW, a=0.1, dur=dur * 0.5,
            delay=dur * 0.4)
    sk.on(L + 0.05)
    if joints:      # courses of blocks: faint thin joints, the figures are cut across them
        nrow = max(2, int(round((y1 - y0) / 260)))
        ys = np.linspace(y0, y1, nrow + 1)[1:-1] + rng.uniform(-14, 14, nrow - 1)
        yy = [y0] + list(ys) + [y1]
        for k, y in enumerate(ys):
            sk.add(smooth((x0 + 4, y), ((x0 + x1) / 2, y + rng.uniform(-2, 2)), (x1 - 4, y + rng.uniform(-2, 2))),
                   w=1.1, a=0.32, wob=0.6, dur=dur * 0.08)
        for k in range(len(yy) - 1):
            xx = x0 + rng.uniform(150, 420)
            while xx < x1 - 120:
                sk.add(seg((xx, yy[k] + 3), (xx + rng.uniform(-3, 3), yy[k + 1] - 3)), w=1.1, a=0.3, wob=0.5,
                       dur=0.06)
                xx += rng.uniform(380, 640)
    # stains and small pits
    for k in range(14):
        cx, cy = rng.uniform(x0 + 30, x1 - 30), rng.uniform(y0 + 30, y1 - 30)
        r = rng.uniform(20, 70)
        sk.items.append(('w', cards._rpoly(cx, cy, r, r * rng.uniform(0.4, 0.9), rng, n=9, jit=0.3), tuple(SAND),
                         0.18, sk.layer, T0 + dur * rng.uniform(0.3, 0.8), dur * 0.4))
    for k in range(70):
        p = (rng.uniform(x0 + 10, x1 - 10), rng.uniform(y0 + 10, y1 - 10))
        sk.items.append(('s', _A([p, (p[0] + rng.uniform(0.8, 2.4), p[1] + rng.uniform(0.4, 1.6))]),
                         rng.uniform(1.2, 2.2), rng.uniform(0.2, 0.42), sk.layer, T0 + dur * rng.uniform(0.4, 0.9),
                         0.04))
    sk.on(L)
    sk.t = T0 + dur
    return dict(rect=rect)


def _incised_rule(sk, x0, x1, y, t, d, w=2.0):
    """an incised horizontal rule: a dark upper lip (shadow) with a lit lower lip"""
    L = sk.layer
    sk.items.append(('s', sk.wobble(seg((x0, y), (x1, y + 0.8)), 0.3), w, 0.78, L, t, d))
    sk.items.append(('w', cards._rect(x0, y - 1, x1, y + 3.5), tuple(HIC), 0.5, L, t + d * 0.6, 0.4))


def registers(sk, rect, n=3, t0=None, dur=0.6, ys=None, margin=34):
    """ruled registers inside rect: n bands separated by double incised rules; ys = explicit band edges.
    Returns [(y_top, y_base)] (y_base = the ruled baseline the figures stand on)."""
    T0 = cards._t(sk, t0)
    x0, y0, x1, y1 = rect
    xa, xb = x0 + margin, x1 - margin
    if ys is None:
        ys = list(np.linspace(y0 + margin, y1 - margin, n + 1))
    out = []
    sk.on(sk.layer + 1)
    k = 0
    tt = T0
    for i, y in enumerate(ys):
        _incised_rule(sk, xa, xb, y, tt, dur / len(ys) * 0.9)
        if 0 < i < len(ys) - 1:
            _incised_rule(sk, xa, xb, y + 12, tt + 0.05, dur / len(ys) * 0.9, w=1.6)
        tt += dur / len(ys)
    for a, b in zip(ys[:-1], ys[1:]):
        out.append((a + (12 if a != ys[0] else 0), b))
    for xv in (xa, xb):     # the panel's side rules
        sk.items.append(('s', sk.wobble(seg((xv, ys[0]), (xv, ys[-1])), 0.3), 2.0, 0.75, sk.layer, T0, dur * 0.5))
    sk.on(sk.layer - 1)
    sk.t = T0 + dur
    return out


def _band(P, N, sel, w, inward=True):
    """a strip along the run P on the inside (-N) of width w*sel"""
    I = P - N * (w * sel)[:, None]
    return np.vstack([P, I[::-1]])


def sink(sk, fig, t0=None, dur=1.6, depth=1.0, line=2.0, a=0.88):
    """cut a figure (or a list of figures) in SUNK RELIEF: the incised outline; inside it the floor a shade below
    the surface; a shadow inside the upper-left walls of the cut, light on the lower-right walls; inner details as
    fine incisions. Layers: sk.layer + 2 .. + 2.4."""
    if isinstance(fig, (list, tuple)):
        T0 = cards._t(sk, t0)
        n = len(fig)
        for k, f in enumerate(fig):
            sink(sk, f, T0 + dur * k / n, dur / n, depth, line, a)
        sk.t = T0 + dur
        return
    T0 = cards._t(sk, t0)
    L0 = sk.layer
    Lw = math.floor(L0) + 2
    runs = outline_runs(fig['parts'])
    tot = sum(ink2.plen(P) for P, N in runs) or 1.0
    t = T0
    W = 6.5 * depth
    for P, N in runs:
        d = dur * 0.6 * ink2.plen(P) / tot
        face_l = np.clip(N @ LIGHT, 0, 1)          # walls whose edge faces the light: their wall is in shadow
        face_d = np.clip(-(N @ LIGHT), 0, 1)
        sk.items.append(('s', sk.wobble(P, 0.3), line, a, Lw + 0.3, t, max(0.03, d)))
        if face_l.max() > 0.15:      # the deeper, darker lip on the shadowed side
            for a_, b_ in cards._runs(face_l > 0.25):
                if b_ - a_ > 2:
                    sk.items.append(('s', P[a_:b_], line + 1.3, a * 0.9, Lw + 0.3, t + d * a_ / len(P),
                                     max(0.03, d * (b_ - a_) / len(P))))
            sk.items.append(('w', _band(P, N, face_l ** 0.8, W), tuple(DARK), 0.42, Lw + 0.1, T0 + dur * 0.55,
                             dur * 0.35))
        if face_d.max() > 0.15:
            sk.items.append(('w', _band(P, N, face_d ** 0.8, W * 0.6), tuple(HIC), 0.55, Lw + 0.15, T0 + dur * 0.6,
                             dur * 0.35))
        t += d * 0.95
    for P, g, r, tg in fig['parts']:       # the sunk floor, a shade below the surface
        sk.items.append(('w', _A(P), tuple(UMBERW), 0.07, Lw, T0 + dur * 0.5, dur * 0.4))
    tin = T0 + dur * 0.62
    dets = fig['details']
    for D in dets:
        D = _A(D)
        if len(D) < 2:
            continue
        sk.items.append(('s', sk.wobble(D, 0.25), 1.3, 0.7, Lw + 0.3, tin, max(0.04, dur * 0.05)))
        tin += dur * 0.3 / max(1, len(dets))
    sk.t = T0 + dur


def text_columns(sk, x0, y0, x1, y1, n, mode='empty', t0=None, dur=0.8, seed=5, w=1.4):
    """ruled vertical text columns, EMPTY or filled with plain short horizontal dashes (nothing written)"""
    T0 = cards._t(sk, t0)
    rng = np.random.default_rng(seed)
    L = math.floor(sk.layer) + 2.35
    xs = np.linspace(x0, x1, n + 1)
    for k, x in enumerate(xs):
        sk.items.append(('s', sk.wobble(seg((x, y0), (x, y1)), 0.3), w, 0.7, L, T0 + dur * 0.4 * k / n, dur * 0.2))
        sk.items.append(('w', cards._rect(x + 0.5, y0, x + 3, y1), tuple(HIC), 0.4, L, T0 + dur * 0.5, 0.3))
    if mode == 'dash':
        cw = xs[1] - xs[0]
        for k in range(n):
            y = y0 + cw * 0.5
            while y < y1 - cw * 0.3:
                ww = cw * rng.uniform(0.3, 0.55)
                cx = (xs[k] + xs[k + 1]) / 2 + rng.uniform(-cw * 0.06, cw * 0.06)
                sk.items.append(('s', seg((cx - ww / 2, y), (cx + ww / 2, y)), 1.6, 0.6, L,
                                 T0 + dur * (0.45 + 0.5 * rng.uniform()), 0.05))
                y += cw * rng.uniform(0.5, 0.8)
    sk.t = T0 + dur


# ------------------------------------------------------------------- wall scenes (each in a band x0..x1, top..base)
def _sc_king(x0, x1, top, base, cols):
    H = (base - top) * 0.92 / 0.82 * 0.98
    H = min(H, (base - top) / 0.96)
    k = eg_figure(x0 + (x1 - x0) * 0.2, base, H * 1.1, 1, 'human', 'double', 'm', 'staff', seat='throne', beard=True,
                  hold='crook_flail', hands=((0.24, 0.64), (-0.14, 0.47)))
    k['details'] = [d for d in k['details']]
    tab = offering_table(x0 + (x1 - x0) * 0.37, base, H * 0.75)
    b1 = eg_figure(x0 + (x1 - x0) * 0.52, base, H * 0.95, -1, 'human', None, 'm', 'offer', hold='tray', z=10)
    b2 = eg_figure(x0 + (x1 - x0) * 0.66, base, H * 0.95, -1, 'human', None, 'f', 'carry', hold='basket', z=20,
                   hands=((0.13, 0.5), (0.06, 1.07)))
    b3 = eg_figure(x0 + (x1 - x0) * 0.8, base, H * 0.95, -1, 'human', None, 'm', 'adore', z=30)
    figs = {'king': k, 'table': tab, 'bearer1': b1, 'bearer2': b2, 'bearer3': b3}
    colr = (x0 + (x1 - x0) * 0.87, top + 14, x1 - 20, base - 14) if cols else None
    return figs, colr


def _sc_kites(x0, x1, top, base, cols):
    h = base - top
    Lb = min((x1 - x0) * 0.42, h * 1.2)
    cx = (x0 + x1) / 2
    b = bier(cx, base, Lb, 1)
    o = mummy(cx, b['top'] - 1, Lb * 0.8, 1, lying=True, z=5)
    s = Lb * 0.3
    ky = max(top + s * 0.95, b['top'] - Lb * 0.8 * 0.26 - s * 0.3)
    k1 = kite(b['head_end'] - Lb * 0.12, ky, s, -1, z=10)
    k2 = kite(b['foot_end'] + Lb * 0.14, ky, s, 1, z=20)
    figs = {'bier': b, 'osiris': o, 'kite_head': k1, 'kite_foot': k2}
    colr = (x0 + 40, top + 14, x0 + (x1 - x0) * 0.2, base - 14) if cols else None
    return figs, colr


def _sc_nedyt(x0, x1, top, base, cols):
    h = base - top
    w = x1 - x0
    H = min(h * 0.86, w * 0.42)
    o = mummy(x0 + w * 0.45, base - 2, H * 0.95, -1, lying=True, crown=None)
    xs = np.vstack([P for P, *_ in o['parts']])[:, 0]
    isis = eg_figure(xs.min() - H * 0.2, base, H, 1, 'human', 'isis', 'f', 'mourn', seat='kneel', z=10)
    neph = eg_figure(xs.max() + H * 0.2, base, H, -1, 'human', 'nephthys', 'f', 'mourn', seat='kneel', z=20)
    pc = papyrus_clump(x0 + w * 0.9, base, h * 0.55, z=30)
    pc['details'] += water(x0 + w * 0.82, x1 - 8, base - h * 0.12, base - 4, amp=6, per=24, gap=14)
    figs = {'osiris': o, 'isis': isis, 'nephthys': neph, 'papyrus': pc}
    colr = (x0 + 30, top + 14, x0 + w * 0.07, base - 14) if cols else None
    return figs, colr


def _sc_trial(x0, x1, top, base, cols):
    h = base - top
    H = h * 0.8
    w = x1 - x0
    geb = eg_figure(x0 + w * 0.78, base, H * 1.05, -1, 'human', 'red', 'm', 'staff', seat='throne', beard=True,
                    hold='staff', z=0)
    thoth = eg_figure(x0 + w * 0.6, base, H, -1, 'ibis', None, 'm', 'write', hold='palette', z=10)
    seth = eg_figure(x0 + w * 0.42, base, H, -1, 'set', None, 'm', 'bound', seat='kneel', z=20)
    horus = eg_figure(x0 + w * 0.27, base, H, 1, 'falcon', 'double', 'm', 'lead', hold='rope', z=30)
    figs = {'geb': geb, 'thoth': thoth, 'set': seth, 'horus': horus}
    colr = (x0 + 40, top + 14, x0 + w * 0.15, base - 14) if cols else None
    return figs, colr


def _sc_offering(x0, x1, top, base, cols):
    h = base - top
    H = min(h * 0.7, (x1 - x0) * 0.2)
    w = x1 - x0
    spec = [('m', 'offer', 'tray', None), ('f', 'carry', 'basket', ((0.13, 0.5), (0.06, 1.07))),
            ('m', 'carry', 'jar', ((0.13, 0.5), (-0.1, 0.99))), ('f', 'adore', None, None), ('m', 'offer', 'tray', None)]
    figs = {}
    for k, (sx, pose, hold, hands) in enumerate(spec):
        figs['bearer%d' % (k + 1)] = eg_figure(x0 + w * (0.17 + 0.15 * k), base, H, 1, 'human', None, sx, pose,
                                               hold=hold, hands=hands, z=10 * k)
    colr = (x0 + w * 0.88, top + 14, x1 - 30, base - 14) if cols else None
    return figs, colr


SCENES = {'king': _sc_king, 'kites': _sc_kites, 'nedyt': _sc_nedyt, 'trial': _sc_trial, 'offering': _sc_offering}


def wall(sk, variant='empty', t0=0.0, dur=5.0, rect=(40, 30, 1880, 1050), seed=1, cols=True, col_mode='empty'):
    """the limestone wall in sunk relief (S1); see the module docstring for variants and anchors"""
    T0 = cards._t(sk, t0)
    L = sk.layer
    x0, y0, x1, y1 = rect
    wall_slab(sk, rect, T0, dur * 0.22, seed=seed)
    if variant == 'empty':
        regs = registers(sk, rect, 3, T0 + dur * 0.2, dur * 0.12)
        names = ['king', None, 'kites']
    elif variant in ('king', 'offering'):     # two registers: the scene over a procession of bearers
        regs = registers(sk, rect, 2, T0 + dur * 0.2, dur * 0.1)
        names = [variant, 'offering']
    else:
        regs = registers(sk, rect, 1, T0 + dur * 0.2, dur * 0.08)
        names = [variant]
    out = dict(rect=rect, registers=regs, figs={})
    sk.on(L)
    t = T0 + dur * 0.34
    per = dur * 0.6 / max(1, sum(1 for n in names if n))
    for (top, base), nm in zip(regs, names):
        if nm is None:
            out['empty'] = (x0 + 34, top, x1 - 34, base)
            continue
        figs, colr = SCENES[nm](x0 + 34, x1 - 34, top, base, cols)
        if colr:
            ncol = max(2, int((colr[2] - colr[0]) / 58))
            text_columns(sk, colr[0], colr[1], colr[2], colr[3], ncol, col_mode, t, per * 0.25, seed=seed + 3)
        sink(sk, list(figs.values()), t + per * 0.1, per * 0.9)
        out['figs'].update(figs)
        t += per
    sk.on(L)
    sk.t = T0 + dur
    return out


def empty_register(sk, t0=0.0, dur=5.0, rect=(40, 30, 1880, 1050), seed=1, cols=True):
    """THE EMPTY REGISTER (design 4): three registers; upper: the king enthroned; middle: dressed stone with nothing
    cut in it; lower: two kites over the bier. Returns wall() anchors, 'empty' = the middle band's rect."""
    return wall(sk, 'empty', t0, dur, rect, seed, cols)


# =================================================================== THE PAPYRUS skin (S9 tribunal, S11 Duat)
def _torn(xa, xb, y, rng, amp=5.0, step=14.0, bites=3):
    """a torn horizontal edge from xa to xb near y (small jitter and a few deeper bites)"""
    xs = np.arange(xa, xb + step, step)
    ys = y + np.cumsum(rng.normal(0, amp * 0.35, len(xs)))
    ys = y + (ys - y) * 0.5 + rng.uniform(-amp, amp, len(xs)) * 0.4
    ys = np.clip(ys, y - amp * 1.6, y + amp * 1.6)
    for k in range(bites):
        c = rng.uniform(xa, xb)
        ys += 3.2 * amp * np.exp(-((xs - c) / rng.uniform(25, 60)) ** 2) * rng.choice([-1, 1])
    return np.stack([xs, ys], 1)


def papyrus_ground(sk, x0, x1, y0, y1, t0=None, dur=1.2, seed=1, umber=0.0, borders=True, joins=True):
    """a long papyrus strip: ground wash, crossed fibres (horizontal over vertical), sheet joins, torn top and bottom
    edges and ragged ends, a soft shadow under it, two painted border rules. Returns {'rect', 'inner' (inside the
    border rules), 'outline'}."""
    T0 = cards._t(sk, t0)
    L = sk.layer
    rng = np.random.default_rng(seed)
    top = _torn(x0, x1, y0, rng, 5, 16, max(2, int((x1 - x0) / 900)))
    bot = _torn(x0, x1, y1, rng, 5, 16, max(2, int((x1 - x0) / 900)))[::-1]
    right = np.stack([x1 + rng.uniform(-6, 6, 12), np.linspace(y0, y1, 12)], 1)
    left = np.stack([x0 + rng.uniform(-6, 6, 12), np.linspace(y1, y0, 12)], 1)
    O = np.vstack([top, right, bot, left])
    sk.on(L)
    sk.wash(O + (6, 9), UMBERW, a=0.22, dur=dur * 0.4)
    sk.occ(O, dur=0.15)
    sk.add(np.vstack([O, O[:1]]), w=1.6, a=0.55, wob=0.3, dur=dur * 0.3)
    sk.wash(O, PAPYRUS, a=0.8, dur=dur * 0.5, delay=dur * 0.1)
    if umber > 0:
        sk.wash(O, UMBERW, a=min(0.9, umber), dur=dur * 0.5, delay=dur * 0.15)
    sk.on(L + 1)
    ta = T0 + dur * 0.3
    fa = 0.1 + 0.08 * min(1.0, umber)
    x = x0 + rng.uniform(0, 9)
    while x < x1:                                                 # the under layer: vertical fibres (faint, uneven)
        ya, yb_ = y0 + rng.uniform(2, 60), y1 - rng.uniform(2, 60)
        sk.items.append(('s', _A([(x, ya), (x + rng.uniform(-3, 3), yb_)]), rng.uniform(0.7, 1.5),
                         fa * 0.6 * rng.uniform(0.2, 1.0), sk.layer, ta + dur * 0.2 * rng.uniform(), 0.15))
        x += rng.uniform(5, 22)
    y = y0 + 5
    while y < y1 - 3:                                             # the top layer: horizontal fibres, uneven strips
        xa = x0 + rng.uniform(0, 60)
        while xa < x1 - 20:
            xb = min(x1 - 4, xa + rng.uniform(200, 1100))
            yy = y + rng.uniform(-1.5, 1.5)
            sk.items.append(('s', _A([(xa, yy), ((xa + xb) / 2, yy + rng.uniform(-1.5, 1.5)), (xb, yy)]),
                             rng.uniform(0.7, 1.9), fa * rng.uniform(0.25, 1.0), sk.layer,
                             ta + dur * 0.3 * rng.uniform(), 0.15))
            xa = xb + rng.uniform(10, 120)
        y += rng.uniform(3.5, 12)
    if joins:       # sheet joins (kollemata): a slightly darker overlap band
        for xj in np.arange(x0 + rng.uniform(500, 900), x1 - 200, rng.uniform(1000, 1250)):
            sk.items.append(('w', cards._rect(xj, y0 + 4, xj + 22, y1 - 4), tuple(SAND), 0.35, sk.layer,
                             ta + dur * 0.3, 0.4))
            sk.items.append(('s', _A([(xj, y0 + 6), (xj + 1, y1 - 6)]), 1.0, 0.25, sk.layer, ta + dur * 0.3, 0.2))
    inner = (x0 + 20, y0 + 22, x1 - 20, y1 - 22)
    if borders:     # two painted border rules (an ochre band between two thin ink lines), top and bottom
        sk.on(L + 2)
        for yb_, sgn in ((y0 + 16, 1), (y1 - 16, -1)):
            sk.items.append(('w', cards._rect(x0 + 16, yb_ - 4, x1 - 16, yb_ + 4), tuple(OCHRE), 0.6, sk.layer,
                             T0 + dur * 0.55, 0.4))
            for dy in (-5, 5):
                sk.items.append(('s', sk.wobble(seg((x0 + 16, yb_ + dy), (x1 - 16, yb_ + dy)), 0.4), 1.3, 0.75,
                                 sk.layer, T0 + dur * 0.5, dur * 0.4))
        inner = (x0 + 20, y0 + 30, x1 - 20, y1 - 30)
    sk.on(L)
    sk.t = T0 + dur
    return dict(rect=(x0, y0, x1, y1), inner=inner, outline=O)


def _paint_col(role):
    return ROLE.get(role) or None


def fig_items(fig, L, line=2.4, a=0.95, neat=False):
    """a flat painted figure as dynamic items (paper fill per depth group, its paint, ink fills, then the outline)"""
    out = []
    groups = sorted(set(p[1] for p in fig['parts']))
    rank = {g: k for k, g in enumerate(groups)}
    for P, g, role, tag in fig['parts']:
        Ls = L + 0.1 + min(0.6, rank[g] * 0.02)
        out.append(('f', P, 1.0, Ls))
        c = _paint_col(role)
        if c:
            col, al = c
            if col == 'ink':
                out.append(('k', P, al, Ls))
            else:
                out.append(('w', P, tuple(col), al, Ls))
    for P, N in outline_runs(fig['parts'], 3.0 if not neat else 2.5):
        out.append(('s', P, line, a, L + 0.8))
    for D in fig['details']:
        if len(D) >= 2:
            out.append(('s', _A(D), line * 0.55, a * 0.85, L + 0.8))
    return out


def paint(sk, fig, t0=None, dur=1.2, line=2.4, neat=False):
    """paint a figure (or a list) flat on the papyrus: each part gets its paper fill at the moment its outline begins
    (no translucent figures), the outline inks in, then the flat colour floods in. Layers sk.layer + 0.1 .. + 0.8."""
    if isinstance(fig, (list, tuple)):
        T0 = cards._t(sk, t0)
        for k, f in enumerate(fig):
            paint(sk, f, T0 + dur * k / len(fig), dur / len(fig), line, neat)
        sk.t = T0 + dur
        return
    T0 = cards._t(sk, t0)
    L = math.floor(sk.layer)
    its = fig_items(fig, L, line, neat=neat)
    strokes = [it for it in its if it[0] == 's']
    tot = sum(ink2.plen(it[1]) for it in strokes) or 1.0
    t = T0 + 0.02
    for it in its:
        if it[0] == 'f':
            sk.items.append(it + (T0, 0.08))
        elif it[0] in ('w', 'k'):
            sk.items.append(it + (T0 + dur * 0.55, dur * 0.4))
        else:
            d = dur * 0.55 * ink2.plen(it[1]) / tot
            sk.items.append(('s', sk.wobble(it[1], 0.3), it[2], it[3], it[4], t, max(0.03, d)))
            t += d * 0.92
    sk.t = T0 + dur


def rig(**base):
    """a figure builder for puppets: rig(x=.., yb=.., H=.., head='set', ...)(**overrides) -> eg_figure(...)
    (mummy=True builds mummy(...) instead)"""
    def b(**k):
        kw = dict(base, **k)
        if kw.pop('mummy', False):
            kw.pop('hands', None); kw.pop('head_tilt', None)
            return mummy(**kw)
        return eg_figure(**kw)
    return b


def puppet(builder, L, motion='argue', t_on=0.0, period=1.6, amp=1.0, t_off=None, line=2.4):
    """shadow-puppet motion for S.dyn: f(u) -> items. motion: 'argue' | 'nod' | 'lean' | 'walk' | 'turn' | 'rise',
    combined with '+'. The figure is drawn solid from its first frame; motion runs from t_on (to t_off)."""
    ms = motion.split('+')

    def f(u):
        k = {}
        uu = u - t_on
        if t_off is not None:
            uu = min(uu, t_off - t_on)
        on = uu > 0
        ph = 2 * math.pi * max(0.0, uu) / period
        base = builder()
        if 'argue' in ms and on:
            s_ = 0.5 - 0.5 * math.cos(ph)
            k['hands'] = ((0.36 - 0.06 * s_ * amp, 0.8 - 0.18 * s_ * amp), POSES.get('stand')[1])
        if 'nod' in ms and on:
            k['head_tilt'] = 0.14 * amp * max(0.0, math.sin(ph))
        if 'turn' in ms and on:
            k['face'] = -base['face']
        fig = builder(**k) if k else base
        parts, det = fig['parts'], fig['details']
        dx, dy, ang = 0.0, 0.0, 0.0
        if 'walk' in ms and on:
            dx = amp * uu * base['face']
            dy = -abs(math.sin(ph)) * 4
        if 'lean' in ms and on:
            ang = 0.06 * amp * math.sin(ph) * base['face']
        if 'rise' in ms and on:
            dy = -0.12 * base['H'] * max(0.0, math.sin(min(math.pi, ph / 2)))
        if dx or dy or ang:
            c = (base['x'], base['yb'])
            tf = (lambda P: rot(P, c, ang) + (dx, dy)) if ang else (lambda P: _A(P) + (dx, dy))
            fig = dict(fig, parts=[(tf(P), g, r, t) for P, g, r, t in parts], details=[tf(d) for d in det])
        return fig_items(fig, L, line)
    return f


def _boat(x, yb, Lb, face=1, z=0):
    """a papyrus skiff / ferry: long hull curving up at both ends (papyrus-bundle ends)"""
    L = lambda pts: _L([(u - 0.5, v) for u, v in pts], x, yb, Lb, face)
    hull = [(0.0, 0.2), (0.06, 0.1), (0.2, 0.02), (0.8, 0.02), (0.94, 0.1), (1.02, 0.24), (1.0, 0.25), (0.9, 0.14),
            (0.8, 0.09), (0.2, 0.09), (0.08, 0.15), (0.02, 0.22)]
    det = [L([(u, 0.03), (u - 0.01, 0.09)]) for u in np.linspace(0.18, 0.82, 9)]
    return dict(parts=[_part(L(_sm(hull)), z, 'wood', 'body')], details=det, deck=yb - 0.09 * Lb, x=x, yb=yb,
                bow=tuple(L([(1.0, 0.24)])[0]))


def _water_band(sk, x0, x1, y0, y1, t, d, umber=False):
    sk.items.append(('w', cards._rect(x0, y0, x1, y1), tuple((130, 140, 130)), 0.45, sk.layer, t, d))
    for P in water(x0 + 10, x1 - 10, y0 + 4, y1 - 2, amp=6, per=26, gap=13):
        sk.items.append(('s', P, 1.4, 0.6, sk.layer + 0.3, t, d * 0.6))


TRIBUNAL_GODS = [('human', 'feather', 'm'), ('human', 'double', 'm'), ('human', 'hathor', 'f'), ('human', 'white', 'm'),
                 ('human', None, 'f'), ('human', 'red', 'f'), ('falcon', 'feather', 'm'), ('jackal', None, 'm')]


def tribunal(sk, variant='bench', t0=0.0, dur=6.0, x0=0, y0=250, width=3000, layer=None, litigants=True, seed=3,
             h=580):
    """S9, the tribunal on the papyrus strip (see the module docstring)"""
    T0 = cards._t(sk, t0)
    L = sk.layer if layer is None else layer
    sk.on(L)
    x1, y1 = x0 + width, y0 + h
    G = papyrus_ground(sk, x0, x1, y0, y1, T0, dur * 0.25, seed=seed)
    base = y1 - 64
    sk.on(L + 2)
    sk.items.append(('s', sk.wobble(seg((x0 + 40, base), (x1 - 40, base)), 0.4), 2.0, 0.85, L + 2, T0 + dur * 0.22,
                     dur * 0.1))
    H = (base - y0 - 70) / 1.32
    out = dict(strip=(x0, y0, x1, y1), base=base, ground=G, gods=[], litigants={}, builders={})
    figs = []
    if variant == 'bench':
        n = len(TRIBUNAL_GODS)
        sp = H * 0.42
        xb0 = x0 + 260
        bench_x1 = xb0 + sp * (n - 1) + H * 0.16
        bench = _part(cards._rect(xb0 - H * 0.22, base - 0.31 * H, bench_x1, base), -5, 'seat', 'seat')
        bench_f = dict(parts=[bench], details=[seg((xb0 - H * 0.2, base - 0.27 * H), (bench_x1 - 6, base - 0.27 * H))])
        figs.append(bench_f)
        for k, (hd, cr, sx) in enumerate(TRIBUNAL_GODS):
            gx = xb0 + sp * k
            f = eg_figure(gx, base, H * 0.94, 1, hd, cr, sx, 'stand', seat='bench', beard=(sx == 'm' and hd == 'human'),
                          hands=((0.2, 0.42), (0.1, 0.4)), z=10 * k)
            figs.append(f)
            out['gods'].append((gx, f['head'][1]))
            out['builders']['god%d' % k] = rig(x=gx, yb=base, H=H * 0.94, face=1, head=hd, crown=cr, sex=sx,
                                               seat='bench', hands=((0.2, 0.42), (0.1, 0.4)))
        rx = bench_x1 + H * 0.42
        ra = eg_figure(rx, base, H * 1.18, 1, 'ra', None, 'm', 'staff', seat='throne', hold='staff', z=100)
        figs.append(ra)
        out['ra'] = (rx, ra['head'][1])
        out['gods'].append(out['ra'])
        out['builders']['ra'] = rig(x=rx, yb=base, H=H * 1.18, face=1, head='ra', pose='staff', seat='throne',
                                    hold='staff')
        lx = rx + H * 0.9
        spec = [('thoth', dict(head='ibis', pose='write', hold='palette')),
                ('isis', dict(head='human', crown='isis', sex='f', pose='adore')),
                ('horus', dict(head='falcon', crown='double', pose='argue')),
                ('set', dict(head='set', pose='argue'))]
        for k, (nm, kw) in enumerate(spec):
            xx = lx + k * H * 0.55 + (H * 0.35 if nm == 'set' else 0)
            out['litigants'][nm] = (xx, base, H)
            out['builders'][nm] = rig(x=xx, yb=base, H=H, face=-1, z=200 + 10 * k, **kw)
            if litigants:
                figs.append(out['builders'][nm]())
        xe = lx + 4 * H * 0.55 + H * 0.4
        out['cam_path'] = [(x0 + 960, (y0 + y1) / 2), ((xb0 + rx) / 2, (y0 + y1) / 2), (rx, (y0 + y1) / 2),
                           (min(x1 - 960, xe - 400), (y0 + y1) / 2)]
    else:   # the island in the river, the gods' pavilion, the ferry with the ferryman and the old woman
        wy0 = base - 26
        _water_band(sk, x0 + 30, x1 - 30, wy0, y1 - 26, T0 + dur * 0.25, dur * 0.15)
        ix0, ix1 = x0 + width * 0.45, x0 + width * 0.95
        isl = _A([(ix0, wy0 + 10), (ix0 + 160, base - 56), (ix1 - 160, base - 56), (ix1, wy0 + 10)])
        figs.append(dict(parts=[_part(_sm(isl), -6, 'seat', 'seat')], details=[]))
        ib = base - 52
        out['island'] = (ix0, ib, ix1)
        kx = (ix0 + ix1) / 2 + 80
        pav = kiosk(kx, ib, H * 2.6, H * 1.12, z=-4)
        figs.append(pav)
        for k in range(5):
            gx = kx - H * 1.1 + k * H * 0.48
            hd, cr, sx = TRIBUNAL_GODS[k] if k else ('ra', None, 'm')
            f = eg_figure(gx, pav['floor'], H * 0.78, -1, hd, cr, sx, seat='throne' if k == 0 else 'bench',
                          hands=((0.2, 0.42), (0.1, 0.4)), z=10 * k)
            figs.append(f)
            out['gods'].append((gx, f['head'][1]))
        fx = x0 + width * 0.2
        bt = _boat(fx, wy0 + 16, H * 1.5, 1, z=40)
        figs.append(bt)
        out['ferry'] = (fx, bt['deck'])
        fm = eg_figure(fx - H * 0.35, bt['deck'], H * 0.9, 1, 'human', None, 'm', 'spear', hold='spear', z=50,
                       hands=((0.3, 0.75), (0.18, 0.62)))
        ow = eg_figure(fx + H * 0.25, bt['deck'], H * 0.85, 1, 'human', None, 'f', 'staff', hold='staff', z=60,
                       head_tilt=0.15)
        figs += [fm, ow]
        out['litigants'] = {'ferryman': (fx - H * 0.35, bt['deck'], H * 0.9), 'old_woman': (fx + H * 0.25, bt['deck'],
                                                                                         H * 0.85)}
        out['builders']['old_woman'] = rig(x=fx + H * 0.25, yb=bt['deck'], H=H * 0.85, face=1, sex='f', pose='staff',
                                           hold='staff', head_tilt=0.15, z=60)
        out['cam_path'] = [(fx, (y0 + y1) / 2), ((fx + ix0) / 2, (y0 + y1) / 2), (kx, (y0 + y1) / 2)]
    sk.on(L + 4)
    paint(sk, figs, T0 + dur * 0.32, dur * 0.66)
    sk.on(L)
    sk.t = T0 + dur
    return out


def duat(sk, variant='hall', t0=0.0, dur=6.0, x0=0, y0=200, width=3600, neat=True, layer=None, seed=4, h=None,
         umber=0.5):
    """S11, the Duat and the Hall of Two Truths on the papyrus, umber (see the module docstring)"""
    h = h or (300 if variant == 'judges' else 680)
    T0 = cards._t(sk, t0)
    L = sk.layer if layer is None else layer
    sk.on(L)
    x1, y1 = x0 + width, y0 + h
    G = papyrus_ground(sk, x0, x1, y0, y1, T0, dur * 0.22, seed=seed, umber=umber)
    ix0, iy0, ix1, iy1 = G['inner']
    base = iy1 - 18
    jb = iy0 + 150                      # the judges' strip baseline
    sk.on(L + 2)
    for yy in ((jb, base) if variant != 'judges' else (jb,)):
        sk.items.append(('s', sk.wobble(seg((ix0 + 10, yy), (ix1 - 10, yy)), 0.3), 1.8, 0.85, L + 2,
                         T0 + dur * 0.2, dur * 0.1))
    out = dict(strip=(x0, y0, x1, y1), base=base, ground=G, judges_base=jb)
    sk.on(L + 4)
    # the forty-two judges, inking in left to right
    jx0, jx1 = ix0 + 60, ix1 - 60
    xs = np.linspace(jx0, jx1, 42)
    jH = min(120, (jb - iy0 - 12) / 0.8)
    judges = [judge(xj, jb, jH, -1 if variant != 'judges' else -1, z=k) for k, xj in enumerate(xs)]
    tj = T0 + dur * (0.3 if variant != 'judges' else 0.25)
    paint(sk, judges, tj, dur * (0.3 if variant != 'judges' else 0.7), line=1.8, neat=neat)
    out['judges_x0'], out['judges_x1'] = jx0, jx1
    if variant == 'judges':
        out['cam_path'] = [(x0 + 960, (y0 + jb) / 2 + 200), (x1 - 960, (y0 + jb) / 2 + 200)]
        sk.on(L)
        sk.t = T0 + dur
        return out
    H = (base - jb - 40) / 1.25
    figs = []
    if variant == 'hall':
        hx = x0 + width * 0.12
        figs.append(eg_figure(hx + H * 0.45, base, H, 1, 'falcon', 'double', 'm', 'lead', z=10,
                              hands=((0.32, 0.55), (-0.14, 0.47))))
        figs.append(eg_figure(hx + H * 0.08, base, H * 0.96, 1, 'human', None, 'm', 'adore', z=0))
        out['horus'] = (hx + H * 0.45, base, H)
        out['ani'] = (hx + H * 0.08, base, H * 0.96)
        sx_ = x0 + width * 0.45
        figs.append(eg_figure(sx_ - H * 0.42, base, H, 1, 'jackal', None, 'm', 'offer', seat='kneel', z=20,
                              hands=((0.3, 0.62), (0.24, 0.56))))
        sc = scale_fig(sx_, base, H * 0.95, 0.0, z=30)
        figs.append(sc)
        out['scale'] = (sx_, base, H * 0.95)
        out['ammit'] = (sx_ + H * 0.55, base)
        figs.append(eg_figure(sx_ + H * 1.05, base, H, -1, 'ibis', None, 'm', 'write', hold='palette', z=40))
        out['thoth'] = (sx_ + H * 1.05, base, H)
        kx = x0 + width * 0.8
    else:
        kx = x0 + width * 0.5
    kw_ = H * 1.5
    ks = kiosk(kx, base, kw_, H * 1.18, z=60)
    figs.append(ks)
    osi = mummy(kx - H * 0.12, ks['floor'], H * 0.95, -1, seated=True, crown='atef', z=70)
    figs.append(osi)
    figs.append(eg_figure(kx + H * 0.35, ks['floor'], H * 0.86, -1, 'human', 'isis', 'f', 'adore', z=80,
                          hands=((0.26, 0.8), (-0.12, 0.47))))
    figs.append(eg_figure(kx + H * 0.6, ks['floor'], H * 0.86, -1, 'human', 'nephthys', 'f', 'adore', z=90,
                          hands=((0.26, 0.8), (-0.12, 0.47))))
    out['kiosk'] = (kx, base, kw_, H * 1.18)
    out['osiris'] = (kx - H * 0.12, ks['floor'], H * 0.95)
    paint(sk, figs, T0 + dur * 0.4, dur * 0.58, neat=neat)
    cy = (y0 + y1) / 2
    out['cam_path'] = ([(x0 + 960, cy), (out['scale'][0], cy), (min(x1 - 960, kx), cy)] if variant == 'hall'
                       else [(kx, cy)])
    sk.on(L)
    sk.t = T0 + dur
    return out

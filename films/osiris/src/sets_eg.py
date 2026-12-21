"""Myths in Ink, FILM 3 (Isis and Osiris): the Egyptian sets S2-S8, S10, S12, S13 of design.md 5c.
(S1 the wall, S9 the tribunal and S11 the Duat are built elsewhere.)

Calling convention: exactly film 2's (sets.py):

    set_xxx(sk, variant, t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
            ink_from=None, **kw)

  sk       ink2.Sketch;  t0 shot time of the first stroke;  pre=True: fully drawn at the shot's first frame
  x0,width world span in x (wider spans for pans);  layer: the set uses layer .. layer+8 (figures at layer+10, +20 ...)
  speed    ink px/s (default 3600);  dur: squeeze the inking into dur s (default ceiling 20 s);  pale: pale memory line
  ink_from k (0..1): open with share k already inked (sets.partly_drawn)
  returns  anchors: ground(x) stand y, night (suggested night value), glows [(x, y, r)], dyn {name: f(u, ...) ->
           dynamic items}, bounds (x0, x1, y0, y1), t_end, items, layers, behind_layer (a layer number: a figure put
           on it stands BEHIND the set's foreground pieces), plus the named points listed per set.

Colour rules kept here: the Nile is OLIVE / SEA wash and ink strokes, never the accent. The accent (sk.red, Egyptian
blue) appears in this module ONLY in S2 variant 'flood' (and its dyn 'flood'), and in the optional dyn 'blue_line'
helpers (S4, S5 'shore') that a shot calls under the floating chest. Lamps, fire, moon and sun are OCHRE / FIRE with an
EMBER core. Day sets are cream and sand; night sets return night ~0.72 and glows at the lamps.

SETS
  S2  set_lands(sk, variant='day'|'flood'|'dusk')
        The two lands in cross-section: red desert cliffs both sides, the black field (umber-black OSIRISW soil) on
        both banks, the river in the middle; the cut face below the ground shows the soil strata.
        'flood': the one blue band has risen over the field (sk.red outline + thin redfill).  'dusk': night 0.45.
        anchors: field_l (x0f, x1f), field_r, river (x0r, x1r, y water), desert_l / desert_r (x, y) on the desert
        shelf, ground(x) (field level; desert shelf beyond the field edges), plough (x, y) a spot on the left field,
        flood_y (water top in the flood variant). dyn: flood(u, k) the blue band rising (k 0..1) over the fields;
        ripples(u) river dashes.
  S3  set_palace(sk, variant='throne'|'banquet'|'night'|'night_empty', chest=False)
        Palace hall: stone floor, back wall with a kheker frieze and cavetto cornice, five open-papyrus (campaniform)
        columns with architrave, a dais with a block throne at the right ('throne' only; banquet variants move it
        back). 'banquet' (day) and 'night' (lamps lit, night 0.74, the lamps ink FIRST and the hall inks outward from
        them): couches with lion legs, small tables with loaves and jars, tall lamp stands.  'night_empty': the hall
        at night without couches (opening frame; put the open chest at anchor 'chest').
        chest=True draws a simple placeholder outline of the chest at 'chest' (for layout tests only).
        anchors: throne (seat x, y) and throne_feet; dais (x0, x1, top y); couches [dict(seat, head, feet)]; tables
        [(x, y top)]; lamps [(x, flame y)]; chest (x, floor y) centre of the floor; floor y; ground(x) = floor;
        cols [x]; behind_layer (behind the front table row). dyn: flames(u).
  S4  set_nile(sk, variant='river'|'mouth'|'sea')
        The Nile at night (night 0.72): near bank with reeds and papyrus, the river in olive-grey with ink strokes,
        palms on the far bank, the moon an ochre disc with its broken reflection.  'mouth': the Tanitic mouth: low
        sand spits open onto the sea horizon.  'sea': open sea, swell, moon, no land.
        anchors: float (x, y) where a floating chest sits on the water; waterline y (at float); moon (x, y, r);
        bank (x, y) a stand point on the near bank; ground(x) the near bank (water level where there is no bank).
        dyn: water(u) moving glints and the moon's reflection; blue_line(u, x0, x1, y=None) the accent line under the
        chest (call it only in the shots the design names: p22, p29, p33).
  S5  set_byblos(sk, variant='shore'|'spring'|'hall'|'nursery', pillar=True)
        'shore': the Levantine shore at Byblos: sea, mountains of Lebanon with cedars, the young heath tree on the
        shore (anchor 'tree' base: the props tree can replace it with tree=False).  'spring': a spring among rocks with
        a stone basin, Isis's seat on a rock.  'hall': the Byblos palace hall (not Egyptian: dressed stone walls, cedar
        roof beams on corbels), the trunk pillar holding the roof beam (pillar=False leaves the place empty for the
        props pillar at anchor 'pillar').  'nursery': the same hall at night, a hearth on the floor (dyn fire),
        night 0.74; the pillar at the back.
        anchors: tree (x, y base) / seat (x, y) / pillar (x, y base, top y) / hearth (x, y) / ground(x) / sea_y;
        dyn: sea(u) (shore), fire(u, k=1) (nursery), blue_line(u, x0, x1) (shore).
  S6  set_marsh(sk, variant='thicket'|'channel'|'island'|'night')
        The Delta marsh of Chemmis: papyrus thickets with umbels, winding channels, lotus pads.  'channel': a wide
        open channel for the skiff (anchor 'skiff' waterline point).  'island': the floating island of Chemmis: a
        papyrus clump on a low island in open water, the child's seat on top (anchor 'seat').  'night': thicket at
        night, moonlit (night 0.7).
        anchors: skiff (x, y waterline), seat (x, y), bank (x, y), waterline, ground(x), kite (x, y) hover point.
        dyn: reeds(u) swaying umbels in front; water(u).
  S7  set_embalm(sk, variant='day'|'night')
        The embalming place: a light canopy (four slender posts, cavetto cornice, matting roof) over a lion bier, four
        jars under it, an offering stand, a linen chest; 'night': two lamps lit (night 0.72).
        anchors: bier (x, y top) middle of the bier top (a lying figure's back line), bier_head (x, y), bier_foot,
        stand_behind (x, y) where Anubis stands behind the bier (floor y), mourner_l / mourner_r (x, floor y) at the
        ends, kite (x, y) hover point under the canopy, floor, ground(x), behind_layer (behind the bier).
  S8  set_desert(sk, variant='dunes'|'river'|'dunes_night')
        'dunes': dunes, a limestone cliff with strata at the right, a lone acacia, the sky.  'river': the riverbank
        with a hippo pool: near bank, the pool among reeds, the far cliffs.  'dunes_night': night 0.7, moon.
        anchors: tree (x, y), cliff (x, y top), pool (x, y, rx) (river), hippos [(x, y)] two waterline points (river),
        ground(x) (dune or bank), waterline (river).  dyn: ripples(u) (river).
  S10 set_skyboat(sk, variant='stars'|'thunder')
        The sky backdrop for Ra's boat (the boat is a prop): night umber, the 'pet' sky sign as a star band across the
        top with five-pointed stars, the celestial water as a band of zigzag strokes where the boat sails, and the
        wavy line of Apep far below.  'thunder': storm clouds, ink rain, broken bolt strokes, darker.
        anchors: boat (x, y) the waterline under the boat's middle, waterline y, ground(x) = waterline, prow (x, y),
        apep y.  dyn: twinkle(u) (stars), storm(u) (thunder: flicker of the bolts and rain).
  S12 set_desk_eg(sk, variant='desk'|'insets'|'delphi'|'sais'|'book'|'stela'|'roll')
        The film's own voice: a table seen from above at a slant: the open Loeb volume (Greek left page, English
        right), a drawing of a round-topped stela pinned on a sheet, a papyrus roll partly opened (ruled, empty
        columns), a clay oil lamp, a pencil.  'insets': the desk with two framed inset boxes above (Delphi left, Sais
        right) each with its small vignette drawn in; 'delphi' / 'sais': one big inset over the desk.
        'book' / 'stela' / 'roll': close-ups of one object filling the frame.
        anchors: book (x, y) centre, pages ((x0, y0, x1, y1) left, right), gap (x, y) a blank line on the right page
        (where a sentence is left out), stela (x0, y0, x1, y1), roll (x0, y0, x1, y1), lamp (x, flame y), bust (x, y)
        a free spot on the desk for Plutarch's bust base, insets {name: box}. ground(x) desk top y.
  S13 set_sais(sk, variant='sais'|'philae'|'philae_dusk')
        'sais': the temple of Neith at Sais at night: a mudbrick enclosure wall, the stone pylon with flagstaffs and
        the shut gate, palms, the rectangular stone-lined sacred lake with steps in the foreground, the moon in it;
        torches at the gate (night 0.72).  'philae': the island temple: river, granite boulders, the island with the
        pylon (doors shut) and a kiosk colonnade, day.  'philae_dusk': the same at dusk (night 0.45).
        anchors: lake (x0, y0, x1, y1) (sais), steps (x, y) a stand point at the lake's edge, gate (x, y), ground(x),
        doors (x, y), island (x, y) (philae).  dyn: water(u).

EGYPTIAN PIECES (each draws into sk at the cursor, on the current layer; usable anywhere)
  papyrus_column(sk, x, yb, h, r=30, open_=True)   campaniform (open) or closed-bud papyrus column; returns top y
  cavetto(sk, x0, x1, y, h=40)                       torus roll + cavetto cornice; returns the top y
  kheker(sk, x0, x1, y, h=30)                        kheker frieze (bound reed tops)
  pylon(sk, cx, yb, w=900, h=520, doors='shut', torches=False, flags=True)  returns dict(gate, towers, top)
  palm(sk, x, y, h=300, lean=0.0)  date palm;  acacia(sk, x, y, s=1.0)  flat-topped desert tree
  papyrus(sk, x, y, h=200, lean=0.0, umbel=1.0)  one papyrus stem with its umbel;  papyrus_clump(sk, x, y, n, h)
  reeds(sk, x0, x1, y, n, h)                          reeds and grass at a waterline
  lotus_pad(sk, x, y, r)                              a lotus leaf on water (with an optional bud)
  lamp_stand(sk, x, y, h=200)                         a tall lamp stand with a bowl; returns flame (x, y)
  lion_bed(sk, x, y, L=520, f=1, couch=False)         a lion bier / couch; returns dict(top, head, foot)
  block_throne(sk, x, y, s=1.0, f=1)                  Egyptian block throne; returns dict(seat, feet)
  offering_table(sk, x, y, s=1.0, loaves=True)        a small table on a stand with loaves and a jar; returns top y
  jar(sk, x, y, h=60)                                 a storage jar / canopic jar
  moon(sk, x, y, r=48)                                the moon as an ochre disc
  egypt_star(sk, x, y, r=10)                          the five-pointed Egyptian star
  mudbrick(sk, x0, x1, yb, h)                         a mudbrick wall with courses
  water_strokes(sk, x0, x1, y0, y1, a=0.5)            horizontal Nile ink strokes (not blue)
  blue_band_items(x0, x1, y, h, L, a=1.0)             dynamic items: the accent flood band (S2 flood only)
"""
import math
import numpy as np
from ink2 import Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, GLOW
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, FIRE, EMBER,
                 SAND, SIENNA, LIMESTONE, PAPYRUS, OSIRISW, LINENW)
import sets as _S
from sets import (_Run, pen, ln, flick, wash, rect, strip, soft_band, band_wash, stars, cloud, dashed, flame_items,
                  flame, _soft_glow, side_shade, haze_band, _shadow_, _script, ridge, sea_ripples, FG_LAYER,
                  temple_front)

WOOD = (150, 108, 72)       # cedar and acacia wood (an earth wash, not the accent)


# =================================================================== small Egyptian pieces
def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def cavetto(sk, x0, x1, y, h=40, a=1.0, col=STONE, wa=0.32, grooves=True):
    """the Egyptian cornice: a torus roll (with its binding) at y, the concave cavetto flaring out above it.
    Returns the top y."""
    th = h * 0.22
    over = h * 0.32
    tor = rect(x0, y - th, x1, y)
    sk.occ(tor)
    ln(sk, seg((x0, y), (x1, y)), w=2.2, a=a)
    ln(sk, seg((x0, y - th), (x1, y - th)), w=1.6, a=a)
    n = max(3, int((x1 - x0) / 26))
    for i in range(n):          # the spiral binding of the roll
        xx = x0 + (i + 0.5) * (x1 - x0) / n
        flick(sk, seg((xx - th * 0.4, y - 1), (xx + th * 0.4, y - th + 1), 2), w=1.0, a=0.5 * a)
    top = y - th - h
    prof_l = quad((x0, y - th), (x0 - 2, top + h * 0.35), (x0 - over, top))
    prof_r = quad((x1, y - th), (x1 + 2, top + h * 0.35), (x1 + over, top))
    body = np.vstack([prof_l, [(x0 - over, top - h * 0.12), (x1 + over, top - h * 0.12)], prof_r[::-1]])
    sk.occ(body)
    ln(sk, prof_l, w=2.0, a=a)
    ln(sk, prof_r, w=2.0, a=a)
    ln(sk, seg((x0 - over, top - h * 0.12), (x1 + over, top - h * 0.12)), w=2.2, a=a)
    ln(sk, seg((x0 - over, top), (x1 + over, top)), w=1.2, a=0.7 * a)
    if grooves:
        m = max(4, int((x1 - x0) / 22))
        for i in range(m):
            xx = x0 + (i + 0.5) * (x1 - x0) / m
            flick(sk, seg((xx, y - th - 3), (xx + (xx - (x0 + x1) / 2) * 0.02, top + 4), 2), w=0.9, a=0.45 * a)
    wash(sk, body, col, wa)
    wash(sk, rect(x0, top, x1, top + h * 0.45), UMBERW, 0.12, k=1)
    wash(sk, tor, col, wa)
    return top - h * 0.12


def kheker(sk, x0, x1, y, h=30, a=0.9):
    """a kheker frieze: a row of bound reed-bundle tops standing on y (crown of a wall)"""
    n = max(3, int((x1 - x0) / (h * 0.55)))
    wd = (x1 - x0) / n
    ln(sk, seg((x0, y), (x1, y)), w=1.6, a=a)
    for i in range(n):
        cx = x0 + (i + 0.5) * wd
        P = np.vstack([[(cx - wd * 0.36, y)], arc(cx, y - h + wd * 0.36, wd * 0.36, wd * 0.36, 180, 360, 8),
                       [(cx + wd * 0.36, y)]])
        flick(sk, P, w=1.2, a=a * 0.85)
        flick(sk, seg((cx - wd * 0.3, y - h * 0.45), (cx + wd * 0.3, y - h * 0.45), 2), w=0.9, a=a * 0.6)
        sk.inkfill(ellpoly(cx, y - h + wd * 0.15, wd * 0.09, wd * 0.09, 6), a=0.7 * a, dur=0.05)


def papyrus_column(sk, x, yb, h, r=30, open_=True, a=1.0, col=STONE, wa=0.34, shade=True):
    """an Egyptian papyrus column standing on yb: round base disc, shaft swelling a little at the foot (the bundle),
    five binding bands under the capital, an open campaniform (bell) capital or a closed bud, a square abacus.
    Returns the abacus top y (where the architrave sits)."""
    bh = r * 0.35
    base = np.vstack([arc(x, yb - bh, r * 1.55, bh * 0.5, 180, 360, 12), [(x + r * 1.55, yb)], [(x - r * 1.55, yb)]])
    sk.occ(base)
    ln(sk, _closed(base), w=2.0, a=a)
    wash(sk, base, col, wa)
    cap_h = h * (0.2 if open_ else 0.16)
    sh_top = yb - h + cap_h + r * 0.4
    y0 = yb - bh
    # shaft: swelling at the foot (papyrus bundle), then straight, slight taper
    L_ = smooth((x - r * 0.9, y0), (x - r * 1.08, y0 - h * 0.08), (x - r * 0.96, y0 - h * 0.3), (x - r * 0.86, sh_top))
    R_ = smooth((x + r * 0.9, y0), (x + r * 1.08, y0 - h * 0.08), (x + r * 0.96, y0 - h * 0.3), (x + r * 0.86, sh_top))
    shaft = np.vstack([L_, R_[::-1]])
    sk.occ(shaft)
    pen(sk, L_, 3.0, a)
    pen(sk, R_, 2.6, a)
    # the bundle's stems at the foot (triangular sheath leaves)
    for k in (-0.5, 0.0, 0.5):
        flick(sk, quad((x + k * r * 1.3, y0), (x + k * r * 1.1, y0 - h * 0.05), (x + k * r * 0.6, y0 - h * 0.1)), w=1.1, a=0.6 * a)
    for j in range(5):
        yy = sh_top + 4 + j * r * 0.13
        flick(sk, seg((x - r * 0.86, yy), (x + r * 0.86, yy), 3), w=1.2, a=0.75 * a)
    wash(sk, shaft, col, wa)
    if shade:
        wash(sk, np.vstack([seg((x + r * 0.25, y0), (x + r * 0.25, sh_top)), R_[::-1]]), UMBERW, 0.2, k=1)
    ab_h = r * 0.4
    ab_y = yb - h
    if open_:
        cw = r * 2.1
        capL = bez((x - r * 0.86, sh_top), (x - r * 0.9, sh_top - cap_h * 0.5), (x - cw * 0.9, ab_y + ab_h + cap_h * 0.25),
                   (x - cw, ab_y + ab_h))
        capR = bez((x + r * 0.86, sh_top), (x + r * 0.9, sh_top - cap_h * 0.5), (x + cw * 0.9, ab_y + ab_h + cap_h * 0.25),
                   (x + cw, ab_y + ab_h))
        cap = np.vstack([capL, arc(x, ab_y + ab_h, cw, r * 0.22, 180, 360, 14), capR[::-1]])
        sk.occ(cap)
        pen(sk, capL, 2.6, a)
        pen(sk, capR, 2.4, a)
        ln(sk, arc(x, ab_y + ab_h, cw, r * 0.22, 0, 180, 14), w=1.6, a=a)
        # the umbel's sepals: long thin lines fanning up
        for k in np.linspace(-0.8, 0.8, 7):
            flick(sk, quad((x + k * r * 0.5, sh_top - 2), (x + k * r * 0.9, sh_top - cap_h * 0.6), (x + k * cw * 0.95, ab_y + ab_h + 4)),
                  w=1.0, a=0.5 * a)
        wash(sk, cap, col, wa)
        if shade:
            wash(sk, cap, UMBERW, 0.12, k=1)
    else:
        bw = r * 1.25
        capL = bez((x - r * 0.86, sh_top), (x - bw * 1.2, sh_top - cap_h * 0.45), (x - bw * 0.6, ab_y + ab_h * 1.2), (x - r * 0.5, ab_y + ab_h))
        capR = bez((x + r * 0.86, sh_top), (x + bw * 1.2, sh_top - cap_h * 0.45), (x + bw * 0.6, ab_y + ab_h * 1.2), (x + r * 0.5, ab_y + ab_h))
        cap = np.vstack([capL, capR[::-1]])
        sk.occ(cap)
        pen(sk, capL, 2.6, a)
        pen(sk, capR, 2.4, a)
        for k in (-0.45, 0.0, 0.45):
            flick(sk, quad((x + k * r, sh_top), (x + k * bw * 1.2, sh_top - cap_h * 0.5), (x + k * r * 0.6, ab_y + ab_h)), w=1.0, a=0.55 * a)
        wash(sk, cap, col, wa)
    ab = rect(x - r * 0.75, ab_y, x + r * 0.75, ab_y + ab_h)
    sk.occ(ab)
    ln(sk, _closed(ab), w=1.8, a=a)
    wash(sk, ab, col, wa)
    return ab_y


def mudbrick(sk, x0, x1, yb, h, a=0.9, wa=0.36, courses=True, top=True, rng=None):
    """a mudbrick wall (sienna-umber, with brick courses), standing on yb; returns its top y"""
    rng = rng or sk.rng
    P = rect(x0, yb - h, x1, yb)
    sk.occ(P)
    ln(sk, seg((x0, yb - h), (x1, yb - h)), w=2.2, a=a)
    ln(sk, seg((x0, yb - h), (x0, yb)), w=1.8, a=a)
    ln(sk, seg((x1, yb - h), (x1, yb)), w=1.8, a=a)
    wash(sk, P, SIENNA, wa * 0.55)
    wash(sk, P, UMBERW, wa * 0.4, k=1)
    if courses:
        ch = 14.0
        y = yb - h + ch
        i = 0
        while y < yb - 2:
            if rng.random() < 0.55:
                xa = rng.uniform(x0, x1 - 60)
                flick(sk, seg((xa, y), (min(x1, xa + rng.uniform(40, 160)), y)), w=0.9, a=0.35 * a)
            if rng.random() < 0.3:
                xb = rng.uniform(x0 + 10, x1 - 10)
                flick(sk, seg((xb, y - ch), (xb, y)), w=0.8, a=0.3 * a)
            y += ch
            i += 1
    return yb - h


def pylon(sk, cx, yb, w=900, h=520, doors='shut', torches=False, flags=True, a=1.0, col=STONE, wa=0.34, relief=True):
    """a temple pylon: two battered (inward-leaning) towers with torus edges and cavetto cornices, the lower gateway
    between them with its own cornice, flagstaff niches with poles and pennants, the double door (doors='shut' |
    'open' | None). relief=True: faint ruled registers (empty: nothing false is written).
    Returns dict(gate=(x, yb), towers=[(x0, x1)], top=y, door=(x0, y0, x1, y1), torches=[(x, y)])"""
    tw = w * 0.42
    bat = h * 0.07                      # batter: each outer side leans in by this much
    gw = w - 2 * tw
    out = dict(towers=[], torches=[])
    for side in (-1, 1):
        xi = cx + side * gw / 2
        xo = cx + side * (w / 2)
        tops = (xo - side * bat, xi + side * bat * 0.35)
        P = np.array([(xo, yb), (xi, yb), (tops[1], yb - h), (tops[0], yb - h)])
        sk.occ(P)
        pen(sk, seg(P[0], P[3]), 3.0, a)
        pen(sk, seg(P[1], P[2]), 2.6, a)
        ln(sk, seg(P[0], P[1]), w=2.2, a=a)
        wash(sk, P, col, wa)
        wash(sk, P, SAND, 0.2, k=1)
        # torus moulding along the outer edge
        flick(sk, seg((P[0][0] - side * 8, yb), (P[3][0] - side * 8, yb - h)), w=1.2, a=0.6 * a)
        cavetto(sk, min(tops), max(tops), yb - h, h=h * 0.1, a=a, col=col, wa=wa)
        if flags:
            for k in (0.32, 0.62):
                fx = xi + (xo - xi) * k
                nich = rect(fx - 9, yb - h * 0.94, fx + 9, yb)
                wash(sk, nich, UMBERW, 0.3, k=2)
                ln(sk, seg((fx, yb), (fx, yb - h * 1.32)), w=2.4, a=a)
                pt = yb - h * 1.32
                flick(sk, quad((fx, pt + 6), (fx + 50, pt + 2 + 10 * side), (fx + 100, pt + 18)), w=1.6, a=0.8 * a)
                flick(sk, quad((fx, pt + 26), (fx + 46, pt + 24 + 8 * side), (fx + 92, pt + 36)), w=1.2, a=0.7 * a)
                wash(sk, np.vstack([quad((fx, pt + 6), (fx + 50, pt + 2 + 10 * side), (fx + 100, pt + 18)),
                                    quad((fx, pt + 26), (fx + 46, pt + 24 + 8 * side), (fx + 92, pt + 36))[::-1]]), LINENW, 0.5)
        if relief:      # ruled, empty registers (no false writing)
            for kk in (0.38, 0.7):
                yy = yb - h * kk
                xa = xo - side * bat * kk + side * 0 - side * 14
                xb_ = xi + side * 30
                flick(sk, seg((min(xa, xb_) + 30, yy), (max(xa, xb_) - 30, yy)), w=1.0, a=0.35 * a)
        out['towers'].append(tuple(sorted((xo, xi))))
    # the gateway between the towers, lower, with its own cornice
    gh = h * 0.72
    g = rect(cx - gw / 2 - 4, yb - gh, cx + gw / 2 + 4, yb)
    sk.occ(g)
    ln(sk, seg((cx - gw / 2, yb - gh), (cx + gw / 2, yb - gh)), w=2.2, a=a)
    wash(sk, g, col, wa)
    cavetto(sk, cx - gw / 2 + 6, cx + gw / 2 - 6, yb - gh, h=h * 0.08, a=a, col=col, wa=wa)
    dw = gw * 0.46
    dh = gh * 0.66
    D = rect(cx - dw / 2, yb - dh, cx + dw / 2, yb)
    out['door'] = (cx - dw / 2, yb - dh, cx + dw / 2, yb)
    if doors == 'shut':
        sk.occ(D)
        pen(sk, _closed(D), 2.6, a)
        ln(sk, seg((cx, yb - dh), (cx, yb)), w=2.0, a=a)
        for yy in np.linspace(yb - dh * 0.85, yb - dh * 0.1, 4):
            flick(sk, seg((cx - dw / 2 + 6, yy), (cx + dw / 2 - 6, yy)), w=1.0, a=0.5 * a)
        for xx in (cx - 14, cx + 14):
            sk.inkfill(ellpoly(xx, yb - dh * 0.5, 5, 5, 8), a=0.8 * a, dur=0.05)
        wash(sk, D, WOOD, 0.45)
        wash(sk, D, UMBERW, 0.25, k=1)
    elif doors == 'open':
        pen(sk, _closed(D), 2.6, a)
        wash(sk, D, DARK, 0.65)
    out['gate'] = (cx, yb)
    out['top'] = yb - h
    if torches:
        for side in (-1, 1):
            tx = cx + side * (gw / 2 + 40)
            ln(sk, seg((tx, yb), (tx, yb - 130)), w=2.6, a=a)
            ln(sk, np.vstack([arc(tx, yb - 136, 14, 8, 0, 180, 8)]), w=1.8, a=a)
            out['torches'].append((tx, yb - 144))
    return out


def palm(sk, x, y, h=300, lean=0.0, a=1.0, wa=0.4, fronds=9, seed=None):
    """a date palm: a ringed, slightly curved trunk and a crown of arching fronds. Returns the crown point."""
    rng = np.random.default_rng(seed) if seed is not None else sk.rng
    top = (x + lean * h, y - h)
    T = quad((x, y), (x + lean * h * 0.2, y - h * 0.5), top)
    for side in (-1, 1):
        pen(sk, T + (side * 7 * (1 - np.linspace(0, 0.4, len(T)))[:, None] * np.array([1, 0])), 2.2, a, wob=0.4)
    wash(sk, strip(T, 14), UMBERW, wa * 0.8)
    for k in np.linspace(0.05, 0.92, int(h / 22)):
        p = T[int(k * (len(T) - 1))]
        flick(sk, seg((p[0] - 7, p[1] + 3), (p[0] + 7, p[1] - 3), 2), w=1.0, a=0.55 * a)
    for i in range(fronds):
        ang = math.radians(-180 + 180 * (i + 0.5) / fronds + rng.uniform(-8, 8))
        Lf = h * rng.uniform(0.38, 0.52)
        end = (top[0] + math.cos(ang) * Lf, top[1] + math.sin(ang) * Lf * 0.55 + Lf * 0.55)
        mid = (top[0] + math.cos(ang) * Lf * 0.55, top[1] + math.sin(ang) * Lf * 0.5 - 6)
        F = quad(top, mid, end)
        pen(sk, F, 2.0, a, wob=0.3)
        n = len(F)
        Lp = []
        for j in range(2, n - 1, 2):
            p = F[j]
            d = F[min(n - 1, j + 1)] - F[j - 1]
            d = d / max(1e-6, np.hypot(*d))
            nrm = np.array([-d[1], d[0]])
            ll = 16 * (1 - j / n) + 6
            flick(sk, seg(p, p + nrm * ll + d * 6 + (0, 8)), w=0.9, a=0.6 * a)
            flick(sk, seg(p, p - nrm * ll + d * 6 + (0, 8)), w=0.9, a=0.6 * a)
            Lp.append(p + nrm * ll + (0, 8))
        wash(sk, strip(F, 22), OLIVE, wa)
    return top


def acacia(sk, x, y, s=1.0, a=1.0, wa=0.38, seed=None):
    """a lone desert acacia: a forked, leaning trunk and a flat umbrella crown. Returns the crown's top centre."""
    rng = np.random.default_rng(seed) if seed is not None else sk.rng
    tr = [quad((x, y), (x - 10 * s, y - 90 * s), (x - 40 * s, y - 170 * s)),
          quad((x + 4 * s, y - 60 * s), (x + 30 * s, y - 120 * s), (x + 70 * s, y - 175 * s)),
          quad((x - 20 * s, y - 120 * s), (x - 70 * s, y - 150 * s), (x - 110 * s, y - 170 * s))]
    for i, T in enumerate(tr):
        ww = (9 if i == 0 else 5) * s
        P = strip(T, ww * 2)
        sk.occ(P)
        pen(sk, T + (-ww, 0), 2.4, a, wob=0.4)
        pen(sk, T + (ww, 0), 2.0, a, wob=0.4)
        wash(sk, P, UMBERW, 0.4)
    cy = y - 190 * s
    for (ox, oy, hw, th) in ((-40, 0, 190, 34), (60, -38, 130, 30), (-120, -20, 90, 24)):
        xs = np.linspace(x + (ox - hw) * s, x + (ox + hw) * s, 16)
        n_ = len(xs)
        topl = np.array([(xx, cy + oy * s - th * s * (0.55 + 0.45 * math.sin(math.pi * k / (n_ - 1))))
                         for k, xx in enumerate(xs)])
        bot = np.array([(xx, cy + oy * s + 6 * s + rng.uniform(-3, 5) * s) for xx in xs[::-1]])
        crown = np.vstack([topl, bot])
        sk.occ(crown)
        for i in range(0, n_ - 1, 2):       # soft scallops of foliage
            j = min(n_ - 1, i + 2)
            c_ = (topl[i] + topl[j]) / 2
            r_ = np.hypot(*(topl[j] - topl[i])) / 2
            flick(sk, arc(c_[0], c_[1], r_, r_ * 0.55, 180, 360, 10), w=1.5, a=a)
        ln(sk, bot[::-1], w=1.2, a=0.7 * a)
        for _ in range(8):
            px = rng.uniform(xs[0] + 10 * s, xs[-1] - 10 * s)
            flick(sk, arc(px, cy + oy * s - th * s * 0.4, 9 * s, 5 * s, 200, 340, 6), w=0.9, a=0.45 * a)
        wash(sk, crown, OLIVE, wa)
        wash(sk, np.vstack([seg((xs[0], cy + oy * s - 6 * s), (xs[-1], cy + oy * s - 6 * s)), bot]), UMBERW, 0.22, k=1)
    _shadow_(sk, x - 10 * s, y + 6 * s, 160 * s, 12 * s, a=0.18)
    return (x, cy - 70 * s)


def papyrus(sk, x, y, h=200, lean=0.0, umbel=1.0, a=1.0, w=1.6):
    """one papyrus stem (three-sided, a little curved) with its umbel: a fan of fine rays. Returns the umbel top."""
    tip = (x + lean * h, y - h)
    S = quad((x, y), (x + lean * h * 0.35, y - h * 0.55), tip)
    ln(sk, S, w=w, a=a, wob=0.3)
    if umbel > 0:
        r = 30 * umbel * (h / 200) ** 0.5
        d = np.array([lean, -1.0])
        d /= np.hypot(*d)
        base = np.array(tip)
        fan = []
        for k in np.linspace(-1, 1, 9):
            ang = math.atan2(d[1], d[0]) + k * 0.95
            e = base + (math.cos(ang) * r, math.sin(ang) * r * 0.9)
            flick(sk, quad(base, base + (e - base) * 0.5 + (0, -3), e), w=0.9, a=0.75 * a)
            fan.append(e)
        flick(sk, smooth(*fan[::2]), w=1.1, a=0.6 * a)
        sh = np.vstack([[base], fan])
        wash(sk, sh, OLIVE, 0.35)
        flick(sk, np.vstack([base + (-4, 10), base, base + (4, 10)]), w=1.2, a=0.8 * a)
    return tip


def papyrus_clump(sk, x, y, n=7, h=220, a=1.0, spread=60, seed=None, wa=0.32):
    """a clump of papyrus: n stems of mixed heights fanning out from one root, a wash at the foot"""
    rng = np.random.default_rng(seed) if seed is not None else sk.rng
    tips = []
    for i in range(n):
        f = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        hh = h * rng.uniform(0.7, 1.08)
        tips.append(papyrus(sk, x + f * spread * 0.3, y, hh, lean=f * 0.22 + rng.uniform(-0.05, 0.05),
                            umbel=rng.uniform(0.75, 1.05), a=a))
    wash(sk, ellpoly(x, y - 16, spread * 0.6, 24, 16), OLIVE, wa)
    for k in range(5):
        xx = x + rng.uniform(-spread * 0.5, spread * 0.5)
        flick(sk, quad((xx, y), (xx + rng.uniform(-10, 10), y - 20), (xx + rng.uniform(-18, 18), y - rng.uniform(30, 50))), w=1.1, a=0.6 * a)
    return tips


def reeds(sk, x0, x1, y, n=20, h=60, a=0.75, seed=None, w=1.2):
    """reeds and sedge at a waterline: thin arching blades in small bunches"""
    rng = np.random.default_rng(seed) if seed is not None else sk.rng
    for _ in range(n):
        x = rng.uniform(x0, x1)
        yy = y + rng.uniform(-4, 6)
        for j in range(rng.integers(2, 5)):
            lean = rng.uniform(-0.5, 0.5)
            hh = h * rng.uniform(0.5, 1.1)
            flick(sk, quad((x + j * 3, yy), (x + j * 3 + lean * hh * 0.2, yy - hh * 0.6), (x + j * 3 + lean * hh * 0.6, yy - hh)), w=w, a=a)


def lotus_pad(sk, x, y, r=26, a=0.8, bud=False):
    """a lotus leaf flat on the water (a notched ellipse), optional bud on a stalk"""
    P = arc(x, y, r, r * 0.32, 20, 340, 16)
    P = np.vstack([[(x, y)], P, [(x, y)]])
    sk.occ(P)
    ln(sk, P, w=1.2, a=a)
    wash(sk, P, OLIVE, 0.35)
    if bud:
        S = quad((x + r * 0.3, y - 2), (x + r * 0.4, y - r * 0.9), (x + r * 0.2, y - r * 1.4))
        ln(sk, S, w=1.1, a=a)
        tip = S[-1]
        B = np.vstack([quad(tip + (-7, 4), tip + (-8, -10), tip + (0, -20)), quad(tip + (0, -20), tip + (8, -10), tip + (7, 4))])
        sk.occ(B)
        ln(sk, B, w=1.2, a=a)
        wash(sk, B, CREAMW, 0.5)


def water_strokes(sk, x0, x1, y0, y1, a=0.5, dens=1.0, rng=None):
    """the Nile in ink: long thin horizontal strokes, closer and longer toward the viewer (never the accent)"""
    rng = rng or sk.rng
    y, k = y0 + 6, 0
    while y < y1 - 3:
        x = x0 + rng.uniform(0, 90)
        while x < x1 - 20:
            L = rng.uniform(40, 110) * (1 + k * 0.08)
            if rng.random() < 0.55 * dens:
                flick(sk, seg((x, y), (min(x1, x + L), y + rng.uniform(-0.8, 0.8))), w=1.0 + 0.05 * k, a=a * 0.8)
            x += L + rng.uniform(50, 160)
        y += 7 + k * 2.6
        k += 1


def moon(sk, x, y, r=48, a=1.0, glow=0.55):
    """the moon as an ochre disc: an ink circle, an ochre wash with a deeper umber core edge, a soft glow"""
    if glow > 0:
        _soft_glow(sk, x, y, r * 3.2, r * 3.2, a=glow)
    P = ellpoly(x, y, r, r, 36)
    sk.occ(P)
    ln(sk, ell(x, y, r, r, 200, 8), w=2.2, a=a)
    wash(sk, P, OCHRE, 0.75)
    wash(sk, ellpoly(x + r * 0.18, y + r * 0.12, r * 0.72, r * 0.7, 24), GOLDW, 0.3, k=1)
    return (x, y, r)


def egypt_star(sk, x, y, r=10, a=0.85):
    """the Egyptian five-pointed star (five strokes from a centre dot, as on tomb ceilings)"""
    for i in range(5):
        ang = math.radians(-90 + 72 * i)
        e = (x + math.cos(ang) * r, y + math.sin(ang) * r)
        flick(sk, seg((x, y), e, 3), w=max(1.0, r * 0.18), a=a)
    sk.inkfill(ellpoly(x, y, r * 0.22, r * 0.22, 6), a=a, dur=0.04)


def jar(sk, x, y, h=60, a=1.0, col=SIENNA, wa=0.45, lid=False):
    """a storage jar standing on y (a canopic jar with lid=True: a plain domed lid, no animal heads)"""
    r = h * 0.32
    L_ = smooth((x - r * 0.5, y), (x - r * 1.0, y - h * 0.35), (x - r * 0.9, y - h * 0.75), (x - r * 0.55, y - h * 0.92))
    R_ = smooth((x + r * 0.5, y), (x + r * 1.0, y - h * 0.35), (x + r * 0.9, y - h * 0.75), (x + r * 0.55, y - h * 0.92))
    P = np.vstack([L_, R_[::-1]])
    sk.occ(P)
    ln(sk, L_, w=1.8, a=a)
    ln(sk, R_, w=1.6, a=a)
    ln(sk, seg((x - r * 0.5, y), (x + r * 0.5, y)), w=1.4, a=a)
    ln(sk, arc(x, y - h * 0.92, r * 0.55, r * 0.15, 0, 360, 12), w=1.3, a=a)
    wash(sk, P, col, wa)
    wash(sk, np.vstack([seg((x + r * 0.2, y), (x + r * 0.3, y - h * 0.9)), R_[::-1]]), UMBERW, 0.2, k=1)
    if lid:
        Ld = np.vstack([arc(x, y - h * 0.92, r * 0.62, r * 0.55, 180, 360, 12)])
        sk.occ(np.vstack([Ld, [(x - r * 0.62, y - h * 0.92)]]))
        ln(sk, Ld, w=1.5, a=a)
        wash(sk, np.vstack([Ld, [(x - r * 0.62, y - h * 0.92)]]), LIMESTONE, 0.5)


def lamp_stand(sk, x, y, h=200, a=1.0, lit=True, seed=0):
    """a tall Egyptian lamp stand on y: a round foot, a slender shaft with a papyrus-bud collar, a shallow bowl;
    lit=True puts a still ochre flame in the bowl. Returns the flame base (x, y)."""
    foot = np.vstack([arc(x, y - 8, 28, 9, 180, 360, 10), [(x + 28, y), (x - 28, y)]])
    sk.occ(foot)
    ln(sk, _closed(foot), w=1.8, a=a)
    wash(sk, foot, GOLDW, 0.4)
    S = rect(x - 4, y - h + 18, x + 4, y - 12)
    sk.occ(S)
    ln(sk, seg((x - 4, y - 12), (x - 4, y - h + 18)), w=1.6, a=a)
    ln(sk, seg((x + 4, y - 12), (x + 4, y - h + 18)), w=1.6, a=a)
    wash(sk, S, GOLDW, 0.4)
    col = np.vstack([quad((x - 4, y - h * 0.55), (x - 12, y - h * 0.6), (x - 4, y - h * 0.68)),
                     quad((x + 4, y - h * 0.68), (x + 12, y - h * 0.6), (x + 4, y - h * 0.55))])
    ln(sk, col, w=1.3, a=a)
    bowl = np.vstack([arc(x, y - h + 18, 34, 18, 0, 180, 14), [(x - 34, y - h + 12), (x + 34, y - h + 12)]])
    sk.occ(bowl)
    ln(sk, _closed(bowl), w=1.8, a=a)
    wash(sk, bowl, GOLDW, 0.5)
    fy = y - h + 12
    if lit:
        flame(sk, x, fy, s=0.42, tongues=2, seed=seed)
    return (x, fy)


def _lion_leg(sk, lx, top, y, d, a, col, wa, s=1.0):
    """one lion leg seen from the side under a bed frame: back edge straight, a knee swell at the front, the paw
    reaching forward (direction d) and standing on a small drum"""
    w = 30 * s
    drum = rect(lx - w * 0.75, y - 14 * s, lx + w * 0.75, y)
    sk.occ(drum)
    ln(sk, _closed(drum), w=1.6, a=a)
    wash(sk, drum, col, wa)
    yb = y - 14 * s
    P = np.vstack([smooth((lx - d * w * 0.5, top), (lx - d * w * 0.45, (top + yb) / 2), (lx - d * w * 0.35, yb - 30 * s),
                          (lx - d * w * 0.5, yb)),
                   [(lx + d * w * 0.95, yb)],
                   smooth((lx + d * w * 0.9, yb - 12 * s), (lx + d * w * 0.4, yb - 26 * s), (lx + d * w * 0.3, yb - 60 * s),
                          (lx + d * w * 0.62, (top + yb) * 0.5), (lx + d * w * 0.5, top))])
    sk.occ(P)
    pen(sk, P, 2.2, a)
    for k in range(3):
        flick(sk, seg((lx + d * w * (0.35 + 0.22 * k), yb), (lx + d * w * (0.3 + 0.22 * k), yb - 9 * s)), w=1.0, a=0.6 * a)
    flick(sk, quad((lx + d * w * 0.3, (top + yb) * 0.5 - 20 * s), (lx + d * w * 0.1, (top + yb) * 0.5), (lx + d * w * 0.25, yb - 40 * s)),
          w=1.0, a=0.5 * a)
    wash(sk, P, col, wa)
    wash(sk, P, UMBERW, 0.15, k=1)


def lion_bed(sk, x, y, L=520, f=1, a=1.0, couch=False, col=WOOD, wa=0.42, s=1.0):
    """a lion bier (couch=False) or banquet couch (couch=True) standing on y, head end toward f (1 = right):
    a long bed frame on lion legs (front pair under the head, hind pair under the foot), a lion's head on a raised
    neck at the head end and the tail curling up at the foot (bier), or a raised head-board with a cushion and a low
    footboard (couch). Returns dict(top=(x, y) where a lying figure's back rests, head=(x, y), foot=(x, y), L)."""
    hh = (190 if not couch else 130) * s
    top = y - hh
    fr = 26 * s
    xa, xb = x - L / 2, x + L / 2
    hx = xb if f > 0 else xa
    fx = xa if f > 0 else xb
    for lx in (hx - f * 50 * s, fx + f * 50 * s):
        _lion_leg(sk, lx, top + fr, y, f, a, col, wa, s)
    frame = rect(xa, top, xb, top + fr)
    sk.occ(frame)
    pen(sk, _closed(frame), 2.6, a)
    flick(sk, seg((xa + 10, top + fr * 0.5), (xb - 10, top + fr * 0.5)), w=1.0, a=0.45 * a)
    wash(sk, frame, col, wa)
    if not couch:
        # the lion's head on a raised neck at the head end (local coords: +u toward f)
        def Pt(u, v):
            return (hx + f * u * s, top + v * s)
        neck = [Pt(-60, 0), Pt(-40, -40), Pt(-20, -78)]
        head = smooth(Pt(-20, -78), Pt(-14, -112), Pt(6, -128), Pt(34, -122), Pt(58, -106), Pt(66, -92),
                      Pt(56, -82), Pt(34, -78), Pt(22, -62), Pt(16, -34), Pt(10, 0))
        body = np.vstack([smooth(*neck), head])
        sk.occ(body)
        pen(sk, body, 2.6, a)
        sk.inkfill(ellpoly(*Pt(32, -106), 4.5 * s, 3.2 * s, 8), a=a, dur=0.05)          # eye
        ear = np.array([Pt(-4, -118), Pt(-8, -136), Pt(10, -128)])
        sk.occ(ear)
        ln(sk, ear, w=1.6, a=a)
        flick(sk, quad(Pt(52, -90), Pt(46, -86), Pt(40, -88)), w=1.2, a=0.8 * a)        # mouth
        for k in range(4):         # the mane ruff behind the face
            flick(sk, quad(Pt(-12 + k * 6, -108 + k * 12), Pt(-4 + k * 8, -100 + k * 14), Pt(4 + k * 6, -96 + k * 18)), w=1.0, a=0.6 * a)
        wash(sk, body, col, wa)
        wash(sk, body, GOLDW, 0.2, k=1)
        T = smooth(Pt(-L / s + 4, 4), Pt(-L / s - 18, -14), Pt(-L / s - 24, -50), Pt(-L / s - 8, -70))
        ln(sk, T, w=2.2, a=a)
        tuft = ellpoly(*T[-1], 6 * s, 9 * s, 8)
        sk.inkfill(tuft, a=0.85 * a, dur=0.05)
        return dict(top=(x, top), head=(hx - f * 70 * s, top), foot=(fx + f * 40 * s, top), L=L)
    # couch: raised head-board with a cushion, low footboard
    hb = np.vstack([quad((hx, top), (hx + f * 12, top - 50), (hx - f * 6, top - 86)), [(hx - f * 26, top - 84)],
                    quad((hx - f * 26, top - 84), (hx - f * 22, top - 40), (hx - f * 44, top))])
    sk.occ(hb)
    ln(sk, hb, w=2.2, a=a)
    wash(sk, hb, col, wa)
    cush = np.vstack([arc(x, top, L / 2 - 10, 16, 180, 360, 20), [(xb - 10, top), (xa + 10, top)]])
    sk.occ(cush)
    ln(sk, arc(x, top, L / 2 - 10, 16, 180, 360, 20), w=1.6, a=a)
    wash(sk, cush, LINEN, 0.45)
    fb = rect(min(fx, fx + f * 8), top - 34, max(fx, fx + f * 8), top)
    sk.occ(fb)
    ln(sk, _closed(fb), w=1.6, a=a)
    wash(sk, fb, col, wa)
    return dict(top=(x, top - 14), head=(hx - f * 60, top - 30), foot=(fx + f * 40, top - 14), L=L)


def block_throne(sk, x, y, s=1.0, f=1, a=1.0, col=WOOD, wa=0.45):
    """the Egyptian block throne (side view, facing f): a cube seat with a low back, the side panel's
    feather-pattern border (plain small squares), on a reed-mat base. Returns dict(seat=(x, y), feet=(x, y), top)"""
    w, hgt, bk = 120 * s, 100 * s, 46 * s
    xa, xb = x - w / 2, x + w / 2
    back_x = xa if f > 0 else xb
    blk = rect(xa, y - hgt, xb, y)
    bkp = rect(back_x - (0 if f > 0 else 34 * s), y - hgt - bk, back_x + (34 * s if f > 0 else 0), y - hgt)
    for P in (bkp, blk):
        sk.occ(P)
        pen(sk, _closed(P), 2.4, a)
        wash(sk, P, col, wa)
    # side panel: an inner frame and a row of small squares (the feather pattern) at the back and base
    ln(sk, _closed(rect(xa + 12 * s, y - hgt + 12 * s, xb - 12 * s, y - 10 * s)), w=1.2, a=0.7 * a)
    for k in range(6):
        yy = y - hgt + 16 * s + k * 14 * s
        sq = rect(back_x + f * 14 * s - 5 * s, yy, back_x + f * 14 * s + 5 * s, yy + 9 * s)
        flick(sk, _closed(sq), w=0.9, a=0.55 * a)
    for k in range(7):
        xx = xa + 18 * s + k * (w - 36 * s) / 6
        flick(sk, _closed(rect(xx - 4 * s, y - 24 * s, xx + 4 * s, y - 16 * s)), w=0.9, a=0.5 * a)
    wash(sk, rect(xa, y - hgt, xb, y - hgt + 10 * s), LINEN, 0.5, k=1)
    fs = rect(x + f * (w / 2 + 4 * s) - (0 if f > 0 else 70 * s), y - 14 * s, x + f * (w / 2 + 4 * s) + (70 * s if f > 0 else 0), y)
    sk.occ(fs)
    ln(sk, _closed(fs), w=1.6, a=a)
    wash(sk, fs, col, wa * 0.7)
    return dict(seat=(x, y - hgt), feet=(x + f * (w / 2 + 40 * s), y - 14 * s), top=y - hgt - bk)


def offering_table(sk, x, y, s=1.0, a=1.0, loaves=True, jar_=True):
    """a small table on a flared stand with loaves (domed and conical breads) and a jar. Returns the table top y."""
    th = 90 * s
    st = np.vstack([quad((x - 10 * s, y - th), (x - 8 * s, y - th * 0.4), (x - 26 * s, y)),
                    quad((x + 26 * s, y), (x + 8 * s, y - th * 0.4), (x + 10 * s, y - th))])
    sk.occ(st)
    ln(sk, _closed(st), w=1.8, a=a)
    wash(sk, st, WOOD, 0.4)
    tp = rect(x - 70 * s, y - th - 10 * s, x + 70 * s, y - th)
    sk.occ(tp)
    ln(sk, _closed(tp), w=1.8, a=a)
    wash(sk, tp, WOOD, 0.45)
    ty = y - th - 10 * s
    if loaves:
        for k, (dx, kind) in enumerate(((-44, 'dome'), (-14, 'cone'), (12, 'dome'), (40, 'cone'))):
            bx = x + dx * s
            if kind == 'dome':
                B = np.vstack([arc(bx, ty, 15 * s, 14 * s, 180, 360, 10), [(bx + 15 * s, ty)]])
            else:
                B = np.array([(bx - 9 * s, ty), (bx, ty - 34 * s), (bx + 9 * s, ty)])
            sk.occ(B)
            ln(sk, _closed(B), w=1.3, a=a)
            wash(sk, B, OCHRE, 0.5)
    if jar_:
        jar(sk, x + 60 * s, ty, h=44 * s, a=a)
    return ty


def blue_band_items(x0, x1, y, h, L, a=1.0, u=0.0):
    """dynamic items for THE ACCENT FLOOD BAND (S2 'flood' only): a narrow Egyptian-blue band with a wavy top line
    and a thin fill; the top edge drifts gently with u"""
    xs = np.linspace(x0, x1, max(12, int((x1 - x0) / 24)))
    top = np.array([(xx, y + 3 * math.sin(xx / 70.0 + u * 1.3)) for xx in xs])
    bot = np.array([(xx, y + h + 2 * math.sin(xx / 90.0 + 1 + u)) for xx in xs[::-1]])
    return [('q', np.vstack([top, bot]), 0.22 * a, L), ('r', top, 2.6, 0.95 * a, L),
            ('r', bot[::-1] + (0, -h * 0.45), 1.1, 0.45 * a, L)]


def _blue_line_fn(y_default, L):
    """dyn helper: the accent line under a floating chest (p22, p29, p33 only)"""
    def blue_line(u, x0, x1, y=None):
        yy = y_default if y is None else y
        xs = np.linspace(x0, x1, max(6, int((x1 - x0) / 20)))
        P = np.array([(xx, yy + 2.5 * math.sin(xx / 40.0 + u * 2)) for xx in xs])
        return [('r', P, 3.0, 0.95, L)]
    return blue_line


def _ground(pts):
    P = np.asarray(pts, float)
    return lambda x: float(np.interp(x, P[:, 0], P[:, 1]))


def _night_tone(sk, x0, x1, a=0.25):
    """a faint umber field over the whole set so night sets read umber even before the night value is applied"""
    wash(sk, rect(x0 - 60, -60, x1 + 60, 1140), UMBERW, a)


# =================================================================== S2 the two lands
def set_lands(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=302, **kw):
    """S2 the two lands: the Nile valley in cross-section (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    flood = variant == 'flood'
    fy, wy = 640.0, 668.0                    # field level, river level (low water)
    cl0, cl1 = x0 + W * 0.17, x0 + W * 0.83  # cliff feet
    rv0, rv1 = x0 + W * 0.43, x0 + W * 0.57  # river banks (top)
    shelf = 470.0
    surf_pts = [(x0 - 80, shelf - 10), (x0 + W * 0.06, shelf), (x0 + W * 0.115, shelf + 18), (x0 + W * 0.135, 560),
                (cl0, fy - 4), (x0 + W * 0.24, fy), (rv0 - 30, fy + 2), (rv0, fy + 10), (rv0 + 26, wy + 40),
                (x0 + W * 0.5, wy + 70), (rv1 - 26, wy + 40), (rv1, fy + 10), (rv1 + 30, fy + 2), (x0 + W * 0.76, fy),
                (cl1, fy - 4), (x0 + W * 0.865, 560), (x0 + W * 0.885, shelf + 18), (x0 + W * 0.94, shelf),
                (x1 + 80, shelf - 10)]
    surf = _ground(surf_pts)
    # the sky and a low sun
    R.L(0)
    soft_band(sk, x0 - 100, x1 + 100, 120, shelf + 10, SKYW, 0.32 if variant != 'dusk' else 0.5, n=3, amp=14, seed=seed)
    if variant == 'dusk':
        stars(sk, x0, x1, 30, 260, n=int(W / 60), a=0.5, seed=seed)
    sun = (x0 + W * 0.16, 190) if variant != 'dusk' else (x0 + W * 0.9, 410)
    P = ellpoly(sun[0], sun[1], 42, 42, 30)
    ln(sk, ell(sun[0], sun[1], 42, 42), w=2.0, a=0.85)
    wash(sk, P, OCHRE, 0.65)
    # far hills behind the desert, low
    ridge(sk, [(x0 - 80, shelf - 30), (x0 + W * 0.08, shelf - 70), (x0 + W * 0.2, shelf - 40), (x0 + W * 0.34, shelf - 8)],
          SAND, 0.3, w=2.4, base=shelf + 6, shade=0.3, a=0.7, seed=seed)
    ridge(sk, [(x0 + W * 0.66, shelf - 8), (x0 + W * 0.8, shelf - 55), (x0 + W * 0.92, shelf - 80), (x1 + 80, shelf - 40)],
          SAND, 0.3, w=2.4, base=shelf + 6, shade=0.3, a=0.7, seed=seed + 1)
    # the ground surface and the cut face of the section
    R.L(1)
    xs = np.linspace(x0 - 80, x1 + 80, 160)
    S_ = np.array([(x, surf(x)) for x in xs])
    body = np.vstack([S_, [(x1 + 80, 1140), (x0 - 80, 1140)]])
    sk.occ(body)
    pen(sk, S_, 3.4)
    wash(sk, body, SAND, 0.42)
    # strata under the surface: black soil (thick under the fields), sand and gravel, limestone at the bottom
    soil = np.array([(x, surf(x) + (70 if cl0 - 20 < x < cl1 + 20 else 14) + 8 * math.sin(x / 90.0)) for x in xs])
    blk = np.vstack([S_, soil[::-1]])
    wash(sk, np.vstack([S_[(xs > cl0 - 40) & (xs < cl1 + 40)], soil[(xs > cl0 - 40) & (xs < cl1 + 40)][::-1]]), OSIRISW, 0.78, k=1)
    ln(sk, soil[(xs > cl0 - 60) & (xs < cl1 + 60)], w=1.4, a=0.6)
    for yy, amp in ((830, 18), (930, 14), (1010, 10)):
        L_ = np.array([(x, max(yy + amp * math.sin(x / 140.0 + yy), surf(x) + 90)) for x in xs])
        ln(sk, L_, w=1.3, a=0.5)
    for _ in range(int(W / 7)):
        x = rng.uniform(x0, x1)
        y = rng.uniform(surf(x) + 90, 1075)
        sk.inkfill(ellpoly(x, y, rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), 6), a=0.4, dur=0.02)
    wash(sk, np.vstack([np.array([(x, 1010 + 10 * math.sin(x / 140.0 + 1010)) for x in xs]), [(x1 + 80, 1140), (x0 - 80, 1140)]]),
         LIMESTONE, 0.5, k=2)
    hatch_P = np.vstack([np.array([(x, 1016 + 10 * math.sin(x / 140.0 + 1010)) for x in xs]), [(x1 + 80, 1100), (x0 - 80, 1100)]])
    sk.hatch(hatch_P, ang=35, sp=16, w=1.0, a=0.35, total=0.4)
    # the red land: sienna over the desert, ripple strokes, scree under the cliff faces
    R.L(2)
    for side in (-1, 1):
        des = np.array([(x, surf(x)) for x in xs if (x < cl0 + 10 if side < 0 else x > cl1 - 10)])
        if side < 0:
            Pd = np.vstack([des, [(des[-1][0], des[-1][1] + 60), (x0 - 80, shelf + 60)]])
        else:
            Pd = np.vstack([des, [(x1 + 80, shelf + 60), (des[0][0], des[0][1] + 60)]])
        wash(sk, Pd, SIENNA, 0.38)
        for _ in range(12):
            x = rng.uniform(x0 + 10, x0 + W * 0.1) if side < 0 else rng.uniform(x0 + W * 0.9, x1 - 10)
            y = surf(x) + rng.uniform(8, 40)
            flick(sk, quad((x, y), (x + 20, y - 4), (x + 44, y)), w=1.0, a=0.45)
        cx = x0 + W * 0.13 if side < 0 else x0 + W * 0.87
        for k in range(5):     # strata on the cliff face
            yy = shelf + 26 + k * 30
            flick(sk, seg((cx - side * 30 + side * k * 4, yy), (cx + side * 16 + side * k * 6, yy + 4)), w=1.1, a=0.55)
    # the black land: crops in rows on both fields (not in the flood), palms and a shaduf-free bank
    R.L(3)
    if not flood:
        for (a_, b_) in ((cl0 + 40, rv0 - 40), (rv1 + 40, cl1 - 40)):
            for x in np.arange(a_, b_, 13):
                y = surf(x)
                h = rng.uniform(22, 36)
                flick(sk, quad((x, y), (x + 1, y - h * 0.6), (x + rng.uniform(-3, 4), y - h)), w=1.1, a=0.7)
                if rng.random() < 0.5:
                    sk.inkfill(ellpoly(x + 1, y - h - 4, 2.2, 5, 6), a=0.6, dur=0.02)
            wash(sk, np.vstack([seg((a_, fy), (b_, fy)), seg((b_, fy - 34), (a_, fy - 34))]), OCHRE, 0.35)
    for px, lean, h in ((rv0 - 70, -0.05, 230), (rv0 - 140, 0.04, 190), (rv1 + 90, 0.06, 240), (rv1 + 170, -0.03, 180)):
        palm(sk, px, surf(px), h=h, lean=lean, seed=int(px) % 97)
    # the river in the channel: olive-grey wash and ink strokes (never blue)
    R.L(4)
    river = np.array([(x, surf(x)) for x in xs if rv0 + 6 < x < rv1 - 6])
    wpoly = np.vstack([[(rv0 + 12, wy)], river[river[:, 1] > wy], [(rv1 - 12, wy)]])
    wash(sk, wpoly, SEA, 0.55)
    wash(sk, wpoly, OLIVE, 0.2, k=1)
    ln(sk, seg((rv0 + 12, wy), (rv1 - 12, wy)), w=1.8, a=0.8)
    for k in range(5):
        yy = wy + 9 + k * 9
        xa = rv0 + 26 + k * 7
        flick(sk, seg((xa + rng.uniform(0, 30), yy), (rv1 - 26 - k * 7 - rng.uniform(0, 30), yy)), w=1.0, a=0.45)
    reeds(sk, rv0 - 20, rv0 + 18, fy + 8, n=6, h=40, seed=seed)
    reeds(sk, rv1 - 18, rv1 + 20, fy + 8, n=6, h=40, seed=seed + 1)
    # the flood: the one accent band over the black field, from cliff foot to cliff foot
    flood_y = fy - 30

    def flood_items(u, k=1.0, L=layer + 8):
        y = wy + (flood_y - wy) * max(0.0, min(1.0, k))
        xs2 = np.linspace(cl0 - 40, cl1 + 40, 120)
        m = np.array([surf(x) > y + 1 for x in xs2])
        if not m.any():
            return []
        idx = np.where(m)[0]
        xa, xb = xs2[idx[0]], xs2[idx[-1]]
        xx = np.linspace(xa, xb, max(16, int((xb - xa) / 20)))
        top = np.array([(x, y + 2.5 * math.sin(x / 60.0 + u * 1.2)) for x in xx])
        bot = np.array([(x, max(surf(x), y + 2)) for x in xx[::-1]])
        return [('q', np.vstack([top, bot]), 0.2, L), ('r', top, 2.8, 0.95, L),
                ('r', top[2:-2] + (0, 9), 1.1, 0.4, L)]
    if flood:
        R.L(8)
        for it in flood_items(0.0, 1.0):
            if it[0] == 'q':
                sk.redfill(it[1], a=it[2], dur=1.2)
            else:
                sk.red(it[1], w=it[2], a=it[3], wob=0.3)
    def ripples(u, L=layer + 8):
        out = []
        for k in range(3):
            yy = wy + 12 + k * 12
            ph = (u * 30 + k * 40) % 80
            P = seg((rv0 + 40 + ph, yy), (rv1 - 60 + ph * 0.3, yy), 8)
            for q in dashed(P, 40, 30, phase=ph):
                out.append(('s', q, 1.0, 0.45, L))
        return out
    an.update(ground=surf, field_l=(cl0 + 40, rv0 - 40), field_r=(rv1 + 40, cl1 - 40), river=(rv0, rv1, wy),
              desert_l=(x0 + W * 0.05, surf(x0 + W * 0.05)), desert_r=(x0 + W * 0.95, surf(x0 + W * 0.95)),
              plough=(x0 + W * 0.3, fy), flood_y=flood_y, sun=sun, behind_layer=layer + 3,
              night=0.45 if variant == 'dusk' else 0.0, bounds=(x0, x1, 0, 1080),
              glows=[(sun[0], sun[1], 200)] if variant == 'dusk' else [])
    an['dyn'] = {'flood': flood_items, 'ripples': ripples}
    return R.finish(an)


# =================================================================== S3 the palace hall
def set_palace(sk, variant='throne', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=303, chest=False, **kw):
    """S3 the palace hall: papyrus columns, throne dais; banquet dressing; night lit by lamps (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant in ('night', 'night_empty')
    banquet = variant in ('banquet', 'night')
    floor = 880.0
    ceil = 150.0
    lamps = []
    lamp_xs = []
    if banquet or night:
        lamp_xs = [x0 + W * 0.415, x0 + W * 0.585] + ([x0 + W * 0.04, x0 + W * 0.96] if W > 1500 else [])
    if night:       # the lamps ink first: the hall inks outward from them
        R.L(7)
        for i, lx in enumerate(lamp_xs):
            lamps.append(lamp_stand(sk, lx, floor + 20, h=230, seed=i))
        R.L(6)
        for (lx, ly) in lamps:
            _soft_glow(sk, lx, ly + 90, 380, 300, a=0.5)
        _soft_glow(sk, x0 + W * 0.5, floor - 160, W * 0.42, 380, a=0.35)
    # back wall
    R.L(0)
    wall = rect(x0 - 60, ceil, x1 + 60, floor)
    wash(sk, wall, LIMESTONE, 0.55)
    wash(sk, rect(x0 - 60, floor - 70, x1 + 60, floor), UMBERW, 0.3, k=1)
    ln(sk, seg((x0 - 60, floor - 70), (x1 + 60, floor - 70)), w=1.6, a=0.7)
    ln(sk, seg((x0 - 60, floor - 78), (x1 + 60, floor - 78)), w=1.0, a=0.5)
    kheker(sk, x0 - 40, x1 + 40, ceil + 70, h=40, a=0.75)
    ln(sk, seg((x0 - 60, ceil + 78), (x1 + 60, ceil + 78)), w=1.2, a=0.6)
    # ruled empty registers on the back wall (no false writing)
    for yy in (ceil + 230, ceil + 420):
        ln(sk, seg((x0 - 60, yy), (x1 + 60, yy)), w=1.0, a=0.35)
    # high clerestory grilles
    ncol = max(4, int(round(W / 400)))
    for k in range(ncol - 1):
        gx = x0 + W * (k + 1) / ncol
        G = rect(gx - 60, ceil + 100, gx + 60, ceil + 160)
        ln(sk, _closed(G), w=1.4, a=0.65)
        wash(sk, G, UMBERW if not night else DARK, 0.4, k=2)
        for j in range(1, 6):
            flick(sk, seg((gx - 60 + j * 20, ceil + 100), (gx - 60 + j * 20, ceil + 160)), w=1.6, a=0.75)
    # ceiling: an umber band with stars and the architrave
    R.L(1)
    C = rect(x0 - 60, -40, x1 + 60, ceil)
    sk.occ(C)
    wash(sk, C, UMBERW, 0.55)
    for _ in range(int(W / 70)):
        egypt_star(sk, rng.uniform(x0, x1), rng.uniform(10, ceil - 50), r=rng.uniform(7, 11), a=0.6)
    arch = rect(x0 - 60, ceil - 40, x1 + 60, ceil)
    sk.occ(arch)
    pen(sk, seg((x0 - 60, ceil), (x1 + 60, ceil)), 2.8)
    pen(sk, seg((x0 - 60, ceil - 40), (x1 + 60, ceil - 40)), 2.4)
    wash(sk, arch, STONE, 0.4)
    # columns
    R.L(2)
    ncol = max(4, int(round(W / 400)))
    cols = [x0 + W * (i + 0.5) / ncol for i in range(ncol)]
    if banquet or night:
        cols = [c for c in cols if abs(c - (x0 + W * 0.5)) > 120]
    for cx in cols:
        papyrus_column(sk, cx, floor, floor - ceil, r=34, open_=True)
    # floor
    R.L(3)
    F = rect(x0 - 60, floor, x1 + 60, 1140)
    sk.occ(F)
    pen(sk, seg((x0 - 60, floor), (x1 + 60, floor)), 3.0)
    wash(sk, F, SAND, 0.4)
    wash(sk, rect(x0 - 60, floor, x1 + 60, floor + 40), UMBERW, 0.2, k=1)
    for yy in (930, 1000):
        ln(sk, seg((x0 - 60, yy), (x1 + 60, yy)), w=1.0, a=0.35)
    for k in range(int(W / 160) + 2):
        xx = x0 + k * 160 + (40 if k % 2 else 0)
        flick(sk, seg((xx, floor + 4), (xx, 928)), w=0.8, a=0.3)
    an['ground'] = lambda x: floor
    an['floor'] = floor
    # throne dais
    R.L(4)
    if variant == 'throne':
        dx0, dx1 = x0 + W * 0.64, x0 + W * 0.94
        for k in range(3):
            st = rect(dx0 + k * 30, floor - (k + 1) * 26, dx1, floor - k * 26)
            sk.occ(st)
            ln(sk, np.vstack([(dx0 + k * 30, floor - k * 26), (dx0 + k * 30, floor - (k + 1) * 26), (dx1 + 40, floor - (k + 1) * 26)]), w=2.2)
            wash(sk, st, STONE, 0.4)
        top = floor - 78
        th = block_throne(sk, x0 + W * 0.8, top, s=1.4, f=-1)
        an.update(throne=th['seat'], throne_feet=th['feet'], dais=(dx0, dx1, top))
    # banquet dressing: couches, tables, lamps
    couches, tables = [], []
    if banquet:
        R.L(5)
        for cx, f in ((x0 + W * 0.14, 1), (x0 + W * 0.31, 1), (x0 + W * 0.69, -1), (x0 + W * 0.86, -1)):
            couches.append(lion_bed(sk, cx, floor + 30, L=300, f=-f, couch=True))
        R.L(7)
        for tx in (x0 + W * 0.225, x0 + W * 0.775):
            tables.append((tx, offering_table(sk, tx, floor + 120, s=1.0)))
        if not night:
            for i, lx in enumerate(lamp_xs):
                lamps.append(lamp_stand(sk, lx, floor + 20, h=230, seed=i))
    if night and not lamps:
        pass
    if chest:
        R.L(6)
        cx, cy = x0 + W * 0.5, floor + 60
        P = np.array([(cx - 230, cy), (cx - 240, cy - 90), (cx + 240, cy - 90), (cx + 230, cy)])
        ln(sk, _closed(P), w=1.4, a=0.4)
    an.update(couches=couches, tables=tables, lamps=lamps, chest=(x0 + W * 0.5, floor + 60), cols=cols,
              behind_layer=layer + 6, night=0.74 if night else 0.0,
              glows=[(lx, ly + 60, 300) for (lx, ly) in lamps] if night else [], bounds=(x0, x1, 0, 1080))

    def flames(u, L=layer + 9):
        out = []
        for i, (lx, ly) in enumerate(lamps):
            out += flame_items(lx, ly, u, s=0.42, k=1.0, L=L, tongues=2, glow=night, seed=i)
        return out
    an['dyn'] = {'flames': flames}
    return R.finish(an)


# =================================================================== S4 the Nile at night
def set_nile(sk, variant='river', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=304, **kw):
    """S4 the Nile at night; the Tanitic mouth; the open sea (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    hor = 520.0 if variant != 'sea' else 560.0
    mx, my, mr = x0 + W * 0.72, 210.0, 50.0
    R.L(0)
    _night_tone(sk, x0, x1, 0.12)
    stars(sk, x0, x1, 20, hor - 120, n=int(W / 40), a=0.55, seed=seed)
    moon(sk, mx, my, mr)
    R.L(1)
    if variant == 'river':
        # the far bank: a low dark strip with palms
        fb = np.array([(x, hor + 6 * math.sin(x / 160.0)) for x in np.linspace(x0 - 80, x1 + 80, 60)])
        bank = np.vstack([fb, (fb + (0, 24))[::-1]])
        sk.occ(bank)
        ln(sk, fb, w=2.2)
        wash(sk, bank, UMBERW, 0.5)
        ridge(sk, [(x0 - 80, hor - 26), (x0 + W * 0.3, hor - 44), (x0 + W * 0.55, hor - 20), (x0 + W * 0.8, hor - 50),
                   (x1 + 80, hor - 30)], SAND, 0.25, w=1.8, base=hor + 2, shade=0.2, a=0.55, seed=seed)
        for g in (0.08, 0.3, 0.47, 0.86):         # palms in groves, not a row
            for j in range(int(rng.integers(2, 5))):
                px = x0 + W * g + j * rng.uniform(30, 60) + rng.uniform(-20, 20)
                palm(sk, px, hor + 6, h=rng.uniform(70, 130), lean=rng.uniform(-0.1, 0.1), a=0.85, wa=0.3, fronds=7)
        top_w = hor + 24
    elif variant == 'mouth':
        # two low sand spits narrowing to the mouth; the sea horizon beyond
        sea_h = hor - 70
        _S.sea(sk, x0 - 80, x1 + 80, sea_h, hor + 10, a=0.6, wa=0.25, seed=seed)
        for side in (-1, 1):
            xe = x0 - 80 if side < 0 else x1 + 80
            xm = x0 + W * (0.44 if side < 0 else 0.56)
            S_ = smooth((xe, hor - 34), (x0 + W * (0.22 if side < 0 else 0.78), hor - 26), (xm, hor + 6))
            spit = np.vstack([S_, [(xm, hor + 26), (xe, hor + 26)]])
            sk.occ(spit)
            pen(sk, S_, 2.6)
            ln(sk, seg((xm, hor + 8), (xm + side * 0, hor + 24)), w=1.2, a=0.6)
            wash(sk, spit, SAND, 0.5)
            wash(sk, np.vstack([S_ + (0, 10), [(xm, hor + 26), (xe, hor + 26)]]), UMBERW, 0.2, k=1)
            reeds(sk, min(xe, xm), max(xe, xm), hor - 4, n=10, h=26, a=0.6)
            for j in range(3):
                px = x0 + W * (0.06 + 0.05 * j if side < 0 else 0.9 - 0.05 * j)
                palm(sk, px, float(np.interp(px, S_[:, 0] if side < 0 else S_[::-1, 0], S_[:, 1] if side < 0 else S_[::-1, 1])) + 4,
                     h=rng.uniform(70, 110), lean=rng.uniform(-0.1, 0.1), a=0.85, wa=0.3, fronds=7)
        top_w = hor + 12
    else:
        _S.sea(sk, x0 - 80, x1 + 80, hor, 1100, a=0.7, wa=0.36, seed=seed)
        top_w = hor
    # the water
    R.L(2)
    if variant != 'sea':
        wpoly = rect(x0 - 80, top_w, x1 + 80, 1140)
        wash(sk, wpoly, SEA, 0.42)
        soft_band(sk, x0 - 80, x1 + 80, top_w, top_w + 200, OLIVE, 0.2, n=3, amp=10, seed=seed, down=True)
        water_strokes(sk, x0 - 60, x1 + 60, top_w, 1080, a=0.55)
    else:
        cloud(sk, mx - 260, my + 120, s=0.9, a=0.6, wa=0.25)
        cloud(sk, x0 + W * 0.2, 260, s=0.7, a=0.5, flip=-1)
        for k in range(7):      # swell: long low crests, bigger toward the viewer
            yy = hor + 40 + k * 70 + k * k * 4
            amp = 5 + k * 2.5
            P = np.array([(x, yy + amp * math.sin(x / (110 + k * 30) + k * 1.7)) for x in np.linspace(x0 - 60, x1 + 60, 90)])
            for q in dashed(P, 200 + k * 50, 60 + k * 10, rng.uniform(0, 200)):
                flick(sk, q, w=1.3 + 0.15 * k, a=0.75)
    # the moon's broken reflection: ochre dashes over a narrow lifted column
    sk.glow(np.array([(mx - 20, top_w + 4), (mx + 20, top_w + 4), (mx + 90, 1090), (mx - 90, 1090)]), a=0.35, dur=0.8)
    for k in range(12):
        yy = top_w + 14 + k * (1080 - top_w - 40) / 12
        hw = 18 + k * 5
        xx = mx + rng.uniform(-10, 10)
        Pd = rect(xx - hw, yy - 2, xx + hw, yy + 3)
        wash(sk, Pd, OCHRE, 0.75 - k * 0.03, k=k % 3)
        flick(sk, seg((xx - hw * 0.7, yy), (xx + hw * 0.7, yy)), w=1.0, a=0.35)
    # the near bank (river and mouth): reeds and papyrus at the left
    R.L(3)
    gpts = [(x0 - 80, top_w + 40), (x1 + 80, top_w + 40)]
    if variant != 'sea':
        nb = smooth((x0 - 80, 860), (x0 + W * 0.15, 880), (x0 + W * 0.3, 940), (x0 + W * 0.4, 1010), (x0 + W * 0.45, 1100))
        body = np.vstack([nb, [(x0 - 80, 1140)]])
        sk.occ(body)
        pen(sk, nb, 3.0)
        wash(sk, body, UMBERW, 0.55)
        wash(sk, body, OSIRISW, 0.25, k=1)
        for cx_, n_, h_ in ((x0 + W * 0.04, 7, 300), (x0 + W * 0.15, 6, 250), (x0 + W * 0.27, 5, 200)):
            papyrus_clump(sk, cx_, float(np.interp(cx_, nb[:, 0], nb[:, 1])) + 8, n=n_, h=h_, seed=int(cx_) % 50)
        reeds(sk, x0, x0 + W * 0.4, 900, n=18, h=50, seed=seed)
        gpts = [(x0 - 80, 870), (x0 + W * 0.15, 890), (x0 + W * 0.3, 950), (x0 + W * 0.4, 1020), (x0 + W * 0.46, 1080),
                (x1 + 80, 1080)]
        for k in range(5):
            lotus_pad(sk, x0 + W * (0.52 + 0.08 * k) + rng.uniform(-30, 30), 980 + rng.uniform(-40, 60), r=rng.uniform(20, 30),
                      bud=(k == 2))
    fx_, fy_ = x0 + W * 0.56, (top_w + 1080) * 0.5 + 20
    an.update(float=(fx_, fy_), waterline=fy_, moon=(mx, my, mr), bank=(x0 + W * 0.12, 885),
              ground=_ground(gpts), night=0.72, glows=[(mx, my, 260)], bounds=(x0, x1, 0, 1080), behind_layer=layer + 2)

    def water(u, L=layer + 9):
        out = sea_ripples(x0, x1, top_w, 1080, u, L, a=0.35, seed=seed)
        for k in range(5):
            yy = top_w + 30 + k * 70
            ph = math.sin(u * 1.3 + k)
            out.append(('w', rect(mx - 30 - k * 6 + ph * 8, yy - 3, mx + 30 + k * 6 + ph * 8, yy + 3), OCHRE, 0.25, L))
        return out
    an['dyn'] = {'water': water, 'blue_line': _blue_line_fn(fy_ + 6, layer + 9)}
    return R.finish(an)


# =================================================================== S5 Byblos
def cedar(sk, x, y, h=120, a=0.8, wa=0.35):
    """a cedar of Lebanon, small and far: a trunk and three or four flat tiers of foliage"""
    ln(sk, seg((x, y), (x, y - h)), w=1.6, a=a)
    for k in range(4):
        ty = y - h * (0.3 + 0.2 * k)
        hw = h * (0.42 - 0.08 * k)
        P = np.vstack([quad((x - hw, ty + 6), (x - hw * 0.4, ty - 10), (x, ty - 12)),
                       quad((x, ty - 12), (x + hw * 0.4, ty - 10), (x + hw, ty + 6))])
        T = np.vstack([P, [(x, ty + 2)]])
        sk.occ(T)
        flick(sk, P, w=1.3, a=a)
        wash(sk, T, OLIVE, wa)


def heath_tree(sk, x, y, h=260, a=1.0, wa=0.4, seed=7):
    """the young tree on the Byblos shore (Plutarch's erica, a heath / tamarisk): a slim forked trunk and soft feathery
    foliage in loose clumps. Returns dict(base, crown, trunk) (trunk: (x, y) mid-trunk, where the chest lodges)."""
    rng = np.random.default_rng(seed)
    T = smooth((x, y), (x - 6, y - h * 0.35), (x + 8, y - h * 0.62), (x + 2, y - h * 0.8))
    B1 = quad((x + 6, y - h * 0.6), (x + 40, y - h * 0.72), (x + 70, y - h * 0.86))
    B2 = quad((x - 2, y - h * 0.48), (x - 40, y - h * 0.6), (x - 66, y - h * 0.75))
    for P, ww in ((T, 16), (B1, 7), (B2, 7)):
        Q = strip(P, ww)
        sk.occ(Q)
        ln(sk, P + (-ww / 2, 0), w=2.0, a=a)
        ln(sk, P + (ww / 2, 0), w=1.6, a=a)
        wash(sk, Q, UMBERW, 0.4)
    for cx, cy, r in ((x + 2, y - h * 0.92, 70), (x + 74, y - h * 0.86, 52), (x - 70, y - h * 0.78, 54),
                      (x + 30, y - h * 0.72, 48), (x - 34, y - h * 0.66, 44)):
        for _ in range(14):
            a0 = rng.uniform(0, 2 * math.pi)
            px, py = cx + math.cos(a0) * r * rng.uniform(0.2, 0.9), cy + math.sin(a0) * r * 0.7 * rng.uniform(0.2, 0.9)
            flick(sk, quad((px, py), (px + rng.uniform(-6, 6), py + 8), (px + rng.uniform(-10, 10), py + rng.uniform(16, 26))),
                  w=1.0, a=0.6 * a)
        P = ellpoly(cx, cy, r, r * 0.7, 20)
        wash(sk, P, OLIVE, wa)
    tufts_y = y
    for k in range(6):
        xx = x + rng.uniform(-50, 50)
        flick(sk, quad((xx, tufts_y), (xx + 3, tufts_y - 10), (xx + rng.uniform(-8, 8), tufts_y - 22)), w=1.0, a=0.6)
    return dict(base=(x, y), crown=(x, y - h * 0.92), trunk=(x, y - h * 0.4))


def _ashlar(sk, x0, x1, y0, y1, a=0.55, rng=None, ch=56):
    """dressed stone courses (Byblos walls): horizontal joints and staggered vertical joints"""
    rng = rng or sk.rng
    y, k = y0 + ch, 0
    while y < y1 - 4:
        ln(sk, seg((x0, y), (x1, y)), w=1.0, a=a, wob=0.3)
        xx = x0 + (k % 2) * 70 + rng.uniform(0, 30)
        while xx < x1:
            flick(sk, seg((xx, y - ch), (xx, y)), w=0.9, a=a * 0.8)
            xx += rng.uniform(110, 170)
        y += ch
        k += 1


def byblos_pillar(sk, x, yb, ytop, a=1.0):
    """the dressed trunk pillar of the Byblos hall: a round, slightly tapering trunk with knots, a square block capital
    under the roof beam, on a stone base. Returns dict(base=(x, yb), top=(x, ytop), mid=(x, y))"""
    r0, r1 = 62, 52
    base = rect(x - 80, yb - 26, x + 80, yb)
    sk.occ(base)
    ln(sk, _closed(base), w=2.2, a=a)
    wash(sk, base, STONE, 0.45)
    L_ = smooth((x - r0, yb - 26), (x - r0 + 4, (yb + ytop) / 2), (x - r1, ytop + 40))
    R_ = smooth((x + r0, yb - 26), (x + r0 - 2, (yb + ytop) / 2), (x + r1, ytop + 40))
    P = np.vstack([L_, R_[::-1]])
    sk.occ(P)
    pen(sk, L_, 3.2, a)
    pen(sk, R_, 2.8, a)
    for yy in np.linspace(ytop + 90, yb - 80, 5):
        flick(sk, arc(x + 10, yy, 10, 6, 0, 360, 10), w=1.1, a=0.6 * a)
    for k in range(6):
        xx = x - r0 * 0.6 + k * r0 * 0.24
        flick(sk, seg((xx, ytop + 60), (xx + 2, yb - 40)), w=0.8, a=0.3 * a)
    wash(sk, P, WOOD, 0.5)
    wash(sk, np.vstack([seg((x + 10, yb - 26), (x + 10, ytop + 40)), R_[::-1]]), UMBERW, 0.25, k=1)
    cap = rect(x - 78, ytop, x + 78, ytop + 40)
    sk.occ(cap)
    ln(sk, _closed(cap), w=2.2, a=a)
    wash(sk, cap, WOOD, 0.55)
    return dict(base=(x, yb), top=(x, ytop), mid=(x, (yb + ytop) / 2))


def set_byblos(sk, variant='shore', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=305, pillar=True, tree=True, **kw):
    """S5 Byblos: the shore with the young tree; the spring; the palace hall with the pillar; the night nursery
    (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant in ('shore', 'spring'):
        hor = 470.0
        R.L(0)
        soft_band(sk, x0 - 80, x1 + 80, 200, hor + 4, SKYW, 0.35, n=3, amp=14, seed=seed)
        mts = ridge(sk, [(x0 + W * 0.3, hor), (x0 + W * 0.48, hor - 150), (x0 + W * 0.62, hor - 120), (x0 + W * 0.78, hor - 230),
                         (x0 + W * 0.92, hor - 180), (x1 + 80, hor - 210)], OLIVE, 0.36, w=3.0, base=hor + 2, shade=0.45,
                    a=0.85, seed=seed)
        for k in range(14):
            cx = x0 + W * rng.uniform(0.5, 1.0)
            top = float(np.interp(cx, mts[:, 0], mts[:, 1]))
            cedar(sk, cx, top + rng.uniform(30, 90), h=rng.uniform(40, 70), a=0.7)
    if variant == 'shore':
        R.L(1)
        _S.sea(sk, x0 - 80, x0 + W * 0.8, hor, 1140, a=0.7, wa=0.3, seed=seed)
        R.L(2)
        shore = smooth((x0 + W * 0.2, 1100), (x0 + W * 0.34, 900), (x0 + W * 0.48, 760), (x0 + W * 0.6, 640), (x0 + W * 0.68, hor + 30),
                       (x1 + 80, hor + 6))
        beach = np.vstack([shore, [(x1 + 80, 1140), (x0 + W * 0.2, 1140)]])
        sk.occ(beach)
        pen(sk, shore, 3.0)
        wash(sk, beach, SAND, 0.5)
        for k in range(3):
            F = shore + (-14 - k * 16, 4)
            for q in dashed(F, rng.uniform(80, 160), rng.uniform(40, 120), rng.uniform(0, 200)):
                flick(sk, q, w=1.2, a=0.5 - 0.12 * k)
        _S.rock(sk, x0 + W * 0.82, 900, 90, 50, seed=seed)
        _S.rock(sk, x0 + W * 0.93, 990, 120, 60, seed=seed + 1)
        R.L(3)
        tx, ty = x0 + W * 0.58, 820.0
        if tree:
            tr = heath_tree(sk, tx, ty, h=430)
        else:
            tr = dict(base=(tx, ty), crown=(tx, ty - 300), trunk=(tx, ty - 130))
        an.update(tree=tr['base'], trunk=tr['trunk'], crown=tr['crown'], sea_y=hor,
                  ground=lambda x: min(1050.0, max(float(np.interp(x, shore[:, 0], shore[:, 1])) + 120, 840.0)),
                  float=(x0 + W * 0.3, 700), night=0.0, bounds=(x0, x1, 0, 1080))

        def seaf(u, L=layer + 9):
            return sea_ripples(x0, x0 + W * 0.55, hor, 790, u, L, a=0.4, seed=seed)
        an['dyn'] = {'sea': seaf, 'blue_line': _blue_line_fn(700, layer + 9)}
        return R.finish(an)
    if variant == 'spring':
        R.L(1)
        land = np.array([(x0 - 80, hor + 20), (x1 + 80, hor + 40)])
        G = rect(x0 - 80, hor + 20, x1 + 80, 1140)
        sk.occ(G)
        pen(sk, seg((x0 - 80, hor + 20), (x1 + 80, hor + 40)), 2.4, 0.8)
        wash(sk, G, SAND, 0.4)
        soft_band(sk, x0 - 80, x1 + 80, hor + 20, 760, OLIVE, 0.25, n=3, amp=16, seed=seed)
        R.L(2)
        # the rock outcrop with the spring
        for (rx, ry, a_, b_) in ((x0 + W * 0.72, 700, 260, 200), (x0 + W * 0.88, 640, 220, 260), (x0 + W * 0.6, 780, 160, 90)):
            _S.rock(sk, rx, ry, a_, b_, seed=int(rx) % 31, cracks=3)
        # water falling from a cleft into a stone basin, then a pool
        sx, sy = x0 + W * 0.7, 560.0
        bx, by = x0 + W * 0.64, 900.0
        for k in range(3):
            flick(sk, quad((sx + k * 8, sy), (sx + k * 8 - 20, sy + 120), (bx + 40 + k * 10, by - 70)), w=1.3, a=0.7)
        R.L(3)
        basin = np.vstack([seg((bx - 170, by - 70), (bx + 170, by - 70)), seg((bx + 150, by), (bx - 150, by))])
        sk.occ(basin)
        pen(sk, _closed(basin), 2.6)
        wash(sk, basin, STONE, 0.45)
        ln(sk, arc(bx, by - 70, 160, 14, 0, 360, 24), w=1.4, a=0.8)
        wash(sk, ellpoly(bx, by - 70, 156, 12, 20), SEA, 0.5)
        pool = ellpoly(bx - 120, 990, 330, 50, 30)
        sk.occ(pool)
        ln(sk, _closed(pool), w=2.0, a=0.8)
        wash(sk, pool, SEA, 0.45)
        water_strokes(sk, bx - 400, bx + 160, 960, 1030, a=0.4)
        reeds(sk, bx - 480, bx - 300, 980, n=8, h=50)
        seat = _S.rock(sk, x0 + W * 0.3, 900, 120, 44, seed=seed + 4, cracks=1)
        heath_tree(sk, x0 + W * 0.12, 880, h=280, seed=3)
        an.update(seat=(x0 + W * 0.3, 860), basin=(bx, by - 70), ground=lambda x: 905.0, night=0.0,
                  bounds=(x0, x1, 0, 1080), behind_layer=layer + 2)
        return R.finish(an)
    # the palace hall at Byblos (day) / the nursery (night)
    night = variant == 'nursery'
    floor = 900.0
    beam = 210.0
    hx, hy = x0 + W * 0.62, floor + 40
    if night:
        R.L(7)
        flame(sk, hx, hy - 10, s=1.5, tongues=3, seed=2)
        R.L(6)
        _soft_glow(sk, hx, hy - 160, 520, 420, a=0.6)
        _soft_glow(sk, hx, hy - 40, 240, 150, a=0.55)
    R.L(0)
    wall = rect(x0 - 60, beam, x1 + 60, floor)
    wash(sk, wall, STONE, 0.42)
    wash(sk, wall, SAND, 0.2, k=1)
    _ashlar(sk, x0 - 60, x1 + 60, beam + 40, floor, a=0.5, rng=rng)
    # a doorway at the right, a small high window at the left
    dx = x0 + W * 0.86
    D = rect(dx - 90, floor - 360, dx + 90, floor)
    sk.occ(D)
    pen(sk, _closed(D), 2.6)
    wash(sk, D, DARK if night else UMBERW, 0.6)
    lint = rect(dx - 120, floor - 400, dx + 120, floor - 360)
    sk.occ(lint)
    ln(sk, _closed(lint), w=2.2)
    wash(sk, lint, STONE, 0.5)
    wn = rect(x0 + W * 0.12, beam + 90, x0 + W * 0.18, beam + 190)
    sk.occ(wn)
    ln(sk, _closed(wn), w=2.0)
    wash(sk, wn, DARK if night else SKYW, 0.6)
    # the ceiling: cedar beams on corbels, the main beam across the room
    R.L(1)
    C = rect(x0 - 60, -40, x1 + 60, beam)
    sk.occ(C)
    wash(sk, C, WOOD, 0.45)
    wash(sk, C, UMBERW, 0.3, k=1)
    for k in range(int(W / 120) + 2):
        bx_ = x0 - 30 + k * 120
        E = ellpoly(bx_, beam - 70, 30, 30, 14)
        sk.occ(E)
        ln(sk, _closed(E), w=1.8)
        flick(sk, arc(bx_, beam - 70, 14, 14, 0, 300, 10), w=1.0, a=0.5)
        wash(sk, E, WOOD, 0.5)
    mb = rect(x0 - 60, beam - 34, x1 + 60, beam)
    sk.occ(mb)
    pen(sk, seg((x0 - 60, beam), (x1 + 60, beam)), 3.0)
    pen(sk, seg((x0 - 60, beam - 34), (x1 + 60, beam - 34)), 2.4)
    wash(sk, mb, WOOD, 0.55)
    # floor
    R.L(2)
    F = rect(x0 - 60, floor, x1 + 60, 1140)
    sk.occ(F)
    pen(sk, seg((x0 - 60, floor), (x1 + 60, floor)), 3.0)
    wash(sk, F, SAND, 0.42)
    for yy in (950, 1020):
        ln(sk, seg((x0 - 60, yy), (x1 + 60, yy)), w=1.0, a=0.3)
    # a stone bench along the wall with two jars
    bxa = x0 + W * (0.5 if not night else 0.36)
    bench = rect(bxa, floor - 70, bxa + 300, floor)
    sk.occ(bench)
    pen(sk, _closed(bench), 2.4)
    wash(sk, bench, STONE, 0.5)
    jar(sk, bxa + 60, floor - 70, h=90)
    jar(sk, bxa + 150, floor - 70, h=70, col=OCHRE)
    # the pillar
    R.L(3)
    px = x0 + W * (0.32 if not night else 0.2)
    if pillar:
        pl = byblos_pillar(sk, px, floor, beam)
    an.update(pillar=(px, floor), pillar_top=(px, beam), pillar_mid=(px, (floor + beam) / 2))
    if night:
        R.L(4)
        hearth = np.vstack([arc(hx, hy, 150, 32, 0, 360, 24)])
        sk.occ(hearth)
        ln(sk, hearth, w=2.4)
        wash(sk, hearth, STONE, 0.5)
        for k in range(9):
            ang = 2 * math.pi * k / 9
            stx, sty = hx + 140 * math.cos(ang), hy + 28 * math.sin(ang)
            S_ = ellpoly(stx, sty, 28, 15, 10)
            sk.occ(S_)
            ln(sk, _closed(S_), w=1.4, a=0.9)
            wash(sk, S_, STONE, 0.5)
        wash(sk, ellpoly(hx, hy, 90, 16, 20), EMBER, 0.5)
        an.update(hearth=(hx, hy), glows=[(hx, hy - 120, 520)])
    an.update(ground=lambda x: floor, floor=floor, door=(dx, floor), night=0.74 if night else 0.0, bounds=(x0, x1, 0, 1080),
              behind_layer=layer + 2)

    def fire(u, k=1.0, L=layer + 9):
        return flame_items(hx, hy - 6, u, s=1.6, k=k, L=L, tongues=4, glow=True, seed=1) if night else []
    an['dyn'] = {'fire': fire}
    return R.finish(an)


# =================================================================== S6 the Delta marsh / Chemmis
def set_marsh(sk, variant='thicket', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
              seed=306, **kw):
    """S6 the Delta marsh of Chemmis: thicket, channel, floating island, night (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant == 'night'
    hor = 520.0
    R.L(0)
    soft_band(sk, x0 - 80, x1 + 80, 160, hor, SKYW, 0.35, n=3, amp=14, seed=seed)
    if night:
        _night_tone(sk, x0, x1, 0.1)
        stars(sk, x0, x1, 20, 300, n=int(W / 50), a=0.5, seed=seed)
        moon(sk, x0 + W * 0.2, 170, 40)
    # the far thicket: a band of umbels on the horizon
    R.L(1)
    if variant != 'island':
        xs = np.linspace(x0 - 80, x1 + 80, 90)
        top = np.array([(x, hor - 70 - 30 * math.sin(x / 130.0) - 18 * math.sin(x / 47.0 + 1)) for x in xs])
        band = np.vstack([top, [(x1 + 80, hor + 10), (x0 - 80, hor + 10)]])
        sk.occ(band)
        for i in range(0, len(top) - 1, 1):
            p = top[i]
            flick(sk, arc(p[0], p[1] + 10, 14, 10, 200, 340, 6), w=1.1, a=0.6)
            flick(sk, seg((p[0], p[1] + 10), (p[0] + rng.uniform(-3, 3), hor + 6)), w=0.8, a=0.35)
        wash(sk, band, OLIVE, 0.42)
        wash(sk, band, SAGE, 0.2, k=1)
    # the water
    R.L(2)
    wtop = hor + 10
    wash(sk, rect(x0 - 80, wtop, x1 + 80, 1140), SEA, 0.4)
    water_strokes(sk, x0 - 60, x1 + 60, wtop, 1080, a=0.5, dens=0.8)
    ln(sk, seg((x0 - 80, wtop), (x1 + 80, wtop)), w=1.8, a=0.7)
    gpts = [(x0 - 80, 1000), (x1 + 80, 1000)]
    if variant in ('thicket', 'night', 'channel'):
        # mud banks with clumps; the channel winding between them toward the far thicket
        R.L(3)
        if variant == 'channel':
            banks = [(x0 - 80, x0 + W * 0.26, 760), (x0 + W * 0.8, x1 + 80, 740)]
        else:
            banks = [(x0 - 80, x0 + W * 0.36, 700), (x0 + W * 0.58, x1 + 80, 780)]
        for (a_, b_, by) in banks:
            xs = np.linspace(a_, b_, 40)
            th = np.array([90 * max(0.0, math.sin(math.pi * (x - a_) / (b_ - a_))) ** 0.45 for x in xs])
            edge = np.array([(x, by - 0.3 * t + 6 * math.sin(x / 70.0)) for x, t in zip(xs, th)])
            botm = np.array([(x, by + 0.7 * t + 4 * math.sin(x / 50.0)) for x, t in zip(xs, th)])
            mud = np.vstack([edge, botm[::-1]])
            sk.occ(mud)
            pen(sk, edge, 2.6)
            ln(sk, botm, w=1.6, a=0.7)
            wash(sk, mud, UMBERW, 0.45)
            wash(sk, mud, OSIRISW, 0.18, k=1)
            for k in range(3):
                yy = by + 70 + k * 14
                for q in dashed(seg((a_ + 60, yy), (b_ - 60, yy), 20), 80, 40, k * 30):
                    flick(sk, q, w=1.0, a=0.35)
            for k in range(int((b_ - a_) / 120)):
                cx = a_ + 60 + k * 120 + rng.uniform(-30, 30)
                if x0 - 40 < cx < x1 + 40:
                    papyrus_clump(sk, cx, by + rng.uniform(4, 40), n=int(rng.integers(5, 9)), h=rng.uniform(260, 420),
                                  spread=80, seed=int(cx) % 77)
            reeds(sk, a_, b_, by + 6, n=int((b_ - a_) / 40), h=50)
        for k in range(7):
            lotus_pad(sk, x0 + W * rng.uniform(0.36, 0.62), rng.uniform(800, 1040), r=rng.uniform(18, 30), bud=(k % 3 == 0))
        gpts = [(banks[0][0], banks[0][2] - 22), (banks[0][1] - 100, banks[0][2] - 22), (banks[0][1], 1000),
                (banks[1][0], 1000), (banks[1][0] + 100, banks[1][2] - 22), (banks[1][1], banks[1][2] - 22)]
        an.update(bank=(x0 + W * 0.15, banks[0][2] - 22), skiff=(x0 + W * 0.5, 860 if variant == 'channel' else 820),
                  waterline=860 if variant == 'channel' else 820, kite=(x0 + W * 0.5, 300))
    else:       # the floating island of Chemmis
        R.L(3)
        ix, iy = x0 + W * 0.5, 800.0
        isl = np.vstack([smooth((ix - 330, iy + 10), (ix - 200, iy - 22), (ix, iy - 30), (ix + 210, iy - 20), (ix + 330, iy + 10)),
                         smooth((ix + 330, iy + 10), (ix + 200, iy + 34), (ix - 200, iy + 34), (ix - 330, iy + 10))])
        sk.occ(isl)
        pen(sk, isl, 2.6)
        wash(sk, isl, UMBERW, 0.45)
        wash(sk, isl, OLIVE, 0.25, k=1)
        papyrus_clump(sk, ix + 170, iy - 20, n=13, h=400, spread=130, seed=5)
        papyrus_clump(sk, ix - 220, iy - 14, n=8, h=300, spread=90, seed=6)
        reeds(sk, ix - 300, ix + 300, iy - 14, n=16, h=40)
        for k in range(3):     # the island's reflection: broken strokes
            yy = iy + 50 + k * 16
            for q in dashed(seg((ix - 300 + k * 40, yy), (ix + 300 - k * 40, yy), 20), 60, 30, k * 20):
                flick(sk, q, w=1.1, a=0.45)
        for k in range(8):
            lotus_pad(sk, x0 + W * rng.uniform(0.05, 0.95), rng.uniform(900, 1050), r=rng.uniform(18, 30), bud=(k % 3 == 0))
        # far low shore line
        R.L(1)
        ln(sk, seg((x0 - 80, hor + 10), (x1 + 80, hor + 10)), w=1.6, a=0.6)
        reeds(sk, x0, x1, hor + 10, n=int(W / 30), h=26, a=0.5)
        gpts = [(ix - 260, iy - 10), (ix - 100, iy - 28), (ix + 60, iy - 28), (ix + 260, iy - 10)]
        an.update(seat=(ix - 30, iy - 30), island=(ix, iy), waterline=iy + 20, kite=(ix, iy - 420), skiff=(x0 + W * 0.18, 920),
                  bank=(ix - 120, iy - 26))
    an.update(ground=_ground(gpts), night=0.7 if night else 0.0, glows=[(x0 + W * 0.2, 170, 240)] if night else [],
              bounds=(x0, x1, 0, 1080), behind_layer=layer + 2)

    def reeds_dyn(u, L=layer + 40):
        out = []
        for k in range(5):
            x = x0 + W * (0.03 + 0.05 * k) if k < 3 else x1 - W * (0.03 + 0.04 * (k - 3))
            out += _S.blades(x, 1080, 160 + 30 * (k % 2), u, n=4, phase=k, L=L)
        return out

    def water(u, L=layer + 9):
        return sea_ripples(x0, x1, wtop + 20, 1080, u, L, a=0.3, seed=seed)
    an['dyn'] = {'reeds': reeds_dyn, 'water': water}
    return R.finish(an)


# =================================================================== S7 the embalming place
def set_embalm(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=307, **kw):
    """S7 the embalming place: a bier under a canopy (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant == 'night'
    floor = 900.0
    cx = x0 + W * 0.5
    lamps = []
    if night:
        R.L(7)
        for i, lx in enumerate((cx - 560, cx + 560)):
            lamps.append(lamp_stand(sk, lx, floor + 30, h=240, seed=i))
        R.L(6)
        for (lx, ly) in lamps:
            _soft_glow(sk, lx, ly + 80, 360, 300, a=0.55)
        _soft_glow(sk, cx, floor - 200, 560, 330, a=0.35)
    # the back: hangings of reed matting between the posts, the desert glimpsed above
    R.L(0)
    soft_band(sk, x0 - 80, x1 + 80, 100, 420, SKYW, 0.3 if not night else 0.15, n=3, amp=14, seed=seed)
    ridge(sk, [(x0 - 80, 420), (x0 + W * 0.25, 360), (x0 + W * 0.5, 400), (x0 + W * 0.75, 340), (x1 + 80, 390)],
          SAND, 0.35, w=2.2, base=floor, shade=0.3, a=0.7, seed=seed)
    R.L(1)
    px0, px1 = cx - 470, cx + 470
    roof = 230.0
    scr = 560.0
    mat = rect(px0, scr, px1, floor)
    sk.occ(mat)
    ln(sk, seg((px0, scr), (px1, scr)), w=2.0)
    wash(sk, mat, PAPYRUS, 0.55)
    for xx in np.arange(px0 + 10, px1, 14):
        flick(sk, seg((xx, scr + 4), (xx + rng.uniform(-2, 2), floor - 4)), w=0.8, a=0.32)
    for yy in (scr + 110, scr + 230):
        ln(sk, seg((px0, yy), (px1, yy)), w=1.2, a=0.55)
    # back posts (thinner, seen between the front ones) and a linen valance under the roof
    for xx in (px0 + 120, px1 - 120):
        P = rect(xx - 8, roof + 40, xx + 8, scr)
        sk.occ(P)
        ln(sk, _closed(P), w=1.6, a=0.8)
        wash(sk, P, WOOD, 0.45)
    val = np.vstack([seg((px0, roof + 40), (px1, roof + 40)),
                     np.array([(xx, roof + 92 + 10 * math.cos((xx - px0) / (px1 - px0) * 2 * math.pi * 9))
                               for xx in np.linspace(px1, px0, 120)])])
    sk.occ(val)
    ln(sk, val[120 // 1 * 0 + 2:], w=1.4, a=0.85)
    wash(sk, val, LINENW, 0.6)
    # the canopy: four slender posts (two seen in front), architrave and cavetto, matting roof
    R.L(2)
    for xx in (px0, px1):
        P = rect(xx - 14, roof + 40, xx + 14, floor)
        sk.occ(P)
        pen(sk, seg((xx - 14, floor), (xx - 14, roof + 40)), 2.8)
        pen(sk, seg((xx + 14, floor), (xx + 14, roof + 40)), 2.4)
        wash(sk, P, WOOD, 0.5)
        for k in range(4):
            flick(sk, seg((xx - 14, roof + 60 + k * 10), (xx + 14, roof + 60 + k * 10)), w=1.0, a=0.6)
    archi = rect(px0 - 30, roof, px1 + 30, roof + 40)
    sk.occ(archi)
    pen(sk, _closed(archi), 2.6)
    wash(sk, archi, WOOD, 0.5)
    cavetto(sk, px0 - 30, px1 + 30, roof, h=50, col=WOOD)
    # floor
    R.L(3)
    F = rect(x0 - 80, floor, x1 + 80, 1140)
    sk.occ(F)
    pen(sk, seg((x0 - 80, floor), (x1 + 80, floor)), 3.0)
    wash(sk, F, SAND, 0.42)
    ln(sk, seg((x0 - 80, 960), (x1 + 80, 960)), w=1.0, a=0.3)
    # under the bier: four jars; the bier on its lion legs
    R.L(4)
    for k in range(4):
        jar(sk, cx - 150 + k * 100, floor - 2, h=70, lid=True, col=LIMESTONE)
    R.L(5)
    bd = lion_bed(sk, cx, floor + 10, L=600, f=-1)
    # an offering stand left, a linen chest right
    R.L(6)
    offering_table(sk, cx - 680, floor + 60, s=0.9, loaves=True)
    ch = rect(cx + 600, floor - 40, cx + 760, floor + 60)
    sk.occ(ch)
    pen(sk, _closed(ch), 2.4)
    wash(sk, ch, WOOD, 0.5)
    cavetto(sk, cx + 600, cx + 760, floor - 40, h=24, col=WOOD)
    for k in range(3):
        R_ = ellpoly(cx + 640 + k * 40, floor - 80, 20, 14, 12)
        sk.occ(R_)
        ln(sk, _closed(R_), w=1.4)
        flick(sk, arc(cx + 640 + k * 40, floor - 80, 9, 6, 0, 300, 8), w=0.9, a=0.6)
        wash(sk, R_, LINENW, 0.6)
    an.update(bier=bd['top'], bier_head=bd['head'], bier_foot=bd['foot'], stand_behind=(cx + 40, floor),
              mourner_l=(cx - 420, floor + 40), mourner_r=(cx + 420, floor + 40), kite=(cx, roof + 190),
              floor=floor, ground=lambda x: floor + 40, lamps=lamps, night=0.72 if night else 0.0,
              glows=[(lx, ly + 80, 360) for (lx, ly) in lamps], bounds=(x0, x1, 0, 1080), behind_layer=layer + 3)

    def flames(u, L=layer + 9):
        out = []
        for i, (lx, ly) in enumerate(lamps):
            out += flame_items(lx, ly, u, s=0.45, k=1.0, L=L, tongues=2, glow=True, seed=i)
        return out
    an['dyn'] = {'flames': flames}
    return R.finish(an)


# =================================================================== S8 desert and hills
def _cliff(sk, x0c, x1c, top, foot, side=1, a=1.0, rng=None):
    """a limestone escarpment between x0c and x1c: a flat top, a stepped face with horizontal strata and scree at
    its foot. side=1: the face looks left (cliff on the right of the picture)."""
    rng = rng or sk.rng
    xf = x0c if side > 0 else x1c
    xo = x1c if side > 0 else x0c
    face = [(xf, foot), (xf + side * 40, foot - (foot - top) * 0.35), (xf + side * 70, foot - (foot - top) * 0.4),
            (xf + side * 100, foot - (foot - top) * 0.8), (xf + side * 140, top), (xo, top - 10)]
    P = np.vstack([smooth(*face), [(xo, foot + 40), (xf - side * 40, foot + 40)]])
    sk.occ(P)
    pen(sk, smooth(*face), 2.8, a)
    wash(sk, P, LIMESTONE, 0.55)
    wash(sk, P, SAND, 0.3, k=1)
    for k in range(7):
        yy = top + 24 + k * (foot - top - 30) / 7
        xa = float(np.interp(yy, [p[1] for p in face[::-1]], [p[0] for p in face[::-1]]))
        L_ = rng.uniform(120, 340)
        flick(sk, seg((xa + side * 6, yy), (xa + side * L_, yy + rng.uniform(-3, 3))), w=1.2, a=0.55 * a)
    for k in range(12):
        xx = xf + side * rng.uniform(-30, 120)
        yy = foot - rng.uniform(0, 30)
        flick(sk, arc(xx, yy, rng.uniform(6, 12), 5, 180, 360, 6), w=1.0, a=0.5 * a)
    wash(sk, np.vstack([smooth(*face)[:len(smooth(*face)) // 2], [(xf + side * 140, foot)]]), UMBERW, 0.2, k=2)
    return P


def set_desert(sk, variant='dunes', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
               seed=308, **kw):
    """S8 desert and hills: dunes, cliff, lone tree; the riverbank with a hippo pool; dunes at night
    (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant == 'dunes_night'
    R.L(0)
    soft_band(sk, x0 - 80, x1 + 80, 140, 560, SKYW, 0.4 if not night else 0.2, n=3, amp=14, seed=seed)
    if night:
        _night_tone(sk, x0, x1, 0.1)
        stars(sk, x0, x1, 20, 380, n=int(W / 30), a=0.6, seed=seed)
        moon(sk, x0 + W * 0.18, 170, 44)
    else:
        P = ellpoly(x0 + W * 0.2, 170, 40, 40, 30)
        ln(sk, ell(x0 + W * 0.2, 170, 40, 40), w=2.0, a=0.8)
        wash(sk, P, OCHRE, 0.6)
    if variant in ('dunes', 'dunes_night'):
        R.L(1)
        _cliff(sk, x0 + W * 0.6, x1 + 80, 300, 640, side=1, rng=rng)
        # dune ridges, far to near: sand with sienna lee slopes and crest lines
        R.L(2)
        dunes = [(560, 40, 0.0, 0.28), (650, 60, 1.3, 0.34), (760, 70, 2.1, 0.4)]
        crest_near = None
        for i, (yb, amp, ph, wa_) in enumerate(dunes):
            xs = np.linspace(x0 - 80, x1 + 80, 80)
            C = np.array([(x, yb - amp * (0.5 + 0.5 * math.sin(x / (260 + 60 * i) + ph))) for x in xs])
            body = np.vstack([C, [(x1 + 80, 1140), (x0 - 80, 1140)]])
            sk.occ(body)
            pen(sk, C, 2.6 if i == 2 else 2.0, 0.9)
            wash(sk, body, SAND, wa_ + 0.1)
            # the lee slope: a sienna wash under the crest where it falls to the right
            lee = np.array([(x, y + 26 + 22 * math.sin(x / 90.0 + i)) for x, y in C[::-1]])
            wash(sk, np.vstack([C, lee]), SIENNA, 0.2, k=1)
            for _ in range(10 + 6 * i):
                x = rng.uniform(x0, x1)
                y = float(np.interp(x, C[:, 0], C[:, 1])) + rng.uniform(16, 60 + 40 * i)
                flick(sk, quad((x, y), (x + 20, y - 3), (x + 46, y + 1)), w=1.0, a=0.4)
            crest_near = C
        R.L(3)
        tx = x0 + W * 0.32
        ty = float(np.interp(tx, crest_near[:, 0], crest_near[:, 1])) + 6
        acacia(sk, tx, ty, s=1.2, seed=seed)
        for k in range(4):
            _S.rock(sk, x0 + W * (0.62 + 0.09 * k), 900 + 40 * (k % 2), 40 + 10 * k, 18, seed=seed + k, cracks=1)
        g = crest_near.copy()
        g[:, 1] += 40
        an.update(tree=(tx, ty), cliff=(x0 + W * 0.68, 300), ground=_ground(g), night=0.7 if night else 0.0,
                  glows=[(x0 + W * 0.18, 170, 240)] if night else [], bounds=(x0, x1, 0, 1080), behind_layer=layer + 3)
        an['dyn'] = {}
        return R.finish(an)
    # the river with a hippo pool, seen from the bank
    R.L(1)
    _cliff(sk, x0 - 80, x0 + W * 0.3, 360, 520, side=-1, rng=rng)
    _cliff(sk, x0 + W * 0.7, x1 + 80, 330, 520, side=1, rng=rng)
    ridge(sk, [(x0 + W * 0.25, 520), (x0 + W * 0.5, 470), (x0 + W * 0.75, 520)], SAND, 0.3, w=2.0, base=530, shade=0.2, a=0.7)
    R.L(2)
    fb = np.array([(x, 540 + 6 * math.sin(x / 120.0)) for x in np.linspace(x0 - 80, x1 + 80, 60)])
    sk.occ(np.vstack([fb, (fb + (0, 20))[::-1]]))
    ln(sk, fb, w=2.0)
    wash(sk, np.vstack([fb, (fb + (0, 20))[::-1]]), OLIVE, 0.45)
    for k in range(int(W / 160)):
        palm(sk, x0 + 80 + k * 160 + rng.uniform(-50, 50), 548, h=rng.uniform(60, 110), a=0.8, wa=0.3, fronds=7)
    wtop = 560.0
    wash(sk, rect(x0 - 80, wtop, x1 + 80, 1140), SEA, 0.42)
    water_strokes(sk, x0 - 60, x1 + 60, wtop, 900, a=0.5)
    # the pool: a bay ringed by reeds and papyrus in the middle distance
    R.L(3)
    px, py, prx = x0 + W * 0.55, 760.0, 380.0
    for side in (-1, 1):
        for k in range(4):
            cx = px + side * (prx + 40 + k * 90)
            papyrus_clump(sk, cx, py + rng.uniform(-50, 30), n=int(rng.integers(4, 7)), h=rng.uniform(160, 240), spread=60,
                          seed=int(cx) % 41)
    reeds(sk, px - prx - 360, px - prx + 40, py, n=14, h=40)
    reeds(sk, px + prx - 40, px + prx + 360, py, n=14, h=40)
    for k in range(4):
        lotus_pad(sk, px + rng.uniform(-prx * 0.8, prx * 0.8), py + rng.uniform(-30, 60), r=22)
    # the near bank
    R.L(4)
    nb = smooth((x0 - 80, 930), (x0 + W * 0.3, 905), (x0 + W * 0.6, 925), (x0 + W * 0.85, 900), (x1 + 80, 915))
    body = np.vstack([nb, [(x1 + 80, 1140), (x0 - 80, 1140)]])
    sk.occ(body)
    pen(sk, nb, 3.0)
    wash(sk, body, SAND, 0.5)
    wash(sk, np.vstack([nb, (nb + (0, 40))[::-1]]), UMBERW, 0.3, k=1)
    reeds(sk, x0, x1, 915, n=int(W / 50), h=46, seed=seed)
    an.update(pool=(px, py, prx), hippos=[(px - 140, py + 10), (px + 160, py + 40)], waterline=py, ground=_ground(nb + (0, 40)),
              night=0.0, bounds=(x0, x1, 0, 1080), behind_layer=layer + 3)

    def ripples(u, L=layer + 9):
        out = []
        for i, (hx, hy) in enumerate(an['hippos']):
            for k in range(3):
                r = ((u * 30 + k * 30 + i * 13) % 90) + 40
                al = 0.55 * (1 - (r - 40) / 90)
                out.append(('s', arc(hx, hy, r, r * 0.18, 0, 360, 24), 1.1, al, L))
        return out
    an['dyn'] = {'ripples': ripples}
    return R.finish(an)


# =================================================================== S10 the sky boat backdrop
def set_skyboat(sk, variant='stars', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
                seed=310, apep=True, **kw):
    """S10 the sky backdrop for Ra's boat: star band, celestial water; thunder variant (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    thunder = variant == 'thunder'
    wl = 720.0
    R.L(0)
    wash(sk, rect(x0 - 80, -60, x1 + 80, 1140), UMBERW, 0.3)
    soft_band(sk, x0 - 80, x1 + 80, -60, 520, DARK, 0.3, n=3, amp=18, seed=seed, down=True)
    # the 'pet' sky sign: a band across the top whose two ends hang down
    R.L(1)
    bt, bb = 40.0, 150.0
    xa, xb = x0 + 40, x1 - 40
    outline = np.array([(xa, bb + 120), (xa, bt), (xb, bt), (xb, bb + 120), (xb - 70, bb + 120), (xb - 70, bb),
                        (xa + 70, bb), (xa + 70, bb + 120)])
    sk.occ(outline)
    pen(sk, _closed(outline), 3.0)
    ln(sk, seg((xa + 12, bt + 12), (xb - 12, bt + 12)), w=1.2, a=0.6)
    wash(sk, outline, UMBERW, 0.35)
    if not thunder:
        for k in range(int((xb - xa - 160) / 70)):
            egypt_star(sk, xa + 110 + k * 70 + (12 if k % 2 else 0), (bt + bb) / 2 + 6 + (8 if k % 2 else -8), r=24, a=0.95)
            sk.on(layer + 1)
        stars_pts = []
        for _ in range(int(W / 40)):
            x, y = rng.uniform(x0, x1), rng.uniform(bb + 40, wl - 120)
            egypt_star(sk, x, y, r=rng.uniform(8, 14), a=0.75)
            stars_pts.append((x, y))
        an['stars'] = stars_pts
    else:
        R.L(2)
        for k, (cx, cy, s_) in enumerate(((x0 + W * 0.2, 300, 1.6), (x0 + W * 0.55, 250, 2.0), (x0 + W * 0.85, 330, 1.5),
                                           (x0 + W * 0.38, 420, 1.2), (x0 + W * 0.72, 450, 1.3))):
            body = cloud(sk, cx, cy, s=s_, a=0.9, wa=0.0, flip=1 if k % 2 else -1, curl=False)
            wash(sk, body, DARK, 0.5)
            wash(sk, body, UMBERW, 0.3, k=1)
        R.L(3)
        bolts = []
        for (bx, by, L_) in ((x0 + W * 0.3, 320, 340), (x0 + W * 0.66, 290, 380)):
            pts = [(bx, by)]
            for j in range(6):
                pts.append((pts[-1][0] + rng.uniform(-40, 40) + (24 if j % 2 else -24), pts[-1][1] + L_ / 6))
            P = np.array(pts)
            pen(sk, P, 3.4)
            pen(sk, P + (8, 2), 1.4, 0.6)
            bolts.append(P)
        for _ in range(int(W / 14)):
            x = rng.uniform(x0, x1)
            y = rng.uniform(350, wl - 40)
            flick(sk, seg((x, y), (x - 8, y + 30)), w=1.0, a=0.4)
        an['bolts'] = [tuple(b[0]) for b in bolts]
    # the celestial water: a band of zigzag water strokes the boat sails on (olive-grey, not blue)
    R.L(4)
    band = rect(x0 - 80, wl, x1 + 80, wl + 110)
    sk.occ(band)
    pen(sk, seg((x0 - 80, wl), (x1 + 80, wl)), 2.8)
    wash(sk, band, SEA, 0.5)
    for r_ in range(3):
        yy = wl + 24 + r_ * 30
        zz = []
        for k, xx in enumerate(np.arange(x0 - 60, x1 + 60, 22)):
            zz.append((xx, yy + (8 if k % 2 else -8)))
        pen(sk, np.array(zz), 1.4, 0.75, wob=0.2)
    ln(sk, seg((x0 - 80, wl + 110), (x1 + 80, wl + 110)), w=1.6, a=0.7)
    # Apep: one long sinuous line far below the boat (not a character)
    ay = 960.0
    if apep:
        A = np.array([(x, ay + 34 * math.sin((x - x0) / 150.0) * (0.6 + 0.4 * math.sin((x - x0) / 500.0)))
                      for x in np.linspace(x0 + W * 0.05, x0 + W * 0.95, 140)])
        pen(sk, A, 5.0)
        pen(sk, A + (0, 12), 2.2, 0.7)
        wash(sk, strip(A + (0, 6), 18), DARK, 0.4)
        for k in range(0, len(A) - 1, 6):
            flick(sk, seg(A[k] + (0, 1), A[k] + (4, 10)), w=1.0, a=0.5)
    bx = x0 + W * 0.5
    an.update(boat=(bx, wl), waterline=wl, ground=lambda x: wl, prow=(bx + 320, wl), apep=ay, night=0.72 if not thunder else 0.78,
              glows=[], bounds=(x0, x1, 0, 1080), behind_layer=layer + 4)

    def twinkle(u, L=layer + 9):
        out = []
        for i, (x, y) in enumerate(an.get('stars', [])[::3]):
            al = 0.5 + 0.5 * math.sin(u * 2.2 + i * 1.7)
            if al > 0.6:
                out.append(('w', ellpoly(x, y, 16, 16, 10), GLOW, 0.35 * al, L))
        return out

    def storm(u, L=layer + 9):
        out = []
        r = np.random.default_rng(int(u * 8))
        flash = (math.sin(u * 3.1) > 0.85) or (math.sin(u * 5.3 + 1) > 0.93)
        if flash and thunder:
            for (bx_, by_) in an.get('bolts', []):
                out.append(('w', ellpoly(bx_, by_ + 160, 380, 260, 20), GLOW, 0.55, L))
        for _ in range(60 if thunder else 0):
            x = r.uniform(x0, x1)
            y = r.uniform(350, wl - 30)
            out.append(('s', seg((x, y), (x - 8, y + 34), 3), 1.0, 0.45, L))
        return out
    an['dyn'] = {'twinkle': twinkle, 'storm': storm}
    return R.finish(an)


# =================================================================== S13 Sais / Philae
def set_sais(sk, variant='sais', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
             seed=313, **kw):
    """S13 Sais (temple pylon and sacred lake at night) / Philae (island temple, doors shut) (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    cx = x0 + W * 0.5
    if variant == 'sais':
        wy = 640.0
        R.L(0)
        _night_tone(sk, x0, x1, 0.1)
        stars(sk, x0, x1, 20, 260, n=int(W / 40), a=0.55, seed=seed)
        moon(sk, x0 + W * 0.85, 140, 40)
        R.L(1)
        for k in range(6):
            side = -1 if k < 3 else 1
            px = cx + side * (W * 0.3 + (k % 3) * 120 + rng.uniform(-20, 20))
            palm(sk, px, wy - 100, h=rng.uniform(220, 300), lean=rng.uniform(-0.08, 0.08), seed=k)
        mudbrick(sk, x0 - 80, x1 + 80, wy, 170, rng=rng)
        R.L(2)
        py = pylon(sk, cx, wy + 4, w=820, h=440, doors='shut', torches=True)
        # the paved terrace
        R.L(3)
        T = rect(x0 - 80, wy, x1 + 80, 800)
        sk.occ(T)
        pen(sk, seg((x0 - 80, wy), (x1 + 80, wy)), 2.8)
        wash(sk, T, STONE, 0.42)
        for yy in (700, 760):
            ln(sk, seg((x0 - 80, yy), (x1 + 80, yy)), w=1.0, a=0.35)
        # the sacred lake: a stone-lined rectangle with steps down at the left, water inside
        R.L(4)
        la, lb, ly = x0 + W * 0.08, x0 + W * 0.92, 800.0
        cop = rect(x0 - 80, ly, x1 + 80, ly + 26)
        sk.occ(cop)
        pen(sk, seg((x0 - 80, ly), (x1 + 80, ly)), 3.0)
        ln(sk, seg((x0 - 80, ly + 26), (x1 + 80, ly + 26)), w=2.0)
        wash(sk, cop, STONE, 0.5)
        Wt = rect(la, ly + 26, lb, 1140)
        sk.occ(Wt)
        ln(sk, seg((la, ly + 26), (la, 1090)), w=2.2)
        ln(sk, seg((lb, ly + 26), (lb, 1090)), w=2.2)
        wash(sk, Wt, SEA, 0.5)
        water_strokes(sk, la + 10, lb - 10, ly + 40, 1080, a=0.5)
        for k in range(5):     # steps down into the water at the left
            st = rect(la, ly + 26 + k * 34, la + 120 - k * 18, ly + 60 + k * 34)
            sk.occ(st)
            ln(sk, np.vstack([(la, ly + 26 + k * 34), (la + 120 - k * 18, ly + 26 + k * 34), (la + 120 - k * 18, ly + 60 + k * 34)]),
               w=1.8)
            wash(sk, st, STONE, 0.5)
        for k in range(8):     # the moon in the lake
            yy = ly + 60 + k * 28
            hw = 16 + k * 4
            mx = x0 + W * 0.85
            wash(sk, rect(mx - hw, yy - 2, mx + hw, yy + 3), OCHRE, 0.6 - k * 0.04, k=k % 3)
        for side in (-1, 1):   # the ends of the coping beyond the basin: paving
            xx = la if side < 0 else lb
            wash(sk, rect(min(xx, xx + side * 200), ly + 26, max(xx, xx + side * 200), 1140), STONE, 0.4)
        R.L(6)
        for (tx, ty) in py['torches']:
            flame(sk, tx, ty, s=0.6, tongues=2, seed=int(tx) % 5)
            _soft_glow(sk, tx, ty + 40, 260, 260, a=0.5)
        an.update(lake=(la, ly + 26, lb, 1080), steps=(la + 160, ly - 4), gate=py['gate'], doors=py['gate'],
                  ground=lambda x: 790.0, night=0.72, glows=[(tx, ty + 40, 260) for (tx, ty) in py['torches']],
                  bounds=(x0, x1, 0, 1080), behind_layer=layer + 3)

        def water(u, L=layer + 9):
            out = sea_ripples(la, lb, ly + 40, 1080, u, L, a=0.35, seed=seed)
            for (tx, ty) in py['torches']:
                out += flame_items(tx, ty, u, s=0.6, k=1.0, L=L, tongues=2, glow=True, seed=int(tx) % 5)
            return out
        an['dyn'] = {'water': water}
        return R.finish(an)
    # Philae: the island temple, doors shut
    dusk = variant == 'philae_dusk'
    hor = 540.0
    R.L(0)
    soft_band(sk, x0 - 80, x1 + 80, 140, hor, SKYW, 0.45 if not dusk else 0.6, n=3, amp=14, seed=seed)
    if dusk:
        stars(sk, x0, x1, 20, 240, n=int(W / 70), a=0.45, seed=seed)
        P = ellpoly(x0 + W * 0.12, hor - 40, 46, 46, 30)
        ln(sk, ell(x0 + W * 0.12, hor - 40, 46, 46), w=2.0, a=0.8)
        wash(sk, P, OCHRE, 0.7)
    # far bank: granite boulders and low hills
    R.L(1)
    ridge(sk, [(x0 - 80, hor - 30), (x0 + W * 0.2, hor - 90), (x0 + W * 0.45, hor - 40), (x0 + W * 0.7, hor - 110),
               (x1 + 80, hor - 50)], SAND, 0.35, w=2.4, base=hor + 4, shade=0.35, a=0.8, seed=seed)
    for k in range(7):
        _S.rock(sk, x0 + W * (0.05 + 0.15 * k) + rng.uniform(-30, 30), hor + 2, rng.uniform(40, 80), rng.uniform(26, 44),
                col=UMBERW, wa=0.45, seed=seed + k, cracks=1)
    R.L(2)
    wash(sk, rect(x0 - 80, hor, x1 + 80, 1140), SEA, 0.42)
    water_strokes(sk, x0 - 60, x1 + 60, hor + 6, 1080, a=0.5)
    # the island: quay wall, pylon with doors shut, the kiosk colonnade, palms
    R.L(3)
    ia, ib, iy = x0 + W * 0.16, x0 + W * 0.86, 760.0
    isl = np.vstack([smooth((ia - 60, iy + 20), (ia + 40, iy - 30), (ia + 200, iy - 40)), [(ib - 120, iy - 40)],
                     smooth((ib - 120, iy - 40), (ib + 20, iy - 20), (ib + 80, iy + 20))])
    body = np.vstack([isl, [(ib + 80, iy + 30), (ia - 60, iy + 30)]])
    for k in range(4):
        palm(sk, x0 + W * (0.22 + 0.04 * k) + rng.uniform(-10, 10), iy - 140, h=rng.uniform(180, 240), seed=k + 10)
    wall_top = iy - 120
    pyl = pylon(sk, x0 + W * 0.42, wall_top, w=560, h=330, doors='shut', torches=False, flags=False)
    # Trajan's kiosk: a long colonnade with screen walls between the columns and a flat cornice
    kx0, kx1 = x0 + W * 0.6, x0 + W * 0.8
    for k in range(5):
        xx = kx0 + 20 + k * (kx1 - kx0 - 40) / 4
        papyrus_column(sk, xx, wall_top, 250, r=17, open_=True, wa=0.4)
    scr = rect(kx0, wall_top - 110, kx1, wall_top)
    sk.occ(scr)
    ln(sk, seg((kx0, wall_top - 110), (kx1, wall_top - 110)), w=1.8)
    wash(sk, scr, STONE, 0.45)
    for k in range(5):
        xx = kx0 + 20 + k * (kx1 - kx0 - 40) / 4
        P = rect(xx - 17, wall_top - 112, xx + 17, wall_top)
        sk.occ(P)
        ln(sk, _closed(P), w=1.6)
        wash(sk, P, STONE, 0.4)
    ark = rect(kx0 - 6, wall_top - 290, kx1 + 6, wall_top - 250)
    sk.occ(ark)
    pen(sk, _closed(ark), 2.2)
    wash(sk, ark, STONE, 0.45)
    cavetto(sk, kx0 - 6, kx1 + 6, wall_top - 290, h=30)
    # the quay: dressed stone wall rising from the water
    R.L(4)
    Q = np.vstack([seg((ia - 20, wall_top), (ib + 30, wall_top)), seg((ib + 50, iy + 24), (ia - 40, iy + 24))])
    sk.occ(Q)
    pen(sk, _closed(Q), 2.8)
    wash(sk, Q, STONE, 0.5)
    wash(sk, Q, SAND, 0.2, k=1)
    _ashlar(sk, ia, ib + 20, wall_top, iy + 20, a=0.45, rng=rng, ch=40)
    for k in range(4):
        yy = iy + 40 + k * 18
        for q in dashed(seg((ia + k * 30, yy), (ib - k * 30, yy), 20), 70, 40, k * 25):
            flick(sk, q, w=1.0, a=0.4)
    # a near bank at the lower left, where a figure can stand
    R.L(5)
    nb = smooth((x0 - 80, 960), (x0 + W * 0.15, 975), (x0 + W * 0.3, 1030), (x0 + W * 0.36, 1100))
    nbody = np.vstack([nb, [(x0 - 80, 1140)]])
    sk.occ(nbody)
    pen(sk, nb, 2.8)
    wash(sk, nbody, SAND, 0.5)
    reeds(sk, x0, x0 + W * 0.3, 975, n=12, h=40)
    an.update(island=(x0 + W * 0.5, wall_top), doors=pyl['gate'], gate=pyl['gate'], ground=_ground(nb + (0, 40)),
              night=0.45 if dusk else 0.0, glows=[(x0 + W * 0.12, hor - 40, 220)] if dusk else [],
              bounds=(x0, x1, 0, 1080), behind_layer=layer + 4)

    def water(u, L=layer + 9):
        return sea_ripples(x0, x1, hor + 10, 1080, u, L, a=0.35, seed=seed)
    an['dyn'] = {'water': water}
    return R.finish(an)


# =================================================================== S12 the desk
def desk_book(sk, x, y, s=1.0, gap=True, seed=12):
    """the open Loeb volume seen from above: a dark cloth cover, two pages of single-column script (Greek left,
    English right); gap=True leaves three lines blank on the right page (the sentence left out).
    Returns dict(pages=((x0, y0, x1, y1), (x0, y0, x1, y1)), gap=(x, y), rect)"""
    rng = np.random.default_rng(seed)
    pw, ph = 300 * s, 440 * s
    _shadow_(sk, x + 16 * s, y + ph / 2 + 18 * s, pw * 1.05, 22 * s)
    cov = rect(x - pw - 12 * s, y - ph / 2 - 8 * s, x + pw + 12 * s, y + ph / 2 + 14 * s)
    sk.occ(cov)
    pen(sk, _closed(cov), 2.4)
    wash(sk, cov, UMBERW, 0.6)
    wash(sk, cov, DARK, 0.25, k=1)
    pages = []
    gap_pt = None
    L0 = sk.layer
    sk.on(math.floor(L0) + 0.4)
    for side in (-1, 1):
        xo = x + side * pw
        top = quad((xo, y - ph / 2), (x + side * pw * 0.5, y - ph / 2 - 8 * s), (x, y - ph / 2 + 8 * s))
        bot = quad((xo, y + ph / 2), (x + side * pw * 0.5, y + ph / 2 - 6 * s), (x, y + ph / 2 + 10 * s))
        page = np.vstack([top, bot[::-1]])
        sk.occ(page)
        ln(sk, top, w=1.8)
        ln(sk, bot, w=1.8)
        ln(sk, seg((xo, y - ph / 2), (xo, y + ph / 2)), w=1.8)
        wash(sk, page, CREAMW, 0.6)
        wash(sk, np.array([(x, y - ph / 2 + 8 * s), (x + side * 40 * s, y - ph / 2 + 4 * s), (x + side * 40 * s, y + ph / 2 + 4 * s),
                           (x, y + ph / 2 + 10 * s)]), UMBERW, 0.15, k=2)
        bx0, bx1 = (x - pw + 44 * s, x - 36 * s) if side < 0 else (x + 36 * s, x + pw - 44 * s)
        by0 = y - ph / 2 + 64 * s
        lh = 14 * s
        rows = int((ph - 110 * s) / lh)
        flick(sk, seg(((bx0 + bx1) / 2 - 40 * s, y - ph / 2 + 34 * s), ((bx0 + bx1) / 2 + 40 * s, y - ph / 2 + 34 * s)), w=1.0, a=0.6)
        skip = ()
        if side > 0 and gap:
            g0 = rows // 2
            skip = (g0, g0 + 1, g0 + 2)
            gap_pt = ((bx0 + bx1) / 2, by0 + (g0 + 1) * lh)
        _script(sk, bx0, by0, bx1, rows, lh, rng, amp=1.6 * s, per=(4.2 if side < 0 else 5.2) * s, w=1.0, skip=skip)
        pages.append((bx0, by0, bx1, by0 + rows * lh))
    ln(sk, seg((x, y - ph / 2 + 8 * s), (x, y + ph / 2 + 10 * s)), w=1.6)
    sk.on(L0)
    return dict(pages=tuple(pages), gap=gap_pt, rect=(x - pw, y - ph / 2, x + pw, y + ph / 2))


def desk_stela(sk, x, y, s=1.0, ang=-0.05):
    """a pencil drawing of a round-topped stela on a pinned sheet: the winged disc in the lunette, an offering scene
    (a standing figure before a seated god on a block throne) and ruled EMPTY text lines below (nothing written).
    Returns the sheet box (x0, y0, x1, y1)"""
    w, h = 300 * s, 400 * s

    def draw():
        _shadow_(sk, x + 10 * s, y + h / 2 + 10 * s, w * 0.55, 12 * s, a=0.15)
        sh = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        sk.occ(sh)
        ln(sk, _closed(sh), w=1.4)
        wash(sk, sh, CREAMW, 0.6)
        for px in (x - w / 2 + 12 * s, x + w / 2 - 12 * s):
            sk.inkfill(ellpoly(px, y - h / 2 + 12 * s, 4 * s, 4 * s, 8), a=0.8, dur=0.05)
        sw, sh_ = w * 0.7, h * 0.78
        sx0, sx1 = x - sw / 2, x + sw / 2
        sy1 = y + h / 2 - 30 * s
        ty = sy1 - sh_ + sw / 2
        out = np.vstack([[(sx0, sy1)], [(sx0, ty)], arc(x, ty, sw / 2, sw / 2 * 0.8, 180, 360, 18), [(sx1, sy1)]])
        ln(sk, _closed(out), w=1.3, a=0.75)
        wash(sk, out, LIMESTONE, 0.4)
        # the winged disc
        dy = ty - sw * 0.12
        ln(sk, ell(x, dy, 9 * s, 9 * s), w=1.1, a=0.7)
        for side in (-1, 1):
            wing = quad((x + side * 10 * s, dy - 2 * s), (x + side * sw * 0.25, dy - 12 * s), (x + side * sw * 0.42, dy + 2 * s))
            ln(sk, wing, w=1.1, a=0.7)
            ln(sk, quad((x + side * 10 * s, dy + 4 * s), (x + side * sw * 0.25, dy + 4 * s), (x + side * sw * 0.42, dy + 2 * s)), w=0.9, a=0.6)
            for k in range(4):
                xx = x + side * (18 + k * 16) * s
                flick(sk, seg((xx, dy - 4 * s), (xx + side * 4 * s, dy + 4 * s)), w=0.8, a=0.5)
        # the offering scene on a baseline
        bl = ty + sw * 0.4
        ln(sk, seg((sx0 + 10 * s, bl), (sx1 - 10 * s, bl)), w=1.0, a=0.7)
        def F(P):
            P = np.asarray(P, float)
            sk.occ(P)
            ln(sk, _closed(P), w=0.9, a=0.75)
            wash(sk, P, UMBERW, 0.28)
        u = sw / 260.0
        gx = x + sw * 0.2          # the seated god (mummiform, tall crown) on a block throne, facing left
        F(rect(gx - 2 * u, bl - 24 * u, gx + 22 * u, bl))
        F(np.vstack([smooth((gx + 10 * u, bl - 2 * u), (gx - 10 * u, bl - 4 * u), (gx - 12 * u, bl - 24 * u), (gx - 6 * u, bl - 34 * u),
                            (gx - 8 * u, bl - 56 * u), (gx - 4 * u, bl - 66 * u)),
                     smooth((gx - 4 * u, bl - 66 * u), (gx - 3 * u, bl - 84 * u), (gx + 1 * u, bl - 92 * u), (gx + 5 * u, bl - 84 * u),
                            (gx + 6 * u, bl - 66 * u)),
                     smooth((gx + 6 * u, bl - 66 * u), (gx + 9 * u, bl - 46 * u), (gx + 12 * u, bl - 26 * u), (gx + 12 * u, bl - 4 * u))]))
        hx = x - sw * 0.22         # the standing man offering, facing right: wig, frontal shoulders, kilt, striding legs
        F(np.vstack([[(hx - 7 * u, bl)], [(hx - 4 * u, bl - 26 * u)], [(hx - 7 * u, bl - 34 * u)], [(hx - 8 * u, bl - 58 * u)],
                     [(hx + 8 * u, bl - 58 * u)], [(hx + 7 * u, bl - 34 * u)], [(hx + 6 * u, bl - 26 * u)], [(hx + 12 * u, bl)],
                     [(hx + 7 * u, bl)], [(hx + 2 * u, bl - 24 * u)], [(hx - 2 * u, bl)]]))
        F(ellpoly(hx + 1 * u, bl - 66 * u, 6 * u, 7 * u, 12))
        for dyy, dx_ in ((-54, 0), (-50, 2)):
            ln(sk, quad((hx + 7 * u, bl + dyy * u), (hx + 16 * u, bl + (dyy - 2) * u), (hx + (22 + dx_) * u, bl + (dyy - 12) * u)),
               w=1.1, a=0.75)
        F(np.array([(hx + 18 * u, bl - 70 * u), (hx + 30 * u, bl - 70 * u), (hx + 27 * u, bl - 64 * u), (hx + 21 * u, bl - 64 * u)]))
        # ruled empty lines
        for k in range(5):
            yy = bl + 22 * s + k * 18 * s
            if yy < sy1 - 8 * s:
                flick(sk, seg((sx0 + 12 * s, yy), (sx1 - 12 * s, yy)), w=0.8, a=0.5)
    _S._rotated(sk, (x, y), ang, draw)
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def desk_roll(sk, x0, y, x1, s=1.0, cols=6):
    """a papyrus roll opened from x0 to x1 on the desk (centre line y), rolled at the right end: papyrus ground with
    crossed fibres, ruled EMPTY columns (some with plain short dashes). Returns the box (x0, y0, x1, y1)"""
    h = 150 * s
    y0, y1 = y - h / 2, y + h / 2
    _shadow_(sk, (x0 + x1) / 2 + 10 * s, y1 + 10 * s, (x1 - x0) * 0.5, 12 * s, a=0.15)
    edge = np.array([(x0 + 4 * math.sin(k * 1.7) * s, yy) for k, yy in enumerate(np.linspace(y0, y1, 12))])
    P = np.vstack([[(x1, y0)], edge[::1], [(x1, y1)]])
    P = np.vstack([edge, [(x1, y1), (x1, y0)]])
    sk.occ(P)
    ln(sk, seg((x0, y0), (x1, y0)), w=1.6)
    ln(sk, seg((x0, y1), (x1, y1)), w=1.6)
    ln(sk, edge, w=1.2, a=0.8)
    wash(sk, P, PAPYRUS, 0.6)
    rng = np.random.default_rng(int(x0) % 97)
    for k in range(int((x1 - x0) / 9)):
        xx = x0 + 6 + k * 9
        flick(sk, seg((xx, y0 + 3), (xx + rng.uniform(-1, 1), y1 - 3)), w=0.6, a=0.18)
    for yy in np.linspace(y0 + 8, y1 - 8, 12):
        flick(sk, seg((x0 + 6, yy), (x1 - 6, yy)), w=0.6, a=0.14)
    cw = (x1 - x0 - 60 * s) / cols
    for c in range(cols + 1):
        xx = x0 + 20 * s + c * cw
        flick(sk, seg((xx, y0 + 14 * s), (xx, y1 - 14 * s)), w=0.9, a=0.55)
        if c < cols and c % 2 == 0:
            for yy in np.arange(y0 + 24 * s, y1 - 18 * s, 14 * s):
                flick(sk, seg((xx + cw * 0.35, yy), (xx + cw * 0.65, yy)), w=1.0, a=0.6)
    # the roll at the right end
    rr = 30 * s
    body = rect(x1 - rr * 0.2, y0 - 4 * s, x1 + rr * 1.6, y1 + 4 * s)
    sk.occ(body)
    ln(sk, seg((x1 - rr * 0.2, y0 - 4 * s), (x1 + rr * 1.6, y0 - 4 * s)), w=1.8)
    ln(sk, seg((x1 - rr * 0.2, y1 + 4 * s), (x1 + rr * 1.6, y1 + 4 * s)), w=1.8)
    ln(sk, seg((x1 + rr * 1.6, y0 - 4 * s), (x1 + rr * 1.6, y1 + 4 * s)), w=1.6)
    wash(sk, body, PAPYRUS, 0.6)
    wash(sk, rect(x1 + rr * 0.8, y0 - 4 * s, x1 + rr * 1.6, y1 + 4 * s), UMBERW, 0.22, k=1)
    return (x0, y0, x1 + rr * 1.6, y1)


def desk_lamp(sk, x, y, s=1.0):
    """a clay oil lamp (side view) with a still ochre flame at the nozzle. Returns the flame (x, y)"""
    _shadow_(sk, x, y + 6 * s, 80 * s, 10 * s)
    body = np.vstack([arc(x - 10 * s, y - 24 * s, 56 * s, 24 * s, 180, 360, 16), [(x + 46 * s, y - 24 * s), (x + 86 * s, y - 30 * s),
                      (x + 92 * s, y - 22 * s), (x + 40 * s, y - 6 * s)], arc(x - 10 * s, y - 24 * s, 50 * s, 22 * s, 30, 150, 10)])
    sk.occ(body)
    pen(sk, _closed(body), 2.2)
    wash(sk, body, SIENNA, 0.5)
    ln(sk, arc(x - 12 * s, y - 44 * s, 12 * s, 4 * s, 0, 360, 10), w=1.2)
    H = arc(x - 70 * s, y - 28 * s, 16 * s, 14 * s, 100, 260, 10)
    ln(sk, H, w=2.0)
    flame(sk, x + 88 * s, y - 30 * s, s=0.45 * s, tongues=2, seed=3)
    return (x + 88 * s, y - 30 * s)


def desk_pencil(sk, x, y, L=300, ang=0.3):
    P = rot(np.array([(-L / 2, -6), (L / 2 - 30, -6), (L / 2, 0), (L / 2 - 30, 6), (-L / 2, 6)], float), (0, 0), ang) + (x, y)
    sk.occ(P)
    ln(sk, _closed(P), w=1.4)
    wash(sk, P, OCHRE, 0.5)
    tip = rot(np.array([(L / 2 - 30, -6), (L / 2, 0), (L / 2 - 30, 6)], float), (0, 0), ang) + (x, y)
    wash(sk, tip, CREAMW, 0.8, k=1)


def _vignette(sk, which, box, L, seed=5):
    """a small framed vignette (Delphi or Sais) drawn into box on layers L .. L+2"""
    X0, Y0, X1, Y1 = box
    i0 = len(sk.items)
    Ls = sk.layer
    sk.on(L)
    fr = rect(X0 - 14, Y0 - 14, X1 + 14, Y1 + 14)
    _shadow_(sk, (X0 + X1) / 2 + 14, Y1 + 22, (X1 - X0) * 0.5, 14, a=0.18)
    sk.occ(fr)
    ln(sk, _closed(fr), w=1.8)
    wash(sk, fr, CREAMW, 0.7)
    ln(sk, _closed(rect(X0, Y0, X1, Y1)), w=1.2, a=0.8)
    sk.on(L + 1)
    sc = (X1 - X0) / 1920.0
    j0 = len(sk.items)
    if which == 'delphi':
        sky_ = rect(0, 0, 1920, 1080)
        wash(sk, rect(0, 300, 1920, 700), SKYW, 0.4)
        ridge(sk, [(-50, 520), (300, 180), (700, 260), (1000, 120), (1400, 220), (1970, 160)], STONE, 0.45, w=4.0, base=1100,
              shade=0.5, a=1.0, seed=seed)
        ridge(sk, [(-50, 900), (500, 760), (1100, 800), (1970, 700)], OLIVE, 0.4, w=4.0, base=1100, shade=0.4, seed=seed + 1)
        temple_front(sk, 960, 840, w2=420, h=380, n=6, order='doric', pediment=0.18)
        for k in range(5):
            _S.cypress(sk, 300 + k * 90, 900 - k * 10, h=200)
    else:
        wash(sk, rect(0, 0, 1920, 1080), DARK, 0.5)
        moon(sk, 1600, 180, 60, glow=0.0)
        mudbrick(sk, -50, 1970, 640, 200)
        pylon(sk, 960, 644, w=1000, h=520, doors='shut', flags=True, relief=False)
        cop = rect(-50, 800, 1970, 840)
        sk.occ(cop)
        ln(sk, seg((-50, 800), (1970, 800)), w=4.0)
        wash(sk, cop, STONE, 0.5)
        wash(sk, rect(-50, 840, 1970, 1080), SEA, 0.5)
        water_strokes(sk, 0, 1920, 850, 1080, a=0.6)
        for k in range(6):
            wash(sk, rect(1580 - 20 - k * 5, 870 + k * 34, 1620 + k * 5, 876 + k * 34), OCHRE, 0.7, k=k % 3)
    # scale the vignette into the box (geometry only; widths by sc**0.5)
    new = []
    for it in sk.items[j0:]:
        if it[0] == 't':
            continue
        P = np.asarray(it[1], float) * sc + (X0, Y0)
        Q = _S.clip_poly_rect(P, (X0, Y0, X1, Y1)) if it[0] not in ('s', 'r') else None
        if it[0] in ('s', 'r'):
            for q in _S.clip_line_rect(P, (X0, Y0, X1, Y1)):
                new.append((it[0], q, max(0.6, it[2] * sc ** 0.5)) + tuple(it[3:]))
        elif Q is not None and len(Q) >= 3:
            new.append((it[0], Q) + tuple(it[2:]))
    sk.items[j0:] = new
    sk.on(Ls)
    return box


def set_desk_eg(sk, variant='desk', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, pale=False,
                seed=312, **kw):
    """S12 the desk: the film's own voice (see module docstring)."""
    R = _Run(sk, t0, pre, layer, speed, dur, False, seed, pale)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {'insets': {}}
    R.L(0)
    top = rect(x0 - 80, -60, x1 + 80, 1140)
    wash(sk, top, WOOD, 0.38)
    wash(sk, top, OCHRE, 0.12, k=1)
    for k in range(int(1200 / 46)):
        yy = -20 + k * 46 + rng.uniform(-8, 8)
        P = np.array([(x, yy + 6 * math.sin(x / rng.uniform(150, 300) + k)) for x in np.linspace(x0 - 60, x1 + 60, 50)])
        for q in dashed(P, rng.uniform(200, 500), rng.uniform(60, 200), rng.uniform(0, 300)):
            flick(sk, q, w=0.9, a=0.25)
    side_shade(sk, x0, x1, 260, a=0.25, col=UMBERW, n=3, seed=seed)
    cx = x0 + W * 0.5
    if variant in ('book', 'stela', 'roll'):
        R.L(2)
        if variant == 'book':
            bk = desk_book(sk, cx, 560, s=1.6)
            an.update(book=(cx, 560), pages=bk['pages'], gap=bk['gap'])
        elif variant == 'stela':
            an['stela'] = desk_stela(sk, cx, 540, s=2.2, ang=-0.03)
        else:
            an['roll'] = desk_roll(sk, x0 + 140, 540, x1 - 260, s=2.6, cols=7)
        an.update(ground=lambda x: 1000.0, night=0.0, bounds=(x0, x1, 0, 1080), dyn={})
        return R.finish(an)
    insets = variant in ('insets', 'delphi', 'sais')
    R.L(1)
    if variant == 'desk':
        an['stela'] = desk_stela(sk, x0 + 260, 330, s=1.0)
        lp = desk_lamp(sk, x0 + W * 0.82, 320, s=2.0)
        an['lamp'] = lp
        _soft_glow(sk, lp[0], lp[1], 200, 160, a=0.3)
        desk_pencil(sk, x0 + W * 0.5, 960, L=320, ang=-0.12)
        an['bust'] = (x0 + W * 0.84, 600)
    R.L(2)
    by = 640 if variant == 'desk' else 790
    bkx = x0 + W * (0.46 if variant == 'desk' else 0.42)
    bk = desk_book(sk, bkx, by, s=1.0)
    an.update(book=(bkx, by), pages=bk['pages'], gap=bk['gap'])
    R.L(3)
    an['roll'] = desk_roll(sk, x0 + W * 0.7, 900 if variant == 'desk' else 960, x1 - 60, s=0.9, cols=4)
    if insets:
        R.L(5)
        if variant == 'insets':
            boxes = {'delphi': (x0 + 150, 70, x0 + 870, 475), 'sais': (x0 + 1050, 70, x0 + 1770, 475)}
        else:
            boxes = {variant: (x0 + 360, 80, x0 + 1560, 755)}
        for nm, bx in boxes.items():
            _vignette(sk, nm, bx, layer + 5, seed=seed)
            an['insets'][nm] = bx
    an.update(ground=lambda x: 1000.0, night=0.0, bounds=(x0, x1, 0, 1080), behind_layer=layer + 1)
    an['dyn'] = {'flame': (lambda u, L=layer + 9: flame_items(an['lamp'][0], an['lamp'][1], u, s=1.0, L=L, tongues=2,
                                                            glow=False, seed=3)) if 'lamp' in an else (lambda u: [])}
    return R.finish(an)


for _nm in ('set_lands', 'set_palace', 'set_nile', 'set_byblos', 'set_marsh', 'set_embalm', 'set_desert', 'set_skyboat',
            'set_desk_eg', 'set_sais'):
    globals()[_nm] = _S._with_ink_from(globals()[_nm])
del _nm

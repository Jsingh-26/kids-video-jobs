"""People and props for This Too Shall Pass (Wisdom Tales): a king of old Persia, an old dervish, courtiers, the
ring. Local coords: feet or seat at y=0, up is -y, facing +x. Built on the Fig / place machinery of the earlier
Wisdom Tales films (figs.py, figs_mg.py, figs_tp.py)."""
import math
import numpy as np
import figs
from figs import Fig, place, _face
import figs_mg
from figs_mg import person, _arm, _hand, _beard, _headwear, _foot, ARM_HANDS, SKINS
from figs_tp import seated
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot

# palette: Persian blues, turquoise, saffron, sand
LAPIS = (58, 86, 150)         # the king's robe
LAPIS2 = (120, 140, 186)      # his trousers
TURQ = (64, 164, 170)
SAFFRON = (232, 160, 64)
GOLD = (236, 196, 90)
RUBY = (196, 52, 64)
SAND = (222, 196, 150)
DUN = (176, 150, 112)         # the dervish's wool cloak
FELT = (150, 120, 88)         # his tall felt hat
SKIN_K = (212, 164, 124)      # the king
SKIN_D = (200, 152, 112)      # the dervish, weathered
TURBAN_K = (246, 240, 226)
HAIR_K = (52, 46, 46)
IRON = (138, 140, 148)
INKBLK = (60, 56, 60)


def _shift(F, n0, dx, dy):
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([dx, dy], float)


def _dark_beard(F, cx, cy, rx, ry, lo=2, grey=0.0):
    """a full, trimmed dark beard over the jaw and chin, with a moustache"""
    g = 'head'
    P = smooth((cx + rx * 0.66, cy + ry * 0.5), (cx + rx * 1.02, cy + ry * 0.6), (cx + rx * 1.06, cy + ry * 1.0),
               (cx + rx * 0.86, cy + ry * 1.46), (cx + rx * 0.5, cy + ry * 1.62), (cx + rx * 0.12, cy + ry * 1.3),
               (cx - rx * 0.16, cy + ry * 0.86), (cx - rx * 0.2, cy + ry * 0.34), (cx + rx * 0.08, cy + ry * 0.58),
               (cx + rx * 0.4, cy + ry * 0.74), (cx + rx * 0.66, cy + ry * 0.5))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    col = tuple(int(c * (1 - grey) + 205 * grey) for c in (88, 76, 74))
    F.wash(P, col, 0.6, g=g, lo=lo)
    for k in range(3):
        x0 = cx + rx * (0.2 + 0.22 * k)
        F.s(smooth((x0, cy + ry * 0.95), (x0 + 2, cy + ry * 1.25), (x0, cy + ry * 1.42)), w=1.1, a=0.45, g=g, lo=lo)
    F.s(smooth((cx + rx * 0.62, cy + ry * 0.4), (cx + rx * 0.96, cy + ry * 0.46), (cx + rx * 1.14, cy + ry * 0.62)),
        w=2.6, g=g, lo=lo)


def _crown(F, cx, cy, rx, ry, lo=4):
    """a small saffron-gold crown: a band with three points, sitting on the hair"""
    g = 'head'
    y0, y1 = cy - ry * 0.72, cy - ry * 0.98
    pts = [(cx - rx * 0.86, y0), (cx - rx * 0.9, y1), (cx - rx * 0.62, y1), (cx - rx * 0.5, cy - ry * 1.5),
           (cx - rx * 0.3, y1), (cx - rx * 0.04, y1), (cx + rx * 0.12, cy - ry * 1.62), (cx + rx * 0.3, y1),
           (cx + rx * 0.52, y1), (cx + rx * 0.7, cy - ry * 1.48), (cx + rx * 0.84, y1), (cx + rx * 1.0, y1),
           (cx + rx * 0.98, y0)]
    P = np.vstack([np.array(pts, float), smooth((cx + rx * 0.98, y0), (cx + rx * 0.06, y0 + ry * 0.12), (cx - rx * 0.86, y0))])
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    F.wash(P, SAFFRON, 0.85, g=g, lo=lo)
    F.s(smooth((cx - rx * 0.86, y0 - ry * 0.1), (cx + rx * 0.06, y0 + ry * 0.02), (cx + rx * 0.98, y0 - ry * 0.1)), w=1.4,
        a=0.6, g=g, lo=lo)
    for (x, y) in ((cx - rx * 0.5, cy - ry * 1.5), (cx + rx * 0.12, cy - ry * 1.62), (cx + rx * 0.7, cy - ry * 1.48)):
        F.s(ell(x, y - 3, 3, 3), w=1.4, g=g, lo=lo)


def _sash(F, gx=1.0, lo=1):
    S = np.array([(-30 * gx, -158), (40 * gx, -156), (41 * gx, -138), (-31 * gx, -140)], float)
    F.occ(S, lo=lo)
    F.s(np.vstack([S, S[:1]]), w=2.0, lo=lo)
    F.wash(S, TURQ, 0.75, lo=lo)
    tail = smooth((34 * gx, -144), (40 * gx, -118), (34 * gx, -92))
    F.s(tail, w=1.8, lo=lo)


def _trim(F, gx=1.0, hem_y=-96):
    """a gold band down the robe's front edge and round its hem"""
    F.s(smooth((30, -244), (38 * gx, -200), (42 * gx, -140), (46 * gx, hem_y + 4)), w=5.0, a=0.35)
    F.s(smooth((-38 * gx, hem_y + 2), (4, hem_y + 9), (46 * gx, hem_y + 2)), w=4.0, a=0.3)


def king(stride=0.0, lift=(0.0, 0.0), arm='side', eyes='open', mouth='flat', brow='soft', far_arm=None, crown=True,
         ring=False, grey=0.0, robe=LAPIS, ragged=False):
    """the king standing or walking, facing +x, feet at y=0, head centre about (10, -298). ring: a gold ring on the
    near hand (only drawn where the hand shows)"""
    F = person(dress='kurta', col=robe, col2=LAPIS2, head='hair', hcol=HAIR_K, beard=None, skin=SKIN_K,
               stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, girth=1.04, who='tanzan',
               far_arm=far_arm)
    _sash(F, 1.04)
    if ragged:
        for k in range(7):
            x = -36 + k * 12
            F.s(seg((x, -92), (x + 5, -80 - 6 * (k % 2))), w=1.6, a=0.8)
    else:
        _trim(F, 1.04)
    hx, hy, rx, ry = 10, -298, 29, 33
    _dark_beard(F, hx, hy, rx, ry, grey=grey)
    if crown:
        _crown(F, hx, hy, rx, ry)
    if ring and arm:
        ax, ay = ARM_HANDS[arm]
        F.s(ell(ax + 4, ay + 2, 5, 3), w=2.4, lo=6)
        F.wash(ellpoly(ax + 4, ay + 2, 5, 3), IRON, 0.9, lo=6)
    return F


def king_seated(eyes='open', mouth='flat', brow='soft', arm='knee', crown=True, grey=0.0):
    """the king sitting cross-legged on a cushion or a throne seat, facing +x. Seat y=0, head centre about (10, -238)"""
    F = seated(col=LAPIS, col2=(96, 118, 176), skin=SKIN_K, head='hair', hcol=HAIR_K, beard=None, eyes=eyes, mouth=mouth,
               brow=brow, arm=arm, who='tanzan')
    hx, hy, rx, ry = 10, -238, 29, 33
    _dark_beard(F, hx, hy, rx, ry, grey=grey)
    if crown:
        _crown(F, hx, hy, rx, ry)
    return F


def _sikke(F, cx, cy, rx, ry, lo=3):
    """the dervish's tall felt hat"""
    g = 'head'
    P = np.vstack([smooth((cx - rx * 0.86, cy - ry * 0.4), (cx - rx * 0.8, cy - ry * 1.4), (cx - rx * 0.62, cy - ry * 2.1),
                          (cx - rx * 0.2, cy - ry * 2.34), (cx + rx * 0.36, cy - ry * 2.24), (cx + rx * 0.68, cy - ry * 1.4),
                          (cx + rx * 0.9, cy - ry * 0.46)),
                   smooth((cx + rx * 0.9, cy - ry * 0.46), (cx, cy - ry * 0.32), (cx - rx * 0.86, cy - ry * 0.4))])
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.4, g=g, lo=lo)
    F.wash(P, FELT, 0.65, g=g, lo=lo)
    F.s(smooth((cx - rx * 0.7, cy - ry * 1.6), (cx - rx * 0.5, cy - ry * 2.2), (cx - rx * 0.2, cy - ry * 2.6)), w=1.2,
        a=0.45, g=g, lo=lo)


def dervish(stride=0.0, lift=(0.0, 0.0), arm='stick', eyes='open', mouth='smile', brow='soft', stick=True,
            far_arm=None, ring=False):
    """an old dervish in a wool cloak and a tall felt hat, white beard, a staff; facing +x, feet at y=0.
    ring: the plain ring held up in the near hand (arm 'raise' or 'reach')"""
    F = person(dress='wrap', col=DUN, col2=None, head=None, hcol=DUN, beard='white', skin=SKIN_D, stride=stride,
               lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, stick=stick, who='ekido', girth=0.92,
               far_arm=far_arm)
    # a patched shoulder cloak
    k1 = smooth((-14, -254), (-30, -210), (-34, -170))
    k2 = smooth((26, -250), (36, -214), (34, -180))
    F.s(smooth((-14, -254), (6, -232), (26, -250)), w=2.0, a=0.8, lo=1)
    F.s(k1, w=1.6, a=0.7, lo=1)
    F.s(k2, w=1.6, a=0.7, lo=1)
    F.wash(np.array([(-20, -220), (-6, -224), (-8, -206), (-22, -204)], float), SAND, 0.6, lo=1)
    _sikke(F, 10, -298, 29, 33)
    if ring and arm:
        ax, ay = ARM_HANDS[arm]
        ring_fig(F, ax + 6, ay - 18, 0.9, lo=7)
    return F


def courtier(i=0, stride=0.0, lift=(0.0, 0.0), arm='side', eyes='open', mouth='flat', brow='soft', bow=0.0):
    """a few kinds of courtier and wise man (i picks the colours)"""
    kinds = [((150, 70, 80), (200, 180, 150), 'turban', (240, 236, 222), 'grey', 1),
             ((60, 130, 130), (220, 210, 190), 'turban', (236, 200, 120), 'white', 2),
             ((200, 140, 70), (230, 220, 200), 'turban', (246, 242, 232), 'short', 0),
             ((110, 96, 150), (210, 200, 186), 'turban', (226, 214, 190), 'grey', 3),
             ((170, 120, 90), (230, 220, 200), 'cap', (230, 226, 214), 'short', 1)]
    col, col2, head, hcol, beard, sk = kinds[i % len(kinds)]
    return person(dress='kurta', col=col, col2=col2, head=head, hcol=hcol, beard=beard, skin=SKINS[sk], stride=stride,
                  lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, girth=1.0 + 0.06 * (i % 3), who='tanzan')


def ring_lines(x, y, s=1.0):
    return [ell(x, y, 13 * s, 13 * s), ell(x, y, 9 * s, 9 * s)]


def ring_fig(F, x, y, s=1.0, lo=6):
    F.s(ell(x, y, 13 * s, 13 * s), w=2.2, lo=lo)
    F.s(ell(x, y, 8.5 * s, 8.5 * s), w=1.8, lo=lo)
    band = np.vstack([ellpoly(x, y, 13 * s, 13 * s), ellpoly(x, y, 8.5 * s, 8.5 * s)[::-1]])
    F.wash(band, IRON, 0.8, lo=lo)


def ring_items(x, y, s=1.0, L=60, a=1.0, ticks=1.0, glint=0.0, glint_col=(250, 236, 200), tilt=0.42, k=1.0):
    """the plain iron ring seen a little from above: outer rim, inner rim, the band between in iron grey, and on the
    inside of the far band four short tick marks (the four words, never readable). k: how much is drawn (0..1)"""
    rx, ry = 40 * s, 40 * s * tilt
    t = 9 * s
    n = 96
    th = np.radians(np.linspace(0, 360, n + 1))
    outer = np.stack([x + rx * np.cos(th), y + ry * np.sin(th)], 1)
    inner = np.stack([x + (rx - t) * np.cos(th), y - t * 0.5 + (ry - t * tilt) * np.sin(th)], 1)
    m = max(2, int(round((n + 1) * min(1.0, k))))
    out = [('f', outer, a * min(1, k * 2), L)]
    if k >= 0.999:
        out += [('w', outer, IRON, 0.75 * a, L), ('f', inner, a, L + 1), ('w', inner, (247, 244, 236), a, L + 1)]
    out += [('s', outer[:m], 2.6, a, L + 2), ('s', inner[:m], 2.2, a, L + 2)]
    if ticks > 0:
        for j in range(4):
            ang = math.radians(240 + j * 20)
            px, py = x + (rx - t * 0.55) * math.cos(ang), y - t * 0.3 + (ry - t * tilt * 0.6) * math.sin(ang)
            q = min(1.0, max(0.0, ticks * 4 - j))
            if q > 0:
                out.append(('s', np.array([(px, py), (px, py + 7 * s * q)]), 1.6, 0.85 * a, L + 3))
    if glint > 0:
        gx, gy = x + rx * 0.62, y - ry * 0.7
        r = 16 * s * glint
        out.append(('w', ellpoly(gx, gy, r * 1.6, r * 1.6, 24), glint_col, 0.55 * glint * a, L + 3))
        out += [('s', np.array([(gx - r, gy), (gx + r, gy)]), 1.8, glint * a, L + 4),
                ('s', np.array([(gx, gy - r), (gx, gy + r)]), 1.8, glint * a, L + 4)]
    return out

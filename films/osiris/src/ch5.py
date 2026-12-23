"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER V "Eighty Years in Court", voice parts p53-p68.

The Contendings of Horus and Set (Papyrus Chester Beatty I), told on THE PAPYRUS SKIN: flat ochre and sienna figures
with an ink outline on a papyrus strip, shadow-puppet motion, the source tag PAPYRUS CHESTER BEATTY I from p54 on
(p53 is the film's own voice: the roll unrolling on the desk, no tag). Comic and fast: a new picture every 4-9 s.
Beats: the roll and its date (p53); the lawsuit, the bench of nine and Ra presiding, the case already eighty years old
(p54); Thoth and Shu for the son, Set at the prow of the sun boat, Ra waving the boy away (p55); Neith's letter and her
terms, nobody acting, Ra sulking until Hathor makes him laugh (p56); Set's threat, the court moving to the island, the
ferryman's order (p57); the old woman, the refusal, the gold ring, the toes (p58); the beautiful stranger and her
story (p59); CATTLE = OFFICE, the kite in the tree, Ra agreeing (p60); the hippopotamus contest and the harpoon
(p61); Horus rising from the water (cut before any blow), the headless flint statue, Plutarch's cow helmet on the
desk (p62); the eyes lifted away as two blue wedjat signs and buried, the lotuses, Hathor and the gazelle's milk, the
versions table (p63); the museum label passed over quickly, Set boasting, the lettuce bed, the gold disc over Set's
head (p64: nothing sexual is drawn); the boats of stone (p65); the score strip full and "never enforced", Thoth's
idea (p66); Osiris's letters from the Duat and the silent hall (p67-p68).
The SCORE STRIP (screen-fixed, top) tallies the rulings for Horus: p55, p56, p60, p64, p65, then many at p66.

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers made here (prefixed ch5_): ch5_paint (a flat figure painted part by part: each part's paper, colour and
outline arrive together, so no figure is ever a pale see-through silhouette while it inks), ch5_strip (the papyrus
strip of a shot), ch5_hud / ch5_hud_dyn (screen-fixed overlay: tag, score strip, captions), ch5_god (the cast on
the papyrus by name), ch5_bench (the bench of nine), ch5_tree, ch5_cow, ch5_gazelle, ch5_hills, ch5_goods,
ch5_lute, ch5_label_card (a museum label), ch5_unroll_dyn (the roll's rolled part on the desk), ch5_laugh.
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ellpoly, smooth, rot, at_time, Sketch
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets_eg as SE
import props_eg as PR
import wall as WL
import stone
from pal import (OCHRE, SAND, SIENNA, UMBERW, DARK, PAPYRUS, OSIRISW, LINENW, OLIVE, SAGE)

TAU = 2 * math.pi
HUD_L = 400
TOP, BOT = 236, 884          # the papyrus strip (world px) in the standard frame
BASE = BOT - 62              # its painted baseline
_A = stone._A


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def _pre(sk, i0):
    myth.predrawn(sk, i0)


def _part(P, g=0, role='plain', tag='body'):
    return (_A(P), g, role, tag)


def _need(P):
    """the fade the engine gives a wash of this size (myth.soften_fades): a fill keeps pace with it"""
    P = np.asarray(P, float)
    area = float(np.ptp(P[:, 0]) * np.ptp(P[:, 1])) if len(P) > 2 else 0.0
    return 0.6 if area > 150000 else 0.3 if area > 20000 else 0.1


def _sm(*pts):
    P = _A(pts)
    return smooth(*np.vstack([P, P[:2]]))[:-1]


# ======================================================================= painting a flat figure (ghost-safe)
def _runs_by_part(parts, step=3.0):
    """outline runs per part (as wall.outline_runs, keeping the part index)"""
    gp = [(i, _A(p[0]), p[1]) for i, p in enumerate(parts) if p is not None and len(p[0]) >= 3]
    out = {}
    for i, P, g in gp:
        Q = C._resample(np.vstack([P, P[:1]]), step)
        keep = np.ones(len(Q), bool)
        b0, b1 = Q.min(0) - 1, Q.max(0) + 1
        for j, Pj, gj in gp:
            if j == i or gj < g:
                continue
            if (Pj[:, 0].max() < b0[0] or Pj[:, 0].min() > b1[0] or Pj[:, 1].max() < b0[1] or
                    Pj[:, 1].min() > b1[1]):
                continue
            keep &= ~stone._inside(Q, Pj)
        out[i] = [Q[a:b] for a, b in C._runs(keep) if b - a >= 3]
    return out


def ch5_paint(sk, fig, t0, dur, L, line=2.4, a=0.95):
    """paint a figure (or a list, one after another) flat on the papyrus at layer L (.. L + 0.9). Part by part, back
    to front: each part's paper, its colour and its outline arrive together, so a figure is never a blank pale
    silhouette (the 'ghost' of the kit's mid-draw sheet) and never see-through."""
    if isinstance(fig, (list, tuple)):
        n = len(fig)
        for k, f in enumerate(fig):
            ch5_paint(sk, f, t0 + dur * k / n, dur / n * 1.15, L + 0.001 * k, line, a)
        return
    parts = fig['parts']
    groups = sorted(set(p[1] for p in parts))
    rank = {g: k for k, g in enumerate(groups)}
    runs = _runs_by_part(parts)
    order = sorted(range(len(parts)), key=lambda i: (rank[parts[i][1]], i))
    lens = {i: sum(ink2.plen(r) for r in runs.get(i, [])) for i in order}
    tot = sum(lens.values()) or 1.0
    span = dur * 0.82
    t = t0
    for i in order:
        P, g, role, tag = parts[i]
        Ls = L + 0.1 + min(0.6, rank[g] * 0.02)
        d = max(0.04, span * lens[i] / tot)
        nd = _need(P)
        c = WL._paint_col(role)
        sk.items.append(('f', _A(P), 1.0, Ls, t, nd if c else 0.05))
        if c:
            col, al = c
            if col == 'ink':
                sk.items.append(('k', _A(P), al, Ls, t, nd))
            else:
                sk.items.append(('w', _A(P), tuple(col), al, Ls, t, nd))
        tt = t
        for r in runs.get(i, []):
            dd = max(0.02, d * ink2.plen(r) / max(1e-6, lens[i]))
            sk.items.append(('s', sk.wobble(r, 0.3), line, a, L + 0.8, tt, dd))
            tt += dd * 0.9
        t += d * 0.9
    td = t0 + span
    for D in fig['details']:
        if len(D) >= 2:
            sk.items.append(('s', _A(D), line * 0.55, a * 0.85, L + 0.8, td, dur * 0.16))
    sk.t = t0 + dur


def ch5_tint(sk, i0, a=0.95):
    """a prop inked on the papyrus: each of its paper fills (items i0..) gets the papyrus wash at the same moment,
    so the prop never shows as a pale cream silhouette before its lines and colours arrive"""
    add = []
    for k in range(i0, len(sk.items)):
        it = sk.items[k]
        if it[0] == 'f':
            nd = max(_need(it[1]), it[5])
            sk.items[k] = it[:5] + (nd,)
            add.append(('w', it[1], tuple(PAPYRUS), a, it[3], it[4], nd))
    sk.items.extend(add)


def ch5_bend(fig, ang):
    """a figure stooped forward by ang (radians) about its feet (the old woman)"""
    c = (fig['x'], fig['yb'])
    a = -ang * fig['face']
    out = dict(fig)
    out['parts'] = [(rot(_A(P), c, a), g, r, t) for P, g, r, t in fig['parts']]
    out['details'] = [rot(_A(d), c, a) for d in fig['details']]
    for k in ('hand_f', 'hand_b', 'head', 'eye', 'neck'):
        if k in fig and fig[k] is not None:
            out[k] = tuple(rot(_A([fig[k]]), c, a)[0])
    return out


def ch5_old(**kw):
    """a builder for Isis as a bent old woman with a stick"""
    base = dict(sex='f', pose='staff', hold='staff', head_tilt=0.3, hands=((0.26, 0.62), (0.2, 0.58)))
    base.update(kw)
    b = WL.rig(**base)
    return lambda **k: ch5_bend(b(**k), 0.2)


def ch5_static(fig, L, line=2.4):
    """a finished painted figure as dynamic items"""
    return WL.fig_items(fig, L, line)


# ======================================================================= the cast on the papyrus
CAST = {'horus': dict(head='falcon', crown=None), 'set': dict(head='set'), 'thoth': dict(head='ibis'),
        'ra': dict(head='ra'), 'isis': dict(head='human', crown='isis', sex='f'),
        'hathor': dict(head='human', crown='hathor', sex='f'), 'neith': dict(head='human', crown='red', sex='f'),
        'shu': dict(head='human', crown='feather', beard=True), 'woman': dict(head='human', sex='f'),
        'man': dict(head='human'), 'boy': dict(head='human')}


def ch5_god(name, x, H, face=1, pose='stand', base=BASE, **kw):
    """(figure, builder) for a cast member on the papyrus (Horus is bare-headed: he has no crown yet)"""
    spec = dict(CAST[name])
    spec.update(kw)
    b = WL.rig(x=x, yb=base, H=H, face=face, pose=pose, **spec)
    return b(), b


TRIB = WL.TRIBUNAL_GODS


def ch5_bench(x0, H, base=BASE, n=8, ra=True, face=1):
    """the bench of eight gods with Ra's larger throne at the head. -> (figs, info) info: gods [(x, head)],
    builders, ra_x, x1 (right end)"""
    sp = H * 0.42
    xb0 = x0 + H * 0.22
    bench_x1 = xb0 + sp * (n - 1) + H * 0.16
    figs = [dict(parts=[_part(C._rect(xb0 - H * 0.22, base - 0.31 * H, bench_x1, base), -5, 'seat', 'seat')],
                 details=[seg((xb0 - H * 0.2, base - 0.27 * H), (bench_x1 - 6, base - 0.27 * H))])]
    info = dict(gods=[], builders=[], x0=xb0 - H * 0.22)
    for k in range(n):
        hd, cr, sx = TRIB[k]
        gx = xb0 + sp * k
        b = WL.rig(x=gx, yb=base, H=H * 0.94, face=face, head=hd, crown=cr, sex=sx, seat='bench',
                   beard=(sx == 'm' and hd == 'human'), hands=((0.26, 0.56), (0.18, 0.55)), z=10 * k)
        f = b()
        figs.append(f)
        info['gods'].append((gx, f['head'][1]))
        info['builders'].append(b)
    rx = bench_x1 + H * 0.42
    if ra:
        b = WL.rig(x=rx, yb=base, H=H * 1.18, face=face, head='ra', pose='staff', seat='throne', hold='staff', z=100)
        figs.append(b())
        info['ra_b'] = b
    info['ra_x'] = rx
    info['x1'] = rx + H * 0.3
    return figs, info


# ======================================================================= small drawings of this chapter (as figs)
def ch5_tree(x, base, h, z=0):
    """an Egyptian sycamore in the papyrus manner: a trunk and a rounded crown, leaf dashes"""
    tr = _A([(x - 0.05 * h, base), (x - 0.035 * h, base - 0.5 * h), (x - 0.02 * h, base - 0.62 * h),
             (x + 0.02 * h, base - 0.62 * h), (x + 0.035 * h, base - 0.5 * h), (x + 0.05 * h, base)])
    cy = base - 0.74 * h
    crown = ellpoly(x, cy, 0.3 * h, 0.24 * h, 36)
    rng = np.random.default_rng(int(x) % 97)
    det = []
    for k in range(26):
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.2, 0.8)
        px, py = x + math.cos(a) * r * 0.25 * h, cy + math.sin(a) * r * 0.19 * h
        det.append(seg((px - 0.03 * h, py + 0.01 * h), (px + 0.03 * h, py - 0.01 * h), 3))
    return dict(parts=[_part(tr, z, 'wood'), _part(crown, z + 1, 'plant')], details=det,
                top=(x, cy - 0.24 * h), branch=(x + 0.12 * h, cy - 0.12 * h))


def ch5_cow(x, base, s=1.0, face=1, z=0):
    """a long-horned cow, flat, ~200 px long at s=1"""
    L = lambda pts: _A([(x + face * u * s, base - v * s) for u, v in pts])
    body = _sm((-90, 80), (-60, 98), (20, 100), (62, 92), (70, 70), (64, 48), (20, 44), (-60, 44), (-92, 56))
    legs = [_A([(-80, 50), (-72, 50), (-70, 0), (-80, 0)]), _A([(-56, 50), (-48, 50), (-46, 0), (-56, 0)]),
            _A([(36, 50), (44, 50), (46, 0), (36, 0)]), _A([(54, 50), (62, 50), (64, 0), (54, 0)])]
    head = _sm((62, 92), (80, 104), (104, 96), (116, 74), (108, 64), (92, 70), (70, 74))
    horn = _A([(80, 102), (62, 128), (70, 160), (80, 158), (74, 130), (92, 106)])
    tail = _A([(-92, 80), (-104, 60), (-102, 34), (-98, 34), (-99, 60), (-88, 76)])
    parts = [_part(L(p), z, 'wood') for p in legs[:2]] + [_part(L(tail), z, 'wood')]
    parts += [_part(L(body), z + 1, 'gold'), _part(L(head), z + 2, 'gold'), _part(L(horn), z + 1.5, 'linen')]
    parts += [_part(L(p), z + 2, 'wood') for p in legs[2:]]
    return dict(parts=parts, details=[L([(96, 84), (100, 84)])])


def ch5_gazelle(x, base, s=1.0, face=1, z=0):
    """a slender gazelle, flat, ~150 px long at s=1"""
    L = lambda pts: _A([(x + face * u * s, base - v * s) for u, v in pts])
    body = _sm((-60, 96), (-20, 106), (30, 104), (52, 94), (48, 76), (10, 72), (-40, 74), (-62, 84))
    neck = _A([(36, 98), (56, 140), (66, 140), (54, 94)])
    head = _sm((52, 136), (62, 150), (80, 140), (86, 130), (72, 128), (60, 130))
    horn = _A([(60, 148), (52, 176), (48, 188), (54, 186), (60, 166), (66, 148)])
    legs = [_A([(px - 3, 80), (px + 3, 80), (px + 2, 0), (px - 3, 0)]) for px in (-50, -38, 30, 42)]
    parts = [_part(L(p), z, 'seat') for p in legs[:2]]
    parts += [_part(L(body), z + 1, 'gold'), _part(L(neck), z + 1, 'gold'), _part(L(head), z + 2, 'gold'),
              _part(L(horn), z + 0.5, 'wig')]
    parts += [_part(L(p), z + 2, 'seat') for p in legs[2:]]
    return dict(parts=parts, details=[L([(-58, 90), (40, 86)])])


def ch5_hills(x0, x1, base, h, z=-8, flat_top=None):
    """sand hills along the baseline (flat_top: (xa, xb, y) cuts a mountain's top flat)"""
    xs = np.linspace(x0, x1, 40)
    ys = base - h * (0.55 + 0.45 * np.sin((xs - x0) / (x1 - x0) * math.pi * 1.6 + 0.4) ** 2)
    P = np.vstack([np.stack([xs, ys], 1), [(x1, base), (x0, base)]])
    return dict(parts=[_part(P, z, 'seat')], details=[])


def ch5_goods(x, base, s=1.0, z=0):
    """a heap of goods: two jars and a basket of loaves"""
    J = lambda cx: _sm((cx - 22 * s, base), (cx - 30 * s, base - 40 * s), (cx - 18 * s, base - 74 * s),
                       (cx + 18 * s, base - 74 * s), (cx + 30 * s, base - 40 * s), (cx + 22 * s, base))
    bk = _A([(x + 40 * s, base), (x + 30 * s, base - 34 * s), (x + 110 * s, base - 34 * s), (x + 100 * s, base)])
    loaves = [ellpoly(x + (52 + 20 * k) * s, base - 42 * s, 13 * s, 11 * s, 12) for k in range(3)]
    parts = [_part(J(x - 30 * s), z, 'seat'), _part(J(x + 10 * s), z + 0.1, 'wood'), _part(bk, z + 0.3, 'plant')]
    parts += [_part(P, z + 0.2, 'gold') for P in loaves]
    return dict(parts=parts, details=[])


def ch5_lute(x, y, s=1.0, z=0):
    """a small long-necked lute (the love songs share the roll)"""
    body = ellpoly(x, y, 26 * s, 18 * s, 20)
    neck = _A([(x + 20 * s, y - 4 * s), (x + 120 * s, y - 34 * s), (x + 122 * s, y - 28 * s), (x + 22 * s, y + 4 * s)])
    return dict(parts=[_part(neck, z, 'wood'), _part(body, z + 1, 'wood')],
                details=[seg((x - 10 * s, y), (x + 118 * s, y - 31 * s), 6)])


def ch5_laugh(x, y, u, t_on, s=1.0, L=HUD_L - 50):
    """little laughing strokes beside a mouth (dynamic)"""
    if u < t_on:
        return []
    out = []
    for k in range(3):
        ph = (u - t_on) * 3.0 + k * 0.7
        r = 18 + 14 * k
        a0 = -40 + 10 * math.sin(ph)
        out.append(('s', arc(x, y, r * s, r * s * 0.8, a0, a0 + 70, 8), 2.6, 0.9, L))
    return out


def ch5_label_card(sk, x, y, lines, t0, L, size=40, ang=-0.03):
    """a museum label: a small card with a ruled edge, its lines written whole and fast"""
    w = max(C.tw(t, size, 'serif_i') for t in lines) + 70
    h = len(lines) * size * 1.3 + 50
    P = ink2.rot(_rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), (x, y), ang)
    sk.items.append(('w', P + (8, 10), tuple(UMBERW), 0.3, L, t0, 0.2))
    sk.items.append(('f', P, 1.0, L + 0.1, t0, 0.15))
    sk.items.append(('w', P, tuple(LINENW), 0.45, L + 0.1, t0, 0.2))
    sk.items.append(('s', _closed(P), 1.6, 0.9, L + 0.2, t0, 0.25))
    for k, t in enumerate(lines):
        yy = y - h / 2 + 25 + size * 1.3 * (k + 0.5)
        sk.items.append(('t', dict(txt=t, x=x, y=yy, size=size, font='serif_i' if k else 'serif', anchor='mm',
                                   red=False, track=0), 1.0, L + 0.4, t0 + 0.15 + 0.25 * k, 0.3))
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


# ======================================================================= the strip and the overlay
def ch5_strip(sk, x0=-160, x1=2080, y0=TOP, y1=BOT, seed=51, t0=-5.0, dur=0.8, pre=True, umber=0.0, base=True,
              layer=0):
    """the papyrus strip of a shot (ground, fibres, borders) and its painted baseline; pre=True: already there"""
    i0 = len(sk.items)
    sk.on(layer)
    WL.papyrus_ground(sk, x0, x1, y0, y1, t0, dur, seed=seed, umber=umber)
    b = y1 - 62
    if base:
        sk.items.append(('s', sk.wobble(seg((x0 + 30, b), (x1 - 30, b)), 0.4), 2.0, 0.85, layer + 2,
                         t0 + dur * 0.6, dur * 0.3))
    if pre:
        _pre(sk, i0)
    return b


def ch5_hud(tag='CB', score=None, ticks=(), note_t=None, caps=(), seed=3):
    """timed items in SCREEN coordinates: the source tag (whole from the first frame), the score strip with
    `score` ticks already made and new ones at `ticks`, the 'never enforced' note at note_t, and captions
    caps = [(text, x, y, size, font, anchor, t)]."""
    sk = Sketch(seed)
    sk.on(HUD_L)
    if tag:
        sk.at(0.0)
        CE.ink_tag(sk, tag, t0=0.0)
    if score is not None:
        i0 = len(sk.items)
        CE.score_strip(sk, t0=-5.0, dur=1.5, n=score)
        _pre(sk, i0)
        for k, t in enumerate(ticks):
            CE.score_add(sk, score + k, t)
        if note_t is not None:
            sk.items.append(('t', dict(txt='never enforced', x=1590, y=CE.SCORE_Y, size=C.SUB_MIN + 4,
                                       font='serif_i', anchor='rm', red=False, track=0), 0.95, HUD_L + 0.5,
                             note_t, 0.3))
    for (txt, x, y, size, font, anchor, t) in caps:
        y = max(y, 338)     # Astra fix (Dec 23): clear of the strip's torn top border
        if font == 'caps':
            pay = dict(txt=txt.upper(), x=x, y=y, size=size, font='serif', anchor=anchor, red=False,
                       track=size * 0.16)
        else:
            pay = dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, red=False, track=0)
        sk.items.append(('t', pay, 1.0, HUD_L + 0.5, t, 0.3))
    return myth.soften_fades(sk.items)


def ch5_hud_dyn(items, cam):
    """u -> the overlay items at u mapped into the world for the camera at u (they stay fixed on the screen)"""
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        out = []
        for it in at_time(items, u):
            if it[0] == 't':
                pay = dict(it[1])
                pay['x'] = cx + (pay['x'] - 960) / z
                pay['y'] = cy + (pay['y'] - 540) / z
                pay['size'] = pay['size'] / z
                pay['track'] = pay.get('track', 0) / z
                out.append(('t', pay) + tuple(it[2:]))
                continue
            P = (np.asarray(it[1], float) - o) / z + c
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] / z) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return out
    return dyn


def _finish(S, hud, *dyns):
    hd = ch5_hud_dyn(hud, S.cam)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            out = out + list(d(u))
        return out
    S.dyn = dyn


def _wlabel(sk, txt, x, y, t, L=300, size=44):
    """a world label in small capitals, written whole and fast"""
    sk.items.append(('t', dict(txt=txt.upper(), x=x, y=y, size=size, font='serif', anchor='mm', red=False,
                               track=size * 0.16), 1.0, L, t, 0.3))


def ch5_paint_then(b, L, t0, dur, after=None):
    """dyn: figure b() paints in from t0 over dur (as ch5_paint), then hands over to after(u) (a puppet), or stays"""
    sk = Sketch(1)
    ch5_paint(sk, b(), t0, dur, L)
    its = myth.soften_fades(sk.items)
    fin = WL.fig_items(b(), L)

    def f(u):
        if u < t0 + dur:
            return at_time(its, u)
        return after(u) if after else fin
    return f


def _puppet(b, L, motion, t_on=0.0, period=1.6, amp=1.0, t_off=None):
    return WL.puppet(b, L, motion, t_on, period, amp, t_off)


def _switch(t, a, b):
    """dyn: items of a(u) before t, of b(u) after"""
    return lambda u: (a(u) if u < t else b(u))


def _water(sk, x0, x1, y0, y1, t, d, L):
    L0 = sk.layer
    sk.on(L)
    WL._water_band(sk, x0, x1, y0, y1, t, d)
    sk.on(L0)


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, draw, name=name, seed=seed))

    out.append(CE.chapter_shot(T.card_start(53), None, 'V', 'Eighty Years in Court'))

    # score ticks for Horus (film times), shared by every shot that shows the strip
    TK = [W_(55, 'say the son inherits'), W_(56, 'Give Horus the throne'), W_(60, 'Even Ra agrees'),
          W_(64, 'with Set shamed'), W_(65, 'it sinks')]
    t66 = [W_(66, 'found in the right') + 0.3 * k for k in range(6)]

    def score_hud(S, tag='CB', caps=(), note=False):
        """the score strip as it stands at this shot's start, with the ticks that fall inside the shot"""
        t0, t1 = S.shot.start, S.shot.start + S.dur
        allt = TK + t66
        n0 = sum(1 for t in allt if t < t0)
        new = [S.t(t) for t in allt if t0 <= t < t1]
        nt = S.t(W_(66, 'still Set will')) if note else None
        if W_(66, 'still Set will') < t0:
            nt = -1.0
        return ch5_hud(tag, score=n0, ticks=new, note_t=nt, caps=caps)

    # ------------------------------------------------------------------ p53 the roll unrolls on the desk
    def d501(S):
        sk = S.sk
        sk.on(0); sk.at(-5)
        i0 = len(sk.items)
        sk.wash(_rect(-400, -200, 5200, 1300), SE.WOOD, a=0.38, dur=0.01)
        sk.wash(_rect(-400, -200, 5200, 1300), OCHRE, a=0.12, dur=0.01)
        rng = np.random.default_rng(5)
        for k in range(30):
            yy = -40 + k * 46 + rng.uniform(-8, 8)
            P = np.array([(x, yy + 6 * math.sin(x / 220 + k)) for x in np.linspace(-300, 5100, 90)])
            sk.items.append(('s', P, 0.9, 0.18, 0, -5, 0.01))
        _pre(sk, i0)
        y0, y1 = 250, 860
        ch5_strip(sk, 120, 4300, y0, y1, seed=53, layer=2)
        b = y1 - 62
        # the love songs: columns of plain dashes under a small lute (nothing false is written)
        sk.on(6); sk.at(-5)
        i1 = len(sk.items)
        WL.text_columns(sk, 260, 330, 1560, 790, 10, mode='dash', t0=-5, dur=0.5, seed=7)
        _pre(sk, i1)
        # the Contendings begins: a short column block, then Horus and Set before a seated Ra
        i2 = len(sk.items)
        WL.text_columns(sk, 1700, 330, 2050, 790, 3, mode='dash', t0=-5, dur=0.3, seed=9)
        H = 380
        ra, _ = ch5_god('ra', 2350, H * 1.1, 1, 'staff', base=b, seat='throne', hold='staff')
        ho, _ = ch5_god('horus', 2800, H, -1, 'argue', base=b)
        se, _ = ch5_god('set', 3150, H, -1, 'argue', base=b)
        th, _ = ch5_god('thoth', 3550, H, -1, 'write', base=b, hold='palette')
        ch5_paint(sk, [ra, ho, se, th], -5, 1.0, 10)
        _pre(sk, i2)
        # the lute over the love songs
        i3 = len(sk.items)
        lute = ch5_lute(300, 304, 1.1)
        ch5_paint(sk, lute, -5, 0.4, 9)
        _pre(sk, i3)
        _wlabel(sk, 'love songs', 1010, 300, S.t(W_(53, 'Love songs')) - 0.1)
        t_end = S.dur
        rx = lambda u: 760 + (3900 - 760) * ss(min(1.0, max(0.0, (u - 0.3) / (t_end - 0.3))))
        S.cam = lambda u: (1.0, min(3300.0, max(960.0, rx(u) - 560)), 540.0)

        def roll(u):
            x = rx(u)
            out_ = [('f', _rect(x, y0 - 40, 5000, y1 + 40), 1.0, 30), ('w', _rect(x, y0 - 40, 5000, y1 + 40),
                                                                       tuple(SE.WOOD), 0.38, 30),
                    ('w', _rect(x, y0 - 40, 5000, y1 + 40), tuple(OCHRE), 0.12, 30)]
            cyl = _rect(x - 34, y0 - 14, x + 34, y1 + 14)
            out_ += [('w', cyl + (10, 14), tuple(UMBERW), 0.35, 31), ('f', cyl, 1.0, 32),
                     ('w', cyl, tuple(PAPYRUS), 0.9, 32), ('w', _rect(x + 6, y0 - 14, x + 34, y1 + 14),
                                                          tuple(UMBERW), 0.35, 32.1),
                     ('s', _closed(cyl), 2.0, 0.9, 32.5)]
            for k in range(3):
                yy = y0 - 14 + (k + 1) * (y1 - y0 + 28) / 4 + 30 * math.sin(u * 2 + k)
                out_.append(('s', arc(x, yy, 30, 8, 0, 180, 10), 1.2, 0.5, 32.4))
            return out_
        hud = ch5_hud(None, caps=[('Papyrus Chester Beatty I', 1830, 92, 56, 'serif_i', 'rm',
                                   S.t(W_(53, "That scribe's")) + 0.6),
                                  ('Thebes, c. 1147 BCE', 1830, 156, 44, 'serif_i', 'rm', S.t(W_(53, 'Thebes'))),
                                  ('under Ramesses V', 1830, 210, 40, 'serif_i', 'rm', S.t(W_(53, 'under Ramesses')))])
        _finish(S, hud, roll)
    add(T.card_end(53), d501, '501 the roll unrolls: love songs, then the Contendings', 51)

    # ------------------------------------------------------------------ p53 published, Dublin, humorous
    def d502(S):
        sk = S.sk
        sk.on(0); sk.at(-5)
        i0 = len(sk.items)
        sk.wash(_rect(-400, -200, 5200, 1300), SE.WOOD, a=0.38, dur=0.01)
        sk.wash(_rect(-400, -200, 5200, 1300), OCHRE, a=0.12, dur=0.01)
        _pre(sk, i0)
        y0, y1 = 250, 860
        b = ch5_strip(sk, 120, 4300, y0, y1, seed=53, layer=2)
        i2 = len(sk.items)
        sk.on(6)
        WL.text_columns(sk, 1700, 330, 2050, 790, 3, mode='dash', t0=-5, dur=0.3, seed=9)
        _pre(sk, i2)
        H = 380
        i3 = len(sk.items)
        ra, rab = ch5_god('ra', 2350, H * 1.1, 1, 'staff', base=b, seat='throne', hold='staff')
        th, _ = ch5_god('thoth', 3550, H, -1, 'write', base=b, hold='palette')
        ch5_paint(sk, [ra, th], -5, 0.6, 10)
        _pre(sk, i3)
        _, hob = ch5_god('horus', 2800, H, -1, 'argue', base=b)
        _, seb = ch5_god('set', 3150, H, -1, 'argue', base=b)
        tf = S.t(W_(53, 'Scholars call it'))
        ho = _puppet(hob, 20, 'argue+nod', tf, 0.9, 1.2)
        se = _puppet(seb, 21, 'argue+lean', tf + 0.3, 0.8, 1.3)
        lb = ch5_label_card(sk, 3360, 930, ['Chester Beatty Library, Dublin', 'published 1931'],
                            S.t(W_(53, 'It was published')), 60, size=44)
        S.cam = _cam([(0.0, (0.92, 3000, 560)), (tf - 0.2, (0.98, 3000, 580)), (S.dur, (1.1, 2980, 600))])
        hud = ch5_hud(None)
        _finish(S, hud, ho, se)
    add(W_(53, 'It was published') - 0.25, d502, '502 the label: Dublin, 1931; Horus and Set squabble', 52)

    # ------------------------------------------------------------------ p54 the lawsuit
    def d503(S):
        sk = S.sk
        b = ch5_strip(sk, seed=54)
        H = 470
        _, hob = ch5_god('horus', 700, H, 1, 'argue', base=b)
        _, seb = ch5_god('set', 1240, H, -1, 'argue', base=b)
        ho = _puppet(hob, 20, 'argue', 0.4, 1.1, 1.0)
        se = _puppet(seb, 21, 'argue+lean', 0.9, 1.0, 1.0)
        S.cam = drift(1.0, (960, 560), 1.08, (965, 570), S.dur)
        hud = ch5_hud('CB', caps=[('The Contendings of Horus and Set', 960, 132, 64, 'serif_i', 'mm',
                                   S.t(W_(54, 'the Contendings')))])
        _finish(S, hud, ho, se)
    add(T.ps(54) - 0.25, d503, '503 the Contendings of Horus and Set: a lawsuit', 53)

    # ------------------------------------------------------------------ p54 the bench of nine, Ra presiding
    def d504(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b)
        t_g = S.t(W_(54, 'nine great gods'))
        t_r = S.t(W_(54, 'the sun god Ra'))
        ch5_paint(sk, figs[0], 0.15, 0.5, 8)
        ch5_paint(sk, figs[1:9], 0.5, max(1.5, t_g + 1.0 - 0.5), 10)
        ch5_paint(sk, figs[9], t_r - 0.2, 1.0, 14)
        hx = info['x1'] + 330
        ho, _ = ch5_god('horus', hx, H * 1.05, -1, 'argue', base=b)
        ch5_paint(sk, ho, 0.1, 1.0, 16)
        S.cam = _cam([(0.0, (1.2, hx - 380, 560)), (t_g - 0.3, (1.12, info['x0'] + 600, 560)),
                      (t_r - 0.3, (1.06, info['ra_x'] - 50, 560)), (S.dur, (1.0, info['ra_x'] - 120, 560))])
        hud = ch5_hud('CB')
        _finish(S, hud)
    add(W_(54, 'Horus claims') - 0.25, d504, '504 the bench of nine, Ra presiding', 54)

    # ------------------------------------------------------------------ p54 eighty years old
    def d505(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b)
        i0 = len(sk.items)
        ch5_paint(sk, figs, -5, 1.0, 10)
        _pre(sk, i0)
        hx = info['x1'] + 330
        _, hob = ch5_god('horus', hx, H * 1.05, -1, 'argue', base=b)
        ho = _puppet(hob, 20, 'argue', 0.5, 1.4, 0.8)
        t8 = S.t(W_(54, 'eighty years old'))
        ccx = (info['x0'] + hx) / 2
        S.cam = _cam([(0.0, (0.82, ccx + 60, 560)), (S.dur, (0.78, ccx + 40, 560))])
        hud = score_hud(S, caps=[('eighty years', 1560, 218, 60, 'serif_i', 'mm', t8)])
        _finish(S, hud, ho)
    add(W_(54, 'When we join') - 0.25, d505, '505 the case is eighty years old: the score strip', 56)

    # ------------------------------------------------------------------ p55 Thoth and Shu for the son
    def d506(S):
        sk = S.sk
        b = ch5_strip(sk, seed=57)
        H = 430
        i0 = len(sk.items)
        bench = dict(parts=[_part(C._rect(120, b - 0.31 * H, 560, b), -5, 'seat', 'seat')], details=[])
        ch5_paint(sk, bench, -5, 0.3, 8)
        _pre(sk, i0)
        _, shb = ch5_god('shu', 420, H * 0.94, 1, 'stand', base=b, seat='bench', hands=((0.2, 0.42), (0.1, 0.4)))
        _, thb = ch5_god('thoth', 900, H, 1, 'argue', base=b)
        _, hob = ch5_god('horus', 1550, H, -1, 'stand', base=b)
        ts = S.t(W_(55, 'Thoth and Shu'))
        sh = _puppet(shb, 20, 'rise', ts, 2.4, 1.0)
        th = _puppet(thb, 21, 'argue', ts, 1.0, 1.0)
        ho = _puppet(hob, 22, 'nod', S.t(W_(55, 'the son inherits')), 1.4, 1.0, S.t(W_(55, 'the son inherits')) + 0.7)
        S.cam = drift(1.0, (960, 560), 1.06, (930, 560), S.dur)
        hud = score_hud(S)
        _finish(S, hud, sh, th, ho)
    add(T.ps(55) - 0.25, d506, '506 the bench is split: Thoth and Shu for the son', 57)

    # ------------------------------------------------------------------ p55 Set at the prow of Ra's boat
    def d507(S):
        sk = S.sk
        b = ch5_strip(sk, seed=58)
        wy = b - 180
        _water(sk, 380, 1500, wy - 6, wy + 22, -5, 0.01, 3)
        _pre(sk, 0)
        sk.on(10)
        i1 = len(sk.items)
        bt = PR.sun_boat(sk, 900, wy, s=1.35, f=1, t0=0.1, dur=1.4, layer=10, glow=False)
        ch5_tint(sk, i1)
        pr = bt['prow']
        _, seb = ch5_god('set', pr[0] - 40, 300, 1, 'spear', base=bt['deck'][1] + 4, hold='spear',   # feet on the deck (Astra, Dec 23)
                        
                         hands=((0.36, 0.44), (0.12, 0.78)))
        te = S.t(W_(55, 'kills the serpent'))
        se = ch5_paint_then(seb, 30, 1.0, 0.9, _puppet(seb, 30, 'lean', te, 0.9, 1.6))
        S.cam = _cam([(0.0, (1.0, 960, 520)), (S.dur, (1.12, 1180, 540))])
        hud = score_hud(S)
        _finish(S, hud, se)
    add(W_(55, 'But Ra favours') - 0.25, d507, '507 Set at the prow of the sun boat', 58)

    # ------------------------------------------------------------------ p55 a mere boy
    def d508(S):
        sk = S.sk
        b = ch5_strip(sk, seed=59)
        H = 420
        _, rab = ch5_god('ra', 700, H * 1.15, 1, 'staff', base=b, seat='throne', hold='staff')
        _, hob = ch5_god('horus', 1350, H * 0.78, -1, 'stand', base=b)
        tw_ = S.t(W_(55, 'He calls Horus'))
        ra = _puppet(lambda **k: rab(**dict(dict(hands=((0.34, 0.62), (-0.14, 0.47))), **k)), 20, 'argue',
                     tw_, 0.5, 1.6)
        ho = _puppet(hob, 21, 'nod', S.t(W_(55, 'too weak')), 2.0, 1.4)
        S.cam = drift(1.06, (1000, 560), 1.12, (1010, 570), S.dur)
        hud = score_hud(S, caps=[('a mere boy', 1500, 300, 56, 'serif_i', 'mm', S.t(W_(55, 'a mere boy')))])
        _finish(S, hud, ra, ho)
    add(W_(55, 'He calls Horus') - 0.25, d508, '508 Ra: a mere boy, too weak', 59)

    # ------------------------------------------------------------------ p56 the letter to Neith
    def d509(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3400, seed=60)
        H = 420
        i0 = len(sk.items)
        th, _ = ch5_god('thoth', 600, H, 1, 'write', base=b, hold='palette')
        ch5_paint(sk, th, -5, 0.5, 10)
        _pre(sk, i0)
        ne, _ = ch5_god('neith', 2600, H * 1.02, -1, 'stand', base=b, seat='throne')
        tn = S.t(W_(56, 'goddess Neith'))
        ch5_paint(sk, ne, tn - 0.6, 1.1, 12)
        _wlabel(sk, 'Neith', 2600, 300, tn + 0.3)
        tl = 0.6
        path = lambda u: (700 + (2380 - 700) * ss(min(1, max(0, (u - tl) / max(1.0, tn - tl)))))
        letter = lambda u: PR.dyn(PR.letter_fig(), path(u), b - 300 - 60 * math.sin(math.pi * min(1, max(0, (u - tl) / max(1.0, tn - tl)))),
                                  0.8, 1, 0.1 * math.sin(u * 3), 40)
        S.cam = lambda u: (1.0, min(2200.0, max(960.0, path(u))), 560.0)
        hud = score_hud(S)
        _finish(S, hud, letter)
    add(T.ps(56) - 0.25, d509, '509 a letter to Neith', 60)

    # ------------------------------------------------------------------ p56 Neith's terms
    def d510(S):
        sk = S.sk
        b = ch5_strip(sk, seed=61)
        H = 440
        _, neb = ch5_god('neith', 520, H, 1, 'wave', base=b)
        ne = _puppet(neb, 20, 'argue', S.t(W_(56, 'bring down the sky')), 0.6, 1.0)
        t1 = S.t(W_(56, 'double his goods'))
        t2 = S.t(W_(56, 'two foreign goddesses'))
        g1 = ch5_goods(980, b, 1.1)
        g2 = ch5_goods(1180, b, 1.1, z=5)
        ch5_paint(sk, g1, t1 - 0.3, 0.5, 12)
        ch5_paint(sk, g2, t1 + 0.4, 0.5, 13)
        f1, _ = ch5_god('woman', 1480, H * 0.72, -1, 'stand', base=b)
        f2, _ = ch5_god('woman', 1680, H * 0.72, -1, 'stand', base=b)
        ch5_paint(sk, [f1, f2], t2 - 0.2, 1.0, 14)
        tsky = S.t(W_(56, 'bring down the sky'))
        _wlabel(sk, 'x 2', 1140, 590, t1 + 0.6, size=50)

        def sky(u):
            k = ss(min(1.0, max(0.0, (u - tsky) / 0.9)))
            if k <= 0:
                return []
            xs = np.linspace(-100, 2020, 60)
            sag = 120 * k * np.sin(np.clip((xs + 100) / 2120, 0, 1) * math.pi)
            band = np.vstack([np.stack([xs, TOP + 8 + sag], 1), np.stack([xs, TOP + 30 + sag], 1)[::-1]])
            out_ = [('f', band, 1.0, 50), ('w', band, tuple(OCHRE), 0.7, 50)]
            for dy in (TOP + 8, TOP + 30):
                out_.append(('s', np.stack([xs, dy + sag], 1), 2.2, 0.9, 50.5))
            return out_
        S.cam = _cam([(0.0, (1.05, 900, 570)), (S.dur, (1.0, 960, 560))])
        hud = score_hud(S)
        _finish(S, hud, ne, sky)
    add(W_(56, 'Give Horus the throne') - 0.25, d510, "510 Neith's terms", 61)

    # ------------------------------------------------------------------ p56 nobody acts; Ra sulks, Hathor
    def d511(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b, ra=False)
        i0 = len(sk.items)
        ch5_paint(sk, figs, -5, 1.0, 10)
        _pre(sk, i0)
        ts = S.t(W_(56, 'Ra, insulted'))
        rx = info['ra_x']
        rab = WL.rig(x=rx, yb=b, H=H * 1.18, face=1, head='ra', pose='staff', seat='throne', hold='staff', z=100)
        sulk = WL.rig(x=rx, yb=b, H=H * 1.18, face=-1, head='ra', seat='throne', z=100,
                      hands=((0.2, 0.62), (0.1, 0.6)), head_tilt=0.35)
        tl = S.t(W_(56, 'makes him laugh'))
        th = S.t(W_(56, 'his daughter Hathor'))
        happy = WL.rig(x=rx, yb=b, H=H * 1.18, face=1, head='ra', seat='throne', z=100,
                       hands=((0.3, 0.8), (-0.1, 0.6)), head_tilt=-0.15)
        ra = lambda u: WL.fig_items(rab() if u < ts else (sulk() if u < tl else happy()), 20)
        _, hab = ch5_god('hathor', info['x1'] + 520, H, -1, 'walk', base=b)
        ha = _puppet(hab, 22, 'walk', th, 0.7, 110.0, tl)
        hathor = ch5_paint_then(hab, 22, th - 0.5, 0.6, ha)
        lx, ly = rx + 0.25 * H * 1.18, b - 1.02 * H * 1.18
        laugh = lambda u: ch5_laugh(lx, ly, u, tl + 0.2, 1.3, 40)
        S.cam = _cam([(0.0, (0.82, (info['x0'] + rx) / 2 + 150, 560)), (ts - 0.4, (0.82, (info['x0'] + rx) / 2 + 150,
                                                                                  560)),
                      (ts + 0.6, (1.12, rx + 300, 560)), (S.dur, (1.18, rx + 330, 560))])
        hud = score_hud(S)
        _finish(S, hud, ra, hathor, laugh)
    add(W_(56, 'Nobody acts') - 0.25, d511, '511 nobody acts; Ra sulks until Hathor makes him laugh', 62)

    # ------------------------------------------------------------------ p57 Set threatens
    def d512(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 2200, seed=63)
        H = 300
        figs, info = ch5_bench(60, H, base=b, n=5, ra=False)
        i0 = len(sk.items)
        # Astra fix (Dec 23): the gods move as puppets, so the still copies are not painted under them (doubled figures)
        ch5_paint(sk, figs[:1] + figs[1 + len(info['builders']):], -5, 0.8, 10)
        _pre(sk, i0)
        tr = S.t(W_(57, 'refuses to plead'))
        sx = info['x1'] + 340
        _, seb = ch5_god('set', sx, 470, -1, 'wave', base=b, hold='staff')
        se = _puppet(seb, 30, 'argue+lean', 0.3, 0.7, 1.4)
        _, isb = ch5_god('isis', 1820, 400, -1, 'stand', base=b)
        isis = ch5_paint_then(isb, 32, tr - 0.5, 0.7)
        lean = [_puppet(bb, 20 + k, 'lean', 0.5 + 0.1 * k, 1.6, -1.5) for k, bb in enumerate(info['builders'])]
        S.cam = _cam([(0.0, (1.0, 960, 560)), (tr - 0.2, (1.05, 1000, 560)), (S.dur, (1.0, 1100, 560))])
        hud = score_hud(S, caps=[('one god a day', 1560, 300, 54, 'serif_i', 'mm', S.t(W_(57, 'one god a day')))])
        _finish(S, hud, se, isis, *lean)
    add(T.ps(57) - 0.25, d512, '512 Set threatens one god a day', 63)

    # ------------------------------------------------------------------ p57 the island and the ferry
    def island(sk, b, t0, dur, pre, with_gods=True, x_is=1120, x_f=640):
        """the left bank, the river band, the island with the gods' pavilion, the ferry at the bank; -> anchors"""
        i0 = len(sk.items)
        wy0 = b - 26
        _water(sk, 330, 2080, wy0, BOT - 24, t0, dur * 0.2, 3)
        isl = _A([(x_is - 120, wy0 + 10), (x_is, b - 56), (x_is + 880, b - 56), (x_is + 1000, wy0 + 10)])
        figs = [dict(parts=[_part(_sm(*isl), -6, 'seat', 'seat')], details=[])]
        ib = b - 52
        kx = x_is + 470
        H = 300
        pav = WL.kiosk(kx, ib, H * 2.4, H * 1.1, z=-4)
        figs.append(pav)
        if with_gods:
            for k in range(4):
                gx = kx - H * 0.85 + k * H * 0.5
                hd, cr, sx = TRIB[k] if k else ('ra', None, 'm')
                figs.append(WL.eg_figure(gx, pav['floor'], H * 0.78, -1, hd, cr, sx,
                                         seat='throne' if k == 0 else 'bench', hands=((0.2, 0.42), (0.1, 0.4)),
                                         z=10 * k))
        bt = WL._boat(x_f, wy0 + 16, 430, -1, z=40)
        figs.append(bt)
        ch5_paint(sk, figs, t0 + dur * 0.2, dur * 0.8, 8)
        if pre:
            _pre(sk, i0)
        return dict(deck=bt['deck'], ferry=x_f, kx=kx, ib=ib, wy0=wy0)

    def ferryman(x, deck, **k):
        kw = dict(x=x, yb=deck, H=320, face=-1, head='human', pose='spear', hold='spear',
                  hands=((0.3, 0.75), (0.18, 0.62)), z=50)
        kw.update(k)
        return WL.rig(**kw)

    def d513(S):
        sk = S.sk
        b = ch5_strip(sk, seed=64)
        an = island(sk, b, 0.1, 2.6, False)
        tf = S.t(W_(57, 'the ferryman'))
        fmb = ferryman(an['ferry'] + 90, an['deck'])
        ch5_paint(sk, fmb(), tf - 0.5, 0.9, 20)
        _wlabel(sk, 'Nemty, ferryman', an['ferry'], 330, tf + 0.3)
        tn = S.t(W_(57, 'carry no woman'))
        S.cam = _cam([(0.0, (0.95, 1000, 560)), (tf - 0.4, (1.0, 960, 560)), (S.dur, (1.12, 720, 570))])
        hud = score_hud(S, caps=[('carry no woman across', 1420, 218, 56, 'serif_i', 'mm', tn + 0.2)])
        _finish(S, hud)
    add(W_(57, 'So the court moves') - 0.25, d513, '513 the court moves to an island; the ferryman', 64)

    # ------------------------------------------------------------------ p57 how little they understood Isis
    def d514(S):
        sk = S.sk
        b = ch5_strip(sk, seed=65)
        _water(sk, 900, 2080, b - 26, BOT - 24, -5, 0.01, 3)
        _pre(sk, 0)
        i0 = len(sk.items)
        tr = ch5_tree(380, b, 520)
        ch5_paint(sk, tr, -5, 0.5, 6)
        _pre(sk, i0)
        _, isb = ch5_god('isis', 760, 450, 1, 'stand', base=b, hands=((0.2, 0.86), (-0.14, 0.47)))
        isis = _puppet(isb, 20, 'nod', 0.6, 2.4, 0.6)
        S.cam = drift(1.0, (900, 560), 1.22, (820, 540), S.dur)
        hud = score_hud(S)
        _finish(S, hud, isis)
    add(W_(57, 'Which shows how') - 0.25, d514, '514 Isis at the riverbank', 65)

    # ------------------------------------------------------------------ p58 the old woman at the ferry
    def d515(S):
        sk = S.sk
        b = ch5_strip(sk, seed=64)
        an = island(sk, b, -5, 1.0, True)
        fx = an['ferry'] + 90
        fmb = ferryman(fx, an['deck'])
        tref = S.t(W_(58, 'The ferryman refuses'))

        def fm(u):
            if tref < u < tref + 1.4:
                return WL.fig_items(fmb(head_tilt=0.14 * math.sin((u - tref) * 12)), 30)
            return WL.fig_items(fmb(), 30)
        ts = S.t(W_(58, 'with a bowl'))
        ow = ch5_old(x=-200, yb=b, H=300, face=1, z=60)
        walk = _puppet(ow, 32, 'walk', 0.1, 0.9, 110.0, ts)
        bx = lambda u: -200 + 110 * max(0.0, min(u, ts) - 0.1)

        hbx, hby = ow()['hand_b']

        def bowl(u):
            x = bx(u) + (hbx + 200) + 6
            y = hby - 10
            E = ellpoly(x, y, 26, 12, 16)
            return [('f', E, 1.0, 34), ('w', E, tuple(SAND), 0.8, 34), ('s', _closed(E), 2.0, 0.9, 34.5),
                    ('w', ellpoly(x, y - 8, 20, 6, 12), tuple(LINENW), 0.9, 34.6)]
        tb = S.t(W_(58, 'bowl of flour'))
        S.cam = _cam([(0.0, (1.1, 560, 560)), (tref - 0.5, (1.1, 620, 560)), (S.dur, (1.2, 520, 570))])
        hud = score_hud(S, caps=[('flour for a boy minding cattle', 960, 300, 52, 'serif_i', 'mm', tb + 0.2)])
        _finish(S, hud, fm, walk, bowl)
    add(T.ps(58) - 0.25, d515, '515 the old woman, the bowl of flour, the refusal', 66)

    # ------------------------------------------------------------------ p58 the gold ring
    def d516(S):
        sk = S.sk
        b = ch5_strip(sk, seed=67)
        _water(sk, 900, 2080, b - 26, BOT - 24, -5, 0.01, 3)
        _pre(sk, 0)
        H = 500
        i0 = len(sk.items)
        bt = WL._boat(1300, b + 4, 900, -1, z=0)
        ch5_paint(sk, bt, -5, 0.4, 6)
        _pre(sk, i0)
        fm = WL.rig(x=1180, yb=bt['deck'], H=H, face=-1, head='human', pose='stand', z=50)
        fm_take = WL.rig(x=1180, yb=bt['deck'], H=H, face=-1, head='human', z=50, hands=((0.36, 0.66), (-0.14, 0.47)))
        ow = ch5_old(x=640, yb=b, H=H * 0.9, face=1, z=60, hands=((0.36, 0.7), (0.2, 0.58)))
        to = S.t(W_(58, 'She offers'))
        tt = S.t(W_(58, 'He takes it'))
        fmf = lambda u: WL.fig_items(fm() if u < tt - 0.6 else fm_take(), 30)
        owf = lambda u: WL.fig_items(ow(), 32)
        ring0 = np.array(ow()['hand_f'])
        ring1 = np.array(fm_take()['hand_f'])

        def ring(u):
            if u < to:
                return []
            k = ss(min(1.0, max(0.0, (u - tt + 0.4) / 0.8)))
            p = ring0 + (ring1 - ring0) * k + (0, -60 * 4 * k * (1 - k))
            return PR.dyn(PR.gold_ring_fig(), p[0], p[1] - 22, 0.9, 1, 0.0, 40)
        S.cam = _cam([(0.0, (1.0, 950, 520)), (to, (1.1, 930, 500)), (S.dur, (1.15, 920, 500))])
        hud = score_hud(S, caps=[('a gold ring', 960, 250, 56, 'serif_i', 'mm', to + 0.4)])
        _finish(S, hud, fmf, owf, ring)
    add(W_(58, 'She offers') - 0.25, d516, '516 the gold ring', 67)

    # ------------------------------------------------------------------ p58 his toes
    def d517(S):
        sk = S.sk
        b = ch5_strip(sk, seed=67)
        _water(sk, 900, 2080, b - 26, BOT - 24, -5, 0.01, 3)
        _pre(sk, 0)
        H = 500
        i0 = len(sk.items)
        bt = WL._boat(1300, b + 4, 900, -1, z=0)
        fm = WL.eg_figure(1180, bt['deck'], H, -1, 'human', pose='stand', z=50)
        ch5_paint(sk, [bt, fm], -5, 0.5, 6)
        _pre(sk, i0)
        fx = 1180
        S.cam = _cam([(0.0, (1.9, fx + 10, bt['deck'] - 60)), (S.dur, (2.3, fx + 20, bt['deck'] - 50))])
        tt = S.t(W_(58, 'his toes'))

        def wiggle(u):
            if u < tt:
                return []
            out_ = []
            for k in range(3):
                x = fx - 60 - k * 18
                y = bt['deck'] - 10 - 6 * math.sin(u * 14 + k)
                out_.append(('s', arc(x, y, 8, 8, 200, 340, 6), 2.0, 0.9, 60))
            return out_
        hud = ch5_hud('CB', caps=[('later: his toes', 1450, 200, 60, 'serif_i', 'mm', tt - 0.3)])
        _finish(S, hud, wiggle)
    add(W_(58, 'It will cost') - 0.25, d517, '517 it will cost him his toes', 68)

    # ------------------------------------------------------------------ p59 the beautiful young woman
    def d518(S):
        sk = S.sk
        b = ch5_strip(sk, seed=69)
        i0 = len(sk.items)
        trs = [ch5_tree(260, b, 480), ch5_tree(1700, b, 560, z=2)]
        ch5_paint(sk, trs, -5, 0.6, 6)
        _pre(sk, i0)
        tb = S.t(W_(59, 'becomes a beautiful'))
        tsm = S.t(W_(59, 'Set is smitten'))
        old = ch5_old(x=720, yb=b, H=400, face=1, z=60)
        young = WL.rig(x=720, yb=b, H=450, face=1, sex='f', pose='stand', z=60, hands=((0.13, 0.5), (-0.14, 0.5)))
        isis = lambda u: WL.fig_items(old() if u < tb else young(), 30)

        def puff(u):
            if not (tb - 0.25 < u < tb + 0.5):
                return []
            k = (u - tb + 0.25) / 0.75
            return [('s', arc(720 + 160 * math.cos(a), b - 230 + 200 * math.sin(a), 20 + 50 * k, 20 + 50 * k,
                               0, 300, 10), 2.0, 0.8 * (1 - k), 50) for a in np.linspace(0, TAU, 7)[:-1]]
        se = WL.rig(x=1300, yb=b, H=470, face=1, head='set', pose='stand', z=70)
        se2 = WL.rig(x=1300, yb=b, H=470, face=-1, head='set', z=70, hands=((0.3, 0.82), (-0.14, 0.47)),
                     head_tilt=-0.12)
        setf = lambda u: WL.fig_items(se() if u < tsm - 0.2 else se2(), 32)

        def hearts(u):
            if u < tsm:
                return []
            out_ = []
            for k in range(3):
                q = (u - tsm - 0.35 * k)
                if q < 0:
                    continue
                q = q % 1.6
                x = 1150 - 50 * k
                y = b - 420 - 110 * q
                sc = 26
                P = np.array([(x + sc * 16 * math.sin(t) ** 3 / 16,
                               y - sc * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
                                         - math.cos(4 * t)) / 16) for t in np.linspace(0, TAU, 30)])
                out_.append(('s', P, 2.2, 0.85 * (1 - q / 1.6), 60))
            return out_
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.1, 1000, 540))])
        hud = score_hud(S)
        _finish(S, hud, isis, puff, setf, hearts)
    add(T.ps(59) - 0.25, d518, '518 she becomes a beautiful young woman; Set is smitten', 69)

    # ------------------------------------------------------------------ p59 her story
    def d519(S):
        sk = S.sk
        b = ch5_strip(sk, seed=70)
        i0 = len(sk.items)
        _, isb = ch5_god('woman', 380, 430, 1, 'argue', base=b)
        isp = _puppet(isb, 20, 'argue', 0.3, 1.2, 1.0)
        # the inset vignette: a ruled frame on the papyrus
        fx0, fy0, fx1, fy1 = 640, 300, 1850, 800
        sk.on(6)
        sk.items.append(('s', _closed(_rect(fx0, fy0, fx1, fy1)), 2.2, 0.9, 6, 0.0, 0.5))
        sk.items.append(('s', _closed(_rect(fx0 + 10, fy0 + 10, fx1 - 10, fy1 - 10)), 1.2, 0.8, 6, 0.1, 0.5))
        fb = fy1 - 40
        sk.items.append(('s', seg((fx0 + 20, fb), (fx1 - 20, fb)), 1.6, 0.8, 6.2, 0.3, 0.4))
        th = S.t(W_(59, 'a herdsman'))
        stela = _A([(800, fb - 40), (800, fb - 150), (812, fb - 175), (848, fb - 175), (860, fb - 150), (860, fb - 40)])
        mound = dict(parts=[_part(stela, 0, 'seat'), _part(_sm((740, fb), (780, fb - 56), (880, fb - 56), (920, fb)),
                                                             1, 'wood')],
                     details=[seg((812, fb - 140), (848, fb - 140), 4)])
        ch5_paint(sk, mound, th - 0.3, 0.5, 8)
        tc = S.t(W_(59, 'wants the cattle'))
        cows = [ch5_cow(1080, fb, 1.1, 1), ch5_cow(1250, fb, 1.0, 1, z=5)]
        ch5_paint(sk, cows, tc - 0.6, 0.9, 10)
        ts = S.t(W_(59, 'a stranger'))
        boy = WL.rig(x=1560, yb=fb, H=260, face=1, head='human', pose='stand', z=40)
        boy_out = WL.rig(x=1760, yb=fb, H=260, face=-1, head='human', z=40, hands=((0.3, 0.8), (-0.14, 0.47)))
        to = S.t(W_(59, 'her son out'))
        boyf = ch5_paint_then(boy, 30, tc - 0.2, 0.6, lambda u: WL.fig_items(boy() if u < to else boy_out(), 30))
        stranger = WL.rig(x=1440, yb=fb, H=330, face=1, head='human', pose='argue', z=50)
        strf = ch5_paint_then(stranger, 32, ts - 0.3, 0.6)
        sk.on(0)
        S.cam = _cam([(0.0, (1.0, 960, 550)), (S.dur, (1.06, 1100, 550))])
        hud = score_hud(S)
        _finish(S, hud, isp, boyf, strf)
    add(W_(59, 'She tells him') - 0.25, d519, '519 her story: the herdsman, the cattle, the son, the stranger', 70)

    # ------------------------------------------------------------------ p59 Set outraged
    def d520(S):
        sk = S.sk
        b = ch5_strip(sk, seed=71)
        se = WL.rig(x=1020, yb=b, H=520, face=-1, head='set', z=70, hands=((0.3, 1.0), (0.22, 0.98)))
        sep = _puppet(se, 20, 'lean+rise', 0.2, 0.6, 2.0)
        _, wb = ch5_god('woman', 450, 430, 1, 'stand', base=b, hands=((0.2, 0.86), (-0.14, 0.47)))
        wf = lambda u: WL.fig_items(wb(), 22)
        S.cam = drift(1.08, (900, 560), 1.18, (920, 560), S.dur)
        hud = score_hud(S, caps=[('while the son lives?', 1500, 300, 60, 'serif_i', 'mm',
                                  S.t(W_(59, 'while the son')))])
        _finish(S, hud, sep, wf)
    add(W_(59, 'And Set is outraged') - 0.25, d520, '520 Set outraged', 71)

    # ------------------------------------------------------------------ p60 CATTLE = OFFICE
    def d521(S):
        sk = S.sk
        CE.word_card(sk, t0=0.3, dur=2.6)
        S.cam = C.card_cam(S.dur)
        S.dyn = None
    add(T.ps(60) - 0.25, d521, '521 word card: CATTLE = OFFICE', 72)

    # ------------------------------------------------------------------ p60 the kite in the tree
    def d522(S):
        sk = S.sk
        b = ch5_strip(sk, seed=73)
        i0 = len(sk.items)
        tr = ch5_tree(1260, b, 560)
        ch5_paint(sk, tr, -5, 0.5, 6)
        _pre(sk, i0)
        se = WL.rig(x=780, yb=b, H=470, face=1, head='set', pose='stand', z=70)
        tu = S.t(W_(60, 'tells Set'))
        se_up = WL.rig(x=780, yb=b, H=470, face=1, head='set', z=70, head_tilt=-0.25,
                       hands=((0.2, 0.86), (-0.14, 0.47)))
        setf = lambda u: WL.fig_items(se() if u < tu else se_up(), 30)
        tk = S.t(W_(60, 'into a kite'))
        tf = S.t(W_(60, 'flies up'))
        woman = WL.rig(x=1000, yb=b, H=430, face=-1, sex='f', pose='stand', z=60)
        brx, bry = tr['branch']
        path = [(1000, b - 300), (1080, b - 470), (1180, b - 560), (brx, bry + 10)]

        tm = 0.55        # fix (build 1 review): the woman draws in to a point as the kite opens out of it
        kc = np.array([1000.0, b - 300.0])

        def kite(u):
            if u < tk:
                return WL.fig_items(woman(), 32)
            if u < tk + tm:
                k = ss((u - tk) / tm)
                out = []
                if k < 0.92:
                    w_ = woman()
                    sc_ = 1.0 - k
                    mv = lambda P: kc + (np.asarray(P, float) - kc) * sc_
                    w_ = dict(w_, parts=[(mv(P), g, r, t) for P, g, r, t in w_['parts']],
                              details=[mv(d) for d in w_['details']])
                    out += WL.fig_items(w_, 32)
                return out + PR.kite_dyn(u, 1000, b - 300, 0.08 + 0.72 * k, 1, 'fly', 1.6, layer=40)
            if u < tf + 1.6:
                return PR.kite_dyn(u, 1000, b - 300, 0.8, -1, 'fly', 1.6, path=path, t0=tk + tm,
                                   dur=max(1.2, tf + 1.6 - tk - tm), layer=40)
            return PR.dyn(PR.kite_fig('perch'), brx, bry + 10, 0.8, -1, 0.0, 40)

        def puff(u):
            if not (tk - 0.2 < u < tk + 0.5):
                return []
            k = (u - tk + 0.2) / 0.7
            return [('s', arc(1000 + 120 * math.cos(a), b - 230 + 160 * math.sin(a), 18 + 40 * k, 18 + 40 * k,
                               0, 300, 10), 2.0, 0.8 * (1 - k), 50) for a in np.linspace(0, TAU, 7)[:-1]]
        S.cam = _cam([(0.0, (1.0, 960, 560)), (tf, (1.0, 1000, 560)), (S.dur, (1.06, 1040, 560))])
        hud = score_hud(S, caps=[('your own mouth has judged you', 640, 218, 54, 'serif_i', 'mm',
                                  S.t(W_(60, 'his own mouth')))])
        _finish(S, hud, setf, kite, puff)
    add(W_(60, 'Isis turns') - 0.25, d522, '522 Isis as a kite in the tree', 73)

    # ------------------------------------------------------------------ p60 even Ra agrees; still no end
    def d523(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b, ra=False)
        i0 = len(sk.items)
        ch5_paint(sk, figs, -5, 1.0, 10)
        _pre(sk, i0)
        ra = _puppet(info['ra_b'] if 'ra_b' in info else WL.rig(x=info['ra_x'], yb=b, H=H * 1.18, face=1,
                                                                 head='ra', pose='staff', seat='throne',
                                                                 hold='staff', z=100),
                     20, 'nod', 0.3, 1.0, 1.3, 2.4)
        hx = info['x1'] + 330
        _, hob = ch5_god('horus', hx, H * 1.05, -1, 'stand', base=b)
        hof = lambda u: WL.fig_items(hob(), 22)
        ccx = (info['x0'] + hx) / 2
        S.cam = _cam([(0.0, (1.1, info['ra_x'] + 100, 560)), (S.t(W_(60, 'they crown')), (0.85, ccx + 60, 560)),
                      (S.dur, (0.8, ccx + 60, 560))])
        # Astra fix (Dec 23): Horus is crowned once, then Set demands another contest and the crown comes off again
        tcr, toff = S.t(W_(60, 'they crown')), S.t(W_(60, 'off comes'))
        htop = hob()['top']

        def crown(u):
            if u < tcr - 0.3:
                return []
            k_in = ss(min(1.0, (u - tcr + 0.3) / 0.9))
            k_off = ss(min(1.0, max(0.0, (u - toff) / 1.1)))
            y = htop + 6 - 140 * (1 - k_in) - 190 * k_off
            if k_off >= 0.999:
                return []
            return PR.dyn(PR.white_crown_fig(), hx + 4, y, 0.42, -1, 0.0, 40)
        hud = score_hud(S)
        _finish(S, hud, ra, hof, crown)
    add(W_(60, 'Even Ra agrees') - 0.25, d523, '523 even Ra agrees; Horus crowned, then the crown comes off', 74)

    # ------------------------------------------------------------------ p61 the hippopotamus contest
    def d524(S):
        sk = S.sk
        b = ch5_strip(sk, seed=75)
        wl = b - 210
        _water(sk, -160, 2080, wl, BOT - 24, -5, 0.01, 3)
        _pre(sk, 0)
        tt = S.t(W_(61, 'both turn into'))
        ts = S.t(W_(61, 'whoever surfaces'))
        H = 400
        hob = WL.rig(x=600, yb=wl + 40, H=H, face=1, head='falcon')
        seb = WL.rig(x=1320, yb=wl + 40, H=H, face=-1, head='set')
        # fix (build 1 QC pop at 1009.42): the gods sink under the water as the two hippos rise out of it (0.6 s),
        # and the water in front of the gods fades into the river behind it, instead of a one-frame swap
        tm = 0.6

        def hippo(x, f, u):
            if u < tt + tm:
                k = ss((u - tt) / tm)
                return PR.hippo_dyn(u, x, wl + (1 - k) * 140, 1.3, f, ts + 0.4, 2.2, 33)
            return PR.hippo_dyn(u, x, wl, 1.3, f, ts + 0.4, 2.2, 40)

        def sunk(b_, L, u):
            fig = b_()
            if u <= tt:
                return WL.fig_items(fig, L)
            dy = ss((u - tt) / tm) * H * 1.05
            mv = lambda P: np.asarray(P, float) + (0.0, dy)
            its = WL.fig_items(dict(fig, parts=[(mv(P), g, r, t_) for P, g, r, t_ in fig['parts']],
                                    details=[mv(d) for d in fig['details']]), L)
            out, ycut = [], wl + 6          # only what is still above the water shows
            for it in its:
                if it[0] == 's':
                    out += [(it[0], q) + tuple(it[2:]) for q in ink2.clip_below(np.asarray(it[1], float), ycut)
                            if len(q) > 1]
                elif it[0] in ('f', 'w', 'k', 'q'):
                    q = ink2.clip_poly_below(np.asarray(it[1], float), ycut)
                    if q is not None:
                        out.append((it[0], q) + tuple(it[2:]))
                else:
                    out.append(it)
            return out

        def ho(u):
            return (sunk(hob, 30, u) if u < tt + tm else []) + (hippo(640, 1, u) if u >= tt else [])

        def se(u):
            return (sunk(seb, 32, u) if u < tt + tm else []) + (hippo(1280, -1, u) if u >= tt else [])
        _wlabel(sk, 'Horus', 600, 300, tt + 0.3)
        _wlabel(sk, 'Set', 1300, 300, tt + 0.3)
        S.cam = drift(1.0, (960, 560), 1.06, (960, 580), S.dur)
        hud = score_hud(S, caps=[('three months under', 960, 400, 56, 'serif_i', 'mm', ts + 0.2)])

        def cover(u):        # the water in front of the gods' legs before they turn (fades out after they sink)
            a = 1.0 - max(0.0, min(1.0, (u - tt - tm) / 0.5))
            if a <= 0.0:
                return []
            return [('f', _rect(-160, wl + 6, 2080, BOT - 30), a, 35),
                    ('w', _rect(-160, wl + 6, 2080, BOT - 30), tuple(PAPYRUS), 0.8 * a, 35),
                    ('w', _rect(-160, wl + 6, 2080, BOT - 30), (130, 140, 130), 0.45 * a, 35.1)] + \
                   [('s', P, 1.4, 0.6 * a, 35.3) for P in WL.water(-150, 2070, wl + 10, BOT - 32, amp=6, per=26, gap=13)]
        _finish(S, hud, ho, se, cover)
    add(T.ps(61) - 0.25, d524, '524 two hippopotamuses, three months under', 75)

    # ------------------------------------------------------------------ p61 the harpoon
    def d525(S):
        sk = S.sk
        b = ch5_strip(sk, seed=76)
        wl = b - 170
        _water(sk, 700, 2080, wl, BOT - 24, -5, 0.01, 3)
        _pre(sk, 0)
        isb = WL.rig(x=420, yb=b, H=470, face=1, sex='f', crown='isis', head='human', pose='spear', z=40,
                     hands=((0.36, 0.78), (0.1, 0.62)))
        isf = lambda u: WL.fig_items(isb(), 30)
        hand = np.array(isb()['hand_f'])
        t1 = S.t(W_(61, 'Isis throws'))
        th1 = S.t(W_(61, 'It hits her'))
        tb = S.t(W_(61, 'she calls it'))
        th2 = S.t(W_(61, 'It hits Set'))
        tg = S.t(W_(61, 'she lets him'))
        A_ = (1080, wl)
        B_ = (1620, wl)

        def target(u):
            if u < th1 - 0.6:
                k = ss(min(1, max(0, (u - t1) / max(0.4, th1 - t1 - 0.6))))
                return hand + (np.array(A_) - hand) * k, k
            if u < tb + 0.8:
                return np.array(A_, float), 1.0
            if u < th2 - 0.2:
                k = ss(min(1, max(0, (u - tb - 0.8) / max(0.3, th2 - tb - 1.0))))
                return np.array(A_) + (np.array(B_) - np.array(A_)) * k, 1.0
            return np.array(B_, float), 1.0

        def harpoon(u):
            if u < t1:
                return PR.dyn(PR.harpoon_fig(False), hand[0] + 60, hand[1] - 20, 0.5, 1, -0.4, 45)
            p, k = target(u)
            slack = 1.0 if u > tg else 0.0
            mid = (hand + p) / 2 + (0, -160 * (1 - slack) + 120 * slack)
            line = smooth(tuple(hand), tuple(mid), tuple(p))
            out_ = [('s', line, 1.8, 0.85, 45)]
            ang = math.atan2(p[1] - mid[1], p[0] - mid[0])
            out_ += PR.dyn(PR.harpoon_fig(False), p[0], p[1], 0.45, 1, ang, 46)
            return out_

        def hippos(u):
            out_ = []
            # Horus (left), surfacing when hit, then back under; Set (right) rising, mouth open, begging
            ka = 1.0 - (ss(min(1, max(0, (u - th1 + 0.3) / 0.5))) - ss(min(1, max(0, (u - tb - 0.2) / 0.6))))
            out_ += PR.dyn(PR.hippo_fig(True, 0.15 + 0.75 * ka), A_[0] + 40, wl, 1.1, -1, 0.0, 40)
            kb = 1.0 - ss(min(1, max(0, (u - th2 + 0.3) / 0.5)))
            mo = 0.8 if th2 < u < tg + 0.5 else 0.0
            out_ += PR.dyn(PR.hippo_fig(True, 0.15 + 0.75 * kb, mo), B_[0] + 40, wl, 1.1, -1, 0.0, 41)
            return out_
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.05, 1000, 560))])
        hud = score_hud(S, caps=[('sister!', 1640, 380, 60, 'serif_i', 'mm', th2 + 0.6)])
        _finish(S, hud, isf, harpoon, hippos)
    add(W_(61, 'Isis throws') - 0.25, d525, '525 the harpoon: her son, then Set', 76)

    # ------------------------------------------------------------------ p62 Horus bursts out (cut before any blow)
    def d526(S):
        sk = S.sk
        b = ch5_strip(sk, seed=77)
        wl = b - 170
        _water(sk, 700, 2080, wl, BOT - 24, -5, 0.01, 50)
        _pre(sk, 0)
        hb = WL.rig(x=1180, yb=wl + 560, H=520, face=-1, head='falcon', z=20, hands=((0.3, 0.98), (0.2, 0.96)))
        tbst = 0.15
        F0 = hb()

        def horus(u):
            k = ss(min(1.0, max(0.0, (u - tbst) / 0.7)))
            dy = -330 * k
            parts = []
            for P, g, r, t in F0['parts']:
                Q = ink2.clip_poly_below(_A(P) + (0, dy), wl + 8)
                if Q is not None and len(Q) >= 3:
                    parts.append((Q, g, r, t))
            det = []
            for d in F0['details']:
                for q in ink2.clip_below(_A(d) + (0, dy), wl + 8):
                    if len(q) > 1:
                        det.append(q)
            return WL.fig_items(dict(parts=parts, details=det), 30) if parts else []

        def splash(u):
            k = (u - tbst) / 1.0
            if not (0 < k < 1):
                return []
            out_ = []
            for a in np.linspace(-1.2, 1.2, 9):
                r = 80 + 260 * k
                out_.append(('s', _A([(1180 + math.sin(a) * r * 0.6, wl - math.cos(a) * r * 0.9),
                                      (1180 + math.sin(a) * (r + 50) * 0.6, wl - math.cos(a) * (r + 50) * 0.9)]),
                             2.6, 0.9 * (1 - k), 60))
            return out_
        _, isb = ch5_god('isis', 480, 440, 1, 'stand', base=b, hands=((0.2, 0.86), (-0.14, 0.47)))
        isf = lambda u: WL.fig_items(isb(), 25)
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.1, 900, 540))])
        hud = score_hud(S)
        _finish(S, hud, horus, splash, isf)
    add(T.ps(62) - 0.25, d526, '526 Horus bursts out of the water (cut before any blow)', 77)

    # ------------------------------------------------------------------ p62 the headless flint statue
    def d527(S):
        sk = S.sk
        b = ch5_strip(sk, seed=78)
        sk.on(10)
        i1 = len(sk.items)
        PR.headless_statue(sk, 900, b, s=1.75, f=1, t0=0.2, dur=1.2, layer=10)
        ch5_tint(sk, i1)
        gods = []
        for k, (x, hd) in enumerate(((1350, 'ibis'), (1540, 'jackal'), (1730, 'human'))):
            gb = WL.rig(x=x, yb=b, H=330, face=-1, head=hd, crown='feather' if hd == 'human' else None,
                        beard=hd == 'human', pose='stand', z=10 * k)
            gods.append(_puppet(gb, 20 + k, 'lean', 1.0 + 0.3 * k, 2.2, 1.2))
        tw_ = S.t(W_(62, 'whole again'))
        _, isb = ch5_god('isis', 400, 420, 1, 'stand', base=b)
        ch5_paint(sk, isb(), tw_ - 0.3, 0.9, 30)
        S.cam = _cam([(0.0, (1.12, 1050, 560)), (tw_ - 0.6, (1.0, 1000, 560)), (S.dur, (0.98, 1000, 560))])
        hud = score_hud(S, caps=[('a scene later', 640, 300, 50, 'serif_i', 'mm', tw_ - 0.4)])
        _finish(S, hud, *gods)
    add(W_(62, 'The gods see') - 0.25, d527, '527 a statue of flint without a head; whole again', 78)

    # ------------------------------------------------------------------ p62 Plutarch's cow helmet (the desk)
    def d528(S):
        sk = S.sk
        an = SE.set_desk_eg(sk, 'book', pre=True)
        tc = S.t(W_(62, "cow's helmet"))
        tp = S.t(W_(62, 'Plutarch would not'))
        sk.on(40)
        # a slip of paper over the right page, the helmet inked on it
        x, y = 620, 520
        P = ink2.rot(_rect(x - 210, y - 250, x + 210, y + 250), (x, y), -0.04)
        sk.items.append(('w', P + (10, 12), tuple(UMBERW), 0.3, 40, tc - 0.6, 0.3))
        sk.items.append(('f', P, 1.0, 40.1, tc - 0.6, 0.2))
        sk.items.append(('s', _closed(P), 1.6, 0.9, 40.2, tc - 0.6, 0.3))
        PR.cow_helmet(sk, x, y + 150, s=1.6, t0=tc - 0.4, dur=1.1, layer=42)
        # the book's right page: one line struck through as the beheading is named
        gx, gy = an['gap']
        sk.items.append(('s', sk.wobble(seg((gx - 220, gy), (gx + 220, gy)), 0.6), 3.2, 0.9, 30, tp + 0.4, 0.5))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (tc - 0.6, (1.05, 900, 540)), (S.dur, (1.12, 860, 540))])
        hud = ch5_hud(None, caps=[("Plutarch: a cow's helmet instead", 960, 62, 46, 'serif_i', 'mm', tc + 0.3)])
        _finish(S, hud)
    add(W_(62, 'This is the beheading') - 0.25, d528, "528 the desk: Plutarch's cow helmet", 79)

    # ------------------------------------------------------------------ p63 the eyes
    def d529(S):
        sk = S.sk
        b = ch5_strip(sk, seed=80)
        i0 = len(sk.items)
        hl = ch5_hills(-160, 2080, b, 120)
        tr = ch5_tree(560, b, 560, z=2)
        ch5_paint(sk, [hl, tr], -5, 0.6, 4)
        _pre(sk, i0)
        hb = WL.rig(x=700, yb=b, H=430, face=1, head='falcon', seat='kneel', head_tilt=0.4,
                    hands=((0.2, 0.4), (0.1, 0.38)), z=10)
        f = hb()
        horus = lambda u: WL.fig_items(f, 20)
        ts_ = S.t(W_(63, 'Set finds Horus'))
        ch5_paint(sk, WL.eg_figure(1080, b, 470, -1, 'set', pose='offer', seat='kneel', z=10), ts_ - 0.2, 1.0, 22)
        te = S.t(W_(63, 'tears out both'))
        tb = S.t(W_(63, 'buries them'))
        tl = S.t(W_(63, 'lotus flowers'))
        ex, ey = f['eye']
        g1, g2 = (1380, b - 30), (1560, b - 30)

        def eyes(u):
            if u < te:
                return []
            out_ = []
            for k, (gx, gy) in enumerate((g1, g2)):
                t0 = te + 0.25 * k
                if u < tb:
                    out_ += PR.wedjat_dyn(u, ex, ey, gx, gy - 260, 0.25, 0.55, t0, max(0.6, tb - t0 - 0.2), 60,
                                          arc_h=120)
                else:
                    q = ss(min(1.0, max(0.0, (u - tb - 0.15 * k) / 0.7)))
                    if q < 1:
                        out_ += PR.dyn(PR.wedjat_fig(), gx, gy - 260 + 250 * q, 0.55 * (1 - 0.7 * q), 1, 0.0, 60)
            return out_
        sk.on(30)
        i1 = len(sk.items)
        PR.lotus_pair(sk, (g1[0] + g2[0]) / 2, b, s=1.6, t0=tl - 0.4, dur=1.4, layer=30)
        ch5_tint(sk, i1)
        # the turned earth where they are buried
        sk.items.append(('w', ellpoly((g1[0] + g2[0]) / 2, b - 8, 170, 16, 20), tuple(UMBERW), 0.5, 29, tb + 0.4,
                         0.5))
        S.cam = _cam([(0.0, (1.12, 860, 560)), (te, (1.12, 900, 560)), (tb, (1.0, 1060, 560)),
                      (S.dur, (1.06, 1200, 580))])
        hud = score_hud(S)
        _finish(S, hud, horus, eyes)
    add(T.ps(63) - 0.25, d529, '529 the eyes taken and buried; the lotuses', 80)

    # ------------------------------------------------------------------ p63 Hathor heals with gazelle's milk
    def d530(S):
        sk = S.sk
        b = ch5_strip(sk, seed=81)
        i0 = len(sk.items)
        hl = ch5_hills(-160, 2080, b, 120)
        ch5_paint(sk, hl, -5, 0.4, 4)
        _pre(sk, i0)
        hb = WL.rig(x=760, yb=b, H=430, face=1, head='falcon', seat='kneel', head_tilt=0.2,
                    hands=((0.2, 0.78), (0.1, 0.4)), z=10)
        horus = lambda u: WL.fig_items(hb(), 20)
        th = S.t(W_(63, 'The goddess Hathor'))
        tm = S.t(W_(63, "gazelle's milk"))
        hab = WL.rig(x=1180, yb=b, H=470, face=-1, head='human', crown='hathor', sex='f', seat='kneel', z=10,
                     hands=((0.34, 0.66), (0.28, 0.6)))
        ch5_paint(sk, hab(), th - 0.2, 1.0, 24)
        ch5_paint(sk, ch5_gazelle(1540, b, 1.4, -1), tm - 0.7, 0.8, 26)
        f = hb()
        ex, ey = f['eye']

        def tears(u):
            if u > tm + 0.4:
                return []
            out_ = []
            for k in range(2):
                q = ((u * 0.9 + 0.5 * k) % 1.0)
                out_.append(('s', seg((ex + 6, ey + 14 + 60 * q), (ex + 4, ey + 30 + 60 * q), 3), 2.6, 0.8, 40))
            return out_
        hf = np.array(hab()['hand_f'])

        def milk(u):
            if u < tm:
                return []
            k = min(1.0, (u - tm) / 0.6)
            out_ = [('f', ellpoly(hf[0], hf[1] - 10, 22, 12, 14), 1.0, 40),
                    ('s', _closed(ellpoly(hf[0], hf[1] - 10, 22, 12, 14)), 2.0, 0.9, 40.5)]
            p0 = hf + (-20, -6)
            p1 = p0 + (-(p0[0] - ex) * k * 0.9, -(p0[1] - ey) * k * 0.8 - 40 * math.sin(math.pi * k))
            out_.append(('s', smooth(tuple(p0), tuple((p0 + p1) / 2 + (0, -40)), tuple(p1)), 3.0, 0.5, 40.6))
            return out_
        S.cam = _cam([(0.0, (1.15, 880, 540)), (S.dur, (1.05, 1080, 560))])
        hud = score_hud(S)
        _finish(S, hud, horus, tears, milk)
    add(W_(63, 'The goddess Hathor') - 0.25, d530, "530 Hathor heals him with gazelle's milk", 81)

    # ------------------------------------------------------------------ p63 versions: who heals the eye
    def d531(S):
        sk = S.sk
        CE.versions_table(sk, 'eye', t0=0.0, dur=2.0, row_times=[0.4, S.t(W_(63, 'Hathor, not')) - 0.2])
        S.cam = C.card_cam(S.dur)
    add(W_(63, 'Here it is') - 0.25, d531, '531 versions table: who heals the eye', 82)

    # ------------------------------------------------------------------ p64 the museum label, passed over
    def d532(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3600, seed=83)
        i0 = len(sk.items)
        sk.on(6)
        WL.text_columns(sk, 200, 300, 3400, 800, 26, mode='dash', t0=-5, dur=0.3, seed=11)
        _pre(sk, i0)
        lb = ch5_label_card(sk, 1500, 900, ['Papyrus Chester Beatty I', 'recto: the Contendings'], 0.1, 60,
                            size=44)
        # the camera pans quickly along the roll, past the episode
        S.cam = _cam([(0.0, (0.95, 1200, 560)), (0.9, (0.95, 1350, 560)), (S.dur, (0.95, 2700, 540))])
        hud = ch5_hud('CB')
        _finish(S, hud)
    add(T.ps(64) - 0.25, d532, '532 the episode museum labels pass over quickly', 83)

    # ------------------------------------------------------------------ p64 Set boasts in court
    def d533(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 2400, seed=84)
        H = 280
        figs, info = ch5_bench(60, H, base=b, n=6, ra=False)
        i0 = len(sk.items)
        ch5_paint(sk, figs, -5, 0.8, 10)
        _pre(sk, i0)
        sx = info['x1'] + 300
        _, seb = ch5_god('set', sx, 470, -1, 'point', base=b)
        se = _puppet(seb, 30, 'lean+argue', 0.2, 0.7, 1.2)
        _, hob = ch5_god('horus', 1780, 430, -1, 'stand', base=b, head_tilt=0.25)
        hof = lambda u: WL.fig_items(hob(), 32)
        S.cam = drift(0.98, (1000, 560), 1.04, (1040, 560), S.dur)
        hud = score_hud(S, caps=[('boasting in court', 1500, 290, 54, 'serif_i', 'mm', S.t(W_(64, 'to boast')))])
        _finish(S, hud, se, hof)
    # Astra fix (Dec 23): the rude episode is skipped in a line; shots 533 and 534 are out

    # ------------------------------------------------------------------ p64 the lettuce bed
    def d534(S):
        sk = S.sk
        b = ch5_strip(sk, seed=85)
        sk.on(10)
        i1 = len(sk.items)
        PR.lettuce_bed(sk, 1250, b + 10, s=1.7, t0=0.1, dur=1.4, layer=10)
        ch5_tint(sk, i1)
        _, isb = ch5_god('isis', 760, 450, 1, 'offer', base=b, hands=((0.3, 0.64), (0.24, 0.6)), head_tilt=0.15)
        isp = _puppet(isb, 20, 'nod', 0.8, 1.8, 0.8)
        tl = S.t(W_(64, 'the lettuce'))
        _wlabel(sk, "Set's lettuce", 1250, 480, tl + 0.2)
        S.cam = drift(1.0, (960, 560), 1.1, (1000, 560), S.dur)
        hud = score_hud(S)
        _finish(S, hud, isp)

    # ------------------------------------------------------------------ p64 the gold disc over Set's head
    def d535(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 2400, seed=84)
        H = 280
        figs, info = ch5_bench(60, H, base=b, n=6, ra=False)
        i0 = len(sk.items)
        # Astra fix (Dec 23): the gods move as puppets, so the still copies are not painted under them (doubled figures)
        ch5_paint(sk, figs[:1] + figs[1 + len(info['builders']):], -5, 0.8, 10)
        _pre(sk, i0)
        sx = info['x1'] + 300
        ts = S.t(W_(64, 'with Set shamed'))
        se_b = WL.rig(x=sx, yb=b, H=400, face=-1, head='set', pose='point', z=70)
        se_s = WL.rig(x=sx, yb=b, H=400, face=-1, head='set', z=70, head_tilt=0.4, hands=((0.2, 0.7), (0.1, 0.7)))
        setf = lambda u: WL.fig_items(se_b() if u < ts else se_s(), 30)
        top = se_b()['top']

        def disc(u):
            if u < ts - 0.4:
                return []
            k = ss(min(1.0, (u - ts + 0.4) / 1.0))
            return PR.dyn(PR.gold_disc_fig(), sx - 10, top - 30 - 40 * k, 0.45 + 0.3 * k, 1, 0.0, 40)
        lean = [_puppet(bb, 20 + k, 'lean', ts + 0.1 * k, 1.8, -1.6, ts + 0.9 + 0.1 * k)
                for k, bb in enumerate(info['builders'])]
        _, hob = ch5_god('horus', 1780, 430, -1, 'stand', base=b)
        hof = lambda u: WL.fig_items(hob(), 32)
        tp = S.t(W_(64, 'It ends,'))
        S.cam = _cam([(0.0, (0.98, 1000, 560)), (tp, (0.98, 1000, 560)), (S.dur, (1.1, sx - 120, 560))])
        hud = score_hud(S)
        _finish(S, hud, setf, hof, *lean)
    add(W_(64, 'It ends,') - 0.25, d535, "535 Set shamed in front of the whole court", 86)

    # ------------------------------------------------------------------ p65 Horus's cedar boat, plastered
    def d536(S):
        sk = S.sk
        b = ch5_strip(sk, seed=87)
        sk.on(10)
        tc = S.t(W_(65, 'boat of cedar'))
        tpl = S.t(W_(65, 'plasters it'))
        i1 = len(sk.items)
        PR.stone_boat(sk, 1150, b - 20, s=1.6, real=False, t0=0.4, dur=max(1.0, tpl - 0.4 + 0.6), layer=10)
        ch5_tint(sk, i1)
        _, hob = ch5_god('horus', 560, 450, 1, 'offer', base=b, hands=((0.34, 0.68), (0.26, 0.62)))
        hop = _puppet(hob, 20, 'argue', tc, 0.6, 0.8)
        _wlabel(sk, 'cedar', 980, 560, tc + 0.3)
        _wlabel(sk, '"stone"', 1320, 560, tpl + 0.5)
        S.cam = drift(1.0, (960, 560), 1.08, (1000, 560), S.dur)
        hud = score_hud(S, caps=[('a boat race in ships of stone', 1300, 218, 56, 'serif_i', 'mm', 0.4)])
        _finish(S, hud, hop)
    add(T.ps(65) - 0.25, d536, "536 Horus's cedar boat plastered to look like stone", 87)

    # ------------------------------------------------------------------ p65 Set cuts the top off a mountain
    def d537(S):
        sk = S.sk
        b = ch5_strip(sk, seed=88)
        i0 = len(sk.items)
        mx = 1150
        ridge = [(mx - 620, b), (mx - 430, b - 230), (mx - 330, b - 290), (mx - 220, b - 400), (mx - 120, b - 470),
                 (mx - 40, b - 430), (mx + 60, b - 500), (mx + 170, b - 420), (mx + 260, b - 360),
                 (mx + 400, b - 250), (mx + 620, b)]
        M = _A(ridge)
        cut_y = b - 320
        flip = lambda P: _A(P) * (1, -1)
        body_P = flip(ink2.clip_poly_below(flip(M), -cut_y))
        top_P = ink2.clip_poly_below(M, cut_y)
        strata = [seg((mx - 520 + 60 * j, b - 60 - 70 * j), (mx + 520 - 60 * j, b - 50 - 70 * j), 12)
                  for j in range(3)]
        ch5_paint(sk, dict(parts=[_part(body_P, 0, 'seat')], details=strata), -5, 0.4, 6)
        _pre(sk, i0)
        tc = S.t(W_(65, 'cuts the top'))
        tm = S.t(W_(65, 'make a real'))
        _, seb = ch5_god('set', 330, 470, 1, 'wave', base=b)
        sep = _puppet(seb, 20, 'argue', tc - 0.2, 0.5, 1.6)
        drop = b - top_P[:, 1].max()

        def top(u):
            k = ss(min(1.0, max(0.0, (u - tc - 0.5) / 1.3)))
            P = top_P + (560 * k, drop * k - 160 * math.sin(math.pi * k))
            out_ = [('f', P, 1.0, 8), ('w', P, tuple(ROLESEAT), 0.55, 8),
                    ('s', _closed(P), 2.4, 0.95, 8.5)]
            if tc < u < tc + 0.6:
                q = min(1.0, (u - tc) / 0.4)
                xa, xb = top_P[:, 0].min() - 30, top_P[:, 0].max() + 30
                out_.append(('s', _A([(xa, cut_y), (xa + (xb - xa) * q, cut_y)]), 3.0, 0.95, 8.6))
            if u > tm:
                y0_, y1_ = P[:, 1].min(), P[:, 1].max()
                for j in range(1, 3):
                    yy = y1_ - j * (y1_ - y0_) / 3
                    out_.append(('s', _A([(P[:, 0].min() + 50, yy), (P[:, 0].max() - 50, yy)]), 1.4, 0.7, 8.6))
            return out_
        S.cam = drift(1.0, (960, 560), 1.04, (1060, 560), S.dur)
        hud = score_hud(S, caps=[('a real one', 1640, 218, 56, 'serif_i', 'mm', tm + 0.2)])
        _finish(S, hud, sep, top)
    add(W_(65, 'But Set cuts') - 0.25, d537, '537 Set cuts the top off a mountain', 88)

    # ------------------------------------------------------------------ p65 in front of all the gods, it sinks
    def d538(S):
        sk = S.sk
        b = ch5_strip(sk, seed=89)
        wl = b - 170
        i0 = len(sk.items)
        bank = dict(parts=[_part(_A([(-160, b), (-160, wl), (640, wl), (760, b)]), -6, 'seat')], details=[])
        gods = [WL.eg_figure(140 + k * 120, wl, 230, 1, TRIB[k][0], TRIB[k][1], TRIB[k][2], 'stand', z=10 * k)
                for k in range(5)]
        ch5_paint(sk, [bank] + gods, -5, 0.6, 20)
        _pre(sk, i0)
        _water(sk, 700, 2080, wl, BOT - 24, -5, 0.01, 3)
        _pre(sk, i0)
        tsk = S.t(W_(65, 'it sinks'))
        sk.on(10)
        PR.stone_boat(sk, 1000, wl + 6, s=1.25, real=False, t0=-5, dur=0.3, layer=10)
        _pre(sk, i0)
        sb = lambda u: PR.stone_boat_dyn(u, 1560, wl + 6, 1.25, 1, tsk - 0.3, 2.0, 40, real=True)
        _wlabel(sk, 'Horus', 1000, 420, -1)
        _wlabel(sk, 'Set', 1560, 420, -1)
        S.cam = _cam([(0.0, (1.0, 960, 560)), (S.dur, (1.08, 1200, 560))])
        hud = score_hud(S)
        _finish(S, hud, sb)
    add(W_(65, 'and in front') - 0.25, d538, '538 in front of all the gods, it sinks', 89)

    # ------------------------------------------------------------------ p66 the score full; still no crown
    def d539(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b)
        i0 = len(sk.items)
        ch5_paint(sk, figs, -5, 1.0, 10)
        _pre(sk, i0)
        hx = info['x1'] + 330
        _, hob = ch5_god('horus', hx, H * 1.05, -1, 'stand', base=b)
        hof = lambda u: WL.fig_items(hob(), 22)
        ccx = (info['x0'] + hx) / 2
        tn = S.t(W_(66, 'still Set will'))
        S.cam = _cam([(0.0, (0.8, ccx + 60, 560)), (tn, (0.8, ccx + 60, 560)), (S.dur, (1.05, hx - 100, 600))])

        hud = score_hud(S, note=True)
        _finish(S, hud, hof)
    add(T.ps(66) - 0.25, d539, '539 found in the right again and again: still no crown', 90)

    # ------------------------------------------------------------------ p66 Thoth's suggestion
    def d540(S):
        sk = S.sk
        b = ch5_strip(sk, seed=91)
        _, thb = ch5_god('thoth', 900, 470, 1, 'point', base=b, hands=((0.34, 0.46), (-0.14, 0.47)))
        thp = _puppet(thb, 20, 'nod', 0.4, 1.6, 1.0)
        tf = S.t(W_(66, 'his father'))

        def arrow(u):
            if u < tf - 0.4:
                return []
            k = min(1.0, (u - tf + 0.4) / 0.5)
            x = 1140
            return [('s', _A([(x, b - 180), (x, b - 180 + 260 * k)]), 3.0, 0.9, 40),
                    ('s', _A([(x - 24, b - 180 + 260 * k - 30), (x, b - 180 + 260 * k), (x + 24, b - 180 + 260 * k - 30)]),
                     3.0, 0.9, 40)] if k > 0.2 else []
        S.cam = _cam([(0.0, (1.1, 960, 560)), (S.dur, (0.95, 960, 600))])
        hud = score_hud(S, caps=[('the one god nobody has asked', 1300, 300, 54, 'serif_i', 'mm',
                                  S.t(W_(66, 'the one god')))])
        _finish(S, hud, thp, arrow)
    add(W_(66, 'Then Thoth suggests') - 0.25, d540, "540 Thoth: write to the one god nobody has asked", 91)

    # ------------------------------------------------------------------ p67 Osiris answers from the Duat
    def duat(sk, b, pre, t0=0.1, dur=1.4):
        i0 = len(sk.items)
        ks = WL.kiosk(760, b, 460, 560, z=-4)
        osi = WL.mummy(720, ks['floor'], 500, 1, seated=True, crown='atef', z=10)
        ch5_paint(sk, [ks, osi], t0, dur, 10)
        if pre:
            _pre(sk, i0)
        return ks, osi

    def d541(S):
        sk = S.sk
        b = ch5_strip(sk, seed=92, umber=0.5)
        ks, osi = duat(sk, b, True)
        tb = S.t(W_(67, 'the barley'))
        rng = np.random.default_rng(4)
        sk.on(30)
        for k in range(9):
            x = 1180 + k * 70 + rng.uniform(-10, 10)
            h = rng.uniform(260, 360)
            t = tb - 0.2 + 0.08 * k
            st = smooth((x, b), (x + 6, b - h * 0.5), (x + 12, b - h))
            sk.items.append(('s', st, 2.2, 0.9, 30, t, 0.5))
            for j in range(5):
                yy = b - h + 20 + j * 18
                gr = ellpoly(x + 12 - j * 0.6 + (8 if j % 2 else -8), yy, 7, 13, 10)
                sk.items.append(('w', gr, tuple(OCHRE), 0.85, 30.1, t + 0.4, 0.3))
                sk.items.append(('s', _closed(gr), 1.2, 0.8, 30.2, t + 0.4, 0.2))
        tl = S.t(W_(67, 'Osiris answers'))
        lp = lambda u: ss(min(1.0, max(0.0, (u - tl - 0.4) / 2.2)))
        letter = lambda u: PR.dyn(PR.letter_fig(), 900 + 300 * lp(u), b - 300 - 520 * lp(u), 0.7, 1,
                                  -0.3 * lp(u), 40) if lp(u) < 0.98 else []
        S.cam = _cam([(0.0, (1.0, 900, 560)), (tb - 0.3, (1.0, 1000, 560)), (S.dur, (1.06, 1100, 560))])
        hud = ch5_hud('CB', caps=[('why is my son cheated?', 1400, 300, 54, 'serif_i', 'mm',
                                   S.t(W_(67, 'why is my')))])
        _finish(S, hud, letter)
    add(T.ps(67) - 0.25, d541, '541 Osiris answers from the land of the dead', 92)

    # ------------------------------------------------------------------ p67 Ra writes back, coldly
    def d542(S):
        sk = S.sk
        b = ch5_strip(sk, seed=93)
        H = 440
        rab = WL.rig(x=800, yb=b, H=H * 1.15, face=1, head='ra', seat='throne', z=10,
                     hands=((0.3, 0.6), (0.2, 0.56)))
        rcold = WL.rig(x=800, yb=b, H=H * 1.15, face=-1, head='ra', seat='throne', z=10,
                       hands=((0.3, 0.6), (0.2, 0.56)), head_tilt=-0.15)
        tc = S.t(W_(67, 'coldly'))
        raf = lambda u: WL.fig_items(rab() if u < tc else rcold(), 20)
        hf = np.array(rab()['hand_f'])
        lp = lambda u: ss(min(1.0, max(0.0, (u - 0.6) / 1.8)))
        letter = lambda u: PR.dyn(PR.letter_fig(), hf[0] + 40 + 900 * lp(u), hf[1] - 30 + 200 * lp(u) ** 2, 0.7, 1,
                                  0.1, 40) if lp(u) < 0.99 else []
        S.cam = drift(1.05, (960, 560), 1.12, (900, 560), S.dur)
        hud = ch5_hud('CB', caps=[('the grain would grow anyway', 1300, 300, 54, 'serif_i', 'mm',
                                   S.t(W_(67, 'the grain would')))])
        _finish(S, hud, raf, letter)
    add(W_(67, 'Ra writes back') - 0.25, d542, '542 Ra writes back, coldly', 93)

    # ------------------------------------------------------------------ p68 the fierce messengers
    def d543(S):
        sk = S.sk
        b = ch5_strip(sk, seed=92, umber=0.5)
        ks, osi = duat(sk, b, True)
        tm = S.t(W_(68, 'fierce messengers'))
        tu = S.t(W_(68, 'send them up'))
        rng = np.random.default_rng(9)
        crowd = []
        for k in range(9):
            x = 1180 + k * 88 + rng.uniform(-14, 14)
            H = rng.uniform(330, 400)
            crowd.append((x, H, tm - 0.2 + 0.12 * k))

        def mess(u):
            out_ = []
            for k, (x, H, t) in enumerate(crowd):
                if u < t:
                    continue
                dx = -40 * ss(min(1.0, max(0.0, (u - tu) / 1.0)))
                f = WL.eg_figure(x + dx, b, H, -1, 'human', pose='walk', wig=True, z=k)
                for P, g, r, tg in f['parts']:
                    out_.append(('k', _A(P), 0.92, 30 + k * 0.01))
            return out_
        S.cam = _cam([(0.0, (1.12, 860, 560)), (tm - 0.3, (1.0, 960, 560)), (S.dur, (0.96, 1080, 570))])
        hud = ch5_hud('CB', caps=[('shall I send them up?', 1400, 300, 54, 'serif_i', 'mm', tu - 0.2)])
        _finish(S, hud, mess)
    add(T.ps(68) - 0.25, d543, '543 the second letter: fierce messengers who fear no god', 94)

    # ------------------------------------------------------------------ p68 the silent hall; the court decides
    def d544(S):
        sk = S.sk
        b = ch5_strip(sk, -160, 3000, seed=55)
        H = 330
        figs, info = ch5_bench(120, H, base=b)
        i0 = len(sk.items)
        # Astra fix (Dec 23): the gods move as puppets, so the still copies are not painted under them (doubled figures)
        ch5_paint(sk, figs[:1] + figs[1 + len(info['builders']):], -5, 1.0, 10)
        _pre(sk, i0)
        tx = info['x1'] + 300
        _, thb = ch5_god('thoth', tx, H * 1.05, -1, 'offer', base=b, hands=((0.36, 0.7), (0.3, 0.66)))
        thf = lambda u: WL.fig_items(thb(), 22)
        hf = np.array(thb()['hand_f'])
        sheet = lambda u: [('f', _rect(hf[0] - 70, hf[1] - 70, hf[0] + 10, hf[1] + 30), 1.0, 30),
                           ('w', _rect(hf[0] - 70, hf[1] - 70, hf[0] + 10, hf[1] + 30), tuple(PAPYRUS), 0.9, 30),
                           ('s', _closed(_rect(hf[0] - 70, hf[1] - 70, hf[0] + 10, hf[1] + 30)), 1.8, 0.9, 30.5)]
        lean = [_puppet(bb, 20 + k * 0.0 + k, 'lean', 0.5 + 0.08 * k, 4.0, -0.9, 2.0 + 0.08 * k)
                for k, bb in enumerate(info['builders'])]
        ccx = (info['x0'] + tx) / 2
        td = S.t(W_(68, 'The court meets'))
        S.cam = _cam([(0.0, (0.8, ccx + 40, 560)), (td, (0.95, info['ra_x'] + 40, 560)),
                      (S.dur, (1.0, info['ra_x'] + 80, 560))])
        hud = score_hud(S, caps=[('come to rest in the end', 1500, 300, 50, 'serif_i', 'mm',
                                  S.t(W_(68, 'come to rest')))])
        _finish(S, hud, thf, sheet, *lean)
    add(W_(68, 'And remember') - 0.25, d544, '544 the silent hall: the court meets one last time', 95)

    return out


ROLESEAT = (196, 150, 100)

"""Pico, the toucan (Bola and Pico series, EGG!), in 3D. Matches films/egg/characters.js (Ch.pico):
2D px / 500 = metres. Navy egg body, cream bib, red under-tail, round head with a lime face band, huge
banana beak (lime base, orange middle, red tip; the lower half opens), three-feather crest.
Origin at his feet, he faces +X (2D faces right). Height to the head top 0.75 m (Bola's shell 0.44 m).

g = build(); set_pose(g, wingUp=0.6, crest=1, beakOpen=1); set_face(g, eyes='pop', brows='high')
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import bpy
from mathutils import Vector
from toon import (mat_toon, mat_bands, outline, ellipsoid, tube, loft, assign, hid, empty, child, base_mats, cute_eye, set_eye)

PAL = {'body': '#26336E', 'bodyDk': '#1A2452', 'bib': '#FFF3CF', 'face': '#C8F05A', 'leg': '#8796C4', 'beakA': '#9BE04A',
       'beakB': '#FF9A2E', 'beakC': '#E8472F', 'cheek': '#FF8FA0', 'under': '#E8472F', 'feather': '#4A5AA0'}
U = 1 / 500.0
BODY_C = Vector((0, 0, 196 * U))
HEAD_C = Vector((22 * U, 0, 318 * U))
BEAK_L = 190 * U
OL = 0.008


def build(name='PC_'):
    P = name
    col = bpy.data.collections.new('Pico'); bpy.context.scene.collection.children.link(col)
    M = base_mats(P)
    for k in ('body', 'bodyDk', 'bib', 'face', 'leg', 'under'):
        M[k] = mat_toon(P + k, PAL[k], rough=0.65 if k not in ('leg',) else 0.45, spec=0.3)
    L = BEAK_L
    M['beakU'] = mat_bands(P + 'beakU', [(0.0, PAL['beakA']), (0.29 * L, PAL['beakB']), (0.8 * L, PAL['beakC']), (1.05 * L, PAL['beakC'])])
    M['beakL'] = mat_bands(P + 'beakL', [(0.0, PAL['beakA']), (0.27 * L, PAL['beakB']), (0.74 * L, PAL['beakC']), (1.05 * L, PAL['beakC'])])
    root = empty(col, P + 'root'); g = {'root': root, 'col': col, 'M': M}
    body = empty(col, P + 'body', root, BODY_C); g['body'] = body
    bd = ellipsoid(P + 'torso', (0, 0, 0), (72 * U, 64 * U, 96 * U), seg=40, rings=20, coll=col); assign(bd, M['body']); outline(bd, OL); child(bd, body)
    bib = ellipsoid(P + 'bib', (46 * U, 0, 22 * U), (38 * U, 50 * U, 68 * U), seg=32, rings=16, coll=col); assign(bib, M['bib']); child(bib, body)
    und = ellipsoid(P + 'under', (40 * U, 0, -76 * U), (30 * U, 38 * U, 14 * U), seg=24, rings=12, coll=col); assign(und, M['under']); child(und, body)
    # tail feathers (behind, down)
    for i, (dy, m, w) in enumerate(((0, 'bodyDk', 1.0), (0, 'body', 0.75))):
        secs = [(Vector((-38 - 4 * i, 0, -40)) * U, 26 * U * w, 9 * U), (Vector((-66 - 2 * i, 0, -100)) * U, 24 * U * w, 7 * U),
                (Vector((-84 + 6 * i, 0, -150 + 8 * i)) * U, 18 * U * w, 5 * U)]
        tf = loft(f'{P}tail{i}', secs, seg=16, coll=col); assign(tf, M[m]); outline(tf, OL * 0.6); child(tf, body)
        tf.location = (-i * 4 * U, 0, 0)
    # legs + toes
    for s in (-1, 1):
        hip = Vector((10 * U, s * 22 * U, -80 * U)) + BODY_C
        knee = Vector((-6 * U, s * 24 * U, 44 * U)); foot = Vector((12 * U, s * 24 * U, 5 * U))
        lg = tube(f'{P}leg{s}', [hip, knee, foot], [6 * U, 5.5 * U, 5 * U], seg=10, coll=col); assign(lg, M['leg']); outline(lg, OL * 0.5); child(lg, root)
        for j, (a, l) in enumerate(((-0.35, 22), (0.0, 26), (0.35, 22), (math.pi, 14))):
            tp = foot + Vector((math.cos(a) * l, math.sin(a) * l * 0.8, -3)) * U
            to = tube(f'{P}toe{s}{j}', [foot, tp], [4 * U, 3 * U], seg=8, coll=col); assign(to, M['leg']); outline(to, OL * 0.4); child(to, root)
    # wings (one each side), on shoulder pivots for wingUp / flap
    g['wings'] = []
    for s in (-1, 1):
        pv = empty(col, f'{P}wingpv{s}', body, (-8 * U, s * 60 * U, 44 * U))
        secs = [(Vector((0, 0, 0)), 9 * U, 26 * U), (Vector((-12, 0, -50)) * U, 9 * U, 36 * U), (Vector((-30, 0, -100)) * U, 7 * U, 28 * U),
                (Vector((-42, 0, -132)) * U, 4 * U, 10 * U)]
        wg = loft(f'{P}wing{s}', secs, seg=16, coll=col); assign(wg, M['bodyDk']); outline(wg, OL * 0.6); child(wg, pv)
        for k, z in enumerate((-60, -88)):
            ln = tube(f'{P}wingline{s}{k}', [Vector((-26 + z * 0.12, s * 9.5, z)) * U, Vector((4 - z * 0.04, s * 9.5, z - 8)) * U], [1.6 * U] * 2, seg=6, coll=col)
            assign(ln, mat_toon(P + 'feather', PAL['feather'])); child(ln, pv)
        g['wings'].append((pv, s))
    # head
    head = empty(col, P + 'head', root, HEAD_C); g['head'] = head
    hd = ellipsoid(P + 'skull', (0, 0, 0), (58 * U, 54 * U, 56 * U), seg=40, rings=20, coll=col); assign(hd, M['body']); outline(hd, OL); child(hd, head)
    fp = ellipsoid(P + 'facepatch', (18 * U, 0, -2 * U), (46 * U, 57 * U, 36 * U), seg=36, rings=18, coll=col); assign(fp, M['face']); outline(fp, OL * 0.5); child(fp, head)
    th = ellipsoid(P + 'throat', (30 * U, 0, -38 * U), (36 * U, 40 * U, 26 * U), seg=28, rings=14, coll=col); assign(th, M['bib']); child(th, head)
    # neck: fills the gap between head and body
    nk = ellipsoid(P + 'neck', (14 * U, 0, 268 * U), (44 * U, 46 * U, 40 * U), seg=28, rings=14, coll=col); assign(nk, M['body']); child(nk, root)
    nb = ellipsoid(P + 'neckbib', (36 * U, 0, 268 * U), (30 * U, 36 * U, 36 * U), seg=24, rings=12, coll=col); assign(nb, M['bib']); child(nb, root)
    # crest (three feathers)
    g['crest'] = []
    for i in range(3):
        cp = empty(col, f'{P}crestpv{i}', head, ((-14 + i * 10) * U, 0, 50 * U))
        cf = tube(f'{P}crest{i}', [Vector((0, 0, 0)), Vector((0, 0, 1))], [5 * U, 3.2 * U], seg=10, coll=col); assign(cf, M['body']); outline(cf, OL * 0.45); child(cf, cp)
        g['crest'].append((cp, cf, i))
    # eyes inside the lime band
    g['eyes'] = []
    for s in (-1, 1):
        phi = math.radians(40) * s
        e = cute_eye(col, P, M, M['face'], head, (34 * U, s * 37 * U, 9 * U), 30 * U, s, rot=(0, 0, math.radians(90) + phi))
        g['eyes'].append(e)
    g['brows'] = []
    for s in (-1, 1):
        bp = empty(col, f'{P}browpv{s}', head, (38 * U, s * 40 * U, 44 * U)); bp.rotation_euler = (0, 0, math.radians(90) + math.radians(40) * s)
        br = tube(f'{P}brow{s}', [Vector((x * 14, 0, -4 * x * x)) * U for x in (-1, -0.5, 0, 0.5, 1)], [3 * U, 3.8 * U, 4 * U, 3.8 * U, 3 * U], seg=8, coll=col)
        assign(br, M['ink']); child(br, bp); g['brows'].append((bp, s))
    g['blush'] = []
    for s in (-1, 1):
        bl = ellipsoid(f'{P}blush{s}', (20 * U, s * 52 * U, -20 * U), (12 * U, 3 * U, 7 * U), seg=16, rings=8, coll=col)
        bl.rotation_euler = (0, 0, s * math.radians(70)); assign(bl, M['cheek']); child(bl, head); g['blush'].append(bl)
    # beak: upper and lower mandibles with oval sections, on a pivot at the base (local +X along the beak)
    bk = empty(col, P + 'beak', head, (40 * U, 0, -4 * U)); bk.rotation_euler = (0, 0.1, 0); g['beak'] = bk
    up = [(0.0, 9, 17, 24), (0.3, 13, 21, 20), (0.62, 10.8, 19.2, 15), (0.86, 3, 13, 9), (0.97, -6, 7, 4), (1.0, -9, 4, 2.5)]
    secs = [(Vector((t * L, 0, c * U)), hw * U, hh * U) for t, c, hh, hw in up]
    ub = loft(P + 'beakU', secs, seg=24, coll=col); assign(ub, M['beakU']); outline(ub, OL * 0.6); child(ub, bk)
    for s in (-1, 1):
        nh = ellipsoid(f'{P}nostril{s}', (18 * U, s * 14 * U, 22 * U), (3.5 * U, 1.5 * U, 2.5 * U), seg=8, rings=6, coll=col); assign(nh, M['ink']); child(nh, bk)
        sm = tube(f'{P}smile{s}', [Vector((-2, s * 20, -2)) * U, Vector((4, s * 22, -7)) * U, Vector((12, s * 20, -4)) * U], [2 * U] * 3, seg=6, coll=col)
        assign(sm, M['ink']); child(sm, bk)
    lj = empty(col, P + 'jaw', bk, (0, 0, -6 * U)); g['jaw'] = lj
    low = [(0.0, -8, 8, 18), (0.25, -11.5, 8.5, 15), (0.6, -11.3, 4.7, 10), (0.86, -8.5, 2.5, 5), (0.95, -4, 1.2, 2.5)]
    secs = [(Vector((t * L, 0, c * U)), hw * U, hh * U) for t, c, hh, hw in low]
    lb = loft(P + 'beakL', secs, seg=20, coll=col); assign(lb, M['beakL']); outline(lb, OL * 0.5); child(lb, lj)
    inner = ellipsoid(P + 'beakin', (0.3 * L, 0, -4 * U), (0.28 * L, 12 * U, 5 * U), seg=20, rings=10, coll=col); assign(inner, M['mouth']); child(inner, lj)
    g['beakin'] = inner
    set_pose(g); set_face(g)
    return g


def set_pose(g, wingUp=0.0, crest=0.2, beakOpen=0.0, headRot=0.0, flap=0.0):
    for pv, s in g['wings']:
        pv.rotation_euler = (-s * (wingUp * 1.6 + flap * 0.5), 0, 0)
    for cp, cf, i in g['crest']:
        a = math.radians(-50 + i * 16) * (1 - crest) + math.radians(-28 + i * 14) * crest
        Lc = (26 + 10 * crest + i * 3) * U
        cp.rotation_euler = (0, a, 0)
        cf.scale = (1, 1, Lc)
    g['jaw'].rotation_euler = (0, max(0.0, min(1.0, beakOpen)) * 0.42, 0)
    hid(g['beakin'], beakOpen < 0.05)
    g['head'].rotation_euler = (0, headRot, 0)


def set_face(g, eyes='normal', brows='none', lid=1.0, look=(0.0, 0.0), flush=0.0, mouth='smile'):
    for e in g['eyes']:
        set_eye(e, eyes, lid, look)
    for bp, s in g['brows']:
        for c in bp.children:
            hid(c, brows in ('none', None))
        lift = {'neutral': 0.0, 'up': 8, 'high': 16, 'sad': 2}.get(brows, 0) * U
        bp.location.z = 44 * U + lift
        bp.rotation_euler.y = s * (0.3 if brows == 'sad' else 0.0)
    for bl in g['blush']:
        bl.scale = (1 + 0.6 * flush,) * 3

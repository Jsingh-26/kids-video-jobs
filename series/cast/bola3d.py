"""Bola, the armadillo (Bola and Pico series, EGG!), in 3D. Matches films/egg/characters.js (Ch.bola):
2D px / 500 = metres. Shell = a perfect ball, radius 0.22 m (the carved stone ball is the same size).
Origin at the ground under the shell's centre, he faces +X (2D faces right).

g = build(); set_pose(g, head=1, legs=1, tail=1, dome=0, roll=0); set_face(g, eyes='wide', mouth='o', earsUp=1)
head/legs/tail 0..1 come out of the shell; all 0 = the tucked ball. dome 0..1 relaxes the ball into a
standing dome. roll turns the shell bands (radians, about the side-to-side axis).
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import bpy
from mathutils import Vector, Matrix
from toon import (mat_toon, outline, ellipsoid, tube, assign, hid, empty, child, base_mats, cute_eye, set_eye, smile_curve)

PAL = {'shell': '#DC7A40', 'shellLt': '#F29D63', 'band': '#A9501F', 'face': '#F6CDA0', 'cap': '#DC7A40', 'ear': '#E9905A',
       'earIn': '#FF9FAE', 'nose': '#FF8FA6', 'leg': '#C9693A', 'claw': '#5A2E1A', 'belly': '#FBE3C2', 'cheek': '#FF8FA0'}
U = 1 / 500.0
R = 110 * U            # 0.22 m
LL = 40 * U            # leg length
OL = 0.008


def build(name='BL_'):
    P = name
    col = bpy.data.collections.new('Bola'); bpy.context.scene.collection.children.link(col)
    M = base_mats(P)
    M.update({k: mat_toon(P + k, v, rough=0.6 if k != 'nose' else 0.3, spec=0.3) for k, v in PAL.items() if k not in ('cheek',)})
    M['shell'] = mat_toon(P + 'shellmat', PAL['shell'], rough=0.42, spec=0.5, coat=0.25, sss=0.0)
    root = empty(col, P + 'root'); g = {'root': root, 'col': col, 'M': M}
    body = empty(col, P + 'body', root, (0, 0, LL + R)); g['body'] = body       # shell centre
    # shell + bands (the bands sit on a child that rolls)
    shell = empty(col, P + 'shellgrp', body); g['shell'] = shell
    sh = ellipsoid(P + 'shell', (0, 0, 0), (R, R, R), seg=56, rings=28, coll=col); assign(sh, M['shell']); outline(sh, OL); child(sh, shell)
    roll = empty(col, P + 'roll', shell); g['roll'] = roll
    for i, x in enumerate((-42, -14, 14, 42, -86, 86)):
        x = x * U; rr = math.sqrt(R * R - x * x) * 1.004
        n = 64
        pts = [Vector((x, rr * math.cos(2 * math.pi * k / n), rr * math.sin(2 * math.pi * k / n))) for k in range(n + 1)]
        b = tube(f'{P}band{i}', pts, [0.0042 if i < 4 else 0.0036] * (n + 1), seg=8, coll=col, caps=False); assign(b, M['band']); child(b, roll)
    # belly (shows when the shell relaxes into a dome)
    bel = ellipsoid(P + 'belly', (0.03, 0, -R * 0.72), (R * 0.72, R * 0.7, R * 0.3), coll=col); assign(bel, M['belly']); outline(bel, OL * 0.8); child(bel, body)
    g['belly'] = bel
    # legs
    g['legs'] = []
    for i, (lx, ly) in enumerate(((0.44, -0.46), (0.44, 0.46), (-0.44, -0.46), (-0.44, 0.46))):
        piv = empty(col, f'{P}legpiv{i}', body, (lx * R, ly * R, -R * 0.78))
        lg = tube(f'{P}leg{i}', [Vector((0, 0, 0.02)), Vector((0, 0, -LL - R * 0.22 + 0.016))], [15 * U, 13 * U], seg=14, coll=col)
        assign(lg, M['leg']); outline(lg, OL * 0.8); child(lg, piv)
        ft = ellipsoid(f'{P}foot{i}', (0.012, 0, -LL - R * 0.22 + 0.012), (20 * U, 15 * U, 10 * U), seg=20, rings=10, coll=col)
        assign(ft, M['leg']); outline(ft, OL * 0.7); child(ft, piv)
        for c in (-1, 0, 1):
            cw = ellipsoid(f'{P}claw{i}{c}', (0.046, c * 0.014, -LL - R * 0.22 + 0.006), (5 * U, 3.6 * U, 3.4 * U), seg=10, rings=6, coll=col)
            assign(cw, M['claw']); child(cw, piv)
        g['legs'].append(piv)
    # tail
    tpiv = empty(col, P + 'tailpiv', body, (-R * 0.86, 0, -R * 0.45)); g['tail'] = tpiv
    tl = tube(P + 'tail', [Vector((0.02, 0, 0.02)), Vector((-0.05, 0, -0.025)), Vector((-0.1, 0, -0.06))], [8 * U, 5.5 * U, 3 * U], seg=12, coll=col)
    assign(tl, M['leg']); outline(tl, OL * 0.6); child(tl, tpiv)
    # head (faces +X), slides out of the shell's front rim
    head = empty(col, P + 'head', body); g['head'] = head
    hd = ellipsoid(P + 'skull', (0, 0, 0), (0.118, 0.122, 0.118), seg=40, rings=20, coll=col); assign(hd, M['face']); outline(hd, OL); child(hd, head)
    cap = ellipsoid(P + 'cap', (-0.05, 0, 0.07), (0.112, 0.128, 0.064), seg=36, rings=18, coll=col); assign(cap, M['cap']); outline(cap, OL * 0.8); child(cap, head)
    # snout + nose
    a = 0.14; x0, z0, L = 0.085, -0.03, 0.15
    tipv = Vector((x0 + math.cos(a) * L, 0, z0 - math.sin(a) * L))
    sn = tube(P + 'snout', [Vector((x0 - 0.03, 0, z0 + 0.004)), Vector((x0 + 0.06, 0, z0 - 0.008)), tipv], [0.042, 0.032, 0.026], seg=20, coll=col)
    assign(sn, M['face']); outline(sn, OL * 0.8); child(sn, head)
    ns = ellipsoid(P + 'nose', tipv + Vector((0.012, 0, 0)), (0.026, 0.036, 0.032), seg=20, rings=10, coll=col); assign(ns, M['nose']); outline(ns, OL * 0.7); child(ns, head)
    for s in (-1, 1):
        nh = ellipsoid(f'{P}nostril{s}', tipv + Vector((0.036, s * 0.012, 0.002)), (0.004, 0.005, 0.007), seg=10, rings=6, coll=col); assign(nh, M['ink']); child(nh, head)
    # ears (big, pink inside), on pivots for earsUp
    g['ears'] = []
    for s in (-1, 1):
        pv = empty(col, f'{P}earpv{s}', head, (-0.03, s * 0.06, 0.09))
        ea = ellipsoid(f'{P}ear{s}', (0, 0, 0.075), (0.026, 0.052, 0.098), seg=24, rings=12, coll=col); assign(ea, M['ear']); outline(ea, OL * 0.7); child(ea, pv)
        ei = ellipsoid(f'{P}earin{s}', (0.014, 0, 0.078), (0.016, 0.033, 0.074), seg=20, rings=10, coll=col); assign(ei, M['earIn']); child(ei, pv)
        g['ears'].append((pv, s))
    # eyes: big, on the front-sides so profile and three-quarter both read
    g['eyes'] = []
    for s in (-1, 1):
        phi = math.radians(32) * s
        loc = (0.088, s * 0.056, 0.022)
        e = cute_eye(col, P, M, M['face'], head, loc, 0.056, s, rot=(0, 0, math.radians(90) + phi))
        g['eyes'].append(e)
    # brows
    g['brows'] = []
    for s in (-1, 1):
        bp = empty(col, f'{P}browpv{s}', head, (0.098, s * 0.062, 0.095)); bp.rotation_euler = (0, 0, math.radians(90) + math.radians(32) * s)
        br = tube(f'{P}brow{s}', [Vector((x * 0.03, 0, -0.008 * x * x)) for x in (-1, -0.5, 0, 0.5, 1)], [0.006, 0.0075, 0.008, 0.0075, 0.006], seg=8, coll=col)
        assign(br, M['ink']); child(br, bp); g['brows'].append((bp, s))
    # blush
    g['blush'] = []
    for s in (-1, 1):
        bl = ellipsoid(f'{P}blush{s}', (0.07, s * 0.09, -0.045), (0.028, 0.008, 0.018), seg=16, rings=8, coll=col)
        bl.rotation_euler = (0, 0, s * math.radians(55)); assign(bl, M['cheek']); child(bl, head); g['blush'].append(bl)
    # mouths (under the snout, facing +X)
    mg = empty(col, P + 'mouthpv', head, (0.104, 0, -0.07)); mg.rotation_euler = (0, 0, math.radians(90))
    g['mouths'] = {'smile': [smile_curve(P + 'm_smile', col, M, (0, -0.004, 0), 0.026, 0.008, 0.0042)]}
    og = empty(col, P + 'm_ogrp', mg, (0, -0.002, -0.006))
    od = ellipsoid(P + 'm_o', (0, 0, 0), (0.016, 0.006, 0.019), seg=20, rings=10, coll=col); assign(od, M['mouth']); outline(od, OL * 0.4); child(od, og)
    ot = ellipsoid(P + 'm_ot', (0, -0.004, -0.009), (0.01, 0.003, 0.006), seg=12, rings=6, coll=col); assign(ot, M['tongue']); child(ot, og)
    g['mouths']['o'] = [od, ot]; g['ogrp'] = og
    for o in g['mouths']['smile']:
        child(o, mg)
    set_pose(g); set_face(g)
    return g


def set_pose(g, head=1.0, legs=1.0, tail=1.0, dome=0.0, roll=0.0, stand=None, headRot=0.0):
    k = max(0.0, min(1.0, head))
    stand = legs if stand is None else stand
    rx, rz = 1 + 0.16 * dome, 1 - 0.14 * dome
    lift = LL * stand * (1 - 0.3 * dome)
    g['body'].location = (0, 0, lift + R * rz)
    g['shell'].scale = (rx, 1 + 0.08 * dome, rz)
    g['roll'].rotation_euler = (0, roll, 0)
    hid_tree(g['belly'], dome < 0.2)
    g['belly'].scale = (1, 1, max(0.3, dome))
    hx = R * rx * (0.3 + (0.92 - 0.3) * k) + 0.06 * k
    hz = -R * rz * (0.2 - 0.12 * k) + 0.016
    g['head'].location = (hx, 0, hz)
    g['head'].scale = (max(k, 0.001),) * 3
    g['head'].rotation_euler = (0, headRot, 0)
    hid_tree(g['head'], k < 0.05)
    for piv in g['legs']:
        piv.scale = (1, 1, max(0.05, min(1.0, legs)))
        hid_tree(piv, legs < 0.05)
    g['tail'].scale = (max(tail, 0.001),) * 3
    hid_tree(g['tail'], tail < 0.05)


def hid_tree(o, h):
    for c in [o] + list(o.children_recursive):
        if c.type == 'MESH':
            hid(c, h)


def set_face(g, eyes='normal', mouth='smile', brows='none', earsUp=0.0, lid=1.0, look=(0.0, 0.0), flush=0.0):
    if g['head'].scale[0] < 0.05:
        return
    for e in g['eyes']:
        set_eye(e, eyes, lid, look)
    for bp, s in g['brows']:
        hid_tree(bp, brows in ('none', None))
        lift = {'neutral': 0.0, 'up': 0.016, 'high': 0.03, 'sad': 0.004}.get(brows, 0.0)
        bp.location.z = 0.095 + lift
        bp.rotation_euler.y = s * (0.3 if brows == 'sad' else 0.0)
    for pv, s in g['ears']:
        pv.rotation_euler = (s * (0.32 - 0.24 * earsUp), -0.25 + 0.15 * earsUp, 0)
        pv.scale = (1, 1, 1 + 0.2 * earsUp)
    for bl in g['blush']:
        bl.scale = (1 + 0.5 * flush,) * 3
    m = {'oo': 'o', 'bigsmile': 'o', 'giggle': 'o', 'teeth': 'smile', 'grin': 'smile'}.get(mouth, mouth)
    for objs in g['mouths'].values():
        for o in objs:
            hid(o, True)
    for o in g['mouths'].get(m, g['mouths']['smile']):
        hid(o, False)
    g['ogrp'].scale = ((1.5 if mouth == 'oo' else 1.0),) * 3

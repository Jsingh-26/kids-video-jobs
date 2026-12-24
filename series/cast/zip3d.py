"""Zip, the baby meerkat (Giffy series, BOO!), in 3D. Matches films/boo/characters.js (Ch.zip):
2D px / 500 = metres, the same scale as Giffy. Standing height 0.40 m (Giffy 2.02 m).
Origin at her feet, she faces -Y (the camera), like the 2D front view.

g = build(); set_pose(g, 'stand'); set_face(g, eyes='wide', mouth='o', brows='up', earsUp=1)
Poses: stand, up, cover, giggle, salute, wave, shade, hug. Eyes: normal, wide, pop, happy, closed, wink.
Mouths: smile (the meerkat "w"), o, O, open, puff. Cute only: no teeth, brows never down.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import bpy
from mathutils import Vector
from toon import (mat_toon, mat_grad, outline, ellipsoid, tube, assign, hid, empty, child, base_mats, INK)

PAL = {'fur': '#E8C48A', 'furDark': '#D2A86A', 'cream': '#FBEBD0', 'patch': '#4A3426', 'cheek': '#FF8FA0',
       'nose': '#2A1A12', 'stripe': '#6B4A32', 'arc': '#FFF3DC'}
U = 1 / 500.0                      # 2D px -> metres
HEAD_Z = 148 * U
BODY_Z = 72 * U
OL = 0.006                         # ink hull width at her size (Giffy uses 0.016 at five times the height)

PAWS = {   # 2D pawFor() targets (x, -y) in px, plus how far in front of the chest (m)
    'stand': ((-17, 92), (17, 92), 0.1), 'up': ((-64, 178), (64, 178), 0.02), 'cover': ((-18, 150), (18, 150), 0.115),
    'giggle': ((-9, 118), (9, 118), 0.11), 'salute': ((-18, 96), (52, 168), 0.08), 'wave': ((-18, 96), (66, 176), 0.04),
    'shade': ((-12, 170), (24, 96), 0.10), 'hug': ((-30, 112), (30, 112), 0.10),
}


def build(name='ZP_'):
    P = name
    col = bpy.data.collections.new('Zip'); bpy.context.scene.collection.children.link(col)
    M = base_mats(P)
    M.update({
        'fur': mat_toon(P + 'fur', PAL['fur'], rough=0.7, spec=0.25),
        'furDark': mat_toon(P + 'furDark', PAL['furDark'], rough=0.7, spec=0.25),
        'headfur': mat_grad(P + 'headfur', PAL['fur'], PAL['furDark'], 0.05, 0.072, rough=0.7),
        'cream': mat_toon(P + 'cream', PAL['cream'], rough=0.75, spec=0.2),
        'patch': mat_toon(P + 'patch', PAL['patch'], rough=0.5, spec=0.3),
        'nose': mat_toon(P + 'nose', PAL['nose'], rough=0.15, coat=0.8, sss=0),
        'stripe': mat_toon(P + 'stripe', PAL['stripe'], rough=0.7),
        'arc': mat_toon(P + 'arc', PAL['arc'], rough=0.6, emit=0.2),
    })
    root = empty(col, P + 'root')
    g = {'root': root, 'col': col, 'M': M}
    # body bean + tummy
    body = empty(col, P + 'body', root, (0, 0, BODY_Z)); g['body'] = body
    b = ellipsoid(P + 'torso', (0, 0, 0), (46 * U, 40 * U, 62 * U), coll=col); assign(b, M['fur']); outline(b, OL); child(b, body)
    t = ellipsoid(P + 'tummy', (0, -24 * U, -8 * U), (30 * U, 20 * U, 44 * U), coll=col); assign(t, M['cream']); child(t, body)
    # legs and feet (the 2D legs are short stubs under the bean)
    for s in (-1, 1):
        lg = tube(f'{P}leg{s}', [Vector((s * 20 * U, 0, 32 * U)), Vector((s * 21 * U, -2 * U, 10 * U))], [9 * U, 8.5 * U], seg=14, coll=col)
        assign(lg, M['fur']); outline(lg, OL * 0.8); child(lg, root)
        ft = ellipsoid(f'{P}foot{s}', (s * 22 * U, -8 * U, 7 * U), (15 * U, 19 * U, 8 * U), seg=24, rings=12, coll=col)
        assign(ft, M['furDark']); outline(ft, OL * 0.8); child(ft, root)
    # tail: propped behind her, tip curled up, four stripes and a dark tip
    tp = [Vector(v) * U for v in ((18, 16, 30), (40, 44, 15), (62, 62, 12), (80, 72, 22), (88, 74, 40))]
    tl = tube(P + 'tail', tp, [10 * U, 8.5 * U, 7.5 * U, 6.8 * U, 6.2 * U], seg=14, coll=col); assign(tl, M['fur']); outline(tl, OL * 0.7); child(tl, root)
    for i in range(1, 5):
        k = i / 5.0; a = min(len(tp) - 2, int(k * (len(tp) - 1))); r = k * (len(tp) - 1) - a
        p = tp[a].lerp(tp[a + 1], r)
        st = ellipsoid(f'{P}stripe{i}', (0, 0, 0), ((9.2 - i * 0.6) * U,) * 3, seg=16, rings=8, coll=col)
        st.scale = (1, 1, 0.42); st.location = p; assign(st, M['stripe']); child(st, root)
        d = (tp[a + 1] - tp[a]).normalized(); st.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    tip = ellipsoid(P + 'tailtip', tp[-1], (7 * U,) * 3, seg=16, rings=8, coll=col); assign(tip, M['patch']); outline(tip, OL * 0.6); child(tip, root)
    # arms: shoulder -> paw, rebuilt by set_pose
    g['arms'] = []
    for s in (-1, 1):
        sh = empty(col, f'{P}shoulder{s}', body, (s * 38 * U, -10 * U, 28 * U))
        arm = tube(f'{P}arm{s}', [Vector((0, 0, 0)), Vector((0, 0, 1))], [7.5 * U, 7 * U], seg=12, coll=col)
        assign(arm, M['fur']); outline(arm, OL * 0.7); child(arm, sh)
        paw = ellipsoid(f'{P}paw{s}', (0, 0, 0), (10 * U, 9 * U, 9 * U), seg=18, rings=10, coll=col)
        assign(paw, M['fur']); outline(paw, OL * 0.7); child(paw, root)
        g['arms'].append((sh, arm, paw, s))
    # head
    head = empty(col, P + 'head', root, (0, 0, HEAD_Z)); g['head'] = head
    hd = ellipsoid(P + 'skull', (0, 0, 0), (57 * U, 47 * U, 50 * U), seg=40, rings=20, coll=col); assign(hd, M['headfur']); outline(hd, OL); child(hd, head)
    mk = ellipsoid(P + 'mask', (0, -24 * U, -15 * U), (42 * U, 30 * U, 32 * U), seg=32, rings=16, coll=col); assign(mk, M['cream']); child(mk, head)
    # three-hair tuft
    for dx, a in ((-6, -0.45), (0, 0), (6, 0.45)):
        pts = [Vector((dx, 0, 44)) * U, Vector((dx + math.sin(a) * 9, 0, 56)) * U, Vector((dx + math.sin(a) * 18, 0, 64)) * U]
        tf = tube(f'{P}tuft{dx}', pts, [2.2 * U, 2 * U, 1.6 * U], seg=8, coll=col); assign(tf, M['ink']); child(tf, head)
    # ears (small, round, dark, low on the sides)
    g['ears'] = []
    for s in (-1, 1):
        e = ellipsoid(f'{P}ear{s}', (0, 0, 0), (7 * U, 11 * U, 10.5 * U), seg=20, rings=10, coll=col); assign(e, M['patch']); outline(e, OL * 0.7)
        child(e, head); g['ears'].append((e, s))
    # eye patches + eyes
    g['eyes'] = []
    for s in (-1, 1):
        pv = empty(col, f'{P}eyepv{s}', head, (s * 22 * U, -41 * U, 4 * U)); pv.rotation_euler = (0, s * 0.35, s * -0.42)
        pt = ellipsoid(f'{P}eyepatch{s}', (0, 0, -1.5 * U), (18 * U, 6 * U, 23 * U), seg=24, rings=12, coll=col); assign(pt, M['patch']); child(pt, pv)
        dark = ellipsoid(f'{P}eyedark{s}', (0, -4.5 * U, 0), (11.5 * U, 3.5 * U, 14.5 * U), seg=24, rings=12, coll=col); assign(dark, M['pupil']); child(dark, pv)
        g1 = ellipsoid(f'{P}eyeg1{s}', (-3.6 * U, -7.4 * U, 5 * U), (4.6 * U, 1.4 * U, 4.6 * U), seg=12, rings=6, coll=col); assign(g1, M['glint']); child(g1, pv)
        g2 = ellipsoid(f'{P}eyeg2{s}', (3.8 * U, -7.4 * U, -4.6 * U), (2.1 * U, 1 * U, 2.1 * U), seg=10, rings=6, coll=col); assign(g2, M['glint']); child(g2, pv)
        wpv = empty(col, f'{P}eyewide{s}', pv)
        wh = ellipsoid(f'{P}eyewhite{s}', (0, -4 * U, 0), (15 * U, 5 * U, 18 * U), seg=24, rings=12, coll=col); assign(wh, M['white']); outline(wh, OL * 0.5); child(wh, wpv)
        pu = ellipsoid(f'{P}eyepupil{s}', (0, -8.6 * U, 0), (8 * U, 1.4 * U, 9 * U), seg=16, rings=8, coll=col); assign(pu, M['pupil']); child(pu, wpv)
        pg = ellipsoid(f'{P}eyepg{s}', (-2.8 * U, -9.8 * U, 3.6 * U), (2.8 * U, 0.8 * U, 2.8 * U), seg=10, rings=6, coll=col); assign(pg, M['glint']); child(pg, wpv)
        arcs = {}
        for k, sg in (('closed', -1), ('happy', 1)):
            pts = [Vector((x * 12, -6, sg * 5.5 * math.cos(x * 1.4) - sg * 1.5)) * U for x in [i / 6 - 1 for i in range(13)]]
            a = tube(f'{P}eye{k}{s}', pts, [2.3 * U] * 13, seg=8, coll=col); assign(a, M['arc']); child(a, pv); arcs[k] = a
        g['eyes'].append({'pv': pv, 'normal': (dark, g1, g2), 'wpv': wpv, 'wide': (wh, pu, pg), 'arcs': arcs, 's': s})
    # brows (only 'up' exists)
    g['brows'] = []
    for s in (-1, 1):
        br = tube(f'{P}brow{s}', [Vector((s * 12, -40, 38)) * U, Vector((s * 22, -38, 40)) * U, Vector((s * 31, -33, 34)) * U], [1.8 * U] * 3, seg=8, coll=col)
        assign(br, M['ink']); child(br, head); g['brows'].append(br)
    # blush
    g['blush'] = []
    for s in (-1, 1):
        bl = ellipsoid(f'{P}blush{s}', (s * 37 * U, -38 * U, -18 * U), (11 * U, 3 * U, 7 * U), seg=16, rings=8, coll=col)
        bl.rotation_euler = (0, 0, s * -0.55); assign(bl, M['cheek']); child(bl, head); g['blush'].append(bl)
    # nose + mouths
    nz = -14 * U; ny = -53 * U
    ns = ellipsoid(P + 'nose', (0, ny, nz), (7.5 * U, 4.5 * U, 5.5 * U), seg=20, rings=10, coll=col); assign(ns, M['nose']); child(ns, head)
    nh = ellipsoid(P + 'nosehi', (-2.5 * U, ny - 4 * U, nz + 2 * U), (2 * U, 0.8 * U, 1.6 * U), seg=8, rings=6, coll=col); assign(nh, M['glint']); child(nh, head)
    my = -24 * U
    mouths = {}
    philtrum = tube(P + 'philtrum', [Vector((0, -53.5, -19)) * U, Vector((0, -53, -24)) * U], [1.5 * U] * 2, seg=6, coll=col)
    wpts = [Vector((x, -53 + 0.1 * abs(x), z)) * U for x, z in ((-12, -22), (-9, -26), (-6, -28), (-3, -26.5), (0, -24), (3, -26.5), (6, -28), (9, -26), (12, -22))]
    w = tube(P + 'm_smile', wpts, [1.8 * U] * len(wpts), seg=8, coll=col)
    for o in (philtrum, w):
        assign(o, M['ink']); child(o, head)
    mouths['smile'] = [philtrum, w]
    og = empty(col, P + 'm_ogrp', head, (0, -51 * U, my - 6 * U))
    od = ellipsoid(P + 'm_o', (0, 0, 0), (8 * U, 3 * U, 10 * U), seg=20, rings=10, coll=col); assign(od, M['mouth']); outline(od, OL * 0.5); child(od, og)
    ot = ellipsoid(P + 'm_ot', (0, -1.8 * U, -5 * U), (5 * U, 1.5 * U, 3 * U), seg=12, rings=6, coll=col); assign(ot, M['tongue']); child(ot, og)
    mouths['o'] = [od, ot]
    pf = tube(P + 'm_puff', [Vector((-5, -52, -22)) * U, Vector((0, -52.5, -19)) * U, Vector((5, -52, -22)) * U], [1.8 * U] * 3, seg=8, coll=col)
    assign(pf, M['ink']); child(pf, head); mouths['puff'] = [pf]
    g['puffs'] = []
    for s in (-1, 1):
        pc = ellipsoid(f'{P}puff{s}', (s * 44 * U, -30 * U, -22 * U), (20 * U, 18 * U, 17 * U), seg=20, rings=10, coll=col); assign(pc, M['cream']); outline(pc, OL * 0.6); child(pc, head)
        g['puffs'].append(pc)
    g['mouths'] = mouths; g['ogrp'] = og
    set_pose(g, 'stand'); set_face(g)
    return g


def set_pose(g, pose='stand', head_tilt=0.0):
    """Arms are posed in the root's own space, so they move with her wherever the root goes."""
    from mathutils import Matrix
    a, b, fwd = PAWS.get(pose, PAWS['stand'])
    bpy.context.view_layer.update()
    inv = g['root'].matrix_world.inverted()
    for (sh, arm, paw, s), p in zip(g['arms'], (a, b)):
        tgt = Vector((p[0] * U, -fwd, p[1] * U))
        paw.location = tgt
        base = inv @ sh.matrix_world.translation
        d = tgt - base
        arm.parent = g['root']; arm.matrix_parent_inverse = Matrix()
        arm.matrix_basis = Matrix.Translation(base) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))
    g['head'].rotation_euler = (0, head_tilt, 0)


def set_face(g, eyes='normal', mouth='smile', brows='none', earsUp=0.0, blush=0.0, look=(0.0, 0.0)):
    for e in g['eyes']:
        m = eyes
        if m == 'wink':
            m = 'closed' if e['s'] > 0 else 'normal'
        if m not in ('normal', 'wide', 'pop', 'happy', 'closed'):
            m = 'wide'                                   # no spiral eyes, ever
        for o in e['normal']:
            hid(o, m != 'normal')
        for o in e['wide']:
            hid(o, m not in ('wide', 'pop'))
        k = 1.5 if m == 'pop' else 1.1
        e['wpv'].scale = (k, 1, k)
        e['wide'][1].scale = (0.69 if m == 'pop' else 1, 1, 0.69 if m == 'pop' else 1)
        for kk, o in e['arcs'].items():
            hid(o, m != kk)
        lx, ly = look
        for o in (e['wide'][1], e['wide'][2]):
            o.location.x = (-2.8 * U if o is e['wide'][2] else 0) + lx * 4 * U
            o.location.z = (3.6 * U if o is e['wide'][2] else 0) + ly * 5 * U
    for br in g['brows']:
        hid(br, brows != 'up')
    for e, s in g['ears']:
        e.location = (s * (54 - 8 * earsUp) * U, 4 * U, (-4 + 34 * earsUp) * U)
        e.rotation_euler = (0, 0, s * (0.25 + 0.2 * earsUp))
    for bl in g['blush']:
        k = 1 + 0.35 * blush
        bl.scale = (k, 1, k)
    m = {'grin': 'smile', 'teeth': 'smile', 'scary': 'o', 'giggle': 'o', 'open': 'o', 'O': 'o'}.get(mouth, mouth)
    for objs in g['mouths'].values():
        for o in objs:
            hid(o, True)
    for o in g['mouths'].get(m, g['mouths']['smile']):
        hid(o, False)
    sc = {'O': 1.4, 'open': 1.1, 'giggle': 1.0}.get(mouth, 0.85)
    g['ogrp'].scale = (sc * (1.3 if mouth in ('open', 'giggle') else 1), 1, sc)
    for pc in g['puffs']:
        hid(pc, m != 'puff')

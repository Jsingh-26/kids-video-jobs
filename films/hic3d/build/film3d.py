"""HIC! in 3D: build the whole scene and pose it for any time t (seconds, 2D clock).
apply(F, t) sets Giffy, props, sky, sun and the camera. Overlays ("Glow Films", "Subscribe for more")
are added after the render (overlay.py)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
from common import hexcol
import giffy, savanna, logo3d, story
from giffy import mat_toon, ellipsoid, tube, outline, assign, _obj, hid
from story import Y, B, seg, ss, eo, ei, lerp, pulse, inR, GR, F2

FPS = 60
NFRAMES = 3240

# ---------------- cameras (plan section 2): T(x, z), H, D, az, el ----------------
CAMS = {
    'C1': (0.033, 1.422, 1.477, 6.0, 6, 2), 'C2': (-0.040, 0.940, 3.072, 8.0, 6, 6), 'C3': (-0.087, 0.902, 2.400, 8.0, 6, 5),
    'C4': (0.200, 1.160, 2.704, 8.0, 14, 6), 'C5': (0.120, 0.700, 3.657, 8.0, 0, 15), 'C5b': (-0.016, 1.380, 1.670, 6.5, 0, 10),
    'C6b': (-0.460, 0.760, 2.400, 8.0, 0, 5), 'C7': (-0.140, 0.980, 3.339, 8.0, 0, 6), 'C8': (0.120, 1.220, 4.042, 9.0, -4, 3),
    'C8b': (0.200, 1.160, 3.657, 9.0, -4, 3), 'C9': (-8.0, 0.10, 3.840, 12.0, 0, 0),
}


def camlerp(a, b, k):
    A, Bc = CAMS[a] if isinstance(a, str) else a, CAMS[b] if isinstance(b, str) else b
    return tuple(lerp(x, y, k) for x, y in zip(A, Bc))


def cam_at(t):
    if t >= Y['logo']:
        return CAMS['C9']
    if t < B(1, 3):
        return CAMS['C1']
    if t < Y['land']:
        return camlerp('C1', 'C2', ss(seg(t, B(1, 3), Y['land'])))
    if t < Y['climb1'][0]:
        return CAMS['C2']
    if t < Y['pop1']:
        return camlerp('C2', 'C3', ss(seg(t, Y['climb1'][0], Y['pop1'] - 0.05)))
    if t < B(5):
        return CAMS['C3']
    if t < B(9):
        return CAMS['C4']
    if t < B(14):
        if Y['show'] - 0.08 <= t < Y['check']:
            return camlerp('C5', 'C5b', eo(seg(t, Y['show'] - 0.08, Y['show'] + 0.08)))
        if Y['check'] <= t < Y['check'] + 0.3:
            return camlerp('C5b', 'C5', ss(seg(t, Y['check'], Y['check'] + 0.2)))
        return CAMS['C5']
    if t < Y['turn']:
        return CAMS['C3']
    if t < Y['down5'][1]:
        return camlerp('C3', 'C6b', ss(seg(t, Y['turn'], Y['down5'][1])))
    if t < B(20):
        return CAMS['C7']
    return camlerp('C8', 'C8b', ss(seg(t, B(24), B(26))))


def shake_px(t):
    a = 26 * pulse(t, Y['pop6'], 0.12) + 14 * pulse(t, Y['clonk'], 0.15) + 16 * pulse(t, Y['crash'], 0.15)
    a += sum(6 * pulse(t, tp + 0.04, 0.1) for tp in Y['trip'])
    return math.sin(t * 91) * a, math.cos(t * 77) * a


def place_cam(cam, c, t):
    tx, tz, H, D, az, el = c
    az, el = math.radians(az), math.radians(el)
    T = Vector((tx, 0, tz))
    pos = T + D * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    sx, sy = shake_px(t)
    m = 0.002 * H / 3.84
    q = (T - pos).to_track_quat('-Z', 'Y')
    right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
    cam.location = pos + right * (sx * m) - up * (sy * m)
    cam.rotation_euler = q.to_euler()
    cam.data.lens = 36.0 * D / H
    return az, el


# ---------------- props ----------------
def leaf_obj(name, coll, length):
    bm = bmesh.new()
    pts = []
    for i in range(33):
        a = 2 * math.pi * i / 32
        x = 0.5 + 0.5 * math.cos(a); y = 0.5 * math.sin(a) * (0.55 + 0.45 * math.sin(math.pi * x)) * 0.9
        pts.append((x, y))
    top = [bm.verts.new((x * length, 0.004, y * length * 0.6)) for x, y in pts[:-1]]
    bot = [bm.verts.new((x * length, -0.004, y * length * 0.6)) for x, y in pts[:-1]]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    n = len(top)
    for i in range(n):
        bm.faces.new((top[i], top[(i + 1) % n], bot[(i + 1) % n], bot[i]))
    o = _obj(name, bm, smooth=False, coll=coll)
    assign(o, mat_toon('P_leaf', '#7CC64A', rough=0.6, sss=0)); outline(o, 0.008)
    st = tube(name + '_stem', [Vector((-0.12 * length, 0, 0)), Vector((0.02 * length, 0, 0))], [0.012, 0.012], seg=8, coll=coll)
    assign(st, mat_toon('P_stem', '#5E9A36', sss=0)); outline(st, 0.005); st.parent = o
    vn = tube(name + '_vein', [Vector((0.03 * length, -0.007, 0)), Vector((0.95 * length, -0.007, 0))], [0.006, 0.003], seg=6, coll=coll)
    assign(vn, mat_toon('P_vein', '#4E8A2E', sss=0)); vn.parent = o
    return o


def unit_tube(name, coll, r0, r1, mat, ink=0.006):
    o = tube(name, [Vector((0, 0, 0)), Vector((0, 0, 0.5)), Vector((0, 0, 1))], [r0, (r0 + r1) / 2, r1], seg=10, coll=coll)
    assign(o, mat)
    if ink:
        outline(o, ink)
    return o


def aim_tube(o, a, b):
    d = b - a
    q = d.to_track_quat('Z', 'Y')
    o.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(d.length, 1e-4), 1))


def star_obj(name, coll, mat, r=0.05):
    bm = bmesh.new()
    vs = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        vs.append((rr * math.cos(a), rr * math.sin(a)))
    top = [bm.verts.new((x, -0.01, y)) for x, y in vs]
    bot = [bm.verts.new((x, 0.01, y)) for x, y in vs]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(10):
        bm.faces.new((top[i], top[(i + 1) % 10], bot[(i + 1) % 10], bot[i]))
    o = _obj(name, bm, smooth=False, coll=coll)
    assign(o, mat); outline(o, 0.006)
    return o


def torus_obj(name, coll, mat, R=1.0, r=0.2):
    bm = bmesh.new()
    nu, nv = 40, 12
    vv = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        row = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        vv.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vv[i][j], vv[(i + 1) % nu][j], vv[(i + 1) % nu][(j + 1) % nv], vv[i][(j + 1) % nv]))
    o = _obj(name, bm, coll=coll)
    assign(o, mat)
    return o


def show(o, on):
    hid(o, not on)
    for c in o.children_recursive:
        hid(c, not on)


class Film:
    pass


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -0.35
    F = Film()
    F.sc = sc
    F.S = savanna.build(sc)
    F.g = giffy.build()
    F.L = logo3d.build(sc)
    F.L['root'].location = (-8.872, 0, 0.0)
    F.L['root'].scale = (0.344, 0.344, 0.344)
    col = bpy.data.collections.new('Props'); sc.collection.children.link(col)
    F.col = col
    # reflection head (a second copy of his head, lying face up just under the water)
    F.R = giffy.build_head(col, F.g['M'], 'RF_')
    # puddle basin: cut the ground, a shallow bowl, and a grass lid for after the splash
    S = F.S
    # the ground gets an elliptical hole under the puddle (a ring of faces from the hole to the rim)
    gr = bpy.data.objects['S_ground']
    bm = bmesh.new()
    n = 96
    P0 = savanna.PUDDLE
    inner = [bm.verts.new((P0.x + savanna.PUD_R[0] * math.cos(2 * math.pi * i / n), P0.y + savanna.PUD_R[1] * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    mid = [bm.verts.new((P0.x + 1.6 * math.cos(2 * math.pi * i / n), P0.y + 1.6 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    outer = [bm.verts.new((40 * math.cos(2 * math.pi * i / n), 40 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((inner[i], mid[i], mid[j], inner[j]))
        bm.faces.new((mid[i], outer[i], outer[j], mid[j]))
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new('S_ground_holed'); bm.to_mesh(me); bm.free()
    old = gr.data; mats = list(old.materials)
    gr.data = me
    for m in mats:
        me.materials.append(m)
    F.ground_hole = me; F.ground_full = old
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=16, radius=1.0)
    for v in [v for v in bm.verts if v.co.z > 0.001]:
        bm.verts.remove(v)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(savanna.PUDDLE) @ Matrix.Diagonal((savanna.PUD_R[0], savanna.PUD_R[1], 0.06, 1)), verts=bm.verts)
    F.basin = _obj('P_basin', bm, coll=col)
    assign(F.basin, mat_toon('P_basinmat', '#5FB4DA', rough=0.6, sss=0))
    # water: glossy and half see-through so the reflection head shows
    wm = bpy.data.materials.new('P_water'); wm.use_nodes = True
    nt = wm.node_tree; N, Lk = nt.nodes, nt.links
    p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = hexcol('#9AD8F5'); p.inputs['Roughness'].default_value = 0.05
    p.inputs['Coat Weight'].default_value = 1.0
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    mx.inputs['Fac'].default_value = 0.4
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try:
            setattr(wm, attr, val)
        except Exception:
            pass
    Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(p.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    pd = S['puddle']
    pd.data.materials[0] = wm
    pd.location.z = 0.0
    F.puddle = pd
    lid = ellipsoid('P_grasslid', savanna.PUDDLE + Vector((0, 0, 0.0)), (savanna.PUD_R[0] * 1.02, savanna.PUD_R[1] * 1.02, 0.002), seg=48, rings=6, coll=col)
    assign(lid, S['M']['grass']); F.lid = lid
    # leaves and twig
    F.leafA = leaf_obj('P_leafA', col, 0.40)
    F.leafB = leaf_obj('P_leafB', col, 0.26)
    F.leafLump = leaf_obj('P_leafLump', col, 0.12)
    F.twig = unit_tube('P_twig', col, 0.012, 0.008, S['M']['bark'], 0.004)
    # rings, burst lines, stars, puffs, droplets, ripples, sparks
    white = mat_toon('P_white', '#FFFFFF', emit=0.6, sss=0)
    ink = giffy.mat_outline()
    F.rings = []
    for i in range(3):
        r = torus_obj(f'P_ring{i}', col, white, 1.0, 0.22)
        outline(r, 0.03)
        F.rings.append(r)
    inkm = F.g['M']['ink']
    F.burst = [unit_tube(f'P_burst{i}', col, 0.016, 0.016, inkm, 0) for i in range(7)]
    starm = mat_toon('P_star', '#FFE04A', emit=1.0, sss=0)
    F.stars = [star_obj(f'P_star{i}', col, starm, 0.06) for i in range(3)]
    F.puffs = []
    for i in range(4):
        b = ellipsoid(f'P_puff{i}', (0, 0, 0), (1, 1, 1), seg=20, rings=10, coll=col)
        assign(b, white); outline(b, 0.006); F.puffs.append(b)
    dropm = mat_toon('P_drop', '#7CCBF0', rough=0.1, coat=1, sss=0)
    F.drops = []
    for i in range(9):
        d = ellipsoid(f'P_drop{i}', (0, 0, 0), (0.035, 0.035, 0.045), seg=16, rings=8, coll=col)
        assign(d, dropm); outline(d, 0.005); F.drops.append(d)
    F.ripple = torus_obj('P_ripple', col, white, 1.0, 0.04)
    F.dripring = torus_obj('P_dripring', col, white, 1.0, 0.04)
    spm = mat_toon('P_spark', '#FFF3B0', emit=2.0, sss=0)
    F.sparks = [unit_tube(f'P_spark{i}', col, 0.022, 0.022, spm, 0) for i in range(8)]
    F.speed = [unit_tube(f'P_speed{i}', col, 0.008, 0.008, white, 0.004) for i in range(8)]
    # stage hills for the logo card (a flat far horizon at X -8)
    for i, (x, sx, sz) in enumerate(((-9.5, 1.6, 0.25), (-7.6, 1.4, 0.3), (-6.0, 1.5, 0.18))):
        h = ellipsoid(f'S_stagehill{i}', (x, 6.0, -0.02), (sx, 0.6, sz), seg=40, rings=12, coll=col)
        assign(h, S['M']['hill']); outline(h, 0.01)
    cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM'))
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0
    cam.data.clip_start = 0.05; cam.data.clip_end = 400
    sc.collection.objects.link(cam); sc.camera = cam
    F.cam = cam
    F.leafB_home = None
    F.gobjs = list(F.g['col'].all_objects)            # fixed lists: never iterate a live collection while hiding
    F.rfobjs = [o for o in col.all_objects if o.name.startswith('RF_')]
    F.L['objs'] = list(F.L['col'].objects)
    bpy.context.view_layer.update()
    # leaf B hangs where his lips meet it at the reach pose (f288)
    apply(F, 288 / 60)
    F.leafB_home = mouth_point(F) + Vector((0.0, 0, 0))
    return F


# ---------------- Giffy at time t ----------------
LEAN_TOUCH_CACHE = {}


def char_matrix(o, jx=0.0, jy=0.0):
    """World matrix of the character frame (origin = ground point, rotated and scaled like the 2D ctx)."""
    X = (o['x'] + jx - 540) / 500
    Z = (GR - (o['y'] + jy)) / 500
    return Matrix.Translation((X, 0, Z)) @ Matrix.Diagonal((o.get('sx', 1), 1, o.get('sy', 1), 1)) @ Matrix.Rotation(o.get('rot', 0), 4, 'Y')


def neck_world(o, M):
    """Neck path: NPTS world points + per-point radius factors, and the head roll (2D rule)."""
    pts = story.neck_line(o)
    W = [M @ Vector((p[0] / 500, p[2], -p[1] / 500)) for p in pts]
    # arc length resample
    L = [0.0]
    for i in range(1, len(W)):
        L.append(L[-1] + (W[i] - W[i - 1]).length)
    n = giffy.NPTS
    out, rad = [], []
    j = 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        f = 0 if L[j + 1] == L[j] else (s - L[j]) / (L[j + 1] - L[j])
        f = max(0.0, min(1.0, f))
        out.append(W[j].lerp(W[j + 1], f))
        u = lerp(pts[j][3], pts[j + 1][3], f)
        lp = pts[j][4] or pts[j + 1][4]
        rad.append(story.width_at(u, o, loop=lp))
    a, b = pts[-1], pts[-4]
    ang = math.atan2(a[1] - b[1], a[0] - b[0]) + math.pi / 2
    roll = ang * 0.35 + o.get('headRot', 0) * 0.5 + o.get('rot', 0)
    return out, rad, roll


def head_right_edge(o, M):
    pts, rad, roll = neck_world(o, M)
    tip = pts[-1]
    up = Vector((math.sin(roll), 0, math.cos(roll)))
    c = tip + up * 0.25
    return c.x + 0.3 * math.cos(roll) + 0.1 * abs(math.sin(roll))


def mouth_point(F):
    bpy.context.view_layer.update()
    return F.g['ogrp'].matrix_world.translation.copy()


def head_axes(F):
    m = F.g['head'].matrix_world.to_3x3().normalized()
    return m @ Vector((1, 0, 0)), m @ Vector((0, -1, 0)), m @ Vector((0, 0, 1))


def apply(F, t):
    g, S = F.g, F.S
    o = story.giffy(t)
    c = cam_at(t)
    az, el = place_cam(F.cam, c, t)
    # ---- the bonk: the lean is solved so his temple touches the trunk at the peak of each hit
    if o.get('hit3', 0) > 0:
        key = round(o['neckSquash'], 3)
        lo, hi = 0.2, 1.2
        M0 = char_matrix(o)
        for _ in range(18):
            mid = (lo + hi) / 2
            if head_right_edge(dict(o, lean=mid, headRot=0.1 + 0.3 * o['hit3']), M0) < 0.662:
                lo = mid
            else:
                hi = mid
        o['lean'] = 0.2 + (lo - 0.2) * o['hit3']
    sh = o.get('shake', 0)
    jx = math.sin(t * 97) * sh
    jy = math.cos(t * 83) * sh * 0.6 - o.get('bob3', 0)
    Mc = char_matrix(o, jx, jy)
    Mc0 = char_matrix(o)
    Mbody = Mc @ Matrix.Translation((0, 0, 0.464))
    lift = (GR - o['y']) / 500
    feet = []
    for lg, hf, hip, mark in g['legs']:
        z = lift
        if inR(t, Y['pomp'], Y['pomp'] + 0.3) and mark[0] < 0:     # the POMP buck lifts the hind hooves only
            z += -mark[0] * -math.sin(o['rot']) * 1.4
        feet.append(Vector(((o['x'] - 540) / 500 + mark[0], mark[1], max(0.0, z))))
    giffy.pose_body(g, Mbody, feet, bb=o.get('bellyBump', 0), rb=o.get('rumpBump', 0), tail_up=o.get('tailUp', 0))
    pts, rad, roll = neck_world(o, Mc)
    giffy.set_neck(g, pts, rad)
    yaw = math.radians(az) + o.get('yaw3', 0) if t < Y['logo'] else 0
    pitch = 0.7 * math.radians(el) + o.get('pitch3', 0)
    joint = pts[-1] + Vector((0, 0, -o.get('headDrop', 0)))
    hs = giffy.HEAD_SCALE * math.sqrt(o.get('sy', 1))
    giffy.place_head(g, joint, roll=roll, yaw=yaw, pitch=pitch, scale=hs)
    # visibility: all of Giffy on (or off while he is up in the sky / on the logo card)
    hidden = o.get('hidden', False)
    logo = t >= Y['logo']
    for ob in F.gobjs:
        hid(ob, hidden or (logo and not _is_head(g, ob)))
    face = dict(eyes=o.get('eyes', 'normal'), lid=o.get('lid', 1), look=(o.get('look', 0), o.get('lookY', 0)), cross=o.get('cross', 0),
                brows=o.get('brows', 'neutral'), mouth=o.get('mouth', 'smile'), mouthK=o.get('mouthK'), cheeks=o.get('cheeks', 0),
                earsUp=o.get('earsUp', 0), flush=o.get('flush', 0), lump=o.get('lump', 0), earFold=o.get('earFold', 0))
    if face['eyes'] == 'narrow':
        face['eyes'] = 'normal'; face['lid'] = min(face['lid'], 0.6)
    if face['eyes'] == 'normal' and face['lid'] < 0.6 and t < Y['snore']:
        face['lid'] = 0.6
    if logo:
        lt = t - Y['logo']
        face = dict(eyes='happy' if 1.7 < lt < 1.9 else 'normal', mouth='grin', brows='up')
    if not hidden:
        giffy.set_face(g, **face)
    # ---- world
    sunset = 1.0 if Y['night'] <= t < Y['sunUp'] + 4 * F2 else 0.0
    sp = sun_at(t)
    if sp is None:
        savanna.set_sky(S, sunset=sunset, sun_pos=None, t=t)
    else:
        savanna.set_sky(S, sunset=sunset, sun_pos=sp['pos'], sun_face=sp['face'], sun_rot=sp.get('rot', 0), sun_squash=sp.get('squash', 0), t=t)
    tree_hit = sum(pulse(t, tp + 0.04, 0.15) for tp in Y['trip'])
    S['trunk'].location.x = math.sin(t * 60) * 0.014 * tree_hit
    pc = S['pillow']
    if Y['moon'][0] <= t < Y['logo']:
        k = eo(seg(t, *Y['moon']))
        show(pc, True)
        pc.location = (lerp(-1.37, 0.03, k), 0.38, 1.07)
        q = 0.06 * math.sin(t * 2)
        pc.scale = (0.285 * (1 + q * 0.5), 0.225, 0.22 * (1 - q))
    else:
        show(pc, False)
    # ---- logo card
    if logo:
        lt = t - Y['logo']
        logo3d.set_logo(F.L, lt)
        bpy.context.view_layer.update()
        A = F.L['anchor'].matrix_world.translation
        kf = seg(lt, 0.42, 0.72)
        bk = logo3d._back(kf) if kf > 0 else 0
        g['head'].matrix_world = Matrix.Translation(A) @ Matrix.Rotation(-0.15 * (1 - kf), 4, 'Y') @ Matrix.Diagonal((0.38 * bk + 1e-4,) * 3 + (1,))
        for ob in F.gobjs:
            if _is_head(g, ob) and kf <= 0:
                hid(ob, True)
    else:
        logo3d.show(F.L, False)
    props(F, t, o)
    return o


def _is_head(g, ob):
    p = ob
    while p is not None:
        if p == g['head']:
            return True
        p = p.parent
    return False


def sun_at(t):
    day = savanna.SUN_DAY
    if t < Y['clonk']:
        return dict(pos=tuple(day), face='sleepy')
    if t < Y['night']:
        k = seg(t, Y['clonk'], Y['night'])
        return dict(pos=(day.x + 0.36 * k, day.y, day.z - 3.85 * k * k), face='ow', squash=0.35 * (1 - k), rot=k * 4)
    if t < Y['sunUp']:
        return None
    k = seg(t, Y['sunUp'], Y['sunUp'] + 4 * F2)
    z = lerp(0.61 - 0.75, 0.61, eo(k)) + 0.08 * math.sin(math.pi * seg(t, Y['sunUp'] + 4 * F2, Y['sunUp'] + 0.4))
    return dict(pos=(0.66, 2.5, z), face='peek' if t < Y['eyeCam'] else 'sleepy', squash=-0.1 * pulse(t, Y['sunUp'] + 4 * F2, 0.2))


def props(F, t, o):
    g, S = F.g, F.S
    bpy.context.view_layer.update()
    M = mouth_point(F)
    right, fwd, up = head_axes(F)
    hs = g['head'].matrix_world.to_scale().x / giffy.HEAD_SCALE
    # leaf A: in his lips (munch), slurped in on the gulp
    la = F.leafA
    if t < Y['gulp'] + 0.18 and t < Y['logo']:
        show(la, True)
        k = seg(t, Y['gulp'], Y['gulp'] + 0.18)
        wag = -0.15 + 0.12 * math.sin(t * 16) if t < Y['gulp'] else -0.15
        sc = (1 - k) * 1.0
        base = M + fwd * 0.03 + right * (0.02 - 0.1 * k)
        R = Matrix((right, fwd, up)).transposed().to_4x4() @ Matrix.Rotation(wag, 4, 'Y')
        la.matrix_world = Matrix.Translation(base) @ R @ Matrix.Diagonal((sc + 1e-4,) * 3 + (1,))
    else:
        show(la, False)
    # the leaf lump riding down the neck (green leaf glimpsed on the camera side)
    ll = F.leafLump
    if o.get('leafLump') is not None:
        show(ll, True)
        pts = [bp.co for bp in g['spline'].bezier_points]
        p, T = giffy.bez_eval(pts, o['leafLump'])
        r = giffy.NECK_R0 + (giffy.NECK_R1 - giffy.NECK_R0) * o['leafLump']
        q = T.to_track_quat('X', 'Z')
        ll.matrix_world = Matrix.Translation(p + Vector((0, -(r + 0.07), 0))) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'X')
        ll.matrix_world = Matrix.Translation(p + Vector((0.0, -(r + 0.06), 0))) @ Matrix.Rotation(-1.3, 4, 'Y')
    else:
        show(ll, False)
    # leaf B: hangs on its twig, then in his lips, then HUC sends it flying
    lb = F.leafB
    fork = savanna.TREE + Vector((0.0, 0.0, 1.75))
    home = F.leafB_home or Vector((0.52, -0.18, 1.47))
    if t >= Y['logo']:
        show(lb, False); show(F.twig, False)
    elif t < Y['reach'] + 0.3:
        show(lb, True); show(F.twig, True)
        lb.matrix_world = Matrix.Translation(home + Vector((0.13, 0, 0.0))) @ Matrix.Rotation(math.pi / 2 + 0.25 * math.sin(t * 2.0) * 0.1, 4, 'Y')
        aim_tube(F.twig, fork, home + Vector((0.13, 0, 0.13 * 0.9)))
    else:
        show(F.twig, True)
        k = seg(t, Y['reach'] + 0.3, Y['reach'] + 0.4)
        tip = (home + Vector((0.13, 0, 0.12))).lerp(Vector((0.52, -0.18, 1.90)), eo(k)) + Vector((0, 0, 0.03 * math.sin((t - Y['reach'] - 0.4) * 20) * math.exp(-(t - Y['reach']) * 4)))
        aim_tube(F.twig, fork, tip)
        R = Matrix((right, fwd, up)).transposed().to_4x4()
        if t < Y['pop2']:
            show(lb, True)
            lb.matrix_world = Matrix.Translation(M + fwd * 0.03) @ R @ Matrix.Rotation(-0.2, 4, 'Y')
        elif t < Y['pop2'] + 0.9:
            show(lb, True)
            k = seg(t, Y['pop2'], Y['pop2'] + 0.9)
            p0 = F.leaf_launch if hasattr(F, 'leaf_launch') and t > Y['pop2'] + 1e-3 else M
            if t <= Y['pop2'] + 1e-3 or not hasattr(F, 'leaf_launch'):
                F.leaf_launch = M.copy()
                p0 = M
            p = p0 + Vector((0.84 * k, -0.45 - p0.y if False else 0, 1.4 * k - 0.6 * k * k))
            lb.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(-0.2 + k * 9, 4, 'Y')
        else:
            show(lb, False)
    # ---- the puddle and the reflection head
    pd_on = t < Y['crash'] and t < Y['logo']
    for ob in (F.puddle, F.basin):
        show(ob, pd_on)
    gro = bpy.data.objects['S_ground']
    want = F.ground_hole if pd_on else F.ground_full
    if gro.data != want:
        gro.data = want
    show(F.lid, False)
    R_ = F.R
    refl = pd_on and Y['peek'] <= t < Y['rocket'] and o.get('bendK', 0) >= 0.6
    for ob in F.rfobjs:
        hid(ob, not refl)
    if refl:
        drip = t >= Y['check'] + 0.15
        wob = 1 + 0.35 * ss(seg(t, Y['check'] + 0.15, Y['take'])) + 0.06 * math.sin(t * 22) if drip else 1.0
        if drip:
            rf = dict(eyes='normal', mouth='blep', cheeks=2.2, earsUp=1, cross=1, brows='up')
        else:
            rf = dict(eyes=o.get('eyes', 'normal'), lid=max(0.6, o.get('lid', 1)), mouth=o.get('mouth', 'smile'), brows=o.get('brows', 'neutral'),
                      look=(o.get('look', 0), -o.get('lookY', 0)), cheeks=o.get('cheeks', 0), earsUp=o.get('earsUp', 0), cross=o.get('cross', 0))
        if rf['eyes'] == 'narrow':
            rf['eyes'] = 'normal'
        giffy.set_face(R_, **rf)
        P = savanna.PUDDLE
        sc = 0.48 * wob * (1 + 0.05 * math.sin(t * 17))
        R_['head'].matrix_world = (Matrix.Translation(P + Vector((0, 0.06, -0.045))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X')
                                   @ Matrix.Diagonal((sc, sc * 0.6, sc, 1)) @ Matrix.Translation((0, 0, -0.36)))
        R_['head'].matrix_world = (Matrix.Translation(P + Vector((0, 0, -0.05))) @ Matrix.Diagonal((1, 1, 0.12, 1)) @ Matrix.Rotation(math.pi, 4, 'Z')
                                   @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Diagonal((sc, sc, sc, 1)) @ Matrix.Translation((0, -0.0, -0.36)))
    # ripples
    show(F.ripple, inR(t, Y['rocket'], Y['crash']) and pd_on)
    if inR(t, Y['rocket'], Y['crash']):
        k = seg(t, Y['rocket'] + 0.2, Y['crash'] - 0.3)
        F.ripple.matrix_world = Matrix.Translation(savanna.PUDDLE + Vector((0, 0, 0.004))) @ Matrix.Diagonal((0.06 + 0.2 * k, 0.05 + 0.24 * k, 0.05, 1))
        show(F.ripple, k < 1)
    show(F.dripring, inR(t, Y['check'] + 0.15, Y['take'] + 0.3) and pd_on)
    if inR(t, Y['check'] + 0.15, Y['take'] + 0.3):
        k = seg(t, Y['check'] + 0.15, Y['take'] + 0.3)
        F.dripring.matrix_world = Matrix.Translation(savanna.PUDDLE + Vector((0.12, -0.02, 0.004))) @ Matrix.Diagonal((0.04 + 0.24 * k, 0.03 + 0.2 * k, 0.05, 1))
    # droplets at the crash
    for i, d in enumerate(F.drops):
        on = inR(t, Y['crash'], Y['crash'] + 0.4)
        show(d, on)
        if on:
            k = seg(t, Y['crash'], Y['crash'] + 0.4)
            a = math.pi * (0.1 + 0.8 * i / 8)
            sp = 0.6 + 0.5 * ((i * 37) % 7) / 6
            d.location = savanna.PUDDLE + Vector((math.cos(a) * (0.12 + 0.75 * k * sp), -0.08 * math.sin(i * 1.7), math.sin(a) * (0.05 + 1.3 * k * sp) - 2.6 * k * k + 0.03))
            d.scale = ((1.2 - 0.6 * k),) * 3
    # rings from his mouth to the sun
    sun_hit = savanna.SUN_DAY + Vector((-0.08, -0.25, -0.08))
    for i, r in enumerate(F.rings):
        k = seg(t, Y['pop6'] + i * 2 * F2, Y['pop6'] + i * 2 * F2 + 5 * F2)
        on = inR(t, Y['pop6'], Y['clonk'] + 0.15) and k > 0 and not (k >= 1 and t > Y['clonk'])
        show(r, on)
        if on:
            if not hasattr(F, 'ring_from') or t < Y['pop6'] + 1 / 60:
                F.ring_from = M.copy()
            p = F.ring_from.lerp(sun_hit, eo(k))
            rr = 0.12 + 0.14 * k
            d = sun_hit - F.ring_from
            q = d.to_track_quat('Z', 'Y')
            r.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((rr, rr * 0.9, rr, 1))
    # sparks at the clonk
    for i, s in enumerate(F.sparks):
        on = inR(t, Y['clonk'], Y['clonk'] + 0.2)
        show(s, on)
        if on:
            k = seg(t, Y['clonk'], Y['clonk'] + 0.2)
            a = i * math.pi / 4
            cc = Vector(S['sun'].location)
            d = Vector((math.cos(a), -0.3, math.sin(a)))
            aim_tube(s, cc + d * (0.35 + 0.1 * k), cc + d * (0.55 + 0.25 * k))
    # burst lines at every hiccup (in the camera plane, around the mouth)
    cq = F.cam.matrix_world.to_3x3()
    cr, cu = cq @ Vector((1, 0, 0)), cq @ Vector((0, 1, 0))
    active = None
    for tp in [Y['pop1'], Y['pop2'], *Y['trip'], Y['pop4'], Y['pop4b'], Y['pop6']]:
        if inR(t, tp, tp + 0.2):
            active = tp
    for i, b in enumerate(F.burst):
        show(b, active is not None and not o.get('hidden'))
        if active is not None:
            k = seg(t, active, active + 0.2)
            big = 2 if active == Y['pop6'] else 1
            a = -0.3 + i * 0.6 + math.pi * 0.0
            d = cr * math.cos(a) - cu * math.sin(a)
            s = hs * 0.7
            aim_tube(b, M + d * (0.24 + 0.14 * k) * big * s, M + d * (0.36 + 0.2 * k) * big * s)
    # bonk stars
    on = None
    for tp in Y['trip']:
        if inR(t, tp + 0.04, tp + 0.3):
            on = seg(t, tp + 0.04, tp + 0.3)
    hc = g['face'].matrix_world.translation
    for i, s in enumerate(F.stars):
        show(s, on is not None)
        if on is not None:
            a = -1.2 + i * 1.2
            s.matrix_world = Matrix.Translation(Vector((0.66, -0.12, hc.z + 0.05)) + Vector((math.cos(a) * 0.12, 0, -math.sin(a) * 0.12)) * (0.5 + on)) @ Matrix.Rotation(on * 3, 4, 'Y')
    # puffs from his bottom
    rump = g['body'].matrix_world @ Vector((-0.27, 0, 0.04))
    active = None
    for tp in [Y['pomp']] + [p for i, p in enumerate(Y['pings']) if i % 2 == 1]:
        if inR(t, tp, tp + 0.3):
            active = tp
    for i, b in enumerate(F.puffs):
        show(b, active is not None)
        if active is not None:
            k = seg(t, active, active + 0.3)
            b.location = rump + Vector((-0.08 - 0.16 * k - i * 0.036, 0, -0.04 + (i - 1.5) * 0.052))
            r = 0.044 + 0.056 * k
            b.scale = (r, r, r * 0.85)
    # speed lines in the fastest ping-pong
    for i, s in enumerate(F.speed):
        on = bool(o.get('speed'))
        show(s, on)
        if on:
            pts = [bp.co for bp in g['spline'].bezier_points]
            uu = 0.25 + 0.15 * (i // 2)
            p, T = giffy.bez_eval(pts, uu)
            side = 1 if i % 2 else -1
            n = Vector((T.z, 0, -T.x)) * side
            aim_tube(s, p + n * 0.17 - T * 0.06, p + n * 0.17 + T * 0.06)

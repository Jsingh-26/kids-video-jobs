"""Giffy, the cute baby giraffe, in 3D (Blender 5.x, bpy).

World: Z up, ground z = 0. Giffy's body faces +X (screen right from a -Y camera); his head turns to
the camera (-Y). Parts:
  - body group under GF_body (rigid; bob, lean and squash by its transform), legs planted at the ground
  - neck: a tube mesh deformed by a Bezier path (Curve modifier, stretch + radius), so set_neck()
    can bend, knot, fold and bump it every frame; spots and mane ride on the tube
  - head group under GF_head (rigid; placed on the neck tip each frame), with swappable face parts
Everything gets an inverted-hull outline (ink #22150F) like the 2D film.
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion, Euler
from common import hexcol, link

P = {
    'hide': '#FFD35A', 'hideDark': '#F2B93E', 'belly': '#FFEDB0', 'spot': '#F58A2E', 'spotRim': '#D96A1E',
    'mane': '#C2512C', 'knob': '#9E2F1F', 'hoof': '#9E2F1F', 'earIn': '#F7963A', 'muzzle': '#FFE7A3',
    'cheek': '#FF8FA0', 'ink': '#22150F', 'mouth': '#8E2A22', 'tongue': '#FF7F8F', 'white': '#FFFFFF',
}

# ---------------- sizes (metres) ----------------
# Sizes follow the 3D plan (2D px / 500 = metres; root = the ground point under his body centre).
BODY_C = Vector((0.0, 0.0, 0.464))     # body centre at rest (root local)
BODY_R = (0.28, 0.19, 0.176)           # body semi-axes
# legs: (hip x, hip y) and the hoof mark (x, y) in root local
LEGS = [((0.146, -0.10), (0.180, -0.10)), ((0.146, 0.10), (0.112, 0.10)),
        ((-0.130, -0.10), (-0.096, -0.10)), ((-0.130, 0.10), (-0.164, 0.10))]
HIP_Z = 0.38
LEG_R = 0.045
NECK_BASE = Vector((0.144, 0.0, 0.524))  # shoulder (root local)
NECK_L = 0.78                          # rest length
NECK_R0, NECK_R1 = 0.120, 0.088        # radius at base / at top
NPTS = 64                              # Bezier points along the neck path
HEAD_R = 0.40                          # head is built at this size, then scaled by HEAD_SCALE
HEAD_SCALE = 0.71
OUTLINE = 0.016
MANE_SIDE = 1.0



def hid(o, h):
    """Hide/unhide for render only, and only when it changes (no viewport toggles: they rebuild the depsgraph)."""
    h = bool(h)
    if o.hide_render != h:
        o.hide_render = h

# ---------------- materials ----------------
def _p(m):
    m.use_nodes = True
    return m.node_tree, m.node_tree.nodes['Principled BSDF']


def mat_toon(name, col, rough=0.55, sss=0.06, spec=0.35, coat=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    nt, p = _p(m)
    p.inputs['Base Color'].default_value = hexcol(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['Subsurface Weight'].default_value = sss
    p.inputs['Subsurface Radius'].default_value = (0.8, 0.4, 0.25)
    p.inputs['Subsurface Scale'].default_value = 0.03
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = 0.05
    if emit:
        p.inputs['Emission Color'].default_value = hexcol(col)
        p.inputs['Emission Strength'].default_value = emit
    return m


def mat_spots(name, coord='Object', scale=4.2, uv_scale=(1.0, 1.0), belly=None, z0=0.0, z1=0.0):
    """Yellow hide with orange giraffe spots (Voronoi cells, each with a darker rim)."""
    m = bpy.data.materials.new(name)
    nt, p = _p(m)
    p.inputs['Roughness'].default_value = 0.6
    p.inputs['Specular IOR Level'].default_value = 0.3
    p.inputs['Subsurface Weight'].default_value = 0.06
    p.inputs['Subsurface Radius'].default_value = (0.8, 0.4, 0.25)
    p.inputs['Subsurface Scale'].default_value = 0.03
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    vor = N.new('ShaderNodeTexVoronoi')
    vor.feature = 'F1'
    vor.inputs['Scale'].default_value = scale
    vor.inputs['Randomness'].default_value = 0.85
    if coord == 'UV':
        vor.voronoi_dimensions = '2D'
        mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (uv_scale[0], uv_scale[1], 1)
        L.new(tc.outputs['UV'], mp.inputs['Vector'])
        L.new(mp.outputs['Vector'], vor.inputs['Vector'])
    else:
        L.new(tc.outputs['Object'], vor.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = hexcol(P['spot'])
    cr.elements[1].position = 0.27; cr.elements[1].color = hexcol(P['spotRim'])
    e = cr.elements.new(0.31); e.color = hexcol(P['hide'])
    L.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    col = ramp.outputs['Color']
    if belly:
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1
        L.new(sep.outputs['Z'], mr.inputs['Value'])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs[6].default_value = hexcol(belly)
        L.new(mr.outputs['Result'], mix.inputs['Factor'])
        L.new(col, mix.inputs[7])
        col = mix.outputs[2]
    L.new(col, p.inputs['Base Color'])
    return m


def mat_outline(name='GF_ink', col=None):
    """Inverted-hull outline: ink where the hull faces us from behind, transparent elsewhere."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    geo = N.new('ShaderNodeNewGeometry')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol(col or P['ink']); em.inputs['Strength'].default_value = 1.0
    tr = N.new('ShaderNodeBsdfTransparent')
    mix = N.new('ShaderNodeMixShader')
    L.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    L.new(em.outputs[0], mix.inputs[1])
    L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    try:
        m.use_transparent_shadow = True
    except AttributeError:
        pass
    return m


def outline(obj, w=OUTLINE):
    """Add the ink hull: a flipped solidify shell using the last material slot."""
    ink = mat_outline()
    obj.data.materials.append(ink)
    s = obj.modifiers.new('ink', 'SOLIDIFY')
    s.thickness = w
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = len(obj.data.materials) - 1
    s.use_quality_normals = True
    return obj


# ---------------- mesh helpers ----------------
def _obj(name, bm, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def ellipsoid(name, c, s, seg=40, rings=20, coll=None, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    M = Matrix.Translation(c) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((s[0], s[1], s[2], 1))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return _obj(name, bm, coll=coll)


def tube(name, pts, radii, seg=16, coll=None, caps=True):
    """A round tube through points (list of Vector) with per-point radius; rounded ends."""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    prev_nrm = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev_nrm is None:
            a = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            nrm = t.cross(a).normalized()
        else:
            nrm = (prev_nrm - t * prev_nrm.dot(t)).normalized()
        prev_nrm = nrm
        bi = t.cross(nrm)
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(bm.verts.new(p + (nrm * math.cos(a) + bi * math.sin(a)) * radii[i]))
        rings.append(ring)
    for i in range(n - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    if caps:
        for ring, p in ((rings[0], pts[0]), (rings[-1], pts[-1])):
            c = bm.verts.new(p)
            for k in range(seg):
                try:
                    bm.faces.new((ring[k], ring[(k + 1) % seg], c))
                except ValueError:
                    pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _obj(name, bm, coll=coll)


def arc_pts(c, rx, ry, a0, a1, n=24, plane='XZ', y=0.0):
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        if plane == 'XZ':
            out.append(Vector((c[0] + rx * math.cos(a), y, c[1] + ry * math.sin(a))))
    return out


def assign(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


# ---------------- build ----------------
def build():
    col = bpy.data.collections.new('Giffy')
    bpy.context.scene.collection.children.link(col)

    def E(name):
        e = bpy.data.objects.new(name, None)
        col.objects.link(e)
        return e

    M = {
        'hide': mat_toon('GF_hide', P['hide']),
        'body': mat_spots('GF_bodyspots', 'Object', scale=8.5, belly=None),
        'neck': mat_spots('GF_neckspots', 'UV', scale=1.0, uv_scale=(NECK_L * 7.5, 2 * math.pi * 0.105 * 7.5)),
        'belly': mat_toon('GF_belly', P['belly']),
        'mane': mat_toon('GF_mane', P['mane'], rough=0.8),
        'knob': mat_toon('GF_knob', P['knob'], rough=0.5),
        'hoof': mat_toon('GF_hoof', P['hoof'], rough=0.45),
        'earIn': mat_toon('GF_earIn', P['earIn'], rough=0.7),
        'muzzle': mat_toon('GF_muzzle', P['muzzle']),
        'cheek': mat_toon('GF_cheek', P['cheek'], rough=0.8, emit=0.15),
        'ink': mat_toon('GF_inkline', P['ink'], rough=0.6, spec=0.2),
        'white': mat_toon('GF_white', P['white'], rough=0.35, coat=0.6, sss=0.0, emit=0.35),
        'pupil': mat_toon('GF_pupil', P['ink'], rough=0.08, coat=1.0, sss=0.0),
        'glint': mat_toon('GF_glint', P['white'], emit=4.0, sss=0.0),
        'mouth': mat_toon('GF_mouth', P['mouth'], rough=0.7),
        'tongue': mat_toon('GF_tongue', P['tongue'], rough=0.5),
    }

    # ---------- body (rigid under GF_body; origin = body centre) ----------
    root = E('GF_root')                       # world placement (x, y, facing)
    body = E('GF_body'); body.parent = root; body.location = BODY_C
    torso = E('GF_torsopiv'); torso.parent = body
    b = ellipsoid('GF_torso', (0, 0, 0), BODY_R, coll=col)
    assign(b, M['body']); outline(b, 0.01); b.parent = torso
    bl = ellipsoid('GF_bellypatch', (0.024, 0.0, -0.1), (0.15, 0.125, 0.07), coll=col)
    assign(bl, M['belly']); bl.parent = torso
    shine = M['glint']
    bs = ellipsoid('GF_bellyshine', (0.06, -0.15, -0.1), (0.025, 0.01, 0.018), seg=12, rings=6, coll=col)
    assign(bs, shine); bs.parent = torso
    # shoulder hump that blends the neck root into the body (the neck tube sinks into it)
    sh = ellipsoid('GF_shoulder', (0.12, 0, 0.035), (0.135, 0.13, 0.125), coll=col)
    assign(sh, M['body']); outline(sh, 0.01); sh.parent = body
    # rump balloon (the hiccup that went the wrong way)
    rb = ellipsoid('GF_rumpball', (0, 0, 0), (1, 1, 1), seg=32, rings=16, coll=col)
    assign(rb, M['hide']); outline(rb, 0.01); rb.parent = body; rb.location = (-0.236, 0, 0.04)
    rs = ellipsoid('GF_rumpshine', (-0.3, -0.55, 0.45), (0.25, 0.08, 0.35), seg=12, rings=6, coll=col)
    assign(rs, shine); rs.parent = rb
    # tail: a pivot at the base; the tail points down its local -Z, length set by scale
    tpiv = E('GF_tailpiv'); tpiv.parent = body; tpiv.location = (-0.256, 0, 0.032)
    tl = tube('GF_tail', [Vector((0, 0, 0)), Vector((0, 0, -0.5)), Vector((0, 0, -1.0))], [0.014, 0.013, 0.012], seg=10, coll=col)
    assign(tl, M['ink']); tl.parent = tpiv
    tt = E('GF_tailtip'); tt.parent = body
    tf = ellipsoid('GF_tuft', (0, 0, -0.03), (0.03, 0.03, 0.044), coll=col)
    assign(tf, M['mane']); outline(tf, 0.006); tf.parent = tt

    # ---------- legs: each a unit capsule scaled from the ground to the hip ----------
    legs = []
    for i, (hip, mark) in enumerate(LEGS):
        lg = tube(f'GF_leg{i}', [Vector((0, 0, 0.0)), Vector((0, 0, 0.5)), Vector((0, 0, 1.0))], [0.038, 0.041, 0.045], seg=18, coll=col, caps=True)
        assign(lg, M['hide']); outline(lg, 0.008)
        hf = tube(f'GF_hoof{i}', [Vector((0, 0, 0.0)), Vector((0, 0, 0.055))], [0.048, 0.046], seg=18, coll=col)
        assign(hf, M['hoof']); outline(hf, 0.008)
        legs.append((lg, hf, hip, mark))

    # ---------- neck: tube along +X from 0 to NECK_L, deformed by GF_neckpath ----------
    cu = bpy.data.curves.new('GF_neckpath', 'CURVE')
    cu.dimensions = '3D'
    cu.twist_mode = 'MINIMUM'
    cu.use_radius = True
    cu.use_stretch = True
    cu.use_deform_bounds = True
    cu.use_path = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(NPTS - 1)
    path = bpy.data.objects.new('GF_neckpath', cu)
    col.objects.link(path)
    for i, bp in enumerate(sp.bezier_points):
        bp.co = NECK_BASE + Vector((0, 0, NECK_L * i / (NPTS - 1)))
        bp.handle_left_type = bp.handle_right_type = 'FREE'
        bp.radius = 1.0

    bm = bmesh.new()
    NL, NR = 220, 24
    uv = bm.loops.layers.uv.new('UVMap')
    rings = []
    for i in range(NL + 1):
        u = i / NL
        r = NECK_R0 + (NECK_R1 - NECK_R0) * u
        ring = []
        for k in range(NR):
            a = 2 * math.pi * k / NR
            ring.append(bm.verts.new((u * NECK_L, r * math.cos(a), r * math.sin(a))))
        rings.append(ring)
    for i in range(NL):
        for k in range(NR):
            k2 = (k + 1) % NR
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            us = (i / NL, i / NL, (i + 1) / NL, (i + 1) / NL)
            vs = (k / NR, (k + 1) / NR, (k + 1) / NR, k / NR)
            for lp, uu, vv in zip(f.loops, us, vs):
                lp[uv].uv = (uu, vv)
    # mane: a row of round tufts along one side of the tube (the back of the neck)
    for j in range(14):
        u = 0.08 + 0.84 * j / 13
        r = NECK_R0 + (NECK_R1 - NECK_R0) * u
        c = Vector((u * NECK_L, 0, 0)) + Vector((0, 0, MANE_SIDE)) * (r + 0.004)
        t = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.028)
        bmesh.ops.translate(bm, verts=t['verts'], vec=c)
        for f in {f for v in t['verts'] for f in v.link_faces}:
            f.material_index = 1
    neck = _obj('GF_neck', bm, coll=col)
    neck.data.materials.append(M['neck'])
    neck.data.materials.append(M['mane'])
    cm = neck.modifiers.new('path', 'CURVE')
    cm.object = path
    cm.deform_axis = 'POS_X'
    outline(neck, 0.014)

    H = build_head(col, M)
    g = {
        'col': col, 'root': root, 'body': body, 'legs': legs, 'path': path, 'spline': sp, 'neck': neck,
        'M': M, 'torso': torso, 'bellypatch': bl,
        'bellyshine': bs, 'rumpball': rb, 'tailpiv': tpiv, 'tailtip': tt,
    }
    g.update(H)
    rest(g)
    return g


def build_head(col, M, P_='GF_'):
    def E(name):
        e = bpy.data.objects.new(name, None)
        col.objects.link(e)
        return e
    # ---------- head (rigid under GF_head; origin = neck joint, head looks down -Y) ----------
    head = E(P_ + 'head')
    HC = Vector((0, -0.05, 0.36))            # head centre above the joint
    face = E(P_ + 'face'); face.parent = head; face.location = HC
    hd = ellipsoid(P_ + 'skull', (0, 0, 0), (HEAD_R * 1.04, HEAD_R * 0.96, HEAD_R * 0.94), seg=48, rings=24, coll=col)
    assign(hd, M['hide']); outline(hd, 0.016); hd.parent = face
    mz = ellipsoid(P_ + 'muzzle', (0, -0.27, -0.17), (0.25, 0.17, 0.18), coll=col)
    assign(mz, M['muzzle']); outline(mz, 0.012); mz.parent = face
    for s in (-1, 1):
        n = ellipsoid(f'{P_}nostril{s}', (s * 0.075, -0.432, -0.12), (0.018, 0.012, 0.022), seg=12, rings=8, coll=col)
        assign(n, M['ink']); n.parent = face
    # a few head spots
    for i, (x, z, r) in enumerate(((-0.27, 0.16, 0.05), (0.29, 0.1, 0.04), (-0.18, 0.31, 0.035), (0.2, 0.3, 0.04))):
        d = Vector((x, -math.sqrt(max(0.0, HEAD_R ** 2 - x * x - z * z)) * 0.96, z)).normalized() * (HEAD_R * 0.985)
        sp_ = ellipsoid(f'{P_}hspot{i}', d, (r, r, r), seg=16, rings=10, coll=col)
        sp_.scale = (1, 0.35, 1)
        assign(sp_, M['earIn']); sp_.parent = face
    # forelock tuft between the horns
    fl = ellipsoid(P_ + 'forelock', (0.0, -0.08, HEAD_R * 0.9), (0.12, 0.08, 0.07), seg=16, rings=10, coll=col)
    assign(fl, M['hide']); outline(fl, 0.01); fl.parent = face
    lump = ellipsoid(P_ + 'headlump', (0, 0.0, 0), (0.077, 0.07, 0.07), seg=24, rings=12, coll=col)
    assign(lump, mat_toon(P_ + 'lumpmat', '#FF9FB0')); outline(lump, 0.01)
    lumppiv = E(P_ + 'lumppiv'); lumppiv.parent = face; lumppiv.location = (0, 0.02, HEAD_R * 0.88); lump.parent = lumppiv
    # ossicones
    for s in (-1, 1):
        oc = tube(f'{P_}ossicone{s}', [Vector((s * 0.13, 0.03, 0.28)), Vector((s * 0.17, 0.03, 0.5)), Vector((s * 0.18, 0.03, 0.56))], [0.05, 0.042, 0.04], seg=14, coll=col)
        assign(oc, M['hide']); outline(oc, 0.01); oc.parent = face
        kb = ellipsoid(f'{P_}knob{s}', (s * 0.185, 0.03, 0.6), (0.068, 0.066, 0.064), seg=18, rings=10, coll=col)
        assign(kb, M['knob']); outline(kb, 0.01); kb.parent = face
    # ears: flat leaves sticking out sideways, on pivots so they can perk up or droop
    ears = []
    for s in (-1, 1):
        pv = E(f'{P_}earpivot{s}'); pv.parent = face; pv.location = (s * 0.34, 0.02, 0.2)
        ea = ellipsoid(f'{P_}ear{s}', (s * 0.15, 0, 0), (0.17, 0.05, 0.085), seg=24, rings=12, coll=col)
        assign(ea, M['hide']); outline(ea, 0.01); ea.parent = pv
        ei = ellipsoid(f'{P_}earin{s}', (s * 0.16, -0.032, 0), (0.12, 0.025, 0.05), seg=20, rings=10, coll=col)
        assign(ei, M['earIn']); ei.parent = pv
        pv.rotation_euler = (0, s * -0.35, 0)
        ears.append((pv, s))

    # eyes: big glossy, set on the front of the head
    eyes = []
    EY = 0.155
    for s in (-1, 1):
        ec = Vector((s * 0.155, -0.33, 0.05))
        pv = E(f'{P_}eye{s}'); pv.parent = face; pv.location = ec
        w = ellipsoid(f'{P_}eyewhite{s}', (0, 0, 0), (EY * 0.82, EY * 0.55, EY), seg=32, rings=16, coll=col)
        assign(w, M['white']); outline(w, 0.009); w.parent = pv
        # pupil group that slides around for looks
        pg = E(f'{P_}pupilgrp{s}'); pg.parent = pv
        pu = ellipsoid(f'{P_}pupil{s}', (0, -EY * 0.47, 0), (EY * 0.6, EY * 0.16, EY * 0.68), seg=28, rings=14, coll=col)
        assign(pu, M['pupil']); pu.parent = pg
        g1 = ellipsoid(f'{P_}glint1{s}', (-EY * 0.24, -EY * 0.62, EY * 0.26), (EY * 0.2, EY * 0.06, EY * 0.2), seg=16, rings=8, coll=col)
        assign(g1, M['glint']); g1.parent = pg
        g2 = ellipsoid(f'{P_}glint2{s}', (EY * 0.22, -EY * 0.62, -EY * 0.25), (EY * 0.09, EY * 0.04, EY * 0.09), seg=12, rings=6, coll=col)
        assign(g2, M['glint']); g2.parent = pg
        # lid: a hide-coloured shell that drops over the eye (rotation about X)
        lp = E(f'{P_}lidpivot{s}'); lp.parent = pv
        bmL = bmesh.new()
        bmesh.ops.create_uvsphere(bmL, u_segments=32, v_segments=16, radius=1.0)
        for v in [v for v in bmL.verts if v.co.z < -0.02]:
            bmL.verts.remove(v)
        bmesh.ops.transform(bmL, matrix=Matrix.Diagonal((EY * 0.9, EY * 0.64, EY * 1.06, 1)), verts=bmL.verts)
        lid = _obj(f'{P_}lid{s}', bmL, coll=col)
        assign(lid, M['hide']); outline(lid, 0.009); lid.parent = lp
        # lashes: two little ink flicks at the outer corner
        for j, (a, l) in enumerate(((0.95, 0.09), (0.55, 0.08))):
            p0 = Vector((s * EY * 0.72 * math.cos(a - 0.6), -EY * 0.3, EY * 0.9 * math.sin(a + 0.1)))
            p1 = p0 + Vector((s * math.cos(a - 0.35), -0.02, math.sin(a - 0.35))) * l
            ls = tube(f'{P_}lash{s}{j}', [p0, p1], [0.011, 0.007], seg=8, coll=col)
            assign(ls, M['ink']); ls.parent = pv
        # closed-eye arcs (sleep: a U; happy: an arch); hidden unless used
        cl = tube(f'{P_}eyeclosed{s}', [Vector((x * EY * 0.75, -EY * 0.45, -0.035 * math.cos(x * 1.4) + 0.0)) for x in [i / 8 - 1 for i in range(17)]], [0.013] * 17, seg=8, coll=col)
        assign(cl, M['ink']); cl.parent = pv
        hp = tube(f'{P_}eyehappy{s}', [Vector((x * EY * 0.75, -EY * 0.45, 0.045 * math.cos(x * 1.4) - 0.02)) for x in [i / 8 - 1 for i in range(17)]], [0.013] * 17, seg=8, coll=col)
        assign(hp, M['ink']); hp.parent = pv
        sp_pts = []
        for i in range(60):
            a = i * 0.42; r = EY * 0.62 * i / 59
            sp_pts.append(Vector((r * math.cos(a), -EY * 0.56, r * math.sin(a))))
        sw = tube(f'{P_}eyespiral{s}', sp_pts, [0.008] * 60, seg=6, coll=col)
        assign(sw, M['ink']); sw.parent = pg
        eyes.append({'pv': pv, 'pg': pg, 'pupil': pu, 'g': (g1, g2), 'lp': lp, 'lid': lid, 'closed': cl, 'happy': hp, 'spiral': sw, 's': s, 'white': w})

    # brows: little ink arcs above the eyes on pivots (tilt up for worry; never angry)
    brows = []
    for s in (-1, 1):
        bp_ = E(f'{P_}browpivot{s}'); bp_.parent = face; bp_.location = (s * 0.155, -0.355, 0.235)
        br = tube(f'{P_}brow{s}', [Vector((x * 0.065, 0, -0.012 * x * x)) for x in (-1, -0.5, 0, 0.5, 1)], [0.012, 0.015, 0.016, 0.015, 0.012], seg=8, coll=col)
        assign(br, M['ink']); br.parent = bp_
        brows.append((bp_, s))

    # cheeks (blush discs + puff balls)
    blush, puffs = [], []
    for s in (-1, 1):
        bl_ = ellipsoid(f'{P_}blush{s}', (0, 0, 0), (0.075, 0.03, 0.05), seg=20, rings=10, coll=col); bl_.location = (s * 0.26, -0.3, -0.12)
        assign(bl_, M['cheek']); bl_.parent = face
        blush.append(bl_)
        pf = ellipsoid(f'{P_}puff{s}', (0, 0, 0), (0.12, 0.12, 0.11), seg=24, rings=12, coll=col); pf.location = (s * 0.2, -0.23, -0.17)
        assign(pf, M['hide']); outline(pf, 0.012); pf.parent = face
        puffs.append(pf)

    # mouths (one visible at a time), on the front of the muzzle; MZ = mouth centre
    MZ = Vector((0, -0.43, -0.235))
    mouths = {}

    def mpt(x, z):
        # project a point onto the muzzle front (ellipsoid centre (0,-0.27,-0.17), semi (0.25,0.17,0.18))
        dx, dz = x / 0.25, (z + 0.17) / 0.18
        y = -0.27 - 0.17 * math.sqrt(max(0.02, 1 - dx * dx - dz * dz)) - 0.004
        return Vector((x, y, z))
    smile = tube(P_ + 'm_smile', [mpt(x * 0.075, -0.225 - 0.028 * math.cos(x * 1.3)) for x in [i / 8 - 1 for i in range(17)]], [0.012] * 17, seg=8, coll=col)
    mouths['smile'] = [smile]
    wob = tube(P_ + 'm_wobble', [mpt(x * 0.08, -0.24 + 0.012 * math.sin(x * 9)) for x in [i / 12 - 1 for i in range(25)]], [0.011] * 25, seg=8, coll=col)
    mouths['wobble'] = [wob]
    # open O mouth (scaled for o / hic / boo / munch): dark disc with a tongue
    og = E(P_ + 'm_ogrp'); og.parent = face; og.location = mpt(0, -0.245)
    od = ellipsoid(P_ + 'm_o', (0, 0.0, 0), (0.05, 0.02, 0.058), seg=24, rings=12, coll=col)
    assign(od, M['mouth']); outline(od, 0.008); od.parent = og
    ot = ellipsoid(P_ + 'm_otongue', (0, -0.012, -0.028), (0.03, 0.012, 0.018), seg=16, rings=8, coll=col)
    assign(ot, M['tongue']); ot.parent = og
    mouths['o'] = [od, ot]
    g_ogrp = og
    # blep: smile + a tongue tip
    bt = ellipsoid(P_ + 'm_blep', mpt(0.03, -0.27) + Vector((0, -0.01, 0)), (0.03, 0.012, 0.035), seg=16, rings=8, coll=col)
    assign(bt, M['tongue'])
    mouths['blep'] = [smile, bt]
    # little puffed "mm" line for puff (cheeks full)
    mm = tube(P_ + 'm_puff', [mpt(x * 0.035, -0.235) for x in (-1, -0.5, 0, 0.5, 1)], [0.011] * 5, seg=8, coll=col)
    mouths['puff'] = [mm]
    for k, objs in mouths.items():
        for o in objs:
            if o.parent is None:
                o.parent = face
    for o in (smile, wob, mm):
        assign(o, M['ink'])
    assign(bt, M['tongue']); outline(bt, 0.006)

    return {'head': head, 'face': face, 'eyes': eyes, 'brows': brows, 'ears': ears, 'blush': blush, 'puffs': puffs,
            'mouths': mouths, 'ogrp': g_ogrp, 'lump': lumppiv}


# ---------------- posing ----------------
def bez_handles(pts):
    """Catmull-Rom style handles (1/6 of neighbour span) for a smooth curve through pts."""
    n = len(pts)
    hl, hr = [], []
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        d = (b - a) / (6.0 if 0 < i < n - 1 else 3.0)
        hl.append(pts[i] - d)
        hr.append(pts[i] + d)
    return hl, hr


def bez_eval(pts, t):
    """Point and tangent at global parameter t in [0,1] on the Catmull-Rom Bezier through pts."""
    hl, hr = bez_handles(pts)
    n = len(pts) - 1
    x = min(max(t, 0.0), 1.0) * n
    i = min(int(x), n - 1); u = x - i
    p0, p1, p2, p3 = pts[i], hr[i], hl[i + 1], pts[i + 1]
    m = 1 - u
    P_ = p0 * m * m * m + p1 * 3 * m * m * u + p2 * 3 * m * u * u + p3 * u * u * u
    T = (p1 - p0) * 3 * m * m + (p2 - p1) * 6 * m * u + (p3 - p2) * 3 * u * u
    return P_, T.normalized()


def set_neck(g, pts, radii=None):
    """pts: NPTS world-space Vectors from base to tip; radii: per-point radius multipliers."""
    sp = g['spline']
    hl, hr = bez_handles(pts)
    for i, bp in enumerate(sp.bezier_points):
        bp.co = pts[i]
        bp.handle_left = hl[i]
        bp.handle_right = hr[i]
        bp.radius = radii[i] if radii else 1.0
        bp.tilt = 0.0


def straight_neck(base, direction, length=NECK_L):
    d = Vector(direction).normalized()
    return [base + d * (length * i / (NPTS - 1)) for i in range(NPTS)]


def place_head(g, joint, roll=0.0, yaw=0.0, pitch=0.0, scale=None):
    """Head joint at `joint` (world). roll: clockwise on screen (about +Y); yaw: face turns toward +X
    (about Z, 0 = facing -Y); pitch: face tilts up. Radians."""
    sc = HEAD_SCALE if scale is None else scale
    R = Matrix.Rotation(roll, 4, 'Y') @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'X')
    g['head'].matrix_world = Matrix.Translation(joint) @ R @ Matrix.Diagonal((sc, sc, sc, 1))


FACE_DEFAULT = dict(eyes='normal', lid=1.0, look=(0.0, 0.0), cross=0.0, brows='neutral', browY=0.0,
                    mouth='smile', mouthK=None, cheeks=0.0, blush=1.0, earsUp=0.0, squint=0.0, flush=0.0, lump=0.0,
                    earFold=0.0)


def set_face(g, **kw):
    f = dict(FACE_DEFAULT); f.update(kw)
    # cute-only maps (same as the 2D film)
    m0 = {'grit': 'wobble', 'scary': 'boo', 'frown': 'wobble', 'clamp': 'puff', 'flat': 'puff'}.get(f['mouth'], f['mouth'])
    OPEN = {'o': (0.55, 1.0), 'hic': (0.85, 1.0), 'boo': (1.05, 1.0), 'munch': (0.45, 1.0), 'snore': (0.3, 1.0),
            'bigsmile': (0.8, 1.7), 'grin': (0.75, 1.8)}
    mouthW = 1.0
    if m0 in OPEN:
        k0, mouthW = OPEN[m0]
        f['mouthK'] = k0 if f['mouthK'] is None else f['mouthK']
        f['mouth'] = 'o'
    else:
        f['mouth'] = m0
    if f['brows'] == 'angry':
        f['brows'] = 'sad'
    EY = 0.155
    for e in g['eyes']:
        s = e['s']
        mode = f['eyes']
        if mode == 'dizzy':          # no spiral eyes ever (owner, Dec 2): read as big eyes
            mode = 'wide'
        open_ = mode in ('normal', 'wide', 'pin', 'pop')
        big = 1.35 if mode == 'pop' else 1.15 if mode in ('wide', 'pin') else 1.0
        e['pv'].scale = (big, big, big)
        for o in (e['white'], e['pupil'], e['g'][0], e['g'][1], e['lid']):
            hid(o, not open_)
        hid(e['spiral'], True)
        hid(e['closed'], mode != 'closed')
        hid(e['happy'], mode != 'happy')
        lx, ly = f['look']
        ly = -ly                     # 2D lookY is down-positive
        lx += f['cross'] * -s * 1.6
        ps = 0.55 if mode == 'pin' else 0.5 if mode == 'pop' else 1.0
        e['pg'].scale = (ps, 1, ps)
        e['pg'].location = (lx * EY * 0.3, 0, ly * EY * 0.32)
        # lid: 1 = open (shell rotated up behind), 0 = closed over the eye
        lid = max(0.0, min(1.0, f['lid']))
        e['lp'].rotation_euler = (math.radians(90 - 180 * lid), 0, 0)
        hid(e['lid'], (not open_) or lid > 0.97)
    # brows: neutral flat, 'up' raised, 'sad' = inner ends up (worried), never angry
    for bp_, s in g['brows']:
        tilt = {'neutral': 0.0, 'up': 0.0, 'sad': 0.32, 'worried': 0.32}.get(f['brows'], 0.0)
        lift = {'neutral': 0.0, 'up': 0.035, 'sad': 0.01, 'worried': 0.01}.get(f['brows'], 0.0) + f['browY']
        bp_.location.z = 0.235 + lift
        bp_.rotation_euler = (0, s * tilt, 0)
    # ears
    for pv, s in g['ears']:
        pv.rotation_euler = (0, s * (-0.35 + 0.55 * f['earsUp'] - (0.25 if f['brows'] == 'sad' else 0)), s * f['earFold'] * -1.0)
    # cheeks
    for pf in g['puffs']:
        k = max(0.0, f['cheeks'])
        pf.scale = (0.45 + 0.42 * k,) * 3
        pf.location.x = math.copysign(0.2 + 0.035 * k, pf.location.x)
        hid(pf, k < 0.04)
    lp = g['lump']
    lp.scale = (max(f['lump'], 0.001),) * 3
    lp.location.z = HEAD_R * 0.86 + 0.06 * f['lump']
    for c in lp.children:
        hid(c, f['lump'] < 0.02)
    for bl in g['blush']:
        k = max(0.0, f['blush']) * (1 + 0.7 * f['flush'])
        bl.scale = (k, 1, k)
        ch = max(0.0, f['cheeks'])
        bl.location = (math.copysign(0.26 + 0.012 * min(ch, 2.2), bl.location.x), -0.3 - 0.045 * min(ch, 2.2), -0.12 - 0.02 * min(ch, 2.2))
        hid(bl, k < 0.05)
    # mouth
    for k, objs in g['mouths'].items():
        for o in objs:
            hid(o, True)
    for o in g['mouths'][f['mouth']]:
        hid(o, False)
    if f['mouth'] == 'o':
        k = max(0.05, f['mouthK'])
        g['ogrp'].scale = (k * mouthW, 1, k)


def pose_body(g, Mbody, feet, bb=0.0, rb=0.0, tail_up=0.0):
    """Mbody: world matrix of the body (origin at the body centre, +X forward).
    feet: four world points (hoof bottoms). bb belly bump 0-2, rb rump balloon 0-1, tail_up 0-1."""
    g['root'].matrix_world = Matrix()
    b = g['body']
    b.matrix_world = Mbody
    t = g['torso']
    t.location = (0, 0, -0.012 * bb)
    t.scale = (1 + 0.04 * bb, 1 + 0.06 * bb, 1 + 0.1 * bb)
    bl = g['bellypatch']
    bl.location = (0.024, 0, -0.1 - 0.008 * bb)
    bl.scale = (1 + 0.15 * bb, 1 + 0.1 * bb, 1 + 0.2 * bb)
    hid(g['bellyshine'], bb < 0.05)
    r = g['rumpball']
    rr = 0.056 + 0.08 * rb
    r.scale = (rr, rr * 0.95, rr * 0.93)
    hid(r, rb < 0.02)
    for c in r.children:
        hid(c, rb < 0.02)
    base = Vector((-0.256, 0, 0.032))
    tip = Vector((-0.336, 0, -0.124)).lerp(Vector((-0.41, 0, 0.256)), tail_up)
    if rb > 0.02:   # the tail root rides the balloon
        base = Vector((-0.236 - rr * 0.75, 0, 0.04 - rr * 0.2))
        tip = tip + (base - Vector((-0.256, 0, 0.032)))
    d = tip - base
    tp = g['tailpiv']
    tp.location = base
    tp.rotation_euler = (0, math.atan2(-d.x, -d.z), 0)
    tp.scale = (1, 1, d.length)
    g['tailtip'].location = tip
    bpy.context.view_layer.update()
    for (lg, hf, hip, mark), foot in zip(g['legs'], feet):
        hipw = Mbody @ Vector((hip[0], hip[1], HIP_Z - BODY_C.z))
        f = Vector(foot)
        hf.matrix_world = Matrix.Translation(f)
        a = f + Vector((0, 0, 0.03))
        d = hipw - a
        q = d.to_track_quat('Z', 'Y')
        lg.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(d.length, 0.02), 1))


def rest(g):
    x0 = -0.42
    Mb = Matrix.Translation(Vector((x0, 0, 0)) + BODY_C)
    pose_body(g, Mb, [Vector((x0 + m[0], m[1], 0)) for _, m in [(l[2], l[3]) for l in g['legs']]])
    base = Vector((x0, 0, 0)) + NECK_BASE
    pts = straight_neck(base, (0.2, 0, 1))
    set_neck(g, pts)
    tip, T = bez_eval(pts, 1.0)
    place_head(g, tip)
    set_face(g)

"""POP! clay stop-motion kit (Blender 5.x bpy): materials, characters, set.

Look: a tabletop claymation set. Soft clay with fingerprint dents, felt grass, glossy bead eyes,
rubber balloons, painted sky card, warm key + cool fill + rim, shallow depth of field.
Every character is a part-based puppet (separate pieces parented to a root), like a real
stop-motion puppet, so poses are set per part and the film is shot on twos.
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler


def hexcol(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


# ---------------------------------------------------------------- materials
_MATS = {}


def _bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


def mat_clay(name, col, rough=0.62, sss=0.12, dent=0.35, scale=9.0, var=0.06):
    """Plasticine: subsurface, fingerprint dents (voronoi + noise bump), slight colour mottling."""
    key = ('clay', name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = _bsdf(m)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (0.08, 0.05, 0.04)
    b.inputs['Subsurface Scale'].default_value = 0.05
    tc = N.new('ShaderNodeTexCoord')
    # colour mottling
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    base = Vector(hexcol(col)[:3])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*(base * (1 - var)), 1)
    ramp.color_ramp.elements[1].color = (*(base * (1 + var)), 1)
    L.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    # surface: thumbprints (concentric ridges in scattered patches), broad smudges, fine grain
    warp = N.new('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = 6; warp.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], warp.inputs['Vector'])
    wv = N.new('ShaderNodeVectorMath'); wv.operation = 'SCALE'; wv.inputs['Scale'].default_value = 0.012
    L.new(warp.outputs['Color'], wv.inputs[0])
    co = N.new('ShaderNodeVectorMath'); co.operation = 'ADD'
    L.new(tc.outputs['Object'], co.inputs[0]); L.new(wv.outputs['Vector'], co.inputs[1])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 3.2
    L.new(co.outputs['Vector'], vo.inputs['Vector'])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 140.0
    L.new(vo.outputs['Distance'], m1.inputs[0])
    sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L.new(m1.outputs['Value'], sn.inputs[0])
    mk = N.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = 0.12; mk.inputs['From Max'].default_value = 0.42
    mk.inputs['To Min'].default_value = 1.0; mk.inputs['To Max'].default_value = 0.0
    L.new(vo.outputs['Distance'], mk.inputs['Value'])
    # only some cells carry a print
    pick = N.new('ShaderNodeMath'); pick.operation = 'GREATER_THAN'; pick.inputs[1].default_value = 0.8
    sep = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sep.inputs[0]); L.new(sep.outputs[0], pick.inputs[0])
    ring = N.new('ShaderNodeMath'); ring.operation = 'MULTIPLY'; L.new(sn.outputs['Value'], ring.inputs[0]); L.new(mk.outputs['Result'], ring.inputs[1])
    ring2 = N.new('ShaderNodeMath'); ring2.operation = 'MULTIPLY'; L.new(ring.outputs['Value'], ring2.inputs[0]); L.new(pick.outputs['Value'], ring2.inputs[1])
    sm = N.new('ShaderNodeTexVoronoi'); sm.feature = 'SMOOTH_F1'; sm.inputs['Scale'].default_value = scale * 0.8
    L.new(co.outputs['Vector'], sm.inputs['Vector'])
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = scale * 14; fine.inputs['Detail'].default_value = 1
    L.new(tc.outputs['Object'], fine.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; h.inputs[1].default_value = 0.12
    L.new(ring2.outputs['Value'], h.inputs[0]); L.new(sm.outputs['Distance'], h.inputs[2])
    h2 = N.new('ShaderNodeMath'); h2.operation = 'MULTIPLY_ADD'; h2.inputs[1].default_value = 0.25
    L.new(fine.outputs['Fac'], h2.inputs[0]); L.new(h.outputs['Value'], h2.inputs[2])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = min(1.0, dent * 1.4)
    bump.inputs['Distance'].default_value = 0.006
    L.new(h2.outputs['Value'], bump.inputs['Height'])
    L.new(bump.outputs['Normal'], b.inputs['Normal'])
    # a little roughness variation from handling
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rough - 0.12; rr.inputs['To Max'].default_value = rough + 0.08
    L.new(sm.outputs['Distance'], rr.inputs['Value']); L.new(rr.outputs['Result'], b.inputs['Roughness'])
    _MATS[key] = m
    return m


def mat_gloss(name, col, rough=0.08, coat=0.0):
    key = ('gloss', name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = _bsdf(m)
    b.inputs['Base Color'].default_value = hexcol(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    _MATS[key] = m
    return m


def mat_rubber(name, col):
    """Balloon rubber: glossy, a little translucent glow."""
    key = ('rubber', name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = _bsdf(m)
    b.inputs['Base Color'].default_value = hexcol(col)
    b.inputs['Roughness'].default_value = 0.18
    b.inputs['Subsurface Weight'].default_value = 0.35
    b.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.1)
    b.inputs['Subsurface Scale'].default_value = 0.08
    b.inputs['Coat Weight'].default_value = 0.6
    b.inputs['Coat Roughness'].default_value = 0.05
    _MATS[key] = m
    return m


def mat_emit(name, col, strength=1.0):
    key = ('emit', name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hexcol(col); em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    _MATS[key] = m
    return m


# ---------------------------------------------------------------- mesh helpers
def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def blob(name, size, loc=(0, 0, 0), mat=None, parent=None, seg=40, rings=24, rot=(0, 0, 0), lumpy=0.0, seed=0):
    """Ellipsoid with a little hand-made unevenness (lumpy) and smooth shading."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    rnd = random.Random(seed or hash(name) & 0xffff)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        x, y, z = v.co
        if lumpy:
            d = 1 + lumpy * (math.sin(3 * x + ph[0]) * math.sin(2.5 * y + ph[1]) * math.sin(2 * z + ph[2]) +
                             0.5 * math.sin(5 * x + ph[3]) * math.sin(4 * z + ph[4]))
            v.co *= d
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat:
        me.materials.append(mat)
    if parent:
        ob.parent = parent
    ob.location = loc; ob.rotation_euler = rot
    return ob


def cone_mesh(bm, base, tip, r, seg=10, bend=None):
    """Append a soft cone (spike) from base to tip into bm."""
    axis = (tip - base)
    ln = axis.length
    q = axis.normalized().to_track_quat('Z', 'Y')
    M = q.to_matrix()
    rings = 5
    verts_rings = []
    for i in range(rings):
        t = i / (rings - 1)
        rr = r * (1 - t) ** 0.9 + 0.006
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            p = Vector((math.cos(a) * rr, math.sin(a) * rr, t * ln))
            if bend is not None:
                p += bend * (t * t)
            ring.append(bm.verts.new(base + M @ p))
        verts_rings.append(ring)
    for i in range(rings - 1):
        for k in range(seg):
            a, b = verts_rings[i][k], verts_rings[i][(k + 1) % seg]
            c, d = verts_rings[i + 1][(k + 1) % seg], verts_rings[i + 1][k]
            bm.faces.new((a, b, c, d))
    tipv = bm.verts.new(base + M @ (Vector((0, 0, ln * 1.03)) + (bend * 1.0 if bend is not None else Vector())))
    for k in range(seg):
        bm.faces.new((verts_rings[-1][k], verts_rings[-1][(k + 1) % seg], tipv))


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    link(e)
    if parent:
        e.parent = parent
    e.location = loc; e.rotation_euler = rot
    return e


def tube_curve(name, pts, radius, mat, parent=None, taper=None, res=12):
    """Bezier tube through pts (local coords). Points stay keyframable for trunk/string motion."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 6; cu.resolution_u = res
    cu.use_fill_caps = True
    # NURBS (no handles): animated points stay smooth, unlike Bezier whose AUTO handles don't follow keyed points
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    sp.order_u = min(3, len(pts)); sp.use_endpoint_u = True
    for bp, p in zip(sp.points, pts):
        bp.co = (p[0], p[1], p[2], 1.0)
        bp.radius = 1.0
    if taper:
        for bp, r in zip(sp.points, taper):
            bp.radius = r
    ob = bpy.data.objects.new(name, cu); link(ob)
    cu.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- eyes
def bead_eye(name, parent, loc, r, look=(0, -1, 0), lid_mat=None):
    """Glossy white bead, big dark pupil with two catchlights, a clay lid that can close.
    Returns dict of parts: root (aim), pupil (scale = dilate/shrink), lid (rotation x = close)."""
    root = empty(name + '_eye', loc, parent)
    white = blob(name + '_white', (r, r * 0.8, r), (0, 0, 0), mat_gloss('eye_white', '#FBFAF6', 0.12, 0.6), root, 32, 16)
    piv = empty(name + '_pupil_piv', (0, 0, 0), root)
    pupil = blob(name + '_pupil', (r * 0.62, r * 0.25, r * 0.66), (0, -r * 0.68, 0), mat_gloss('pupil', '#1E1612', 0.05, 1.0), piv, 28, 14)
    hl1 = blob(name + '_hl1', (r * 0.16, r * 0.06, r * 0.16), (r * 0.2, -r * 0.24, r * 0.26), mat_emit('catch', '#FFFFFF', 2.0), pupil, 12, 8)
    hl2 = blob(name + '_hl2', (r * 0.08, r * 0.04, r * 0.08), (-r * 0.18, -r * 0.24, -r * 0.2), mat_emit('catch', '#FFFFFF', 2.0), pupil, 10, 6)
    hl1.parent = pupil; hl2.parent = pupil
    hl1.location = (r * 0.22, -r * 0.26, r * 0.25); hl2.location = (-r * 0.2, -r * 0.26, -r * 0.22)
    lid_piv = empty(name + '_lid_piv', (0, 0, 0), root)
    # upper lid: a hemisphere shell slightly larger than the eye, rotates down over it
    me = bpy.data.meshes.new(name + '_lid')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r * 1.07)
    for v in [v for v in bm.verts if v.co.z < -0.02 * r]:
        bm.verts.remove(v)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    lid = bpy.data.objects.new(name + '_lid', me); link(lid); lid.parent = lid_piv
    me.materials.append(lid_mat)
    sol = lid.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = r * 0.08
    lid.scale = (1, 0.8, 1)
    return dict(root=root, pupil=pupil, piv=piv, lid=lid_piv, white=white)


def set_lid(eye, openness):
    """openness 1 = fully open (lid rolled up behind the eye), 0 = closed over the front."""
    eye['lid'].rotation_euler.x = math.radians(-55 + 145 * (1 - openness))


# ---------------------------------------------------------------- characters
def build_hedgehog(name='Hog', loc=(0, 0, 0)):
    """Small round hedgehog, ~0.32 m tall in set units (1 unit = 1 m on a 'tabletop' scale)."""
    P = {}
    skin = mat_clay('hog_face', '#F2CFA4', dent=0.3)
    body_c = mat_clay('hog_body', '#B98256', dent=0.3)
    spike_c = mat_clay('hog_spike', '#6B4329', rough=0.55, dent=0.25, scale=14)
    tip_c = mat_clay('hog_tip', '#E9D6B8', dent=0.2)
    nose_c = mat_gloss('hog_nose', '#2A1A14', 0.15, 0.7)
    blush = mat_clay('blush', '#F49A9A', rough=0.7, dent=0.1)
    root = empty(name, loc); P['root'] = root
    body = empty(name + '_bodyctl', (0, 0, 0.16), root); P['body'] = body          # squash/stretch here
    torso = blob(name + '_torso', (0.16, 0.15, 0.15), (0, 0, 0), body_c, body, lumpy=0.03)
    belly = blob(name + '_belly', (0.12, 0.08, 0.12), (0, -0.085, -0.02), skin, body, lumpy=0.015)
    # spikes on the back hemisphere (+y is back, -y is front/camera, z up), in three rows (front, middle, back),
    # each row its own mesh with shape keys "flat" (combed down) and "bristle" (stands out, longer)
    rnd = random.Random(7)
    golden = math.pi * (3 - math.sqrt(5))
    pts = 420
    rows = {0: [], 1: [], 2: []}
    for i in range(pts):
        z = 1 - 2 * (i + 0.5) / pts
        rr = math.sqrt(1 - z * z); a = golden * i
        d = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        if d.y < -0.15 + 0.35 * max(0, -d.z) or d.z < -0.55:
            continue
        if d.y < 0.15 and d.z < 0.2:
            continue
        row = 0 if d.y < 0.3 else (1 if d.y < 0.68 else 2)
        rows[row].append(d)
    P['spike_rows'] = []
    for row, dirs in rows.items():
        geo = {}
        for key in ('up', 'flat', 'bristle'):
            bm = bmesh.new()
            rnd = random.Random(7 + row)
            for d in dirs:
                base = Vector((d.x * 0.155, d.y * 0.145, d.z * 0.145))
                ln = 0.085 + rnd.uniform(-0.012, 0.015)
                if key == 'up':
                    out = (d + Vector((0, 0.55, 0.15))).normalized()
                elif key == 'flat':
                    # lie along the surface, pointing back and a little down, tip just above the skin
                    tang = (Vector((0, 1, -0.2)) - d * d.dot(Vector((0, 1, -0.2))))
                    if tang.length < 1e-3:
                        tang = Vector((0, 0, -1)) - d * d.dot(Vector((0, 0, -1)))
                    out = (tang.normalized() * 0.92 + d * 0.18).normalized(); ln *= 0.85
                else:
                    out = (d + Vector((0, 0.15, 0.05))).normalized(); ln *= 1.25
                cone_mesh(bm, base, base + out * ln, 0.022, 8, bend=Vector((0, 0.01, 0.0)) if key != 'flat' else Vector())
            me = bpy.data.meshes.new('%s_sp%d_%s' % (name, row, key)); bm.to_mesh(me); bm.free()
            geo[key] = me
        ob = bpy.data.objects.new('%s_spikes%d' % (name, row), geo['up']); link(ob); ob.parent = body
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.materials.append(spike_c)
        ob.shape_key_add(name='Basis', from_mix=False)
        for key in ('flat', 'bristle'):
            sk = ob.shape_key_add(name=key, from_mix=False)
            for i, v in enumerate(geo[key].vertices):
                sk.data[i].co = v.co
        P['spike_rows'].append(ob)
    P['spikes'] = P['spike_rows'][1]
    # little tail (for the wrong-end gag)
    P['tail'] = blob(name + '_tail', (0.02, 0.025, 0.016), (0, 0.15, -0.07), skin, body, rot=(math.radians(30), 0, 0))
    # ball puppet (replacement for the curl): full spiky sphere with one peeking eye slot
    ball = empty(name + '_ball', (0, 0, 0.15), root); P['ball'] = ball
    ballshape = empty(name + '_ballshape', (0, 0, 0), ball); ballshape.scale = (0.78, 0.78, 0.78)
    blob(name + '_ballcore', (0.14, 0.14, 0.14), (0, 0, 0), body_c, ballshape)
    bm = bmesh.new(); rnd = random.Random(11)
    for i in range(380):
        z = 1 - 2 * (i + 0.5) / 380
        rr = math.sqrt(1 - z * z); a = golden * i
        d = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        base = d * 0.135
        out = (d + Vector((0.25 * math.sin(a), 0.25 * math.cos(a), 0)) * 0.3).normalized()
        cone_mesh(bm, base, base + out * (0.08 + rnd.uniform(-0.01, 0.012)), 0.022, 8)
    me = bpy.data.meshes.new(name + '_ballspikes'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    bs = bpy.data.objects.new(name + '_ballspikes', me); link(bs); bs.parent = ballshape; me.materials.append(spike_c)
    P['ball_eye'] = bead_eye(name + 'B', ballshape, (0.03, -0.125, 0.03), 0.03, lid_mat=body_c)
    # head is the front of the round body; snout
    head = empty(name + '_head', (0, -0.06, 0.02), body); P['head'] = head
    face = blob(name + '_face', (0.115, 0.09, 0.1), (0, -0.04, 0.0), skin, head, lumpy=0.015)
    P['face'] = face
    snout = blob(name + '_snout', (0.05, 0.07, 0.045), (0, -0.14, -0.025), skin, head, rot=(math.radians(-8), 0, 0))
    nose = blob(name + '_nose', (0.026, 0.022, 0.022), (0, -0.207, -0.012), nose_c, head)
    P['nose'] = nose
    P['eyeL'] = bead_eye(name + 'L', head, (0.052, -0.11, 0.045), 0.032, lid_mat=skin)
    P['eyeR'] = bead_eye(name + 'R', head, (-0.052, -0.11, 0.045), 0.032, lid_mat=skin)
    P['blushL'] = blob(name + '_blushL', (0.024, 0.008, 0.015), (0.078, -0.115, -0.015), blush, head, rot=(0, 0, math.radians(-25)))
    P['blushR'] = blob(name + '_blushR', (0.024, 0.008, 0.015), (-0.078, -0.115, -0.015), blush, head, rot=(0, 0, math.radians(25)))
    # mouth: small dark smile arc (no teeth ever)
    P['mouth'] = tube_curve(name + '_mouth', [Vector((-0.022, 0, 0.004)), Vector((0, 0, -0.01)), Vector((0.022, 0, 0.004))],
                            0.0045, nose_c, head)
    P['mouth'].location = (0, -0.178, -0.055)
    add_brows(P, name, head, ((0.052, -0.11, 0.045), (-0.052, -0.11, 0.045)), 0.032, '#7A4B2E')
    add_mouths(P, name, head, (0, -0.168, -0.058), 0.016)
    for s in (1, -1):
        ear = blob(name + ('_earL' if s > 0 else '_earR'), (0.03, 0.018, 0.034), (s * 0.085, -0.02, 0.095), skin, head,
                   rot=(0, s * math.radians(20), 0))
        P['ear' + ('L' if s > 0 else 'R')] = ear
    # arms (little nubs) and feet
    for s, k in ((1, 'L'), (-1, 'R')):
        arm_piv = empty(name + '_arm' + k, (s * 0.12, -0.06, -0.02), body)
        blob(name + '_hand' + k, (0.028, 0.03, 0.05), (0, -0.01, -0.035), skin, arm_piv)
        P['arm' + k] = arm_piv
        P['hand' + k] = arm_piv.children[0]
        foot = blob(name + '_foot' + k, (0.04, 0.055, 0.025), (s * 0.07, -0.07, 0.022), skin, root)
        P['foot' + k] = foot
    return P


def build_elephant(name='Ele', loc=(0, 0, 0)):
    """Baby elephant, ~0.55 m tall. Trunk is a bezier tube whose points are keyframed."""
    P = {}
    hide = mat_clay('ele_hide', '#A9B8D4', dent=0.35)
    inner = mat_clay('ele_inner', '#F4B6C2', dent=0.2)
    toe = mat_clay('ele_toe', '#F3EEE2', dent=0.2)
    blush = mat_clay('blush', '#F49A9A', rough=0.7, dent=0.1)
    dark = mat_gloss('hog_nose', '#2A1A14', 0.15, 0.7)
    root = empty(name, loc); P['root'] = root
    body = empty(name + '_bodyctl', (0, 0.05, 0.2), root); P['body'] = body
    blob(name + '_torso', (0.17, 0.2, 0.16), (0, 0.04, 0), hide, body, lumpy=0.03)
    blob(name + '_tail', (0.015, 0.015, 0.05), (0, 0.24, 0.04), hide, body, rot=(math.radians(-40), 0, 0))
    # legs on the root (planted); body bobs above them
    for i, (x, y) in enumerate(((0.095, -0.08), (-0.095, -0.08), (0.095, 0.15), (-0.095, 0.15))):
        lg = empty(name + '_leg%d' % i, (x, y, 0.13), root)
        blob(name + '_legm%d' % i, (0.06, 0.06, 0.09), (0, 0, -0.05), hide, lg)
        blob(name + '_toe%d' % i, (0.045, 0.02, 0.018), (0, -0.05, -0.115), toe, lg)
        P['leg%d' % i] = lg
    head = empty(name + '_head', (0, -0.15, 0.17), body); P['head'] = head
    blob(name + '_skull', (0.17, 0.15, 0.15), (0, 0, 0.02), hide, head, lumpy=0.028)
    P['eyeL'] = bead_eye(name + 'L', head, (0.07, -0.125, 0.06), 0.038, lid_mat=hide)
    P['eyeR'] = bead_eye(name + 'R', head, (-0.07, -0.125, 0.06), 0.038, lid_mat=hide)
    blob(name + '_blushL', (0.03, 0.008, 0.018), (0.105, -0.12, -0.03), blush, head, rot=(0, 0, math.radians(-25)))
    blob(name + '_blushR', (0.03, 0.008, 0.018), (-0.105, -0.12, -0.03), blush, head, rot=(0, 0, math.radians(25)))
    for s, k in ((1, 'L'), (-1, 'R')):
        piv = empty(name + '_ear' + k, (s * 0.15, -0.01, 0.06), head, rot=(0, 0, s * math.radians(25)))
        blob(name + '_earo' + k, (0.13, 0.025, 0.12), (s * 0.08, 0, 0), hide, piv)
        blob(name + '_eari' + k, (0.1, 0.02, 0.09), (s * 0.085, -0.012, 0), inner, piv)
        P['ear' + k] = piv
    # trunk: from the face down and curling up at the tip; local to head
    tpts = [Vector((0, -0.13, -0.02)), Vector((0, -0.2, -0.07)), Vector((0, -0.24, -0.15)),
            Vector((0, -0.27, -0.21)), Vector((0, -0.31, -0.2))]
    tr = tube_curve(name + '_trunk', tpts, 0.042, hide, head, taper=[1.0, 0.85, 0.7, 0.62, 0.62])
    P['trunk'] = tr
    # trunk tip ring (nostril end), follows last point through a hook-free approach: we move it with the points
    P['trunk_pts'] = tpts
    P['mouth'] = tube_curve(name + '_mouth', [Vector((-0.03, 0, 0.006)), Vector((0, 0, -0.012)), Vector((0.03, 0, 0.006))],
                            0.005, dark, head)
    P['mouth'].location = (0, -0.135, -0.075)
    add_brows(P, name, head, ((0.07, -0.125, 0.06), (-0.07, -0.125, 0.06)), 0.038, '#7486AA', 0.045, 0.007)
    add_mouths(P, name, head, (0.0, -0.13, -0.085), 0.02)
    return P


def balloon(name, col, loc=(0, 0, 0), r=0.12, string_len=0.45, parent=None):
    """Rubber balloon with a knot and a hanging string. Returns dict(root, body, string)."""
    root = empty(name, loc, parent)
    bod = empty(name + '_ctl', (0, 0, 0), root)
    blob(name + '_skin', (r, r, r * 1.18), (0, 0, 0), mat_rubber('rub_' + col, col), bod, 40, 24)
    blob(name + '_knot', (r * 0.12, r * 0.12, r * 0.14), (0, 0, -r * 1.2), mat_rubber('rub_' + col, col), bod)
    s = tube_curve(name + '_str', [Vector((0, 0, -r * 1.28)), Vector((0.02, 0, -r * 1.28 - string_len * 0.35)),
                                   Vector((-0.015, 0, -r * 1.28 - string_len * 0.7)), Vector((0.005, 0, -r * 1.28 - string_len))],
                   0.0022, mat_clay('string', '#F7F1E6', dent=0.0), bod)
    return dict(root=root, body=bod, string=s, r=r)


# ---------------------------------------------------------------- set
def build_meadow(seed=3):
    rnd = random.Random(seed)
    felt = mat_clay('felt_grass', '#7BBF4E', rough=0.9, dent=0.6, scale=30, var=0.1)
    dark_felt = mat_clay('felt_grass2', '#5FA23E', rough=0.9, dent=0.5, scale=30, var=0.1)
    # gently domed tabletop ground
    me = bpy.data.meshes.new('ground'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=80, y_segments=80, size=3.5)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        v.co.z = 0.04 * math.sin(x * 1.3 + 0.4) * math.sin(y * 1.1) - 0.03 * (x * x + (y - 0.5) ** 2) * 0.15
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    g = bpy.data.objects.new('ground', me); link(g); me.materials.append(felt)
    # grass tufts (clay blades) scattered, kept off the stage centre
    bm = bmesh.new()
    for i in range(420):
        x = rnd.uniform(-3.2, 3.2); y = rnd.uniform(-1.6, 3.4)
        if abs(x) < 0.9 and -0.9 < y < 0.9:
            if rnd.random() < 0.8:
                continue
        z = 0.04 * math.sin(x * 1.3 + 0.4) * math.sin(y * 1.1) - 0.03 * (x * x + (y - 0.5) ** 2) * 0.15
        for k in range(rnd.randint(4, 7)):
            a = rnd.uniform(0, 6.28)
            base = Vector((x + 0.015 * math.cos(a), y + 0.015 * math.sin(a), z - 0.005))
            h = rnd.uniform(0.045, 0.09)
            tip = base + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), h))
            cone_mesh(bm, base, tip, 0.0065, 6, bend=Vector((0.01 * math.cos(a), 0.01 * math.sin(a), 0)))
    me = bpy.data.meshes.new('tufts'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    t = bpy.data.objects.new('tufts', me); link(t); me.materials.append(dark_felt)
    # flowers: clay daisies
    petal = mat_clay('petal', '#FFFDF5', dent=0.2); yolk = mat_clay('yolk', '#FFC93C', dent=0.2)
    pink = mat_clay('petal_pink', '#FF9EC4', dent=0.2)
    for i in range(26):
        x = rnd.uniform(-2.6, 2.6); y = rnd.uniform(-0.8, 3.0)
        if abs(x) < 0.7 and -0.7 < y < 0.8:
            continue
        z = 0.04 * math.sin(x * 1.3 + 0.4) * math.sin(y * 1.1) - 0.03 * (x * x + (y - 0.5) ** 2) * 0.15
        fl = empty('flower%d' % i, (x, y, z + 0.06))
        pm = petal if rnd.random() < 0.6 else pink
        for k in range(6):
            a = k * math.pi / 3
            blob('fp%d_%d' % (i, k), (0.022, 0.012, 0.006), (0.024 * math.cos(a), 0.024 * math.sin(a), 0), pm, fl,
                 16, 8, rot=(0, 0, a))
        blob('fy%d' % i, (0.014, 0.014, 0.01), (0, 0, 0.004), yolk, fl, 16, 8)
        fl.rotation_euler = (math.radians(rnd.uniform(-30, 10)), 0, 0)
        tube_curve('fs%d' % i, [Vector((0, 0, 0)), Vector((0, 0, -0.06))], 0.004, dark_felt).location = (x, y, z + 0.06)
    # tree stump
    bark = mat_clay('bark', '#8A5A3B', dent=0.5, scale=6)
    ring = mat_clay('ring', '#E7C08D', dent=0.3)
    st = empty('stump', (0.75, 0.55, 0.0))
    me = bpy.data.meshes.new('stump_m'); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=0.2, radius2=0.16, depth=0.26)
    for v in bm.verts:
        v.co.z += 0.13
        a = math.atan2(v.co.y, v.co.x)
        f = 1 + 0.05 * math.sin(a * 7) + (0.25 if v.co.z < 0.03 else 0) * (0.5 + 0.5 * math.sin(a * 5))
        v.co.x *= f; v.co.y *= f
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    so = bpy.data.objects.new('stump_body', me); link(so); so.parent = st; me.materials.append(bark)
    blob('stump_top', (0.158, 0.158, 0.012), (0, 0, 0.262), ring, st, 36, 8)
    # sky card + clouds
    sky = mat_emit('skycard', '#9FD3F5', 1.0)
    me = bpy.data.meshes.new('sky'); bm = bmesh.new()
    # curved cyclorama behind the set
    W = 60; H = 30
    vs = []
    for j in range(H + 1):
        row = []
        for i in range(W + 1):
            a = math.radians(-80 + 160 * i / W)
            r = 6.0
            row.append(bm.verts.new((r * math.sin(a), -0.5 + r * math.cos(a), -0.5 + 6.0 * j / H)))
        vs.append(row)
    for j in range(H):
        for i in range(W):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bm.to_mesh(me); bm.free()
    so = bpy.data.objects.new('skycard', me); link(so)
    # sky gradient: emission with a gradient by height
    m = bpy.data.materials.new('sky_grad'); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 3.2
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexcol('#FFE9C7'); ramp.color_ramp.elements[1].color = hexcol('#3E9BE0')
    ramp.color_ramp.elements.new(0.3).color = hexcol('#8CCBF2')
    nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.25
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    # camera-only sky cap above the card: hides the grey world when shots look up, adds no light
    me2 = bpy.data.meshes.new('skycap'); bm = bmesh.new(); vs = []
    for j in range(H + 1):
        row = []
        for i in range(W + 1):
            a = math.radians(-80 + 160 * i / W)
            r = 6.0 - 3.0 * j / H
            row.append(bm.verts.new((r * math.sin(a), -0.5 + r * math.cos(a), 5.4 + 9.0 * j / H)))
        vs.append(row)
    for j in range(H):
        for i in range(W):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bm.to_mesh(me2); bm.free()
    cap = bpy.data.objects.new('skycap', me2); link(cap)
    me2.materials.append(mat_emit('skycap', '#3E9BE0', 1.25))
    for attr in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(cap, attr, False)
    # camera-only sky behind the camera side, for reverse shots (same gradient, adds no light)
    me3 = bpy.data.meshes.new('skyback'); bm = bmesh.new(); vs = []
    for j in range(H + 1):
        row = []
        for i in range(W + 1):
            a = math.radians(95 + 170 * i / W)
            row.append(bm.verts.new((6.0 * math.sin(a), -0.5 + 6.0 * math.cos(a), -0.5 + 15.0 * j / H)))
        vs.append(row)
    for j in range(H):
        for i in range(W):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bm.to_mesh(me3); bm.free()
    back = bpy.data.objects.new('skyback', me3); link(back)
    me3.materials.append(m)
    for attr in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(back, attr, False)
    cloud = mat_clay('cloud', '#FFFFFF', rough=0.85, dent=0.15, sss=0.3)
    for ci, (cx, cz, s) in enumerate(((-0.9, 1.75, 0.7), (1.0, 2.25, 0.6), (0.1, 2.9, 0.5), (-1.9, 2.6, 0.6), (2.1, 1.6, 0.6))):
        ce = empty('cloud%d' % ci, (cx, 4.6, cz))
        for k in range(5):
            blob('cl%d_%d' % (ci, k), (0.35 * s * rnd.uniform(0.7, 1.1), 0.18 * s, 0.25 * s * rnd.uniform(0.8, 1.2)),
                 ((k - 2) * 0.28 * s, 0, rnd.uniform(-0.05, 0.12) * s), cloud, ce, 24, 14)
    # distant clay hills
    hill = mat_clay('hill', '#9CCF6A', rough=0.9, dent=0.4, scale=10)
    hill2 = mat_clay('hill2', '#B7DC85', rough=0.9, dent=0.4, scale=10)
    for hi, (hx, hy, sx, sz, hm) in enumerate(((-2.2, 3.6, 1.8, 0.8, hill), (1.9, 3.9, 2.2, 1.0, hill2), (0.0, 4.2, 2.6, 0.6, hill2))):
        blob('hill%d' % hi, (sx, 0.6, sz), (hx, hy, -0.2), hm, None, 48, 24)
    dress_set()
    return dict(ground=g, stump=st)


def ground_z(x, y):
    return 0.04 * math.sin(x * 1.3 + 0.4) * math.sin(y * 1.1) - 0.03 * (x * x + (y - 0.5) ** 2) * 0.15


# ---------------------------------------------------------------- scene
def new_scene(res=(540, 960), samples=24, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.fps = fps
    sc.view_settings.view_transform = 'AgX'
    for lk in ('AgX - Punchy', 'Punchy', 'AgX - Medium High Contrast'):
        try:
            sc.view_settings.look = lk; break
        except TypeError:
            pass
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = hexcol('#CFE8FA')
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    # warm key (sun, top-left), cool fill, warm rim
    key = bpy.data.lights.new('key', 'AREA'); key.energy = 260; key.size = 1.6; key.color = (1.0, 0.92, 0.8)
    ko = bpy.data.objects.new('key', key); link(ko); ko.location = (-1.8, -2.0, 2.6)
    ko.rotation_euler = (Vector((0, 0.3, 0.2)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 90; fill.size = 2.5; fill.color = (0.8, 0.88, 1.0)
    fo = bpy.data.objects.new('fill', fill); link(fo); fo.location = (2.2, -2.2, 1.2)
    fo.rotation_euler = (Vector((0, 0.3, 0.25)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    rim = bpy.data.lights.new('rim', 'AREA'); rim.energy = 160; rim.size = 1.0; rim.color = (1.0, 0.9, 0.75)
    ro = bpy.data.objects.new('rim', rim); link(ro); ro.location = (0.8, 1.8, 1.6)
    ro.rotation_euler = (Vector((0, 0.2, 0.25)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
    return sc


def camera(sc, loc, target, lens=50, fstop=2.8, focus=None):
    cam = bpy.data.objects.get('CAM')
    if cam is None:
        cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); link(cam); sc.camera = cam
        cam.data.sensor_width = 24; cam.data.clip_start = 0.01; cam.data.clip_end = 100
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus if focus else (Vector(target) - cam.location).length
    return cam


# ---------------------------------------------------------------- pop effects, scraps, text
def scrap(name, col, size=0.035, parent=None, loc=(0, 0, 0)):
    """a crinkled rubber scrap: bent thin blob"""
    ob = blob(name, (size, size * 0.6, size * 0.12), loc, mat_rubber('rub_' + col, col), parent, 16, 10, lumpy=0.25, seed=hash(name) & 0xfff)
    return ob


def puff(name, scale=0.12):
    """white cotton-wool puff (the clay-film 'pop' cloud)"""
    root = empty(name)
    cot = mat_clay('cotton', '#FFFFFF', rough=0.95, dent=0.5, scale=25, sss=0.3)
    rnd = random.Random(hash(name) & 0xfff)
    for i in range(9):
        a = rnd.uniform(0, 6.28); b = rnd.uniform(-1, 1)
        d = Vector((math.cos(a) * math.sqrt(1 - b * b), math.sin(a) * math.sqrt(1 - b * b), b))
        blob(name + '_%d' % i, (scale * 0.45,) * 3, d * scale * 0.6, cot, root, 16, 10, lumpy=0.15, seed=i + 3)
    return root


def text3d(name, body, size=0.3, col='#FFD34D', font=None, extrude=0.03, bevel=0.012):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body
    if font:
        cu.font = bpy.data.fonts.load(font)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 4
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(name, cu); link(ob)
    cu.materials.append(mat_clay('txt_' + col, col, dent=0.25, scale=12))
    ob.rotation_euler = (math.radians(90), 0, 0)
    return ob


# ---------------------------------------------------------------- expressive extras: brows and mouth shapes
def add_brows(P, name, head, eye_locs, r, col, length=0.035, thick=0.006):
    """clay brow sausages above each eye, on pivots: raise (z) and tilt (inner end up = worried)"""
    m = mat_clay(name + '_brow', col, dent=0.2)
    for side, (x, y, z) in (('L', eye_locs[0]), ('R', eye_locs[1])):
        piv = empty(name + '_brow' + side, (x, y - r * 0.35, z + r * 1.25), head)
        cu = tube_curve(name + '_browc' + side, [Vector((-length / 2, 0, -0.003)), Vector((0, 0, 0.004)), Vector((length / 2, 0, -0.003))],
                        thick, m, piv, taper=[0.6, 1.0, 0.6])
        P['brow' + side] = piv


def add_mouths(P, name, head, loc, size=0.022):
    dark = mat_gloss('mouth_dark', '#3A1F1A', 0.3, 0.3)
    inside = mat_clay('mouth_in', '#C9566A', dent=0.1)
    o = empty(name + '_mouthO', loc, head)
    blob(name + '_mouthOrim', (size * 0.75, size * 0.35, size), (0, 0, 0), dark, o, 20, 12)
    blob(name + '_mouthOin', (size * 0.55, size * 0.3, size * 0.8), (0, -size * 0.12, -size * 0.05), inside, o, 20, 12)
    P['mouthO'] = o


def dress_set(seed=5):
    """richer tabletop: lollipop clay trees, bushes, toadstools, pebbles, near-camera flowers for depth"""
    rnd = random.Random(seed)
    leaf = mat_clay('leaf', '#4FAE4A', rough=0.8, dent=0.45, scale=7, var=0.1)
    leaf2 = mat_clay('leaf2', '#6CC35A', rough=0.8, dent=0.45, scale=7, var=0.1)
    bark = mat_clay('bark', '#8A5A3B', dent=0.5, scale=6)
    for i, (x, y, h, s, lm) in enumerate(((-1.35, 1.9, 0.9, 0.45, leaf), (1.95, 2.4, 1.1, 0.55, leaf2), (-0.55, 2.9, 0.8, 0.4, leaf2),
                                          (0.6, 3.1, 0.75, 0.38, leaf), (2.0, 1.4, 0.7, 0.35, leaf), (-2.1, 1.3, 0.8, 0.42, leaf2))):
        z = ground_z(x, y)
        tr = empty('tree%d' % i, (x, y, z))
        tube_curve('trunk%d' % i, [Vector((0, 0, 0)), Vector((0.02, 0, h * 0.5)), Vector((-0.01, 0, h))], 0.045 * s / 0.45, bark, tr,
                   taper=[1.4, 1.0, 0.8])
        for k in range(5):
            blob('crown%d_%d' % (i, k), (s * rnd.uniform(0.55, 0.75),) * 2 + (s * rnd.uniform(0.5, 0.7),),
                 (rnd.uniform(-0.25, 0.25) * s, rnd.uniform(-0.2, 0.2) * s, h + rnd.uniform(-0.05, 0.25) * s), lm, tr, 28, 16,
                 lumpy=0.06, seed=i * 10 + k)
    for i in range(10):
        x = rnd.uniform(-2.0, 2.0); y = rnd.uniform(0.9, 2.2)
        if abs(x) < 0.5 and y < 1.2:
            continue
        b = empty('bush%d' % i, (x, y, ground_z(x, y)))
        for k in range(4):
            blob('bush%d_%d' % (i, k), (0.12 * rnd.uniform(0.8, 1.3),) * 2 + (0.1,), (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.05, 0.05), 0.07),
                 leaf if k % 2 else leaf2, b, 20, 12, lumpy=0.08, seed=i * 7 + k)
    cap = mat_clay('cap', '#E8443A', dent=0.3); dot = mat_clay('dot', '#FFF8EC', dent=0.1); stem = mat_clay('stem', '#F4E9D4', dent=0.2)
    for i, (x, y, s) in enumerate(((-0.85, 0.55, 1.0), (-0.95, 0.7, 0.7), (1.05, 0.15, 0.9), (0.95, 0.85, 0.6))):
        m = empty('shroom%d' % i, (x, y, ground_z(x, y)))
        blob('shst%d' % i, (0.018 * s, 0.018 * s, 0.04 * s), (0, 0, 0.035 * s), stem, m, 16, 10)
        blob('shcap%d' % i, (0.05 * s, 0.05 * s, 0.03 * s), (0, 0, 0.075 * s), cap, m, 24, 12)
        for kk in range(5):
            a = kk * 1.256
            blob('shdot%d_%d' % (i, kk), (0.008 * s,) * 2 + (0.004 * s,), (0.03 * s * math.cos(a), 0.03 * s * math.sin(a), 0.093 * s), dot, m, 10, 6)
    peb = mat_clay('pebble', '#C9C2B5', dent=0.3)
    for i in range(22):
        x = rnd.uniform(-1.4, 1.4); y = rnd.uniform(-1.0, 1.2)
        if abs(x) < 0.75 and -0.3 < y < 0.6:
            continue
        s = rnd.uniform(0.012, 0.03)
        blob('peb%d' % i, (s * 1.3, s, s * 0.6), (x, y, ground_z(x, y) + s * 0.3), peb, None, 14, 8, lumpy=0.1, seed=i)
    # foreground flowers close to camera (soft in depth of field, sit in the lower UI band)
    petal = mat_clay('petal', '#FFFDF5', dent=0.2); pink = mat_clay('petal_pink', '#FF9EC4', dent=0.2)
    yolk = mat_clay('yolk', '#FFC93C', dent=0.2); green = mat_clay('felt_grass2', '#5FA23E')
    for i, (x, y) in enumerate(((-0.55, -1.05), (0.45, -1.2), (-0.15, -1.45), (0.75, -0.85), (-0.85, -0.8))):
        z = ground_z(x, y)
        fl = empty('ffl%d' % i, (x, y, z + 0.1))
        pm = pink if i % 2 else petal
        for kk in range(6):
            a = kk * math.pi / 3
            blob('ffp%d_%d' % (i, kk), (0.035, 0.018, 0.008), (0.038 * math.cos(a), 0.038 * math.sin(a), 0), pm, fl, 16, 8, rot=(0, 0, a))
        blob('ffy%d' % i, (0.022, 0.022, 0.014), (0, 0, 0.006), yolk, fl, 16, 8)
        fl.rotation_euler = (math.radians(-35), 0, rnd.uniform(-0.5, 0.5))
        tube_curve('ffs%d' % i, [Vector((0, 0, 0)), Vector((0, 0, -0.1))], 0.005, green).location = (x, y, z + 0.1)

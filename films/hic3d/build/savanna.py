"""The one world of HIC! in 3D: bright savanna afternoon (blue sky, white clouds, lime grass, one
acacia, a puddle) that can slide to a warm sunset and to night. Z up, ground z = 0.
Giffy stands at the origin facing +X; the camera looks from -Y."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from common import hexcol
import giffy
from giffy import hid
from giffy import mat_toon, ellipsoid, tube, outline, assign, _obj

TREE = Vector((0.68, 0.06, 0.0))     # acacia trunk base (plan section 2)
PUDDLE = Vector((0.42, -0.46, 0.0))  # puddle centre
PUD_R = (0.29, 0.36)
SUN_DAY = Vector((0.81, 2.5, 2.85))
SUN_R = 0.31


def mat_sky_world(sc):
    w = bpy.data.worlds.new('HIC_sky'); sc.world = w
    w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes, nt.links
    bg = N['Background']
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    L.new(sep.outputs['Z'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    return w, ramp, bg


def sky_colors(ramp, sunset=0.0, night=0.0):
    """Generated Z of the world goes 0 (down) .. 1 (up); horizon at 0.5."""
    def mix(a, b, k):
        A = hexcol(a) if isinstance(a, str) else a
        B = hexcol(b) if isinstance(b, str) else b
        return tuple(A[i] + (B[i] - A[i]) * k for i in range(4))
    day = ['#C9EBFF', '#9AD6FA', '#5CB8F2', '#2F9BE6']
    dusk = ['#FFD27A', '#FF9A55', '#F06A8C', '#7A5BC9']
    nite = ['#3A3F8F', '#2C2F74', '#1F2260', '#14174A']
    cols = [mix(mix(day[i], dusk[i], sunset), nite[i], night) for i in range(4)]
    cr = ramp.color_ramp
    while len(cr.elements) < 4:
        cr.elements.new(0.5)
    for e, pos, c in zip(cr.elements, (0.0, 0.07, 0.22, 0.55), cols):
        e.position = pos; e.color = c


def cloud(name, c, s=1.0, coll=None, mat=None):
    puffs = [(-0.9, 0, 0.1, 0.55), (-0.35, 0, 0.35, 0.68), (0.35, 0, 0.38, 0.64), (0.92, 0, 0.1, 0.5), (0.0, 0, 0.0, 0.75)]
    bm = bmesh.new()
    for x, y, z, r in puffs:
        t = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
        bmesh.ops.transform(bm, matrix=Matrix.Diagonal((1, 0.6, 0.8, 1)), verts=t['verts'])
        bmesh.ops.translate(bm, verts=t['verts'], vec=(x, y, z))
    o = _obj(name, bm, coll=coll)
    o.location = c; o.scale = (s, s, s)
    assign(o, mat); outline(o, 0.03)
    return o


def build(sc):
    col = bpy.data.collections.new('Savanna'); sc.collection.children.link(col)
    w, ramp, bg = mat_sky_world(sc)
    sky_colors(ramp)
    M = {
        'grass': mat_toon('S_grass', '#B9DA34', rough=0.9, spec=0.1, sss=0),
        'hill': mat_toon('S_hill', '#8CCB4A', rough=0.9, spec=0.1, sss=0),
        'bush': mat_toon('S_bush', '#6FB43C', rough=0.9, spec=0.1, sss=0),
        'tuft': mat_toon('S_tuft', '#5FA82E', rough=0.9, spec=0.1, sss=0),
        'bark': mat_toon('S_bark', '#A0592E', rough=0.8, sss=0),
        'leaf1': mat_toon('S_leaf1', '#4FA83A', rough=0.85, sss=0),
        'leaf2': mat_toon('S_leaf2', '#7CC64A', rough=0.85, sss=0),
        'cloud': mat_toon('S_cloud', '#FFFFFF', rough=0.9, spec=0.1, sss=0.0, emit=0.25),
        'water': mat_toon('S_water', '#7CCBF0', rough=0.03, spec=0.8, sss=0, coat=1.0),
        'sun': mat_toon('S_sun', '#FFD43B', rough=0.9, emit=1.6, sss=0),
        'sunface': mat_toon('S_sunface', '#8A4A10', rough=0.9, sss=0),
        'suncheek': mat_toon('S_suncheek', '#FF8FA0', rough=0.9, emit=0.6, sss=0),
    }
    # ground: a big disc, with soft hills behind (crest at Y 1.8-2.4)
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=40, fill_type='NGON', location=(0, 0, 0))
    gr = bpy.context.object; gr.name = 'S_ground'
    for c in gr.users_collection: c.objects.unlink(gr)
    col.objects.link(gr); assign(gr, M['grass'])
    for i, (x, y, sx, sy, sz) in enumerate(((-2.6, 2.3, 1.6, 0.5, 0.42), (-0.9, 2.1, 1.3, 0.45, 0.30), (0.6, 2.4, 1.5, 0.5, 0.55),
                                             (2.2, 2.0, 1.2, 0.45, 0.28), (3.8, 2.3, 1.6, 0.5, 0.45), (-4.4, 2.2, 1.6, 0.5, 0.35),
                                             (1.6, 4.5, 3.5, 1.0, 0.9), (-2.0, 5.0, 3.8, 1.0, 1.1), (5.5, 4.8, 3.0, 1.0, 0.8))):
        h = ellipsoid(f'S_hill{i}', (x, y, -0.02), (sx, sy, sz), seg=48, rings=16, coll=col)
        assign(h, M['hill']); outline(h, 0.012)
    for i, x in enumerate((-1.2, -0.84, -0.04, 0.32, 1.12, -2.1, 1.9)):
        r = 0.12 + 0.06 * ((i * 7) % 3) / 2
        b = ellipsoid(f'S_bush{i}', (x, 1.45 + 0.1 * (i % 2), r * 0.35), (r * 1.25, r, r * 0.75), seg=28, rings=10, coll=col)
        assign(b, M['bush']); outline(b, 0.008)
    # grass tufts (little three-blade clumps), clear of hooves, puddle and trunk
    import random
    rnd = random.Random(7)
    n = 0
    while n < 24:
        x = rnd.uniform(-1.6, 1.6); y = rnd.choice((rnd.uniform(-1.6, -0.9), rnd.uniform(0.5, 1.2)))
        if (Vector((x, y, 0)) - PUDDLE).length < 0.55 or abs(x - TREE.x) < 0.2 and abs(y - TREE.y) < 0.3:
            continue
        n += 1
        for k, a in enumerate((-0.45, 0, 0.45)):
            p0 = Vector((x + (k - 1) * 0.022, y, 0)); p1 = p0 + Vector((math.sin(a) * 0.035, 0, 0.07 + 0.02 * (k == 1)))
            t = tube(f'S_tuft{n}_{k}', [p0, (p0 + p1) / 2 + Vector((0, 0, 0.005)), p1], [0.011, 0.008, 0.002], seg=6, coll=col, caps=False)
            assign(t, M['tuft'])
    # acacia: a slim trunk standing in his head's plane (the bonk surface), a bough back to the canopy
    T = TREE
    tr = tube('S_trunk', [T + Vector((0, 0, -0.05)), T + Vector((0, 0, 0.9)), T + Vector((0.0, 0, 1.75)), T + Vector((0.08, 0.15, 1.95))],
              [0.08, 0.062, 0.058, 0.05], seg=18, coll=col)
    assign(tr, M['bark']); outline(tr, 0.008)
    bough = tube('S_bough', [T + Vector((0.05, 0.12, 1.9)), T + Vector((0.25, 0.45, 2.1)), Vector((1.15, 0.85, 2.18))], [0.05, 0.04, 0.035], seg=12, coll=col)
    assign(bough, M['bark']); outline(bough, 0.006)
    b2 = tube('S_bough2', [T + Vector((0.0, 0.1, 1.85)), T + Vector((-0.15, 0.4, 2.05)), Vector((0.7, 0.8, 2.2))], [0.035, 0.03, 0.025], seg=10, coll=col)
    assign(b2, M['bark']); outline(b2, 0.006)
    canopy = []
    for i, (cx, cy, cz, sx, sy, sz, m) in enumerate(((1.15, 0.85, 2.30, 0.60, 0.50, 0.20, 'leaf1'), (0.78, 0.8, 2.47, 0.3, 0.27, 0.13, 'leaf2'),
                                                     (1.17, 0.75, 2.52, 0.33, 0.3, 0.14, 'leaf2'), (1.5, 0.82, 2.45, 0.28, 0.25, 0.12, 'leaf2'))):
        c = ellipsoid(f'S_canopy{i}', (cx, cy, cz), (sx, sy, sz), seg=40, rings=14, coll=col)
        assign(c, M[m]); outline(c, 0.01); canopy.append(c)
    # Leaf B twig: from the fork forward and left (its tip is set per frame)
    # puddle: a shallow basin; the water is a thin glossy lens (the reflection is a real head below it)
    pd = ellipsoid('S_puddle', PUDDLE + Vector((0, 0, -0.004)), (PUD_R[0], PUD_R[1], 0.004), seg=48, rings=8, coll=col)
    wm = M['water']
    assign(pd, wm); outline(pd, 0.008)
    # clouds: placed so that from the WIDE camera they sit where the 2D clouds were
    clouds = []
    camw = Vector((-0.51, -8.97, 1.69)); tgt = Vector((0.12, 0, 1.22))
    for i, (x, z, s_) in enumerate(((-0.80, 2.48, 0.7), (0.68, 2.82, 0.55), (0.12, 2.20, 0.45), (-1.32, 3.12, 0.6), (1.08, 1.72, 0.5))):
        y = 6.0 + i * 0.6
        k = (y - camw.y) / (0 - camw.y)
        p = camw + (Vector((x, 0, z)) - camw) * k
        clouds.append(cloud(f'S_cloud{i}', p, s_ * 0.33 * k, coll=col, mat=M['cloud']))
    # the pillow cloud (pink at sunset), drifts in for the button
    pc = cloud('S_pillow', Vector((-1.37, 0.34, 1.07)), 0.3, coll=col, mat=mat_toon('S_pillowmat', '#FFE0E8', rough=0.9, spec=0.1, sss=0.0, emit=0.2))
    pc.scale = (0.3 * 0.74 / 0.78, 0.45 / 0.6 * 0.3, 0.33 / 0.75 * 0.3 * 1.2)
    # the sun: a glowing disc with a face, facing -Y
    sun = bpy.data.objects.new('S_sunrig', None); col.objects.link(sun)
    sunsc = bpy.data.objects.new('S_sunscale', None); col.objects.link(sunsc); sunsc.parent = sun
    sunsc.scale = (SUN_R, SUN_R, SUN_R)
    sd = ellipsoid('S_sundisc', (0, 0, 0), (1.0, 0.18, 1.0), seg=48, rings=12, coll=col)
    assign(sd, M['sun']); outline(sd, 0.035); sd.parent = sunsc
    face = {}
    for s in (-1, 1):
        a = tube(f'S_sunlid{s}', [Vector((s * 0.36 + x * 0.17, -0.2, 0.12 - 0.06 * math.cos(x * 1.3))) for x in [i / 6 - 1 for i in range(13)]], [0.035] * 13, seg=8, coll=col)
        assign(a, M['sunface']); a.parent = sunsc; face.setdefault('sleepy', []).append(a)
        ck = ellipsoid(f'S_suncheek{s}', (s * 0.55, -0.19, -0.18), (0.14, 0.02, 0.09), seg=16, rings=8, coll=col)
        assign(ck, M['suncheek']); ck.parent = sunsc; face.setdefault('cheek', []).append(ck)
        ow = tube(f'S_sunow{s}', [Vector((s * (0.5 - 0.25 * abs(x)), -0.2, 0.15 + 0.12 * x)) for x in (-1, 0, 1)], [0.035] * 3, seg=8, coll=col)
        assign(ow, M['sunface']); ow.parent = sunsc; face.setdefault('ow', []).append(ow)
        pk = ellipsoid(f'S_sunpeek{s}', (s * 0.33, -0.2, 0.1), (0.09, 0.02, 0.11), seg=16, rings=8, coll=col)
        assign(pk, M['sunface']); pk.parent = sunsc; face.setdefault('peek', []).append(pk)
    sm = tube('S_sunsmile', [Vector((x * 0.22, -0.2, -0.28 - 0.09 * math.cos(x * 1.3))) for x in [i / 6 - 1 for i in range(13)]], [0.035] * 13, seg=8, coll=col)
    assign(sm, M['sunface']); sm.parent = sunsc; face['smile'] = [sm]
    om = ellipsoid('S_sunO', (0, -0.2, -0.3), (0.11, 0.02, 0.14), seg=16, rings=8, coll=col)
    assign(om, M['sunface']); om.parent = sunsc; face['o'] = [om]
    rays = []
    for i in range(12):
        a = i * math.pi / 6
        r = tube(f'S_ray{i}', [Vector((math.cos(a) * 1.18, 0, math.sin(a) * 1.18)), Vector((math.cos(a) * 1.42, 0, math.sin(a) * 1.42))], [0.06, 0.045], seg=8, coll=col)
        assign(r, M['sun']); r.parent = sunsc; rays.append(r)
    # lights: key sun + soft fill
    key = bpy.data.objects.new('L_key', bpy.data.lights.new('L_key', 'SUN')); col.objects.link(key)
    key.data.energy = 3.4; key.data.angle = math.radians(10)
    key.rotation_euler = Vector((0.35, 0.60, -0.72)).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.objects.new('L_fill', bpy.data.lights.new('L_fill', 'SUN')); col.objects.link(fill)
    fill.data.energy = 0.6; fill.data.angle = math.radians(40); fill.data.use_shadow = False
    fill.rotation_euler = (math.radians(70), 0, math.radians(150))
    S = {'col': col, 'world': w, 'ramp': ramp, 'bg': bg, 'M': M, 'clouds': clouds, 'sun': sun, 'sunscale': sunsc, 'sunface': face,
         'rays': rays, 'key': key, 'fill': fill, 'canopy': canopy, 'puddle': pd, 'trunk': tr, 'pillow': pc,
         'cloud_home': [c.location.copy() for c in clouds]}
    set_sky(S)
    return S


def set_sky(S, sunset=0.0, night=0.0, sun_pos=tuple(SUN_DAY), sun_face='sleepy', sun_scale=1.0, sun_rot=0.0, sun_squash=0.0, t=0.0):
    sky_colors(S['ramp'], sunset, night)
    S['bg'].inputs['Strength'].default_value = 1.0 - 0.45 * night
    k = S['key'].data
    day, dusk = Vector(hexcol('#FFF6E0')[:3]), Vector(hexcol('#FFE2C4')[:3])
    c = day.lerp(dusk, sunset)
    k.color = c.lerp(Vector(hexcol('#9AA8FF')[:3]), night)
    k.energy = 3.4 * (1 - 0.65 * night)
    S['fill'].data.color = Vector(hexcol('#BFD8FF')[:3]).lerp(Vector(hexcol('#FFE0E8')[:3]), sunset)
    s = S['sun']
    if sun_pos is None:
        hid(s, True)
        for o in s.children_recursive:
            hid(o, True)
        return
    for o in s.children_recursive:
        hid(o, False)
    s.location = sun_pos
    s.rotation_euler = (0, sun_rot, 0)
    s.scale = (sun_scale * (1 + sun_squash), sun_scale, sun_scale * (1 - sun_squash * 0.6))
    for c, h in zip(S['clouds'], S['cloud_home']):
        c.location = h + Vector((t * 0.009 * (1 + 0.1 * S['clouds'].index(c)), 0, 0))
    for name, objs in S['sunface'].items():
        show = name == sun_face or (name == 'smile' and sun_face == 'sleepy') or (name == 'cheek' and sun_face in ('sleepy', 'peek')) \
            or (name == 'o' and sun_face == 'ow')
        if name == 'smile' and sun_face == 'peek':
            show = True
        for o in objs:
            hid(o, not show)
    for i, r in enumerate(S['rays']):
        r.rotation_euler = (0, t * 0.4, 0)

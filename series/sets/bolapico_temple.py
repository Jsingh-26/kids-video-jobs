"""The Bola and Pico series world: a sunny jungle temple clearing, built once and reused by every 3D episode.
Matches films/egg/set.js (EGG! 2D): sandy clearing with tufts and pebbles, an old sandstone temple wall with a
broken top, carved squares and vines, the stone arch (two pillars and a thick carved lintel with a sun ring),
the carved stone ball (the same size as a curled Bola), far jungle canopy, big corner leaves, warm sky.
Z up, ground z = 0, 1 unit = 1 m (Bola's shell 0.44 m across, Pico 0.75 m). 16:9, the series format.

Markers: MK_stage, MK_ball, MK_arch, MK_arch_under (Bola walks under it, seated Pico does not), MK_wall.
Camera presets: CAM_wide, CAM_mid, CAM_arch.
Use: import bolapico_temple as BT; S = BT.build(bpy.context.scene)   or append collection 'BolaPicoTemple'
from series/sets/bolapico-temple.blend.  Make the library + stills: python3 series/sets/bolapico_temple.py OUT_DIR
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import stage  # noqa: F401
import bpy, bmesh
from mathutils import Vector, Matrix
from common import hexcol
from toon import mat_toon, outline, ellipsoid, tube, loft, assign, empty, _obj
import savanna as HIC

PAL = {'sand': '#E8C287', 'sandDk': '#D29D5C', 'block': '#E2BE82', 'blockFar': '#CDA86E', 'lintel': '#E8C88C', 'carve': '#B48F5A',
       'vine': '#5E9E3C', 'leaf': '#7FBF4D', 'leafBig': '#4E9A3A', 'leafVein': '#2F6E25', 'jungle1': '#A7D477', 'jungle2': '#86C25E',
       'tuft': '#5E9E3C', 'stone': '#B9B2A2', 'stoneBand': '#857E6E', 'moss': '#7FBF4D', 'sun': '#FFD43B', 'ray': '#FFC83D', 'cloud': '#FFFFFF'}
SKY = ['#FFF0C8', '#CDEBF5', '#8ED0F4', '#5FB4EC']
STAGE = Vector((0, 0, 0))
BALL = Vector((-1.55, 0.15, 0))
ARCH = Vector((1.75, 0.45, 0))          # centre of the arch opening, on the ground
WALL_Y = 2.2
R_BALL = 0.22


def M_(n):
    return mat_toon('TP_' + n, PAL[n], rough=0.85, spec=0.12, sss=0, emit=1.4 if n == 'sun' else 0.25 if n == 'cloud' else 0.0)


def block(col, name, c, size, mat, bev=0.025, ol=0.008):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((size[0] * 2, size[1] * 2, size[2] * 2, 1)), verts=bm.verts)
    o = _obj(name, bm, smooth=False, coll=col)
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'NONE'
    o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    assign(o, mat); outline(o, ol)
    return o


def carve_square(col, name, c, s, mat, normal_y=-1):
    """A carved square-in-square glyph on a face that looks toward -Y."""
    for k, (w, d) in enumerate(((s, 0.012), (s * 0.45, 0.02))):
        pts = [Vector((-w, 0, -w * 0.7)), Vector((w, 0, -w * 0.7)), Vector((w, 0, w * 0.7)), Vector((-w, 0, w * 0.7)), Vector((-w, 0, -w * 0.7))]
        t = tube(f'{name}{k}', [c + p + Vector((0, normal_y * 0.004, 0)) for p in pts], [0.007] * 5, seg=6, coll=col, caps=False)
        assign(t, mat)


def world(sc):
    w = bpy.data.worlds.new('TP_sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes, nt.links
    bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    while len(cr.elements) < 4:
        cr.elements.new(0.5)
    for e, pos, c in zip(cr.elements, (0.0, 0.04, 0.12, 0.35), SKY):
        e.position = pos; e.color = hexcol(c)
    L.new(sep.outputs['Z'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], bg.inputs['Color'])
    return w, bg


def build(sc):
    col = bpy.data.collections.new('BolaPicoTemple'); sc.collection.children.link(col)
    w, bg = world(sc)
    M = {k: M_(k) for k in PAL}
    S = {'col': col, 'M': M, 'world': w}
    # sandy ground with a soft darker ring under the far wall
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=50, fill_type='NGON', location=(0, 0, 0))
    gr = bpy.context.object; gr.name = 'TP_ground'
    for c in gr.users_collection:
        c.objects.unlink(gr)
    col.objects.link(gr); assign(gr, M['sand'])
    # far jungle: two rows of rounded canopy bumps
    rnd = random.Random(5)
    for row, (y, m, hmin, hmax) in enumerate(((5.5, 'jungle1', 1.6, 2.4), (4.2, 'jungle2', 1.0, 1.6))):
        x = -8.0
        while x < 8.0:
            r = rnd.uniform(0.7, 1.1)
            h = ellipsoid(f'TP_jungle{row}_{int(x * 10)}', (x, y + rnd.uniform(-0.2, 0.2), rnd.uniform(hmin, hmax) * 0.55), (r, 0.6, rnd.uniform(hmin, hmax) * 0.6), seg=32, rings=14, coll=col)
            assign(h, M[m]); outline(h, 0.012)
            x += r * 1.25
    # the old temple wall: three courses of blocks, a broken top, carved squares, vines
    for r_ in range(4):
        x = -6.0 + (0.3 if r_ % 2 else 0.0)
        while x < 6.0:
            top_h = 3 if (int((x + 6) / 1.6) * 7) % 5 else 4
            if r_ < top_h:
                block(col, f'TP_wall{r_}_{int(x * 10)}', Vector((x, WALL_Y, 0.17 + r_ * 0.34)), (0.296, 0.2, 0.168), M['block'], bev=0.03, ol=0.006)
                if rnd.random() > 0.86:
                    carve_square(col, f'TP_glyph{r_}_{int(x * 10)}', Vector((x, WALL_Y - 0.205, 0.17 + r_ * 0.34)), 0.11, M['carve'])
            x += 0.6
    for i, x in enumerate((-4.7, -2.3, 0.4, 3.2, 5.0)):
        n = 7; pts = [Vector((x + math.sin(k * 1.3 + x) * 0.04, WALL_Y - 0.22, 0.98 - k * 0.14)) for k in range(n)]
        v = tube(f'TP_vine{i}', pts, [0.012] * n, seg=6, coll=col); assign(v, M['vine'])
        for k in range(1, n - 1):
            lf = ellipsoid(f'TP_vleaf{i}_{k}', pts[k] + Vector((0.05 if k % 2 else -0.05, -0.01, 0)), (0.05, 0.012, 0.03), seg=16, rings=8, coll=col)
            assign(lf, M['leaf']); outline(lf, 0.004)
    # the arch: two pillars + thick carved lintel; opening 0.64 m wide, underside 0.55 m (Bola walks under, seated Pico does not)
    A = ARCH
    for s in (-1, 1):
        px = A.x + s * (0.32 + 0.1)
        for k in range(3):
            block(col, f'TP_pillar{s}_{k}', Vector((px, A.y, 0.1 + k * 0.17 + 0.005)), (0.1, 0.12, 0.085), M['block'], bev=0.02, ol=0.006)
    lin = block(col, 'TP_lintel', Vector((A.x, A.y, 0.55 + 0.295)), (0.56, 0.14, 0.295), M['lintel'], bev=0.03, ol=0.008)
    block(col, 'TP_lintelcap1', Vector((A.x, A.y, 1.176)), (0.6, 0.15, 0.036), M['block'], bev=0.012, ol=0.006)
    block(col, 'TP_lintelcap2', Vector((A.x, A.y, 1.256)), (0.5, 0.13, 0.044), M['lintel'], bev=0.014, ol=0.006)
    block(col, 'TP_lintelcap3', Vector((A.x, A.y, 1.36)), (0.39, 0.12, 0.06), M['block'], bev=0.016, ol=0.006)
    fy = A.y - 0.145
    ring = [Vector((A.x + 0.124 * math.cos(2 * math.pi * k / 40), fy, 0.85 + 0.124 * math.sin(2 * math.pi * k / 40))) for k in range(41)]
    t = tube('TP_sunring', ring, [0.009] * 41, seg=6, coll=col, caps=False); assign(t, M['carve'])
    for i in range(12):
        a = i * math.pi / 6
        t = tube(f'TP_sunray{i}', [Vector((A.x + math.cos(a) * 0.148, fy, 0.85 + math.sin(a) * 0.148)), Vector((A.x + math.cos(a) * 0.18, fy, 0.85 + math.sin(a) * 0.18))], [0.008] * 2, seg=6, coll=col)
        assign(t, M['carve'])
    for dx in (-0.44, -0.26, 0.26, 0.44):
        carve_square(col, f'TP_lglyph{dx}', Vector((A.x + dx, fy - 0.002, 0.85)), 0.05, M['carve'])
    for dx, z in ((-0.2, 1.42), (0.35, 1.24)):
        ms = ellipsoid(f'TP_moss{dx}', (A.x + dx, A.y - 0.02, z), (0.18, 0.15, 0.03), seg=24, rings=10, coll=col); assign(ms, M['moss']); outline(ms, 0.005)
    # the carved stone ball (same as a curled Bola), moss on top
    ball = empty(col, 'TP_ballgrp', None, BALL + Vector((0, 0, R_BALL)))
    sb = ellipsoid('TP_stoneball', (0, 0, 0), (R_BALL,) * 3, seg=56, rings=28, coll=col); assign(sb, M['stone']); outline(sb, 0.008); sb.parent = ball
    for i, x in enumerate((-42, -14, 14, 42, -86, 86)):
        x = x / 500.0; rr = math.sqrt(R_BALL ** 2 - x * x) * 1.004
        pts = [Vector((x, rr * math.cos(2 * math.pi * k / 64), rr * math.sin(2 * math.pi * k / 64))) for k in range(65)]
        b = tube(f'TP_ballband{i}', pts, [0.004] * 65, seg=8, coll=col, caps=False); assign(b, M['stoneBand']); b.parent = ball
    mo = ellipsoid('TP_ballmoss', (0, 0, R_BALL * 0.86), (R_BALL * 0.62, R_BALL * 0.58, R_BALL * 0.22), seg=32, rings=12, coll=col)
    assign(mo, M['moss']); mo.parent = ball
    # pebbles, tufts
    for i in range(26):
        x = rnd.uniform(-4, 4); y = rnd.uniform(-1.6, 1.2)
        if (Vector((x, y, 0)) - STAGE).length < 0.6:
            continue
        p = ellipsoid(f'TP_pebble{i}', (x, y, 0.008), (0.05, 0.035, 0.016), seg=16, rings=8, coll=col); assign(p, M['sandDk']); outline(p, 0.004)
    n = 0
    while n < 40:
        x = rnd.uniform(-4.5, 4.5); y = rnd.uniform(-1.8, 1.4); pt = Vector((x, y, 0))
        if (pt - STAGE).length < 0.7 or (pt - BALL).length < 0.5 or abs(x - ARCH.x) < 0.7 and abs(y - ARCH.y) < 0.3:
            continue
        n += 1
        for k, a in enumerate((-0.35, 0, 0.35)):
            p0 = pt + Vector(((k - 1) * 0.02, 0, 0)); p1 = p0 + Vector((math.sin(a) * 0.05, 0, 0.06 + 0.015 * (k == 1)))
            t = tube(f'TP_tuft{n}_{k}', [p0, (p0 + p1) / 2, p1], [0.01, 0.007, 0.002], seg=6, coll=col, caps=False); assign(t, M['tuft'])
    # big jungle leaves at the edges of the clearing
    for i, (x, y, rot, s) in enumerate(((-3.6, -0.6, -0.4, 1.0), (-3.2, -0.9, 0.3, 0.8), (3.9, -0.4, 0.5, 1.0), (3.5, -0.8, -0.2, 0.85), (-2.6, 1.1, 0.1, 0.9), (2.9, 1.2, -0.3, 0.9))):
        piv = empty(col, f'TP_leafpiv{i}', None, (x, y, 0)); piv.rotation_euler = (0, rot, 0)
        secs = [(Vector((0, 0, 0.0)), 0.02 * s, 0.01), (Vector((0.06, 0, 0.3)) * s, 0.13 * s, 0.012), (Vector((0.04, 0, 0.55)) * s, 0.14 * s, 0.012),
                (Vector((0, 0, 0.72)) * s, 0.06 * s, 0.01)]
        lf = loft(f'TP_bigleaf{i}', secs, seg=16, coll=col); assign(lf, M['leafBig']); outline(lf, 0.008); lf.parent = piv
        lf.rotation_euler = (0, 0, math.radians(90))
        vn = tube(f'TP_leafvein{i}', [Vector((0, -0.016, 0.02)) * 1, Vector((-0.016, 0.04 * s, 0.3 * s)), Vector((-0.016, 0, 0.66 * s))], [0.006] * 3, seg=6, coll=col)
        assign(vn, M['leafVein']); vn.parent = piv
    # sky: clouds + a plain warm sun with rays
    for i, (x, y, z, s) in enumerate(((-2.6, 9, 3.6, 0.6), (2.2, 10, 4.4, 0.5), (5.6, 9.5, 3.3, 0.55))):
        HIC.cloud(f'TP_cloud{i}', Vector((x, y, z)), s, coll=col, mat=M['cloud'])
    sun = empty(col, 'TP_sun', None, (-4.6, 9.5, 5.2))
    sd = ellipsoid('TP_sundisc', (0, 0, 0), (0.62, 0.1, 0.62), seg=48, rings=12, coll=col); assign(sd, M['sun']); outline(sd, 0.03); sd.parent = sun
    for i in range(12):
        a = i * math.pi / 6
        r = tube(f'TP_ray{i}', [Vector((math.cos(a) * 0.74, 0, math.sin(a) * 0.74)), Vector((math.cos(a) * 0.9, 0, math.sin(a) * 0.9))], [0.04, 0.03], seg=8, coll=col)
        assign(r, M['ray']); r.parent = sun
    # lights: warm key from the top left (the 2D sun glow), cool soft fill
    key = bpy.data.objects.new('TP_key', bpy.data.lights.new('TP_key', 'SUN')); col.objects.link(key)
    key.data.energy = 3.6; key.data.angle = math.radians(10); key.data.color = hexcol('#FFF0D6')[:3]
    key.rotation_euler = Vector((0.45, 0.55, -0.7)).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.objects.new('TP_fill', bpy.data.lights.new('TP_fill', 'SUN')); col.objects.link(fill)
    fill.data.energy = 0.6; fill.data.angle = math.radians(40); fill.data.use_shadow = False; fill.data.color = hexcol('#CFE6FF')[:3]
    fill.rotation_euler = (math.radians(70), 0, math.radians(150))
    bg.inputs['Strength'].default_value = 1.0
    for nm, p in (('stage', STAGE), ('ball', BALL), ('arch', ARCH), ('arch_under', ARCH + Vector((0, 0, 0.55))), ('wall', Vector((0, WALL_Y, 0)))):
        empty(col, 'MK_' + nm, None, p).empty_display_size = 0.2
    for nm, loc, tgt, lens in (('wide', (0.1, -7.2, 1.0), (0.1, 0.6, 0.55), 35), ('mid', (-0.3, -3.6, 0.6), (-0.3, 0.3, 0.38), 40),
                               ('arch', (1.2, -2.4, 0.5), (1.75, 0.45, 0.55), 35)):
        cam = bpy.data.objects.new('CAM_' + nm, bpy.data.cameras.new('CAM_' + nm)); col.objects.link(cam)
        cam.data.lens = lens; cam.data.clip_end = 300
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return S


def make_library(out_dir, still_w=960, with_cast=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.35
    build(sc)
    blend = os.path.join(HERE, 'bolapico-temple.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    if with_cast:      # the stills show the cast on their marks (the saved library has no characters)
        sys.path.insert(0, os.path.join(HERE, '..', 'cast'))
        import bola3d, pico3d
        b = bola3d.build(); b['root'].location = (0.3, 0.0, 0); b['root'].rotation_euler = (0, 0, 3.54); bola3d.set_face(b, eyes='normal', lid=0.5)
        p = pico3d.build(); p['root'].location = (-0.55, 0.1, 0); p['root'].rotation_euler = (0, 0, -0.4)
        pico3d.set_pose(p, crest=0.8, beakOpen=0.6, wingUp=0.3); pico3d.set_face(p, eyes='wide', brows='up')
    stage.cycles_ink()
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x = still_w; sc.render.resolution_y = int(still_w * 9 / 16)
    outs = []
    for cam in ('wide', 'mid', 'arch'):
        sc.camera = bpy.data.objects['CAM_' + cam]
        sc.render.filepath = os.path.join(out_dir, f'bolapico-temple-{cam}.png')
        bpy.ops.render.render(write_still=True); outs.append(sc.render.filepath)
    return blend, outs


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    print(make_library(out))

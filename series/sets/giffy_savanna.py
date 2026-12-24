"""The Giffy series world: one bright savanna, built once and reused by every 3D episode (BOO!, YUM!, ...).
Same look as Giffy in HIC! (its sky, clouds, grass, hills, ink lines and toon materials), made bigger and
general: two acacias, a meerkat burrow mound with four holes (Zip's home), a termite mound, rocks, bushes,
tufts, a smiling sun. Z up, ground z = 0, 1 unit = 1 m (Giffy 2.02 m, Zip 0.40 m).

Named markers (empties, prefix MK_) say where things are, so an episode places characters and cameras by
name and never by copying numbers: MK_stage, MK_tree, MK_tree2, MK_burrow, MK_hole_A..D, MK_termite,
MK_rock, MK_sun. Camera presets: CAM_wide, CAM_mid, CAM_burrow (vertical 9:16, the Shorts format).

Use in a build:   import giffy_savanna as GS; S = GS.build(bpy.context.scene); GS.set_sky(S, 'sunset')
or append from the saved library: series/sets/giffy-savanna.blend, collection 'GiffySavanna'.
Make the library + stills:  python3 series/sets/giffy_savanna.py OUT_DIR
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import stage  # noqa: F401  (adds films/giffy-hic/build to the path)
import bpy
from mathutils import Vector
from common import hexcol
from toon import mat_toon, outline, ellipsoid, tube, assign, hid, empty
import savanna as HIC                                  # the approved HIC! sky + clouds

PAL = {'grass': '#B9DA34', 'hill': '#8CCB4A', 'hill2': '#7DBE45', 'bush': '#6FB43C', 'tuft': '#5FA82E', 'bark': '#A0592E',
       'leaf1': '#4FA83A', 'leaf2': '#7CC64A', 'dirt': '#E3BE78', 'dirtDk': '#C99A55', 'hole': '#3A2616', 'termite': '#C98A4B',
       'rock': '#B8AE9C', 'rockDk': '#9C9282', 'sun': '#FFD43B', 'sunface': '#8A4A10', 'suncheek': '#FF8FA0', 'cloud': '#FFFFFF'}
STAGE = Vector((0, 0, 0))
TREE = Vector((1.25, 0.55, 0))
TREE2 = Vector((-2.6, 2.6, 0))
BURROW = Vector((-0.95, 0.25, 0))
HOLES = [Vector((-0.28, -0.1, 0)), Vector((0.08, -0.2, 0)), Vector((0.3, 0.12, 0)), Vector((-0.1, 0.25, 0))]   # relative to BURROW
TERMITE = Vector((2.3, 1.9, 0))
ROCK = Vector((0.7, -0.6, 0))
SUN = Vector((0.9, 6.5, 4.6))


def M_(n):
    return mat_toon('SV_' + n, PAL[n], rough=0.9 if n not in ('rock', 'rockDk', 'termite') else 0.75, spec=0.1, sss=0,
                    emit=0.25 if n == 'cloud' else 1.6 if n == 'sun' else 0.6 if n == 'suncheek' else 0.0)


def acacia(col, M, name, base, s=1.0):
    T = base
    tr = tube(name + '_trunk', [T + Vector((0, 0, -0.05)), T + Vector((0, 0, 0.9 * s)), T + Vector((0.0, 0, 1.75 * s)), T + Vector((0.08, 0.15, 1.95)) * s],
              [0.08 * s, 0.062 * s, 0.058 * s, 0.05 * s], seg=18, coll=col)
    assign(tr, M['bark']); outline(tr, 0.008)
    top = T + Vector((0, 0, 1.9 * s))
    for k, d in enumerate((Vector((0.45, 0.3, 0.2)), Vector((-0.35, 0.25, 0.25)))):
        b = tube(f'{name}_bough{k}', [top + Vector((0, 0, -0.05)), top + d * 0.5 * s + Vector((0, 0, 0.1 * s)), top + d * s + Vector((0, 0, 0.18 * s))],
                 [0.045 * s, 0.035 * s, 0.026 * s], seg=12, coll=col)
        assign(b, M['bark']); outline(b, 0.006)
    cs = []
    for i, (dx, dy, dz, sx, sy, sz, m) in enumerate(((0.05, 0.25, 0.34, 0.72, 0.55, 0.2, 'leaf1'), (-0.35, 0.22, 0.5, 0.33, 0.3, 0.13, 'leaf2'),
                                                       (0.1, 0.12, 0.56, 0.36, 0.3, 0.14, 'leaf2'), (0.45, 0.22, 0.5, 0.3, 0.26, 0.12, 'leaf2'))):
        c = ellipsoid(f'{name}_canopy{i}', top + Vector((dx, dy, dz)) * s, (sx * s, sy * s, sz * s), seg=40, rings=14, coll=col)
        assign(c, M[m]); outline(c, 0.01); cs.append(c)
    return tr, cs


def build(sc):
    col = bpy.data.collections.new('GiffySavanna'); sc.collection.children.link(col)
    w, ramp, bg = HIC.mat_sky_world(sc)
    M = {k: M_(k) for k in PAL}
    S = {'col': col, 'world': w, 'ramp': ramp, 'bg': bg, 'M': M}
    # ground + hills (the HIC! hill ring, wider)
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=60, fill_type='NGON', location=(0, 0, 0))
    gr = bpy.context.object; gr.name = 'SV_ground'
    for c in gr.users_collection:
        c.objects.unlink(gr)
    col.objects.link(gr); assign(gr, M['grass'])
    hills = ((-2.6, 3.3, 1.6, 0.5, 0.42), (-0.9, 3.1, 1.3, 0.45, 0.30), (0.6, 3.4, 1.5, 0.5, 0.55), (2.2, 3.0, 1.2, 0.45, 0.28),
             (3.8, 3.3, 1.6, 0.5, 0.45), (-4.4, 3.2, 1.6, 0.5, 0.35), (1.6, 5.5, 3.5, 1.0, 0.9), (-2.0, 6.0, 3.8, 1.0, 1.1),
             (5.5, 5.8, 3.0, 1.0, 0.8), (-6.0, 5.5, 3.2, 1.0, 0.9), (7.5, 3.6, 2.0, 0.7, 0.5), (-7.4, 3.4, 2.2, 0.7, 0.55))
    for i, (x, y, sx, sy, sz) in enumerate(hills):
        h = ellipsoid(f'SV_hill{i}', (x, y, -0.02), (sx, sy, sz), seg=48, rings=16, coll=col)
        assign(h, M['hill' if i % 3 else 'hill2']); outline(h, 0.012)
    # trees
    acacia(col, M, 'SV_tree', TREE, 1.0)
    acacia(col, M, 'SV_tree2', TREE2, 0.8)
    # meerkat burrow: a low dirt mound with four dark holes (Zip's peekaboo holes)
    mound = ellipsoid('SV_burrow', BURROW + Vector((0, 0.04, -0.03)), (0.62, 0.48, 0.11), seg=48, rings=16, coll=col)
    assign(mound, M['dirt']); outline(mound, 0.008)
    S['holes'] = []
    for i, h in enumerate(HOLES):
        p = BURROW + h
        rim = ellipsoid(f'SV_holerim{i}', p + Vector((0, 0, 0.055)), (0.14, 0.12, 0.045), seg=32, rings=12, coll=col)
        assign(rim, M['dirtDk']); outline(rim, 0.006)
        hole = ellipsoid(f'SV_hole{i}', p + Vector((0, 0, 0.075)), (0.105, 0.088, 0.03), seg=32, rings=10, coll=col)
        assign(hole, M['hole'])
        S['holes'].append(hole)
    # termite mound (bumpy, tall), rocks, bushes
    for i, (dx, dy, z, r) in enumerate(((0, 0, 0.3, 0.34), (0.05, 0.02, 0.62, 0.22), (0.02, 0, 0.86, 0.15), (-0.22, 0.05, 0.22, 0.2), (0.24, -0.04, 0.3, 0.18))):
        t = ellipsoid(f'SV_termite{i}', TERMITE + Vector((dx, dy, z * 0.9)), (r, r * 0.9, z * 0.5 if i < 3 else r * 1.2), seg=32, rings=14, coll=col)
        assign(t, M['termite']); outline(t, 0.008)
    for i, (dx, dy, r) in enumerate(((0, 0, 0.17), (0.2, 0.08, 0.1), (-0.16, 0.12, 0.08))):
        rk = ellipsoid(f'SV_rock{i}', ROCK + Vector((dx, dy, r * 0.5)), (r * 1.3, r, r * 0.8), seg=28, rings=12, coll=col)
        assign(rk, M['rock' if i else 'rockDk']); outline(rk, 0.007)
    for i, (x, y) in enumerate(((-1.8, 1.9), (-1.4, 2.05), (0.2, 2.2), (0.55, 2.1), (2.0, 2.4), (3.0, 1.5), (-3.2, 1.4), (1.9, -1.3), (-2.3, -0.9))):
        r = 0.12 + 0.07 * ((i * 7) % 3) / 2
        b = ellipsoid(f'SV_bush{i}', (x, y, r * 0.35), (r * 1.25, r, r * 0.75), seg=28, rings=10, coll=col)
        assign(b, M['bush']); outline(b, 0.008)
    # grass tufts, clear of the stage and the burrow
    rnd = random.Random(11); n = 0
    while n < 60:
        x = rnd.uniform(-3.2, 3.2); y = rnd.uniform(-2.2, 2.6)
        p = Vector((x, y, 0))
        if (p - STAGE).length < 0.7 or (p - BURROW).length < 0.9 or (p - TREE).length < 0.35 or (p - ROCK).length < 0.4 or (p - TERMITE).length < 0.5:
            continue
        n += 1
        for k, a in enumerate((-0.45, 0, 0.45)):
            p0 = p + Vector(((k - 1) * 0.022, 0, 0)); p1 = p0 + Vector((math.sin(a) * 0.035, 0, 0.07 + 0.02 * (k == 1)))
            t = tube(f'SV_tuft{n}_{k}', [p0, (p0 + p1) / 2 + Vector((0, 0, 0.005)), p1], [0.011, 0.008, 0.002], seg=6, coll=col, caps=False)
            assign(t, M['tuft'])
    # clouds (HIC! cloud shape) and the smiling sun
    S['clouds'] = []
    for i, (x, y, z, s) in enumerate(((-2.4, 9, 4.2, 0.55), (1.8, 10, 5.4, 0.5), (0.2, 8.5, 3.4, 0.4), (-4.6, 10, 5.6, 0.55), (4.4, 9.5, 3.8, 0.45))):
        S['clouds'].append(HIC.cloud(f'SV_cloud{i}', Vector((x, y, z)), s, coll=col, mat=M['cloud']))
    sun = empty(col, 'SV_sun', None, SUN)
    sd = ellipsoid('SV_sundisc', (0, 0, 0), (0.6, 0.11, 0.6), seg=48, rings=12, coll=col); assign(sd, M['sun']); outline(sd, 0.03); sd.parent = sun
    for s in (-1, 1):
        lid = tube(f'SV_sunlid{s}', [Vector((s * 0.22 + x * 0.1, -0.12, 0.07 - 0.035 * math.cos(x * 1.3))) for x in [i / 6 - 1 for i in range(13)]], [0.02] * 13, seg=8, coll=col)
        assign(lid, M['sunface']); lid.parent = sun
        ck = ellipsoid(f'SV_suncheek{s}', (s * 0.33, -0.115, -0.11), (0.085, 0.012, 0.055), seg=16, rings=8, coll=col); assign(ck, M['suncheek']); ck.parent = sun
    sm = tube('SV_sunsmile', [Vector((x * 0.13, -0.12, -0.17 - 0.055 * math.cos(x * 1.3))) for x in [i / 6 - 1 for i in range(13)]], [0.02] * 13, seg=8, coll=col)
    assign(sm, M['sunface']); sm.parent = sun
    for i in range(12):
        a = i * math.pi / 6
        r = tube(f'SV_ray{i}', [Vector((math.cos(a) * 0.71, 0, math.sin(a) * 0.71)), Vector((math.cos(a) * 0.86, 0, math.sin(a) * 0.86))], [0.036, 0.027], seg=8, coll=col)
        assign(r, M['sun']); r.parent = sun
    S['sun'] = sun
    # lights (the HIC! key + fill)
    key = bpy.data.objects.new('SV_key', bpy.data.lights.new('SV_key', 'SUN')); col.objects.link(key)
    key.data.energy = 3.4; key.data.angle = math.radians(10)
    key.rotation_euler = Vector((0.35, 0.60, -0.72)).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.objects.new('SV_fill', bpy.data.lights.new('SV_fill', 'SUN')); col.objects.link(fill)
    fill.data.energy = 0.6; fill.data.angle = math.radians(40); fill.data.use_shadow = False
    fill.rotation_euler = (math.radians(70), 0, math.radians(150))
    S['key'], S['fill'] = key, fill
    # markers + camera presets
    for nm, p in (('stage', STAGE), ('tree', TREE), ('tree2', TREE2), ('burrow', BURROW), ('termite', TERMITE), ('rock', ROCK), ('sun', SUN)):
        empty(col, 'MK_' + nm, None, p).empty_display_size = 0.2
    for i, h in enumerate(HOLES):
        empty(col, 'MK_hole_' + 'ABCD'[i], None, BURROW + h + Vector((0, 0, 0.07))).empty_display_size = 0.1
    for nm, loc, tgt, lens in (('wide', (-0.3, -6.6, 1.15), (0.0, 0.6, 1.0), 35), ('mid', (-0.2, -4.6, 1.0), (-0.2, 0.2, 0.8), 40),
                               ('burrow', (-0.9, -2.2, 0.55), (-0.95, 0.25, 0.2), 35)):
        cam = bpy.data.objects.new('CAM_' + nm, bpy.data.cameras.new('CAM_' + nm)); col.objects.link(cam)
        cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0; cam.data.lens = lens; cam.data.clip_end = 300
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    set_sky(S, 'day')
    return S


SKIES = {'day': (0.0, 0.0), 'sunset': (1.0, 0.0), 'night': (0.6, 1.0)}


def set_sky(S, name='day'):
    sunset, night = SKIES[name]
    HIC.sky_colors(S['ramp'], sunset, night)
    S['bg'].inputs['Strength'].default_value = 1.0 - 0.45 * night
    day, dusk = Vector(hexcol('#FFF6E0')[:3]), Vector(hexcol('#FFE2C4')[:3])
    S['key'].data.color = day.lerp(dusk, sunset).lerp(Vector(hexcol('#9AA8FF')[:3]), night)
    S['key'].data.energy = 3.4 * (1 - 0.65 * night)
    S['fill'].data.color = Vector(hexcol('#BFD8FF')[:3]).lerp(Vector(hexcol('#FFE0E8')[:3]), sunset)
    S['sun'].location = SUN if name == 'day' else SUN + Vector((-2.6, 0, -2.9)) if name == 'sunset' else SUN + Vector((0, 0, -8))


def make_library(out_dir, still_res=540, with_cast=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.35
    S = build(sc)
    blend = os.path.join(HERE, 'giffy-savanna.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    if with_cast:      # the stills show the cast on their marks (the saved library has no characters)
        sys.path.insert(0, os.path.join(HERE, '..', 'cast'))
        import giffy3d, zip3d
        g = giffy3d.build(); giffy3d.set_pose(g); giffy3d.set_face(g, eyes='happy', mouth='bigsmile')
        z = zip3d.build(); z['root'].location = bpy.data.objects['MK_hole_A'].location + Vector((0, 0, -0.17))
        zip3d.set_pose(z, 'up'); zip3d.set_face(z, eyes='wide', mouth='O', brows='up', earsUp=1)
    stage.cycles_ink()
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x = still_res; sc.render.resolution_y = int(still_res * 16 / 9)
    outs = []
    for cam, sky in (('wide', 'day'), ('burrow', 'day'), ('wide', 'sunset')):
        set_sky(S, sky); sc.camera = bpy.data.objects['CAM_' + cam]
        sc.render.filepath = os.path.join(out_dir, f'giffy-savanna-{cam}-{sky}.png')
        bpy.ops.render.render(write_still=True); outs.append(sc.render.filepath)
    return blend, outs


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    print(make_library(out))

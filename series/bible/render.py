"""Render the 3D pieces of a character bible (turnaround, expression heads) or a series height lineup.
Usage: python3 series/bible/render.py <job> <out_dir>
  jobs: giffy | zip | bola | pico | lineup-giffy | lineup-bola-pico
Local preview renders (Cycles CPU, a few seconds each); the sheets are put together by compose.py."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib')); sys.path.insert(0, os.path.join(HERE, '..', 'cast'))
import stage, toon, bpy
from mathutils import Vector

# per character: module, turnaround azimuths (front, 3/4 front, side, 3/4 back, back), pose for the turnaround,
# expressions [(label, pose, face)], head-closeup azimuth
D90 = math.radians(90)
JOBS = {
    'giffy': dict(mod='giffy3d', turn=[90, 45, 0, -45, -90], tpose={'head_yaw': D90}, ex_az=0, ex_h=0.95,
                  ex=[('normal', {}, {}), ('wide', {}, {'eyes': 'wide', 'mouth': 'o', 'brows': 'up'}),
                      ('pop', {}, {'eyes': 'pop', 'mouth': 'boo', 'earsUp': 1, 'brows': 'up'}),
                      ('happy', {}, {'eyes': 'happy', 'mouth': 'bigsmile', 'flush': 0.6}),
                      ('eyes shut', {}, {'eyes': 'closed', 'mouth': 'puff', 'cheeks': 0.9}),
                      ('worried', {}, {'eyes': 'normal', 'mouth': 'wobble', 'brows': 'sad', 'look': (0.4, 0.3)})]),
    'zip': dict(mod='zip3d', turn=[0, 45, 90, 135, 180], tpose={}, ex_az=20, ex_h=0.27,
                ex=[('normal', {}, {}), ('wide', {}, {'eyes': 'wide', 'mouth': 'o', 'brows': 'up'}),
                    ('pop', {}, {'eyes': 'pop', 'mouth': 'O', 'brows': 'up', 'earsUp': 1}),
                    ('happy', {}, {'eyes': 'happy', 'mouth': 'open', 'blush': 1}),
                    ('cheeks full', {}, {'eyes': 'closed', 'mouth': 'puff'}),
                    ('wink', {}, {'eyes': 'wink', 'mouth': 'smile', 'blush': 0.6})]),
    'bola': dict(mod='bola3d', turn=[90, 45, 0, -45, -90], tpose={}, ex_az=60, ex_h=0.5,
                 ex=[('normal', {}, {}), ('wide', {}, {'eyes': 'wide', 'mouth': 'o', 'brows': 'up'}),
                     ('pop', {}, {'eyes': 'pop', 'mouth': 'oo', 'brows': 'high', 'earsUp': 1}),
                     ('happy', {}, {'eyes': 'happy', 'mouth': 'smile', 'flush': 1}),
                     ('sleepy', {}, {'eyes': 'normal', 'lid': 0.45, 'mouth': 'smile'}),
                     ('worried', {}, {'eyes': 'wide', 'brows': 'sad', 'mouth': 'o', 'look': (0.4, -0.3)})]),
    'pico': dict(mod='pico3d', turn=[90, 45, 0, -45, -90], tpose={}, ex_az=50, ex_h=0.34,
                 ex=[('normal', {}, {}), ('wide', {'crest': 0.6}, {'eyes': 'wide', 'brows': 'up'}),
                     ('pop', {'crest': 1, 'beakOpen': 1}, {'eyes': 'pop', 'brows': 'high'}),
                     ('happy', {'crest': 0.4}, {'eyes': 'happy', 'flush': 1}),
                     ('eyes shut', {}, {'eyes': 'closed'}),
                     ('worried', {}, {'eyes': 'wide', 'brows': 'sad', 'look': (0.5, -0.4)})]),
}


def meshes(sc):
    return [o for o in sc.objects if o.type == 'MESH' and o.name != 'floor']


def character(job, out):
    import importlib
    J = JOBS[job]; mod = importlib.import_module(J['mod'])
    sc = stage.new_scene(); stage.floor(sc); stage.setup(sc, (520, 900), 32)
    g = mod.build(); cam = stage.camera(sc); sun = sc.objects['sun']
    info = {'turn': [], 'ex': []}
    # turnaround: same scale for every view
    mod.set_pose(g, **J['tpose']); mod.set_face(g); stage.cycles_ink(); bpy.context.view_layer.update()
    mn, mx = toon.bbox(meshes(sc))
    H = mx.z * 1.06
    ctr = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, H / 2))
    span = max(mx.x - mn.x, mx.y - mn.y)
    sc.render.resolution_x = int(900 * min(1.6, max(0.62, span * 1.05 / H)))
    for az in J['turn']:
        f = stage.orbit(sc, cam, ctr, H, [az], os.path.join(out, f'{job}-turn-{{az}}.png'), sun=sun, margin=1.08)
        info['turn'].append(os.path.basename(f[0]))
    info['height_m'] = round(mx.z, 3)
    # expressions: head close-ups
    sc.render.resolution_x, sc.render.resolution_y = 520, 520
    for i, (label, pose, face) in enumerate(J['ex']):
        mod.set_pose(g, **pose) if pose else mod.set_pose(g)
        mod.set_face(g, **face); bpy.context.view_layer.update()
        hc = head_centre(job, g)
        f = stage.orbit(sc, cam, hc, J['ex_h'], [J['ex_az']], os.path.join(out, f'{job}-ex{i}-{{az}}.png'), sun=sun, margin=1.0)
        info['ex'].append([label, os.path.basename(f[0])])
    json.dump(info, open(os.path.join(out, f'{job}.json'), 'w'), indent=1)


def head_centre(job, g):
    if job == 'giffy':
        return g['face'].matrix_world.translation + Vector((0, 0, 0.02))
    if job == 'zip':
        return g['head'].matrix_world.translation + Vector((0, 0, 0.0))
    if job == 'bola':
        return g['head'].matrix_world.translation + Vector((0.06, 0, 0.07))
    return g['head'].matrix_world.translation + Vector((0.07, 0, -0.01))


def lineup(job, out):
    import importlib
    sc = stage.new_scene(); stage.floor(sc); stage.setup(sc, (1600, 900), 32)
    if job == 'lineup-giffy':
        gm, zm = importlib.import_module('giffy3d'), importlib.import_module('zip3d')
        g = gm.build(); gm.set_pose(g); gm.set_face(g)
        z = zm.build(); z['root'].location = (0.55, -0.15, 0); zm.set_pose(z, 'up'); zm.set_face(z, eyes='happy', mouth='open')
        items = [('Giffy', 'giffy', g), ('Zip', 'zip', z)]
    else:
        bm, pm = importlib.import_module('bola3d'), importlib.import_module('pico3d')
        b0 = bm.build('BLB_'); bm.set_pose(b0, head=0, legs=0, tail=0); b0['root'].location = (-0.55, 0, 0)
        b1 = bm.build(); b1['root'].location = (0.0, 0, 0)
        p = pm.build(); p['root'].location = (0.8, 0, 0); pm.set_pose(p, crest=0.4)
        items = [('Bola, curled', 'bola-ball', b0), ('Bola', 'bola', b1), ('Pico', 'pico', p)]
    stage.cycles_ink(); bpy.context.view_layer.update()
    mn, mx = toon.bbox(meshes(sc))
    H = mx.z * 1.18
    W = (mx.x - mn.x) * 1.25
    sc.render.resolution_x = int(900 * max(1.0, W / H))
    cam = stage.camera(sc)
    ctr = Vector(((mn.x + mx.x) / 2, 0, H / 2 - 0.02 * H))
    stage.orbit(sc, cam, ctr, H, [0], os.path.join(out, f'{job}.png'), sun=sc.objects['sun'], margin=1.0, elev=0.0)
    # heights in metres + where each stands in the picture (for the labels drawn by compose.py)
    cam_ortho = cam.data.ortho_scale
    res = sc.render.resolution_x / sc.render.resolution_y
    viewW, viewH = (cam_ortho, cam_ortho / res) if res > 1 else (cam_ortho * res, cam_ortho)
    lab = []
    for name, key, gg in items:
        objs = [o for o in gg['col'].all_objects if o.type == 'MESH']
        a, b = toon.bbox(objs)
        px = lambda x, z: ((x - ctr.x) / viewW + 0.5, 0.5 - (z - ctr.z) / viewH)
        lab.append({'name': name, 'height_m': round(b.z, 3), 'x': px((a.x + b.x) / 2, 0)[0], 'top': px(0, b.z)[1], 'ground': px(0, 0)[1]})
    json.dump({'png': f'{job}.png', 'items': lab}, open(os.path.join(out, f'{job}.json'), 'w'), indent=1)


if __name__ == '__main__':
    job, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    (lineup if job.startswith('lineup') else character)(job, out)

"""POP! puppet controls: keyframe helpers and pose setters for the clay puppets.

Time is in seconds of film time; the scene runs at 12 fps (stop-motion on twos, doubled to 24 on encode).
"""
import math
import bpy
from mathutils import Vector
import clay

FPS = 12


def F(t):
    return 1 + int(round(t * FPS))


def _set(obj, path, val, idx=None):
    if idx is None:
        setattr(obj, path, val)
    else:
        getattr(obj, path)[idx] = val


def k(obj, path, t, val, idx=None):
    """keyframe obj.path (= val) at film time t"""
    _set(obj, path, val, idx)
    obj.keyframe_insert(path, frame=F(t), index=-1 if idx is None else idx)


def kh(obj, path, t0, t1, val, idx=None):
    """hold: same value keyed at t0 and t1"""
    k(obj, path, t0, val, idx); k(obj, path, t1, val, idx)


def descendants(ob):
    out = [ob]
    for c in ob.children:
        out += descendants(c)
    return out


def vis(ob, t, on):
    """show/hide a whole puppet part tree from time t (stepped)"""
    for o in descendants(ob):
        o.hide_render = not on
        o.keyframe_insert('hide_render', frame=F(t))
        o.hide_viewport = not on
        o.keyframe_insert('hide_viewport', frame=F(t))


def fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out
    except AttributeError:
        return list(act.fcurves)


def finish_curves():
    """smooth, non-overshooting eases; booleans stepped"""
    for ob in bpy.data.objects:
        for fc in fcurves(ob):
            stepped = fc.data_path.startswith('hide')
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if stepped else 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    for cu in list(bpy.data.curves) + list(bpy.data.shape_keys) + list(bpy.data.cameras):
        ad = cu.animation_data
        if ad and ad.action:
            class _W:  # noqa
                pass
            w = _W(); w.animation_data = ad
            for fc in fcurves(w):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'


# ---------------------------------------------------------------- eyes
def eyes(P, t, open_=1.0, pupil=1.0, look=(0.0, 0.0)):
    """open_ 0..1 (lids), pupil scale (0.6 = shrunk in surprise, 1.15 = cute big), look = (yaw, pitch) degrees"""
    for side in ('eyeL', 'eyeR'):
        e = P[side]
        clay.set_lid(e, open_)
        e['lid'].keyframe_insert('rotation_euler', index=0, frame=F(t))
        k(e['pupil'], 'scale', t, (pupil, 1.0, pupil))
        k(e['piv'], 'rotation_euler', t, (math.radians(look[1]), 0, math.radians(look[0])))


def eye_pop(P, t, size=1.35):
    """eyes go WIDE: whole eye bead grows, pupils shrink"""
    for side in ('eyeL', 'eyeR'):
        k(P[side]['root'], 'scale', t, (size, size, size))


def blink(P, t, look=(0, 0), pupil=1.0):
    eyes(P, t - 1 / FPS, 1.0, pupil, look)
    eyes(P, t, 0.0, pupil, look)
    eyes(P, t + 2 / FPS, 1.0, pupil, look)


# ---------------------------------------------------------------- hedgehog
def hog(P, t, x=None, y=None, z=0.0, rz=None, sq=1.0, spikes=1.0, armL=0.0, armR=0.0, head=(0, 0), lean=0.0):
    """sq <1 squash, >1 stretch (volume kept). spikes: 0.35 flat/combed, 1 normal, 1.3 bristled.
    head = (nod deg, turn deg). lean = body pitch deg (+ forward)."""
    r = P['root']
    if x is not None:
        gz = clay.ground_z(x, y)
        k(r, 'location', t, (x, y, gz + z))
    if rz is not None:
        k(r, 'rotation_euler', t, (0, 0, math.radians(rz)))
    s = 1 / math.sqrt(sq)
    k(P['body'], 'scale', t, (s, s, sq))
    k(P['body'], 'rotation_euler', t, (math.radians(-lean), 0, 0))
    k(P['spikes'], 'scale', t, (1.0, 0.55 + 0.45 * spikes, 0.6 + 0.4 * spikes) if spikes <= 1 else (spikes ** 0.5, spikes, spikes))
    k(P['armL'], 'rotation_euler', t, (0, math.radians(-armL), 0))
    k(P['armR'], 'rotation_euler', t, (0, math.radians(armR), 0))
    k(P['head'], 'rotation_euler', t, (math.radians(head[0]), 0, math.radians(head[1])))


def hog_feet(P, t, lift_l=0.0, lift_r=0.0):
    k(P['footL'], 'location', t, (0.07, -0.07, 0.022 + lift_l))
    k(P['footR'], 'location', t, (-0.07, -0.07, 0.022 + lift_r))


# ---------------------------------------------------------------- elephant
TRUNK = {
    # local to head: points from face to tip
    'down': [(0, -0.13, -0.02), (0, -0.2, -0.07), (0, -0.24, -0.15), (0, -0.27, -0.21), (0, -0.31, -0.2)],
    'blow': [(0, -0.13, -0.02), (0, -0.22, -0.02), (0, -0.3, 0.03), (0, -0.35, 0.1), (0, -0.37, 0.17)],
    'toot': [(0, -0.13, -0.02), (0, -0.2, 0.02), (0, -0.24, 0.1), (0, -0.25, 0.2), (0, -0.22, 0.28)],
    'reach': [(0, -0.13, -0.02), (0, -0.23, -0.05), (0, -0.33, -0.08), (0, -0.43, -0.1), (0, -0.52, -0.1)],
    'curl': [(0, -0.13, -0.02), (0, -0.21, -0.08), (0, -0.25, -0.16), (0, -0.2, -0.2), (0, -0.17, -0.15)],
    'hug': [(0, -0.13, -0.02), (0, -0.22, -0.06), (0.06, -0.3, -0.1), (0.12, -0.33, -0.12), (0.15, -0.3, -0.14)],
    'up': [(0, -0.13, -0.02), (0, -0.2, 0.05), (0, -0.22, 0.17), (0, -0.21, 0.3), (0, -0.2, 0.42)],
    'droop': [(0, -0.13, -0.02), (0, -0.17, -0.1), (0, -0.19, -0.19), (0, -0.2, -0.27), (0, -0.2, -0.32)],
}
TIP_LOCAL = {n: Vector(p[-1]) for n, p in TRUNK.items()}


def trunk(P, t, shape='down', side=0.0):
    pts = TRUNK[shape]
    sp = P['trunk'].data.splines[0]
    for i, (bp, p) in enumerate(zip(sp.points, pts)):
        bp.co = (p[0] + side * (i / 4) ** 2, p[1], p[2], 1.0)
        bp.keyframe_insert('co', frame=F(t))


def ele(P, t, x=None, y=None, z=0.0, rz=None, sq=1.0, head=(0, 0, 0), ears=0.0, lean=0.0):
    """head = (nod, turn, tilt) degrees; ears 0 rest, 1 flared forward/up, -1 droop"""
    r = P['root']
    if x is not None:
        gz = clay.ground_z(x, y)
        k(r, 'location', t, (x, y, gz + z))
    if rz is not None:
        k(r, 'rotation_euler', t, (0, 0, math.radians(rz)))
    s = 1 / math.sqrt(sq)
    k(P['body'], 'scale', t, (s, s, sq))
    k(P['body'], 'rotation_euler', t, (math.radians(-lean), 0, 0))
    k(P['head'], 'rotation_euler', t, tuple(math.radians(a) for a in (head[0], head[2], head[1])))
    for side, sgn in (('earL', 1), ('earR', -1)):
        k(P[side], 'rotation_euler', t, (math.radians(-15 * ears), 0, sgn * math.radians(25 + 35 * ears)))


def ele_legs(P, t, lift=(0, 0, 0, 0), dangle=0.0):
    base = ((0.095, -0.08), (-0.095, -0.08), (0.095, 0.15), (-0.095, 0.15))
    for i, (x, y) in enumerate(base):
        k(P['leg%d' % i], 'location', t, (x, y, 0.13 + lift[i]))
        k(P['leg%d' % i], 'rotation_euler', t, (math.radians(dangle * (1 if i < 2 else -1)), 0, 0))


# ---------------------------------------------------------------- camera
def shot(cam, t, loc, target, lens=40, fstop=4.0):
    """camera cut at t (stepped keys)"""
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (Vector(target) - cam.location).length
    for path in ('location', 'rotation_euler'):
        cam.keyframe_insert(path, frame=F(t))
    cam.data.keyframe_insert('lens', frame=F(t))
    cam.data.dof.keyframe_insert('focus_distance', frame=F(t))
    cam.data.dof.keyframe_insert('aperture_fstop', frame=F(t))


def step_camera(cam):
    """cuts, not moves: camera keys stepped unless a move was keyed with move()"""
    for holder in (cam, cam.data):
        ad = holder.animation_data
        if not ad:
            continue
        class _W:  # noqa
            pass
        w = _W(); w.animation_data = ad
        for fc in fcurves(w):
            for kp in fc.keyframe_points:
                if kp.co.x not in MOVE_FRAMES:
                    kp.interpolation = 'CONSTANT'


MOVE_FRAMES = set()


def move(cam, t0, t1, loc0, tgt0, loc1, tgt1, lens=40, fstop=4.0):
    """smooth camera move between t0 and t1 (keys at both ends eased)"""
    shot(cam, t0, loc0, tgt0, lens, fstop)
    MOVE_FRAMES.add(float(F(t0)))
    shot(cam, t1, loc1, tgt1, lens, fstop)

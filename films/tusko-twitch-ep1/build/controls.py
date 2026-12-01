"""Turn a character state (one frame) into rig transforms. Rig space: +X forward, +Y left, +Z up.
Angles in degrees. head/bone angles are (pitch +up, yaw +left, roll +right-side-down)."""
import math
from mathutils import Quaternion, Vector, Matrix, Euler

R = math.radians


def q_pyr(p=0.0, y=0.0, r=0.0):
    """pitch (+ = nose up), yaw (+ = turn left), roll (+ = roll right ear down), applied roll, pitch, yaw."""
    qy = Quaternion((0, 0, 1), R(y))
    qp = Quaternion((0, 1, 0), R(-p))
    qr = Quaternion((1, 0, 0), R(r))
    return qy @ qp @ qr


def set_bone_q(pb, q_arm):
    """Rotate a pose bone by an armature-space rotation about its head (relative to its parent's frame)."""
    Rq = pb.bone.matrix_local.to_quaternion()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Rq.inverted() @ q_arm @ Rq


def set_bone_loc(pb, v_arm):
    """Offset a pose bone by an armature-space vector."""
    m = pb.bone.matrix_local.to_3x3().inverted()
    pb.location = m @ Vector(v_arm)


def set_bone_scale(pb, sx, sy, sz):
    """Scale a pose bone along armature X/Y/Z (bone assumed axis-aligned at rest)."""
    m = pb.bone.matrix_local.to_3x3()
    out = [1.0, 1.0, 1.0]
    want = (sx, sy, sz)
    for i in range(3):  # bone local axis i
        col = m.col[i]
        j = max(range(3), key=lambda k: abs(col[k]))
        out[i] = want[j]
    pb.scale = out


def ss_scale(ss_pct):
    s = ss_pct / 100.0
    k = 1.0 / math.sqrt(max(s, 0.05))
    return k, k, s


# --------------------------------------------------------------------------- Tusko
TU_POSES = {
    # name: dict(bone -> (pitch, yaw, roll)), 'chest': spine2 pitch, 'body': whole-body pitch pivot
    'lie':      {'flipper.L': (-10, 35, -10), 'flipper.R': (-10, -35, 10), 'tail': (0, 0, 0)},
    'sit':      {'flipper.L': (-55, 10, -5), 'flipper.R': (-55, -10, 5), 'chest': 40},
    'rear':     {'flipper.L': (40, 40, -40), 'flipper.R': (40, -40, 40), 'pivot': 'tail'},
    'rear-thin': {'flipper.L': (-20, -60, 20), 'flipper.R': (-20, 60, -20), 'pivot': 'tail'},
    'flop':     {'flipper.L': (0, 80, -25), 'flipper.R': (0, -80, 25)},
    'brake':    {'flipper.L': (20, 60, -20), 'flipper.R': (20, -60, 20)},
    'anchor':   {'flipper.L': (-40, 40, -10), 'flipper.R': (-40, -40, 10), 'pivot': 'tusks', 'tail': (40, 0, 0)},
    'spin':     {'flipper.L': (0, 88, 0), 'flipper.R': (25, -40, 40), 'flipL_stretch': 1.5},
    'spin-tuck': {'flipper.L': (0, 5, 0), 'flipper.R': (0, -5, 0)},
    'loaf':     {'flipper.L': (0, -20, 0), 'flipper.R': (0, 20, 0)},
    'laugh':    {'flipper.L': (-30, 20, -20), 'flipper.R': (-30, -20, 20), 'chest': 45},
}
TU_PIVOT = {'tail': Vector((-0.41, 0, 0.0)), 'tusks': Vector((0.60, 0, -0.06))}


def tu_apply(rig, st):
    """st keys: pos, face, bodyp (whole body pitch), pivot, chest, head(3), jaw, eyeq(L,R quats), pop,
    lids(L,R), lid_lo, brow(angle), brow_raise, ss, bones{name:(p,y,r)}, flipL_stretch, pad_squint."""
    pb = rig.pose.bones
    pos = Vector(st.get('pos', (0, 0, 0)))
    face = st.get('face', 0.0)
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(face), 4, 'Z')
    bp_body = st.get('bodyp', 0.0)
    if bp_body:
        pv = TU_PIVOT[st.get('pivot', 'tail')]
        M = M @ Matrix.Translation(pv) @ Matrix.Rotation(R(-bp_body), 4, 'Y') @ Matrix.Translation(-pv)
    roll = st.get('bodyroll', 0.0)
    yaw_extra = st.get('bodyyaw', 0.0)
    if roll or yaw_extra:
        M = M @ Matrix.Rotation(R(yaw_extra), 4, 'Z') @ Matrix.Rotation(R(roll), 4, 'X')
    rig.matrix_world = M
    set_bone_scale(pb['root'], *ss_scale(st.get('ss', 100)))
    sx = st.get('smear', 0.0)
    if sx:
        a, b, c = ss_scale(st.get('ss', 100))
        set_bone_scale(pb['root'], a * (1 + 0.6 * sx), b / (1 + 0.3 * sx), c / (1 + 0.3 * sx))
    set_bone_q(pb['spine2'], q_pyr(st.get('chest', 0.0)))
    set_bone_q(pb['spine1'], q_pyr(st.get('belly_p', 0.0), st.get('belly_y', 0.0)))
    h = st.get('head', (0, 0, 0))
    set_bone_q(pb['head'], q_pyr(*h))
    set_bone_q(pb['jaw'], q_pyr(-st.get('jaw', 0.0)))
    bones = st.get('bones', {})
    for bn in ('flipper.L', 'flipper.R', 'tail', 'rearflip.L', 'rearflip.R'):
        set_bone_q(pb[bn], q_pyr(*bones.get(bn, (0, 0, 0))))
    st_fl = st.get('flipL_stretch', 1.0)
    set_bone_scale(pb['flipper.L'], st_fl, st_fl, 1.0)
    for s in ('L', 'R'):
        q = st.get('eyeq', {}).get(s, Quaternion())
        set_bone_q(pb['eye.' + s], q)
        p = st.get('pop', 1.0)
        pb['eye.' + s].scale = (p, p, p)
        ang = st.get('brow', 0.0)
        sign = -1 if s == 'L' else 1
        set_bone_q(pb['brow.' + s], Quaternion((1, 0, 0), R(sign * ang)))
        set_bone_loc(pb['brow.' + s], (0, 0, st.get('brow_raise', 0.0) + 0.01 * max(0.0, p - 1.0)))


def tu_lids(objs, st):
    """Upper-lid angle from openness (1 open .. 0 shut), per eye; lower lid from squint."""
    for s in ('L', 'R'):
        o = objs[f'TU_lidup.{s}']
        op = st.get('lids', {}).get(s, 1.0) if isinstance(st.get('lids'), dict) else st.get('lids', 1.0)
        o.rotation_euler.y = R(95 + (-40 - 95) * op)
        lo = objs[f'TU_lidlo.{s}']
        lo.rotation_euler.y = R(50 - 30 * st.get('squint', 0.0))


# --------------------------------------------------------------------------- Twitch
TW_POSES = {
    'stand':    {},
    'skate':    {'body': (-10, 0, 0), 'arm.L': (60, -40, 0), 'arm.R': (60, 40, 0)},
    'push':     {'body': (-30, 0, 0), 'arm.L': (-80, 0, 0), 'arm.R': (-80, 0, 0)},
    'backpedal': {'arm.L': (-120, 20, 0), 'arm.R': (-120, -20, 0)},
    'kungfu':   {'arm.L': (-150, 0, -20), 'arm.R': (-20, -30, 20), 'leg.L': (70, 0, 0)},
    'kick':     {'body': (0, 0, 80), 'leg.L': (90, 0, 0), 'leg.R': (40, 0, 0), 'arm.L': (-80, 40, 0), 'arm.R': (-60, -40, 0)},
    'chop':     {'arm.R': (-160, -10, 0), 'arm.L': (-40, 20, 0)},
    'flat':     {'body': (-80, 0, 0), 'arm.L': (-170, 20, 0), 'arm.R': (-170, -20, 0)},
    'surf':     {'arm.L': (0, 80, -70), 'arm.R': (0, -80, 70), 'leg.L': (-20, 0, 0), 'leg.R': (20, 0, 0)},
    'seated':   {'leg.L': (80, 0, 0), 'leg.R': (80, 0, 0), 'drop': 0.03},
    'hug-nose': {'leg.L': (80, 15, 0), 'leg.R': (80, -15, 0), 'arm.L': (-80, -40, 0), 'arm.R': (-80, 40, 0), 'drop': 0.03},
    'reins':    {'leg.L': (80, 15, 0), 'leg.R': (80, -15, 0), 'arm.L': (-70, 10, 0), 'arm.R': (-70, -10, 0), 'drop': 0.03},
    'nap-side': {'body': (0, 0, -88), 'arm.L': (-90, -20, 0), 'arm.R': (-60, 20, 0), 'leg.L': (20, 0, 0)},
    'nap-back': {'body': (88, 0, 0), 'arm.L': (-160, -30, 0), 'arm.R': (-160, 30, 0), 'leg.L': (30, -20, 0), 'leg.R': (50, 20, 0)},
    'starfish': {'arm.L': (-20, 0, -80), 'arm.R': (-20, 0, 80), 'leg.L': (0, 0, -30), 'leg.R': (0, 0, 30)},
    'spent':    {'arm.L': (0, 0, -60), 'arm.R': (0, 0, 60)},
    'balloon':  {'arm.L': (0, 0, -70), 'arm.R': (0, 0, 70)},
    'tuck':     {'leg.L': (100, 0, 0), 'leg.R': (100, 0, 0), 'arm.L': (-150, 0, 0), 'arm.R': (-150, 0, 0)},
}


def tw_apply(rig, st):
    pb = rig.pose.bones
    pos = Vector(st.get('pos', (0, 0, 0)))
    face = st.get('face', 0.0)
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(face), 4, 'Z')
    b = st.get('bodyrot', (0, 0, 0))   # whole-body (pitch, yaw, roll) about the body centre
    if any(b):
        c = Vector((0, 0, 0.11))
        M = M @ Matrix.Translation(c) @ q_pyr(*b).to_matrix().to_4x4() @ Matrix.Translation(-c)
    rig.matrix_world = M
    sx, sy, sz = ss_scale(st.get('ss', 100))
    stretch = st.get('stretch', 1.0)
    set_bone_scale(pb['root'], sx * stretch, sy / math.sqrt(stretch), sz / math.sqrt(stretch))
    puff = st.get('puff', 1.0)
    set_bone_scale(pb['body'], puff, puff, puff)
    set_bone_q(pb['body'], q_pyr(*st.get('lean', (0, 0, 0))))
    hp, hy, hr = st.get('head', (0, 0, 0))
    lim = lambda v, m: m * math.tanh(v / m)            # soft limit: a ball of a lemming can't wring its neck
    set_bone_q(pb['head'], q_pyr(lim(hp, 30.0), lim(hy, 45.0), lim(hr, 30.0)))
    set_bone_q(pb['jaw'], q_pyr(-st.get('jaw', 0.0)))
    bones = st.get('bones', {})
    for bn in ('arm.L', 'arm.R', 'leg.L', 'leg.R', 'foot.L', 'foot.R', 'tail', 'ear.L', 'ear.R'):
        set_bone_q(pb[bn], q_pyr(*bones.get(bn, (0, 0, 0))))
    for s in ('L', 'R'):
        set_bone_q(pb['eye.' + s], st.get('eyeq', {}).get(s, Quaternion()))
        p = st.get('pop', 1.0)
        pb['eye.' + s].scale = (p, p, p)
        ang = st.get('brow', 0.0)
        sign = -1 if s == 'L' else 1
        set_bone_q(pb['brow.' + s], Quaternion((1, 0, 0), R(sign * ang)))
        set_bone_loc(pb['brow.' + s], (0, 0, st.get('brow_raise', 0.0) + 0.004 * max(0.0, p - 1.0)))


def tw_lids(objs, st):
    for s in ('L', 'R'):
        o = objs[f'TW_lidup.{s}']
        op = st.get('lids', {}).get(s, 1.0) if isinstance(st.get('lids'), dict) else st.get('lids', 1.0)
        o.rotation_euler.y = R(95 + (-52 - 95) * op)
        objs[f'TW_lidlo.{s}'].rotation_euler.y = R(60 - 30 * st.get('squint', 0.0))
    objs['TW_mouthline'].modifiers['bend'].angle = R(st.get('mouth_bend', 0.0))

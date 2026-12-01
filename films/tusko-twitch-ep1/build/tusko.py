"""Build Tusko (walrus pup) to the frame plan's section A spec. Local +X forward, root on the ice at z=0."""
import math
import bpy
from mathutils import Vector, Euler, Quaternion
from common import *

C = {
    'body': '#9C5530', 'belly': '#B06A42', 'head': '#A05832', 'pad': '#8E6A5C', 'nose': '#5A3B34',
    'mouth': '#7A2E2E', 'tongue': '#F08C8C', 'tusk': '#FFF6E0', 'whisk': '#FFF4E0', 'lid': '#A85C33',
    'brow': '#6E3A22', 'flip': '#7A4B3C', 'iris': '#6B3A1E', 'rim': '#3E2010', 'pupil': '#140A06',
}

EYE_R = 0.080


def bone(arm, name, head, tail, parent=None, deform=True, roll=0.0):
    b = arm.edit_bones.new(name)
    b.head, b.tail, b.roll = head, tail, roll
    b.use_deform = deform
    if parent:
        b.parent = arm.edit_bones[parent]
    return b


def parent_to_bone(obj, rig, bname):
    """Rigid child of a bone. The parent inverse is the bone's rest tail frame, so the object's own
    location/rotation/scale stay as built (rig-space values at rest) and can be animated in those axes."""
    from mathutils import Matrix
    bone = rig.data.bones[bname]
    M = rig.matrix_world @ bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
    obj.parent = rig
    obj.parent_type = 'BONE'
    obj.parent_bone = bname
    obj.matrix_parent_inverse = M.inverted()


def build(prefix='TU'):
    col = bpy.data.collections.new(prefix)
    bpy.context.scene.collection.children.link(col)

    def L(o):
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
        return o

    m_skin = mat_skin(prefix + '_skin', C['body'], under=C['belly'], z0=0.02, z1=0.22, sss=0.15, noise=0.25)
    m_head = mat_skin(prefix + '_headskin', C['head'], sss=0.15, noise=0.25)
    m_pad = mat_skin(prefix + '_pad', C['pad'], sss=0.1, noise=0.4, rough=0.7)
    m_flip = mat_skin(prefix + '_flip', C['flip'], sss=0.1, noise=0.3, rough=0.6)
    m_lid = mat_skin(prefix + '_lid', C['lid'], sss=0.1, noise=0.2)
    m_nose = mat_plain(prefix + '_nose', C['nose'], rough=0.25, coat=0.6)
    m_mouth = mat_plain(prefix + '_mouth', C['mouth'], rough=0.6)
    m_tusk = mat_plain(prefix + '_tusk', C['tusk'], rough=0.3, sss=0.2, coat=0.3)
    m_brow = mat_plain(prefix + '_brow', C['brow'], rough=0.8)
    m_whisk = mat_plain(prefix + '_whisk', C['whisk'], rough=0.5)
    m_eye = mat_eye(prefix + '_eye', C['iris'], C['rim'], C['pupil'], 0.040, 0.023, EYE_R)
    m_dot = mat_plain(prefix + '_dot', '#4A3029', rough=0.6)

    # ---- body skin: one blended surface (body, chest, head, belly) ----
    body = metaball_mesh(prefix + '_body', [
        ((0.0, 0, 0.25), (0.43, 0.30, 0.25)),
        ((-0.18, 0, 0.21), (0.26, 0.27, 0.21)),            # haunch fill
        ((0.27, 0, 0.29), (0.23, 0.23, 0.23)),             # chest / neck
        ((0.40, 0, 0.40), (0.24, 0.26, 0.23)),             # head
        ((0.50, 0, 0.30), (0.12, 0.13, 0.10)),             # muzzle under pads
        ((-0.43, 0, 0.13), (0.10, 0.12, 0.08)),            # tail base
    ], res=0.011)
    L(body)
    # flatten the belly contact patch (bottom 2 cm) so he sits on the ice
    for v in body.data.vertices:
        if v.co.z < 0.02:
            v.co.z = 0.02 - (0.02 - v.co.z) * 0.15
    body.data.materials.append(m_skin)
    body.data.materials.append(m_head)
    # head area gets the head material (very slightly warmer)
    for p in body.data.polygons:
        c = p.center
        if c.x > 0.30 and c.z > 0.30:
            p.material_index = 1

    # ---- armature ----
    arm = bpy.data.armatures.new(prefix + '_arm')
    rig = L(bpy.data.objects.new(prefix + '_rig', arm))
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    bone(arm, 'root', (0, 0, 0), (0.2, 0, 0), deform=False)
    bone(arm, 'spine1', (-0.30, 0, 0.24), (0.08, 0, 0.26), 'root')
    bone(arm, 'spine2', (0.08, 0, 0.26), (0.28, 0, 0.31), 'spine1')
    arm.edit_bones['spine2'].use_connect = True
    bone(arm, 'head', (0.28, 0, 0.31), (0.56, 0, 0.42), 'spine2')
    arm.edit_bones['head'].use_connect = True
    bone(arm, 'jaw', (0.44, 0, 0.26), (0.56, 0, 0.20), 'head', deform=False)
    bone(arm, 'tail', (-0.30, 0, 0.22), (-0.52, 0, 0.10), 'spine1')
    for s, y in (('L', 1), ('R', -1)):
        bone(arm, 'flipper.' + s, (0.20, 0.24 * y, 0.17), (0.32, 0.40 * y, 0.05), 'spine2', deform=False)
        bone(arm, 'rearflip.' + s, (-0.41, 0.05 * y, 0.10), (-0.60, 0.10 * y, 0.03), 'tail', deform=False)
        bone(arm, 'eye.' + s, (0.565, 0.105 * y, 0.475), (0.645, 0.12 * y, 0.475), 'head', deform=False)
        bone(arm, 'brow.' + s, (0.555, 0.105 * y, 0.585), (0.585, 0.105 * y, 0.585), 'head', deform=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # skin the body with automatic weights
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    # ---- face parts (rigid on the head bone) ----
    parts = []
    for s, y in (('L', 1), ('R', -1)):
        pad = L(uv_sphere(f'{prefix}_pad.{s}', loc=(0.585, 0.068 * y, 0.31), scale=(0.088, 0.092, 0.078)))
        assign(pad, m_pad); parts.append((pad, 'head'))
        # whisker dots
        for i, (dy, dz) in enumerate(((0.02, 0.02), (0.045, 0.0), (0.03, -0.025), (0.06, 0.025), (0.065, -0.015))):
            d = L(uv_sphere(f'{prefix}_dot{s}{i}', r=0.006, seg=12, rings=6,
                            loc=(0.585 + 0.08, (0.068 + dy * 0.55) * y, 0.31 + dz)))
            # push dots onto the pad surface
            pc = Vector((0.585, 0.068 * y, 0.31)); sc = Vector((0.088, 0.092, 0.078))
            v = Vector(d.location) - pc
            k = 1.0 / math.sqrt((v.x / sc.x) ** 2 + (v.y / sc.y) ** 2 + (v.z / sc.z) ** 2)
            d.location = pc + v * k * 0.99
            assign(d, m_dot); parts.append((d, 'head'))
        # whiskers: 3 tapered capsules sweeping out and back
        for i, ang in enumerate((-18, 0, 18)):
            w = L(capsule(f'{prefix}_whisk.{s}{i}', 0.13 if i else 0.16, 0.004, seg=8))
            w.location = (0.63, (0.11) * y, 0.305 + 0.014 * (1 - i))
            w.rotation_euler = Euler((0, math.radians(-ang * 0.6 + 8), math.radians(70 * y)), 'XYZ')
            assign(w, m_whisk); parts.append((w, 'head'))
        # tusks
        t = L(cone(f'{prefix}_tusk.{s}', 0.13, 0.024, 0.007))
        t.location = (0.585, 0.05 * y, 0.255)
        t.rotation_euler = Euler((0, math.radians(-10), 0))
        assign(t, m_tusk); parts.append((t, 'head'))
        # eyes
        e = L(uv_sphere(f'{prefix}_eye.{s}', r=1.0, seg=48, rings=24, loc=(0.565, 0.105 * y, 0.475),
                        scale=(EYE_R,) * 3))
        e.rotation_euler = Euler((0, 0, math.radians(10 * y)))
        assign(e, m_eye); parts.append((e, 'eye.' + s))
        # highlight specks are produced by the coat layer; lids:
        for lname, base in (('up', 0), ('lo', 180)):
            lid = L(hemisphere(f'{prefix}_lid{lname}.{s}', r=1.0))
            lid.location = (0.565, 0.105 * y, 0.475)
            lid.scale = (EYE_R * 1.07,) * 3
            lid.rotation_euler = Euler((math.radians(base), math.radians(-40 if lname == 'up' else 50), math.radians(10 * y)), 'ZYX')
            assign(lid, m_lid); parts.append((lid, 'eye.' + s))
        # brows
        b = L(capsule(f'{prefix}_brow.{s}', 0.10, 0.013, seg=16))
        bend = b.modifiers.new('bend', 'SIMPLE_DEFORM'); bend.deform_method = 'BEND'
        bend.deform_axis = 'Z'; bend.angle = math.radians(-60 * y)
        b.location = (0.575, 0.055 * y, 0.565)
        b.rotation_euler = Euler((0, math.radians(8), math.radians(90 * y)))
        assign(b, m_brow); parts.append((b, 'brow.' + s))
        # front flipper: upper arm capsule + paddle
        fl = L(metaball_mesh(f'{prefix}_flipper.{s}', [
            ((0.0, 0.0, 0.0), (0.075, 0.05, 0.05)),
            ((0.12, 0.0, -0.04), (0.12, 0.095, 0.03)),
        ], res=0.008))
        fl.location = (0.20, 0.235 * y, 0.12)
        fl.rotation_euler = Euler((0, math.radians(20), math.radians(35 * y)))
        assign(fl, m_flip); parts.append((fl, 'flipper.' + s))
        # rear flipper
        rf = L(metaball_mesh(f'{prefix}_rearflip.{s}', [((0.0, 0, 0), (0.10, 0.065, 0.02))], res=0.008))
        rf.location = (-0.52, 0.07 * y, 0.05)
        rf.rotation_euler = Euler((0, math.radians(-15), math.radians(180 - 18 * y)))
        assign(rf, m_flip); parts.append((rf, 'rearflip.' + s))

    nose = L(uv_sphere(prefix + '_nose', loc=(0.655, 0, 0.375), scale=(0.035, 0.052, 0.032)))
    assign(nose, m_nose); parts.append((nose, 'head'))
    mouth = L(uv_sphere(prefix + '_mouthbag', loc=(0.50, 0, 0.235), scale=(0.07, 0.075, 0.05)))
    assign(mouth, m_mouth); parts.append((mouth, 'head'))
    jaw = L(uv_sphere(prefix + '_jaw', loc=(0.50, 0, 0.215), scale=(0.065, 0.07, 0.05)))
    assign(jaw, m_head); parts.append((jaw, 'jaw'))

    # attach points (empties on the head bone) for Twitch
    bpy.context.view_layer.update()
    for nm, d, off in (('nose_seat', (1.0, 0, 1.25), 0.0), ('head_top', (0.0, 0, 1.0), 0.0)):
        loc, n = surface_hit(body, (0.40, 0, 0.40), d)
        em = L(bpy.data.objects.new(f'{prefix}_{nm}', None))
        em.empty_display_size = 0.05
        em.location = loc
        parts.append((em, 'head'))
    for o, b in parts:
        parent_to_bone(o, rig, b)
    return rig


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1] if sys.argv[-1].endswith('.blend') else '/tmp/tusko.blend')

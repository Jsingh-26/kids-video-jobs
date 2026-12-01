"""Build Twitch (lemming) to the frame plan's section A spec. Local +X forward, root between the soles at z=0."""
import math
import bpy
from mathutils import Vector, Euler
from common import *
from tusko import bone, parent_to_bone

C = {
    'body': '#F2B45A', 'belly': '#F9D58C', 'cap': '#C98A44', 'cheek': '#F6D9A0', 'nose': '#F08A8A',
    'teeth': '#FFFFFF', 'mouth': '#8A3030', 'iris': '#7A4A22', 'rim': '#3E2010', 'pupil': '#140A06',
    'lid': '#E3A04C', 'brow': '#6B4A2E', 'ear_in': '#E9A08A', 'hand': '#EFC08A', 'foot': '#D9A066',
    'whisk': '#FFF4E0',
}
EYE_R = 0.034


def mat_twitch(name):
    """Butterscotch fur look: lighter belly/front by object X, darker forehead cap by Z, fine bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.6
    p.inputs['Subsurface Weight'].default_value = 0.15
    p.inputs['Subsurface Radius'].default_value = (0.6, 0.35, 0.2)
    p.inputs['Subsurface Scale'].default_value = 0.01
    p.inputs['Sheen Weight'].default_value = 0.4
    p.inputs['Sheen Tint'].default_value = hexcol('#FFF0D8')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    # belly: x from 0.03 to 0.075 and z below 0.17
    mrx = nt.nodes.new('ShaderNodeMapRange')
    mrx.inputs['From Min'].default_value = 0.035; mrx.inputs['From Max'].default_value = 0.075
    nt.links.new(sep.outputs['X'], mrx.inputs['Value'])
    mrz = nt.nodes.new('ShaderNodeMapRange')
    mrz.inputs['From Min'].default_value = 0.165; mrz.inputs['From Max'].default_value = 0.14
    nt.links.new(sep.outputs['Z'], mrz.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(mrx.outputs['Result'], mul.inputs[0]); nt.links.new(mrz.outputs['Result'], mul.inputs[1])
    mix1 = nt.nodes.new('ShaderNodeMix'); mix1.data_type = 'RGBA'
    mix1.inputs[6].default_value = hexcol(C['body']); mix1.inputs[7].default_value = hexcol(C['belly'])
    nt.links.new(mul.outputs[0], mix1.inputs['Factor'])
    # cap stripe on top of the head, back of the face
    mrc = nt.nodes.new('ShaderNodeMapRange')
    mrc.inputs['From Min'].default_value = 0.235; mrc.inputs['From Max'].default_value = 0.255
    nt.links.new(sep.outputs['Z'], mrc.inputs['Value'])
    mrc2 = nt.nodes.new('ShaderNodeMapRange')
    mrc2.inputs['From Min'].default_value = 0.06; mrc2.inputs['From Max'].default_value = 0.03
    nt.links.new(sep.outputs['X'], mrc2.inputs['Value'])
    mulc = nt.nodes.new('ShaderNodeMath'); mulc.operation = 'MULTIPLY'
    nt.links.new(mrc.outputs['Result'], mulc.inputs[0]); nt.links.new(mrc2.outputs['Result'], mulc.inputs[1])
    mulc2 = nt.nodes.new('ShaderNodeMath'); mulc2.operation = 'MULTIPLY'; mulc2.inputs[1].default_value = 0.6
    nt.links.new(mulc.outputs[0], mulc2.inputs[0])
    mix2 = nt.nodes.new('ShaderNodeMix'); mix2.data_type = 'RGBA'
    nt.links.new(mix1.outputs[2], mix2.inputs[6]); mix2.inputs[7].default_value = hexcol(C['cap'])
    nt.links.new(mulc2.outputs[0], mix2.inputs['Factor'])
    nt.links.new(mix2.outputs[2], p.inputs['Base Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 3.0
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.0008
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def build(prefix='TW'):
    col = bpy.data.collections.new(prefix)
    bpy.context.scene.collection.children.link(col)

    def L(o):
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
        return o

    m_fur = mat_twitch(prefix + '_fur')
    m_cheek = mat_skin(prefix + '_cheek', C['cheek'], sss=0.15, noise=0.3, rough=0.6)
    m_nose = mat_plain(prefix + '_nose', C['nose'], rough=0.3, coat=0.5, sss=0.2)
    m_teeth = mat_plain(prefix + '_teeth', C['teeth'], rough=0.25, coat=0.4)
    m_mouth = mat_plain(prefix + '_mouth', C['mouth'], rough=0.6)
    m_lid = mat_skin(prefix + '_lid', C['lid'], sss=0.1, noise=0.2)
    m_brow = mat_plain(prefix + '_brow', C['brow'], rough=0.8)
    m_ear = mat_skin(prefix + '_earin', C['ear_in'], sss=0.4, noise=0.0)
    m_hand = mat_skin(prefix + '_hand', C['hand'], sss=0.2, noise=0.1)
    m_foot = mat_skin(prefix + '_foot', C['foot'], sss=0.1, noise=0.1)
    m_whisk = mat_plain(prefix + '_whisk', C['whisk'], rough=0.5)
    m_eye = mat_eye(prefix + '_eye', C['iris'], C['rim'], C['pupil'], 0.022, 0.0125, EYE_R)

    body = L(metaball_mesh(prefix + '_body', [
        ((0.0, 0, 0.10), (0.082, 0.092, 0.088)),
        ((0.012, 0, 0.19), (0.082, 0.09, 0.078)),
        ((-0.085, 0, 0.06), (0.016, 0.016, 0.016)),        # tail nub
    ], res=0.004))
    body.data.materials.append(m_fur)

    arm = bpy.data.armatures.new(prefix + '_arm')
    rig = L(bpy.data.objects.new(prefix + '_rig', arm))
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    bone(arm, 'root', (0, 0, 0), (0.06, 0, 0), deform=False)
    bone(arm, 'body', (0, 0, 0.03), (0, 0, 0.14), 'root')
    bone(arm, 'head', (0, 0, 0.14), (0.0, 0, 0.26), 'body')
    arm.edit_bones['head'].use_connect = True
    bone(arm, 'jaw', (0.06, 0, 0.16), (0.09, 0, 0.145), 'head', deform=False)
    bone(arm, 'tail', (-0.07, 0, 0.065), (-0.10, 0, 0.055), 'body', deform=False)
    for s, y in (('L', 1), ('R', -1)):
        bone(arm, 'arm.' + s, (0.04, 0.072 * y, 0.15), (0.066, 0.074 * y, 0.118), 'body', deform=False)
        bone(arm, 'leg.' + s, (0.0, 0.045 * y, 0.06), (0.01, 0.045 * y, 0.01), 'body', deform=False)
        bone(arm, 'foot.' + s, (0.01, 0.045 * y, 0.01), (0.06, 0.045 * y, 0.01), 'leg.' + s, deform=False)
        bone(arm, 'ear.' + s, (-0.01, 0.06 * y, 0.235), (-0.01, 0.08 * y, 0.26), 'head', deform=False)
        bone(arm, 'eye.' + s, (0.062, 0.042 * y, 0.215), (0.09, 0.046 * y, 0.215), 'head', deform=False)
        bone(arm, 'brow.' + s, (0.07, 0.042 * y, 0.258), (0.08, 0.042 * y, 0.258), 'head', deform=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    # Rigid head: the face parts are bone-parented to 'head', so the skin they sit on must follow 'head' fully.
    # Blend to 'body' over a neck band low on the ball (z 0.07-0.15).
    for g in list(body.vertex_groups):
        body.vertex_groups.remove(g)
    gb = body.vertex_groups.new(name='body'); gh = body.vertex_groups.new(name='head')
    for v in body.data.vertices:
        t = min(max((v.co.z - 0.07) / 0.08, 0.0), 1.0)
        w = t * t * (3 - 2 * t)
        if w < 1:
            gb.add([v.index], 1 - w, 'REPLACE')
        if w > 0:
            gh.add([v.index], w, 'REPLACE')

    HC = (0.012, 0, 0.19)
    bpy.context.view_layer.update()
    S = lambda d, off: tuple(on_surface(body, HC, d, off))
    parts = []
    nose_p = S((1, 0, -0.08), 0.004)
    for s, y in (('L', 1), ('R', -1)):
        ch = L(uv_sphere(f'{prefix}_cheek.{s}', loc=S((1, 0.62 * y, -0.42), -0.016), scale=(0.03, 0.034, 0.028)))
        assign(ch, m_cheek); parts.append((ch, 'head'))
        eye_p = S((1, 0.55 * y, 0.38), -EYE_R * 0.42)
        e = L(uv_sphere(f'{prefix}_eye.{s}', loc=eye_p, scale=(EYE_R,) * 3))
        e.rotation_euler = Euler((0, math.radians(-6), math.radians(14 * y)))
        assign(e, m_eye); parts.append((e, 'eye.' + s))
        for lname, base in (('up', 0), ('lo', 180)):
            lid = L(hemisphere(f'{prefix}_lid{lname}.{s}', r=1.0))
            lid.location = eye_p
            lid.scale = (EYE_R * 1.07,) * 3
            lid.rotation_euler = Euler((math.radians(base), math.radians(-52 if lname == 'up' else 60), math.radians(14 * y)), 'ZYX')
            assign(lid, m_lid); parts.append((lid, 'eye.' + s))
        b = L(capsule(f'{prefix}_brow.{s}', 0.032, 0.0042, seg=12))
        bend = b.modifiers.new('bend', 'SIMPLE_DEFORM'); bend.deform_method = 'BEND'
        bend.deform_axis = 'Z'; bend.angle = math.radians(-50 * y)
        b.location = S((1, 0.42 * y, 0.95), -0.002)
        b.rotation_euler = Euler((0, math.radians(35), math.radians(90 * y)))
        assign(b, m_brow); parts.append((b, 'brow.' + s))
        # ears: outer fur cup + pink inner
        ear = L(uv_sphere(f'{prefix}_ear.{s}', loc=(-0.012, 0.068 * y, 0.245), scale=(0.012, 0.022, 0.022)))
        ear.rotation_euler = Euler((math.radians(-25 * y), 0, math.radians(-20 * y)))
        assign(ear, m_fur); parts.append((ear, 'ear.' + s))
        ei = L(uv_sphere(f'{prefix}_earin.{s}', loc=(-0.004, 0.07 * y, 0.247), scale=(0.006, 0.015, 0.015)))
        ei.rotation_euler = ear.rotation_euler.copy()
        assign(ei, m_ear); parts.append((ei, 'ear.' + s))
        # arm + hand
        a = L(metaball_mesh(f'{prefix}_arm.{s}', [((0.0, 0, 0), (0.016, 0.016, 0.016)),
                                                     ((0.0, 0.004 * y, -0.035), (0.013, 0.013, 0.026))], res=0.003))
        a.location = (0.04, 0.072 * y, 0.15)
        a.rotation_euler = Euler((math.radians(-10 * y), math.radians(-35), 0))
        assign(a, m_fur); parts.append((a, 'arm.' + s))
        h = L(uv_sphere(f'{prefix}_hand.{s}', loc=(0.066, 0.074 * y, 0.118), scale=(0.014, 0.012, 0.015)))
        assign(h, m_hand); parts.append((h, 'arm.' + s))
        # foot
        f = L(uv_sphere(f'{prefix}_foot.{s}', loc=(0.025, 0.045 * y, 0.011), scale=(0.038, 0.019, 0.011)))
        assign(f, m_foot); parts.append((f, 'foot.' + s))
        leg = L(uv_sphere(f'{prefix}_leg.{s}', loc=(0.005, 0.045 * y, 0.035), scale=(0.022, 0.022, 0.028)))
        assign(leg, m_fur); parts.append((leg, 'leg.' + s))
        for i, ang in enumerate((-15, 0, 15)):
            w = L(capsule(f'{prefix}_whisk.{s}{i}', 0.05, 0.0012, seg=6))
            w.location = S((1, 0.75 * y, -0.30 + 0.06 * (1 - i)), 0.0)
            w.rotation_euler = Euler((0, math.radians(ang * 0.6), math.radians(65 * y)), 'XYZ')
            assign(w, m_whisk); parts.append((w, 'head'))
        tp = Vector(S((1, 0.0, -0.42), 0.0)); tp.y = 0.0068 * y; tp.z -= 0.012
        t = L(uv_sphere(f'{prefix}_tooth.{s}', loc=tp, scale=(0.0045, 0.0064, 0.0125)))
        assign(t, m_teeth); parts.append((t, 'head'))
    ml = L(capsule(prefix + '_mouthline', 0.03, 0.0018, seg=8))
    mlp = Vector(S((1, 0, -0.30), -0.001))
    ml.location = mlp + Vector((0, -0.015, 0))
    ml.rotation_euler = Euler((0, 0, math.radians(90)))
    mlb = ml.modifiers.new('bend', 'SIMPLE_DEFORM'); mlb.deform_method = 'BEND'; mlb.deform_axis = 'Z'
    mlb.angle = math.radians(0)
    assign(ml, m_brow); parts.append((ml, 'head'))
    nose = L(uv_sphere(prefix + '_nose', loc=nose_p, scale=(0.011, 0.013, 0.009)))
    assign(nose, m_nose); parts.append((nose, 'head'))
    mp = Vector(S((1, 0, -0.62), -0.022))
    mouth = L(uv_sphere(prefix + '_mouthbag', loc=mp, scale=(0.018, 0.02, 0.012)))
    assign(mouth, m_mouth); parts.append((mouth, 'head'))
    jaw = L(uv_sphere(prefix + '_jaw', loc=mp + Vector((0.002, 0, -0.008)), scale=(0.02, 0.024, 0.012)))
    assign(jaw, m_cheek); parts.append((jaw, 'jaw'))
    bpy.context.view_layer.update()
    for o, b in parts:
        parent_to_bone(o, rig, b)
    rig['head_centre'] = HC
    return rig


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()

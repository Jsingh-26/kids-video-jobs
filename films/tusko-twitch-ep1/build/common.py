"""Shared helpers for the Tusko and Twitch build (Blender 5.x, run headless with bpy)."""
import math
import bpy
from mathutils import Vector, Matrix

MB_K = 1.745  # metaball ellipsoid size that gives the wanted semi-axis at threshold 0.6 (measured)


def hexcol(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mat_skin(name, base, under=None, sss=0.12, rough=0.55, sheen=0.25, noise=0.15, z0=0.0, z1=0.3):
    """Soft cartoon skin: optional darker/lighter underside by object-space Z, light SSS, fine noise bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = rough
    p.inputs['Subsurface Weight'].default_value = sss
    p.inputs['Subsurface Radius'].default_value = (0.6, 0.3, 0.2)
    p.inputs['Subsurface Scale'].default_value = 0.02
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Roughness'].default_value = 0.5
    p.inputs['Sheen Tint'].default_value = hexcol('#FFE8D0')
    if under:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = z0
        mr.inputs['From Max'].default_value = z1
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.inputs[6].default_value = hexcol(under)
        mix.inputs[7].default_value = hexcol(base)
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
        nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = hexcol(base)
    if noise:
        tc2 = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 180.0
        nz.inputs['Detail'].default_value = 4.0
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = noise
        bump.inputs['Distance'].default_value = 0.002
        nt.links.new(tc2.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def mat_plain(name, col, rough=0.4, spec=0.5, emit=None, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexcol(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['Subsurface Weight'].default_value = sss
    p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = hexcol(emit[0])
        p.inputs['Emission Strength'].default_value = emit[1]
    return m


def mat_eye(name, iris, rim, pupil, iris_r, pupil_r, eye_r):
    """Sphere eye looking down local +X. Iris/pupil drawn by angle from +X (object space)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.05
    p.inputs['Coat Weight'].default_value = 1.0
    p.inputs['Coat Roughness'].default_value = 0.02
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    # radial distance in the YZ plane, only on the front half (x > 0)
    yz = nt.nodes.new('ShaderNodeVectorMath'); yz.operation = 'LENGTH'
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sep.outputs['Y'], comb.inputs['Y'])
    nt.links.new(sep.outputs['Z'], comb.inputs['Z'])
    nt.links.new(comb.outputs[0], yz.inputs[0])
    front = nt.nodes.new('ShaderNodeMath'); front.operation = 'GREATER_THAN'
    front.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs['X'], front.inputs[0])
    # object space radius is 1 (unit sphere scaled by object), so ratios are r/eye_r
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'EASE'
    pr, ir = pupil_r / eye_r, iris_r / eye_r
    cr.elements[0].position = 0.0
    cr.elements[0].color = hexcol(pupil)
    cr.elements[1].position = min(pr + 0.01, 0.98)
    cr.elements[1].color = hexcol(pupil)
    e = cr.elements.new(pr + 0.04); e.color = hexcol(iris)
    e = cr.elements.new(ir - 0.06); e.color = hexcol(iris, 1)
    e = cr.elements.new(ir - 0.01); e.color = hexcol(rim)
    e = cr.elements.new(ir + 0.015); e.color = hexcol('#FFFFFF')
    nt.links.new(yz.outputs['Value'], ramp.inputs['Fac'])
    # behind the eye stays white
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = hexcol('#FFFFFF')
    nt.links.new(front.outputs[0], mix.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    return m


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def uv_sphere(name, r=1.0, seg=48, rings=24, loc=(0, 0, 0), scale=(1, 1, 1), smooth=True):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc
    o.scale = scale
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return o


def hemisphere(name, r=1.0, seg=48, rings=24):
    """Upper half shell (z >= 0) with thickness, for eyelids. Opening faces -Z."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in [v for v in bm.verts if v.co.z < -1e-6]:
        bm.verts.remove(v)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=r * 0.06)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def capsule(name, length, r, seg=24):
    """Capsule along local +X from 0 to length."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=12, radius=r)
    for v in bm.verts:
        if v.co.x > 0:
            v.co.x += length - 2 * r if length > 2 * r else 0
        v.co.x += r
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def cone(name, length, r0, r1, seg=24):
    """Rounded cone along local -Z from 0 to -length (tusk)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=length)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -length / 2))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return o


def metaball_mesh(name, elems, res=0.012, threshold=0.6):
    """elems: list of (center, semi_axes, rotation_quat or None). Returns a mesh object (converted)."""
    mb = bpy.data.metaballs.new(name + '_mb')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = threshold
    for c, s, *rest in elems:
        e = mb.elements.new(type='ELLIPSOID')
        e.co = c
        e.radius = 1.0
        e.size_x, e.size_y, e.size_z = (s[0] * MB_K, s[1] * MB_K, s[2] * MB_K)
        if rest and rest[0] is not None:
            e.rotation = rest[0]
        if len(rest) > 1:
            e.stiffness = rest[1]
    tmp = link(bpy.data.objects.new(name + '_mbo', mb))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.metaballs.remove(mb)
    me.name = name
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def look_at_quat(direction, up=(0, 0, 1)):
    return Vector(direction).to_track_quat('X', 'Z')


def surface_hit(obj, origin, direction):
    """First surface point of obj along a ray from an inside origin (obj untransformed at build time)."""
    d = Vector(direction).normalized()
    ok, loc, nrm, idx = obj.ray_cast(Vector(origin), d, distance=10.0)
    if not ok:
        raise RuntimeError(f'no hit on {obj.name} from {origin} dir {direction}')
    return loc, nrm


def on_surface(obj, origin, direction, offset):
    """Point on obj's surface along the ray, moved by offset along the ray (negative = sink inside)."""
    loc, nrm = surface_hit(obj, origin, direction)
    return loc + Vector(direction).normalized() * offset

"""Ice floe set, sky, water, light and named cameras (frame plan section B)."""
import math
import bpy
import bmesh
from mathutils import Vector, Euler
from common import *

OUTLINE = [(-7.0, -2.0), (-5.5, -3.2), (-2.5, -3.5), (0.5, -3.4), (3.0, -3.6), (5.0, -3.0), (5.9, -1.0),
           (5.75, 1.6), (5.6, 4.2), (4.2, 5.3), (1.4, 5.2)]
OUTLINE_TAIL = [(-1.4, 4.6), (-3.5, 4.8), (-6.0, 3.6), (-7.2, 1.0)]
SUN_AZ, SUN_EL = 70.0, 7.0          # sun disc direction (degrees; azimuth 0 = +X, 90 = +Y)
S = (0.0, 0.0, 0.0)                  # the sunbeam spot

CAMERAS = {
    'WIDE': (35, (0, -10, 1.3), (0, 0.5, 0.45)),
    'DASH': (40, (0, -7.5, 1.1), (0, 0, 0.4)),
    'DUEL': (50, (0.6, -4.2, 0.45), (0.6, 0, 0.4)),
    'DUELW': (40, (0.4, -5.6, 0.5), (0.4, 0, 0.45)),
    'BUTTON': (50, (0.62, -5.6, 0.55), (0.62, -1.9, 0.3)),
}


def floe_outline(n_arc=24):
    pts = list(OUTLINE)
    # inlet: wall down x = 1.4 to (1.4, 2.15), semicircle centre (0, 2.15) r 1.4 through (0, 0.75), up x = -1.4
    pts.append((1.4, 2.15))
    for i in range(1, n_arc):
        a = math.radians(0 - 180 * i / n_arc)      # from 0 deg (1.4,2.15) round the bottom to 180 deg
        pts.append((1.4 * math.cos(a), 2.15 + 1.4 * math.sin(a)))
    pts.append((-1.4, 2.15))
    pts += OUTLINE_TAIL
    return pts


def wobble(pts, amp=0.06, step=0.35):
    """Subdivide the outline and add a gentle irregular edge so it doesn't read as a polygon."""
    out = []
    import random
    rnd = random.Random(7)
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        d = math.dist(a, b)
        n = max(1, int(d / step))
        for k in range(n):
            t = k / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if k:
                nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                w = amp * math.sin(i * 1.7 + k * 0.9) + rnd.uniform(-amp, amp) * 0.4
                x += nx * w; y += ny * w
            out.append((x, y))
    return out


def mat_ice():
    m = bpy.data.materials.new('ice_top')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexcol('#9FE6E6')
    p.inputs['Roughness'].default_value = 0.15
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (0.2, 0.7, 0.9)
    p.inputs['Subsurface Scale'].default_value = 0.3
    p.inputs['Coat Weight'].default_value = 0.6
    p.inputs['Coat Roughness'].default_value = 0.05
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # faint white fracture lines + snow dusting on x < -3.1
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 1.3
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.02; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    nt.links.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    snowx = nt.nodes.new('ShaderNodeMath'); snowx.operation = 'ADD'
    nt.links.new(sep.outputs['X'], snowx.inputs[0])
    sc = nt.nodes.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 0.8
    nt.links.new(nz.outputs['Fac'], sc.inputs[0]); nt.links.new(sc.outputs[0], snowx.inputs[1])
    snow = nt.nodes.new('ShaderNodeMapRange')
    snow.inputs['From Min'].default_value = -2.4; snow.inputs['From Max'].default_value = -3.4
    nt.links.new(snowx.outputs[0], snow.inputs['Value'])
    lines = nt.nodes.new('ShaderNodeMath'); lines.operation = 'MULTIPLY'; lines.inputs[1].default_value = 0.35
    nt.links.new(ramp.outputs['Color'], lines.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'
    m1.inputs[6].default_value = hexcol('#9FE6E6'); m1.inputs[7].default_value = hexcol('#E8FBFF')
    nt.links.new(lines.outputs[0], m1.inputs['Factor'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'
    nt.links.new(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = hexcol('#F4FBFF')
    nt.links.new(snow.outputs['Result'], m2.inputs['Factor'])
    nt.links.new(m2.outputs[2], p.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.12; rr.inputs['To Max'].default_value = 0.6
    nt.links.new(snow.outputs['Result'], rr.inputs['Value'])
    nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    return m


def build_floe(col):
    pts = wobble(floe_outline())
    me = bpy.data.meshes.new('floe')
    bm = bmesh.new()
    top = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    f = bm.faces.new(top)
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=f.edges[:]) if False else None
    res = bmesh.ops.extrude_face_region(bm, geom=[f])
    vs = [e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vs, vec=(0, 0, -0.5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('floe', me)
    col.objects.link(o)
    bev = o.modifiers.new('bevel', 'BEVEL'); bev.width = 0.06; bev.segments = 4; bev.limit_method = 'ANGLE'
    tri = o.modifiers.new('tri', 'TRIANGULATE')
    m_top = mat_ice()
    m_side = mat_plain('ice_side', '#3FB6C4', rough=0.2, sss=0.5, coat=0.5)
    me.materials.append(m_top); me.materials.append(m_side)
    for p in me.polygons:
        p.material_index = 0 if p.normal.z > 0.5 else 1
    return o


def build_world(sc):
    w = bpy.data.worlds.new('sky'); sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    geo0 = nt.nodes.new('ShaderNodeNewGeometry')
    inc0 = nt.nodes.new('ShaderNodeVectorMath'); inc0.operation = 'SCALE'; inc0.inputs['Scale'].default_value = -1
    nt.links.new(geo0.outputs['Incoming'], inc0.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(inc0.outputs[0], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = hexcol('#FFC9A8')
    cr.elements[1].position = 0.45; cr.elements[1].color = hexcol('#B9A3E0')
    e = cr.elements.new(0.12); e.color = hexcol('#F7A8C4')
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    # sun disc glow toward the sun direction
    sd = Vector((math.cos(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                 math.sin(math.radians(SUN_AZ)) * math.cos(math.radians(SUN_EL)),
                 math.sin(math.radians(SUN_EL))))
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = sd
    nt.links.new(tc.outputs['Generated'], dot.inputs[0]) if False else None
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    inc = nt.nodes.new('ShaderNodeVectorMath'); inc.operation = 'SCALE'; inc.inputs['Scale'].default_value = -1
    nt.links.new(geo.outputs['Incoming'], inc.inputs[0])
    nt.links.new(inc.outputs[0], dot.inputs[0])
    disc = nt.nodes.new('ShaderNodeMapRange'); disc.inputs['From Min'].default_value = 0.99978; disc.inputs['From Max'].default_value = 0.99985
    halo = nt.nodes.new('ShaderNodeMapRange'); halo.inputs['From Min'].default_value = 0.93; halo.inputs['From Max'].default_value = 1.0
    halo_p = nt.nodes.new('ShaderNodeMath'); halo_p.operation = 'POWER'; halo_p.inputs[1].default_value = 3.0
    nt.links.new(dot.outputs['Value'], disc.inputs['Value'])
    nt.links.new(dot.outputs['Value'], halo.inputs['Value'])
    nt.links.new(halo.outputs['Result'], halo_p.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'
    nt.links.new(ramp.outputs['Color'], m1.inputs[6]); m1.inputs[7].default_value = hexcol('#FFE2B0')
    nt.links.new(halo_p.outputs[0], m1.inputs['Factor'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'
    nt.links.new(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (14.0, 11.0, 6.5, 1.0)
    nt.links.new(disc.outputs['Result'], m2.inputs['Factor'])
    nt.links.new(m2.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    return sd


def build_water(col):
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.18))
    o = bpy.context.object; o.name = 'water'
    for c in o.users_collection:
        c.objects.unlink(o)
    col.objects.link(o)
    m = mat_plain('water', '#2FA7B8', rough=0.06, spec=0.5)
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 3, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    assign(o, m)
    return o


def build_bergs(col):
    import random
    rnd = random.Random(3)
    m = mat_plain('berg', '#BFD9F2', rough=0.35, sss=0.3)
    for i, (az, dist, h) in enumerate(((105, 70, 3.2), (122, 55, 2.2), (138, 85, 4.0), (35, 60, 2.6), (52, 80, 3.5), (88, 90, 1.5))):
        a = math.radians(az)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(dist * math.cos(a), dist * math.sin(a), 0))
        o = bpy.context.object; o.name = f'berg{i}'
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
        o.scale = (h * rnd.uniform(2.0, 3.2), h * rnd.uniform(1.0, 1.8), h)
        for v in o.data.vertices:
            v.co.z = max(v.co.z, 0) * (1 + 0.25 * rnd.random())
            v.co.x += rnd.uniform(-0.08, 0.08)
        o.location.z = -0.5
        for p in o.data.polygons:
            p.use_smooth = False
        assign(o, m)


def build_lights(col, sd):
    sun = bpy.data.objects.new('key_sun', bpy.data.lights.new('key_sun', 'SUN'))
    col.objects.link(sun)
    sun.data.energy = 2.6
    sun.data.color = hexcol('#FFB36B')[:3]
    sun.data.angle = math.radians(3)
    az, el = math.radians(SUN_AZ), math.radians(14)
    d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA'))
    col.objects.link(fill)
    fill.data.energy = 1400; fill.data.size = 6; fill.data.color = hexcol('#FFE1D6')[:3]
    fill.location = (-6, -8, 5)
    fill.rotation_euler = (Vector((0, 0, 0.3)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    bounce = bpy.data.objects.new('bounce', bpy.data.lights.new('bounce', 'AREA'))
    col.objects.link(bounce)
    bounce.data.energy = 150; bounce.data.size = 10; bounce.data.color = hexcol('#9FE6E6')[:3]
    bounce.location = (0, -6, -0.3)
    bounce.rotation_euler = (Vector((0, 0, 0.5)) - bounce.location).to_track_quat('-Z', 'Y').to_euler()
    # sunbeam spot on S
    beam = bpy.data.objects.new('beam', bpy.data.lights.new('beam', 'SPOT'))
    col.objects.link(beam)
    beam.data.energy = 4000; beam.data.color = hexcol('#FFD98A')[:3]
    beam.data.spot_blend = 0.35
    beam.location = Vector(S) + sd.normalized() * 8 + Vector((0, 0, 3))
    tgt = Vector(S)
    dist = (beam.location - tgt).length
    beam.data.spot_size = 2 * math.atan(0.6 * 1.25 / dist)
    beam.rotation_euler = (tgt - beam.location).to_track_quat('-Z', 'Y').to_euler()
    beam.data.shadow_soft_size = 0.2
    # faint cone toward the sun and a warm glow decal on the ice
    gl = mat_plain('beam_glow', '#FFD98A', emit=('#FFD98A', 0.6))
    gl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35
    gl.blend_method = 'BLEND' if hasattr(gl, 'blend_method') else None
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.62, fill_type='TRIFAN', location=(0, 0, 0.002))
    dec = bpy.context.object; dec.name = 'beam_decal'
    for c in dec.users_collection:
        c.objects.unlink(dec)
    col.objects.link(dec)
    decm = bpy.data.materials.new('beam_decal')
    decm.use_nodes = True
    nt = decm.node_tree
    out = nt.nodes['Material Output']
    for n in list(nt.nodes):
        if n.name != 'Material Output':
            nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol('#FFC870')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeAddShader')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.62
    nt.links.new(ln.outputs['Value'], mr.inputs['Value'])
    mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = 0.35; mr2.inputs['To Max'].default_value = 0.0
    nt.links.new(mr.outputs['Result'], mr2.inputs['Value'])
    nt.links.new(mr2.outputs['Result'], em.inputs['Strength'])
    nt.links.new(em.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    assign(dec, decm)
    return beam, dec


def build_cameras(col):
    cams = {}
    for name, (lens, pos, tgt) in CAMERAS.items():
        c = bpy.data.objects.new('CAM_' + name, bpy.data.cameras.new('CAM_' + name))
        col.objects.link(c)
        c.data.lens = lens
        c.data.sensor_width = 36
        c.location = pos
        c.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        c.data.clip_end = 500
        cams[name] = c
    return cams


def build(sc=None):
    sc = sc or bpy.context.scene
    col = bpy.data.collections.new('SET'); sc.collection.children.link(col)
    floe = build_floe(col)
    sd = build_world(sc)
    build_water(col)
    build_bergs(col)
    beam, dec = build_lights(col, sd)
    cams = build_cameras(col)
    return dict(floe=floe, beam=beam, decal=dec, cams=cams)

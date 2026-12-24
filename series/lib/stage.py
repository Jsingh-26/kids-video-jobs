"""Shared studio stage for the Glow Films cartoon series bibles (Blender 5.x, bpy).

new_scene()   empty scene, the films' colour settings, soft sky light + one warm sun, shadow catcher floor
orbit()       render one character from several angles (orthographic, transparent background)
Paths: series/lib is put on sys.path together with films/giffy-hic/build (the toon kit: mat_toon,
ellipsoid, tube, outline, ink hulls) so every series uses the exact same materials and line weight.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
for p in (HERE, os.path.join(ROOT, 'films', 'giffy-hic', 'build')):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Vector
from common import hexcol


def new_scene(sky='#DCEEFF', sky_strength=0.9, sun=3.2, sun_dir=(-35.0, 0.0, -40.0), exposure=-0.35):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = hexcol(sky); bg.inputs['Strength'].default_value = sky_strength
    sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = sun; sl.angle = math.radians(8)
    sl.color = (1.0, 0.97, 0.9)
    so = bpy.data.objects.new('sun', sl); sc.collection.objects.link(so)
    so.rotation_euler = tuple(math.radians(a) for a in sun_dir)
    return sc


def floor(sc, size=40.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.active_object; f.name = 'floor'
    f.is_shadow_catcher = True
    return f


def setup(sc, res=(600, 900), samples=24):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'


def camera(sc):
    cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM'))
    cam.data.type = 'ORTHO'; cam.data.clip_start = 0.01; cam.data.clip_end = 200
    sc.collection.objects.link(cam); sc.camera = cam
    return cam


def aim(cam, loc, target):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()


def orbit(sc, cam, center, height, azimuths, out_fmt, elev=6.0, dist=8.0, margin=1.12, sun=None):
    """Azimuth 0 = camera on -Y looking +Y (the films' canonical camera); 90 = camera on +X.
    The sun turns with the camera so every view is lit the same way."""
    c = Vector(center)
    res = sc.render.resolution_x / sc.render.resolution_y
    cam.data.ortho_scale = height * margin if res <= 1 else height * margin * res
    outs = []
    for az in azimuths:
        a, e = math.radians(az), math.radians(elev)
        loc = c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        aim(cam, loc, c)
        if sun is not None:
            sun.rotation_euler = (math.radians(42), 0, a + math.radians(-28))
        sc.render.filepath = out_fmt.format(az=int(az))
        bpy.ops.render.render(write_still=True)
        outs.append(sc.render.filepath)
    return outs


def cycles_ink():
    """The films' ink hull is built for Eevee. In Cycles the hull's inside faces block the sun (every
    shadow ray starts inside a hull), so the character renders dark. Make the ink seen by camera rays only."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.name.endswith('_ink') and m.name != 'GF_ink':
            continue
        nt = m.node_tree; N, L = nt.nodes, nt.links
        mix = next((n for n in N if n.type == 'MIX_SHADER'), None)
        geo = next((n for n in N if n.type == 'NEW_GEOMETRY'), None)
        if mix is None or geo is None or any(n.type == 'LIGHT_PATH' for n in N):
            continue
        lp = N.new('ShaderNodeLightPath')
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        L.new(lp.outputs['Is Camera Ray'], inv.inputs[1])
        mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
        L.new(geo.outputs['Backfacing'], mx.inputs[0]); L.new(inv.outputs[0], mx.inputs[1])
        L.new(mx.outputs[0], mix.inputs['Fac'])

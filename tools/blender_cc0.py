"""Blender helpers for the CC0 assets from tools/cc0_assets.py (run inside bpy).

Cartoon rule (Giffy test, Dec 3): Poly Haven and ambientCG are photo-real. In a toon film use them where
they add richness without changing the drawn look:
- hdri_light(): the HDRI lights the scene (soft sky bounce, warm ground bounce) while the camera still
  sees the film's own painted sky. This is the safe, high-value use.
- pbr_material(detail=...): a photo texture blended at low strength into an existing toon colour, for
  subtle grain on ground, bark or rock. Never a raw photo texture on a hero object.
- import_gltf(): props (rocks, logs, plants) only when they are recoloured to the film's palette.
"""
import math, os
import bpy


def hdri_light(scene, hdr_path, strength=0.6, rotation_deg=0.0, camera_sees_hdri=False):
    """Add an HDRI as world lighting. The existing world shader stays what the camera sees."""
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes, nt.links
    out = next(n for n in N if n.type == 'OUTPUT_WORLD')
    old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None
    env = N.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(hdr_path, check_existing=True)
    mapping = N.new('ShaderNodeMapping'); coord = N.new('ShaderNodeTexCoord')
    mapping.inputs['Rotation'].default_value[2] = math.radians(rotation_deg)
    L.new(coord.outputs['Generated'], mapping.inputs['Vector']); L.new(mapping.outputs['Vector'], env.inputs['Vector'])
    bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    L.new(env.outputs['Color'], bg.inputs['Color'])
    if camera_sees_hdri or old is None:
        L.new(bg.outputs['Background'], out.inputs['Surface'])
        return bg
    lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    L.new(bg.outputs['Background'], mix.inputs[1])       # every ray but the camera's sees the HDRI
    L.new(old, mix.inputs[2])                              # the camera sees the film's own sky
    L.new(mix.outputs['Shader'], out.inputs['Surface'])
    return bg


def _img(N, path, non_color=False):
    t = N.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        t.image.colorspace_settings.name = 'Non-Color'
    return t


def pbr_material(name, maps, scale=1.0, tint=None, detail=1.0, bump=0.3):
    """A material from texture maps. tint (RGBA) + detail < 1 keeps the toon colour and only adds grain."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']
    coord = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(coord.outputs['UV'], mp.inputs['Vector'])
    if 'diffuse' in maps:
        t = _img(N, maps['diffuse']); L.new(mp.outputs['Vector'], t.inputs['Vector'])
        col = t.outputs['Color']
        if tint is not None:
            mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'OVERLAY'
            mix.inputs['Factor'].default_value = detail
            mix.inputs['A'].default_value = tint
            L.new(col, mix.inputs['B']); col = mix.outputs['Result']
        L.new(col, p.inputs['Base Color'])
    elif tint is not None:
        p.inputs['Base Color'].default_value = tint
    if 'rough' in maps:
        t = _img(N, maps['rough'], True); L.new(mp.outputs['Vector'], t.inputs['Vector'])
        L.new(t.outputs['Color'], p.inputs['Roughness'])
    if 'normal' in maps:
        t = _img(N, maps['normal'], True); L.new(mp.outputs['Vector'], t.inputs['Vector'])
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        L.new(t.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
    return m


def import_gltf(path, collection=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    if collection is not None:
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            collection.objects.link(o)
    return new

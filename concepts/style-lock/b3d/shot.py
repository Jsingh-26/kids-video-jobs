"""Look-B 3D test: Bola and Pico peck-and-wake (3.5 s, 24 fps), the same gag as the painted B test.
Design target: /mnt/project-files/glow-films-new-series/style-lock/ (soft feature-film look: no ink lines,
soft felt and feather texture, glossy eyes, warm low key light from the top left, rim light, depth of field).
  python3 concepts/style-lock/b3d/shot.py OUTDIR [--res 960x540] [--samples 16] [--span 0:83] [--frames 0,15,40]
Run from the repo root. Frames are written as OUTDIR/f####.png.
"""
import math, os, sys, argparse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
for p in ('series/lib', 'series/cast', 'series/sets'):
    sys.path.insert(0, os.path.join(ROOT, p))
import bpy
from mathutils import Vector
import stage  # noqa: F401  (paths for the toon kit)
from common import hexcol
import bolapico_temple as TP, bola3d, pico3d

FPS, N = 24, 84


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def restyle(sc):
    """Look B: drop ink hulls, felt-soft characters, textured set, warm film light."""
    for o in bpy.data.objects:
        for m in list(o.modifiers):
            if m.name == 'ink':
                o.modifiers.remove(m)
        if o.name.startswith(('TP_sun', 'TP_ray', 'TP_cloud')):
            o.hide_render = True
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree; N_, L = nt.nodes, nt.links
        p = next((n for n in N_ if n.type == 'BSDF_PRINCIPLED'), None)
        if p is None:
            continue
        nm = m.name.lower()
        char = m.name.startswith(('BL_', 'PC_'))
        if any(k in nm for k in ('glint', 'pupil', 'white')):
            p.inputs['Emission Strength'].default_value = min(p.inputs['Emission Strength'].default_value, 0.08 if 'white' in nm else 2.0)
            p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.03
            continue
        if char:
            p.inputs['Roughness'].default_value = max(0.62, p.inputs['Roughness'].default_value)
            p.inputs['Sheen Weight'].default_value = 0.85
            p.inputs['Sheen Roughness'].default_value = 0.35
            p.inputs['Subsurface Weight'].default_value = 0.12
            p.inputs['Subsurface Scale'].default_value = 0.02
            p.inputs['Coat Weight'].default_value = 0.0
            if 'nose' in nm or 'beak' in nm:
                p.inputs['Sheen Weight'].default_value = 0.0; p.inputs['Roughness'].default_value = 0.38
                p.inputs['Coat Weight'].default_value = 0.35
            scale, strength = 900.0, 0.12
        else:
            scale, strength = 60.0, 0.25
            p.inputs['Roughness'].default_value = max(0.7, p.inputs['Roughness'].default_value)
        if not p.inputs['Normal'].is_linked and not ('beak' in nm or 'nose' in nm):
            tx = N_.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 8
            bp = N_.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = 0.002
            L.new(tx.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    # light (look B): low warm sun from behind the wall on the left (rim + long shadows), warm front fill
    key = bpy.data.objects['TP_key']; key.data.energy = 3.6; key.data.color = hexcol('#FFC985')[:3]; key.data.angle = math.radians(3)
    key.rotation_euler = Vector((0.55, -0.7, -0.42)).to_track_quat('-Z', 'Y').to_euler()
    rim = bpy.data.objects.new('B_front', bpy.data.lights.new('B_front', 'SUN')); sc.collection.objects.link(rim)
    rim.data.energy = 1.5; rim.data.color = hexcol('#FFE6C4')[:3]; rim.data.angle = math.radians(25)
    rim.rotation_euler = Vector((-0.35, 0.85, -0.4)).to_track_quat('-Z', 'Y').to_euler()
    fill = bpy.data.objects['TP_fill']; fill.data.energy = 0.3
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.35
    for nd in sc.world.node_tree.nodes:
        if nd.type == 'BACKGROUND': nd.inputs['Strength'].default_value = 1.1
        if nd.type == 'VALTORGB':
            for e, c in zip(nd.color_ramp.elements, ('#F2D3A0', '#FBE3B8', '#F3E6CC', '#BFD8E6')):
                e.color = hexcol(c)
    # depth: warm haze cards between the wall and the jungle, and in front of the far jungle
    for i, (y, a) in enumerate(((2.9, 0.16), (4.6, 0.26), (6.8, 0.4))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 2.0), rotation=(math.pi / 2, 0, 0))
        c = bpy.context.active_object; c.name = f'B_haze{i}'; c.scale = (30, 6, 1)
        m = bpy.data.materials.new(f'B_haze{i}'); m.use_nodes = True; nt = m.node_tree; N_, L = nt.nodes, nt.links
        for n in list(N_):
            if n.type != 'OUTPUT_MATERIAL': N_.remove(n)
        out = next(n for n in N_ if n.type == 'OUTPUT_MATERIAL')
        em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol('#FFE1B0'); em.inputs['Strength'].default_value = 1.0
        tr = N_.new('ShaderNodeBsdfTransparent'); mx = N_.new('ShaderNodeMixShader')
        tc = N_.new('ShaderNodeTexCoord'); sp = N_.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
        mp = N_.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = 0.25; mp.inputs['From Max'].default_value = 0.7
        mp.inputs['To Min'].default_value = a; mp.inputs['To Max'].default_value = a * 0.35
        L.new(sp.outputs['Y'], mp.inputs['Value'])
        L.new(mp.outputs['Result'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs['Surface'])
        c.data.materials.append(m); c.visible_shadow = False; c.visible_diffuse = False; c.visible_glossy = False


def haze(sc):
    """Warm atmospheric haze from the mist pass (cheaper than a volume)."""
    sc.view_layers[0].use_pass_mist = True
    sc.world.mist_settings.start = 4.0; sc.world.mist_settings.depth = 22.0; sc.world.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True
    nt = getattr(sc, 'compositing_node_group', None)
    if nt is None and hasattr(bpy.types, 'CompositorNodeTree') and hasattr(sc, 'compositing_node_group'):
        nt = bpy.data.node_groups.new('B_comp', 'CompositorNodeTree'); sc.compositing_node_group = nt
    if nt is None:
        nt = sc.node_tree
    N_, L = nt.nodes, nt.links
    for n in list(N_): N_.remove(n)
    rl = N_.new('CompositorNodeRLayers')
    mix = N_.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (1.0, 0.86, 0.66, 1.0) if False else (1.0, 0.86, 0.66, 1.0)
    mul = N_.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.55
    L.new(rl.outputs['Mist'], mul.inputs[0]); L.new(mul.outputs[0], mix.inputs['Factor'])
    L.new(rl.outputs['Image'], mix.inputs['A'])
    try:
        out = N_.new('CompositorNodeComposite'); L.new(mix.outputs['Result'], out.inputs[0])
    except RuntimeError:
        nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = N_.new('NodeGroupOutput'); L.new(mix.outputs['Result'], out.inputs[0])


def big_eyes(g, k):
    for e in g['eyes']:
        e['pv'].scale = tuple(v * k for v in e['pv'].scale)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    TP.build(sc)
    b = bola3d.build(); p = pico3d.build()
    b['root'].location = (0.22, -0.05, 0); b['root'].rotation_euler = (0, 0, math.pi)
    p['root'].location = (-0.62, -0.05, 0)
    restyle(sc)
    cam = bpy.data.objects.new('B_cam', bpy.data.cameras.new('B_cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 32; cam.location = (-0.2, -3.0, 0.32)
    cam.rotation_euler = (Vector((-0.2, 0.0, 0.62)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.6; cam.data.dof.focus_distance = 3.0
    pass  # compositor haze aborts headless on Blender 5.3
    return sc, b, p


def pose(f, b, p):
    """f in frames (0..83). Beats: taps at 14 and 22, the wait, Bola's take at 36, Pico jumps back 38-48."""
    # Pico: lean and peck
    lean, head, beak, wing, crest, x, z = 0.0, 0.0, 0.0, 0.0, 0.25, -0.62, 0.0
    for t0 in (10, 18):                               # anticipation 2f back, 4f down, hold 2, 4f up
        if t0 <= f < t0 + 12:
            u = f - t0
            k = -0.15 * ease(u / 2) if u < 2 else (ease((u - 2) / 4) if u < 6 else (1.0 if u < 8 else 1 - ease((u - 8) / 4)))
            lean = 0.55 * k; head = 0.35 * k
    eyes_p, brows_p = 'normal', 'none'
    if f >= 38:
        u = (f - 38) / 10.0
        x = -0.62 - 0.32 * ease(u); z = 0.22 * math.sin(math.pi * min(1, u)) if u < 1 else 0
        lean = -0.35 * (1 - ease(u * 1.2)); wing = 0.9 if u < 1 else 0.35; crest = 1.0
        eyes_p, brows_p = 'pop', 'high'; beak = 0.6
        if u >= 1:
            lean = -0.06 * math.sin((f - 48) * 0.6) * math.exp(-(f - 48) / 8.0)
    p['root'].location = (x, -0.05, z); p['root'].rotation_euler = (0, lean, 0)
    if f >= 38 and z < 0.01 and 48 <= f < 52:
        sq = 1 - 0.1 * (1 - (f - 48) / 4); p['root'].scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    elif 38 <= f < 48:
        p['root'].scale = (0.95, 0.95, 1.1)
    else:
        p['root'].scale = (1, 1, 1)
    pico3d.set_pose(p, wingUp=wing, crest=crest, beakOpen=beak, headRot=head, flap=(0.6 * math.sin(f * 1.6) if 38 <= f < 48 else 0))
    pico3d.set_face(p, eyes=eyes_p, brows=brows_p); big_eyes(p, 1.3)
    # Bola: dozing, two bumps, the take
    br = 0.012 * math.sin(2 * math.pi * f / 40.0)
    sx, sz, earsUp, eyes_b, lid, mouth = 1 - br / 2, 1 + br, 0.0, 'normal', 0.35, 'smile'
    for t in (16, 24):
        if t <= f < t + 3:
            k = 1 - (f - t) / 3.0; sx, sz = 1 + 0.05 * k, 1 - 0.06 * k
    lift = 0.0
    if f >= 36:
        u = f - 36
        seq = [(0.88, 1.2, 0.05), (0.88, 1.22, 0.07), (1.1, 0.9, 0.0), (1.08, 0.93, 0.0), (0.97, 1.04, 0.01), (0.99, 1.01, 0.0)]
        sx, sz, lift = seq[u] if u < len(seq) else (1, 1, 0)
        earsUp, eyes_b, lid, mouth = 1.0, 'pop' if u < 14 else 'wide', 1.0, 'o'
    b['root'].scale = (sx, 1 / math.sqrt(max(sx * sz, 0.5)), sz); b['root'].location.z = lift
    bola3d.set_face(b, eyes=eyes_b, mouth=mouth, earsUp=earsUp, lid=lid, look=(-0.3, 0.0) if f >= 36 else (0, -0.2)); big_eyes(b, 1.4)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--res', default='960x540'); ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--span', default='0:83'); ap.add_argument('--frames', default=''); ap.add_argument('--device', default='CPU')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    sc, b, p = build()
    w, h = map(int, a.res.split('x'))
    sc.render.engine = 'CYCLES'; sc.cycles.device = a.device; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    if a.device == 'GPU':
        prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'CUDA'; prefs.get_devices()
        for d in prefs.devices: d.use = True
    s0, s1 = map(int, a.span.split(':'))
    frames = [int(x) for x in a.frames.split(',')] if a.frames else range(s0, s1 + 1)
    for f in frames:
        pose(f, b, p)
        sc.render.filepath = os.path.join(a.out, f'f{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('frame', f, flush=True)


if __name__ == '__main__':
    main()

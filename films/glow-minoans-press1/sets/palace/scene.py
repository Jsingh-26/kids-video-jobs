"""Palace set, one entry point.  python scene.py OUT.png --cam hall|column|capital|doors|drain|stair|stair_down|well|magazine --light noon|lamps [--state NAME] [--w --h --spp] [--exr] [--dev CPU|OPTIX|CUDA] [--threads N] [--crop x0,x1,y0,y1]"""
import sys, os, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--cam', default='hall'); ap.add_argument('--light', default='noon'); ap.add_argument('--state', default='minoan'); ap.add_argument('--w', type=int, default=640); ap.add_argument('--h', type=int, default=360); ap.add_argument('--spp', type=int, default=32); ap.add_argument('--exr', action='store_true'); ap.add_argument('--dev', default='CPU'); ap.add_argument('--threads', type=int, default=2); ap.add_argument('--crop'); ap.add_argument('--grain', type=float, default=0.); ap.add_argument('--nofog', action='store_true'); ap.add_argument('--inline_fog', action='store_true'); ap.add_argument('--blend'); ap.add_argument('--exp', type=float, default=0.)
a = ap.parse_args(); t0 = time.time()
if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'index.json')): os.system(f'"{sys.executable}" "{os.path.dirname(os.path.abspath(__file__))}/textures.py"')
import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
import kit, hall, stair, magazine
SET = {'hall': 'hall', 'doors': 'hall', 'column': 'hall', 'capital': 'hall', 'drain': 'hall', 'column_tall': 'hall', 'bench': 'hall', 'well': 'stair', 'stair': 'stair', 'stair_down': 'stair', 'magazine': 'mag'}[a.cam]; noon = a.light == 'noon'
#        location            look at             mm  focus-dist fstop
CAM = {'hall': ((5.72, -2.95, 1.55), (-.55, 1.62, 1.72), 28, 7.2, 4.), 'doors': ((14.3, .62, 1.55), (4., .98, 1.50), 31, 6.5, 5.6), 'column_tall': ((4.55, -1.55, 1.35), (.02, 1.3, 1.35), 28, 5.4, 5.6), 'bench': ((4.35, .35, 1.25), (1.02, 2.98, .78), 35, 3.4, 4.),
       'column': ((1.75, -1.95, .80), (.02, 1.3, .47), 70, 3.45, 4.), 'capital': ((3.9, -1.6, 1.35), (0, 1.30, 3.12), 70, 5.1, 4.),
       'stair': ((8.45, 1.10, 1.50), (3.2, -.72, 2.50), 25, 4.9, 1.8),
       'drain': ((-1.05, -2.05, .50), (-2.42, -.86, -.16), 42, 1.85, 4.), 'well': ((1.28, -.50, 3.95), (5.45, -2.55, .55), 25, 5.4, 5.6),
       'stair_down': ((.35, 1.5, 3.85), (5.4, -.45, 1.35), 24, 4.5, 5.6), 'magazine': ((-1.05, .12, 1.02), (9., -.10, .86), 35, 3.9, 6.3)}[a.cam]
if SET == 'hall':
    if a.state == 'phrygian': hall.dress_phrygian(hall.build_shell(hall.PHRYGIAN))
    far = a.cam == 'doors'; an = hall.build_shell(dict(hall.MINOAN, second=True, south=[(.55, 1.65), (2.2, 3.3), (3.85, 4.95)]) if far else hall.MINOAN); hall.dress_minoan(an)
    if far: hall.partition_east(an, 5.5, 'first'); hall.partition_east(an, 11., 'second')
    w, W, h = 4.3, 8.2, 8.4
    if noon:
        kit.sun(*((236, 68) if a.cam == 'drain' else (217, 60)), 11., (1, .93, .82)); kit.area((-w/2, 0, h), (-w/2, 0, 0), (w-.1, W-.1), 2.5, (.72, .86, 1.)); kit.area((-.9, .6, 1.5), (4, .3, 1.6), (4.5, 2.6), 2.5, (1, .95, .87), 150, 'bounce'); kit.area((10.5, 0, 2.2), (0, 0, 1.2), (6, 2), .60, (.85, .92, 1), 180, 'fill')
        hall.motes((-1.7, -.2, .1), (1.1, 3.9, 3.4), 420, 3)
        if far: kit.area((14.6, 1.5, 3.3), (11.5, .6, 1.2), (3., 2.), 1.35, (1., .90, .76), 180, 'porch'); kit.area((8.6, -4.45, 1.2), (8.6, 0, .9), (4.6, 1.9), 8., (1., .84, .62), 180, 'south sky'); hall.motes((6.2, -3., .1), (10.8, 2., 2.2), 300, 5)
    else: kit.area((-w/2, 0, h), (-w/2, 0, 0), (w-.1, W-.1), .30, (.24, .42, 1.)); kit.sun(191, 52, .30, (.42, .60, 1.), 2.4); kit.area((10.5, 0, 2.2), (0, 0, 1.2), (6, 2), .004, (.4, .6, 1), 180, 'fill')
    hall.awning((-w, -W/2), (w, W), h); stair.window((-w, -2.7, 4.78), (0, 1, 0), 1.3, 1.5, 910); stair.window((-w, 1.1, 4.78), (0, 1, 0), 1.3, 1.5, 920)
    for i, p in enumerate(an['lamps']):
        if not ((i and a.cam in ('column', 'capital', 'drain')) or a.cam == 'column_tall'): kit.lamp('lamp', p, i*1.3+.2, not noon, W=19.)
    if a.cam in ('column', 'column_tall'): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('jarW2',) if a.cam == 'column_tall' else ('jarW', 'lidW'))]
    if not a.nofog:
        kit.fog((-4.25, -4.05, -.1), (9., 4.05, 8.3), .080 if noon else .010, g=.2 if noon else .5)
    EXP = {'column_tall': .75, 'bench': 1.3, 'hall': 1.0, 'doors': 2.0, 'drain': 1.6, 'column': .10, 'capital': 1.55}[a.cam] if noon else 2.05 if a.cam == 'bench' else 2.65
elif SET == 'stair':
    stair.build(); hall.awning((0, -5.6), (7.2, 5.2), 10.2, 3)
    if noon:
        kit.sun(*((243, 70) if a.cam == 'well' else (222, 60)), 11., (1, .93, .82)); kit.area((3.5, -3, 10.4), (3.5, -3, 0), (7., 5.), 3.2, (.72, .86, 1.)); kit.area((-3., .8, 5.2), (3, .8, 2.), (1.5, 1.5), 1.6, (.85, .92, 1), 180, 'fill'); hall.motes((1, -4.8, .2), (6.8, .6, 5), 420, 3)
    else: kit.area((3.5, -3, 10.4), (3.5, -3, 0), (7., 5.), 1.4, (.26, .45, 1.)); kit.lamp('lamp', (8.6, 1.35, 0), .3, True, W=16.); kit.lamp('lamp2', (-.5, 1.45, 2.1), 1.3, True, W=12.)
    kit.area((11.6, .7, 3.4), (11.6, .7, 0), (1., 1.), 2.2 if noon else .3, (1, .84, .66), 180, 'passage'); kit.area((3.4, -1.2, 3.4), (3.4, 3, 1.5), (6, 2.2), 1.5 if noon else .06, (1, .97, .91) if noon else (.4, .6, 1), 160, 'bounce')
    if not a.nofog:
        kit.fog((-3.3, -5.5, -.05), (9.9, 1.8, 10.2), .026 if noon else .009, g=.2 if noon else .5)
    EXP = (.45 if a.cam == 'well' else .85) if noon else 2.65
else:
    magazine.build()
    if noon: kit.sun(73, 47, 12., (1, .92, .80)); kit.area((6.4, .235, 3.6), (6.4, .235, 0), (.7, .77), 3.5, (.72, .86, 1.), 180, 'hatch'); kit.area((15., 0, 5.2), (13., 0, 0), (3.5, 6.), 5., (.75, .87, 1.)); kit.area((12.25, 0, 1.1), (6, 0, .8), (1.0, 1.9), 9., (1, .93, .82), 170, 'door'); kit.area((-1.2, 1.15, 2.6), (5, -.5, .4), (.7, .9), 17., (1., .95, .88), 180, 'fill')
    else: kit.area((15., 0, 5.2), (13., 0, 0), (3.5, 6.), .5, (.30, .48, 1.)); kit.area((12.25, 0, 1.1), (6, 0, .8), (1.0, 1.9), .55, (.36, .52, 1.), 170, 'door'); kit.lamp('lamp', (3.66, -.86, 0), .4, True, W=15., turn=2.6); kit.lamp('lamp2', (6.35, .36, 0), 1.9, True, W=8., wicks=1, turn=3.6); kit.lamp('lamp3', (9.6, -.40, 0), 1.9, True, W=5., wicks=1, turn=2.2); q = kit.area((.10, .95, 1.95), (2.1, -.5, .5), (.12, .12), 260., (1, .55, .24), 180, 'hung lamp out of frame')
    if noon: hall.motes((3.4, -.4, .1), (6.9, .8, 2.8), 420, 3, (.0006, .0014))
    if not a.nofog:
        kit.fog((-1.3, -1.4, 0.01), (11.95, 1.4, 2.85), .020 if noon else .012)
    EXP = 2.7 if noon else 3.0
    if not noon: bpy.data.materials['skyglow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .035; bpy.data.materials['skyglow'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.25, .42, 1, 1); bpy.data.materials['skyglow'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
if a.state == 'minoan' and not os.environ.get('NOWEAR'):
    import wear; wear.apply({'hall': 'hall', 'stair': 'stair', 'mag': 'mag'}[SET])
if not noon:
    for m_ in bpy.data.materials:                                             # polished gypsum mirrored the flames as a pale patch on the wall
        if m_.name.split('.')[0] in ('dadoA', 'dadoB'): m_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .04
print('built', round(time.time()-t0, 1), 's', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')//1000, 'k polys', flush=True)
# ---------------- camera
loc, tgt, mm, fd, fs = CAM
if os.environ.get('CAMX'): v_ = list(map(float, os.environ['CAMX'].split(','))); loc, tgt, mm = tuple(v_[:3]), tuple(v_[3:6]), v_[6]   # quick framing tests
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = loc
cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = mm; cd.sensor_width = 36; cd.clip_start = .05; cd.dof.use_dof = True; cd.dof.focus_distance = fd; cd.dof.aperture_fstop = fs; cd.shift_y = {'doors': -.085, 'column_tall': .068}.get(a.cam, 0.)
wld = bpy.data.worlds.new('w'); sc.world = wld; wld.color = (0, 0, 0); wld.use_nodes = True; [setattr(n_.inputs['Strength'], 'default_value', 0.) for n_ in wld.node_tree.nodes if n_.type == 'BACKGROUND']
# ---------------- render settings
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
c.max_bounces = 6; c.diffuse_bounces = 4; c.glossy_bounces = 2; c.transmission_bounces = 1; c.volume_bounces = 0; c.sample_clamp_indirect = 4.; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; c.blur_glossy = 1.; c.use_auto_tile = False
if a.dev != 'CPU':
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = a.dev; pr.get_devices(); [setattr(d, 'use', d.type == a.dev) for d in pr.devices]; c.device = 'GPU'; c.denoising_use_gpu = True
for kv in filter(None, os.environ.get('CY', '').split(',')): k_, v_ = kv.split('='); setattr(c, k_, type(getattr(c, k_))(float(v_)))   # quick test overrides
if os.environ.get('NOSSS'): [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'], 'default_value', 0) for m in bpy.data.materials if m.node_tree and 'Principled BSDF' in m.node_tree.nodes]
if os.environ.get('NOMICRO'):
    for m in bpy.data.materials:
        if m.node_tree:
            for n_ in list(m.node_tree.nodes):
                if n_.type == 'TEX_NOISE': m.node_tree.nodes.remove(n_)
r = sc.render; r.resolution_x, r.resolution_y = a.w, a.h; r.resolution_percentage = 100; r.threads_mode = 'FIXED'; r.threads = a.threads; r.use_persistent_data = False
if a.crop: r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, y0, y1 = map(float, a.crop.split(',')); r.border_min_y, r.border_max_y = 1-y1, 1-y0
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast' if noon else 'AgX - Medium High Contrast'
except TypeError: pass
sc.view_settings.exposure = EXP+a.exp; vl = sc.view_layers[0]
if a.exr:
    vl.use_pass_z = vl.use_pass_normal = vl.use_pass_diffuse_color = vl.use_pass_mist = True; wld.mist_settings.start, wld.mist_settings.depth = 1., 14.
im = r.image_settings; out = os.path.abspath(a.out); stem = os.path.splitext(out)[0]
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
def fmt(kind):
    if kind == 'png': im.media_type = 'IMAGE'; im.file_format = 'PNG'; im.color_mode = 'RGB'; im.color_depth = '8'
    if kind == 'exr': im.media_type = 'IMAGE'; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '32'; im.exr_codec = 'ZIP'
    if kind == 'multi': im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
def shoot(tag):
    """render, return scene-linear float RGB (top row last, as Blender stores it)"""
    fmt('exr'); t = f'{stem}.{tag}.tmp.exr'; r.filepath = t; t1 = time.time(); bpy.ops.render.render(write_still=True); print('render', tag, round(time.time()-t1, 1), 's', flush=True)
    b = bpy.data.images.load(t); b.colorspace_settings.name = 'Linear Rec.709'; w_, h_ = b.size; p = np.empty(w_*h_*4, np.float32); b.pixels.foreach_get(p); bpy.data.images.remove(b); os.remove(t); return p.reshape(h_, w_, 4)[..., :3].copy()
import cv2, math
def dust(shape):
    """slow uneven dust in the air, so that no shaft is a flat ruler-cut bar"""
    H_, W_ = shape[:2]; rg = np.random.default_rng(5); o_ = np.zeros((H_, W_), np.float32); am = 1.
    for n_ in (3, 7, 15, 31): o_ += am*cv2.resize(cv2.GaussianBlur(rg.normal(size=(n_*2+3, n_*2+3)).astype(np.float32), (0, 0), .8), (W_, W_), interpolation=cv2.INTER_CUBIC)[:H_]; am *= .62
    return np.clip(1+.30*o_/o_.std(), .35, 1.9)[..., None]
def halo(shape):
    """soft 1900 K glow round each visible flame, scene-linear, part of the air layer"""
    from bpy_extras.object_utils import world_to_camera_view
    H_, W_ = shape[:2]; o_ = np.zeros((H_, W_, 3), np.float32)
    if not kit.FLAMES: return o_
    x0, x1, y0, y1 = map(float, a.crop.split(',')) if a.crop else (0, 1, 0, 1); yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); X = x0+(xx+.5)/W_*(x1-x0); Y = 1-y1+(yy+.5)/H_*(y1-y0); asp = a.w/a.h; dg = bpy.context.evaluated_depsgraph_get()
    for fx, fy, fz, w_ in kit.FLAMES:
        P = Vector((fx, fy, fz)); q = world_to_camera_view(sc, cam, P); D = P-cam.location; ok = q.z > 0; org = cam.location.copy(); dist = D.length
        for _ in range(6):
            hit, loc_, _n, _i, ob_, _m = sc.ray_cast(dg, org, D.normalized(), distance=max((P-org).length-.05, 0))
            if not hit: break
            if ob_.name.startswith(('fog', 'mote', 'flame')): org = loc_+D.normalized()*.002; continue
            ok = False; break
        if not ok: continue
        k_ = cd.lens/36/dist; d_ = np.hypot(X-q.x, (Y-q.y)/asp)/k_; g_ = min(w_, 7.)/8*(.018*np.exp(-(d_/.030)**2)+.011/(1+(d_/.060)**2)**1.35*np.exp(-(d_/.45)**2)); o_ += g_[..., None]*np.array([1., .47, .15], np.float32)
    return o_
fogs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('fog')]; split = bool(fogs) and not a.inline_fog
for o in fogs: o.hide_render = split
I = shoot('beauty')
if a.exr: fmt('multi'); bpy.data.images['Render Result'].save_render(stem+'.exr', scene=sc)
if split:   # air as its own half-size layer: every surface black, only the haze scatters. 3x faster on CPU and usable as a moving layer later
    blk = kit.flat('blk', (0, 0, 0), 1., spec=0.)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in fogs:
            for k_ in range(len(o.data.materials)): o.data.materials[k_] = blk
    for o in fogs: o.hide_render = False
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.hide_render = True
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.angle = max(o.data.angle, math.radians(2.6))      # shaft edges blur with distance
    r.resolution_percentage = 50; c.samples = max(24, int(a.spp*.8)); c.max_bounces = 0; vl.use_pass_normal = vl.use_pass_diffuse_color = vl.use_pass_mist = vl.use_pass_z = False
    G = shoot('air'); G = cv2.resize(cv2.GaussianBlur(G, (0, 0), .8), (I.shape[1], I.shape[0]), interpolation=cv2.INTER_CUBIC); G = np.maximum(G, 0)*dust(I.shape)+halo(I.shape); I = I*.95+G
    if a.exr: cv_ = bpy.data.images.new('air', I.shape[1], I.shape[0], float_buffer=True); cv_.colorspace_settings.name = 'Linear Rec.709'; cv_.pixels.foreach_set(np.dstack([G, np.ones(G.shape[:2], np.float32)]).astype(np.float32).ravel()); fmt('exr'); cv_.save_render(stem+'_air.exr', scene=sc)
I = I*np.array([.965, 1., 1.075] if noon else [.84, 1.04, 1.62], np.float32)   # camera balance: noon a touch cool so gypsum reads white; lamps about 2700 K, flames stay amber and dusk reads blue
# lens: halation in scene-linear light round the bright well / flames
W_ = I.shape[1]; ev = 2.**sc.view_settings.exposure; hi = np.minimum(np.maximum(I-.9/ev, 0), 8/ev); g = sum(cv2.GaussianBlur(hi, (0, 0), W_*s_)*k_ for s_, k_ in ((.004, .05), (.018, .04), (.06, .035)))*np.array([1.05, .97, .88], np.float32); I = I+g
if not split: I = I+halo(I.shape)
b = bpy.data.images.new('final', W_, I.shape[0], float_buffer=True); b.colorspace_settings.name = 'Linear Rec.709'; b.pixels.foreach_set(np.dstack([I, np.ones(I.shape[:2], np.float32)]).astype(np.float32).ravel()); b.update(); fmt('png'); b.save_render(out, scene=sc)
# ---------------- gentle vignette, optional grain
I = cv2.imread(out).astype(np.float32)/255; H_, W_ = I.shape[:2]
if not a.crop: yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); d = np.hypot((xx/W_-.5)*1.05, (yy/H_-.5)*.8); I *= (1-.55*np.clip(d-.28, 0, 1)**1.35)[..., None]
if a.grain: I += np.random.default_rng(0).normal(0, a.grain, (H_, W_, 1))*(.4+.6*(1-I))
cv2.imwrite(out, (np.clip(I, 0, 1)*255+.5).astype(np.uint8))
import resource; print('peak MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024, 'total', round(time.time()-t0, 1), 's')

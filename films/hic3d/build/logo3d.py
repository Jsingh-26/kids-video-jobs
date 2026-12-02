"""The GIFFY logo in 3D: G, I and F are Giffy's spotted neck (grown as bevelled curves), his real
head sits on the G's top end, then "FY" pops in as chunky Bungee letters.
Built in its own local frame (letters in the XZ plane, facing -Y), parented to LOGO_root.
Logo.set(t) builds it over ~1.6 s, like the 2D logo (2D px * 0.005 = metres)."""
import math, os
import bpy
from mathutils import Vector
from common import hexcol
import giffy
from giffy import hid
from giffy import mat_toon, mat_spots, ellipsoid, tube, outline, assign, P

S = 0.005           # 2D pixels -> metres
W = 64 * S          # neck letter thickness (diameter)
H = 300 * S
_FD = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts'),
       os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hic', 'engine', 'fonts')]
FONT = next((os.path.join(d, 'Bungee-Regular.ttf') for d in _FD if os.path.exists(os.path.join(d, 'Bungee-Regular.ttf'))), os.path.join(_FD[-1], 'Bungee-Regular.ttf'))


def _curve(name, pts, coll, mat, r=W / 2):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_mode = 'ROUND'; cu.bevel_depth = r; cu.bevel_resolution = 6
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = 'SPLINE'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1)
    o = bpy.data.objects.new(name, cu); coll.objects.link(o)
    cu.materials.append(mat)
    ink = giffy.mat_outline()
    cu.materials.append(ink)
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = 0.022; s.offset = 1.0
    s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1
    return o


def _xz(x, y):
    """2D logo px (x right, y down, baseline at y=0) -> local metres (x right, z up)."""
    return Vector((x * S, 0, -y * S))


def build(sc):
    col = bpy.data.collections.new('Logo'); sc.collection.children.link(col)
    root = bpy.data.objects.new('LOGO_root', None); col.objects.link(root)
    neckm = mat_spots('LOGO_neck', 'Object', scale=4.4)
    mane = bpy.data.materials.get('GF_mane') or mat_toon('LOGO_mane', P['mane'])
    knob = bpy.data.materials.get('GF_knob') or mat_toon('LOGO_knob', P['knob'])
    hide = bpy.data.materials.get('GF_hide') or mat_toon('LOGO_hide', P['hide'])
    parts = {}
    R, gx, gy = 132, 118, -H / 2 / S
    arc = []
    for i in range(41):
        a = -0.8 - (i / 40) * (2 * math.pi - 0.8)
        arc.append(_xz(gx + math.cos(a) * R, gy + math.sin(a) * R * 1.12))
    parts['G'] = (_curve('LOGO_G', arc, col, neckm), 0.0, 0.5)
    parts['Gbar'] = (_curve('LOGO_Gbar', [_xz(gx + 40, gy + 10), _xz(gx + R, gy + 10)], col, neckm), 0.45, 0.2)
    IX = 392
    parts['I'] = (_curve('LOGO_I', [_xz(IX, 0), _xz(IX, -H / S)], col, neckm), 0.22, 0.4)
    FX = 500
    parts['F'] = (_curve('LOGO_F', [_xz(FX, 0), _xz(FX, -H / S)], col, neckm), 0.4, 0.4)
    parts['F1'] = (_curve('LOGO_Farm1', [_xz(FX, -H / S), _xz(FX + 110, -H / S)], col, neckm), 0.66, 0.25)
    parts['F2'] = (_curve('LOGO_Farm2', [_xz(FX, -H / S / 2 - 10), _xz(FX + 86, -H / S / 2 - 10)], col, neckm), 0.76, 0.25)
    for o, *_ in parts.values():
        o.parent = root
    # little horn knobs on the I, like ossicones
    horns = []
    for dx in (-18, 18):
        h = tube(f'LOGO_horn{dx}', [_xz(IX + dx, -H / S - 10), _xz(IX + dx * 1.3, -H / S - 46)], [0.04, 0.035], seg=12, coll=col)
        assign(h, hide); outline(h, 0.012); h.parent = root
        k = ellipsoid(f'LOGO_knob{dx}', _xz(IX + dx * 1.35, -H / S - 52), (0.075, 0.075, 0.075), seg=16, rings=8, coll=col)
        assign(k, knob); outline(k, 0.012); k.parent = root
        horns += [h, k]
    # mane tufts along the G and the I / F stems
    tufts = []
    for i in range(6, 38, 5):
        a = -0.8 - (i / 40) * (2 * math.pi - 0.8)
        p = _xz(gx + math.cos(a) * (R + 40), gy + math.sin(a) * (R + 40) * 1.12) + Vector((0, 0.03, 0))
        t = ellipsoid(f'LOGO_tuft{i}', p, (0.06, 0.05, 0.06), seg=14, rings=8, coll=col)
        assign(t, mane); outline(t, 0.01); t.parent = root; tufts.append((t, 0.5 * i / 40))
    # F Y letters
    letters = []
    for ch, lx, t0, rot in (('F', 740, 0.95, -0.08), ('Y', 935, 1.1, 0.07)):
        cu = bpy.data.curves.new(f'LOGO_{ch}', 'FONT')
        cu.body = ch
        try:
            cu.font = bpy.data.fonts.load(os.path.abspath(FONT), check_existing=True)
        except Exception as e:
            print('font', e)
        cu.size = 600 * S   # Bungee glyphs come out ~0.35 of size; this gives FY ~60% of the GIF height, as in 2D
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        cu.extrude = 0.07; cu.bevel_depth = 0.018; cu.bevel_resolution = 3
        o = bpy.data.objects.new(f'LOGO_{ch}', cu); col.objects.link(o)
        o.rotation_euler = (math.radians(90), rot, 0)
        piv = bpy.data.objects.new(f'LOGO_{ch}piv', None); col.objects.link(piv)
        piv.parent = root; piv.location = _xz(lx, -H / S / 2)
        o.parent = piv
        cu.materials.append(mat_toon(f'LOGO_{ch}mat', '#F58A2E', rough=0.45, coat=0.4))
        cu.materials.append(giffy.mat_outline())
        s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = 0.03; s.offset = 1.0
        s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1
        letters.append((piv, t0))
    # sparkle stars
    stars = []
    star_m = mat_toon('LOGO_star', '#FFE04A', emit=1.5)
    for i in range(5):
        st = ellipsoid(f'LOGO_star{i}', (0, 0, 0), (0.06, 0.02, 0.06), seg=12, rings=6, coll=col)
        assign(st, star_m); st.parent = root; stars.append(st)
    # face anchor: the G's top end, where Giffy's real head goes
    top = _xz(gx + math.cos(-0.8) * R, gy + math.sin(-0.8) * R * 1.12)
    anchor = bpy.data.objects.new('LOGO_face', None); col.objects.link(anchor)
    anchor.parent = root; anchor.location = top + Vector((0.05, -0.05, 0.02))
    L = {'col': col, 'root': root, 'parts': parts, 'horns': horns, 'tufts': tufts, 'letters': letters,
         'stars': stars, 'anchor': anchor}
    show(L, False)
    return L


def show(L, on):
    for o in L.get('objs') or list(L['col'].objects):
        hid(o, not on)


def _eo(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def _back(x):
    x = min(max(x, 0.0), 1.0)
    c = 2.4
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def set_logo(L, t):
    """t = seconds since the logo started."""
    show(L, t >= 0)
    if t < 0:
        return
    for name, (o, t0, d) in L['parts'].items():
        k = _eo((t - t0) / d)
        o.data.bevel_factor_end = max(0.001, k)
        hid(o, k <= 0.001)
    kI = _eo((t - 0.22) / 0.4)
    for o in L['horns']:
        hid(o, kI < 0.98)
        sc = _back((t - 0.62) / 0.25) if kI >= 0.98 else 0
        o.scale = (max(sc, 0.01),) * 3
    for o, tt in L['tufts']:
        k = _back((t - tt - 0.05) / 0.2)
        o.scale = (max(k, 0.01),) * 3
        hid(o, k <= 0.01)
    for piv, t0 in L['letters']:
        k = min(max((t - t0) / 0.28, 0), 1)
        s = _back(k)
        bob = math.sin((t - t0) * 5) * 0.03 * (1 if k >= 1 else 0)
        piv.scale = (max(s, 0.001),) * 3
        piv.location.z = H / 2 + bob
        for c in piv.children:
            hid(c, k <= 0)
    ks = (t - 1.4) / 0.35
    for i, st in enumerate(L['stars']):
        on = 0 < ks < 1
        hid(st, not on)
        if on:
            a = i * 1.26
            st.location = Vector((1000 * S + math.cos(a) * 0.6 * ks, -0.05, (H / S + 20) * S + math.sin(a) * 0.6 * ks))
            st.scale = (1.4 * (1 - ks) + 0.01,) * 3

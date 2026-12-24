"""Contact and physics check over every frame (plan section 5), from the posed scene, no render.
Usage: python3 check.py [F0 F1 STEP]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import film3d, story, giffy, savanna
from story import Y
F = film3d.build()
f0, f1, st = (int(a) for a in sys.argv[1:4]) if len(sys.argv) > 3 else (0, 3000, 1)
AIR = [(1200, 1260), (1471, 1488), (1531, 1551), (2011, 2028)]
TOUCH = [842, 857, 872]
bad = {}
def flag(k, f, msg):
    bad.setdefault(k, []).append((f, msg))
for f in range(f0, f1, st):
    t = f / 60
    try:
        o = film3d.apply(F, t)
    except Exception as e:
        import traceback
        print('APPLY FAIL', f, type(e).__name__, e.args[:1], flush=True)
        for fr in traceback.extract_tb(e.__traceback__)[-4:]:
            print('  ', fr.filename.split('/')[-1], fr.lineno, fr.line, flush=True)
        break
    if o.get('hidden'):
        continue
    bpy.context.view_layer.update()
    g = F.g
    air = any(a <= f < b for a, b in AIR)
    # 1-2 hooves on marks
    for i, (lg, hf, hip, mark) in enumerate(g['legs']):
        p = hf.matrix_world.translation
        if not air and p.z > 0.002:
            if not (2011 <= f < 2028 and i >= 2):
                flag('hoof_lift', f, f'hoof{i} z {p.z:.3f}')
    # neck path points
    pts = [bp.co.copy() for bp in g['spline'].bezier_points]
    rad = [bp.radius * (giffy.NECK_R0 + (giffy.NECK_R1 - giffy.NECK_R0) * i / (len(pts) - 1)) for i, bp in enumerate(g['spline'].bezier_points)]
    # 4 neck vs body ellipsoid (beyond u 0.12)
    Mb = g['body'].matrix_world
    Mi = Mb.inverted()
    for i in range(len(pts)):
        if i < 0.2 * len(pts):
            continue
        q = Mi @ pts[i]
        d = (q.x / 0.28) ** 2 + (q.y / 0.19) ** 2 + (q.z / 0.176) ** 2
        if d < 1.0:
            flag('neck_in_body', f, f'pt{i} inside body ({d:.2f})')
            break
    # 5 neck self-intersection (knot): points far apart along the curve must clear each other
    L = [0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    worst = 9; wi = None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if L[j] - L[i] < (rad[i] + rad[j]) * 1.6 + 0.04:
                continue
            gap = (pts[i] - pts[j]).length - rad[i] - rad[j]
            if gap < worst:
                worst = gap; wi = (i, j)
    if worst < 0.0:
        flag("neck_self", f, f"gap {worst:.3f} at {wi}")
    # neck vs ground
    zmin = min(p.z - r for p, r in zip(pts, rad))
    if zmin < 0.0:
        flag('neck_ground', f, f'{zmin:.3f}')
    # head: skull centre and radius
    face = g['face'].matrix_world.translation
    hs = g['head'].matrix_world.to_scale().x
    R = 0.40 * hs
    # 8/9 head vs trunk (trunk axis x 0.68 + shake, y 0.06, radius 0.06, up to z 1.75)
    tr = savanna.TREE
    if face.z < 2.0:
        dx = math.hypot(face.x - tr.x, face.y - tr.y) - R * 1.04 - 0.062
        if f in TOUCH:
            if not (-0.02 <= dx <= 0.03):
                flag('bonk_touch', f, f'gap {dx:.3f}')
        elif dx < 0.0 and not (837 <= f <= 880):
            flag('head_trunk', f, f'gap {dx:.3f}')
    # 10 head / ossicones vs canopy (underside z 2.10 over x 0.55-1.75, y > 0.35)
    top = face.z + R * 1.5
    if top > 2.08 and 0.4 < face.x < 1.8 and face.y + R > 0.35:
        flag('canopy', f, f'top {top:.2f}')
    # 13 puddle chin
    if o.get('bendK', 0) > 0.5:
        chin = face.z - R * 0.94
        if chin < 0.12:
            flag('puddle_chin', f, f'chin {chin:.3f}')
    # head vs ground
    if face.z - R * 0.94 < 0.02:
        flag('head_ground', f, f'{face.z - R:.3f}')
    # 22 pillow cloud vs neck (cloud stays behind the neck)
    pc = F.S['pillow']
    if not pc.hide_render:
        cf = pc.location.y - 0.45 / 2
        neck_back = max([p.y + r for p, r in zip(pts, rad) if p.z > 0.9] or [0])
        if cf < neck_back - 0.01:
            flag('cloud_front', f, f'cloud front {cf:.3f} neck back {neck_back:.3f}')
    if f % 300 == 0:
        print('checked to', f, flush=True)
print('=== CHECK REPORT', f0, f1, st)
for k, v in bad.items():
    print(f"{k}: {len(v)} frames:", " ".join(f"{a}:{b.split()[1]}" for a, b in v))
if not bad:
    print('all clear')

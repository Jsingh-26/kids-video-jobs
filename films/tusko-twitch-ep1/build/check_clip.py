"""Frame-by-frame physical check of a baked episode.
Reports, per frame range: body-body overlaps, prop overlaps, ice penetration, and face parts that
have come away from (or sunk into) their head surface.
Usage: python3 check_clip.py BAKED.blend [F0 F1 STEP] > report.txt"""
import sys, os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src = sys.argv[1]
f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
f1 = int(sys.argv[3]) if len(sys.argv) > 3 else 6360
step = int(sys.argv[4]) if len(sys.argv) > 4 else 3
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
O = bpy.data.objects

# face parts that must sit on the head surface: name -> allowed (min, max) signed gap in metres
FACE = {
    'TU_eye.L': (-0.09, 0.02), 'TU_eye.R': (-0.09, 0.02), 'TU_nose': (-0.08, 0.03),
    'TU_pad.L': (-0.10, 0.02), 'TU_pad.R': (-0.10, 0.02),
    'TW_eye.L': (-0.04, 0.012), 'TW_eye.R': (-0.04, 0.012), 'TW_nose': (-0.03, 0.012),
    'TW_cheek.L': (-0.04, 0.012), 'TW_cheek.R': (-0.04, 0.012),
}


def bvh(name, dg):
    o = O[name]
    if o.hide_render or o.hide_viewport:
        return None
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return BVHTree.FromPolygons(vs, polys)


def verts_world(name, dg):
    o = O[name].evaluated_get(dg)
    me = o.to_mesh()
    mw = o.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    o.to_mesh_clear()
    return pts


issues = {}


def flag(kind, f, val):
    issues.setdefault(kind, []).append((f, val))


for f in range(f0, f1, step):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    tu = bvh('TU_body', dg)
    tw = bvh('TW_body', dg)
    if tu and tw:
        n = len(tu.overlap(tw))
        if n:
            flag('TU_body x TW_body', f, n)
    for part in ('TU_tusk.L', 'TU_tusk.R', 'TU_flipper.L', 'TU_flipper.R', 'TU_rearflip.L', 'TU_rearflip.R'):
        b = bvh(part, dg)
        if b and tw:
            n = len(b.overlap(tw))
            if n:
                flag(f'{part} x TW_body', f, n)
    if 'snowball' in O and not O['snowball'].hide_render and O['snowball'].matrix_world.to_scale().x > 0.01:
        sb = bvh('snowball', dg)
        for nm, b in (('TU_body', tu), ('TW_body', tw)):
            if sb and b:
                n = len(sb.overlap(b))
                if n:
                    flag(f'snowball x {nm}', f, n)
    # ice: lowest point of each body versus the floe top (z = 0) where it is above the floe
    floe = O['floe']
    fl = bvh('floe', dg) or bvh('floe_cut', dg)
    for nm in ('TU_body', 'TW_body'):
        pts = verts_world(nm, dg)
        zmin = min(p.z for p in pts)
        low = min(pts, key=lambda p: p.z)
        hit = fl.ray_cast(Vector((low.x, low.y, 3.0)), Vector((0, 0, -1)))
        if hit[0] is not None:
            gap = low.z - hit[0].z
            if gap < -0.025:
                flag(f'{nm} into ice', f, round(gap, 3))
    # face parts on their heads
    for part, (lo, hi) in FACE.items():
        body = tu if part.startswith('TU') else tw
        c = O[part].matrix_world.translation
        loc, nrm, idx, dist = body.find_nearest(c)
        if loc is None:
            continue
        d = (c - loc)
        signed = dist if d.dot(nrm) > 0 else -dist
        if not (lo <= signed <= hi):
            flag(f'{part} off head', f, round(signed, 3))


def ranges(fr):
    out, a, b = [], None, None
    for f in fr:
        if a is None:
            a = b = f
        elif f - b <= step:
            b = f
        else:
            out.append((a, b)); a = b = f
    if a is not None:
        out.append((a, b))
    return out


for kind, lst in sorted(issues.items()):
    print(f'## {kind}: {len(lst)} sampled frames')
    for a, b in ranges([f for f, _ in lst]):
        vals = [v for f, v in lst if a <= f <= b]
        print(f'   {a}-{b}  worst {max(vals, key=lambda v: abs(v))}')
print('checked', f0, f1, 'step', step)

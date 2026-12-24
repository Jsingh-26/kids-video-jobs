"""The Glow Films toon kit for every cartoon series (Blender 5.x).

Re-exports Giffy's tested parts (films/giffy-hic/build/giffy.py) so all characters share one look:
mat_toon (soft toon plastic), outline (ink #22150F inverted hull), ellipsoid, tube, assign, hid.
Adds what the new cast needs: loft() for beaks and snouts with oval sections, mat_bands() for colour
bands along an axis (toucan beak), mat_grad() for a soft two-colour fade (meerkat cap), and cute_eye(),
the series' shared big glossy eye (white, dark pupil, two glints, lid, two lashes, closed / happy arcs).
House rules baked in: no spiral eyes, no teeth, brows never angry.
"""
import math
import stage  # noqa: F401  (puts films/giffy-hic/build on sys.path)
import bpy, bmesh
from mathutils import Vector, Matrix
from common import hexcol
from giffy import mat_toon, outline, ellipsoid, tube, assign, hid, _obj, mat_outline  # noqa: F401

INK = '#22150F'


def empty(col, name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.parent = parent; e.location = loc
    return e


def child(o, parent, loc=None):
    o.parent = parent
    if loc is not None:
        o.location = loc
    return o


def loft(name, sections, seg=20, coll=None, caps=True):
    """sections: list of (centre Vector, half-width (y), half-height (z)); the axis runs through the centres
    in the XZ plane. Oval sections, rounded caps."""
    bm = bmesh.new(); rings = []
    n = len(sections)
    for i, (c, hw, hh) in enumerate(sections):
        c = Vector(c)
        a, b = Vector(sections[max(i - 1, 0)][0]), Vector(sections[min(i + 1, n - 1)][0])
        t = (b - a).normalized()
        up = Vector((-t.z, 0, t.x))          # perpendicular to t in the XZ plane
        side = Vector((0, 1, 0))
        ring = [bm.verts.new(c + side * math.cos(2 * math.pi * k / seg) * hw + up * math.sin(2 * math.pi * k / seg) * hh)
                for k in range(seg)]
        rings.append(ring)
    for i in range(n - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    if caps:
        for ring, (c, _, _) in ((rings[0], sections[0]), (rings[-1], sections[-1])):
            v = bm.verts.new(Vector(c))
            for k in range(seg):
                try:
                    bm.faces.new((ring[k], ring[(k + 1) % seg], v))
                except ValueError:
                    pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _obj(name, bm, coll=coll)


def mat_bands(name, stops, axis='X', coord='Object', rough=0.45, spec=0.4, coat=0.3):
    """Hard colour bands along an object axis. stops: [(position, '#hex'), ...] in object units."""
    m = mat_toon(name, stops[0][1], rough=rough, spec=spec, coat=coat, sss=0.0)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs[coord], sep.inputs[0])
    lo, hi = stops[0][0], stops[-1][0]
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    L.new(sep.outputs[axis], mr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = hexcol(stops[0][1])
    cr.elements[1].position = 1.0; cr.elements[1].color = hexcol(stops[-1][1])
    for pos, col in stops[1:-1]:
        e = cr.elements.new((pos - lo) / (hi - lo)); e.color = hexcol(col)
    L.new(mr.outputs['Result'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    return m


def mat_grad(name, colA, colB, z0, z1, axis='Z', coord='Object', rough=0.6, sss=0.06):
    """Soft fade from colA (below z0) to colB (above z1)."""
    m = mat_toon(name, colA, rough=rough, sss=sss)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs[coord], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1
    L.new(sep.outputs[axis], mr.inputs['Value'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = hexcol(colA); mix.inputs[7].default_value = hexcol(colB)
    L.new(mr.outputs['Result'], mix.inputs['Factor'])
    L.new(mix.outputs[2], p.inputs['Base Color'])
    return m


def base_mats(prefix):
    """Materials every face shares."""
    return {
        'ink': mat_toon(prefix + 'inkline', INK, rough=0.6, spec=0.2),
        'white': mat_toon(prefix + 'white', '#FFFFFF', rough=0.35, coat=0.6, sss=0.0, emit=0.35),
        'pupil': mat_toon(prefix + 'pupil', INK, rough=0.08, coat=1.0, sss=0.0),
        'glint': mat_toon(prefix + 'glint', '#FFFFFF', emit=4.0, sss=0.0),
        'mouth': mat_toon(prefix + 'mouth', '#8E2A22', rough=0.7),
        'tongue': mat_toon(prefix + 'tongue', '#FF7F8F', rough=0.5),
        'cheek': mat_toon(prefix + 'cheek', '#FF8FA0', rough=0.8, emit=0.15),
    }


def cute_eye(col, P, M, lidmat, parent, loc, r, s, rot=(0, 0, 0), lashes=True, iris=0.62):
    """One big glossy eye looking down -Y of its pivot. r = vertical semi-axis. s = -1 left / +1 right
    (lashes on the outer corner). Returns the parts dict used by set_eye()."""
    pv = empty(col, f'{P}eye{s}', parent, loc); pv.rotation_euler = rot
    w = ellipsoid(f'{P}eyewhite{s}', (0, 0, 0), (r * 0.84, r * 0.5, r), seg=32, rings=16, coll=col)
    assign(w, M['white']); outline(w, r * 0.06); child(w, pv)
    pg = empty(col, f'{P}pupilgrp{s}', pv)
    pu = ellipsoid(f'{P}pupil{s}', (0, -r * 0.42, -r * 0.02), (r * iris, r * 0.16, r * iris * 1.12), seg=28, rings=14, coll=col)
    assign(pu, M['pupil']); child(pu, pg)
    g1 = ellipsoid(f'{P}glint1{s}', (-r * 0.22, -r * 0.6, r * 0.24), (r * 0.2, r * 0.06, r * 0.2), seg=16, rings=8, coll=col)
    assign(g1, M['glint']); child(g1, pg)
    g2 = ellipsoid(f'{P}glint2{s}', (r * 0.2, -r * 0.6, -r * 0.26), (r * 0.09, r * 0.04, r * 0.09), seg=12, rings=6, coll=col)
    assign(g2, M['glint']); child(g2, pg)
    lp = empty(col, f'{P}lidpivot{s}', pv)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    for v in [v for v in bm.verts if v.co.z < -0.02]:
        bm.verts.remove(v)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((r * 0.92, r * 0.6, r * 1.06, 1)), verts=bm.verts)
    lid = _obj(f'{P}lid{s}', bm, coll=col); assign(lid, lidmat); outline(lid, r * 0.06); child(lid, lp)
    parts = {'pv': pv, 'pg': pg, 'white': w, 'pupil': pu, 'g': (g1, g2), 'lp': lp, 'lid': lid, 's': s, 'r': r, 'lash': []}
    if lashes:
        for j, (a, l) in enumerate(((0.95, 0.55), (0.5, 0.5))):
            p0 = Vector((s * r * 0.72 * math.cos(a - 0.6), -r * 0.28, r * 0.9 * math.sin(a + 0.1)))
            p1 = p0 + Vector((s * math.cos(a - 0.35), -0.1, math.sin(a - 0.35))) * l * r
            ls = tube(f'{P}lash{s}{j}', [p0, p1], [r * 0.07, r * 0.045], seg=8, coll=col)
            assign(ls, M['ink']); child(ls, pv); parts['lash'].append(ls)
    arcs = {}
    for k, sign in (('closed', -1), ('happy', 1)):
        pts = [Vector((x * r * 0.78, -r * 0.5, sign * 0.28 * r * math.cos(x * 1.4) - sign * 0.1 * r)) for x in [i / 8 - 1 for i in range(17)]]
        a = tube(f'{P}eye{k}{s}', pts, [r * 0.085] * 17, seg=8, coll=col); assign(a, M['ink']); child(a, pv)
        arcs[k] = a
    parts.update(arcs)
    return parts


def set_eye(e, mode='normal', lid=1.0, look=(0.0, 0.0)):
    """mode: normal | wide | pop | pin | happy | closed | wink (wink closes the right eye only).
    Spiral / dizzy eyes do not exist (owner rule, Dec 2): anything unknown reads as wide."""
    if mode == 'wink':
        mode = 'closed' if e['s'] > 0 else 'normal'
    if mode not in ('normal', 'wide', 'pop', 'pin', 'happy', 'closed'):
        mode = 'wide'
    r = e['r']
    open_ = mode in ('normal', 'wide', 'pop', 'pin')
    big = 1.4 if mode == 'pop' else 1.15 if mode in ('wide', 'pin') else 1.0
    e['pv'].scale = (big, big, big)
    for o in (e['white'], e['pupil'], e['g'][0], e['g'][1], *e['lash']):
        hid(o, not open_)
    hid(e['closed'], mode != 'closed'); hid(e['happy'], mode != 'happy')
    ps = 0.42 if mode == 'pin' else 0.5 if mode == 'pop' else 0.82 if mode == 'wide' else 1.0
    e['pg'].scale = (ps, 1, ps)
    e['pg'].location = (look[0] * r * 0.3, 0, look[1] * r * 0.3)
    lid = max(0.0, min(1.0, lid))
    e['lp'].rotation_euler = (math.radians(90 - 180 * lid), 0, 0)
    hid(e['lid'], (not open_) or lid > 0.97)


def smile_curve(name, col, M, c, w, depth, r, n=17, sign=1):
    """A little ink smile (sign 1) or frown-free wobble lying on a surface facing -Y at point c."""
    pts = [Vector((c[0] + x * w, c[1], c[2] - sign * depth * math.cos(x * 1.3))) for x in [i / ((n - 1) / 2) - 1 for i in range(n)]]
    o = tube(name, pts, [r] * n, seg=8, coll=col); assign(o, M['ink'])
    return o


def bbox(objs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH' or o.hide_render:
            continue
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx

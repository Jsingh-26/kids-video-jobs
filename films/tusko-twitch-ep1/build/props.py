"""Keyed props and effects from the frame plan:
snowball, 14 snow chunks and the snow hat (B06b), shock ring (B06a), snow/ice puffs, sunbeam ribbon and bloom (B00),
crack line, floe swap and drifting raft carrying the beam (B09), second beam (B10b), sneeze cone (B08e).
Screen flashes, titles and the iris are 2D and live in overlay.py."""
import math, random
import bpy, bmesh
from mathutils import Vector, Euler, Quaternion, Matrix
from common import mat_skin, mat_plain, uv_sphere, assign, hexcol
import animate
import iceset

R = math.radians
BALL_END = 3164
C0 = Vector((1.83, -2.49, 0.55))          # ball centre at the flash
S = Vector((0, 0, 0))


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lumpy(name, r, seed, col, mat):
    col = col or bpy.data.collections['PROPS']
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + 0.12 * math.sin(3 * d.x + ph[0]) * math.cos(2 * d.y + ph[1]) + 0.08 * math.sin(4 * d.z + ph[2])
        v.co = d * r * k
        v.co.z *= 0.82
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    assign(o, mat)
    return o


def emissive(name, colour, strength, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexcol(colour)
    em.inputs['Strength'].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    m.diffuse_color = hexcol(colour)
    return m


def floor_xy(pts, x, y):
    """Point-in-polygon for the floe outline (so chunks land on ice, not water)."""
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1:
            inside = not inside
    return inside


class Props:
    def __init__(self, sc, setobjs):
        col = bpy.data.collections.new('PROPS'); sc.collection.children.link(col)
        self.col = col
        self.s = setobjs
        self.m_snow = mat_skin('snow', '#F4FBFF', sss=0.4, noise=0.6, rough=0.85)
        # snowball
        b = uv_sphere('snowball', r=1.0, seg=48, rings=24)
        for c in b.users_collection:
            c.objects.unlink(b)
        col.objects.link(b)
        dis = b.modifiers.new('lumps', 'DISPLACE')
        tex = bpy.data.textures.new('lumps', 'CLOUDS'); tex.noise_scale = 0.35
        dis.texture = tex; dis.strength = 0.06; dis.mid_level = 0.5
        assign(b, self.m_snow)
        self.ball = b
        self.ball_rot = Quaternion()
        self.prev_bc = None
        self._was_on = {}
        self._chunks_built = False
        self._build_ring()
        self._build_puff_pool(96)
        self._build_beam_extras()
        self._build_crack_and_raft()
        self._build_sneeze()
        self.events = []                     # puff events: (f0, centre, n, spread, dur, size, seed, colour)

    # ------------------------------------------------------------------ builders
    def _build_ring(self):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.018, major_segments=96, minor_segments=8)
        r = bpy.context.object; r.name = 'shock_ring'
        for c in r.users_collection:
            c.objects.unlink(r)
        self.col.objects.link(r)
        assign(r, mat_plain('ring', '#F4FBFF', rough=0.6, sss=0.3))
        r.scale = (0, 0, 0)
        self.ring = r

    def _build_puff_pool(self, n):
        self.pool = []
        m_puff = mat_skin('puff', '#FFFFFF', sss=0.5, noise=0.4, rough=0.9)
        m_fleck = mat_plain('fleck', '#E8FBFF', rough=0.1, sss=0.2, coat=0.6)
        self.m_puff, self.m_fleck = m_puff, m_fleck
        for i in range(n):
            o = lumpy(f'puff{i:02d}', 1.0, 100 + i, None, m_puff)
            o.scale = (0, 0, 0)
            self.pool.append(o)

    def _build_beam_extras(self):
        sd = Vector((math.cos(R(iceset.SUN_AZ)) * math.cos(R(iceset.SUN_EL)),
                     math.sin(R(iceset.SUN_AZ)) * math.cos(R(iceset.SUN_EL)), math.sin(R(iceset.SUN_EL))))
        self.sd = sd
        # ribbon: a thin glowing tube from the sun disc to S, grown by scaling along its length
        p0 = S + sd * 60.0
        me = bpy.data.meshes.new('ribbon')
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.05, radius2=0.05, depth=1.0)
        bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, -0.5))       # tube from z 0 to z -1
        bm.to_mesh(me); bm.free()
        rb = bpy.data.objects.new('ribbon', me); self.col.objects.link(rb)
        assign(rb, emissive('ribbon', '#FFE2A0', 6.0))
        rb.location = p0
        rb.rotation_euler = (S - p0).to_track_quat('-Z', 'Y').to_euler()
        self.ribbon_len = (S - p0).length
        rb.scale = (1, 1, 0)
        self.ribbon = rb
        # the beam's base energy, and a second beam (light + decal) for the button
        self.beam = self.s['beam']; self.decal = self.s['decal']
        self.beam_e = self.beam.data.energy
        self.beam_off = self.beam.location - S
        b2 = bpy.data.objects.new('beam2', self.beam.data.copy()); self.col.objects.link(b2)
        b2.rotation_euler = self.beam.rotation_euler.copy()
        d2 = self.decal.copy(); d2.name = 'beam_decal2'; self.col.objects.link(d2)
        self.beam2, self.decal2 = b2, d2

    def _build_crack_and_raft(self):
        pts = iceset.wobble(iceset.floe_outline())
        self.outline = pts
        # arc points of the inlet bottom that lie inside the raft's width
        idx = [i for i, (x, y) in enumerate(pts) if abs(x) < 0.85 and 0.6 < y < 1.2]
        i0, i1 = min(idx), max(idx)
        arc = pts[i0:i1 + 1]                     # runs from +x to -x
        yedge = 2.15 - math.sqrt(1.4 ** 2 - 0.85 ** 2)
        tongue = [(0.85, yedge)] + [(0.85, yedge * (1 - k / 4)) for k in range(1, 5)]
        tongue += [(0.85 * math.cos(-math.pi * k / 20), 0.85 * math.sin(-math.pi * k / 20)) for k in range(1, 20)]
        tongue += [(-0.85, yedge * k / 4) for k in range(0, 4)] + [(-0.85, yedge)]
        cut = pts[:i0] + tongue + pts[i1 + 1:]
        raft = tongue + list(reversed(arc))
        mt = self.s['floe'].data.materials[0]; ms = self.s['floe'].data.materials[1]
        self.floe_cut = self._slab('floe_cut', cut, mt, ms)
        self.raft = self._slab('raft', raft, mt, ms)
        for o in (self.floe_cut, self.raft):
            o.hide_render = True; o.hide_viewport = True
        # crack: dark hairline with a white frost edge, revealed by bevel factor
        path = [animate.crack_point(k / 120) for k in range(121)]
        self.cracks = []
        for nm, w, colr, z in (('crack_frost', 0.012, '#F2FBFF', 0.0012), ('crack', 0.004, '#163F4C', 0.0024)):
            cu = bpy.data.curves.new(nm, 'CURVE'); cu.dimensions = '3D'
            sp = cu.splines.new('POLY'); sp.points.add(len(path) - 1)
            for i, p in enumerate(path):
                sp.points[i].co = (p.x, p.y, z, 1)
            cu.bevel_depth = w; cu.bevel_resolution = 1
            cu.use_fill_caps = True
            cu.bevel_factor_mapping_end = 'SPLINE'
            cu.bevel_factor_end = 0.0
            o = bpy.data.objects.new(nm, cu); self.col.objects.link(o)
            o.scale = (1, 1, 0.25)
            assign(o, mat_plain(nm, colr, rough=0.5))
            self.cracks.append(o)

    def _slab(self, name, pts, mt, ms):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        top = [bm.verts.new((x, y, 0.0)) for x, y in pts]
        f = bm.faces.new(top)
        res = bmesh.ops.extrude_face_region(bm, geom=[f])
        vs = [e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=vs, vec=(0, 0, -0.5))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me)
        self.col.objects.link(o)
        bev = o.modifiers.new('bevel', 'BEVEL'); bev.width = 0.06; bev.segments = 4; bev.limit_method = 'ANGLE'
        o.modifiers.new('tri', 'TRIANGULATE')
        me.materials.append(mt); me.materials.append(ms)
        for p in me.polygons:
            p.material_index = 0 if p.normal.z > 0.5 else 1
        return o

    def _build_sneeze(self):
        me = bpy.data.meshes.new('sneeze')
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.02, radius2=0.55, depth=1.0)
        bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, 0.5))        # nose at z 0, mouth of cone at z 1
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('sneeze', me); self.col.objects.link(o)
        assign(o, emissive('sneeze', '#E6F7FF', 0.8, alpha=0.18))
        o.scale = (0, 0, 0)
        self.sneeze = o

    # ------------------------------------------------------------------ chunk plan (needs the episode tracks)
    def _plan_chunks(self, ep):
        rnd = random.Random(14)
        self.chunks = []
        tries = 0
        while len(self.chunks) < 14 and tries < 4000:
            tries += 1
            fl = rnd.randint(3200, 3260)
            ang = rnd.uniform(0, 2 * math.pi)
            rad = rnd.uniform(0.6, 2.2)
            x, y = C0.x + rad * math.cos(ang), C0.y + rad * math.sin(ang)
            if not floor_xy(self.outline, x, y) or y < -3.15:
                continue
            tu = Vector(ep.ev['TU']['p'][fl]); tw = Vector(ep.ev['TW']['p'][fl])
            P = Vector((x, y, 0))
            if min((P - Vector((tu.x, tu.y, 0))).length, (P - Vector((tw.x, tw.y, 0))).length, P.length) < 0.5:
                continue
            if any((P - c['land']).length < 0.3 for c in self.chunks):
                continue
            apex = rnd.uniform(1.2, 2.6); r_ = rnd.uniform(0.08, 0.16)
            # the flight must clear Tusko: no point of the arc within 0.85 m of his root while below 1.1 m
            ok = True
            for k in range(1, 20):
                t = k / 20.0; fk = int(BALL_END + t * (fl - BALL_END))
                q = C0.lerp(P + Vector((0, 0, r_ * 0.8)), t)
                q.z += 4 * (apex - 0.5 * (C0.z + r_)) * t * (1 - t)
                tk = Vector(ep.ev['TU']['p'][fk])
                if (Vector((q.x, q.y)) - Vector((tk.x, tk.y))).length < 0.85 and q.z < 1.1:
                    ok = False; break
            if not ok:
                continue
            r = r_
            self.chunks.append(dict(land=P, fl=fl, r=r, apex=apex, spin=rnd.uniform(8, 20),
                                    axis=Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(),
                                    melt=rnd.randint(3300, 3390)))
        self.chunk_objs = [lumpy(f'chunk{i:02d}', c['r'], 200 + i, None, self.m_snow) for i, c in enumerate(self.chunks)]
        for o in self.chunk_objs:
            o.scale = (0, 0, 0)
        self.hat = lumpy('hat', 0.12, 77, None, self.m_snow)
        self.hat.scale = (0, 0, 0)
        # melt poofs for chunks, hat poof, other keyed puffs from the plan's notes
        for c in self.chunks:
            self.events.append((c['melt'] + 22, c['land'] + Vector((0, 0, c['r'] * 0.6)), 5, 0.22, 20, 0.05, c['melt'], 'puff'))
        self._built = True
        self._chunks_built = True

    # ------------------------------------------------------------------ per frame
    def update(self, f, ep, tu, tw):
        if not self._chunks_built:
            self._plan_chunks(ep)
            self._static_events(ep)
        self._ball(f)
        self._chunks(f, tu)
        self._ring(f, ep)
        self._puffs(f)
        self._beam(f)
        self._crack_raft(f)
        self._sneeze_at(f, tu)

    def _static_events(self, ep):
        tw = lambda f: Vector(ep.ev['TW']['p'][f])
        E = self.events
        E.append((430, tw(430) + Vector((0.05, 0, 0.02)), 8, 0.35, 12, 0.012, 430, 'fleck'))     # hockey stop
        E.append((2392, Vector((-4.20, 0.90, 0.05)), 10, 0.30, 24, 0.07, 2392, 'puff'))           # snow landing
        E.append((2412, Vector((-4.6, 0.50, 0.18)), 8, 0.30, 14, 0.012, 2412, 'fleck'))           # shake-off
        E.append((3164, C0, 12, 0.9, 16, 0.10, 3164, 'puff'))                                   # ball bursts
        E.append((1233, Vector((2.04, 2.25, 0.02)), 10, 0.30, 14, 0.014, 1233, 'fleck'))          # tusk anchor
        E.append((5492, Vector((0.94, 0, 0.02)), 10, 0.30, 14, 0.014, 5492, 'fleck'))             # second anchor

    def _ball(self, f):
        bc = animate.ball_centre(f)
        b = self.ball
        if bc is None or f > BALL_END:
            b.hide_render = True; b.hide_viewport = True
            b.location = (0, 0, -5)
            return
        b.hide_render = False; b.hide_viewport = False
        r = animate.ball_radius(f)
        c = Vector((bc[0].x, bc[0].y, r))
        if self.prev_bc is not None:
            d = c - self.prev_bc
            d.z = 0
            if d.length > 1e-6:
                axis = Vector((0, 0, 1)).cross(d.normalized())
                self.ball_rot = Quaternion(axis, d.length / r) @ self.ball_rot
        self.prev_bc = c
        b.location = c
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = self.ball_rot
        b.scale = (r, r, r)

    def _chunks(self, f, tu):
        for c, o in zip(self.chunks, self.chunk_objs):
            o.rotation_mode = 'QUATERNION'
            if f < BALL_END or f > c['melt'] + 30:
                o.scale = (0, 0, 0); o.location = C0
                continue
            if f <= c['fl']:
                t = (f - BALL_END) / (c['fl'] - BALL_END)
                p = C0.lerp(c['land'] + Vector((0, 0, c['r'] * 0.8)), t)
                p.z += 4 * (c['apex'] - 0.5 * (C0.z + c['r'])) * t * (1 - t)
                o.location = p
                o.rotation_quaternion = Quaternion(c['axis'], R(c['spin']) * (f - BALL_END))
                o.scale = (1, 1, 1)
            else:
                o.location = c['land'] + Vector((0, 0, c['r'] * 0.8))
                o.rotation_quaternion = Quaternion(c['axis'], R(c['spin']) * (c['fl'] - BALL_END))
                k = f - c['fl']
                sq = 0.70 + 0.30 * (1 - math.exp(-k / 3.0) * math.cos(k * 0.9))   # lands at ss 70, settles
                s = 1.0
                if f > c['melt']:
                    s = max(0.0, 1 - (f - c['melt']) / 30.0)
                o.scale = (s / math.sqrt(sq), s / math.sqrt(sq), s * sq)
                o.location.z = c['r'] * 0.8 * sq * s
        # the hat
        h = self.hat
        h.rotation_mode = 'QUATERNION'
        top = bpy.data.objects['TU_head_top'].matrix_world
        if f < BALL_END or f > 3426:
            h.scale = (0, 0, 0); h.location = C0
        elif f < 3262:
            t = (f - BALL_END) / (3262 - BALL_END)
            p = C0.lerp(top.translation + Vector((0, 0, 0.06)), smooth(t) * 0.3 + t * 0.7)
            p.z += 4 * 1.6 * t * (1 - t)
            h.location = p; h.scale = (1, 1, 1)
            h.rotation_quaternion = Quaternion((0, 1, 0), R(14) * (f - BALL_END))
        elif f < 3384:
            h.location = top @ Vector((0, 0, 0.0)) + Vector((0, 0, 0.06))
            h.rotation_quaternion = top.to_quaternion()
            k = f - 3262
            sq = 0.82 + 0.18 * (1 - math.exp(-k / 3.0) * math.cos(k * 0.9))
            h.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
            self._hat_rel = top.translation.copy()
        else:
            t = min((f - 3384) / 20.0, 1.0)
            a = getattr(self, '_hat_rel', C0) + Vector((0, 0, 0.06))
            b = a + Vector((1.4, -0.3, -a.z + 0.1))
            p = a.lerp(b, t); p.z += 4 * 0.7 * t * (1 - t)
            h.location = p
            h.rotation_quaternion = Quaternion((0, 1, 0), R(-18) * (f - 3384))
            s = 1.0 if f < 3404 else max(0.0, 1 - (f - 3404) / 10.0)
            h.scale = (s, s, s)
            if f == 3404:
                self.events.append((3404, b, 6, 0.25, 18, 0.05, 3404, 'puff'))

    def _ring(self, f, ep):
        r = self.ring
        if 3164 <= f < 3178:
            t = (f - 3164) / 14.0
            c = Vector(ep.ev['TU']['p'][3164])
            R_ = 0.2 + 2.8 * (1 - (1 - t) ** 2)
            th = 1.0 - t
            r.location = (c.x, c.y, 0.01)
            r.scale = (R_, R_, 0.35 * th)
            r.rotation_euler = (0, 0, 0)
            # torus minor radius scales with the object; keep the tube thin as it grows
            r.scale = (R_, R_, max(th, 0.02) * 0.5)
        else:
            r.scale = (0, 0, 0)

    def _puffs(self, f):
        used = 0
        for (f0, c, n, spread, dur, size, seed, kind) in self.events:
            if not (f0 <= f < f0 + dur):
                continue
            rnd = random.Random(seed)
            t = (f - f0) / dur
            for i in range(n):
                if used >= len(self.pool):
                    break
                o = self.pool[used]; used += 1
                a = rnd.uniform(0, 2 * math.pi); up = rnd.uniform(0.2, 1.0)
                d = Vector((math.cos(a), math.sin(a), up)).normalized()
                ease = 1 - (1 - t) ** 3
                p = c + d * spread * ease
                if kind == 'fleck':
                    p.z = c.z + up * spread * 1.6 * (t - t * t * 1.2)
                    p.z = max(p.z, 0.004)
                o.location = p
                s = size * (1.0 + 1.2 * t) * (1 - t) ** 0.7 if kind == 'puff' else size * (1 - t ** 4)
                o.scale = (s, s, s)
                o.active_material = self.m_puff if kind == 'puff' else self.m_fleck
        for o in self.pool[used:]:
            o.scale = (0, 0, 0)

    def _beam(self, f):
        # B00: ribbon grows from the sun 100-215, thins away by 240; spot and bloom come up at 215
        rb = self.ribbon
        if f < 100:
            rb.scale = (1, 1, 0)
        elif f < 215:
            t = smooth((f - 100) / 115.0)
            rb.scale = (1, 1, self.ribbon_len * t)
        elif f < 240:
            th = 1 - smooth((f - 215) / 25.0)
            rb.scale = (th, th, self.ribbon_len)
        else:
            rb.scale = (0, 0, 0)
        e = self.beam_e
        if f < 205:
            k = 0.0
        elif f < 215:
            k = smooth((f - 205) / 10.0)
        else:
            k = 1.0
        # B09: beam rides the raft from the crack; fades out as the raft sails to the sun
        off = Vector((0, 0, 0))
        if f >= 5392:
            off = animate.raft_centre(f)
            off.z = animate.raft_bob(f)[0]
        if f >= 5700:
            k *= 1 - smooth((f - 5700) / 90.0)
        self.beam.data.energy = e * k
        self.beam.location = S + self.beam_off + off
        tgt = S + off
        self.beam.rotation_euler = (tgt - self.beam.location).to_track_quat('-Z', 'Y').to_euler()
        if f < 215:
            ds = 0.0
        elif f < 225:
            ds = 1.45 * smooth((f - 215) / 10.0)
        elif f < 245:
            ds = 1.45 - 0.45 * smooth((f - 225) / 20.0)
        else:
            ds = 1.0
        if f >= 5700:
            ds *= 1 - smooth((f - 5700) / 90.0)
        self.decal.location = (off.x, off.y, 0.002 + off.z)
        self.decal.scale = (ds, ds, ds)
        # B10b: second beam fades in at (3.0,-1.9) at 5970 and slides to (0.45,-1.9) by 6040
        if f < 5970:
            k2, x2 = 0.0, 3.0
        else:
            k2 = smooth((f - 5970) / 30.0)
            x2 = 3.0 + (0.45 - 3.0) * smooth((f - 5970) / 70.0)
        c2 = Vector((x2, -1.9, 0))
        self.beam2.data.energy = e * k2
        self.beam2.location = c2 + self.beam_off
        self.beam2.rotation_euler = (c2 - self.beam2.location).to_track_quat('-Z', 'Y').to_euler()
        self.decal2.location = (c2.x, c2.y, 0.002)
        self.decal2.scale = (k2, k2, k2)

    def _crack_raft(self, f):
        t = 0.0 if f < 5312 else min((f - 5312) / 80.0, 1.0)
        show_crack = 5312 <= f < 5400
        for o in self.cracks:
            o.data.bevel_factor_end = t
            o.hide_render = not show_crack; o.hide_viewport = not show_crack
        cut = f >= 5392
        self.s['floe'].hide_render = cut; self.s['floe'].hide_viewport = cut
        self.floe_cut.hide_render = not cut; self.floe_cut.hide_viewport = not cut
        raft_on = 5392 <= f < 5900
        self.raft.hide_render = not raft_on; self.raft.hide_viewport = not raft_on
        if raft_on:
            c = animate.raft_centre(f)
            z, tilt = animate.raft_bob(f)
            self.raft.location = (c.x, c.y, z)
            self.raft.rotation_euler = (0, R(tilt), 0)
        else:
            self.raft.location = (0, 0, 0)

    def _sneeze_at(self, f, tu):
        o = self.sneeze
        if 4908 <= f < 4926:
            nose = bpy.data.objects['TU_nose'].matrix_world.translation
            face = tu.matrix_world.to_quaternion() @ Vector((1, 0, 0))
            d = Vector((face.x, face.y, 0.05)).normalized()
            L = 2.2 * smooth((f - 4908) / 4.0)
            fade = 1.0 if f < 4916 else 1 - (f - 4916) / 10.0
            o.location = nose
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            o.scale = (fade * max(L, 0.01) / 2.2 * 1.0 + 0.0, fade * max(L, 0.01) / 2.2, max(L, 0.01))
        else:
            o.scale = (0, 0, 0)

    # ------------------------------------------------------------------ record
    def record(self, rec, f):
        b = self.ball
        rec.put(b, 'location', f, b.location)
        rec.put(b, 'rotation_quaternion', f, b.rotation_quaternion)
        rec.put(b, 'scale', f, b.scale)
        rec.put(b, 'hide_render', f, [b.hide_render])
        rec.put(b, 'hide_viewport', f, [b.hide_viewport])
        active = 3150 <= f <= 3440
        for o in self.chunk_objs + [self.hat]:
            if active:
                rec.put(o, 'location', f, o.location)
                rec.put(o, 'rotation_quaternion', f, o.rotation_quaternion)
                rec.put(o, 'scale', f, o.scale)
        rec.put(self.ring, 'location', f, self.ring.location) if 3150 <= f <= 3190 else None
        rec.put(self.ring, 'scale', f, self.ring.scale) if 3150 <= f <= 3190 else None
        for o in self.pool:
            on = o.scale.x > 0
            was = self._was_on.get(o.name, False)
            if on and not was:                     # zero key the frame before it appears
                rec.put(o, 'location', f - 1, o.location)
                rec.put(o, 'scale', f - 1, (0, 0, 0))
            if on or was:
                rec.put(o, 'location', f, o.location)
                rec.put(o, 'scale', f, o.scale)
            self._was_on[o.name] = on
        if f < 260:
            rec.put(self.ribbon, 'scale', f, self.ribbon.scale)
        for o in (self.beam, self.beam2):
            rec.put(o, 'location', f, o.location)
            rec.put(o, 'rotation_euler', f, o.rotation_euler)
            rec.put(o.data, 'energy', f, [o.data.energy])
        for o in (self.decal, self.decal2):
            rec.put(o, 'location', f, o.location)
            rec.put(o, 'scale', f, o.scale)
        if 5300 <= f <= 5410:
            for o in self.cracks:
                rec.put(o.data, 'bevel_factor_end', f, [o.data.bevel_factor_end])
                rec.put(o, 'hide_render', f, [o.hide_render])
                rec.put(o, 'hide_viewport', f, [o.hide_viewport])
        for o in (self.s['floe'], self.floe_cut, self.raft):
            rec.put(o, 'hide_render', f, [o.hide_render])
            rec.put(o, 'hide_viewport', f, [o.hide_viewport])
        if 5380 <= f <= 5910:
            rec.put(self.raft, 'location', f, self.raft.location)
            rec.put(self.raft, 'rotation_euler', f, self.raft.rotation_euler)
        if 4900 <= f <= 4930:
            rec.put(self.sneeze, 'location', f, self.sneeze.location)
            rec.put(self.sneeze, 'rotation_euler', f, self.sneeze.rotation_euler)
            rec.put(self.sneeze, 'scale', f, self.sneeze.scale)


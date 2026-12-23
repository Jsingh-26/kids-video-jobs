"""Mesh and material kit for the palace set: everything is numpy -> bpy mesh, nothing dead straight."""
import bpy, json, os, numpy as np, cv2
from functools import lru_cache
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex')
IDX = json.load(open(f'{TEX}/index.json'))
A = lambda *v: np.array(v, float)

# ------------------------------------------------------------ noise at points
@lru_cache(64)
def _lat(seed): return np.random.default_rng(seed).normal(size=(24, 24, 24)).astype(np.float32)
def n3(P, freq, seed=0, oct=3, gain=.5):
    P = np.asarray(P, float).reshape(-1, 3); o = np.zeros(len(P)); a = 1.
    for i in range(oct):
        q = P*freq*2**i+seed*3.7+i*11.3; f = np.floor(q); t = q-f; q = f+t*t*(3-2*t)
        o += a*map_coordinates(_lat(int(round(seed*7))+i+1000), q.T, order=1, mode='grid-wrap'); a *= gain
    return o*1.6

# ------------------------------------------------------------ mesh
def mesh(name, V, Fq, UV=None, mat=None, smooth=True, coll=None):
    V = np.asarray(V, np.float32); Fq = np.asarray(Fq, np.int32); k = Fq.shape[1]; me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Fq.size); me.loops.foreach_set('vertex_index', Fq.ravel())
    me.polygons.add(len(Fq)); me.polygons.foreach_set('loop_start', np.arange(0, Fq.size, k, dtype=np.int32))
    if UV is not None:
        UV = np.asarray(UV, np.float32); L = me.uv_layers.new(name='UV'); UV = UV[Fq.ravel()] if len(UV) == len(V) else UV; L.uv.foreach_set('vector', UV.ravel())
    if mat: me.materials.append(mat)
    me.update(calc_edges=True); me.validate(); me.shade_smooth() if smooth else me.shade_flat()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def inst(ob, loc, rotz=0., s=1., name=None):
    o = bpy.data.objects.new(name or ob.name+'_i', ob.data); o.location = loc; o.rotation_euler = (0, 0, rotz); o.scale = (s,)*3 if np.isscalar(s) else s; bpy.context.scene.collection.objects.link(o); return o
def gridfaces(nu, nv, wrapu=False):
    i = np.arange(nu if wrapu else nu-1); j = np.arange(nv-1); I, J = np.meshgrid(i, j); I, J = I.ravel(), J.ravel(); I2 = (I+1) % nu
    return np.stack([J*nu+I, J*nu+I2, (J+1)*nu+I2, (J+1)*nu+I], 1)
@lru_cache(8)
def hmap(name):
    h = cv2.imread(f'{TEX}/{name}_h.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; d = IDX[name]; return h*(d['hi']-d['lo'])+d['lo']
def hsample(name, uv, blur=2):
    h = hmap(name); h = cv2.blur(h, (blur*2+1,)*2); H, W = h.shape; return map_coordinates(h, [((1-uv[:, 1]) % 1)*(H-1), (uv[:, 0] % 1)*(W-1)], order=1, mode='grid-wrap')
def relief(name, O, U, V, w, h, tex, mat, res=.02, off=(0, 0), shear=None, holes=(), gain=1., wob=.01, seed=0):
    """wall/floor patch from a painted map: O lower-left corner, U x V = outward normal, metres. holes=[(u0,u1,v0,v1)]"""
    O, U, V = A(*O), A(*U), A(*V); n = np.cross(U, V); nu, nv = int(w/res)+2, int(h/res)+2
    u, v = np.meshgrid(np.linspace(0, w, nu), np.linspace(0, h, nv)); u, v = u.ravel(), v.ravel(); sz = IDX[tex]['size']; uv = np.stack([(u+off[0])/sz[0], (v+off[1])/sz[1]], 1)
    P = O+u[:, None]*U+v[:, None]*V; d = gain*hsample(tex, uv, max(1, int(res*150)))+wob*n3(P, .6, seed+5, 2); P = P+d[:, None]*n
    if shear is not None: P[:, 2] += shear(u)
    Fq = gridfaces(nu, nv)
    if len(holes):
        cu, cv_ = u[Fq].mean(1), v[Fq].mean(1); keep = np.ones(len(Fq), bool)
        for a, b, c, e in holes: keep &= ~((cu > a) & (cu < b) & (cv_ > c) & (cv_ < e))
        Fq = Fq[keep]
    return mesh(name, P, Fq, uv, mat)
def rbox(name, c, dims, mat, tex, bevel=.012, res=.05, amp=.004, chip=.012, seed=0, rot=0., sag=0., wear=0., taper=0., grain='long', frac=2.2):
    """rounded, bent, chipped box. c = centre, dims = full sizes; UV in metres of map `tex`, grain along the long side."""
    D = A(*dims)/2; rng = np.random.default_rng(int(seed*10)+991); bevel = min(bevel*.6, D.min()*.45); Vs, Fs, Us, k = [], [], [], 0; sz = IDX[tex]['size']; L = int(np.argmax(D))
    def ax(h): n = max(2, int(2*(h-bevel)/res)+1); return np.concatenate([[-h, -h+bevel*.35], np.linspace(-h+bevel, h-bevel, n), [h-bevel*.35, h]])
    X = [ax(h) for h in D]
    for a in range(3):
        b, e = [(1, 2), (2, 0), (0, 1)][a]
        for sg in (-1, 1):
            g1, g2 = np.meshgrid(X[b], X[e]); P = np.zeros((g1.size, 3)); P[:, a] = sg*D[a]; P[:, b] = g1.ravel(); P[:, e] = g2.ravel(); f = gridfaces(len(X[b]), len(X[e]))
            if sg < 0: f = f[:, ::-1]
            gv = b if (b == L or (e != L and b == 2)) else e; gu = e if gv == b else b
            if grain == 'z' and a != 2: gv, gu = 2, (b if e == 2 else e)
            o = rng.uniform(0, 1, 2); Us.append(np.stack([P[:, gu]/sz[0]+o[0], P[:, gv]/sz[1]+o[1]], 1)); Vs.append(P); Fs.append(f+k); k += len(P)
    P, Fq, uv = np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Us); inner = np.clip(P, -(D-bevel), D-bevel); d = P-inner; ln = np.linalg.norm(d, axis=1, keepdims=True); dn = d/ln
    Q = P+seed*1.37; edge = 1-np.abs(dn).max(1); ed = np.minimum(np.sort(D-np.abs(P), 1)[:, 1], .05)/.05
    P = inner+dn*bevel+dn*(amp*n3(Q, 1.7, seed+2, 4))[:, None]
    if chip and frac:                                                        # fractures: shallow curved planes that bite the arrises
        EL = 8*D.sum(); nc = int(min(90, EL*frac*rng.uniform(.6, 1.3))); r2 = np.random.default_rng(int(seed*13)+5)
        for _ in range(nc):
            ea = r2.choice(3, p=D/D.sum()); o1, o2 = [i for i in range(3) if i != ea]; dep = min(chip*.28*np.exp(r2.normal(0, .75)), chip*1.6, D.min()*.6); wdt = dep*r2.uniform(1.6, 4.5); nn = np.zeros(3); nn[o1], nn[o2] = r2.choice([-1, 1], 2)*A(1, r2.uniform(.35, 2.8)); nn[ea] = r2.normal(0, .35); nn /= np.linalg.norm(nn)
            cn = np.sign(nn)*D; cn[ea] = r2.uniform(-1, 1)*D[ea]; s_ = P[:, ea]-cn[ea]; ds = (P-cn)@nn+dep-s_**2/(2*wdt**2/(2*dep)); P -= np.clip(ds, 0, None)[:, None]*nn*(1+.0*s_[:, None])
    t = P[:, L]/D[L]; oth = [i for i in range(3) if i != L]
    for i in oth: P[:, i] *= 1+taper*t
    P[:, oth[0]] += amp*1.6*np.sin(t*2.1+seed); P[:, 2 if L != 2 else oth[1]] += (sag*(t*t-1) if L != 2 else amp*1.6*np.cos(t*1.7+seed))
    if wear: P[:, 2] -= wear*np.exp(-((P[:, 1]+.05*np.sin(seed*2.3))/(D[1]*.5))**2)*(P[:, 2] > 0)*(.6+.8*np.clip((P[:, 0]*np.sign(1)+D[0])/(2*D[0]), 0, 1))
    cr, sr = np.cos(rot), np.sin(rot); P[:, :2] = P[:, :2]@A([cr, sr], [-sr, cr]).reshape(2, 2)
    P += dn*(.0009*n3(Q, 24, seed+4, 2)*(chip > 0))[:, None]
    key = np.round(np.concatenate(Vs)*1e5).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    ob = mesh(name, P[first]+A(*c), inv[Fq], uv[Fq.ravel()], mat); ob.data.set_sharp_from_angle(angle=np.radians(26)); return ob
def lathe(name, prof, mat, tex=None, seg=128, amp=.003, seed=0, oval=.006, disp=None, uvrep=1., loc=(0, 0, 0), sub=1, bow=0., dgain=1., vrep=1., planar=0.):
    """prof [(r,z)...] bottom to top; disp(theta, z, s)->radial offset"""
    p = A(*[x for q in prof for x in q]).reshape(-1, 2)
    if sub > 1:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], len(p)*sub); p = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
        if len(p) > 9: k = np.hanning(7)[1:-1]; k /= k.sum(); q = np.stack([np.convolve(np.pad(p[:, i], 2, 'edge'), k, 'valid') for i in (0, 1)], 1); q[0], q[-1] = p[0], p[-1]; p = q
    n = len(p); th = np.linspace(0, 2*np.pi, seg+1); T, J = np.meshgrid(th, np.arange(n)); T, J = T.ravel(), J.ravel(); r, z = p[J, 0], p[J, 1]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; vv = s[J]/s[-1]; uv = np.stack([T/(2*np.pi)*uvrep, vv*vrep], 1); C = np.stack([np.cos(T)*r, np.sin(T)*r, z], 1)
    if planar: uv = np.stack([C[:, 0]/planar+.37*seed, C[:, 1]/planar+.21*seed], 1)
    d = amp*n3(C+seed, 2.6, seed+3, 4)+oval*r/.3*np.cos(2*T+seed)
    if disp is not None: d = d+disp(T, z, vv)
    if tex: d = d+dgain*hsample(tex, uv, 2)
    dr = np.gradient(p[:, 0]); dz = np.gradient(p[:, 1]); ln = np.hypot(dr, dz)+1e-9; nr, nz = (dz/ln)[J], (-dr/ln)[J]
    P = np.stack([np.cos(T)*(r+d*nr), np.sin(T)*(r+d*nr), z+d*nz], 1); H = p[:, 1].max()-p[:, 1].min()+1e-6
    P[:, 0] += bow*np.sin((z-p[:, 1].min())/H*np.pi+seed*.3); P[:, 1] += bow*.7*np.sin((z-p[:, 1].min())/H*np.pi*1.4+seed)
    return mesh(name, P+A(*loc), gridfaces(seg+1, n), uv, mat)
def tube(name, pts, rad, mat, seg=12, amp=.001, seed=0, uvs=(1, 1), twist=None):
    pts = np.asarray(pts, float); n = len(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = A(0, 0, 1) if abs(T[0, 2]) < .9 else A(1, 0, 0); rad = np.broadcast_to(rad, n); Vs = []
    for i in range(n):
        s = np.cross(T[i], up); s /= np.linalg.norm(s)+1e-9; u2 = np.cross(s, T[i]); up = u2; a = np.linspace(0, 2*np.pi, seg, endpoint=False); rr = rad[i]*(1 if twist is None else 1+.14*np.sin(twist*a*1+i*1.1)); Vs.append(pts[i]+np.outer(np.cos(a)*rr, s)+np.outer(np.sin(a)*rr, u2))
    V = np.concatenate(Vs); V += amp*n3(V, 30, seed, 2)[:, None]*(V-np.repeat(pts, seg, 0))/rad.max(); uv = np.stack([np.tile(np.arange(seg)/seg, n)*uvs[0], np.repeat(np.arange(n)/n, seg)*uvs[1]], 1); return mesh(name, V, gridfaces(seg, n, True), uv, mat)
def timber(name, pts, w, h, mat_, seed=0, amp=.004, uvs=(.5, 1.5)):
    """squared beam along a polyline in the x-z plane: straight, eased edges, slight adze unevenness"""
    pts = np.asarray(pts, float); n = len(pts); a = np.linspace(0, 2*np.pi, 40, endpoint=False); e = .16; cx = np.sign(np.cos(a))*np.abs(np.cos(a))**e*w/2; cz = np.sign(np.sin(a))*np.abs(np.sin(a))**e*h/2; d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); V = np.concatenate([p+np.outer(cx, A(0, 1, 0))+np.outer(cz, A(-t[2], 0, t[0])) for p, t in zip(pts, d)]); V += amp*n3(V*A(.35, 1, 1), 7, seed, 3)[:, None]*A(.2, 1, 1)*.6
    uv = np.stack([np.tile(np.arange(40)/40, n)*uvs[0], np.repeat(np.linspace(0, 1, n), 40)*uvs[1]], 1); o = mesh(name, V, gridfaces(40, n, True), uv, mat_); o.data.set_sharp_from_angle(angle=np.radians(40)); return o
def pebbles(name, pts, sizes, mat, seed=0, flat=.6):
    """merged little stones / flakes / litter"""
    rng = np.random.default_rng(seed); t = (1+5**.5)/2; B = A(-1,t,0,1,t,0,-1,-t,0,1,-t,0,0,-1,t,0,1,t,0,-1,-t,0,1,-t,t,0,-1,t,0,1,-t,0,-1,-t,0,1).reshape(-1, 3)/1.9
    Fi = np.array([0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1]).reshape(-1, 3); Vs, Fs, U = [], [], []
    for i, (p, s) in enumerate(zip(pts, sizes)):
        M = np.linalg.qr(rng.normal(size=(3, 3)))[0]; v = B*rng.uniform(.6, 1.2, (12, 1))*rng.uniform(.6, 1.2, 3)@M; v[:, 2] *= flat; Vs.append(v*s+p); Fs.append(Fi+12*i); U.append(np.tile(rng.random(2), (12, 1))+B[:, :2]*.004)
    return mesh(name, np.concatenate(Vs), np.concatenate(Fs), np.concatenate(U), mat, smooth=False)

# ------------------------------------------------------------ materials
_img = {}
def img(name, kind):
    k = f'{name}_{kind}'
    if k not in _img:
        im = bpy.data.images.load(f'{TEX}/{k}.'+('png' if kind == 'h' else 'jpg')); im.colorspace_settings.name = 'sRGB' if kind == 'a' else 'Non-Color'; _img[k] = im
    return _img[k]
_mats = {}
def mat(tex, tint=(1, 1, 1), bump=1., rough=0., sss=0., spec=.5, micro=1., sat=1., name=None, coat=0., scale=1.):
    key = (tex, tint, bump, rough, sss, spec, micro, sat, coat, scale)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(name or tex); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UV'; src = uv.outputs[0]
    if scale != 1: mp = N.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = scale; L(src, mp.inputs[0]); src = mp.outputs[0]
    def T(kind): t = N.new('ShaderNodeTexImage'); t.image = img(tex, kind); t.interpolation = 'Cubic' if kind == 'h' else 'Linear'; L(src, t.inputs[0]); return t.outputs[0]
    geo = N.new('ShaderNodeNewGeometry'); hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; L(T('a'), hs.inputs['Color'])
    var = N.new('ShaderNodeTexNoise'); var.inputs['Scale'].default_value = 1.1; var.inputs['Detail'].default_value = 2; L(geo.outputs['Position'], var.inputs['Vector'])   # world-space drift so shared maps never repeat exactly
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .82; mr.inputs['To Max'].default_value = 1.12; L(var.outputs[0], mr.inputs[0]); L(mr.outputs[0], hs.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; L(hs.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); L(mx.outputs['Result'], b.inputs['Base Color'])
    ad = N.new('ShaderNodeMath'); ad.inputs[1].default_value = rough; ad.use_clamp = True; L(T('r'), ad.inputs[0]); L(ad.outputs[0], b.inputs['Roughness'])
    mi = N.new('ShaderNodeTexNoise'); mi.inputs['Scale'].default_value = 900; mi.inputs['Detail'].default_value = 2; L(geo.outputs['Position'], mi.inputs['Vector']); b1 = N.new('ShaderNodeBump'); b1.inputs['Distance'].default_value = .00012*micro; b1.inputs['Strength'].default_value = .6; L(mi.outputs[0], b1.inputs['Height'])
    d = IDX[tex]; b2 = N.new('ShaderNodeBump'); b2.inputs['Distance'].default_value = (d['hi']-d['lo'])*bump; b2.inputs['Strength'].default_value = .85; L(T('h'), b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = spec
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .86, .68); b.inputs['Subsurface Scale'].default_value = .016
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .3
    _mats[key] = m; return m
def flat(name, col, rough=.8, emit=0., metal=0., spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def fog(lo, hi, dens, col=(1, .97, .92), g=.45, hole=None):
    lo, hi = A(*lo), A(*hi); m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); s = nt.nodes.new('ShaderNodeVolumeScatter'); s.inputs['Density'].default_value = dens; s.inputs['Anisotropy'].default_value = g; s.inputs['Color'].default_value = (*col, 1)
    nt.links.new(s.outputs[0], nt.nodes['Material Output'].inputs['Volume']); v = np.array([[x, y, z] for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]); return mesh('fog', v, [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], None, m, False)

# ------------------------------------------------------------ lights
def _link(ob): bpy.context.scene.collection.objects.link(ob); return ob
def sun(az, el, strength, col, ang=.6):
    from mathutils import Vector
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.color = col; d.angle = np.radians(ang); o = _link(bpy.data.objects.new('sun', d)); a, e = np.radians(az), np.radians(el)
    o.rotation_euler = Vector((np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e))).to_track_quat('Z', 'Y').to_euler(); return o
def area(c, target, size, E, col, spread=180, name='area'):
    """E = radiant exitance W/m2 (so directly comparable with the sun's strength)"""
    from mathutils import Vector
    d = bpy.data.lights.new(name, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = E*size[0]*size[1]; d.color = col; d.spread = np.radians(spread); o = _link(bpy.data.objects.new(name, d)); o.location = c
    v = Vector(c)-Vector(target); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; return o
FLAME_E = .50
FLAMES = []          # (x, y, z, watts) of every lit wick: scene.py adds the soft halo in the air layer
def flame(p, W=9., s=1., col=(1, .52, .20), seed=0, dark=()):
    """wick flame: teardrop, blue-dim foot, pale yellow heart, orange tip, leaning a little; plus a small light at 1900 K"""
    prof = [(.0008, 0), (.0042, .003), (.0066, .010), (.0070, .017), (.0058, .027), (.0038, .038), (.0018, .050), (.0006, .058), (.0001, .062)]; m = bpy.data.materials.get('flame')
    if not m:
        m = bpy.data.materials.new('flame'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UV'; sx = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0])
        r1 = N.new('ShaderNodeValToRGB'); r2 = N.new('ShaderNodeValToRGB'); L(sx.outputs[1], r1.inputs[0]); L(sx.outputs[1], r2.inputs[0]); E = r1.color_ramp.elements; E[0].color = (.25, .30, .9, 1); E[1].color = (1, .20, .02, 1); E[1].position = 1.
        for q, c in ((.10, (1, .30, .06, 1)), (.30, (1, .52, .12, 1)), (.62, (1, .34, .05, 1))): E.new(q).color = c
        E = r2.color_ramp.elements; E[0].color = (.02,)*3+(1,); E[1].color = (.12,)*3+(1,); E.new(.22).color = (.6,)*3+(1,); E.new(.45).color = (1,)*3+(1,); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = FLAME_E; L(r2.outputs[0], mu.inputs[0]); L(r1.outputs[0], e.inputs[0]); L(mu.outputs[0], e.inputs[1]); L(e.outputs[0], N['Material Output'].inputs['Surface'])
    o = lathe('flame', [(r*s, z*s) for r, z in prof], m, seg=20, amp=.0005, seed=seed, sub=5, bow=0.); o.location = p; o.rotation_euler = (.05*np.sin(seed*2.1), .06*np.cos(seed*1.7), 0); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; FLAMES.append((p[0], p[1], p[2]+.026*s, W))
    d = bpy.data.lights.new('flame', 'POINT'); d.energy = W; d.color = col; d.shadow_soft_size = .012; d.specular_factor = .0; l = _link(bpy.data.objects.new('flamel', d)); l.location = (p[0], p[1], p[2]+.05*s)
    if dark:                                                                 # the lamp's own bowl sits a hand from the flame: it gets a share, so that it reads as stone and not as a bulb
        cx, ci = bpy.data.collections.new('nobowl'), bpy.data.collections.new('bowl'); [(cx.objects.link(k_), ci.objects.link(k_)) for k_ in dark]
        for q_ in cx.collection_objects: q_.light_linking.link_state = 'EXCLUDE'
        l.light_linking.receiver_collection = cx; d2 = d.copy(); d2.energy = W*.05; l2 = _link(bpy.data.objects.new('flameb', d2)); l2.location = (p[0], p[1], p[2]+.10*s); l2.light_linking.receiver_collection = ci
    return o
# ------------------------------------------------------------ props
CLAY = {'clayA': ((.86, .84, .82), .66), 'clayB': ((.82, .80, .80), .72), 'clayC': ((.98, .97, .95), .66)}     # one family of three browns: tint, saturation
FIRED = {'clayA': ('#94705a', '#ad8a70', '#6c4d3e'), 'clayB': ('#a18a70', '#b9a48a', '#7a6753'), 'clayC': ('#80594a', '#997462', '#5b3e34')}     # body, pale skin, reduced (dark) cloud
def claymat(tex, h=1.24):
    """fired coarse storage-jar clay, all in the jar's own metres (3D, so nothing can stretch): firing clouds, grit, pits, wheel lines, drips of oil, salt at the foot, dust on the shoulder.
    Reads the mask 'jar' that pithos() writes: r dirt in the rope grooves, g wear of the rim, b fresh break, a oil."""
    from wear import G, lin
    nm = f'jar_{tex}_{h:.2f}'; m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; g = G(m.node_tree); b = g.N['Principled BSDF']; tc = g.N.new('ShaderNodeTexCoord'); oi = g.N.new('ShaderNodeObjectInfo'); rnd = oi.outputs['Random']; O = tc.outputs['Object']; x, y, z = g.xyz(O)
    of = g.N.new('ShaderNodeVectorMath'); of.operation = 'SCALE'; of.inputs[0].default_value = (19.1, 14.3, 9.7); g.L(rnd, of.inputs['Scale']); P = g.add(O, of.outputs[0]); A_, B_, C_ = map(lin, FIRED[tex])
    at = g.N.new('ShaderNodeAttribute'); at.attribute_name = 'jar'; sc = g.N.new('ShaderNodeSeparateColor'); g.L(at.outputs['Color'], sc.inputs[0]); rope, rim, brk = sc.outputs[:3]; oil = at.outputs['Alpha']
    n0, n1, n2, n3_ = g.noise(P, 1.5, 4, .55), g.noise(P, 5.5, 6, .62), g.noise(P, 24., 6, .66), g.noise(P, 95., 4, .6); wl = g.noise(P, 1., 4, .62, (1.1, 1.1, 64.)); cl = g.noise(P, 1., 3, .5, (.8, .8, 11.))
    c = g.mix(g.ramp(n0, .36, .62), A_, B_); c = g.mix(g.mul(g.ramp(n1, .54, .74), .60), c, C_); c = g.mix(g.mul(g.ramp(g.noise(P, .9, 3, .5), .58, .70), .55), c, C_)          # one dark cloud where the flame licked
    c = g.mix(1., c, g.mix(g.ramp(wl, .30, .70), (.80, .79, .78), (1.13, 1.13, 1.12)), 'MULTIPLY'); c = g.mix(1., c, g.mix(g.ramp(n2, .32, .68), (.84, .83, .82), (1.12, 1.12, 1.12)), 'MULTIPLY')
    d1, r1, g1, b1 = g.cells(P, 128.); d2, r2, g2, b2 = g.cells(P, 41.); d3, r3, g3, b3 = g.cells(P, 27.)
    grit = g.mul(g.m('GREATER_THAN', r1, .58), g.ramp(g.m('SUBTRACT', d1, g.m('MULTIPLY_ADD', g1, .17, .05)), .06, -.02)); big = g.mul(g.m('GREATER_THAN', r2, .87), g.ramp(g.m('SUBTRACT', d2, g.m('MULTIPLY_ADD', g2, .09, .03)), .03, -.01)); pit = g.mul(g.m('GREATER_THAN', r3, .80), g.ramp(g.m('SUBTRACT', d3, g.m('MULTIPLY_ADD', g3, .10, .035)), .03, -.02))
    c = g.mix(g.mul(grit, .78), c, g.mix(g.m('GREATER_THAN', b1, .60), lin('#3d2e28'), lin('#c2ae92'))); c = g.mix(g.mul(big, .85), c, g.mix(g.m('GREATER_THAN', b2, .4), lin('#392d2a'), lin('#bfab8e'))); c = g.mix(g.mul(pit, .8), c, lin('#2c1f18'))
    c = g.mix(g.mul(brk, .85), c, g.mix(g.ramp(n2, .35, .65), lin('#a5623f'), lin('#c08a61')))                                    # broken edge: raw, redder, gritty core
    c = g.mix(g.mul(rope, g.ramp(n2, .2, .6, .55, 1.), .80), c, lin('#33271d')); c = g.mix(g.mul(rim, g.ramp(n1, .30, .62, .15, 1.), .56), c, lin('#3d2c22'))            # dirt in the cord, hands and oil on the rim
    ze = g.m('MULTIPLY_ADD', n1, .30, z); nzz = g.xyz(g.N.new('ShaderNodeNewGeometry').outputs['True Normal'])[2]
    salt = g.mul(g.ramp(ze, .36, .30), g.ramp(ze, .14, .24), g.ramp(n2, .40, .58)); c = g.mix(g.mul(salt, .55), c, lin('#b9ad98')); c = g.mix(g.mul(g.ramp(ze, .27, .13), .70), c, lin('#4b3c2c'))
    thin = g.mul(g.ramp(g.noise(P, 1., 3, .5, (15., 15., .7)), .615, .665), g.ramp(ze, .45*h, .95*h), g.ramp(rnd, .15, .5)); oil = g.m('MAXIMUM', g.mul(oil, g.ramp(n2, .15, .45, .7, 1.)), g.mul(thin, .75)); c = g.mix(g.mul(oil, .86), c, g.mix(1., c, lin('#6b4a35'), 'MULTIPLY'))
    dust = g.mul(g.ramp(nzz, .12, .55), g.ramp(g.m('ADD', g.mul(n1, .65), g.mul(n2, .35)), .30, .54), g.m('SUBTRACT', 1., g.mul(oil, .6))); c = g.mix(g.mul(dust, .72), c, lin('#a0937f'))
    hs = g.N.new('ShaderNodeHueSaturation'); g.L(c, hs.inputs['Color']); g.L(g.ramp(rnd, 0, 1, .84, 1.12), hs.inputs['Value']); g.L(g.ramp(g.m('FRACT', g.mul(rnd, 7.3)), 0, 1, .82, 1.06), hs.inputs['Saturation']); g.L(hs.outputs[0], b.inputs['Base Color'])
    ro = g.m('ADD', g.m('MULTIPLY_ADD', n2, .16, .74), g.mul(dust, .10)); ro = g.m('SUBTRACT', ro, g.mul(oil, .28)); ro = g.m('SUBTRACT', ro, g.mul(rim, .05)); g.L(ro, b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .38
    H = g.m('ADD', g.mul(wl, .0013), g.mul(cl, .0022)); H = g.m('ADD', H, g.mul(n3_, .0007)); H = g.m('ADD', H, g.mul(n2, .0012)); H = g.m('ADD', H, g.mul(grit, .0007)); H = g.m('ADD', H, g.mul(big, .0013)); H = g.m('SUBTRACT', H, g.mul(pit, .0022)); H = g.m('ADD', H, g.mul(brk, g.noise(P, 70., 5, .7), .0045)); H = g.m('ADD', H, g.mul(oil, .0004))
    bu = g.N.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = 1.; bu.inputs['Strength'].default_value = 1.; g.L(H, bu.inputs['Height']); g.L(bu.outputs[0], b.inputs['Normal']); return m
# (height z, radius r) of the body, foot to neck, for a jar 1.24 high and .41 wide
SHAPE = {'pear': ((0, .012, .03, .16, .34, .52, .69, .82, .93, 1.03, 1.10, 1.135, 1.162), (.172, .188, .194, .226, .285, .343, .390, .41, .402, .362, .304, .272, .262)),
         'slim': ((0, .012, .03, .16, .34, .52, .69, .82, .93, 1.03, 1.10, 1.135, 1.162), (.200, .212, .216, .250, .305, .352, .388, .41, .404, .372, .318, .284, .262)),
         'round': ((0, .012, .03, .14, .28, .43, .58, .72, .85, .97, 1.06, 1.12, 1.162), (.150, .170, .180, .235, .312, .372, .404, .41, .388, .335, .285, .264, .262)),
         'barrel': ((0, .012, .03, .16, .34, .52, .69, .84, .96, 1.05, 1.11, 1.14, 1.162), (.236, .250, .256, .298, .345, .380, .402, .41, .400, .366, .316, .284, .262))}
def chipmask(ob, p, nt_, nb, bands, k, g, ph, rng, chips, wrap):
    """after the lathe: knock sharp shells off the lip, and write the mask 'jar' (cord dirt, rim wear, break, oil)"""
    me = ob.data; n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float); T = np.arctan2(co[:, 1], co[:, 0]); row = np.repeat(np.arange(len(p)), nt_); z0 = p[row, 1]; lip = (row >= nb-1); C = np.zeros((n, 4), np.float32); brk = np.zeros(n)
    re, zt, zl = .333*g, 1.243*k, 1.176*k
    for i in range(chips*3):
        dep = min(.0035*np.exp(rng.normal(0, .75)), .017) if i >= chips else rng.uniform(.007, .019); a = rng.uniform(-np.pi, np.pi); top = rng.random() < .72; wd_ = dep*rng.uniform(2.6, 5.5); e = A(np.cos(a), np.sin(a), 0); tg = A(-np.sin(a), np.cos(a), 0); nn = e*rng.uniform(.45, 1.5)+A(0, 0, 1 if top else -1)+tg*rng.normal(0, .25); nn /= np.linalg.norm(nn); c = e*re*(1+.01)+A(0, 0, zt if top else zl)
        sel = lip & (np.abs(wrap(T-a)) < .35); q = co[sel]; s_ = (q-c)@tg; ds = (q-c)@nn+dep-s_**2*dep/(wd_**2)+dep*.16*n3(q, 55, i, 2); ds = np.clip(ds, 0, .03); co[sel] = q-ds[:, None]*nn; brk[sel] = np.maximum(brk[sel], np.clip(ds/.0012, 0, 1))
    me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()
    for zb in bands: u = z0-zb*k-.0035*np.sin(2*T+ph)-.0022*np.sin(5*T+ph*2); f_ = ((2*int(np.pi*np.interp(zb*k, p[3:nb, 1], p[3:nb, 0])/.030))*(T % (2*np.pi))/(2*np.pi)+u/.0128*.42) % 1; C[:, 0] = np.maximum(C[:, 0], ~lip*np.maximum(np.exp(-((np.abs(u)-.0140)/.0040)**2)*.9, (np.abs(u) < .0128)*np.abs(2*f_-1)**7))
    up_ = np.clip((z0-zl)/(.02*k), 0, 1); C[:, 1] = lip*(.35+.65*up_)*(1-brk)+(~lip)*np.clip((z0/k-1.10)/.06, 0, 1)*.5; C[:, 2] = brk
    dr = [(rng.uniform(-np.pi, np.pi), rng.uniform(.10, .42)*k, rng.uniform(.004, .008)) for _ in range(rng.integers(1, 4))]; a = rng.uniform(-np.pi, np.pi); dr += [(a+rng.normal(0, .085), rng.uniform(.12, .80)*k, rng.uniform(.006, .020)) for _ in range(rng.integers(7, 14))]      # single runs, and one place where it is always poured
    rad = np.hypot(co[:, 0], co[:, 1])
    for i, (a, ln_, w_) in enumerate(dr): t = np.clip((1.20*k-z0)/ln_, -1, 2); av = a+.035*n3(np.stack([z0*0, z0*0, z0], 1), 7., i, 2)/np.maximum(rad, .1)*.3; du = np.abs(wrap(T-av))*rad; ww = w_*(1-.45*np.clip(t, 0, 1)+.75*np.exp(-((t-.965)/.022)**2)); C[:, 3] = np.maximum(C[:, 3], np.clip(1.35*(1-(du/ww)**2), 0, 1)*(t < 1)*(1-.62*np.clip(t, 0, .93)**.7)*(.75+.35*np.clip(n3(co, 9., i, 2), -1, 1))*((row >= 3) & (rad > .2*g)))
    at = me.attributes.new('jar', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', C.ravel())
def pithos(name, clay, seed=0, h=1.24, rmax=.41, bands=(.20, .44, .70, .985), nup=5, nlow=4, med=8, wavy=1, belly=.82, q=1., shape='pear', at=None, chips=5, comb=()):
    """storage jar: coil-built, thick FLAT rim, rope bands, rope medallions, strap handles smeared into the wall. q = mesh density"""
    from scipy.interpolate import PchipInterpolator
    k, g = h/1.24, rmax/.41; rng = np.random.default_rng(seed+77); ph = rng.uniform(0, 6); b = (belly-.82); mt = claymat(clay, h)
    z0, r0 = A(*SHAPE[shape][0]), A(*SHAPE[shape][1]); z0 = z0+b*np.exp(-((z0-.72)/.25)**2)
    ze = np.linspace(0, 1.162, int(300*q)); tight = np.concatenate([np.arange(zb-.021, zb+.021, .0021/q) for zb in bands]); ze = np.unique(np.round(np.concatenate([ze[(np.abs(ze[:, None]-np.array(bands)).min(1) > .022)], tight]), 5)); ze = ze[ze <= 1.162]; body = np.stack([PchipInterpolator(z0, r0)(ze), ze], 1)
    rim = A(.262, 1.162, .285, 1.169, .318, 1.174, .328, 1.180, .332, 1.190, .333, 1.226, .330, 1.236, .321, 1.241, .262, 1.243, .252, 1.240, .248, 1.230, .240, 1.13, .255, 1.04, .262, .92).reshape(-1, 2); ln = np.r_[0, np.cumsum(np.hypot(*np.diff(rim[:12], axis=0).T))]; t = np.linspace(0, ln[-1], int(95*q)); rm = np.stack([np.interp(t, ln, rim[:12, i]) for i in (0, 1)], 1); lipz = 1.232
    p = np.concatenate([[[.004, 0], [.09, 0], [.15, 0]], body, rm[1:], rim[12:]]); p = p*A(g, k); nb = 3+len(body)
    sl = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; v_of = lambda z: np.interp(z, p[3:nb, 1], sl[3:nb]/sl[-1]); R = lambda z: np.interp(z, p[3:nb, 1], p[3:nb, 0]); send = sl[nb-1]/sl[-1]
    H = [(i*2*np.pi/nup+ph+rng.normal(0, .03), .875*k, 1.045*k) for i in range(nup)]+[(i*2*np.pi/nlow+ph+.4+rng.normal(0, .03), .075*k, .225*k) for i in range(nlow)]
    if at is not None: H = [(a_, .875*k, 1.045*k) for a_ in at]
    M = [((i+.5)*2*np.pi/med+ph, .5*(bands[1]+bands[2])*k) for i in range(med)] if med else []
    wrap = lambda a: (a+np.pi) % (2*np.pi)-np.pi
    CH = [(rng.uniform(0, 2*np.pi), rng.uniform(.02, .07), rng.uniform(.004, .012)) for _ in range(chips)]
    def rope(T, u, w, n): v = np.clip(1-(u/w)**2, 0, None)**.5; f_ = (n*T/(2*np.pi)+u/w*.42) % 1; return v*(.34+.66*np.sqrt(np.clip(1-((2*f_-1)*.985)**2, 0, 1)))      # laid cord: round strands, sharp grooves, hard edge on the wall
    GAP = [(rng.integers(0, len(bands)), rng.uniform(0, 2*np.pi), rng.uniform(.05, .16)) for _ in range(rng.integers(1, 4))]           # lengths of cord knocked or worn away
    def cord(T, i): o = np.ones_like(T); [np.minimum(o, 1-.86*np.clip(1.6-1.6*(np.abs(wrap(T-a_))/w_)**3, 0, 1), out=o) for b_, a_, w_ in GAP if b_ == i]; return o
    def disp(T, z, s):
        o = np.zeros_like(T); out = s < send
        o += .0011*n3(np.stack([np.cos(T)*.25, np.sin(T)*.25, z/.075], 1), 1., seed+1, 2)+.0030*n3(np.stack([np.cos(T)*R(z)*4.5, np.sin(T)*R(z)*4.5, z*6.5], 1), 1., seed+2, 3)      # coils and hand pressure
        for ib, zb in enumerate(bands): rr = R(zb*k); n = 2*int(np.pi*rr/.030); o += .0135*rope(T, z-zb*k-.0035*np.sin(2*T+ph)-.0022*np.sin(5*T+ph*2), .0128, n)*cord(T, ib)
        if wavy:
            for zc, am, n_ in ((.845, .045, 7),)+(((.32, .05, 6),) if wavy > 1 else ()): zw = (zc+am*np.sin(n_*T+ph))*k; o += .0095*rope(T, (z-zw)/np.sqrt(1+(am*n_*np.cos(n_*T+ph)/.38)**2), .0115, 88)
        for a, zc in M:
            du, dz = wrap(T-a)*R(zc), z-zc; d = np.hypot(du, dz); f = np.arctan2(dz, du); o += .0065*(1-np.clip((d-.046)/.006, 0, 1))+.0085*np.exp(-((d-.040)/.0085)**4)*(.5+.5*np.abs(np.sin(8*f+d*120))**.6)+.006*np.exp(-(d/.013)**4)
        for a, za, zb in H:
            for ze_ in (za, zb): du, dz = wrap(T-a)*R(ze_), z-ze_; o += .017*np.exp(-(du/.040)**2-(dz/.034)**2)
        for zc, w_ in comb: o = o-.0030*np.exp(-((z-zc*k)/(w_*k))**8)*(.5+.5*np.sin((z+.012*np.sin(9*T+ph))/(.0125*k)*2*np.pi))*(1-np.clip(o/.006, 0, 1))       # combed lines, drawn with a toothed stick
        o = o*out; rim_ = (s >= send) & (z > 1.168*k) & (s < send+.085)
        for a_, w_, d_ in CH: o = o-d_*rim_*np.exp(-(np.abs(wrap(T-a_))/w_)**2.6)*(.7+.5*np.sin(37*T+a_*5)*np.sin(23*T))       # knocks on the lip
        return o
    parts = [lathe(name, p, mt, None, seg=int(760*q), amp=.0060, seed=seed, oval=.011, disp=disp)]; chipmask(parts[0], p, int(760*q)+1, nb, bands, k, g, ph, rng, chips, wrap)
    for i, (a, za, zb) in enumerate(H):                                      # strap handle: flat oval section with a thumb groove, flared into the pads
        n, m_ = 26, 20; t = np.linspace(0, 1, n); zz = za+(zb-za)*t; lift = (.060 if za > .5 else .052)*np.clip(1-np.abs(2*t-1)**2.6, 0, 1); rr = np.interp(t, [0, 1], [R(za), R(zb)])*.35+R(zz)*.65+lift-.006; fl = np.abs(2*t-1)**6; wd = .0235*(1+.75*fl)*rng.uniform(.92, 1.08); th = .0125*(1+1.0*fl); f = np.linspace(0, 2*np.pi, m_, endpoint=False)
        tg = np.stack([np.gradient(rr), np.gradient(zz)], 1); tg /= np.linalg.norm(tg, axis=1, keepdims=True); no = np.stack([tg[:, 1], -tg[:, 0]], 1); F_, T_ = np.meshgrid(f, np.arange(n)); F_, T_ = F_.ravel(), T_.ravel(); cx = np.sign(np.cos(F_))*np.abs(np.cos(F_))**.8*wd[T_]; cy = np.sign(np.sin(F_))*np.abs(np.sin(F_))**.8*th[T_]; cy = np.where(cy > 0, cy-.0035*np.exp(-(cx/.007)**2)*(1-fl[T_]), cy)
        ra, za_ = rr[T_]+no[T_, 0]*cy, zz[T_]+no[T_, 1]*cy; V = np.stack([np.cos(a)*ra-np.sin(a)*cx, np.sin(a)*ra+np.cos(a)*cx, za_], 1); V += .0022*n3(V, 14, seed+i, 3)[:, None]*A(np.cos(a), np.sin(a), 0); uv = np.stack([(a % (2*np.pi))/(2*np.pi)+cx/2.5+.02*(cy < 0), v_of(za_)], 1); parts.append(mesh(name+'_h', V, gridfaces(m_, n, True), uv, mt))
    return join(parts, name)
def join(obs, name):
    for o in bpy.context.selected_objects: o.select_set(False)
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]): bpy.ops.object.join()
    obs[0].name = name; return obs[0]
def lid(name, r, matl, tex, seed=0): return lathe(name, [(.002, 0), (r*.9, 0), (r, .006), (r*1.01, .022), (r*.98, .030), (r*.3, .034), (.05, .036), (.045, .062), (.036, .072), (.002, .075)], matl, tex, seg=128, amp=.003, seed=seed, sub=6, dgain=.4)
def plank_lid(name, r, seed=0, tint=(.95, .84, .70)):
    """round lid sawn from three or four planks, two battens on top"""
    rng = np.random.default_rng(seed); cuts = np.linspace(-r, r, 5)[1:-1]+rng.normal(0, .012, 3); m = mat('woodL', tint=tint, rough=.1); off = rng.uniform(-.004, .004, 5)
    def disp(T, z, s): return 0*T
    b = lathe(name, [(.002, 0), (r*.985, 0), (r, .004), (r, .022), (r*.99, .026), (.002, .027)], m, None, seg=160, amp=.0015, seed=seed, sub=26, planar=1.2, oval=.004); me = b.data; n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); x = co[:, 0]; gd = np.abs(x[:, None]-cuts).min(1); co[:, 2] += off[np.searchsorted(cuts, x)]*(co[:, 2] > .012)-.010*np.exp(-(gd/.0035)**2)*(co[:, 2] > .012); me.vertices.foreach_set('co', co.ravel()); me.update()
    bt = [rbox(name+'_b', (0, sg*r*.46, .040), (r*1.62, .055, .026), m, 'woodL', .006, .03, .003, .008, seed+7+sg) for sg in (-1, 1)]; return join([b]+bt, name)
def painted_jar(name, seed=0, h=.98, r=.30):
    """big painted palace jar: dark pattern on buff, three shoulder handles"""
    from scipy.interpolate import PchipInterpolator
    z0 = A(0, .02, .08, .22, .42, .60, .74, .84, .89, .92); r0 = A(.115, .12, .122, .165, .250, .298, .280, .205, .150, .138); ze = np.linspace(0, .92, 150); q = np.stack([PchipInterpolator(z0, r0)(ze), ze], 1); lip = A(.146, .934, .185, .956, .192, .966, .190, .976, .180, .98, .13, .972, .122, .93, .14, .86, .2, .78).reshape(-1, 2); p = np.concatenate([[[.004, 0]], q, lip])*A(r/.30, h/.98)
    sl = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; vr = sl[-1]/sl[len(q)+4]; m = mat('jarpaint'); parts = [lathe(name, p, m, 'jarpaint', seg=300, amp=.003, seed=seed, oval=.004, dgain=.8, vrep=vr)]; R = lambda z: np.interp(z, q[:, 1], q[:, 0])
    for i in range(3): a = i*2.094+.5; t = np.linspace(0, 1, 18); zz = .70+.15*t; rr = R(zz)+.050*np.sin(np.pi*t)**.6-.004; parts.append(tube(name+'_h', np.stack([np.cos(a)*rr, np.sin(a)*rr, zz], 1)*A(r/.3, r/.3, h/.98), .0135*(1+.7*np.abs(2*t-1)**5), mat('clayC', tint=(.55, .45, .42)), 14, .001, seed+i, (.1, .15)))
    return join(parts, name)
def chest(name, loc, rot=0., s=(.95, .42, .40), seed=0):
    """low plank chest on short legs, lid of two boards on battens"""
    w, d, h = s; m, m2 = mat('woodL', tint=(.80, .66, .52), rough=.05), mat('woodL', tint=(.70, .57, .45), rough=.05); P = []; b = lambda c, dm, mm, i, **k: P.append(rbox(name, c, dm, mm, 'woodL', .007, .03, .0025, .010, seed+i, frac=1.2, **k))
    for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): b((u*(w/2-.03), v*(d/2-.03), (h-.03)/2), (.062, .062, h-.03), m2, i)
    for i, v in enumerate((-1, 1)):
        for j in range(2): b((0, v*(d/2-.026), .085+(h-.12)*(j+.5)/2), (w-.10, .026, (h-.12)/2-.003), m, 10+i*3+j)
    for i, u in enumerate((-1, 1)): b((u*(w/2-.026), 0, .085+(h-.12)/2), (.026, d-.10, h-.12), m, 20+i)
    for j in range(2): b((0, (j-.5)*(d/2+.016), h-.012), (w+.05, d/2+.012, .030), m, 30+j, sag=.004)
    for u in (-1, 1): b((u*w*.33, 0, h+.012), (.055, d+.02, .022), m2, 40+u)
    o = join(P, name); o.location = loc; o.rotation_euler = (0, 0, rot); return o
def drape(name, loc, rot=0., tex='clothA', tint=(1, 1, 1)):
    """doubled wool sheet hanging over a bench edge (shape from bake_cloth.py), with a short fringe"""
    z = np.load(f'{TEX}/drape.npz'); nu, nv = z['n']; m = mat(tex, micro=1.2, spec=.2, tint=tint); P = []
    for V, uv in zip(z['V'].astype(float), z['uv']):
        o = mesh(name, V, gridfaces(nu, nv), uv, m); so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .005; so.offset = -1; P.append(o); hem = V.reshape(nv, nu, 3)[-1]; rng = np.random.default_rng(3); T = []
        for q in np.linspace(1, nu-2, 54): b = hem[int(q)]; l = rng.uniform(.018, .026); dx, dy = rng.normal(0, .003, 2); T.append(tube(name+'_f', [b+A(dx*t*t, dy*t*t, -l*t+.002) for t in np.linspace(0, 1, 5)], np.linspace(.0016, .0011, 5), m, 5, 0, 1, (.01, .02)))
        P.append(join(T, name+'_fringe'))
    for o in P: o.location = loc; o.rotation_euler = (0, 0, rot)
    return P
def jug(name, clay, seed=0, h=.3):
    P = [(.003, 0), (.055, 0), (.06, .01), (.09, .07), (.105, .13), (.095, .19), (.055, .235), (.036, .26), (.04, .29), (.05, .3), (.046, .302), (.032, .27), (.05, .23)]; P = [(r*h/.3, z*h/.3) for r, z in P]; f = lambda T, z, s: .022*(h/.3)*np.exp(-((T-np.pi)/.4)**2)*np.clip((z/h-.88)/.12, 0, 1)
    b = lathe(name, P, mat(clay, sat=.75), clay, seg=96, amp=.002, seed=seed, sub=8, disp=f, dgain=.3); t = np.linspace(0, 1, 14); k = h/.3; hd = tube(name+'h', np.stack([(.045+.05*np.sin(np.pi*t)+.045*(1-t))*k, 0*t, (.15+.135*t)*k], 1), .009*k, mat(clay, sat=.75), 10, .001, seed, (.1, .1)); return join([b, hd], name)
def cup(name, clay, seed=0, s=1.): return lathe(name, [(r*s, z*s) for r, z in [(.002, 0), (.02, 0), (.023, .004), (.045, .055), (.047, .058), (.044, .058), (.02, .008), (.002, .007)]], mat(clay, sat=.7), None, seg=48, amp=.0015, seed=seed, sub=5)
def basket(name, seed=0, r=.2, h=.26):
    P = [(.004, 0), (r*.72, 0), (r*.78, .01), (r*.95, h*.45), (r, h*.8), (r*.97, h), (r*.93, h), (r*.93, h*.75), (r*.72, .02), (.004, .015)]; f = lambda T, z, s: .006*np.sin(T*34+np.pi*np.floor(z/.014))*np.abs(np.cos(z/.014*np.pi))+.004*np.abs(np.sin(z/.014*np.pi))
    return lathe(name, P, mat('woodL', tint=(1.02, .98, .84), sat=.6), None, seg=272, amp=.006, seed=seed, sub=16, disp=f, oval=.02)
def lamp(name, loc, seed=0, on=False, h=.46, W=10., wicks=2, turn=None):
    P = [(.004, 0), (.12, 0), (.135, .012), (.13, .035), (.085, .06), (.052, .1), (.043, .2), (.047, .29), (.06, .325), (.07, .335), (.06, .345), (.10, .375), (.15, .41), (.165, .435), (.163, .455), (.15, .46), (.085, .452), (.075, .43), (.045, .42), (.003, .418)]; k = h/.46
    b = lathe(name, [(r*k, z*k) for r, z in P], mat('step', tint=(.50, .40, .385), rough=-.02, micro=.5, scale=.5), 'step', seg=160, amp=.002, seed=seed, sub=8, dgain=.25, loc=loc, uvrep=.3, vrep=.35)
    o = lathe(name+'_oil', [(.002, 0), (.074*k, 0)], flat('oil', (.045, .026, .008), .12), seg=48, amp=0, oval=0, loc=(loc[0], loc[1], loc[2]+.436*k)); soot = flat('wick', (.02, .015, .012), 1.)
    a0 = .6+seed if turn is None else turn; own = [b, o]
    for a in (a0, a0+np.pi)[:wicks]:
        c, s = np.cos(a), np.sin(a); z = loc[2]+h; w_ = tube(name+'_w', [(loc[0]+c*r_*k, loc[1]+s*r_*k, z+dz) for r_, dz in ((.05, -.022), (.09, -.008), (.13, .004), (.158, .008), (.166, .014))], .0048, soot, 8, .001)
        if on: flame((loc[0]+c*.166*k, loc[1]+s*.166*k, z+.010), W/wicks, .82, seed=int(seed*7)%5, dark=own+[w_])
    return b
def stool(name, loc, rot=0., s=(.42, .30, .34), seed=0):
    """low carved seat with dished top on two solid end boards (no rungs)"""
    w, d, h = s; m = mat('woodL', tint=(.9, .76, .62)); P = [rbox(name, (0, 0, h-.024), (w, d, .048), m, 'woodL', .01, .025, .004, .010, seed, sag=-.012)]+[rbox(name, (u*(w/2-.055), 0, (h-.045)/2), (.042, d*.86, h-.045), m, 'woodL', .008, .03, .003, .010, seed+2+u, grain='z') for u in (-1, 1)]; o = join(P, name); o.location = loc; o.rotation_euler = (0, 0, rot); return o

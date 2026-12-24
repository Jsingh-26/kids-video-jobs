"""Wear and dirt, laid over every material of the palace set in one go: wear.apply('hall'|'stair'|'mag'|None). Works on world position, slope and nearness of other surfaces,
so nothing has to be painted per object and nothing repeats. Another film can call apply(None) for its own dressing: contact dirt, dust and hand marks only, no floor paths, no soot."""
import bpy, numpy as np
def lin(hx_): v = np.array([int(hx_[i:i+2], 16) for i in (1, 3, 5)])/255; return tuple(np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4))
class G:
    """tiny node-graph helper"""
    def __init__(s, nt): s.nt, s.N, s.L = nt, nt.nodes, nt.links.new
    def put(s, sock, v): s.L(v, sock) if hasattr(v, 'is_output') else setattr(sock, 'default_value', v)
    def m(s, op, a, b=0., c=None):
        q = s.N.new('ShaderNodeMath'); q.operation = op; s.put(q.inputs[0], a); s.put(q.inputs[1], b)
        if c is not None: s.put(q.inputs[2], c)
        return q.outputs[0]
    def mul(s, *a):
        o = a[0]
        for b in a[1:]: o = s.m('MULTIPLY', o, b)
        return o
    def ramp(s, v, a, b, c=0., d=1.):
        r = s.N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; s.put(r.inputs[0], v)
        for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d)): r.inputs[k].default_value = x
        return r.outputs[0]
    def scale(s, v, sc): q = s.N.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; s.L(v, q.inputs[0]); q.inputs[1].default_value = sc if not np.isscalar(sc) else (sc,)*3; return q.outputs[0]
    def add(s, v, w): q = s.N.new('ShaderNodeVectorMath'); q.operation = 'ADD'; s.L(v, q.inputs[0]); s.put(q.inputs[1], w); return q.outputs[0]
    def noise(s, v, sc=1., det=4, ro=.55, vs=None):
        n = s.N.new('ShaderNodeTexNoise'); s.L(s.scale(v, vs) if vs else v, n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; return n.outputs[0]
    def cells(s, v, sc): n = s.N.new('ShaderNodeTexVoronoi'); s.L(v, n.inputs['Vector']); n.inputs['Scale'].default_value = sc; x = s.N.new('ShaderNodeSeparateColor'); s.L(n.outputs['Color'], x.inputs[0]); return (n.outputs['Distance'], *x.outputs[:3])
    def xyz(s, v): x = s.N.new('ShaderNodeSeparateXYZ'); s.L(v, x.inputs[0]); return x.outputs[:3]
    def mix(s, f, a, b, mode='MIX'):
        q = s.N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode; s.put(q.inputs['Factor'], f)
        for k, v in (('A', a), ('B', b)): s.L(v, q.inputs[k]) if hasattr(v, 'is_output') else setattr(q.inputs[k], 'default_value', (*v, 1))
        return q.outputs['Result']
WALL = {'wellW', 'wellN', 'wellS', 'dadoA', 'dadoB', 'paintA', 'paintB', 'cream', 'mud', 'rubble', 'lime', 'step'}; FLOOR = {'floorA', 'floorB', 'greyfloor'}; WOOD = {'wood', 'woodL'}; PAINTED = {'shaftA', 'shaftB', 'capital', 'jarpaint'}
DIRT = {'wall': '#57493a', 'floor': '#51452f', 'wood': '#1c1510', 'paint': '#2c1d18', 'clay': '#43362a', 'cloth': '#5b4c39'}
# lines people walk along: (x0, y0, x1, y1, half width)
PATHS = {'hall': [(12., 1., 0., -.05, .60), (4.6, .7, 1.9, 3.1, .42)], 'mag': [(-1.4, .02, 13., .02, .40)], 'stair': [(-3.4, .92, 11., .92, .50)]}
# smoke marks: (x, y, height they begin, radius): on walls and beams above places where a lamp stands or has long stood
SOOT = {'hall': [(1.50, 2.35, 1.2, .55), (.62, -.10, 1.2, .55), (3.05, 4.1, 1.05, .20), (4.9, -4.1, 1.2, .22)], 'mag': [(3.66, -1.55, 1.0, .30), (6.35, .36, 1.4, .5), (5.3, 1.55, 1.35, .22), (2.35, -1.55, 1.45, .20), (8.4, 1.55, 1.3, .22)], 'stair': [(8.6, 1.83, 1.2, .3)]}
def apply(room=None, wet=False, ao=True, strength=1.):
    for m in list(bpy.data.materials):
        nm = m.name.split('.')[0]; nt = m.node_tree
        kind = 'wall' if nm in WALL else 'floor' if nm in FLOOR else 'wood' if nm in WOOD else 'paint' if nm in PAINTED else 'clay' if nm.startswith(('clay', 'jar_')) else 'cloth' if nm.startswith('cloth') else None
        if not kind or not nt or m.get('worn'): continue
        b = nt.nodes.get('Principled BSDF'); bc = b.inputs['Base Color']; rg = b.inputs['Roughness']
        if not bc.links or not rg.links: continue
        m['worn'] = 1; g = G(nt); base, ro = bc.links[0].from_socket, rg.links[0].from_socket; geo = g.N.new('ShaderNodeNewGeometry'); P = geo.outputs['Position']; x, y, z = g.xyz(P); nz = g.xyz(geo.outputs['True Normal'])[2]; dirt = lin(DIRT[kind]); up = g.ramp(nz, .55, .9); side = g.ramp(g.m('ABSOLUTE', nz), .75, .35)
        n1, n2 = g.noise(P, 2.1, 5, .62), g.noise(P, 9.5, 5, .65)
        if kind == 'wall':                                                    # hand height, damp foot, runs of rain on the open walls
            if room != 'stair' and nm not in ('step',):
                band = g.mul(g.ramp(z, .55, .95), g.ramp(z, 1.75, 1.35)); base = g.mix(g.mul(band, side, g.ramp(n1, .40, .66), .46*strength), base, lin('#8a7458'), 'MULTIPLY')
            if room != 'stair' or nm.startswith('well'):
                foot = g.ramp(g.m('ADD', z, g.m('MULTIPLY_ADD', n1, -.95, .475)), .46, .02); base = g.mix(g.mul(foot, side, g.ramp(n2, .25, .60), .62*strength), base, lin('#6b5a44')); ro = g.m('ADD', ro, g.mul(foot, .12))
            if nm.startswith('well'):
                run = g.mul(g.ramp(g.noise(P, 1., 5, .6, (4.2, 4.2, .28)), .53, .70), g.ramp(n1, .30, .55)); base = g.mix(g.mul(run, side, .40*strength), base, lin('#5c5344'))
        if kind == 'floor' and room in PATHS:
            w = None
            for x0, y0, x1, y1, hw in PATHS[room]:
                L_ = np.hypot(x1-x0, y1-y0); a_, b_ = (y1-y0)/L_, -(x1-x0)/L_; c_ = -(a_*x0+b_*y0); t = g.m('ABSOLUTE', g.m('ADD', g.m('ADD', g.mul(x, a_), g.mul(y, b_)), c_)); t = g.m('ADD', t, g.m('MULTIPLY_ADD', n1, .9*hw, -.45*hw)); p = g.ramp(t, hw*1.35, hw*.35)
                if y1-y0 > 1: p = g.mul(p, g.ramp(x, x1-.3, x1+.3), g.ramp(x, x0+.4, x0-.2))
                w = p if w is None else g.m('MAXIMUM', w, p)
            if nm == 'greyfloor': w = g.mul(w, .5)
            off = g.m('SUBTRACT', 1., w); du = g.mul(off, g.ramp(g.m('ADD', g.mul(n1, .6), g.mul(n2, .4)), .40, .62)); base = g.mix(g.mul(du, .60*strength), base, lin('#6f5f49' if room == 'mag' else '#8a7a62')); ro = g.m('ADD', ro, g.mul(du, .20)); base = g.mix(g.mul(w, .30), base, lin('#cdbfa8'), 'MULTIPLY'); ro = g.m('SUBTRACT', ro, g.mul(w, g.ramp(n2, .25, .55), .13))
        elif kind != 'floor' and kind != 'clay':                               # dust lies on every ledge
            base = g.mix(g.mul(up, g.ramp(n2, .32, .62), (.50 if kind != 'cloth' else .15)*strength), base, lin('#94846b')); ro = g.m('ADD', ro, g.mul(up, .12))
        if ao:                                                                # dirt where two things meet
            q = g.N.new('ShaderNodeAmbientOcclusion'); q.samples = 4; q.inputs['Distance'].default_value = .13 if kind in ('clay', 'paint', 'cloth') else .24; k_ = g.ramp(q.outputs['AO'], .93, .42); k_ = g.mul(k_, g.ramp(n2, .10, .55, .45, 1.)); base = g.mix(g.mul(k_, {'floor': .80, 'wall': .66, 'wood': .55, 'paint': .60, 'clay': .62, 'cloth': .35}[kind]*strength), base, dirt); ro = g.m('ADD', ro, g.mul(k_, .22))
        if room in SOOT and kind in ('wall', 'wood', 'paint'):
            for sx, sy, sz, sr in SOOT[room]:
                dx, dy = g.m('SUBTRACT', x, sx), g.m('SUBTRACT', y, sy); wob = g.m('MULTIPLY_ADD', n1, .5*sr, -.25*sr); r2 = g.m('ADD', g.m('SQRT', g.m('ADD', g.mul(dx, dx), g.mul(dy, dy, .5))), wob); s_ = g.mul(g.ramp(r2, sr*1.15, sr*.12), g.ramp(z, sz, sz+.35), g.ramp(z, sz+2.9, sz+.5, .45, 1.), g.ramp(n2, .1, .5, .6, 1.)); base = g.mix(g.mul(s_, .80*strength), base, lin('#15100c')); ro = g.m('ADD', ro, g.mul(s_, .25))
        g.L(base, bc); q = g.m('ADD', ro, 0.); q.node.use_clamp = True; g.L(q, rg)

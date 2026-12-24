"""Hall of the Double Axes type. x: west(-) light well | 0 column line | inner hall | 5.5 pier partition | outer hall. y: +/-4.1. z up."""
from kit import *
MINOAN = dict(L=5.5, W=8.2, H=4.0, well=4.3, well_h=8.4, beam=(.21, .24), beam_step=.62, roof='flat', outer=5.5,
              openings=[(-3.55, -2.15), (-1.65, -.25), (.25, 1.65), (2.15, 3.55)], pier_t=.5, head=2.0, outer_plain=True, substrate='cream')
# suggested start for the sister film; see dress_phrygian()
PHRYGIAN = dict(MINOAN, L=11., W=9.75, H=4.4, well=0, outer=0, openings=[(-.75, .75)], head=2.3, roof='gabled', substrate='mud', beam=(.30, .30), beam_step=1.8)

def build_shell(p=MINOAN):
    """Culture-neutral shell: plastered walls, sub-floor, pier wall with openings, beams + boards, roof, and (if p['well']>0) the light well.
    Returns anchors used by the dress_* functions."""
    L, W, H = p['L'], p['W'], p['H']; y = W/2; m = mat(p['substrate']); s = p['substrate']; X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1); nx, ny = (-1, 0, 0), (0, -1, 0); T = p['pier_t']; xe = L+T+p['outer']
    relief('shell_N', (0, y, 0), X, Z, L+T, H, s, m, .06); relief('shell_S', (L+T, -y, 0), nx, Z, L+T, H, s, m, .06, off=(1, .3)); relief('subfloor', (-.3, -y, -.06), X, Y, xe+.3, W, s, m, .1)
    # pier wall: piers + everything over the door heads
    e = [-y]+[v for o in p['openings'] for v in o]+[y]
    for i in range(0, len(e), 2): rbox('pier', (L+T/2, (e[i]+e[i+1])/2, p['head']/2), (T, e[i+1]-e[i], p['head']), m, s, .015, .05, .006, .02, 40+i)
    rbox('overdoor', (L+T/2, 0, (p['head']+H)/2), (T, W, H-p['head']), m, s, .015, .08, .006, .0, 60)
    if p['outer']:
        relief('outer_N', (L+T, y, 0), X, Z, p['outer'], H, s, m, .08, off=(2, 0)); relief('outer_S', (xe, -y, 0), nx, Z, p['outer'], H, s, m, .05 if p.get('south') else .08, off=(.5, 0), holes=[(u0, u1, -1, p['head']) for u0, u1 in p.get('south', ())])
        if not p.get('second'): relief('outer_E', (xe, y, 0), ny, Z, W, H, s, m, .08, off=(.2, .9))
    wd = mat('wood'); bw, bh = p['beam']; rng = np.random.default_rng(4)
    if p['roof'] == 'flat':
        n = int(round(W/p['beam_step'])); ys = np.linspace(-y+bw*.5, y-bw*.5, n+1)
        for i, yy in enumerate(ys):
            rbox('beam', (L/2+.02, yy+rng.normal(0, .015), H-bh/2+rng.normal(0, .006)), (L+.1, bw*rng.uniform(.88, 1.12), bh*rng.uniform(.92, 1.05)), wd, 'wood', .025, .05, .009, .014, 100+i, sag=.018*rng.random())
            if p['outer']: rbox('beam_o', (L+T+p['outer']/2, yy, H-bh/2), (p['outer'], bw, bh), wd, 'wood', .025, .12, .008, .01, 200+i)
        x = 0.; i = 0
        while x < L: w = rng.uniform(.17, .30); rbox('board', (x+w/2, 0, H+.018+rng.normal(0, .004)), (w-.008, W, .035), mat('woodL', tint=(.8, .74, .68)), 'woodL', .006, .10, .006, .008, 300+i); x += w; i += 1
        rbox('roofslab', ((xe)/2-.06, 0, H+.25), (xe+.1, W+.6, .35), m, s, .02, .5, 0, 0, 1)
    else:                                                                    # gabled: tie beams, ridge, rafters, thatch-side boards
        rise = W*.32
        for i, xx in enumerate(np.arange(.3, L, p['beam_step'])):
            rbox('tie', (xx, 0, H-bh/2), (bw, W, bh), wd, 'wood', .03, .06, .012, .016, 100+i, sag=.04); rbox('kingpost', (xx, 0, H+rise/2), (bw*.8, bw*.8, rise), wd, 'wood', .03, .06, .01, .01, 150+i)
            for sg in (-1, 1): tube('rafter', [(xx+.02*np.sin(t*5+i), sg*y*(1-t), H+rise*t) for t in np.linspace(0, 1, 12)], .10, wd, 14, .006, i, (.5, 1.5))
        for sg in (-1, 1): U, V = (nx if sg > 0 else X), A(0, -sg*y, rise); ln = np.linalg.norm(V); relief('roofside', (L if sg > 0 else 0, sg*y, H+.1), U, tuple(-V/ln*0+V/ln), L, ln, 'woodL', mat('woodL'), .08)
    if p['well']:
        w, h = p['well'], p['well_h']
        relief('well_W', (-w, -y, -.12), Y, Z, W, h, 'wellW', mat('wellW'), .02, holes=[(1.4, 2.7, 4.9, 6.4), (5.2, 6.5, 4.9, 6.4)]); relief('well_N', (-w, y, -.12), X, Z, w, h, 'wellN', mat('wellN'), .02); relief('well_S', (0, -y, -.12), nx, Z, w, h, 'wellS', mat('wellS'), .03)
        relief('well_E', (0, y, H-.1), ny, Z, W, h-H, 'wellS', mat('wellS'), .06, off=(0, 3))
    return dict(p, y=y, cols=[(0, -1.3), (0, 1.3)])

def leaves(x, o0, o1, deg, seed=0, w=.60, h=1.93):
    """a pair of folding door leaves hung on the west side of a frame, standing deg degrees off closed: ledged planks with bronze bosses"""
    m = mat('woodL', tint=(.92, .76, .62), rough=.02)
    for k, (yy, sg) in enumerate(((o0+.05, 1), (o1-.05, -1))):
        t = np.radians(deg[k]); d = A(-np.sin(t), sg*np.cos(t), 0); n = A(d[1], -d[0], 0)*sg; ang = np.arctan2(d[1], d[0]); hp = A(x, yy, 0)
        for j in range(4): c = hp+d*(w*(j+.5)/4); rbox('leaf3', (c[0], c[1], h/2+.02), (w/4-.004, .036, h), m, 'woodL', .006, .04, .002, .008, seed+k*7+j, rot=ang)
        for z in (.36, 1.02, 1.68): c = hp+d*(w/2)+n*.030; rbox('ledge', (c[0], c[1], z), (w-.05, .030, .13), mat('woodL', tint=(.74, .60, .48), rough=.02), 'woodL', .006, .04, .002, .008, seed+20+k*7+int(z*3), rot=ang)
def partition_east(a, x, nm):
    """pier-and-door wall whose west face is at x: timber frames, lintel beam, painted band, leaves folded into the reveals. Used for cam 'doors'"""
    T, y, m = a['pier_t'], a['y'], mat(a['substrate']); e = [-y]+[v for o in a['openings'] for v in o]+[y]; wd = mat('wood', tint=(1.2, 1.1, 1.)); k0 = int(x*10)
    if nm == 'second':
        for i in range(0, len(e), 2): rbox('pier2', (x+T/2, (e[i]+e[i+1])/2, a['head']/2), (T, e[i+1]-e[i], a['head']), m, a['substrate'], .015, .05, .004, .01, k0+i)
        rbox('overdoor2', (x+T/2, 0, (a['head']+a['H'])/2), (T, a['W'], a['H']-a['head']), m, a['substrate'], .015, .08, .006, 0, k0+20)
        for k, (o0, o1) in enumerate(a['openings']): leaves(x+.10, o0, o1, ((62, 48), (30, 84), (58, 66), (12, 40))[k], k0+30+k*40)
    for i in range(0, len(e), 2):
        c, w = (e[i]+e[i+1])/2, e[i+1]-e[i]; rbox('pier_base2', (x+T/2, c, .09), (T+.10, w+.08, .18), mat('step', sss=.15), 'step', .010, .02, .002, .02, k0+40+i); relief('pier_slab', (x+T+.030, c-(w-.13)/2, .18), (0, 1, 0), (0, 0, 1), w-.13, 1.82, 'dadoB', mat('dadoB', sss=.22, micro=.35, tint=(1.20, 1.10, .96), rough=-.12), .02, off=(.3+i*1.31+x*.37, .09), wob=.004, seed=k0+i)
        for sg in (-1, 1): rbox('jamb2', (x+T+.005, c+sg*(w/2-.02), 1.09), (.10, .085, 1.82), wd, 'wood', .008, .03, .003, .010, k0+60+i+sg)
    rbox('beam2', (x+T+.015, 0, 2.11), (.13, a['W'], .22), wd, 'wood', .012, .04, .005, .014, k0+70); relief('paint2', (x+T+.03, -y, 2.22), (0, 1, 0), (0, 0, 1), a['W'], 1.56, 'paintB', mat('paintB'), .025, off=(.7, 0))
    for i, u in enumerate(np.arange(-y+.4, y, 1.02)): rosette(A(x+T+.085, u, 2.115), A(1, 0, 0), .065, i)
def column(x, y, z, tex='shaftA', seed=0, r0=.237, r1=.31, hs=2.95, rbase=.35, rot=0.):
    """Minoan column: stone base, down-tapering painted trunk, black cushion capital and square slab. returns top z"""
    base = lathe('col_base', [(rbase*1.0, 0), (rbase*1.006, .02), (rbase*1.004, .085), (rbase*.997, .094), (rbase*.985, .0995), (rbase*.95, .101), (.002, .102)], mat('step', tint=(.93, .92, .90), sss=.15), 'step', seg=220, amp=.0025, seed=seed, sub=12, dgain=.6, uvrep=1., vrep=.10, oval=.004); base.location = (x, y, z)
    n = 26; zs = np.linspace(0, 1, n); prof = [(r0+(r1-r0)*t+.006*np.sin(np.pi*t), .1+hs*t) for t in zs]
    s = lathe('col_shaft', prof, mat(tex, micro=.35, tint=(.86, .80, .80)), tex, seg=420, amp=.0022, seed=seed, oval=.004, sub=14, bow=.009); s.location = (x, y, z); s.rotation_euler = (0, 0, rot)
    zt = .1+hs; k = r1/.30
    cap = [(r1*.98, -.01), (r1*1.10, .0), (r1*1.13, .012), (r1*1.10, .026), (r1*1.02, .034), (r1*1.04, .045), (.36*k, .06), (.393*k, .095), (.405*k, .14), (.396*k, .185), (.36*k, .225), (.31*k, .247), (.05, .25)]
    c = lathe('col_cap', cap, mat('capital', spec=.3), 'capital', seg=220, amp=.003, seed=seed+3, sub=8, oval=.004, dgain=.8); c.location = (x, y, z+zt); rbox('col_abacus', (x, y, z+zt+.25+.06), (.84*k, .84*k, .12), mat('capital', spec=.3), 'capital', .012, .03, .003, .014, seed+5, rot=.02*np.sin(seed)); return z+zt+.37

def rosette(p, n, r=.075, seed=0):
    f = lambda T, z, s: 0*T
    o = lathe('rosette', [(r, 0), (r, .012), (r*.9, .02), (r*.55, .018), (r*.32, .012), (r*.28, .024), (.002, .028)], mat('cream', tint=(1.05, .98, .85)), None, seg=96, amp=.002, seed=seed, sub=8, disp=lambda T, z, s: .006*np.abs(np.cos(T*6))*(s > .25)*(s < .72))
    o.location = p; from mathutils import Vector; o.rotation_euler = Vector(n).to_track_quat('Z', 'Y').to_euler(); return o
def facing(tag, O, U, w, dtex, ptex, seed=0, ztop=3.80, ros=True, wall_off=(0, 0)):
    """gypsum dado, timber line with rosettes, painted plaster, on a wall whose lower-left corner is O"""
    O, U = A(*O), A(*U); Z = A(0, 0, 1); n = np.cross(U, Z); ang = np.arctan2(U[1], U[0]); q = O+n*.045
    relief(tag+'_dado', q, U, Z, w, 2.0, dtex, mat(dtex, sss=.22, micro=.35, tint=(1.16, 1.15, 1.13)), .02, wob=.006, seed=seed); relief(tag+'_paint', O+n*.03+Z*2.2, U, Z, w, ztop-2.2, ptex, mat(ptex), .02, wob=.012, seed=seed+1)
    c = O+U*w/2+n*.05+Z*2.10; rbox(tag+'_timber', c, (w, .10, .215), mat('wood', tint=(1.15, 1.08, 1.)), 'wood', .014, .05, .006, .014, seed+3, rot=ang)
    if ros:
        for i, u in enumerate(np.arange(.55, w-.2, 1.1)): rosette(O+U*u+n*.10+Z*2.105, n, .07, seed+i)
def dress_minoan(a, cam=None):
    L, y, T, H = a['L'], a['y'], a['pier_t'], a['H']; w = a['well']; rng = np.random.default_rng(1)
    relief('floor', (.33, -y-.02, 0), (1, 0, 0), (0, 1, 0), L+T+a['outer']-.33, a['W']+.04, 'floorA', mat('floorA', micro=.6, tint=(1.08, 1.07, 1.05)), .018, wob=.006); relief('well_floor', (-w-.12, -y-.12, -.12), (1, 0, 0), (0, 1, 0), w+.12, a['W']+.24, 'greyfloor', mat('greyfloor', bump=.6, micro=.5), .025, wob=.01, holes=[(1.76, 2.44, 2.98, 3.66)])
    yy = -y; i = 0
    while yy < y-.05: l = min(rng.uniform(.95, 1.5), y-yy); l = y-yy if y-yy-l < .4 else l; rbox('stylobate', (.0, yy+l/2, -.13), (.70, l-.006, .27), mat('lime'), 'lime', .012, .025, .003, .03, 500+i); yy += l; i += 1
    facing('N', (.33, y, 0), (1, 0, 0), L-.33, 'dadoA', 'paintA', 1); facing('S', (L, -y, 0), (-1, 0, 0), L-.33, 'dadoB', 'paintB', 11)
    # anta piers at both ends of the column line
    for sg in (-1, 1): rbox('anta', (0, sg*(y-.16), 1.0), (.62, .42, 2.0), mat('lime', tint=(1.05, 1.04, 1.02)), 'lime', .010, .022, .003, .024, 520+sg, grain='z'); rbox('anta_t', (0, sg*(y-.16), 2.72), (.58, .40, 1.43), mat('wood'), 'wood', .015, .04, .006, .015, 530+sg)
    top = [column(cx, cy, 0, ('shaftA', 'shaftB')[k], 3+k*4, rot=(2.3, 4.0)[k]) for k, (cx, cy) in enumerate(a['cols'])][0]
    for dx, s in ((-.17, 1), (.17, 2)): rbox('architrave', (dx, 0, (top+H-.24)/2+.0), (.33, a['W'], H-.24-top+.005), mat('wood', tint=(1.1, 1., .92)), 'wood', .02, .05, .008, .016, 540+s)
    rbox('wallplate', (.16, 0, H-.12), (.10, a['W'], .30), mat('cream', tint=(.8, .74, .66)), 'cream', .01, .08, .006, .01, 548)
    # partition: gypsum pier bases, timber frames, double leaves folded into the reveals
    e = [-y]+[v for o in a['openings'] for v in o]+[y]
    for i in range(0, len(e), 2):
        c, wd = (e[i]+e[i+1])/2, e[i+1]-e[i]; rbox('pier_base', (L+T/2, c, .09), (T+.10, wd+.08, .18), mat('step', sss=.15), 'step', .010, .025, .003, .02, 560+i); rbox('pier_face', (L-.02, c, 1.09), (.06, wd+.02, 1.82), mat('wood', tint=(1.2, 1.1, 1.)), 'wood', .012, .04, .005, .012, 570+i)
    for k, (o0, o1) in enumerate(a['openings']):
        for yy, sg in ((o0, 1), (o1, -1)): rbox('leaf', (L+T/2, yy+sg*.045, 1.0), (.62, .045, 1.93), mat('woodL', tint=(.85, .72, .6)), 'woodL', .008, .04, .004, .01, 580+k*2+sg, rot=.05*sg*np.sin(k+1))
    rbox('partition_timber', (L-.04, 0, 2.11), (.12, a['W'], .22), mat('wood', tint=(1.15, 1.08, 1.)), 'wood', .014, .05, .006, .014, 599); relief('P_paint', (L-.03, y, 2.22), (0, -1, 0), (0, 0, 1), a['W'], 1.56, 'paintB', mat('paintB'), .03)
    # north wall, west to east: painted jar, gypsum bench with a folded sheet, plank chest
    pj = painted_jar('pjar', 3); pj.location = (.86, y-.50, 0); pj.rotation_euler = (0, 0, 2.2)
    x = 1.42; i = 0
    for l in (.86, .80): rbox('bench_seat', (x+l/2, y-.27, .27), (l-.006, .46, .078), mat('step', sss=.22, tint=(1.03, 1.03, 1.03)), 'step', .012, .016, .002, .016, 620+i); x += l; i += 1
    for q in (1.50, 2.22, 3.0): rbox('bench_leg', (q, y-.25, .115), (.13, .38, .23), mat('step', sss=.15), 'step', .010, .025, .002, .014, 630+int(q*3))
    rbox('bench_back', (2.25, y-.10, .115), (1.6, .10, .23), mat('step', sss=.15, tint=(.95, .95, .95)), 'step', .008, .04, .002, .01, 640)
    if os.path.exists(f'{TEX}/drape.npz'): drape('sheet', (2.16, y-.065, .309), .03)
    jug('jug', 'clayB', 3, .27).location = (1.60, y-.24, .312); cup('cup', 'clayC', 4).location = (1.78, y-.33, .312)
    chest('chest', (3.62, y-.33, 0), .03, seed=5); bw = lathe('bowl', [(.003, 0), (.05, 0), (.055, .01), (.10, .04), (.128, .075), (.132, .082), (.126, .082), (.09, .045), (.004, .02)], mat('clayC'), None, seg=120, amp=.0015, seed=2, sub=6); bw.location = (3.38, y-.34, .415)
    fr = [(3.38+.05*np.cos(t)*k, y-.34+.05*np.sin(t)*k, .473+.028*(1-k)+.004*np.sin(t*9)) for t, k in zip(np.arange(11)*2.4, np.sqrt(np.arange(11)/10)*1.25)]
    for i, q in enumerate(fr): f = lathe('fig', [(.001, 0), (.014, .003), (.022, .016), (.018, .032), (.006, .045), (.003, .052), (.001, .053)], bpy.data.materials.get('fig%d' % (i % 3 > 0)) or flat('fig%d' % (i % 3 > 0), (.075, .03, .045) if i % 3 else (.13, .14, .04), .45), seg=20, amp=.002, seed=i, sub=3, loc=(0, 0, 0)); f.location = q; f.rotation_euler = (rng.uniform(-1, 1), rng.uniform(-1, 1), i)
    # two oil jars and a basket stand in the outer hall (seen from cam 'doors')
    bk = basket('basket', 5, .21, .27); bk.location = (4.55, y-.32, .0)
    j3 = pithos('jarH', 'clayB', 21, 1.12, .37, q=.7); j3.location = (4.98, -y+.55, 0); l3 = plank_lid('lidH', .33, 9); l3.location = (4.98, -y+.55, 1.12)
    # light well: two jars under the wall, drain mouth that takes the rain
    j = pithos('jarW', 'clayA', 3, q=.7); j.location = (-w+.62, y-.60, -.115); l = plank_lid('lidW', .37, 4); l.location = (-w+.62, y-.60, 1.125); l.rotation_euler = (.01, .02, 1.)
    j2 = pithos('jarW2', 'clayB', 8, .95, .33, q=.7); j2.location = (-w+.55, y-1.45, -.115); j2.rotation_euler = (0, 0, 1)
    dx, dy = -w-.12+2.10, -y-.12+3.32; lm = mat('lime', tint=(.92, .91, .88))
    for k, (ox, oy, sx, sy) in enumerate(((0, .265, .74, .20), (0, -.265, .74, .20), (.27, 0, .20, .33), (-.27, 0, .20, .33))): rbox('drain_curb', (dx+ox, dy+oy, -.172), (sx, sy, .10), lm, 'lime', .010, .012, .002, .014, 660+k)
    for ox, oy, sx, sy in ((.205, 0, .06, .5), (-.205, 0, .06, .5), (0, .205, .5, .06), (0, -.205, .5, .06)): rbox('drain_pit', (dx+ox, dy+oy, -.50), (sx, sy, .62), mat('lime', tint=(.55, .52, .47)), 'lime', .006, .06, .003, 0, 670)
    rbox('drain_bottom', (dx, dy, -.80), (.5, .5, .05), mat('lime', tint=(.4, .37, .32)), 'lime', .006, .1, .003, 0, 671)
    P, S = [], []                                                            # a little grit where a broom does not reach
    for _ in range(150): u = rng.uniform(.4, L); d = abs(rng.normal(0, .05)); sg = rng.choice([-1, 1]); P.append((u, sg*(y-.06-d), .002)); S.append(rng.uniform(.001, .004))
    for _ in range(160): P.append((-w+abs(rng.normal(0, .12)), rng.uniform(-y, y), -.112)); S.append(rng.uniform(.0015, .006))
    pebbles('grit', P, S, mat('step', tint=(.7, .62, .5)), 1)
    a['lamps'] = [(1.50, 2.35, 0), (.62, -.10, 0)]; return a
def dress_phrygian(a):
    """STUB for the King Midas film (Phrygian timber megaron). Not dressed here on purpose.

    Call after build_shell(PHRYGIAN) in place of dress_minoan(). Keep from the shell: plastered walls, sub-floor, beams, door wall, plain bench and jars (kit.rbox, kit.pithos without medallions).
    To build (numbers from sets/reference.md, 'Redress as a Phrygian megaron'):
      * posts: two rows of STRAIGHT timber posts 0.35-0.45 thick, 3.5-4 m apart, making nave and aisles; likely side balconies on them.
        Use kit.rbox/lathe with tex='wood', no capital, no red paint. Never use hall.column() (that is the Minoan taper).
      * round floor hearth about 2.0 m across in the nave, kerb 0.1 high, ash and embers; smoke hole light above.
      * pebble mosaic floor: freehand geometric patches like overlapping rugs, dark blue, dark red, white, some yellow; pebbles 1-3 cm.
        Paint it as a new surface in textures.py (voronoi pebbles as in rubble()) and lay it with kit.relief() over the sub-floor.
      * walls: mud plaster over mudbrick on a stone foot with timbers showing: shell substrate 'mud', plus 'rubble' for the foot.
      * roof: params roof='gabled' (tie beams, king posts, rafters are already built by build_shell; thatch/clay skin still to do).
      * low divan on the rear wall, woven textiles (textures.cloth), bronze cauldrons, inlaid tables.
    Must NOT appear: tapering columns, cushion capitals, folding doors, light well, gypsum dado, spirals, rosettes, double axes, medallion jars."""
    raise NotImplementedError('dress_phrygian: see docstring and README "Redress as a Phrygian megaron"')
def motes(lo, hi, n, seed=0, r=(.0005, .0013)):
    rng = np.random.default_rng(seed); return pebbles('motes', rng.uniform(lo, hi, (n, 3)), rng.uniform(*r, n), flat('mote', (.9, .85, .75), 1.), seed, 1.)

def awning(o, d, z, seed=1):
    """poles and strips of undyed cloth laid over the top of a light well: they cut the sun into separate shafts"""
    rng = np.random.default_rng(seed); wd = mat('wood', tint=(1.2, 1.1, 1.)); cl = mat('clothA')
    for i, f in enumerate((.10, .36, .61, .88)): tube('pole', [(o[0]-.2+(d[0]+.4)*t, o[1]+d[1]*f+.05*np.sin(t*3+i), z+.03*np.sin(t*2+i)) for t in np.linspace(0, 1, 14)], .075, wd, 12, .01, i, (.5, 1.5))
    for i, (f, w) in enumerate(((.13, .62), (.64, .50), (.90, .36))):
        x0 = o[0]+d[0]*f; relief('awn', (x0+w/2, o[1]+.3, z+.06), (0, 1, 0), (-1, 0, 0), d[1]*.86, w, 'clothA', cl, .08, wob=.09, seed=i+seed)

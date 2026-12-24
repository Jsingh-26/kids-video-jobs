"""West magazine: long narrow storeroom lined with pithoi, daylight from the far (east) doorway at x = L."""
from kit import *
HATCH = (6.05, 6.75, -.15, .62)
def build(L=12., W=3.1, H=2.9):
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); nx, ny = (-1, 0, 0), (0, -1, 0); y = W/2; m = mat('rubble', tint=(.94, .95, .98), sat=.72); rng = np.random.default_rng(6); wd = mat('wood', tint=(1., .92, .85))
    relief('mN', (0, y, 0), X, Z, L, H, 'rubble', m, .018, wob=.02, seed=1); relief('mS', (L, -y, 0), nx, Z, L, H, 'rubble', m, .018, off=(2.7, 0), wob=.02, seed=4)
    relief('mE', (L, y, 0), ny, Z, W, H, 'rubble', m, .02, off=(4., 0), holes=[(1.02, 2.08, -1, 2.0)]); relief('mW', (-1.4, -y, 0), Y, Z, W, H, 'mud', mat('mud', sat=.75), .06)
    relief('mfloor', (-1.4, -y-.05, 0), X, Y, L+3.6, W+.1, 'floorB', mat('floorB', tint=(.86, .80, .71), rough=.22, spec=.3), .018, off=(.6, .62), wob=.012)
    for yy in (y-1.02-.02, y-2.08+.02): rbox('jamb', (L+.18, yy, 1.), (.52, .13, 2.02), wd, 'wood', .014, .04, .006, .016, 10+int(yy*9))
    rbox('lintel', (L+.18, 0, 2.09), (.56, 1.5, .2), wd, 'wood', .016, .04, .008, .018, 14); rbox('sill', (L+.2, 0, .02), (.6, 1.1, .07), mat('lime'), 'lime', .012, .03, .003, .02, 15, wear=.012)
    hx0, hx1, hy0, hy1 = HATCH
    for i, x in enumerate([q for q in np.arange(-.9, L, .74) if not hx0-.05 < q < hx1+.05]): tube('mbeam', [(x+.03*np.sin(t*3+i), t, H-.02+.02*np.cos(t*2+i)) for t in np.linspace(-y-.05, y+.05, 14)], .085*rng.uniform(.85, 1.15), wd, 14, .010, 20+i, (.5, .9))
    for i in range(46):
        yy = -y+(i+.5)*W/46
        for u0, u1 in (((-1.4, hx0-.04), (hx1+.04, L)) if hy0-.02 < yy < hy1+.02 else ((-1.4, L),)): tube('reed', [(x, yy+.008*np.sin(x*2+i), H+.085+.01*np.sin(x+i*2)) for x in np.linspace(u0, u1, max(6, int((u1-u0)*2.3)))], .031*rng.uniform(.8, 1.15), mat('woodL', tint=(1.1, .95, .7)), 7, .003, 60+i, (.1, 4.*(u1-u0)/13.4))
    for x0, x1, y0, y1 in ((-1.6, hx0, -y-.4, y+.4), (hx1, L+.6, -y-.4, y+.4), (hx0, hx1, -y-.4, hy0), (hx0, hx1, hy1, y+.4)): rbox('mroof', ((x0+x1)/2, (y0+y1)/2, H+.33), (x1-x0, y1-y0, .36), mat('mud'), 'mud', .01, .1, .004, 0, 2)
    for yy in (hy0-.03, hy1+.03): rbox('hatch', ((hx0+hx1)/2, yy, H+.12), (hx1-hx0+.5, .09, .12), wd, 'wood', .012, .05, .004, .012, 30+int(yy*9))
    for sg in (-1, 1): rbox('wall_core', (L/2-.5, sg*(y+.42), .5), (L+2.4, .6, 1.9), mat('mud'), 'mud', .01, .5, 0, 0, 3)    # stops sun leaking under the wall foot
    # sunlit court outside the door
    relief('court', (L+10, 5, 0), ny, Z, 8.3, 2.3, 'wellW', mat('wellW'), .05); relief('courtfl', (L+.4, -4.2, -.03), X, Y, 9.7, 8.4, 'greyfloor', mat('greyfloor', tint=(1.3, 1.24, 1.12)), .06)
    sk = mesh('sky', [(L+14, -9, -1), (L+14, 9, -1), (L+14, 9, 9), (L+14, -9, 9)], [[0, 3, 2, 1]], None, flat('skyglow', (.80, .88, 1.), 1., 7.)); sk.visible_diffuse = sk.visible_glossy = sk.visible_shadow = False
    # ten jar types: heights, girths, outlines, handles, trimmings all differ; clay is one family of three browns
    spec = [('clayA', 1.24, .41, dict(nup=4, nlow=4, med=0, wavy=0)), ('clayB', 1.40, .43, dict(nup=6, nlow=5, bands=(.17, .37, .58, .77, .985), med=0, wavy=0, belly=.86)), ('clayC', 1.06, .42, dict(nup=3, nlow=0, med=0, wavy=0, shape='round', bands=(.30, .66, .97), comb=((.84, .05),))),
            ('clayA', 1.52, .43, dict(nup=6, nlow=6, bands=(.16, .42, .70, .985), med=0, wavy=0, shape='slim')), ('clayB', 1.16, .36, dict(nup=2, nlow=0, bands=(.22, .985), med=0, wavy=0, belly=.88, shape='slim', comb=((.60, .06), (.44, .025)))),
            ('clayC', 1.33, .44, dict(nup=4, nlow=4, med=0, wavy=0, shape='barrel', bands=(.18, .52, .60, .985))), ('clayB', 1.27, .45, dict(nup=2, nlow=0, med=0, wavy=0, shape='round', bands=(.46, .985), comb=((.74, .055),)))]
    proto = [pithos(f'P{i}', c, i*3+1, h_, r_, q=.8, **kw) for i, (c, h_, r_, kw) in enumerate(spec)]; hts = [q[1] for q in spec]; rm = [.333*q[2]/.41 for q in spec]
    # the two jars next to the camera: one pair of handles each, seen from the side; no roundels, no wave, nothing that could pass for a face
    CAMP = A(-1.05, .12)
    def side(x, yy, *deg): v = np.arctan2(CAMP[1]-yy, CAMP[0]-x); return [v+np.radians(d_) for d_ in deg]          # angles measured from the line to the camera
    ld = [plank_lid('Lw', .352, 3), plank_lid('Lw2', .347, 8, (.75, .66, .56)), plank_lid('Lw3', .352, 13, (1.05, .96, .84))]
    for q_ in proto+ld: q_.location = (-30, 3, -20)
    FL, FR = (1.92, .985), (1.70, -1.015)
    fl = pithos('front_L', 'clayB', 4, 1.30, .425, q=1.5, at=side(*FL, 78, -112), nlow=0, med=0, wavy=0, shape='pear', bands=(.19, .47, .985), comb=((.70, .055),), chips=8); fl.location = (*FL, -.01); fl.rotation_euler = (.008, -.012, 0)
    fr = pithos('front_R', 'clayC', 9, 1.14, .46, q=1.5, at=side(*FR, 96, -72), nlow=0, med=0, wavy=0, shape='round', bands=(.34, .97), comb=((.80, .045), (.62, .022)), chips=9); fr.location = (*FR, -.01); fr.rotation_euler = (-.012, .010, 0)
    l = inst(ld[1], (FL[0]+.045, FL[1]-.040, 1.30+.001), .6, 1.02); l.rotation_euler = (.010, -.014, .6)            # lid pushed aside; the right-hand jar stands open
    k = 0
    for sg in (1, -1):
        x = 2.93 if sg > 0 else 2.74
        while x < L-.55:
            i = [3, 5, 6, 0, 2, 1, 4, 3, 5, 6, 0, 1, 4, 2, 5, 1, 3, 0, 6, 2, 4, 1][k % 22]; s = rng.uniform(.93, 1.07); yy = sg*(y-.09-.44*s*spec[i][2]/.41*1.02+rng.normal(0, .03))
            if sg < 0 and 3.25 < x < 4.05: x = 4.10+.02*k                                      # a gap in the right row: the first lamp stands in it, hidden from the camera
            ra = rng.uniform(0, 6.28)
            if x < 6: v = np.arctan2(CAMP[1]-yy, CAMP[0]-x); n_ = spec[i][3]['nup']; ph = np.random.default_rng(i*3+1+77).uniform(0, 6); st = 2*np.pi/n_; ra = v+st*(.5+rng.uniform(-.16, .16))-ph+st*rng.integers(0, n_)      # no handle square to the lens
            o = inst(proto[i], (x, yy, -.01), ra, s); o.rotation_euler[0] = rng.normal(0, .014); o.rotation_euler[1] = rng.normal(0, .014)
            if rng.random() < .5 and k != 1: l = inst(ld[k % 3], (x+rng.normal(0, .02), yy+rng.normal(0, .02), hts[i]*s+.004), rng.uniform(0, 6), s*rm[i]/.340); l.rotation_euler[0] = rng.normal(0, .035); l.rotation_euler[1] = rng.normal(0, .02)
            x += spec[i][2]*2+rng.uniform(.06, .26); k += 1
    b = basket('b1', 3, .17, .22); b.location = (4.75, .42, .0); b.rotation_euler = (0, 0, .4); jg = jug('mj', 'clayB', 5, .27); jg.location = (2.52, .46, .0); jg.rotation_euler = (0, 0, 2.6); cu = cup('mc', 'clayC', 2, 1.2); cu.location = (2.66, .33, .0)
    rng = np.random.default_rng(9); P, S = [], []
    for _ in range(700): P.append((rng.uniform(-.5, L), rng.choice([-1, 1])*(y-.9+.42*rng.random()**.6-.08*rng.random()), .004)); S.append(rng.uniform(.0015, .006))
    pebbles('mgrit', P, S, mat('step', tint=(.66, .55, .42)), 4)
    P = np.stack([rng.uniform(.3, L, 60), rng.normal(0, .55, 60), np.full(60, .006)], 1); [tube('straw', [p, p+A(np.cos(a)*l, np.sin(a)*l, .004)], .0012, mat('woodL', tint=(1.5, 1.25, .8)), 4, 0, 1) for p, a, l in zip(P, rng.uniform(0, 6.3, 60), rng.uniform(.03, .09, 60))]

"""Grand staircase, lower flights, beside an open light well. x 0..6.9 flight going DOWN to the east; y 0..1.83 flight; y<-.4 the well."""
from kit import *
from hall import column, rosette
R, TR, NS, Wd = .14, .46, 15, 1.83
RUN, RISE = TR*NS, R*NS; zo = lambda x: RISE-np.clip(x, 0, RUN)*(RISE/RUN)
def window(O, U, w, h, seed=0):
    """timber-framed opening with dim depth behind, on a wall face; O = lower-left corner"""
    O, U = A(*O), A(*U); Z = A(0, 0, 1); n = np.cross(U, Z); ang = np.arctan2(U[1], U[0]); wd = mat('wood', tint=(1.1, 1, .9)); m = mat('cream', tint=(.8, .75, .7))
    rbox('win_sill', O+U*w/2-Z*.06+n*.05, (w+.5, .30, .12), wd, 'wood', .015, .05, .006, .015, seed, rot=ang); rbox('win_head', O+U*w/2+Z*(h+.09)+n*.04, (w+.5, .28, .18), wd, 'wood', .015, .05, .006, .015, seed+1, rot=ang)
    for k in (0, .5, 1): rbox('win_post', O+U*(w*k)+Z*h/2, (.13, .22, h), wd, 'wood', .012, .05, .005, .012, seed+2+int(k*2), rot=ang)
    relief('win_back', O-n*1.6-U*1-Z*1, U, Z, w+2, h+2, 'cream', m, .1); rbox('win_floor', O+U*w/2-n*.85-Z*.10, (w+2, 1.6, .1), m, 'cream', .01, .2, 0, 0, 1, rot=ang)
def build(sun_state='noon'):
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); nx, ny = (-1, 0, 0), (0, -1, 0); rng = np.random.default_rng(2); st = mat('step', sss=.12, tint=(1.02, 1.0, .97)); lim = mat('lime'); wd = mat('wood', tint=(1.1, 1., .9))
    for f, (z0, flip) in enumerate([(RISE, 0), (RISE+4.2, 0)]):                 # this flight, and the one a storey above
        for i in range(NS):
            x = (i+.5)*TR; z = z0-R*(i+1); rbox(f'step{f}', (x-.02, Wd/2, z-.085), (TR+.05, Wd+.1, .17), st, 'step', .014, .020 if f == 0 else .12, .003, .022, 700+i+40*f, wear=.016 if f == 0 else 0)
    for i in range(24): x = (i+.5)*RUN/24; rbox('soffit', (x, Wd/2, zo(x)+4.2-.36), (RUN/24-.008, Wd+.2, .05), mat('woodL', tint=(.8, .74, .68)), 'woodL', .008, .08, .005, .008, 760+i)
    for yy in (.12, .92, 1.72): tube('stringer', [(x, yy, zo(x)+4.2-.48) for x in np.linspace(-.1, RUN+.1, 24)], .11, wd, 12, .008, int(yy*9), (.5, 2.))
    relief('land_up', (-3.4, -.4, RISE), X, Y, 3.4, 2.25, 'floorB', mat('floorB'), .02, wob=.005); relief('land_lo', (RUN, -.42, 0), X, Y, 3.2, 2.26, 'floorB', mat('floorB'), .02, off=(4, .4), wob=.005)
    sh = lambda x0: (lambda u: zo(x0+u)-RISE); w = 13.4
    relief('sN_dado', (-3.4, Wd, RISE), X, Z, w, 1.62, 'dadoB', mat('dadoB', sss=.22, micro=.35, tint=(1.16, 1.15, 1.13)), .025, shear=sh(-3.4), wob=.006, off=(.3, 0)); relief('sN_paint', (-3.4, Wd+.02, RISE+1.78), X, Z, w, 1.6, 'paintB', mat('paintB'), .025, shear=sh(-3.4), wob=.01); relief('sN_top', (-3.4, Wd+.03, RISE+3.3), X, Z, w, 3.5, 'cream', mat('cream'), .05, shear=sh(-3.4))
    for a, b in ((-3.4, 0), (0, RUN), (RUN, 10.)): timber('sN_rail', [(x, Wd-.015, zo(x)+1.70) for x in np.linspace(a, b, 60)], .19, .20, mat('wood', tint=(1.1, 1., .9), rough=.12, spec=.3), int(a*3)+9, .005, (.75, 1.5))
    relief('sN_low', (0, Wd+.05, -.2), X, Z, RUN, 2.4, 'cream', mat('cream'), .1)
    # lower landing: end wall with a doorway into a lamp-dim passage
    relief('end', (10., Wd, 0), ny, Z, 2.4, 4.2, 'cream', mat('cream', tint=(.85, .72, .62)), .03, holes=[(.62, 1.62, -1, 2.0)]); relief('passage', (12.6, Wd+1, 0), ny, Z, 4.4, 4.2, 'cream', mat('cream', tint=(.8, .5, .4)), .06); relief('pass_floor', (9.9, -2.4, -.004), X, Y, 2.8, 5.2, 'floorB', mat('floorB'), .06, off=(2, 0)); rbox('pass_roof', (11.4, .3, 3.2), (2.6, 5.6, .2), mat('cream'), 'cream', .02, .3, 0, 0, 8)
    for yy in (Wd-.56, Wd-1.68): rbox('jamb', (10., yy, 1.), (.3, .14, 2.02), wd, 'wood', .012, .05, .005, .012, 790+int(yy*9))
    relief('land_S', (10.2, -.42, 0), nx, Z, 2.95, 4.2, 'cream', mat('cream', tint=(.92, .88, .82)), .04, off=(1, .6))
    for q, (z0, h_) in enumerate(((0, .72), (.72, .60), (1.32, .74), (2.06, .62), (2.68, .70), (3.38, .85))): rbox('quoin', (RUN+.36+.03*(q % 2), -.50, z0+h_/2), (.40+.03*(q % 2), .34, h_-.003), mat('step', tint=(.80, .73, .62)), 'step', .008, .010, .002, .014, 780+q, rot=.01*np.sin(q*3))
    rbox('lintel', (10., Wd-1.12, 2.1), (.34, 1.5, .2), wd, 'wood', .014, .05, .006, .014, 799); rbox('ceil_lo', (8.6, .8, 4.3), (3.6, 2.9, .3), mat('cream'), 'cream', .02, .2, 0, 0, 3); rbox('ceil_up', (-1.8, .7, RISE+4.3), (3.6, 3., .3), mat('cream'), 'cream', .02, .2, 0, 0, 4)
    for i in range(6): rbox('beam_lo', (7.3+i*.55, .7, 4.05), (.19, 2.6, .22), wd, 'wood', .02, .06, .008, .012, 800+i)
    relief('land_sidewall', (-3.4, -.4, 0), Y, Z, 2.3, 6.6, 'cream', mat('cream'), .1); relief('landS', (0, -.4, RISE), nx, Z, 3.4, 4.2, 'cream', mat('cream'), .05)
    # stepped parapet + columns
    for k in range(3):
        x0 = 2.3*k; top = RISE-.7*k+.62; hh = top-.09
        for j, (dx, l) in enumerate(((0, 1.2), (1.2, 1.1))):
            for zz, h_ in ((hh*.25, hh*.5), (hh*.75, hh*.5)): rbox('parapet', (x0+dx+l/2, -.2, zz), (l-.003, .40, h_-.003), mat('lime', bump=.45), 'lime', .009, .018, .0025, .020, 820+k*8+j*2+int(zz*9))
        rbox('coping', (x0+1.15, -.2, top-.045), (2.34, .50, .10), mat('step', tint=(.50, .475, .43), bump=1.3), 'step', .010, .010, .0012, .011, 850+k, frac=1.1)
        zc = column(x0+.42, -.2, top, ('shaftA', 'shaftB')[k % 2], 21+k*3, .215, .26, 2.42, .30, rot=1.3*k+2.)
        rbox('stair_beam', (x0+1.05, -.2, zc+.15), (2.7, .40, .30), wd, 'wood', .02, .05, .008, .016, 860+k); rbox('parapet_up', (x0+1.15, -.2, zc+.3+.45), (2.3, .36, .9), lim, 'lime', .012, .08, .004, .02, 870+k)
    # the well
    y1 = -5.6; relief('w_S', (RUN+.3, y1, -.1), nx, Z, RUN+.3, 10.4, 'wellS', mat('wellS'), .025, holes=[(1.6, 3.4, 4.6, 6.2), (4.6, 6.4, 4.6, 6.2)], off=(0, 0)); relief('w_E', (RUN+.3, -.42, -.1), ny, Z, 5.2, 10.4, 'wellW', mat('wellW'), .02, holes=[(1.5, 3.3, 3.9, 5.5)]); relief('w_W', (0, y1, -.1), Y, Z, 5.2, 10.4, 'wellN', mat('wellN'), .04)
    relief('w_floor', (-.1, y1-.12, -.1), X, Y, RUN+.52, 5.34, 'greyfloor', mat('greyfloor'), .03, wob=.01)
    relief('w_N_up', (RUN+.3, -.38, 6.2), nx, Z, RUN+.3+3.4, 4.2, 'wellN', mat('wellN'), .06, off=(0, 3)) if False else None
    window((RUN+.3-1.6, y1, 4.5), nx, 1.8, 1.6, 880); window((RUN+.3-4.6, y1, 4.5), nx, 1.8, 1.6, 890); window((RUN+.3, -.42-1.5, 3.8), ny, 1.8, 1.6, 900)
    # things people left
    j = pithos('sj', 'clayB', 12, .92, .35, q=.6, med=0, wavy=0, nup=3, nlow=0, shape='round'); j.location = (RUN+.3-.5, -1.1, -.09); j = pithos('sj2', 'clayA', 14, 1.2, .40, q=.6, med=0, wavy=0, nup=4); j.location = (RUN+.3-.62, -1.95, -.09); b = basket('sb', 9, .2, .24); b.location = (RUN+1.0, Wd-.3, .0)
    cup('scup', 'clayA', 5, 1.3).location = (1.72, -.12, RISE+.625); cup('scup2', 'clayB', 9, 1.2).location = (1.90, -.27, RISE+.625); jg = jug('sjug', 'clayB', 7, .28); jg.location = (4.35, -.2, RISE-.7+.625); jg.rotation_euler = (0, 0, 2.4)
    P, S = [], []
    for _ in range(220): i = rng.integers(0, NS); sd = rng.choice([0, 1], p=[.55, .45]); P.append((rng.uniform(i*TR, (i+1)*TR), (.03+abs(rng.normal(0, .10))) if sd else Wd-.03-abs(rng.normal(0, .10)), RISE-R*(i+1)+.002)); S.append(rng.uniform(.001, .004))
    pebbles('grit', P, S, mat('step', tint=(.75, .66, .52)), 5)

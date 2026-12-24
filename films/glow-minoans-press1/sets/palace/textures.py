"""Painted-by-code surface maps for the palace set (numpy + cv2, no downloads).
Each surface = <name>_a.jpg (albedo sRGB), <name>_r.jpg (roughness), <name>_h.png (16-bit height, 0..1 -> RANGE metres).
Run: python textures.py [name ...]   Sizes and height ranges are written to tex/index.json."""
import numpy as np, cv2, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex')
F = np.float32

# ---------------------------------------------------------------- helpers
def hx(s):
    s = s.lstrip('#'); return np.array([int(s[i:i+2], 16)/255 for i in (0, 2, 4)], F)
def val(h, w, cx, cy, rng):
    gw, gh = max(2, int(round(w/cx))), max(2, int(round(h/cy)))
    g = rng.random((gh, gw)).astype(F); g = np.pad(g, 3, mode='wrap')
    W, H = int(round((gw+6)*w/gw)), int(round((gh+6)*h/gh))
    if W < gw+6 or H < gh+6: W, H = max(W, gw+6), max(H, gh+6)
    b = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    ox, oy = int(3*w/gw), int(3*h/gh)
    return b[oy:oy+h, ox:ox+w]
def N(h, w, cell, seed, oct=5, gain=.5, ax=1., ay=1.):
    """tileable fractal noise, mean 0 std 1; cell in px, ax/ay stretch"""
    rng = np.random.default_rng(seed); o = np.zeros((h, w), F); a = 1.
    for i in range(oct):
        cx, cy = cell*ax/2**i, cell*ay/2**i
        if min(cx, cy) < 1.2: break
        o += a*(val(h, w, cx, cy, rng)-.5); a *= gain
    return (o-o.mean())/(o.std()+1e-6)
def ss(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return (t*t*(3-2*t)).astype(F)
def mix(a, b, m):
    m = np.asarray(m, F)
    if m.ndim == 2: m = m[..., None]
    return a*(1-m)+b*m
def warp(img, dx, dy):
    h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(F)
    return cv2.remap(img, x+dx.astype(F), y+dy.astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def ridged(h, w, cell, seed, oct=5, ax=1, ay=1):
    n = N(h, w, cell, seed, oct, .5, ax, ay); return np.exp(-(n*3.)**2)
def cracks(h, w, n, length, seed, th=1, branch=.35, dirn=None, wob=.35):
    rng = np.random.default_rng(seed); m = np.zeros((h, w), np.uint8)
    def walk(x, y, a, L, t):
        pts = [(x, y)]; 
        while L > 0:
            s = rng.uniform(5, 16); a += rng.normal(0, wob)-(0 if dirn is None else .35*(a-dirn)); x += s*np.cos(a); y += s*np.sin(a); L -= s; pts.append((x, y))
            if dirn is None and rng.random() < branch*.12: walk(x, y, a+rng.choice([-1, 1])*rng.uniform(.5, 1.2), L*.5, max(1, t-1))
        cv2.polylines(m, [np.round(np.array(pts)*8).astype(np.int32)], False, 255, t, cv2.LINE_AA, 3)
    for _ in range(n):
        a = rng.uniform(0, 2*np.pi) if dirn is None else dirn+rng.normal(0, .03)
        walk(rng.uniform(0, w), rng.uniform(0, h), a, length*rng.uniform(.4, 1.6), th)
    return m.astype(F)/255
def drips(h, w, n, seed, lo=.1, hi=.6, y0=None, wmax=26):
    """vertical run marks, top to bottom, soft"""
    rng = np.random.default_rng(seed); m = np.zeros((h, w), F)
    for _ in range(n):
        x = rng.integers(0, w); L = int(h*rng.uniform(lo, hi)); y = int(rng.uniform(0, h*.7) if y0 is None else y0)
        ww = int(rng.uniform(4, wmax)); L = min(L, h-y)
        if L < 8: continue
        t = np.linspace(0, 1, L)[:, None]; xs = np.arange(-ww, ww+1)[None]
        p = (1-t)**.8*np.minimum(1, t*12)*np.exp(-(xs/(ww*.45*(1-.4*t)))**2)*rng.uniform(.3, 1)
        a, b = max(0, x-ww), min(w, x+ww+1); m[y:y+L, a:b] = np.maximum(m[y:y+L, a:b], p[:, a-(x-ww):b-(x-ww)])
    n1 = N(h, w, 60, seed+1, 4); m = warp(m, n1*5, n1*0)
    return m*np.clip(.65+.35*N(h, w, 30, seed+2, 4, ay=4), 0, 1.2)
IDX = {}
def save(name, a, r, hgt, size_m):
    os.makedirs(TEX, exist_ok=True)
    lo, hi = float(hgt.min()), float(hgt.max()); hi = max(hi, lo+1e-5)
    cv2.imwrite(f'{TEX}/{name}_a.jpg', (np.clip(a, 0, 1)[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(f'{TEX}/{name}_r.jpg', (np.clip(r, 0.02, 1)*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(f'{TEX}/{name}_h.png', ((hgt-lo)/(hi-lo)*65535).astype(np.uint16))
    p = f'{TEX}/index.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    d[name] = dict(size=[float(size_m[0]), float(size_m[1])], lo=lo, hi=hi); json.dump(d, open(p, 'w'), indent=1)

def layout(h, w, ppm, rows, cw, seed, wob=.004, split=0., sway=0.):
    """rows: list of course heights (m, from the TOP of the image); cw=(min,max) block widths. split = share of blocks cut into two half courses,
    sway = slow waviness of the bed joints (m). returns block id, distance to nearest edge (m), local u,v in 0..1"""
    rng = np.random.default_rng(seed); V, U = np.mgrid[0:h, 0:w].astype(F)/ppm
    U = U+wob*N(h, w, ppm*.35, seed+3, 5)*.8; V = V+wob*N(h, w, ppm*.35, seed+4, 5)*.8+(sway*N(h, w, ppm*2.2, seed+5, 2) if sway else 0)
    yb = np.concatenate([[0], np.cumsum(rows)]); W = w/ppm
    ri = np.clip(np.searchsorted(yb, V.ravel(), 'right').reshape(h, w)-1, 0, len(rows)-1)
    bid = np.zeros((h, w), np.int32); d = np.zeros((h, w), F); lu = np.zeros((h, w), F); k = 0
    lv = (V-yb[ri])/np.array(rows, F)[ri]
    for r in range(len(rows)):
        xs = [0.]
        while xs[-1] < W: xs.append(xs[-1]+rng.uniform(*cw))
        xs = np.array(xs); xs = xs-rng.uniform(0, cw[0]*.9); xs = np.append(xs, xs[-1]+cw[1]); m = ri == r
        u = U[m]; c = np.clip(np.searchsorted(xs, u, 'right')-1, 0, len(xs)-2); du = np.minimum(u-xs[c], xs[c+1]-u); v_ = V[m]-yb[r]; dv = np.minimum(v_, rows[r]-v_); b_ = k+c
        if split:
            sp = (rng.random(len(xs)) < split)[c]; cut = rng.uniform(.42, .58, len(xs))[c]*rows[r]; dv = np.where(sp, np.minimum(dv, np.abs(v_-cut)), dv); b_ = np.where(sp & (v_ > cut), b_+len(xs), b_)
        bid[m] = b_; d[m] = np.minimum(du, dv); lu[m] = (u-xs[c])/(xs[c+1]-xs[c]); k += 2*len(xs)
    return bid, d, lu, lv.astype(F), k
def perblock(bid, k, seed, lo=-1, hi=1):
    return np.random.default_rng(seed).uniform(lo, hi, k+1).astype(F)[bid]

# ---------------------------------------------------------------- surfaces
def fract(h, w, ppm, seed, d, small=.02, big=.07, thr=(.75, 1.55)):
    """sharp fractured arrises: planes that cut in from the edge. returns depth (m), 0..1 'fresh break' mask"""
    c1 = np.clip(N(h, w, ppm*.075, seed, 5, .65)-thr[0], 0, 2)*small; c2 = np.clip(N(h, w, ppm*.45, seed+1, 6, .55)-thr[1], 0, 1.5)*big; rough = 1+.14*N(h, w, max(6, ppm*.03), seed+2, 3, .7)
    dep = np.maximum(.62*np.clip(c1-d, 0, None), .5*np.clip(c2-d, 0, None))*rough; return dep, ss(.0004, .003, dep)
def own_piece(h, w, bid, k, seed):
    """look-up that gives every block its own, shifted and maybe mirrored, piece of a map: grain never runs across a joint and never repeats"""
    r = np.random.default_rng(seed); Y, X = np.mgrid[0:h, 0:w]; oy, ox, fl, fv = r.integers(0, h, k+1)[bid], r.integers(0, w, k+1)[bid], r.integers(0, 2, k+1)[bid], r.integers(0, 2, k+1)[bid]
    Y = np.where(fv, (Y+oy) % h, (oy-Y) % h); X = np.where(fl, (X+ox) % w, (ox-X) % w); return lambda q: q[Y, X]
def pitting(h, w, ppm, seed, dens=1.):
    """small sharp holes with undercut look, clustered"""
    cl = N(h, w, ppm*.5, seed, 4); a = N(h, w, max(5, ppm*.022), seed+1, 2, .5)+.55*cl; b = N(h, w, max(9, ppm*.06), seed+2, 3, .6)+.5*cl; k = .35/dens; return ss(2.05+k, 2.3+k, a), ss(2.2+k, 2.4+k, b)
def limestone(name, Wm, Hm, seed, ppm=300, axes=(), dirt=.35, joints=True):
    """dressed cream limestone. axes = [(x m from left, z m above floor, half size m)] incised double axes"""
    w, h = int(Wm*ppm), int(Hm*ppm); rng = np.random.default_rng(seed); rows = []
    while sum(rows) < Hm: rows.append(rng.choice([rng.uniform(.30, .44), rng.uniform(.46, .70)], p=[.4, .6]))
    rows = rows[::-1] if joints else [Hm+9.]
    bid, d, lu, lv, k = layout(h, w, ppm, rows, (.55, 2.2) if joints else (Wm*9, Wm*9.1), seed, .0022, .16 if joints else 0, .016 if joints else 0)
    if not joints: d = d*0+9.
    big, mid, fine = N(h, w, ppm*1.6, seed+10), N(h, w, ppm*.22, seed+11, 6, .6), N(h, w, 2.6, seed+12, 3, .8)
    bed = N(h, w, ppm*.25, seed+13, 6, .6, ax=6, ay=.35); t, t2, t3 = (perblock(bid, k, seed+20+i) for i in range(3))
    if joints: own = own_piece(h, w, bid, k, seed+90); mid, bed = own(mid), own(bed)*(.75+.35*t)
    else: own = lambda q: q
    a = mix(hx('#cbc2ae'), hx('#ada189'), ss(-1.2, 1.2, t)); a = mix(a, hx('#d8d3c6'), .6*ss(.1, .9, t2)); a = mix(a, hx('#b7b2a7'), .7*ss(.3, .9, -t2)); a = mix(a, hx('#c2a681'), .26*ss(.5, 1, t3))
    a = a*(1+.07*t3+.05*mid+.05*bed+.055*fine+.035*big)[..., None]; a = mix(a, hx('#b08a5c'), .22*ss(.7, 2., N(h, w, ppm*.5, seed+14, 6)))
    dep, fresh = fract(h, w, ppm, seed+50, d); wid = .0012+.003*np.clip(N(h, w, ppm*.5, seed+16, 3), 0, 2.2); joint = 1-ss(wid*.6, wid*1.5, d); arr = 1-ss(0, .006, d); p1, p2 = pitting(h, w, ppm, seed+17); p1, p2 = own(p1), own(p2); sh_ = own(N(h, w, ppm*.12, seed+24, 5, .6, ax=2.2, ay=.5)); veil = own(ss(.5, 1.9, N(h, w, ppm*.45, seed+25, 6, .6)))
    ang = perblock(bid, k, seed+18)*.9+.5; Y, X = np.mgrid[0:h, 0:w].astype(F)/ppm
    tool = np.sin((X*np.cos(ang)+Y*np.sin(ang))*2*np.pi/.021+N(h, w, ppm*.12, seed+19, 4)*1.7)*ss(-.3, 1.0, N(h, w, ppm*.5, seed+22, 3)); tool = np.where(tool > 0, tool, tool*.4)
    H = .0045*t+.0035*perblock(bid, k, seed+23)*(lu-.5)*2+.0018*big+.0014*mid+.0005*fine+.0009*bed+.00045*tool-dep-.0035*arr-.012*joint-.0035*p1-.007*p2
    cr = cracks(h, w, int(Wm*Hm*.10), ppm*.5, seed+30, 1); H -= .003*cr
    a = a*(1+.035*sh_)[..., None]; a = mix(a, hx('#8f8674'), .30*veil); a = a*(1+.10*fresh*(.6+.4*fine)-.32*p1-.5*p2-.35*cr+.03*tool)[..., None]; a = mix(a, hx('#e3d9c2'), .4*fresh); a = mix(a, hx('#5a4d3b'), .78*joint); a = mix(a, hx('#75664e'), .34*(1-ss(0, .035, d))*ss(-.4, 1.2, N(h, w, ppm*.16, seed+26, 5)))
    y = np.linspace(Hm, 0, h, dtype=F)[:, None]                               # metres above floor
    if joints:
        a = mix(a, hx('#7d6e57'), .35*dirt*drips(h, w, int(Wm*6), seed+40, .1, .5)); a = mix(a, hx('#efe8d8'), .22*drips(h, w, int(Wm*3), seed+44, .05, .3))
        lowd = np.exp(-y/.22)*(.6+.35*N(h, w, ppm*.3, seed+41, 5)); a = mix(a, hx('#6f5f46'), np.clip(.9*lowd*dirt, 0, .6)); top = ss(.3, 1.5, N(h, w, ppm*.8, seed+43, 5, ax=.6, ay=2.)); a = mix(a, a*hx('#b0a698'), .5*top*dirt)
    for cx, cz, sz in axes:                                                  # incised double axes, V-cut
        cx, cy, s_ = cx*ppm, h-cz*ppm, sz*ppm; bb = bid == bid[int(cy), int(cx) % w]; yy_, xx_ = np.where(bb); cy = .5*(yy_.min()+yy_.max())-.2*s_; s_ = min(s_, .30*np.ptp(yy_)); cx = np.clip(cx, xx_.min()+1.6*s_, max(xx_.min()+1.6*s_, xx_.max()-1.6*s_)); an = rng.normal(0, .05); m = np.zeros((h, w), np.uint8); R = np.array([[np.cos(an), -np.sin(an)], [np.sin(an), np.cos(an)]])
        for sg in (-1, 1):
            q = np.linspace(-1, 1, 9); P = np.concatenate([[[0, -.13]], [[sg*1, -.60]], np.stack([sg*(1+.14*(1-q**2)), q*.60], 1)[1:-1], [[sg*1, .60]], [[0, .13]]])*s_@R.T+[cx, cy]; cv2.polylines(m, [np.round(P*8).astype(np.int32)], False, 255, max(2, int(ppm*.008)), cv2.LINE_AA, 3)
        for sg in (-.045, .045): P = np.array([[sg, -.95], [sg, 1.7]])*s_@R.T+[cx, cy]; cv2.polylines(m, [np.round(P*8).astype(np.int32)], False, 255, max(1, int(ppm*.006)), cv2.LINE_AA, 3)
        g = cv2.GaussianBlur(m.astype(F)/255, (0, 0), ppm*.0026)*(1+.15*fine); H -= .0085*g; a = a*(1-.30*g)[..., None]
    save(name, a, .88+.05*mid+.03*fine, H, (Wm, Hm))
def gypsum_col(h, w, ppm, seed, bid=None, k=0):
    """white to pale grey alabaster gypsum: soft clouds, thin grey veins, crystal glints. every block (bid) shows its own piece of the bed"""
    q = N(h, w, ppm*.9, seed, 5); q2 = N(h, w, ppm*.5, seed+1, 5); wp = ppm*.13
    v = warp(np.exp(-(N(h, w, ppm*.6, seed+2, 5, .5, 1.7, .6)*9.)**2), q*wp, q2*wp); v2 = warp(np.exp(-(N(h, w, ppm*.26, seed+3, 5)*7.)**2), q2*wp, q*wp); cl = warp(N(h, w, ppm*.42, seed+4, 6, .52), q*wp*1.3, q2*wp*1.3)
    cr = N(h, w, 2.4, seed+6, 2, .7)
    a = mix(hx('#ebeae7'), hx('#cfcfce'), ss(-1.2, 1.7, cl)); a = mix(a, hx('#b2b3b6'), .50*ss(.7, 2.1, cl+.5*q2)); a = mix(a, hx('#8d8f94'), .46*v*ss(-.7, .9, q)); a = mix(a, hx('#f6f6f4'), .55*v2*ss(-.1, 1.4, q2)); a = mix(a, hx('#dccfb9'), .16*ss(.8, 2.3, N(h, w, ppm*.7, seed+5, 5)))
    a = a*(1+.035*cr)[..., None]; a = mix(a, hx('#fbf8f2'), .5*ss(2.1, 2.6, cr))
    if bid is not None:
        r = np.random.default_rng(seed+7); Y, X = np.mgrid[0:h, 0:w]; oy, ox, fl = r.integers(0, h, k+1)[bid], r.integers(0, w, k+1)[bid], r.integers(0, 2, k+1)[bid]; Y = (Y+oy) % h; X = np.where(fl, (X+ox) % w, (ox-X) % w); a, v, cl = a[Y, X], v[Y, X], cl[Y, X]
    return a, v, cl
PINK = ('#a87f72', '#94695c')
def dado(name, Wm, Hm, seed, ppm=360):
    w, h = int(Wm*ppm), int(Hm*ppm); bid, d, lu, lv, k = layout(h, w, ppm, [Hm+.5], (1.0, 1.8), seed, .0012); d = np.minimum(d, 9); a, v, cl = gypsum_col(h, w, ppm, seed+10, bid, k)
    t = perblock(bid, k, seed+1); a = a*(1+.06*t)[..., None]; a = mix(a, a*hx('#f6efe3'), ss(.2, 1, perblock(bid, k, seed+2)))
    fine = N(h, w, 2.6, seed+12, 3, .8); mid = N(h, w, ppm*.2, seed+13, 6, .55); y = np.linspace(Hm, 0, h, dtype=F)[:, None]
    dep, fresh = fract(h, w, ppm, seed+15, d, .010, .035, (1.1, 2.0)); jw = .0022+.0022*np.clip(.5+.6*N(h, w, ppm*.6, seed+16, 3), 0, 2); joint = np.maximum(1-ss(jw*.8, jw*1.2, d), ss(.003, .006, dep)*.0)
    H = .0028*t+.003*perblock(bid, k, seed+3)*(lu-.5)+.0012*N(h, w, ppm*.7, seed+14, 3)+.0003*mid+.00012*fine-.0012*(1-ss(0, .007, d))-.003*joint-dep*.6
    diss = ss(1.6, 2.6, N(h, w, ppm*.09, seed+16, 5, .6, ay=2)); H -= .0009*diss; a = a*(1+.02*mid-.05*diss)[..., None]
    pk = mix(hx(PINK[0]), hx(PINK[1]), ss(-1, 1.4, mid))*(1+.08*fine)[..., None]; a = mix(a, pk, .9*joint); a = mix(a, hx('#efece5'), .35*fresh*(1-joint))
    low = np.exp(-y/.07)*(.7+.35*mid); hand = np.exp(-((y-1.15)/.22)**2)*ss(-.2, 1.8, N(h, w, ppm*.6, seed+18, 4))
    a = mix(a, hx('#8a7a64'), np.clip(.42*low, 0, .5)); a = mix(a, a*hx('#e2d2b8'), .45*hand); a = mix(a, hx('#a8977c'), .10*ss(.5, 2, N(h, w, ppm*.7, seed+19, 5)))
    save(name, a, .40+.05*cl-.08*hand+.25*low+.12*diss+.3*joint+.04*fine, H, (Wm, Hm))
def block(name, seed, Wm=4., Hm=4., ppm=420):
    """one unjointed piece of gypsum: steps, copings, bases, benches"""
    w, h = int(Wm*ppm), int(Hm*ppm); a, v, cl = gypsum_col(h, w, ppm, seed); fine, mid = N(h, w, 2.6, seed+12, 3, .8), N(h, w, ppm*.2, seed+13, 6, .55); p1, p2 = pitting(h, w, ppm, seed+3, .8)
    a = mix(a*(1+.03*mid)[..., None], a*hx('#e9dcc6'), ss(-.5, 1.6, N(h, w, ppm*.8, seed+14, 5))); a = a*(1-.25*p1-.3*p2)[..., None]; a = mix(a, hx('#8d7f69'), .16*ss(.3, 2, N(h, w, ppm*.4, seed+15, 6)))
    save(name, a, .48+.05*cl+.05*fine+.2*p1, .0014*mid+.00022*fine-.0016*p1-.003*p2+.001*N(h, w, ppm*.7, seed+16, 3), (Wm, Hm))
def spiral_band(w, hpx, seed, ppm):
    """running double-arm spirals with rosettes; returns rgb + 'paint thickness' map. drawn 2x"""
    S = 2; W, H = w*S, hpx*S; rng = np.random.default_rng(seed); img = np.ones((H, W, 3), F)*hx('#d8c9a4')
    def rows(y0, y1, c): 
        e = np.zeros((H, W), np.uint8); xs = np.arange(0, W+40, 40); j = lambda y: y*H+np.cumsum(rng.normal(0, .5, len(xs)))*.6+rng.normal(0, 1., len(xs))
        P = np.concatenate([np.stack([xs, j(y0)], 1), np.stack([xs, j(y1)], 1)[::-1]]); cv2.fillPoly(e, [np.round(P*8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        img[:] = mix(img, hx(c), e.astype(F)/255)
    rows(.0, .055, '#2b2724'); rows(.055, .105, '#e0d4b4'); rows(.105, .165, '#3f6078'); rows(.835, .895, '#3f6078'); rows(.895, .945, '#e0d4b4'); rows(.945, 1., '#2b2724')
    rows(.165, .835, '#b99c62')
    n = max(1, int(round(w/ppm/.40))); P = W/n; R = H*.27; cy = H*.5
    lay = {c: np.zeros((H, W), np.uint8) for c in ('b', 'd', 'w', 'r')}
    def line(c, pts, t): cv2.polylines(lay[c], [np.round(np.array(pts)*8).astype(np.int32)], False, 255, int(t), cv2.LINE_AA, 3)
    def arm(cx, cyy, sgn, jr):
        th = np.linspace(0, 2.6*2*np.pi*.62, 70); r = R*(.24+.76*(th/th[-1])**.95)*jr; ang = -np.pi/2*sgn-(th[-1]-th)
        return np.stack([cx+r*np.cos(ang), cyy-r*np.sin(ang)], 1)
    cs = [((i+.5)*P+rng.normal(0, 3), cy+rng.normal(0, 2.5), rng.normal(1, .025)) for i in range(-1, n+1)]
    for i, (cx, cyy, j) in enumerate(cs):
        A = arm(cx, cyy, 1, j); B = arm(cx, cyy, -1, j); segs = [A, B]
        if i+1 < len(cs):
            c2 = cs[i+1]; p0, p1 = A[-1], arm(c2[0], c2[1], -1, c2[2])[-1]; t = np.linspace(0, 1, 24)[:, None]; m = np.array([P*1.0, 0])
            segs.append((2*t**3-3*t**2+1)*p0+(t**3-2*t**2+t)*m+(-2*t**3+3*t**2)*p1+(t**3-t**2)*m)
        for s in segs: line('d', s, H*.066); line('b', s, H*.044)
        cv2.circle(lay['r'], (int(cx), int(cyy)), int(R*.2), 255, -1, cv2.LINE_AA)
        for k in range(10):                                                  # rosette petals between spirals, top and bottom
            for (rx, ry) in ((cx+P/2, cyy-H*.215), (cx+P/2, cyy+H*.215)):
                a_ = k*2*np.pi/10+.2; q = (int(rx+np.cos(a_)*H*.05), int(ry+np.sin(a_)*H*.05))
                cv2.ellipse(lay['w'], q, (int(H*.026), int(H*.013)), np.degrees(a_), 0, 360, 255, -1, cv2.LINE_AA)
        for (rx, ry) in ((cx+P/2, cyy-H*.215), (cx+P/2, cyy+H*.215)): cv2.circle(lay['r'], (int(rx), int(ry)), int(H*.02), 255, -1, cv2.LINE_AA)
    q1, q2 = N(H, W, 60, seed+1, 4)*1.6, N(H, W, 60, seed+2, 4)*1.6
    for c, col in (('d', '#2e2925'), ('b', '#4d6a78'), ('w', '#ebe0c4'), ('r', '#8a3322')):
        m = warp(lay[c].astype(F)/255, q1, q2)*(np.clip(.93+.1*N(H, W, 26, seed+5, 4), 0, 1)); img = mix(img, hx(col), m)
    return cv2.resize(img, (w, hpx), interpolation=cv2.INTER_AREA)
def painted(name, Wm, Hm, seed, ppm=360, band=.42, soot=()):
    """wall above the timber line: image bottom = z 2.22. painted band, white/grey border, dark red field, cream top. Kept up: a few chips, soft fading, no big losses"""
    w, h = int(Wm*ppm), int(Hm*ppm); fine = N(h, w, 5, seed+1, 3, .8); mid = N(h, w, ppm*.18, seed+2, 6, .55); big = N(h, w, ppm*1.1, seed+3, 4)
    y = np.linspace(Hm, 0, h, dtype=F)[:, None]+.003*N(h, w, 120, seed+4, 4); lime = mix(hx('#ded5c1'), hx('#c9bb9f'), ss(-1.5, 1.5, big+.4*mid))
    red = mix(hx('#7a3525'), hx('#66291d'), ss(-1.3, 1.5, mid+.6*big)); brush = N(h, w, 10, seed+5, 4, .6, ax=14, ay=.7); red = red*(1+.09*brush+.035*fine)[..., None]; red = mix(red, hx('#93553d'), .35*ss(.2, 2, N(h, w, ppm*.5, seed+6, 5)))
    a = red.copy(); bpx = int(band*ppm); a[h-bpx:] = spiral_band(w, bpx, seed+7, ppm)*(1+.07*brush[h-bpx:]+.05*mid[h-bpx:]+.035*fine[h-bpx:])[..., None]
    def stripe(y0, y1, c, al=.93):
        nonlocal a; m = ss(y0-.002, y0+.002, y)*(1-ss(y1-.002, y1+.002, y))*al*np.clip(.95+.09*brush, 0, 1.05); a = mix(a, hx(c)*(1+.05*mid)[..., None], np.clip(m, 0, 1))
    stripe(band, band+.045, '#d9caa2'); stripe(band+.045, band+.06, '#33302c'); T = Hm-.34; stripe(T-.03, T-.012, '#8c8a83'); stripe(T, T+.05, '#d9caa2'); stripe(T+.05, 9, '#cfc2a6', 1)
    a = mix(a, lime, .10+.12*ss(-1, 2, big+.5*mid)); fl = N(h, w, ppm*.10, seed+8, 6, .62)+.35*N(h, w, ppm*1.3, seed+9, 3); lossm = ss(2.75, 2.82, fl); worn = ss(1.4, 2.6, fl+.3*fine)
    a = mix(a, lime, .22*worn); a = mix(a, lime*(1+.05*mid)[..., None], lossm); hair = cracks(h, w, int(Wm*5), ppm*.4, seed+31, 1, .6); a = a*(1-.16*hair)[..., None]
    a = mix(a, hx('#6d563c'), .10*drips(h, w, int(Wm*4), seed+40, .1, .5, y0=0))
    for sx in soot:
        X = np.linspace(0, Wm, w, dtype=F)[None]; s_ = np.exp(-((X-sx+.05*big)/(.18+.12*y))**2)*(.7+.25*mid); a = mix(a, hx('#3a2c22'), np.clip(.30*s_, 0, .5))
    H = .005*N(h, w, ppm*.8, seed+50, 3)+.0012*N(h, w, ppm*.25, seed+51, 4, .5, ax=2.5)+.0005*mid+.0002*fine+.0002*brush-.0012*lossm-.0004*hair
    save(name, a, .80+.04*mid+.08*lossm+.04*fine, H, (Wm, Hm))
def slabs(name, Wm, Hm, seed, ppm=300, path=None, size=(.6, 1.2), dirt=.45, stain=0.):
    """pale gypsum floor slabs, thin dull pink plaster in the joints; path(X,Y)->0..1 polish from feet"""
    w, h = int(Wm*ppm), int(Hm*ppm); rng = np.random.default_rng(seed); rows = []
    while sum(rows) < Hm: rows.append(rng.uniform(*size))
    bid, d, lu, lv, k = layout(h, w, ppm, rows, size, seed, .004, 0, .006); t, t2 = perblock(bid, k, seed+1), perblock(bid, k, seed+2)
    a, v, cl = gypsum_col(h, w, ppm, seed+10, bid, k); a = a*(1+.10*t)[..., None]; a = mix(a, a*hx('#efe0c6'), .7*ss(-.1, 1, t2)); a = mix(a, a*hx('#c4c2bd'), .7*ss(.35, .9, -t2))
    Y, X = np.mgrid[0:h, 0:w].astype(F)/ppm; p = path(X, Y) if path else np.zeros((h, w), F); p = np.clip(p*(1+.25*N(h, w, ppm*.5, seed+3, 5)), 0, 1)
    fine, mid, big = N(h, w, 2.6, seed+12, 3, .8), N(h, w, ppm*.2, seed+13, 6, .55), N(h, w, ppm*1.4, seed+14, 4); dep, fresh = fract(h, w, ppm, seed+16, d, .016, .05, (.9, 1.7))
    jw = .0035+.0045*np.clip(.5+.5*N(h, w, ppm*.7, seed+15, 3), 0, 2); joint = 1-ss(jw*.8, jw*1.15, d-.6*np.clip(dep-.004, 0, .02)); round_ = 1-ss(0, .014, d-jw)
    H = .0028*t+.004*perblock(bid, k, seed+4)*(lu-.5)+.0035*perblock(bid, k, seed+5)*(lv-.5)-.0018*round_-dep*.55+.0007*mid+.0002*fine+.0014*big-.004*p*(1-ss(0, .12, .12-d))
    H = mix(H[..., None], (.0004*fine-.0025-.0012*ss(0, 1.5, mid))[..., None], joint)[..., 0]
    pk = mix(hx(PINK[0]), hx(PINK[1]), ss(-1, 1.5, mid))*(1+.09*fine)[..., None]; pk = mix(pk, hx('#5b4e3e'), .92*ss(-1.1, .5, N(h, w, ppm*.4, seed+17, 5)+.6*p))
    cr = cracks(h, w, int(Wm*Hm*.14), ppm*.7, seed+30, 1, .5)*(1-joint)*(perblock(bid, k, seed+6) > .1); H -= .002*cr; p1, p2 = pitting(h, w, ppm, seed+18, .7); H -= .0015*p1+.0025*p2
    a = a*(1+.03*mid+.03*fine-.2*p1-.25*p2-.4*cr)[..., None]; a = mix(a, hx('#ece8df'), .3*fresh*(1-joint)); a = mix(a, pk, joint)
    dt = ss(-.3, 2., N(h, w, ppm*.8, seed+19, 6)+.6*(1-p)); a = mix(a, hx('#8d7c63'), dirt*.6*dt*(1-.75*p)); feather = (1-ss(0, .055, d+.02*N(h, w, ppm*.07, seed+23, 5, .6)))*ss(-.8, 1., N(h, w, ppm*.45, seed+24, 5)); a = mix(a, hx('#5f5240'), np.clip(1.15*dirt*(.5*round_+.6*feather), 0, .75)*(1-joint)*(1-.35*p)); speck = ss(1.75, 2.2, N(h, w, 4, seed+25, 2, .6)+.35*N(h, w, ppm*.3, seed+26, 4)); a = mix(a, hx('#54483a'), .5*speck*(1-.5*p))
    if stain: st = ss(1.0, 1.35, N(h, w, ppm*.35, seed+20, 5))*.6+ss(1.5, 1.8, N(h, w, ppm*.2, seed+21, 5))*.5; a = mix(a, hx('#4e3b28'), np.clip(stain*st, 0, .8))
    a = mix(a, a*hx('#ecdfc8'), .5*p); dust = ss(.2, 2, N(h, w, ppm*.3, seed+22, 6))*(1-p); a = mix(a, hx('#c3b394'), dirt*.5*dust)
    save(name, a, .50+.05*cl+.2*dirt*dt*(1-p)-.17*p+.3*joint+.2*dust*dirt*2+.05*fine+.1*p1, H, (Wm, Hm))
def shaft(name, seed, circ=1.75, Hm=2.95, ppm=900):
    """whole-trunk column shaft: smoothly dressed cypress with faint long adze flats, thin white ground, red paint in good repair"""
    w, h = int(circ*ppm), int(Hm*ppm); K = ppm/520; y = np.linspace(Hm, 0, h, dtype=F)[:, None]; th = np.linspace(0, 2*np.pi, w, endpoint=False, dtype=F)[None]
    q = N(h, w, 300*K, seed+1, 4, ay=4); grain = warp(N(h, w, 11*K, seed+2, 4, .6, ay=46), q*14*K, q*0); fine, mid, big = N(h, w, 5, seed+4, 3, .8), N(h, w, 80*K, seed+5, 6, .6), N(h, w, 420*K, seed+6, 4)
    ad = np.zeros((h, w), F)+1.; rng = np.random.default_rng(seed+20)                                                          # adze flats: overlapping shallow troughs, long side up the trunk
    for _ in range(620):
        x, y0 = rng.integers(0, w), rng.integers(0, h); rx, ry = int(rng.uniform(.016, .034)*ppm), int(rng.uniform(.06, .16)*ppm); a0, a1 = max(0, y0-ry), min(h, y0+ry); xs = np.arange(x-rx, x+rx) % w
        yy, xx = np.mgrid[a0:a1, -rx:rx].astype(F); e = 1-np.clip(1-(xx/rx)**2-((yy-y0)/ry)**2, 0, 1); sub = ad[a0:a1][:, xs]; ad[np.ix_(np.arange(a0, a1), xs)] = np.minimum(sub, e+rng.uniform(0, .25))
    ad = cv2.GaussianBlur(ad, (0, 0), 1.3*K)
    wood_ = mix(hx('#7d6a51'), hx('#9c8769'), ss(-1.5, 1.5, grain)); red = mix(hx('#7c2d1e'), hx('#64231a'), ss(-1.5, 1.6, big+.5*mid)); stroke = N(h, w, 7*K, seed+8, 4, .65, ax=1, ay=22)
    fade = ss(-.2, 1.7, np.cos(th-.7)+.35*(y-1.4)+.45*N(h, w, 260*K, seed+7, 6)); red = mix(red, hx('#a4583f'), .52*fade); red = red*(1+.05*fine+.05*grain+.075*stroke+.05*(ad-.6))[..., None]
    ck = cracks(h, w, 7, h*.16, seed+9, 1, .1, np.pi/2, .03); ck = np.maximum(ck, .6*cracks(h, w, 26, h*.05, seed+10, 1, 0, np.pi/2, .05)); ck = ck*np.clip(.55+.6*N(h, w, 60*K, seed+22, 3, ay=3), 0, 1)
    hand = np.exp(-((y-1.12)/.30)**2)*ss(-1., 1.2, .8*np.cos(th-3.)+.6*N(h, w, 200*K, seed+13, 4)); low = np.exp(-y/.05); foot = np.exp(-y/.16)
    fl = N(h, w, 34*K, seed+11, 6, .66, ay=1.5)+.9*low+.35*foot+.45*N(h, w, 500*K, seed+12, 3)-.2*hand+.35*(ad-.7); chip = ss(2.42, 2.47, fl); bare = ss(2.72, 2.76, fl+.05*fine); rub = ss(1.0, 2.4, fl+.5*stroke+.5*hand)
    a = mix(red, mix(red, hx('#c3ad8d'), .5), .30*rub); a = mix(a, hx('#d6c9b0')*(1+.05*fine)[..., None], chip*np.clip(.75+.3*mid, 0, 1)); a = mix(a, wood_*(1+.05*fine)[..., None], bare)
    crz = cracks(h, w, 260, 60*K, seed+14, 1, .9); a = a*(1-.10*crz*(1-bare)*ss(0, 1, mid))[..., None]; a = mix(a, hx('#2a1712'), .62*ck)
    a = mix(a, a*hx('#8a6a58'), np.clip(.62*hand*(.75+.3*mid), 0, .8)); a = mix(a, hx('#9a8870'), np.clip(.45*np.exp(-y/.07)*(.7+.5*mid), 0, .6)); a = mix(a, hx('#c9ab8c'), .07*ss(0, 2, mid))
    lift = cv2.GaussianBlur(chip, (0, 0), 3*K)*(1-chip); H = .0009*big+.0011*ad+.00022*grain+.00010*fine+.00010*stroke-.0007*chip-.0005*bare+.0005*lift-.0010*ck-.00008*crz
    soft = cv2.GaussianBlur(a, (0, 0), sigmaX=26*K, sigmaY=2*K); keep = cv2.GaussianBlur(np.clip(chip+bare+.8*ck, 0, 1), (0, 0), 1.5*K)[..., None]; a = a*keep+(1-keep)*(.40*a+.60*soft)*(1+.03*fine)[..., None]; H = H-.0008*ad+.0004*cv2.GaussianBlur(ad, (0, 0), 9*K)       # dressed smooth: no furrows that read as planks
    save(name, a, .66-.20*np.clip(hand, 0, 1)+.10*chip+.12*bare+.04*mid+.12*foot+.05*fine, H, (circ, Hm))
def capital(name, seed):
    h, w = 768, 2304; fine, mid = N(h, w, 5, seed, 3, .8), N(h, w, 120, seed+1, 6, .6); g = N(h, w, 12, seed+3, 4, .6, ax=12)
    a = mix(hx('#262321'), hx('#3b3631'), ss(-1, 1.6, mid+.5*g)); a = a*(1+.10*fine+.05*g)[..., None]; fl = N(h, w, 60, seed+2, 6, .62); a = mix(a, hx('#5e5348'), .35*ss(.9, 2.2, fl)); ch = ss(2.6, 2.68, fl); a = mix(a, hx('#a39378')*(1+.1*fine)[..., None], ch); a = mix(a, hx('#8b7d68'), .20*ss(0, 2, mid))
    save(name, a, .78+.06*mid+.05*fine, .0009*mid+.0002*fine-.0007*ch+.0004*g, (2.5, .6))
def wood(name, seed, c=('#4a3828', '#6e573e', '#2c2119'), Wm=1.2, Hm=4.0, ppm=420, adze=1.):
    w, h = int(Wm*ppm), int(Hm*ppm); q = N(h, w, 260, seed, 4, ay=4); X = np.linspace(0, Wm, w, dtype=F)[None]
    ring = np.sin((X*70+q*1.6+.35*N(h, w, 90, seed+1, 4, ay=10))*2.2); grain = warp(N(h, w, 9, seed+2, 4, .6, ay=50), q*12, q*0); fine = N(h, w, 5, seed+3, 3, .7); mid = N(h, w, 90, seed+4, 6, .6, ay=2)
    a = mix(hx(c[0]), hx(c[1]), ss(-1.6, 1.6, .5*ring+grain*.7+.5*mid)); a = mix(a, hx(c[2]), .5*ss(.7, 2, -grain)); a = a*(1+.05*fine)[..., None]
    ad = np.zeros((h, w), F); rng = np.random.default_rng(seed+5)                                                            # adze scallops
    for _ in range(int(Wm*Hm*80)):
        x, y = rng.integers(0, w), rng.integers(0, h); rx, ry = int(rng.uniform(16, 34)), int(rng.uniform(34, 80)); x0, x1, y0, y1 = max(0, x-rx), min(w, x+rx), max(0, y-ry), min(h, y+ry)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(F); e = np.clip(1-((xx-x)/rx)**2-((yy-y)/ry)**2, 0, 1); ad[y0:y1, x0:x1] = np.maximum(ad[y0:y1, x0:x1], e*(1-.6*(yy-y0)/(y1-y0)))
    ck = cracks(h, w, 16, h*.35, seed+6, 2, .15, np.pi/2, .03); ck = np.maximum(ck, .6*cracks(h, w, 40, h*.06, seed+7, 1, 0, np.pi/2, .05)); ck = cv2.GaussianBlur(ck, (0, 0), 1.)
    a = mix(a, hx('#120d09'), .85*np.clip(ck*1.3, 0, 1)); a = mix(a, hx('#9b8765'), .22*ss(.2, 2, N(h, w, 200, seed+8, 5)))
    for _ in range(7):
        x, y = rng.uniform(.1, .9)*w, rng.uniform(0, 1)*h; yy, xx = np.mgrid[0:h, 0:w].astype(F); r = np.hypot((xx-x), (yy-y)*.6)/rng.uniform(9, 20); k = np.exp(-r**2); a = mix(a, hx('#21170f'), .75*k)
    save(name, a, .72+.07*mid+.05*fine-.06*ss(0, 1, ad), .0035*ad*adze+.0009*grain+.0002*fine+.002*mid-.007*ck, (Wm, Hm))
def plaster(name, seed, c=('#cbbb99', '#b09a74'), Wm=4., Hm=4., ppm=300, straw=0., loss=1.7, under='#8a7350', soil=.6):
    w, h = int(Wm*ppm), int(Hm*ppm); fine, mid, big = N(h, w, 2.6, seed, 4, .7), N(h, w, 70, seed+1, 6, .6), N(h, w, 420, seed+2, 4); y = np.linspace(Hm, 0, h, dtype=F)[:, None]
    a = mix(hx(c[0]), hx(c[1]), ss(-1.6, 1.6, big+.5*mid)); a = a*(1+.05*mid+.04*fine)[..., None]
    trowel = N(h, w, 90, seed+3, 5, .55, ax=3); fl = N(h, w, 160, seed+4, 7, .62)+.4*N(h, w, 700, seed+5, 3); ls = ss(loss, loss+.1, fl)
    cr = cracks(h, w, int(Wm*Hm*1.1), ppm*.8, seed+6, 1, .6); a = a*(1-.5*cr)[..., None]; a = mix(a, hx(under)*(1+.12*fine+.1*mid)[..., None], ls)
    a = mix(a, hx('#5b4932'), soil*.6*ss(.2, 2, N(h, w, 300, seed+7, 6))); a = mix(a, hx('#57452f'), soil*.4*drips(h, w, int(Wm*6), seed+8, .1, .5))
    H = .005*big+.0022*trowel+.0012*mid+.0003*fine-.006*ls-.0018*cr
    if straw:
        rng = np.random.default_rng(seed+9); m = np.zeros((h, w), np.uint8)
        for _ in range(int(Wm*Hm*260*straw)):
            x, y_, t, L = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0, 6.3), rng.uniform(5, 16); cv2.line(m, (int(x*8), int(y_*8)), (int((x+L*np.cos(t))*8), int((y_+L*np.sin(t))*8)), int(rng.integers(90, 255)), 1, cv2.LINE_AA, 3)
        m = m.astype(F)/255; a = mix(a, hx('#d2b983'), .55*m); H += .0007*m
    save(name, a, .88+.04*mid, H, (Wm, Hm))
def rubble(name, seed, Wm=6., Hm=3., ppm=300):
    """small stones in mud mortar, partly plastered over"""
    from scipy.spatial import cKDTree
    s = 2; w, h = int(Wm*ppm), int(Hm*ppm); ww, hh = w//s, h//s; rng = np.random.default_rng(seed); pts = []
    rowh = .15; r = 0
    while r*rowh < Hm+.2:
        x = rng.uniform(0, .2)
        while x < Wm+.2: pts.append((x, r*rowh+rng.normal(0, .025))); x += rng.uniform(.14, .36)
        r += 1
    P = np.array(pts); Y, X = np.mgrid[0:hh, 0:ww].astype(F)*s/ppm; q = N(hh, ww, 50, seed+1, 4)*.012; q2 = N(hh, ww, 50, seed+2, 4)*.012
    dd, ii = cKDTree(P*[.62, 1]).query(np.stack([(X+q)*.62, Y+q2], -1).reshape(-1, 2), k=2); e = (dd[:, 1]-dd[:, 0]).reshape(hh, ww).astype(F); ii = ii[:, 0].reshape(hh, ww)
    e, idx = cv2.resize(e, (w, h)), cv2.resize(ii.astype(F), (w, h), interpolation=cv2.INTER_NEAREST).astype(int)
    fine, mid, big = N(h, w, 2.6, seed+3, 3, .8), N(h, w, 60, seed+4, 6, .6), N(h, w, 400, seed+5, 4); t = rng.uniform(-1, 1, len(P)).astype(F)[idx]; t2 = rng.uniform(-1, 1, len(P)).astype(F)[idx]
    st = ss(.012, .05, e+.006*mid); a = mix(hx('#a08c6c'), hx('#7a6a55'), ss(-1, 1, t)); a = mix(a, hx('#8a6a4a'), .5*ss(.4, 1, t2)); a = a*(1+.1*mid+.07*fine)[..., None]; mud = mix(hx('#6d583d'), hx('#836b4b'), ss(-1, 1, mid))*(1+.08*fine)[..., None]
    a = mix(mud, a, st); H = .028*np.sqrt(np.clip(ss(.0, .09, e), 0, 1))+.008*t+.003*mid+.0007*fine
    fl = N(h, w, 210, seed+6, 7, .6)+.5*N(h, w, 700, seed+7, 3); cov = 1-ss(1.75, 1.84, fl); pl = mix(hx('#b7a27c'), hx('#9a8159'), ss(-1.5, 1.5, big+.6*mid))*(1+.05*fine)[..., None]; cr = cracks(h, w, 14, 260, seed+8, 1, .6); pl = pl*(1-.35*cr)[..., None]; sw = np.zeros((h, w), np.uint8); cen = rng.uniform([0, 0], [w, h], (5200, 2)); an = rng.uniform(0, np.pi, 5200); ln_ = rng.uniform(3, 13, 5200)
    for (cx, cy), an_, l_ in zip(cen, an, ln_): cv2.line(sw, (int(cx-l_*np.cos(an_)), int(cy-l_*np.sin(an_))), (int(cx+l_*np.cos(an_)), int(cy+l_*np.sin(an_))), int(rng.uniform(90, 255)), 1, cv2.LINE_AA)
    sw = sw.astype(F)/255; patch = ss(-.05, .12, N(h, w, 420, seed+21, 6)); pl = mix(pl, pl*hx('#d9cfbf'), .5*patch); pl = mix(pl, hx('#cbb88f'), .55*sw); scuff = ss(1.5, 1.9, N(h, w, 46, seed+22, 6, .65)+.4*N(h, w, 380, seed+23, 3)); pl = mix(pl, hx('#7d6747'), .55*scuff)
    a = mix(a, pl, cov); H = H*(1-cov)+cov*(.043+.004*big+.002*mid+.0004*fine-.002*cr+.0008*sw-.0022*scuff+.0012*patch); y = np.linspace(Hm, 0, h, dtype=F)[:, None]
    a = mix(a, hx('#4d3e2a'), np.clip(.6*np.exp(-y/.3)*(1+.4*mid), 0, .8)); a = mix(a, hx('#6a563c'), .3*drips(h, w, 24, seed+9, .1, .6)); a = mix(a, hx('#55452f'), .22*ss(.3, 2, N(h, w, 340, seed+10, 5)))
    save(name, a, .9+.03*mid, H, (Wm, Hm))
def clay(name, seed, c=('#9c5a3a', '#b57a52', '#7a4630')):
    """coil-built coarse ware: hand-smoothed, gritty, no wheel ridges"""
    h, w = 1800, 2600; fine, mid, big = N(h, w, 5, seed, 3, .8), N(h, w, 90, seed+1, 6, .6), N(h, w, 600, seed+2, 4); wipe = N(h, w, 16, seed+3, 5, .6, ax=16, ay=.8)*ss(-1, 1, N(h, w, 260, seed+12, 4))
    a = mix(hx(c[0]), hx(c[1]), ss(-1.5, 1.5, big+.5*mid)); a = mix(a, hx(c[2]), .45*ss(.4, 1.9, N(h, w, 420, seed+4, 5))); a = mix(a, hx('#4a382d'), .42*ss(1.3, 2.6, N(h, w, 620, seed+5, 4)))    # fire clouds
    a = a*(1+.05*mid+.06*fine+.035*wipe)[..., None]; g1 = N(h, w, 2.6, seed+6, 2, .7); grit = ss(2.2, 2.7, g1); dk = ss(2.2, 2.7, -g1); a = mix(a, hx('#dccbad'), .55*grit); a = mix(a, hx('#4a3428'), .5*dk); a = mix(a, hx('#cdb795'), .30*ss(.2, 2.1, N(h, w, 200, seed+7, 6)))    # lime bloom / dust
    dr = drips(h, w, 5, seed+8, .25, .7, y0=int(h*.12), wmax=70); a = mix(a, hx('#4a3225'), .5*dr); y = np.linspace(1, 0, h, dtype=F)[:, None]; a = mix(a, hx('#8d7a5c'), np.clip(.6*np.exp(-y/.06)*(1+.4*mid), 0, .7))
    chip = ss(2.75, 2.85, N(h, w, 50, seed+10, 5, .6)); a = mix(a, hx('#c08a62'), .7*chip); vo = ss(2.3, 2.6, N(h, w, 9, seed+13, 2, .6))
    save(name, a, .86-.14*dr+.04*mid+.03*fine, .0010*mid+.0004*wipe+.00022*fine+.0005*grit-.0012*chip-.0007*vo+.0024*big, (2.5, 1.5))
def jarpaint(name, seed, S=2):
    """painted storage jar, dark on buff: bands, a running wave, tall papyrus sprays. v 0 = foot, 1 = lip"""
    h, w = 1500, 2600; m = np.zeros((h*S//2, w*S//2), np.uint8); H_, W_ = m.shape; rng = np.random.default_rng(seed); Y = lambda v: (1-v)*H_
    ln = lambda P, t: cv2.polylines(m, [np.round(np.asarray(P)*8).astype(np.int32)], False, 255, max(1, int(t)), cv2.LINE_AA, 3)
    xs = np.arange(0, W_+30, 30)
    for v, t in ((.03, 60), (.085, 10), (.11, 10), (.135, 10), (.225, 16), (.80, 16), (.825, 8), (.945, 9), (.985, 34)): ln(np.stack([xs, Y(v)+np.cumsum(rng.normal(0, .5, len(xs)))*.5+rng.normal(0, .8, len(xs))], 1), t*rng.uniform(.9, 1.1))
    n = 26
    for i in range(n):                                                                       # shoulder: wave hooks
        cx, cy = (i+.5)*W_/n, Y(.885); t = np.linspace(0, 1, 26); r = 30*(1-.72*t); an = np.pi+t*4.6; ln(np.stack([cx+r*np.cos(an)+rng.normal(0, 1), cy+r*np.sin(an)], 1), 7); ln([(cx-30, cy), (cx-W_/n+rng.normal(8, 2), cy+27)], 7)
    n = 9
    for i in range(n):                                                                       # belly: papyrus stems with fan heads and curling leaves
        cx = (i+.5)*W_/n+rng.normal(0, 7); tall = i % 2 == 0; y0, y1 = Y(.235), Y(.70 if tall else .56); lean = rng.normal(0, 18); t = np.linspace(0, 1, 30); X = cx+lean*np.sin(t*2.4); ln(np.stack([X, y0+(y1-y0)*t], 1), 9)
        hx_, hy = X[-1], y1; R = 62 if tall else 46
        for a_ in np.linspace(-1.05, 1.05, 11): ln([(hx_+8*np.sin(a_), hy), (hx_+R*np.sin(a_), hy-R*np.cos(a_))], 4); cv2.circle(m, (int(hx_+(R+13)*np.sin(a_)), int(hy-(R+13)*np.cos(a_))), 5, 255, -1, cv2.LINE_AA)
        for sg in (-1, 1):
            cv2.ellipse(m, (int(hx_+sg*22), int(hy+4)), (22, 16), 0, 0 if sg > 0 else 180, 200 if sg > 0 else -20, 255, 7, cv2.LINE_AA)
            for f_, L_ in ((.25, 1.), (.52, .7)): t2 = np.linspace(0, 1, 22); bx, by = np.interp(f_, t, X), y0+(y1-y0)*f_; ln(np.stack([bx+sg*L_*(74*np.sin(t2*2.3)), by-L_*(96*t2-52*t2**3)], 1), 8*(1 if f_ < .4 else .8))
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(F)/255; q1, q2 = N(h, w, 60, seed+1, 4)*2., N(h, w, 60, seed+2, 4)*2.; m = warp(m, q1, q2); fine, mid, big = N(h, w, 5, seed+3, 3, .8), N(h, w, 90, seed+4, 6, .6), N(h, w, 600, seed+5, 4)
    a = mix(hx('#d3bd95'), hx('#bfa377'), ss(-1.5, 1.6, big+.4*mid))*(1+.03*fine+.03*mid)[..., None]; pn = mix(hx('#3b241a'), hx('#6b3b25'), ss(-.8, 1.7, N(h, w, 130, seed+6, 5)))*(1+.06*fine)[..., None]
    a = mix(a, pn, m*np.clip(.90+.10*N(h, w, 20, seed+7, 4), 0, 1)); wear = ss(2.3, 2.45, N(h, w, 40, seed+8, 6, .62)); a = mix(a, hx('#cdb48a'), .8*wear); a = mix(a, hx('#8c7a5e'), .10*ss(0, 2, mid))
    save(name, a, .52+.05*mid+.12*m+.2*wear, .0010*mid+.0018*big+.00015*fine-.0004*wear+.0001*m, (2.5, 1.5))
def grey_floor(name, seed, Wm=4.6, Hm=8.6, ppm=260):
    """weathered grey-buff flags of uneven size, earth and grit in the joints, damp where rain stands"""
    w, h = int(Wm*ppm), int(Hm*ppm); rng = np.random.default_rng(seed); rows = []
    while sum(rows) < Hm: rows.append(rng.uniform(.42, .82))
    bid, d, lu, lv, k = layout(h, w, ppm, rows, (.45, 1.15), seed, .012, .12, .045); own = own_piece(h, w, bid, k, seed+90); t, t2 = perblock(bid, k, seed+1), perblock(bid, k, seed+2)
    fine, mid, big = N(h, w, 2.4, seed, 3, .8), own(N(h, w, ppm*.22, seed+8, 6, .62)), N(h, w, 420, seed+9, 4); p1, p2 = pitting(h, w, ppm, seed+10, 1.); p1, p2 = own(p1), own(p2); dep, fresh = fract(h, w, ppm, seed+11, d, .02, .07, (.8, 1.6))
    a = mix(hx('#b9b2a4'), hx('#978f80'), ss(-1.2, 1.2, t)); a = mix(a, hx('#a9aaa6'), .6*ss(.2, .9, t2)); a = mix(a, hx('#b7a386'), .35*ss(.3, .9, -t2)); a = a*(1+.07*mid+.05*fine-.25*p1-.4*p2)[..., None]
    jw = .006+.007*np.clip(.5+.6*N(h, w, ppm*.5, seed+15, 4), 0, 2); joint = 1-ss(jw*.7, jw*1.25, d-.5*np.clip(dep-.004, 0, .03)); rnd = 1-ss(0, .022, d-jw); grit = ss(.9, 1.5, N(h, w, 5, seed+13, 2, .6))
    ea = mix(hx('#6a5b45'), hx('#544736'), ss(-1, 1, N(h, w, ppm*.3, seed+16, 5)))*(1+.10*fine)[..., None]; ea = mix(ea, hx('#a2947c'), .6*grit); spill = (1-ss(0, .10, d+.045*N(h, w, ppm*.12, seed+17, 5, .6)))*ss(-.5, 1.2, N(h, w, ppm*.6, seed+18, 5))
    cr = cracks(h, w, 9, 220, seed+4, 1, .6); a = a*(1-.45*cr)[..., None]; a = mix(a, hx('#776850'), .55*spill); a = mix(a, ea, joint); damp = ss(.9, 1.5, N(h, w, 460, seed+5, 6)+.35*big); a = mix(a, a*hx('#8f877c'), .7*damp); a = mix(a, hx('#a8987d'), .28*ss(.4, 1.9, N(h, w, 260, seed+7, 6)))
    H = .0035*t+.006*perblock(bid, k, seed+4)*(lu-.5)+.005*perblock(bid, k, seed+5)*(lv-.5)+.004*big+.0018*mid+.0003*fine-dep*.6-.004*rnd-.0015*p1-.003*p2-.003*cr; H = mix(H[..., None], (.0014*grit+.0006*fine-.010+.004*big)[..., None], joint)[..., 0]
    save(name, a, .84-.22*damp+.04*fine+.06*joint, H, (Wm, Hm))
def cloth(name, seed, c, stripe=None):
    n = 2048; y, x = np.mgrid[0:n, 0:n].astype(F); q = N(n, n, 200, seed, 4)*3; r_, r2 = N(n, n, 5, seed+2, 2, .6, ax=14), N(n, n, 5, seed+3, 2, .6, ay=14); wv = np.sin((x+q)*np.pi/3.5)*np.sin((y+q)*np.pi/3.5); mid = N(n, n, 160, seed+1, 5); a = np.ones((n, n, 1), F)*hx(c)*(1+.10*wv+.05*mid+.05*r_+.05*r2)[..., None]
    if stripe:
        for i, (p0, p1, cc) in enumerate(stripe): m = ss(p0*n-2, p0*n+2, y+q)*(1-ss(p1*n-2, p1*n+2, y+q)); a = mix(a, hx(cc)*(1+.10*wv+.06*r_)[..., None], m*.88)
    save(name, a, .94+0*mid, .0005*wv+.0003*(r_+r2)+.0008*mid, (1., 1.))
def hallpath(X, Y):   # polish runs from the doors (x=5.5..) between the columns to the well, image X = metres from the well edge
    d = np.minimum(np.abs(Y-4.1-.25*np.sin(X*.9)), np.abs(Y-4.1-(X-1)*.55)); return np.exp(-(d/.75)**2)
JOBS = {
 'wellW': lambda: limestone('wellW', 8.4, 8.4, 11, 280, [(1.25, 1.75, .085), (3.55, 1.35, .10), (5.2, 2.45, .085), (6.55, 1.55, .09), (7.35, 2.7, .08)]), 'wellN': lambda: limestone('wellN', 4.5, 8.4, 41, 340, [(3.15, 1.62, .085), (2.55, 2.42, .075), (3.62, 2.75, .07)]),
 'wellS': lambda: limestone('wellS', 7.2, 8.4, 71, 240, [(1.1, 1.9, .09), (3.4, 2.6, .09), (5.6, 1.7, .08)]), 'lime': lambda: limestone('lime', 4., 4., 91, 420, joints=False),
 'dadoA': lambda: dado('dadoA', 5.6, 2.0, 5), 'dadoB': lambda: dado('dadoB', 7.0, 2.0, 25, 330),
 'paintA': lambda: painted('paintA', 5.6, 1.6, 9, soot=(1.55,)), 'paintB': lambda: painted('paintB', 7.0, 1.6, 29, 330),
 'floorA': lambda: slabs('floorA', 12.2, 8.2, 3, 300, hallpath), 'floorB': lambda: slabs('floorB', 13., 3.2, 33, 300, lambda X, Y: np.exp(-((Y-1.6)/.45)**2), (.5, 1.1), .8, .55),
 'step': lambda: block('step', 63),
 'shaftA': lambda: shaft('shaftA', 7), 'shaftB': lambda: shaft('shaftB', 107), 'capital': lambda: capital('capital', 8),
 'wood': lambda: wood('wood', 12), 'woodL': lambda: wood('woodL', 52, ('#6b5238', '#8d7150', '#46331f'), adze=.5),
 'cream': lambda: plaster('cream', 21, ('#d3c6aa', '#bba983'), loss=3.0, soil=.25), 'mud': lambda: plaster('mud', 22, ('#a48a62', '#8a704b'), straw=1., loss=2.8, under='#6e5838', soil=.4), 'rubble': lambda: rubble('rubble', 23, 6., 3.),
 'clayA': lambda: clay('clayA', 31, ('#a5694a', '#bd8a66', '#8a5139')), 'clayB': lambda: clay('clayB', 131, ('#b89468', '#cdb189', '#9a7550')), 'clayC': lambda: clay('clayC', 231, ('#91553d', '#a97052', '#74422f')), 'jarpaint': lambda: jarpaint('jarpaint', 77),
 'greyfloor': lambda: grey_floor('greyfloor', 51), 'clothA': lambda: cloth('clothA', 61, '#d2c5a6', [(.05, .062, '#7b3a2c'), (.075, .115, '#7b3a2c'), (.128, .14, '#3f5563')]), 'clothB': lambda: cloth('clothB', 62, '#8a3a2a', [(.4, .44, '#d2bd86'), (.5, .54, '#d2bd86')]),
}
if __name__ == '__main__':
    cv2.setNumThreads(2)
    for n in (sys.argv[1:] or JOBS):
        t = time.time(); JOBS[n](); print(n, round(time.time()-t, 1), flush=True)

"""Folded wool sheet laid over the bench edge -> tex/drape.npz (sheet, doubled) . Shaped by formula: folds run over the edge, deepen and spread towards the hem.
Local space: seat top z=0, wall at y=0, front edge y=-.45."""
import numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(12); R, YE = .028, -.455
C = np.array([-.93, -.62, -.30, .02, .30, .66, .92]); Wd = np.array([.11, .07, .14, .06, .12, .08, .07]); Am = np.array([.5, 1., .7, 1.1, .6, .95, .7]); Dr = rng.normal(0, .16, 7)
def layer(W, L0, hang, lift, seed, NU=170, NV=120, skew=0.):
    r = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, NU), np.linspace(0, 1, NV)); arc = R*np.pi/2; tot = L0+arc+hang; s = v*tot*(1+.05*skew*u)+.006*np.sin(u*9+seed)*v
    on, bend, dn = s < L0, (s >= L0) & (s < L0+arc), s >= L0+arc; y = np.where(on, YE+R+L0-s, 0.); z = np.zeros_like(s); th = np.clip((s-L0)/R, 0, np.pi/2); y = np.where(on, y, YE+R-R*np.sin(th)); z = np.where(on, 0, -R+R*np.cos(th)); z = np.where(dn, -R-(s-L0-arc), z); ny, nz = np.where(on, 0, -np.sin(th)), np.where(on, 1, np.cos(th))
    d = np.clip((s-L0*.55)/(tot-L0*.55), 0, 1); f = np.zeros_like(s)
    for c, w, a, q in zip(C, Wd, Am, Dr): c2 = c+q*(d-.5)+.05*np.sin(d*4+c*7); w2 = w*(.75+.6*d); f += a*np.exp(-np.abs((u-c2)/w2)**1.7)
    dp = .004+.030*d**1.25; off = lift+f*dp+.0025*np.sin(u*5+s*17+seed)+.0018*np.sin(u*23+s*41); x = u*W/2*(1-.07*d*np.abs(np.sin(u*2.1)))+.010*np.sin(s*7+u*3); sg = -(np.gradient(f, axis=1)/np.gradient(u, axis=1))*.0016*d; x = x+sg
    sag = np.where(on, .0, 0); return np.stack([x, y+ny*off, z+nz*off+sag], -1).reshape(-1, 3), np.stack([(u+1)/2*W*1.25, 1.12-s-.05], -1).reshape(-1, 2), NU, NV
A = layer(.60, .30, .235, .002, 1); B = layer(.585, .26, .135, .0085, 1, skew=.6)
np.savez_compressed(f'{HERE}/tex/drape.npz', V=np.stack([A[0], B[0]]).astype(np.float32), uv=np.stack([A[1], B[1]]).astype(np.float32), n=np.array(A[2:]))

"""maps.py STILL.png OUTBASE: depth and gold-front maps from STILL.exr as PNGs beside a copy of the still | maps.py sheet FOLDER: contact sheet"""
import sys, os, glob, json, shutil, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sets', 'gold')); import miniexr
if sys.argv[1] == 'sheet':
    f = sorted(x for x in glob.glob(sys.argv[2] + '/*.png') if not x.endswith(('_z.png', '_front.png'))); W, w, h = 8, 320, 180
    if f:
        im = Image.new('RGB', (W * w, h * ((len(f) + W - 1) // W)))
        for i, x in enumerate(f): im.paste(Image.open(x).convert('RGB').resize((w, h)), ((i % W) * w, i // W * h))
        im.save(sys.argv[2] + '/contact.jpg', quality=88)
else:
    p, o = sys.argv[1:3]; L = miniexr.read(p[:-4] + '.exr'); D = {k.split('.')[-1]: v for k, v in L.items()}
    if 'Depth' not in D and len(L) == 1:                       # single-part file: channels are named Layer.Pass.C
        (c, A), = L.values(); D = {}
        for i, n in enumerate(c): D.setdefault(n.split('.')[-2], ([], []))[0].append(n); D[n.split('.')[-2]][1].append(A[..., i])
        D = {k: (c_, np.stack(a, -1)) for k, (c_, a) in D.items()}
    z = D['Depth'][1][..., 0]; z = np.where(np.isfinite(z) & (z > 0), z, 1e9); near = float(np.percentile(z, .05)); Image.fromarray(np.clip(65535 * near / z, 0, 65535).astype(np.uint16)).save(o + '_z.png'); json.dump(near, open(o + '_near.txt', 'w'))
    if 'front' in D:
        c, A = D['front']; j = [next(i for i, n in enumerate(c) if n.endswith('.' + t)) for t in 'RGB']; F = A[..., j]; Image.fromarray((np.clip(np.stack([F[..., 0] / np.maximum(F[..., 2], 1e-3), F[..., 1], F[..., 2]], -1), 0, 1) * 255 + .5).astype(np.uint8)).save(o + '_front.png')
    a = np.asarray(Image.open(p).convert('RGB')); assert 1 < a.mean() < 254, 'blank picture'; shutil.copy(p, o + '.png')

"""Preview PNGs from a multilayer EXR written by scene.py (run with the bpy venv's python, OpenEXR installed).
usage: exrpreview.py IN.exr OUT_PREFIX [grade=1]
Writes OUT_PREFIX.png (the key's grade: post.finish ev=-.85 wb=.93/1/1.14, AgX), OUT_PREFIX_depth.png (16-bit inverse depth)
and OUT_PREFIX_mask.png (ship = white) when the EXR has an object index pass. grade=0 skips the slow bloom/grain grade.
"""
import os, sys
import numpy as np
import OpenEXR
from PIL import Image


def layers(path):
    f = OpenEXR.File(path)
    out = {}
    for p in f.parts:
        for k, v in p.channels.items():
            out[k] = v.pixels
    return out


def main(src, prefix, grade='1'):
    L = layers(src)
    comb = next(v for k, v in L.items() if k.endswith('.Combined'))
    rgb = np.ascontiguousarray(comb[..., :3].astype(np.float32)[::-1])   # blender images are bottom-up
    if grade == '1':
        sys.argv = ['post.py']
        import post
        post.save(post.finish(rgb, 96, ev=-.85, wb=(.93, 1, 1.14)), prefix + '.png', 'AgX - Medium High Contrast')
    else:
        a = np.clip(rgb / (1 + rgb), 0, 1) ** (1 / 2.2)                 # quick tone map, no bpy
        Image.fromarray((a[::-1] * 255).astype(np.uint8)).save(prefix + '.png')
    z = next((v for k, v in L.items() if k.endswith('Depth.Z')), None)
    if z is not None:
        z = np.where(z > 1e4, 1e4, z.astype(np.float32))
        inv = 1 / np.maximum(z, 0.5)
        inv = (inv - inv.min()) / max(inv.max() - inv.min(), 1e-9)
        Image.fromarray((inv * 65535).astype(np.uint16)).save(prefix + '_depth.png')
    m = next((v for k, v in L.items() if 'Object Index' in k or 'IndexOB' in k), None)
    if m is not None:
        Image.fromarray(((m > 0.5) * 255).astype(np.uint8)).save(prefix + '_mask.png')
    print('PREVIEW', os.path.basename(prefix), 'depth' if z is not None else '', 'mask' if m is not None else '', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(a.split('=', 1)[1] for a in sys.argv[3:4]))

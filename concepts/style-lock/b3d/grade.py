"""Look-B colour grade for the 3D test frames: warm sun glow from the top left, soft bloom, warmer and richer colour.
  python3 grade.py IN_DIR OUT_DIR
"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter


def grade(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255.0
    h, w, _ = a.shape
    # richer colour: saturation 1.35 around luma, slight S-curve
    l = (a * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
    a = l + (a - l) * 1.35
    a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
    # warm balance
    a = a * np.array([1.06, 1.0, 0.88])
    # sun glow from the top left
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - 0.02 * w) / w) ** 2 + ((yy + 0.05 * h) / h) ** 2)
    g = np.exp(-(d / 0.55) ** 2)[..., None]
    a = 1 - (1 - a) * (1 - g * np.array([1.0, 0.82, 0.5]) * 0.75)
    # bloom
    a = np.clip(a, 0, 1)
    im2 = Image.fromarray((a * 255).astype(np.uint8))
    hi = np.clip((a - 0.7) / 0.3, 0, 1)
    bl = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 60))).astype(np.float32) / 255
    a = 1 - (1 - a) * (1 - bl * 0.35)
    # gentle vignette
    v = 1 - 0.18 * (((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2.2)[..., None]
    a = np.clip(a * v, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, 'f*.png'))):
        grade(Image.open(f)).save(os.path.join(dst, os.path.basename(f)))

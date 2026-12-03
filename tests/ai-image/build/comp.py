#!/usr/bin/env python3
"""Composite cutouts over the painted plate with a soft contact shadow. Used for stills and frames."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def shadow(size, cx, cy, rx, ry, op=0.35):
    sh = Image.new('L', size, 0); d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=int(255 * op))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    layer = Image.new('RGBA', size, (60, 35, 20, 0)); layer.putalpha(sh); return layer
def comp(bg, layers, shadow_args=None):
    out = bg.convert('RGBA').copy()
    if shadow_args: out.alpha_composite(shadow(out.size, *shadow_args))
    for lay, off in layers:
        out.alpha_composite(lay, dest=off)
    return out
if __name__ == '__main__':
    import sys
    bg = Image.open(sys.argv[1]); p = Image.open(sys.argv[2])
    comp(bg, [(p, (0, 0))], (745, 752, 150, 18)).convert('RGB').save(sys.argv[3], quality=95)

import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
def key(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.int16)
    chroma = a.max(2) - a.min(2); lum = a.mean(2)
    cand = (chroma < 34) & (lum < 200) & (lum > 78)          # neutral grey backdrop and its shadows
    m = Image.fromarray((cand * 255).astype(np.uint8)).copy()
    W, H = m.size
    for x in range(0, W, 8):
        for y in (0, H - 1):
            if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    for y in range(0, H, 8):
        for x in (0, W - 1):
            if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    bg = np.asarray(m) == 128
    alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.copy(); rgba.putalpha(alpha); 
    bb = rgba.getbbox(); return rgba.crop(bb), bb
if __name__ == '__main__':
    for f in sys.argv[1:]:
        c, bb = key(f); c.save(f.replace('.png', '-cut.png')); print(f, bb, c.size)

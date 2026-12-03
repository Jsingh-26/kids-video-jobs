import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def views(path):
    im = Image.open(path).convert('RGBA'); a = np.asarray(im)[..., 3] > 100
    col = a.sum(0) > 2; out = []; x = 0; W = len(col)
    while x < W:
        if col[x]:
            s = x
            while x < W and col[x]: x += 1
            if x - s > 40: out.append((s, x))
        x += 1
    res = []
    for s, e in out:
        rows = np.where(a[:, s:e].any(1))[0]
        res.append(im.crop((s, rows[0], e, rows[-1] + 1)))
    return res
def place(bg, spr, h, cx, foot):
    w = int(spr.width * h / spr.height); spr = spr.resize((w, h), Image.LANCZOS)
    sh = Image.new('RGBA', bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse((cx - w * 0.42, foot - h * 0.05, cx + w * 0.42, foot + h * 0.05), fill=(40, 25, 10, 110))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    bg.alpha_composite(spr, (int(cx - w / 2), int(foot - h)))
out = {}
for look, bi, pi in (('a', 1, 1), ('b', 1, 1)):
    bg = Image.open(f'{look}-temple-k4.png').convert('RGBA')
    bv = views(f'build/{look}-bola-sheet-k4-key.png'); pv = views(f'build/{look}-pico-sheet-k4-key.png')
    print(look, 'bola views', len(bv), 'pico views', len(pv))
    place(bg, pv[min(pi, len(pv)-1)], 300, 430, 470)
    place(bg, bv[min(bi, len(bv)-1)], 205, 600, 478)
    bg.convert('RGB').save(f'{look}-keyframe.png'); out[look] = bg.convert('RGB')
# board: two columns (A | B), rows: keyframe, bola sheet, pico sheet
W, H = 1024, 576; pad = 24; head = 70
board = Image.new('RGB', (W * 2 + pad * 3, head + (H + pad) * 3 + pad), (250, 245, 235))
d = ImageDraw.Draw(board)
try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
except Exception: f = ImageFont.load_default()
d.text((pad, 18), 'A  Classic inked 2D (Tom and Jerry qualities)', fill=(40, 30, 20), font=f)
d.text((W + pad * 2, 18), 'B  Soft feature 3D look (Ice Age qualities)', fill=(40, 30, 20), font=f)
for c, look in enumerate('ab'):
    x = pad + c * (W + pad)
    for r, img in enumerate([out[look], Image.open(f'{look}-bola-sheet-k4.png'), Image.open(f'{look}-pico-sheet-k4.png')]):
        board.paste(img.convert('RGB').resize((W, H)), (x, head + pad + r * (H + pad)))
board.save('style-lock-board.jpg', quality=90); print(board.size)

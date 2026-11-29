"""Jelly & Beam thumbnail builder (1280x720). Fredoka title with a dark-brown outline and soft shadow,
handwritten 'Jelly & Beam' series mark bottom-left (Caveat, as the film's end card). Nothing bottom-right.
Usage: python3 jb_thumb.py OPTION OUT.png   (OPTION in the CONCEPTS dict below)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
CH2 = '/mnt/project-files/pip-glim-ep2/chase2'
FRED = CH2 + '/fonts/Fredoka.ttf'; CAV = CH2 + '/fonts/Caveat.ttf'
W, H = 1280, 720
ORANGE = (250, 122, 22); YELLOW = (255, 206, 40); CREAM = (255, 246, 226); BROWN = (52, 26, 10)

def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def frame(name, box=None):
    im = Image.open(f'{CH2}/{name}').convert('RGB')
    if box: im = im.crop(box)
    return im

def fit(im, w, h):
    """cover-fit then Lanczos + light sharpen (board frames are 960x540)."""
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l = (im.width - w) // 2; t = (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h))
    if s > 1.05: im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
    return im

def grade(im, sat=1.12, con=1.06):
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)

def title(base, lines, xy, size, fill, anchor='la', stroke=None, rot=0, gap=0.92):
    """Each line: text. Thick dark outline + drop shadow; optional slight rotation."""
    stroke = stroke or max(6, size // 9)
    f = font(FRED, size, 700)
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    x, y = xy
    for i, t in enumerate(lines):
        c = fill[i] if isinstance(fill, list) else fill
        yy = y + i * size * gap
        ds.text((x + 6, yy + 8), t, font=f, fill=(0, 0, 0, 150), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        d.text((x, yy), t, font=f, fill=c, anchor=anchor, stroke_width=stroke, stroke_fill=BROWN)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    if rot:
        sh = sh.rotate(rot, center=xy, resample=Image.BICUBIC); layer = layer.rotate(rot, center=xy, resample=Image.BICUBIC)
    base = base.convert('RGBA'); base.alpha_composite(sh); base.alpha_composite(layer)
    return base.convert('RGB')

def mark(base):
    f = font(CAV, 46, 700)
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((30, H - 26), 'Jelly & Beam', font=f, fill=CREAM, anchor='ls', stroke_width=4, stroke_fill=BROWN)
    base = base.convert('RGBA'); base.alpha_composite(layer); return base.convert('RGB')

def vignette(im, k=0.28):
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    d.ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    dark = ImageEnhance.Brightness(im).enhance(1 - k)
    return Image.composite(im, dark, m)

CONCEPTS = {}
def concept(fn): CONCEPTS[fn.__name__] = fn; return fn

@concept
def test_a():
    im = grade(fit(frame('board_frames/0048.png'), W, H))
    im = vignette(im)
    im = title(im, ['FLOWER', 'THIEF!'], (1235, 70), 132, ORANGE, anchor='ra', rot=4)
    return mark(im)

PINK = (255, 132, 186); WHITE = (255, 255, 255)

@concept
def a_my_flower():
    im = grade(fit(frame('board_frames/0048.png', (130, 60, 930, 510)), W, H))   # tighter: bigger Beam, keeps Jelly's frown
    im = vignette(im, 0.22)
    im = title(im, ['MY', 'FLOWER!'], (1255, 40), 112, [WHITE, PINK], anchor='ra', rot=-4)
    return mark(im)

@concept
def b_oops():
    im = grade(fit(frame('board_frames/0034.png', (130, 80, 930, 530)), W, H))
    im = vignette(im, 0.22)
    im = title(im, ['OOPS!'], (30, 40), 160, YELLOW, rot=6)
    return mark(im)

def beam_with_wings():
    """Beam's body (wings stripped) with clean drawn wings behind it, on a padded canvas."""
    body = Image.open('/mnt/project-files/pip-glim-ep2/thumbnail/src/beam_0010_body.png')
    P = 120
    cv = Image.new('RGBA', (body.width + 2 * P, body.height + 2 * P), (0, 0, 0, 0))
    def wing(cx, cy, ang, ww, wh):
        L = Image.new('RGBA', (ww + 20, wh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.ellipse((10, 10, ww + 10, wh + 10), fill=(230, 242, 255, 85), outline=(255, 255, 255, 165), width=3)
        d.line((22, wh // 2 + 10, ww - 6, wh // 2 + 2), fill=(255, 255, 255, 120), width=2)
        d.line((ww * 0.45, wh // 2 + 8, ww * 0.8, 18), fill=(255, 255, 255, 90), width=2)
        L = L.filter(ImageFilter.GaussianBlur(1.6)).rotate(ang, resample=Image.BICUBIC, expand=True)
        cv.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
    # back pair (smaller) then front pair; left wings point up-left, right wings up-right
    wing(P + 70, P + 120, -30 + 180, 135, 56)
    wing(P + 352, P + 118, 30, 135, 56)
    wing(P + 58, P + 150, -12 + 180, 155, 64)
    wing(P + 366, P + 148, 12, 155, 64)
    cv.alpha_composite(body, (P, P))
    return cv.crop(cv.getbbox())

@concept
def b2_my_flower_beam():
    im = grade(fit(frame('board_frames/0034.png', (130, 80, 930, 530)), W, H))
    im = vignette(im, 0.22).convert('RGBA')
    beam = beam_with_wings()
    s = 1.08; beam = beam.resize((round(beam.width * s), round(beam.height * s)), Image.LANCZOS)
    beam = ImageEnhance.Color(beam).enhance(1.15)
    beam = ImageEnhance.Brightness(beam).enhance(1.06).rotate(-10, resample=Image.BICUBIC, expand=True)
    bx, by = W - beam.width + 52, 4
    a = beam.split()[3]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 80), (bx + 12, by + 22), a)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(beam, (bx, by))
    im = title(im.convert('RGB'), ['MY', 'FLOWER!'], (30, 30), 104, [WHITE, PINK], rot=6)
    return mark(im)

if __name__ == '__main__':
    out = CONCEPTS[sys.argv[1]]()
    out.save(sys.argv[2], quality=92)
    print(sys.argv[2], out.size)

"""Stories Of Kabir thumbnail compositor.
Takes generated pen-and-ink art (no text) and adds the title, the brand mark and an ink-contrast pass.
Usage: python3 thumb.py <layout.json>   (see layouts/ for examples)
Output: 1280x720 JPG under 2 MB (and a PNG master)."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
INK = (43, 28, 16)          # dark sepia ink
SAFFRON = (196, 88, 18)     # brand saffron (deep enough to read on parchment)
CREAM = (247, 236, 212)     # parchment halo
W, H = 1280, 720

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

def fit_cover(im, crop=None):
    if crop:  # [x0,y0,x1,y1] in source pixels
        im = im.crop(tuple(crop))
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def ink_pass(im, contrast=1.25, darken=0.92, sat=1.1):
    """Deepen the pen lines so they survive at phone size, keep the parchment warm."""
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    # darken mid/low tones only (lines), leave light parchment alone
    lum = im.convert("L")
    mask = lum.point(lambda v: 255 if v < 170 else int(max(0, (225 - v)) * 255 / 55) if v < 225 else 0)
    dark = ImageEnhance.Brightness(im).enhance(darken)
    return Image.composite(dark, im, mask)

def fade_band(im, box, strength=0.85):
    """Soften busy art behind a title with a parchment fade."""
    x0, y0, x1, y1 = box
    band = Image.new("RGB", im.size, CREAM)
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m); d.rectangle(box, fill=int(255 * strength))
    m = m.filter(ImageFilter.GaussianBlur(40))
    return Image.composite(band, im, m)

def draw_title(im, lines, x, y, size, align="left", gap=0.98, stroke=10):
    """lines: list of lines; each line a list of [text, colour] runs. Colour 'ink' or 'saffron'."""
    f = font("YoungSerif-Regular.ttf", size)
    col = {"ink": INK, "saffron": SAFFRON}
    shadow = Image.new("L", im.size, 0); sd = ImageDraw.Draw(shadow)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    cy = y
    for line in lines:
        widths = [ld.textlength(t, font=f) for t, _ in line]
        total = sum(widths)
        cx = x - total if align == "right" else x - total / 2 if align == "center" else x
        for (t, c), w in zip(line, widths):
            sd.text((cx + 4, cy + 6), t, font=f, fill=150, stroke_width=stroke)
            ld.text((cx, cy), t, font=f, fill=col[c] + (255,), stroke_width=stroke, stroke_fill=CREAM + (255,))
            cx += w
        cy += int(size * gap)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    im = Image.composite(Image.new("RGB", im.size, (120, 90, 60)), im, shadow.point(lambda v: v // 3))
    im.paste(layer, (0, 0), layer)
    return im, cy

def pen_underline(im, x0, x1, y, colour=INK, thick=7):
    """Tapered pen stroke, like the channel banner's underline."""
    d = ImageDraw.Draw(im)
    n = 60
    for i in range(n):
        t = i / (n - 1)
        w = thick * (0.25 + 0.75 * (1 - abs(2 * t - 1) ** 1.6))
        xa = x0 + (x1 - x0) * t
        d.ellipse((xa - w, y - w * 0.55, xa + w, y + w * 0.55), fill=colour)

def brand_mark(im, x, y, size=30):
    """Saffron sun + 'Stories Of Kabir', bottom-left (bottom-right holds YouTube's time stamp)."""
    d = ImageDraw.Draw(im)
    f = font("YoungSerif-Regular.ttf", size)
    r = size * 0.42; cx = x + r; cy = y + size * 0.62
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.line((cx + math.cos(a) * r * 1.35, cy + math.sin(a) * r * 1.35, cx + math.cos(a) * r * 1.85, cy + math.sin(a) * r * 1.85), fill=SAFFRON, width=3)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(232, 150, 60), outline=SAFFRON, width=2)
    tx = x + r * 2 + size * 0.55
    d.text((tx, y), "Stories Of Kabir", font=f, fill=INK, stroke_width=4, stroke_fill=CREAM)

def build(spec):
    base = os.path.dirname(spec["_path"])
    im = Image.open(os.path.join(base, spec["art"])).convert("RGB")
    im = fit_cover(im, spec.get("crop"))
    im = ink_pass(im, **spec.get("ink", {}))
    for b in spec.get("fade", []):
        im = fade_band(im, b["box"], b.get("strength", 0.85))
    for t in spec["titles"]:
        im, bottom = draw_title(im, t["lines"], t["x"], t["y"], t["size"], t.get("align", "left"), t.get("gap", 0.98), t.get("stroke", 10))
        if t.get("underline"):
            u = t["underline"]; pen_underline(im, u[0], u[1], u[2])
    if spec.get("brand", True):
        bx, by = spec.get("brand_xy", [28, 660])
        brand_mark(im, bx, by)
    out = os.path.join(base, spec["out"])
    im.save(out + ".png")
    q = 92
    while True:
        im.save(out + ".jpg", quality=q, optimize=True, progressive=True)
        if os.path.getsize(out + ".jpg") < 1_900_000 or q < 60: break
        q -= 4
    return out + ".jpg"

if __name__ == "__main__":
    for p in sys.argv[1:]:
        spec = json.load(open(p)); spec["_path"] = os.path.abspath(p)
        print(build(spec), "ok")

"""Put the character bible sheets and height lineups together from the renders of render.py.
Usage: python3 series/bible/compose.py RENDER_DIR OUT_DIR
Writes <name>-bible.png (1920x1080: turnaround, expressions, 2D reference, palette, rules) per character and
<series>-lineup.png per series. 2D references are crops of the approved 2D frames in REFS (project files)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FONT_T = os.path.join(ROOT, 'films', 'giffy-hic', 'fonts', 'Bungee-Regular.ttf')
INTER = next((p for p in ('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)), None)
INTER_R = next((p for p in ('/usr/share/fonts/opentype/inter/Inter-Regular.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(p)), None)
F = lambda p, s: ImageFont.truetype(p, s) if p else ImageFont.load_default()
INK = (34, 21, 15)
PF = '/mnt/project-files/glow-films-new-series'
REFS = {   # (file, crop box) of the approved 2D look
    'giffy': (f'{PF}/giffy-hic-3d-final/giffy-hic-3d-final-thumbnail.jpg', (0, 60, 1080, 1700)),
    'zip': (f'{PF}/boo-2d-v1/stills/zip-character-sheet.png', (20, 50, 300, 340)),
    'bola': (f'{PF}/egg-2d-v1/egg-2d-v1-thumbnail.jpg', (680, 520, 1450, 960)),
    'pico': (f'{PF}/egg-2d-v1/egg-2d-v1-thumbnail.jpg', (730, 40, 1430, 640)),
}
CHARS = {
    'giffy': dict(title='GIFFY', series='Giffy series', who='baby giraffe, the star. Sweet, curious, a little clumsy; his long neck is the joke.',
                  bg=((205, 236, 252), (236, 249, 255)), views=['front', '3/4 front', 'side', '3/4 back', 'back'],
                  pal=[('hide', '#FFD35A'), ('spots', '#F58A2E'), ('mane', '#C2512C'), ('knobs + hooves', '#9E2F1F'), ('muzzle', '#FFE7A3'), ('ear inside', '#F7963A'), ('blush', '#FF8FA0'), ('ink', '#22150F')],
                  notes=['Head always reads round; eyes are the biggest thing on him.', 'Neck bends, stretches and knots; body stays rigid.', '3D model: films/giffy-hic/build/giffy.py (the HIC! Giffy).']),
    'zip': dict(title='ZIP', series='Giffy series', who='baby meerkat, the trickster. Tiny, fast, loves peekaboo; one fifth of Giffy.',
                bg=((205, 236, 252), (236, 249, 255)), views=['front', '3/4 front', 'side', '3/4 back', 'back'],
                pal=[('fur', '#E8C48A'), ('cap + feet', '#D2A86A'), ('tummy + mask', '#FBEBD0'), ('eye patches + ears', '#4A3426'), ('tail stripes', '#6B4A32'), ('nose', '#2A1A12'), ('blush', '#FF8FA0'), ('ink', '#22150F')],
                notes=['Three-hair tuft always on; ears jump up the head when surprised.', 'Stands propped on her tail, paws held at the chest.', '3D model: series/cast/zip3d.py.']),
    'bola': dict(title='BOLA', series='Bola and Pico', who='armadillo, the sleepy one. Rolls into a perfect ball, the size of the carved stone ball.',
                 bg=((255, 240, 214), (255, 250, 238)), views=['front', '3/4 front', 'side', '3/4 back', 'back'],
                 pal=[('shell', '#DC7A40'), ('shell bands', '#A9501F'), ('face', '#F6CDA0'), ('ears', '#E9905A'), ('ear + nose pink', '#FF9FAE'), ('legs', '#C9693A'), ('claws', '#5A2E1A'), ('ink', '#22150F')],
                 notes=['Shell is a perfect ball, 0.44 m across; head, legs, tail come out one by one.', 'Big pink-lined ears, long snout with a pink nose.', '3D model: series/cast/bola3d.py.']),
    'pico': dict(title='PICO', series='Bola and Pico', who='toucan, the busy one. All beak and big plans; the beak is as long as his body is tall.',
                 bg=((255, 240, 214), (255, 250, 238)), views=['front', '3/4 front', 'side', '3/4 back', 'back'],
                 pal=[('body', '#26336E'), ('wings + tail', '#1A2452'), ('bib', '#FFF3CF'), ('face band', '#C8F05A'), ('beak base', '#9BE04A'), ('beak middle', '#FF9A2E'), ('beak tip + under', '#E8472F'), ('legs', '#8796C4')],
                 notes=['Crest shoots straight up with surprise; lower beak opens.', 'Beak bands: lime base, orange middle, red tip, always.', '3D model: series/cast/pico3d.py.']),
}
RULES = ['Big natural eyes; never spiral or circling eyes.', 'Cute only: no teeth, brows never angry.', 'Ink outline #22150F on every shape.', 'Every frame deliberate: no AI video.']


def bgfill(W, H, c0, c1):
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)) + (255,))
    return im


def fit(im, h=None, w=None):
    if h:
        return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)
    return im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)


def trim(im):
    bb = im.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox()
    return im.crop(bb) if bb else im


def sheet(name, rd, out):
    C = CHARS[name]; info = json.load(open(os.path.join(rd, name + '.json')))
    W, H = 1920, 1080
    S = bgfill(W, H, *C['bg']); d = ImageDraw.Draw(S)
    d.text((48, 30), C['title'], font=F(FONT_T, 64), fill=INK)
    tw = d.textlength(C['title'], font=F(FONT_T, 64))
    d.text((60 + tw, 52), f"character bible  ·  {C['series']}", font=F(INTER, 28), fill=(80, 70, 60))
    d.text((48, 112), f"{C['who']}  Height {info['height_m']:.2f} m.", font=F(INTER_R, 22), fill=(60, 55, 50))
    # turnaround (one scale for all five)
    ims = [trim(Image.open(os.path.join(rd, f)).convert('RGBA')) for f in info['turn']]
    th = 560; x0, x1 = 40, 1430
    k = min(th / max(i.height for i in ims), (x1 - x0 - 30 * (len(ims) - 1)) / sum(i.width for i in ims))
    ims = [i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS) for i in ims]
    gap = (x1 - x0 - sum(i.width for i in ims)) / (len(ims) - 1)
    x = x0; ty = 160
    base = ty + th - (th - max(i.height for i in ims)) // 3
    for im, lab in zip(ims, C['views']):
        S.alpha_composite(im, (int(x), base - im.height))
        lw = d.textlength(lab.upper(), font=F(INTER, 18))
        d.text((x + im.width / 2 - lw / 2, base + 6), lab.upper(), font=F(INTER, 18), fill=(70, 60, 50))
        x += im.width + gap
    d.line([(40, ty + th + 36), (1430, ty + th + 36)], fill=(0, 0, 0, 40), width=2)
    # expressions
    ey = ty + th + 48; es = 200
    d.text((48, ey), 'EXPRESSIONS', font=F(INTER, 20), fill=(70, 60, 50))
    for i, (lab, f) in enumerate(info['ex']):
        im = fit(Image.open(os.path.join(rd, f)).convert('RGBA'), h=es)
        cx = 48 + i * 232
        card = Image.new('RGBA', (220, es + 10), (255, 255, 255, 120)); S.alpha_composite(card, (cx, ey + 30))
        S.alpha_composite(im, (cx + (220 - im.width) // 2, ey + 34))
        lw = d.textlength(lab, font=F(INTER_R, 19))
        d.text((cx + 110 - lw / 2, ey + es + 44), lab, font=F(INTER_R, 19), fill=(60, 55, 50))
    # right column: 2D reference, palette, rules
    rx = 1470
    d.text((rx, 160), 'APPROVED LOOK (HIC! 3D)' if name == 'giffy' else 'APPROVED 2D LOOK', font=F(INTER, 18), fill=(70, 60, 50))
    rf, box = REFS[name]
    if os.path.exists(rf):
        ref = Image.open(rf).convert('RGBA').crop(box)
        ref = fit(ref, w=400) if ref.width / ref.height > 400 / 300 else fit(ref, h=300)
        S.alpha_composite(ref, (rx, 188))
        d.rectangle([rx, 188, rx + ref.width, 188 + ref.height], outline=INK, width=3)
    py = 510
    d.text((rx, py), 'PALETTE', font=F(INTER, 18), fill=(70, 60, 50))
    for i, (lab, hx) in enumerate(C['pal']):
        y = py + 28 + i * 34
        d.rounded_rectangle([rx, y, rx + 52, y + 26], 6, fill=hx, outline=INK, width=2)
        d.text((rx + 64, y + 2), f'{lab}  {hx}', font=F(INTER_R, 18), fill=(50, 45, 40))
    ny = py + 28 + len(C['pal']) * 34 + 14
    d.text((rx, ny), 'ON MODEL', font=F(INTER, 18), fill=(70, 60, 50))
    yy = ny + 26
    for line in C['notes'] + RULES:
        for chunk in wrap(d, line, F(INTER_R, 16), 420):
            d.text((rx, yy), chunk, font=F(INTER_R, 16), fill=(50, 45, 40)); yy += 21
        yy += 3
    p = os.path.join(out, f'{name}-bible.png'); S.convert('RGB').save(p, optimize=True)
    return p


def wrap(d, text, font, w):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=font) > w and cur:
            lines.append('• ' + cur if not lines else '  ' + cur); cur = wd
        else:
            cur = t
    lines.append(('• ' if not lines else '  ') + cur)
    return lines


def lineup(job, rd, out, title, sub, bg):
    info = json.load(open(os.path.join(rd, job + '.json')))
    im = Image.open(os.path.join(rd, info['png'])).convert('RGBA')
    W, H = 1920, 1080
    S = bgfill(W, H, *bg); d = ImageDraw.Draw(S)
    d.text((48, 30), title, font=F(FONT_T, 56), fill=INK)
    d.text((48, 104), sub, font=F(INTER_R, 22), fill=(60, 55, 50))
    area = (60, 150, W - 60, H - 40)
    k = min((area[2] - area[0]) / im.width, (area[3] - area[1]) / im.height)
    pic = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    ox = area[0] + ((area[2] - area[0]) - pic.width) // 2; oy = area[1] + ((area[3] - area[1]) - pic.height) // 2
    gy = oy + info['items'][0]['ground'] * pic.height
    tops = []
    for it in info['items']:
        ty = oy + it['top'] * pic.height
        tops.append(ty)
    # height lines
    for it, ty in zip(info['items'], tops):
        d.line([(area[0], ty), (area[2], ty)], fill=(120, 110, 100), width=2)
    S.alpha_composite(pic, (ox, oy))
    d = ImageDraw.Draw(S)
    d.line([(area[0], gy), (area[2], gy)], fill=INK, width=3)
    for it, ty in zip(info['items'], tops):
        x = ox + it['x'] * pic.width
        lab = f"{it['name']}  {it['height_m']:.2f} m"
        lw = d.textlength(lab, font=F(INTER, 26))
        d.rounded_rectangle([x - lw / 2 - 12, gy + 10, x + lw / 2 + 12, gy + 50], 10, fill=(255, 255, 255, 230), outline=INK, width=2)
        d.text((x - lw / 2, gy + 14), lab, font=F(INTER, 26), fill=INK)
    p = os.path.join(out, f'{job}.png'); S.convert('RGB').save(p, optimize=True)
    return p


if __name__ == '__main__':
    rd, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for n in CHARS:
        if os.path.exists(os.path.join(rd, n + '.json')):
            print(sheet(n, rd, out))
    if os.path.exists(os.path.join(rd, 'lineup-giffy.json')):
        print(lineup('lineup-giffy', rd, out, 'GIFFY SERIES  ·  HEIGHT LINEUP', 'Same scale as the films (1 m = 500 px in 2D). Zip stands as tall as Giffy\'s legs; his head is about her whole height.', ((205, 236, 252), (236, 249, 255))))
    if os.path.exists(os.path.join(rd, 'lineup-bola-pico.json')):
        print(lineup('lineup-bola-pico', rd, out, 'BOLA AND PICO  ·  HEIGHT LINEUP', 'Curled Bola is a perfect 0.44 m ball, the same size as the carved stone ball. Pico stands a head taller than Bola.', ((255, 240, 214), (255, 250, 238))))

"""Thumbnail 1280x720: the finished deck, big, with the payoff in other words than the title (MONDAY DECK, DONE) + $0."""
import sys
from PIL import Image, ImageDraw, ImageFilter
from core import *
S = 2
Wt, Ht = 1280 * S, 720 * S
im = background().resize((Wt, Ht))


def card(name, w, angle, cx, cy, glow=False):
    global im
    sl = slide(name).resize((w, int(w * 9 / 16)), Image.LANCZOS).convert('RGBA')
    b = 5 * S
    fr = Image.new('RGBA', (sl.width + 2 * b, sl.height + 2 * b), WHITE + (255,))
    fr.paste(sl, (b, b))
    rot = fr.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', rot.size, (0, 0, 0, 0))
    sh.putalpha(rot.split()[3].point(lambda a: 170 if a else 0))
    sh = sh.filter(ImageFilter.GaussianBlur(22 * S))
    x, y = int(cx - rot.width / 2), int(cy - rot.height / 2)
    base = im.convert('RGBA')
    base.alpha_composite(Image.new('RGBA', sh.size, (0, 0, 0, 0)), (0, 0))
    blk = Image.new('RGBA', base.size, (0, 0, 0, 0))
    blk.paste(sh, (x + 10 * S, y + 18 * S), sh)
    base = Image.alpha_composite(base, blk)
    base.paste(rot, (x, y), rot)
    im = base


card('final-1', 470 * S, 7, 1030 * S, 215 * S)
card('final-5', 450 * S, -6, 1050 * S, 545 * S)
card('final-3', 610 * S, -2, 880 * S, 400 * S)
d = ImageDraw.Draw(im, 'RGBA')
f = F('dk', 122 * S)
text(d, (56 * S, 70 * S), 'MONDAY', f, WHITE, 'lt')
text(d, (56 * S, 205 * S), 'DECK,', f, WHITE, 'lt')
text(d, (56 * S, 340 * S), 'DONE.', f, TEAL, 'lt')
pill(d, 60 * S, 520 * S, '$0', F('dk', 92 * S), NAVY, AMBER, pad=(34 * S, 12 * S), anchor='l')
im = im.convert('RGB')
im.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=92)
im.resize((1280, 720), Image.LANCZOS).resize((320, 180), Image.LANCZOS).save(sys.argv[1].replace('.jpg', '-phone.png'))

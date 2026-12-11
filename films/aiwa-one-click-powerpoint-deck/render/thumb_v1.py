"""Thumbnail 1280x720: SHEET TO DECK + $0 (brand navy/teal/amber)."""
import sys
from PIL import Image, ImageDraw, ImageFilter
from core import *
S = 2
Wt, Ht = 1280 * S, 720 * S
im = background().resize((Wt, Ht))
d = ImageDraw.Draw(im, 'RGBA')
# sheet card (left, tilted feel by offset rows)
sx, sy, sw, sh = 70 * S, 250 * S, 400 * S, 330 * S
shadow(im, (sx, sy, sx + sw, sy + sh), r=24, blur=30, alpha=150)
d = ImageDraw.Draw(im, 'RGBA')
rr(d, (sx, sy, sx + sw, sy + sh), 22 * S, fill=WHITE)
rr(d, (sx, sy, sx + sw, sy + 60 * S), 22 * S, fill=QGREEN)
d.rectangle([sx, sy + 40 * S, sx + sw, sy + 60 * S], fill=QGREEN)
for i, h in enumerate(['Week', 'Region', 'Revenue']):
    text(d, (sx + 24 * S + i * 125 * S, sy + 30 * S), h, F('b', 24 * S), WHITE, 'lm')
for r in range(6):
    y = sy + 60 * S + r * 45 * S
    d.line([(sx, y), (sx + sw, y)], fill=(225, 230, 236), width=2 * S)
    for c, w in enumerate([80, 70, 90]):
        rr(d, (sx + 24 * S + c * 125 * S, y + 15 * S, sx + 24 * S + c * 125 * S + w * S, y + 30 * S), 6 * S,
           fill=(150, 162, 176) if c < 2 else (TEAL if r % 2 else (110, 190, 170)))
# slide card (right) with the real chart
cx, cy, cw, chh = 760 * S, 205 * S, 470 * S, 264 * S
shadow(im, (cx, cy, cx + cw, cy + chh), r=10, blur=34, alpha=170)
im.paste(slide('final-3').resize((cw, chh), Image.LANCZOS), (cx, cy))
d = ImageDraw.Draw(im, 'RGBA')
d.rectangle([cx, cy, cx + cw, cy + chh], outline=WHITE, width=4 * S)
# arrow with spark
ay = 420 * S
d.line([(490 * S, ay), (720 * S, ay)], fill=TEAL, width=18 * S)
d.polygon([(745 * S, ay), (700 * S, ay - 36 * S), (700 * S, ay + 36 * S)], fill=TEAL)
d.ellipse([585 * S, ay - 36 * S, 657 * S, ay + 36 * S], fill=AMBER)
star(d, 621 * S, ay, 24 * S, NAVY)
# words
text(d, (64 * S, 40 * S), 'SHEET TO DECK', F('dk', 128 * S), WHITE, 'lt')
pill(d, 1210 * S, 525 * S, '$0', F('dk', 92 * S), NAVY, AMBER, pad=(34 * S, 14 * S), anchor='r')
text(d, (64 * S, 640 * S), 'Editable charts. Built once with Claude.', F('s', 40 * S), GREY, 'lm')
im.resize((1280, 720), Image.LANCZOS).save(sys.argv[1], quality=92)
im.resize((1280, 720), Image.LANCZOS).resize((320, 180), Image.LANCZOS).save(sys.argv[1].replace('.jpg', '-phone.png'))

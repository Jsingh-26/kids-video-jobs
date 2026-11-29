"""Phone-size check: shows each thumbnail as YouTube's phone app does
(home feed ~ full width 360 px wide, search ~ 160 px wide, 'up next' ~ 168x94), on a light and a dark feed."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
files = sys.argv[2:]; out = sys.argv[1]
sizes = [(360, 203), (160, 90), (120, 68)]
rowh = 203 + 24
canvas = Image.new("RGB", (2 * (360 + 160 + 120 + 80) , rowh * len(files) + 20), "white")
d = ImageDraw.Draw(canvas)
for half, bg in enumerate([(255, 255, 255), (15, 15, 15)]):
    ox = half * (360 + 160 + 120 + 80)
    d.rectangle((ox, 0, ox + 360 + 160 + 120 + 80, canvas.height), fill=bg)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        x = ox + 10
        for w, h in sizes:
            canvas.paste(im.resize((w, h), Image.LANCZOS), (x, 10 + i * rowh))
            x += w + 20
canvas.save(out)
print(out)

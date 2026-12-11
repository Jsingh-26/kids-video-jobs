import sys, json
from PIL import Image
import render
ids = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else [e['id'] for e in render.TL]
frac = float(sys.argv[2]) if len(sys.argv) > 2 else 0.7
out = sys.argv[3] if len(sys.argv) > 3 else '/tmp/st.png'
cols = 3
ims = []
for i in ids:
    e = next(x for x in render.TL if x['id'] == i)
    ims.append(render.frame_at(e['start'] + e['dur'] * frac).resize((640, 360)))
rows = (len(ims) + cols - 1) // cols
m = Image.new('RGB', (640 * cols, 360 * rows), 'black')
for k, im in enumerate(ims):
    m.paste(im, ((k % cols) * 640, (k // cols) * 360))
m.save(out)

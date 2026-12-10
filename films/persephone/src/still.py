"""Preview stills of the film. Run from films/persephone/src.
  python3 still.py out.png t1 t2 ...            frames at film times, 3 per row (640x360 each); one time = full size
  python3 still.py out.png --sweep A B [step]   every `step` s (default 0.5) between film times A and B
  python3 still.py out.png --shots ch2          the first, middle and last frame of every shot of module ch2
  python3 still.py --list                       shot list: start, end, module, name
"""
import sys, time
import numpy as np
from PIL import Image, ImageDraw
import ink2, myth
from ink2 import to_image


def sheet(out, ts, labels=None):
    cols = 3 if len(ts) > 1 else 1
    sz = (640, 360) if len(ts) > 1 else (1920, 1080)
    rows = (len(ts) + cols - 1) // cols
    im_all = Image.new('RGB', (sz[0] * cols, sz[1] * rows), 'white')
    t0 = time.time()
    for i, t in enumerate(ts):
        ink2.BOIL = int(t * myth.FPS) // 2
        im = to_image(myth.frame_at(t)).resize(sz)
        d = ImageDraw.Draw(im)
        lab = f'{t:.2f}' + ('' if not labels else '  ' + labels[i])
        d.rectangle((0, 0, 8 + 7 * len(lab), 18), fill=(255, 255, 255))
        d.text((4, 4), lab, fill=(200, 0, 0))
        im_all.paste(im, ((i % cols) * sz[0], (i // cols) * sz[1]))
    im_all.save(out)
    print(f'{len(ts)} frames, {(time.time() - t0) / max(1, len(ts)):.2f} s/frame -> {out}')


if __name__ == '__main__':
    F = myth.film()
    if sys.argv[1] == '--list':
        for s in F:
            print(f'{s.start:8.2f} {s.end:8.2f} {s.end - s.start:6.2f}  {getattr(s, "module", ""):6s} {s.name}')
        print('DUR', round(myth.timing().DUR, 2), 'real voice' if myth.timing().real else 'estimated voice')
        sys.exit()
    out = sys.argv[1]
    if sys.argv[2] == '--sweep':
        a, b = float(sys.argv[3]), float(sys.argv[4])
        st = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
        sheet(out, list(np.arange(a, b, st)))
    elif sys.argv[2] == '--shots':
        mod = sys.argv[3]
        ts, lab = [], []
        for s in F:
            if getattr(s, 'module', '') == mod:
                for k in (0.02, 0.5, 0.98):
                    ts.append(s.start + (s.end - s.start) * k); lab.append(s.name)
        sheet(out, ts, lab)
    else:
        sheet(out, [float(a) for a in sys.argv[2:]])

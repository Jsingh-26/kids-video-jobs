"""Preview the vertical Shorts without film.mp4: film frames are drawn with myth.frame_at(t) (as still.py does) and
composed into the 1080x1920 Short frame by shorts.py's own functions (plan, short_frame, end_card).
Run from films/osiris/src:
  PYTHONPATH=. python3 ../devtools/short_preview.py OUT_DIR [short1 short2 short3] [--step 1.0] [--from A --to B]
      contact sheet per Short, one Short frame every --step seconds of the Short's clock, plus its end card
  PYTHONPATH=. python3 ../devtools/short_preview.py OUT_DIR --full short2 12.0 13.5
      full-size Short frames (1080x1920) at those Short-clock times
  PYTHONPATH=. python3 ../devtools/short_preview.py OUT_DIR --raw A B STEP
      raw film frames from A to B with a red x grid every 160 px and the shot name: for picking crop centres
JPEG output.
"""
import os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'src'))
_argv = sys.argv
sys.argv = [_argv[0]]            # shorts.py reads sys.argv[1] as its output folder; it writes nothing on import
import shorts                    # noqa: E402
sys.argv = _argv
import ink2, myth                # noqa: E402

TH = (270, 480)                  # contact-sheet tile (a quarter of the Short)


def film_frame(t):
    ink2.BOIL = int(t * myth.FPS) // 2
    return np.clip(myth.frame_at(t), 0, 255).astype(np.uint8)


def film_time(S, tc):
    off = 0.0
    for a, b in S['segs']:
        if tc < off + (b - a):
            return a + (tc - off)
        off += b - a
    return None


_P = {}


def short_img(args):
    name, tc = args
    S = next(x for x in shorts.SHORTS if x['name'] == name)
    if name not in _P:
        P = shorts.plan(S)
        P['fin_src'] = film_frame        # a 'finished' shot's last picture, drawn here instead of read from film.mp4
        _P[name] = (P, film_frame(P['t_cov']) if P['t_cov'] is not None else None)
    P, cov = _P[name]
    t = film_time(S, tc)
    if t is None:
        return np.asarray(shorts.end_card())
    im = shorts.short_frame(P, t, tc, film_frame(t), cov)
    s = myth.shot_at(t)
    lab = f'{tc:.1f}s  film {t:.1f}  {s.name[:3]} {shorts.layout(s, t)[0]}'
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 9 * len(lab) + 10, 22), fill=(255, 255, 255))
    d.text((5, 5), lab, fill=(200, 0, 0))
    return np.asarray(im)


def sheet(out, ims, cols=8):
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (TH[0] * cols, TH[1] * rows), (30, 30, 30))
    for i, a in enumerate(ims):
        sh.paste(Image.fromarray(a).resize(TH, Image.LANCZOS), ((i % cols) * TH[0], (i // cols) * TH[1]))
    sh.save(out, quality=62)
    print(out, os.path.getsize(out) // 1024, 'KB')


def raw_one(t):
    im = Image.fromarray(film_frame(t))
    d = ImageDraw.Draw(im)
    for x in range(0, 1920, 160):
        d.line([(x, 0), (x, 1080)], fill=(220, 0, 0), width=2)
    s = myth.shot_at(t)
    im = im.resize((640, 360))
    lab = f'{t:.1f} {s.name[:40]} u={t - s.start:.1f}'
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 7 * len(lab) + 8, 14), fill='white')
    d.text((3, 2), lab, fill=(200, 0, 0))
    return np.asarray(im)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    a = sys.argv[2:]
    myth.film()
    if a and a[0] == '--raw':
        A, B, st = float(a[1]), float(a[2]), float(a[3])
        with Pool(4) as p:
            ims = p.map(raw_one, list(np.arange(A, B, st)))
        sh = Image.new('RGB', (640 * 4, 360 * ((len(ims) + 3) // 4)), 'white')
        for i, x in enumerate(ims):
            sh.paste(Image.fromarray(x), ((i % 4) * 640, (i // 4) * 360))
        fn = os.path.join(out, f'raw_{A:.0f}_{B:.0f}.jpg')
        sh.save(fn, quality=65)
        print(fn)
        sys.exit()
    if a and a[0] == '--full':
        name = a[1]
        with Pool(4) as p:
            ims = p.map(short_img, [(name, float(x)) for x in a[2:]])
        for x, im in zip(a[2:], ims):
            fn = os.path.join(out, f'{name}_{float(x):05.1f}.jpg')
            Image.fromarray(im).save(fn, quality=80)
            print(fn)
        sys.exit()
    step, lo, hi = 1.0, 0.0, None
    names = [x for x in a if x.startswith('short')] or [S['name'] for S in shorts.SHORTS]
    if '--step' in a:
        step = float(a[a.index('--step') + 1])
    if '--from' in a:
        lo = float(a[a.index('--from') + 1])
    if '--to' in a:
        hi = float(a[a.index('--to') + 1])
    for name in names:
        S = next(x for x in shorts.SHORTS if x['name'] == name)
        dur = sum(b - a_ for a_, b in S['segs'])
        tcs = list(np.arange(lo, min(dur, hi if hi is not None else dur), step))
        jobs = [(name, float(tc)) for tc in tcs] + ([(name, dur + 1.0)] if hi is None else [])
        with Pool(4) as p:
            ims = p.map(short_img, jobs, chunksize=4)
        suffix = '' if (lo == 0 and hi is None and step == 1.0) else f'_{lo:.0f}-{hi or dur:.0f}_{step:g}'
        sheet(os.path.join(out, f'{name}{suffix}.jpg'), ims)

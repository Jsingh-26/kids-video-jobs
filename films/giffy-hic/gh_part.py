"""Render one part of "Giffy in HIC!" (3D) on a free public GitHub runner (repo glow-render) and encode it.

Usage: PYTHON_WITH_BPY gh_part.py PART NPARTS OUTDIR [--fps 60] [--res 1080] [--spp 16]
Same look as kaggle_part.py (Eevee, 16 samples, 1080x1920, the approved overlays), but every 60 fps frame
when --fps 60 (true 60 fps, no interpolation), or the even frames for 30 fps. Part k of n renders its
slice and writes OUTDIR/giffy-hic-partK.mp4 plus a log; frames that could not be rendered within the
runner's 6-hour limit are listed in giffy-hic-partK-missing.txt (the collector refuses a short part).
"""
import argparse, os, subprocess, sys, time
from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
ap = argparse.ArgumentParser()
ap.add_argument('part', type=int); ap.add_argument('nparts', type=int); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=60); ap.add_argument('--res', type=int, default=1080)
ap.add_argument('--spp', type=int, default=16); ap.add_argument('--budget_h', type=float, default=5.4)
ap.add_argument('--span', default='0:3240', help='60 fps frame range to split, for tests (e.g. 1500:1560)')
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
FONT = os.path.join(HERE, 'fonts', 'Caveat-Bold.ttf')
os.makedirs(a.out, exist_ok=True)
NAME = f'giffy-hic-part{a.part}'
LOG = open(os.path.join(a.out, NAME + '-log.txt'), 'a')


def say(*x):
    s = ' '.join(map(str, x)); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()


step = 60 // a.fps
s0, s1 = (int(x) for x in a.span.split(':'))
frames = list(range(s0 - s0 % step, s1, step))
per = -(-len(frames) // a.nparts)
mine = frames[(a.part - 1) * per: a.part * per]
FR = os.path.join(os.environ.get('RUNNER_TEMP', '/tmp'), 'frames')
os.makedirs(FR, exist_ok=True)
say(NAME, 'of', a.nparts, 'frames', len(mine), f'({mine[0]}..{mine[-1]}, step {step})', 'res', a.res, 'spp', a.spp)
have = lambda: [f for f in mine if os.path.exists(os.path.join(FR, f'f{f:05d}.png'))]
per_frame = 60.0
while True:
    left = [f for f in mine if f not in set(have())]
    if not left:
        break
    spent = time.time() - T0
    if spent + per_frame * 6 > a.budget_h * 3600:
        say('TIME BUDGET reached with', len(left), 'frames left'); break
    batch = max(4, min(40, int((a.budget_h * 3600 - spent) / per_frame) - 4))
    t, before = time.time(), len(have())
    r = subprocess.run([sys.executable, '-W', 'ignore', os.path.join(BUILD, 'render.py'), FR, str(mine[0]), str(mine[-1] + 1),
                        str(step), str(a.res), str(a.spp), '--max', str(batch)], capture_output=True, text=True)
    done = len(have()) - before
    if done <= 0:
        say('render made no progress, rc', r.returncode, r.stdout[-1500:], r.stderr[-1500:]); break
    per_frame = (time.time() - t) / done
    say(f'{len(have())}/{len(mine)} frames, {per_frame:.1f} s/frame, {(time.time() - T0) / 3600:.2f} h so far')
missing = [f for f in mine if not os.path.exists(os.path.join(FR, f'f{f:05d}.png'))]
if missing:
    open(os.path.join(a.out, NAME + '-missing.txt'), 'w').write(' '.join(map(str, missing)) + '\n')
    say('MISSING', len(missing), 'frames; first', missing[:10])


def text(im, s, x, y, size, alpha, anchor='la', fill=(255, 248, 230), stroke=9):
    if alpha <= 0:
        return im
    k = im.width / 1080
    f = ImageFont.truetype(FONT, int(size * k))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((x * k, y * k), s, font=f, fill=fill + (255,), stroke_width=max(1, int(stroke * k)),
                             stroke_fill=(34, 21, 15, 255), anchor=anchor)
    if alpha < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * alpha)))
    return Image.alpha_composite(im, lay)


# Overlays exactly as kaggle_part.py: "Glow Films" at the very start, "Subscribe for more" at the end.
OV = os.path.join(os.environ.get('RUNNER_TEMP', '/tmp'), 'ov')
os.makedirs(OV, exist_ok=True)
n = 0
for f in mine:
    p = os.path.join(FR, f'f{f:05d}.png')
    if not os.path.exists(p):
        break
    im = Image.open(p).convert('RGBA')
    if f < 53:
        im = text(im, 'Glow Films', 80, 300, 64, 1 - max(0, min(1, (f - 35) / 17)), 'lm')
    if f >= 3120:
        im = text(im, 'Subscribe for more', 540, 1190, 84, max(0, min(1, (f - 3120) / 15)), 'mm', fill=(255, 255, 255), stroke=10)
    im.convert('RGB').save(os.path.join(OV, f'o{n:05d}.png'), compress_level=1)
    n += 1
if n == 0:
    raise SystemExit('NO FRAMES RENDERED')
mp4 = os.path.join(a.out, NAME + '.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(a.fps), '-i', os.path.join(OV, 'o%05d.png'), '-frames:v', str(n),
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-g', str(a.fps),
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', mp4], check=True)
say('WROTE', NAME + '.mp4', n, 'frames', os.path.getsize(mp4) // 1_000_000, 'MB', 'in', round((time.time() - T0) / 3600, 2), 'h')

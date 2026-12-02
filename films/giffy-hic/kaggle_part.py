"""Render one part of "Giffy in HIC!" (3D) on a Kaggle CPU notebook and encode it as a picture-only MP4.

Usage: python3 kaggle_part.py PART NPARTS OUTDIR FFMPEG PYTHON_WITH_BPY
The film is 54 s at 30 fps = 1620 frames (60 fps numbering, even frames 0..3238), 1080x1920, Eevee 16 samples
(the look approved in the low-res preview; Cycles does not match the toon outlines). Part k of n renders its
slice, adds the 2D overlays ("Glow Films" at the start, "Subscribe for more" at the end), and writes
OUTDIR/giffy-hic-partK.mp4. Frames it could not render in time are listed in giffy-hic-partK-missing.txt;
films/giffy-hic/build.sh refuses to finish the film if any part is short.
"""
import glob, os, subprocess, sys, time
from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
PART, NPARTS, OUT, FF, PY = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
FONT = os.path.join(HERE, 'fonts', 'Caveat-Bold.ttf')
RES, SPP, FPS = int(os.environ.get('GH_RES', '1080')), 16, 30   # GH_RES only for a local smoke test
BUDGET = float(os.environ.get('GH_BUDGET_H', '11.2')) * 3600     # Kaggle stops a session at 12 h
NAME = f'giffy-hic-part{PART}'
LOG = open(os.path.join(OUT, NAME + '-log.txt'), 'a')


def say(*x):
    s = ' '.join(map(str, x)); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()


frames = list(range(0, 3240, 2))
per = -(-len(frames) // NPARTS)
mine = frames[(PART - 1) * per: PART * per]
f0, f1 = mine[0], mine[-1] + 1
FR = '/kaggle/temp/frames'
os.makedirs(FR, exist_ok=True)
say(NAME, 'frames', len(mine), f'(60 fps numbers {f0}..{mine[-1]})', 'res', RES, 'spp', SPP)


def have():
    return [f for f in mine if os.path.exists(os.path.join(FR, f'f{f:05d}.png'))]


# Probe: one frame first, so a broken setup stops in minutes, not hours.
t = time.time()
r = subprocess.run([PY, '-W', 'ignore', os.path.join(BUILD, 'render.py'), FR, str(f0), str(f0 + 1), '2', str(RES), str(SPP)],
                   capture_output=True, text=True)
say('PROBE rc', r.returncode, round(time.time() - t, 1), 's')
if r.returncode or not have():
    say(r.stdout[-3000:], r.stderr[-3000:])
    raise SystemExit('PROBE FAILED: no frame rendered')

per_frame = 60.0
while True:
    left = [f for f in mine if f not in set(have())]
    if not left:
        break
    spent = time.time() - T0
    batch = 40
    if spent + per_frame * 8 > BUDGET:
        say('TIME BUDGET reached with', len(left), 'frames left')
        break
    batch = max(4, min(batch, int((BUDGET - spent) / per_frame) - 4))
    t = time.time(); before = len(have())
    r = subprocess.run([PY, '-W', 'ignore', os.path.join(BUILD, 'render.py'), FR, str(f0), str(f1), '2', str(RES), str(SPP),
                        '--max', str(batch)], capture_output=True, text=True)
    done = len(have()) - before
    if done <= 0:
        say('render made no progress, rc', r.returncode, r.stdout[-1500:], r.stderr[-1500:])
        break
    per_frame = (time.time() - t) / done
    say(f'{len(have())}/{len(mine)} frames, {per_frame:.1f} s/frame, '
        f'{(time.time() - T0) / 3600:.2f} h so far, about {(len(mine) - len(have())) * per_frame / 3600:.2f} h left')

missing = [f for f in mine if not os.path.exists(os.path.join(FR, f'f{f:05d}.png'))]
if missing:
    open(os.path.join(OUT, NAME + '-missing.txt'), 'w').write(' '.join(map(str, missing)) + '\n')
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


# Overlays, the same as overlay.py (no draft tag): "Glow Films" at the very start, "Subscribe for more" at the end.
OV = '/kaggle/temp/ov'
os.makedirs(OV, exist_ok=True)
n = 0
for f in mine:
    p = os.path.join(FR, f'f{f:05d}.png')
    if not os.path.exists(p):
        break                     # the video stops at the first gap; build.sh checks every part's frame count
    im = Image.open(p).convert('RGBA')
    if f < 53:
        im = text(im, 'Glow Films', 80, 300, 64, 1 - max(0, min(1, (f - 35) / 17)), 'lm')
    if f >= 3120:
        im = text(im, 'Subscribe for more', 540, 1190, 84, max(0, min(1, (f - 3120) / 15)), 'mm', fill=(255, 255, 255), stroke=10)
    im.convert('RGB').save(os.path.join(OV, f'o{n:05d}.png'), compress_level=1)
    n += 1
if n == 0:
    raise SystemExit('NO FRAMES RENDERED')
mp4 = os.path.join(OUT, NAME + '.mp4')
subprocess.run([FF, '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(OV, 'o%05d.png'), '-frames:v', str(n),
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-g', str(FPS),
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', mp4], check=True)
say('WROTE', NAME + '.mp4', n, 'frames', os.path.getsize(mp4) // 1_000_000, 'MB', 'in', round((time.time() - T0) / 3600, 2), 'h')

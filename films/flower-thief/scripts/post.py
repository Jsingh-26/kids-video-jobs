"""Post pass for 'The Flower Thief': series opening + ending titles, grade, grain, then one silent master video.

python3 post.py --frames DIR | --parts part1.mp4 part2.mp4 part3.mp4  [--out ../final/flower-thief-picture.mp4]
  * opening (film frames 1-96): starts on light, painted sun where final.py's sun_track puts it, "Glow Films"
    writes itself on by hand, fades as the camera tilts down to the yard (titles.py, Caveat OFL)
  * ending (from end_fade): yard fades to warm paper while "Jelly & Beam" writes on, then "Subscribe for more"
  * grade (lifts the grey haze: contrast, saturation, slight warm), soft vignette and fine moving grain on every frame
The sound is mixed separately (mix.py) and muxed onto this picture.
"""
import argparse, glob, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import titles as TT

CH2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--frames'); ap.add_argument('--parts', nargs='*')
ap.add_argument('--work', default=os.path.join(CH2, 'post_work'))
ap.add_argument('--out', default=os.path.join(CH2, 'final', 'flower-thief-picture.mp4'))
ap.add_argument('--grade', default="curves=master='0/0 0.06/0.04 0.5/0.51 0.9/0.94 1/1',eq=saturation=1.12,"
                                   "colorbalance=rm=0.015:bm=-0.02:rh=0.01:bh=-0.01,"
                                   "vignette=angle=PI/14,noise=alls=3:allf=t")
ap.add_argument('--only', default='', help='comma list of film frames: write titled stills to --work/check only')
ap.add_argument('--patch', help='video of re-rendered shots (flower-thief-part4.mp4), spliced over the parts')
ap.add_argument('--patch-frames', help='json list: the film frame of each patch video frame, in order')
a = ap.parse_args()
EV = json.load(open(os.path.join(CH2, 'final_events.json')))
FPS, LAST, OPEN_F, END0 = EV['fps'], EV['last'], EV['open_f'], EV['end_fade']
SUN = EV.get('sun_track')
MIR = EV.get('mirror_frames') or [0, -1]
PLINK = [e['frame'] for e in EV.get('events', []) if 'plink' in e.get('cue', '').lower()]

src = a.frames
if a.parts:                                   # unpack the Kaggle part videos into one frame folder
    src = os.path.join(a.work, 'src'); os.makedirs(src, exist_ok=True)
    start = 1
    for p in a.parts:
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-start_number', str(start), os.path.join(src, '%04d.png')], check=True)
        print('UNPACKED', p, n, 'frames from', start); start += n
frame = lambda f: os.path.join(src, f'{f:04d}.png')
if a.patch:                                    # re-rendered shots replace their frames from the parts
    fl = json.load(open(a.patch_frames))
    pd = os.path.join(a.work, 'patch'); shutil.rmtree(pd, ignore_errors=True); os.makedirs(pd)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.patch, '-start_number', '1', os.path.join(pd, '%04d.png')], check=True)
    got = sorted(glob.glob(os.path.join(pd, '[0-9]*.png')))
    if len(got) != len(fl):
        sys.exit(f'patch video has {len(got)} frames but its list has {len(fl)}')
    for i, f in enumerate(fl):
        os.replace(got[i], frame(f))
    shutil.rmtree(pd, ignore_errors=True)
    print('PATCHED', len(fl), 'frames:', fl[0], '...', fl[-1])
missing = [f for f in range(1, LAST + 1) if not os.path.exists(frame(f))]
if missing and not a.only:
    sys.exit(f'missing {len(missing)} frames, first {missing[:10]}')
W, H = Image.open(frame(1 if os.path.exists(frame(1)) else int(a.only.split(',')[0]))).size

ident = TT.Writer([('Glow Films', (255, 250, 236))], TT.caveat(int(150 * H / 1080)), W, H, W / 2, H * 0.62,
                  outline=(214, 128, 30), ow=5, glow=(255, 214, 120))
paper = np.full((H, W, 3), (255, 246, 226), np.float32) * (1 - 0.06 * np.linspace(0, 1, H)[:, None, None])
paper = Image.fromarray(paper.astype(np.uint8))
title = TT.Writer([('Jelly', (250, 122, 30)), (' & ', (110, 62, 24)), ('Beam', (255, 196, 30))],
                  TT.caveat(int(210 * H / 1080)), W, H, W / 2, H * 0.42, outline=(80, 42, 14), ow=7)
sub = TT.Writer([('Subscribe for more', (110, 62, 24))], TT.caveat(int(110 * H / 1080), 600), W, H, W / 2, H * 0.70,
                outline=(255, 246, 226), ow=2)


def opening(f, im):
    t = (f - 1) / FPS
    if SUN:
        x, y, z = SUN[f - 1]
        if z > 0:
            im = TT.sun(im, x * W, (1 - y) * H, 70 * H / 1080, t, strength=1.0)
    p_txt = TT.ease((t - 0.35) / 1.75)
    fade = 1 - TT.ease((t - 2.5) / 0.6)
    if fade > 0:
        im = ident.draw(im, p_txt, opacity=fade)
    if t < 0.35:                               # starts on light
        im = Image.blend(Image.new('RGB', (W, H), (255, 250, 236)), im, TT.ease(t / 0.35))
    return im


def ending(f, im):
    t = (f - END0) / FPS
    bg = Image.blend(im, paper, TT.ease(t / 2.4))
    out = title.draw(bg, TT.ease(t / 2.3))
    return sub.draw(out, TT.ease((t - 2.7) / 1.3))


def reflection(f, im):
    """S10 is rendered through a camera mirrored under the water: flip it, sink it into dark water, ripple it."""
    t = (f - MIR[0]) / FPS
    a = np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT)).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    amp = 2.2 * h / 1080
    dx = amp * np.sin(yy / (h / 38) + t * 5.0) + 0.6 * amp * np.sin((xx + yy) / (h / 22) - t * 3.1)
    dy = 0.5 * amp * np.sin(xx / (h / 30) + t * 4.2)
    for pf in PLINK:                              # a ring spreads from the drop
        if 0 <= f - pf < 30:
            r = (f - pf) / FPS * 0.55 * h
            d = np.hypot(xx - w * 0.5, yy - h * 0.55)
            ring = np.exp(-((d - r) / (0.03 * h)) ** 2) * (1 - (f - pf) / 30)
            dx += 6 * amp * ring * (xx - w * 0.5) / (d + 1); dy += 6 * amp * ring * (yy - h * 0.55) / (d + 1)
    xi = np.clip(xx + dx, 0, w - 1).astype(np.int32); yi = np.clip(yy + dy, 0, h - 1).astype(np.int32)
    a = a[yi, xi]
    water = np.array((46, 74, 92), np.float32)
    a = a * 0.72 + water * 0.28
    a = a * (0.92 + 0.08 * np.linspace(1, 0, h)[:, None, None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def titled(f):
    im = Image.open(frame(f)).convert('RGB')
    if MIR[0] <= f <= MIR[1]:
        return reflection(f, im)
    if f <= OPEN_F:
        return opening(f, im)
    if f >= END0:
        return ending(f, im)
    return None


if a.only:
    d = os.path.join(a.work, 'check'); os.makedirs(d, exist_ok=True)
    for f in map(int, a.only.split(',')):
        im = titled(f) or Image.open(frame(f)).convert('RGB')
        im.save(os.path.join(d, f'{f:04d}.png')); print('CHECK', f)
    sys.exit()

seq = os.path.join(a.work, 'seq'); shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
for f in range(1, LAST + 1):
    im = titled(f)
    dst = os.path.join(seq, f'{f:04d}.png')
    if im is None:
        os.symlink(os.path.abspath(frame(f)), dst)
    else:
        im.save(dst)
print('TITLES done')
os.makedirs(os.path.dirname(a.out), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(seq, '%04d.png'),
                '-vf', a.grade + ',format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                '-profile:v', 'high', '-tune', 'animation', '-movflags', '+faststart', a.out], check=True)
print('WROTE', a.out)

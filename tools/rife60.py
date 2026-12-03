#!/usr/bin/env python3
"""Make 60 fps from 30 fps with RIFE 4.25 (free, MIT; see tools/rife/README.md).

Two ways to use it:

  MP4 in, MP4 out (any 30 fps film; the sound is copied unchanged):
    python3 tools/rife60.py --in film30.mp4 --out film60.mp4 [--report report.json]

  Frame folder (a 3D film rendered on even frames only, in 60 fps numbering, before overlays are drawn):
    python3 tools/rife60.py --frames DIR --first 0 --last 3238 [--name f{:05d}.png]
    fills every odd frame f+1 between f and f+2. Frames that already exist are kept, so a part can be resumed.

Every new frame sits exactly halfway between its two neighbours, so the film keeps its length.
Hard cuts (a big jump between two frames) are never blended: the earlier frame is held instead.
The report lists the frames with the most motion: those are the ones to check for smearing
(fast slapstick hits, eyes popping, smears), with Gemini or by eye.

Runs on CPU (Kaggle CPU, GitHub runner) or on a CUDA GPU if one is there.
"""
import argparse, hashlib, json, math, os, subprocess, sys, time, urllib.request

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rife.ifnet_v4_25 import Head, IFNet  # noqa: E402

MODEL_URL = 'https://github.com/HolyWu/vs-rife/releases/download/model/flownet_v4.25.pkl'
MODEL_SHA = '6615790efd627772917205db291f51cd392528a157ecbb2ecaeec3bff8eb6de2'
MODULO = 64


def model_path():
    d = os.environ.get('RIFE_MODEL_DIR', os.path.expanduser('~/.cache/rife'))
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'flownet_v4.25.pkl')
    if not os.path.exists(p):
        print('downloading RIFE 4.25 weights', flush=True)
        urllib.request.urlretrieve(MODEL_URL, p + '.part')
        os.replace(p + '.part', p)
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if h != MODEL_SHA:
        os.remove(p)
        raise SystemExit(f'RIFE weights failed the checksum ({h}); deleted, run again')
    return p


class Rife:
    def __init__(self, w, h, threads=None):
        self.dev = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.dtype = torch.float16 if self.dev.type == 'cuda' else torch.float32
        if threads:
            torch.set_num_threads(threads)
        sd = torch.load(model_path(), map_location='cpu', mmap=True)
        sd = {k.replace('module.', ''): v for k, v in sd.items() if 'module.' in k}
        self.net = IFNet(1.0, False)
        self.net.load_state_dict(sd, strict=False)
        self.net.eval().to(self.dev, self.dtype)
        self.enc = Head()
        self.enc.load_state_dict({k.replace('encode.', ''): v for k, v in sd.items() if 'encode.' in k})
        self.enc.eval().to(self.dev, self.dtype)
        self.w, self.h = w, h
        self.pw, self.ph = math.ceil(w / MODULO) * MODULO, math.ceil(h / MODULO) * MODULO
        self.pad = (0, self.pw - w, 0, self.ph - h)
        self.div = torch.tensor([(self.pw - 1.0) / 2.0, (self.ph - 1.0) / 2.0], dtype=torch.float, device=self.dev)
        gx = torch.linspace(-1.0, 1.0, self.pw, device=self.dev).view(1, 1, 1, self.pw).expand(-1, -1, self.ph, -1)
        gy = torch.linspace(-1.0, 1.0, self.ph, device=self.dev).view(1, 1, self.ph, 1).expand(-1, -1, -1, self.pw)
        self.grid = torch.cat([gx, gy], 1)
        self.t = torch.full([1, 1, self.ph, self.pw], 0.5, dtype=self.dtype, device=self.dev)
        self.cache = {}

    def tensor(self, key, rgb):
        if key in self.cache:
            return self.cache[key]
        x = torch.from_numpy(rgb).to(self.dev).permute(2, 0, 1).unsqueeze(0).to(self.dtype) / 255.0
        x = F.pad(x, self.pad)
        f = self.enc(x)
        if len(self.cache) > 4:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = (x, f)
        return x, f

    @torch.inference_mode()
    def mid(self, k0, a, k1, b):
        x0, f0 = self.tensor(k0, a)
        x1, f1 = self.tensor(k1, b)
        out = self.net(x0, x1, self.t, self.div, self.grid, f0, f1)[:, :, :self.h, :self.w]
        return (out.clamp(0, 1)[0].permute(1, 2, 0).float().cpu().numpy() * 255.0 + 0.5).astype(np.uint8)


def small(img):
    """Tiny grey copy of a frame, for comparing frames cheaply."""
    return img[::8, ::8].mean(axis=2).astype(np.float32)


def change(a, b):
    """0..1: how different two frames are (mean absolute difference of the tiny grey copies)."""
    return float(np.abs(a - b).mean() / 255.0)


def find_cuts(ch, scene):
    """Indexes of pairs that are camera cuts. A cut is a sudden jump: much bigger than the pairs around it
    (2.5x their median, and over 0.03), or over the hard limit `scene`. Morphing across a cut makes a
    melted in-between frame (seen in the Giffy test: the 8.0 s and 33.0 s camera cuts), so cuts are held."""
    cuts = set()
    for i, c in enumerate(ch):
        near = [ch[j] for j in range(max(0, i - 3), min(len(ch), i + 4)) if j != i]
        med = float(np.median(near)) if near else 0.0
        if c > scene or (c > 0.03 and c > 2.5 * med):
            cuts.add(i)
    return cuts


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True, check=True)
    s = json.loads(out.stdout)['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(n) / float(d)


def known_cuts(a):
    return {int(x) for x in a.cuts.replace(' ', '').split(',') if x}


def plan(smalls, a, first_of_shot):
    """Decide, for each pair of neighbouring frames, what goes between them: 'hold', 'cut' or 'blend'."""
    ch = [change(x, y) for x, y in zip(smalls, smalls[1:])]
    cuts = find_cuts(ch, a.scene) | {i for i in range(len(ch)) if first_of_shot(i) in known_cuts(a)}
    return ch, ['cut' if i in cuts else 'hold' if c < 1e-4 else 'blend' for i, c in enumerate(ch)]


def report(rf, ch, what, t0, out_fps, extra):
    el = time.time() - t0
    blends = [i for i, w in enumerate(what) if w == 'blend']
    top = sorted(((ch[i], 2 * i + 1) for i in blends), reverse=True)[:12]
    r = {'device': rf.dev.type, 'seconds': round(el, 1), 's_per_new_frame': round(el / max(1, len(blends)), 3),
         'new_frames_blended': len(blends), 'held_still': what.count('hold'),
         'cuts_held_at_frame_60fps': [2 * i + 1 for i, w in enumerate(what) if w == 'cut'],
         'most_motion_check_these': [{'frame_60fps': f, 'time_s': round(f / out_fps, 3), 'change': round(c, 4)}
                                     for c, f in top]}
    r.update(extra)
    return r


def run_mp4(a):
    w, h, fps = probe(a.inp)
    if abs(fps - 30) > 0.05:
        print(f'note: input is {fps:.3f} fps, output will be {2 * fps:.3f} fps', flush=True)
    size = w * h * 3

    def frames():
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.inp, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE)
        while True:
            buf = dec.stdout.read(size)
            if len(buf) < size:
                break
            yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        dec.wait()
        if dec.returncode:
            raise SystemExit('ffmpeg could not read the input')

    smalls = [small(f) for f in frames()]                       # pass 1: find the cuts
    ch, what = plan(smalls, a, lambda i: i + 1)
    rf = Rife(w, h, a.threads)
    has_audio = bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                                     '-of', 'csv=p=0', a.inp], capture_output=True, text=True).stdout.strip())
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
           '-r', f'{2 * fps:.6f}', '-i', '-']
    if has_audio:
        cmd += ['-i', a.inp, '-map', '0:v', '-map', '1:a', '-c:a', 'copy']
    cmd += ['-c:v', 'libx264', '-preset', a.preset, '-crf', str(a.crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0, prev = time.time(), None
    for i, cur in enumerate(frames()):                          # pass 2: write 60 fps
        if prev is not None:
            mid = rf.mid(i - 1, prev, i, cur) if what[i - 1] == 'blend' else prev
            enc.stdin.write(mid.tobytes())
        enc.stdin.write(cur.tobytes())
        prev = cur
        if i and i % 100 == 0:
            print(f'{i}/{len(smalls)} frames, {(time.time() - t0) / i:.2f} s each', flush=True)
    enc.stdin.write(prev.tobytes())                             # last frame held, so 2N frames = same length
    enc.stdin.close(); enc.wait()
    if enc.returncode:
        raise SystemExit('ffmpeg could not write the output')
    return report(rf, ch, what, t0, 2 * fps, {'input_frames': len(smalls), 'output_frames': 2 * len(smalls)})


def run_frames(a):
    from PIL import Image
    path = lambda f: os.path.join(a.frames, a.name.format(f))
    load = lambda f: np.asarray(Image.open(path(f)).convert('RGB'))
    evens = list(range(a.first, a.last + 1, 2))
    missing = [f for f in evens if not os.path.exists(path(f))]
    if missing:
        raise SystemExit(f'{len(missing)} rendered frames missing, first {missing[:5]}')
    smalls = [small(load(f)) for f in evens]
    ch, what = plan(smalls, a, lambda i: evens[i + 1])
    w, h = Image.open(path(evens[0])).size
    rf = Rife(w, h, a.threads)
    t0, made = time.time(), 0
    for i, (f0, f1) in enumerate(zip(evens, evens[1:])):
        target = path(f0 + 1)
        if os.path.exists(target):
            continue
        A = load(f0)
        mid = rf.mid(f0, A, f1, load(f1)) if what[i] == 'blend' else A
        Image.fromarray(mid).save(target + '.tmp.png')
        os.replace(target + '.tmp.png', target)
        made += 1
        if made % 50 == 0:
            print(f'{made} new frames, {(time.time() - t0) / made:.2f} s each', flush=True)
    # The last rendered frame has no partner: hold it one more frame so the film keeps its length.
    if not os.path.exists(path(a.last + 1)):
        Image.open(path(evens[-1])).save(path(a.last + 1))
    r = report(rf, ch, what, t0, 60.0, {'written': made})
    for x in r['most_motion_check_these']:                    # in frame mode the numbers are the real 60 fps names
        x['frame_60fps'] = evens[0] + x['frame_60fps']
    r['cuts_held_at_frame_60fps'] = [evens[0] + f for f in r['cuts_held_at_frame_60fps']]
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--in', dest='inp'); p.add_argument('--out')
    p.add_argument('--frames'); p.add_argument('--first', type=int); p.add_argument('--last', type=int)
    p.add_argument('--name', default='f{:05d}.png')
    p.add_argument('--scene', type=float, default=0.15, help='change above this is always a cut: hold, never blend')
    p.add_argument('--cuts', default='', help='known cuts, comma-separated: 30 fps input frame numbers (MP4) or 60 fps frame numbers of the first frame of each new shot (frames)')
    p.add_argument('--crf', type=int, default=16); p.add_argument('--preset', default='slow')
    p.add_argument('--threads', type=int); p.add_argument('--report')
    a = p.parse_args()
    if a.frames:
        stats = run_frames(a)
    elif a.inp and a.out:
        stats = run_mp4(a)
    else:
        p.error('give --in and --out, or --frames --first --last')
    print(json.dumps(stats, indent=1))
    if a.report:
        json.dump(stats, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()

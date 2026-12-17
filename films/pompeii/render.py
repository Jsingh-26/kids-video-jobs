"""Draw Lost Worlds film 1 (Pompeii: The Last Day, Hour by Hour), 1920x1080, 24 fps, picture only.

  python3 render.py plan N            -> JSON list of N chunks [{"i", "f0", "f1"}] split at shot starts, balanced by frames
  python3 render.py chunk F0 F1 OUT   -> draws frames F0..F1-1 to OUT (near-lossless H.264), using every CPU
  python3 render.py info              -> duration, frames, title and hour card times (JSON)
Run from films/pompeii/. The voice timings in src/narration.words.json decide every cut (see src/myth.py).
"""
import json, math, os, subprocess, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'src'))
FPS = 24
SEG = 96


def _work(args):
    idx, f0, f1, tmp = args
    import numpy as np
    import ink2, myth
    path = f'{tmp}/seg_{idx:05d}.mp4'
    if os.path.exists(path + '.done'):
        return idx, 0.0
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12',
                          '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        ink2.BOIL = f // 2
        p.stdin.write(np.asarray(ink2.to_image(myth.frame_at(f / FPS)).convert('RGB'), dtype=np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError(f'ffmpeg failed on segment {idx}')
    open(path + '.done', 'w').write('ok')
    return idx, time.time() - t0


def main():
    import myth
    T = myth.timing()
    N = math.ceil(T.DUR * FPS)
    cmd = sys.argv[1]
    if cmd == 'info':
        print(json.dumps({'dur': T.DUR, 'frames': N, 'real_voice': T.real, 'k_real': T.k_real,
                          'title': T.title_start(), 'cards': {v: T.card_start(k) for k, v in myth.CHAPTERS.items()},
                          'handoff': T.ps(myth.HANDOFF)}))
    elif cmd == 'plan':
        n = int(sys.argv[2])
        starts = sorted(set(int(round(s.start * FPS)) for s in myth.film()))
        cuts = [0]
        for j in range(1, n):
            target = N * j / n
            c = min(starts, key=lambda s: abs(s - target))
            if c > cuts[-1]:
                cuts.append(c)
        cuts.append(N)
        print(json.dumps([{'i': i, 'f0': a, 'f1': b} for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]))
    elif cmd == 'chunk':
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        tmp = out + '.segs'
        os.makedirs(tmp, exist_ok=True)
        myth.film()
        jobs = [(i, a, min(a + SEG, f1), tmp) for i, a in enumerate(range(f0, f1, SEG))]
        t0 = time.time()
        with Pool(os.cpu_count() or 2) as pool:
            for k, (idx, dt) in enumerate(pool.imap_unordered(_work, jobs)):
                if k % 10 == 0:
                    print(f'{k + 1}/{len(jobs)} segments, {time.time() - t0:.0f} s', flush=True)
        with open(f'{tmp}/list.txt', 'w') as fh:
            for i, _, _, _ in jobs:
                fh.write(f"file 'seg_{i:05d}.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt',
                        '-c', 'copy', out], check=True)
        print(f'frames {f0}-{f1} ({f1 - f0}) in {time.time() - t0:.0f} s on {os.cpu_count()} CPUs '
              f'= {(time.time() - t0) * (os.cpu_count() or 1) / max(1, f1 - f0):.2f} cpu-s/frame', flush=True)
        subprocess.run(['rm', '-rf', tmp])


if __name__ == '__main__':
    main()

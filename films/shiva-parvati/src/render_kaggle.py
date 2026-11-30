"""Render the picture of What Do You See? (Shiva and Parvati) (no sound) -> OUT_MP4. Same steps as the approved render."""
import sys, os, subprocess, math, time
from multiprocessing import Pool
import numpy as np

FPS = 24
FF = os.environ.get('FFMPEG', 'ffmpeg')
SEG = os.environ.get('SEG_DIR', 'render')
OUT_MP4 = os.environ.get('OUT_MP4', 'video_raw.mp4')


def work(args):
    idx, f0, f1 = args
    import ink2
    from stt import frame_at
    from ink2 import to_image
    path = f'{SEG}/seg_{idx:03d}.mp4'
    if os.path.exists(path + '.done'):
        return idx
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                          '-crf', '12', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        ink2.BOIL = f // 2
        im = to_image(frame_at(f / FPS)).convert('RGB')
        p.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise SystemExit(f'ffmpeg failed on segment {idx}')
    open(path + '.done', 'w').write('ok')
    print(f'seg {idx} frames {f0}-{f1} {time.time() - t0:.0f}s', flush=True)
    return idx


if __name__ == '__main__':
    import film_sp as film
    os.makedirs(SEG, exist_ok=True)
    N = math.ceil(film.DUR * FPS)
    CH = 96
    only = [int(x) for x in sys.argv[1:]]
    jobs = [(i, a, min(a + CH, N)) for i, a in enumerate(range(0, N, CH))]
    if only:
        jobs = [j for j in jobs if j[0] in only]
    print('frames', N, 'segments', len(jobs), 'cpus', os.cpu_count(), flush=True)
    with Pool(max(1, os.cpu_count() or 4)) as pool:
        for _ in pool.imap_unordered(work, jobs):
            pass
    if only:
        sys.exit(0)
    with open(f'{SEG}/list.txt', 'w') as fh:
        for i, _, _ in jobs:
            fh.write(f"file '{os.path.abspath(SEG)}/seg_{i:03d}.mp4'\n")
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{SEG}/list.txt',
                    '-c', 'copy', OUT_MP4], check=True)
    print('done', OUT_MP4, os.path.getsize(OUT_MP4) // 1_000_000, 'MB', flush=True)

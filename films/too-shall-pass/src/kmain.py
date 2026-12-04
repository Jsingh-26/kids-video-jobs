"""Draw every frame of This Too Shall Pass (1920x1080, 24 fps), encode the picture (no sound), then the
cover and the captions. Env: TP_OUT (folder for you-get-how-you-see.mp4, cover.jpg, cover.png, .en.srt),
TP_TEST (optional: draw only the first N frames), FFMPEG."""
import os, sys, math, time, shutil, subprocess
from multiprocessing import Pool
OUT = os.environ['TP_OUT']; FPS = 24; R = os.path.join(os.getcwd(), 'render'); FF = os.environ.get('FFMPEG', 'ffmpeg')
NAME = 'too-shall-pass'


def work(args):
    idx, f0, f1 = args
    import numpy as np, ink2
    from stt import frame_at
    from ink2 import to_image
    path = f'{R}/seg_{idx:03d}.mp4'
    if os.path.exists(path + '.done'):
        return idx
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12',
                          '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        ink2.BOIL = f // 2
        p.stdin.write(np.asarray(to_image(frame_at(f / FPS)).convert('RGB'), dtype=np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError(f'ffmpeg failed on segment {idx}')
    open(path + '.done', 'w').write('ok')
    print(f'seg {idx} frames {f0}-{f1} {time.time() - t0:.0f}s', flush=True)
    return idx


if __name__ == '__main__':
    import film_ts as film
    os.makedirs(R, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    N = math.ceil(film.DUR * FPS)
    if os.environ.get('TP_TEST'):
        N = min(N, int(os.environ['TP_TEST']))
    jobs = [(i, a, min(a + 96, N)) for i, a in enumerate(range(0, N, 96))]
    print('frames', N, 'segments', len(jobs), 'cpus', os.cpu_count(), flush=True)
    t0 = time.time()
    with Pool(os.cpu_count() or 2) as pool:
        for _ in pool.imap_unordered(work, jobs):
            pass
    with open(f'{R}/list.txt', 'w') as fh:
        for i, _, _ in jobs:
            fh.write(f"file 'seg_{i:03d}.mp4'\n")
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{R}/list.txt', '-c', 'copy',
                    '-movflags', '+faststart', f'{OUT}/{NAME}.mp4'], check=True)
    print('picture done in', round(time.time() - t0), 's', flush=True)
    env = dict(os.environ, COVER_PNG=f'{OUT}/cover.png', COVER_JPG=f'{OUT}/cover.jpg', SRT_OUT=f'{OUT}/{NAME}.en.srt')
    for step in ('cover_ts.py', 'srt_tp.py'):
        subprocess.run([sys.executable, step], check=True, env=env)
    shutil.rmtree(R, ignore_errors=True)
    print('WROTE', NAME + '.mp4, cover.jpg, ' + NAME + '.en.srt', flush=True)

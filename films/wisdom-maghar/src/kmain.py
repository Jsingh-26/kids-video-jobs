"""Kaggle side of The Last Journey to Maghar: draw every frame, encode, then the cover and captions."""
import os, sys, math, time, shutil, subprocess
from multiprocessing import Pool
W = os.environ['MG_OUT']; FPS = 24; R = os.path.join(os.getcwd(), 'render'); FF = os.environ.get('MG_FFMPEG', 'ffmpeg')
def work(args):
    idx, f0, f1 = args
    import numpy as np, ink2
    from stt_mg import frame_at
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
    import film_mg as film
    os.makedirs(R, exist_ok=True); os.makedirs('mix', exist_ok=True)
    N = math.ceil(film.DUR * FPS)
    if os.environ.get('MG_TEST'):
        N = min(N, int(os.environ['MG_TEST']))
    jobs = [(i, a, min(a + 96, N)) for i, a in enumerate(range(0, N, 96))]
    print('frames', N, 'segments', len(jobs), 'cpus', os.cpu_count(), flush=True)
    with Pool(os.cpu_count() or 4) as pool:
        for _ in pool.imap_unordered(work, jobs):
            pass
    with open(f'{R}/list.txt', 'w') as fh:
        for i, _, _ in jobs:
            fh.write(f"file 'seg_{i:03d}.mp4'\n")
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{R}/list.txt', '-c', 'copy',
                    '-movflags', '+faststart', f'{W}/wisdom-maghar.mp4'], check=True)
    shutil.copy('narration.words.json', 'mix/narration.words.json')
    subprocess.run([sys.executable, 'cover_mg.py'], check=True)
    subprocess.run([sys.executable, 'srt_mg.py'], check=True)
    shutil.copy('mix/cover.jpg', f'{W}/cover.jpg')
    shutil.copy('mix/the-last-journey-to-maghar.en.srt', f'{W}/wisdom-maghar.en.srt')
    print('WROTE wisdom-maghar.mp4, cover.jpg, wisdom-maghar.en.srt', flush=True)

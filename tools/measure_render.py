#!/usr/bin/env python3
"""Time a sample of a 2D film drawn on the GitHub Actions runner, compare it with the Kaggle render, and
project the minutes a full film and a month of daily films would take.

Env: FILM (folder under films/ with render.sh), FRAMES (sample size), KERNEL (Kaggle notebook with the
same film's render), FULL_FRAMES (frames in the full film; read from the Kaggle render when it is there).
"""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREE = 2000   # GitHub Actions minutes a month on the free plan (private repos)


def out(text):
    print(text, flush=True)
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        open(p, 'a').write(text + '\n')


def main():
    film, n, kernel = os.environ['FILM'], int(os.environ['FRAMES']), os.environ.get('KERNEL', '')
    work = os.path.join(ROOT, 'work'); mine = os.path.join(work, 'render-out')
    os.makedirs(mine, exist_ok=True)
    env = dict(os.environ, WORK=work, RENDER_OUT=mine, SAMPLE_FRAMES=str(n))
    for k in ('KAGGLE_KEY', 'KAGGLE_API_TOKEN'):
        env.pop(k, None)
    t0 = time.time()
    r = subprocess.run(['bash', os.path.join(ROOT, 'films', film, 'render.sh')], env=env)
    secs = time.time() - t0
    if r.returncode:
        sys.exit(f'render.sh failed after {secs / 60:.1f} minutes')
    full = int(os.environ.get('FULL_FRAMES') or 0)
    ref = os.path.join(work, 'kaggle-reference')
    have_ref = False
    if kernel:
        kid = kernel if '/' in kernel else 'jsingh2602/' + kernel
        st = subprocess.run(['kaggle', 'kernels', 'status', kid], capture_output=True, text=True).stdout.lower()
        if 'complete' in st:
            os.makedirs(ref, exist_ok=True)
            subprocess.run(['kaggle', 'kernels', 'output', kid, '-p', ref], check=True, capture_output=True)
            have_ref = True
            pic = [f for f in os.listdir(ref) if f.endswith('.mp4')][0]
            fr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                                 'stream=nb_read_packets', '-of', 'csv=p=0', os.path.join(ref, pic)],
                                capture_output=True, text=True).stdout.strip()
            full = full or int(fr)
        else:
            out(f'Kaggle render {kid} has not finished, so no comparison this time.')
    per = secs / n
    out(f'### Timing on the Actions runner ({os.cpu_count()} CPUs)')
    out(f'- {n} frames drawn and encoded in {secs / 60:.1f} minutes ({per:.2f} s a frame, setup included).')
    if full:
        mins = per * full / 60 + 3      # + setup, sound mix and upload
        out(f'- Full film ({full} frames): about {mins:.0f} minutes.')
        out(f'- One film a day for 30 days: about {mins * 30:.0f} minutes, against {FREE} free a month.')
        out(f'- Films a month that fit in {FREE} free minutes: about {int(FREE // mins)}.')
    if have_ref:
        others = [f for f in os.listdir(mine) if f.endswith(('.jpg', '.srt'))]
        rc = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'compare_renders.py'), '--frames', str(n),
                             mine, ref, pic] + others).returncode
        sys.exit(rc)


if __name__ == '__main__':
    main()

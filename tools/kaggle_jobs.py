"""Queue, start and collect Kaggle GPU render jobs. Runs inside GitHub Actions.

  python3 tools/kaggle_jobs.py add <kernel.py> [job]    queue a job (kernel file is in this repo;
                                                       job name defaults to the file's name)
  python3 tools/kaggle_jobs.py tick                    collect finished jobs, start queued ones

Each job is jobs/<job>.json on main. A job's kernel runs as the private Kaggle notebook
kids-<job> on GPU (or CPU when the kernel's first lines say '# kaggle: cpu'). When it finishes, everything it left in /kaggle/working (plus its log) is
committed to branch renders/<job>; mp4 files over 90 MB are split into parts first.
Needs KAGGLE_USERNAME and KAGGLE_KEY (or KAGGLE_API_TOKEN) and GH_TOKEN in the environment.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.path.join(ROOT, 'jobs')
USER = os.environ.get('KAGGLE_USERNAME', 'jsingh2602')
MAX_RUNNING = int(os.environ.get('KAGGLE_MAX_RUNNING', '2'))   # Kaggle allows 2 GPU sessions
MAX_FILE = 90 * 1024 * 1024                                     # GitHub refuses files over 100 MB
REPO = os.environ.get('GITHUB_REPOSITORY', 'Jsingh-26/kids-video-jobs')


def run(*cmd, check=True, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if check and r.returncode:
        msg = (r.stderr or r.stdout).strip()[-800:]
        for secret in (os.environ.get('GH_TOKEN'), os.environ.get('KAGGLE_KEY'),
                       os.environ.get('KAGGLE_API_TOKEN')):
            if secret:
                msg = msg.replace(secret, '***')
        raise RuntimeError(f'{cmd[0]} {cmd[1] if len(cmd) > 1 else ""} failed: {msg}')
    return r.stdout.strip()


def slug(job):
    return 'kids-' + job


def load(job):
    return json.load(open(os.path.join(JOBS, job + '.json')))


def save(job, d):
    d['updated'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    json.dump(d, open(os.path.join(JOBS, job + '.json'), 'w'), indent=1)
    open(os.path.join(JOBS, job + '.json'), 'a').write('\n')


def all_jobs():
    if not os.path.isdir(JOBS):
        return []
    return sorted(f[:-5] for f in os.listdir(JOBS) if f.endswith('.json'))


def add(kernel, job=None):
    job = job or re.sub(r'[^a-z0-9-]+', '-', os.path.basename(kernel).rsplit('.', 1)[0].lower()).strip('-')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,40}', job):
        sys.exit('Job names use lower-case letters, digits and hyphens only.')
    if not os.path.isfile(os.path.join(ROOT, kernel)):
        sys.exit(f'No kernel file {kernel} in the repo.')
    os.makedirs(JOBS, exist_ok=True)
    if os.path.exists(os.path.join(JOBS, job + '.json')) and load(job)['status'] in ('queued', 'running'):
        print('ALREADY', load(job)['status'], job); return
    gpu = '# kaggle: cpu' not in open(os.path.join(ROOT, kernel)).read(400)
    save(job, {'job': job, 'kernel': kernel, 'slug': f'{USER}/{slug(job)}', 'status': 'queued', 'gpu': gpu})
    print('QUEUED', job)


def push(job, d):
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(os.path.join(ROOT, d['kernel']), os.path.join(t, 'kernel.py'))
        gpu = d.get('gpu', True)
        meta = {'id': f'{USER}/{slug(job)}', 'title': slug(job), 'code_file': 'kernel.py',
                'language': 'python', 'kernel_type': 'script', 'is_private': True,
                'enable_gpu': gpu, 'enable_internet': True,
                'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []}
        if gpu:
            meta['machine_shape'] = 'NvidiaTeslaT4'
        json.dump(meta, open(os.path.join(t, 'kernel-metadata.json'), 'w'))
        cmd = ['kaggle', 'kernels', 'push', '-p', t]
        if gpu and 'accelerator' in run('kaggle', 'kernels', 'push', '--help', check=False):
            cmd += ['--accelerator', 'NvidiaTeslaT4']
        out = run(*cmd)
    print(out)
    if 'error' in out.lower() and 'successfully' not in out.lower():
        raise RuntimeError(out)


def status(d):
    out = run('kaggle', 'kernels', 'status', d['slug'], check=False).lower()
    for s in ('complete', 'error', 'cancel', 'running', 'queued'):
        if s in out:
            return s
    return 'unknown: ' + out[-200:]


def split(path, outdir):
    name = os.path.basename(path)
    if os.path.getsize(path) <= MAX_FILE:
        shutil.copy(path, outdir); return [name]
    if not name.endswith('.mp4'):
        print('SKIPPED (too big, not mp4):', name); return []
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    probe = subprocess.run([ff, '-i', path], capture_output=True, text=True).stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', probe).groups()
    dur = int(h) * 3600 + int(m) * 60 + float(s)
    seg = max(5, int(dur * MAX_FILE / os.path.getsize(path) * 0.8))
    stem = name[:-4]
    subprocess.run([ff, '-v', 'error', '-i', path, '-c', 'copy', '-map', '0', '-f', 'segment',
                    '-segment_time', str(seg), '-reset_timestamps', '1',
                    os.path.join(outdir, f'{stem}.part%03d.mp4')], check=True)
    parts = sorted(p for p in os.listdir(outdir) if p.startswith(stem + '.part'))
    open(os.path.join(outdir, stem + '.parts.txt'), 'w').write(
        'ffconcat version 1.0\n' + ''.join(f"file '{p}'\n" for p in parts))
    return parts


def deliver(job, d):
    with tempfile.TemporaryDirectory() as t:
        got = os.path.join(t, 'got'); os.makedirs(got)
        run('kaggle', 'kernels', 'output', d['slug'], '-p', got, '-o')
        repo = os.path.join(t, 'repo'); dest = os.path.join(repo, 'renders', job)
        os.makedirs(dest)
        files = []
        for root, _, names in os.walk(got):
            for n in names:
                files += split(os.path.join(root, n), dest)
        token = os.environ['GH_TOKEN']
        run('git', 'init', '-q', '-b', f'renders/{job}', repo)
        run('git', '-C', repo, 'add', '-A')
        run('git', '-C', repo, '-c', 'user.name=github-actions[bot]', '-c',
            'user.email=41898282+github-actions[bot]@users.noreply.github.com',
            'commit', '-q', '-m', f'Render output: {job} ({d["status_kaggle"]})')
        run('git', '-C', repo, 'push', '-q', '-f',
            f'https://x-access-token:{token}@github.com/{REPO}.git', f'HEAD:refs/heads/renders/{job}')
    return files


def tick():
    jobs = {j: load(j) for j in all_jobs()}
    for job, d in jobs.items():
        if d['status'] != 'running':
            continue
        s = status(d)
        print(job, '->', s)
        if s in ('complete', 'error', 'cancel'):
            d['status_kaggle'] = s
            try:
                d['files'] = deliver(job, d)
                d['branch'] = f'renders/{job}'
                d['status'] = 'done' if s == 'complete' else 'failed'
            except Exception as e:  # keep the job so the next tick retries the download
                d['note'] = f'download failed, will retry: {e}'[:500]
            save(job, d)
    running = sum(d['status'] == 'running' and d.get('gpu', True) for d in jobs.values())
    for job, d in jobs.items():
        if d['status'] != 'queued' or (d.get('gpu', True) and running >= MAX_RUNNING):
            continue
        try:
            push(job, d)
            d.update(status='running', started=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
            d.pop('note', None); running += d.get('gpu', True)
        except Exception as e:
            d['note'] = f'start refused, will retry: {e}'[:500]
        save(job, d)
    active = sum(d['status'] in ('running', 'queued') for d in jobs.values())
    print('ACTIVE', active)
    if os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write(f'active={active}\n')


if __name__ == '__main__':
    if sys.argv[1:2] == ['add']:
        add(*sys.argv[2:4])
    elif sys.argv[1:2] == ['tick']:
        tick()
    else:
        sys.exit(__doc__)

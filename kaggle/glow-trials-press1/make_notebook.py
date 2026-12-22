#!/usr/bin/env python3
"""Build kaggle/glow-trials-press1/glow-trials-press1-part{1,2}.ipynb from films/glow-trials-press1 (readable source).
Run by "Start Kaggle render" just before it pushes the notebooks, so the repo keeps one copy of the source.

Glow Films trials, press 1 (Dec 22): two private Kaggle notebooks on GPU T4 x2, started together by one press.
  part1 = Run A: the Bronze Age ship scene (Blender 5.3 Cycles, OptiX + OIDN): speed test, route 3 keyframes, sea-and-sky plates.
  part2 = Run B: route 2, Wan 2.2 TI2V-5B image-to-video clips from a ship still rendered in the same notebook.
Each stops itself at its own time budget (BUDGET_H below, Kaggle's hard limit is 12 h) and keeps everything finished so far.
Outputs stay in the private notebooks' output (/kaggle/working); nothing is pushed anywhere. The notebooks hold no keys.
"""
import base64, io, json, os, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'films', 'glow-trials-press1')
NAME = 'glow-trials-press1'
BUDGET_H = {1: 5.0, 2: 5.0}
FILES = sorted(['common.py', 'run_a.py', 'run_b.py', 'wan_clips.py'] +
               ['scene/' + f for f in os.listdir(os.path.join(SRC, 'scene')) if f.endswith('.py')])

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w:xz') as t:
    for f in FILES:
        data = open(os.path.join(SRC, f), 'rb').read()
        ti = tarfile.TarInfo(f)
        ti.size, ti.mtime = len(data), 0
        t.addfile(ti, io.BytesIO(data))
BLOB = base64.b64encode(buf.getvalue()).decode()


def script(part):
    run = {1: 'run_a.py', 2: 'run_b.py'}[part]
    what = {1: 'Run A: ship scene speed test, route 3 keyframes, sea-and-sky plates (Blender Cycles on both T4s)',
            2: 'Run B: Wan 2.2 TI2V-5B image-to-video clips from a ship still rendered here (one T4, fp16)'}[part]
    return f'''# Glow Films trials, press 1, part {part}: {what}.
# Built by kaggle/{NAME}/make_notebook.py from films/{NAME} in kids-video-jobs. Accelerator GPU T4 x2, Internet on.
# Stops itself after {BUDGET_H[part]} h and keeps what is done. Holds no keys; installs public packages and downloads public
# model weights only. Everything it makes stays in this private notebook's output.
import base64, io, os, subprocess, sys, tarfile, time
T0 = time.time()
S = '/kaggle/temp/{NAME}'
os.makedirs(S, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode({BLOB!r})), mode='r:xz').extractall(S)
env = dict(os.environ, PRESS1_T0=str(T0), PYTHONUNBUFFERED='1')
p = subprocess.run([sys.executable, S + '/{run}', '{BUDGET_H[part]}'], env=env)
print(sorted(os.listdir('/kaggle/working')))
if p.returncode:
    raise SystemExit('stopped with an error, see /kaggle/working/log.txt')
'''


def notebook(src):
    return {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [],
                       'source': src.splitlines(keepends=True)}],
            'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                         'language_info': {'name': 'python'}},
            'nbformat': 4, 'nbformat_minor': 4}


for k in (1, 2):
    path = os.path.join(HERE, f'{NAME}-part{k}.ipynb')
    json.dump(notebook(script(k)), open(path, 'w'), indent=0)
    print('WROTE', os.path.relpath(path, ROOT), len(BLOB) // 1000, 'KB of source')

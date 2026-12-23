#!/usr/bin/env python3
"""Build kaggle/glow-trials-press1b/glow-trials-press1b-part1.ipynb from films/glow-trials-press1 (readable source, shared
with press 1: nothing is copied). Run by "Start Kaggle render" just before it pushes the notebook.

Glow Films trials, press 1b (Dec 22): Run B again, alone, after press 1's Wan clips all failed on a device mix-up
(CPU prompt embeddings under model CPU offload). One private Kaggle notebook on GPU T4 x2 (one T4 used):
  part1 = Run B: renders the ship still, then Wan 2.2 TI2V-5B image-to-video clips with the fixed wan_clips.py
          (832x480 49 frames first, then 1280x704 25 and 49 frames; gpu_split, group_offload, sequential in turn).
It stops itself after BUDGET_H hours and keeps everything finished so far. A new pack name so the queue starts it fresh
(press 1's kernels are complete, and a queued rerun of a complete film is skipped).
Outputs stay in the private notebook's output (/kaggle/working); nothing is pushed anywhere. The notebook holds no keys.
"""
import base64, io, json, os, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'films', 'glow-trials-press1')
NAME = 'glow-trials-press1b'
BUDGET_H = 3.0
FILES = sorted(['common.py', 'run_b.py', 'wan_clips.py'] +
               ['scene/' + f for f in os.listdir(os.path.join(SRC, 'scene')) if f.endswith('.py')])

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w:xz') as t:
    for f in FILES:
        data = open(os.path.join(SRC, f), 'rb').read()
        ti = tarfile.TarInfo(f)
        ti.size, ti.mtime = len(data), 0
        t.addfile(ti, io.BytesIO(data))
BLOB = base64.b64encode(buf.getvalue()).decode()

SCRIPT = f'''# Glow Films trials, press 1b, part 1: Run B again: Wan 2.2 TI2V-5B image-to-video clips from a ship still rendered here
# (one T4, fp16), with the device fix and the gpu_split -> group_offload -> sequential fallbacks.
# Built by kaggle/{NAME}/make_notebook.py from films/glow-trials-press1 in kids-video-jobs. Accelerator GPU T4 x2, Internet on.
# Stops itself after {BUDGET_H} h and keeps what is done. Holds no keys; installs public packages and downloads public
# model weights only. Everything it makes stays in this private notebook's output.
import base64, io, os, subprocess, sys, tarfile, time
T0 = time.time()
S = '/kaggle/temp/{NAME}'
os.makedirs(S, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode({BLOB!r})), mode='r:xz').extractall(S)
env = dict(os.environ, PRESS1_T0=str(T0), PYTHONUNBUFFERED='1')
p = subprocess.run([sys.executable, S + '/run_b.py', '{BUDGET_H}'], env=env)
print(sorted(os.listdir('/kaggle/working')))
if p.returncode:
    raise SystemExit('stopped with an error, see /kaggle/working/log.txt')
'''

nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [],
                 'source': SCRIPT.splitlines(keepends=True)}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                   'language_info': {'name': 'python'}},
      'nbformat': 4, 'nbformat_minor': 4}
path = os.path.join(HERE, f'{NAME}-part1.ipynb')
json.dump(nb, open(path, 'w'), indent=0)
print('WROTE', os.path.relpath(path, ROOT), len(BLOB) // 1000, 'KB of source')

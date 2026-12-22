#!/usr/bin/env python3
"""Build ship-dusk-rehearsal-part1.ipynb: a rehearsal for one lifelike 8-second ship shot, not the film.

It renders 8 frames of the real scene at two sample levels with Blender 5.3 Cycles on Kaggle's two T4s and
writes seconds per frame, memory and noise to /kaggle/working/rehearsal.json, so the final render can be
sized to fit one session. Everything is made from the code in src/: no downloads but public packages, no keys.
"""
import base64, io, json, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(HERE + '/src')): z.writestr(zipfile.ZipInfo(n), open(f'{HERE}/src/{n}', 'rb').read(), zipfile.ZIP_DEFLATED)
CODE = '''# Rehearsal for a lifelike ship shot: Blender 5.3 Cycles on 2x T4 (Kaggle).
import base64, io, json, os, re, subprocess, time, zipfile
K = os.path.isdir('/kaggle')
T, W = ('/kaggle/temp', '/kaggle/working') if K else ('/tmp/reh_t', '/tmp/reh_w')
os.makedirs(T, exist_ok=True); os.makedirs(W, exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode('@@SRC@@'))).extractall(T)
def sh(c, t=1800): return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, cwd=T)
gpu = sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader').stdout.strip()
print('GPU', gpu, flush=True); t0 = time.time()
sh('pip -q install uv')
r = sh(f'uv venv -q -p 3.13 v && uv pip install -q -p v/bin/python bpy==5.3.0 numpy scipy pillow OpenEXR')
print('installed', round(time.time() - t0), 's', r.stderr[-400:], flush=True)
PY = 'v/bin/python -W ignore '
# 1. make the data the picture needs: cloth, ship motion, sky, foam
t = time.time(); J = {n: subprocess.Popen(PY + n, shell=True, cwd=T, stdout=open(f'{T}/{n}.log', 'w'), stderr=subprocess.STDOUT) for n in ('sailsim.py', 'motion.py', 'bakesky.py')}
bad = [n for n, p in J.items() if p.wait()]
r = sh(PY + 'sea.py'); bad += ['sea.py'] if r.returncode else []
print('data made in', round(time.time() - t), 's', 'FAILED: ' + str(bad) + r.stdout[-800:] if bad else '', flush=True)
out = {'gpu': gpu, 'data_seconds': round(time.time() - t)}
# 2. render: both cards at once
def job(tag, w, h, spp, frames, dev, g): return tag, subprocess.Popen(f'{PY} scene.py {T}/{tag} {w} {h} {spp} {frames} exr=2 dev={dev} gpu={g}', shell=True, cwd=T, stdout=open(f'{T}/{tag}.log', 'w'), stderr=subprocess.STDOUT)
def done(j):
    tag, p = j; p.wait(); s = open(f'{T}/{tag}.log', errors='ignore').read(); m = re.findall(r'FRAME (\\d+) set ([\\d.]+)s render ([\\d.]+)s', s); mem = [float(a) * (1024 if u == 'G' else 1) for a, u in re.findall(r'Mem: ?([\\d.]+)([MG])', s)]
    for f, _, _ in m: sh(f'{PY} post.py {T}/{tag}_{int(f):04d}.exr {W}/{tag}_{int(f):04d}.png frame={f}')
    r = {'frames': [[int(f), float(a), float(b)] for f, a, b in m], 'peak_mem_mb': max(mem) if mem else None}
    if not m: r['error'] = s[-1500:]
    print(tag, json.dumps(r), flush=True); return r
if 'Tesla' in gpu or 'NVIDIA' in gpu:
    a, b = job('spp128', 1920, 1080, 128, '161-164', 'OPTIX', 0), job('spp320', 1920, 1080, 320, '165-168', 'OPTIX', 1)
    out['spp128'], out['spp320'] = done(a), done(b)
    a, b = job('cuda128', 1920, 1080, 128, '161', 'CUDA', 0), job('early320', 1920, 1080, 320, '24', 'OPTIX', 1)
    out['cuda128'], out['early320'] = done(a), done(b)
else: out['cpu'] = done(job('cpu', 480, 270, 6, '160', 'CPU', 0))
out['total_seconds'] = round(time.time() - t0)
json.dump(out, open(W + '/rehearsal.json', 'w'), indent=1); print(json.dumps(out, indent=1))
'''.replace('@@SRC@@', base64.b64encode(b.getvalue()).decode())
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': CODE.splitlines(True)}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}},
      'nbformat': 4, 'nbformat_minor': 5}
json.dump(nb, open(os.path.join(HERE, 'ship-dusk-rehearsal-part1.ipynb'), 'w'))

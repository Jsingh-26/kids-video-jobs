#!/usr/bin/env python3
"""Build ship-dusk-bench-part1.ipynb: a speed test, not a film.

Renders one 1080p frame of a stand-in ship scene with Blender 5.3 Cycles on Kaggle's two T4s and
writes seconds per frame to /kaggle/working/bench.json, so the real shot can be planned on a
measured number. Installs public packages only; holds no keys.
"""
import base64, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = base64.b64encode(open(os.path.join(HERE, 'scene.py'), 'rb').read()).decode()
CODE = '''# Speed test for a lifelike ship shot: Blender 5.3 Cycles on 2x T4 (Kaggle).
import base64, json, os, re, subprocess, time
T, W = '/kaggle/temp', '/kaggle/working'
if not os.path.isdir('/kaggle'): T, W = '/tmp/bench_t', '/tmp/bench_w'
os.makedirs(T, exist_ok=True); os.makedirs(W, exist_ok=True)
open(T + '/scene.py', 'wb').write(base64.b64decode('@@SRC@@'))
def sh(c, t=1200): return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
gpu = sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader').stdout.strip()
print('GPU', gpu, flush=True)
print(sh('pip -q install uv').stderr[-300:])
r = sh(f'uv venv -q -p 3.13 {T}/venv && uv pip install -q -p {T}/venv/bin/python bpy==5.3.0 numpy')
print(r.stderr[-500:], flush=True)
PY = f'{T}/venv/bin/python -W ignore {T}/scene.py'
def job(tag, w, h, spp, vol, dev, frames, g):
    log = open(f'{T}/{tag}.log', 'w')
    return tag, subprocess.Popen(f'{PY} {W}/{tag} {w} {h} {spp} {vol} {dev} {frames} {g}', shell=True, stdout=log, stderr=subprocess.STDOUT), time.time()
def done(j):
    tag, p, t = j
    try: p.wait(1500)
    except subprocess.TimeoutExpired: p.kill()
    s = open(f'{T}/{tag}.log', errors='ignore').read()
    m = re.search(r'RESULT (.*)', s)
    mem = re.findall(r'Mem: ?([\\d.]+[MG])', s)
    print(tag, m.group(1) if m else 'FAILED: ' + s[-1500:], flush=True)
    return json.loads(m.group(1)) | {'wall': round(time.time() - t, 1), 'peak_mem': mem[-1] if mem else None} if m else {'error': s[-1500:]}
G = 'Tesla' in gpu or 'NVIDIA' in gpu
out = {'gpu': gpu}
if G:
    # both cards at once, as in a real render: one at 128 samples, one at 512, then swap the haze off
    a, b = job('spp128', 1920, 1080, 128, 1, 'OPTIX', '24,25', 0), job('spp512', 1920, 1080, 512, 1, 'OPTIX', '24', 1)
    out['spp128'], out['spp512'] = done(a), done(b)
    a, b = job('nohaze', 1920, 1080, 128, 0, 'OPTIX', '24', 0), job('cuda', 1920, 1080, 128, 1, 'CUDA', '24', 1)
    out['nohaze'], out['cuda'] = done(a), done(b)
else:
    out['cpu'] = done(job('cpu', 480, 270, 8, 1, 'CPU', '24', -1))
json.dump(out, open(W + '/bench.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
'''.replace('@@SRC@@', src)
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': CODE.splitlines(True)}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}},
      'nbformat': 4, 'nbformat_minor': 5}
json.dump(nb, open(os.path.join(HERE, 'ship-dusk-bench-part1.ipynb'), 'w'))

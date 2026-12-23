#!/usr/bin/env python3
"""Build glow-trials-press4-part1.ipynb: a sample test for water, in one press, about 2 hours.

The same ship shot and frames as the speed test (press 3: every 2nd frame at 64 samples), drawn again at 320 samples, so the two
can be compared blind outside Kaggle. src/test.py runs it; the scene code is ship-dusk's. No new frame after AIM_H hours,
everything stops by STOP_H. Public packages only, no keys, no pictures. Results stay in the private notebook's output: h/ (16-bit
PNG), h2-raw.mp4, report.json, log.txt.
"""
import base64, io, json, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
AIM_H, STOP_H = 1.8, 2.2
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(HERE + '/src')):
        if n.endswith('.py'): z.writestr(zipfile.ZipInfo(n), open(f'{HERE}/src/{n}', 'rb').read(), zipfile.ZIP_DEFLATED)
CODE = '''# Sample test for water: Cycles at 320 samples on the speed test frames, on 2x T4 (Kaggle). No new frame after @@AIM@@ h, stops by @@STOP@@ h.
import base64, io, os, subprocess, sys, time, zipfile
T0 = time.time(); K = os.path.isdir('/kaggle')
S, W = ('/kaggle/temp/press4', '/kaggle/working') if K else ('/tmp/press4_t', '/tmp/press4_w')
os.makedirs(S, exist_ok=True); os.makedirs(W, exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode('@@SRC@@'))).extractall(S)
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, cwd=S); return r.returncode, (r.stdout + r.stderr)[-1500:]
if K:
    # libraries Blender needs on a machine without a screen
    print('system libraries', sh('apt-get -qq update && apt-get -qq install -y libegl1 libgl1 libgles2 libglvnd0 libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6')[0], flush=True)
sh(sys.executable + ' -m pip -q install uv')
c, o = sh('uv venv -q --clear -p 3.13 v && uv pip install -q -p v/bin/python bpy==5.3.0 numpy scipy pillow OpenEXR imageio-ffmpeg')
if c: raise SystemExit('packages did not install: ' + o)
c, o = sh('v/bin/python -c "import bpy, scipy, OpenEXR; print(bpy.app.version_string)"')
print('Blender', o.strip(), round(time.time() - T0), 's', flush=True)
if c: raise SystemExit('Blender does not start here')
env = dict(os.environ, AIM_H='@@AIM@@', STOP_H='@@STOP@@', PYTHONUNBUFFERED='1')
p = subprocess.run(['v/bin/python', '-W', 'ignore', 'test.py', str(T0), W] + ([] if K else ['small']), cwd=S, env=env)
print(sorted(os.listdir(W)))
if p.returncode: raise SystemExit('stopped with an error: see log.txt')
'''.replace('@@SRC@@', base64.b64encode(b.getvalue()).decode()).replace('@@AIM@@', str(AIM_H)).replace('@@STOP@@', str(STOP_H))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': CODE.splitlines(True)}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}},
      'nbformat': 4, 'nbformat_minor': 5}
json.dump(nb, open(os.path.join(HERE, 'glow-trials-press4-part1.ipynb'), 'w'))

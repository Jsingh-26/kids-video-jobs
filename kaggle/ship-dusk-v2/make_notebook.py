#!/usr/bin/env python3
"""Build ship-dusk-v2-part1.ipynb: one lifelike 8-second shot of a Bronze Age merchant ship at dusk, in one press.

The notebook makes its own data, times a few real frames on both T4s, picks the most samples that fit the hours below,
renders all 192 frames at 1920x1080 with Blender 5.3 Cycles, finishes them and makes the film. It saves every frame as it
goes, and if time runs out it still makes the film from the frames it has. It aims to end within AIM_H hours and starts no
frame after STOP_H. Everything is made by the code in src/ (final.py runs it): public packages only, no keys, no pictures.
Results stay in the private notebook's output: ship-dusk.mp4, frames/ (16-bit PNG), light/ (small EXR), run.json, log.txt.
"""
import base64, io, json, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
AIM_H, STOP_H, STEP = 2.25, 3.0, 1
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(HERE + '/src')):
        if n.endswith('.py'): z.writestr(zipfile.ZipInfo(n), open(f'{HERE}/src/{n}', 'rb').read(), zipfile.ZIP_DEFLATED)
CODE = '''# Second version of the ship shot, 8 seconds: Blender 5.3 Cycles on 2x T4 (Kaggle). Aims for @@AIM@@ h, starts nothing new after @@STOP@@ h.
import base64, io, os, subprocess, sys, time, zipfile
T0 = time.time(); K = os.path.isdir('/kaggle')
S, W = ('/kaggle/temp/ship', '/kaggle/working') if K else ('/tmp/ship_t', '/tmp/ship_w')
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
env = dict(os.environ, AIM_H='@@AIM@@', STOP_H='@@STOP@@', STEP='@@STEP@@', PYTHONUNBUFFERED='1')
p = subprocess.run(['v/bin/python', '-W', 'ignore', 'final.py', str(T0), W] + ([] if K else ['small']), cwd=S, env=env)
print(sorted(os.listdir(W)))
if p.returncode: raise SystemExit('stopped with an error: see log.txt')
'''.replace('@@SRC@@', base64.b64encode(b.getvalue()).decode()).replace('@@AIM@@', str(AIM_H)).replace('@@STOP@@', str(STOP_H)).replace('@@STEP@@', str(STEP))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': CODE.splitlines(True)}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}},
      'nbformat': 4, 'nbformat_minor': 5}
json.dump(nb, open(os.path.join(HERE, 'ship-dusk-v2-part1.ipynb'), 'w'))

#!/usr/bin/env python3
"""Build kaggle/giffy-hic/giffy-hic-part{1..4}.ipynb from the film's readable source in films/giffy-hic/.
Run by the Start Kaggle render workflow just before it pushes the notebooks, so the repo keeps one copy of
the source and the notebooks are never edited by hand.

Glow Films, Giffy in HIC! (3D Short, 54 s, 1080x1920, 30 fps = 1620 frames). Blender 5.3 (bpy from PyPI)
renders with Eevee on the CPU (software GL): Cycles does not match the toon outlines, and Kaggle's T4 image
has no NVIDIA EGL for Eevee on the GPU. So the notebooks run without a GPU (CPU_ONLY): no GPU hours used.
Measured locally at about 30 s a frame on 4 CPUs, so each part (405 frames) takes about 3.5 to 5 hours,
two parts at a time. Each part writes giffy-hic-partN.mp4 (picture only, overlays included);
films/giffy-hic/build.sh joins the four parts and adds the approved sound. The notebooks hold no keys.
"""
import base64, io, json, os, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILM = os.path.join(ROOT, 'films', 'giffy-hic')
NPARTS = 4
S = '/kaggle/temp/giffy-hic'
FILES = (['kaggle_part.py'] + sorted('build/' + f for f in os.listdir(os.path.join(FILM, 'build')) if f.endswith('.py'))
         + ['fonts/Bungee-Regular.ttf', 'fonts/Caveat-Bold.ttf'])

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w:xz') as t:
    for f in FILES:
        data = open(os.path.join(FILM, f), 'rb').read()
        ti = tarfile.TarInfo(f); ti.size = len(data); ti.mtime = 0
        t.addfile(ti, io.BytesIO(data))
BLOB = base64.b64encode(buf.getvalue()).decode()


def script(part):
    return f'''# Glow Films, "Giffy in HIC!" (3D Short): picture render, part {part} of {NPARTS} (giffy-hic-part{part}).
# Built by kaggle/giffy-hic/make_notebook.py from films/giffy-hic in kids-video-jobs. CPU only, no GPU needed.
# Holds no keys; installs only public packages (uv, bpy, numpy, Mesa's software GL from apt).
import base64, io, os, shutil, subprocess, sys, tarfile, time
S = {S!r}
W = '/kaggle/working'
os.makedirs(S, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode({BLOB!r})), mode='r:xz').extractall(S)
def sh(c, check=True):
    print('$', c, flush=True); return subprocess.run(c, shell=True, check=check)
t0 = time.time()
sh('nproc; free -g | head -2', check=False)
# Eevee draws with OpenGL; on a CPU machine that is Mesa's software renderer (llvmpipe) through EGL.
sh('(apt-get -qq update && apt-get -qq install -y libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri libgles2 libglvnd0 '
   'libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6) > /dev/null 2>&1', check=False)
sh('pip -q install uv')
sh('uv venv -q -p 3.13 /kaggle/temp/venv && uv pip install -q -p /kaggle/temp/venv/bin/python bpy==5.3.0 numpy')
PY = '/kaggle/temp/venv/bin/python'
ff = shutil.which('ffmpeg')
if not ff:
    sh('pip -q install imageio-ffmpeg')
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
print('SETUP', round(time.time() - t0), 's', flush=True)
env = dict(os.environ, GH_BUDGET_H='11.2', PYTHONUNBUFFERED='1')
p = subprocess.Popen([sys.executable, S + '/kaggle_part.py', '{part}', '{NPARTS}', W, ff, PY], env=env)
if p.wait():
    raise SystemExit('render failed, see giffy-hic-part{part}-log.txt')
shutil.rmtree('/kaggle/temp/frames', ignore_errors=True)
print(sorted(os.listdir(W)))
'''


def notebook(src):
    return {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [],
                       'source': src.splitlines(keepends=True)}],
            'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                         'language_info': {'name': 'python'}},
            'nbformat': 4, 'nbformat_minor': 4}


for k in range(1, NPARTS + 1):
    path = os.path.join(HERE, f'giffy-hic-part{k}.ipynb')
    json.dump(notebook(script(k)), open(path, 'w'))
    print('WROTE', os.path.relpath(path, ROOT), len(BLOB) // 1000, 'KB of source')

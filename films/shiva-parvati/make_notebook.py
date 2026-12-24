"""Write kaggle/shiva-parvati/shiva-parvati-part1.ipynb from films/shiva-parvati/src (run from the repo root).
The notebook holds the drawing code as plain %%writefile cells, fetches the Kalam fonts from google/fonts
(checked by sha256), renders the picture (no sound), the captions and the thumbnail into /kaggle/working."""
import json, os

SRC = 'films/shiva-parvati/src'
FILES = ['ink2.py', 'figs_sp.py', 'film_sp.py', 'stt.py', 'render_kaggle.py', 'srt_sp.py', 'cover_sp.py',
         'times.json', 'narration.words.json']
FONTS = {'Kalam-Bold.ttf': '2f6576601db015d4f6c08678120277fc8510b98c06e932ce7a6a9cbff4cbdded',
         'Kalam-Regular.ttf': '57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b',
         'OFL.txt': 'f62ef357d3a1c3d27edd35a6e1ba350e8a8d13499797964eeadefbf0b3b15d1f'}


def code(src):
    return {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [],
            'source': src.splitlines(keepends=True)}


cells = [{'cell_type': 'markdown', 'metadata': {}, 'source': [
    '# Glow Films, Wisdom Tales: "What Do You See?" (Shiva and Parvati)\n',
    'Renders the picture (1920x1080, 24 fps, no sound), English captions and thumbnail from the film\'s drawing code.\n',
    'The sound mix is made on GitHub by films/shiva-parvati/build.sh. Source: Jsingh-26/kids-video-jobs films/shiva-parvati/src.\n']},
    code("import os\nos.makedirs('/kaggle/temp/sp/fonts', exist_ok=True)\nos.makedirs('/kaggle/temp/seg', exist_ok=True)\n")]
for f in FILES:
    text = open(os.path.join(SRC, f)).read()
    if not text.endswith('\n'):
        text += '\n'
    cells.append(code(f'%%writefile /kaggle/temp/sp/{f}\n' + text))
cells.append(code(
    "import hashlib, urllib.request\n"
    f"FONTS = {json.dumps(FONTS, indent=1)}\n"
    "for name, sha in FONTS.items():\n"
    "    data = urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/' + name, timeout=60).read()\n"
    "    got = hashlib.sha256(data).hexdigest()\n"
    "    if got != sha:\n"
    "        raise SystemExit(f'font {name} changed upstream: {got}')\n"
    "    open('/kaggle/temp/sp/fonts/' + name, 'wb').write(data)\n"
    "print('fonts ok')\n"))
cells.append(code(
    "import os, shutil, subprocess, sys, time\n"
    "SRC, W = '/kaggle/temp/sp', '/kaggle/working'\n"
    "ff = shutil.which('ffmpeg')\n"
    "if not ff:\n"
    "    subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'imageio-ffmpeg'], check=True)\n"
    "    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()\n"
    "env = dict(os.environ, FFMPEG=ff, SEG_DIR='/kaggle/temp/seg', OUT_MP4=W + '/shiva-parvati.mp4',\n"
    "           SRT_OUT=W + '/shiva-parvati.en.srt', COVER_JPG=W + '/cover.jpg', COVER_PNG='/kaggle/temp/cover.png')\n"
    "t0 = time.time()\n"
    "for step in ['render_kaggle.py', 'srt_sp.py', 'cover_sp.py']:\n"
    "    r = subprocess.run([sys.executable, step], cwd=SRC, env=env)\n"
    "    if r.returncode:\n"
    "        raise SystemExit(f'{step} FAILED: see the log above')\n"
    "shutil.rmtree('/kaggle/temp/seg', ignore_errors=True)\n"
    "for f in sorted(os.listdir(W)):\n"
    "    print(f, os.path.getsize(os.path.join(W, f)))\n"
    "print('DONE in', round(time.time() - t0), 's')\n"))
nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                                   'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}
os.makedirs('kaggle/shiva-parvati', exist_ok=True)
out = 'kaggle/shiva-parvati/shiva-parvati-part1.ipynb'
json.dump(nb, open(out, 'w'), indent=1)
print(out, os.path.getsize(out), 'bytes')

#!/usr/bin/env python3
"""Build kaggle/wisdom-maghar/wisdom-maghar-part1.ipynb from the film's readable source in
films/wisdom-maghar/src/. Run by the Start Kaggle render workflow just before it pushes the notebook,
so the repo keeps one copy of the source and the notebook is never edited by hand.

The notebook writes each source file to /kaggle/temp/mg with %%writefile, downloads the Kalam font
(SIL OFL, checked by sha256), then runs kmain.py, which draws every frame and writes
/kaggle/working/wisdom-maghar.mp4 (picture only; films/wisdom-maghar/build.sh adds the approved
sound when the Upload to YouTube button runs).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'films', 'wisdom-maghar', 'src')
OUT = os.path.join(HERE, 'wisdom-maghar-part1.ipynb')
WORKDIR = '/kaggle/temp/mg'

SETUP = '''# Glow Films, Wisdom Tales: "The Last Journey to Maghar", picture render (wisdom-maghar-part1).
# Built by kaggle/wisdom-maghar/make_notebook.py from films/wisdom-maghar/src in kids-video-jobs.
# Every frame is drawn in Python (numpy + Pillow); no GPU is needed. Holds no keys.
import hashlib, os, urllib.request
S = '%s'
os.makedirs(S + '/fonts', exist_ok=True)
FONTS = {'Kalam-Regular.ttf': '57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b',
         'Kalam-Bold.ttf': '2f6576601db015d4f6c08678120277fc8510b98c06e932ce7a6a9cbff4cbdded',
         'Kalam-Light.ttf': '2b8f2c0208d397a1823688783da3317d6af18ea007a9a1b56ddb17e27820507e'}
for name, sha in FONTS.items():
    data = urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/' + name).read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit('font %%s does not match' %% name)
    open(S + '/fonts/' + name, 'wb').write(data)
print('fonts ready')
''' % WORKDIR

RUN = '''# Draw and encode the film, then check the output.
import os, shutil, subprocess, sys
S = '%s'
W = '/kaggle/working'
ff = shutil.which('ffmpeg')
if not ff:
    subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'imageio-ffmpeg'], check=True)
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
env = dict(os.environ, MG_OUT=W, MG_FFMPEG=ff, PYTHONUNBUFFERED='1')
log = open(W + '/wisdom-maghar-log.txt', 'a')
p = subprocess.Popen([sys.executable, 'kmain.py'], cwd=S, env=env, stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end='', flush=True); log.write(line); log.flush()
if p.wait():
    raise SystemExit('render failed, see wisdom-maghar-log.txt')
shutil.rmtree(S + '/render', ignore_errors=True)
print(sorted(os.listdir(W)))
''' % WORKDIR


def cell(text):
    lines = text.splitlines(keepends=True)
    return {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': lines}


def main():
    names = sorted(n for n in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, n)))
    if 'kmain.py' not in names or 'film_mg.py' not in names:
        raise SystemExit('films/wisdom-maghar/src is missing kmain.py or film_mg.py')
    cells = [cell(SETUP)]
    for n in names:
        body = open(os.path.join(SRC, n), encoding='utf-8').read()
        if not body.endswith('\n'):
            body += '\n'
        cells.append(cell(f'%%writefile {WORKDIR}/{n}\n' + body))
    cells.append(cell(RUN))
    nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                                      'name': 'python3'},
                                       'language_info': {'name': 'python'}},
          'nbformat': 4, 'nbformat_minor': 5}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
        f.write('\n')
    print(f'wrote {os.path.relpath(OUT, ROOT)}: {len(names)} source files, {os.path.getsize(OUT)} bytes')


if __name__ == '__main__':
    main()

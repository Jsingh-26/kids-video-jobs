#!/usr/bin/env python3
"""Build kaggle/midas-plates/midas-plates-part1.ipynb from films/midas/plates and films/midas/sets. Run by "Start Kaggle render" before it pushes.
King Midas (Myths in Ink), lifelike stills with depth: Blender 5.3 Cycles on GPU T4 x2. One part, one GPU session, so another film's part can run beside it. Order = plates.json (most needed first).
It stops itself after BUDGET hours and keeps what is done; ids listed in films/midas/plates/done.txt are left out of the next run. Holds no keys; installs public packages only; output stays in the private notebook."""
import base64, io, json, os, tarfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); SRC = os.path.join(ROOT, 'films', 'midas')
BUDGET = 5.0; SPP = 192; buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w:xz') as t:
    for d in ('plates', 'sets/gold', 'sets/gordion', 'sets/knot', 'sets/river', 'sets/shared'):
        for f in sorted(os.listdir(os.path.join(SRC, d))):
            if f.endswith(('.py', '.json', '.npz', 'done.txt')):
                b = open(os.path.join(SRC, d, f), 'rb').read(); i = tarfile.TarInfo(d + '/' + f); i.size, i.mtime = len(b), 0; t.addfile(i, io.BytesIO(b))
BLOB = base64.b64encode(buf.getvalue()).decode()
for part, sets in ((1, 'gold,gordion,knot,river'),):
    src = f'''# King Midas film: lifelike stills with depth, part {part} ({sets}). Built by kaggle/midas-plates/make_notebook.py. GPU T4 x2, Internet on.
import base64, io, os, subprocess, sys, tarfile
S = '/kaggle/temp/midas'; os.makedirs(S, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode({BLOB!r})), mode='r:xz').extractall(S)
p = subprocess.run([sys.executable, S + '/plates/run_plates.py', '{BUDGET}', '{SPP}', 'sets={sets}'])
print(sorted(os.listdir('/kaggle/working')), p.returncode)
if p.returncode: raise SystemExit('stopped early: see plates/log.txt')
'''
    nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': src.splitlines(keepends=True)}],
          'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 4}
    json.dump(nb, open(os.path.join(HERE, f'midas-plates-part{part}.ipynb'), 'w'), indent=0); print('WROTE part', part, len(BLOB) // 1000, 'KB')

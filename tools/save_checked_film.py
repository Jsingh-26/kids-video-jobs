#!/usr/bin/env python3
"""Check only run: record the film it built and checked, for the Upload run to ship unchanged.

Writes uploads/<VIDEO>.built.json with this run's id, the artifact name and the sha256 of the film,
its thumbnail and its captions, and lists those files for the artifact upload step.
Env: VIDEO, GITHUB_RUN_ID.
"""
import datetime, hashlib, json, os, sys, yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


video = os.environ['VIDEO']
meta = yaml.safe_load(open(os.path.join(ROOT, 'uploads', f'{video}.yml'))) or {}
files = ['out/final.mp4']
if meta.get('thumbnail'):
    files.append(meta['thumbnail'])
for c in meta.get('captions') or []:
    files.append(c['file'] if isinstance(c, dict) else c)
files = [f for f in files if os.path.isfile(os.path.join(ROOT, f))]
rec = {'video': video, 'run_id': int(os.environ['GITHUB_RUN_ID']), 'artifact': f'checked-{video}',
       'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
       'files': {f: sha(os.path.join(ROOT, f)) for f in files}}
json.dump(rec, open(os.path.join(ROOT, 'uploads', f'{video}.built.json'), 'w'), indent=1)
out = os.environ.get('GITHUB_OUTPUT')
if out:   # the artifact keeps these paths as they are in the repo (out/, uploads/)
    with open(out, 'a') as f:
        f.write('files<<EOF\n' + '\n'.join(files) + '\nEOF\n')
print(json.dumps(rec, indent=1))

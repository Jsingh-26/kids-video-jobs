#!/usr/bin/env python3
"""Upload run: use the exact film that a Check only run built and checked, never a rebuild.

uploads/<VIDEO>.built.json (written by the Check only run) names the run, the artifact and the sha256
of each file. This downloads that artifact, checks every sha256, and puts the film at out/final.mp4
and the thumbnail and captions where uploads/<VIDEO>.yml expects them.
Env: VIDEO, GH_TOKEN (the workflow's token, to download the artifact).
"""
import hashlib, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    video = os.environ['VIDEO']
    b = json.load(open(os.path.join(ROOT, 'uploads', f'{video}.built.json')))
    d = os.path.join(ROOT, 'work', 'checked')
    shutil.rmtree(d, ignore_errors=True)
    src = b.get('private')   # {"repo", "ref", "path" or "parts"}: the checked file stays in his private repo, never an artifact here
    if src:
        os.makedirs(d, exist_ok=True)
        env = dict(os.environ, GH_TOKEN=os.environ.get('PRIVATE_READ_TOKEN', ''))
        with open(os.path.join(d, b.get('film', 'short.mp4')), 'wb') as f:
            # "parts": a film over GitHub's 100 MB a file, stored in pieces and joined here in order
            for path in src.get('parts') or [src['path']]:
                r = subprocess.run(['gh', 'api', '-H', 'Accept: application/vnd.github.raw',
                                    f"repos/{src['repo']}/contents/{path}?ref={src['ref']}"], stdout=f, env=env)
                if r.returncode:
                    break
        if r.returncode:
            sys.exit(f"::error::The checked film could not be read from {src['repo']} ({src['ref']}). Nothing uploaded.")
    else:
        r = subprocess.run(['gh', 'run', 'download', str(b['run_id']), '-n', b['artifact'], '-D', d,
                            '-R', os.environ['GITHUB_REPOSITORY']])
        if r.returncode:
            sys.exit(f"::error::The checked film from Check only run {b['run_id']} could not be downloaded "
                     '(artifacts are kept 14 days). Run Check only again, then Upload.')
    film = b.get('film', 'out/final.mp4')     # which kept file is the video (a Short's teaser, for one)
    for rel, want in b['files'].items():
        p = os.path.join(d, rel)
        if not os.path.isfile(p):
            p = os.path.join(d, os.path.basename(rel))
        if not os.path.isfile(p) or sha(p) != want:
            sys.exit(f'::error::{rel} from the Check only run does not match its sha256; nothing uploaded.')
        dest = os.path.join(ROOT, 'out', 'final.mp4') if rel == film else os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(p, dest)
    msg = f"Using the film checked in run {b['run_id']} ({b['built_at']}), sha256 {b['files'][film][:12]}"
    print(msg)
    open(os.environ.get('GITHUB_STEP_SUMMARY', os.devnull), 'a').write(msg + '\n\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Collect a film rendered on the free public runners (repo glow-render) and open its encrypted parts.

  KAGGLE_KEY=... python3 tools/public_render_collect.py FILM DEST [--repo https://github.com/Jsingh-26/glow-render.git]

Reads the branches out/FILM/pNN, checks every part is there and from one render run, decrypts each with the
key from tools/render_key.py, and unpacks part K into DEST/pK/ (giffy-hic-partK.mp4, its log, and a
-missing.txt if the runner ran out of time). Prints the folders in order, one per line, so a build script
can use them as PARTS. Exits non-zero if a part is missing, short or from another run.
"""
import argparse, glob, os, shutil, subprocess, sys, tarfile, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def git(*a, cwd=None):
    return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('film'); p.add_argument('dest')
    p.add_argument('--repo', default='https://github.com/Jsingh-26/glow-render.git')
    a = p.parse_args()
    heads = [l.split()[1].replace('refs/heads/', '') for l in git('ls-remote', '--heads', a.repo, f'out/{a.film}/*').splitlines()]
    heads = sorted(h for h in heads if h.rsplit('/', 1)[-1].startswith('p'))
    if not heads:
        raise SystemExit(f'no rendered parts for {a.film} yet')
    tmp = tempfile.mkdtemp()
    ident = os.path.join(tmp, 'id.txt')
    subprocess.run([sys.executable, os.path.join(HERE, 'render_key.py'), '--identity', ident], check=True)
    os.makedirs(a.dest, exist_ok=True)
    meta, folders = {}, []
    try:
        for h in heads:
            w = os.path.join(tmp, h.replace('/', '_'))
            git('clone', '-q', '--depth', '1', '--branch', h, a.repo, w)
            info = dict(l.split('=', 1) for l in open(os.path.join(w, 'part.txt')).read().split() if '=' in l)
            k, n = int(info['part']), int(info['parts'])
            meta[k] = info
            enc = glob.glob(os.path.join(w, '*.tar.age'))[0]
            tar = os.path.join(tmp, f'p{k}.tar')
            subprocess.run(['age', '-d', '-i', ident, '-o', tar, enc], check=True)
            d = os.path.join(a.dest, f'p{k}')
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            with tarfile.open(tar) as t:
                t.extractall(d, filter='data')
            shutil.rmtree(w); os.remove(tar)
    finally:
        os.remove(ident)
    n = int(next(iter(meta.values()))['parts'])
    runs = {m['run'] for m in meta.values()}
    missing = [k for k in range(1, n + 1) if k not in meta]
    short = [k for k in meta if glob.glob(os.path.join(a.dest, f'p{k}', '*-missing.txt')) or not glob.glob(os.path.join(a.dest, f'p{k}', '*.mp4'))]
    if len(runs) > 1:
        raise SystemExit(f'parts come from different render runs: {sorted(runs)}')
    if missing or short:
        raise SystemExit(f'not complete: missing parts {missing}, short parts {sorted(short)}')
    for k in range(1, n + 1):
        print(os.path.join(a.dest, f'p{k}'))


if __name__ == '__main__':
    main()

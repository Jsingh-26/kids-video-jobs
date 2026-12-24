#!/usr/bin/env python3
"""Start the Kaggle notebooks of one film, never more than 2 GPU runs at once.

Env: FILM (required), FROM_QUEUE ("true" unless the person ticked Start it again), PARTS ("all" or "3" or "1 2"), DRY_RUN ("true"/"false"),
KAGGLE_USERNAME (default jsingh2602), DEADLINE_MINUTES (default 330),
POLL_SECONDS (default 300).

Only these Kaggle CLI commands are ever called: `kernels status`, `kernels push`
and `kernels push --help`. Dry run reads status only and can never push.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

SLOTS = 2
SLOT_WORDS = ('quota', 'limit', 'concurrent', 'maximum', 'session')
DRY_RUN = os.environ.get('DRY_RUN', 'false').strip().lower() == 'true'


def mask(text):
    for name in ('KAGGLE_KEY', 'KAGGLE_API_TOKEN'):
        secret = os.environ.get(name)
        if secret:
            text = text.replace(secret, '***')
    return text


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return (r.stdout or '') + (r.stderr or '')


def die(msg):
    print('ERROR: ' + msg)
    sys.exit(2)


def find_parts(film, wanted):
    folder = os.path.join('kaggle', film)
    if not os.path.isdir(folder):
        die(f'folder {folder} not found')
    found = {}
    for name in os.listdir(folder):
        m = re.fullmatch(re.escape(film) + r'-part(\d+)\.ipynb', name)
        if m:
            found[int(m.group(1))] = os.path.join(folder, name)
    if not found:
        die(f'no {film}-part<N>.ipynb notebooks in {folder}')
    if wanted is not None:
        missing = sorted(set(wanted) - set(found))
        if missing:
            die('requested part(s) not found: ' + ', '.join(map(str, missing)))
    return found


def status(kid):
    out = run('kaggle', 'kernels', 'status', kid).lower()
    if 'not found' in out or '404' in out:
        return 'none'
    for s in ('complete', 'error', 'cancel', 'running', 'queued'):
        if s in out:
            return s
    return 'unknown'


def push(path, kid, stem):
    if DRY_RUN:
        raise RuntimeError('push called in dry run')
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(path, os.path.join(t, stem + '.ipynb'))
        # A CPU_ONLY file next to the notebook (frames drawn on the CPU) pushes it without a GPU.
        cpu = os.path.exists(os.path.join(os.path.dirname(path), 'CPU_ONLY'))
        meta = {'id': kid, 'title': stem, 'code_file': stem + '.ipynb',
                'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
                'enable_gpu': not cpu, 'enable_internet': True,
                'dataset_sources': [],
                'competition_sources': [], 'kernel_sources': [], 'model_sources': []}
        if not cpu:
            meta['machine_shape'] = 'NvidiaTeslaT4'
        with open(os.path.join(t, 'kernel-metadata.json'), 'w') as f:
            json.dump(meta, f)
        cmd = ['kaggle', 'kernels', 'push', '-p', t]
        if not cpu and 'accelerator' in run('kaggle', 'kernels', 'push', '--help'):
            cmd += ['--accelerator', 'NvidiaTeslaT4']
        out = mask(run(*cmd))
    if 'error' in out.lower() and 'successfully' not in out.lower():
        raise RuntimeError(out.strip()[-800:])
    return out.strip()


def emit(lines):
    text = '\n'.join(lines) + '\n'
    print(text)
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        with open(p, 'a') as f:
            f.write(text + '\n')


def main():
    film = os.environ.get('FILM', '')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,40}', film):
        die('FILM missing or invalid (use lowercase letters, digits, dashes)')
    user = os.environ.get('KAGGLE_USERNAME') or 'jsingh2602'
    raw = os.environ.get('PARTS', 'all').strip().lower() or 'all'
    wanted = None
    if raw != 'all':
        try:
            wanted = [int(x) for x in re.split(r'[\s,]+', raw) if x]
        except ValueError:
            die('PARTS must be "all" or numbers like "3" or "1 2"')
        if not wanted:
            die('PARTS is empty')
    files = find_parts(film, wanted)
    selected = sorted(files) if wanted is None else sorted(set(wanted))
    kid = {n: f'{user}/{film}-part{n}' for n in files}

    cur = {n: status(kid[n]) for n in files}
    in_use = sum(1 for s in cur.values() if s in ('queued', 'running'))
    free = max(0, SLOTS - in_use)
    todo = [n for n in selected if cur[n] not in ('queued', 'running')]
    skipped = [n for n in selected if n not in todo]

    if (os.environ.get('FROM_QUEUE', '').strip().lower() == 'true'
            and all(cur[n] == 'complete' for n in selected)):
        emit([f'{film} is already rendered on Kaggle; nothing started. '
              "Tick 'Start it again' to render it again."])
        return 0

    rows = ['## Start Kaggle render: ' + film,
            ('Dry run: nothing will be started.' if DRY_RUN else 'Real run: parts will be started.'),
            '', '| Part | Kernel | Current status | Action |', '|---|---|---|---|']
    for n in selected:
        if n in skipped:
            act = 'skip: already queued/running'
        elif todo.index(n) < free:
            act = 'start now'
        else:
            act = 'start when a slot frees'
        rows.append(f'| {n} | {kid[n]} | {cur[n]} | {act} |')
    rows.append(f'\nSlots in use: {in_use} of {SLOTS}.')
    emit(rows)
    if DRY_RUN:
        return 0

    deadline = time.time() + float(os.environ.get('DEADLINE_MINUTES') or 330) * 60
    poll = float(os.environ.get('POLL_SECONDS') or 300)
    pending = list(todo)
    started, failed = [], {}
    while pending:
        st = {n: status(kid[n]) for n in files}
        free = SLOTS - sum(1 for s in st.values() if s in ('queued', 'running'))
        for n in list(pending):
            if free <= 0:
                break
            stem = f'{film}-part{n}'
            try:
                push(files[n], kid[n], stem)
                print(f'Started part {n}: {kid[n]}')
                started.append(n)
                pending.remove(n)
                free -= 1
            except RuntimeError as e:
                msg = mask(str(e))
                if any(w in msg.lower() for w in SLOT_WORDS):
                    print(f'Part {n}: no slot yet ({msg[-200:]})')
                    break
                print(f'Part {n} FAILED: {msg}')
                failed[n] = msg
                pending.remove(n)
        if not pending:
            break
        left = deadline - time.time()
        if left <= 0:
            break
        time.sleep(min(poll, left))

    out = ['## Result']
    out.append('Started: ' + (', '.join(map(str, started)) or 'none'))
    out.append('Skipped (already queued/running): ' + (', '.join(map(str, skipped)) or 'none'))
    for n, m in failed.items():
        out.append(f'Failed part {n}: {m}')
    if pending:
        p = ' '.join(map(str, pending))
        out.append(f'Parts {p} were not started; run Start Kaggle render again later and pick parts: {p}')
    emit(out)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

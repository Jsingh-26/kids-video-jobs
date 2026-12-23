"""King Midas plates on Kaggle (GPU T4 x2): every lifelike still of plates.json, 1920x1080, no grain, with depth.
Out (/kaggle/working/plates): ID.png (graded still), ID_z.png (16-bit, 65535*near/depth, near in ID.json), ID_front.png (gold set: R = moment
each point turns to gold, G = the thing itself), logs/, times.jsonl, contact.jpg. Saves each plate as it is made; skips what is there and what done.txt lists; starts nothing new near the budget and ends inside it;
stops at once without a GPU or when most plates fail.
usage: run_plates.py [HOURS=5] [SPP=192] [only=text] [sets=gold,gordion] [test=1]   (test=1: 192x108, 2 spp, CPU, first plate of each set; test=2 the same for every plate)"""
import json, os, subprocess, sys, threading, time, shutil
T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); K = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); V = [a for a in sys.argv[1:] if '=' not in a]
HOURS = float(V[0]) if V else 5.; SPP = int(V[1]) if len(V) > 1 else 192; TEST = K.get('test') in ('1', '2')
OUT = os.environ.get('PLATES_OUT', '/kaggle/working/plates'); TMP = os.environ.get('PLATES_TMP', '/kaggle/temp/plates'); PY = os.environ.get('PLATES_PY', TMP + '/venv/bin/python')
for d in (OUT, OUT + '/logs', TMP, TMP + '/cache'): os.makedirs(d, exist_ok=True)
SETS = os.path.join(os.path.dirname(HERE), 'sets'); LOCK = threading.Lock(); LOG = open(OUT + '/log.txt', 'a')
def say(*x):
    with LOCK: s = '[%5.2f h] ' % ((time.time() - T0) / 3600) + ' '.join(map(str, x)); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()
def sh(c): r = subprocess.run(c, shell=True, capture_output=True, text=True); say('$', c[:160], '->', r.returncode, (r.stdout + r.stderr)[-600:]); return r.returncode
if not os.path.exists(PY):
    sh('(apt-get -qq update && apt-get -qq install -y libegl1 libgl1 libgles2 libglvnd0 libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6) >/dev/null 2>&1')
    sh('pip -q install uv'); assert sh(f'uv venv -q -p 3.13 {TMP}/venv && uv pip install -q -p {PY} bpy==5.3.0 numpy scipy pillow') == 0
gpus = [] if TEST else subprocess.run('nvidia-smi -L', shell=True, capture_output=True, text=True).stdout.strip().splitlines(); say('GPUs', gpus or 'none')
if not gpus and not TEST: say('STOP: no GPU here, so nothing was rendered and no hours are spent'); sys.exit(3)
DONE = set(open(HERE + '/done.txt').read().split()) if os.path.exists(HERE + '/done.txt') else set()                # plates already collected from an earlier run
jobs = [p for p in json.load(open(HERE + '/plates.json')) if p['id'] not in DONE and K.get('only', '') in p['id'] and p['set'] in K.get('sets', p['set']).split(',')]
if K.get('test') == '1': seen = set(); jobs = [p for p in jobs if not (p['set'] in seen or seen.add(p['set']))]
jobs = [p for p in jobs if not os.path.exists(f"{OUT}/{p['id']}.json")]; say(len(jobs), 'plates to render'); Q = list(jobs); fails = []; good = []
def work(g):
    while True:
        with LOCK:
            if not Q or time.time() - T0 > (HOURS - .12) * 3600: return
            if len(fails) >= 6 and len(good) < len(fails): say('STOP: too many plates fail, so the free hours are not wasted'); Q.clear(); return
            p = Q.pop(0)
        i, t = p['id'], time.time(); png = f'{TMP}/{i}.png'; w, h, s = ('192', '108', '2') if TEST else ('1920', '1080', str(SPP))
        env = dict(os.environ, GLOW_GRAIN='0', MIDAS_CACHE=TMP + '/cache');  env.update({} if g is None else {'CUDA_VISIBLE_DEVICES': str(g)})
        cmd = [PY, '-W', 'ignore', 'scene.py', png, p['camera'], w, h, s] + p['args'] + ['exr=1', 'threads=4' if g is None else 'threads=2'] + ([] if g is None else ['dev=OPTIX'])
        with open(f'{OUT}/logs/{i}.txt', 'w') as f:
            try: rc = subprocess.run(cmd, cwd=f"{SETS}/{p['set']}", env=env, stdout=f, stderr=subprocess.STDOUT, timeout=min(1500, max(120, HOURS * 3600 - (time.time() - T0)))).returncode
            except subprocess.TimeoutExpired: rc = 'timeout'
        ok = os.path.exists(png) and os.path.exists(png[:-4] + '.exr') and subprocess.run([PY, HERE + '/maps.py', png, OUT + '/' + i]).returncode == 0
        if ok: json.dump(dict(p, seconds=round(time.time() - t)), open(f'{OUT}/{i}.json.tmp', 'w')); d = json.load(open(f'{OUT}/{i}.json.tmp')); d['near'] = json.load(open(f'{OUT}/{i}_near.txt')); json.dump(d, open(f'{OUT}/{i}.json', 'w')); os.remove(f'{OUT}/{i}.json.tmp'); os.remove(f'{OUT}/{i}_near.txt')
        (good if ok else fails).append(i)
        if not ok:
            try: say('   ', open(f'{OUT}/logs/{i}.txt').read()[-500:].replace('\n', ' | '))
            except OSError: pass
        for x in os.listdir(TMP):
            if x.startswith(i + '.') or x.startswith(i + '_'): os.remove(f'{TMP}/{x}')
        say('OK  ' if ok else 'FAIL', i, 'gpu', g, round(time.time() - t), 's', '' if ok else rc)
ts = [threading.Thread(target=work, args=(g,)) for g in (range(len(gpus)) if gpus else [None])]; [t.start() for t in ts]; [t.join() for t in ts]
subprocess.run([PY, HERE + '/maps.py', 'sheet', OUT]); say('DONE', len(good), 'made,', len(fails), 'failed', fails, len(Q), 'left')

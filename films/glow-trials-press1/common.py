"""Shared helpers for the Glow Films Kaggle trials (press 1): logging, setup, scene preparation and a GPU job pool.

Everything is written as it finishes, so a stop (time budget, Kaggle's 12 h limit, an error) keeps the work done so far.
Runs on Kaggle (paths under /kaggle) or locally for the dry run (env PRESS1_LOCAL=1 with PRESS1_WORK and PRESS1_OUT).
"""
import json, os, queue, re, shutil, subprocess, sys, threading, time

T_START = float(os.environ.get('PRESS1_T0') or time.time())
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.environ.get('PRESS1_LOCAL') == '1'


def big_disk(cands=('/kaggle/temp', '/tmp')):
    """the scratch folder with the most free space (models and caches go there, never to the output folder)"""
    best, free = None, -1
    for c in cands:
        try:
            os.makedirs(c, exist_ok=True)
            f = shutil.disk_usage(c).free
        except OSError:
            continue
        if f > free:
            best, free = c, f
    return best


SCRATCH = os.environ.get('PRESS1_SCRATCH') or big_disk()
WORK = os.environ.get('PRESS1_WORK') or os.path.join(SCRATCH, 'press1-scene')   # scene code + its generated inputs
OUT = os.environ.get('PRESS1_OUT') or '/kaggle/working'                          # Kaggle output: private kernel output only
BPY_VENV = os.environ.get('PRESS1_BPY_VENV') or os.path.join(SCRATCH, 'venv-bpy')
PY = os.path.join(BPY_VENV, 'bin', 'python')
os.makedirs(OUT, exist_ok=True)
_LOG = open(os.path.join(OUT, 'log.txt'), 'a')
_lock = threading.Lock()


def elapsed_h():
    return (time.time() - T_START) / 3600


def say(*x):
    s = '[%6.2f h] ' % elapsed_h() + ' '.join(map(str, x))
    with _lock:
        print(s, flush=True)
        _LOG.write(s + '\n')
        _LOG.flush()


def sh(cmd, check=True, cwd=None, env=None, quiet=False):
    say('$', cmd if len(cmd) < 300 else cmd[:300] + ' ...')
    r = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True)
    out = (r.stdout or '') + (r.stderr or '')
    if out.strip() and (not quiet or r.returncode):
        say(out.strip()[-3000:])
    if check and r.returncode:
        raise RuntimeError(f'command failed ({r.returncode}): {cmd[:200]}')
    return r


class Report:
    """report.json in the output folder, rewritten after every change"""
    def __init__(self, name):
        self.path = os.path.join(OUT, 'report.json')
        self.d = {'name': name, 'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(T_START)), 'stages': {}}
        self.save()

    def set(self, key, value):
        with _lock:
            self.d[key] = value
        self.save()

    def stage(self, name, **kv):
        with _lock:
            self.d['stages'].setdefault(name, {}).update(kv)
        self.save()

    def save(self):
        with _lock:
            self.d['elapsed_h'] = round(elapsed_h(), 3)
            tmp = self.path + '.tmp'
            json.dump(self.d, open(tmp, 'w'), indent=1)
            os.replace(tmp, self.path)


def gpu_info():
    r = subprocess.run('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader', shell=True, capture_output=True, text=True)
    return [l.strip() for l in (r.stdout or '').splitlines() if l.strip()]


def setup_bpy():
    """Blender 5.3 as a Python module (bpy from PyPI) in its own Python 3.13 venv, as on the cloud CPU where the scene was made."""
    t = time.time()
    if not LOCAL:
        # libraries bpy needs to import on a headless machine (same list as the earlier Kaggle renders)
        sh('(apt-get -qq update && apt-get -qq install -y libegl1 libgl1 libgles2 libglvnd0 libxkbcommon0 libxi6 libxxf86vm1 '
           'libxfixes3 libxrender1 libsm6) > /dev/null 2>&1', check=False)
    if not os.path.exists(PY):
        sh('pip -q install uv', check=False)
        sh(f'uv venv -q -p 3.13 {BPY_VENV} && uv pip install -q -p {PY} bpy==5.3.0 numpy scipy pillow OpenEXR')
    sh(f'{PY} -c "import bpy, scipy, OpenEXR; print(bpy.app.version_string)"')
    return round(time.time() - t)


def copy_scene():
    os.makedirs(WORK, exist_ok=True)
    for f in os.listdir(os.path.join(HERE, 'scene')):
        if f.endswith('.py'):
            shutil.copy(os.path.join(HERE, 'scene', f), os.path.join(WORK, f))


def prepare_scene(report, stage='prep'):
    """README order: motion.py -> sailsim.py -> bakesky.py -> sea.py. Each makes a file the render reads."""
    copy_scene()
    times = {}
    for script, made in (('motion.py', 'motion.npz'), ('sailsim.py', 'sail.npy'), ('bakesky.py', 'sky_bake.exr'), ('sea.py', 'foam/0192.npz')):
        if os.path.exists(os.path.join(WORK, made)):
            times[script] = 'already there'
            continue
        t = time.time()
        sh(f'{PY} -W ignore {script}', cwd=WORK, quiet=True)
        times[script] = round(time.time() - t, 1)
        say('PREP', script, times[script], 's')
    report.stage(stage, prep_seconds=times)
    return times


def bake_sky(sun_el):
    """a baked sky for another sun elevation (degrees); the default 3.5 one is sky_bake.exr"""
    name = 'sky_bake.exr' if abs(sun_el - 3.5) < 1e-6 else f'sky_el{sun_el:g}.exr'
    if not os.path.exists(os.path.join(WORK, name)):
        t = time.time()
        sh(f'{PY} -W ignore bakesky.py', cwd=WORK, env=dict(os.environ, GLOW_SUN_EL=str(sun_el), GLOW_SKY=name), quiet=True)
        say('SKY', name, round(time.time() - t, 1), 's')
    return name


class Job:
    def __init__(self, name, out, w, h, spp, frames, opts=(), env=None, stage=''):
        self.name, self.out, self.w, self.h, self.spp = name, out, w, h, spp
        self.frames, self.opts, self.env, self.stage = list(frames), list(opts), env or {}, stage

    def files(self):
        ext = 'exr' if 'exr=1' in self.opts else 'png'
        return [f'{self.out}_{f:04d}.{ext}' for f in self.frames]


FRAME_RE = re.compile(r'^FRAME (\d+) set ([\d.]+)s render ([\d.]+)s')


def run_jobs(jobs, devices, dev_opts, deadline, report, timings_file='frame_times.jsonl'):
    """Run scene.py jobs, one per device at a time, until done or the deadline (epoch seconds).
    devices: GPU indexes like [0, 1], or ['cpu']. A job still running at the deadline is stopped; its finished frames stay."""
    q = queue.Queue()
    for j in jobs:
        q.put(j)
    tf = open(os.path.join(OUT, timings_file), 'a')
    done = {'stopped': [], 'failed': [], 'finished': []}

    def worker(dev):
        while True:
            if time.time() >= deadline:
                return
            try:
                j = q.get_nowait()
            except queue.Empty:
                return
            os.makedirs(os.path.dirname(j.out), exist_ok=True)
            opts = j.opts + ['skip=1'] + ([] if dev == 'cpu' else dev_opts + [f'gpu={dev}'])
            cmd = [PY, '-W', 'ignore', 'scene.py', j.out, str(j.w), str(j.h), str(j.spp), ','.join(map(str, j.frames))] + opts
            say('JOB start', j.name, 'on', dev, len(j.frames), 'frames', f'{j.w}x{j.h} {j.spp} spp', ' '.join(opts))
            log = open(os.path.join(OUT, 'logs', j.name + '.txt'), 'a')
            t0 = time.time()
            p = subprocess.Popen(cmd, cwd=WORK, env=dict(os.environ, **j.env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            killer = threading.Timer(max(1, deadline - time.time()), p.kill)
            killer.start()
            for line in p.stdout:
                log.write(line)
                log.flush()
                m = FRAME_RE.match(line)
                if m:
                    rec = {'job': j.name, 'stage': j.stage, 'device': dev, 'frame': int(m[1]), 'w': j.w, 'h': j.h, 'spp': j.spp,
                           'set_s': float(m[2]), 'render_s': float(m[3]), 'at_h': round(elapsed_h(), 3)}
                    with _lock:
                        tf.write(json.dumps(rec) + '\n')
                        tf.flush()
                    say('FRAME', j.name, rec['frame'], 'render', rec['render_s'], 's', 'set', rec['set_s'], 's')
            rc = p.wait()
            killer.cancel()
            have = sum(os.path.exists(f) for f in j.files())
            res = {'device': dev, 'rc': rc, 'frames_done': have, 'frames_asked': len(j.frames), 'wall_s': round(time.time() - t0, 1)}
            key = 'finished' if rc == 0 and have == len(j.frames) else ('stopped' if time.time() >= deadline else 'failed')
            with _lock:
                done[key].append(j.name)
            report.stage(j.stage, **{j.name: res})
            say('JOB', key, j.name, res)

    os.makedirs(os.path.join(OUT, 'logs'), exist_ok=True)
    ts = [threading.Thread(target=worker, args=(d,)) for d in devices]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    left = []
    while not q.empty():
        left.append(q.get_nowait().name)
    done['not_started'] = left
    return done


def probe_device(report, devices):
    """Find GPU settings that render: one tiny frame each way, minutes at most. Kaggle notes: OptiX renders on the T4s,
    the OptiX denoiser fails (scene.py uses OIDN), so fall back to the CPU denoiser and then to CUDA if needed."""
    if devices == ['cpu']:
        return []
    tries = [['dev=OPTIX'], ['dev=OPTIX', 'dngpu=0'], ['dev=CUDA'], ['dev=CUDA', 'dngpu=0']]
    os.makedirs(os.path.join(SCRATCH, 'probe'), exist_ok=True)
    for k, opts in enumerate(tries):
        out = os.path.join(SCRATCH, 'probe', f'p{k}')
        t = time.time()
        r = subprocess.run([PY, '-W', 'ignore', 'scene.py', out, '320', '180', '4', '96'] + opts + ['gpu=0'], cwd=WORK,
                           capture_output=True, text=True)
        ok = r.returncode == 0 and os.path.exists(out + '_0096.png')
        say('PROBE', ' '.join(opts), 'ok' if ok else 'FAILED', round(time.time() - t, 1), 's')
        if not ok:
            say(((r.stdout or '') + (r.stderr or ''))[-2500:])
        report.stage('probe', **{' '.join(opts): {'ok': ok, 's': round(time.time() - t, 1)}})
        if ok:
            return opts
    raise RuntimeError('no GPU setting rendered the probe frame')


def ffmpeg():
    ff = shutil.which('ffmpeg')
    if not ff:
        sh(f'{sys.executable} -m pip -q install imageio-ffmpeg', check=False)
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    return ff

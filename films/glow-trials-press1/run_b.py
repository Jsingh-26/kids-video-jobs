"""Press 1, Run B (Kaggle, GPU T4 x2, about 5 h cap): route 2, the open video model test.
Wan 2.2 TI2V-5B (Apache-2.0, diffusers weights from Hugging Face, downloaded anonymously) turns a still of the ship into
short clips on one T4, in fp16 (the T4 has no bf16). The still is rendered here first (1080p, 64 spp, a few minutes on the GPU),
so nothing has to be uploaded to Kaggle. Three clips: 1280x704 25 frames, 832x480 49 frames, 1280x704 49 frames, 20 steps,
each timed with its peak GPU memory. If the download, memory or the model fails, that is logged and the run ends cleanly.
Outputs: /kaggle/working (private kernel output): the still, the clips (mp4), a few frames, wan_report.json, log.txt.
usage: run_b.py [BUDGET_HOURS] [small]   (small = dry run: tiny still on the CPU, Wan replaced by a tiny random model)
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from common import say

BUDGET_H = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
SMALL = 'small' in sys.argv[2:]
DEADLINE = C.T_START + BUDGET_H * 3600 - 10 * 60
MODEL = 'Wan-AI/Wan2.2-TI2V-5B-Diffusers'
WAN_VENV = os.environ.get('PRESS1_WAN_VENV') or os.path.join(C.SCRATCH, 'venv-wan')
WPY = os.path.join(WAN_VENV, 'bin', 'python')
MODEL_DIR = os.environ.get('PRESS1_MODEL_DIR') or os.path.join(C.SCRATCH, 'wan22-ti2v-5b')
# the versions checked in the dry run (Dec 22); torch 2.6 from PyPI is built for CUDA 12.4 and runs on the T4 (sm_75)
PINS = 'torch==2.6.0 diffusers==0.43.0 transformers==5.27.1 accelerate==1.16.0 ftfy sentencepiece imageio imageio-ffmpeg psutil pillow numpy'


def start_wan_setup():
    """venv + packages + model download, in the background while the scene is prepared and the still renders"""
    if SMALL:
        return None
    script = (f'set -e; [ -x {WPY} ] || uv venv -q -p 3.11 {WAN_VENV}; '
              f'uv pip install -q -p {WPY} {PINS}; echo PACKAGES_OK; '
              f'{WPY} -c "import time;t=time.time();from huggingface_hub import snapshot_download;'
              f'snapshot_download(\'{MODEL}\', local_dir=\'{MODEL_DIR}\');print(\'DOWNLOAD_OK\', round(time.time()-t), \'s\')"; '
              f'du -sh {MODEL_DIR}; df -h {C.SCRATCH} | tail -1')
    log = open(os.path.join(C.OUT, 'wan-setup-log.txt'), 'w')
    say('WAN SETUP started in the background (packages + about 20-35 GB of weights)')
    return subprocess.Popen(['bash', '-c', script], stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, HF_HUB_DISABLE_TELEMETRY='1'))


def main():
    rep = C.Report('press1-run-b')
    gpus = C.gpu_info()
    rep.set('gpus', gpus)
    say('RUN B', 'budget', BUDGET_H, 'h', 'GPUs', gpus, 'small' if SMALL else '')
    C.sh(f'df -h {C.SCRATCH} /kaggle/working 2>/dev/null; free -g | head -2; nproc', check=False)
    t0 = time.time()
    C.sh('pip -q install uv', check=False, quiet=True)
    bg = start_wan_setup()
    # 1. the input still, rendered here
    rep.stage('setup', bpy_install_s=C.setup_bpy())
    C.prepare_scene(rep)
    devices = ['cpu'] if (SMALL or not gpus) else [0]
    dev = C.probe_device(rep, devices)
    w, h, spp = (320, 180, 4) if SMALL else (1920, 1080, 64)
    job = C.Job('still_0096', f'{C.OUT}/still/ship', w, h, spp, [96], [], stage='still')
    C.run_jobs([job], devices, dev, DEADLINE, rep)
    still = job.files()[0]
    if not os.path.exists(still):
        rep.set('result', 'stopped: the still did not render')
        say('RUN B: no still, stopping')
        return
    say('STILL ready', still, round(time.time() - t0), 's after start')
    # 2. wait for the Wan setup
    if bg is not None:
        while bg.poll() is None:
            if time.time() > DEADLINE:
                bg.kill()
                break
            time.sleep(15)
        tail = open(os.path.join(C.OUT, 'wan-setup-log.txt')).read()[-3000:]
        ok = 'DOWNLOAD_OK' in tail and bg.returncode == 0
        rep.stage('wan_setup', ok=ok, rc=bg.returncode, ready_after_s=round(time.time() - t0), log_tail=tail[-800:])
        if not ok:
            rep.set('result', 'stopped: Wan packages or model download failed (see wan-setup-log.txt)')
            say('RUN B: Wan setup failed, ending cleanly')
            return
    # 3. the clips
    model = MODEL_DIR
    py = WPY
    if SMALL:
        model = os.environ['PRESS1_TINY_MODEL']
        py = os.environ.get('PRESS1_TINY_PY', sys.executable)
    cmd = [py, os.path.join(C.HERE, 'wan_clips.py'), model, still, os.path.join(C.OUT, 'wan'), str(DEADLINE)] + (['small'] if SMALL else [])
    say('WAN', ' '.join(cmd))
    r = subprocess.run(cmd, env=dict(os.environ, PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True'))
    wr = os.path.join(C.OUT, 'wan', 'wan_report.json')
    rep.set('wan', json.load(open(wr)) if os.path.exists(wr) else {'error': 'no wan_report.json', 'rc': r.returncode})
    rep.set('result', 'finished' if r.returncode == 0 else f'wan_clips.py ended with code {r.returncode}')
    say('RUN B DONE', r.returncode)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        import traceback
        say('RUN B STOPPED WITH AN ERROR:', traceback.format_exc()[-3000:])
        raise

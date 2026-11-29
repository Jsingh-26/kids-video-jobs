# kaggle: cpu
"""ACE-Step 1.5 (MIT) instrumental music for the Kabir Maghar Short, on a Kaggle CPU session.

Writes /kaggle/working/kabir-ace-<n>.wav (+ .mp3) and ace.json (settings, timings).
"""
import json, os, subprocess, sys, time

T0 = time.time()
OUT = '/kaggle/working'
MODEL = 'ACE-Step/acestep-v15-xl-turbo-diffusers'
SECONDS = 165.0
BASE = 'instrumental, slow Indian devotional ambient, soft tanpura drone in D, {lead}, very sparse, calm, meditative, warm, no percussion, no vocals, no bright or shrill high notes, 60 bpm, sits quietly under a spoken story'
TAKES = [(101, BASE.format(lead='gentle low bansuri flute as the lead')),
         (202, BASE.format(lead='soft low harmonium as the lead'))]
SEEDS = [t[0] for t in TAKES]
PROMPT = [t[1] for t in TAKES]
info = {'model': MODEL, 'seconds': SECONDS, 'seeds': SEEDS, 'prompt': PROMPT, 'takes': []}


def log(*a):
    print(f'[{time.time() - T0:7.1f}s]', *a, flush=True)


def pip(*a):
    log('pip', *a)
    return subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *a]).returncode == 0


pip('-U', 'diffusers', 'transformers', 'accelerate', 'soundfile', 'huggingface_hub')
try:
    from diffusers import AceStepPipeline
except ImportError:
    pip('-U', 'git+https://github.com/huggingface/diffusers')
    import importlib, diffusers
    importlib.reload(diffusers)
    from diffusers import AceStepPipeline
import torch, soundfile as sf

dev = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.set_num_threads(os.cpu_count() or 4)
info['device'] = dev
info['cpus'] = os.cpu_count()
log('device', dev, 'threads', torch.get_num_threads())
pipe = AceStepPipeline.from_pretrained(MODEL, torch_dtype=torch.float16 if dev == 'cuda' else torch.float32)
pipe = pipe.to(dev)
info['load_s'] = round(time.time() - T0, 1)
log('loaded')
for n, (seed, prompt) in enumerate(TAKES, 1):
    t = time.time()
    try:
        audio = pipe(prompt=prompt, lyrics='[Instrumental]', audio_duration=SECONDS,
                     num_inference_steps=8, generator=torch.Generator(dev).manual_seed(seed)).audios
        wav = os.path.join(OUT, f'kabir-ace-{n}.wav')
        sf.write(wav, audio[0].T.cpu().float().numpy(), pipe.sample_rate)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-b:a', '192k', wav[:-4] + '.mp3'])
        info['takes'].append({'n': n, 'seed': seed, 'prompt': prompt, 'file': os.path.basename(wav), 'gen_s': round(time.time() - t, 1)})
        log('take', n, 'done in', round(time.time() - t, 1), 's')
    except Exception as e:
        info['takes'].append({'n': n, 'seed': seed, 'error': repr(e)[:500]})
        log('take', n, 'failed', repr(e)[:500])
    json.dump(info, open(os.path.join(OUT, 'ace.json'), 'w'), indent=1)
info['total_s'] = round(time.time() - T0, 1)
json.dump(info, open(os.path.join(OUT, 'ace.json'), 'w'), indent=1)
log('all done')

# kaggle: cpu
"""ACE-Step 1.5 (MIT) instrumental music for the Jelly and Beam chase, on a Kaggle CPU session.
Writes /kaggle/working/jelly-beam-ace-<n>.wav (+ .mp3) and ace.json (prompts, seeds, timings)."""
import gc, json, os, subprocess, sys, time

T0 = time.time()
OUT = '/kaggle/working'
NAME = 'jelly-beam-ace'
MODEL = 'ACE-Step/acestep-v15-xl-turbo-diffusers'
SECONDS = 95.0
PROMPT = ('instrumental, gentle playful cartoon chase underscore for a preschool animated short, '
          'soft pizzicato strings, warm wooden marimba, mellow clarinet and bassoon, felt piano, '
          'light brushed snare, soft woodblock, upright bass, bouncy and mischievous, 132 bpm, '
          'tiptoe sneaking sections and quick playful runs, always soft, round and warm, '
          'mellow dynamics, no vocals, no harsh or shrill high sounds, no cymbal crashes, '
          'sits quietly under dialogue and sound effects, ends on a warm cheeky final chord')
TAKES = [(11, PROMPT), (23, PROMPT)]
info = {'model': MODEL, 'seconds': SECONDS, 'takes': []}


def log(*a):
    print(f'[{time.time() - T0:7.1f}s]', *a, flush=True)


def pip(*a):
    log('pip', *a)
    return subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *a]).returncode == 0


pip('-U', 'diffusers', 'transformers', 'accelerate', 'soundfile')
try:
    from diffusers import AceStepPipeline
except ImportError:
    pip('-U', 'git+https://github.com/huggingface/diffusers')
    from diffusers import AceStepPipeline
import torch, soundfile as sf

dev = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.set_num_threads(os.cpu_count() or 4)
info.update(device=dev, cpus=os.cpu_count())
log('device', dev, 'threads', torch.get_num_threads())


def chunked_decode(pipe, chunk=250, overlap=32):
    """Free the big models before the VAE runs, and decode the latents in overlapping pieces.
    The first run was killed for lack of memory at this step."""
    orig = pipe.vae.decode

    def decode(z, *a, **k):
        for name in ('transformer', 'text_encoder'):
            m = getattr(pipe, name, None)
            if m is not None and any(p.device.type != 'meta' for p in m.parameters()):
                m.to_empty(device='meta')
        gc.collect()
        dim = max(range(1, z.dim()), key=lambda d: z.shape[d])   # the time axis is the longest
        T = z.shape[dim]
        log('vae decode', tuple(z.shape), 'time axis', dim)
        if T <= chunk + 2 * overlap:
            return orig(z, *a, **k)
        outs, hop, r = [], None, None
        for s in range(0, T, chunk):
            a0, b0 = max(0, s - overlap), min(T, s + chunk + overlap)
            with torch.no_grad():
                r = orig(z.narrow(dim, a0, b0 - a0).contiguous(), *a, **k)
            y = r.sample if hasattr(r, 'sample') else r[0]
            hop = hop or y.shape[-1] // (b0 - a0)
            keep = min(s + chunk, T) - s
            outs.append(y[..., (s - a0) * hop:(s - a0 + keep) * hop])
            gc.collect()
        y = torch.cat(outs, -1)
        if hasattr(r, 'sample'):
            r.sample = y
            return r
        return (y,)

    pipe.vae.decode = decode


for n, (seed, prompt) in enumerate(TAKES, 1):
    t = time.time()
    try:
        pipe = AceStepPipeline.from_pretrained(MODEL, torch_dtype=torch.float16 if dev == 'cuda' else torch.float32).to(dev)
        chunked_decode(pipe)
        log('loaded for take', n)
        with torch.no_grad():
            audio = pipe(prompt=prompt, lyrics='[Instrumental]', audio_duration=SECONDS,
                         num_inference_steps=8, generator=torch.Generator(dev).manual_seed(seed)).audios
        wav = os.path.join(OUT, f'{NAME}-{n}.wav')
        sf.write(wav, audio[0].T.cpu().float().numpy(), pipe.sample_rate)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-b:a', '192k', wav[:-4] + '.mp3'])
        info['takes'].append({'n': n, 'seed': seed, 'prompt': prompt, 'file': os.path.basename(wav),
                              'sample_rate': pipe.sample_rate, 'gen_s': round(time.time() - t, 1)})
        log('take', n, 'done in', round(time.time() - t, 1), 's')
    except Exception as e:
        import traceback; traceback.print_exc()
        info['takes'].append({'n': n, 'seed': seed, 'prompt': prompt, 'error': repr(e)[:500]})
        log('take', n, 'failed', repr(e)[:500])
    pipe = audio = None
    gc.collect()
    json.dump(info, open(os.path.join(OUT, 'ace.json'), 'w'), indent=1)
info['total_s'] = round(time.time() - T0, 1)
json.dump(info, open(os.path.join(OUT, 'ace.json'), 'w'), indent=1)
log('all done')

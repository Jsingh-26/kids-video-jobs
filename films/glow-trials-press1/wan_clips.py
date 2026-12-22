"""Wan 2.2 TI2V-5B image-to-video clips from one still, on a T4 in fp16, timed, with peak GPU and system memory.
usage: wan_clips.py MODEL_DIR STILL.png OUT_DIR DEADLINE_EPOCH [small]
Writes OUT_DIR/wan_report.json after every step, and per clip an mp4 (24 fps) plus its first, middle and last frames.

Memory plan for a 15 GB T4 (press 1b, Dec 22):
  1. the text encoder runs alone first (prompts encoded once on the GPU, then the whole text pipeline is freed and the
     GPU is checked to be empty);
  2. the video model is then tried with these strategies, in order, moving to the next on ANY error for that clip:
     gpu_split      transformer (10.0 GB fp16) on the GPU with no offload hooks; the VAE (2.8 GB fp32) stays on the CPU
                    while denoising (it only encodes the one first frame there), then the transformer goes to the CPU
                    and the VAE to the GPU (tiled) for the decode;
     group_offload  transformer streamed from system RAM leaf by leaf (diffusers group offload), same VAE handling;
     sequential     accelerate sequential CPU offload of every part (slowest, smallest).
  The prompt embeddings, latents, timesteps and image always go to the pipeline's execution device.
Press 1 failed because CPU prompt embeddings were passed with enable_model_cpu_offload: accelerate's hook moves keyword
inputs only when it has to move the model, so from the second transformer call on the embeddings stayed on the CPU and
temb.type_as(encoder_hidden_states) pulled the time embedding to the CPU (addmm cuda/cpu at transformer_wan.py:345).
Any failure is written to the report and the script still exits cleanly, so the run's other outputs stay.
Dry-run switches: WAN_STRATEGIES (comma list) replaces the order; WAN_TEST_FAIL_FIRST=1 puts a strategy first that raises
the press-1 error on purpose, to prove the move to the next strategy.
"""
import gc, json, os, sys, threading, time, traceback

import numpy as np
import torch
from PIL import Image

MODEL, STILL, OUT, DEADLINE = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
SMALL = 'small' in sys.argv[5:]
os.makedirs(OUT, exist_ok=True)
REPORT = {'model': MODEL if SMALL else 'Wan-AI/Wan2.2-TI2V-5B-Diffusers', 'dtype': 'float16 (VAE float32)', 'clips': []}
DEV = 'cuda:0' if torch.cuda.is_available() else 'cpu'
DT = torch.float16 if DEV != 'cpu' else torch.float32
PROMPT = ('A wooden Bronze Age sailing ship with one large square sail glides across the open sea at dusk. The low warm sun '
          'sits on the horizon, gentle waves roll past the hull, the sail fills and ripples softly in the wind, the ship rises '
          'and dips with the swell. Steady camera, slow natural motion, realistic, cinematic film look.')
NEG = ('static image, frozen, morphing, warping, flicker, distorted ship, extra masts, melting sail, text, subtitles, watermark, '
       'logo, blurry, low quality, jpeg artifacts, oversaturated, cartoon')
# (name, width, height, frames, steps): frames must be 4k+1; sizes are multiples of 32. Most likely to fit first.
CLIPS = [('c1_832x480_49f', 832, 480, 49, 20), ('c2_1280x704_25f', 1280, 704, 25, 20), ('c3_1280x704_49f', 1280, 704, 49, 20)]
if SMALL:
    CLIPS = [('t1_64x64_5f', 64, 64, 5, 2), ('t2_96x64_9f', 96, 64, 9, 2)]
STRATEGIES = ['gpu_split', 'group_offload', 'sequential'] if DEV != 'cpu' else ['cpu']
if os.environ.get('WAN_STRATEGIES'):
    STRATEGIES = [s.strip() for s in os.environ['WAN_STRATEGIES'].split(',') if s.strip()]
if os.environ.get('WAN_TEST_FAIL_FIRST') == '1':
    STRATEGIES = ['fail_test'] + STRATEGIES
T0 = time.time()


class OutOfTime(Exception):
    pass


def log(*x):
    s = '[wan %6.0f s] ' % (time.time() - T0) + ' '.join(map(str, x))
    print(s, flush=True)
    open(os.path.join(OUT, 'wan_log.txt'), 'a').write(s + '\n')


def save():
    REPORT['elapsed_s'] = round(time.time() - T0)
    json.dump(REPORT, open(os.path.join(OUT, 'wan_report.json'), 'w'), indent=1)


def free():
    gc.collect()
    if DEV != 'cpu':
        torch.cuda.empty_cache()


def gpu_alloc_gb():
    return round(torch.cuda.memory_allocated(0) / 1e9, 3) if DEV != 'cpu' else 0.0


class Peak:
    """samples GPU memory (nvidia-smi view, all processes) and this process's RAM every second"""
    def __init__(self):
        import psutil
        self.p, self.gpu, self.ram, self.on = psutil.Process(), 0.0, 0.0, True
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        while self.on:
            try:
                self.ram = max(self.ram, self.p.memory_info().rss / 1e9)
                if DEV != 'cpu':
                    free_b, total = torch.cuda.mem_get_info(0)
                    self.gpu = max(self.gpu, (total - free_b) / 1e9)
            except Exception:
                pass
            time.sleep(1)

    def reset(self):
        self.gpu, self.ram = 0.0, 0.0
        if DEV != 'cpu':
            torch.cuda.reset_peak_memory_stats(0)

    def read(self):
        d = {'peak_ram_gb': round(self.ram, 2)}
        if DEV != 'cpu':
            d.update(peak_gpu_used_gb=round(self.gpu, 2), peak_torch_alloc_gb=round(torch.cuda.max_memory_allocated(0) / 1e9, 2),
                     peak_torch_reserved_gb=round(torch.cuda.max_memory_reserved(0) / 1e9, 2))
        return d


def fit(img, w, h):
    """scale to cover w x h, then centre-crop"""
    k = max(w / img.width, h / img.height)
    im = img.resize((max(w, round(img.width * k)), max(h, round(img.height * k))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def encode_prompts(peak):
    """text encoder alone, on the GPU in fp16 (its feed-forward output stays fp32); CPU bf16 if fp16 gives inf/NaN.
    The embeddings come back on the CPU in fp32; the text pipeline is then freed completely."""
    from diffusers import WanImageToVideoPipeline
    t = time.time()
    peak.reset()
    p = WanImageToVideoPipeline.from_pretrained(MODEL, transformer=None, vae=None, torch_dtype=DT)
    p.text_encoder.to(DEV)
    with torch.no_grad():
        pe, ne = p.encode_prompt(PROMPT, NEG, do_classifier_free_guidance=True, max_sequence_length=512, device=DEV)
    ok = bool(torch.isfinite(pe).all() and torch.isfinite(ne).all())
    how = f'{DEV} {DT}'
    if not ok:
        log('text encoder gave inf/NaN in fp16, encoding on the CPU in bf16 instead')
        p.text_encoder.to('cpu', torch.bfloat16)
        free()
        with torch.no_grad():
            pe, ne = p.encode_prompt(PROMPT, NEG, do_classifier_free_guidance=True, max_sequence_length=512, device='cpu')
        how = 'cpu bfloat16 (fp16 was not finite)'
    pe, ne = pe.detach().to('cpu', torch.float32).clone(), ne.detach().to('cpu', torch.float32).clone()
    p.text_encoder.to('cpu')
    p.text_encoder = None
    del p
    free()
    left = gpu_alloc_gb()
    REPORT['text_encoder'] = dict(how=how, s=round(time.time() - t, 1), finite=ok, gpu_alloc_after_free_gb=left, **peak.read())
    if left > 0.5:
        REPORT['text_encoder']['warning'] = f'{left} GB still allocated on the GPU after freeing the text encoder'
        log('WARNING', REPORT['text_encoder']['warning'])
    log('PROMPTS encoded', REPORT['text_encoder'])
    save()
    return pe, ne


def load_video_model(strategy):
    from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
    if strategy == 'fail_test':
        raise RuntimeError('dry-run test: Expected all tensors to be on the same device, but found at least two devices, '
                           'cuda:0 and cpu! (when checking argument for argument mat1 in method wrapper_CUDA_addmm)')
    vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder='vae', torch_dtype=torch.float32)
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, vae=vae, text_encoder=None, tokenizer=None, torch_dtype=DT)
    REPORT['expand_timesteps_in_model_index'] = bool(pipe.config.get('expand_timesteps', False))
    if not pipe.config.expand_timesteps and vae.config.z_dim == 48:
        pipe.register_to_config(expand_timesteps=True)      # TI2V-5B conditions by the first latent frame
    REPORT['expand_timesteps'] = bool(pipe.config.expand_timesteps)
    if DEV == 'cpu':
        return pipe
    pipe.vae.enable_tiling()
    if strategy == 'gpu_split':
        pipe.transformer.to(DEV)               # no hooks: every input follows the transformer's own device
    elif strategy == 'group_offload':
        pipe.transformer.enable_group_offload(onload_device=torch.device(DEV), offload_device=torch.device('cpu'),
                                              offload_type='leaf_level', use_stream=True)
    elif strategy == 'sequential':
        pipe.enable_sequential_cpu_offload(gpu_id=0)
    else:
        raise ValueError('unknown strategy ' + strategy)
    return pipe


def drop_pipe(pipe):
    """take the offload hooks off before the caller lets go of the pipeline, so nothing keeps GPU memory"""
    if pipe is None:
        return
    try:
        pipe.remove_all_hooks()
    except Exception:
        pass
    for name in ('transformer', 'vae'):
        m = getattr(pipe, name, None)
        try:
            if m is not None and not hasattr(m, '_diffusers_hook') and not hasattr(m, '_hf_hook'):
                m.to('cpu')
        except Exception:
            pass


def place_for_denoise(pipe, strategy):
    if strategy == 'gpu_split':
        pipe.vae.to('cpu')
        free()
        pipe.transformer.to(DEV)
    elif strategy == 'group_offload':
        pipe.vae.to('cpu')
        free()


def vae_decode(pipe, latents):
    from diffusers.utils.torch_utils import get_module_execution_device
    vae = pipe.vae
    lat = latents.to(get_module_execution_device(vae), vae.dtype)
    mean = torch.tensor(vae.config.latents_mean).view(1, vae.config.z_dim, 1, 1, 1).to(lat.device, lat.dtype)
    inv_std = 1.0 / torch.tensor(vae.config.latents_std).view(1, vae.config.z_dim, 1, 1, 1).to(lat.device, lat.dtype)
    with torch.no_grad():
        video = vae.decode(lat / inv_std + mean, return_dict=False)[0]
    return pipe.video_processor.postprocess_video(video, output_type='np')[0]


def decode(pipe, latents, strategy, res):
    """gpu_split/group_offload: transformer off the GPU, VAE on it (tiled); CPU decode only if the GPU decode runs out of memory"""
    t = time.time()
    if strategy == 'gpu_split':
        pipe.transformer.to('cpu')
    latents = latents.detach().to('cpu')
    free()
    res['decode_on'] = 'cpu' if DEV == 'cpu' else 'gpu'
    try:
        if strategy in ('gpu_split', 'group_offload'):
            pipe.vae.to(DEV)
        frames = vae_decode(pipe, latents)
    except Exception as e:
        if not (is_oom(e) and strategy in ('gpu_split', 'group_offload')):
            raise
        log(res['name'], 'VAE decode ran out of GPU memory, decoding on the CPU instead (slow)')
        pipe.vae.to('cpu')
        free()
        res['decode_on'] = 'cpu (GPU decode out of memory)'
        frames = vae_decode(pipe, latents)
    finally:
        if strategy in ('gpu_split', 'group_offload'):
            pipe.vae.to('cpu')
            free()
    res['decode_s'] = round(time.time() - t, 1)
    return frames


def is_oom(e):
    return isinstance(e, torch.cuda.OutOfMemoryError) or 'out of memory' in str(e).lower()


def write_clip(frames, name, fps=24):
    import imageio
    a = (np.clip(frames, 0, 1) * 255).round().astype(np.uint8)
    path = os.path.join(OUT, name + '.mp4')
    with imageio.get_writer(path, fps=fps, codec='libx264', quality=9, macro_block_size=16, pixelformat='yuv420p') as wr:
        for f in a:
            wr.append_data(f)
    for i in sorted({0, len(a) // 2, len(a) - 1}):
        Image.fromarray(a[i]).save(os.path.join(OUT, f'{name}_frame{i:03d}.png'))
    return path


def tokens(w, h, n):
    return (w // 32) * (h // 32) * ((n - 1) // 4 + 1)


def run_clip(pipe, strategy, still, pe, ne, name, w, h, n, steps, res, peak):
    """one clip with a loaded pipeline; fills res; raises on any failure"""
    place_for_denoise(pipe, strategy)
    ed = pipe._execution_device
    res['execution_device'] = str(ed)
    steps_t = []
    mark = [time.time()]

    def on_step(p, i, t, kw):
        now = time.time()
        steps_t.append(round(now - mark[0], 1))
        mark[0] = now
        if i == 0:
            log(name, strategy, 'first step', steps_t[0], 's')
        if now > DEADLINE:
            raise OutOfTime(f'time budget reached after {i + 1} of {steps} steps')
        return {}

    peak.reset()
    t = time.time()
    g = torch.Generator('cpu').manual_seed(1234)
    with torch.no_grad():
        lat = pipe(image=fit(still, w, h), prompt_embeds=pe.to(ed, DT), negative_prompt_embeds=ne.to(ed, DT), height=h, width=w,
                   num_frames=n, num_inference_steps=steps, guidance_scale=5.0, generator=g, output_type='latent',
                   callback_on_step_end=on_step).frames
    res['denoise_s'] = round(time.time() - t, 1)
    res['s_per_step'] = round(res['denoise_s'] / steps, 1)
    res['step_s'] = steps_t
    res['latents_finite'] = bool(torch.isfinite(lat).all())
    out = decode(pipe, lat, strategy, res)
    res['gen_s'] = round(time.time() - t, 1)
    res.update(peak.read())
    res['finite'] = bool(np.isfinite(out).all())
    res['mean_level'] = round(float(np.nan_to_num(out).mean()), 3)
    if not res['finite'] or res['mean_level'] < 0.01:
        res['warning'] = 'output is NaN or black: fp16 overflow is the likely cause'
    res['mp4'] = os.path.basename(write_clip(np.nan_to_num(out), name))


def main():
    REPORT['torch'] = torch.__version__
    import diffusers, transformers
    REPORT['diffusers'], REPORT['transformers'] = diffusers.__version__, transformers.__version__
    REPORT['gpu'] = torch.cuda.get_device_name(0) if DEV != 'cpu' else 'cpu'
    REPORT['strategies'] = STRATEGIES
    log('START', REPORT['gpu'], 'torch', torch.__version__, 'diffusers', diffusers.__version__, 'strategies', STRATEGIES)
    save()
    peak = Peak()
    still = Image.open(STILL).convert('RGB')
    try:
        pe, ne = encode_prompts(peak)
    except Exception:
        REPORT['fatal'] = 'text encoder: ' + traceback.format_exc()[-2500:]
        log(REPORT['fatal'])
        save()
        return
    pipe, loaded, good, last = None, None, None, None
    for name, w, h, n, steps in CLIPS:
        if last:    # skip a clip that would not finish before the deadline (scaled by latent tokens, attention grows faster)
            est = last['gen_s'] * (tokens(w, h, n) / last['tok']) ** 1.3 * 1.2
            if time.time() + est > DEADLINE:
                REPORT['clips'].append({'name': name, 'skipped': f'about {round(est)} s left to run, past the time budget'})
                save()
                continue
        res = {'name': name, 'width': w, 'height': h, 'frames': n, 'steps': steps, 'guidance': 5.0, 'tried': []}
        si = good if good is not None else 0
        stop = False
        while si < len(STRATEGIES):
            s = STRATEGIES[si]
            try:
                if loaded != s:
                    drop_pipe(pipe)
                    pipe, loaded = None, None
                    free()
                    t = time.time()
                    peak.reset()
                    load = dict(strategy=s, gpu_alloc_before_gb=gpu_alloc_gb())
                    pipe = load_video_model(s)
                    loaded = s
                    load.update(s=round(time.time() - t, 1), gpu_alloc_after_gb=gpu_alloc_gb(), **peak.read())
                    REPORT.setdefault('loads', []).append(load)
                    log('MODEL loaded', load)
                    save()
                res['strategy'] = s
                run_clip(pipe, s, still, pe, ne, name, w, h, n, steps, res, peak)
                good = si
                last = {'gen_s': res['gen_s'], 'tok': tokens(w, h, n)}
                break
            except OutOfTime as e:
                res['error'] = 'stopped: ' + str(e)
                stop = True
                break
            except Exception as e:
                err = traceback.format_exc()[-1500:]
                res['tried'].append({'strategy': s, 'oom': is_oom(e), 'error': err})
                res.update(peak.read())
                log(name, 'FAILED with', s, '->', 'trying ' + STRATEGIES[si + 1] if si + 1 < len(STRATEGIES) else 'no strategy left',
                    '|', str(e)[:300])
                drop_pipe(pipe)
                pipe, loaded = None, None
                free()
                si += 1
        else:
            res['error'] = 'every strategy failed for this clip (see tried)'
            if good is None:
                stop = True      # nothing has worked at all: a larger clip will not either
        REPORT['clips'].append(res)
        log('CLIP', {k: v for k, v in res.items() if k not in ('tried', 'step_s')}, 'ERROR' if 'error' in res else '')
        save()
        if stop:
            REPORT['stopped'] = res.get('error')
            break
    log('DONE')
    save()


if __name__ == '__main__':
    try:
        main()
    except Exception:
        REPORT['fatal'] = traceback.format_exc()[-2500:]
        log(REPORT['fatal'])
        save()

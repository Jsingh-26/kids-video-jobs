"""Wan 2.2 TI2V-5B image-to-video clips from one still, on a T4 in fp16, timed, with peak GPU and system memory.
usage: wan_clips.py MODEL_DIR STILL.png OUT_DIR DEADLINE_EPOCH [small]
Writes OUT_DIR/wan_report.json after every step, and per clip an mp4 (24 fps) plus its first, middle and last frames.
Memory plan for a 15 GB T4: the text encoder runs alone first (prompts encoded once, then freed); the video model then runs with
whole-model CPU offload; if that runs out of GPU memory it streams the transformer from system RAM layer by layer (group offload).
Any failure is written to the report and the script still exits cleanly, so the run's other outputs stay.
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
# (name, width, height, frames, steps): frames must be 4k+1; sizes are multiples of 32
CLIPS = [('c1_1280x704_25f', 1280, 704, 25, 20), ('c2_832x480_49f', 832, 480, 49, 20), ('c3_1280x704_49f', 1280, 704, 49, 20)]
if SMALL:
    CLIPS = [('t1_64x64_5f', 64, 64, 5, 2), ('t2_96x64_9f', 96, 64, 9, 2)]
T0 = time.time()


def log(*x):
    s = '[wan %6.0f s] ' % (time.time() - T0) + ' '.join(map(str, x))
    print(s, flush=True)
    open(os.path.join(OUT, 'wan_log.txt'), 'a').write(s + '\n')


def save():
    REPORT['elapsed_s'] = round(time.time() - T0)
    json.dump(REPORT, open(os.path.join(OUT, 'wan_report.json'), 'w'), indent=1)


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
                    free, total = torch.cuda.mem_get_info(0)
                    self.gpu = max(self.gpu, (total - free) / 1e9)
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
    """text encoder alone, on the GPU in fp16 (its feed-forward output stays fp32); CPU bf16 if fp16 gives inf/NaN"""
    from diffusers import WanImageToVideoPipeline
    t = time.time()
    peak.reset()
    p = WanImageToVideoPipeline.from_pretrained(MODEL, transformer=None, torch_dtype=DT)
    p.text_encoder.to(DEV)
    with torch.no_grad():
        pe, ne = p.encode_prompt(PROMPT, NEG, do_classifier_free_guidance=True, max_sequence_length=512, device=DEV)
    ok = bool(torch.isfinite(pe).all() and torch.isfinite(ne).all())
    how = f'{DEV} {DT}'
    if not ok:
        log('text encoder gave inf/NaN in fp16, encoding on the CPU in bf16 instead')
        p.text_encoder.to('cpu', torch.bfloat16)
        with torch.no_grad():
            pe, ne = p.encode_prompt(PROMPT, NEG, do_classifier_free_guidance=True, max_sequence_length=512, device='cpu')
        how = 'cpu bfloat16 (fp16 was not finite)'
    pe, ne = pe.to('cpu', torch.float32), ne.to('cpu', torch.float32)
    del p
    gc.collect()
    if DEV != 'cpu':
        torch.cuda.empty_cache()
    REPORT['text_encoder'] = dict(how=how, s=round(time.time() - t, 1), finite=ok, **peak.read())
    log('PROMPTS encoded', REPORT['text_encoder'])
    save()
    return pe, ne


def load_video_model(strategy):
    from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
    vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder='vae', torch_dtype=torch.float32)
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, vae=vae, text_encoder=None, tokenizer=None, torch_dtype=DT)
    if not pipe.config.expand_timesteps and vae.config.z_dim == 48:
        pipe.register_to_config(expand_timesteps=True)      # TI2V-5B conditions by the first latent frame
    REPORT['expand_timesteps'] = bool(pipe.config.expand_timesteps)
    if DEV == 'cpu':
        return pipe
    try:
        pipe.vae.enable_tiling()
    except Exception as e:
        log('vae tiling not available:', e)
    if strategy == 'model_offload':
        pipe.enable_model_cpu_offload(gpu_id=0)
    elif strategy == 'group_offload':
        pipe.transformer.enable_group_offload(onload_device=torch.device(DEV), offload_device=torch.device('cpu'),
                                              offload_type='leaf_level', use_stream=True)
        pipe.vae.to(DEV)
    return pipe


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


def main():
    REPORT['torch'] = torch.__version__
    import diffusers, transformers
    REPORT['diffusers'], REPORT['transformers'] = diffusers.__version__, transformers.__version__
    REPORT['gpu'] = torch.cuda.get_device_name(0) if DEV != 'cpu' else 'cpu'
    log('START', REPORT['gpu'], 'torch', torch.__version__, 'diffusers', diffusers.__version__)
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
    strategies = ['model_offload', 'group_offload'] if DEV != 'cpu' else ['cpu']
    si, pipe = 0, None
    last = None
    for name, w, h, n, steps in CLIPS:
        # skip a clip that would not finish before the deadline (estimate from the last clip, scaled by tokens)
        if last:
            est = last['gen_s'] * (w * h * n) / last['px'] * 1.2
            if time.time() + est > DEADLINE:
                REPORT['clips'].append({'name': name, 'skipped': f'about {round(est)} s left to run, past the time budget'})
                save()
                continue
        res = {'name': name, 'width': w, 'height': h, 'frames': n, 'steps': steps, 'guidance': 5.0}
        while True:
            try:
                if pipe is None:
                    t = time.time()
                    peak.reset()
                    pipe = load_video_model(strategies[si])
                    REPORT.setdefault('loads', []).append(dict(strategy=strategies[si], s=round(time.time() - t, 1), **peak.read()))
                    log('MODEL loaded', REPORT['loads'][-1])
                    save()
                res['strategy'] = strategies[si]
                peak.reset()
                t = time.time()
                g = torch.Generator('cpu').manual_seed(1234)
                with torch.no_grad():
                    out = pipe(image=fit(still, w, h), prompt_embeds=pe.to(DT), negative_prompt_embeds=ne.to(DT), height=h, width=w,
                               num_frames=n, num_inference_steps=steps, guidance_scale=5.0, generator=g, output_type='np').frames[0]
                res['gen_s'] = round(time.time() - t, 1)
                res['s_per_step'] = round(res['gen_s'] / steps, 1)
                res.update(peak.read())
                res['finite'] = bool(np.isfinite(out).all())
                res['mean_level'] = round(float(np.nan_to_num(out).mean()), 3)
                if not res['finite'] or res['mean_level'] < 0.01:
                    res['warning'] = 'output is NaN or black: fp16 overflow is the likely cause'
                res['mp4'] = os.path.basename(write_clip(np.nan_to_num(out), name))
                last = {'gen_s': res['gen_s'], 'px': w * h * n}
                break
            except Exception as e:
                if is_oom(e) and si + 1 < len(strategies):
                    log(name, 'out of GPU memory with', strategies[si], '-> trying', strategies[si + 1])
                    res.setdefault('oom_with', []).append(strategies[si])
                    pipe = None
                    gc.collect()
                    torch.cuda.empty_cache()
                    si += 1
                    continue
                res['error'] = traceback.format_exc()[-2500:]
                res.update(peak.read())
                break
        REPORT['clips'].append(res)
        log('CLIP', {k: v for k, v in res.items() if k != 'error'}, 'ERROR' if 'error' in res else '')
        save()
        if 'error' in res and is_oom(Exception(res['error'])):
            continue      # a smaller clip may still fit
    log('DONE')
    save()


if __name__ == '__main__':
    try:
        main()
    except Exception:
        REPORT['fatal'] = traceback.format_exc()[-2500:]
        log(REPORT['fatal'])
        save()

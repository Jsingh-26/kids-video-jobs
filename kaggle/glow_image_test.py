# kids-video-jobs: free image test on Kaggle's GPU (2x T4). Draws the Glow Films pair-8 concept
# (walrus pup and lemming on ice) with two open-weights models whose licences allow commercial use
# of the pictures (Apache 2.0): Z-Image-Turbo and FLUX.2 klein 4B. Two seeds each, 1344x768.
# Leaves PNGs and image-test.json (timings, GPU minutes) in /kaggle/working.
# Holds no keys; downloads public models anonymously and installs public packages only.
import gc, json, os, shutil, subprocess, sys, time, traceback
W = '/kaggle/working'
T0 = time.time()
LIMIT_S = 45 * 60          # stop starting new pictures after 45 minutes, to save GPU hours
SEEDS = [11, 22]
WIDTH, HEIGHT = 1344, 768
PROMPT = (
    "Stylized 3D animated feature film still, high-end cartoon render. A chubby brown baby walrus "
    "pup with huge glossy brown eyes, bushy eyebrows, whiskers and two small white tusks "
    "belly-slides fast across shiny turquoise sea ice, open-mouthed and surprised, front flippers "
    "stretched forward, a spray of ice crystals flying up behind it. To the right, a tiny round "
    "fluffy golden-orange lemming with big shiny eyes and two buck teeth speed-skates on one foot, "
    "grinning, holding a fluffy snowball high in one paw. Warm low sunset sun, pink and peach sky, "
    "tall icebergs in the background, reflections on the glossy ice, soft subsurface scattering, "
    "cinematic wide shot, appealing character design, rich colour, sharp detail."
)
MODELS = [
    # name, repo, steps, guidance
    ('zimage-turbo', 'Tongyi-MAI/Z-Image-Turbo', 8, 0.0),
    ('flux2-klein-4b', 'black-forest-labs/FLUX.2-klein-4B', 4, 1.0),
]


def sh(c):
    print('$', c, flush=True)
    return subprocess.run(c, shell=True, check=True)


report = {'prompt': PROMPT, 'size': [WIDTH, HEIGHT], 'seeds': SEEDS, 'models': {}}
try:
    report['gpu'] = subprocess.run('nvidia-smi --query-gpu=name --format=csv,noheader', shell=True,
                                   capture_output=True, text=True).stdout.strip().splitlines()
except Exception:
    report['gpu'] = []
print('GPU', report['gpu'], flush=True)

sh(f'{sys.executable} -m pip install -q -U "diffusers>=0.43" "transformers>=4.51" accelerate '
   'safetensors "huggingface_hub>=0.34"')
report['setup_s'] = round(time.time() - T0, 1)

import numpy as np
import torch
import diffusers

report['versions'] = {'torch': torch.__version__, 'diffusers': diffusers.__version__}


def looks_broken(img):
    a = np.asarray(img.convert('RGB'), dtype=np.float32)
    return (not np.isfinite(a).all()) or a.mean() < 4 or a.std() < 2


def load(repo, dtype):
    if 'Z-Image' in repo:
        from diffusers import ZImagePipeline as P
    else:
        from diffusers import Flux2KleinPipeline as P
    pipe = P.from_pretrained(repo, torch_dtype=dtype)
    pipe.enable_model_cpu_offload()   # one part on the GPU at a time: fits a 16 GB T4
    return pipe


for name, repo, steps, guidance in MODELS:
    m = report['models'][name] = {'repo': repo, 'steps': steps, 'images': []}
    if time.time() - T0 > LIMIT_S:
        m['skipped'] = 'time limit'; continue
    pipe = None
    for dtype in (torch.float16, torch.bfloat16):   # T4 is fastest in fp16; bf16 if fp16 breaks
        m['images'] = []
        try:
            t = time.time()
            pipe = load(repo, dtype)
            m['load_s'] = round(time.time() - t, 1); m['dtype'] = str(dtype)
            ok = True
            for seed in SEEDS:
                if time.time() - T0 > LIMIT_S:
                    m['stopped'] = 'time limit'; break
                t = time.time()
                img = pipe(prompt=PROMPT, width=WIDTH, height=HEIGHT, num_inference_steps=steps,
                           guidance_scale=guidance,
                           generator=torch.Generator('cpu').manual_seed(seed)).images[0]
                secs = round(time.time() - t, 1)
                if looks_broken(img):
                    print(name, dtype, 'gave a blank picture, trying the next precision', flush=True)
                    ok = False; break
                f = f'{name}_s{seed}.png'
                img.save(os.path.join(W, f))
                m['images'].append({'file': f, 'seconds': secs})
                print('SAVED', f, secs, 's', flush=True)
            if ok:
                break
        except Exception as e:
            m.setdefault('errors', []).append(f'{dtype}: {type(e).__name__}: {e}'[:600])
            traceback.print_exc()
        finally:
            del pipe; pipe = None
            gc.collect(); torch.cuda.empty_cache()
    # free the disk before the next model (each download is 15-35 GB)
    shutil.rmtree(os.path.expanduser('~/.cache/huggingface/hub/models--' + repo.replace('/', '--')),
                  ignore_errors=True)
    json.dump(report, open(os.path.join(W, 'image-test.json'), 'w'), indent=1)

report['total_minutes'] = round((time.time() - T0) / 60, 1)
json.dump(report, open(os.path.join(W, 'image-test.json'), 'w'), indent=1)
print('DONE in', report['total_minutes'], 'min', flush=True)

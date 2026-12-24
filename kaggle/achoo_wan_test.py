# kaggle: gpu
# Glow Films, "Giffy in ACHOO!": free video-model test on Kaggle's GPU (T4). Test only, never uploaded.
# Shot 1 (4 s): Wan 2.2 14B image-to-video from a first and a last frame (painted free with FLUX.2 klein 9B),
# run in ComfyUI with Q4 GGUF weights and the 4-step lightx2v LoRAs. Apache-2.0 model: no watermark.
# Leaves in /kaggle/working: achoo-s1-take*.mp4 (16 fps), a few stills, wan-test.json (timings) and the log.
# Holds no keys; downloads public models anonymously and installs public packages only.
import glob, json, os, shutil, subprocess, sys, time, traceback, urllib.request

W = '/kaggle/working'
C = '/tmp/ComfyUI'
T0 = time.time()
BUDGET_S = 75 * 60            # start no new take after 75 minutes, to save GPU hours
COMFY_COMMIT = '43fe2cb065644a654adbefc5d06f60b0cf098b73'
GGUF_COMMIT = '6ea2651e7df66d7585f6ffee804b20e92fb38b8a'
RAW = 'https://raw.githubusercontent.com/Jsingh-26/kids-video-jobs/main/tests/achoo-wan/stills/'
PROMPT = (
    "A cute baby giraffe with a big round head and closed eyes smiles gently in warm golden afternoon sunlight. "
    "A tiny fluffy baby meerkat sitting on top of the giraffe's head between his horns finishes a big yawn, "
    "then flops down flat on her tummy and falls asleep, and her long tail swings down and lands softly on the "
    "tip of the giraffe's nose. The giraffe's eyes pop wide open in surprise and look at the tail. "
    "Slow gentle push in. High-end 3D animated feature film in the style of Ice Age and Pixar, realistic soft fur, "
    "smooth natural motion, consistent characters.")
NEG = ("teeth, open mouth with teeth, scary, angry, extra animals, extra limbs, extra tails, deformed face, morphing, "
       "flicker, blurry, low quality, jpeg artifacts, watermark, text, subtitles, static frame")
# (width, height, frames): 720p vertical first; a smaller size only if the T4 runs out of memory
SIZES = [(720, 1280, 65), (544, 960, 65)]
SEEDS = [1001, 2002]

# the ComfyUI graph (same as tests/achoo-wan/graph.py)
def graph(start, end, prompt, negative, width, height, length, seed, steps=4, split=2, shift=8.0,
          high='Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf', low='Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf',
          lora_high='wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors',
          lora_low='wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors',
          te='umt5_xxl_fp8_e4m3fn_scaled.safetensors', vae='wan_2.1_vae.safetensors', prefix='achoo'):
    """ComfyUI API graph: Wan 2.2 14B image-to-video from a first and a last frame, GGUF Q4 + 4-step lightx2v LoRAs."""
    return {
        '1': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': high}},
        '2': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': low}},
        '3': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': lora_high, 'strength_model': 1.0}},
        '4': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['2', 0], 'lora_name': lora_low, 'strength_model': 1.0}},
        '5': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['3', 0], 'shift': shift}},
        '6': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['4', 0], 'shift': shift}},
        '7': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': te, 'type': 'wan'}},
        '8': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': prompt}},
        '9': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': negative}},
        '10': {'class_type': 'VAELoader', 'inputs': {'vae_name': vae}},
        '11': {'class_type': 'LoadImage', 'inputs': {'image': start}},
        '12': {'class_type': 'LoadImage', 'inputs': {'image': end}},
        '13': {'class_type': 'WanFirstLastFrameToVideo', 'inputs': {
            'positive': ['8', 0], 'negative': ['9', 0], 'vae': ['10', 0], 'width': width, 'height': height,
            'length': length, 'batch_size': 1, 'start_image': ['11', 0], 'end_image': ['12', 0]}},
        '14': {'class_type': 'KSamplerAdvanced', 'inputs': {
            'model': ['5', 0], 'add_noise': 'enable', 'noise_seed': seed, 'steps': steps, 'cfg': 1.0,
            'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1],
            'latent_image': ['13', 2], 'start_at_step': 0, 'end_at_step': split, 'return_with_leftover_noise': 'enable'}},
        '15': {'class_type': 'KSamplerAdvanced', 'inputs': {
            'model': ['6', 0], 'add_noise': 'disable', 'noise_seed': seed, 'steps': steps, 'cfg': 1.0,
            'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1],
            'latent_image': ['14', 0], 'start_at_step': split, 'end_at_step': 10000, 'return_with_leftover_noise': 'disable'}},
        '16': {'class_type': 'VAEDecodeTiled', 'inputs': {'samples': ['15', 0], 'vae': ['10', 0], 'tile_size': 512,
                                                           'overlap': 64, 'temporal_size': 64, 'temporal_overlap': 8}},
        '17': {'class_type': 'SaveImage', 'inputs': {'images': ['16', 0], 'filename_prefix': prefix}},
    }


report = {'prompt': PROMPT, 'takes': []}


def sh(c, check=True):
    print('$', c, flush=True)
    return subprocess.run(c, shell=True, check=check)


def save_report():
    report['elapsed_s'] = round(time.time() - T0)
    json.dump(report, open(f'{W}/wan-test.json', 'w'), indent=1)


def fetch(repo, want, dest):
    """Download one file from a public Hugging Face repo; if the exact path moved, take the closest match."""
    from huggingface_hub import hf_hub_download, list_repo_files
    os.makedirs(dest, exist_ok=True)
    name = os.path.basename(want)
    if os.path.exists(os.path.join(dest, name)):
        return name
    try:
        p = hf_hub_download(repo, want, local_dir='/tmp/hf')
    except Exception as e:
        print('exact path failed:', want, e, flush=True)
        cands = [f for f in list_repo_files(repo) if f.endswith(name)]
        if not cands:
            raise
        p = hf_hub_download(repo, cands[0], local_dir='/tmp/hf')
    shutil.move(p, os.path.join(dest, name))
    return name


try:
    report['gpu'] = subprocess.run('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader', shell=True,
                                   capture_output=True, text=True).stdout.strip().splitlines()
    print('GPU', report['gpu'], flush=True)
    sh('free -g | head -2; df -h /tmp /kaggle/working | tail -2', check=False)

    # ComfyUI and the GGUF loader, pinned to the commits checked when this test was written
    sh(f'git clone -q https://github.com/comfyanonymous/ComfyUI.git {C} && cd {C} && git checkout -q {COMFY_COMMIT}')
    sh(f'git clone -q https://github.com/city96/ComfyUI-GGUF.git {C}/custom_nodes/ComfyUI-GGUF && '
       f'cd {C}/custom_nodes/ComfyUI-GGUF && git checkout -q {GGUF_COMMIT}')
    # keep Kaggle's own CUDA torch: install everything else
    sh(f"grep -viE '^(torch|torchvision|torchaudio)$' {C}/requirements.txt > /tmp/req.txt")
    sh(f'{sys.executable} -m pip install -q -r /tmp/req.txt -r {C}/custom_nodes/ComfyUI-GGUF/requirements.txt '
       '"huggingface_hub[hf_transfer]>=0.34" imageio-ffmpeg')
    report['setup_s'] = round(time.time() - T0)

    os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '1'
    t = time.time()
    M = f'{C}/models'
    fetch('QuantStack/Wan2.2-I2V-A14B-GGUF', 'HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf', f'{M}/unet')
    fetch('QuantStack/Wan2.2-I2V-A14B-GGUF', 'LowNoise/Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf', f'{M}/unet')
    R = 'Comfy-Org/Wan_2.2_ComfyUI_Repackaged'
    fetch(R, 'split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors', f'{M}/loras')
    fetch(R, 'split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors', f'{M}/loras')
    fetch(R, 'split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors', f'{M}/text_encoders')
    fetch(R, 'split_files/vae/wan_2.1_vae.safetensors', f'{M}/vae')
    report['download_s'] = round(time.time() - t)

    os.makedirs(f'{C}/input', exist_ok=True)
    for n in ('s1-start.jpg', 's1-end.jpg'):
        urllib.request.urlretrieve(RAW + n, f'{C}/input/{n}')
        shutil.copy(f'{C}/input/{n}', f'{W}/{n}')


    server = subprocess.Popen([sys.executable, 'main.py', '--listen', '127.0.0.1', '--port', '8188',
                               '--cuda-device', '0', '--disable-auto-launch'], cwd=C,
                              stdout=open(f'{W}/comfyui-log.txt', 'w'), stderr=subprocess.STDOUT)
    for _ in range(180):
        try:
            urllib.request.urlopen('http://127.0.0.1:8188/system_stats', timeout=5); break
        except Exception:
            time.sleep(2)
    else:
        raise RuntimeError('ComfyUI did not start, see comfyui-log.txt')

    def run_take(width, height, length, seed, tag):
        g = graph('s1-start.jpg', 's1-end.jpg', PROMPT, NEG, width, height, length, seed, prefix=tag)
        req = urllib.request.Request('http://127.0.0.1:8188/prompt', data=json.dumps({'prompt': g}).encode(),
                                     headers={'Content-Type': 'application/json'})
        try:
            pid = json.loads(urllib.request.urlopen(req).read())['prompt_id']
        except urllib.error.HTTPError as e:
            return {'error': 'refused: ' + e.read().decode()[:2000]}
        t = time.time()
        while True:
            time.sleep(10)
            h = json.loads(urllib.request.urlopen(f'http://127.0.0.1:8188/history/{pid}').read())
            if pid in h:
                st = h[pid].get('status', {})
                if st.get('completed') or st.get('status_str') in ('success', 'error'):
                    break
            if server.poll() is not None:
                return {'error': 'ComfyUI stopped (probably out of memory), see comfyui-log.txt'}
            if time.time() - t > 70 * 60:
                return {'error': 'took over 70 minutes, stopped waiting'}
        res = {'gen_s': round(time.time() - t), 'status': st.get('status_str')}
        if st.get('status_str') != 'success':
            msgs = [m for m in st.get('messages', []) if m[0] == 'execution_error']
            res['error'] = json.dumps(msgs)[:2000]
            return res
        frames = sorted(glob.glob(f'{C}/output/{tag}_*.png'))
        res['frames'] = len(frames)
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        sh(f'{ff} -v error -y -framerate 16 -i {C}/output/{tag}_%05d_.png -c:v libx264 -pix_fmt yuv420p -crf 16 '
           f'{W}/{tag}.mp4')
        for i in (0, len(frames) // 3, 2 * len(frames) // 3, len(frames) - 1):
            shutil.copy(frames[i], f'{W}/{tag}-frame{i:03d}.png')
        return res

    for k, seed in enumerate(SEEDS, 1):
        if time.time() - T0 > BUDGET_S:
            report['stopped'] = 'time budget reached before take %d' % k; break
        for (w, h, n) in SIZES:
            tag = f'achoo-s1-take{k}-{w}x{h}'
            print('TAKE', tag, flush=True)
            res = run_take(w, h, n, seed, tag)
            res.update({'take': k, 'size': [w, h], 'frames_asked': n, 'seed': seed})
            report['takes'].append(res); save_report()
            if 'error' not in res:
                SIZES = [(w, h, n)]          # keep the size that worked for the next take
                break
            if server.poll() is not None:     # restart after a crash before trying the smaller size
                server = subprocess.Popen([sys.executable, 'main.py', '--listen', '127.0.0.1', '--port', '8188',
                                           '--cuda-device', '0', '--disable-auto-launch'], cwd=C,
                                          stdout=open(f'{W}/comfyui-log2.txt', 'w'), stderr=subprocess.STDOUT)
                time.sleep(60)
    server.terminate()
except Exception:
    report['fatal'] = traceback.format_exc()[-3000:]
    print(report['fatal'], flush=True)
save_report()
print(json.dumps(report, indent=1), flush=True)

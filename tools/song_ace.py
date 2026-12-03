"""One ACE-Step 1.5 (MIT, free) sung take of a song on a CPU runner.

  python3 tools/song_ace.py <song_dir> <seed> <seconds>

Reads <song_dir>/lyrics.txt (Gurmukhi, with [verse]/[chorus] tags) and <song_dir>/prompt.txt.
Writes <song_dir>/takes/take-<seed>.mp3 (and .flac for the build) and take-<seed>.json.
Vocal language is Punjabi ('pa'); the lab showed Gurmukhi + 'pa' is the clearest route.
"""
import gc, inspect, json, os, subprocess, sys, time

T0 = time.time()
song, seed, seconds = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
out = os.path.join(song, "takes")
os.makedirs(out, exist_ok=True)
lyrics = open(os.path.join(song, "lyrics.txt"), encoding="utf-8").read().strip()
prompt = open(os.path.join(song, "prompt.txt"), encoding="utf-8").read().strip()
MODEL = "ACE-Step/acestep-v15-xl-turbo-diffusers"

import torch, soundfile as sf
from diffusers import AceStepPipeline
torch.set_num_threads(os.cpu_count() or 4)
pipe = AceStepPipeline.from_pretrained(MODEL, torch_dtype=torch.bfloat16)
print(f"[{time.time()-T0:.0f}s] loaded", flush=True)
params = inspect.signature(pipe.__call__).parameters
kw = dict(prompt=prompt, lyrics=lyrics, audio_duration=seconds, num_inference_steps=8,
          generator=torch.Generator("cpu").manual_seed(seed), vocal_language="pa")
extra = {"bpm": 120, "keyscale": "C major", "timesignature": "4"}
for k, v in extra.items():
    if k in params:
        kw[k] = v
try:
    with torch.no_grad():
        audio = pipe(**kw).audios
except Exception as e:
    print("retrying without bpm/key/time:", repr(e)[:300], flush=True)
    for k in extra:
        kw.pop(k, None)
    with torch.no_grad():
        audio = pipe(**kw).audios
base = os.path.join(out, f"take-{seed}")
sf.write(base + ".wav", audio[0].T.cpu().float().numpy(), pipe.sample_rate)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + ".wav", base + ".flac"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + ".wav", "-b:a", "192k", base + ".mp3"], check=True)
os.remove(base + ".wav")
json.dump({"model": MODEL, "seed": seed, "seconds": seconds, "used": sorted(k for k in kw if k in extra),
           "gen_s": round(time.time() - T0, 1)}, open(base + ".json", "w"), indent=1)
print(f"[{time.time()-T0:.0f}s] done", flush=True)

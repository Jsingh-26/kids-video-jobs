"""Punjabi voice lab: ACE-Step 1.5 (MIT, free) sung takes of one test line on a CPU runner.

  python3 tools/voice_lab_ace.py <out_dir> <label=lang=lyrics.txt> [...]

Each take sings the same tune prompt with the given lyrics file and vocal language
(for example gurmukhi=pa=line-gurmukhi.txt, devanagari=hi=line-devanagari.txt).
Writes ace-<label>.mp3 and ace.json.
"""
import gc, inspect, json, os, subprocess, sys, time

T0 = time.time()
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
takes = [a.split("=", 2) for a in sys.argv[2:]]
SECONDS = 20.0
PROMPT = ("children's nursery rhyme, cheerful Punjabi folk pop for toddlers, warm clear young female "
          "vocal, simple catchy sing-along melody, light dholak, tumbi, ukulele, handclaps, 110 bpm, "
          "bright, gentle, soft dynamics")
MODELS = ["ACE-Step/acestep-v15-turbo-diffusers", "ACE-Step/acestep-v15-xl-turbo-diffusers"]
info = {"prompt": PROMPT, "seconds": SECONDS, "takes": []}


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


import torch, soundfile as sf
from diffusers import AceStepPipeline
torch.set_num_threads(os.cpu_count() or 4)

pipe = None
for m in MODELS:
    try:
        dtype = torch.float32 if "xl" not in m else torch.bfloat16
        pipe = AceStepPipeline.from_pretrained(m, torch_dtype=dtype)
        info["model"] = m
        log("loaded", m)
        break
    except Exception as e:
        log("could not load", m, repr(e)[:300])
if pipe is None:
    sys.exit("no ACE-Step model loaded")
params = inspect.signature(pipe.__call__).parameters
log("pipeline params:", ", ".join(params))

for label, lang, path in takes:
    t = time.time()
    lyrics = "[verse]\n" + open(path, encoding="utf-8").read().strip()
    kw = dict(prompt=PROMPT, lyrics=lyrics, audio_duration=SECONDS, num_inference_steps=8,
              generator=torch.Generator("cpu").manual_seed(7))
    if "vocal_language" in params:
        kw["vocal_language"] = lang
    try:
        try:
            with torch.no_grad():
                audio = pipe(**kw).audios
        except Exception as e:
            if "vocal_language" not in kw:
                raise
            log("language", lang, "refused:", repr(e)[:200], "- retrying without a language")
            kw.pop("vocal_language")
            with torch.no_grad():
                audio = pipe(**kw).audios
        wav = os.path.join(out, f"ace-{label}.wav")
        sf.write(wav, audio[0].T.cpu().float().numpy(), pipe.sample_rate)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-b:a", "160k", wav[:-4] + ".mp3"], check=True)
        os.remove(wav)
        info["takes"].append({"label": label, "lang": lang, "file": f"ace-{label}.mp3",
                              "lang_passed": "vocal_language" in kw, "gen_s": round(time.time() - t, 1)})
        log("take", label, "done")
    except Exception as e:
        import traceback; traceback.print_exc()
        info["takes"].append({"label": label, "lang": lang, "error": repr(e)[:300]})
        log("take", label, "failed", repr(e)[:300])
    gc.collect()
    json.dump(info, open(os.path.join(out, "ace.json"), "w"), indent=1, ensure_ascii=False)
info["total_s"] = round(time.time() - T0, 1)
json.dump(info, open(os.path.join(out, "ace.json"), "w"), indent=1, ensure_ascii=False)

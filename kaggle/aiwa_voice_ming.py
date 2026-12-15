# Kaggle kernel template for the AIWA voice relay (tools/voice_engines/ming.py fills __JOB_B64__ and
# pushes the result as a PRIVATE GPU notebook; this file in the repo holds no script text).
# Ming-3.0-tts-0.5b (MIT), built-in voice, one fixed setting for every call. Writes
# /kaggle/working/<id>.wav (mono 16-bit, the model's own sample rate) and /kaggle/working/ming.json.
import base64, json, os, subprocess, sys, time, traceback

JOB = json.loads(base64.b64decode("__JOB_B64__").decode())
W = "/kaggle/working"
T = "/kaggle/tmp"
os.makedirs(T, exist_ok=True)
info = {"steps": [], "calls": []}


def step(name, cmd):
    t = time.time()
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    info["steps"].append({"step": name, "rc": r.returncode, "s": round(time.time() - t, 1),
                          "tail": (r.stdout + r.stderr)[-1500:]})
    json.dump(info, open(f"{W}/ming.json", "w"), indent=1)
    return r.returncode == 0


step("clone", f"git clone -q --depth 1 https://github.com/inclusionAI/Ming-3.0-tts.git {T}/ming")
# Kaggle's own torch/torchaudio stay; the rest of the 0.5b requirements are pinned as the repo says.
step("pip", "pip install -q 'transformers==4.46.3' 'accelerate==1.3.0' 'x_transformers==2.9.2' "
            "'diffusers==0.33.0' tokenizers huggingface_hub soundfile tqdm loguru onnxruntime inflect einops packaging")
step("download", f"python -c \"from huggingface_hub import snapshot_download as s; "
                 f"s('{JOB.get('repo', 'inclusionAI/Ming-3.0-tts-0.5b')}', local_dir='{T}/model')\"")
step("gpu", "nvidia-smi --query-gpu=name,memory.total --format=csv")

WORKER = r'''
import json, os, sys, time, torch, numpy as np, soundfile as sf
job = json.load(open(sys.argv[1])); dtype = sys.argv[2]; out = sys.argv[3]
os.chdir(sys.argv[4]); sys.path.insert(0, sys.argv[4])
if dtype != "bf16":
    for f in ("ming_tts.py", "modeling_bailingmm.py"):
        s = open(f).read().replace("torch.bfloat16", "torch.float32")
        open(f, "w").write(s)
from ming_tts import MingTTS
model = MingTTS(sys.argv[5], text_normalization=False)
res = {"dtype": dtype, "sample_rate": model.sample_rate, "calls": []}
def reseed():
    torch.manual_seed(int(job["seed"])); np.random.seed(int(job["seed"]))
for c in job["calls"]:
    reseed()
    t = time.time()
    kw = dict(task="IP", controls={"ip": job["voice"]}, use_zero_spk_emb=True,
              temperature=float(job["temperature"]), cfg=float(job["cfg"]), sigma=float(job["sigma"]))
    if job.get("split") == "sentences":
        # The repo's splitter drops the space after commas and cuts inside sentences; send each sentence as
        # written (raw_text) and join with a fixed gap.
        import re
        parts = [x for x in re.split(r"(?<=[.!?])\s+", c["text"].strip()) if x]
        gap = np.zeros(int(float(job.get("gap_s", 0.3)) * model.sample_rate), dtype=np.float32)
        pieces = []
        for x in parts:
            if job.get("seed_per") == "sentence":
                reseed()
            w = model.synthesize(text=x, raw_text=True, **kw).detach().float().cpu().numpy().reshape(-1)
            pieces += [w, gap]
        a = np.concatenate(pieces[:-1])
    else:
        a = model.synthesize(text=c["text"], **kw).detach().float().cpu().numpy().reshape(-1)
    sf.write(os.path.join(out, c["id"] + ".wav"), a, model.sample_rate, subtype="PCM_16")
    res["calls"].append({"id": c["id"], "s": round(time.time() - t, 1), "samples": int(a.shape[0])})
json.dump(res, open(os.path.join(out, "worker.json"), "w"), indent=1)
'''
open(f"{T}/worker.py", "w").write(WORKER)
json.dump(JOB, open(f"{T}/job.json", "w"))
ok = False
for dtype in ("bf16", "fp32"):
    if dtype == "fp32":
        step("reclone", f"rm -rf {T}/ming && git clone -q --depth 1 https://github.com/inclusionAI/Ming-3.0-tts.git {T}/ming")
    ok = step("synth-" + dtype, f"cd {T}/ming && python {T}/worker.py {T}/job.json {dtype} {W} {T}/ming {T}/model")
    if ok:
        break
info["ok"] = ok
json.dump(info, open(f"{W}/ming.json", "w"), indent=1)

"""Ming-3.0-tts-0.5b engine for the encrypted voice relay: runs on a PRIVATE Kaggle GPU notebook.
Needs the Kaggle token in KAGGLE_SECRET (repository secret KAGGLE_KEY); the account name comes from
the encrypted job ("kaggle_user").

job.json:
  {"engine": "ming", "kaggle_user": "...", "voice": "...", "seed": ..., "temperature": ..., "cfg": ..., "sigma": ...,
   "accelerator": "NvidiaTeslaT4", "calls": [{"id": "c1", "text": "c1.txt"}, ...]}
The kernel code is kaggle/aiwa_voice_ming.py with the job (texts included) embedded as base64; the
notebook is private, gets a random neutral name, and is deleted after its output is collected.
Nothing goes through tools/kaggle_jobs.py (that path commits outputs to the public repo).
Output: OUT/<id>.wav, OUT/ming.json (kernel steps), OUT/worker.json, OUT/kaggle.json.
"""
import base64, json, os, secrets, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def needed_files(job):
    return [c["text"] for c in job.get("calls", [])]


def sh(cmd, env, timeout=600):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    out = (r.stdout + r.stderr)
    for s in (env.get("KAGGLE_KEY"), env.get("KAGGLE_API_TOKEN")):
        if s:
            out = out.replace(s, "***")
    return r.returncode, out[-2000:]


def run(job, in_dir, out_dir):
    tok = os.environ.get("KAGGLE_SECRET", "").strip()
    if not tok:
        print("status no-gpu-key")
        return 1
    rc, o = sh([sys.executable, "-m", "pip", "install", "-q", "kaggle"], dict(os.environ))
    print("pip kaggle", rc, o[-300:])
    USER = job["kaggle_user"]
    env = dict(os.environ, KAGGLE_USERNAME=USER)
    env.pop("KAGGLE_SECRET", None)
    env["KAGGLE_API_TOKEN" if tok.startswith("KGAT_") else "KAGGLE_KEY"] = tok
    kjob = {k: job[k] for k in ("voice", "seed", "seed_per", "temperature", "cfg", "sigma", "repo", "split", "gap_s") if k in job}
    kjob["calls"] = [{"id": c["id"], "text": open(os.path.join(in_dir, c["text"]), encoding="utf-8").read().strip()}
                     for c in job["calls"]]
    code = open(os.path.join(ROOT, "kaggle", "aiwa_voice_ming.py"), encoding="utf-8").read()
    code = code.replace("\"__JOB_B64__\"", "\"" + base64.b64encode(json.dumps(kjob).encode()).decode() + "\"", 1)
    slug = "vr-" + secrets.token_hex(5)
    kd = tempfile.mkdtemp()
    open(os.path.join(kd, "k.py"), "w", encoding="utf-8").write(code)
    meta = {"id": f"{USER}/{slug}", "title": slug, "code_file": "k.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
            "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
    if job.get("accelerator"):
        meta["machine_shape"] = job["accelerator"]
    json.dump(meta, open(os.path.join(kd, "kernel-metadata.json"), "w"))
    rec = {"slug": slug, "steps": []}
    rc, o = sh(["kaggle", "kernels", "push", "-p", kd], env)
    rec["steps"].append({"push": rc, "out": o})
    shutil.rmtree(kd, ignore_errors=True)
    if rc != 0 or "error" in o.lower() and "successfully" not in o.lower():
        print("status gpu-job-start-failed")
        json.dump(rec, open(os.path.join(out_dir, "kaggle.json"), "w"), indent=1)
        return 1
    print("status gpu-job-started")
    t0, state = time.time(), ""
    while time.time() - t0 < float(job.get("timeout_min", 90)) * 60:
        time.sleep(45)
        rc, o = sh(["kaggle", "kernels", "status", f"{USER}/{slug}"], env, timeout=120)
        low = o.lower()
        state = next((s for s in ("complete", "error", "cancel") if s in low), "running")
        if state != "running":
            break
    rec["state"] = state
    rec["wait_s"] = round(time.time() - t0)
    print("status gpu-job-" + state)
    od = tempfile.mkdtemp()
    rc, o = sh(["kaggle", "kernels", "output", f"{USER}/{slug}", "-p", od], env, timeout=900)
    rec["steps"].append({"output": rc, "out": o[-500:]})
    got = 0
    for f in os.listdir(od):
        if f.endswith((".wav", ".json", ".log")):
            shutil.move(os.path.join(od, f), os.path.join(out_dir, f if not f.endswith(".log") else "kernel.log"))
            got += f.endswith(".wav")
    shutil.rmtree(od, ignore_errors=True)
    rc, o = sh(["kaggle", "kernels", "delete", f"{USER}/{slug}", "-y"], env, timeout=120)
    rec["steps"].append({"delete": rc, "out": o[-300:]})
    print("status gpu-job-removed" if rc == 0 else "status gpu-job-not-removed")
    json.dump(rec, open(os.path.join(out_dir, "kaggle.json"), "w"), indent=1)
    ok = got == len(job["calls"])
    print("status audio-" + ("complete" if ok else "missing"))
    return 0 if ok else 1

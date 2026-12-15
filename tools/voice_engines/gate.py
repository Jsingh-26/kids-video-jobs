"""Gate 1 (machine checks) for narration takes, as an engine of the encrypted voice relay.
Also runs locally: python3 tools/voice_engines/gate.py IN_DIR OUT_DIR (IN_DIR/job.json).

job.json:
  {"engine": "gate", "whisper": "medium.en",
   "script": {"c1": "c1.txt", "c2": "c2.txt", "c3": "c3.txt"},
   "sets": [{"name": "s1", "runs": [{"run": 1, "files": {"c1": "a.wav", "c2": "b.wav", "c3": "c.wav"}}, ...]}]}
Each file is one TTS call. Per set it measures, with every call trimmed and levelled to one speech RMS:
- voice: WeSpeaker ResNet34-LM (ONNX) embeddings on 6 s windows, 3 s hop. join = last two windows of
  call k against the first two of call k+1 (same run); across_runs = same chunk, run 1 against run 2;
  across_calls = whole-call means, every pair of different calls; within = first against second half
  of one call (what one steady call does; used to reset the pass line).
- pitch: Praat F0 median in semitones; join step = last 3 s voiced of call k against first 3 s of k+1.
- loudness: LUFS of the last 3 s against the first 3 s of the next call, after levelling.
- words: faster-whisper against the script after normalising both sides; errors on product names.
- pace: words a minute over the trimmed call, longest pause inside a call, clipped first/last word.
Output: OUT/gate.json. Prints "status ..." words only.
"""
import json, math, os, re, subprocess, sys, tempfile

DEPS = ["numpy", "soundfile", "onnxruntime", "kaldi-native-fbank", "faster-whisper", "praat-parselmouth",
        "pyloudnorm", "jiwer", "huggingface_hub", "imageio-ffmpeg"]
TARGET_DBFS = -20.0
NAMES = ["claude", "clasp", "apps script", "code dot gs", "code dot js", "google sheet", "word", "excel",
         "pdf", "npm", "google"]


def needed_files(job):
    files = list(job["script"].values())
    for s in job["sets"]:
        for r in s["runs"]:
            files += list(r["files"].values())
    return files


# ---------------------------------------------------------------- text
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num_words(n % 100))
    return str(n)


def norm(t):
    t = t.lower().replace("’", "'").replace("colour", "color")
    t = t.replace("@", " at ").replace("/", " slash ")
    t = re.sub(r"(?<=\w)\.(?=[a-z])", " dot ", t)          # code.gs -> code dot gs, nodejs.org
    t = re.sub(r"(?<![\w])-(?=[a-z])", " dash ", t)          # -g -> dash g
    t = re.sub(r"(\d+)%", lambda m: m.group(1) + " percent", t)
    t = re.sub(r"\d+", lambda m: " " + num_words(m.group(0)) + " ", t)
    t = t.replace("-", " ")
    t = re.sub(r"[^a-z' ]+", " ", t).replace("'", "")
    w = t.split()
    out, i = [], 0
    while i < len(w):                                        # n p m -> npm, g s -> gs, j s -> js, i d -> id
        if len(w[i]) == 1:
            j = i
            while j < len(w) and len(w[j]) == 1:
                j += 1
            if j - i >= 2 and not all(x in ("a", "i") for x in w[i:j]):
                out.append("".join(w[i:j]))
                i = j
                continue
        out.append(w[i])
        i += 1
    return " ".join(out)


def name_count(t, name):
    return len(re.findall(r"\b" + re.escape(name) + r"\b", t))


# ---------------------------------------------------------------- audio
def ffmpeg():
    import shutil
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def load16(path, sr=16000):
    import numpy as np
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def trim_level(a, sr):
    import numpy as np
    fr = int(0.01 * sr)
    n = len(a) // fr
    e = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    on = np.where(e > e.max() * 10 ** (-45 / 20))[0]
    s0 = max(0, on[0] * fr - int(0.03 * sr))
    s1 = min(len(a), (on[-1] + 1) * fr + int(0.06 * sr))
    a = a[s0:s1].astype(np.float32)
    act = np.abs(a) > 10 ** (-40 / 20) * np.abs(a).max()
    rms = float(np.sqrt(np.mean(a[act] ** 2)))
    return a * (10 ** (TARGET_DBFS / 20) / rms), (s0 / sr, s1 / sr)


class Embedder:
    def __init__(self):
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        p = hf_hub_download("Wespeaker/wespeaker-voxceleb-resnet34-LM", "voxceleb_resnet34_LM.onnx")
        so = ort.SessionOptions()
        so.intra_op_num_threads = 4
        self.s = ort.InferenceSession(p, so, providers=["CPUExecutionProvider"])
        self.inp = self.s.get_inputs()[0].name

    def __call__(self, a, sr=16000):
        import numpy as np, kaldi_native_fbank as knf
        o = knf.FbankOptions()
        o.frame_opts.samp_freq = sr
        o.frame_opts.dither = 0.0
        o.frame_opts.window_type = "hamming"
        o.frame_opts.frame_length_ms = 25
        o.frame_opts.frame_shift_ms = 10
        o.mel_opts.num_bins = 80
        o.energy_floor = 0.0
        f = knf.OnlineFbank(o)
        f.accept_waveform(sr, (a * 32768).tolist())
        f.input_finished()
        x = np.stack([f.get_frame(i) for i in range(f.num_frames_ready)]).astype(np.float32)
        x = x - x.mean(0, keepdims=True)
        e = self.s.run(None, {self.inp: x[None]})[0][0]
        return e / (np.linalg.norm(e) + 1e-9)


def windows(a, sr=16000, win=6.0, hop=3.0):
    n, w, h = len(a), int(win * sr), int(hop * sr)
    if n <= w:
        return [a]
    return [a[i:i + w] for i in range(0, n - w + 1, h)]


def cos(u, v):
    import numpy as np
    u, v = np.asarray(u), np.asarray(v)
    return float(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9))


def mean_emb(es):
    import numpy as np
    m = np.mean(es, axis=0)
    return m / (np.linalg.norm(m) + 1e-9)


def f0_track(a, sr):
    import parselmouth
    snd = parselmouth.Sound(a.astype("float64"), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=65, pitch_ceiling=320)
    return p.xs(), p.selected_array["frequency"]


def semis(hz):
    return 12 * math.log2(hz / 100.0)


def median(x):
    x = sorted(x)
    if not x:
        return None
    m = len(x) // 2
    return x[m] if len(x) % 2 else (x[m - 1] + x[m]) / 2


def edge_f0(ts, f, start, dur=3.0, sr_end=None):
    import numpy as np
    v = [(t, x) for t, x in zip(ts, f) if x > 0]
    if not v:
        return None
    if start:
        sel = [x for t, x in v if t <= v[0][0] + dur]
    else:
        sel = [x for t, x in v if t >= v[-1][0] - dur]
    return float(np.median([semis(x) for x in sel])) if sel else None


def lufs(a, sr):
    import pyloudnorm as pyln
    return float(pyln.Meter(sr, block_size=0.4).integrated_loudness(a.astype("float64")))


def pauses(a, sr):
    import numpy as np
    fr = int(0.02 * sr)
    n = len(a) // fr
    e = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    thr = e.max() * 10 ** (-38 / 20)
    longest = run = 0
    for x in e:
        run = run + 1 if x < thr else 0
        longest = max(longest, run)
    return longest * 0.02


def run(job, in_dir, out_dir):
    if os.environ.get("GITHUB_ACTIONS"):
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + DEPS, capture_output=True, text=True)
        print("pip", r.returncode, (r.stdout + r.stderr)[-800:])
        print("status deps-" + ("ok" if r.returncode == 0 else "failed"))
        import importlib, site
        for d in [site.getusersitepackages()] + site.getsitepackages():
            if d not in sys.path:
                sys.path.append(d)
        importlib.invalidate_caches()
    import numpy as np, jiwer
    from faster_whisper import WhisperModel
    emb = Embedder()
    print("status embedder-ready")
    wm = WhisperModel(job.get("whisper", "medium.en"), device="cpu", compute_type="int8", cpu_threads=4)
    print("status whisper-ready")
    script = {k: open(os.path.join(in_dir, v), encoding="utf-8").read().strip() for k, v in job["script"].items()}
    res = {"sets": []}
    for s in job["sets"]:
        calls = []
        for r in s["runs"]:
            for cid, fn in r["files"].items():
                raw = load16(os.path.join(in_dir, fn))
                a, (t0, t1) = trim_level(raw, 16000)
                ws = windows(a)
                es = [emb(w) for w in ws]
                ts, f = f0_track(a, 16000)
                voiced = [semis(x) for x in f if x > 0]
                segs, _ = wm.transcribe(a, beam_size=5, word_timestamps=True, vad_filter=False, language="en")
                words = [(w.start, w.end, w.word) for sg in segs for w in sg.words]
                hyp = " ".join(w[2] for w in words)
                ref_n, hyp_n = norm(script[cid]), norm(hyp)
                out = jiwer.process_words(ref_n, hyp_n)
                errs = []
                for al in out.alignments[0]:
                    if al.type != "equal":
                        errs.append({"type": al.type,
                                     "ref": " ".join(out.references[0][al.ref_start_idx:al.ref_end_idx]),
                                     "hyp": " ".join(out.hypotheses[0][al.hyp_start_idx:al.hyp_end_idx])})
                name_err = {n: name_count(ref_n, n) - name_count(hyp_n, n) for n in NAMES
                            if name_count(ref_n, n) != name_count(hyp_n, n)}
                dur = len(a) / 16000
                nref = len(ref_n.split())
                calls.append({
                    "run": r["run"], "chunk": cid, "file": fn, "dur_s": round(dur, 2),
                    "trim": [round(t0, 3), round(t1, 3), round(len(raw) / 16000, 3)],
                    "wpm": round(nref / dur * 60, 1), "longest_pause_s": round(pauses(a, 16000), 2),
                    "first_word_start": round(words[0][0], 3) if words else None,
                    "last_word_end": round(words[-1][1], 3) if words else None,
                    "wer": round(out.wer, 4), "ref_words": nref, "errors": errs, "name_errors": name_err,
                    "hyp": hyp_n, "f0_median_st": round(float(np.median(voiced)), 2) if voiced else None,
                    "f0_head_st": edge_f0(ts, f, True), "f0_tail_st": edge_f0(ts, f, False),
                    "lufs_head": lufs(a[:3 * 16000], 16000), "lufs_tail": lufs(a[-3 * 16000:], 16000),
                    "lufs_all": lufs(a, 16000),
                    "_e": [e.tolist() for e in es]})
                print("status call-measured")
        # voice similarity
        E = {(c["run"], c["chunk"]): [np.array(e) for e in c["_e"]] for c in calls}
        order = list(job["script"].keys())
        joins, pitch, loud = [], [], []
        for r in s["runs"]:
            ids = [k for k in order if k in r["files"]]
            for a_, b_ in zip(ids, ids[1:]):
                ca = next(c for c in calls if c["run"] == r["run"] and c["chunk"] == a_)
                cb = next(c for c in calls if c["run"] == r["run"] and c["chunk"] == b_)
                ea, eb = E[(r["run"], a_)], E[(r["run"], b_)]
                joins.append({"run": r["run"], "join": f"{a_}-{b_}", "sim": round(cos(mean_emb(ea[-2:]), mean_emb(eb[:2])), 3)})
                if ca["f0_tail_st"] is not None and cb["f0_head_st"] is not None:
                    pitch.append({"run": r["run"], "join": f"{a_}-{b_}", "step_st": round(abs(cb["f0_head_st"] - ca["f0_tail_st"]), 2)})
                loud.append({"run": r["run"], "join": f"{a_}-{b_}", "step_lu": round(abs(cb["lufs_head"] - ca["lufs_tail"]), 2)})
        runs = sorted({c["run"] for c in calls})
        across_runs = []
        if len(runs) > 1:
            for k in order:
                if (runs[0], k) in E and (runs[1], k) in E:
                    across_runs.append({"chunk": k, "sim": round(cos(mean_emb(E[(runs[0], k)]), mean_emb(E[(runs[1], k)])), 3),
                                        "f0_step_st": round(abs(next(c for c in calls if c["run"] == runs[0] and c["chunk"] == k)["f0_median_st"]
                                                                - next(c for c in calls if c["run"] == runs[1] and c["chunk"] == k)["f0_median_st"]), 2)})
        keys = list(E.keys())
        across_calls = [round(cos(mean_emb(E[x]), mean_emb(E[y])), 3) for i, x in enumerate(keys) for y in keys[i + 1:]]
        within = []
        for k, es in E.items():
            if len(es) >= 4:
                h = len(es) // 2
                within.append(round(cos(mean_emb(es[:h]), mean_emb(es[h:])), 3))
        for c in calls:
            c.pop("_e")
        tot_ref = sum(c["ref_words"] for c in calls)
        res["sets"].append({
            "name": s["name"], "calls": calls, "joins": joins, "pitch_joins": pitch, "loud_joins": loud,
            "across_runs": across_runs, "across_calls": across_calls, "within_call": within,
            "summary": {
                "sim_join_median": median([j["sim"] for j in joins]),
                "sim_join_min": min([j["sim"] for j in joins], default=None),
                "sim_across_runs_median": median([x["sim"] for x in across_runs]),
                "sim_across_calls_median": median(across_calls), "sim_across_calls_min": min(across_calls, default=None),
                "sim_within_median": median(within), "sim_within_min": min(within, default=None),
                "pitch_step_median": median([p["step_st"] for p in pitch]), "pitch_step_max": max([p["step_st"] for p in pitch], default=None),
                "loud_step_median": median([p["step_lu"] for p in loud]), "loud_step_max": max([p["step_lu"] for p in loud], default=None),
                "wer_weighted": round(sum(c["wer"] * c["ref_words"] for c in calls) / max(1, tot_ref), 4),
                "name_errors": sum(sum(abs(v) for v in c["name_errors"].values()) for c in calls),
                "wpm_min": min(c["wpm"] for c in calls), "wpm_max": max(c["wpm"] for c in calls),
                "longest_pause_s": max(c["longest_pause_s"] for c in calls),
                "f0_median_spread_st": round(max(c["f0_median_st"] for c in calls) - min(c["f0_median_st"] for c in calls), 2)}})
        print("status set-done")
    json.dump(res, open(os.path.join(out_dir, "gate.json"), "w"), indent=1)
    return 0


if __name__ == "__main__":
    i, o = sys.argv[1], sys.argv[2]
    os.makedirs(o, exist_ok=True)
    sys.exit(run(json.load(open(os.path.join(i, "job.json"))), i, o))

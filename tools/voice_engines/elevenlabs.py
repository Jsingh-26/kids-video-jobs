"""ElevenLabs engine (direct API) for the encrypted voice relay. Standard library only.
Key: ELEVENLABS_API_KEY. The AIWA key is on the FREE plan: listening tests only, never a published
video (the free plan bars commercial use).

job.json:
  {"engine": "elevenlabs", "voice_id": "...", "models": ["eleven_v4", "eleven_v3", "eleven_multilingual_v2"],
   "settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": true, "speed": 1.0},
   "seed": 11, "output_format": "mp3_44100_128", "gap_s": 5, "max_chars": 7000,
   "calls": [{"id": "c1", "text": "c1.txt"}, ...]}
The model is the first entry of "models" that the account lists for text to speech; if that model is
refused as paid-only (402/403, nothing charged) the next is tried for the FIRST call only, then the
model is locked for every call. Usage is read before and after (OUT/usage.json). Stops before any
call if the characters needed exceed what is left or max_chars.
"""
import json, os, time, urllib.error, urllib.request

API = "https://api.elevenlabs.io"


def needed_files(job):
    return [c["text"] for c in job.get("calls", [])]


def _req(key, path, body=None, accept="application/json"):
    h = {"xi-api-key": key, "Accept": accept}
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    return urllib.request.Request(API + path, data=data, headers=h, method="POST" if data else "GET")


def _get(key, path):
    with urllib.request.urlopen(_req(key, path), timeout=60) as r:
        return json.load(r)


def _usage(key):
    s = _get(key, "/v1/user/subscription")
    return {k: s.get(k) for k in ("tier", "character_count", "character_limit",
                                  "next_character_count_reset_unix", "status")}


def run(job, in_dir, out_dir):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        print("status no-key")
        return 1
    texts = [(c["id"], open(os.path.join(in_dir, c["text"]), encoding="utf-8").read().strip())
             for c in job["calls"]]
    need = sum(len(t) for _, t in texts)
    rec = {"need_chars": need, "calls": []}
    try:
        rec["before"] = _usage(key)
    except Exception as e:
        rec["before_error"] = repr(e)[:300]
        print("status usage-unreadable")
        json.dump(rec, open(os.path.join(out_dir, "usage.json"), "w"), indent=1)
        return 1
    left = (rec["before"].get("character_limit") or 0) - (rec["before"].get("character_count") or 0)
    if need > left or need > int(job.get("max_chars", 10 ** 9)):
        print("status not-enough-quota")
        json.dump(rec, open(os.path.join(out_dir, "usage.json"), "w"), indent=1)
        return 75
    try:
        listed = [m.get("model_id") for m in _get(key, "/v1/models") if m.get("can_do_text_to_speech")]
    except Exception as e:
        listed = []
        rec["models_error"] = repr(e)[:300]
    rec["models_listed"] = listed
    prefs = [m for m in job["models"] if not listed or m in listed]
    locked = None
    fmt = job.get("output_format", "mp3_44100_128")
    ext = ".mp3" if fmt.startswith("mp3") else ".wav"
    for n, (cid, text) in enumerate(texts, 1):
        if n > 1:
            time.sleep(float(job.get("gap_s", 5)))
        tries = [locked] if locked else prefs
        ok = False
        for model in tries:
            body = {"text": text, "model_id": model, "voice_settings": job.get("settings", {})}
            if job.get("seed") is not None:
                body["seed"] = job["seed"]
            entry = {"id": cid, "model": model, "chars": len(text)}
            try:
                with urllib.request.urlopen(_req(key, f"/v1/text-to-speech/{job['voice_id']}?output_format={fmt}",
                                                 body, accept="audio/mpeg"), timeout=600) as r:
                    data = r.read()
                    entry["headers"] = {k: r.headers.get(k) for k in ("x-character-count", "request-id",
                                                                       "content-type")}
                if len(data) < 2000:
                    entry["error"] = "reply too small"
                    rec["calls"].append(entry)
                    break
                open(os.path.join(out_dir, cid + ext), "wb").write(data)
                entry["ok"] = True
                rec["calls"].append(entry)
                locked, ok = model, True
                break
            except urllib.error.HTTPError as e:
                entry["http"] = e.code
                entry["error"] = e.read().decode(errors="replace")[:600]
                rec["calls"].append(entry)
                if e.code in (402, 403) and not locked:
                    continue          # model not on this plan, nothing charged: next preferred model
                break
            except Exception as e:
                entry["error"] = repr(e)[:300]
                rec["calls"].append(entry)
                break
        print(f"status call-{n} " + ("ok" if ok else "failed"))
        if not ok:
            break
    try:
        rec["after"] = _usage(key)
    except Exception as e:
        rec["after_error"] = repr(e)[:300]
    rec["model_locked"] = locked
    json.dump(rec, open(os.path.join(out_dir, "usage.json"), "w"), indent=1)
    return 0 if sum(1 for c in rec["calls"] if c.get("ok")) == len(texts) else 1

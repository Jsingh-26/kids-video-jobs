"""Gemini TTS engine for the encrypted voice relay. Standard library only. Key: GEMINI_API_KEY
(the workflow maps the AIWA secret GEMINI_API_KEY_AIWA to it; no other key is ever used).

job.json:
  {"engine": "gemini", "model": "gemini-3.8-flash-tts", "voice": "Charon",
   "style": "short constant style line or empty", "style_mode": "metadata" | "prefix" | "none",
   "api": "generate" | "interactions", "temperature": 0.7, "seed": 11, "gap_s": 25,
   "calls": [{"id": "c1", "text": "c1.txt"}, ...]}
One model, one voice, no fallback to another model. Each call is made once; a per-minute 429 waits
and tries again (twice at most), a 500/503 tries twice more, a daily 429 stops the whole job with
exit 75 so the rest can be run the next day. Output: OUT/<id>.wav (24 kHz mono 16-bit) and
OUT/calls.json (HTTP codes, model, settings actually sent). Public log: "status call-N ok" etc.
"""
import base64, json, os, re, sys, time, urllib.error, urllib.request, wave

API = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com")


def needed_files(job):
    return [c["text"] for c in job.get("calls", [])]


def _quota_kind(txt):
    try:
        details = json.loads(txt)["error"].get("details", [])
    except Exception:
        return "day", None
    ids, delay = [], None
    for det in details:
        for v in det.get("violations", []):
            ids.append(v.get("quotaId", ""))
        if "retryDelay" in det:
            try:
                delay = float(str(det["retryDelay"]).rstrip("s") or 0)
            except ValueError:
                pass
    if ids and all("PerMinute" in i for i in ids) and delay is not None and delay <= 65:
        return "minute", delay
    return "day", delay


def _body_generate(job, text):
    style = (job.get("style") or "").strip()
    mode = job.get("style_mode", "metadata" if style else "none")
    part = {"text": text}
    if style and mode == "prefix":
        part = {"text": f"{style}\n\n{text}"}
    elif style and mode == "metadata":
        part["speech_metadata"] = {"style": style}
    gen = {"responseModalities": ["AUDIO"],
           "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": job["voice"]}}}}
    if job.get("temperature") is not None:
        gen["temperature"] = job["temperature"]
    if job.get("seed") is not None:
        gen["seed"] = job["seed"]
    return f"{API}/v1beta/models/{job['model']}:generateContent", {"contents": [{"parts": [part]}],
                                                                   "generationConfig": gen}


def _body_interactions(job, text):
    content = {"type": "text", "text": text}
    style = (job.get("style") or "").strip()
    if style and job.get("style_mode", "metadata") != "none":
        content["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = {"model": job["model"], "input": [{"type": "user_input", "content": [content]}],
            "response_format": {"type": "audio", "mime_type": "audio/l16", "sample_rate": 24000},
            "generation_config": {"speech_config": [{"voice": job["voice"]}]}}
    if job.get("temperature") is not None:
        body["generation_config"]["temperature"] = job["temperature"]
    if job.get("seed") is not None:
        body["generation_config"]["seed"] = job["seed"]
    return f"{API}/v1beta/interactions", body


def _find_audio(d, path=""):
    """First base64 audio payload anywhere in the answer, with its mime type if given."""
    if isinstance(d, dict):
        mime = str(d.get("mimeType") or d.get("mime_type") or "")
        data = d.get("data")
        if isinstance(data, str) and len(data) > 1000 and ("audio" in mime or not mime):
            return data, mime
        for k, v in d.items():
            r = _find_audio(v, path + "/" + k)
            if r:
                return r
    elif isinstance(d, list):
        for i, v in enumerate(d):
            r = _find_audio(v, f"{path}[{i}]")
            if r:
                return r
    return None


def _shape(d, depth=0):
    """Keys only, for the encrypted log when no audio came back."""
    if depth > 5:
        return "..."
    if isinstance(d, dict):
        return {k: _shape(v, depth + 1) for k, v in d.items()}
    if isinstance(d, list):
        return [_shape(d[0], depth + 1)] if d else []
    return type(d).__name__


def _write_wav(path, b64, mime):
    raw = base64.b64decode(b64)
    if raw[:4] == b"RIFF":
        open(path, "wb").write(raw)
        return
    rate = 24000
    m = re.search(r"rate=(\d+)", mime or "")
    if m:
        rate = int(m.group(1))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(raw)


def run(job, in_dir, out_dir):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("status no-key")
        return 1
    build = _body_interactions if job.get("api") == "interactions" else _body_generate
    log = []
    if job.get("design"):
        # Voice design: create one stored voice from a description, then use its voice_... id for every call.
        req = urllib.request.Request(f"{API}/v1beta/voices", data=json.dumps(job["design"]).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
            vid = d.get("id") or d.get("name") or (d.get("voice") or {}).get("id")
            found = _find_audio(d)
            if found:
                _write_wav(os.path.join(out_dir, "design-sample.wav"), *found)
            log.append({"design": "ok", "ok": True, "voice_id": vid, "shape": _shape(d)})
            if not vid:
                print("status design-no-id")
                json.dump(log, open(os.path.join(out_dir, "calls.json"), "w"), indent=1)
                return 1
            job = dict(job, voice=str(vid).split("/")[-1])
            print("status design-ok")
        except urllib.error.HTTPError as e:
            log.append({"design": "failed", "http": e.code, "error": e.read().decode(errors="replace")[:1500]})
            print(f"status design-http-{e.code}")
            json.dump(log, open(os.path.join(out_dir, "calls.json"), "w"), indent=1)
            return 75 if e.code == 429 else 1
    for n, call in enumerate(job["calls"], 1):
        if n > 1:
            time.sleep(float(job.get("gap_s", 25)))
        text = open(os.path.join(in_dir, call["text"]), encoding="utf-8").read().strip()
        url, body = build(job, text)
        sent = {k: v for k, v in body.items() if k not in ("contents", "input")}
        entry = {"id": call["id"], "model": job["model"], "sent": sent, "tries": []}
        log.append(entry)
        minute = busy = empty = 0
        while True:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    d = json.load(r)
                found = _find_audio(d)
                if not found:
                    entry["tries"].append({"http": 200, "no_audio": True, "shape": _shape(d),
                                           "finish": str((d.get("candidates") or [{}])[0].get("finishReason"))})
                    if empty < 1:
                        empty += 1
                        time.sleep(10)
                        continue
                    print(f"status call-{n} no-audio")
                    break
                _write_wav(os.path.join(out_dir, call["id"] + ".wav"), *found)
                entry["tries"].append({"http": 200, "mime": found[1],
                                       "usage": d.get("usageMetadata") or d.get("usage")})
                entry["ok"] = True
                print(f"status call-{n} ok")
                break
            except urllib.error.HTTPError as e:
                txt = e.read().decode(errors="replace")
                entry["tries"].append({"http": e.code, "error": txt[:1500]})
                if e.code == 429:
                    kind, delay = _quota_kind(txt)
                    if kind == "minute" and minute < 2:
                        minute += 1
                        time.sleep((delay or 30) + 3)
                        continue
                    print(f"status call-{n} daily-quota")
                    json.dump(log, open(os.path.join(out_dir, "calls.json"), "w"), indent=1)
                    return 75
                if e.code in (500, 503, 504) and busy < 2:
                    busy += 1
                    time.sleep(20 * busy)
                    continue
                print(f"status call-{n} http-{e.code}")
                break
            except Exception as e:
                entry["tries"].append({"error": repr(e)[:500]})
                print(f"status call-{n} error")
                break
    json.dump(log, open(os.path.join(out_dir, "calls.json"), "w"), indent=1)
    return 0 if all(e.get("ok") for e in log) else 1

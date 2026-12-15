"""Kie.ai market engine (text to speech) for the encrypted voice relay. Standard library only.
Key: KIE_API_KEY. Kie bills in credits; this engine enforces a hard spend cap from the job.

job.json (every model, voice and setting comes from the job; nothing is defaulted here):
  {"engine": "kie_elevenlabs", "max_credits": N, "poll_s": ..., "timeout_s": ...,
   "calls": [{"id": "k1", "model": "...", "text": "k1.txt", "input": {...}}, ...]}
"input" holds the provider fields other than the text (voice, settings); the text file fills "text",
or, when the call has "text_at" (a list of keys and list indexes into "input"), that nested field.
An empty "calls" list only reads the balance.
Before each call the balance is read; the run stops if it cannot be read or if the credits spent
since the start plus the call's "est_credits" would pass max_credits. A task is created once and
then only polled (never re-created after a timeout). OUT/usage.json holds balances, the raw task
replies (creditsConsumed included) and per-call figures; audio is saved as OUT/<id>.<ext>.
Prints "status ..." words only.
"""
import json, os, time, urllib.error, urllib.request

API = "https://api.kie.ai"


def needed_files(job):
    return [c["text"] for c in job.get("calls", [])]


def _call(key, path, body=None):
    h = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, headers=h, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode(errors="replace")[:800]}


def _balance(key):
    r = _call(key, "/api/v1/chat/credit")
    if isinstance(r, dict) and r.get("code") == 200 and isinstance(r.get("data"), (int, float)):
        return float(r["data"]), r
    return None, r


def run(job, in_dir, out_dir):
    key = os.environ.get("KIE_API_KEY", "").strip()
    rec = {"calls": []}
    save = lambda: json.dump(rec, open(os.path.join(out_dir, "usage.json"), "w"), indent=1)
    if not key:
        print("status no-key")
        return 1
    cap = float(job["max_credits"])
    start, raw = _balance(key)
    rec["balance_start"], rec["balance_start_raw"] = start, raw
    if start is None:
        print("status balance-unreadable")
        save()
        return 1
    print("status balance-read")
    failed = False
    for n, c in enumerate(job.get("calls", []), 1):
        bal, raw = _balance(key)
        entry = {"id": c["id"], "model": c["model"], "balance_before": bal}
        rec["calls"].append(entry)
        if bal is None:
            entry["stop"] = "balance unreadable"
            print("status balance-unreadable")
            failed = True
            break
        if (start - bal) + float(c.get("est_credits", 0)) > cap:
            entry["stop"] = "cap would be passed"
            print("status cap-stop")
            save()
            return 75
        text = open(os.path.join(in_dir, c["text"]), encoding="utf-8").read().strip()
        entry["chars"] = len(text)
        inp = json.loads(json.dumps(c["input"]))
        if c.get("text_at"):
            node = inp
            for k in c["text_at"][:-1]:
                node = node[k]
            node[c["text_at"][-1]] = text
        else:
            inp["text"] = text
        body = {"model": c["model"], "input": inp}
        cr = _call(key, "/api/v1/jobs/createTask", body)
        entry["create"] = cr
        tid = (cr.get("data") or {}).get("taskId") if isinstance(cr, dict) and cr.get("code") == 200 else None
        if not tid:
            print(f"status call-{n} refused")
            failed = True
            bal2, _ = _balance(key)
            entry["balance_after"] = bal2
            continue
        t0 = time.time()
        info = None
        while time.time() - t0 < float(job.get("timeout_s", 600)):
            time.sleep(float(job.get("poll_s", 5)))
            info = _call(key, "/api/v1/jobs/recordInfo?taskId=" + tid)
            st = ((info or {}).get("data") or {}).get("state")
            if st in ("success", "fail"):
                break
        entry["record"] = info
        d = (info or {}).get("data") or {}
        entry["state"] = d.get("state")
        entry["creditsConsumed"] = d.get("creditsConsumed")
        ok = False
        if d.get("state") == "success":
            try:
                urls = json.loads(d.get("resultJson") or "{}").get("resultUrls") or []
                if urls:
                    with urllib.request.urlopen(urls[0], timeout=300) as r:
                        audio = r.read()
                        entry["content_type"] = r.headers.get("content-type")
                    ext = os.path.splitext(urls[0].split("?")[0])[1] or ".mp3"
                    open(os.path.join(out_dir, c["id"] + ext), "wb").write(audio)
                    entry["file"], entry["bytes"] = c["id"] + ext, len(audio)
                    ok = len(audio) > 2000
            except Exception as e:
                entry["download_error"] = repr(e)[:300]
        bal2, _ = _balance(key)
        entry["balance_after"] = bal2
        if bal2 is not None and bal is not None:
            entry["balance_drop"] = round(bal - bal2, 4)
        print(f"status call-{n} " + ("ok" if ok else "failed"))
        if not ok:
            failed = True
        save()
    end, _ = _balance(key)
    rec["balance_end"] = end
    if end is not None:
        rec["spent_total"] = round(start - end, 4)
    save()
    return 1 if failed else 0

"""Make music with Suno through the kie.ai API and save the tracks. Standard library only.

python3 tools/suno.py <out_dir> <name>
Settings come from the environment: MUSIC_PROMPT (non-custom mode idea) or MUSIC_STYLE (custom
mode), MUSIC_TITLE, MUSIC_INSTRUMENTAL (true/false), MUSIC_SECONDS (custom mode, V5_5/V6 only),
MUSIC_MODEL (default V6), MUSIC_NEGATIVE (styles to avoid, custom mode).
Writes <out_dir>/<name>-1.mp3, <name>-2.mp3 ... and <name>.json with the task id and track details.
The API key comes from the KIE_API_KEY environment variable (repository secret KIE_API).
"""
import json, os, sys, time, urllib.error, urllib.request

API = "https://api.kie.ai/api/v1"
out_dir, name = sys.argv[1], sys.argv[2]
key = os.environ.get("KIE_API_KEY", "").strip() or sys.exit("No API key: add the repository secret KIE_API.")
H = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, headers=H,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} from kie.ai {path}: {e.read().decode(errors='replace')[:500]}")


env = lambda k, d="": os.environ.get(k, d).strip()
style, prompt = env("MUSIC_STYLE"), env("MUSIC_PROMPT")
custom = bool(style)
body = {"model": env("MUSIC_MODEL", "V6"), "customMode": custom,
        "instrumental": env("MUSIC_INSTRUMENTAL", "true").lower() == "true",
        # kie.ai requires a callback address; this job polls instead, so it points nowhere useful.
        "callBackUrl": "https://example.com/kie-callback"}
if custom:
    body["style"] = style
    if env("MUSIC_TITLE"): body["title"] = env("MUSIC_TITLE")[:80]
    if env("MUSIC_NEGATIVE"): body["negativeTags"] = env("MUSIC_NEGATIVE")
    if env("MUSIC_SECONDS"): body["duration"] = float(env("MUSIC_SECONDS"))
    if prompt and not body["instrumental"]: body["prompt"] = prompt
elif not env("MUSIC_TASK_ID"):
    body["prompt"] = prompt or sys.exit("Give MUSIC_PROMPT or MUSIC_STYLE.")
task = env("MUSIC_TASK_ID")
if task:  # fetch the tracks of an earlier task; no new generation, nothing spent
    body = {"fetched_existing_task": task}
else:
    r = call("POST", "/generate", body)
    if r.get("code") != 200:
        sys.exit(f"kie.ai refused the job: {r.get('code')} {r.get('msg')}")
    task = r["data"]["taskId"]
print("TASK", task, flush=True)

for i in range(80):  # up to about 20 minutes
    time.sleep(1 if env("MUSIC_TASK_ID") and i == 0 else 15)
    d = call("GET", f"/generate/record-info?taskId={task}").get("data") or {}
    status = d.get("status")
    print("STATUS", status, flush=True)
    ready = [t for t in ((d.get("response") or {}).get("sunoData") or []) if t.get("audioUrl")]
    if status == "SUCCESS" or (status == "CALLBACK_EXCEPTION" and ready):
        break
    if status and ("FAIL" in status or "ERROR" in status or status == "SENSITIVE_WORD_ERROR"):
        sys.exit(f"Suno job ended with {status}: {d.get('errorMessage')}")
else:
    sys.exit("Suno job did not finish in 20 minutes; task " + task)

os.makedirs(out_dir, exist_ok=True)
tracks = (d.get("response") or {}).get("sunoData") or []
info = {"task_id": task, "request": {k: v for k, v in body.items() if k != "callBackUrl"}, "tracks": []}
for n, t in enumerate(tracks, 1):
    url = t.get("audioUrl") or t.get("sourceAudioUrl")
    path = os.path.join(out_dir, f"{name}-{n}.mp3")
    with urllib.request.urlopen(url, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())
    info["tracks"].append({"file": os.path.basename(path), "title": t.get("title"),
                           "duration": t.get("duration"), "tags": t.get("tags"), "id": t.get("id")})
    print("Wrote", path, os.path.getsize(path), "bytes", t.get("duration"), "s", flush=True)
json.dump(info, open(os.path.join(out_dir, name + ".json"), "w"), indent=1)

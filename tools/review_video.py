"""Have Gemini watch a video with sound and answer a prompt. Standard library only.

  python3 tools/review_video.py <video.mp4> <prompt.txt> <out.txt> [context.txt ...]

Uploads the video with the Gemini Files API, waits until it is ready, then asks the free Flash
models in REVIEW_MODELS in turn (see gemini_chain.py: a model out of daily quota is skipped at once,
Pro and "-latest" aliases are left out). Context files (script, captions) are added as text after
the video. Key: GEMINI_API_KEY.

The answer ends with "VERDICT: PASS" or "VERDICT: FIX", recorded with the video's hash in
reviews/index.jsonl. A file that already passed is not sent again unless FORCE=true.
Exit codes: 0 answered or skipped, 75 every model out of daily quota (the workflow then runs the
free partial check and queues a Gemini catch-up), 1 anything else.
"""
import hashlib, json, os, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_chain import generate, model_list

video, prompt_path, out_path, *context = sys.argv[1:]
MIME = {".mp4": "video/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}
# The "video" argument may be several media files joined with commas (e.g. two music takes).
media = video.split(",")
key = os.environ["GEMINI_API_KEY"]
models = model_list(os.environ.get("REVIEW_MODELS"))
force = os.environ.get("FORCE", "").lower() in ("1", "true", "yes")
API = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com")
INDEX = os.path.join(os.path.dirname(out_path) or ".", "index.jsonl")
VERDICT_ASK = ("\n\nEnd your answer with one final line that is exactly \"VERDICT: PASS\" if nothing needs "
               "fixing before release, or \"VERDICT: FIX\" if anything should be fixed.")


def write(text):
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    open(out_path, "w", encoding="utf-8").write(text)
    print("wrote", out_path)


h = hashlib.sha256()
for m in media:
    with open(m, "rb") as f:
        h.update(hashlib.sha256(f.read()).digest())
media_hash = h.hexdigest()
print("media hash", media_hash[:16])

if not force and os.path.exists(INDEX):
    for line in open(INDEX, encoding="utf-8"):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("sha256") == media_hash and row.get("verdict") == "PASS":
            prev = row.get("out", "")
            body = open(prev, encoding="utf-8").read() if prev and os.path.exists(prev) else ""
            write(f"Model: none, skipped. This exact file already passed in {prev} "
                  f"({row.get('model')}, {row.get('at')}). Run with force to check it again.\n\n{body}")
            sys.exit(0)


def call(url, data=None, headers=None, method=None, raw=False):
    h = {"x-goog-api-key": key, **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=900) as r:
        return r if raw else json.load(r)

def upload(path):
    mime = MIME[os.path.splitext(path)[1].lower()]
    size = os.path.getsize(path)
    start = urllib.request.Request(
        f"{API}/upload/v1beta/files", method="POST",
        data=json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(),
        headers={"x-goog-api-key": key, "X-Goog-Upload-Protocol": "resumable",
                 "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(size),
                 "X-Goog-Upload-Header-Content-Type": mime, "Content-Type": "application/json"})
    with urllib.request.urlopen(start, timeout=120) as r:
        upload_url = r.headers["x-goog-upload-url"]
    with open(path, "rb") as f:
        up = urllib.request.Request(upload_url, data=f.read(), method="POST",
                                    headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize",
                                             "Content-Length": str(size)})
    with urllib.request.urlopen(up, timeout=900) as r:
        file = json.load(r)["file"]
    print("uploaded", file["name"], file.get("state"))
    for _ in range(120):
        if file.get("state") == "ACTIVE":
            break
        if file.get("state") == "FAILED":
            sys.exit("Gemini could not process the video.")
        time.sleep(5)
        file = call(f"{API}/v1beta/{file['name']}")
    print("ready", file.get("state"))

    return file


files = [upload(m) for m in media]
parts = []
for m, f in zip(media, files):
    parts.append({"text": f"File: {os.path.basename(m)}"})
    parts.append({"file_data": {"mime_type": f["mimeType"], "file_uri": f["uri"]}})
parts.append({"text": open(prompt_path, encoding="utf-8").read() + VERDICT_ASK})
for c in context:
    parts.append({"text": f"\n--- {os.path.basename(c)} (for reference) ---\n" + open(c, encoding="utf-8").read()})
body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.2}}
answer, used, reason = generate(body, models)
for f in files:
    try:
        call(f"{API}/v1beta/{f['name']}", method="DELETE", raw=True)
    except Exception:
        pass
if not answer:
    print(reason)
    sys.exit(75 if reason == "quota" else 1)
m = re.findall(r"VERDICT:\s*(PASS|FIX)", answer.upper())
verdict = m[-1] if m else "UNKNOWN"
write(f"Model: {used}\n\n{answer.strip()}\n")
with open(INDEX, "a", encoding="utf-8") as f:
    f.write(json.dumps({"sha256": media_hash, "out": out_path, "model": used, "verdict": verdict,
                        "at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}) + "\n")
print("verdict", verdict)

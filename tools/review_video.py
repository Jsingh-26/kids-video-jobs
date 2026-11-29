"""Have Gemini watch a video with sound and answer a prompt. Standard library only.

  python3 tools/review_video.py <video.mp4> <prompt.txt> <out.txt> [context.txt ...]

Uploads the video with the Gemini Files API, waits until it is ready, then asks each model in
REVIEW_MODELS (space separated) in turn, moving on when one is out of quota. Context files
(script, captions) are added as text after the video. Key: GEMINI_API_KEY.
"""
import json, os, sys, time, urllib.error, urllib.request

video, prompt_path, out_path, *context = sys.argv[1:]
MIME = {".mp4": "video/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}
# The "video" argument may be several media files joined with commas (e.g. two music takes).
media = video.split(",")
key = os.environ["GEMINI_API_KEY"]
models = os.environ.get("REVIEW_MODELS", "gemini-pro-latest gemini-flash-latest").split()
API = "https://generativelanguage.googleapis.com"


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
parts.append({"text": open(prompt_path, encoding="utf-8").read()})
for c in context:
    parts.append({"text": f"\n--- {os.path.basename(c)} (for reference) ---\n" + open(c, encoding="utf-8").read()})
body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.2}}).encode()
answer = used = None
for m in models:
    for attempt in range(3):
        try:
            d = call(f"{API}/v1beta/models/{m}:generateContent", body, {"Content-Type": "application/json"}, "POST")
            answer = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
            used = m
            break
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors='replace')
            print(f"HTTP {e.code} from {m} on try {attempt + 1}: {txt[:200]}")
            if e.code == 429:
                delay = None
                try:
                    for det in json.loads(txt)["error"].get("details", []):
                        for v in det.get("violations", []):
                            print("  quota:", v.get("quotaId"), v.get("quotaValue"))
                        if "retryDelay" in det:
                            delay = float(det["retryDelay"].rstrip("s"))
                            print("  retry after", det["retryDelay"])
                except Exception:
                    pass
                if delay is None or delay > 120 or attempt == 2:
                    break
                time.sleep(delay + 5)
                continue
            time.sleep(20)
        except (KeyError, IndexError) as e:
            print(f"No text from {m}: {e}")
            break
    if answer:
        break
for f in files:
    try:
        call(f"{API}/v1beta/{f['name']}", method="DELETE", raw=True)
    except Exception:
        pass
if not answer:
    sys.exit("No model answered.")
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
open(out_path, "w", encoding="utf-8").write(f"Model: {used}\n\n{answer.strip()}\n")
print("wrote", out_path, "with", used)

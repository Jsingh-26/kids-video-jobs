"""Transcribe a WAV in this repo with Gemini, to check what a narration actually says.

python3 tools/transcribe.py audio/<name>.wav audio/<name>.transcript.txt
The API key comes from the GEMINI_API_KEY environment variable (a repository secret).
"""
import base64, json, os, sys, time, urllib.error, urllib.request

src, out = sys.argv[1], sys.argv[2]
key = os.environ.get("GEMINI_API_KEY", "").strip()
if not key:
    sys.exit("No API key: add the repository secret AISTUDIO_API_KEY.")
model = os.environ.get("STT_MODEL", "gemini-flash-latest")
audio = base64.b64encode(open(src, "rb").read()).decode()
body = {"contents": [{"parts": [
    {"inlineData": {"mimeType": "audio/wav", "data": audio}},
    {"text": "Transcribe this audio word for word. Output only the spoken words, one paragraph "
             "per pause longer than half a second. Do not add, fix or summarise anything."}]}]}
req = urllib.request.Request(
    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps(body).encode(), method="POST",
    headers={"Content-Type": "application/json", "x-goog-api-key": key})
for attempt in range(4):
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
        break
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} on try {attempt + 1}: {e.read().decode(errors='replace')[:500]}")
        if e.code in (429, 500, 503) and attempt < 3:
            time.sleep(20 * (attempt + 1)); continue
        sys.exit(1)
text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]).strip()
open(out, "w", encoding="utf-8").write(text + "\n")
print(text)

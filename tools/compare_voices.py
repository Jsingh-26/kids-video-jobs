"""Ask Gemini to listen to several narrations of the same script and compare them.

python3 tools/compare_voices.py <script.txt> <out.txt> <label=audio.wav> [<label=audio.wav> ...]
Audio is converted to 64 kbps mono MP3 first so all takes fit in one request.
The API key comes from the GEMINI_API_KEY environment variable (a repository secret).
"""
import base64, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request

script, out, takes = sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]
key = os.environ.get("GEMINI_API_KEY", "").strip() or sys.exit("No API key: add AISTUDIO_API_KEY.")
model = os.environ.get("COMPARE_MODEL", "gemini-pro-latest")
text = open(script, encoding="utf-8").read().strip()
brief = os.environ.get("COMPARE_BRIEF", "").strip()

parts = [{"text": "The script that every take below reads:\n\n" + text}]
with tempfile.TemporaryDirectory() as t:
    for label, path in takes:
        mp3 = os.path.join(t, label + ".mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-b:a", "64k", mp3], check=True)
        parts.append({"text": f"Take '{label}':"})
        parts.append({"inlineData": {"mimeType": "audio/mpeg",
                                     "data": base64.b64encode(open(mp3, "rb").read()).decode()}})
parts.append({"text": brief})
req = urllib.request.Request(
    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps({"contents": [{"parts": parts}]}).encode(), method="POST",
    headers={"Content-Type": "application/json", "x-goog-api-key": key})
for attempt in range(4):
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
        break
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} on try {attempt + 1}: {e.read().decode(errors='replace')[:500]}")
        if e.code in (429, 500, 503) and attempt < 3:
            time.sleep(30 * (attempt + 1)); continue
        sys.exit(1)
reply = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]).strip()
open(out, "w", encoding="utf-8").write(reply + "\n")
print(reply)

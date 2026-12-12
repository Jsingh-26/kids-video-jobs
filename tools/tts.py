"""Narration with Gemini TTS. Standard library only.

Reads the text file given as the first argument, asks Gemini for speech in one
voice, and writes a 24 kHz mono 16-bit WAV to the path given as the second
argument. The API key comes from the GEMINI_API_KEY environment variable
(a repository secret); it is never printed or written to disk.
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave

text_path, out_path = sys.argv[1], sys.argv[2]
voice = os.environ.get("TTS_VOICE", "Sulafat")
model = os.environ.get("TTS_MODEL", "gemini-3.1-flash-tts-preview")
style = os.environ.get("TTS_STYLE", "").strip()
key = os.environ["GEMINI_API_KEY"]

with open(text_path, encoding="utf-8") as f:
    text = f.read().strip()
prompt = f"{style}\n\n{text}" if style else text

body = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {
        "responseModalities": ["AUDIO"],
        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
    },
}
# Optional: lower temperature and a fixed seed keep one voice steadier across separate calls.
if os.environ.get("TTS_TEMPERATURE", "").strip():
    body["generationConfig"]["temperature"] = float(os.environ["TTS_TEMPERATURE"])
if os.environ.get("TTS_SEED", "").strip():
    body["generationConfig"]["seed"] = int(os.environ["TTS_SEED"])
def list_tts_models():
    try:
        r = urllib.request.urlopen(urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
            headers={"x-goog-api-key": key}), timeout=60)
        names = [m["name"].split("/", 1)[1] for m in json.load(r).get("models", []) if "tts" in m["name"]]
        print("TTS models on this key:", " ".join(names))
        return sorted(names, key=lambda n: ("pro" not in n, n))
    except Exception as e:
        print(f"Could not list models: {e}")
        return []


# TTS_MODEL may list several models separated by spaces; "list" adds every TTS model the key can see.
# A model that answers 429 (quota) is skipped for the next one. A SAFETY refusal stops everything.
models = []
for m in model.split():
    for x in (list_tts_models() if m == "list" else [m]):
        if x not in models:
            models.append(x)
data = None
for model in models:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    print(f"Trying {model}")
    quota = False
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.load(r)
            cand = (data.get("candidates") or [{}])[0]
            if "inlineData" not in (cand.get("content", {}).get("parts") or [{}])[0]:
                reason = cand.get("finishReason")
                print(f"No audio from {model} on try {attempt + 1} (finishReason {reason})")
                if reason == "SAFETY" and len(models) > 1:
                    sys.exit("Stopped: refused on safety grounds.")
                if attempt < 3:
                    data = None; time.sleep(10); continue
                sys.exit(1)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            print(f"HTTP {e.code} from {model} on try {attempt + 1}: {msg}")
            if e.code == 429 and len(models) > 1:
                quota = True; break
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(20 * (attempt + 1))
                continue
            if len(models) > 1:
                break
            sys.exit(1)
    if data is not None and not quota:
        break
    data = None
if data is None:
    sys.exit("No model rendered the audio.")
print(f"Rendered with {model}")
with open(os.path.splitext(out_path)[0] + ".model.txt", "w") as f:
    f.write(model + "\n")

part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"])
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
with wave.open(out_path, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(24000)
    w.writeframes(pcm)
print(f"Wrote {out_path}: {len(pcm) / 48000:.1f} s, mime {part.get('mimeType')}")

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
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
req = urllib.request.Request(
    url, data=json.dumps(body).encode(), method="POST",
    headers={"Content-Type": "application/json", "x-goog-api-key": key},
)

for attempt in range(4):
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
        cand = (data.get("candidates") or [{}])[0]
        if "inlineData" not in (cand.get("content", {}).get("parts") or [{}])[0]:
            print(f"No audio on try {attempt + 1} (finishReason {cand.get('finishReason')})")
            if attempt < 3:
                time.sleep(10); continue
            sys.exit(1)
        break
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:500]
        print(f"HTTP {e.code} on try {attempt + 1}: {msg}")
        if e.code in (429, 500, 503) and attempt < 3:
            time.sleep(20 * (attempt + 1))
            continue
        sys.exit(1)

part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"])
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
with wave.open(out_path, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(24000)
    w.writeframes(pcm)
print(f"Wrote {out_path}: {len(pcm) / 48000:.1f} s, mime {part.get('mimeType')}")

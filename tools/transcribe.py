"""Transcribe a WAV in this repo, to check what a narration actually says.

python3 tools/transcribe.py audio/<name>.wav audio/<name>.transcript.txt [script.txt]
With a script, writes JSON lines {"line": n, "start": s, "end": e}, one per paragraph.

STT_ENGINE=whisper (default): free open-source Whisper on the runner, no Gemini quota used, and
timings come from real word timestamps. STT_ENGINE=gemini: the old Gemini path (GEMINI_API_KEY).
"""
import base64, json, os, sys, time, urllib.error, urllib.request

src, out = sys.argv[1], sys.argv[2]
script = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else ""

if os.environ.get("STT_ENGINE", "whisper").lower() != "gemini":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from whisper_stt import words, paragraphs, line_timings
    ws = words(src)
    # word timings too, next to the audio (used to time a film's drawing to the voice)
    open(os.path.splitext(src)[0] + ".words.json", "w", encoding="utf-8").write(json.dumps([list(w) for w in ws]))
    if script:
        rows = line_timings(ws, open(script, encoding="utf-8").read())
        text = "\n".join(json.dumps(r) for r in rows)
    else:
        text = paragraphs(ws)
    open(out, "w", encoding="utf-8").write(text + "\n")
    print(text)
    sys.exit(0)

key = os.environ.get("GEMINI_API_KEY", "").strip()
if not key:
    sys.exit("No API key: add the repository secret AISTUDIO_API_KEY.")
model = os.environ.get("STT_MODEL", "gemini-flash-latest")
PROMPT = ("Transcribe this audio word for word. Output only the spoken words, one paragraph "
          "per pause longer than half a second. Do not add, fix or summarise anything.")
if script:
    paras = [p.strip() for p in open(script, encoding="utf-8").read().split("\n\n") if p.strip()]
    numbered = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(paras))
    PROMPT = ("This audio is a narration of the numbered paragraphs below, read in order. For each "
              "paragraph give the time in seconds from the start of the audio when its first word "
              "begins, and when its last word ends. Answer only with JSON lines like "
              '{"line": 1, "start": 0.4, "end": 6.1}, one per paragraph, no other text.\n\n' + numbered)
audio = base64.b64encode(open(src, "rb").read()).decode()
body = {"contents": [{"parts": [
    {"inlineData": {"mimeType": "audio/wav", "data": audio}},
    {"text": PROMPT}]}]}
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

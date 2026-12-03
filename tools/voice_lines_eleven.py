"""Each lyric line as its own ElevenLabs clip, so the film can place every line on its bar.

  python3 tools/voice_lines_eleven.py <song_dir>

Reads <song_dir>/voice-lines.txt (one line per row; "name|text"), writes <song_dir>/voice/<name>.mp3
and voice.json. Voice, model and settings match the voice-lab clip Jaspreet chose (clip 3):
Jessica, eleven_v4, Punjabi, stability 0.4, similarity 0.8, style 0.6. Key: ELEVENLABS_API_KEY.
"""
import json, os, sys, urllib.error, urllib.request

API = "https://api.elevenlabs.io/v1"
key = os.environ.get("ELEVENLABS_API_KEY", "").strip() or sys.exit("No ElevenLabs key")
song = sys.argv[1]
out = os.path.join(song, "voice"); os.makedirs(out, exist_ok=True)
VOICE_NAME, MODEL = "Jessica", "eleven_v4"


def call(path, body=None, accept="application/json"):
    req = urllib.request.Request(API + path, method="POST" if body is not None else "GET",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read(), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"


vs = json.loads(call("/voices")[0]).get("voices", [])
voice = next(v for v in vs if v["name"].startswith(VOICE_NAME))
rows = [l.split("|", 1) for l in open(os.path.join(song, "voice-lines.txt"), encoding="utf-8").read().splitlines() if "|" in l]
info = {"voice": voice["name"], "model": MODEL, "lines": []}
for k, (name, text) in enumerate(rows):
    body = {"text": text.strip(), "model_id": MODEL, "language_code": "pa",
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.6},
            "previous_text": rows[k - 1][1].strip() if k else None,
            "next_text": rows[k + 1][1].strip() if k + 1 < len(rows) else None}
    data, err = call(f"/text-to-speech/{voice['voice_id']}?output_format=mp3_44100_128", body, "audio/mpeg")
    if err and ("previous_text" in err or "next_text" in err):
        body.pop("previous_text"); body.pop("next_text")
        data, err = call(f"/text-to-speech/{voice['voice_id']}?output_format=mp3_44100_128", body, "audio/mpeg")
    if data:
        open(os.path.join(out, name + ".mp3"), "wb").write(data)
    info["lines"].append({"name": name, "text": text.strip(), "error": err})
    print(name, err or "saved", flush=True)
sub = call("/user/subscription")[0]
if sub:
    s = json.loads(sub); info["characters_used"] = f"{s.get('character_count')}/{s.get('character_limit')}"
json.dump(info, open(os.path.join(out, "voice.json"), "w"), indent=1, ensure_ascii=False)
sys.exit(0 if all(not l["error"] for l in info["lines"]) else 1)

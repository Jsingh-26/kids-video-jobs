"""Punjabi voice lab: ElevenLabs takes of one test line. Standard library only.

  python3 tools/voice_lab_eleven.py <gurmukhi.txt> <out_dir>

Prints the plan tier and character use (never the key), lists the speech models that name
Punjabi, then makes:
  eleven-speech-<model>.mp3  the line as a bouncy nursery rhyme (speech model with Punjabi)
  eleven-sung-<model>.mp3    the same with [sings] tags (v3-style audio tags)
  eleven-music.mp3           a 20 s Eleven Music take with the line as lyrics (paid plans only)
Writes eleven.json with what ran. Key: ELEVENLABS_API_KEY.
"""
import json, os, sys, urllib.error, urllib.request

API = "https://api.elevenlabs.io/v1"
key = os.environ.get("ELEVENLABS_API_KEY", "").strip() or sys.exit("No ElevenLabs key")
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
line = open(src, encoding="utf-8").read().strip()
info = {"takes": []}


def call(path, body=None, accept="application/json"):
    req = urllib.request.Request(API + path, method="POST" if body is not None else "GET",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.read(), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
    except Exception as e:
        return None, repr(e)[:300]


sub, err = call("/user/subscription")
if sub:
    s = json.loads(sub)
    info["plan"] = {k: s.get(k) for k in ("tier", "character_count", "character_limit", "status")}
print("plan:", info.get("plan"), err or "")

models, err = call("/models")
pa_models = []
if models:
    for m in json.loads(models):
        langs = [l.get("language_id") for l in m.get("languages") or []]
        if "pa" in langs or any((l.get("name") or "").lower().startswith("punjabi") for l in m.get("languages") or []):
            pa_models.append(m["model_id"])
info["punjabi_models"] = pa_models
print("speech models naming Punjabi:", pa_models, err or "")

# A warm female premade voice; first match wins.
voice_id, voice_name = None, None
voices, err = call("/voices")
if voices:
    vs = json.loads(voices).get("voices", [])
    def score(v):
        lab = {k: str(x).lower() for k, x in (v.get("labels") or {}).items()}
        name = (v.get("name") or "").lower()
        return ((lab.get("gender") == "female") * 4 + ("young" in lab.get("age", "")) * 2
                + sum(w in name for w in ("warm", "playful", "bright", "cheer")))
    vs.sort(key=score, reverse=True)
    if vs:
        voice_id, voice_name = vs[0]["voice_id"], vs[0]["name"]
info["voice"] = voice_name
print("voice:", voice_name)

lines = [l.strip() for l in line.splitlines() if l.strip()]
speech_text = "\n".join(lines)
sung_text = "\n".join(f"[sings cheerfully] {l}" for l in lines)
for model in [m for m in pa_models if m in ("eleven_v4", "eleven_v3")] or pa_models[:2]:
    for kind, text in (("speech", speech_text), ("sung", sung_text)):
        body = {"text": text, "model_id": model, "language_code": "pa",
                "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.6}}
        data, err = call(f"/text-to-speech/{voice_id}?output_format=mp3_44100_128", body, "audio/mpeg")
        if err and "language_code" in err:
            body.pop("language_code")
            data, err = call(f"/text-to-speech/{voice_id}?output_format=mp3_44100_128", body, "audio/mpeg")
        name = f"eleven-{kind}-{model}.mp3"
        if data and len(data) > 1000:
            open(os.path.join(out, name), "wb").write(data)
        info["takes"].append({"file": name, "model": model, "error": err})
        print(name, err or "saved")

tier = (info.get("plan") or {}).get("tier") or "unknown"
if tier != "free":
    prompt = ("A cheerful, simple Punjabi nursery rhyme for toddlers, sung in clear Punjabi by a warm "
              "young female singer, light dholak, tumbi and ukulele, 110 bpm, bright and gentle, "
              "sing exactly these Punjabi lyrics:\n" + speech_text)
    data, err = call("/music?output_format=mp3_44100_128",
                     {"prompt": prompt, "music_length_ms": 20000}, "audio/mpeg")
    if data and len(data) > 1000:
        open(os.path.join(out, "eleven-music.mp3"), "wb").write(data)
    info["takes"].append({"file": "eleven-music.mp3", "model": "music", "error": err})
    print("eleven-music.mp3", err or "saved")
else:
    info["takes"].append({"file": "eleven-music.mp3", "model": "music", "error": "skipped: free plan has no music API"})
json.dump(info, open(os.path.join(out, "eleven.json"), "w"), indent=1, ensure_ascii=False)

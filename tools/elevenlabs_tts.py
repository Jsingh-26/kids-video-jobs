"""ElevenLabs voice samples for AI Workflows Academy (stock voices only, no cloning). Standard library only.

  python3 tools/elevenlabs_tts.py <script.txt> <out_dir> <prefix> [voice_id ...]

Prints the account's plan and credits left (never the key). With no voice ids, lists the account's voices and
picks up to 4 British male ones by their labels. Writes <out_dir>/<prefix>-<voice name>.mp3 and voices.txt.
Key: ELEVENLABS_API_KEY. Model: ELEVEN_MODEL (default eleven_multilingual_v2).
"""
import json, os, re, sys, urllib.request, urllib.error

API = "https://api.elevenlabs.io"
key = os.environ.get("ELEVENLABS_API_KEY", "").strip() or sys.exit("No ElevenLabs key secret.")
model = os.environ.get("ELEVEN_MODEL", "eleven_multilingual_v2")


def get(path):
    req = urllib.request.Request(API + path, headers={"xi-api-key": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


script, out_dir, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
ids = sys.argv[4:]
text = open(script, encoding="utf-8").read().strip()
os.makedirs(out_dir, exist_ok=True)
log = []
try:
    s = get("/v1/user/subscription")
    log.append(f"Plan: {s.get('tier')}  credits used {s.get('character_count')} of {s.get('character_limit')}"
               f"  (this run needs about {len(text) * max(1, len(ids) or 4)})")
    left = (s.get("character_limit") or 0) - (s.get("character_count") or 0)
except Exception as e:
    log.append(f"Plan: could not read ({e})"); left = None
voices = get("/v1/voices").get("voices", [])
rows = []
for v in voices:
    lab = v.get("labels") or {}
    rows.append((v["voice_id"], v.get("name", ""), v.get("category", ""), lab.get("accent", ""), lab.get("gender", ""),
                 lab.get("age", ""), lab.get("description", "") or lab.get("descriptive", ""), lab.get("use_case", "")))
log.append("Voices on the account (id | name | category | accent | gender | age | description | use):")
log += [" | ".join(r) for r in rows]
if not ids:
    brit = [r for r in rows if "brit" in r[3].lower() and r[4].lower() == "male"]
    brit.sort(key=lambda r: (0 if r[5].lower() in ("young", "middle_aged", "middle aged") else 1,
                             0 if any(w in (r[6] + r[7]).lower() for w in ("conversational", "casual", "warm", "narrat", "inform")) else 1))
    ids = [r[0] for r in brit[:4]]
log.append("Chosen: " + " ".join(ids))
need = len(text) * len(ids)
if left is not None and left < need:
    log.append(f"STOP: only {left} credits left, {need} needed. Nothing generated.")
    ids = []
names = {r[0]: r[1] for r in rows}
for vid in ids:
    name = re.sub(r"[^A-Za-z0-9]+", "_", names.get(vid, vid)).strip("_")
    body = {"text": text, "model_id": model,
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}}
    req = urllib.request.Request(f"{API}/v1/text-to-speech/{vid}?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                 method="POST", headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            open(os.path.join(out_dir, f"{prefix}-{name}.mp3"), "wb").write(r.read())
        log.append(f"saved {prefix}-{name}.mp3")
    except urllib.error.HTTPError as e:
        log.append(f"HTTP {e.code} for {name}: {e.read().decode('utf-8', 'replace')[:300]}")
open(os.path.join(out_dir, f"{prefix}-voices.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))

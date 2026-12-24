"""ElevenLabs sound effects and music, saved into the repo.

  python3 tools/elevenlabs.py sfx <list.txt> <out_dir>
      list lines: name|seconds|description   (blank lines and # comments skipped)
  python3 tools/elevenlabs.py music <out_dir> <name>
      env MUSIC_PROMPT, MUSIC_SECONDS (default 90)

Key: ELEVENLABS_API_KEY environment variable (a repository secret).
"""
import json, os, sys, time, urllib.request, urllib.error

API = "https://api.elevenlabs.io/v1"
key = os.environ.get("ELEVENLABS_API_KEY", "").strip() or sys.exit(
    "No API key: add the repository secret ELEVENLABS_API_KEY.")


def post(path, body, out):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "Accept": "audio/mpeg"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
            if len(data) < 1000:
                raise RuntimeError(f"reply too small ({len(data)} bytes): {data[:200]!r}")
            open(out, "wb").write(data)
            print(f"saved {out} ({len(data)//1024} KB)")
            return True
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            print(f"HTTP {e.code} for {out}: {msg}")
            if e.code not in (429, 500, 502, 503):
                return False
        except Exception as e:
            print(f"error for {out}: {e}")
        time.sleep(10 * (attempt + 1))
    return False


mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "sfx":
    src, out_dir = sys.argv[2], sys.argv[3]
    os.makedirs(out_dir, exist_ok=True)
    ok, bad = [], []
    for line in open(src, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, secs, text = [x.strip() for x in line.split("|", 2)]
        body = {"text": text, "duration_seconds": float(secs), "prompt_influence": 0.5}
        (ok if post("/sound-generation", body, os.path.join(out_dir, name + ".mp3")) else bad).append(name)
    print(f"done: {len(ok)} saved, {len(bad)} failed {bad}")
    sys.exit(1 if not ok else 0)
elif mode == "music":
    out_dir, name = sys.argv[2], sys.argv[3]
    os.makedirs(out_dir, exist_ok=True)
    prompt = os.environ.get("MUSIC_PROMPT", "").strip() or sys.exit("MUSIC_PROMPT is empty")
    secs = float(os.environ.get("MUSIC_SECONDS", "") or 90)
    body = {"prompt": prompt, "music_length_ms": int(secs * 1000), "force_instrumental": True}
    out = os.path.join(out_dir, name + ".mp3")
    if not post("/music", body, out):
        sys.exit("music generation failed")
    json.dump({"prompt": prompt, "seconds": secs, "source": "ElevenLabs music"},
              open(os.path.join(out_dir, name + ".json"), "w"), indent=1)
else:
    sys.exit(__doc__)

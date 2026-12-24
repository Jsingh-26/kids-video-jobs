"""Ask Gemini models in turn without wasting the free daily quota. Standard library only.

    from gemini_chain import generate
    text, model, reason = generate(body_dict, ["gemini-3.8-flash", "gemini-3.6-flash"])

Rules (free tier is about 20 requests a day per model, per project, reset at midnight Pacific):
- A model whose DAILY quota is used up, or that has no free tier, is skipped at once. No retries,
  because each retry only adds to the count.
- A per-minute limit waits the delay Gemini gives (at most 65 s) and tries again, twice at most.
- "High demand" (500/503) tries twice more, 20 s then 40 s apart, then moves on.
- A model that is unknown or refuses the input (400/403/404) is skipped at once.
- "-latest" aliases are left out: they point at one of the named models and share its limit.
Returns (text, model, None) on success, or (None, None, reason) where reason is "quota" when every
model was out of daily quota or unavailable, else a short error.
Key: GEMINI_API_KEY.
"""
import json, os, time, urllib.error, urllib.request

API = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com")
DEFAULT_MODELS = ("gemini-3.8-flash gemini-3.6-flash gemini-3.5-flash gemini-3-flash-preview "
                  "gemini-3.5-flash-lite gemini-3.1-flash-lite")


def _key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        raise SystemExit("No API key: add the repository secret AISTUDIO_API_KEY.")
    return k


def model_list(env_value=None):
    names = (env_value or DEFAULT_MODELS).split()
    # Pro has no free tier (every call is refused) and "-latest" aliases share a named model's
    # limit, so neither gets a turn.
    kept = [m for m in names if "pro" not in m.split("-") and not m.endswith("-latest")]
    return kept or DEFAULT_MODELS.split()


def _quota_kind(txt):
    """'day' for a daily cap or no free tier, 'minute' for a per-minute cap, plus the retry delay."""
    kind, delay = "day", None
    try:
        details = json.loads(txt)["error"].get("details", [])
    except Exception:
        return kind, delay
    ids = []
    for det in details:
        for v in det.get("violations", []):
            ids.append(v.get("quotaId", ""))
            print("  quota:", v.get("quotaId"), v.get("quotaValue"))
        if "retryDelay" in det:
            delay = float(str(det["retryDelay"]).rstrip("s") or 0)
            print("  retry after", det["retryDelay"])
    if ids and all("PerMinute" in i for i in ids) and delay is not None and delay <= 65:
        kind = "minute"
    return kind, delay


def generate(body, models, timeout=900):
    key = _key()
    data = json.dumps(body).encode()
    outcomes = []
    for m in models:
        print(f"asking {m}")
        busy = minute = 0
        while True:
            try:
                req = urllib.request.Request(f"{API}/v1beta/models/{m}:generateContent", data=data, method="POST",
                                             headers={"x-goog-api-key": key, "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    d = json.load(r)
                text = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()
                if text:
                    return text, m, None
                print(f"{m}: empty answer, next model")
                outcomes.append("empty")
                break
            except urllib.error.HTTPError as e:
                txt = e.read().decode(errors="replace")
                print(f"HTTP {e.code} from {m}: {txt[:300]}")
                if e.code == 429:
                    kind, delay = _quota_kind(txt)
                    if kind == "minute" and minute < 2:
                        minute += 1
                        time.sleep((delay or 30) + 3)
                        continue
                    print(f"{m}: daily quota used up, next model")
                    outcomes.append("quota")
                    break
                if e.code == 404:
                    print(f"{m}: not offered to this key, next model")
                    outcomes.append("missing")
                    break
                if e.code in (500, 503, 504) and busy < 2:
                    busy += 1
                    time.sleep(20 * busy)
                    continue
                outcomes.append("busy" if e.code >= 500 else f"http{e.code}")
                break
            except (KeyError, IndexError) as e:
                print(f"{m}: no text in the answer ({e}), next model")
                outcomes.append("empty")
                break
            except Exception as e:
                print(f"{m}: {e}, next model")
                outcomes.append("error")
                break
    if outcomes and all(o in ("quota", "busy", "missing") for o in outcomes):
        return None, None, "quota"
    return None, None, "no model answered: " + ", ".join(outcomes or ["no models"])

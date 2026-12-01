#!/usr/bin/env python3
"""Make concept images from a prompts file, trying free routes in order.

prompts.json: {"style": "...", "width": 1344, "height": 768, "seeds": [11, 22],
               "items": [{"id": "pair1", "prompt": "..."}]}
Writes <out>/<id>_s<seed>_<route>.png and <out>/log.txt (route, status per try).
Routes: Pollinations (no key), Hugging Face router (HF_TOKEN), Gemini image (AISTUDIO_API_KEY).
"""
import base64, json, os, sys, time, urllib.parse, urllib.request

def http(url, data=None, headers=None, timeout=180):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("Content-Type", ""), r.read()

def pollinations(prompt, w, h, seed):
    q = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{q}?width={w}&height={h}&seed={seed}&model=flux&nologo=true&private=true"
    s, ct, b = http(url, headers={"User-Agent": "concept-images/1.0"})
    if "image" not in ct: raise RuntimeError(f"pollinations {s} {ct} {b[:200]!r}")
    return b

def hf(prompt, w, h, seed, model):
    tok = os.environ.get("HF_TOKEN")
    if not tok: raise RuntimeError("no HF_TOKEN")
    body = json.dumps({"inputs": prompt, "parameters": {"width": w, "height": h, "seed": seed}}).encode()
    url = f"https://router.huggingface.co/hf-inference/models/{model}"
    s, ct, b = http(url, body, {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    if "image" not in ct: raise RuntimeError(f"hf {s} {ct} {b[:200]!r}")
    return b

def gemini(prompt, w, h, seed, model):
    key = os.environ.get("AISTUDIO_API_KEY")
    if not key: raise RuntimeError("no AISTUDIO_API_KEY")
    body = json.dumps({"contents": [{"parts": [{"text": prompt + " Wide 16:9 frame."}]}],
                       "generationConfig": {"responseModalities": ["IMAGE"]}}).encode()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    s, ct, b = http(url, body, {"x-goog-api-key": key, "Content-Type": "application/json"})
    j = json.loads(b)
    for part in j["candidates"][0]["content"]["parts"]:
        if "inlineData" in part: return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("gemini: no image part")

def hfspace(prompt, w, h, seed, space, extra):
    from gradio_client import Client
    tok = None if os.environ.get("HF_ANON") else (os.environ.get("HF_TOKEN") or None)
    c = Client(space, token=tok)
    try:
        res = c.predict(prompt=prompt, seed=seed, randomize_seed=False, width=w, height=h, api_name="/infer", **extra)
    except Exception as e:
        try:
            info = c.view_api(print_info=False, return_format="str")
        except Exception:
            info = ""
        raise RuntimeError(f"{space}: {e} | api: {str(info)[:600]}")
    path = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(path, dict): path = path.get("path") or path.get("url")
    return open(path, "rb").read()

KIE = "https://api.kie.ai/api/v1"

def kie_credit():
    key = os.environ.get("KIE_API_KEY", "").strip()
    try:
        s, ct, b = http(f"{KIE}/chat/credit", headers={"Authorization": f"Bearer {key}"}, timeout=30)
        return json.loads(b).get("data")
    except Exception as e:
        return f"unknown ({e})"

def kie_gpt(prompt, w, h, seed):
    key = os.environ.get("KIE_API_KEY", "").strip()
    if not key: raise RuntimeError("no KIE_API_KEY (403)")
    hdr = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    body = {"model": "gpt-image-2-6/flare-text-to-image",
            "input": {"prompt": prompt, "aspect_ratio": "16:9", "resolution": "2K",
                      "quality": "high", "output_format": "png"}}
    s, ct, b = http(f"{KIE}/jobs/createTask", json.dumps(body).encode(), hdr)
    j = json.loads(b)
    if j.get("code") != 200: raise RuntimeError(f"kie refused (403): {j.get('code')} {j.get('msg')}")
    tid = j["data"]["taskId"]
    for _ in range(120):
        time.sleep(5)
        s, ct, b = http(f"{KIE}/jobs/recordInfo?taskId={tid}", headers=hdr, timeout=60)
        d = json.loads(b).get("data") or {}
        if d.get("state") == "success":
            urls = json.loads(d["resultJson"])["resultUrls"]
            print(f"KIE {tid} credits={d.get('creditsConsumed')}", flush=True)
            KIE_SPENT.append(d.get("creditsConsumed"))
            return http(urls[0], headers={"User-Agent": "concept-images/1.0"})[2]
        if d.get("state") == "fail":
            raise RuntimeError(f"kie task failed (no retry, 403): {d.get('failCode')} {d.get('failMsg')}")
    raise RuntimeError("kie task timed out (403)")

KIE_SPENT = []

ROUTES = {
    "kie-gpt-image-2-6": kie_gpt,
    "hfspace-flux-dev": lambda p, w, h, s: hfspace(p, w, h, s, "black-forest-labs/FLUX.1-dev", {"guidance_scale": 3.5, "num_inference_steps": 28}),
    "hfspace-flux-schnell": lambda p, w, h, s: hfspace(p, w, h, s, "black-forest-labs/FLUX.1-schnell", {"num_inference_steps": 4}),
    "gemini-flash-image": lambda p, w, h, s: gemini(p, w, h, s, "gemini-2.5-flash-image"),
    "hf-flux-schnell": lambda p, w, h, s: hf(p, w, h, s, "black-forest-labs/FLUX.1-schnell"),
    "pollinations-flux": pollinations,
}

def main(path, out):
    cfg = json.load(open(path)); os.makedirs(out, exist_ok=True)
    if cfg.get("anon"): os.environ["HF_ANON"] = "1"
    order = cfg.get("routes", list(ROUTES))
    w, h = cfg.get("width", 1344), cfg.get("height", 768)
    log = open(os.path.join(out, "log.txt"), "w")
    dead = set()
    if any(r.startswith("kie") for r in order):
        print(f"KIE balance before: {kie_credit()}", file=log, flush=True)
    for it in cfg["items"]:
        prompt = it["prompt"] + " " + cfg.get("style", "")
        for seed in it.get("seeds", cfg.get("seeds", [11])):
            done = False
            for r in order:
                if r in dead or done: continue
                for attempt in range(1 if r.startswith("kie") else 3):
                    try:
                        img = ROUTES[r](prompt, w, h, seed)
                        fn = f"{it['id']}_s{seed}_{r}.png"
                        open(os.path.join(out, fn), "wb").write(img)
                        print(f"OK {fn} {len(img)}", file=log, flush=True); print("OK", fn)
                        done = True
                        break
                    except Exception as e:
                        msg = str(e)[:300]
                        print(f"FAIL {it['id']} s{seed} {r} try{attempt}: {msg}", file=log, flush=True); print("FAIL", r, msg)
                        if any(k in msg.lower() for k in ("401", "402", "403", "404", "no hf_token", "no aistudio", "quota", "429")):
                            dead.add(r); break
                        time.sleep(10 * (attempt + 1))
                time.sleep(3)
    if any(r.startswith("kie") for r in order):
        print(f"KIE credits per image: {KIE_SPENT}; balance after: {kie_credit()}", file=log, flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

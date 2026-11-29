"""Free, licence-safe music and sound library: search sources, download picks, measure them.

  python3 tools/music_library.py probe    -> music-library/probe/report.json (what each source returns)
  python3 tools/music_library.py fetch    -> downloads music-library/wanted.txt into music-library/tracks/
                                             and writes music-library/tracks/analysis.json

wanted.txt lines:  file_name|download_url|licence|source_page   (# comments and blank lines skipped)

Only free sources whose licence allows monetized YouTube use are searched (CC0, public domain, CC BY).
Nothing here needs an API key.
"""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

UA = "kids-video-jobs/1.0 (GitHub Actions; music licence research)"
ROOT = "music-library"


def get(url, binary=False, timeout=60, tries=4):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                return (r.status, data) if binary else (r.status, data.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 45 * (attempt + 1)
            print(f"429 from {url[:60]}, waiting {wait}s")
            time.sleep(min(wait, 180))


def status(url):
    try:
        code, body = get(url)
        return {"url": url, "status": code, "bytes": len(body)}
    except Exception as e:
        return {"url": url, "error": str(e)[:200]}


def archive_search(q, rows=25):
    lic = " OR ".join(f'licenseurl:"{u}"' for u in [
        "http://creativecommons.org/publicdomain/zero/1.0/", "http://creativecommons.org/publicdomain/mark/1.0/",
        "https://creativecommons.org/publicdomain/zero/1.0/", "https://creativecommons.org/publicdomain/mark/1.0/",
        "http://creativecommons.org/licenses/by/4.0/", "http://creativecommons.org/licenses/by/3.0/",
        "https://creativecommons.org/licenses/by/4.0/"])
    query = f"mediatype:audio AND ({q}) AND ({lic})"
    url = ("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": query, "fl[]": ["identifier", "title", "creator", "licenseurl", "downloads"],
         "rows": rows, "output": "json", "sort[]": "downloads desc"}, doseq=True))
    _, body = get(url)
    docs = json.loads(body)["response"]["docs"]
    out = []
    for d in docs:
        ident = d["identifier"]
        try:
            _, meta = get(f"https://archive.org/metadata/{ident}")
            files = [f for f in json.loads(meta).get("files", [])
                     if f.get("name", "").lower().endswith((".mp3", ".flac", ".ogg"))
                     and f.get("source") == "original"][:12]
        except Exception:
            files = []
        out.append({"id": ident, "title": d.get("title"), "creator": d.get("creator"),
                    "licence": d.get("licenseurl"), "downloads": d.get("downloads"),
                    "page": f"https://archive.org/details/{ident}",
                    "files": [{"name": f["name"], "length": f.get("length"),
                               "url": f"https://archive.org/download/{ident}/" + urllib.parse.quote(f["name"])}
                              for f in files]})
    return out


def commons_search(q, limit=25):
    url = ("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
         "gsrsearch": f"filetype:audio {q}", "gsrlimit": limit, "prop": "imageinfo",
         "iiprop": "url|size|extmetadata|mediatype", "iiextmetadatafilter": "LicenseShortName|Artist|Credit"}))
    _, body = get(url)
    pages = json.loads(body).get("query", {}).get("pages", {})
    out = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        out.append({"title": p.get("title"), "licence": lic,
                    "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120],
                    "duration": ii.get("duration"), "url": ii.get("url"),
                    "page": ii.get("descriptionurl")})
    return out


def links(page, pattern):
    try:
        _, body = get(page)
    except Exception as e:
        return {"page": page, "error": str(e)[:200]}
    found = sorted(set(re.findall(pattern, body)))
    return {"page": page, "found": [urllib.parse.urljoin(page, f) for f in found][:200]}


def probe_more():
    """Second pass: Internet Archive, FreePD listing, more Commons searches (slower, polite)."""
    rep = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rep["freepd_home"] = links("https://freepd.com/", r'href="([^"]+)"')
    rep["freepd_mp3"] = []
    for pg in rep["freepd_home"].get("found", [])[:40]:
        if pg.startswith("https://freepd.com/") and not pg.endswith((".mp3", ".css", ".js", ".png", ".jpg")):
            rep["freepd_mp3"].append(links(pg, r'(?:href|src)="([^"]+\.mp3)"'))
            time.sleep(1)
    rep["archive"] = {}
    for q in ["lullaby", "music box", "bansuri", "tanpura", "sitar", "flute meditation", "musopen",
              "harp", "pizzicato", "bhajan instrumental", "santoor", "shehnai"]:
        try:
            rep["archive"][q] = archive_search(q, rows=15)
        except Exception as e:
            rep["archive"][q] = {"error": str(e)[:300]}
    rep["commons"] = {}
    for q in ["Grieg Morning", "Mozart Twinkle variations", "Schumann Kinderszenen", "music box",
              "Saint-Saens Carnival animals", "Tchaikovsky Nutcracker", "Debussy Childrens Corner",
              "Ravel Mother Goose", "Prokofiev Peter wolf", "Offenbach galop", "Rossini overture",
              "Hindustani", "veena", "harmonium", "dilruba", "santoor"]:
        try:
            rep["commons"][q] = commons_search(q)
        except Exception as e:
            rep["commons"][q] = {"error": str(e)[:200]}
        time.sleep(3)
    json.dump(rep, open(f"{ROOT}/probe/more.json", "w"), indent=1)
    print("wrote probe/more.json")


def probe():
    os.makedirs(f"{ROOT}/probe", exist_ok=True)
    rep = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rep["reach"] = [status(u) for u in [
        "https://pixabay.com/music/", "https://pixabay.com/music/search/lullaby/",
        "https://freesound.org/", "https://freesound.org/apiv2/search/text/?query=tanpura",
        "https://archive.org/", "https://commons.wikimedia.org/", "https://musopen.org/",
        "https://freepd.com/", "https://incompetech.com/music/royalty-free/music.html",
        "https://incompetech.com/music/royalty-free/pieces.json",
        "https://opengameart.org/content/happy-lullaby-song17",
        "https://freemusicarchive.org/", "https://ccmixter.org/", "https://www.chosic.com/",
        "https://www.bensound.com/", "https://uppbeat.io/", "https://kenney.nl/assets/category:Audio",
        "https://filmmusic.io/", "https://api.jamendo.com/v3.0/tracks/?format=json"]]
    rep["archive"] = {}
    for q in ["lullaby", "music box", "bansuri", "tanpura", "sitar", "flute meditation",
              "musopen", "harp", "celesta", "ukulele", "pizzicato", "glockenspiel"]:
        try:
            rep["archive"][q] = archive_search(q)
        except Exception as e:
            rep["archive"][q] = {"error": str(e)[:200]}
    rep["commons"] = {}
    for q in ["lullaby", "Satie Gymnopedie", "Debussy Clair de lune", "Brahms Wiegenlied",
              "tanpura", "bansuri", "sitar raga", "shehnai", "pizzicato", "Musopen",
              "Grieg Morning", "Mozart Twinkle variations", "Schumann Kinderszenen", "music box"]:
        try:
            rep["commons"][q] = commons_search(q)
        except Exception as e:
            rep["commons"][q] = {"error": str(e)[:200]}
    rep["freepd"] = [links(f"https://freepd.com/{c}.php", r'href="([^"]+\.mp3)"')
                     for c in ["upbeat", "comedy", "romantic", "world", "epic", "electronic", "scoring",
                               "misc", "horror"]]
    rep["incompetech"] = links("https://incompetech.com/music/royalty-free/music.html",
                               r'href="([^"]+\.mp3)"')
    try:
        _, body = get("https://incompetech.com/music/royalty-free/pieces.json")
        pieces = json.loads(body)
        rep["incompetech_pieces"] = [
            {k: p.get(k) for k in ("title", "filename", "feel", "instruments", "genre", "bpm", "length",
                                    "description")}
            for p in pieces if isinstance(p, dict)]
    except Exception as e:
        rep["incompetech_pieces"] = {"error": str(e)[:200]}
    rep["opengameart"] = [links(u, r'href="(https://opengameart\.org/sites/default/files/[^"]+)"') for u in [
        "https://opengameart.org/content/happy-lullaby-song17", "https://opengameart.org/content/night-calm",
        "https://opengameart.org/content/great-cc0-music"]]
    try:
        _, body = get("https://ccmixter.org/api/query?" + urllib.parse.urlencode(
            {"tags": "instrumental", "lic": "by", "f": "json", "limit": 40, "sort": "rank"}))
        rep["ccmixter"] = [{"title": t.get("upload_name"), "artist": t.get("user_name"),
                            "licence": t.get("license_url"), "page": t.get("file_page_url"),
                            "tags": t.get("upload_tags"),
                            "files": [f.get("download_url") for f in t.get("files", [])]}
                           for t in json.loads(body)]
    except Exception as e:
        rep["ccmixter"] = {"error": str(e)[:200]}
    json.dump(rep, open(f"{ROOT}/probe/report.json", "w"), indent=1)
    print("wrote probe report")


def analyse(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if x.size < 22050:
        return {"error": "could not decode"}
    sr = 22050
    n = 2048
    frames = x[: len(x) // n * n].reshape(-1, n) * np.hanning(n)
    spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n, 1 / sr)
    total = spec.sum(axis=1) + 1e-12
    centroid = float(np.median((spec * freqs).sum(axis=1) / total))
    hi = float(spec[:, freqs > 5000].sum() / spec.sum())
    lo = float(spec[:, freqs < 250].sum() / spec.sum())
    flux = np.maximum(np.diff(np.sqrt(spec), axis=0), 0).sum(axis=1)
    thr = np.median(flux) * 2.5
    onsets = int(((flux[1:-1] > thr) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])).sum())
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    loud = 20 * np.log10(np.percentile(rms, 95) + 1e-9)
    quiet = 20 * np.log10(np.percentile(rms, 10) + 1e-9)
    dur = len(x) / sr
    return {"seconds": round(dur, 1), "centroid_hz": round(centroid), "energy_above_5k": round(hi, 4),
            "energy_below_250": round(lo, 3), "onsets_per_sec": round(onsets / dur, 2),
            "dynamic_range_db": round(loud - quiet, 1), "peak_level_db": round(loud, 1)}


def fetch():
    out = f"{ROOT}/tracks"
    os.makedirs(out, exist_ok=True)
    results = {}
    for line in open(f"{ROOT}/wanted.txt", encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, url, lic, page = [s.strip() for s in line.split("|", 3)]
        dest = f"{out}/{name}"
        r = {"url": url, "licence": lic, "page": page}
        if not os.path.exists(dest) and "upload.wikimedia.org" in url:
            time.sleep(8)
        if not os.path.exists(dest):
            try:
                code, data = get(url, binary=True, timeout=180)
                if len(data) < 20000 or data[:15].lower().startswith((b"<!doctype", b"<html")):
                    raise RuntimeError(f"not audio ({len(data)} bytes)")
                if len(data) > 40_000_000:
                    raise RuntimeError(f"too big ({len(data)//1_000_000} MB)")
                open(dest, "wb").write(data)
                r["downloaded_kb"] = len(data) // 1024
            except Exception as e:
                r["error"] = str(e)[:200]
                results[name] = r
                print(name, "FAILED", r["error"])
                continue
        try:
            r["analysis"] = analyse(dest)
        except Exception as e:
            r["analysis"] = {"error": str(e)[:200]}
        results[name] = r
        print(name, r.get("analysis"))
    json.dump(results, open(f"{out}/analysis.json", "w"), indent=1)


if __name__ == "__main__":
    {"probe": probe, "probe_more": probe_more, "fetch": fetch}[sys.argv[1]]()

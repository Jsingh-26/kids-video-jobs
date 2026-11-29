"""Gather licence-safe sound-effect candidates for a list of needs. Runs on GitHub Actions.

  python3 tools/sfx_fetch.py <needs.json> <out_dir>

Sources, all free for commercial use (anything NC, ND or SA is skipped):
  - Wikimedia Commons (API, no key): CC0, public domain or CC BY only, licence read from each file's metadata
  - OpenGameArt: only pages whose licence field says CC0
  - Kenney audio packs (all Kenney assets are CC0; the pack's own License.txt is kept)
  - Freesound, only when FREESOUND_API_KEY is set: CC0 only, the HQ preview mp3
Writes <out_dir>/catalog.json: one record per file with need, source page, author, licence and duration.
"""
import html, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, zipfile, io

needs_path, out = sys.argv[1:3]
needs = json.load(open(needs_path))["needs"]
ONLY = os.environ.get("ONLY_NEEDS", "").split()
if ONLY:
    needs = [n for n in needs if n["id"] in ONLY]
KENNEY_ON = os.environ.get("KENNEY", "1") == "1"
UA = {"User-Agent": "kids-video-jobs-sfx/1.0 (GitHub Actions; sound effects for a kids' film)"}
AUDIO = (".ogg", ".oga", ".wav", ".flac", ".mp3", ".opus")
os.makedirs(out, exist_ok=True)
catalog, log = [], []


def get(url, raw=False, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                b = r.read()
                return b if raw else b.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            err = e
            wait = int(e.headers.get("Retry-After") or 0) if e.code == 429 else 0
            time.sleep(max(wait, 10 * (i + 1)) if e.code == 429 else 3 * (i + 1))
        except Exception as e:
            err = e
            time.sleep(3 * (i + 1))
    raise err


def safe(s):
    return re.sub(r"[^a-zA-Z0-9._-]+", "-", s).strip("-")[:80]


def duration(path):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                    capture_output=True, text=True).stdout.strip())
    except ValueError:
        return None


def add(need, path, **rec):
    rec.update(need=need, file=os.path.relpath(path, out), seconds=duration(path))
    if rec["seconds"] is None:
        os.remove(path); return
    catalog.append(rec)


def licence_ok(name):
    n = (name or "").lower()
    if any(x in n for x in ("nc", "non-commercial", "noncommercial", "nd", "sa", "gfdl", "gpl", "fal", "art libre")):
        return n in ("cc0", "cc0 1.0") or "public domain" in n
    return n.startswith("cc0") or "public domain" in n or n.startswith("pd") or re.match(r"cc[ -]by[ -]\d", n)


# ---------------------------------------------------------------- Wikimedia Commons
def commons(need, q, limit=4):
    api = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrlimit=25&gsrsearch={urllib.parse.quote(q + ' filetype:audio')}&prop=imageinfo"
           "&iiprop=url|size|mime|extmetadata&iiextmetadatafilter=LicenseShortName|Artist|LicenseUrl|ObjectName")
    pages = json.loads(get(api)).get("query", {}).get("pages", {})
    got = 0
    seen = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        seen.append(lic)
        if os.environ.get("SFX_DEBUG"):
            log.append(f"  commons item {p.get('title')} lic={lic!r} ok={bool(licence_ok(lic))} size={ii.get('size')} url={ii.get('url','')[-40:]}")
        if not licence_ok(lic) or ii.get("size", 0) > 40e6:
            continue
        if p.get("title", "").startswith("File:LL-Q"):  # Lingua Libre: a spoken word, not a sound
            continue
        url = ii["url"].split("?")[0]
        if not url.lower().endswith(AUDIO):
            continue
        d = os.path.join(out, need); os.makedirs(d, exist_ok=True)
        path = os.path.join(d, "commons-" + safe(p["title"].split(":", 1)[1]))
        if os.path.exists(path):
            continue
        open(path, "wb").write(get(url, raw=True))
        artist = re.sub("<[^>]+>", "", html.unescape(md.get("Artist", {}).get("value", ""))).strip()
        add(need, path, source="Wikimedia Commons", title=p["title"], page=ii.get("descriptionurl"),
            download=url, author=artist, licence=lic, licence_url=md.get("LicenseUrl", {}).get("value", ""))
        got += 1
        if got >= limit:
            break
    log.append(f"commons '{q}': {len(pages)} results, licences {sorted(set(seen))}, kept {got}")
    time.sleep(4)
    return got


# ---------------------------------------------------------------- OpenGameArt (CC0 pages only)
oga_seen = set()


def oga(need, q, pages=3):
    s = get("https://opengameart.org/art-search-advanced?keys=" + urllib.parse.quote(q) +
            "&field_art_type_tid%5B%5D=13&field_art_licenses_tid%5B%5D=4&sort_by=count&sort_order=DESC")
    links = []
    for m in re.findall(r'href="(/content/[a-z0-9-]+)"', s):
        if m not in links:
            links.append(m)
    got = 0
    log.append(f"oga '{q}': {len(links)} result pages")
    for link in links:
        if got >= pages:
            break
        if link in oga_seen:
            continue
        oga_seen.add(link)
        page = "https://opengameart.org" + link
        try:
            s2 = get(page)
        except Exception as e:
            log.append(f"oga {page}: {e}"); continue
        lics = [l.strip() for l in re.findall(r'''class=["']license-name["'][^>]*>([^<]+)<''', s2)]
        if os.environ.get("SFX_DEBUG") and not lics:
            i = s2.find("icense")
            log.append("  oga html near 'icense': " + " ".join(s2[max(0, i - 300):i + 900].split()))
        if "CC0" not in lics:
            log.append(f"oga skip {page}: licences {lics}"); continue
        lic = "CC0" if len(lics) == 1 else "CC0 (also offered: " + ", ".join(l for l in lics if l != "CC0") + ")"
        title = html.unescape((re.search(r"<title>(.*?)\|", s2) or re.search(r"<title>(.*?)</title>", s2)).group(1)).strip()
        author = re.search(r'field-name-author-submitter.*?<a [^>]*>(.*?)</a>', s2, re.S)
        files = re.findall(r'href="(https://opengameart\.org/sites/default/files/[^"]+)"', s2)
        d = os.path.join(out, need); os.makedirs(d, exist_ok=True)
        n = 0
        for f in dict.fromkeys(files):
            low = urllib.parse.unquote(f).lower()
            if not (low.endswith(AUDIO) or low.endswith(".zip")):
                continue
            data = get(f, raw=True)
            if len(data) > 60e6:
                continue
            stem = "oga-" + safe(link.split("/")[-1])
            if low.endswith(".zip"):
                try:
                    z = zipfile.ZipFile(io.BytesIO(data))
                except zipfile.BadZipFile:
                    continue
                for zi in z.infolist():
                    if zi.filename.lower().endswith(AUDIO) and zi.file_size < 20e6:
                        path = os.path.join(d, stem + "--" + safe(os.path.basename(zi.filename)))
                        open(path, "wb").write(z.read(zi))
                        add(need, path, source="OpenGameArt", title=f"{title}: {os.path.basename(zi.filename)}", page=page,
                            download=f, author=html.unescape(author.group(1)) if author else "", licence=lic)
                        n += 1
            else:
                path = os.path.join(d, stem + "--" + safe(os.path.basename(low)))
                open(path, "wb").write(data)
                add(need, path, source="OpenGameArt", title=title, page=page, download=f,
                    author=html.unescape(author.group(1)) if author else "", licence=lic)
                n += 1
        if n:
            got += 1
    return got


# ---------------------------------------------------------------- Kenney packs (CC0)
KENNEY = ["impact-sounds", "interface-sounds", "rpg-audio", "casino-audio", "digital-audio", "ui-audio", "foley-sounds"]


def kenney(pack):
    page = f"https://kenney.nl/assets/{pack}"
    try:
        s = get(page)
    except Exception as e:
        log.append(f"kenney {pack}: {e}"); return 0
    m = re.search(r'href="([^"]+\.zip)"', s)
    if not m:
        log.append(f"kenney {pack}: no zip link"); return 0
    url = urllib.parse.urljoin(page, html.unescape(m.group(1)))
    z = zipfile.ZipFile(io.BytesIO(get(url, raw=True)))
    d = os.path.join(out, "kenney", pack); os.makedirs(d, exist_ok=True)
    n = 0
    for zi in z.infolist():
        name = os.path.basename(zi.filename)
        if name.lower() in ("license.txt", "licence.txt"):
            open(os.path.join(d, "License.txt"), "wb").write(z.read(zi))
        elif name.lower().endswith(AUDIO):
            path = os.path.join(d, safe(name))
            open(path, "wb").write(z.read(zi))
            add("kenney:" + pack, path, source="Kenney", title=f"{pack}/{name}", page=page, download=url,
                author="Kenney (www.kenney.nl)", licence="CC0")
            n += 1
    return n


# ---------------------------------------------------------------- Freesound (CC0, optional key)
FS = os.environ.get("FREESOUND_API_KEY", "")


def freesound(need, q, limit=5):
    url = ("https://freesound.org/apiv2/search/text/?query=" + urllib.parse.quote(q) +
           "&filter=" + urllib.parse.quote('license:"Creative Commons 0" duration:[0.1 TO 120]') +
           "&sort=rating_desc&page_size=15&fields=id,name,username,license,url,previews,duration,avg_rating,num_ratings")
    req = urllib.request.Request(url, headers={**UA, "Authorization": "Token " + FS})
    res = json.load(urllib.request.urlopen(req, timeout=60)).get("results", [])
    got = 0
    d = os.path.join(out, need); os.makedirs(d, exist_ok=True)
    for r in res:
        if "Creative Commons 0" not in r.get("license", "") and "publicdomain/zero" not in r.get("license", ""):
            continue
        path = os.path.join(d, f"freesound-{r['id']}-" + safe(r["name"]) + ".mp3")
        if os.path.exists(path):
            continue
        prev = r["previews"]["preview-hq-mp3"]
        open(path, "wb").write(get(prev + ("&" if "?" in prev else "?") + "token=" + FS, raw=True))
        add(need, path, source="Freesound", title=r["name"], page=r["url"], download=prev, author=r["username"],
            licence="CC0", rating=r.get("avg_rating"), ratings=r.get("num_ratings"))
        got += 1
        if got >= limit:
            break
    return got


CAP = int(os.environ.get("SFX_CAP", "4"))
summary = {}
for n in needs:
    c = {"commons": 0, "oga": 0, "freesound": 0}
    for q in n["q"]:
        for name, fn in (("commons", commons), ("oga", oga)) + ((("freesound", freesound),) if FS else ()):
            if c[name] >= (5 if name == "freesound" else CAP):
                continue
            try:
                c[name] += fn(n["id"], q)
            except Exception as e:
                log.append(f"{name} '{q}': {e}")
            time.sleep(1)
    summary[n["id"]] = c
    print(n["id"], c, flush=True)
for p in KENNEY if KENNEY_ON else []:
    print("kenney", p, kenney(p), flush=True)
recheck = {}
for page in os.environ.get("RECHECK_PAGES", "").split():
    try:
        recheck[page] = [l.strip() for l in re.findall(r'''class=["']license-name["'][^>]*>([^<]+)<''', get(page))]
    except Exception as e:
        recheck[page] = f"error: {e}"
    print("recheck", page, recheck[page], flush=True)

json.dump({"catalog": catalog, "summary": summary, "log": log, "freesound": bool(FS), "recheck": recheck},
          open(os.path.join(out, "catalog.json"), "w"), indent=1)
print(len(catalog), "files;", len(log), "log lines")
for l in log[:120]:
    print("  ", l)

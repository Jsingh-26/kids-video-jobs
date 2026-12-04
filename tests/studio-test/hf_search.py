#!/usr/bin/env python3
"""List running public Hugging Face Spaces for video generation (test only). Standard library."""
import json, sys, urllib.request, urllib.parse
out = open(sys.argv[1], 'w')
seen = set()
for q in json.load(open(sys.argv[2])):
    url = 'https://huggingface.co/api/spaces?' + urllib.parse.urlencode({'search': q, 'sort': 'likes', 'direction': -1, 'limit': 40, 'full': 'true'})
    try:
        data = json.load(urllib.request.urlopen(url, timeout=60))
    except Exception as e:
        out.write(f'{q} FAILED {e}\n'); continue
    for s in data:
        sid = s['id']
        if sid in seen: continue
        seen.add(sid)
        rt = s.get('runtime') or {}
        out.write(f"{q}\t{sid}\tlikes={s.get('likes')}\tstage={rt.get('stage')}\thw={(rt.get('hardware') or {}).get('current')}\tmod={s.get('lastModified','')[:10]}\n")
out.close()

#!/usr/bin/env python3
"""Style-lock stills on free public Hugging Face Spaces (no account, no key).
  python3 concepts/style-lock/hf/hf_image.py concepts/style-lock/hf/job.json OUTDIR
job.json modes:
  {"mode": "search", "queries": ["flux.2-klein"], "discover": 4}  -> lists spaces by likes, prints the API of the top N running ones
  {"mode": "run", "runs": [{"space", "api_name", "args": {...}, "images": {"argname": "path" or ["path"]}, "name"}]}
"""
import json, os, shutil, sys, time, urllib.request
from gradio_client import Client, handle_file

job, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, 'log.txt'), 'a')
def p(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s + '\n'); log.flush()

if job['mode'] == 'discover':
    for sp in job['spaces']:
        p('=====', sp)
        try:
            info = Client(sp, verbose=False).view_api(return_format='dict', print_info=False)
            for ep, d in info.get('named_endpoints', {}).items():
                p('ENDPOINT', ep)
                for q in d.get('parameters', []):
                    p('   param', q.get('parameter_name'), '| label', q.get('label'), '| default', repr(q.get('parameter_default'))[:80], '| type', str((q.get('python_type') or {}).get('type'))[:90])
                for q in d.get('returns', []):
                    p('   returns', q.get('label'), str((q.get('python_type') or {}).get('type'))[:90])
        except Exception as e:
            p('FAILED', repr(e)[:400])
elif job['mode'] == 'search':
    seen = []
    for q in job['queries']:
        url = f'https://huggingface.co/api/spaces?search={q}&sort=likes&direction=-1&limit=25&full=true'
        try:
            for s in json.load(urllib.request.urlopen(url, timeout=60)):
                rt = (s.get('runtime') or {})
                p('space', s['id'], 'likes', s.get('likes'), 'sdk', s.get('sdk'), 'stage', rt.get('stage'), 'hw', (rt.get('hardware') or {}).get('current'))
                if s['id'] not in seen and s.get('sdk') == 'gradio' and rt.get('stage') == 'RUNNING':
                    seen.append(s['id'])
        except Exception as e:
            p('search failed', q, repr(e)[:300])
    for sp in seen[:job.get('discover', 4)]:
        p('=====', sp)
        try:
            info = Client(sp, verbose=False).view_api(return_format='dict', print_info=False)
            p(json.dumps(info, indent=1)[:5000])
        except Exception as e:
            p('FAILED', repr(e)[:400])
else:
    for r in job['runs']:
        p('=====', r['name'], r['space'], r['api_name'])
        t0 = time.time()
        try:
            c = Client(r['space'], verbose=False)
            args = dict(r.get('args', {}))
            for k, v in (r.get('images') or {}).items():
                if isinstance(v, list):
                    args[k] = [{'image': handle_file(x)} if r.get('gallery_dict') else handle_file(x) for x in v]
                else:
                    args[k] = handle_file(v)
            res = c.predict(api_name=r['api_name'], **args)
            p('result', repr(res)[:800], 'secs', round(time.time() - t0))
            cand = []
            def walk(x):
                if isinstance(x, str) and os.path.exists(x): cand.append(x)
                elif isinstance(x, dict): [walk(v) for v in x.values()]
                elif isinstance(x, (list, tuple)): [walk(v) for v in x]
            walk(res)
            for i, f in enumerate(cand):
                ext = os.path.splitext(f)[1] or '.bin'
                shutil.copy(f, os.path.join(out, f"{r['name']}-{i}{ext}"))
                p('saved', r['name'], i, ext, os.path.getsize(f))
        except Exception as e:
            p('FAILED', repr(e)[:1200], 'secs', round(time.time() - t0))

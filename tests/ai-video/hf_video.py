#!/usr/bin/env python3
"""AI video test on free public Hugging Face Spaces (no account, no key, no watermark).
  python3 tests/ai-video/hf_video.py tests/ai-video/job.json OUTDIR
job.json: {"mode": "discover"|"run", "spaces": [...], "runs": [{"space":..., "api_name":..., "args": {...}, "image_arg": "...", "image": "path", "name": "..."}]}
"""
import json, os, shutil, sys, time, traceback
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
            c = Client(sp, verbose=False)
            info = c.view_api(return_format='dict', print_info=False)
            p(json.dumps(info, indent=1)[:6000])
        except Exception as e:
            p('FAILED', repr(e)[:500])
else:
    for r in job['runs']:
        p('=====', r['name'], r['space'], r['api_name'])
        t0 = time.time()
        try:
            c = Client(r['space'], verbose=False)
            args = dict(r.get('args', {}))
            if r.get('image_arg'):
                args[r['image_arg']] = handle_file(r['image']) if not r.get('image_dict') else {'image': handle_file(r['image'])}
            res = c.predict(api_name=r['api_name'], **args)
            p('result', repr(res)[:1500], 'secs', round(time.time() - t0))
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
            p('FAILED', repr(e)[:1500], 'secs', round(time.time() - t0))

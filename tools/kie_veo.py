#!/usr/bin/env python3
"""Make video clips with Google Veo 3.1 through the kie.ai API. Standard library only. SPENDS kie.ai credits.

  python3 tools/kie_veo.py JOBS.json OUTDIR
JOBS.json: [{"name": "s1-take1", "prompt": "...", "images": ["https://.../first.jpg", "https://.../last.jpg"],
             "model": "veo3_lite", "resolution": "1080p", "aspect": "9:16"}, ...]
Two images = first and last frame; one image = start frame only. Images must be public URLs.
Other kie.ai market models (a "model" with a slash, e.g. "grok-imagine/image-to-video" or
"wan/2-6-flash-image-to-video") go through /jobs/createTask; put their own fields in "input"
(prompt and images are added as input.prompt and input.image_urls).
An entry with "task": "<taskId>" only downloads that earlier clip again (spends nothing).
Each clip's MP4 is saved as OUTDIR/<name>.mp4, with OUTDIR/<name>.json holding kie.ai's answer.
Env: KIE_API_KEY (repository secret KIE_API). Prints the credit balance before and after.
"""
import json, os, sys, time, urllib.error, urllib.request

API = 'https://api.kie.ai/api/v1'
key = os.environ.get('KIE_API_KEY', '').strip() or sys.exit('No API key: add the repository secret KIE_API.')
H = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json', 'Accept': 'application/json'}


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, headers=H,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {'code': e.code, 'msg': e.read().decode(errors='replace')[:800]}


def balance():
    return call('GET', '/chat/credit').get('data')


def urls_in(d):
    """Every video URL anywhere in kie.ai's answer."""
    out = []
    if isinstance(d, dict):
        for v in d.values():
            out += urls_in(v)
    elif isinstance(d, list):
        for v in d:
            out += urls_in(v)
    elif isinstance(d, str) and d.startswith('http') and ('.mp4' in d or 'video' in d):
        out.append(d)
    return out


def main():
    jobs, out = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    print('BALANCE_BEFORE', balance(), flush=True)
    tasks = {}
    for j in jobs:
        if j.get('task'):                       # fetch an earlier clip again: no new generation, nothing spent
            tasks[j['name']] = j['task']; continue
        imgs = j.get('images', [])
        if '/' in j.get('model', '') or j.get('market'):   # kie.ai market model
            body = {'model': j['model'], 'callBackUrl': 'https://example.com/kie-callback',
                    'input': dict(j.get('input', {}), prompt=j['prompt'], **({'image_urls': imgs} if imgs else {}))}
            r = call('POST', '/jobs/createTask', body)
            print('SUBMIT', j['name'], json.dumps(r)[:400], flush=True)
            if r.get('code') == 200 and (r.get('data') or {}).get('taskId'):
                tasks[j['name']] = 'm:' + r['data']['taskId']
            else:
                json.dump({'refused': r, 'request': body}, open(f"{out}/{j['name']}.json", 'w'), indent=1)
            continue
        body = {'prompt': j['prompt'], 'model': j.get('model', 'veo3_lite'),
                'aspectRatio': j.get('aspect', '9:16'), 'aspect_ratio': j.get('aspect', '9:16'),
                'resolution': j.get('resolution', '1080p'), 'enableTranslation': False,
                'callBackUrl': 'https://example.com/kie-callback'}   # required by kie.ai; this job polls instead
        if imgs:
            body['imageUrls'] = imgs
            body['generationType'] = 'FIRST_AND_LAST_FRAMES_2_VIDEO'
        r = call('POST', '/veo/generate', body)
        print('SUBMIT', j['name'], json.dumps(r)[:400], flush=True)
        if r.get('code') == 200 and (r.get('data') or {}).get('taskId'):
            tasks[j['name']] = r['data']['taskId']
        else:
            json.dump({'refused': r, 'request': {k: v for k, v in body.items()}}, open(f"{out}/{j['name']}.json", 'w'), indent=1)
    failed = len(jobs) - len(tasks)
    deadline = time.time() + 40 * 60
    pending = dict(tasks)
    last = {}
    while pending and time.time() < deadline:
        time.sleep(20)
        for name, tid in list(pending.items()):
            if tid.startswith('m:'):            # market task: state waiting/queuing/generating/success/fail
                d = call('GET', f'/jobs/recordInfo?taskId={tid[2:]}')
                data = d.get('data') or {}
                st = data.get('state')
                flag = {'success': 1, 'fail': 2}.get(st, 0)
                if flag == 1:
                    try:
                        data['response'] = {'resultUrls': json.loads(data.get('resultJson') or '{}').get('resultUrls') or []}
                    except ValueError:
                        data['response'] = {}
                data['errorMessage'] = data.get('failMsg') or st
            else:
                d = call('GET', f'/veo/record-info?taskId={tid}')
                data = d.get('data') or {}
                flag = data.get('successFlag')
            print('POLL', name, flag, (data.get('errorMessage') or '')[:200], flush=True)
            last[name] = d
            if flag not in (1, 2, 3):          # 0 = still making; anything else unknown: keep polling
                continue
            json.dump(d, open(f'{out}/{name}.json', 'w'), indent=1)
            del pending[name]
            if flag != 1:
                failed += 1
                continue
            resp = data.get('response') or {}
            urls = (resp.get('resultUrls') or []) + urls_in(resp.get('fullResultUrls')) + urls_in(data)   # resultUrls = asked resolution
            if not urls:
                failed += 1; print('NO_URL', name, flush=True); continue
            got = False
            for u in urls[:1]:
                for attempt in range(3):
                    try:
                        urllib.request.urlretrieve(u, f'{out}/{name}.mp4'); got = True; break
                    except Exception as e:
                        print('DOWNLOAD_RETRY', name, e, flush=True); time.sleep(10)
            if not got:
                failed += 1

    for name in pending:
        failed += 1
        print('TIMED_OUT', name, tasks[name], flush=True)
        json.dump({'timed_out': tasks[name], 'last_answer': last.get(name)}, open(f'{out}/{name}.json', 'w'), indent=1)
    print('BALANCE_AFTER', balance(), flush=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

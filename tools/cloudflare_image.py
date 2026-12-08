#!/usr/bin/env python3
"""Free daily images from Cloudflare Workers AI (10,000 free "neurons" a day, reset 00:00 UTC = 5:30 AM IST).

  python3 tools/cloudflare_image.py PROMPTS.json OUTDIR
PROMPTS.json: [{"name": "giffy-sheet", "prompt": "...", "model": "lucid", "width": 1024, "height": 1024, "seed": 7}, ...]
Models (cost per 1024x1024 image, from Cloudflare's pricing page, Nov 2026):
  lucid   @cf/leonardo/lucid-origin           best look, ~2,600 neurons (about 3 a day)
  klein   @cf/black-forest-labs/flux-2-klein-4b  good, ~420 neurons at 4 steps (about 20 a day)
  schnell @cf/black-forest-labs/flux-1-schnell   rough drafts, ~60 neurons (about 150 a day)
Env (repository secrets): CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN (a "Workers AI" token). Standard library only.
"""
import base64, json, os, sys, urllib.error, urllib.request, uuid

MODELS = {'lucid': '@cf/leonardo/lucid-origin', 'klein': '@cf/black-forest-labs/flux-2-klein-4b',
          'klein9': '@cf/black-forest-labs/flux-2-klein-9b',
          'schnell': '@cf/black-forest-labs/flux-1-schnell'}


def call(model, item, acct, token):
    url = f'https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{MODELS[model]}'
    fields = {'prompt': item['prompt']}
    for k in ('width', 'height', 'seed', 'steps', 'guidance'):
        if k in item:
            fields[k] = item[k]
    if model == 'schnell':
        fields.pop('width', None); fields.pop('height', None)
    if model in ('klein', 'klein9'):          # FLUX.2 models take multipart form data
        b = uuid.uuid4().hex
        body = b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
        for i, ref in enumerate(item.get('refs', [])):   # reference images for edits: input_image_0..3
            data = open(ref, 'rb').read()
            body += (f'--{b}\r\nContent-Disposition: form-data; name="input_image_{i}"; filename="{os.path.basename(ref)}"\r\n'
                     f'Content-Type: image/{"png" if ref.endswith(".png") else "jpeg"}\r\n\r\n').encode() + data + b'\r\n'
        body += f'--{b}--\r\n'.encode()
        ctype = f'multipart/form-data; boundary={b}'
    else:
        body, ctype = json.dumps(fields).encode(), 'application/json'
    req = urllib.request.Request(url, data=body, method='POST',
                                 headers={'Authorization': f'Bearer {token}', 'Content-Type': ctype})
    with urllib.request.urlopen(req, timeout=300) as r:
        raw, rtype = r.read(), r.headers.get('Content-Type', '')
    if rtype.startswith('image/'):
        return raw
    d = json.loads(raw)
    img = (d.get('result') or d).get('image')
    if not img:
        raise RuntimeError(f'no image in answer: {str(d)[:300]}')
    return base64.b64decode(img)


def main():
    prompts, out = sys.argv[1], sys.argv[2]
    acct, token = os.environ.get('CLOUDFLARE_ACCOUNT_ID'), os.environ.get('CLOUDFLARE_API_TOKEN')
    if not acct or not token:
        raise SystemExit('Add the repository secrets CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN first')
    os.makedirs(out, exist_ok=True)
    failed = 0
    for item in json.load(open(prompts)):
        model = item.get('model', 'klein')
        try:
            data = call(model, item, acct, token)
            path = os.path.join(out, f"{item['name']}-{model}.png" if data[:4] == b'\x89PNG' else f"{item['name']}-{model}.jpg")
            open(path, 'wb').write(data)
            print('saved', path, len(data) // 1024, 'KB')
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"{item['name']} ({model}) failed: HTTP {e.code} {e.read()[:300]!r}")
        except Exception as e:
            failed += 1
            print(f"{item['name']} ({model}) failed: {e}")
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

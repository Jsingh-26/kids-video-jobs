# One Gemini 2.5 Pro TTS call on kie.ai for the 10-second line (voice Charon, same style as the free recordings).
# Never prints the key. Logs credits before and after. Stops if the text is longer than the test line.
import os, json, time, urllib.request
raw = os.environ.get('KIE_API_KEY', ''); KEY = raw.strip()
if KEY.lower().startswith('bearer '): KEY = KEY[7:].strip()
B = 'https://api.kie.ai'
def call(path, body=None):
    r = urllib.request.Request(B + path, data=json.dumps(body).encode() if body else None,
        headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'}, method='POST' if body else 'GET')
    return json.load(urllib.request.urlopen(r, timeout=60))
log = {'key_set': bool(KEY), 'key_len': len(KEY), 'raw_had_spaces': raw != raw.strip()}
def credits():
    try: return call('/api/v1/chat/credit')
    except Exception as e: return {'error': str(e)}
log['credit_before'] = credits()
text = open('voicetest/line.txt').read().strip()
assert len(text) < 200, 'test line too long'
style = ("Read as a thoughtful documentary narrator for grown-up listeners: warm, clear, intelligent and unhurried, "
         "like a fine radio essay. Natural pauses between sentences. No dramatic acting.")
body = {'model': 'google/gemini-2-5-pro-tts', 'input': {
    'speakers': [{'speaker_id': 'Speaker 1', 'voice_name': 'Charon', 'accent': 'Neutral', 'pace': 'Unhurried'}],
    'dialogue_turns': [{'speaker_id': 'Speaker 1', 'text': text}],
    'sample_context': style, 'temperature': 1}}
r = call('/api/v1/jobs/createTask', body); log['create'] = r
tid = (r.get('data') or {}).get('taskId')
url = None
if r.get('code') == 200 and tid:
    for _ in range(60):
        time.sleep(5)
        s = call('/api/v1/jobs/recordInfo?taskId=' + tid); d = s.get('data') or {}
        log['poll'] = {k: d.get(k) for k in ('state', 'failMsg', 'failCode', 'costTime', 'resultJson')}
        if d.get('state') in ('success', 'fail'): break
    try: url = (json.loads(d.get('resultJson') or '{}').get('resultUrls') or [None])[0]
    except Exception: pass
if url:
    a = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    ext = url.split('?')[0].rsplit('.', 1)[-1][:4]
    open('out/kie_pro.' + ext, 'wb').write(a); log['file'] = 'kie_pro.' + ext; log['bytes'] = len(a)
log['credit_after'] = credits()
json.dump(log, open('out/kie-log.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in log.items() if k != 'poll'}, indent=1)); print('state', log.get('poll', {}).get('state'))

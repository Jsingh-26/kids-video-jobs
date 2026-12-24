#!/usr/bin/env python3
"""Offline test: the Upload button sends each film only with its own channel's key, and stops
unless that key reports the film's channel. No network: Google and YouTube are faked.

  python3 tests/youtube-channels/test_channels.py
"""
import os, shutil, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLOW, MYTHS, AIWA = 'UCgCAOt1sETMx0ygwXScsYKw', 'UCmFg7Fl_y1umOrv4Q94gjEA', 'UCmX3JNyhsnruBFRfSEl28gA'

FAKE = r'''
import json, os, sys
sys.path.insert(0, os.path.join(os.environ['T_ROOT'], 'tools'))
import requests
TOKENS = {'glow-cid': 'glow-access', 'myths-cid': 'myths-access', 'aiwa-cid': 'aiwa-access'}
CHANNEL_OF = json.loads(os.environ['T_CHANNEL_OF'])     # access token -> channel id it reports
class R:
    def __init__(s, code, body): s.status_code, s._b, s.text, s.headers = code, body, json.dumps(body), {}
    def json(s): return s._b
def post(url, data=None, **k):
    assert 'oauth2' in url
    print('TOKEN-REQUEST client_id=' + data['client_id'])
    return R(200, {'access_token': TOKENS[data['client_id']], 'scope': 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl'})
def request(method, url, headers=None, params=None, **k):
    tok = headers['Authorization'].split()[1]
    if url.endswith('/channels'):
        cid = CHANNEL_OF[tok]
        return R(200, {'items': [{'id': cid, 'snippet': {'title': 'Chan ' + cid[:6]},
                                  'contentDetails': {'relatedPlaylists': {'uploads': 'UU' + cid[2:]}}, 'status': {}}]})
    if url.endswith('/playlistItems'):
        return R(200, {'items': []})
    raise AssertionError('unexpected call ' + url)
requests.post, requests.request = post, request
import youtube_upload
youtube_upload.send()
'''


def run(root, name, env_extra, channel_of):
    env = {k: v for k, v in os.environ.items() if not k.startswith('YT_')}
    env.update({'T_ROOT': root, 'VIDEO': name, 'CHECK_ONLY': 'true', 'GITHUB_STEP_SUMMARY': os.devnull,
                'T_CHANNEL_OF': __import__('json').dumps(channel_of)}, **env_extra)
    p = subprocess.run([sys.executable, '-c', FAKE], env=env, capture_output=True, text=True, cwd=root)
    return p.returncode, p.stdout + p.stderr


def main():
    root = tempfile.mkdtemp()
    os.makedirs(f'{root}/tools'); os.makedirs(f'{root}/uploads'); os.makedirs(f'{root}/out')
    shutil.copy(f'{REPO}/tools/youtube_upload.py', f'{root}/tools/')
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=320x240:d=2', '-f', 'lavfi',
                    '-i', 'anullsrc', '-t', '2', '-shortest', f'{root}/out/final.mp4'], check=True)
    base = 'title: "Test"\ndescription: "d"\nmade_for_kids: false\nprivacy: private\nexpect: {duration_s: 2}\n'
    files = {
        't-glow': f'channel_id: {GLOW}\n', 't-myths': f'channel_id: {MYTHS}\n',
        't-other': 'channel_id: UCxxxxxxxxxxxxxxxxxxxxxx\n', 't-none': '',
        'aiwa-t': f'channel_id: {AIWA}\n', 't-aiwa-misnamed': f'channel_id: {AIWA}\n',
        'aiwa-glow': f'channel_id: {GLOW}\n', 'aiwa-myths': f'channel_id: {MYTHS}\n', 'aiwa-none': '',
        'aiwa-kids': f'channel_id: {AIWA}\n',
        'aiwa-playlist': f'channel_id: {AIWA}\nplaylist_name: "Wisdom Tales"\n',
    }
    for n, extra in files.items():
        body = base.replace('made_for_kids: false', 'made_for_kids: true') if n == 'aiwa-kids' else base
        open(f'{root}/uploads/{n}.yml', 'w').write(body + extra)
    glow_env = {'YT_CLIENT_ID': 'glow-cid', 'YT_CLIENT_SECRET': 'glow-secret-x9', 'YT_REFRESH_TOKEN': 'glow-refresh-x9'}
    myths_env = {'YT_MYTHS_CLIENT_ID': 'myths-cid', 'YT_MYTHS_CLIENT_SECRET': 'myths-secret-x9', 'YT_MYTHS_REFRESH_TOKEN': 'myths-refresh-x9'}
    aiwa_env = {'YT_AIWA_CLIENT_ID': 'aiwa-cid', 'YT_AIWA_CLIENT_SECRET': 'aiwa-secret-x9', 'YT_AIWA_REFRESH_TOKEN': 'aiwa-refresh-x9'}
    all_env = {**glow_env, **myths_env, **aiwa_env}
    right = {'glow-access': GLOW, 'myths-access': MYTHS, 'aiwa-access': AIWA}
    cases = [
        ('Glow Films film, both keys set: passes with the Glow Films key', 't-glow', {**glow_env, **myths_env}, right,
         0, ['client_id=glow-cid', 'Check only: everything looks right'], ['client_id=myths-cid']),
        ('Myths in Ink film, both keys set: passes with the Myths in Ink key only', 't-myths', {**glow_env, **myths_env},
         right, 0, ['client_id=myths-cid', MYTHS, 'Check only: everything looks right'], ['client_id=glow-cid']),
        ('Myths in Ink film, only the Glow Films key exists: stops, never uses the Glow Films key', 't-myths',
         glow_env, right, 2, ['no YouTube key for Myths in Ink'], ['TOKEN-REQUEST']),
        ('Myths in Ink film whose key reports Glow Films: stops', 't-myths', {**glow_env, **myths_env},
         {'glow-access': GLOW, 'myths-access': GLOW}, 2, ['not Myths in Ink', 'Nothing uploaded'], ['looks right']),
        ('Glow Films film whose key reports Myths in Ink: stops', 't-glow', {**glow_env, **myths_env},
         {'glow-access': MYTHS, 'myths-access': MYTHS}, 2, ['not Glow Films'], ['looks right']),
        ('Film for an unknown channel: stops at the details check', 't-other', {**glow_env, **myths_env}, right,
         2, ['channel_id must be one of'], ['TOKEN-REQUEST']),
        ('Film with no channel_id: stops (no Glow Films default)', 't-none', all_env, right,
         2, ['channel_id is missing'], ['TOKEN-REQUEST']),
        ('AI Workflows Academy tutorial, all keys set: passes with its own key only', 'aiwa-t', all_env, right,
         0, ['client_id=aiwa-cid', AIWA, 'Check only: everything looks right'], ['client_id=glow-cid', 'client_id=myths-cid']),
        ('Tutorial with Glow Films channel_id: stops, never touches Glow Films', 'aiwa-glow', all_env, right,
         2, ['named as a film for AI Workflows Academy'], ['TOKEN-REQUEST']),
        ('Tutorial with Myths in Ink channel_id: stops', 'aiwa-myths', all_env, right,
         2, ['named as a film for AI Workflows Academy'], ['TOKEN-REQUEST']),
        ('Tutorial with no channel_id: stops', 'aiwa-none', all_env, right,
         2, ['channel_id is missing'], ['TOKEN-REQUEST']),
        ('AI Workflows Academy channel_id on a file not named aiwa-: stops', 't-aiwa-misnamed', all_env, right,
         2, ['must be named aiwa-'], ['TOKEN-REQUEST']),
        ('Tutorial marked made for kids: stops', 'aiwa-kids', all_env, right,
         2, ['never made for kids'], ['TOKEN-REQUEST']),
        ('Tutorial in a Glow Films playlist: stops', 'aiwa-playlist', all_env, right,
         2, ['belongs to Glow Films'], ['TOKEN-REQUEST']),
        ('Tutorial, only the story channels have keys: stops, never uses their keys', 'aiwa-t',
         {**glow_env, **myths_env}, right, 2, ['no YouTube key for AI Workflows Academy'], ['TOKEN-REQUEST']),
        ('Tutorial whose key reports Glow Films: stops', 'aiwa-t', all_env,
         {**right, 'aiwa-access': GLOW}, 2, ['not AI Workflows Academy', 'Nothing uploaded'], ['looks right']),
    ]
    bad = 0
    for label, name, env, chan, code, want, never in cases:
        rc, out = run(root, name, env, chan)
        ok = rc == code and all(w in out for w in want) and not any(n in out for n in never)
        print(('PASS ' if ok else 'FAIL ') + label)
        if not ok:
            bad += 1
            print('   exit', rc, '\n   ' + out.strip().replace('\n', '\n   ')[-1500:])
    shutil.rmtree(root)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

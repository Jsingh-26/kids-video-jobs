#!/usr/bin/env python3
"""Make the YouTube key for the Upload to YouTube button. Run this on your own computer.

  python3 tools/youtube_token.py client_secret.json                          (Glow Films)
  python3 tools/youtube_token.py client_secret.json --channel myths-in-ink   (Myths in Ink)
  python3 tools/youtube_token.py client_secret.json --channel ai-workflows-academy   (AI Workflows Academy)

client_secret.json is the file you download for a "Desktop app" OAuth client in your Google Cloud
project (Glow Films). The script opens your browser, you sign in and pick the Glow Films channel,
and it saves three repository secrets in GitHub with the gh command-line tool:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. With --channel myths-in-ink you pick the Myths in Ink
channel instead and it saves YT_MYTHS_CLIENT_ID, YT_MYTHS_CLIENT_SECRET, YT_MYTHS_REFRESH_TOKEN, leaving the
Glow Films secrets untouched; --channel ai-workflows-academy saves YT_AIWA_CLIENT_ID, YT_AIWA_CLIENT_SECRET,
YT_AIWA_REFRESH_TOKEN the same way. Each key is saved only after Google confirms it is for that channel's id,
so a wrong pick saves nothing. The same Desktop app client (same JSON) serves every channel.
Nothing secret is printed on screen.

Run it again only if the button says the key has expired or was revoked. (The project has been In production
since Nov 30, 2026; the 7-day expiry applies only to projects in Testing mode, and the Nov 30 key still worked
on Dec 11.) Needs only Python 3 and gh (logged in to GitHub as the repo owner).
"""
import base64
import glob
import hashlib
import http.server
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

REPO = os.environ.get('REPO', 'Jsingh-26/kids-video-jobs')
CHANNELS = {
    'glow-films': ('UCgCAOt1sETMx0ygwXScsYKw', 'Glow Films', ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')),
    'myths-in-ink': ('UCmFg7Fl_y1umOrv4Q94gjEA', 'Myths in Ink',
                     ('YT_MYTHS_CLIENT_ID', 'YT_MYTHS_CLIENT_SECRET', 'YT_MYTHS_REFRESH_TOKEN')),
    'ai-workflows-academy': ('UCmX3JNyhsnruBFRfSEl28gA', 'AI Workflows Academy',
                             ('YT_AIWA_CLIENT_ID', 'YT_AIWA_CLIENT_SECRET', 'YT_AIWA_REFRESH_TOKEN')),
}
SCOPES = ['https://www.googleapis.com/auth/youtube.upload',
          'https://www.googleapis.com/auth/youtube.force-ssl']


def fail(msg):
    print('\nStopped: ' + msg)
    sys.exit(1)


def main():
    args = sys.argv[1:]
    slug = 'glow-films'
    if '--channel' in args:
        i = args.index('--channel')
        if i + 1 >= len(args) or args[i + 1] not in CHANNELS:
            fail('--channel must be one of: ' + ', '.join(CHANNELS))
        slug = args[i + 1]
        del args[i:i + 2]
    channel_id, channel_name, secret_names = CHANNELS[slug]
    if not args:
        # No file named: use the newest client_secret*.json in Downloads (Windows, Mac or Linux).
        found = sorted(glob.glob(os.path.join(os.path.expanduser('~'), 'Downloads', 'client_secret*.json')),
                       key=os.path.getmtime, reverse=True)
        if found:
            args = [found[0]]
            print('Using the client file ' + found[0])
    if len(args) != 1 or not os.path.isfile(args[0]):
        fail('no client_secret JSON file found. Download it from Google Cloud (Clients, GitHub uploader) into '
             'your Downloads folder, or give its path, e.g.\n'
             '  python tools/youtube_token.py C:\\Users\\you\\Downloads\\client_secret_XXXX.json' +
             ('' if slug == 'glow-films' else f' --channel {slug}'))
    if not shutil.which('gh'):
        fail('the gh command (GitHub CLI) is not installed.')
    if subprocess.run(['gh', 'auth', 'status'], capture_output=True).returncode:
        fail('gh is not logged in. Run: gh auth login')
    r = subprocess.run(['gh', 'api', f'repos/{REPO}', '--jq', '.permissions.admin'], capture_output=True, text=True)
    if r.stdout.strip() != 'true':
        fail(f'gh is not logged in as the owner of {REPO} (needed to save the key there). '
             'Run: gh auth switch, or gh auth login, and pick your personal GitHub account (Jsingh-26).')
    conf = json.load(open(args[0]))
    client = conf.get('installed')
    if not client:
        fail('this is not a "Desktop app" client file. In Google Cloud > Credentials, create an '
             'OAuth client ID of type Desktop app and download its JSON.')
    cid, csecret = client['client_id'], client['client_secret']
    # Check the client secret before the sign-in: Google answers invalid_client to a wrong or deleted
    # secret, and invalid_grant to a right secret with this made-up code.
    probe = urllib.parse.urlencode({'client_id': cid, 'client_secret': csecret, 'code': 'check',
                                    'redirect_uri': 'http://127.0.0.1', 'grant_type': 'authorization_code'}).encode()
    try:
        urllib.request.urlopen('https://oauth2.googleapis.com/token', probe, timeout=60)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get('error', '')
        except ValueError:
            err = ''
        if err in ('invalid_client', 'unauthorized_client'):
            fail('Google does not accept the secret in this client file (it was probably replaced since you '
                 'downloaded it). In Google Cloud, open Clients, GitHub uploader, Add secret, download the JSON '
                 'it offers, and run this again.')
    except OSError:
        pass

    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    state = secrets.token_urlsafe(16)
    got = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get('state', [''])[0] == state:
                got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            ok = 'code' in got
            self.wfile.write(('<h2>' + ('Done. You can close this tab and go back to the terminal.' if ok
                                         else 'Sign-in did not finish. Go back to the terminal.') + '</h2>').encode())

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
    redirect = f'http://127.0.0.1:{server.server_port}/'
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({
        'client_id': cid, 'redirect_uri': redirect, 'response_type': 'code', 'scope': ' '.join(SCOPES),
        'access_type': 'offline', 'prompt': 'select_account consent', 'state': state,
        'code_challenge': challenge, 'code_challenge_method': 'S256'})
    print('Opening your browser to sign in to Google.')
    print(f'Pick your Google account, then the {channel_name} channel when Google asks which channel.')
    print('If the browser does not open, copy this address into it:\n\n' + url + '\n')
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webbrowser.open(url)
    while 'code' not in got and 'error' not in got:
        threading.Event().wait(0.5)
    server.shutdown()
    if 'error' in got:
        fail('Google sign-in was cancelled or refused (' + got['error'] + ').')

    data = urllib.parse.urlencode({'client_id': cid, 'client_secret': csecret, 'code': got['code'],
                                   'code_verifier': verifier, 'redirect_uri': redirect,
                                   'grant_type': 'authorization_code'}).encode()
    try:
        tok = json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', data, timeout=60))
    except urllib.error.HTTPError as e:
        fail('Google did not give a key: ' + json.load(e).get('error', str(e.code)))
    if 'refresh_token' not in tok:
        fail('Google gave no refresh token. Remove the app at myaccount.google.com/permissions and run this again.')
    granted = set(tok.get('scope', '').split())
    missing = [s for s in SCOPES if s not in granted]
    if missing:
        fail('not every permission was ticked on the Google screen. Run this again and allow all of them.')

    req = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',
                                 headers={'Authorization': 'Bearer ' + tok['access_token']})
    items = json.load(urllib.request.urlopen(req, timeout=60)).get('items') or []
    if not items:
        fail(f'that Google account has no YouTube channel. Run this again and pick the {channel_name} channel.')
    ch = items[0]
    if len(items) != 1 or ch['id'] != channel_id:
        fail(f'you picked the channel "{ch["snippet"]["title"]}", not {channel_name}. Nothing was saved. '
             f'Run this again and pick {channel_name}.')
    print(f'Signed in as channel: {ch["snippet"]["title"]}')

    for name, value in zip(secret_names, (cid, csecret, tok['refresh_token'])):
        r = subprocess.run(['gh', 'secret', 'set', name, '-R', REPO], input=value, text=True,
                           capture_output=True)
        if r.returncode:
            fail(f'gh could not save the secret {name}: {r.stderr.strip()}')
        print(f'Saved secret {name} in {REPO}')
    print(f'\nAll set. The Upload to YouTube button can upload to {channel_name} now.')


if __name__ == '__main__':
    main()

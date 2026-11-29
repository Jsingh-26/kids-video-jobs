#!/usr/bin/env python3
"""Make the YouTube key for the Upload to YouTube button. Run this on your own computer.

  python3 tools/youtube_token.py client_secret.json

client_secret.json is the file you download for a "Desktop app" OAuth client in your Google Cloud
project (Glow Films). The script opens your browser, you sign in and pick the Glow Films channel,
and it saves three repository secrets in GitHub with the gh command-line tool:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Nothing secret is printed on screen.

Run it again whenever the button says the key has expired (every 7 days while the Google Cloud
project is in Testing mode). Needs only Python 3 and gh (logged in to GitHub as the repo owner).
"""
import base64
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
CHANNEL_ID = 'UCgCAOt1sETMx0ygwXScsYKw'   # Glow Films
SCOPES = ['https://www.googleapis.com/auth/youtube.upload',
          'https://www.googleapis.com/auth/youtube.force-ssl']


def fail(msg):
    print('\nStopped: ' + msg)
    sys.exit(1)


def main():
    if len(sys.argv) != 2 or not os.path.isfile(sys.argv[1]):
        fail('give the path of the client_secret JSON file you downloaded, e.g.\n'
             '  python3 tools/youtube_token.py ~/Downloads/client_secret_XXXX.json')
    if not shutil.which('gh'):
        fail('the gh command (GitHub CLI) is not installed.')
    if subprocess.run(['gh', 'auth', 'status'], capture_output=True).returncode:
        fail('gh is not logged in. Run: gh auth login')
    conf = json.load(open(sys.argv[1]))
    client = conf.get('installed')
    if not client:
        fail('this is not a "Desktop app" client file. In Google Cloud > Credentials, create an '
             'OAuth client ID of type Desktop app and download its JSON.')
    cid, csecret = client['client_id'], client['client_secret']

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
        'access_type': 'offline', 'prompt': 'consent', 'state': state,
        'code_challenge': challenge, 'code_challenge_method': 'S256'})
    print('Opening your browser to sign in to Google.')
    print('Pick the Google account that owns Glow Films, then the Glow Films channel if asked.')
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
        fail('that Google account has no YouTube channel. Run this again and pick the Glow Films channel.')
    ch = items[0]
    if ch['id'] != CHANNEL_ID:
        fail(f'you picked the channel "{ch["snippet"]["title"]}", not Glow Films. Run this again and pick Glow Films.')
    print(f'Signed in as channel: {ch["snippet"]["title"]}')

    for name, value in (('YT_CLIENT_ID', cid), ('YT_CLIENT_SECRET', csecret),
                        ('YT_REFRESH_TOKEN', tok['refresh_token'])):
        r = subprocess.run(['gh', 'secret', 'set', name, '-R', REPO], input=value, text=True,
                           capture_output=True)
        if r.returncode:
            fail(f'gh could not save the secret {name}: {r.stderr.strip()}')
        print(f'Saved secret {name} in {REPO}')
    print('\nAll set. The Upload to YouTube button can use your channel now.')


if __name__ == '__main__':
    main()

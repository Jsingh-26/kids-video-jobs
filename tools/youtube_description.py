#!/usr/bin/env python3
"""Put the description from uploads/<VIDEO>.yml on that uploaded film. Changes the description and nothing else.
Runs inside GitHub Actions (youtube-dates.yml, job "description"). Env: VIDEO, OLD_REF (a commit whose yml holds the
description YouTube has now), REALLY_CHANGE ("true" changes, else a dry run), and the channel's own key.

Stops unless the title is as written and YouTube still has the old description to the letter, so an edit made in
Studio is never overwritten. The other fields of the snippet are read first, sent back, and compared afterwards."""
import os
import re
import subprocess
import sys
import time
import json

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube_upload as yt

KEEP = ('title', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage')
name, ref = os.environ['VIDEO'].strip(), os.environ['OLD_REF'].strip()
if not re.fullmatch(r'[a-z0-9-]+', name) or not re.fullmatch(r'[0-9a-f]{40}', ref):
    yt.die('VIDEO must name a file in uploads/, OLD_REF a full commit id. Nothing changed.')
meta = yaml.safe_load(open(os.path.join(yt.ROOT, 'uploads', name + '.yml')))
old = yaml.safe_load(subprocess.run(['git', 'show', f'{ref}:uploads/{name}.yml'], cwd=yt.ROOT, check=True,
                                    capture_output=True, text=True).stdout)['description'].strip()
new = meta['description'].strip()
vid = json.load(open(os.path.join(yt.ROOT, 'uploads', name + '.result.json')))['video_id']
if '<' in new or '>' in new or len(new.encode()) > 5000:
    yt.die('The new description is too long or holds < or >. Nothing changed.')
yt.CHANNEL_ID = meta['channel_id']
token, _ = yt.access_token()
yt.check_channel(token)


def read():
    v = yt.call('GET', f'{yt.API}/videos', token, params={'part': 'snippet,status', 'id': vid}).json()['items'][0]
    return v['snippet'], v['status']


s, st = read()
if s['channelId'] != meta['channel_id'] or s['title'] != meta['title']:
    yt.die('Not the expected film. Nothing changed.')
if s['description'].strip() == new:
    print('YouTube already has this description.')
    sys.exit()
if s['description'].strip() != old:
    yt.die('YouTube has another description than the one uploaded: someone changed it. Nothing changed.')
stamps = lambda t: re.findall(r'^\d+:\d\d .*$', t, re.M)
links = lambda t: re.findall(r'https://\S+', t)
print(f'chapters {len(stamps(old))} -> {len(stamps(new))}, same: {stamps(old) == stamps(new)}; links {len(links(old))} -> {len(links(new))}')
for u in links(new):
    print('  new ' if u not in links(old) else '      ', u)
gone = [u for u in links(old) if u not in links(new)]
if gone or stamps(old) != stamps(new):
    yt.die(f'Chapters changed or links gone ({gone}). Nothing changed.')
if os.environ.get('REALLY_CHANGE', '').lower() != 'true':
    print('Dry run: nothing changed.')
    sys.exit()
yt.call('PUT', f'{yt.API}/videos', token, params={'part': 'snippet'},
        json={'id': vid, 'snippet': {**{k: s[k] for k in KEEP if k in s}, 'description': new}})
for wait in (3, 8, 20):
    time.sleep(wait)
    a, at = read()
    bad = [k for k in KEEP if a.get(k) != s.get(k)] + (['description'] if a['description'].strip() != new else []) + \
          [k for k in st if at.get(k) != st[k]]
    if not bad:
        break
if bad:
    yt.die('Look at the film now, these differ: ' + ', '.join(bad))
print('Done: the new description is on YouTube; title, tags, category, language, date and every status field as before.')

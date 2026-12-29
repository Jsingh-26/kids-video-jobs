#!/usr/bin/env python3
"""Read one uploaded film back from YouTube and compare it with uploads/<VIDEO>.yml. Reads only, changes nothing.
Runs inside GitHub Actions (youtube-dates.yml, job "read back"). Env: VIDEO, and the channel's own key."""
import datetime
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube_upload as yt

name = os.environ['VIDEO'].strip()
if not re.fullmatch(r'[a-z0-9-]+', name):
    yt.die('VIDEO must be the name of a file in uploads/.')
meta = yaml.safe_load(open(os.path.join(yt.ROOT, 'uploads', name + '.yml')))
vid = json.load(open(os.path.join(yt.ROOT, 'uploads', name + '.result.json')))['video_id']
yt.CHANNEL_ID = meta['channel_id']
token, _ = yt.access_token()
get = lambda what, **p: yt.call('GET', f'{yt.API}/{what}', token, params=p).json().get('items') or []
v = get('videos', part='snippet,status,statistics,contentDetails,processingDetails', id=vid)[0]
s, st = v['snippet'], v['status']
want, have = meta['description'].strip(), s['description'].strip()
when = lambda t: datetime.datetime.fromisoformat(t.replace('Z', '+00:00')) if t else None
stamps = re.findall(r'^(\d+:\d\d) \S', have, re.M)
sources = [u for u in re.findall(r'https://\S+', want)]
checks = {
    'title as written': s['title'] == meta['title'],
    'description whole, same to the letter': have == want,
    f'chapters: {len(stamps)}, first {stamps[0] if stamps else "none"}': '#shorts' in s['title'].lower() or bool(stamps) and stamps[0] == '0:00',
    f'sources: {sum(u in have for u in sources)} of {len(sources)}': all(u in have for u in sources),
    f'now {st["privacyStatus"]}, right for its date': st['privacyStatus'] == ('public' if when(meta['publish_at']) <= datetime.datetime.now(datetime.timezone.utc) else 'private'),
    f'date {st.get("publishAt") or s["publishedAt"]}': st['privacyStatus'] == 'public' or when(st.get('publishAt')) == when(meta['publish_at']),
    'not made for kids': st.get('madeForKids') is False,
    'tags': sorted(s.get('tags') or []) == sorted(meta['tags']),
}
print('AI label', st.get('containsSyntheticMedia', 'not returned'), '| comments', 'none yet or on' if 'commentCount' in v.get('statistics', {}) else 'not returned')
print('upload', st.get('uploadStatus'), '| processing', (v.get('processingDetails') or {}).get('processingStatus'),
      '| length', v['contentDetails'].get('duration'), '| definition', v['contentDetails'].get('definition'),
      '| own cover', v['contentDetails'].get('hasCustomThumbnail', 'not returned'), '| cover sizes', ', '.join(s.get('thumbnails') or {}))
ch = get('channels', part='snippet,statistics,contentDetails', mine='true')[0]
print('channel', ch['snippet']['title'], ch['snippet'].get('customUrl'), {k: ch['statistics'].get(k) for k in ('videoCount', 'viewCount', 'subscriberCount')})
ups = [i['contentDetails']['videoId'] for i in get('playlistItems', part='contentDetails', playlistId=ch['contentDetails']['relatedPlaylists']['uploads'], maxResults=50)]
for u in get('videos', part='status,statistics', id=','.join(ups)):
    print('video', u['id'], u['status']['privacyStatus'], u['statistics'].get('viewCount'), u['statistics'].get('likeCount'), u['statistics'].get('commentCount', 'comments off'))
for c in get('captions', part='snippet', videoId=vid):
    c = c['snippet']
    print('captions', c['language'], c.get('trackKind'), c.get('status'), 'draft' if c.get('isDraft') else 'on')
for p in get('playlists', part='snippet,status,contentDetails', mine='true', maxResults=50):
    inside = [i['contentDetails']['videoId'] for i in get('playlistItems', part='contentDetails', playlistId=p['id'], maxResults=50)]
    print('playlist', p['snippet']['title'], '|', p['status']['privacyStatus'], '|', inside, '| holds this film' if vid in inside else '')
for k, ok in checks.items():
    print('OK  ' if ok else 'BAD ', k)

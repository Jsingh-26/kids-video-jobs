#!/usr/bin/env python3
"""Put our own cover (thumbnail) on one Glow Films Short, or a wide one on a long film, already on YouTube. Runs in GitHub Actions
(youtube-dates.yml, its cover field).

  python3 tools/youtube_cover.py

It changes one thing only: the picture. The only write it can send is thumbnails.set for the one video id, so
title, description, tags, visibility, date and playlists are never sent. They are read before and after, and
the run turns red if any of them differs. It can't delete, upload or publish a video.

Env: COVER          VIDEO_ID | title part | uploads/covers/NAME.jpg
                    The id must stand in exactly one uploads/*.result.json (so: a video this repo uploaded),
                    the title part (5 characters or more) is a second check, the cover is upright 9:16 for a Short and wide 16:9 for
                    a long film (over 3 minutes), 2 MB at most.
     REALLY_CHANGE  "true" sets the cover; anything else is a dry run that prints the plan.
     YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  the Upload button's Glow Films key.
"""
import glob
import hashlib
import json
import os
import re
import struct
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube_upload as yt   # sign-in, channel check, playlist look-up, thumbnail step, log masking

FOLDER = 'uploads/covers/'
SNIPPET = ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage', 'publishedAt')
WAITS = (3, 10, 20)


def jpeg_size(data):
    """(width, height) from the JPEG's own frame header, or None."""
    if data[:2] != b'\xff\xd8':
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        kind, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', data[i + 5:i + 9])
            return w, h
        i += 2 + length
    return None


def check_cover(rel):
    if not re.fullmatch(re.escape(FOLDER) + r'[a-z0-9-]+\.jpg', rel):
        return None, f'the cover must be a .jpg in {FOLDER}, small letters, numbers and - only'
    path = os.path.join(yt.ROOT, rel)
    if not os.path.isfile(path):
        return None, f'{rel} is not in the repo'
    with open(path, 'rb') as f:
        data = f.read()
    size = jpeg_size(data)
    upright = size and abs(size[0] / size[1] - 9 / 16) < .01 and size[0] >= 720
    wide = size and abs(size[0] / size[1] - 16 / 9) < .01 and size[0] >= 1280
    if not upright and not wide:
        return None, f'the cover must be a JPEG, upright 9:16 (720 wide or more) or wide 16:9 (1280 or more), this one is {size}'
    if len(data) > 2_000_000:
        return None, 'the cover is over 2 MB'
    return {'size': size, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}, None


def our_entry(vid):
    """(entry name, its playlist name) for a video this repo uploaded, else a reason to stop."""
    hits = []
    for p in glob.glob(os.path.join(yt.ROOT, 'uploads', '*.result.json')):
        with open(p) as f:
            if json.load(f).get('video_id') == vid:
                hits.append(p[:-len('.result.json')])
    if len(hits) != 1:
        return None, None, f'{len(hits)} entries in uploads/ have this video id'
    with open(hits[0] + '.yml') as f:
        return os.path.basename(hits[0]), str((yaml.safe_load(f) or {}).get('playlist_name') or ''), None


def seconds(iso):
    m = re.fullmatch(r'P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso)
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def read(token, vid, playlist):
    r = yt.call('GET', f'{yt.API}/videos', token, params={'part': 'snippet,status,contentDetails', 'id': vid})
    items = r.json().get('items') or []
    if not items:
        return None
    v = items[0]
    return {'channel': v['snippet'].get('channelId'), 'seconds': seconds(v['contentDetails']['duration']), 'snippet': {k: v['snippet'].get(k) for k in SNIPPET},
            'status': v['status'], 'in playlist': yt.in_playlist(token, vid, playlist) if playlist else None,
            'thumbnails': v['snippet'].get('thumbnails') or {}}


def differences(a, b):
    if not b:
        return ['the video could not be read back']
    out = [f'{k} changed' for k in SNIPPET if a['snippet'][k] != b['snippet'][k]]
    out += [f'{k} is {b["status"].get(k)}, was {a["status"].get(k)}'
            for k in sorted(set(a['status']) | set(b['status'])) if a['status'].get(k) != b['status'].get(k)]
    if a['in playlist'] != b['in playlist']:
        out.append(f'in playlist is {b["in playlist"]}, was {a["in playlist"]}')
    return out


DESC = ''


def facts(v):
    global DESC   # a dry run prints it, to read a scheduled video's text back
    DESC = text = v['snippet']['description'] or ''
    return json.dumps({'title': v['snippet']['title'], 'description': f'{len(text)} characters, sha256 '
                       + hashlib.sha256(text.encode()).hexdigest()[:12], 'status': v['status'],
                       'in playlist': v['in playlist'],
                       'thumbnails': {k: [t.get('url'), t.get('width'), t.get('height')]
                                      for k, t in v['thumbnails'].items()}}, ensure_ascii=False)


def main():
    really = os.environ.get('REALLY_CHANGE', '').strip().lower() == 'true'
    parts = [p.strip() for p in os.environ.get('COVER', '').split('|')]
    if len(parts) < 3:
        yt.die('Nothing changed. The cover field needs VIDEO_ID | title part | uploads/covers/NAME.jpg.')
    vid, part, rel = parts[0], ' | '.join(parts[1:-1]), parts[-1]      # a title may hold | itself
    bad = []
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
        bad.append('the video id is not 11 characters')
    if len(part) < 5:
        bad.append('give at least 5 characters of the title')
    cover, why = check_cover(rel)
    if why:
        bad.append(why)
    name, playlist_name, why = our_entry(vid) if not bad else (None, None, None)
    if why:
        bad.append(why)
    if bad:
        yt.die('Nothing changed. ' + '; '.join(bad) + '.')
    try:
        token, _ = yt.access_token()
        yt.check_channel(token)                    # stops unless the key is Glow Films' own
        playlist = yt.find_playlist(token, playlist_name) if playlist_name else None
        before = read(token, vid, playlist)
    except yt.ApiError as e:
        yt.die('Nothing changed. ' + e.plain())
    if not before or before['channel'] != yt.GLOW_FILMS:
        yt.die('Nothing changed. That video is not on the Glow Films channel.')
    if part.casefold() not in before['snippet']['title'].casefold():
        yt.die(f'Nothing changed. The title is "{before["snippet"]["title"]}", not "{part}".')
    if (before['seconds'] > 180) != (cover['size'][0] > cover['size'][1]):
        yt.die(f'Nothing changed. The video runs {before["seconds"]} s, and the cover is '
               f'{cover["size"][0]}x{cover["size"][1]}: a Short takes an upright one, a long film a wide one.')
    plan = f'{vid} "{before["snippet"]["title"]}" ({name}): cover {rel}, {cover["size"][0]}x{cover["size"][1]}, ' \
           f'{cover["bytes"]} bytes, sha256 {cover["sha256"]}'
    print(plan)
    print('before: ' + facts(before))
    yt.summary(('### Setting a cover\n' if really else '### Dry run: nothing is changed\n') + plan)
    if not really:
        print('Description as YouTube shows it: ' + json.dumps(DESC, ensure_ascii=False))
        print('Dry run: everything checks out. Nothing was changed.')
        return
    try:
        yt.set_thumbnail(token, vid, rel)
        for wait in WAITS:
            time.sleep(wait)
            after = read(token, vid, playlist)
            diff = differences(before, after)
            if not diff:
                break
    except yt.ApiError as e:
        yt.die('Stopped: ' + e.plain())
    if after:
        print('after:  ' + facts(after))
    if diff:
        yt.die('The cover was sent, but this reads back differently: ' + '; '.join(diff) + '.')
    line = 'YouTube took the cover; title, description, visibility, settings and playlist read back as before.'
    print(line)
    yt.summary(line)


if __name__ == '__main__':
    main()

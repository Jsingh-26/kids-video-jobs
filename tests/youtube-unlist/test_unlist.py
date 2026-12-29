#!/usr/bin/env python3
"""Offline test of tools/youtube_unlist.py: Google and YouTube are faked, no network, no key."""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import youtube_unlist as u

tmp = tempfile.mkdtemp()
os.makedirs(tmp + '/uploads')
for n, vid in enumerate(u.VIDEOS):
    json.dump({'video_id': vid, 'uploaded_at': '2026-12-15T00:00:00+00:00'}, open(f'{tmp}/uploads/v{n}.result.json', 'w'))
    open(f'{tmp}/uploads/v{n}.yml', 'w').write('title: x\n')
u.yt.ROOT = tmp
u.d.READ_WAITS = (0, 0)
os.environ.pop('GITHUB_STEP_SUMMARY', None)


def video(vid, title=None, channel=u.CHANNEL, **status):
    s = {'uploadStatus': 'processed', 'privacyStatus': 'public', 'license': 'youtube', 'embeddable': True,
         'publicStatsViewable': True, 'madeForKids': False, 'selfDeclaredMadeForKids': False}
    s.update(status)
    return {'id': vid, 'snippet': {'channelId': channel, 'title': title or u.VIDEOS[vid] + ' #shorts',
                                   'description': 'text', 'tags': ['t']}, 'status': s}


class R:
    status_code, text = 200, ''

    def __init__(self, body):
        self.body = body

    def json(self):
        return copy.deepcopy(self.body)


def run(videos, really=True, channel=u.CHANNEL, scope='https://www.googleapis.com/auth/youtube.force-ssl', spoil=None):
    store, puts = {v['id']: copy.deepcopy(v) for v in videos}, []

    def post(url, data=None, **k):
        assert 'oauth2' in url and data['refresh_token'] == 'PRIVATE-YT_AIWA_REFRESH_TOKEN'
        return R({'access_token': 'SECRET-TOKEN', 'scope': scope})

    def request(method, url, params=None, json=None, **k):
        if method == 'GET' and url.endswith('/channels'):
            return R({'items': [{'id': channel, 'snippet': {'title': 'x'}, 'contentDetails': {
                'relatedPlaylists': {'uploads': 'U'}}}]})
        if method == 'GET' and url.endswith('/videos'):
            return R({'items': [store[i] for i in params['id'].split(',') if i in store]})
        assert (method, url, params) == ('PUT', u.yt.API + '/videos', {'part': 'status'}), (method, url, params)
        puts.append(json)
        s = {'uploadStatus': 'processed', 'license': 'x', 'embeddable': False, 'publicStatsViewable': False,
             'madeForKids': json['status'].get('selfDeclaredMadeForKids', False)}
        s.update({k: v for k, v in json['status'].items() if k != 'containsSyntheticMedia'})
        store[json['id']]['status'] = s
        if spoil:
            spoil(store[json['id']])
        return R({'status': json['status']})

    u.yt.requests.post, u.yt.requests.request = post, request
    for n in ('YT_AIWA_CLIENT_ID', 'YT_AIWA_CLIENT_SECRET', 'YT_AIWA_REFRESH_TOKEN'):
        os.environ[n] = 'PRIVATE-' + n
    os.environ['REALLY_CHANGE'] = str(really).lower()
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            u.main()
        except SystemExit as e:
            code = e.code
    text = out.getvalue()
    assert 'PRIVATE-' not in text and text.replace('::add-mask::SECRET-TOKEN', '').count('SECRET-TOKEN') == 0
    return code, text, puts, store


ids = list(u.VIDEOS)
good = [video(i) for i in ids]
code, text, puts, store = run(good, really=False)
assert not code and not puts and '3 would change' in text, text
code, text, puts, store = run(good)
assert not code and [p['id'] for p in puts] == ids, text
assert puts[0]['status'] == {'license': 'youtube', 'embeddable': True, 'publicStatsViewable': True,
                             'selfDeclaredMadeForKids': False, 'privacyStatus': 'unlisted',
                             'containsSyntheticMedia': False}, puts[0]
assert all(v['status']['privacyStatus'] == 'unlisted' for v in store.values())
code, text, puts, _ = run([video(ids[0], privacyStatus='unlisted')] + good[1:])      # a second run skips it
assert not code and [p['id'] for p in puts] == ids[1:], text
code, text, puts, _ = run([video(ids[0], containsSyntheticMedia=True)] + good[1:])   # YouTube's answer is kept
assert puts[0]['status']['containsSyntheticMedia'] is True


def stops(why, videos, **k):
    code, text, puts, _ = run(videos, **k)
    assert code and not puts and why in text, (why, code, puts, text)


stops('no such video', good[:2])
stops('the title is', [video(ids[0], 'Another film')] + good[1:])
stops('not on the', [video(ids[0], channel=u.yt.GLOW_FILMS)] + good[1:])
stops('it is private', [video(ids[0], privacyStatus='private')] + good[1:])
stops('publish date', [video(ids[0], publishAt='2099-01-01T00:00:00Z')] + good[1:])
stops('can\'t edit', good, scope='https://www.googleapis.com/auth/youtube.upload')
stops('Nothing uploaded', good, channel=u.yt.GLOW_FILMS)
code, text, puts, _ = run(good, spoil=lambda v: v['status'].update(embeddable=False))
assert code and len(puts) == 1 and 'embeddable is False' in text and ids[2] in text, text
for vid, status in (('AAAAAAAAAAA', puts[0]['status']), (ids[0], {**puts[0]['status'], 'privacyStatus': 'public'})):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            u.send('t', vid, status)
        raise AssertionError('sent')
    except SystemExit:
        pass
print('All unlist-tool checks pass.')

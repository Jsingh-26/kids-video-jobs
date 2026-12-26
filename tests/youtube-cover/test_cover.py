#!/usr/bin/env python3
"""Offline test of tools/youtube_cover.py: Google and YouTube are faked, no network, no key."""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import youtube_cover as c

A = 'AAAAAAAAAAA'
tmp = tempfile.mkdtemp()
os.makedirs(tmp + '/uploads/covers')
json.dump({'video_id': A}, open(tmp + '/uploads/a.result.json', 'w'))
open(tmp + '/uploads/a.yml', 'w').write('playlist_name: P\n')


def jpg(name, w, h, pad=0):
    open(f'{tmp}/uploads/covers/{name}', 'wb').write(
        b'\xff\xd8\xff\xe0\x00\x04ab\xff\xc0\x00\x11\x08' + h.to_bytes(2, 'big') + w.to_bytes(2, 'big') + bytes(20 + pad))


jpg('good.jpg', 1080, 1920), jpg('wide.jpg', 1920, 1080), jpg('big.jpg', 1080, 1920, 2_100_000)
c.yt.ROOT = tmp
c.WAITS = (0, 0)
os.environ.pop('GITHUB_STEP_SUMMARY', None)
VIDEO = {'id': A, 'snippet': {'channelId': c.yt.GLOW_FILMS, 'title': 'The Fist', 'description': 'text', 'tags': ['t']},
         'contentDetails': {'duration': 'PT52S'},
         'status': {'privacyStatus': 'public', 'license': 'youtube', 'madeForKids': False}}


class R:
    status_code, text = 200, ''

    def __init__(self, body):
        self.body = body

    def json(self):
        return copy.deepcopy(self.body)


def run(vid=A, part='the fist', cover='uploads/covers/good.jpg', really=True, channel=c.yt.GLOW_FILMS, spoil=None):
    store, writes = copy.deepcopy(VIDEO), []

    def request(method, url, params=None, data=None, headers=None, **k):
        if method == 'GET' and url.endswith('/channels'):
            return R({'items': [{'id': channel, 'snippet': {'title': 'x'}, 'contentDetails': {
                'relatedPlaylists': {'uploads': 'U'}}}]})
        if method == 'GET' and url.endswith('/playlists'):
            return R({'items': [{'id': 'PL', 'snippet': {'title': 'P', 'channelId': c.yt.GLOW_FILMS}}]})
        if method == 'GET' and url.endswith('/playlistItems'):
            return R({'items': [{}]})
        if method == 'GET' and url.endswith('/videos'):
            return R({'items': [store]})
        assert (method, url) == ('POST', c.yt.UPLOAD_API + '/thumbnails/set'), (method, url)
        assert params == {'videoId': A, 'uploadType': 'media'} and headers['Content-Type'] == 'image/jpeg'
        writes.append(data)
        if spoil:
            spoil(store)
        return R({})

    c.yt.requests.post = lambda url, **k: R({'access_token': 'SECRET-TOKEN',
                                             'scope': 'https://www.googleapis.com/auth/youtube.force-ssl'})
    c.yt.requests.request = request
    for n in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN'):
        os.environ[n] = 'PRIVATE-' + n
    os.environ.update(COVER=f'{vid} | {part} | {cover}', REALLY_CHANGE=str(really).lower())
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            c.main()
        except SystemExit as e:
            code = e.code
    text = out.getvalue()
    assert 'PRIVATE-' not in text and 'SECRET-TOKEN' not in text.replace('::add-mask::SECRET-TOKEN', '')
    return code, text, writes


def stops(**k):
    code, text, writes = run(**k)
    assert code and not writes, (k, code, text)


code, text, writes = run(really=False)
assert not code and not writes, text
code, text, writes = run()
assert not code and len(writes) == 1 and writes[0] == open(tmp + '/uploads/covers/good.jpg', 'rb').read(), text
stops(vid='BBBBBBBBBBB'), stops(vid='short'), stops(part='other film'), stops(part='fis')
stops(cover='uploads/covers/wide.jpg'), stops(cover='uploads/covers/big.jpg'), stops(cover='uploads/covers/none.jpg')
stops(cover='uploads/covers/../a.yml'), stops(cover='/etc/passwd'), stops(channel='UCother')
VIDEO['contentDetails']['duration'] = 'PT9M41S'      # a long film: the wide one goes, the upright one doesn't
stops()
code, text, writes = run(cover='uploads/covers/wide.jpg')
assert not code and len(writes) == 1, text
VIDEO['contentDetails']['duration'] = 'PT52S'
code, text, writes = run(spoil=lambda v: v['snippet'].update(title='Changed'))
assert code and 'title changed' in str(code) + text, (code, text)
code, text, writes = run(spoil=lambda v: v['status'].update(privacyStatus='private'))
assert code and 'privacyStatus' in str(code) + text, (code, text)
print('ok')

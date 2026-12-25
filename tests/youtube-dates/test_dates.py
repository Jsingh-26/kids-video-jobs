#!/usr/bin/env python3
"""Offline test of tools/youtube_dates.py: Google and YouTube are faked, no network, no key.

  python3 tests/youtube-dates/test_dates.py
"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import youtube_dates as d

GLOW = d.yt.GLOW_FILMS
A, B, C = 'AAAAAAAAAAA', 'BBBBBBBBBBB', 'CCCCCCCCCCC'
OLD, NEW = '2099-01-08 18:30', '2099-02-28 18:30'
tmp = tempfile.mkdtemp()
os.makedirs(tmp + '/uploads')


def entry(name, vid, sent=None, said=None, uploaded='2026-12-10T00:00:00+00:00'):
    r = {'video_id': vid, 'uploaded_at': uploaded}
    if sent is not None:
        r['altered_or_synthetic'] = sent
    json.dump(r, open(f'{tmp}/uploads/{name}.result.json', 'w'))
    open(f'{tmp}/uploads/{name}.yml', 'w').write('title: x\n' + (
        '' if said is None else f'contains_synthetic_media: {str(said).lower()}\n'))


entry('a', A)
entry('b', B, sent=True, said=True)
entry('early', C, uploaded='2026-11-30T04:00:00+00:00')
d.yt.ROOT = tmp
d.READ_WAITS = (0, 0)
os.environ.pop('GITHUB_STEP_SUMMARY', None)


def video(vid, title, at='2099-01-08T13:00:00Z', **status):
    s = {'uploadStatus': 'processed', 'privacyStatus': 'private', 'license': 'creativeCommon', 'embeddable': True,
         'publicStatsViewable': True, 'madeForKids': False, 'selfDeclaredMadeForKids': False}
    if at:
        s['publishAt'] = at
    s.update(status)
    return {'id': vid, 'snippet': {'channelId': GLOW, 'title': title, 'description': 'text', 'tags': ['t']}, 'status': s}


class R:
    status_code, text = 200, ''

    def __init__(self, body):
        self.body = body

    def json(self):
        return copy.deepcopy(self.body)


def run(changes, videos, really=True, channel=GLOW, scope='https://www.googleapis.com/auth/youtube.force-ssl', spoil=None):
    """Return (exit code, output, writes sent, videos afterwards)."""
    store, puts = {v['id']: copy.deepcopy(v) for v in videos}, []

    def post(url, **k):
        assert 'oauth2' in url
        return R({'access_token': 'SECRET-TOKEN', 'scope': scope})

    def request(method, url, params=None, json=None, **k):
        if method == 'GET' and url.endswith('/channels'):
            return R({'items': [{'id': channel, 'snippet': {'title': 'x'}, 'contentDetails': {
                'relatedPlaylists': {'uploads': 'U'}}}]})
        if method == 'GET' and url.endswith('/videos'):
            return R({'items': [store[i] for i in params['id'].split(',') if i in store]})
        assert (method, url, params) == ('PUT', d.yt.API + '/videos', {'part': 'status'}), (method, url, params)
        puts.append(json)
        # like YouTube: what is left out goes back to its default
        s = {'uploadStatus': 'processed', 'privacyStatus': 'private', 'license': 'youtube', 'embeddable': False,
             'publicStatsViewable': False, 'madeForKids': json['status'].get('selfDeclaredMadeForKids', False)}
        s.update({k: v for k, v in json['status'].items() if k != 'containsSyntheticMedia'})
        store[json['id']]['status'] = s
        if spoil:
            spoil(store[json['id']])
        return R({'status': json['status']})

    d.yt.requests.post, d.yt.requests.request = post, request
    for n in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN'):
        os.environ[n] = 'PRIVATE-' + n
    os.environ.update(CHANGES=changes, REALLY_CHANGE=str(really).lower())
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            d.main()
        except SystemExit as e:
            code = e.code
    text = out.getvalue()
    assert 'PRIVATE-' not in text and text.replace('::add-mask::SECRET-TOKEN', '').count('SECRET-TOKEN') == 0
    return code, text, puts, store


def stops(why, changes, videos, **k):
    code, text, puts, _ = run(changes, videos, **k)
    assert code and not puts and why in text, (why, code, puts, text)


a, b = video(A, 'Eat, My Coat! | Wisdom Tales'), video(B, 'The Town', embeddable=False)
move = f'{A} | eat, my coat | {OLD} | {NEW}'

code, text, puts, store = run(move, [a], really=False)
assert not code and not puts and store[A] == a, text
code, text, puts, store = run(move + f' ;; {B} | The Town | {OLD} | hold', [a, b])
assert not code, text
assert puts[0] == {'id': A, 'status': {'license': 'creativeCommon', 'embeddable': True, 'publicStatsViewable': True,
                                      'selfDeclaredMadeForKids': False, 'privacyStatus': 'private',
                                      'containsSyntheticMedia': False, 'publishAt': '2099-02-28T13:00:00Z'}}
assert 'publishAt' not in puts[1]['status'] and puts[1]['status']['containsSyntheticMedia'] is True
assert store[B]['status']['embeddable'] is False and 'publishAt' not in store[B]['status']
code, text, puts, store = run(f'{A} | Eat, My Coat! | Wisdom Tales | held | {NEW}', [video(A, a['snippet']['title'], None)])
assert not code and store[A]['status']['publishAt'] == '2099-02-28T13:00:00Z', text

stops('the title is', f'{A} | Other film | {OLD} | {NEW}', [a])
stops('you said', f'{A} | Eat, My | 2099-01-09 18:30 | {NEW}', [a])
stops('you said', f'{A} | Eat, My | held | {NEW}', [a])
stops('it is public', move, [video(A, 'Eat, My Coat!', None, privacyStatus='public')])
stops('it is unlisted', move, [video(A, 'Eat, My Coat!', None, privacyStatus='unlisted')])
stops('in the past', f'{A} | Eat, My | {OLD} | 2020-01-01 10:00', [a])
soon = (d.now() + d.datetime.timedelta(minutes=10)).replace(second=0, microsecond=0)
stops('within 30 minutes', f'{A} | Eat, My | {soon.astimezone(d.IST):%Y-%m-%d %H:%M} | hold',
      [video(A, 'Eat, My Coat!', soon.strftime('%Y-%m-%dT%H:%M:%SZ'))])
stops('is not a date', f'{A} | Eat, My | {OLD} | now', [a])
stops('is not a date', f'{A} | Eat, My | {OLD} | public', [a])
stops('listed twice', move + '\n' + move, [a])
stops('No changes', ' ', [a])
stops('no such video', move, [])
stops('Nothing uploaded', move, [a], channel='UCsomeoneelse')
stops('can\'t edit', move, [a], scope='https://www.googleapis.com/auth/youtube.upload')
other = copy.deepcopy(a); other['snippet']['channelId'] = 'UCsomeoneelse'
stops('not on the Glow Films', move, [other])
stops('doesn\'t say which AI', f'{C} | Early film | {OLD} | hold', [video(C, 'Early film')])
stops('0 entries', f'DDDDDDDDDDD | Early film | {OLD} | hold', [video('DDDDDDDDDDD', 'Early film')])
no_stats = copy.deepcopy(a); del no_stats['status']['publicStatsViewable']
stops('publicStatsViewable', move, [no_stats])
# one bad line stops the good one too
stops('no such video', move + f' ;; {B} | The Town | {OLD} | hold', [a])

# a setting that comes back different, or a hold that doesn't take, is a red run and stops the rest
for spoil, why in ((lambda v: v['status'].update(embeddable=False), 'embeddable is False, was True'),
                   (lambda v: v['snippet'].update(title='New'), 'title changed'),
                   (lambda v: v['status'].update(publishAt='2099-01-08T13:00:00Z'), 'date is')):
    code, text, puts, _ = run(f'{A} | Eat, My | {OLD} | hold ;; {B} | The Town | {OLD} | hold', [a, b], spoil=spoil)
    assert code and len(puts) == 1 and why in text and f'Not touched: {B}' in text, text

try:
    with contextlib.redirect_stdout(io.StringIO()):
        d.send_status('t', A, {'privacyStatus': 'public'})
    raise AssertionError('a public status was sent')
except SystemExit:
    pass
print('All date-tool checks pass.')

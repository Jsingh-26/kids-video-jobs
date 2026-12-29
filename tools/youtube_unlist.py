#!/usr/bin/env python3
"""Make the listed AI Workflows Academy videos Unlisted. Runs inside GitHub Actions (youtube-dates.yml, job "unlist").

  python3 tools/youtube_unlist.py

It changes one thing only: Public to Unlisted, on the videos written in VIDEOS below and no others. A video stays
on YouTube and its link keeps working; it only leaves the channel page and search. There is no way in here to
delete, upload or publish: the only write is videos.update with part=status, always as Unlisted (send), so title,
description and tags are never sent. Undo: set the video to Public in YouTube Studio.

Env: REALLY_CHANGE "true" changes YouTube; anything else is a dry run. YT_AIWA_* = that channel's own key.

All videos are checked first; one that isn't as expected and nothing at all is changed. YouTube resets the status
fields an update leaves out, so they are read first and sent back (youtube_dates.KEEP). Afterwards each video is
read back and compared.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube_dates as d        # reading, the kept fields and the AI answer; its own write is not used
yt = d.yt

CHANNEL = yt.AI_WORKFLOWS_ACADEMY
# video id: part of its title. His word, Dec 29, 2026: take the old videos off the channel page.
VIDEOS = {
    '4gsQTsQ-cEw': 'One Click PowerPoint Deck with Claude',
    'mg9BHFtzdzk': 'This PowerPoint deck builds itself every week',
    'vpW5EvQIEtE': 'Change a PowerPoint deck with one sentence',
}


def check(vid, title, video):
    """(problems, already unlisted, the AI answer to send back, where it comes from)"""
    if not video:
        return ['YouTube shows no such video to this key'], False, None, ''
    sn, st, bad = video['snippet'], video['status'], []
    if sn.get('channelId') != CHANNEL:
        return [f'the video is not on the {yt.CHANNELS[CHANNEL]["name"]} channel'], False, None, ''
    if title.casefold() not in sn['title'].casefold():
        bad.append(f'the title is "{sn["title"]}", not "{title}"')
    privacy = st.get('privacyStatus')
    if privacy not in ('public', 'unlisted'):
        bad.append(f'it is {privacy}, not public')
    if st.get('publishAt'):
        bad.append('it has a publish date')
    if st.get('uploadStatus') != 'processed':
        bad.append(f'its upload status is {st.get("uploadStatus")}')
    missing = [k for k in d.KEEP if k not in st]
    if missing:
        bad.append('YouTube didn\'t return ' + ', '.join(missing) + ', so it can\'t be kept')
    ai, source = d.ai_answer(vid)
    seen = st.get('containsSyntheticMedia')
    if seen in (True, False):
        ai, source = seen, 'YouTube'                 # what YouTube has wins: it may have been changed in Studio
    if ai is None:
        bad.append(source)
    return bad, privacy == 'unlisted', ai, source


def send(token, vid, status):
    """The only write in this file. Always Unlisted, only for the listed videos."""
    if vid not in VIDEOS or status.get('privacyStatus') != 'unlisted' or \
            set(status) != set(d.KEEP) | {'privacyStatus', 'containsSyntheticMedia'}:
        yt.die(f'Refused to send: not a complete Unlisted status for a listed video. Nothing changed on {vid}.')
    return yt.call('PUT', f'{yt.API}/videos', token, params={'part': 'status'},
                   json={'id': vid, 'status': status}).json().get('status') or {}


def differences(before, after):
    if not after:
        return ['the video could not be read back']
    a, b, out = after['status'], before['status'], []
    if a.get('privacyStatus') != 'unlisted':
        out.append(f'visibility is {a.get("privacyStatus")}, not unlisted')
    for k in d.KEEP + ('madeForKids', 'publishAt'):
        if a.get(k) != b.get(k):
            out.append(f'{k} is {a.get(k)}, was {b.get(k)}')
    for k in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage'):
        if after['snippet'].get(k) != before['snippet'].get(k):
            out.append(f'{k} changed')
    return out


def main():
    really = os.environ.get('REALLY_CHANGE', '').strip().lower() == 'true'
    yt.CHANNEL_ID = CHANNEL                          # this channel's own key, and check_channel compares with it
    try:
        token, scopes = yt.access_token()
        if not set(scopes.split()) & {'https://www.googleapis.com/auth/youtube.force-ssl',
                                      'https://www.googleapis.com/auth/youtube'}:
            yt.die('Nothing changed. The YouTube key can\'t edit videos.')
        yt.check_channel(token)
        videos = d.read(token, list(VIDEOS))
    except yt.ApiError as e:
        yt.die('Nothing changed. ' + e.plain())
    rows, problems, todo = ['| Video | Now | New | AI answer sent back | |', '|---|---|---|---|---|'], [], []
    for vid, title in VIDEOS.items():
        v = videos.get(vid)
        bad, done, ai, source = check(vid, title, v)
        if bad:
            problems.append(f'{vid}: ' + '; '.join(bad) + '.')
        elif not done:
            todo.append((vid, ai))
        name = v['snippet']['title'] if v else title
        now = v['status'].get('privacyStatus') if v else 'not found'
        word = {True: 'Yes', False: 'No'}.get(ai, '?')
        rows.append(f'| {vid} {name.replace("|", "/")} | {now} | unlisted | {word} ({source}) | '
                    f'{"STOP" if bad else "already unlisted" if done else "ok"} |')
    table = '\n'.join(rows)
    print(table)
    yt.summary(('### Making videos unlisted\n' if really else '### Dry run: nothing is changed\n') + table)
    if problems:
        yt.die('Nothing changed on any video. ' + ' '.join(problems))
    if not really:
        for vid in VIDEOS:
            print(f'{vid} now: {d.facts(videos[vid])}')
        print(f'Dry run: every video checks out, {len(todo)} would change. Nothing was changed.')
        return
    for n, (vid, ai) in enumerate(todo):
        rest = ', '.join(x for x, _ in todo[n + 1:]) or 'none'
        before = videos[vid]
        print(f'{vid} before: {d.facts(before)}')
        diff = ['not read back']
        try:
            status = {k: before['status'][k] for k in d.KEEP}
            status.update(privacyStatus='unlisted', containsSyntheticMedia=ai)
            print(f'{vid} YouTube\'s answer: {json.dumps(send(token, vid, status))}')
            for wait in d.READ_WAITS:
                time.sleep(wait)
                after = d.read(token, [vid]).get(vid)
                diff = differences(before, after)
                if not diff:
                    print(f'{vid} after:  {d.facts(after)}')
                    break
        except Exception as e:                       # it may have gone through: say which video to look at
            why = e.plain() if isinstance(e, yt.ApiError) else type(e).__name__
            diff = [f'stopped by an error ({why}); look at this video before anything else']
        if diff:
            yt.die(f'{vid}: ' + '; '.join(diff) + f'. Not touched: {rest}.')
        line = f'{vid}: now unlisted; every other setting reads back as before.'
        print(line)
        yt.summary(line)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Move or hold scheduled Glow Films videos on YouTube. Runs inside GitHub Actions (youtube-dates.yml).

  python3 tools/youtube_dates.py

It changes one thing only: when a scheduled or held (Private) video goes public, or that it doesn't.
It has no way to delete, upload or publish a video now: the only write it can send is videos.update with
part=status, always as Private (guarded in send_status), so title, description and tags are never sent.

Env: CHANGES, one video a line (or separated by ;;):
       VIDEO_ID | title, or part of it | present date | new date
     A date is IST, "2027-01-08 18:30". "held" as present date = Private with no date now.
     "hold" as new date = make it Private with no date.
     REALLY_CHANGE  "true" changes YouTube; anything else is a dry run that prints the plan.
     YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  the Upload button's Glow Films key.

Every line is checked first; one bad line and nothing at all is changed. YouTube resets the status fields an
update leaves out (embedding, public stats, licence), so all of them are read first and sent back. It doesn't
return the "altered or synthetic content" answer, so that comes from the video's own entry in uploads/; with
no entry the video is refused, never guessed. After each change the video is read back and compared.
"""
import datetime
import glob
import json
import os
import re
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube_upload as yt   # sign-in, channel check, error texts and log masking; nothing else is used

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
UTC = datetime.timezone.utc
MAX = 25
SOON = datetime.timedelta(minutes=30)      # no new date nearer than this, and no change this close to going public
KEEP = ('license', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids')
# Since this commit time (bfddd35) every upload without an explicit answer was sent as No.
ANSWER_SENT_SINCE = datetime.datetime(2026, 11, 30, 8, 14, 42, tzinfo=UTC)
READ_WAITS = (2, 5, 10, 20)                # YouTube can take a moment to show a change


def now():
    return datetime.datetime.now(UTC)


def show(when):
    return when.astimezone(IST).strftime('%a %-d %b %Y, %-I:%M %p IST') if when else 'held (Private, no date)'


def parse_date(text, none_word):
    """A date in IST, or None for the word that means no date."""
    text = ' '.join(text.split())
    if text.lower() == none_word:
        return None
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}', text):
        raise ValueError(f'"{text}" is not a date like 2027-01-08 18:30 (IST) or the word {none_word}')
    return datetime.datetime.strptime(text, '%Y-%m-%d %H:%M').replace(tzinfo=IST)


def parse_changes(text):
    items, problems = [], []
    for line in re.split(r'\n|;;', text):
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split('|')]
        if len(parts) < 4:
            problems.append(f'"{line}": needs VIDEO_ID | title | present date | new date.')
            continue
        vid, title = parts[0], ' | '.join(parts[1:-2])          # a title may hold | itself
        try:
            if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
                raise ValueError('the video id is not 11 characters')
            if len(title) < 5:
                raise ValueError('give at least 5 characters of the title')
            old, new = parse_date(parts[-2], 'held'), parse_date(parts[-1], 'hold')
            if old == new:
                raise ValueError('the present and the new date are the same')
            if new and new < now() + SOON:
                raise ValueError(f'the new date {show(new)} is in the past or under 30 minutes away')
        except ValueError as e:
            problems.append(f'{vid}: {e}.')
            continue
        items.append({'id': vid, 'title': title, 'old': old, 'new': new})
    ids = [i['id'] for i in items]
    problems += [f'{v}: listed twice.' for v in sorted({v for v in ids if ids.count(v) > 1})]
    if not items and not problems:
        problems.append('No changes given.')
    if len(items) > MAX:
        problems.append(f'{len(items)} videos in one run; {MAX} at most.')
    return items, problems


def ai_answer(vid):
    """(True/False, where it comes from) for the altered-content question, or (None, why not)."""
    hits = []
    for p in glob.glob(os.path.join(yt.ROOT, 'uploads', '*.result.json')):
        with open(p) as f:
            r = json.load(f)
        if r.get('video_id') == vid:
            hits.append((p, r))
    if len(hits) != 1:
        return None, f'{len(hits)} entries in uploads/ have this video id, so its AI answer is not known'
    path, r = hits[0]
    name = os.path.basename(path)[:-len('.result.json')]
    details = path[:-len('.result.json')] + '.yml'
    meta = {}
    if os.path.isfile(details):
        with open(details) as f:
            meta = yaml.safe_load(f) or {}
    said, sent = meta.get('contains_synthetic_media'), r.get('altered_or_synthetic')
    if said not in (True, False, None) or sent not in (True, False, None):
        return None, f'the AI answer in uploads/{name} is not a plain true or false'
    if said is not None and sent is not None and said != sent:
        return None, f'uploads/{name}.yml and its result file give different AI answers'
    if sent is not None:
        return sent, f'uploads/{name}.result.json'
    if said is not None:
        return said, f'uploads/{name}.yml'
    try:
        uploaded = datetime.datetime.fromisoformat(r['uploaded_at'])
        if meta and uploaded >= ANSWER_SENT_SINCE:
            return False, f'uploads/{name}: no line, so the upload sent No'
    except (KeyError, TypeError, ValueError):
        pass
    return None, f'uploads/{name} doesn\'t say which AI answer was sent'


def read(token, ids):
    r = yt.call('GET', f'{yt.API}/videos', token, params={'part': 'snippet,status', 'id': ','.join(ids),
                                                          'maxResults': 50})
    return {v['id']: v for v in r.json().get('items') or []}


def date_of(status):
    p = status.get('publishAt')
    return datetime.datetime.fromisoformat(p.replace('Z', '+00:00')) if p else None


def check(item, video):
    """Why this video must not be changed; empty when it can be. Fills item['ai'], item['ai_from']."""
    if not video:
        return ['YouTube shows no such video to this key']
    sn, st, bad = video['snippet'], video['status'], []
    if sn.get('channelId') != yt.GLOW_FILMS:
        return ['the video is not on the Glow Films channel']
    if item['title'].casefold() not in sn['title'].casefold():
        bad.append(f'the title is "{sn["title"]}", not "{item["title"]}"')
    if st.get('privacyStatus') != 'private':
        return bad + [f'it is {st.get("privacyStatus")}, not Private or scheduled']
    at = date_of(st)
    if at != item['old']:
        bad.append(f'YouTube has it as {show(at)}, you said {show(item["old"])}')
    if at and at < now() + SOON:
        bad.append('it goes public within 30 minutes, too close to change here')
    if st.get('uploadStatus') != 'processed':
        bad.append(f'its upload status is {st.get("uploadStatus")}')
    missing = [k for k in KEEP if k not in st]
    if missing:
        bad.append('YouTube didn\'t return ' + ', '.join(missing) + ', so it can\'t be kept')
    item['ai'], item['ai_from'] = ai_answer(item['id'])
    if item['ai'] is None:
        bad.append(item['ai_from'])
    elif st.get('containsSyntheticMedia') not in (None, item['ai']):
        bad.append(f'YouTube has the AI answer as {st["containsSyntheticMedia"]}, our entry as {item["ai"]}')
    return bad


def send_status(token, vid, status):
    """The only write in this file. Always Private; a date, when there is one, is in the future."""
    allowed = set(KEEP) | {'privacyStatus', 'containsSyntheticMedia', 'publishAt'}
    if status.get('privacyStatus') != 'private' or set(status) - {'publishAt'} != allowed - {'publishAt'}:
        yt.die('Refused to send: the change is not a complete Private status. Nothing changed on ' + vid + '.')
    if 'publishAt' in status and date_of(status) < now() + SOON / 2:
        yt.die(f'Refused to send: the new date is too near. Nothing changed on {vid}.')
    return yt.call('PUT', f'{yt.API}/videos', token, params={'part': 'status'},
                   json={'id': vid, 'status': status}).json().get('status') or {}


def differences(item, before, after):
    """What differs from what was meant, apart from the date or hold itself."""
    if not after:
        return ['the video could not be read back']
    a, b, out = after['status'], before['status'], []
    if a.get('privacyStatus') != 'private':
        out.append(f'visibility is {a.get("privacyStatus")}, not private')
    if date_of(a) != item['new']:
        out.append(f'date is {show(date_of(a))}, not {show(item["new"])}')
    for k in KEEP + ('madeForKids',):
        if a.get(k) != b.get(k):
            out.append(f'{k} is {a.get(k)}, was {b.get(k)}')
    if a.get('containsSyntheticMedia') not in (None, item['ai']):
        out.append(f'AI answer is {a["containsSyntheticMedia"]}, meant {item["ai"]}')
    for k in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage'):
        if after['snippet'].get(k) != before['snippet'].get(k):
            out.append(f'{k} changed')
    return out


def facts(video):
    s = video['status']
    return json.dumps({'title': video['snippet']['title'], 'privacyStatus': s.get('privacyStatus'),
                       'publishAt': s.get('publishAt'), **{k: s.get(k) for k in KEEP + ('madeForKids',)},
                       'containsSyntheticMedia': s.get('containsSyntheticMedia', 'not returned')},
                      ensure_ascii=False)


def change(token, item, before):
    status = {k: before['status'][k] for k in KEEP}
    status.update(privacyStatus='private', containsSyntheticMedia=item['ai'])
    if item['new']:
        status['publishAt'] = item['new'].astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    print(f'{item["id"]} before: {facts(before)}')
    echo = send_status(token, item['id'], status)
    print(f'{item["id"]} YouTube\'s answer to the change: {json.dumps(echo)}')
    after, diff = None, ['not read back']
    for wait in READ_WAITS:
        time.sleep(wait)
        after = read(token, [item['id']]).get(item['id'])
        diff = differences(item, before, after)
        if not diff:
            break
    if echo.get('containsSyntheticMedia') not in (None, item['ai']):
        diff.append(f'YouTube answered with AI answer {echo["containsSyntheticMedia"]}, meant {item["ai"]}')
    if after:
        print(f'{item["id"]} after:  {facts(after)}')
    return diff


def main():
    really = os.environ.get('REALLY_CHANGE', '').strip().lower() == 'true'
    items, problems = parse_changes(os.environ.get('CHANGES', ''))
    if problems:
        yt.die('Nothing changed. ' + ' '.join(problems))
    try:
        token, scopes = yt.access_token()          # Glow Films' key; yt.CHANNEL_ID is Glow Films unless set
        if not set(scopes.split()) & {'https://www.googleapis.com/auth/youtube.force-ssl',
                                      'https://www.googleapis.com/auth/youtube'}:
            yt.die('Nothing changed. The YouTube key can\'t edit videos.')
        yt.check_channel(token)                    # stops unless the key is Glow Films' own
        videos = read(token, [i['id'] for i in items])
    except yt.ApiError as e:
        yt.die('Nothing changed. ' + e.plain())
    rows = ['| Video | Now | New | AI answer | |', '|---|---|---|---|---|']
    for i in items:
        bad = check(i, videos.get(i['id']))
        if bad:
            problems.append(f'{i["id"]}: ' + '; '.join(bad) + '.')
        v = videos.get(i['id'])
        title = v['snippet']['title'] if v else i['title']
        st = v['status'] if v else {}
        on_yt = 'not found' if not v else show(date_of(st)) if st.get('privacyStatus') == 'private' else st.get('privacyStatus')
        ai = {True: 'Yes', False: 'No'}.get(i.get('ai'), '?')
        rows.append(f'| {i["id"]} {title.replace("|", "/")} | {on_yt} | {show(i["new"])} | {ai} '
                    f'({i.get("ai_from", "not looked up")}) | {"STOP" if bad else "ok"} |')
    table = '\n'.join(rows)
    print(table)
    yt.summary(('### Changing dates\n' if really else '### Dry run: nothing is changed\n') + table)
    if problems:
        yt.die('Nothing changed on any video. ' + ' '.join(problems))
    if not really:
        for i in items:
            print(f'{i["id"]} now: {facts(videos[i["id"]])}')
        print('Dry run: every line checks out. Nothing was changed.')
        return
    done = []
    for i in items:
        rest = [x['id'] for x in items if x not in done and x is not i]
        try:
            diff = change(token, i, videos[i['id']])
        except Exception as e:                     # a change may have gone through: say which video to look at
            why = e.plain() if isinstance(e, yt.ApiError) else f'{type(e).__name__}'
            diff = [f'stopped by an error ({why}); look at this video before anything else']
        if diff:
            yt.die(f'{i["id"]}: ' + '; '.join(diff) + '. Changed and right: ' +
                   (', '.join(x['id'] for x in done) or 'none') + '. Not touched: ' + (', '.join(rest) or 'none') + '.')
        done.append(i)
        line = f'{i["id"]}: now {show(i["new"])}; every other setting reads back as before.'
        print(line)
        yt.summary(line)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Upload one approved video to YouTube (Glow Films, Myths in Ink or AI Workflows Academy). Runs inside GitHub Actions.

  python3 tools/youtube_upload.py fetch    get the video onto the runner -> out/final.mp4
  python3 tools/youtube_upload.py send     check everything, then upload (unless CHECK_ONLY)
  python3 tools/youtube_upload.py keys     check each channel's key reports its own channel; uploads nothing

Env: VIDEO (the name of uploads/<VIDEO>.yml), CHECK_ONLY ("true"/"false"),
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (send only; Glow Films),
YT_MYTHS_CLIENT_ID, YT_MYTHS_CLIENT_SECRET, YT_MYTHS_REFRESH_TOKEN (send only; Myths in Ink),
YT_AIWA_CLIENT_ID, YT_AIWA_CLIENT_SECRET, YT_AIWA_REFRESH_TOKEN (send only; AI Workflows Academy),
KAGGLE_USERNAME + KAGGLE_KEY or KAGGLE_API_TOKEN (fetch, when the video comes from Kaggle).

The video is drawn on this runner (video.render, a script in the repo; 2D films), or comes from Kaggle
notebook output (video.kaggle_kernels; 3D films), either optionally finished by a build script in the
repo (video.build), or from a branch of this repo (video.repo_branch + video.repo_path), as
for films finished outside Kaggle. Either way it is fetched on the runner. Thumbnail and caption
paths are looked up in the repo first, then in that branch.
After a successful upload, uploads/<VIDEO>.result.json holds the video id; while that file exists
the video can't be uploaded again.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

import requests
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
SRC = os.path.join(WORK, 'src')          # files of video.repo_branch, when the video comes from a branch
OUT = os.path.join(ROOT, 'out', 'final.mp4')
API = 'https://www.googleapis.com/youtube/v3'
UPLOAD_API = 'https://www.googleapis.com/upload/youtube/v3'
# Every channel the button may upload to, each with its own key (repository secrets). A film goes to the
# channel named by channel_id in uploads/<name>.yml (the line is required; a file without it stops), uses
# only that channel's key, and stops unless the key reports that same channel id. A key never serves two
# channels. AI Workflows Academy (tutorials) is fenced off twice more: its files must be named aiwa-<name>.yml
# and an aiwa- file must name its channel, so one wrong line can never send a tutorial to a story channel
# (or a story to the tutorial channel); and its videos are never made for kids.
GLOW_FILMS = 'UCgCAOt1sETMx0ygwXScsYKw'
MYTHS_IN_INK = 'UCmFg7Fl_y1umOrv4Q94gjEA'
AI_WORKFLOWS_ACADEMY = 'UCmX3JNyhsnruBFRfSEl28gA'
CHANNELS = {
    GLOW_FILMS: {'name': 'Glow Films', 'slug': 'glow-films',
                 'env': ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')},
    MYTHS_IN_INK: {'name': 'Myths in Ink', 'slug': 'myths-in-ink',
                   'env': ('YT_MYTHS_CLIENT_ID', 'YT_MYTHS_CLIENT_SECRET', 'YT_MYTHS_REFRESH_TOKEN')},
    AI_WORKFLOWS_ACADEMY: {'name': 'AI Workflows Academy', 'slug': 'ai-workflows-academy', 'prefix': 'aiwa-',
                           'env': ('YT_AIWA_CLIENT_ID', 'YT_AIWA_CLIENT_SECRET', 'YT_AIWA_REFRESH_TOKEN')},
}
STORY_PLAYLISTS = ('wisdom tales', 'jelly and beam', 'stories of kabir')   # Glow Films' playlists
CHANNEL_ID = GLOW_FILMS                          # the channel of the film being sent; send() sets it from the details
CHUNK = 8 * 1024 * 1024                          # multiple of 256 KiB, as resumable upload needs
SECRETS = tuple(n for c in CHANNELS.values() for n in c['env']) + ('KAGGLE_KEY', 'KAGGLE_API_TOKEN')
_masked = []
QUOTA = ('quotaExceeded', 'dailyLimitExceeded', 'uploadLimitExceeded')
QUOTA_EXIT = 75 + 1   # exit code 76: YouTube's daily limit is used up; the film stays queued, not a failure


# ---------- helpers ----------

def mask(text):
    text = str(text)
    for v in [os.environ.get(n) for n in SECRETS] + _masked:
        if v:
            text = text.replace(v, '***')
    return text


def secret_value(value):
    """Hide a value in every later log line (GitHub Actions masking)."""
    _masked.append(value)
    print('::add-mask::' + value)


def die(msg):
    msg = mask(msg)
    print('::error::' + msg.replace('\n', ' '))
    summary('**Stopped:** ' + msg)
    sys.exit(2)


def slot_ist(when):
    """A publish time as Jaspreet reads it, e.g. Wed 2 Dec, 6:30 PM IST."""
    if not when:
        return 'with no publish time set'
    try:
        t = datetime.datetime.fromisoformat(str(when).replace('Z', '+00:00'))
        t = t.astimezone(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
        return 'on ' + t.strftime('%a %-d %b, %-I:%M %p') + ' IST'
    except ValueError:
        return 'at ' + str(when)


def summary(text):
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        with open(p, 'a') as f:
            f.write(text + '\n\n')


def video_name():
    name = os.environ.get('VIDEO', '').strip()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', name):
        die('Video name missing or invalid: use the file name of uploads/<name>.yml, '
            'lower-case letters, digits and dashes.')
    return name


def paths(name):
    return (os.path.join(ROOT, 'uploads', name + '.yml'),
            os.path.join(ROOT, 'uploads', name + '.result.json'))


def load_meta(name):
    meta_path, result_path = paths(name)
    if not os.path.isfile(meta_path):
        die(f'No details file uploads/{name}.yml in the repo.')
    if os.path.exists(result_path):
        r = json.load(open(result_path))
        if r.get('video_id'):
            die(f'Already uploaded as {r.get("url")}. Delete uploads/{name}.result.json '
                'only if you really want a second copy.')
    with open(meta_path) as f:
        meta = yaml.safe_load(f) or {}
    if not isinstance(meta, dict):
        die(f'uploads/{name}.yml is not a list of fields.')
    return meta


def run(*cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    return r.returncode, mask((r.stdout or '') + (r.stderr or ''))


# ---------- fetch ----------

def fetch():
    name = video_name()
    meta = load_meta(name)
    src = meta.get('video') or {}
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if src.get('repo_branch'):
        return fetch_branch(src)
    user = os.environ.get('KAGGLE_USERNAME') or 'jsingh2602'
    if src.get('render'):
        # 2D films: drawn here on the Actions CPU runner, no Kaggle
        dirs = [render_here(src['render'])]
        if src.get('compare_kaggle'):
            compare_with_kaggle(src['compare_kaggle'], dirs[0], user)
    else:
        kernels = src.get('kaggle_kernels') or []
        if isinstance(kernels, str):
            kernels = kernels.split()
        if not kernels:
            die('The details file needs video.render (drawn on this runner), video.kaggle_kernels '
                '(Kaggle notebooks) or video.repo_branch (a branch of this repo) to say where the video is.')
        dirs = [kaggle_output(k, user) for k in kernels]

    build = src.get('build')
    if build:
        script = os.path.normpath(os.path.join(ROOT, build))
        if not script.startswith(ROOT + os.sep) or not os.path.isfile(script):
            die(f'Build script {build} not found in the repo.')
        print(f'Running build script {build}')
        env = dict(os.environ, WORK=WORK, OUT=OUT, PARTS=' '.join(dirs))
        for n in SECRETS:                      # the build script never needs a key
            env.pop(n, None)
        r = subprocess.run(['bash', script], cwd=os.path.dirname(script), env=env)
        if r.returncode:
            die(f'Build script {build} failed (exit {r.returncode}); see its log above.')
    else:
        if len(dirs) != 1:
            die('With more than one Kaggle notebook the details file needs video.build, '
                'a script that joins them into one film.')
        pattern = src.get('file') or '*.mp4'
        hits = [p for p in glob.glob(os.path.join(dirs[0], '**', pattern), recursive=True) if os.path.isfile(p)]
        if len(hits) != 1:
            die(f'Expected exactly one file matching {pattern!r} in the notebook output, found {len(hits)}.')
        shutil.move(hits[0], OUT)
    if not os.path.isfile(OUT):
        die('No finished video at out/final.mp4.')
    print(f'Video ready: {os.path.getsize(OUT) / 1e6:.1f} MB')



def kaggle_output(k, user, folder=None):
    """Download a finished Kaggle notebook's output into WORK/<name>; return the folder."""
    kid = k if '/' in k else f'{user}/{k}'
    if not re.fullmatch(r'[a-z0-9-]+/[a-z0-9-]+', kid):
        die(f'Kaggle notebook name {k!r} is not valid.')
    code, out = run('kaggle', 'kernels', 'status', kid)
    if 'complete' not in out.lower():
        die(f'Kaggle notebook {kid} has not finished: {out.strip()[-300:]}')
    d = os.path.join(WORK, folder or kid.split('/')[1])
    os.makedirs(d)
    code, out = run('kaggle', 'kernels', 'output', kid, '-p', d)
    if code:
        die(f'Could not download the output of {kid}: {out.strip()[-300:]}')
    got = sorted(os.path.relpath(p, d) for p in glob.glob(os.path.join(d, '**', '*'), recursive=True)
                 if os.path.isfile(p))
    print(f'{kid}: {len(got)} files: ' + ', '.join(got[:20]))
    return d


def render_here(rel):
    """Run the film's render script on this runner; return the folder it wrote the raw output to."""
    script = os.path.normpath(os.path.join(ROOT, rel))
    if not script.startswith(ROOT + os.sep) or not os.path.isfile(script):
        die(f'Render script {rel} not found in the repo.')
    d = os.path.join(WORK, 'render-out')
    os.makedirs(d)
    env = dict(os.environ, WORK=WORK, RENDER_OUT=d)
    for n in SECRETS:                          # drawing a film never needs a key
        env.pop(n, None)
    print(f'Drawing the film on this runner with {rel} ({os.cpu_count()} CPUs)', flush=True)
    t0 = time.time()
    r = subprocess.run(['bash', script], cwd=os.path.dirname(script), env=env)
    mins = (time.time() - t0) / 60
    if r.returncode:
        die(f'Render script {rel} failed (exit {r.returncode}) after {mins:.0f} minutes; see its log above.')
    summary(f'Drawn on the Actions runner in {mins:.0f} minutes ({os.cpu_count()} CPUs).')
    return d


def compare_with_kaggle(spec, mine, user):
    """Compare this runner's render with the Kaggle render of the same film; stop if they differ."""
    kid = spec['kernel'] if '/' in spec['kernel'] else f"{user}/{spec['kernel']}"
    code, out = run('kaggle', 'kernels', 'status', kid)
    if 'complete' not in out.lower():
        summary(f'Not compared: the Kaggle render {kid} has not finished ({out.strip()[-120:]}).')
        return
    ref = kaggle_output(kid, user, folder='kaggle-reference')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'compare_renders.py'), mine, ref,
                        spec['picture']] + list(spec.get('other_files') or []))
    if r.returncode:
        die('The Actions render is not the same as the Kaggle render; see the comparison above.')


def fetch_branch(src):
    branch = str(src['repo_branch']).strip()
    rel = str(src.get('repo_path') or '').strip()
    if not re.fullmatch(r'[A-Za-z0-9._][A-Za-z0-9._/-]*', branch) or '..' in branch:
        die(f'video.repo_branch {branch!r} is not a valid branch name.')
    if not rel:
        die('With video.repo_branch the details file needs video.repo_path: the video file on that branch.')
    code, out = run('git', 'fetch', '-q', 'origin', branch, cwd=ROOT)
    if code:
        die(f'Could not fetch branch {branch}: {out.strip()[-300:]}')
    os.makedirs(SRC)
    archive = subprocess.Popen(['git', 'archive', 'FETCH_HEAD'], cwd=ROOT, stdout=subprocess.PIPE)
    untar = subprocess.run(['tar', '-x', '-C', SRC], stdin=archive.stdout)
    archive.stdout.close()
    if archive.wait() or untar.returncode:
        die(f'Could not unpack branch {branch}.')
    p = os.path.normpath(os.path.join(SRC, rel))
    if not p.startswith(SRC + os.sep) or not os.path.isfile(p):
        die(f'{rel} is not on branch {branch}.')
    shutil.copyfile(p, OUT)
    print(f'Branch {branch}: ' + ', '.join(sorted(os.listdir(SRC))))
    print(f'Video ready: {rel} from {branch}, {os.path.getsize(OUT) / 1e6:.1f} MB')


# ---------- checks ----------

def probe(path):
    code, out = run('ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', path)
    if code:
        die('ffprobe could not read the video: ' + out[-300:])
    return json.loads(out)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def repo_file(rel, what):
    for base in (ROOT, SRC):
        p = os.path.normpath(os.path.join(base, rel))
        inside = p.startswith(base + os.sep) and (base == SRC or not p.startswith(WORK + os.sep))
        if inside and os.path.isfile(p):
            return p
    die(f'{what} {rel} not found in the repo or on the video\'s branch.')


def validate(meta):
    """Return (body for videos.insert, extras) or stop with a clear message."""
    problems = []
    if meta.get('test_only') and os.environ.get('CHECK_ONLY', 'false').strip().lower() != 'true':
        problems.append('This details file is a test (test_only: true); it can only run as Check only.')
    problems += channel_problems(meta, video_name())
    title = str(meta.get('title') or '').strip()
    desc = str(meta.get('description') or '').strip()
    if not title:
        problems.append('title is empty.')
    if len(title) > 100:
        problems.append(f'title is {len(title)} characters; YouTube allows 100.')
    if '<' in title + desc or '>' in title + desc:
        problems.append('title and description can\'t contain < or >.')
    if len(desc.encode()) > 5000:
        problems.append(f'description is {len(desc.encode())} bytes; YouTube allows 5000.')
    tags = [str(t).strip() for t in (meta.get('tags') or []) if str(t).strip()]
    if sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(len(tags) - 1, 0) > 500:
        problems.append('tags add up to more than 500 characters.')
    made_for_kids = meta.get('made_for_kids')
    if made_for_kids not in (True, False):
        problems.append('made_for_kids must be true or false: true for Jelly and Beam (and films made '
                        'for children before Nov 30, 2026), false for new all-ages Wisdom Tales.')
    elif made_for_kids is False and 'jelly' in (str(meta.get('playlist_name') or '') + ' ' + title).lower():
        problems.append('made_for_kids must be true for Jelly and Beam films.')
    if meta.get('contains_synthetic_media', False) not in (True, False):
        # a quoted "false" or "no" would read as yes, so only a bare YAML true or false is taken
        problems.append('contains_synthetic_media must be true or false (no quotes), or left out for false.')
    privacy = str(meta.get('privacy') or '').strip()
    if str(meta.get('publish_at') or '').strip():
        privacy = 'private'   # a scheduled video waits as private; YouTube makes it public at publish_at
    if privacy not in ('public', 'private', 'unlisted'):
        problems.append('privacy must be public, private or unlisted.')
    publish_at = str(meta.get('publish_at') or '').strip()
    if publish_at:
        try:
            when = datetime.datetime.fromisoformat(publish_at.replace('Z', '+00:00'))
        except ValueError:
            when = None
        if not when or when.tzinfo is None:
            problems.append('publish_at needs a date, time and zone, like 2026-12-03T18:30:00+05:30.')
        elif when < datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15):
            problems.append(f'publish_at {publish_at} is not at least 15 minutes in the future.')
    thumb = meta.get('thumbnail')
    if thumb:
        tp = repo_file(thumb, 'Thumbnail')
        if os.path.getsize(tp) > 2 * 1024 * 1024:
            problems.append('thumbnail is over 2 MB.')
        if not tp.lower().endswith(('.jpg', '.jpeg', '.png')):
            problems.append('thumbnail must be .jpg or .png.')
    captions = meta.get('captions') or []
    for c in captions:
        repo_file(c.get('file', ''), 'Captions file')
    playlist = str(meta.get('playlist_id') or '').strip()
    playlist_name = str(meta.get('playlist_name') or '').strip()

    if not os.path.isfile(OUT):
        problems.append('no finished video at out/final.mp4.')
    else:
        info = probe(OUT)
        v = [s for s in info['streams'] if s.get('codec_type') == 'video']
        a = [s for s in info['streams'] if s.get('codec_type') == 'audio']
        dur = float(info['format'].get('duration') or 0)
        exp = meta.get('expect') or {}
        if not v:
            problems.append('the video file has no picture.')
        if exp.get('has_audio', True) and not a:
            problems.append('the video file has no sound.')
        if exp.get('duration_s'):
            tol = float(exp.get('tolerance_s', 2))
            if abs(dur - float(exp['duration_s'])) > tol:
                problems.append(f'the video is {dur:.1f} s long; the details say {exp["duration_s"]} s.')
        if v and exp.get('min_height') and int(v[0].get('height', 0)) < int(exp['min_height']):
            problems.append(f'the video is {v[0].get("height")} px high; expected at least {exp["min_height"]}.')
        if exp.get('sha256') and sha256(OUT) != exp['sha256']:
            problems.append('the video is not the approved file (sha256 differs).')
        size = f'{v[0].get("width")}x{v[0].get("height")}' if v else '?'
        summary(f'Video: {dur:.1f} s, {size}, {"with" if a else "no"} sound, '
                f'{os.path.getsize(OUT) / 1e6:.1f} MB')
    if problems:
        die('The details file needs fixing: ' + ' '.join(problems))

    # YouTube's "altered or synthetic content" question (videos resource, status.containsSyntheticMedia):
    # No for these drawn and animated films (owner's yes, Nov 30), sent as an explicit false. A film whose
    # details say contains_synthetic_media: true is sent as yes; leaving the line out keeps it no. Use true
    # for realistic altered or AI-made footage (a real person, place or event that looks real). It is a
    # setting on the video, never a line in the description. Set at upload only: changing it on a video
    # already uploaded is done in YouTube Studio (Details, Altered content).
    status = {'privacyStatus': privacy, 'selfDeclaredMadeForKids': meta.get('made_for_kids') is True,
              'embeddable': True, 'containsSyntheticMedia': meta.get('contains_synthetic_media') is True}
    if publish_at:
        status['publishAt'] = publish_at
    snippet = {'title': title, 'description': desc, 'tags': tags,
               'categoryId': str(meta.get('category_id') or '1')}
    lang = str(meta.get('language') or 'en')
    snippet['defaultLanguage'] = lang
    snippet['defaultAudioLanguage'] = lang
    return {'snippet': snippet, 'status': status}, {'thumbnail': thumb, 'captions': captions,
                                                  'playlist_id': playlist, 'playlist_name': playlist_name,
                                                  'playlist_create': bool(meta.get('playlist_create')),
                                                  'playlist_description': str(meta.get('playlist_description') or '')}


# ---------- YouTube ----------

def ch_name():
    return CHANNELS[CHANNEL_ID]['name']


def relink():
    """How to make this channel's key again."""
    slug = CHANNELS[CHANNEL_ID]['slug']
    return ('Run tools/youtube_token.py' + ('' if CHANNEL_ID == GLOW_FILMS else f' --channel {slug}') +
            f' again and pick the {ch_name()} channel')


def channel_problems(meta, name):
    """Why this film can't go to the channel its details name (empty when it can)."""
    cid = str(meta.get('channel_id') or '').strip()
    known = ', '.join(f'{k} ({v["name"]})' for k, v in CHANNELS.items())
    if not cid:
        return ['channel_id is missing; every film must name its channel: ' + known + '.']
    if cid not in CHANNELS:
        return ['channel_id must be one of: ' + known + '.']
    problems = []
    for k, c in CHANNELS.items():
        prefix = c.get('prefix')
        if not prefix:
            continue
        if k == cid and not name.startswith(prefix):
            problems.append(f'{c["name"]} films must be named {prefix}<name>.yml; {name}.yml is not, so it '
                            'may be a film for another channel.')
        if k != cid and name.startswith(prefix):
            problems.append(f'{name}.yml is named as a film for {c["name"]}, but its channel_id is '
                            f'{CHANNELS[cid]["name"]} ({cid}).')
    if cid == AI_WORKFLOWS_ACADEMY:
        if meta.get('made_for_kids') is not False:
            problems.append('AI Workflows Academy tutorials are never made for kids: made_for_kids must be false.')
        if str(meta.get('playlist_name') or '').strip().lower() in STORY_PLAYLISTS:
            problems.append('That playlist belongs to Glow Films, not AI Workflows Academy.')
    return problems


def set_channel(meta):
    global CHANNEL_ID
    problems = channel_problems(meta, video_name())
    if problems:
        die(' '.join(problems) + ' Nothing uploaded.')
    CHANNEL_ID = str(meta['channel_id']).strip()


def access_token():
    names = CHANNELS[CHANNEL_ID]['env']
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        die(f'There is no YouTube key for {ch_name()} yet: add the repository secret(s) ' + ', '.join(missing) +
            ' (see "YouTube upload: one-time setup" in README.md). Nothing uploaded.')
    cid, csecret, refresh = (os.environ[n] for n in names)
    r = requests.post('https://oauth2.googleapis.com/token', timeout=60, data={
        'client_id': cid, 'client_secret': csecret,
        'refresh_token': refresh, 'grant_type': 'refresh_token'})
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.status_code != 200 or 'access_token' not in body:
        err = body.get('error', f'HTTP {r.status_code}')
        if err == 'invalid_grant':
            die(f'The {ch_name()} YouTube key has expired or was revoked (keys from a Google Cloud project in '
                f'Testing mode last 7 days). {relink()} on your computer, '
                'then press Run workflow again.')
        if err == 'invalid_client':
            die(f'{names[0]} or {names[1]} is wrong. {relink()}.')
        die(f'Google refused the YouTube key ({err}).')
    token = body['access_token']
    secret_value(token)
    scopes = body.get('scope', '')
    return token, scopes


def call(method, url, token, ok=(200,), headers=None, **kw):
    headers = {'Authorization': 'Bearer ' + token, **(headers or {})}
    for attempt in range(5):
        r = requests.request(method, url, headers=headers, timeout=120, **kw)
        if r.status_code in ok:
            return r
        if r.status_code in (500, 502, 503, 504) and attempt < 4:
            time.sleep(2 ** attempt * 3)
            continue
        break
    try:
        e = r.json().get('error', {})
        reason = (e.get('errors') or [{}])[0].get('reason') or e.get('status') or ''
        msg = e.get('message', '')
    except ValueError:
        reason, msg = '', r.text[:300]
    raise ApiError(r.status_code, reason, mask(msg))


class ApiError(Exception):
    def __init__(self, status, reason, msg):
        super().__init__(f'HTTP {status} {reason}: {msg}')
        self.status, self.reason = status, reason
        if reason in QUOTA:   # a flag file tells the later films of this press not to try
            with open(os.path.join(ROOT, 'quota_hit.flag'), 'w') as f:
                f.write(reason + '\n')

    def plain(self):
        if self.reason in ('quotaExceeded', 'dailyLimitExceeded', 'rateLimitExceeded'):
            return 'The YouTube API daily limit is used up. Try again after 1:30 PM India time.'
        if self.reason == 'uploadLimitExceeded':
            return 'YouTube\'s daily upload limit for this channel is reached. Try again tomorrow.'
        if self.reason in ('insufficientPermissions', 'ACCESS_TOKEN_SCOPE_INSUFFICIENT'):
            return f'The YouTube key is missing a permission. {relink()}.'
        return str(self)


def quota_or_die(e):
    if e.reason in QUOTA:
        if e.reason == 'uploadLimitExceeded':   # the channel's own limit: a rolling 24 hours, not the 1:30 PM reset
            why = ('YouTube\'s upload limit for this channel is reached (it counts the last 24 hours, so it frees up '
                   'about a day after the earliest of the last batch of uploads, not at 1:30 PM IST)')
        else:
            why = f'YouTube\'s daily API quota is used up ({e.reason}; resets 1:30 PM IST)'
        print(f'::warning::{why}. This film stays queued.')
        summary(f'**Left queued:** {why}. Nothing was uploaded.')
        sys.exit(QUOTA_EXIT)
    die(e.plain())


def check_channel(token):
    r = call('GET', f'{API}/channels', token, params={'part': 'id,snippet,contentDetails,status', 'mine': 'true'})
    items = r.json().get('items') or []
    if not items:
        die('The YouTube key is not linked to any channel.')
    ch = items[0]
    if len(items) != 1 or ch['id'] != CHANNEL_ID:
        die(f'The {ch_name()} YouTube key is for channel "{ch["snippet"]["title"]}" ({ch["id"]}), not {ch_name()} '
            f'({CHANNEL_ID}). Nothing uploaded. {relink()}.')
    # status.madeForKids is True when the channel's audience is set to made for kids, which forces every upload to it.
    return (ch['snippet']['title'], ch['contentDetails']['relatedPlaylists']['uploads'],
            (ch.get('status') or {}).get('madeForKids') is True)


def check_playlist(token, playlist):
    if not playlist:
        return None
    r = call('GET', f'{API}/playlists', token, params={'part': 'snippet', 'id': playlist})
    items = r.json().get('items') or []
    if not items or items[0]['snippet']['channelId'] != CHANNEL_ID:
        die(f'Playlist {playlist} is not a {ch_name()} playlist.')
    return items[0]['snippet']['title']


def find_playlist(token, name, may_create=False):
    """The id of the channel's playlist with exactly this title, or stop. With may_create, None when
    there is none yet (the upload then makes it)."""
    page, hits = None, []
    for _ in range(10):
        params = {'part': 'snippet', 'mine': 'true', 'maxResults': 50}
        if page:
            params['pageToken'] = page
        body = call('GET', f'{API}/playlists', token, params=params).json()
        hits += [it['id'] for it in body.get('items') or []
                 if it['snippet'].get('title', '').strip().lower() == name.lower()]
        page = body.get('nextPageToken')
        if not page:
            break
    if not hits and may_create:
        return None
    if len(hits) != 1:
        die(f'Expected one {ch_name()} playlist named "{name}", found {len(hits)}. Nothing uploaded.')
    return hits[0]


def create_playlist(token, name, description=''):
    """Make a public playlist on the channel with this title (the series' playlist did not exist yet)."""
    r = call('POST', f'{API}/playlists', token, params={'part': 'snippet,status'},
             headers={'Content-Type': 'application/json'},
             data=json.dumps({'snippet': {'title': name, 'description': description},
                              'status': {'privacyStatus': 'public'}}))
    pid = r.json()['id']
    print(f'Made the playlist "{name}": {pid}')
    return pid


def same_title_exists(token, uploads, title):
    r = call('GET', f'{API}/playlistItems', token,
             params={'part': 'snippet', 'playlistId': uploads, 'maxResults': 50})
    for it in r.json().get('items') or []:
        if it['snippet'].get('title', '').strip().lower() == title.strip().lower():
            return it['snippet']['resourceId']['videoId']
    return None


def upload_video(token, body):
    size = os.path.getsize(OUT)
    r = call('POST', f'{UPLOAD_API}/videos', token, params={'uploadType': 'resumable', 'part': 'snippet,status'},
             headers={'Content-Type': 'application/json; charset=UTF-8',
                      'X-Upload-Content-Length': str(size), 'X-Upload-Content-Type': 'video/mp4'},
             data=json.dumps(body))
    session = r.headers['Location']
    secret_value(session)
    done, failures = 0, 0
    with open(OUT, 'rb') as f:
        while True:
            f.seek(done)
            chunk = f.read(CHUNK)
            end = done + len(chunk) - 1
            try:
                r = requests.put(session, data=chunk, timeout=300, headers={
                    'Authorization': 'Bearer ' + token, 'Content-Length': str(len(chunk)),
                    'Content-Range': f'bytes {done}-{end}/{size}'})
            except requests.RequestException:
                r = None
            if r is not None and r.status_code in (200, 201):
                return r.json()
            if r is not None and r.status_code == 308:
                rng = r.headers.get('Range')
                done = int(rng.split('-')[1]) + 1 if rng else 0
                failures = 0
                print(f'Uploaded {done / size:.0%}')
                continue
            if r is not None and r.status_code not in (500, 502, 503, 504):
                try:
                    e = r.json().get('error', {})
                    reason = (e.get('errors') or [{}])[0].get('reason', '')
                    raise ApiError(r.status_code, reason, mask(e.get('message', '')))
                except ValueError:
                    raise ApiError(r.status_code, '', mask(r.text[:300]))
            failures += 1
            if failures > 6:
                die('The upload kept failing on YouTube\'s side. Nothing was published; press Run workflow again later.')
            time.sleep(min(60, 2 ** failures))
            q = requests.put(session, timeout=60, headers={'Authorization': 'Bearer ' + token,
                                                           'Content-Range': f'bytes */{size}'})
            if q.status_code in (200, 201):
                return q.json()
            rng = q.headers.get('Range') if q.status_code == 308 else None
            done = int(rng.split('-')[1]) + 1 if rng else 0


def set_thumbnail(token, vid, rel):
    p = repo_file(rel, 'Thumbnail')
    ctype = 'image/png' if p.lower().endswith('.png') else 'image/jpeg'
    with open(p, 'rb') as f:
        call('POST', f'{UPLOAD_API}/thumbnails/set', token, params={'videoId': vid, 'uploadType': 'media'},
             headers={'Content-Type': ctype}, data=f.read())


def in_playlist(token, vid, playlist):
    r = call('GET', f'{API}/playlistItems', token,
             params={'part': 'snippet', 'playlistId': playlist, 'videoId': vid, 'maxResults': 5})
    return bool(r.json().get('items'))


def add_to_playlist(token, vid, playlist, tries=5):
    # A playlist made seconds ago, or a busy moment at YouTube, can answer 409 SERVICE_UNAVAILABLE
    # (or a 5xx). That is brief: wait and try again before calling the step failed.
    for attempt in range(tries):
        try:
            call('POST', f'{API}/playlistItems', token, params={'part': 'snippet'},
                 headers={'Content-Type': 'application/json'},
                 data=json.dumps({'snippet': {'playlistId': playlist,
                                              'resourceId': {'kind': 'youtube#video', 'videoId': vid}}}))
            return
        except ApiError as e:
            if attempt == tries - 1 or not (e.status == 409 or e.status >= 500 or e.reason == 'SERVICE_UNAVAILABLE'):
                raise
            wait = 10 * 2 ** attempt
            print(f'Playlist add answered {e}; trying again in {wait} s')
            time.sleep(wait)
            try:
                if in_playlist(token, vid, playlist):
                    return
            except ApiError:
                pass


def add_captions(token, vid, c):
    p = repo_file(c['file'], 'Captions file')
    meta = {'snippet': {'videoId': vid, 'language': c.get('language', 'en'),
                        'name': c.get('name', 'English'), 'isDraft': False}}
    boundary = 'glowfilms' + hashlib.md5(os.urandom(8)).hexdigest()
    with open(p, 'rb') as f:
        data = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'
                f'{json.dumps(meta)}\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n'
                ).encode() + f.read() + f'\r\n--{boundary}--\r\n'.encode()
    call('POST', f'{UPLOAD_API}/captions', token, params={'part': 'snippet', 'uploadType': 'multipart'},
         headers={'Content-Type': f'multipart/related; boundary={boundary}'}, data=data)


def save_result(name, result):
    _, result_path = paths(name)
    with open(result_path, 'w') as f:
        json.dump(result, f, indent=1)
        f.write('\n')


def send():
    name = video_name()
    check_only = os.environ.get('CHECK_ONLY', 'false').strip().lower() == 'true'
    meta = load_meta(name)
    body, extra = validate(meta)
    set_channel(meta)
    token, scopes = access_token()
    try:
        ch_title, uploads, channel_for_kids = check_channel(token)
        new_playlist = False
        if not extra['playlist_id'] and extra['playlist_name']:
            extra['playlist_id'] = find_playlist(token, extra['playlist_name'], extra['playlist_create'])
            new_playlist = extra['playlist_id'] is None
        pl_title = (extra['playlist_name'] + ' (new: made at upload)') if new_playlist \
            else check_playlist(token, extra['playlist_id'])
        dup = same_title_exists(token, uploads, body['snippet']['title'])
    except ApiError as e:
        quota_or_die(e)
    if channel_for_kids and not body['status']['selfDeclaredMadeForKids']:
        die(f'This film is set as not made for kids (all ages, comments on), but the {ch_name()} channel\'s audience '
            'is set to made for kids, which forces every video to made for kids. In YouTube Studio, open Settings, '
            'Channel, Advanced settings, and set the audience to review this setting for every video. '
            'Then press Run workflow again. Nothing was uploaded.')
    if dup:
        die(f'{ch_name()} already has a video with this title: https://youtu.be/{dup}. Nothing uploaded.')
    granted = set(scopes.split())
    if extra['captions'] and not granted & {'https://www.googleapis.com/auth/youtube.force-ssl',
                                            'https://www.googleapis.com/auth/youtube'}:
        die(f'The YouTube key can\'t add captions. {relink()}.')

    st = body['status']
    when = st.get('publishAt')
    rows = [('Channel', f'{ch_title} ({CHANNEL_ID})'), ('Title', body['snippet']['title']),
            ('Privacy', st['privacyStatus'] + (f', goes public at {when}' if when else '')),
            ('Made for kids', 'yes' if st.get('selfDeclaredMadeForKids') else 'no'),
            ('Altered or synthetic content', 'yes' if st.get('containsSyntheticMedia') else 'no'), ('Playlist', pl_title or 'none'),
            ('Thumbnail', extra['thumbnail'] or 'none'),
            ('Captions', ', '.join(c['file'] for c in extra['captions']) or 'none'),
            ('Tags', ', '.join(body['snippet']['tags']) or 'none')]
    table = '| | |\n|---|---|\n' + '\n'.join(f'| {k} | {v} |' for k, v in rows)
    summary(('### Check only: nothing was uploaded\n' if check_only else '### Uploading\n') + table +
            '\n\n<details><summary>Description</summary>\n\n```\n' + body['snippet']['description'] + '\n```\n</details>')
    print(table)
    if check_only:
        print('Check only: everything looks right. Nothing was uploaded.')
        return

    try:
        video = upload_video(token, body)
    except ApiError as e:
        quota_or_die(e)
    vid = video['id']
    result = {'video_id': vid, 'url': f'https://youtu.be/{vid}', 'title': body['snippet']['title'],
              'privacy': video.get('status', {}).get('privacyStatus'),
              'publish_at': when,
              # videos.list doesn't return this field, so keep what the upload's own answer echoed
              'altered_or_synthetic': (video.get('status') or {}).get('containsSyntheticMedia',
                                                                     st.get('containsSyntheticMedia')),
              'uploaded_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
              'sha256': sha256(OUT), 'steps': {}}
    save_result(name, result)
    print(f'Uploaded: {result["url"]}')
    failed = []
    steps = []
    if extra['thumbnail']:
        steps.append(('thumbnail', lambda: set_thumbnail(token, vid, extra['thumbnail'])))
    if new_playlist:
        def make_and_add():
            extra['playlist_id'] = find_playlist(token, extra['playlist_name'], True) or \
                create_playlist(token, extra['playlist_name'], extra['playlist_description'])
            add_to_playlist(token, vid, extra['playlist_id'])
        steps.append(('playlist', make_and_add))
    elif extra['playlist_id']:
        steps.append(('playlist', lambda: add_to_playlist(token, vid, extra['playlist_id'])))
    for c in extra['captions']:
        steps.append(('captions ' + c['file'], lambda c=c: add_captions(token, vid, c)))
    for label, fn in steps:
        try:
            fn()
            result['steps'][label] = 'done'
        except ApiError as e:
            msg = e.plain()
            if label == 'thumbnail' and e.status == 403:
                msg = 'YouTube refused the custom thumbnail: the channel may need phone verification.'
            result['steps'][label] = 'failed: ' + msg
            failed.append(f'{label}: {msg}')
        save_result(name, result)
    if not st.get('selfDeclaredMadeForKids'):
        # Read back what YouTube decided: the channel's audience setting or YouTube's own review can override it.
        try:
            items = call('GET', f'{API}/videos', token, params={'part': 'status', 'id': vid}).json().get('items') or []
            if items and items[0].get('status', {}).get('madeForKids') is True:
                result['steps']['made for kids check'] = 'came back made for kids'
                failed.append('made for kids: the film was sent as not made for kids but YouTube has it as made for '
                              'kids, so comments are off. Check the channel\'s audience setting (Settings, Channel, '
                              'Advanced settings) and the video\'s Audience setting')
            else:
                result['steps']['made for kids check'] = 'not made for kids, as sent'
        except ApiError as e:
            result['steps']['made for kids check'] = 'not checked: ' + e.plain()
        save_result(name, result)
    if not st.get('selfDeclaredMadeForKids'):
        # The API can't set a video's comment setting (it follows the channel's upload default), so check it.
        try:
            call('GET', f'{API}/commentThreads', token,
                 params={'part': 'id', 'videoId': vid, 'maxResults': 1})
            result['steps']['comments'] = 'on'
        except ApiError as e:
            if e.reason == 'commentsDisabled':
                result['steps']['comments'] = 'off'
            else:
                result['steps']['comments'] = 'not checked: ' + e.plain()
        # Comments off (or unread) on a not-made-for-kids film is never silent, but the upload stands:
        # it goes first in the run's summary and as a warning at the top of the run page.
        c = result['steps']['comments']
        if c != 'on':
            result['comments_flag'] = ('comments OFF' if c == 'off' else 'comments not confirmed') + \
                ', fix in Studio before slot'
            what = 'are OFF' if c == 'off' else 'could not be read'
            warn = (f'Comments {what} on "{body["snippet"]["title"]}" ({result["url"]}), which goes public '
                    f'{slot_ist(when)}. Turn them on in YouTube Studio before then: Content, the video, '
                    'Show more, Comments, Allow all. Also set Settings, Upload defaults, Advanced settings, '
                    'Comments to Allow all, so the next upload has them on.')
            print('::warning title=Comments off::' + warn)
            summary('**' + warn + '**')
        save_result(name, result)
    # Read back what YouTube holds, for every film: privacy, publish time, made for kids, comments.
    try:
        items = call('GET', f'{API}/videos', token, params={'part': 'status', 'id': vid}).json().get('items') or []
        s = (items[0].get('status') if items else None) or {}
        kids = s.get('madeForKids') is True or s.get('selfDeclaredMadeForKids') is True
        comments = result['steps'].get('comments') or ('off (made for kids)' if kids else 'not checked')
        result['read_back'] = {'privacy': s.get('privacyStatus'), 'publish_at': s.get('publishAt'),
                               'made_for_kids': kids, 'comments': comments}
        result['steps']['read back'] = (f'privacy {s.get("privacyStatus")}, publish time {s.get("publishAt") or "none"}, '
                                        f'made for kids {"yes" if kids else "no"}, comments {comments}')
        meant = (body.get('status') or {}).get('privacyStatus') or 'private'
        if s.get('privacyStatus') != meant:   # an unlisted Reel copy is meant to be unlisted
            failed.append(f'privacy: YouTube has it as {s.get("privacyStatus")}, not {meant}')
        try:
            same = (not when) or (datetime.datetime.fromisoformat(str(s.get('publishAt')).replace('Z', '+00:00')) ==
                                  datetime.datetime.fromisoformat(str(when).replace('Z', '+00:00')))
        except ValueError:
            same = True   # a time format this check can't compare: shown in the summary, not failed
        if not same:
            failed.append(f'publish time: YouTube has {s.get("publishAt")}, the details say {when}')
    except ApiError as e:
        result['steps']['read back'] = 'not checked: ' + e.plain()
    save_result(name, result)
    summary(f'**Uploaded:** {result["url"]}  \n' +
            '  \n'.join(f'{k}: {v}' for k, v in result['steps'].items()))
    if failed:
        die('The video is uploaded (' + result['url'] + ') but these steps failed: ' + '; '.join(failed) +
            '. Finish them in YouTube Studio.')


def keys():
    """Check every channel's key: it works and reports its own channel. Uploads nothing (1 quota unit a key)."""
    global CHANNEL_ID
    rows, bad = [], False
    for cid, c in CHANNELS.items():
        CHANNEL_ID = cid
        if not all(os.environ.get(n) for n in c['env']):
            rows.append((c['name'], 'no key yet (' + ', '.join(c['env']) + ')'))
            continue
        try:
            token, _ = access_token()
            title, _, _ = check_channel(token)
            rows.append((c['name'], f'key works and reports this channel: "{title}" ({cid})'))
        except SystemExit:
            bad = True
            rows.append((c['name'], 'key FAILED, see the error above'))
        except ApiError as e:
            bad = True
            rows.append((c['name'], 'key FAILED: ' + e.plain()))
    table = '| Channel | Key |\n|---|---|\n' + '\n'.join(f'| {a} | {b} |' for a, b in rows)
    print(table)
    summary('### YouTube keys\n' + table)
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'fetch':
        fetch()
    elif cmd == 'send':
        send()
    elif cmd == 'keys':
        keys()
    else:
        sys.exit(__doc__)

"""Make the Glow Films upload files for Myths in Ink film 3 (Osiris) from a passed film-osiris run.
Reads the run's hand-back on branch review/osiris-stills (SHA256SUMS, description, tags, captions, thumbnail,
shorts.json, shorts-descriptions.txt; no video), so nothing has to be downloaded.
usage: python3 make_queue.py RUN_ID REPO_DIR PLAYLIST_NAME_OR_ID [SHORTS_RUN_ID [N_SHORTS]]
SHORTS_RUN_ID: a later "Shorts rebuild + Gemini review: osiris" run (shorts-osiris.yml) that cut the Shorts from RUN_ID's
film unchanged; the film entry keeps RUN_ID, the Shorts come from that run. N_SHORTS: how many Shorts to queue (default 1)."""
import json, os, subprocess, sys
run_id, repo, pl = int(sys.argv[1]), sys.argv[2], sys.argv[3]
shorts_run = int(sys.argv[4]) if len(sys.argv) > 4 else run_id
n_shorts = int(sys.argv[5]) if len(sys.argv) > 5 else 1
CH = 'UCgCAOt1sETMx0ygwXScsYKw'           # Glow Films (never UCmFg7Fl_y1umOrv4Q94gjEA, now Glow Toons)
NAME = 'myths-osiris'
REF = 'origin/review/osiris-stills'
def show(p, binary=False):
    r = subprocess.run(['git', '-C', repo, 'show', f'{REF}:{p}'], capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode()
src_line = show('SOURCE').strip()
assert src_line.startswith(f'run {shorts_run} '), f'hand-back is from {src_line}, not run {shorts_run}'
if shorts_run != run_id:
    assert f'unchanged from run {run_id}' in src_line, src_line
sums = {l.split()[1]: l.split()[0] for l in show('SHA256SUMS').splitlines() if l.strip()}
# REST only (gh run view is not available here): the plan job's log holds render.py info's frame count
_jobs = json.loads(subprocess.run(['gh', 'api', f'repos/Jsingh-26/kids-video-jobs/actions/runs/{run_id}/jobs?per_page=50'],
                                  capture_output=True, text=True, check=True).stdout)['jobs']
_pj = [j['id'] for j in _jobs if j['name'] == 'plan'][0]
plan = subprocess.run(['gh', 'api', f'repos/Jsingh-26/kids-video-jobs/actions/jobs/{_pj}/logs'],
                      capture_output=True, text=True).stdout
frames = int(plan.split('"frames": ')[1].split(',')[0])
FILM_S = frames / 24.0
created = subprocess.run(['gh', 'api', f'repos/Jsingh-26/kids-video-jobs/actions/runs/{run_id}', '--jq', '.created_at'],
                         capture_output=True, text=True).stdout.strip().replace('T', ' ').replace('Z', ' UTC')
def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
def block(text):
    return '\n'.join('  ' + l if l else '' for l in text.rstrip('\n').split('\n'))
pl_lines = (f'playlist_id: "{pl}"\nplaylist_name: ""' if pl.startswith('PL') else f'playlist_id: ""\nplaylist_name: {q(pl)}')
up = os.path.join(repo, 'uploads'); os.makedirs(up, exist_ok=True)
open(os.path.join(up, NAME + '.jpg'), 'wb').write(show('thumbnail.jpg', True))
open(os.path.join(up, NAME + '.en.srt'), 'w').write(show('captions.en.srt'))
assert os.path.getsize(os.path.join(up, NAME + '.jpg')) < 2_000_000
desc = show('description.txt').strip()
tags = [t.strip() for t in show('tags.txt').split(',') if t.strip()]
src = (f'Built and checked by "Build + Gemini review: osiris" run {run_id} (films/osiris on branch '
       f'claude/project-thread-b1a4qe); deterministic checks pass and Gemini passed every chapter and the Short.')
def built(name, key, rid=run_id):
    rec = {'video': name, 'run_id': rid, 'artifact': 'osiris-for-review', 'built_at': created,
           'source': 'Build + Gemini review: osiris (checks passed; Gemini passed every chapter and Short)',
           'film': key, 'files': {key: sums[os.path.basename(key)]}}
    json.dump(rec, open(os.path.join(up, name + '.built.json'), 'w'), indent=1)
    return rec['files'][key]
h = built(NAME, 'out/film.mp4')
open(os.path.join(up, NAME + '.yml'), 'w').write(f"""# Myths in Ink, film 3: Isis and Osiris. {src}
# Slot Sun 3 Jan 2027, 9:30 PM IST (weekly film run of Dec 21).
channel_id: {CH}
title: {q("Isis and Osiris: The Whole Story of Egypt's Greatest Myth")}
description: |
{block(desc)}
tags: [{', '.join(tags)}]
category_id: "27"
language: en
privacy: private
publish_at: "2027-01-03T21:30:00+05:30"    # Sun 3 Jan 2027, 9:30 PM IST
made_for_kids: false
{pl_lines}
thumbnail: uploads/{NAME}.jpg
captions:
  - {{file: uploads/{NAME}.en.srt, language: en, name: English}}
video:
  build_once: uploads/{NAME}.built.json   # no rebuild; the Upload downloads the reviewed build
expect:
  duration_s: {FILM_S:.1f}
  tolerance_s: 1
  min_height: 1080
  has_audio: true
  sha256: {h}
""")
shorts = json.load(open(os.devnull)) if False else json.loads(show('shorts.json'))
sd = show('shorts-descriptions.txt').split('== ')[1:]
slots = [('2027-01-07T21:30:00+05:30', 'Thu 7 Jan 2027')]
for k, (S, blk) in enumerate(list(zip(shorts, sd))[:n_shorts], 1):
    lines = blk.strip().split('\n')
    title = lines[1].replace('Title: ', '').strip()
    body = '\n'.join(lines[2:]).strip()
    nm = f'{NAME}-short{k}'
    hk = built(nm, f'out/short{k}.mp4', shorts_run)
    at, day = slots[k - 1]
    ssrc = src if shorts_run == run_id else (f'Cut from the film of run {run_id} (unchanged, sha256 checked) by "Shorts rebuild + Gemini review: osiris" '
            f'run {shorts_run} (films/osiris on branch claude/project-thread-b1a4qe); Gemini passed the Short.')
    open(os.path.join(up, nm + '.yml'), 'w').write(f"""# Myths in Ink, Short {k} from film 3 (Isis and Osiris). {ssrc}
# Slot {day}, 9:30 PM IST (also goes out as an Instagram Reel on glowfilmsstudio at the same time). Captions are in the picture.
channel_id: {CH}
title: {q(title + ' #shorts')}
description: |
{block(body)}
tags: [osiris, egyptian mythology, myths in ink, shorts]
category_id: "27"
language: en
privacy: private
publish_at: "{at}"    # {day}, 9:30 PM IST
made_for_kids: false
{pl_lines}
captions: []
video:
  build_once: uploads/{nm}.built.json
expect:
  duration_s: {S['seconds']:.1f}
  tolerance_s: 1
  min_height: 1920
  has_audio: true
  sha256: {hk}
""")
print('wrote', NAME, 'and', len(shorts), 'Short(s)')

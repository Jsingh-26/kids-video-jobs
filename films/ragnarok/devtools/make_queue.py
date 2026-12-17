"""Make the Glow Films upload files for Myths in Ink film 2 (Ragnarok) from a passed film-ragnarok run.
Reads the run's hand-back on branch review/ragnarok-stills (SHA256SUMS, description, tags, captions, thumbnail,
shorts.json, shorts-descriptions.txt; no video), so nothing has to be downloaded.
usage: python3 make_queue.py RUN_ID REPO_DIR PLAYLIST_NAME_OR_ID"""
import json, os, subprocess, sys
run_id, repo, pl = int(sys.argv[1]), sys.argv[2], sys.argv[3]
CH = 'UCgCAOt1sETMx0ygwXScsYKw'           # Glow Films (never UCmFg7Fl_y1umOrv4Q94gjEA, now Glow Toons)
NAME = 'myths-ragnarok'
REF = 'origin/review/ragnarok-stills'
def show(p, binary=False):
    r = subprocess.run(['git', '-C', repo, 'show', f'{REF}:{p}'], capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode()
src_line = show('SOURCE').strip()
assert src_line.startswith(f'run {run_id} '), f'hand-back is from {src_line}, not run {run_id}'
sums = {l.split()[1]: l.split()[0] for l in show('SHA256SUMS').splitlines() if l.strip()}
plan = subprocess.run(['gh', 'run', 'view', str(run_id), '--repo', 'Jsingh-26/kids-video-jobs', '--log'],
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
src = (f'Built and checked by "Build + Gemini review: ragnarok" run {run_id} (films/ragnarok on branch '
       f'claude/project-thread-cdt8e4); deterministic checks pass and Gemini passed every chapter and all three Shorts.')
def built(name, key):
    rec = {'video': name, 'run_id': run_id, 'artifact': 'ragnarok-for-review', 'built_at': created,
           'source': 'Build + Gemini review: ragnarok (checks passed; Gemini passed every chapter and Short)',
           'film': key, 'files': {key: sums[os.path.basename(key)]}}
    json.dump(rec, open(os.path.join(up, name + '.built.json'), 'w'), indent=1)
    return rec['files'][key]
h = built(NAME, 'out/film.mp4')
open(os.path.join(up, NAME + '.yml'), 'w').write(f"""# Myths in Ink, film 2: Ragnarok. {src}
# Slot Sun 27 Dec 2026, 9:30 PM IST (Dec 17: Myths in Ink already had a film this week, so Ragnarok goes next week).
channel_id: {CH}
title: {q('Ragnarok: The Whole Story of the Norse End of the World')}
description: |
{block(desc)}
tags: [{', '.join(tags)}]
category_id: "27"
language: en
privacy: private
publish_at: "2026-12-27T21:30:00+05:30"    # Sun 27 Dec 2026, 9:30 PM IST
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
slots = [('2026-12-28T21:30:00+05:30', 'Mon 28 Dec 2026'), ('2026-12-30T21:30:00+05:30', 'Wed 30 Dec 2026'),
         ('2027-01-01T21:30:00+05:30', 'Fri 1 Jan 2027')]
for k, (S, blk) in enumerate(zip(shorts, sd), 1):
    lines = blk.strip().split('\n')
    title = lines[1].replace('Title: ', '').strip()
    body = '\n'.join(lines[2:]).strip()
    nm = f'{NAME}-short{k}'
    hk = built(nm, f'out/short{k}.mp4')
    at, day = slots[k - 1]
    open(os.path.join(up, nm + '.yml'), 'w').write(f"""# Myths in Ink, Short {k} from film 2 (Ragnarok). {src}
# Slot {day}, 9:30 PM IST (also goes out as an Instagram Reel on glowfilmsstudio at the same time). Captions are in the picture.
channel_id: {CH}
title: {q(title + ' #shorts')}
description: |
{block(body)}
tags: [ragnarok, norse mythology, myths in ink, shorts]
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
print('wrote', NAME, 'and 3 Shorts')

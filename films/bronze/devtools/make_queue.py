"""Make the upload files for Lost Worlds film 2 (The Bronze Age Collapse) from a passed film-bronze run. Writes
uploads/*.yml and *.built.json for the film and its one Short; it uploads nothing (the owner's Upload press does that).
usage: python3 make_queue.py RUN_ID HANDBACK_DIR REPO_DIR FILM_SECONDS
HANDBACK_DIR = the run's stills hand-back (branch review/bronze-stills): SHA256SUMS, captions.en.srt, description.txt,
shorts-descriptions.txt, tags.txt, shorts.json, package.json. The MP4s stay in the run's artifact "bronze-for-review"
(this sandbox cannot download artifacts), so hashes come from SHA256SUMS and lengths from the build (FILM_SECONDS) and
shorts.json. Thumbnail: review/thumbnail-final.jpg (his ChatGPT pick) if present, else the drawn one (src/thumb.py)."""
import hashlib, json, os, sys, shutil, subprocess
run_id, hb, repo = int(sys.argv[1]), sys.argv[2], sys.argv[3]
FILM_S = float(sys.argv[4])
HERE = os.path.dirname(os.path.abspath(__file__))
SUMS = dict(l.split()[::-1] for l in open(os.path.join(hb, 'SHA256SUMS')) if l.strip())
PK = json.load(open(os.path.join(hb, 'package.json')))          # package.py: title, channel, playlist, slots
CH = PK['channel_id']                                            # Glow Films
NAME = 'lw-bronze'
assert PK['made_for_kids'] is False


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def block(text):
    return '\n'.join('  ' + l if l else '' for l in text.rstrip('\n').split('\n'))


created = subprocess.run(['gh', 'api', f'repos/Jsingh-26/kids-video-jobs/actions/runs/{run_id}', '--jq', '.created_at'],
                         capture_output=True, text=True).stdout.strip().replace('T', ' ').replace('Z', ' UTC')
up = os.path.join(repo, 'uploads'); os.makedirs(up, exist_ok=True)
film = 'film.mp4'
thumb = os.path.join(HERE, '..', 'review', 'thumbnail-final.jpg')
if os.path.exists(thumb):
    shutil.copyfile(thumb, os.path.join(up, NAME + '.jpg'))
else:
    subprocess.run(['python3', 'thumb.py', os.path.join(up, NAME + '.jpg')], cwd=os.path.join(HERE, '..', 'src'), check=True)
    os.remove(os.path.join(up, NAME + '.png'))
shutil.copyfile(os.path.join(hb, 'captions.en.srt'), os.path.join(up, NAME + '.en.srt'))
assert os.path.getsize(os.path.join(up, NAME + '.jpg')) < 2_000_000
desc = open(os.path.join(hb, 'description.txt')).read().strip()
tags = [t.strip() for t in open(os.path.join(hb, 'tags.txt')).read().split(',') if t.strip()]
src = (f'Built and checked by "Build + Gemini review: bronze" run {run_id} (films/bronze on branch '
       'claude/project-thread-58av0b); Gemini passed every chapter and the Short.')


def built(name, key, path):
    rec = {'video': name, 'run_id': run_id, 'artifact': 'bronze-for-review', 'built_at': created,
           'source': 'Build + Gemini review: bronze (Gemini passed every chapter and the Short)',
           'film': key, 'files': {key: SUMS[os.path.basename(path)]}}
    json.dump(rec, open(os.path.join(up, name + '.built.json'), 'w'), indent=1)
    return rec['files'][key]


h = built(NAME, 'out/film.mp4', film)
y = f"""# Lost Worlds, film 2: {PK['title']}. {src}
# Slot {PK['publish_at']} (9:30 PM IST). Playlist: {PK['playlist_name']}. Channel: {PK['channel']}.
channel_id: {CH}
title: {q(PK['title'])}
description: |
{block(desc)}
tags: [{', '.join(tags)}]
category_id: "{PK['category_id']}"
language: en
privacy: private
publish_at: "{PK['publish_at']}"
made_for_kids: false
playlist_id: ""
playlist_name: {q(PK['playlist_name'])}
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
"""
open(os.path.join(up, NAME + '.yml'), 'w').write(y)
shorts = json.load(open(os.path.join(hb, 'shorts.json')))
sd = open(os.path.join(hb, 'shorts-descriptions.txt')).read().split('== ')[1:]
slots = [(PK['short_publish_at'], 'Tue Jan 5, 9:30 PM IST')]
names = [NAME]
for k, (S, blk) in enumerate(zip(shorts, sd), 1):
    lines = blk.strip().split('\n')
    title = lines[1].replace('Title: ', '').strip()
    body = '\n'.join(lines[2:]).strip()
    nm = f'{NAME}-short{k}'
    p = f'short{k}.mp4'
    assert S['seconds'] < 60.0, f'short{k} is {S["seconds"]:.1f} s'
    hk = built(nm, f'out/short{k}.mp4', p)
    at, day = slots[k - 1]
    open(os.path.join(up, nm + '.yml'), 'w').write(f"""# Lost Worlds, Short {k} from film 2 (The Bronze Age Collapse). {src}
# Slot {at} ({day}). Captions are in the picture. Also posted as an Instagram Reel (weekly one-tap approval).
channel_id: {CH}
title: {q(title + ' #shorts')}
description: |
{block(body)}
tags: [bronze age collapse, sea peoples, ancient history, history, lost worlds, shorts]
category_id: "{PK['category_id']}"
language: en
privacy: private
publish_at: "{at}"
made_for_kids: false
playlist_id: ""
playlist_name: {q(PK['playlist_name'])}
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
    names.append(nm)
print('\n'.join(names))

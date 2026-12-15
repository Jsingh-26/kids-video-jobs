"""make the Myths in Ink upload files for film 1 from a passed film-persephone run.
usage: python3 make_queue.py RUN_ID HANDBACK_DIR REPO_DIR"""
import hashlib, json, os, sys, shutil, subprocess
run_id, hb, repo = int(sys.argv[1]), sys.argv[2], sys.argv[3]
CH = 'UCmFg7Fl_y1umOrv4Q94gjEA'
NAME = 'myths-persephone'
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
film = os.path.join(hb, 'film.mp4')
shutil.copyfile(os.path.join(hb, 'thumbnail.jpg'), os.path.join(up, NAME + '.jpg'))
shutil.copyfile(os.path.join(hb, 'captions.en.srt'), os.path.join(up, NAME + '.en.srt'))
assert os.path.getsize(os.path.join(up, NAME + '.jpg')) < 2_000_000
desc = open(os.path.join(hb, 'description.txt')).read().strip()
tags = [t.strip() for t in open(os.path.join(hb, 'tags.txt')).read().split(',') if t.strip()]
src = f'Built and checked by "Build + Gemini review: persephone" run {run_id} (films/persephone on branch claude/project-thread-tftl92); Gemini passed every chapter and all three Shorts.'
def built(name, key, path):
    rec = {'video': name, 'run_id': run_id, 'artifact': 'persephone-for-review', 'built_at': created,
           'source': 'Build + Gemini review: persephone (Gemini passed every chapter and Short)',
           'film': key, 'files': {key: sha(path)}}
    json.dump(rec, open(os.path.join(up, name + '.built.json'), 'w'), indent=1)
    return rec['files'][key]
h = built(NAME, 'out/film.mp4', film)
y = f"""# Myths in Ink, film 1: Persephone and Hades. {src}
# Queued Dec 15, 2026 (Jaspreet: "Skip my watch step. We can directly go for upload"). Slot Sat 19 Dec 2026, 9:30 PM IST.
channel_id: {CH}
title: {q('Persephone and Hades: The Oldest Version of the Myth')}
description: |
{block(desc)}
tags: [{', '.join(tags)}]
category_id: "27"
language: en
privacy: private
publish_at: "2026-12-19T21:30:00+05:30"    # Sat 19 Dec 2026, 9:30 PM IST (11 AM US Eastern)
made_for_kids: false
playlist_id: ""
playlist_name: ""
thumbnail: uploads/{NAME}.jpg
captions:
  - {{file: uploads/{NAME}.en.srt, language: en, name: English}}
video:
  build_once: uploads/{NAME}.built.json   # no rebuild; the Upload downloads the reviewed build
expect:
  duration_s: {dur(film):.1f}
  tolerance_s: 1
  min_height: 1080
  has_audio: true
  sha256: {h}
"""
open(os.path.join(up, NAME + '.yml'), 'w').write(y)
shorts = json.load(open(os.path.join(hb, 'shorts.json')))
sd = open(os.path.join(hb, 'shorts-descriptions.txt')).read().split('== ')[1:]
slots = [('2026-12-20T21:30:00+05:30', 'Sun 20 Dec 2026'), ('2026-12-22T21:30:00+05:30', 'Tue 22 Dec 2026'),
         ('2026-12-24T21:30:00+05:30', 'Thu 24 Dec 2026')]
names = [NAME]
for k, (S, blk) in enumerate(zip(shorts, sd), 1):
    lines = blk.strip().split('\n')
    title = lines[1].replace('Title: ', '').strip()
    body = '\n'.join(lines[2:]).strip()
    nm = f'{NAME}-short{k}'
    p = os.path.join(hb, f'short{k}.mp4')
    hk = built(nm, f'out/short{k}.mp4', p)
    at, day = slots[k - 1]
    open(os.path.join(up, nm + '.yml'), 'w').write(f"""# Myths in Ink, Short {k} from film 1 (Persephone and Hades). {src}
# Slot {day}, 9:30 PM IST. Captions are in the picture.
channel_id: {CH}
title: {q(title + ' #shorts')}
description: |
{block(body)}
tags: [persephone, greek mythology, myths in ink, shorts]
category_id: "27"
language: en
privacy: private
publish_at: "{at}"    # {day}, 9:30 PM IST
made_for_kids: false
playlist_id: ""
playlist_name: ""
captions: []
video:
  build_once: uploads/{nm}.built.json
expect:
  duration_s: {dur(p):.1f}
  tolerance_s: 1
  min_height: 1920
  has_audio: true
  sha256: {hk}
""")
    names.append(nm)
print('\n'.join(names))

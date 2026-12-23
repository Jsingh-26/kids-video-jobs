"""Write uploads/lw-bronze-short-painted.yml and .built.json for the painted Short.
usage: python3 make_queue_short.py RUN_ID SHA256 DURATION_S
RUN_ID is the passing "Gemini review - painted Short (Bronze)" run. The reviewed file stays in his private repo
(PRIVATE below, pinned to a commit); the Upload run reads it with PRIVATE_READ_TOKEN and checks its sha256.
No video is kept as an artifact on this public repo. Run from the repo root; writes into ./uploads/."""
PRIVATE = {'repo': 'Jsingh-26/glow-films-muse-render', 'ref': '9ba16010cf0f5bb040da4ea9226712b2c1820c76',
           'path': 'bronze-short/bronze_short_painted.mp4'}
import json, sys, datetime
run, sha, dur = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
name = 'lw-bronze-short-painted'
yml = f'''# Lost Worlds, painted Short for film 2 (The Bronze Age Collapse). Painted images (Codex) moved in WebGL, rendered in the cloud Dec 23;
# the exact file Gemini passed in run {run} stays in the private repo (pinned commit), checked by sha256. One Short only (his ask, Dec 22).
# Slot 2027-01-05T21:30:00+05:30 (Tue Jan 5, 9:30 PM IST). Captions are in the picture. Also posted as an Instagram Reel (weekly one-tap approval).
channel_id: UCgCAOt1sETMx0ygwXScsYKw
title: "The \\"invaders\\" brought their children #shorts"
description: |
  An Egyptian temple wall of about 1177 BCE shows the "Sea Peoples" as invaders. But in a corner of the land battle, ox carts carry women and children, and at Ashkelon, where newcomers settled, ancient DNA shows that the families living in its homes just after they arrived had ancestry from southern Europe. Were they villains, or refugees? From our film "The Bronze Age Collapse: Who Were the Sea Peoples?" (Lost Worlds, Glow Films). Sources: the Medinet Habu reliefs; M. Feldman et al., Science Advances (2019). #BronzeAge #SeaPeoples #History

  Narration: Kokoro-82M text-to-speech by hexgrad (Apache 2.0), voice "bm_george".
tags: [bronze age collapse, sea peoples, ancient history, history, lost worlds, shorts]
category_id: "27"
language: en
privacy: private
publish_at: "2027-01-05T21:30:00+05:30"
made_for_kids: false
playlist_id: ""
playlist_name: "Lost Worlds: Ancient Civilizations"
captions: []
video:
  build_once: uploads/{name}.built.json
expect:
  duration_s: {dur:.1f}
  tolerance_s: 1
  min_height: 1920
  has_audio: true
  sha256: {sha}
'''
open(f'uploads/{name}.yml', 'w').write(yml)
built = {'video': name, 'run_id': run, 'private': PRIVATE,
         'built_at': datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
         'source': 'Gemini review - painted Short (Bronze): the exact reviewed file, from the private repo',
         'film': 'short.mp4', 'files': {'short.mp4': sha}}
json.dump(built, open(f'uploads/{name}.built.json', 'w'), indent=1)
print('wrote', name)

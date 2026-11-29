# The Flower Thief: finishing on GitHub

`build.sh` makes the finished film from the Kaggle picture parts, so the Upload to YouTube button
never needs a copy from anywhere else. It is the master copy of the finishing step: change the
opening, titles or grade in `scripts/post.py` here, and the sound by replacing `mix.flac`.

- `scripts/post.py`, `scripts/titles.py`: opening light and ident, ending titles, grade, grain,
  the puddle reflection. Copied from the film's workspace, with the font path made relative.
- `final_events.json`: frame timings from `final.py` (opening, end fade, sun track, mirror frames).
- `fonts/Caveat.ttf` (SIL Open Font License, `fonts/Caveat-OFL.txt`).
- `mix.flac`: the final sound (48 kHz stereo, -14 LUFS), from `mix.py`. Replace it with the
  approved mix before uploading.

Upload details go in `uploads/flower-thief.yml`, written once the film is approved.

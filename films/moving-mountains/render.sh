#!/usr/bin/env bash
# Draw The Old Man Who Moved Mountains on this machine (a GitHub Actions or Kaggle CPU): every frame, then the cover and captions.
# Env: RENDER_OUT (folder for moving-mountains.mp4 (picture only), cover.jpg, cover.png, moving-mountains.en.srt); WORK (scratch);
# SAMPLE_FRAMES (optional: only the first N frames, to time a sample).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="${WORK:?}/mm-render"
rm -rf "$S"
mkdir -p "$S/fonts" "${RENDER_OUT:?}"
cp "$HERE"/src/*.py "$HERE"/src/*.json "$S"/
# Kalam (SIL OFL), checked by sha256: the same files the earlier Wisdom Tales use.
python3 - "$S/fonts" <<'PY'
import hashlib, sys, urllib.request
FONTS = {'Kalam-Regular.ttf': '57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b',
         'Kalam-Bold.ttf': '2f6576601db015d4f6c08678120277fc8510b98c06e932ce7a6a9cbff4cbdded'}
for name, sha in FONTS.items():
    data = urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/' + name).read()
    if hashlib.sha256(data).hexdigest() != sha:
        sys.exit('font %s does not match' % name)
    open(sys.argv[1] + '/' + name, 'wb').write(data)
print('fonts ready')
PY
cd "$S"
if [ -n "${SAMPLE_FRAMES:-}" ]; then export TP_TEST="$SAMPLE_FRAMES"; fi
TP_OUT="$RENDER_OUT" PYTHONUNBUFFERED=1 python3 kmain.py
ls -la "$RENDER_OUT"

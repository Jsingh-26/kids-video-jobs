#!/usr/bin/env bash
# Draw The Last Journey to Maghar on this machine (the GitHub Actions CPU runner): the same source and
# the same kmain.py that the Kaggle notebook runs, so the picture should match the Kaggle render.
# Called by tools/youtube_upload.py when uploads/<video>.yml has video.render.
# Env: SAMPLE_FRAMES (optional: draw only the first N frames, to time a sample),
# RENDER_OUT, the folder to write wisdom-maghar.mp4 (picture only), cover.jpg and
# wisdom-maghar.en.srt into; WORK, a scratch folder.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="${WORK:?}/mg-render"
rm -rf "$S"
mkdir -p "$S/fonts" "${RENDER_OUT:?}"
cp "$HERE"/src/* "$S"/
# Kalam (SIL OFL), checked by sha256: the same three files the Kaggle notebook downloads.
python3 - "$S/fonts" <<'PY'
import hashlib, sys, urllib.request
FONTS = {'Kalam-Regular.ttf': '57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b',
         'Kalam-Bold.ttf': '2f6576601db015d4f6c08678120277fc8510b98c06e932ce7a6a9cbff4cbdded',
         'Kalam-Light.ttf': '2b8f2c0208d397a1823688783da3317d6af18ea007a9a1b56ddb17e27820507e'}
for name, sha in FONTS.items():
    data = urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/' + name).read()
    if hashlib.sha256(data).hexdigest() != sha:
        sys.exit('font %s does not match' % name)
    open(sys.argv[1] + '/' + name, 'wb').write(data)
print('fonts ready')
PY
cd "$S"
if [ -n "${SAMPLE_FRAMES:-}" ]; then export MG_TEST="$SAMPLE_FRAMES"; fi
MG_OUT="$RENDER_OUT" PYTHONUNBUFFERED=1 python3 kmain.py
rm -rf "$S/render"
ls -la "$RENDER_OUT"

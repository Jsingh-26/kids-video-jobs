#!/usr/bin/env bash
# Finish "The Talkative Tortoise" on the GitHub runner, for the Upload to YouTube button.
# Takes the picture rendered on Kaggle (kaggle/talkative-tortoise), puts the approved sound mix
# (mix.flac) on it the same way the approved cut was made, then checks the result against the
# approved cut (scripts/match.py with ref_fingerprint.npz) and stops if it differs.
# Env from tools/youtube_upload.py: PARTS (download folder), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ -f "$here/mix.flac" ] || { echo "::error::films/talkative-tortoise/mix.flac (the approved sound mix) is missing"; exit 1; }
set -- $PARTS
[ "$#" -eq 1 ] || { echo "::error::expected 1 Kaggle part, got $#"; exit 1; }
mapfile -t found < <(find "$1" -maxdepth 2 -name '*.mp4' -type f | sort)
[ "${#found[@]}" -eq 1 ] || { echo "::error::expected one mp4 in the Kaggle output, found ${#found[@]}"; exit 1; }
ffmpeg -v error -y -i "${found[0]}" -i "$here/mix.flac" -map 0:v -map 1:a -c:v libx264 -preset medium \
  -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
python3 "$here/scripts/match.py" "$OUT" "$here/ref_fingerprint.npz"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"

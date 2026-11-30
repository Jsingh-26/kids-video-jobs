#!/usr/bin/env bash
# Finish "The Flower Thief" on the GitHub runner, for the Upload to YouTube button.
# Takes the three Kaggle picture parts, adds the Glow Films opening, the ending titles, the
# grade and grain (scripts/post.py), then puts the final sound mix (mix.flac) on it.
# Env from tools/youtube_upload.py: PARTS (download folders, part 1 first), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ -f "$here/mix.flac" ] || { echo "::error::films/flower-thief/mix.flac (the approved sound mix) is missing"; exit 1; }
parts=()
for d in $PARTS; do
  mapfile -t found < <(find "$d" -maxdepth 2 -name '*.mp4' -type f | sort)
  if [ "${#found[@]}" -ne 1 ]; then
    echo "::error::expected one mp4 in $(basename "$d"), found ${#found[@]}"; exit 1
  fi
  parts+=("${found[0]}")
done
# parts 1-3 are the film; an optional 4th Kaggle part (flower-thief-part4) holds the re-rendered shots.
# Without it, the same shots come from patch/ in this folder, when that is present.
patch=()
if [ "${#parts[@]}" -eq 4 ]; then
  pj="$(find "$(dirname "${parts[3]}")" -maxdepth 2 -name '*-frames.json' | head -1)"
  [ -n "$pj" ] || { echo "::error::part 4 has no frames list (flower-thief-part4-frames.json)"; exit 1; }
  patch=(--patch "${parts[3]}" --patch-frames "$pj"); parts=("${parts[@]:0:3}")
elif [ -f "$here/patch/flower-thief-part4.mp4" ]; then
  patch=(--patch "$here/patch/flower-thief-part4.mp4" --patch-frames "$here/patch/flower-thief-part4-frames.json")
fi
[ "${#parts[@]}" -eq 3 ] || { echo "::error::expected 3 parts, got ${#parts[@]}"; exit 1; }
mkdir -p "$WORK/post"
python3 "$here/scripts/post.py" --parts "${parts[@]}" "${patch[@]}" --work "$WORK/post" --out "$WORK/picture.mp4"
rm -rf "$WORK/post"
ffmpeg -v error -y -i "$WORK/picture.mp4" -i "$here/mix.flac" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"

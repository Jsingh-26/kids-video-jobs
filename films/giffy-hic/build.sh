#!/usr/bin/env bash
# Finish "Giffy in HIC!" (Glow Films, 3D Short) on the GitHub runner, for the Upload to YouTube button.
# The Kaggle notebooks giffy-hic-part1..4 give the picture in four parts (1080x1920, 30 fps, overlays in).
# Here: check every part is whole, join them, and add the approved Shorts sound mix (audio/music_short.flac:
# -16 LUFS, LRA under 7, true peak under -2 dBTP, made for phones and earphones, Jaspreet Dec 2).
# Env from tools/youtube_upload.py: PARTS (download folders, in order), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
want=(405 405 405 405)
list="$WORK/parts.txt"; : > "$list"
i=0; total=0
for d in $PARTS; do
  i=$((i + 1))
  miss="$(find "$d" -maxdepth 2 -name "giffy-hic-part$i-missing.txt" | head -1)"
  [ -z "$miss" ] || { echo "::error::Part $i is missing frames: $(head -c 300 "$miss")"; exit 1; }
  pic="$(find "$d" -maxdepth 2 -name "giffy-hic-part$i.mp4" -type f | head -1)"
  [ -n "$pic" ] || { echo "::error::giffy-hic-part$i.mp4 not in the Kaggle output"; exit 1; }
  n="$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$pic")"
  wh="$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$pic")"
  echo "part $i: $n frames, $wh"
  [ "$n" = "${want[$((i - 1))]}" ] || { echo "::error::Part $i has $n frames, expected ${want[$((i - 1))]}"; exit 1; }
  [ "$wh" = "1080x1920" ] || { echo "::error::Part $i is $wh, expected 1080x1920"; exit 1; }
  echo "file '$pic'" >> "$list"; total=$((total + n))
done
[ "$i" = 4 ] || { echo "::error::Expected 4 Kaggle parts, got $i"; exit 1; }
ffmpeg -v error -y -f concat -safe 0 -i "$list" -c copy "$WORK/picture.mp4"
ffmpeg -v error -y -i "$WORK/picture.mp4" -i "$here/audio/music_short.flac" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "Finished film: $total frames, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"
ffmpeg -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|LRA:|Peak:" || true

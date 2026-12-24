#!/usr/bin/env bash
# Finish "Giffy in HIC!" (Glow Films, 3D Short) on the GitHub runner, for the Upload to YouTube button.
# The picture comes in four quarters of 405 frames (1080x1920, 30 fps, overlays in), all from the same build
# and the same encoding: parts 1-3 from the Kaggle notebooks giffy-hic-part1..3 (PARTS), and part 4 from the
# free public runners (glow-render film giffy-hic-p4, ten pieces of about 41 frames, collected to branch
# renders/giffy-hic-p4-public by "Collect a public render").
# Here: check every quarter is whole, join them, and add the approved Shorts sound mix (audio/music_short.flac:
# -16 LUFS, LRA under 7, true peak under -2 dBTP, made for phones and earphones, Jaspreet Dec 2).
# Env from tools/youtube_upload.py: PARTS (download folders, in order), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1" | head -1 | tr -dc 0-9; }
size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0:s=x "$1" | head -1 | sed "s/x*$//"; }
list="$WORK/parts.txt"; : > "$list"
i=0; total=0
for d in $PARTS; do
  i=$((i + 1))
  miss="$(find "$d" -maxdepth 2 -name "giffy-hic-part$i-missing.txt" | head -1)"
  [ -z "$miss" ] || { echo "::error::Kaggle part $i is missing frames: $(head -c 300 "$miss")"; exit 1; }
  pic="$(find "$d" -maxdepth 2 -name "giffy-hic-part$i.mp4" -type f | head -1)"
  [ -n "$pic" ] || { echo "::error::giffy-hic-part$i.mp4 not in the Kaggle output"; exit 1; }
  n="$(count "$pic")"; wh="$(size "$pic")"
  echo "Kaggle part $i: $n frames, $wh"
  [ "$n" = 405 ] || { echo "::error::Kaggle part $i has $n frames, expected 405"; exit 1; }
  [ "$wh" = "1080x1920x30/1" ] || { echo "::error::Kaggle part $i is $wh, expected 1080x1920 at 30 fps"; exit 1; }
  echo "file '$pic'" >> "$list"; total=$((total + n))
done
[ "$i" = 3 ] || { echo "::error::Expected 3 Kaggle parts, got $i"; exit 1; }
# Part 4: the ten pieces rendered on the public runners (collected, decrypted and checked by Collect a public render).
p4="$WORK/p4"; mkdir -p "$p4"
git -C "$root" fetch -q --depth 1 origin renders/giffy-hic-p4-public
n4=0
for k in $(seq 1 10); do
  f="$p4/giffy-hic-part$k.mp4"
  git -C "$root" show "FETCH_HEAD:giffy-hic-part$k.mp4" > "$f" || { echo "::error::piece $k of part 4 not on renders/giffy-hic-p4-public"; exit 1; }
  if git -C "$root" cat-file -e "FETCH_HEAD:giffy-hic-part$k-missing.txt" 2>/dev/null; then echo "::error::piece $k of part 4 is missing frames"; exit 1; fi
  n="$(count "$f")"; wh="$(size "$f")"
  [ "$wh" = "1080x1920x30/1" ] || { echo "::error::part 4 piece $k is $wh, expected 1080x1920 at 30 fps"; exit 1; }
  echo "file '$f'" >> "$list"; n4=$((n4 + n))
done
echo "Part 4 (public runners): $n4 frames in 10 pieces"
[ "$n4" = 405 ] || { echo "::error::part 4 has $n4 frames, expected 405"; exit 1; }
total=$((total + n4))
ffmpeg -v error -y -f concat -safe 0 -i "$list" -c copy "$WORK/picture.mp4"
ffmpeg -v error -y -i "$WORK/picture.mp4" -i "$here/audio/music_short.flac" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "Finished film: $total frames, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"
ffmpeg -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E "I:|LRA:|Peak:" || true

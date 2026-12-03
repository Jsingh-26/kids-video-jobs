#!/usr/bin/env bash
# Finish You Are My World: the sound mix (narration, "Ishikari Lore" by Kevin MacLeod, CC0/PD effects) on the drawn
# picture, then the vertical teaser cut from the same film. Env: PARTS (folder holding ganesha.mp4, cover.jpg,
# ganesha.en.srt from render.sh), WORK (scratch), OUT (the finished film), TEASER_OUT (Short 1, which is also its Reel),
# TEASER2_OUT (Short 2: the brother who lost, for the next day).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'ganesha.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::ganesha.mp4 not in the render output"; exit 1; }
for f in cover.jpg ganesha.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-ishikari-lore.mp3.part* > "$a/ishikari.mp3"
# effects (licences in films/ganesha/CREDITS.md)
git -C "$root" fetch -q --depth 1 origin sfx/cat-c
git -C "$root" show FETCH_HEAD:ambience/commons-Birds-singing-in-garden.ogg > "$a/sfx/birds.ogg"
git -C "$root" fetch -q --depth 1 origin sfx/same-people
git -C "$root" show FETCH_HEAD:gravel/commons-Walking-on-gravel-38827.ogg > "$a/sfx/gravel.ogg"
git -C "$root" fetch -q --depth 1 origin sfx/shiva-parvati
git -C "$root" show FETCH_HEAD:mountain-wind/oga-wind-whoosh-loop--wind-woosh-loop.ogg > "$a/sfx/wind.ogg"
git -C "$root" show FETCH_HEAD:temple-bell/commons-Bell-ring.flac > "$a/sfx/bell.flac"
git -C "$root" show FETCH_HEAD:singing-bowl/commons-SingingBowl1.ogg > "$a/sfx/bowl.ogg"
BED_OUT="$a/bed.wav" python3 "$here/mix_gk.py" "$root/audio/wisdom-ganesha.wav" "$a/ishikari.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/ganesha.jpg"
cp "$d/ganesha.en.srt" "$root/uploads/ganesha.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
if [ -n "${TEASER_OUT:-}" ]; then
  T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
  cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/gk-render/fonts" "$T/fonts"
  ( cd "$T" && PYTHONUNBUFFERED=1 python3 teaser_gk.py "$a/final.wav" "$a/bed.wav" "$TEASER_OUT" )
  ffmpeg -nostdin -hide_banner -i "$TEASER_OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
  echo "Teaser: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TEASER_OUT") s"
fi
if [ -n "${TEASER2_OUT:-}" ]; then
  ( cd "$T" && TEASER_PLAN=2 PYTHONUNBUFFERED=1 python3 teaser_gk.py "$a/final.wav" "$a/bed.wav" "$TEASER2_OUT" )
  ffmpeg -nostdin -hide_banner -i "$TEASER2_OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
  echo "Teaser 2: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TEASER2_OUT") s"
fi

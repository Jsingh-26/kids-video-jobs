#!/usr/bin/env bash
# Finish You Get How You See: the sound mix (narration, "Nu Flute" by Kevin MacLeod, CC0/PD effects) on the drawn
# picture, then the vertical teaser cut from the same film. Env: PARTS (folder holding same-people.mp4, cover.jpg,
# same-people.en.srt from render.sh), WORK (scratch), OUT (the finished film). Also writes TEASER_OUT (YouTube Short, "Subscribe for more") and TEASER_REEL_OUT (Instagram Reel, "Follow for more") if set.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'same-people.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::same-people.mp4 not in the render output"; exit 1; }
for f in cover.jpg same-people.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-nu-flute.mp3.part* > "$a/nu-flute.mp3"
# effects (licences in films/same-people/CREDITS.md): birds from branch sfx/cat-c; gravel, market, crickets from sfx/same-people
git -C "$root" fetch -q --depth 1 origin sfx/cat-c
git -C "$root" show FETCH_HEAD:ambience/commons-Birds-singing-in-garden.ogg > "$a/sfx/birds.ogg"
git -C "$root" fetch -q --depth 1 origin sfx/same-people
git -C "$root" show FETCH_HEAD:gravel/commons-Walking-on-gravel-38827.ogg > "$a/sfx/gravel.ogg"
git -C "$root" show FETCH_HEAD:market/oga-crowd-shoutingspeaking-ambience--crowd_shouting_0.ogg > "$a/sfx/market.ogg"
git -C "$root" show FETCH_HEAD:evening/oga-crickets-ambient-noise-loopable--crickets_1.mp3 > "$a/sfx/crickets.mp3"
BED_OUT="$a/bed.wav" python3 "$here/mix_tp.py" "$root/audio/wisdom-same-people.wav" "$a/nu-flute.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/same-people.jpg"
cp "$d/same-people.en.srt" "$root/uploads/same-people.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
if [ -n "${TEASER_OUT:-}" ]; then
  T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
  cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/tp-render/fonts" "$T/fonts"
  ( cd "$T" && PYTHONUNBUFFERED=1 python3 teaser_tp.py "$a/final.wav" "$a/bed.wav" "$TEASER_OUT" ${TEASER_REEL_OUT:+"$TEASER_REEL_OUT"} )
  echo "Teaser: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TEASER_OUT") s"
fi

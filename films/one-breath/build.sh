#!/usr/bin/env bash
# Finish One Breath Apart: the sound mix (narration, "Ishikari Lore" by Kevin MacLeod, CC0/PD effects picked in
# sfx-picks.txt) on the drawn picture, then the two vertical Shorts cut from the same film.
# Env: PARTS (folder holding one-breath.mp4, cover.jpg, one-breath.en.srt from render.sh), WORK (scratch), OUT (the
# finished film); TEASER_OUT and TEASER2_OUT (the two Shorts) if set.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'one-breath.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::one-breath.mp4 not in the render output"; exit 1; }
for f in cover.jpg one-breath.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-ishikari-lore.mp3.part* > "$a/music.mp3"
# effects (licences in films/one-breath/CREDITS.md): "stem branch path [effect]" per line
while read -r stem br path rev; do
  [ -z "$stem" ] || [ "${stem:0:1}" = "#" ] && continue
  ext="${path##*.}"
  git -C "$root" fetch -q --depth 1 origin "$br"
  git -C "$root" show "FETCH_HEAD:$path" > "$a/sfx/raw-$stem.$ext"
  case "${rev:-}" in
    reverse) ffmpeg -v error -y -i "$a/sfx/raw-$stem.$ext" -af areverse "$a/sfx/$stem.wav" ;;
    # the slow slide home: half speed, a little lower, so a knife's sheathing becomes a long blade's
    slow) ffmpeg -v error -y -i "$a/sfx/raw-$stem.$ext" -af "asetrate=44100*0.82,aresample=48000,atempo=0.62" "$a/sfx/$stem.wav" ;;
    # bristles on dry earth: slowed and darkened so the scrubbing reads as a soft broom
    broom) ffmpeg -v error -y -i "$a/sfx/raw-$stem.$ext" -af "atempo=0.75,lowpass=f=2600,highpass=f=180" "$a/sfx/$stem.wav" ;;
    *) mv "$a/sfx/raw-$stem.$ext" "$a/sfx/$stem.$ext" ;;
  esac
done < "$here/sfx-picks.txt"
rm -f "$a"/sfx/raw-*
ls "$a/sfx"
BED_OUT="$a/bed.wav" python3 "$here/mix_hh.py" "$root/audio/wisdom-one-breath.wav" "$a/music.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/one-breath.jpg"
cp "$d/one-breath.en.srt" "$root/uploads/one-breath.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
if [ -n "${TEASER_OUT:-}" ]; then
  T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
  cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/hh-render/fonts" "$T/fonts"
  # the Shorts' sound: the same compressor + -16 LUFS mobile mix as the earlier Reels (Jaspreet, Dec 2: nothing bursts)
  ( cd "$T" && PYTHONUNBUFFERED=1 python3 teaser_hh.py "$a/final.wav" "$a/bed.wav" "$T/t1.mp4" ${TEASER2_OUT:+"$T/t2.mp4"} )
  for pair in "t1.mp4:$TEASER_OUT" ${TEASER2_OUT:+"t2.mp4:$TEASER2_OUT"}; do
    src="$T/${pair%%:*}"; dst="${pair#*:}"
    ffmpeg -v error -y -i "$src" -c:v copy -af "acompressor=threshold=-24dB:ratio=3:attack=10:release=200,loudnorm=I=-16:TP=-2.4:LRA=7" \
      -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$dst"
    echo "Short $dst: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$dst") s"
  done
fi

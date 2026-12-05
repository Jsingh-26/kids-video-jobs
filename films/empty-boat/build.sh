#!/usr/bin/env bash
# Finish The Empty Boat: the sound mix (narration, "Ishikari Lore" by Kevin MacLeod, CC0 effects) on the drawn
# picture, then the two vertical Shorts cut from the same film. Env: PARTS (folder holding empty-boat.mp4, cover.jpg,
# empty-boat.en.srt from render.sh), WORK (scratch), OUT (the finished film), TEASER_OUT / TEASER2_OUT
# (Shorts 1-2, each also its Reel: Wed Dec 16 7:30 PM, Thu Dec 17 6:30 PM IST).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'empty-boat.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::empty-boat.mp4 not in the render output"; exit 1; }
for f in cover.jpg empty-boat.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-ishikari-lore.mp3.part* > "$a/music.mp3"
# effects (licences in films/empty-boat/CREDITS.md)
g() { git -C "$root" fetch -q --depth 1 origin "$1" && git -C "$root" show "FETCH_HEAD:$2" > "$a/sfx/$3"; }
g sfx/cat-b splash/oga-40-cc0-water-splash-slime-sfx--loop_water_02.ogg lap.ogg
g sfx/cat-b splash/oga-skippy-fish-water-sound-collection--swim.ogg dip.ogg
g sfx/cat-b crate-knock/oga-75-cc0-breaking-falling-hit-sfx--bfh1_wood_hit_02.ogg knock.ogg
g sfx/cat-b pot-thoonk/commons-Chiming-pottery-02.ogg clink.ogg
g sfx/cat-b pot-clonk/oga-100-cc0-sfx--pot_01.ogg clunk.ogg
g sfx/cat-a slurp/oga-rpg-sound-pack--bottle.wav glug.wav
g sfx/cat-b creak/oga-50-rpg-sound-effects--creak3.ogg creak.ogg
g sfx/cat-b creak/oga-50-rpg-sound-effects--creak2.ogg ropecreak.ogg
g sfx/cat-b pot-clonk/oga-100-cc0-sfx--wooden_01.ogg bump.ogg
g sfx/cat-b pot-clonk/oga-100-cc0-sfx--wooden_03.ogg tap.ogg
g sfx/cues scritch/oga-nhfea-sound--as_h_breath.wav breath.wav
BED_OUT="$a/bed.wav" python3 "$here/mix_eb.py" "$root/audio/wisdom-empty-boat.wav" "$a/music.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/empty-boat.jpg"
cp "$d/empty-boat.en.srt" "$root/uploads/empty-boat.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/eb-render/fonts" "$T/fonts"
for k in 1 2; do
  var="TEASER${k}_OUT"; [ "$k" = 1 ] && var=TEASER_OUT
  out="${!var:-}"; [ -n "$out" ] || continue
  ( cd "$T" && TEASER_PLAN=$k PYTHONUNBUFFERED=1 python3 teaser_eb.py "$a/final.wav" "$a/bed.wav" "$T/raw$k.mp4" )
  # Shorts loudness for phones and earphones (Glow Films rule, Dec 2): gentle compression, then -16 LUFS, LRA 7, TP -2.4
  ffmpeg -v error -y -i "$T/raw$k.mp4" -c:v copy -af "acompressor=threshold=-24dB:ratio=2:attack=20:release=250,loudnorm=I=-16:TP=-2.4:LRA=7,aresample=48000" \
    -c:a aac -b:a 256k -movflags +faststart "$out"
  ffmpeg -nostdin -hide_banner -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
  echo "Short $k: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out") s"
done

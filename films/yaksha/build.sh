#!/usr/bin/env bash
# Finish Which Brother Would You Save?: the sound mix (narration, "Dhaka" by Kevin MacLeod, CC0 effects) on the drawn
# picture, then the two vertical Shorts cut from the same film. Env: PARTS (folder holding yaksha.mp4, cover.jpg,
# yaksha.en.srt from render.sh), WORK (scratch), OUT (the finished film), TEASER_OUT / TEASER2_OUT
# (Short 1 = Instagram Reel Mon Dec 21 7:30 PM IST; Short 2 = YouTube Short Tue Dec 22 6:30 PM IST).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'yaksha.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::yaksha.mp4 not in the render output"; exit 1; }
for f in cover.jpg yaksha.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-dhaka.mp3.part* > "$a/music.mp3"
# effects (licences in films/yaksha/CREDITS.md)
g() { git -C "$root" fetch -q --depth 1 origin "$1" && git -C "$root" show "FETCH_HEAD:$2" > "$a/sfx/$3"; }
g sfx/cat-b splash/oga-40-cc0-water-splash-slime-sfx--loop_water_02.ogg lap.ogg
g sfx/cat-b splash/oga-skippy-fish-water-sound-collection--swim.ogg dip.ogg
g sfx/cat-b creak/oga-50-rpg-sound-effects--footstep00.ogg step.ogg
g sfx/same-people gravel/oga-water-splash-and-sand-footsteps--sand_footsteps_0.mp3 run.mp3
g sfx/catalog crate-knock/oga-75-cc0-breaking-falling-hit-sfx--bfh1_falling_01.ogg thud.ogg
g sfx/cat-b crate-knock/oga-75-cc0-breaking-falling-hit-sfx--bfh1_wood_hit_01.ogg staff.ogg
g sfx/shiva-parvati mountain-wind/oga-wind-whoosh-loop--wind-woosh-loop.ogg wind.ogg
g sfx/cat-c ambience/commons-Birds-singing-in-garden.ogg birds.ogg
g sfx/same-people evening/oga-crickets-ambient-noise-loopable--crickets_1.mp3 insects.mp3
BED_OUT="$a/bed.wav" python3 "$here/mix_yk.py" "$root/audio/wisdom-yaksha.wav" "$a/music.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/yaksha.jpg"
cp "$d/yaksha.en.srt" "$root/uploads/yaksha.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/yk-render/fonts" "$T/fonts"
for k in 1 2; do
  var="TEASER${k}_OUT"; [ "$k" = 1 ] && var=TEASER_OUT
  out="${!var:-}"; [ -n "$out" ] || continue
  ( cd "$T" && TEASER_PLAN=$k PYTHONUNBUFFERED=1 python3 teaser_yk.py "$a/final.wav" "$a/bed.wav" "$T/raw$k.mp4" )
  # Shorts loudness for phones and earphones (Glow Films rule, Dec 2): gentle compression, then -16 LUFS, LRA 7, TP -2.4
  ffmpeg -v error -y -i "$T/raw$k.mp4" -c:v copy -af "acompressor=threshold=-24dB:ratio=2:attack=20:release=250,loudnorm=I=-16:TP=-2.4:LRA=7,aresample=48000" \
    -c:a aac -b:a 256k -movflags +faststart "$out"
  ffmpeg -nostdin -hide_banner -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
  echo "Short $k: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out") s"
done

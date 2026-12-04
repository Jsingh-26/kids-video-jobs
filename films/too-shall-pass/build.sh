#!/usr/bin/env bash
# Finish This Too Shall Pass: the sound mix (narration, "Dhaka" by Kevin MacLeod, CC0/PD effects) on the drawn picture,
# then the three vertical Shorts cut from the same film. Env: PARTS (folder holding too-shall-pass.mp4, cover.jpg,
# too-shall-pass.en.srt from render.sh), WORK (scratch), OUT (the finished film), TEASER_OUT / TEASER2_OUT / TEASER3_OUT
# (Shorts 1-3, each also its Reel: Fri 7:30 PM, Sat 6:30 PM, Sun 6:30 PM IST).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'too-shall-pass.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::too-shall-pass.mp4 not in the render output"; exit 1; }
for f in cover.jpg too-shall-pass.en.srt; do [ -f "$d/$f" ] || { echo "::error::$f not in the render output"; exit 1; }; done
pip install -q soundfile pyloudnorm scipy numpy pillow
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-dhaka.mp3.part* > "$a/dhaka.mp3"
# effects (licences in films/too-shall-pass/CREDITS.md)
g() { git -C "$root" fetch -q --depth 1 origin "$1" && git -C "$root" show "FETCH_HEAD:$2" > "$a/sfx/$3"; }
g sfx/cat-c ambience/commons-Birds-singing-in-garden.ogg birds.ogg
g sfx/same-people gravel/commons-Walking-on-gravel-38827.ogg gravel.ogg
g sfx/same-people market/oga-crowd-shoutingspeaking-ambience--crowd_shouting_0.ogg crowd.ogg
g sfx/shiva-parvati mountain-wind/oga-wind-whoosh-loop--wind-woosh-loop.ogg wind.ogg
g sfx/heaven-hell sheath/oga-fantasy-sound-effects-tinysized-sfx--metal-hammer-hit-01.wav hammer.wav
g sfx/too-shall-pass tink/oga-4-metal-dingsrings--ding.2.ogg tink.ogg
g sfx/too-shall-pass fire/oga-fireplace-sound-loop--fire.wav fire.wav
g sfx/too-shall-pass drums/commons-B-ben-obr-czowy-uderzenia-czone.flac drums.flac
g sfx/too-shall-pass cheer/oga-applause-in-a-large-hall-or-church--applause-clapping-church-crowd-immersive.wav applause.wav
g sfx/too-shall-pass hooves/oga-horse-trotting--trot.ogg trot.ogg
BED_OUT="$a/bed.wav" python3 "$here/mix_ts.py" "$root/audio/wisdom-too-shall-pass.wav" "$a/dhaka.mp3" "$a/sfx" "$a/final.wav"
# picture is a near-lossless master; encode once for upload
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/too-shall-pass.jpg"
cp "$d/too-shall-pass.en.srt" "$root/uploads/too-shall-pass.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"
T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T"
cp "$here"/src/*.py "$here"/src/*.json "$T"/ && cp -r "$WORK/ts-render/fonts" "$T/fonts"
for k in 1 2 3; do
  var="TEASER${k}_OUT"; [ "$k" = 1 ] && var=TEASER_OUT
  out="${!var:-}"; [ -n "$out" ] || continue
  ( cd "$T" && TEASER_PLAN=$k PYTHONUNBUFFERED=1 python3 teaser_ts.py "$a/final.wav" "$a/bed.wav" "$T/raw$k.mp4" )
  # Shorts loudness for phones and earphones (Glow Films rule, Dec 2): gentle compression, then -16 LUFS, LRA 7, TP -2.4
  ffmpeg -v error -y -i "$T/raw$k.mp4" -c:v copy -af "acompressor=threshold=-24dB:ratio=2:attack=20:release=250,loudnorm=I=-16:TP=-2.4:LRA=7,aresample=48000" \
    -c:a aac -b:a 256k -movflags +faststart "$out"
  ffmpeg -nostdin -hide_banner -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
  echo "Short $k: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out") s"
done

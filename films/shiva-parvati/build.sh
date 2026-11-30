#!/usr/bin/env bash
# Finish "What Do You See?" (Wisdom Tales, Shiva and Parvati) on the GitHub runner.
# The Kaggle notebook shiva-parvati-part1 gives the picture (shiva-parvati.mp4, no sound), the thumbnail
# (cover.jpg) and the captions (shiva-parvati.en.srt). Here: make the sound mix (mix_sp.py) from the
# narration, music and effects in this repo, put it on the picture, and place the thumbnail and captions
# where uploads/shiva-parvati.yml expects them.
# Env from tools/youtube_upload.py: PARTS (download folder), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'shiva-parvati.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::shiva-parvati.mp4 not in the Kaggle output"; exit 1; }
for f in cover.jpg shiva-parvati.en.srt; do
  [ -f "$d/$f" ] || { echo "::error::$f not in the Kaggle output"; exit 1; }
done
pip install -q soundfile pyloudnorm
a="$WORK/audio"; mkdir -p "$a"
cat "$root"/music/km-ishikari-lore.mp3.part* > "$a/ishikari.mp3"
echo "ishikari.mp3 $(stat -c %s "$a/ishikari.mp3") bytes"
ffmpeg -v error -y -i "$a/ishikari.mp3" -ar 48000 -ac 2 -c:a pcm_s16le "$a/music48.wav"
ffmpeg -v error -y -i "$root/audio/wisdom-shiva-parvati.wav" -ar 48000 -ac 1 -c:a pcm_s16le "$a/narr48.wav"
# effects: the four picks from branch sfx/shiva-parvati (sfx-fetch run 46327941067; licences in CREDITS of
# the film), decoded to 48 kHz stereo exactly as the approved mix used them
git -C "$root" fetch -q --depth 1 origin sfx/shiva-parvati
mkdir -p "$a/sfx"
while read -r name src frames sum; do
  git -C "$root" show "FETCH_HEAD:$src" > "$a/sfx/src_$name"
  ffmpeg -nostdin -v error -y -i "$a/sfx/src_$name" -ar 48000 -ac 2 -c:a pcm_s16le "$a/sfx/$name.wav"
  got=$(python3 -c "import soundfile as s,sys;print(s.info(sys.argv[1]).frames)" "$a/sfx/$name.wav")
  [ "$got" = "$frames" ] || { echo "::error::effect $name has $got frames, expected $frames"; exit 1; }
  pcm=$(ffmpeg -nostdin -v error -i "$a/sfx/$name.wav" -f s16le - | sha256sum | cut -c1-64)
  [ "$pcm" = "$sum" ] || echo "::warning::effect $name decodes slightly differently here than in the approved mix ($pcm)"
done <<'LIST'
mountain-wind-loop mountain-wind/oga-wind-whoosh-loop--wind-woosh-loop.ogg 286046 98ace9fc2d951e53125f5c781ad2676cd522b3372a3f03165b9879c48c92cf02
singing-bowl-1 singing-bowl/commons-SingingBowl1.ogg 614468 80dadbff0bda4628a833f1ead44ed8c841a6de011f9f95503456b0a0681753c4
stream-1-trickle stream/commons-363120-fractalstudios-water-trickle.wav 1578354 499f9216ead783671b7deef6016de49d708e5c204828dffb91afc4b5b81b7c76
temple-bell-1 temple-bell/commons-Bell-ring.flac 144000 8131004c24f70e831bc3dc83d9251f9fadc8576b6da963b8187a749758340d72
LIST
(cd "$here" && python3 mix_sp.py "$a/narr48.wav" "$a/music48.wav" "$a/sfx" "$a/final.wav")
# picture from Kaggle is a near-lossless master; encode once for upload (stays under 100 MB)
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -tune animation \
  -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/shiva-parvati.jpg"
cp "$d/shiva-parvati.en.srt" "$root/uploads/shiva-parvati.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s, $(stat -c %s "$OUT") bytes"

#!/usr/bin/env bash
# Finish "The Last Journey to Maghar" (Wisdom Tales) on the GitHub runner, for the Upload to YouTube button.
# The Kaggle notebook kids-wisdom-maghar gives the picture (wisdom-maghar.mp4), the thumbnail and the captions.
# Here: make the approved sound mix (mix.py) from the narration and music in this repo, put it on the picture,
# and place the thumbnail and captions where uploads/wisdom-maghar.yml expects them.
# Env from tools/youtube_upload.py: PARTS (download folder), WORK, OUT.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
d="$PARTS"
pic="$(find "$d" -maxdepth 2 -name 'wisdom-maghar.mp4' -type f | head -1)"
[ -n "$pic" ] || { echo "::error::wisdom-maghar.mp4 not in the Kaggle output"; exit 1; }
for f in cover.jpg wisdom-maghar.en.srt; do
  [ -f "$d/$f" ] || { echo "::error::$f not in the Kaggle output"; exit 1; }
done
pip install -q soundfile pyloudnorm
a="$WORK/audio"; mkdir -p "$a"
cat "$root"/music/km-dhaka.mp3.part* > "$a/dhaka.mp3"
cat "$root"/music/km-meditation-impromptu-02.mp3.part* > "$a/mi02.mp3"
echo "dhaka.mp3 $(stat -c %s "$a/dhaka.mp3") bytes, mi02.mp3 $(stat -c %s "$a/mi02.mp3") bytes"
ffmpeg -v error -y -i "$a/dhaka.mp3" -ar 48000 -ac 2 "$a/dhaka48.wav"
ffmpeg -v error -y -i "$a/mi02.mp3" -ar 48000 -ac 2 "$a/mi02_48.wav"
ffmpeg -v error -y -i "$root/audio/wisdom-maghar.wav" -ar 48000 -ac 1 "$a/narr48.wav"
python3 "$here/mix.py" "$a/narr48.wav" "$a/dhaka48.wav" "$a/mi02_48.wav" "$a/final.wav"
ffmpeg -v error -y -i "$pic" -i "$a/final.wav" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
cp "$d/cover.jpg" "$root/uploads/wisdom-maghar.jpg"
cp "$d/wisdom-maghar.en.srt" "$root/uploads/wisdom-maghar.en.srt"
echo "Finished film: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"

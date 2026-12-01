#!/bin/sh
# Draft preview: 2D overlay on the 30 fps Cycles frames, then encode with the TEMP sound mix.
# usage: make_preview.sh RENDER_DIR WORK_DIR OUT.mp4 TEMP_MIX.wav
set -e
R=$1; W=$2; OUT=$3; MIX=$4
cd "$(dirname "$0")"
python3 overlay.py "$R" "$W/ov" "$R/f00236.png" 0.306 0.593 2
# overlay writes f00000, f00002, ... ; ffmpeg reads them in order at 30 fps
ffmpeg -y -v error -framerate 30 -pattern_type glob -i "$W/ov/f*.png" -i "$MIX" \
  -c:v libx264 -pix_fmt yuv420p -crf 20 -preset medium -c:a aac -b:a 160k -shortest \
  -vf "drawtext=text='DRAFT preview, low-res, temp sound':x=10:y=h-24:fontsize=14:fontcolor=white@0.8:box=1:boxcolor=black@0.35" \
  "$OUT"
echo "wrote $OUT"

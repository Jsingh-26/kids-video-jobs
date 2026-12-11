#!/usr/bin/env bash
# AI Workflows Academy pilot "One Click PowerPoint Deck": drawn in Python on the Actions runner.
# Writes $RENDER_OUT/final.mp4 (1920x1080, 30 fps, AAC, -14 LUFS). Needs ffmpeg, numpy, pillow (installed by the
# Upload workflow) plus pygments and soundfile.
set -euo pipefail
cd "$(dirname "$0")/render"
pip install -q pygments soundfile
python3 render.py plan
python3 render.py frames "$WORK/silent.mp4" "$(nproc)"
python3 mix.py "$WORK/mix.wav"
ffmpeg -y -v error -i "$WORK/silent.mp4" -i "$WORK/mix.wav" -c:v copy -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart -shortest "$RENDER_OUT/final.mp4"
ls -la "$RENDER_OUT"

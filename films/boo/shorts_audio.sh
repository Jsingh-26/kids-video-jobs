#!/bin/bash
# Glow Films Shorts / Reels / teasers audio (owner, Dec 2 2026: "it should not be bursting" on phones or earphones).
# Takes the synthesized mix and makes the upload mix: gentle compression, then -16 LUFS integrated,
# loudness range <= 7 LU, true peak <= -2 dBTP. Usage: ./shorts_audio.sh out/music.wav out/music_short.wav
set -e
ffmpeg -hide_banner -y -loglevel error -i "$1" -af "acompressor=threshold=-26dB:ratio=3:attack=8:release=200:knee=4,loudnorm=I=-16:TP=-2.4:LRA=7" -ar 48000 "$2"
ffmpeg -hide_banner -nostats -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -A20 Summary | grep -E "I:|LRA:|Peak:"

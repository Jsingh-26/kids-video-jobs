set -e; cd "$(dirname "$0")/.."; for i in 0 1 2 3; do node src/render.js $((i*120)) $((i*120+120)) out/p$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file p$i.mp4"; done > out/l.txt; ffmpeg -v error -y -f concat -i out/l.txt -c copy out/pic.mp4
python3 src/sound.py; ffmpeg -v error -y -i out/pic.mp4 -i out/mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/midas-gilded-test.mp4; ffprobe -v error -show_entries format=duration:stream=nb_frames,codec_name -of csv out/midas-gilded-test.mp4

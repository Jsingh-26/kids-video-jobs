#!/usr/bin/env bash
# Karna's Gold, Short 2 (the YouTube Short) with word-for-word captions: a trial on this one Short only
# (Jaspreet, Dec 9 2026: "Try on one Short"). Makes the same sound mix as build.sh, then draws Short 2 with
# CAPTIONS=1. The film and Short 1 are not built here and stay as passed in run 48268587938.
# Env: WORK (scratch), TEASER2_OUT (the captioned Short 2).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
a="$WORK/audio"; mkdir -p "$a/sfx"
cat "$root"/music/km-dhaka.mp3.part* > "$a/music.mp3"
# effects: the same files as build.sh (licences in films/karna-gold/CREDITS.md)
g() { git -C "$root" fetch -q --depth 1 origin "$1" && git -C "$root" show "FETCH_HEAD:$2" > "$a/sfx/$3"; }
g sfx/cat-b creak/oga-50-rpg-sound-effects--footstep00.ogg step.ogg
g sfx/same-people gravel/oga-water-splash-and-sand-footsteps--sand_footsteps_0.mp3 run.mp3
g sfx/catalog crate-knock/oga-75-cc0-breaking-falling-hit-sfx--bfh1_falling_01.ogg thud.ogg
g sfx/shiva-parvati mountain-wind/oga-wind-whoosh-loop--wind-woosh-loop.ogg wind.ogg
g sfx/cat-c ambience/commons-Birds-singing-in-garden.ogg birds.ogg
g sfx/same-people evening/oga-crickets-ambient-noise-loopable--crickets_1.mp3 insects.mp3
BED_OUT="$a/bed.wav" python3 "$here/mix_kg.py" "$root/audio/wisdom-karna-gold.wav" "$a/music.mp3" "$a/sfx" "$a/final.wav"
T="$WORK/teaser"; rm -rf "$T"; mkdir -p "$T/fonts"
cp "$here"/src/*.py "$here"/src/*.json "$T"/
# Kalam (SIL OFL), checked by sha256: the same files render.sh uses
python3 - "$T/fonts" <<'PY'
import hashlib, sys, urllib.request
FONTS = {'Kalam-Regular.ttf': '57cecb63d4608019371954274ae1d8c397764debd5b19d4a33c1efa4dc923c0b',
         'Kalam-Bold.ttf': '2f6576601db015d4f6c08678120277fc8510b98c06e932ce7a6a9cbff4cbdded'}
for name, sha in FONTS.items():
    data = urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/' + name).read()
    if hashlib.sha256(data).hexdigest() != sha:
        sys.exit('font %s does not match' % name)
    open(sys.argv[1] + '/' + name, 'wb').write(data)
print('fonts ready')
PY
( cd "$T" && TEASER_PLAN=2 CAPTIONS=1 PYTHONUNBUFFERED=1 python3 teaser_kg.py "$a/final.wav" "$a/bed.wav" "$T/raw2.mp4" )
# Shorts loudness for phones and earphones (Glow Films rule, Dec 2): the same chain as build.sh
ffmpeg -v error -y -i "$T/raw2.mp4" -c:v copy -af "acompressor=threshold=-24dB:ratio=2:attack=20:release=250,loudnorm=I=-16:TP=-2.4:LRA=7,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart "$TEASER2_OUT"
ffmpeg -nostdin -hide_banner -i "$TEASER2_OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3
echo "Short 2 with captions: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TEASER2_OUT") s"

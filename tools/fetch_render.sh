#!/usr/bin/env bash
# Pull a Kaggle render job's files from branch renders/<job> into <dest>, and join any
# mp4 that was split into parts back into one file.
#   bash tools/fetch_render.sh <job> <dest>
set -euo pipefail
job="$1"; dest="$2"
cd "$(dirname "$0")/.."
git fetch -q --depth 1 origin "+refs/heads/renders/$job:refs/remotes/origin/renders/$job"
mkdir -p "$dest"
git archive "origin/renders/$job" "renders/$job" | tar -x -C "$dest" --strip-components=2
cd "$dest"
for list in *.parts.txt; do
  [ -e "$list" ] || continue
  stem="${list%.parts.txt}"
  ffmpeg -v error -y -f concat -safe 0 -i "$list" -c copy "$stem.mp4"
  rm -f "$stem".part*.mp4 "$list"
done
ls -la

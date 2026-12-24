#!/usr/bin/env bash
# One part of a film on one runner: render it, encrypt it to render-key.txt, push it to branch out/<film>/p<NN>.
# Usage: bash run_part.sh FILM PART NPARTS   (python with bpy in $BPY_PYTHON; extra args for gh_part.py in $PART_ARGS)
set -euo pipefail
film="$1"; part="$2"; n="$3"
root="$(cd "$(dirname "$0")" && pwd)"
out="$RUNNER_TEMP/out"; mkdir -p "$out"
"$BPY_PYTHON" "$root/films/$film/gh_part.py" "$part" "$n" "$out" ${PART_ARGS:-} || echo "::warning::part $part script failed"
ls -la "$out"
tag="p$(printf %02d "$part")"
tar -C "$out" -cf "$RUNNER_TEMP/$tag.tar" .
age -r "$(grep -v '^#' "$root/render-key.txt" | head -1)" -o "$RUNNER_TEMP/$tag.tar.age" "$RUNNER_TEMP/$tag.tar"
rm "$RUNNER_TEMP/$tag.tar"
# Push the encrypted part (nobody can watch it without the private repo's key) to its own branch.
work="$RUNNER_TEMP/push"; rm -rf "$work"; mkdir -p "$work"; cd "$work"
git init -q; git checkout -q -b "out/$film/$tag"
cp "$RUNNER_TEMP/$tag.tar.age" .
printf 'film=%s\npart=%s\nparts=%s\nrun=%s\nsha=%s\n' "$film" "$part" "$n" "${GITHUB_RUN_ID:-local}" "${GITHUB_SHA:-}" > part.txt
git add -A
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -qm "$film $tag (encrypted)"
for i in 1 2 3 4; do
  git push -qf "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" "out/$film/$tag" && exit 0
  sleep $((i * 10))
done
echo "::error::could not push part $part"; exit 1

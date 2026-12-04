#!/usr/bin/env bash
# Test only. Reads tests/studio-test/run.json: {"steps": ["search","images","video"]}
set -u
OUT=/tmp/out; mkdir -p $OUT
steps=$(python3 -c "import json;print(' '.join(json.load(open('tests/studio-test/run.json'))['steps']))")
for s in $steps; do
  case $s in
    api) python3 tests/studio-test/hf_api.py $OUT/api.txt tests/studio-test/api.json ;;
    search) python3 tests/studio-test/hf_search.py $OUT/spaces.txt tests/studio-test/search.json ;;
    images) python3 tools/cloudflare_image.py tests/studio-test/images.json $OUT/images 2>&1 | tee $OUT/images-log.txt ;;
    video)  python3 tests/studio-test/hf_video.py tests/studio-test/video.json $OUT/video ;;
  esac
done
exit 0

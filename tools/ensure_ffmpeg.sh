#!/usr/bin/env bash
# Make ffmpeg available on a runner: apt with a time limit, then a pip-shipped static build.
command -v ffmpeg >/dev/null && exit 0
timeout 240 bash -c 'sudo apt-get -qq update && sudo apt-get -qq install -y ffmpeg' && command -v ffmpeg >/dev/null && exit 0
pip install -q imageio-ffmpeg
src=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
sudo ln -sf "$src" /usr/local/bin/ffmpeg
ffmpeg -version | head -1

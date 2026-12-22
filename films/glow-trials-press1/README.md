# Glow Films trials, press 1 (code only)

Two private Kaggle notebooks (GPU T4 x2), started together by one press of **Start Kaggle render** with the film box
empty (queue line `glow-trials-press1 all`). `kaggle/glow-trials-press1/make_notebook.py` packs this folder into
`glow-trials-press1-part1.ipynb` (Run A) and `-part2.ipynb` (Run B) just before the push.

- **Run A** (`run_a.py`, stops itself at 5 h): the Bronze Age ship scene in Blender 5.3 (bpy from PyPI), Cycles with
  OptiX and the OIDN denoiser on both T4s.
  (a) frame 96 at 1080p, 128 and 512 spp, with depth, mist and ship-mask passes;
  (b) route 3: the 8 s shot's 48 keyframes (every 4th frame) at 1080p/64, 720p/128 and 1080p/32 spp;
  (c) sea-and-sky plates with the ship hidden at sun heights -2, 1.5, 3.5, 8 and 15 degrees, 1080p 256 spp, with depth.
- **Run B** (`run_b.py` + `wan_clips.py`, stops itself at 5 h): renders a ship still (1080p, 64 spp), then Wan 2.2
  TI2V-5B (Apache-2.0) image-to-video in fp16 on one T4: 1280x704 25 frames, 832x480 49 frames, 1280x704 49 frames,
  20 steps each, with time and peak memory.

All outputs stay in the private notebooks' output (`/kaggle/working`): EXR/PNG frames, previews, clips, `report.json`,
`frame_times.jsonl`, `log.txt`. Nothing is pushed back to GitHub. Every frame and clip is written as it finishes.

`scene/` is the ship scene. Changes from the original: sun height and baked sky can come from the environment
(`GLOW_SUN_EL`, `GLOW_SKY`; the default stays the 3.5 degree dusk), `ship=0` hides the ship, `dngpu=0` moves the
denoiser to the CPU, `mist=START/DEPTH` (default 20/1500 m), `skip=1` resumes, the ropes now get the mask index too,
and the multilayer EXR format is set once (the old per-frame setting failed from the second frame on).

Dry run on a CPU (tiny settings): `PRESS1_LOCAL=1 PRESS1_BPY_VENV=... PRESS1_WORK=... PRESS1_OUT=... python3 run_a.py 1 small`;
for Run B also `PRESS1_TINY_MODEL` (made by `dryrun/make_tiny_wan.py`) and `PRESS1_TINY_PY`.

## Press 1b (Dec 22): Run B again, fixed

Press 1's three Wan clips all failed at once with `Expected all tensors to be on the same device, cuda:0 and cpu`
(`transformer_wan.py` line 345). Cause: the prompt embeddings were handed to the pipeline on the CPU while the
transformer ran under `enable_model_cpu_offload`. accelerate's offload hook moves keyword inputs only when it has to
move the model itself, so from the second transformer call on (the negative prompt pass) the embeddings stayed on the
CPU, and `temb.type_as(encoder_hidden_states)` pulled the time embedding to the CPU in front of the GPU `time_proj`.
The VAE (2.8 GB fp32) also stayed on the GPU through denoising (offload order text_encoder -> transformer -> vae), hence
the 14.5-15.5 GB peak. Not an out-of-memory error, so the group-offload fallback never ran.

`wan_clips.py` now passes the embeddings on the pipeline's execution device and tries, per clip, moving on after ANY
error: `gpu_split` (transformer on the GPU with no hooks, VAE on the CPU for the one-frame encode, then on the GPU for a
tiled decode once the transformer has moved off), `group_offload` (leaf level, streamed), `sequential`. The text
pipeline is freed and the GPU checked empty before the video model loads. Clips run smallest first: 832x480 49 frames,
1280x704 25 frames, 1280x704 49 frames. A step callback stops cleanly at the time budget.

Pack `kaggle/glow-trials-press1b` (queue line `glow-trials-press1b all`): one notebook, Run B only, 3 h budget, built
from this folder. Dry-run switches: `WAN_TEST_FAIL_FIRST=1` (a strategy that raises press 1's error, to prove the
fallback) and `WAN_STRATEGIES=a,b`.

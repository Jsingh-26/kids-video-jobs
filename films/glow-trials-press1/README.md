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

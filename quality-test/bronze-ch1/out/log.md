# Bronze Age ch1 quality test: laptop log (21 Dec 2026)

Run by Claude Code (Opus) on the laptop; Codex CLI 0.177.4 (ChatGPT login) does the making via `codex exec --sandbox workspace-write`, default mode. Heavy renders (Unreal, Blender, Chrome) are run by Claude from Codex's scripts, so RAM checks and hard timeouts are enforced outside the Codex sandbox (codex exec auto-rejects approval prompts).

## Setup (21:02)
- Free RAM: 0.7 GB of 14.8 GB. GPU: AMD Radeon integrated (no CUDA/OptiX).
- Usage, last reading before tonight (19 Dec session log): weekly 63% used, 5h 2% used.
- Usage, fresh probe at 21:00: . The weekly window appears to have reset early; re-checked after the first real step.

## Phase 1: images
- 21:05 Step p1-c01 (probe, 1 image) start. Usage: 5h 100% left (resets 22 Dec 02:00) | weekly 100% left (resets 27 Dec 15:25). Free RAM 0.6 GB.
- 21:07 p1-c01 done in 1 min, 1 image (1672x941 native, Codex upscaled to 1920x1080), 0 retries. Usage after: 5h 98% left (resets 22 Dec 02:00) | weekly 99% left (resets 27 Dec 15:25). Note: crew read as mid-distance figures, not distant silhouettes.
- 21:07 Step p1-b1 (4 images: C02 C03 P02 P03 ) start. Usage: 5h 98% left (resets 22 Dec 02:00) | weekly 99% left (resets 27 Dec 15:25). Free RAM 1.2 GB.
- 21:11 p1-b1 done (rc 0) in 4 min, 4 images generated (thread 01a29940-4696-7e81-acdc-ca29fae010fd). Usage after: 5h 96% left (resets 22 Dec 02:00) | weekly 99% left (resets 27 Dec 15:25).
- 21:11 Step p1-b2 (4 images: P04 P07 P10 P16 ) start. Usage: 5h 96% left (resets 22 Dec 02:00) | weekly 99% left (resets 27 Dec 15:25). Free RAM 0.9 GB.
- 21:16 p1-b2 done (rc 0) in 4 min, 4 images generated (thread 01a29944-5651-7e03-adfb-3d8223d8cfa4). Usage after: 5h 93% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25).
- 21:16 Step p1-b3 (1 images: T01 ) start. Usage: 5h 93% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25). Free RAM 1.5 GB.
- 21:18 p1-b3 done (rc 0) in 1 min, 1 images generated (thread 01a29948-d38e-7720-b7c2-008659a24348). Usage after: 5h 91% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25).
- 21:18 Phase 1 total: 10 images of 24 cap, 0 retries, about 13 min of Codex time. Stills in out/stills/ as JPG (1920x1080; native 1672x941, Lanczos-upscaled by Codex).
- Review notes: C01 crew are mid-distance figures, not distant silhouettes. C02 copper reads right, no silt visible. C03 storm has bright sun breaks (less storm light than asked). P04 every cargo type readable. P10 map geography wrong (Cyprus doubled, Caspian stretched): fine as mood, not as a map. T01 holds at small size.

# Bronze Age opener quality test: DONE (00:37)

Scope per stills-ok.md (commit 3a7f168): 30 s opener, two routes, S04 engine comparison, code-made sound. No video models, no uploads, no sign-ins, no paid tools, no API key; Codex in default mode.

## Watch these
- clips/painted/opener_painted.mp4: route 1, ChatGPT plates moved in WebGL + title + SFX (30 s, 29 MB).
- clips/3d/opener_3d.mp4: route 2, Unreal S01/S03/S04 + EEVEE S02 + same title + SFX (30 s, 11 MB).
- stills/S04_engines_2x2.jpg and clips/engines/: Unreal vs EEVEE vs Cycles (2 frames) vs C++.
- sfx/opener_sfx.wav + cues.txt: Codex numpy sound bed on the hits.

## Verdict in one line each
- Painted: richest look and closest to the Look section; cheapest to render (4.5-5.8 s per s of footage in headless Chrome, ~1 GB). Weak: S02 dolly barely moves.
- 3D: Unreal look pass worked for S01 (clouds, sun disc, glowing sail) and S04 (true oxhide ingots, sand, shaft after one fix); S03 sea is stripy; EEVEE S02 reads but looks CG. Still well below the painted frames.
- Engines (S04): Unreal fastest (0.3 s/frame); C++ 2.8 s/frame with ~0 RAM and the most readable copper but green spots; EEVEE 3.5 s/frame; Cycles 123 s/frame and too dark at low samples.

## Counts
Images 21 of 24 (S02 hold plate, then an etched redo at the owner's request). Usage at end: 5h 40% left (resets 22 Dec 02:00) | weekly 90% left (resets 27 Dec 15:25). Full timings, RAM and per-step usage in log.md.

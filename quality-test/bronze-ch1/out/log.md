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

## Phase 2: 3D
- 21:19 Step p2-blender-assets (Codex writes the asset script) start. Usage: 5h 91% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25).
- 21:23 p2-blender-assets done (rc 0) in 4 min, 0 images. Usage after: 5h 87% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25).
- 21:25 Blender asset script ran first time (15 s, Blender 5.3.1 headless). assets/BronzeAge_Assets.blend + 4 FBX (cm). Ship 15.2 m, 104,912 faces; copper ingot 0.60x0.40x0.04 m, 2,306 faces. Preview: hull reads as light honey wood, not tarred/weathered; sail, mast, oars, open hold fine.
- 21:25 Step p2-unreal-build (Codex writes UE project + build/render scripts) start. Usage: 5h 87% left (resets 22 Dec 02:00) | weekly 98% left (resets 27 Dec 15:25).
- 21:33 p2-unreal-build done (rc 0) in 7 min, 0 images. Usage after: 5h 78% left (resets 22 Dec 02:00) | weekly 96% left (resets 27 Dec 15:25).
- 21:34 Unreal build (setup, 15 min hard timeout) start. Free RAM 1.7 GB.
- 21:39 Unreal build result: {"label": "ue-build", "free_gb_before": 1.7, "free_gb_recheck": 1.3, "status": "skipped_low_ram"}
- 21:39 Unreal build SKIPPED by RAM rule (1.7 GB free, 1.3 GB after 5 min wait). Owner asked to free RAM; light steps continue meanwhile.

## Phase 4 step 8 (pulled forward while RAM is low): remaining plates
- 21:39 Step p4-b1 (4 images: P05 P06 P09 P11 ) start. Usage: 5h 78% left (resets 22 Dec 02:00) | weekly 96% left (resets 27 Dec 15:25). Free RAM 1.2 GB.
- 21:41 Owner closed Chrome, ChatGPT, Wispr Flow; they stayed resident, so Claude force-closed them at the owner's request. Free RAM 1.0 -> 2.7 GB.
- 21:41 Unreal build retry (15 min hard timeout). Free RAM 2.5 GB.
- 21:43 p4-b1 done (rc 0) in 3 min, 4 images generated (thread 01a2995d-831d-7482-854b-bae399707aa6). Usage after: 5h 76% left (resets 22 Dec 02:00) | weekly 96% left (resets 27 Dec 15:25).
- 21:43 Step p4-b2 (4 images: P12 P13 P14 P15 ) start. Usage: 5h 76% left (resets 22 Dec 02:00) | weekly 96% left (resets 27 Dec 15:25). Free RAM 2.7 GB.
- 21:46 Unreal build result: {"label": "ue-build", "free_gb_before": 2.5, "free_gb_recheck": 1.1, "status": "skipped_low_ram"}
- 21:47 p4-b2 done (rc 0) in 3 min, 4 images generated (thread 01a29960-f8e4-7371-9951-beeea4e971f6). Usage after: 5h 73% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 21:47 Step p4-b3 (1 images: P17 ) start. Usage: 5h 73% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25). Free RAM 1.8 GB.
- 21:47 ChatGPT.exe (it is the Codex desktop app, OpenAI.Codex package) had reopened via Explorer at 1.3 GB; closed again. Free RAM 2.3 GB.
- 21:47 Unreal build retry 3. Free RAM 2.3 GB.
- 21:49 p4-b3 done (rc 0) in 1 min, 1 images generated (thread 01a29964-87eb-7892-8fb8-08e33cd2c743). Usage after: 5h 72% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 21:56 Unreal build result: {"label": "ue-build", "free_gb_before": 2.3, "free_gb_recheck": 4.3, "status": "done", "rc": 0, "seconds": 230.6, "peak_tree_gb": 4.24, "free_gb_after": 5.4}
- 21:56 Unreal build SUCCESS on retry 3: 231 s, peak tree RAM 4.24 GB, editor quit itself. Levels S01/S03/S04 + sequences saved.
- 21:56 Unreal still S01 (20 min hard timeout). Free RAM 5.3 GB.
- 21:57 S01 still: {"label": "ue-still-S01", "free_gb_before": 5.3, "status": "done", "rc": 0, "seconds": 42.5, "peak_tree_gb": 3.85, "free_gb_after": 5.0} | success=True
seconds_total=5.040
seconds_per_frame=5.03950
frames=1
expected=1
- 21:57 Unreal still S03 (20 min hard timeout). Free RAM 5.1 GB.
- 21:58 S03 still: {"label": "ue-still-S03", "free_gb_before": 5.1, "status": "done", "rc": 0, "seconds": 36.3, "peak_tree_gb": 3.72, "free_gb_after": 5.1} | success=True
seconds_total=4.576
seconds_per_frame=4.57611
frames=1
expected=1
- 21:58 Unreal still S04 (20 min hard timeout). Free RAM 5.1 GB.
- 21:58 S04 still: {"label": "ue-still-S04", "free_gb_before": 5.1, "status": "done", "rc": 0, "seconds": 34.3, "peak_tree_gb": 3.64, "free_gb_after": 5.0} | success=True
seconds_total=3.928
seconds_per_frame=3.92785
frames=1
expected=1
- Unreal stills (1920x1080, MRQ, Lumen and HW RT off, regular shadow maps): S01 42.5 s / 3.85 GB peak; S03 36.3 s / 3.72 GB; S04 34.3 s / 3.64 GB (wall time incl. editor start; each editor quit itself).
- Still review: S01 dusk gradient and silhouette work, but the sail renders as a dark silhouette, not glowing gold (needs sail translucency/backlight), no sun disc. S03 heel and rough sea read; no wave breaking over the bow. S04 FAILS copper law: ingots render pale cream (copper material not applied), no visible sand floor; light shaft and falling silt specks present.
- Phase 4 step 8 plates P05 P06 P09 P11 P12 P13 P14 P15 P17 done (9 images, 0 retries). Image total 19 of 24; weekly usage 95% left, 5h 72% left at 21:49.

## Waiting for out/stills-ok.md (21:59); branch checked every 10 min.

## Fix while waiting for stills-ok: S04 copper (owner request, 22:13)
- Cause: M_Copper failed to compile for PCD3D_SM5, Unreal used the Default Material (no shader error text in log). Step p2-copper-fix (codex exec resume, thread 01a29951-0b8e-7242-8fa9-651ca1dfb07e) start. Usage: 5h 72% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 22:14 p2-copper-fix done (rc 0) in 1 min. Usage after: 5h 70% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 22:15 Rebuild: {"label": "ue-rebuild", "free_gb_before": 3.4, "status": "done", "rc": 0, "seconds": 46.5, "peak_tree_gb": 3.3, "free_gb_after": 4.3}
- Rebuild stopped by the new compile check (good): M_Copper error = (Node PreSkinnedPosition) External code identifier 'PreSkinnedPosition' is not available in the EMaterialShaderFrequency::Pixel shader. Sent back to Codex.
- 22:15 p2-copper-fix2 done (rc 0) in 0 min. Usage after: 5h 69% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 22:18 Rebuild 2: {"label": "ue-rebuild2", "free_gb_before": 4.2, "status": "done", "rc": 0, "seconds": 137.0, "peak_tree_gb": 4.19, "free_gb_after": 5.2}
- 22:18 S04 still v2: {"label": "ue-still-S04b", "free_gb_before": 5.2, "status": "done", "rc": 0, "seconds": 38.5, "peak_tree_gb": 3.76, "free_gb_after": 4.8}
- 22:19 S01 still v2: {"label": "ue-still-S01b", "free_gb_before": 4.9, "status": "done", "rc": 0, "seconds": 38.4, "peak_tree_gb": 3.65, "free_gb_after": 4.8}
- 22:20 S03 still v2: {"label": "ue-still-S03b", "free_gb_before": 4.8, "status": "done", "rc": 0, "seconds": 36.4, "peak_tree_gb": 3.72, "free_gb_after": 4.7}
- Finding: the first build had 12 materials failing (Copper, Deck, Oak, Spar, Yard, Linen, Pitch, Tar, Sand, WetLinen, WetSpar, WetYard), all from the same pixel-shader PreSkinnedPosition grain node; v1 stills used Unreal's default material. Codex swapped it for LocalPosition (2 resumes, ~6 min Codex). Rebuild 137 s, 4.19 GB peak; all materials compile; build now aborts on any compile failure.
- Stills v2 (replace v1 in out/stills; v1 kept as *_v1.jpg; side-by-side _unreal_v1_vs_v2.jpg): S01 sail now glows gold against navy (meets shot intent). S03 wood grain and sail visible. S04 copper now reads as copper with edge catch (a little more orange than 'dull reddish brown'); sand floor now renders but very dark brown with a hard edge near the top, green-blue water only above it: S04 water/floor still needs work. Times 38.4 / 36.4 / 38.5 s, peaks 3.65 / 3.72 / 3.76 GB.

## Fix while waiting: S04 sand floor and water colour (owner request, 22:21)
- Causes: sand bed only 10 m square (far edge in frame), SM_Sand reused if it exists, fog .085 too thin, weak blue-green fill. Step p2-s04-water (codex exec resume) start. Usage: 5h 69% left (resets 22 Dec 02:00) | weekly 95% left (resets 27 Dec 15:25).
- 22:23 p2-s04-water done (rc 0) in 1 min. Usage after: 5h 67% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25).
- 22:24 Rebuild 3: {"label": "ue-rebuild3", "free_gb_before": 4.8, "status": "done", "rc": 0, "seconds": 60.4, "peak_tree_gb": 4.25, "free_gb_after": 5.3}
- 22:24 S04 still v3: {"label": "ue-still-S04c", "free_gb_before": 5.3, "status": "done", "rc": 0, "seconds": 30.2, "peak_tree_gb": 3.78, "free_gb_after": 5.1}
- S04 v3: sand edge gone, green-blue water with distance falloff, clear top water column, light shaft visible. Regression: warm shaft + denser fog wash the copper to pale tan/yellow. One more Codex resume.
- 22:25 p2-s04-water2 done (rc 0) in 0 min. Usage after: 5h 67% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25).
- 22:26 Rebuild 4: {"label": "ue-rebuild4", "free_gb_before": 5.2, "status": "done", "rc": 0, "seconds": 48.4, "peak_tree_gb": 4.09, "free_gb_after": 5.2}
- 22:26 S04 still v4: {"label": "ue-still-S04d", "free_gb_before": 5.2, "status": "done", "rc": 0, "seconds": 30.2, "peak_tree_gb": 3.76, "free_gb_after": 5.6}
- 22:27 S04 v4 (now out/stills/S04_unreal_still.jpg; v1-v3 kept): shaft 9 deg pale warm white, intensity 76, scattering 2.5; fog 0.16. Frame reads underwater green-blue, beam reads as a beam, clean top water column, no sand edge, middle ingot in the beam reads as copper. Left as is: the two outer ingots in shadow go greenish-brown (plausible underwater, less copper); sand floor dark. Rebuild 48 s / 4.09 GB, still 30 s / 3.76 GB. Codex for this fix: 2 resumes.

## Scope change, 23:40: stills-ok.md (commit 3a7f168) cuts the test to a 30 s opener (S01 0-6, S02 6-11, S03 11-16, S04 16-23, S05 23-30). Route 1 painted (ChatGPT + WebGL), route 2 3D (Unreal look pass, clips, S02 EEVEE), S04 engine comparison, Codex SFX bed.
- 23:41 Step p5-hold-plate (1 images: S02 ) start. Usage: 5h 67% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25). Free RAM 3.7 GB.
- 23:41 Codex step p6-unreal-look start (resume 01a29951-0b8e-7242-8fa9-651ca1dfb07e). Usage: usage n/a. Free RAM 3.5 GB.
- 23:41 Codex step p7-webgl start. Usage: 5h 66% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25). Free RAM 3.2 GB.
- 23:41 Codex step p8-blender-cpp start. Usage: 5h 64% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25). Free RAM 2.8 GB.
- 23:41 Codex step p9-sfx start. Usage: 5h 64% left (resets 22 Dec 02:00) | weekly 94% left (resets 27 Dec 15:25). Free RAM 2.8 GB.
- 23:42 p5-hold-plate done (rc 0) in 1 min, 1 images generated (thread 01a299cc-d500-7573-83f6-6d7639afe989). Usage after: 5h 61% left (resets 22 Dec 02:00) | weekly 93% left (resets 27 Dec 15:25).
- 23:42 S02 hold plate review: oxhide ingots with four ears, dull copper, lantern catches edges, tin ingots and amphorae right; style leans painterly-photoreal rather than etched. Images used: 20 of 24.
- 23:43 Codex step p9-sfx done (rc 0) in 1 min, 0 images. Usage after: 5h 57% left (resets 22 Dec 02:00) | weekly 93% left (resets 27 Dec 15:25).
- 23:43 Codex step p5b-hold-etched start (resume 01a299cc-d500-7573-83f6-6d7639afe989). Usage: 5h 59% left (resets 22 Dec 02:00) | weekly 93% left (resets 27 Dec 15:25). Free RAM 2.6 GB.
- 23:44 Codex step p7-webgl done (rc 0) in 3 min, 0 images. Usage after: 5h 52% left (resets 22 Dec 02:00) | weekly 92% left (resets 27 Dec 15:25).
- 23:46 Codex step p5b-hold-etched done (rc 0) in 2 min, 0 images. Usage after: 5h 47% left (resets 22 Dec 02:00) | weekly 91% left (resets 27 Dec 15:25).
- 23:46 S02 hold plate redone in etched style at the owner's request (ink contours, cross-hatching, navy shadows), same composition; painterly version kept as S02_v1. Images used: 21 of 24.
- 23:47 Codex step p6-unreal-look done (rc 0) in 5 min, 0 images. Usage after: 5h 44% left (resets 22 Dec 02:00) | weekly 91% left (resets 27 Dec 15:25).
- 23:49 Codex step p8-blender-cpp done (rc 0) in 7 min, 0 images. Usage after: 5h 41% left (resets 22 Dec 02:00) | weekly 90% left (resets 27 Dec 15:25).
- 23:52 WebGL S01 skipped by RAM gate (2.6 then 2.5 GB). ChatGPT.exe (Codex desktop app) had reopened at 1.07 GB; closed again as the owner asked earlier. Free RAM now 3.4 GB.

### Route 1 Painted done, 23:56
WebGL/Three.js 2.5D parallax, headless Chrome 159, 1920x1080 24 fps (render s per s of footage; peak RAM of the Chrome tree):
| Shot | Source | Frames | Render s | s per s | Peak RAM |
|---|---|---|---|---|---|
| S01 | C01 | 144 | 32.1 | 5.35 | 0.99 GB |
| S02 | S02 hold plate (etched) | 120 | 28.8 | 5.75 | 1.03 GB |
| S03 | C03 | 120 | 25.0 | 5.00 | 0.98 GB |
| S04 | C02 | 168 | 38.3 | 5.47 | 0.98 GB |
| S05 | kinetic title | 168 | 31.5 | 4.50 | 0.93 GB |
Review: date 'c. 1320 BCE' fades in at 0:03; S03 cuts to black at 4.5 s local; S04 tilt and falling silt work; title gold and crisp (Palatino Linotype). Weak spot: S02 lateral dolly is very small. opener_painted.mp4 = 5 shots + Codex SFX bed, 30.0 s, 29 MB.
Sound bed (Codex, numpy synthesis): opener_sfx.wav 30.0 s, 48 kHz stereo, peak -3.0 dBFS, hits per cues.txt.
- 00:03 Unreal look pass rebuilt (205 s, peak 4.20 GB) and stills rendered (34-42 s, peak 3.65-3.76 GB). S01: clouds, low sun disc, glowing sail, swell texture - good. S03: storm clouds, foam, bow spray; sea normal pattern looks stripy. S04: true oxhide ingots, reddish copper, rippled sand, stones, sherd - but lost the underwater look (bright white sand, no shaft, no green-blue depth). One S04 lighting fix follows.
- 00:03 Codex step p6b-s04-water start (resume 01a29951-0b8e-7242-8fa9-651ca1dfb07e). Usage: 5h 44% left (resets 22 Dec 02:00) | weekly 91% left (resets 27 Dec 15:25). Free RAM 4.9 GB.
- 00:03 Codex step p6b-s04-water done (rc 0) in 0 min, 0 images. Usage after: 5h 40% left (resets 22 Dec 02:00) | weekly 90% left (resets 27 Dec 15:25).
- 00:05 S04 underwater fix (Codex resume): rebuild 60.5 s peak 4.29 GB, still 30.2 s peak 3.82 GB. Green-blue depth, shaft, grey-green sand restored; ingots read as copper (surface still smooth-ish).
- 00:08 Unreal clips (MRQ, self-quitting): S01 144 fr 48.7 s (0.34 s/frame incl. startup) peak 4.00 GB; S03 120 fr 48.9 s (0.41 s/fr) peak 4.03 GB; S04 168 fr 52.9 s (0.31 s/fr) peak 4.04 GB. Wall time includes editor start. S04 ingots settle onto the sand as scripted.

### Route 2 3D and engine comparison done, 00:37
| Engine | Shot | Frames | Wall s | s/frame | Peak RAM |
|---|---|---|---|---|---|
| Unreal 5.9 MRQ | S01 | 144 | 48.7 | 0.34 | 4.00 GB |
| Unreal 5.9 MRQ | S03 | 120 | 48.9 | 0.41 | 4.03 GB |
| Unreal 5.9 MRQ | S04 | 168 | 52.9 | 0.31 | 4.04 GB |
| Blender 5.3 EEVEE | S02 | 120 | 524.1 | 4.37 | 2.40 GB |
| Blender 5.3 EEVEE | S04 | 120 | 419.3 | 3.49 | 2.51 GB |
| Blender 5.3 Cycles | S04 | 2 | 246.2 | 123 | 2.00 GB |
| C++ (zig c++ -O3, 4 threads, 4 spp) | S04 | 120 | 340.6 | 2.84 | 0.03 GB |
Unreal wall time includes editor start (~25 s). Every Unreal run quit by itself; no timeouts.
2x2 (S04_engines_2x2.jpg; Unreal frame 84 of 168, others frame 60 of 120): Unreal clearest copper and shaft but flat; EEVEE soft shadows and pitted texture, ingots greyish-brown; Cycles at low samples too dark and muddy; C++ brightest and most readable but adds blue-green patina spots (breaks the no-green law).
S02 EEVEE: hold, stacked ingots, swinging lantern read; plainly CG, lantern light dim.
opener_3d.mp4 (30.0 s, 11 MB): Unreal S01/S03/S04 + EEVEE S02 + WebGL S05 title + SFX bed, graded with an ffmpeg approximation of route 1 (warm balance, vignette, light grain; no ink-edge pass). No 'c. 1320 BCE' date on the 3D cut.
Usage now: 5h 40% left (resets 22 Dec 02:00) | weekly 90% left (resets 27 Dec 15:25). Images: 21 of 24 (S02 plate + etched redo).

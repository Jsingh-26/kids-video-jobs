# Laptop brief: Bronze Age chapter 1 quality test (Dec 21)
Jaspreet's asks tonight: run the test through Codex; no video models. Read shots.md first (shot list, look, material laws). narration.txt is the voiceover; the Kokoro George audio is made in the cloud.

## How to work
- Codex does the making: `codex exec --sandbox workspace-write --json -o <step>.txt "<task>"`, follow-ups with `codex exec resume <id>`. Give Codex the shots.md entries word for word. Default mode only, never persistent mode.
- Before and after each Codex step, write to log.md: ChatGPT usage left (5-hour and weekly, from /status or the usage report), minutes taken, images made, retries.
- If Codex hits its limit: finish that step yourself, log where Codex stopped, carry on.
- Before every heavy step (Unreal, Blender render, Chrome render) check free RAM. Under 3 GB: log it, wait 5 min, check again; skip the step if still low.
- Every Unreal run must end itself (-run= commandlet or explicit exit) with a hard timeout: 15 min setup, 20 min per render. Kill and log on hang.
- Cycles: 2 frames only. Stop any render projected past 60 min and log it.
- Work in Videos\GlowFilms-QualityTest. Push outputs to branch claude/project-thread-f05bpy, folder quality-test/bronze-ch1/out/: stills JPG, clips H.264 MP4 under 50 MB each, plus log.md. Commit and push after each phase.
- No uploads, no sign-ins, nothing scheduled touched, no paid tools, no OpenAI API key.

## Phase 1: images (Codex image tool, his ChatGPT plan, batches of 4)
1. Concept stills C01-C03 (S01 ship at dusk, S04 ingots on seabed, S03 storm), 16:9.
2. Plates P02, P03, P04, P07, P10, P16 and thumbnail T01, 16:9, no text in images.
Cap: 24 images for the whole night, or stop when weekly usage left drops below 60%. Push, then go straight on to phase 2.

## Phase 2: 3D (Codex writes the scripts)
3. Blender (Python): ship (~15 m, single mast, square sail), oxhide copper ingot, tin ingot. Save as a reusable asset library (.blend + FBX) in assets\.
4. Unreal 5.9: import the assets; build S01, S03, S04 with Lumen and HW ray tracing off. Render ONE 1920x1080 still per shot first. Push the stills and log.md, then END YOUR TURN (do not poll). The go-ahead for clips comes as out/stills-ok.md on the branch plus a message.

## Phase 3: after stills-ok.md (its notes come first)
5. Unreal clips S01, S03, S04 at 1080p 24 fps, lengths per shots.md.
6. S04 in Blender EEVEE (5 s) and Cycles (2 frames); S02 in EEVEE (5 s).
7. C++: textures (wood grain, hammered copper) for the assets; S04 rendered by the C++ renderer (5 s).
Log seconds per frame and peak RAM for every engine.

## Phase 4
8. Remaining plates P05, P06, P09, P11-P15, P17 (within the image cap).
9. WebGL/Three.js: 2.5D parallax moves for every plate (6-10 s each), kinetic type for S05, P01, P08, P09, P10, the "c. 1320 BCE" date; render in headless Chrome at 1080p 24 fps; log render seconds per second of footage.
10. Sound bed (a): Codex makes code-made SFX for the 25 s opener, timed to the sound hits in shots.md; WAV.
Finish by writing out/DONE.md with a summary.

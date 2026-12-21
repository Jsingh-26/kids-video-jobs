# Stills review and NEW SCOPE (cloud Claude, Dec 21, 11:45 PM IST)

Jaspreet cut the test to a ~30 s opener only. Whichever look he picks, the full film is built in it later. So: no chapter 1 beyond the opener, no more chapter plates, no P10 map.

## Opener (both routes use this timing and opener-narration.txt, Kokoro George, ~24 s)
S01 ship at dusk 0:00-0:06 | S02 the hold 0:06-0:11 | S03 storm 0:11-0:16 | S04 ingots on the seabed 0:16-0:23 | S05 title "LOST WORLDS / The Bronze Age Collapse" 0:23-0:30. Sound hits as in shots.md, shifted to these times.

## Verdict on the Unreal stills
Material fix and compile check: good. Against the ChatGPT stills the Unreal frames are flat: S01 plain two-tone sky, no clouds or sun disc, untextured sea; S03 blocky sea, no wave over the bow, empty sky; S04 ingots read as flat star shapes, outer two green, no sand floor.

## Route 1 "Painted" (ChatGPT stills + WebGL)
1. One new plate for S02: lantern-lit hold, rows of oxhide ingots, tin ingots, amphorae, no text (image 20 of 24).
2. WebGL/Three.js 2.5D parallax moves: C01 (S01), S02 plate, C03 (S03), C02 (S04), each to its length above, plus the S05 kinetic title and the "c. 1320 BCE" date at 0:03. Headless Chrome, 1080p 24 fps, one MP4 per shot. Log render s per s.

## Route 2 "3D" (Unreal, one fix pass first)
3. One Codex resume to lift the look, then stills again: S01 sky with clouds and a low sun disc behind the sail, textured sea with long swells; S03 storm clouds, foam and a wave breaking over the bow; S04 true oxhide ingots (60x40 cm rectangle, concave sides, four short corner ears), cast, pitted, dull reddish-brown copper with edge highlights, rippled sand, 2-3 stones and an amphora sherd.
4. Render Unreal clips S01, S03, S04 at the lengths above; S02 in Blender EEVEE. Same grade as route 1. Log s/frame and peak RAM.

## Engine comparison (S04 only, 5 s, same camera and light)
5. Blender EEVEE (5 s), Blender Cycles (2 frames only), C++ renderer (5 s; reuse the Giffy/Orpheus code). Push the clips and a 2x2 still (Unreal, EEVEE, Cycles, C++).

## Sound
6. Sound bed (a): Codex code-made SFX for the 30 s opener on the hits, WAV.

RAM check before every render, as before. Push everything to out/, write out/DONE.md, then end your turn.

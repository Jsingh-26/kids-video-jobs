# POP! (Nib and Toot, episode 1)

Wordless 54 s vertical cartoon Short for Glow Films. Clay stop-motion look built in Blender (bpy 5.3), shot on twos.
Story plan: /mnt/project-files/glow-films-new-series/pop-plan.md (project files).

- `build/clay.py`: clay materials (thumbprints, smudges), puppets (Nib the hedgehog, Toot the baby elephant), balloons, meadow set.
- `build/rig.py`: keyframe helpers and pose setters (12 fps, encode doubles to 24).
- `build/film.py`: the film, shot by shot. `python film.py --res 540 960 --samples 8 --out DIR` renders frames;
  `--still 4.2,12.0` renders stills. Writes `build/sound_cues.json`.
- `build/sfx.py`, `build/mix.py`: every sound and the music bed synthesized in code (no licences needed).
- Fonts: Inter ExtraBold (system, OFL) for the Glow Films open and end card.

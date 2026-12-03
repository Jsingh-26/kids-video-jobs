# Series kit (Glow Films cartoon series)

Built once, reused by every episode, so each series looks and sounds like the same show. Rules: Channel Studio
skill, `channels/glow-films.md`, "Series kit".

| Path | What |
|---|---|
| `lib/stage.py` | Studio scene, orthographic orbit renders, `cycles_ink()` (needed for Cycles previews) |
| `lib/toon.py` | The shared toon kit (Giffy's materials and ink), `loft`, `mat_bands`, `cute_eye` / `set_eye` |
| `cast/giffy3d.py` | Giffy (adapter over `films/giffy-hic/build/giffy.py`, the HIC! model) |
| `cast/zip3d.py` | Zip, baby meerkat (BOO!) |
| `cast/bola3d.py`, `cast/pico3d.py` | Bola the armadillo, Pico the toucan (EGG!) |
| `bible/render.py`, `bible/compose.py` | Turnaround + expression renders, then the bible sheets and height lineups |
| `giffy/`, `bola-pico/` | Per series: `style-bible.md` (shared prompt, scale, faces, world, sound) and `bible/*.png` |
| `sets/giffy_savanna.py` + `giffy-savanna.blend` | Giffy's savanna (markers `MK_*`, cameras `CAM_*`, skies day/sunset/night) |
| `sets/bolapico_temple.py` + `bolapico-temple.blend` | Bola and Pico's jungle temple clearing |
| `tunes/tunes.js` + `*-theme.flac` | 5-second theme tags (code-synthesized, -16 LUFS) |

Use in a 3D build (Blender 5.x / bpy):
```python
import sys; sys.path[:0] = ['series/lib', 'series/cast', 'series/sets']
import bpy, zip3d, giffy3d, giffy_savanna as GS
S = GS.build(bpy.context.scene); g = giffy3d.build(); z = zip3d.build()
z['root'].location = bpy.data.objects['MK_hole_A'].location
```
Remake everything: `python3 series/bible/render.py <giffy|zip|bola|pico|lineup-giffy|lineup-bola-pico> OUT`,
`python3 series/bible/compose.py OUT series/<series>/bible`, `python3 series/sets/<set>.py OUT`,
`node series/tunes/tunes.js OUT`. These are local previews (pip `bpy` 5.3); finals render on Kaggle / the farm.

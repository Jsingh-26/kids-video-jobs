# Bronze Age chapter 1 quality test: shot list (version B)

Film: Lost Worlds film 2, The Bronze Age Collapse. Test segment = 25 s choreographed opener + first ~2:10 of chapter 1 (narration.txt, Kokoro George, ~120 wpm). 1920x1080, 24 fps.
Rules: no video models. No faces up close; people are distant silhouettes, each with a gaze target. No bodies, no gore. No on-screen text inside images (all text is added later as WebGL type). Leave clean sky/sea for text where marked.

## Look (one style for all routes)
Hand-inked etching line with watercolour wash on warm parchment grain. Palette: deep midnight navy, antique gold, sepia, copper-orange accents. Soft golden key light, navy shadows, light film grain. 3D renders get the same grade plus a subtle ink-edge pass in WebGL finishing so 3D and plates sit together.

## Material laws
- Copper/bronze: heavy, dull reddish brown; it only flashes gold where light catches an edge. Oxhide ingots are flat, about 60x40 cm, four "legs", rough cast surface.
- Sea at dusk: slow, long swells; never choppy except in S03.
- Wood ship: tarred, weathered; square linen sail; about 15 m, single mast.
- Underwater: green-blue, light shafts from above, fine silt drifts down, never up.
- Fire/ash (later chapters): ash falls, never rises.

## OPENER (0:00-0:25), music + SFX, no narration. Hero moment: choreographed to the second.
| ID | Time | Route | Camera | On screen | Look for | Why | Sound hits | Text space |
|---|---|---|---|---|---|---|---|---|
| S01 | 0:00-0:06 | Unreal (EEVEE copy for comparison) | low wide over water, 35 mm, slow push-in 2 m | ship under sail at dusk, sun low behind sail | sail glows gold against navy sky; sea moves slowly | the world when it worked | waves bed; rigging creak 0:02.0; distant gull 0:04.0 | upper-left sky: "c. 1320 BCE" at 0:03 |
| S02 | 0:06-0:11 | Blender EEVEE | inside the hold, slow dolly along stacked ingots, 28 mm, lantern swinging | rows of oxhide copper ingots, tin ingots, amphorae | ingots read as copper, not gold; lantern light catches edges one by one | the fortune aboard | wood creak 0:06.5; metal clink 0:08.0 | none |
| S03 | 0:11-0:16 | Unreal | wide, slight handheld sway, storm light | ship heeling in heavy sea, mast straining, wave breaks over bow (no crew visible) | danger reads at phone size; camera stays wide | the ship never arrives | thunder 0:12.0; big wave 0:14.0; hard crash + cut to black 0:15.5 | none |
| S04 | 0:16-0:21 | Unreal + EEVEE + Cycles (2 frames) + C++ (5 s) - THE ENGINE COMPARISON SHOT | underwater, slow tilt down, 50 mm | three ingots settle on sand in a shaft of light, silt drifting down | copper reads as copper; light shaft visible; silt falls | the sea keeps the cargo 3,000 years | muffled boom 0:16.0; silence then low hum | top third: water column for title |
| S05 | 0:21-0:25 | WebGL kinetic type | locked | "LOST WORLDS" then "The Bronze Age Collapse" in gold over ink wash | type is crisp at phone size; gold, not yellow | title | low drum hit 0:21.0; shimmer 0:23.0 | full frame |

## CHAPTER 1 (0:25-~2:35), narrated. Plates by ChatGPT (Codex image tool), moved in WebGL (2.5D parallax, slow push/drift, 6-10 s each).
| ID | Narration cue | Route | On screen | Look for | Why | Gaze |
|---|---|---|---|---|---|---|
| P01 | (card) | WebGL type | case-file tab "THE VICTIM" | tab feels like paper, not UI | chapter turn | - |
| P02 | "we go back a century" | plate | southern Turkish coast at dusk, ship small on horizon, headlands | depth: 3 layers (sea, ship, cliffs) | place and time | - |
| P03 | "She is small..." | plate | ship close, 3-4 crew silhouettes hauling the sail | crew read as working people, not soldiers | human scale | crew look up at the sail |
| P04 | "In her hold" | plate | cutaway/exploded view of the hull: copper, tin, glass, ebony, ivory, amber in their places | each cargo type readable; room left for 6 labels | the fortune itemised | - |
| P05 | "One ton of tin" | plate | tin ingots, a faint map line running east | tin pale grey vs copper | tin is the rare one | - |
| P06 | "Blue glass, ebony, ivory, amber" | plate | cobalt-blue glass ingots, ebony logs, ivory tusk, amber beads on cloth | blue glass is the colour accent | luxury | - |
| P07 | "gold scarab ... Nefertiti" | plate | small gold scarab half in sand, hieroglyphs only suggested | scarab sharp, background soft | royal link | - |
| (S03+S04 reused) | "She never arrived" | 3D | sinking + seabed | - | - | - |
| P08 | "Exhibit B" | WebGL type | brass-stamped exhibit tag "EXHIBIT B" lands on a cork board | stamp has weight | the case structure | - |
| P09 | "nine parts copper to one part tin" | plate + WebGL type "9 : 1" | nine copper ingots and one tin ingot on a balance | the one tin ingot outweighs in meaning | the weak point planted | - |
| P10 | "two ends of the known world" | plate + WebGL lines | inked map of the eastern Mediterranean to Central Asia as a cork board, trade lines converging on one ship | lines animate in; phone-readable | a connected world | - |
| P11 | "Egypt" | plate | Egyptian palace court at dusk, distant figures | - | great power 1 | figures face the river |
| P12 | "the Hittites" | plate | Hattusa lion gate on a hill | - | great power 2 | - |
| P13 | "Mycenaean palaces" | plate | Mycenaean citadel megaron with hearth | - | great power 3 | - |
| P14 | "the great port of Ugarit" | plate | Ugarit harbour full of ships | busiest plate | trade hub | - |
| P15 | "wrote to each other as brother" | plate | two clay letters with royal seals, one Egyptian papyrus beside a cuneiform tablet | no readable script needed | diplomacy | - |
| P16 | "counted everything ... on tablets of clay" | plate | palace storeroom, oil jars, a scribe silhouette pressing a tablet | lamplight | bureaucracy | scribe looks at the tablet |
| P17 | "every one of those palaces needed all the others" | plate + WebGL | the board with all pins tied by cargo threads; locked camera; threads tighten and one trembles | progressive change, camera locked | plants the collapse | - |

Thumbnail (T01): ship at dusk + glowing copper ingot in the foreground, big empty sky top-left for 3-4 words; navy/gold; readable at 160 px.
Concept stills before any 3D (C01-C03): one each for S01, S02/S04, S03.

## Fix log (fill in after review)

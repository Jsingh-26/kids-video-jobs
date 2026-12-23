# Bronze Age painted Short: brief for the laptop session

Jaspreet chose tonight's painted look (ChatGPT images via Codex, moved in WebGL, no Blender) and asked for it first on the Bronze Age Short. His words (Dec 22, about 1:08 AM IST): "Yes, start it", then "Create only one short not two". One Short, painted, vertical; it replaces the earlier cut. The long film stays in its current look.

**What:** 9:16, 1080x1920, 24 fps, about 65 to 72 s, for YouTube Shorts and an Instagram Reel on Tue Jan 5. Must pass Gemini by Sat Jan 2.

**Who does what** (his rule, Dec 21: "Whatever you think Codex can do better, it should do. Whatever you think you both can do equally well, let Codex do that"): Codex makes every image (fresh 9:16, not crops of 16:9 plates) and writes the WebGL move code and the assembly script. The laptop Claude session briefs Codex, checks every image and clip against the shot list, and fixes only where Codex falls short. If the ChatGPT allowance runs out, note where it stopped and finish with Claude.

**Laptop care:** check free RAM before each heavy step (3 GB floor); keep the ChatGPT desktop app closed (it reopened by itself on Dec 21); one heavy job at a time. Never use his personal Google account.

## Inputs (this branch)
- `films/bronze/short-painted/narration.txt`: 9 lines.
- `audio/bronze-short/narration.wav` (48 kHz, Kokoro George), `lines.json` (start/end per line), `words.json` (Whisper word times). Cut every shot to lines.json.
- Style: your Dec 21 test plates and DONE.md. Etched ink lines with watercolour washes, warm parchment and sea tones, a single verdigris accent; no green tint over the frame.

## Shot list
Line numbers refer to narration.txt. One image per shot. Every move must read clearly on a phone (on Dec 21 the ship-hold move barely moved): a push of 15% or more, a tilt or pan across most of the image, or a parallax with a clear foreground.

1. Line 1 (hook, first 3 s must grab): close on a solid wooden cart wheel and a child's face peering out of an ox cart, warriors' spear shafts around. Fast push in.
2. Line 2, first half: the Medinet Habu temple pylon (the name is no longer spoken) at dusk, a tiny human figure for scale. Tilt up the wall.
3. Line 2, second half: the carved pharaoh Ramesses III, huge, drawing his bow, relief coming to life. Slow push.
4. Line 3: the sea battle from the relief: ships with bird-head prows ramming, warriors in feathered and horned helmets tumbling into the water. Strong pan or tilt across.
5. Line 4, up to "walk past": a torch's light sliding along the carved wall to a low corner. Move toward the corner.
6. Line 4, rest: heavy ox carts with solid wheels pulled by humped oxen, women and children sitting in them, warriors on foot around. Push in to the faces.
7. Line 5: a child in the cart looking back over a shoulder at the road behind; dust; the column trailing off. Parallax.
8. Line 6, first sentence: excavation at Ashkelon on the Canaan coast, mudbrick house walls in a trench, the Mediterranean behind. Descending move.
9. Line 6, second sentence (families living in its homes; no burials since Dec 23): no bones, bodies or graves: the floor of a simple house at night, a small oil lamp, a mother's hand resting on the floor. Very slow push, quiet.
10. Line 7: painted map of the Mediterranean, a faint path of small ships from southern Europe to the Canaan coast. Move along the route.
11. Line 8: a newcomer family building their new home in a coastal town, parents and children carrying mudbricks and painted pots. Gentle push.
12. Line 9: back to the carved ox cart on the wall, the carved figures warming into painted living people. Slow pull out, then hold.
13. End card, about 2.5 s after the voice: "The Bronze Age Collapse: Who Were the Sea Peoples?" and "Subscribe for more". Same card for YouTube and Instagram, no links.

## Text on screen
- Hook text over shot 1 for the first 3 s: THE 'INVADERS' BROUGHT THEIR CHILDREN.
- Captions from words.json for the whole Short, 2 to 4 words at a time, bold white with a soft dark edge, placed between 55% and 70% of the height so the YouTube and Instagram buttons never cover them. Spell names as in narration.txt without the phoneme brackets.

## Sound
Narration plus a quiet code-built bed like Dec 21's (sea wind, low drone, a soft hit on the hook and on "women and children"), always under the voice. Final mix -16 LUFS integrated, true peak no higher than -1.5 dB, comfortable on earphones and never bursting. No copyrighted music.

## Deliver
- Final MP4 (H.264, AAC 48 kHz, under 100 MB), a 1080x1920 cover JPG (shot 1 or 6 with the hook text), and a contact sheet with one frame per shot.
- Push them to the same PRIVATE repo and branch used for the Dec 21 quality test, under `quality-test/bronze-short/`. Never to the public kids-video-jobs repo.
- Message the Bronze Age session back with the repo, branch and paths, and one line on what Codex did and what the laptop session did. That session runs QC and the Gemini review and sends any fixes.

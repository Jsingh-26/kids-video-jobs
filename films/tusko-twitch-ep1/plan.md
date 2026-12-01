# TUSKO AND TWITCH, EPISODE 1 "THE SUNNY SPOT": BUILD PLAN (plan only; nothing was created, edited or run)

Total 6,660 frames at 60 fps = 1:51.0. Beats, order and gags follow the approved outline.

Decisions I made where the outline left room (flag any you want changed):
1. **Twitch is 0.26 m tall, not 0.18.** At 0.18 he is unreadable in the wide shots next to a 0.58 m-tall Tusko.
2. **The sunbeam sits 0.75 m from a small inlet at the back of the floe.** The "ring" crack is therefore a U running water to water round the front of the beam, so the raft can drift out toward the sun with no water simulation and no gate pieces.
3. **Tusko's Long Slide curves in an arc** (Twitch steers by one whisker). That makes the Tusk Anchor throw Twitch toward the beam instead of away from it.
4. **The Glow Films opening light becomes the story's sunbeam.**
5. **Added callback:** a second Tusk Anchor at the crack edge in the Twist, reusing the existing pose.
6. `glow-films.md` has no genre section for this series yet. I used the Jelly and Beam rules (made for kids, end card pattern). The main session should add the section.

## GLOBAL CONVENTIONS
- Units are metres, Z up, ice top surface at z = 0. Frame 0 is the first frame.
- Default view is from -Y looking +Y: +X is screen right, +Y is away from camera.
- Facing in degrees: 0 = +X, 90 = +Y, counter-clockwise from above. In spins the value is cumulative; do not wrap it.
- **TU root** = the belly contact point under the body centre (z = 0 when lying).
- **TW root** = the midpoint between the soles (z = 0 standing). `ref: c` on a key means the position given is the body centre (airborne or lying keys).
- `head: [pitch(+up), yaw(+left), roll]` relative to body. `bp` = body pitch (Tusko's chest or whole body, + = nose up, - = nose down).
- `pop: s@in/hold/out` = eyeball scale s reached in `in` frames, held, eased out.
- `lids`: 1 open, 0 shut. `brow`: inner-end angle in degrees (+ worried, - angry).
- `ss` = Z scale % about the root, volume preserved (X and Y scale = 1/sqrt(Z)).
- **Hold rule:** a field not listed on a key keeps that character's previous value. Default interpolation is Bezier ease; `lin` = linear, `step` = hold then snap.
- **Cycles** (section A) expand to keys at their stated period; they are legitimate key poses.
- **A listed contact always wins over a listed coordinate.** The builder solves the contact (tangent, 2 mm minimum gap) and may move the root by up to 3 cm to satisfy it.

---

# A) CHARACTER SPECS

## TUSKO (walrus pup): 1.225 m long, 0.58 m tall lying, 0.60 m wide
Local axes: +X forward, origin at root.

| Part | Shape | Size (semi-axes or r) | Centre (x, y, z) | Colour |
|---|---|---|---|---|
| Body | ellipsoid, bottom flattened 0.02 into a 0.50 x 0.34 contact patch | 0.43, 0.30, 0.25 | 0, 0, 0.25 | cinnamon #B5673A; belly underside #C98052 |
| Chest/neck | sphere blended into body and head | r 0.23 | 0.27, 0, 0.29 | #B5673A |
| Head | ellipsoid | 0.22, 0.24, 0.21 | 0.38, 0, 0.37 (top 0.58, front 0.60) | #B8693B |
| Whisker pads x2 | squashed spheres | 0.08, 0.085, 0.07 | 0.545, ±0.07, 0.29 (nose reach 0.63) | taupe #8E6A5C, 5 dark dots each |
| Nose | rounded wedge | 0.03, 0.045, 0.028 | 0.61, 0, 0.35 | #5A3B34, gloss |
| Lower jaw | sphere on jaw bone | r 0.065 | 0.50, 0, 0.215 | #B8693B; mouth #7A2E2E; tongue #F08C8C |
| Tusks x2 | rounded cones, down and 10° forward | length 0.10, base r 0.02, tip r 0.006 | base 0.545, ±0.055, 0.235 (tip z 0.14 at rest) | ivory #FFF6E0 |
| Whiskers | 3 tapered capsules per pad | length 0.13, r 0.005 | on pads | #FFF4E0 |
| Hero whisker | left pad, 3-bone chain | length 0.18, r 0.008, stretch 1.0 to 4.2 | left pad | #FFF4E0 |
| Eyes x2 | spheres, 40% proud | r 0.062 | 0.52, ±0.10, 0.45 | sclera #FFFFFF; iris r 0.040 #6B3A1E, rim #3E2010; pupil r 0.023 #140A06; 2 highlights |
| Lids | upper and lower shells per eye | - | - | #A85C33 |
| Brows | capsules | 0.085 long, r 0.012 | z 0.545 | #6E3A22 |
| Front flippers x2 | upper arm capsule (0.15 long, r 0.05) plus paddle | paddle 0.24 x 0.19 x 0.045 | shoulder 0.20, ±0.26, 0.15 | #7A4B3C, 4 shallow finger grooves |
| Rear flippers x2 | paddles (tail fan) | 0.20 x 0.13 x 0.035 | from -0.41, ±0.05, 0.09, tips at x = -0.60 | #7A4B3C |

- Front flipper rest: lying on the ice, pointing forward-out 35°, underside at z = 0. Reach from the centre line 0.62.
- Sweep radius about the root: nose 0.63, tail 0.60. In the "spin" pose the left flipper tip is at 1.02 (length stretch 150%).

**Bones and controls:** root; hips; spine1 (belly); spine2 (chest, drives `bp`); neck; head; jaw; eye.L/R (aim plus pop scale); lid upper/lower L/R; brow.L/R (angle, raise); pad.L/R; hero_whisker 1-3 (stretch-to target); flipper.L/R upper, paddle, tip; tail_base; rearflip.L/R; tusk.L/R (wobble only); squash lattice (pivot at root); attach empties `nose_seat` (head-local 0.50, 0, 0.53) and `head_top` (0.38, 0, 0.58).

**Shape keys (0 to 1 unless noted):**
- Eyes and brows: blink L/R; lid_narrow (0-1); eye pop by scale 1.0-3.0; brow angle -35..+35°, raise 0-0.03 m.
- Mouth: mouth_open (jaw 0-45°), smile, frown, grit, yawn (jaw 55° plus tongue), scream (jaw 50°, wide), pucker, sneeze_scrunch.
- Face: cheek_puff 0-1, pad_squint L/R, dizzy_spiral (iris texture swap).
- Body: belly_dent 0-2.0 (1.0 = 0.10 m dent centred on the front of the belly in sit pose, 2.0 = 0.20 m); belly_bulge 0-1 (+0.04); belly_suck 0-1 (for rear-thin); jiggle wave (lattice, ±3%).
- Squash/stretch 50-145%. Smear_x 0-1 (body elongates 160% along travel, 2-3 frames only).
- spin_blur_proxy: a swept disc mesh with radial streak texture, shown only while spin is at or above 25°/f.

**Named poses:**
- `lie`: default.
- `sit`: bp +50, propped on straight front flippers. Belly front surface is 0.30 ahead of root, z 0.2-0.55; head centre about z 0.75.
- `rear`: upright on tail base, bp +80, flippers spread high. Pivot is the tail-base contact at root - 0.41 along facing.
- `rear-thin`: rear plus ss 140, belly_suck 1, flippers pinned to chest, column radius 0.28.
- `flop`: ss 55, flippers splayed flat.
- `brake`: chin on ice, head pitch -15, front flippers reverse-windmilling.
- `anchor`: tusks 0.06 into the ice, bp -70 about the tusk point, tail fan up, front flippers dangling or braced.
- `spin`: lie, left flipper flung straight out sideways (tip r 1.02, underside z 0.16, top z 0.21), right paddle over mouth.
- `spin-tuck`: lie, both flippers pressed to flanks.
- `loaf`: lie, flippers tucked under chest, rear flippers swept to +Y.
- `laugh`: sit, head back.

**Cycles:**
- `waddle` (27 f, +0.49 m): f0 reach both flippers forward, ss 106; f8 plant, bp +12; f14 haul body forward, ss 92, belly stays on ice; f22 settle, ss 104; f27 = f0. Tail fan flaps once. Flipper palms on ice f8-f20.
- `paddle` (6 f): front flippers windmill alternately, palms slapping ice, no travel.
- `shiver` (8 f): ±1.5% ss, ±2° roll.
- `breath` (60 f): ss 100 to 103.

## TWITCH (lemming): 0.265 m tall, 0.19 m wide

| Part | Shape | Size | Centre | Colour |
|---|---|---|---|---|
| Body | egg ellipsoid | 0.085 (depth), 0.095 (width), 0.09 (height) | 0, 0, 0.105 | butterscotch #F2B45A; belly patch #F9D58C |
| Head | ellipsoid, no neck, overlaps body | 0.085, 0.09, 0.08 | 0.01, 0, 0.185 (top 0.265) | #F2B45A; forehead cap stripe #8A6238 |
| Cheeks x2 | spheres | r 0.035 | 0.055, ±0.05, 0.165 | cream #F6D9A0 |
| Nose | sphere | r 0.010 | 0.092, 0, 0.185 | pink #F08A8A |
| Buck teeth x2 | rounded boxes | 0.014 x 0.006 x 0.020 | 0.086, ±0.008, 0.155 | #FFFFFF |
| Mouth | cut-in with jaw | - | - | interior #8A3030; tongue #F59AA0 |
| Eyes x2 | spheres | r 0.032 | 0.062, ±0.04, 0.215 | sclera #FFFFFF; iris r 0.021 #7A4A22; pupil r 0.012 #140A06; highlights |
| Lids, brows | shells; capsules 0.035 long | - | - | lids #E3A04C; brows #6B4A2E |
| Ears x2 | half-spheres | r 0.02 | -0.01, ±0.07, 0.245 | inner #E9A08A |
| Arms x2 | capsules plus hand spheres (3 finger nubs) | 0.065 long, r 0.013; hand r 0.017 | shoulder 0.02, ±0.085, 0.15 | #F2B45A; hands #EFC08A |
| Feet x2 | flat ellipsoids, short leg stub above | 0.075 x 0.035 x 0.02 | 0.015, ±0.045, 0.01 | #D9A066; soles #C98F5A |
| Tail | sphere | r 0.014 | -0.085, 0, 0.06 | #F2B45A |
| Whiskers | 3 per cheek | 0.05 long, r 0.002 | - | #FFF4E0 |

**Bones and controls:** root; body; head (yaw ±70, pitch ±40); jaw; eye.L/R; lids; brow.L/R; ear.L/R; arm.L/R (upper, hand); leg.L/R; foot.L/R; tail; `puff` (scales the body-plus-head group about pivot (0, 0, 0.02), range 1.0-2.3; limbs keep base size and ride the surface; at 2.0 height is 0.51 and half-width 0.19); squash lattice; `balloon_stretch` (elongates along velocity 100-180%).

**Shape keys:** blink L/R; lid_narrow; eye pop 1.0-3.0; brow angle ±35°; mouth_open; grin (teeth forward); smug (one-sided smile); frown; grit; scream; pucker (balloon valve); tongue_out; cheek_puff 0-1; blush 0-1 (cheek colour to #F27C6A); ear_twitch; squash/stretch 30-180% (30% = "spent balloon" or flat).

**Named poses:**
- `stand`.
- `skate`: lean 10°, hands clasped behind back.
- `nap-side`: lying on left side facing camera, head on paws, max height 0.19.
- `nap-back`: on back, hands behind head, one leg crossed, max height 0.19.
- `push`: lean 30°, arms straight out.
- `backpedal`: upright, arms windmilling, feet running backward.
- `kungfu`: crane stance, one leg up, one arm high, one low.
- `kick`: flying side kick, lead foot 0.23 ahead of body centre at puff 2.0.
- `chop`: one arm raised or struck.
- `flat`: ss 45, belly to ice, height 0.117.
- `surf`: knees bent, arms out.
- `seated`: on bottom, legs forward.
- `hug-nose`, `reins`: seated on nose_seat.
- `spent`: ss 30, limp.
- `balloon`: pucker, stretched along path.

**Cycles:** `skate` (24 f, 0.69 m; glide foot always on ice, push foot lifts 0.03); `scamper` (8 f, feet blur, body bob 5 mm); `logrun` (6 f per step, backpedal); `toe-wiggle` (16 f); `shiver` (8 f).

---

# B) SET, CAMERA AND LIGHT

**Floe.** One slab 0.5 m thick, top at z = 0, 6 cm bevelled lip, sides shading to deep turquoise.
- Outline, counter-clockwise: (-7.0, -2.0), (-5.5, -3.2), (-2.5, -3.5), (0.5, -3.4), (3.0, -3.6), (5.0, -3.0), (5.9, -1.0), (5.75, 1.6), (5.6, 4.2), (4.2, 5.3), (1.4, 5.2), then the inlet, then (-1.4, 4.6), (-3.5, 4.8), (-6.0, 3.6), (-7.2, 1.0).
- Inlet: wall down x = 1.4 to (1.4, 2.15), semicircle centre (0, 2.15) r 1.4 through (0, 0.75) to (-1.4, 2.15), wall up x = -1.4.
- Top material: glossy turquoise ice #9FE6E6, roughness 0.15, faint white fracture-line texture, one reflection probe.
- Snow zone: matte dusting #F4FBFF on x < -3.1 with a feathered edge. The snowball grows only here.

**Raft (pre-cut tongue).** Bounded by x = ±0.85 from the inlet edge down to y = 0 and the semicircle r 0.85 centred S through (0, -0.85).
- The mesh swap from one-piece floe to floe-plus-raft happens under the flash at frame 5267. Seams are coincident until the crack line reveals.

**Sunbeam spot S** = (0, 0, 0), radius 0.6, soft edge 25%.
- Spotlight high on the sun side aimed at S, colour #FFD98A, bright enough to read 1.5 stops over the surrounding ice.
- A faint additive cone mesh (6% opacity, no volumetrics) and a warm glow decal on the ice.
- The beam is parented to the raft from 5420. A second beam is used for the Button.

**Keep-out:** no root may enter water (the inlet, or outside the outline). During 5267-5880 the notch left by the raft is also water.

**Water.** Flat plane at z = -0.18, teal #2FA7B8 going peach at the horizon, glossy, static bump with slow UV scroll, sun glitter path toward azimuth 70°.

**Sky.** Gradient: horizon peach #FFC9A8, mid pink #F7A8C4, top lavender #B9A3E0; soft cloud streaks; sun disc #FFF3C4 with bloom at azimuth 70° (20° right of +Y), elevation 7°.

**Icebergs.** Six bevelled bergs 40-90 m out, pale blue #BFD9F2 with lavender shade: three back-left (azimuth 100-140°), two back-right (30-55°), one small at 85°. None behind the inlet's sun path.

**Light.**
- Key: sun lamp azimuth 70°, elevation 14° (cheated above the disc for shorter shadows), 3200 K (#FFB36B), strength 3.5, soft shadow angle 3°. It gives a warm rim from back-right.
- Fill: large area light front-left at (-6, -8, 5), #FFE1D6, at 40% of key.
- World light: pink, strength 1.0.
- Ice bounce: turquoise area light from below-front, 10%.

**Named cameras** (16:9, 36 mm sensor):
- `WIDE`: 35 mm, pos (0, -10, 1.3), target (0, 0.5, 0.45). Sees x ±5.1 at y = 0; sun upper right.
- `DASH`: 40 mm, pos (0, -7.5, 1.1), target (0, 0, 0.4). Sees x ±3.4.
- `DUEL`: 50 mm, pos (0.6, -4.2, 0.45), target (0.6, 0, 0.4).
- `DUELW`: 40 mm, pos (0.4, -5.6, 0.5), target (0.4, 0, 0.45). Sees x -2.1..2.9.
- `BUTTON`: 50 mm, pos (0.45, -5.6, 0.55), target (0.45, -1.9, 0.3).
- Others are given per beat.
- Motion blur on, shutter 0.5. Depth of field only on 85 mm close-ups (f/4).

**Colour and light cues by beat:**
- B00: starts over-exposed gold, settles to base.
- B03c: beam +10%, Tusko slightly cooler.
- B06a: 1-frame white flash at 3164.
- B07: saturation +8%, vignette 15%, fill -15% (drama).
- B08e: 2-frame cool flash at 4908.
- 5267: white flash.
- B09d (5760-5820): fill tint to lavender #D9D2F2, exposure -0.3 stop, beam gone (it left on the raft).
- B10b (5970-6040): second beam slides in, exposure back to base, +5% warm.
- B11: iris to black, then end card.

---

# C) FRAME PLAN (60 fps)

```yaml
# ---------------- B00 GLOW FILMS OPEN ----------------
- id: B00
  frames: [0, 240]
  purpose: Brand open; the Glow Films light descends from the sun and becomes the story's sunbeam.
  gag: none (promise of warmth)
  camera: {lens: 35, pos: [0,-10,1.3], move: "f0-110 aimed at the sun disc (yaw 20deg right of +Y, pitch +7), slow 3% push; f110-225 tilt/pan down, eased, to WIDE target (0,0.5,0.45); f225-240 settle"}
  music: "f0 warm pad swell; f100-215 harp gliss down; f215 chime"
  keys:
    - {f: 0,   el: screen, note: "full-frame gold-white glare, exposure +3 stops"}
    - {f: 40,  el: screen, note: "glare resolved to sun disc in pink sky"}
    - {f: 44,  el: title,  note: "'Glow Films' handwritten stroke reveal starts (2D overlay, warm white #FFF8E6 with gold glow, centred, baseline just under the sun)"}
    - {f: 130, el: title,  note: "reveal complete; hold"}
    - {f: 100, el: beam,   note: "gold light ribbon starts growing from the sun toward S"}
    - {f: 165, el: title,  note: "fade out begins (gone by 195)"}
    - {f: 215, el: beam,   note: "ribbon touches ice at S; bloom ring r 0 to 0.9 over 10 f; spot at full", sfx: "chime + soft shimmer"}
    - {f: 240, el: set,    note: "empty floe, spot established, ribbon thinned to the faint cone"}

# ---------------- B01 SETUP ----------------
- id: B01a
  frames: [240, 440]
  purpose: Introduce both and their contrasting movement.
  gag: sleepy heavy waddle vs smug effortless skate
  camera: WIDE, locked
  music: "f240 tuba theme (Tusko); f300 piccolo + xylophone counter-theme (Twitch)"
  keys:
    - {f: 240, c: TU, p: [-6.0,0,0], face: 0, pose: lie, cycle: "waddle x7 (27 f each) to f429", loa: "low sagging C", head: [-5,0,0], eye: "ice ahead", lids: 0.5, brow: 8, mouth: closed, contact: "belly on ice throughout; palms on ice f8-20 of each cycle", sfx: "squeak-flump each cycle at cycle f14"}
    - {f: 321, c: TU, p: [-4.53,0,0], mouth: yawn, head: [20,0,0], lids: 0.1, note: "yawn spans f321-363, waddle continues"}
    - {f: 363, c: TU, p: [-3.79,0,0], mouth: closed, head: [-5,0,0], lids: 0.5}
    - {f: 429, c: TU, p: [-2.6,0,0], ss: 104}
    - {f: 440, c: TU, ss: 100, pose: lie}
    - {f: 300, c: TW, p: [6.0,0,0], face: 180, pose: skate, cycle: "skate x5.25 (24 f) to f426", loa: "forward-leaning S", head: [10,0,0], eye: "horizon", lids: 0.6, brow: 0, mouth: smug, contact: "glide foot on ice, alternate", sfx: "skate swish each stride"}
    - {f: 426, c: TW, p: [2.4,0,0], face: 180}
    - {f: 430, c: TW, face: 270, ss: 85, note: "hockey stop side-on; keyed ice-fleck puff (8 flecks, 12 f)", sfx: "shhk"}
    - {f: 438, c: TW, face: 180, ss: 100, pose: stand, limbs: "hands still behind back"}
- id: B01b
  frames: [440, 520]
  purpose: Both discover the sunbeam.
  gag: identical greedy delight, one beat apart
  camera: WIDE, locked
  music: "sparkle (celesta) f446 and f462"
  keys:
    - {f: 446, c: TU, head: [15,0,0], eye: S, pop: "1.4@4/12/10", lids: 1, brow: 15, mouth: open, sfx: "soft gasp"}
    - {f: 470, c: TU, mouth: smile, lids: 0.7, head: [8,0,8]}
    - {f: 462, c: TW, head: [0,-10,0], eye: S, pop: "1.3@3/10/8", lids: 1, mouth: grin}
    - {f: 480, c: TW, limbs: "paws rub together in front (8 f cycle x4)", mouth: smug}
- id: B01c
  frames: [520, 590]
  purpose: Tusko's want is a nap.
  gag: he mimes the pillow
  camera: {lens: 85, pos: [-2.6,-3.4,0.5], tgt: [-2.3,0,0.42], move: locked}
  music: "tuba, lullaby turn"
  keys:
    - {f: 520, c: TU, head: [8,-20,6], eye: S, lids: 0.7, mouth: smile}
    - {f: 540, c: TU, head: [0,-20,25], lids: 0, limbs: "right paddle raised under cheek as pillow", note: "contact: cheek rests on paddle, tangent"}
    - {f: 570, c: TU, head: [8,-20,0], lids: 0.8, limbs: "paddle back to ice", mouth: smile, sfx: "happy sigh"}
- id: B01d
  frames: [590, 650]
  purpose: Twitch's want is the same nap, then he spots the rival.
  gag: smug stretch cut short
  camera: {lens: 85, pos: [2.5,-2.6,0.3], tgt: [2.4,0,0.17], move: locked}
  music: "piccolo; stops dead at f640"
  keys:
    - {f: 590, c: TW, face: 200, eye: S, mouth: smug, limbs: "arms stretch overhead", ss: 108}
    - {f: 612, c: TW, mouth: yawn, lids: 0.1, ss: 100, limbs: "one paw pats mouth"}
    - {f: 636, c: TW, lids: 1, eye: "TU.eyes (off left)", head: [0,15,0]}
    - {f: 640, c: TW, pop: "1.6@3/8/8", brow: -10, mouth: closed, sfx: "record-scratch pizzicato"}
- id: B01e
  frames: [650, 720]
  purpose: Rivalry declared.
  gag: western stand-off between a blob and a puffball
  camera: WIDE, locked
  music: "f660 whistle + single guitar-like pizz sting; f700 snare roll"
  keys:
    - {f: 656, c: TU, head: [10,0,0], eye: TW.eyes, pop: "1.5@3/8/8", brow: 0}
    - {f: 676, c: TU, lids: 0.45, brow: -22, mouth: frown}
    - {f: 676, c: TW, lids: 0.45, brow: -25, mouth: grit, eye: TU.eyes}
    - {f: 690, c: TW, eye: S, note: "eyes flick to S and back (6 f)"}
    - {f: 694, c: TU, eye: S, note: "same flick, 4 f later"}
    - {f: 710, c: TU, ss: 88, head: [-5,0,0], loa: "coiled C"}
    - {f: 712, c: TW, ss: 80, limbs: "skater crouch, arms back", loa: "coiled"}

# ---------------- B02 FIRST DASH ----------------
- id: B02a
  frames: [720, 860]
  purpose: Twitch wins the spot instantly; Tusko has no traction.
  gag: Twitch is asleep before Tusko has moved an inch
  camera: DASH, locked
  music: "galloping pizzicato; xylophone run f730-764"
  keys:
    - {f: 720, c: TW, p: [2.4,0,0], ss: 80, pose: skate}
    - {f: 728, c: TW, ss: 140, note: "smear f728-730"}
    - {f: 730, c: TW, p: [2.3,0,0], ss: 115, interp: lin, sfx: "zip"}
    - {f: 764, c: TW, p: [0.15,0,0], ss: 100, face: 180}
    - {f: 776, c: TW, p: [0,0,0], face: 630, note: "one 360 pirouette decelerating, ends facing 270 (camera)", limbs: "arms up ta-da", mouth: grin, sfx: "ting"}
    - {f: 790, c: TW, limbs: "pats an imaginary pillow x3 (f796, f806, f816)", mouth: smug}
    - {f: 826, c: TW, ss: 90}
    - {f: 840, c: TW, pose: nap-side, ref: c, p: [0,0,0.095], lids: 0, mouth: smile, contact: "left side on ice at S", sfx: "tiny snore begins (loops to f906)"}
    - {f: 720, c: TU, p: [-2.6,0,0], ss: 88}
    - {f: 730, c: TU, ss: 104, cycle: "paddle (6 f) to f860", loa: "straining forward", head: [5,0,0], eye: S, lids: 1, brow: -15, mouth: grit, contact: "belly on ice; palms slap ice alternately", sfx: "squeak-squeak loop"}
    - {f: 800, c: TU, p: [-2.5,0,0], eye: "TW (asleep)", brow: 10, note: "double-take at the sleeping Twitch, paddling never stops"}
    - {f: 860, c: TU, p: [-2.45,0,0], brow: -20}
- id: B02b
  frames: [860, 1034]
  purpose: The Long Slide: Tusko overshoots and scoops Twitch.
  gag: no brakes; Twitch jumps in fright and lands on the passing nose
  camera: DASH, locked
  music: "tuba accelerando; slide-whistle up f900-926; cymbal f926"
  keys:
    - {f: 860, c: TU, p: [-2.45,0,0], note: "traction: both palms grip, one big haul", ss: 92}
    - {f: 872, c: TU, p: [-2.3,0,0], ss: 108, mouth: grin}
    - {f: 886, c: TU, p: [-1.95,0,0]}
    - {f: 900, c: TU, p: [-1.6,0,0], interp: lin, note: "now constant 0.0425 m/f (2.55 m/s) to exit", pop: "1.8@3/14/6", brow: 25, mouth: scream, sfx: "ice-slide squeal starts"}
    - {f: 906, c: TU, pose: brake, head: [-15,0,0], limbs: "flippers reverse-windmill (6 f cycle)", contact: "chin and belly on ice"}
    - {f: 921, c: TU, p: [-0.70,0,0]}
    - {f: 926, c: TU, p: [-0.49,0,0], note: "nose_seat passes x = 0"}
    - {f: 906, c: TW, note: "ear twitch", sfx: "snore stops"}
    - {f: 912, c: TW, lids: 0.5, note: "one eye (camera side) opens", eye: "TU"}
    - {f: 916, c: TW, lids: 1, pop: "2.2@2/8/6", mouth: scream}
    - {f: 918, c: TW, pose: stand, p: [0,0,0], ss: 60, note: "2-frame startled squash"}
    - {f: 920, c: TW, ss: 135}
    - {f: 924, c: TW, p: [0,0,0.56], ss: 100, limbs: "limbs starfished"}
    - {f: 926, c: TW, attach: "TU nose_seat (child-of ON)", pose: hug-nose, face: "opposite to TU (face to face)", ss: 70, contact: "bottom on nose_seat, arms round the nose bridge", sfx: "boink"}
    - {f: 930, c: TW, ss: 120, note: "streams back along travel for 4 f"}
    - {f: 936, c: TW, ss: 100, eye: TU.eyes}
    - {f: 936, c: TU, eye: "TW (cross-eyed)", pop: "1.6@3/10/8", brow: 20}
    - {f: 1034, c: TU, p: [4.1,0,0], note: "tail clears frame right"}
- id: B02c
  frames: [1034, 1060]
  purpose: Comic pause on the empty beam.
  gag: the prize sits unclaimed
  camera: DASH, locked
  music: "silence; offscreen fading squeal"
  keys:
    - {f: 1034, el: set, note: "empty; one ice fleck drifts down and lands at f1052", sfx: "tick"}
- id: B02d
  frames: [1060, 1200]
  purpose: The slide arcs round the floe's east rim; Twitch steers by whisker.
  gag: reins on a runaway walrus, skirting the rim by a hand's width
  camera: {lens: 40, pos: [6.6,-2.6,1.3], tgt: "TU head (tracking pan)", move: "pan only"}
  music: "chase gallop, tuba + piccolo in unison; rim-skirt trill f1125-1150"
  path: "TU root: straight (3.0,0) to (3.6,0) f1060-1075, then arc centre (3.6,1.6) r 1.6, heading h = 1.4424*(f-1075) deg, pos = (3.6+1.6 sin h, 1.6-1.6 cos h). Facing = h + 10*sin((f-1075)*12deg) (fishtail)."
  keys:
    - {f: 1060, c: TU, p: [3.0,0,0], face: 0, pose: brake, limbs: "flippers paddling uselessly", eye: TW, mouth: scream, interp: lin}
    - {f: 1096, c: TU, p: [4.40,0.21,0]}
    - {f: 1117, c: TU, p: [4.99,0.80,0]}
    - {f: 1137, c: TU, p: [5.20,1.60,0], note: "closest to rim (rim x = 5.75): right paddle tip may overhang, root stays on ice", eye: "rim", pop: "2.0@3/10/8"}
    - {f: 1158, c: TU, p: [4.99,2.40,0]}
    - {f: 1179, c: TU, p: [4.40,2.99,0]}
    - {f: 1200, c: TU, p: [3.60,3.20,0]}
    - {f: 1060, c: TW, pose: hug-nose, eye: TU.eyes, mouth: grit}
    - {f: 1076, c: TW, face: "same as TU", note: "hops 180 on the seat (6 f), now faces forward", pose: seated}
    - {f: 1088, c: TW, eye: rim, pop: "2.4@2/8/6", mouth: scream}
    - {f: 1094, c: TW, pose: reins, limbs: "both paws grab hero whisker (TU's left) and haul back-left", contact: "paws round hero whisker; whisker stretch 1.3", sfx: "twang"}
    - {f: 1100, c: TU, head: [-10,12,8], note: "left pad_squint 1, head yawed left by the pull"}
    - {f: 1140, c: TW, ss: 110, note: "leans far left on the reins through the rim pass"}
    - {f: 1182, c: TW, eye: S, pop: "1.5@3/10/8", mouth: grin}
    - {f: 1196, c: TW, limbs: "right paw points at S, left keeps the whisker"}

# ---------------- B03 TUSK ANCHOR ----------------
- id: B03a
  frames: [1200, 1234]
  purpose: Tusko brakes with the Tusk Anchor.
  gag: the one braking method that works, far too well
  camera: {lens: 50, pos: [1.05,1.0,0.35], tgt: "TU head", move: "slight pan; they come straight at lens"}
  music: "gallop; f1222 held brass; f1233 THUNK + tuba blat"
  path: "arc continues to h = 227.9 at f1233, root A = (2.41,2.67)"
  keys:
    - {f: 1206, c: TU, eye: S, pop: "1.5@3/8/6", brow: 0}
    - {f: 1212, c: TU, brow: -25, mouth: grit}
    - {f: 1221, c: TU, p: [2.80,2.99,0]}
    - {f: 1222, c: TU, head: [35,0,0], ss: 110, note: "anticipation: head rears back, tusks glint (f1226)", sfx: "ting"}
    - {f: 1230, c: TU, head: [40,0,0], note: "smear_x 1 over f1230-1233"}
    - {f: 1233, c: TU, p: [2.41,2.67,0], face: 228, pose: anchor, bp: -30, head: [-20,0,0], ss: 75, contact: "both tusk tips 0.06 into ice at G = (2.04,2.25); crack-star collar decal appears", sfx: "THUNK"}
    - {f: 1212, c: TW, limbs: "lets go of the whisker, both arms up, cheering", mouth: grin}
    - {f: 1230, c: TW, mouth: open, pop: "1.8@2/4/4"}
- id: B03b
  frames: [1234, 1300]
  purpose: Twitch is thrown into the sunbeam.
  gag: he lands already in nap pose
  camera: WIDE, locked (cut on impact +1)
  music: "f1234 slide-whistle down to f1279; f1279 soft timp + harp pluck"
  keys:
    - {f: 1238, c: TU, bp: -85, ss: 115, note: "rear end whips up and over-rotates"}
    - {f: 1241, c: TU, bp: -66}
    - {f: 1247, c: TU, bp: -74, note: "impact wobble +-3deg at 8 f period, decaying", sfx: "tusk wobble (boing-oing-oing)"}
    - {f: 1265, c: TU, bp: -70, ss: 100, limbs: "tail fan up, front flippers dangling"}
    - {f: 1233, c: TW, attach: "OFF", ref: c, p: [2.07,2.30,0.55], note: "launched along heading 228", ss: 130}
    - {f: 1243, c: TW, p: [1.62,1.80,1.10], note: "2 forward tumbles f1233-1268, limbs flailing", mouth: scream}
    - {f: 1254, c: TW, p: [1.13,1.25,1.40], note: "apex"}
    - {f: 1268, c: TW, p: [0.49,0.55,0.85], eye: S, pose: nap-back, mouth: smug, note: "sees the beam, snaps to nap pose mid-air"}
    - {f: 1279, c: TW, p: [0,0,0.06], ss: 55, contact: "back on ice at S", sfx: "pomf"}
    - {f: 1288, c: TW, p: [0,0,0.21], ss: 108}
    - {f: 1296, c: TW, p: [0,0,0.095], ss: 100, lids: 0, face: 270}
- id: B03c
  frames: [1300, 1560]
  purpose: BIG LAUGH 1: Tusko stuck tail-up, watching Twitch nap.
  gag: winner asleep in foreground, loser planted like a garden ornament behind
  camera: {lens: 45, pos: [-1.5,-2.5,0.32], tgt: [1.2,1.4,0.45], move: "locked; Twitch foreground left, Tusko background right"}
  music: "f1296 muted-trumpet wah-wah; then lazy clarinet; tuba grumbles on each tug"
  keys:
    - {f: 1306, c: TU, eye: TW, lids: 1, brow: 10, head: [10,0,0]}
    - {f: 1330, c: TU, note: "blink, blink (f1330, f1340)"}
    - {f: 1350, c: TU, limbs: "palms planted, pushes", ss: 115, brow: -15, mouth: grit, contact: "palms on ice; tusks stay in", sfx: "strain squeak"}
    - {f: 1376, c: TU, ss: 100, bp: -70, note: "releases, wobble 16 f", sfx: "boing"}
    - {f: 1400, c: TU, eye: TW, brow: -25}
    - {f: 1420, c: TU, note: "cheek_puff 1, blush", mouth: closed}
    - {f: 1450, c: TU, limbs: "frantic: rear flippers flap in the air (6 f cycle), body yaw +-8", note: "to f1500", sfx: "flap-flap"}
    - {f: 1500, c: TU, bp: -60, limbs: "tail fan droops", brow: 15, mouth: frown, note: "gives up, sags"}
    - {f: 1520, c: TU, sfx: "sigh (lip flutter)"}
    - {f: 1540, c: TU, lids: 0.5, brow: -15, eye: TW, note: "flat glare, one slow blink at f1550"}
    - {f: 1310, c: TW, limbs: "arms stretch overhead", mouth: yawn}
    - {f: 1340, c: TW, pose: nap-back, limbs: "legs crossed; toe-wiggle cycle", mouth: smug, lids: 0}
    - {f: 1400, c: TW, lids: 0.5, eye: TU, note: "camera-side eye only"}
    - {f: 1410, c: TW, limbs: "fingers waggle a little wave (to f1440)"}
    - {f: 1450, c: TW, lids: 0, limbs: "hands back behind head"}
- id: B03d
  frames: [1560, 1800]
  purpose: Tusko works himself free.
  gag: three failed pulls, then a wag that winds him up like a spring
  camera: {lens: 50, pos: [5.0,0.33,0.6], tgt: [2.2,2.45,0.45], move: locked (Tusko in profile, facing screen-left)}
  music: "tuba ostinato rising a step per pull; f1796 cork pop"
  keys:
    - {f: 1570, c: TU, eye: "own tusks", brow: 10, note: "thinks"}
    - {f: 1590, c: TU, ss: 90, limbs: "palms planted wide"}
    - {f: 1600, c: TU, ss: 120, note: "pull 1: neck stretch", mouth: grit, sfx: "creak"}
    - {f: 1620, c: TU, ss: 124}
    - {f: 1622, c: TU, ss: 88, sfx: "snap-boing"}
    - {f: 1650, c: TU, ss: 100}
    - {f: 1660, c: TU, ss: 88}
    - {f: 1670, c: TU, ss: 135, note: "pull 2"}
    - {f: 1696, c: TU, limbs: "palms slip outward", ss: 80, note: "chin splats (tusks still in)", sfx: "squeak-splat"}
    - {f: 1726, c: TU, ss: 100, brow: -20}
    - {f: 1734, c: TU, pop: "1.3@3/6/6", note: "idea"}
    - {f: 1740, c: TU, note: "wag: body yaw about G +-20 at 16 f period, growing linearly to +-45 by f1788; rear flippers trail", sfx: "ice crackle, rising"}
    - {f: 1788, c: TU, note: "yaw -45 (anticipation, held 4 f)"}
    - {f: 1796, c: TU, bp: -20, ss: 120, note: "POP: tusks out; two small ice chips fly (keyed, 20 f, shrink to 0)", contact: "tusks leave ice", sfx: "cork pop"}
    - {f: 1800, c: TU, p: [2.41,2.67,0.10], bp: 0, face: 228, pose: spin}

# ---------------- B04 SPIN TOP ----------------
- id: B04a
  frames: [1800, 2000]
  purpose: Freed, Tusko drifts toward the beam, spinning.
  gag: the curling stone that cannot stop turning
  camera: {lens: 35, pos: [0,-10,2.4], tgt: [0.8,0.8,0.3], move: locked (higher WIDE to read the spin)}
  music: "music-box waltz, 1 bar per revolution; whoosh each time the flipper passes camera side"
  rule: "TU facing = 228 + 6.2*(f-1800) for f1800-2344 (CCW, one turn per 58.06 f). Left flipper direction = facing + 90."
  keys:
    - {f: 1800, c: TU, p: [2.41,2.67,0.10], pose: spin}
    - {f: 1806, c: TU, p: [2.40,2.60,0], ss: 85, contact: "belly on ice from here", sfx: "flump"}
    - {f: 1814, c: TU, ss: 100, eye: "dizzy_spiral on from f1860", mouth: frown, limbs: "left flipper out straight (150%), right paddle over mouth"}
    - {f: 1860, c: TU, p: [2.36,1.95,0]}
    - {f: 1910, c: TU, p: [2.05,1.15,0]}
    - {f: 1952, c: TU, p: [1.25,0.30,0], note: "must be at least 1.2 m from S at this flipper pass"}
    - {f: 2000, c: TU, p: [0.95,0,0], note: "spin centre C; holds here to f2440"}
    - {f: 1800, c: TW, pose: nap-back, p: [0,0,0.095], ref: c, lids: 0, note: "asleep, toe-wiggle"}
- id: B04b
  frames: [2000, 2344]
  purpose: The revolving door.
  gag: every turn the flipper clears Twitch out of the beam; he adapts, gets cocky, then gets a ride
  camera: same as B04a
  music: "waltz; rim-shot on each slap; snare flam on each hop"
  flipper_pass_frames_at_S: [2010, 2068, 2126, 2184, 2242, 2300]
  keys:
    - {f: 2008, c: TW, note: "flipper leading face 1 frame away"}
    - {f: 2010, c: TW, ss: 60, note: "SLAP 1: squash along -Y for 2 f", contact: "flipper leading face tangent to his side", sfx: "slap"}
    - {f: 2012, c: TW, p: [0,-0.30,0.095], ss: 120, note: "leaves faster than the flipper tip (0.15 m/f), spinning on his back"}
    - {f: 2030, c: TW, p: [0,-1.70,0.095], ss: 100}
    - {f: 2034, c: TW, pose: seated, p: [0,-1.70,0], lids: 1, eye: "left, right", brow: 10}
    - {f: 2040, c: TW, eye: TU, brow: -25, mouth: grit}
    - {f: 2044, c: TW, pose: stand, face: 90, cycle: "scamper to f2062"}
    - {f: 2062, c: TW, p: [0,0,0], limbs: "wags a finger at Tusko", mouth: open}
    - {f: 2068, c: TW, ss: 60, note: "SLAP 2 mid-scold", sfx: "slap"}
    - {f: 2088, c: TW, p: [0,-1.70,0.06], pose: flat, note: "face-down starfish"}
    - {f: 2092, c: TW, head: [30,0,0], mouth: grit, brow: -30}
    - {f: 2098, c: TW, pose: stand, ss: 80, note: "creeps back crouched to f2118"}
    - {f: 2120, c: TW, p: [0,0,0], eye: "flipper tip", ss: 80}
    - {f: 2123, c: TW, pose: flat, ss: 45, note: "ducks: top at 0.117, flipper underside 0.16"}
    - {f: 2126, c: TW, note: "PASS 3 over him", sfx: "whoosh"}
    - {f: 2132, c: TW, pose: stand, ss: 110, mouth: grin, limbs: "thumbs to chest"}
    - {f: 2150, c: TW, limbs: "leans on an imaginary wall, inspects nails", mouth: smug, eye: "own paw"}
    - {f: 2176, c: TW, ss: 80, eye: "flipper tip"}
    - {f: 2180, c: TW, ss: 125}
    - {f: 2184, c: TW, p: [0,0,0.42], ss: 100, note: "PASS 4: skipping-rope hop, flipper top 0.21 below", limbs: "knees tucked", sfx: "flam"}
    - {f: 2190, c: TW, p: [0,0,0], ss: 85}
    - {f: 2196, c: TW, ss: 100, mouth: grin}
    - {f: 2234, c: TW, ss: 80}
    - {f: 2238, c: TW, ss: 125}
    - {f: 2242, c: TW, p: [0,0,0.48], face: 450, note: "PASS 5: hop with a 360 pirouette (face 90 to 450)", sfx: "flam + ting"}
    - {f: 2250, c: TW, p: [0,0,0], face: 270, ss: 85}
    - {f: 2256, c: TW, ss: 100, limbs: "arms out, deep bow to camera", head: [-30,0,0], lids: 0, mouth: smug}
    - {f: 2290, c: TW, lids: 1, pop: "2.0@2/6/4", note: "hears the whoosh mid-bow", sfx: "whoosh approaching"}
    - {f: 2294, c: TW, ss: 70}
    - {f: 2296, c: TW, ss: 130}
    - {f: 2299, c: TW, p: [0.02,-0.06,0.50], ss: 100}
    - {f: 2302, c: TW, attach: "TU left paddle top (child-of ON), 0.90 from TU root", pose: surf, ss: 85, contact: "both soles on the top face of the paddle (z 0.21)", sfx: "tap"}
    - {f: 2308, c: TW, ss: 100, limbs: "arms out, wobbling", mouth: open, pop: "1.5@3/8/8"}
    - {f: 2316, c: TW, note: "passes camera side: waves at camera", mouth: grin, eye: CAM}
    - {f: 2336, c: TW, mouth: smug, limbs: "arms folded, riding"}
    - {f: 2342, c: TU, note: "hiccup: paddle tip flicks up 15deg in 2 f", sfx: "hic"}
    - {f: 2344, c: TW, attach: OFF, ref: c, p: [0.95,0.90,0.35], ss: 130, note: "flung due west (paddle points 90)", mouth: scream, sfx: "zing"}
- id: B04c
  frames: [2344, 2400]
  purpose: Twitch lands in the snow; Tusko winds down.
  gag: exit by revolving door
  camera: same; slow pan left 4deg following Twitch f2344-2392
  music: "waltz ritardando; slide-whistle f2344-2392; snow 'pumf' f2392"
  rule: "TU angular speed eases linearly from 6.2 deg/f at f2344 to 0 at f2440; final facing about 299 (3899 cumulative)."
  keys:
    - {f: 2356, c: TW, p: [-0.35,0.92,1.10], note: "tumbling"}
    - {f: 2368, c: TW, p: [-1.65,0.94,1.50]}
    - {f: 2380, c: TW, p: [-2.95,0.93,1.10]}
    - {f: 2392, c: TW, p: [-4.20,0.90,0.08], ss: 55, contact: "lands in snow dusting; keyed snow puff (mesh, 24 f, scale up and fade)", sfx: "pumf"}
    - {f: 2400, c: TW, p: [-4.45,0.70,0.08], ss: 90}
    - {f: 2344, c: TU, pose: spin, eye: "dizzy_spiral", mouth: frown}

# ---------------- B05 BIG ROLL ----------------
- id: B05a
  frames: [2400, 2500]
  purpose: Twitch's idea: a snowball.
  gag: revenge by bowling
  camera: {lens: 40, pos: [-4.6,-4.0,0.8], tgt: [-4.6,1.0,0.3], move: locked}
  music: "sneaky bassoon + xylophone; 'ding' f2444"
  keys:
    - {f: 2400, c: TW, p: [-4.45,0.70,0.08]}
    - {f: 2420, c: TW, p: [-4.6,0.50,0], pose: seated, face: 270, note: "sits up out of the puff"}
    - {f: 2412, c: TW, note: "shake-off f2412-2424 (4 f cycle), snow flecks keyed"}
    - {f: 2430, c: TW, eye: "east (off right)", brow: -30, mouth: grit}
    - {f: 2444, c: TW, eye: "own paws (snow in them)", pop: "1.5@3/8/8", brow: 10, mouth: open, sfx: "ding"}
    - {f: 2456, c: TW, pose: stand, limbs: "packs snow between paws; pats at f2462, f2472, f2482", sfx: "pat x3"}
    - {f: 2492, c: TW, limbs: "sets ball (r 0.05) on the ice at (-4.6,0.40)", face: 0, contact: "ball on ice"}
    - {f: 2496, c: TW, mouth: grin, brow: -20, eye: "east"}
- id: B05b
  frames: [2500, 2740]
  purpose: The Big Roll: the ball outgrows him.
  gag: pushing becomes hanging on becomes running on top
  camera: "f2500-2590 and f2650-2700: same as B05a, pan to keep ball centred. f2590-2650: cutaway (see keys). f2700 on: WIDE with tgt (-1.5,0.5,0.5), easing to WIDE target by f2800."
  music: "snowball rumble (low strings tremolo) rising with radius; bassoon to full orchestra by f2700"
  path: "ball centre (x,y) = (-4.6 + 1.2 sin q, 1.6 - 1.2 cos q), q = heading 0 to 360 over f2500-2740 (ease-in 30 f); z = r. Roll rotation: d(angle) = d(distance)/r each frame, about the axis perpendicular to heading."
  ball_radius: {2500: 0.05, 2560: 0.12, 2620: 0.22, 2680: 0.34, 2720: 0.42, 2740: 0.46, 2800: 0.55, after: 0.55}
  keys:
    - {f: 2500, c: TW, pose: push, face: "= heading", p: "ball centre - (r + 0.11)*heading_dir", cycle: scamper, mouth: grin, contact: "both palms on ball rear surface; soles on ice"}
    - {f: 2560, c: TW, mouth: grin, eye: ball, note: "ball at his waist"}
    - {f: 2590, c: TU, note: "CUTAWAY f2590-2650, cam lens 50 pos (0.8,-4.6,0.6) tgt (0.8,-0.5,0.35)"}
    - {f: 2620, c: TW, brow: 10, note: "ball at head height: he can no longer see over it"}
    - {f: 2660, c: TW, limbs: "arms stretched up the ball, pushing on tiptoe", mouth: grit, brow: 20}
    - {f: 2700, c: TW, pop: "1.8@3/10/8", note: "ball now out-running him; paws stuck in the snow", mouth: scream}
    - {f: 2716, c: TW, attach: "ball surface (child-of ON), rear equator", note: "feet leave the ice"}
    - {f: 2724, c: TW, note: "carried up: 45deg from top, body flat against ball", ss: 85}
    - {f: 2732, c: TW, attach: "OFF; from here root = ball top (x,y of ball centre, z = 2r)", pose: backpedal, face: "= heading", cycle: logrun, contact: "soles on ball top", sfx: "pitter-patter loop"}
    - {f: 2740, c: TW, mouth: scream, limbs: "arms windmill"}
- id: B05c
  frames: [2440, 2830]
  purpose: (Tusko's track under B05a-b.) Dizzy Tusko staggers round to the beam at last.
  gag: he finally has the spot to himself for about four seconds
  camera: "seen in the f2590-2650 cutaway and in WIDE from f2700"
  music: "woozy tuba; f2646 celesta sparkle"
  keys:
    - {f: 2440, c: TU, p: [0.95,0,0], face: 3899, pose: lie, eye: "dizzy_spiral", head: [0,0,0], note: "head circles (30 f period, +-12deg) to f2560"}
    - {f: 2560, c: TU, eye: "normal, unfocused", cycle: "waddle x2 (40 f each, wobbly: roll +-8)"}
    - {f: 2600, c: TU, p: [0.95,-0.50,0], face: 3780}
    - {f: 2640, c: TU, p: [0.70,-0.97,0], face: 3726, note: "= facing 126, toward S; this root is T'"}
    - {f: 2646, c: TU, eye: S, pop: "1.5@3/10/8", lids: 1, mouth: smile}
    - {f: 2700, c: TU, limbs: "right paddle pats the warm ice at the beam edge x2 (f2700, f2716)", mouth: smile}
    - {f: 2760, c: TU, head: [-10,0,0], ss: 106, note: "stretches chin toward the beam"}
    - {f: 2800, c: TU, ss: 112, note: "head centre reaches (0.41,-0.57), chin in the light", lids: 0.4, contact: "chin on ice"}
    - {f: 2820, c: TU, lids: 0, mouth: smile, sfx: "contented hum"}
- id: B05d
  frames: [2740, 2940]
  purpose: The ball carries Twitch straight past the spot.
  gag: he wins the race to the beam and cannot get off; Tusko sucks in his belly to let it pass
  camera: WIDE (from f2800), locked
  music: "full-orchestra chase; rumble peak f2895; tuba 'gulp' f2864"
  path: "ball centre straight from (-4.6,0.40) at f2740 to (2.8,-0.08) at f2990, linear, 0.0297 m/f. x = -4.6 + 0.0296*(f-2740); y = 0.40 - 0.0649*(x+4.6)."
  keys:
    - {f: 2800, c: TW, eye: S, mouth: grin, pop: "1.4@3/8/8"}
    - {f: 2840, c: TW, limbs: "leans toward the beam, one paw reaching down", ss: 110}
    - {f: 2880, c: TW, note: "tries to hop off; feet keep back-pedalling", mouth: grit}
    - {f: 2895, c: TW, note: "directly over S", ss: 125, eye: S, brow: 25, limbs: "both paws reach down"}
    - {f: 2906, c: TW, head: [0,150,0], eye: S, mouth: frown, note: "looks back at the beam receding"}
    - {f: 2912, c: TW, eye: TU.eyes, note: "passes Tusko at eye level: a helpless shrug"}
    - {f: 2830, c: TU, note: "ice trembles (camera shake 2 px from here, growing)", sfx: "rumble"}
    - {f: 2838, c: TU, lids: 0.5, note: "one eye opens"}
    - {f: 2846, c: TU, head: [5,60,0], eye: ball}
    - {f: 2850, c: TU, pop: "2.0@3/10/6", lids: 1, mouth: scream}
    - {f: 2856, c: TU, ss: 82, head: [0,0,0], note: "anticipation; head withdrawn from the beam"}
    - {f: 2864, c: TU, ss: 130, note: "smear up f2864-2867", sfx: "gulp"}
    - {f: 2870, c: TU, pose: rear-thin, bp: 80, face: 126, ss: 140, note: "cheek_puff 1, holding breath; column south... north face at y = -0.69", contact: "tail base on ice at T' - 0.41 along facing"}
    - {f: 2883, c: TU, note: "ball's leading surface arrives; whiskers and rear flippers blown east to f2940; minimum gap ball to Tusko 0.14 m"}
    - {f: 2912, c: TU, eye: TW.eyes, head: [10,-40,0]}
    - {f: 2940, c: TU, eye: ball}
- id: B05e
  frames: [2940, 3120]
  purpose: The ball U-turns and comes back at Tusko.
  gag: it is not finished with either of them
  camera: {lens: 35, pos: [0,-10,1.3], tgt: "eases from (0,0.5,0.45) to (1.2,-0.5,0.5) over f2940-3000", move: "pan right, hold"}
  music: "chase modulates up; timpani pulse from f3040; f3100 brass crescendo"
  path: "f2990-3172 clockwise arc, centre K = (2.8,-1.48), r 1.4; heading h = -1.286*(f-2990) deg; centre = (2.8 - 1.4 sin h, -1.48 + 1.4 cos h). Checkpoints: f3025 (3.79,-0.49); f3060 (4.20,-1.48); f3095 (3.79,-2.47); f3130 (2.80,-2.88); f3164 (1.83,-2.49); f3172 (1.67,-2.30)."
  keys:
    - {f: 2944, c: TU, pose: lie, bp: 0, ss: 85, note: "exhales and drops", sfx: "pfff + flump"}
    - {f: 2960, c: TU, ss: 100, face: 3600, eye: ball, note: "pivots on belly to face 0, tracking the ball (keeps turning to follow it)"}
    - {f: 3000, c: TU, eye: S, brow: 10, note: "glances at the empty beam, then back at the ball"}
    - {f: 3012, c: TU, eye: ball}
    - {f: 3040, c: TU, brow: -28, mouth: grit, note: "decides; neck crack left-right (f3046, f3056)", sfx: "crick, crick"}
    - {f: 3090, c: TU, face: 3546, note: "= 306, facing up the ball's line"}
    - {f: 3100, c: TU, ss: 108, note: "big inhale: cheek_puff 0.6, chest swells, to f3120"}
    - {f: 3000, c: TW, mouth: "tongue_out", lids: 0.6, note: "exhausted back-pedal"}
    - {f: 3060, c: TW, eye: TU, pop: "1.6@3/8/8"}
    - {f: 3100, c: TW, limbs: "both arms wave 'move!'", mouth: scream}

# ---------------- B06 BELLY BOUNCE ----------------
- id: B06a
  frames: [3120, 3165]
  purpose: The Belly Bounce shatters the snowball.
  gag: Tusko's kung-fu move; the shockwave does the work
  camera: {lens: 35, pos: [-1.2,-2.2,0.35], tgt: [1.4,-1.7,0.7], move: "locked, low hero angle; ball grows in from the right"}
  music: "f3128 timpani roll; f3150 gong shimmer (hang); f3163 bass-drum + orchestra hit"
  keys:
    - {f: 3128, c: TU, p: [0.70,-0.97,0], face: 3546, ss: 100}
    - {f: 3138, c: TU, ss: 85, limbs: "palms planted", loa: "coiled"}
    - {f: 3144, c: TU, bp: 45, ss: 115}
    - {f: 3150, c: TU, pose: rear, bp: 80, ss: 125, limbs: "flippers spread high and wide", brow: -30, mouth: "open (kiai)", eye: ball, contact: "tail base on ice only", sfx: "gong"}
    - {f: 3158, c: TU, bp: 84, note: "hang ends"}
    - {f: 3160, c: TU, bp: 40, note: "smear_x 1 f3160-3163"}
    - {f: 3163, c: TU, pose: flop, bp: 0, ss: 55, lids: 0, contact: "whole belly and both paddles flat on ice; nose reaches 0.85 from root", sfx: "rubbery BOING-thud"}
    - {f: 3164, el: flash, note: "1 full white frame. Under it: ball (centre (1.83,-2.49), r 0.55) swapped for 14 pre-cut chunks; shock ring (flat torus on the ice, centre T', radius 0 to 3 m over 14 f, fading)"}
    - {f: 3158, c: TW, eye: TU, pop: "2.2@2/6/4", mouth: scream}
    - {f: 3164, c: TW, ref: c, p: [1.83,-2.49,1.22], ss: 130, pose: "starfish", note: "feet leave the ball on the flash"}
- id: B06b
  frames: [3165, 3300]
  purpose: Everything pops into the air; Twitch lands on the spot again.
  gag: Tusko's own move delivers the prize to the enemy
  camera: {lens: 35, pos: [0,-10,1.6], tgt: [0.6,-0.4,0.9], move: "cut on flash +1; tilt down to WIDE target by f3240"}
  music: "f3165 cymbal swell; slide-whistle up-then-down f3165-3226; harp pluck f3226; chunk plops xylophone f3200-3262"
  chunks: "14 chunks (r 0.08-0.16, lumpy, #F4FBFF), keyed ballistic arcs from the ball centre, apex 1.2-2.6 m, landing f3200-3260 inside the annulus 0.6-2.2 m around (1.83,-2.49), never within 0.5 m of TU root, TW, or S. Each lands with ss 70 and settles. All shrink to 0 over f3300-3420 (melt-poof). Exception: 'hat' chunk (r 0.12, concave underside matching head_top) flies to Tusko's head."
  keys:
    - {f: 3174, c: TU, ss: 55, note: "impact hold, belly jiggle"}
    - {f: 3180, c: TU, p: [0.70,-0.97,0.25], ss: 112, lids: 1, eye: TW}
    - {f: 3190, c: TU, p: [0.70,-0.97,0], ss: 80, sfx: "flump"}
    - {f: 3198, c: TU, ss: 105, head: [60,0,0], eye: TW, note: "watches Twitch pass straight overhead (f3201)"}
    - {f: 3206, c: TU, ss: 100, pose: lie}
    - {f: 3226, c: TU, head: [10,170,0], eye: TW, brow: 15, note: "head follows him to the spot; then body pivots to face 126 by f3250"}
    - {f: 3262, c: TU, ss: 90, note: "hat chunk lands on head_top (attached from here)", contact: "hat chunk underside on head top", sfx: "plop"}
    - {f: 3268, c: TU, ss: 100, eye: "up at hat", brow: 20}
    - {f: 3178, c: TW, p: [1.42,-1.93,1.75]}
    - {f: 3192, c: TW, p: [1.00,-1.36,2.10], note: "apex; slow tumble"}
    - {f: 3201, c: TW, p: [0.74,-1.00,2.00], eye: S, pop: "1.4@3/6/6", note: "over Tusko; clears his top by more than 1 m"}
    - {f: 3208, c: TW, pose: nap-back, mouth: smug, lids: 0.4}
    - {f: 3226, c: TW, p: [0,0,0.06], ss: 60, contact: "back on ice at S", sfx: "pomf"}
    - {f: 3234, c: TW, p: [0,0,0.19], ss: 106}
    - {f: 3244, c: TW, p: [0,0,0.095], ss: 100, lids: 0, face: 270, limbs: "legs crossed, toe-wiggle"}
- id: B06c
  frames: [3300, 3450]
  purpose: Tusko takes in the result.
  gag: slow burn under a snow hat
  camera: {lens: 50, pos: [0.35,-5.0,0.7], tgt: [0.35,-0.45,0.35], move: locked}
  music: "muted-trumpet 'wah'; clarinet; raspberry f3420"
  keys:
    - {f: 3310, c: TU, head: [5,0,0], eye: TW}
    - {f: 3330, c: TU, pop: "1.6@3/8/8", note: "double-take"}
    - {f: 3344, c: TU, brow: -25, mouth: frown, lids: 0.6}
    - {f: 3372, c: TU, note: "head shake f3372-3390 (6 f cycle, +-25 yaw)"}
    - {f: 3384, el: hat, note: "hat chunk released: arcs off screen-right, lands f3404, poofs", sfx: "fwip"}
    - {f: 3400, c: TU, eye: TW, lids: 0.5}
    - {f: 3410, c: TW, lids: 0.5, eye: TU, note: "camera-side eye"}
    - {f: 3420, c: TW, mouth: "tongue_out", note: "raspberry to f3440", sfx: "pbbbt"}
    - {f: 3442, c: TW, mouth: smug, lids: 0}
- id: B06d
  frames: [3450, 3720]
  purpose: The challenge; they square up.
  gag: formal kung-fu courtesies, badly done
  camera: "WIDE f3450-3600, slow push to DUELW by f3700"
  music: "f3496 tuba + thud; xylophone clicks f3560, f3580, f3596; f3640 wood-block (bow); f3690 'bonk'"
  keys:
    - {f: 3460, c: TU, limbs: "right paddle rises high (to f3490)", brow: -30}
    - {f: 3496, c: TU, limbs: "right paddle SLAPS ice", ss: 95, contact: "paddle underside on ice", sfx: "slap-thud"}
    - {f: 3498, c: TW, lids: 1, pop: "1.8@2/6/6", note: "popped by the mini-shock"}
    - {f: 3504, c: TW, p: [0,0,0.21], ref: c}
    - {f: 3510, c: TW, pose: stand, p: [0,0,0], face: 0, ss: 80, brow: 15}
    - {f: 3520, c: TW, ss: 100, brow: -25, mouth: grit, eye: TU}
    - {f: 3530, c: TW, limbs: "brushes off shoulders (to f3552)"}
    - {f: 3560, c: TW, head: [0,0,30], sfx: "click"}
    - {f: 3580, c: TW, head: [0,0,-30], sfx: "click"}
    - {f: 3596, c: TW, head: [0,0,0], limbs: "cracks knuckles", sfx: "crackle"}
    - {f: 3620, c: TW, limbs: "fist-in-palm salute"}
    - {f: 3640, c: TW, head: [-35,0,0], ss: 90, note: "bow", sfx: "wood-block"}
    - {f: 3660, c: TW, head: [0,0,0], ss: 100}
    - {f: 3520, c: TU, cycle: "waddle", note: "circles round to the duel mark"}
    - {f: 3540, c: TU, p: [0.85,-0.75,0], face: 3750}
    - {f: 3600, c: TU, p: [1.10,-0.35,0], face: 3765}
    - {f: 3660, c: TU, p: [1.32,0,0], face: 3780, note: "= 180; over-slides by 7 cm", sfx: "squeak"}
    - {f: 3680, c: TU, p: [1.25,0,0], limbs: "one paddle back-stroke"}
    - {f: 3690, c: TU, head: [-30,0,0], ss: 92, note: "copies the bow: chin bonks ice", contact: "chin on ice", sfx: "bonk"}
    - {f: 3706, c: TU, head: [5,0,0], ss: 100, brow: -20}

# ---------------- B07 STAND-OFF ----------------
- id: B07a
  frames: [3720, 3900]
  purpose: The wind stops. Twitch performs the Puff-Up.
  gag: three inhales to double size and a crane stance
  camera: DUEL, locked
  music: "f3720 all music and wind cut; inhale whoosh + rising xylophone note f3776, f3826, f3876; rubber stretch creak"
  keys:
    - {f: 3720, c: TW, p: [0,0,0], face: 0, pose: stand, eye: TU.eyes, lids: 0.5, brow: -25, mouth: closed}
    - {f: 3770, c: TW, ss: 92, note: "anticipation"}
    - {f: 3776, c: TW, mouth: open, note: "inhale 1"}
    - {f: 3790, c: TW, puff: 1.35, mouth: closed, note: "cheek_puff 1"}
    - {f: 3826, c: TW, mouth: open}
    - {f: 3840, c: TW, puff: 1.7, mouth: closed}
    - {f: 3876, c: TW, mouth: open}
    - {f: 3888, c: TW, puff: 2.1}
    - {f: 3892, c: TW, puff: 2.0, mouth: closed, sfx: "squeak"}
    - {f: 3900, c: TW, pose: kungfu, limbs: "left leg raised, right arm high, left arm low palm out", contact: "right sole on ice"}
    - {f: 3720, c: TU, p: [1.25,0,0], face: 3780, pose: lie, eye: TW, lids: 0.6, brow: -10}
    - {f: 3800, c: TU, note: "blink"}
    - {f: 3860, c: TU, head: [5,0,15], brow: 5, note: "unimpressed head tilt"}
- id: B07b
  frames: [3900, 3990]
  purpose: Twitch's eyes.
  gag: the namesake twitch
  camera: {lens: 85, pos: [0.9,-1.6,0.42], tgt: [0.05,0,0.40], move: "slow 4% push"}
  music: "low taiko heartbeat (60 f period)"
  keys:
    - {f: 3900, c: TW, lids: 0.4, brow: -30, eye: TU.eyes}
    - {f: 3940, c: TW, note: "left brow twitches (4 f)"}
    - {f: 3960, c: TW, note: "ear_twitch (right ear, 4 f)", sfx: "tiny pizz"}
- id: B07c
  frames: [3990, 4080]
  purpose: Tusko's eyes.
  gag: sleepy menace
  camera: {lens: 85, pos: [0.2,-1.9,0.5], tgt: [0.80,0,0.42], move: "slow 4% push"}
  music: "taiko heartbeat, + low tuba drone"
  keys:
    - {f: 3990, c: TU, lids: 0.5, brow: -15, eye: TW.eyes}
    - {f: 4030, c: TU, lids: 0.35, brow: -28}
    - {f: 4056, c: TU, note: "hero whisker twitches (4 f)"}
- id: B07d
  frames: [4080, 4200]
  purpose: Tusko slowly raises one flipper. Drum hit.
  gag: the slowest guard in kung-fu history
  camera: "DUEL; at f4192 snap punch-in to lens 60 over 3 f"
  music: "taiko roll crescendo f4090-4190; f4192 single taiko + gong hit; silence to f4200"
  keys:
    - {f: 4090, c: TU, pose: sit, bp: 50, limbs: "left paddle props; right paddle starts to rise", note: "sits up over f4080-4090"}
    - {f: 4130, c: TU, limbs: "right paddle at shoulder height"}
    - {f: 4170, c: TU, limbs: "right paddle high, edge-on (guard)", brow: -30, mouth: grit}
    - {f: 4192, c: TU, pop: "1.3@2/4/4", sfx: "DRUM HIT"}
    - {f: 4192, c: TW, pop: "1.3@2/4/4"}

# ---------------- B08 SHOWDOWN ----------------
- id: B08a
  frames: [4200, 4470]
  purpose: Kicks bounce off blubber.
  gag: three escalating kicks; the belly returns each with interest; Tusko is bored
  camera: DUELW, locked (side-on; the gap between bodies always visible)
  music: "taiko groove + pizzicato; boing (flexatone) f4240, f4346, f4448; tom-toms on the bicycle kicks"
  keys:
    - {f: 4200, c: TW, p: [0,0,0], puff: 2.0, ss: 85, mouth: "open (kiai)"}
    - {f: 4212, c: TW, ss: 130, note: "smear f4212-4215"}
    - {f: 4215, c: TW, ref: c, p: [0.15,0,0.36], pose: kick, ss: 100}
    - {f: 4228, c: TW, p: [0.72,0,0.40], contact: "lead sole meets belly at (0.95,0,0.40)", sfx: "pwomp"}
    - {f: 4232, c: TW, p: [0.82,0,0.40], ss: 80, note: "follows the dent; belly_dent 1.0"}
    - {f: 4240, c: TW, note: "impact hold ends", sfx: "BOING"}
    - {f: 4244, c: TW, p: [0.55,0,0.50], ss: 125, note: "belly_dent 0, belly_bulge 1 for 4 f"}
    - {f: 4262, c: TW, pose: stand, p: [-0.50,0,0], ss: 85, sfx: "skid"}
    - {f: 4274, c: TW, p: [-0.70,0,0], ss: 100, brow: -30}
    - {f: 4250, c: TU, note: "blink; belly jiggle f4244-4270", eye: TW, lids: 0.5, brow: 0, limbs: "right paddle lowers"}
    - {f: 4282, c: TW, ss: 85}
    - {f: 4290, c: TW, cycle: "skate x1", p: [-0.70,0,0]}
    - {f: 4300, c: TW, p: [0.05,0,0], ss: 130}
    - {f: 4310, c: TW, ref: c, p: [0.70,0,0.42], note: "bicycle kicks: alternate soles touch the belly every 5 f, 6 touches (f4310-4335), belly_dent 0.4 pulses", contact: "one sole at a time on the belly surface", sfx: "tom x6"}
    - {f: 4320, c: TU, mouth: yawn, lids: 0.1, limbs: "right paddle pats mouth", note: "to f4345"}
    - {f: 4340, c: TW, p: [0.80,0,0.42], note: "both feet, belly_dent 1.2, hold 6 f"}
    - {f: 4346, c: TW, ss: 130, sfx: "BOING (bigger)"}
    - {f: 4358, c: TW, p: [-0.30,0,0.70], note: "one backward tumble"}
    - {f: 4372, c: TW, pose: stand, p: [-1.20,0,0], ss: 80}
    - {f: 4384, c: TW, p: [-1.50,0,0], ss: 100, mouth: grit, note: "blush 0.6"}
    - {f: 4390, c: TW, limbs: "paws the ice like a bull x3 (f4390, f4394, f4398)", sfx: "scrape x3"}
    - {f: 4400, c: TW, cycle: "skate (16 f stride)", interp: lin}
    - {f: 4420, c: TW, p: [0.05,0,0], ss: 135}
    - {f: 4432, c: TW, ref: c, p: [0.72,0,0.40], pose: "kick (both feet)", contact: "both soles on belly", sfx: "PWOMP"}
    - {f: 4436, c: TW, p: [0.92,0,0.40], ss: 70, note: "belly_dent 2.0 (0.20 m)"}
    - {f: 4448, c: TW, note: "12 f hold with rubber-stretch creak; then release", sfx: "BOOOING"}
    - {f: 4452, c: TW, p: [0.20,0,0.55], ss: 150}
    - {f: 4460, c: TW, p: [-2.60,0,0.60], note: "out of frame left by f4458"}
    - {f: 4448, c: TU, note: "belly_bulge 1 then whole-body wobble: ss 112, 90, 106, 97, 100 over 30 f", eye: "after TW", brow: 10}
- id: B08b
  frames: [4470, 4690]
  purpose: Chops that spin Tusko round.
  gag: Twitch discovers he can whip Tusko like a top
  camera: DUELW, locked
  music: "taiko double-time; wood-block on each chop; rising whirr with spin speed"
  rule: "Chop station P = (0.385,-0.315): 0.92 m from TU root at direction 200. TU pose spin-tuck throughout (sweep radius 0.63). Twitch's body never comes within 0.90 m of TU root while Tusko spins."
  tu_facing_keys: {4510: 3780, 4552: 3440, 4580: 3800, 4602: 4160, 4620: 4520, 4634: 4880, 4690: 6560}
  keys:
    - {f: 4476, c: TW, p: [-2.1,-0.2,0], face: 0, cycle: "skate (16 f)", mouth: "open (yell)", sfx: "kiai"}
    - {f: 4490, c: TU, pose: lie, bp: 0, pop: "1.4@3/6/6", note: "startled out of the sit, drops to belly by f4504; then spin-tuck"}
    - {f: 4500, c: TW, p: [0.10,-0.30,0], ss: 130}
    - {f: 4506, c: TW, p: [0.385,-0.315,0.20], pose: chop, limbs: "right arm raised"}
    - {f: 4510, c: TW, p: [0.385,-0.315,0], limbs: "right hand edge strikes Tusko's left whisker pad", contact: "hand edge on pad surface, 1 f", sfx: "chop (wood-block)"}
    - {f: 4510, c: TU, note: "spins CW 340deg to f4552 (ease-out)", eye: "dizzy from f4530"}
    - {f: 4530, c: TW, limbs: "blows on his hand, smug", mouth: smug}
    - {f: 4548, c: TW, limbs: "left arm cocked (backhand)"}
    - {f: 4552, c: TW, limbs: "backhand chop on the pad as the nose arrives", contact: "hand edge on pad", sfx: "chop"}
    - {f: 4580, c: TW, limbs: "chop", sfx: "chop"}
    - {f: 4602, c: TW, limbs: "chop", sfx: "chop"}
    - {f: 4620, c: TW, limbs: "chop", sfx: "chop"}
    - {f: 4634, c: TW, limbs: "chop", sfx: "chop", note: "from here Tusko turns 30deg/f; show spin_blur_proxy"}
    - {f: 4640, c: TW, limbs: "dusts paws, hands on hips", mouth: grin}
    - {f: 4676, c: TW, eye: "hero whisker flicking past (tip r 0.80)", brow: 10}
- id: B08c
  frames: [4690, 4770]
  purpose: The whisker slingshot (Tail-Whip Turn).
  gag: he grabs the whisker and is flung into orbit, then off screen
  camera: DUELW, locked
  music: "whirr peaks; f4700 'twang' (jaw harp); f4748 ricochet zing; f4752 TWANG-slap"
  rule: "f4700-4748: Twitch orbits TU root CCW at angle a from 200 to 810 (ease-out, 18 to 9 deg/f), radius 0.92 to 1.50 (hero whisker stretch up to 4.2), z 0.30 body centre, body trailing tangentially. TU facing = a + 30."
  keys:
    - {f: 4696, c: TW, ss: 85, limbs: "both paws reach"}
    - {f: 4700, c: TW, attach: "hero whisker tip (child-of ON)", ref: c, ss: 130, mouth: scream, contact: "both paws wrapped round the whisker tip", sfx: "twang"}
    - {f: 4712, c: TW, ss: 150, note: "cheeks flapping, legs streaming"}
    - {f: 4730, c: TW, mouth: grin, note: "starts enjoying it"}
    - {f: 4748, c: TW, attach: OFF, p: [1.25,1.50,0.35], note: "lets go at a = 90: flung due west at 0.236 m/f", sfx: "zing"}
    - {f: 4756, c: TW, p: [-0.64,1.50,0.55], note: "exits frame left by f4758"}
    - {f: 4748, c: TU, face: 6600, note: "= 120"}
    - {f: 4752, c: TU, note: "whisker snaps back onto his nose; whisker wobble to f4780", pop: "1.8@2/6/6", sfx: "TWANG-slap"}
    - {f: 4770, c: TU, face: 6660, pose: lie, note: "= 180, spin stopped by the snap; cross-eyed at own nose", eye: "own nose"}
- id: B08d
  frames: [4770, 4908]
  purpose: The sneeze builds while Twitch returns for the ultimate kick.
  gag: two countdowns converge
  camera: DUELW, locked
  music: "music drops to a single trembling violin; three rising 'ah' notes on tuba (f4790, f4830, f4870); snare roll from f4866"
  keys:
    - {f: 4776, c: TU, note: "nose wrinkles x2 (f4776, f4782)"}
    - {f: 4790, c: TU, head: [15,0,0], lids: 0.3, mouth: open, ss: 104, sfx: "ah"}
    - {f: 4806, c: TU, head: [0,0,0], lids: 0.7, mouth: closed, ss: 100}
    - {f: 4830, c: TU, head: [30,0,0], lids: 0.2, mouth: open, ss: 110, sfx: "aah"}
    - {f: 4850, c: TU, head: [5,0,0], lids: 0.6, ss: 100, limbs: "right paddle rubs nose"}
    - {f: 4870, c: TU, pose: sit, bp: 35, head: [35,0,0], lids: 0.1, mouth: yawn, ss: 112}
    - {f: 4898, c: TU, bp: 50, head: [55,0,0], ss: 125, limbs: "both paddles raised", lids: 0, mouth: scream, sfx: "AAAH"}
    - {f: 4840, c: TW, p: [-2.1,0,0], face: 0, cycle: "skate (14 f)", interp: lin, puff: 2.0, brow: -35, mouth: grit}
    - {f: 4856, c: TW, puff: 2.3, note: "one more inhale on the run", sfx: "whoosh"}
    - {f: 4862, c: TW, p: [-0.40,0,0]}
    - {f: 4866, c: TW, p: [-0.20,0,0], ss: 130}
    - {f: 4880, c: TW, ref: c, p: [0.18,0,0.50], pose: kick, ss: 100, mouth: "open (kiai)"}
    - {f: 4896, c: TW, p: [0.38,0,0.55], note: "hang: drifts 2 cm to f4906; lead sole 0.17 m from Tusko's nose"}
    - {f: 4900, c: TW, pop: "2.5@2/5/2", eye: "TU's mouth"}
    - {f: 4904, c: TW, note: "one tiny blink", mouth: closed}
- id: B08e
  frames: [4908, 5104]
  purpose: BIG LAUGH 2: the sneeze deflates Twitch and he zips about like a balloon.
  gag: balloon flight, then he floats down like a leaf onto the spot
  camera: "DUELW, locked; 2-frame cool flash at f4908"
  music: "f4908 ACHOO + cymbal crash; balloon raspberry (pitch rising) f4910-5040; sputters f5040-5060; slide-whistle leaf-fall f5066-5104; 'pat' f5104"
  keys:
    - {f: 4906, c: TU, note: "smear_x 1 f4906-4908"}
    - {f: 4908, c: TU, pose: lie, bp: 0, head: [-25,0,0], ss: 70, note: "sneeze cone (keyed translucent mesh from the nose, length 0 to 2.2 m in 4 f, gone by f4926)", sfx: "ACHOO"}
    - {f: 4922, c: TU, note: "impact hold ends", ss: 80}
    - {f: 4940, c: TU, ss: 100, lids: 1, note: "sniff; licks nose f4950"}
    - {f: 4960, c: TU, eye: TW, note: "head and body follow the balloon: one CCW turn, facing 6660 to 7020 over f4962-4996"}
    - {f: 5000, c: TU, eye: TW, head: [40,0,0]}
    - {f: 5030, c: TU, head: [60,0,0], note: "watching him sputter overhead"}
    - {f: 5066, c: TU, head: "tracks down with the leaf-fall", brow: 10}
    - {f: 4908, c: TW, ss: 40, note: "2 f pancake against the blast"}
    - {f: 4910, c: TW, pose: balloon, mouth: pucker, ref: c, p: [0.38,0,0.55], puff: 2.3, note: "flies tail-first; balloon_stretch along velocity; path = smooth spline through the keys below"}
    - {f: 4920, c: TW, p: [-1.20,0.20,1.00]}
    - {f: 4932, c: TW, p: [-1.90,-0.40,1.80]}
    - {f: 4944, c: TW, p: [-0.90,-0.80,1.30]}
    - {f: 4956, c: TW, p: [0.40,-0.60,0.90]}
    - {f: 4960, c: TW, puff: 1.8}
    - {f: 4966, c: TW, p: [1.25,-1.00,0.80]}
    - {f: 4974, c: TW, p: [2.25,0,0.90]}
    - {f: 4982, c: TW, p: [1.25,1.00,1.00]}
    - {f: 4990, c: TW, p: [0.25,0.10,1.10]}
    - {f: 5000, c: TW, p: [-0.60,-1.50,1.60]}
    - {f: 5010, c: TW, p: [0.60,-3.60,1.50], puff: 1.4}
    - {f: 5018, c: TW, p: [0.95,-5.00,0.90], note: "whips past the lens, exits frame near right"}
    - {f: 5030, c: TW, p: [0.30,-0.50,2.60], note: "re-enters from top of frame"}
    - {f: 5040, c: TW, p: [-0.50,0.20,2.00], sfx: "pfft"}
    - {f: 5050, c: TW, p: [0.30,-0.10,1.30], puff: 1.1, sfx: "pfft"}
    - {f: 5060, c: TW, p: [-0.20,0,0.80], sfx: "pf"}
    - {f: 5066, c: TW, p: [0.15,0,0.60], puff: 1.0, pose: spent, ss: 30, mouth: closed, lids: 0.3, note: "limp; sways like a leaf"}
    - {f: 5080, c: TW, p: [-0.12,0,0.35]}
    - {f: 5094, c: TW, p: [0.06,0,0.12]}
    - {f: 5104, c: TW, p: [0,0,0.04], contact: "flat on the ice at S", sfx: "pat"}
- id: B08f
  frames: [5104, 5200]
  purpose: Tusko laughs at the flat lemming.
  gag: each laugh-slap flaps the rug
  camera: DUELW, locked
  music: "muted-trumpet laugh; tuba chuckle rhythm; 'pop' f5188"
  keys:
    - {f: 5110, c: TU, head: [-10,0,0], eye: TW, lids: 1}
    - {f: 5120, c: TU, note: "cheek_puff 1 then snort", sfx: "snort"}
    - {f: 5130, c: TU, pose: laugh, bp: 40, mouth: "open grin", lids: 0, cycle: "laugh bounce 12 f, ss 92 to 106, to f5190"}
    - {f: 5150, c: TU, limbs: "left paddle slaps ice", contact: "paddle on ice", sfx: "slap"}
    - {f: 5162, c: TU, limbs: "slap", sfx: "slap"}
    - {f: 5174, c: TU, limbs: "slap", sfx: "slap"}
    - {f: 5152, c: TW, p: [0,0,0.07], note: "each slap flaps him 3 cm up for 4 f (f5152, f5164, f5176)"}
    - {f: 5180, c: TW, ss: 45, note: "peels himself up"}
    - {f: 5186, c: TW, pose: stand, p: [0,0,0], ss: 115, sfx: "pop"}
    - {f: 5192, c: TW, ss: 100, eye: "dizzy_spiral 8 f", brow: 15}
    - {f: 5200, c: TW, eye: TU, brow: -35, mouth: grit, note: "blush 1"}
    - {f: 5196, c: TU, pose: lie, bp: 0, mouth: smile, lids: 0.8}
- id: B08g
  frames: [5200, 5280]
  purpose: The last clash.
  gag: Belly Bounce meets flying stomp; they both hit the ice, not each other
  camera: "DUELW; f5248-5258 slow 5% push during the hang; white flash f5267"
  music: "f5200 taiko gallop; f5248 everything stops (hang, wind chime only); f5266 full hit: bass drum + gong + orchestra"
  keys:
    - {f: 5204, c: TW, limbs: "one stomp", sfx: "tap"}
    - {f: 5206, c: TW, cycle: "skate backward", face: 0}
    - {f: 5222, c: TW, p: [-1.30,0,0]}
    - {f: 5226, c: TW, ss: 80}
    - {f: 5232, c: TW, cycle: "skate (12 f)", interp: lin, ss: 110}
    - {f: 5250, c: TW, p: [-0.25,0,0], ss: 130}
    - {f: 5258, c: TW, ref: c, p: [-0.05,0,0.70], pose: "both feet tucked, arms up", ss: 100, note: "hang (drifts 1 cm)"}
    - {f: 5262, c: TW, p: [0,0,0.55], ss: 120, limbs: "legs drive down"}
    - {f: 5266, c: TW, pose: stand, p: [0,0,0], ss: 50, contact: "both soles on ice at S", sfx: "STOMP"}
    - {f: 5222, c: TU, ss: 85, brow: -30, mouth: grit}
    - {f: 5232, c: TU, bp: 40, ss: 112}
    - {f: 5248, c: TU, pose: rear, bp: 80, ss: 125, limbs: "paddles high", eye: TW.eyes}
    - {f: 5258, c: TU, bp: 84}
    - {f: 5262, c: TU, bp: 40, note: "smear_x 1 f5262-5265"}
    - {f: 5266, c: TU, pose: flop, bp: 0, p: [1.25,0,0], ss: 55, contact: "belly and paddles on ice; nose at x = 0.40, 0.30 m clear of Twitch", sfx: "BOING-thud"}
    - {f: 5267, el: flash, note: "1 white frame. Under it: floe mesh swapped for floe + raft (coincident seams). Double shock ring from S and from TU root."}
    - {f: 5279, c: TU, note: "impact hold ends; eyes open, nose to nose", lids: 1, eye: TW.eyes}
    - {f: 5279, c: TW, lids: 1, eye: TU.eyes, ss: 60}

# ---------------- B09 TWIST ----------------
- id: B09a
  frames: [5280, 5460]
  purpose: The crack runs round the sunbeam and the raft comes loose.
  gag: two heads follow one crack all the way round, in sync
  camera: {lens: 40, pos: [0.25,-6.5,2.0], tgt: [0.25,0,0.2], move: locked}
  music: "silence f5280-5312; 'tik' f5312; crack-run (ratchet + glass harmonica) f5312-5392; 'tink' + low ice groan f5392; water slosh f5400"
  crack: "Line reveals from (0.85,1.04) south along x = 0.85 to (0.85,0), round the front semicircle r 0.85 through (0,-0.85) to (-0.85,0), north to (-0.85,1.04). 4.75 m over f5312-5392, linear. Dark hairline 8 mm wide with a white frost edge."
  raft_keys: {5400: "z -0.04, tilt 2deg east", 5412: "z +0.01, tilt -1", 5424: "z 0, tilt 0", 5460: "centre (0,0.15)"}
  keys:
    - {f: 5285, c: TU, p: [1.25,0,0], ss: 100, note: "rebound slides him back, to (1.75,0) by f5304", sfx: "squeak"}
    - {f: 5304, c: TU, p: [1.75,0,0], pose: lie}
    - {f: 5285, c: TW, ss: 110, note: "bounced back on his bottom to (-1.25,0) by f5304"}
    - {f: 5304, c: TW, p: [-1.25,0,0], pose: seated, face: 0}
    - {f: 5312, c: TU, eye: "crack head", head: [0,-50,0], pop: "1.4@3/8/8"}
    - {f: 5312, c: TW, eye: "crack head", head: [0,40,0], pop: "1.4@3/8/8"}
    - {f: 5352, c: TU, head: [-10,20,0], note: "crack passes the front (0,-0.85); both heads sweep with it"}
    - {f: 5352, c: TW, head: [-10,-20,0]}
    - {f: 5372, c: TW, limbs: "pulls his toes back as it passes 0.4 m in front", pose: stand}
    - {f: 5392, c: TU, head: [0,60,0], sfx: "tink"}
    - {f: 5392, c: TW, head: [0,-60,0]}
    - {f: 5404, c: TU, eye: TW.eyes, brow: 20, note: "they look at each other"}
    - {f: 5404, c: TW, eye: TU.eyes, brow: 20}
    - {f: 5430, c: TU, eye: raft, mouth: scream, pop: "1.8@3/12/8"}
    - {f: 5430, c: TW, eye: raft, mouth: scream, pop: "1.8@3/12/8"}
- id: B09b
  frames: [5460, 5600]
  purpose: Both lunge for it and fail.
  gag: Twitch teeters at the edge; Tusko has to Tusk-Anchor himself again
  camera: same as B09a
  music: "panic strings; f5492 THUNK + tuba blat (callback); f5536 'bump'"
  raft_keys: {5520: "centre (0,0.80)", 5600: "centre (0,2.60)"}
  keys:
    - {f: 5460, c: TW, cycle: scamper, face: 75}
    - {f: 5500, c: TW, p: [-1.05,0.80,0], face: 20, limbs: "leans out, one paw reaching for the raft", ss: 115, contact: "soles on ice 0.20 m from the crack edge"}
    - {f: 5510, c: TW, limbs: "arms windmill (4 f cycle), teetering", pop: "1.8@3/10/6", mouth: scream}
    - {f: 5530, c: TW, ss: 90, note: "tips backward"}
    - {f: 5536, c: TW, pose: seated, p: [-1.12,0.74,0], sfx: "bump"}
    - {f: 5470, c: TU, limbs: "one big paddle stroke", ss: 108, mouth: grit}
    - {f: 5486, c: TU, p: [1.62,0,0], pop: "2.0@2/6/4", eye: "water edge", note: "sliding, cannot stop"}
    - {f: 5489, c: TU, head: [35,0,0]}
    - {f: 5492, c: TU, p: [1.50,0,0], pose: anchor, bp: -30, contact: "tusks 0.06 into ice at (0.94,0), 9 cm from the crack edge", sfx: "THUNK"}
    - {f: 5497, c: TU, bp: -75}
    - {f: 5510, c: TU, bp: -60, note: "wobble settles; chin overhangs the water", eye: raft, brow: 25}
- id: B09c
  frames: [5600, 5760]
  purpose: The sunbeam sails away.
  gag: farewell to a patch of light
  camera: {lens: 40, pos: [0,-3.4,0.7], tgt: [0.9,6.0,0.3], move: "locked; both in rim-lit silhouette, raft and beam drifting toward the sun glitter"}
  music: "sad trombone f5640; wistful solo violin version of the theme"
  raft_keys: {5680: "centre (0.5,5.2)", 5760: "centre (1.6,8.6)", 5880: "centre (3.6,14.0), beam fading into sun glare"}
  keys:
    - {f: 5600, c: TW, pose: seated, face: 80, eye: raft, brow: 30, mouth: frown}
    - {f: 5680, c: TW, limbs: "small sad wave (to f5710)"}
    - {f: 5600, c: TU, eye: raft, brow: 30, mouth: frown}
    - {f: 5700, c: TU, limbs: "tail fan droops", bp: -52, sfx: "sigh"}
- id: B09d
  frames: [5760, 5880]
  purpose: Cold and defeated.
  gag: the fight has gone out of both
  camera: WIDE, locked
  music: "wind returns f5760; violin thins to one held note"
  keys:
    - {f: 5770, c: TU, pose: lie, bp: 0, p: [1.50,0,0], ss: 85, contact: "tusks out", sfx: "sad little tink + flump"}
    - {f: 5780, c: TU, ss: 100}
    - {f: 5790, c: TU, cycle: "shiver to f5840", brow: 20}
    - {f: 5780, c: TW, pose: stand, limbs: "hugs own arms"}
    - {f: 5790, c: TW, cycle: "shiver to f5840"}
    - {f: 5840, c: TU, eye: TW.eyes, head: [0,30,0]}
    - {f: 5840, c: TW, eye: TU.eyes}
    - {f: 5856, c: TU, limbs: "paddles lift in a shrug", note: "then one waddle toward front: (1.20,-0.45) facing 235 by f5880"}
    - {f: 5856, c: TW, limbs: "shrug", note: "then trudges to (-1.10,-0.60) by f5880", lids: 0.5}

# ---------------- B10 BUTTON ----------------
- id: B10a
  frames: [5880, 5960]
  purpose: They slump back to back in the cold.
  gag: 'hmph', turn away, and end up leaning on each other
  camera: BUTTON, locked
  music: "two-note 'hmph' (bassoon, piccolo) f5900; then near-silence, wind"
  keys:
    - {f: 5880, c: TU, p: [1.30,-1.9,0], face: 180, pose: lie, lids: 0.5, brow: 15}
    - {f: 5896, c: TU, p: [0.75,-1.9,0], note: "slides to a stop (nose at x = 0.12)", sfx: "squeak"}
    - {f: 5880, c: TW, p: [-0.90,-1.9,0], face: 0, pose: stand, limbs: "arms hanging", lids: 0.5}
    - {f: 5896, c: TW, p: [-0.10,-1.9,0], note: "gap to Tusko's nose 0.12 m"}
    - {f: 5900, c: TU, head: [15,0,0], lids: 0, mouth: frown, sfx: "hmph"}
    - {f: 5900, c: TW, head: [15,0,0], lids: 0, mouth: frown, limbs: "arms folded"}
    - {f: 5904, c: TU, note: "pivots on belly 180deg CW to face 0 by f5922", pose: loaf}
    - {f: 5904, c: TW, face: 180, note: "turns away by f5912"}
    - {f: 5912, c: TW, note: "backs up without looking, f5912-5926"}
    - {f: 5926, c: TW, p: [0.30,-1.9,0], pose: seated, ss: 92, contact: "his back tangent to Tusko's rump (2-3 mm gap), from here to the end", sfx: "soft bump"}
    - {f: 5930, c: TW, lids: 0.5, eye: "back toward TU", note: "realises what he is leaning on; too tired to care"}
    - {f: 5930, c: TU, lids: 0.5, eye: "back toward TW"}
    - {f: 5940, c: TU, note: "one shiver (8 f); sigh", sfx: "sigh"}
    - {f: 5944, c: TW, note: "one shiver; sigh"}
    - {f: 5952, c: TU, lids: 0, head: [-8,0,0], cycle: breath}
    - {f: 5956, c: TW, lids: 0, head: [-15,0,0], cycle: "breath (offset 20 f)", sfx: "tiny snores, alternating"}
- id: B10b
  frames: [5960, 6120]
  purpose: The sun shifts onto them.
  gag: the warm spot finds them, with room for one
  camera: BUTTON, slow 3% push
  music: "celesta lullaby version of the theme; warm strings swell f5970-6040"
  beam2: "second sunbeam (r 0.6) fades in at (3.0,-1.9) at f5970 and slides to centre (0.45,-1.9) by f6040"
  keys:
    - {f: 6040, c: TU, mouth: smile, ss: 103}
    - {f: 6046, c: TW, mouth: smile}
    - {f: 6070, c: TU, note: "snuggles back 1 cm; Twitch moves with him (contact held)"}
- id: B10c
  frames: [6120, 6360]
  purpose: BIG LAUGH 3: each opens one eye and starts shoving. Iris out.
  gag: the war resumes in slow motion, back to back
  camera: "BUTTON, locked; iris out f6296-6346, pause, close f6356"
  music: "lullaby continues, a wrong note at f6126 and f6150; pizzicato plucks on each shove, accelerating; f6340 'wah-wah-waaah'; f6356 final pizz"
  keys:
    - {f: 6126, c: TU, lids: "right (camera-side) eye 1, left 0", eye: "pupil slides to rear corner (toward TW)"}
    - {f: 6150, c: TW, lids: "left (camera-side) eye 1, right 0", eye: "pupil slides to rear corner (toward TU)"}
    - {f: 6170, c: TU, lids: 0, note: "both snap shut, pretending", mouth: smile}
    - {f: 6170, c: TW, lids: 0, mouth: smile}
    - {f: 6184, c: TU, p: [0.72,-1.9,0], note: "shove 1: scoots rump back 3 cm", sfx: "pluck"}
    - {f: 6186, c: TW, p: [0.27,-1.9,0], ss: 94}
    - {f: 6200, c: TW, p: [0.28,-1.9,0], limbs: "heels dig, feet slip and run in place (scamper 12 f)", note: "shoves back: Tusko moves 1 cm", sfx: "pluck + squeak"}
    - {f: 6202, c: TU, p: [0.73,-1.9,0]}
    - {f: 6216, c: TU, p: [0.68,-1.9,0], lids: "right eye 1", brow: -20, sfx: "pluck"}
    - {f: 6218, c: TW, p: [0.23,-1.9,0], ss: 90, lids: "left eye 1", brow: -25}
    - {f: 6230, c: TW, p: [0.26,-1.9,0], mouth: grit}
    - {f: 6232, c: TU, p: [0.71,-1.9,0], mouth: grit}
    - {f: 6240, c: TU, note: "f6240-6346: alternating shoves, 10 f cycle, +-2.5 cm about x = 0.70; Twitch mirrors at x = 0.25, always in contact; both eyes open, glaring backward; Twitch's feet scamper; Tusko's paddles scrabble", cycle: "shove"}
    - {f: 6296, el: iris, note: "circular iris starts closing, centred on the contact point"}
    - {f: 6346, el: iris, note: "holds at 6% of frame height on Twitch's furious eye and Tusko's rump"}
    - {f: 6350, c: TW, eye: CAM, note: "one look at camera"}
    - {f: 6356, el: iris, note: "closed; black to f6360"}

# ---------------- B11 END CARD ----------------
- id: B11
  frames: [6360, 6660]
  purpose: End card: series name, then Subscribe for more (no Glow Films here).
  gag: none
  camera: "2D card"
  music: "theme tag (pizzicato + tuba + piccolo), last note f6600, ring-out to f6660"
  keys:
    - {f: 6360, el: bg, note: "fade up from black to a soft blurred plate of the pink sky and turquoise ice (no characters), by f6380"}
    - {f: 6380, el: title, note: "'Tusko and Twitch' handwritten stroke reveal, centred, to f6490 (cinnamon #B5673A for 'Tusko', butterscotch #F2B45A for 'Twitch', white outline)"}
    - {f: 6480, el: bg, note: "background fades toward warm cream #FFF4E6 by f6560"}
    - {f: 6550, el: text, note: "'Subscribe for more' fades in below the title by f6580 (dark teal #1F6F78)"}
    - {f: 6660, el: end, note: "last frame"}
```

---

# D) CONTACT AND CLIPPING LIST

**Global rules (every frame):**
- No mesh of one character or prop may intersect another, except tusks into ice.
- Minimum gap at any listed contact is 2 mm. At a listed gag gap, the stated distance.
- Belly or soles sit at z = 0 unless the key says airborne or attached.
- No foot or belly sliding unless the key says slide, skate or spin.
- All solids are opaque.
- The build's per-frame intersection check must cover every range below, plus contact sheets 8 frames either side.

| # | Frames | Contact | Rule that keeps it clean |
|---|---|---|---|
| 1 | 240-6360 | Tusko belly, Twitch soles on ice | Root z = 0; squash pivots at root so the base never sinks. Palms on ice only in listed cycle frames. |
| 2 | 540-570 | Tusko cheek on own paddle | Tangent; paddle is posed first, head rests on it. |
| 3 | 840-918, 1279-2010, 3226-3498 | Twitch lying at S | Lowest body surface at z = 0 (body centre z 0.095); landing squash pivots at the ice. |
| 4 | 900-926 | Tusko chin on ice (brake) | Chin tangent at z = 0; tusk tips kept at or above 5 mm by head pitch -15. |
| 5 | 926-1233 | Nose carry: Twitch on `nose_seat` | Child-of constraint ON at 926, OFF at 1233. Bottom tangent to head, legs straddle the nose bridge above the pads, arms wrap outside the eyes; nothing crosses the eyeballs. |
| 6 | 1094-1212 | Twitch paws on hero whisker | Paws close round the whisker capsule; the whisker stretches by bone scale, never through the pad or the paw. |
| 7 | 1233-1796, 5492-5770 | Tusks in ice | The only allowed penetration: 0.06 m max, hidden by the crack-star collar decal and chip ring. Pivot is the tusk point; chin stays 1 cm or more above the ice. |
| 8 | 1350-1500, 1590-1726 | Tusko palms on ice while pulling | Palms flat at z = 0; slip at 1696 is a slide, not a sink. |
| 9 | 2010, 2068 | Flipper slaps Twitch | Paddle leading face tangent to Twitch's side for 1 frame; Twitch squashes away and leaves at 0.15 m/f, faster than the tip. |
| 10 | 2126 | Flipper passes over ducking Twitch | Twitch top 0.117, paddle underside 0.16: 4 cm gap. |
| 11 | 2184, 2242 | Flipper passes under hopping Twitch | Soles at 0.42 or higher, paddle top 0.21. |
| 12 | 2302-2344 | Twitch rides the paddle | Child-of to paddle; soles on its top face. Paddle held level (z 0.16-0.21) until the 2 f flick at 2342. |
| 13 | 1800-2440 | Spin sweep | Tusko's body sweep radius 0.63; Twitch at S is 0.95 from spin centre C. Only the stretched left paddle (tip r 1.02) reaches S. Tusko root at least 1.2 m from S at the f1952 pass. |
| 14 | 2392-2420 | Twitch into snow dusting | Snow is a decal; the puff is a separate keyed mesh in front of him; body stays above z = 0. |
| 15 | 2456-2716 | Paws on snowball | Twitch root = ball centre - (r + 0.11) along heading; palms tangent to the ball. Recompute every frame because r grows. |
| 16 | 2716-2732 | Carried over the ball | Child-of to the ball surface; body flat against it, tangent. |
| 17 | 2732-3164 | Soles on ball top | Root z = 2r exactly; the ball rotates under him (`logrun`). |
| 18 | 2500-3164 | Ball on ice | Centre z = r always; rotation = distance / r; contact point stays inside the floe outline. |
| 19 | 2883-2940 | Ball passes Tusko | No contact. `rear-thin` column north face y = -0.69, ball south edge y = -0.49 or less: gap 0.14 m or more. Tusko's head must be out of the beam by 2876. |
| 20 | 3163-3174 | Belly Bounce | Belly and paddles flat at z = 0; flop pivots at the ice. Ball is 0.4 m or more from his nose when it shatters. |
| 21 | 3164 | Ball to chunks swap | Under the white flash frame; chunks start inside the ball's volume and move outward only. No chunk lands within 0.5 m of Tusko, Twitch or S. |
| 22 | 3192-3210 | Twitch flies over Tusko | Vertical clearance over 1 m (Tusko's top is 0.83 at the rebound peak). |
| 23 | 3262-3384 | Snow hat on Tusko's head | Concave underside fits `head_top`; parented to head; released at 3384. |
| 24 | 3496, 5150, 5162, 5174 | Paddle slaps ice | Paddle underside lands flat at z = 0. |
| 25 | 3690 | Tusko chin bonk | Chin tangent at z = 0, 1 frame. |
| 26 | 4228-4244, 4310-4346, 4432-4448 | Kicks on blubber | Side-on. Twitch's sole stays on the dented belly surface; the dent (shape key) always leads the foot by at least 5 mm. Twitch's body never crosses Tusko's undented silhouette except inside the dent volume. |
| 27 | 4510-4634 | Chops on the whisker pad | Hand edge tangent to the pad for 1 frame per chop. Twitch's body stays 0.90 m or more from Tusko's root (sweep 0.63 plus his 0.19 radius). |
| 28 | 4700-4748 | Whisker slingshot | Paws round the whisker tip, child-of to tip. Orbit radius 0.92-1.50 at z 0.30; the whisker passes over Tusko's tucked flipper (flipper top 0.21). |
| 29 | 4752 | Whisker snap-back | Whisker returns along its own line to rest; the tip touches the nose surface, no pass-through. |
| 30 | 4896-4908 | Kick hang at the sneeze | No contact: sole 0.17 m from the nose. The sneeze cone is non-solid and transparent; it may overlap. |
| 31 | 4910-5104 | Balloon flight | Every waypoint 0.3 m or more from Tusko; 0.6 m or more from the camera near plane at 5018. |
| 32 | 5104-5186 | Flat Twitch on ice | `spent` shape bottom at z = 0; flaps lift straight up. |
| 33 | 5266 | Final clash | Both hit the ice only. Tusko's nose at x = 0.40, Twitch's side at 0.10: gap 0.30 m. |
| 34 | 5267-5880 | Raft and floe seams | Swap under the flash; coincident faces hidden until the crack line reveals. From 5420 the raft moves only +Y inside the x = ±0.85 channel (1-2 mm side gap), then free in the inlet (2.8 m wide). |
| 35 | 5372, 5500-5536 | Twitch at the crack edge | Soles 0.20 m or more from the edge; he teeters by leaning, the root does not cross. |
| 36 | 5896-5900 | Face to face 'hmph' | Gap 0.12 m between nose and Twitch. |
| 37 | 5926-6356 | Back to back | Twitch's back tangent to Tusko's rump at z about 0.12, 2-3 mm gap. Tusko's rear flippers swept to +Y. During shoves both roots are keyed together (same delta x) so the gap never opens or closes; squash sells the push. |
| 38 | 0-6360 | Water | No root in the inlet, outside the outline, or in the raft notch after 5420. Overhang of flipper or nose tips is allowed above the water. |

---

# E) SOUND MAP

**Music cues:**
- 0 warm pad swell
- 100-215 harp gliss down
- 215 chime
- 240 tuba theme
- 300 piccolo and xylophone theme
- 446, 462 celesta sparkle
- 640 pizzicato record-scratch
- 660 whistle sting
- 700 snare roll
- 720 gallop pizzicato
- 730-764 xylophone run
- 900-926 slide-whistle up
- 926 cymbal
- 1034-1060 silence
- 1060 chase gallop
- 1222 held brass
- 1233 tuba blat
- 1296 wah-wah trumpet (LAUGH 1), then lazy clarinet
- 1560-1796 tuba ostinato rising
- 1800 music-box waltz (one bar per 58 f)
- 2344-2400 ritardando
- 2400 sneaky bassoon
- 2444 ding
- 2500-2900 rumble-driven build to full chase
- 3040 timpani pulse
- 3128 timpani roll
- 3150 gong shimmer
- 3163 orchestra hit
- 3165 cymbal swell
- 3300 wah
- 3450-3720 sparse percussion gags
- 3720 total cut (wind stops)
- 3776, 3826, 3876 rising xylophone inhales
- 3900-4080 taiko heartbeat
- 4090-4190 taiko roll
- 4192 DRUM HIT (taiko and gong)
- 4200 taiko groove
- 4470 double-time
- 4690 whirr peak
- 4770 solo trembling violin
- 4866 snare roll
- 4908 crash
- 5104 trumpet laugh (LAUGH 2)
- 5200 taiko gallop
- 5248 stop
- 5266 full hit
- 5280-5312 silence
- 5312-5392 glass harmonica crack-run
- 5460 panic strings
- 5640 sad trombone
- 5600-5880 wistful violin
- 5900 two-note hmph
- 5970 celesta lullaby and string swell
- 6126, 6150 wrong notes
- 6184-6340 accelerating pizzicato
- 6340 wah-wah-waaah (LAUGH 3)
- 6356 final pizz
- 6380 theme tag, last note 6600

**SFX by frame:**
- 215 shimmer
- 254 and every 27 f to 429: squeak-flump (waddle)
- 300-426 skate swish every 12 f
- 430 hockey-stop shhk
- 446 gasp
- 570 sigh
- 730 zip
- 776 ting
- 796, 806, 816 pillow pats
- 730-860 squeak loop (paddling)
- 840-906 snore
- 900-1034 ice-slide squeal
- 926 boink
- 1052 tick
- 1060-1233 slide squeal
- 1094 twang
- 1226 ting
- 1233 THUNK
- 1234-1279 falling whistle
- 1247 tusk wobble
- 1279 pomf
- 1350 strain squeak
- 1376 boing
- 1450-1500 flaps
- 1520 lip-flutter sigh
- 1600 creak
- 1622 snap-boing
- 1696 squeak-splat
- 1740-1790 ice crackle
- 1796 cork pop
- 1806 flump
- 1800-2440 whoosh each turn
- 2010, 2068 slap
- 2126 whoosh
- 2184 flam
- 2242 flam and ting
- 2302 tap
- 2342 hic
- 2344 zing
- 2392 pumf
- 2462, 2472, 2482 pats
- 2500-3164 snowball rumble (volume follows radius)
- 2732-3164 pitter-patter
- 2830 ice rumble
- 2864 gulp
- 2944 pfff-flump
- 3046, 3056 neck cricks
- 3150 gong
- 3163 rubbery BOING-thud
- 3164 burst
- 3190 flump
- 3200-3260 chunk plops (14)
- 3226 pomf
- 3262 plop (hat)
- 3384 fwip
- 3420 raspberry
- 3496 slap-thud
- 3560, 3580 clicks
- 3596 knuckle crackle
- 3640 wood-block
- 3660 squeak
- 3690 bonk
- 3720 wind stops
- 3776, 3826, 3876 inhale whoosh
- 3892 rubber squeak
- 3960 tiny pizz
- 4228 pwomp
- 4240 BOING
- 4262 skid
- 4310-4335 toms x6
- 4346 BOING
- 4390, 4394, 4398 scrapes
- 4432 PWOMP
- 4436-4448 rubber stretch
- 4448 BOOOING
- 4476 kiai
- 4510, 4552, 4580, 4602, 4620, 4634 chops
- 4634-4748 top whirr
- 4700 twang
- 4748 zing
- 4752 TWANG-slap
- 4790 ah
- 4830 aah
- 4856 whoosh
- 4870-4898 AAAH
- 4908 ACHOO
- 4910-5040 balloon raspberry (rising pitch)
- 5040, 5050, 5060 sputters
- 5066-5104 leaf-fall whistle
- 5104 pat
- 5120 snort
- 5150, 5162, 5174 slaps
- 5186 pop
- 5204 tap
- 5266 STOMP and BOING-thud
- 5285 squeak
- 5312 tik
- 5312-5392 crack ratchet
- 5392 tink and ice groan
- 5400 slosh
- 5492 THUNK
- 5536 bump
- 5700 sigh
- 5760 wind returns
- 5770 tink-flump
- 5896 squeak
- 5900 hmph
- 5926 soft bump
- 5940 sigh
- 5956-6120 alternating tiny snores
- 6184, 6200, 6216 and on: plucks and squeaks with each shove
- 6346 iris 'boop'

**Ambient:** light arctic wind 240-3720 and 5760-6296; none during the stand-off and showdown (3720-5760), where the music and effects carry.

---

## Notes for the main session
- **Timing against the outline:** every segment starts on the outline's second mark (open 0, setup 240, dash 720, anchor 1200, spin 1800, roll 2400, bounce 3120, stand-off 3720, showdown 4200, twist 5280, button 5880, end card 6360, end 6660).
- **Not from simulation, all keyed meshes:** ice flecks, snow puff, shock rings, sneeze cone, the 14 snow chunks, crack line, raft bob.
- **Risk to test first in the animatic:** B04b (revolving door timing at 58 f per turn), B05b (growing ball with Twitch's hand contact recomputed per frame), B08a (belly dent leading the foot) and the 5267 floe swap.
- **Memory:** nothing was used beyond the four files I was pointed to. Worth saving, from this plan: Twitch at 0.26 m and the back-inlet set layout are the episode-1 standards for the series if the owner accepts them.
- Files read: `/mnt/project-files/glow-films-new-series/tusko-and-twitch-episode-1.md`, `/mnt/project-files/glow-films-new-series/plan.md`, `/mnt/project-files/glow-films-new-series/pair-8-walrus-and-lemming.jpg`, `/home/claude/claude-skills/.claude/skills/channel-studio/channels/glow-films.md`.
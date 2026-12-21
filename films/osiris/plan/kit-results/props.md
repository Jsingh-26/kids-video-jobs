# osiris-kit-props

Model: opus. Cost: $4.55. Turns: 47. Error: false (success).

I've built everything in design.md section 5b as a new module, `films/osiris/src/props_eg.py`, plus the contact-sheet script `demo_props_eg.py`. I rendered every sheet, looked at each one, and reworked what was wrong over several rounds.

**What's in the module** (the docstring lists every function, its arguments, variants and anchors):
- **Birds:** the kite (flying, hovering with wings fanned, perched; long tail with no fork) and the swallow, which circles the pillar and goes behind it.
- **Beasts:** the hippo (in the river or standing, and submerging), the half-submerged crocodile, Ammit in the papyrus style, three Nile fish with label anchors, and the scorpion.
- **The chest:** open, closing, closed, sealed with ochre lead, floating on the one blue line, and opened. It also appears upright inside the tree cutaway. The lid can animate shut and the floating chest bobs.
- **Tree and pillar:** bush over the washed-up chest, great trunk with the chest in cutaway, dressed pillar in a hall, pillar wrapped in linen.
- **Boats:** papyrus skiff (paddler anchors), sea-going ship with sail (rocks), Ra's sun boat (prow and spear-target anchors, ink serpent line below), the ferry, and the two "stone" boats, one sinking. The river boats sit in the water by default.
- **Signs and judgement:**
  - The wedjat eye in standard form, in Egyptian blue, which can be lifted away on an arc.
  - Film 2's balance beam mounted on an Egyptian post with a plummet, heart-jar and Maat feather.
  - The djed with an optional "?".
  - The Osiris bed, whose barley shoots grow.
- **Small props:** all eighteen on the list.

Blue is used in only two places: the flood line and the wedjat eye. Nothing false is written; the healing statue's columns are ruled and empty.

**Render cost on one core:** a full contact sheet of 16 props takes at most 0.40 s per frame (0.26 s on average). A single prop takes about 0.07–0.13 s, and rebuilding a moving prop each frame adds under 0.02 s.

The sheets are in `/tmp/kit/props_eg`, not in the repo:
- eight sheets, each final drawing at full size;
- a mid-draw version of each still sheet (0.5, 1.0 and 1.5 s of a 2 s draw);
- a phone test at quarter scale. Everything reads at phone size except that the Osiris bed's crown end is small.

**Weak spots:**
- The perched kite is a little slender, and the flying kite's downstroke frame is plain.
- The two statues are simple at small sizes.
- The crook-and-flail strands, the harpoon's coiled line and the ferry are serviceable but not refined.
- I couldn't check against `plan/shots.py` shot by shot because that file isn't in the repo yet. Anchors follow design.md section 5b.

The next step is to render the chapter shots that use these props with `still.py`, and refine the perched kite or the bed outline if either reads weakly in context. RESULT.md has the short API, these weak spots and the render costs.

Files created (nothing else was edited):
- `films/osiris/src/props_eg.py`
- `films/osiris/src/demo_props_eg.py`
- `RESULT.md`

RUN COMPLETE


---

# RESULT: film 3 (osiris) kit: beasts, birds, boats and props

## What I did
I built everything in design.md section 5b as a new module, `films/osiris/src/props_eg.py`, plus the
contact-sheet script `films/osiris/src/demo_props_eg.py`. I rendered every sheet, looked at each one and
fixed what was wrong over several rounds:
- the kite's wing swung forward during the beat
- the hippo sank the wrong way
- the chest lid rotated into the box
- the foliage looked like spiky stars
- the cow-horn helmet looked Viking (it is now an Egyptian wig-cap with lyre horns and a disc)
- the healing statue's basin floated below the ground
- the Osiris bed did not read as a figure

No other file was edited. Film 2's `beasts.py` is only imported (BFig, put, items, anchor, balance_fig).

## Files
- created `films/osiris/src/props_eg.py` (about 1,900 lines; the docstring lists every function, its
  arguments, variants and anchors)
- created `films/osiris/src/demo_props_eg.py`: `python3 demo_props_eg.py [birds beasts chest tree boats signs props motion]`
  writes sheets 01-08, a `_mid` companion for sheets 01-07 (t = 0.5 / 1.0 / 1.5 of 2 s, then done) and
  `09_phone.jpg` (sheets 01-07 at 1/4 scale) to `$KIT_OUT_DIR` (default `/tmp/kit/props_eg`).
  The JPEGs are not in the repo.

## Public API (short)
Every function is called as `fn(sk, x, y, s=1, f=1, ang=0, t0=None, dur=None, layer=None, ...)`. It inks
into the Sketch and returns its anchors in frame px plus `'end'`. Each function has a `fn_fig()` twin, and
`*_dyn(u, ...)` returns the items for one frame.
- Birds: `kite(pose=fly|hover|perch, flap)`, `kite_dyn` (wing beat, hover breathing, flight path),
  `swallow`, `swallow_circle_dyn` (goes behind the pillar via `behind_layer`)
- Beasts: `hippo(water, sink)` / `hippo_dyn` (submerging), `crocodile(water)`, `ammit` (papyrus skin),
  `fish(kind)`, `fish_row(labels)` (three fish with label anchors), `scorpion`
- The chest: `chest(state=open|closing|closed|sealed|floating|opened, lid, contents)`, `chest_dyn` (lid
  closing), `chest_float_dyn` (bobbing), `flood_line` / `flood_line_dyn` (the ONE blue line)
- Tree and pillar: `tree_pillar(stage=bush|trunk|pillar|wrapped)`
- Boats: `skiff`, `ship(sail)` / `ship_dyn` (rocking), `sun_boat` (anchors `prow`, `spear_tip`; ink
  serpent line), `ferry`, `stone_boat(sink, real)` / `stone_boat_dyn`
- Signs: `wedjat` (accent blue, standard form) / `wedjat_dyn` (lifted away on an arc), `balance_eg` (film 2's
  beam and pans on an Egyptian post with a plummet, heart-jar and plume), `heart_jar`, `maat_feather`,
  `djed(label)`, `osiris_bed(grow)` / `osiris_bed_dyn`
- Small props: `crook_flail`, `white_crown(plumes)`, `diadem`, `cow_helmet`, `gold_ring`, `gold_disc`,
  `harpoon(line)`, `lettuce_bed`, `letter`, `hair_lock`, `bandage_roll`, `lead_ladle(glow, pour)`,
  `headless_statue`, `healing_statue(pour)`, `lotus_pair(grow)`
- Helpers: `place`, `dyn`, `moved`, `merge`, `clip_water`

The accent blue (`sk.red`) is used only by `flood_line` and `wedjat`.

## Render cost (one core)
- A busy full contact sheet (16 props): 0.40 s/frame at most, 0.26 s on average.
- One prop alone: about 0.07-0.13 s to render.
- Building a dynamic fig per frame: 0.002-0.02 s.

## Known weak spots / not finished
- The perched kite is a little slender. The flying kite's downstroke frame (wing hanging below the body)
  reads as plain rather than elegant.
- The Osiris bed is readable but stylised. Its atef crown end is small at phone size.
- The statues (headless flint statue, healing statue) are simple at small scale. The healing statue's figure
  is tiny on its block.
- The crook and flail strands, the harpoon line coils and the plain ferry are serviceable but not refined.
- The sun boat has no water by default (it sails the sky); pass `water=True` to set it in a river.
- Not checked against `plan/shots.py` shot by shot, because that file is not in the repo yet; anchors
  follow design.md section 5b.

## Next step
When the chapter builders call these, render their shots with `still.py`. If a kite pose or the Osiris bed
reads weakly in context, refine `kite_fig('perch')` or `_osiris_outline()` in `props_eg.py`.

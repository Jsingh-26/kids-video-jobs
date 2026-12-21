# osiris-kit-sets

Model: opus. Cost: $4.65. Turns: 65. Error: false (success).

I built all ten sets you asked for (S2–S8, S10, S12, S13) in `films/osiris/src/sets_eg.py`, plus `demo_sets_eg.py` for the contact sheets. They follow film 2's set API exactly. Every set and variant renders, and I looked at all the sheets and fixed what was wrong. I have not yet tested any set with real figures from the cast kit.

**Speed:** finished frames take 0.17–0.35 s each on one core, including the moving parts. The slowest is the palace at night at about 0.34 s, well under the 1 s limit.

**What's in it** (full list of variants and anchors in the module docstring):
- **S2 the two lands:** valley cross-section with black field, river and red desert cliffs. Variants: day, flood, dusk. The flood variant has the one Egyptian-blue band, and a moving version lets the band rise over the field.
- **S3 palace hall:** papyrus columns, reed frieze, starred ceiling, throne dais. Variants: throne, banquet, night, and night_empty for the opening frame with the chest. At night the lamps ink first and the hall inks outward from them.
- **S4 the Nile at night:** ochre moon with its broken reflection. Variants: river, Tanitic mouth, open sea. A `blue_line` helper draws the accent line under the floating chest, for the shots where the design calls for it.
- **S5 Byblos:** shore with the young tree, spring, palace hall with the pillar, night nursery with the hearth.
- **S6 Delta marsh:** thicket, open channel for the skiff, floating island of Chemmis, night.
- **S7 embalming place:** lion bier under a canopy with four lidded jars; day and night.
- **S8 desert:** dunes with a cliff and lone acacia, riverbank with the hippo pool, dunes at night.
- **S10 sky boat backdrop:** star band, celestial water and Apep line; thunder variant.
- **S12 desk:** open book with a blank gap, stela drawing, papyrus roll, lamp, Delphi and Sais insets, and close-ups of book, stela and roll.
- **S13 Sais / Philae:** pylon and sacred lake at night; Philae island temple with doors shut, day and dusk.

The Nile is olive-grey everywhere. The only blue is the S2 flood band and the optional `blue_line` helper. Text on walls and papyri is ruled and empty or plain dashes. Every set accepts `pale=` and `ink_from=`; both were smoke-tested but not checked visually.

**Weak spots:**
- The banquet couches read a little like benches.
- The lion head on the bier is acceptable but not refined.
- The desk lamp is a plain silhouette.
- The Delphi and Sais insets are small and flat; Sais is quite dark.
- The thunder clouds are flat-bottomed blobs.
- The open-sea variant is sparse.

**Next step:** put a god figure at `ground(x)` and at the throne, bier and seat anchors in a real chapter shot, then adjust set sizes to match the cast scale (for example the throne's size).

To regenerate the sheets, run `python3 demo_sets_eg.py` from `films/osiris/src` (`python3 demo_sets_eg.py time` for the timing table). The JPEGs are in `/tmp/kit/sets_eg`, outside the repo. `RESULT.md` has the API summary, weak spots and render cost. I did not edit any existing files.

RUN COMPLETE


---

# RESULT: film 3 (osiris) sets S2-S8, S10, S12, S13

## What I did
I built the Egyptian sets in `films/osiris/src/sets_eg.py` and a contact-sheet script, `films/osiris/src/demo_sets_eg.py`. I did not build S1, S9 or S11. I did not edit any existing file. All JPEGs are in `/tmp/kit/sets_eg`, outside the repo.

The sets follow film 2's API exactly: `set_xxx(sk, variant, t0, pre=False, x0, width, layer, speed, dur, pale)`. Each one uses `sets._Run`, and its layers are layer .. layer+8. Each returns `ground(x)`, `night`, `glows`, `dyn`, `bounds`, `t_end`, `items`, `layers`, `behind_layer` and named points.

## Public API (full details in the module docstring)
- **S2 `set_lands`** (`day` | `flood` | `dusk`): the valley in cross-section. `flood` is the only accent-blue band. `dyn['flood'](u, k)` makes the band rise. Anchors: `field_l`, `field_r`, `river`, `desert_l`, `desert_r`, `plough`, `flood_y`.
- **S3 `set_palace`** (`throne` | `banquet` | `night` | `night_empty`): papyrus columns, kheker frieze, starred ceiling, dais with a block throne, lion-leg couches, tables, lamp stands. In the night variants the lamps ink first. Anchors: `throne`, `couches`, `tables`, `lamps`, `chest`, `floor`. Dyn: `flames`.
- **S4 `set_nile`** (`river` | `mouth` | `sea`): night, with an ochre moon and its reflection. Anchors: `float`, `waterline`, `moon`, `bank`. Dyn: `water`, plus `blue_line(u, x0, x1)` to call under the chest.
- **S5 `set_byblos`** (`shore` | `spring` | `hall` | `nursery`). Options: `pillar=`, `tree=`. Anchors: `tree`, `trunk`, `seat`, `pillar`, `pillar_top`, `hearth`. Dyn: `sea`, `fire`, `blue_line`.
- **S6 `set_marsh`** (`thicket` | `channel` | `island` | `night`). Anchors: `skiff`, `seat`, `kite`, `bank`, `waterline`. Dyn: `reeds`, `water`.
- **S7 `set_embalm`** (`day` | `night`): a lion bier under a canopy, with four lidded jars under it. Anchors: `bier`, `bier_head`, `bier_foot`, `stand_behind`, `mourner_l`, `mourner_r`, `kite`.
- **S8 `set_desert`** (`dunes` | `river` | `dunes_night`): cliff, lone acacia, hippo pool. Anchors: `tree`, `cliff`, `pool`, `hippos`, `waterline`. Dyn: `ripples`.
- **S10 `set_skyboat`** (`stars` | `thunder`): the sky-sign star band, a zigzag celestial water band, and an Apep line (`apep=False` turns it off). Anchors: `boat`, `prow`, `waterline`. Dyn: `twinkle`, `storm`.
- **S12 `set_desk_eg`** (`desk` | `insets` | `delphi` | `sais` | `book` | `stela` | `roll`): the open volume with a blank gap, a stela drawing, a papyrus roll with ruled empty columns, a clay lamp, Delphi/Sais inset frames. Anchors: `book`, `pages`, `gap`, `stela`, `roll`, `lamp`, `bust`, `insets`.
- **S13 `set_sais`** (`sais` | `philae` | `philae_dusk`): pylon with flagstaffs, shut doors and torches, mudbrick wall, sacred lake with steps; the Philae island with pylon, kiosk and quay. Anchors: `lake`, `steps`, `gate`, `doors`, `island`.

Reusable pieces: `papyrus_column`, `cavetto`, `kheker`, `pylon`, `mudbrick`, `palm`, `acacia`, `papyrus`/`papyrus_clump`, `reeds`, `lotus_pad`, `lamp_stand`, `lion_bed`, `block_throne`, `offering_table`, `jar`, `moon`, `egypt_star`, `water_strokes`, `heath_tree`, `cedar`, `byblos_pillar`, `desk_book`/`desk_stela`/`desk_roll`/`desk_lamp`.

Colour rules: the Nile is olive-grey wash and ink strokes everywhere. The accent ink appears only in the S2 flood band (and its dyn) and in the optional `blue_line` dyn. Fire, lamps and the moon are ochre.

## Render cost
Finished frames take 0.17–0.35 s each on one core, dyn included. The slowest is S3 `night` at about 0.34 s.

Run `python3 demo_sets_eg.py` for all sheets, `python3 demo_sets_eg.py S4` for one set, or `python3 demo_sets_eg.py time` for the timing table.

## Known weak spots / not finished
- The banquet couches are simple and read a little like benches. The lion bier's head is acceptable but not refined.
- The S12 lamp is a plain clay-lamp silhouette. The Delphi/Sais insets are small and fairly flat, especially Sais, which is dark.
- The S10 thunder clouds are flat-bottomed blobs. S4 `sea` is sparse.
- I have not tested any set with real figures from the cast kit. The next step is to put a god rig at `ground(x)` and at the `throne`, `bier` and `seat` anchors in a chapter shot, and adjust the sizes (for example the `block_throne` `s=` value) to the cast scale.
- Every `set_*` in this module now accepts `ink_from=` (film 2's wrapper) and `pale=`. Both were smoke-tested but not checked visually.

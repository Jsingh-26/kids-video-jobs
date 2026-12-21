# osiris-kit-cast

Model: opus. Cost: $6.08. Turns: 70. Error: false (success).

I've built the film 3 cast as `films/osiris/src/cast_eg.py`, with `demo_cast_eg.py` beside it to make the contact sheets. I rendered every sheet, looked at each one and fixed what was wrong. The two new files are the only changes; `cast.py` and the other film 2 files are imported, not edited.

**Checks I ran:**
- All 378 figure/pose combinations build without error.
- Film 2's elbow check, run over all 746 arms, found no square elbows.
- The busiest frame (the bench of nine plus five figures, one rebuilt every frame) renders in about 0.34 s on one core. Rebuilding one moving figure per frame takes 0.016 s.
- At 48 px head height, Set, Horus, Anubis, Thoth and Ra are clearly different as flat black silhouettes, and they still read in the quarter-size phone test.

**What's in it:**
- **Main entry points:** `place(sk, who, pose, x, y, s, face, t0, dur, layer, **dressing)` draws one figure and returns its anchors. `place_dyn(u, ...)` does the per-frame moving versions: walking, arguing, paddling, poling, bending, turning, rising and running with the lid.
- **Figures:**
  - F1–F2: living Osiris (with `skin='dark'` for the solid umber-black figure of p48), the mummiform Osiris and his bust.
  - F3: the goddess with all five dressings, plus Isis in mourning, as the old woman and as the girl.
  - F4–F5: the god with six heads; Horus the Child.
  - F6: all the mortals, plus Plutarch and Herodotus as busts.
- **Groups:** the Ennead bench (Ra larger, at the front) with turning, rising and reading variants. Also the 42 judges, the four bearers, the closing ring of conspirators, and Horus leading Ani by the hand.
- **Ground first:** every seated, lying or plinth figure draws its own seat, couch, bier, plinth or papyrus clump before itself, so nothing floats.
- **Colour:** the cast never uses the blue accent ink, and Osiris's dark skin is the umber-black wash.

**Weak spots:**
- The Osiris bust is narrow and looks more like a statuette than the Greek busts.
- The judges are simple black shapes with a feather.
- The papyrus flowers on the child's clump are crude.
- Horus the Child wears a small kilt rather than going bare. That was my call for YouTube; it's easy to remove.
- The baby in Isis's arms is film 1's swaddled infant, so it looks Greek.
- The bearers carry a plain box until another builder provides the real chest; it can be passed in as their load.
- Paddling and poling draw only the figure: draw the skiff or ferry first, 10 layers lower.
- Only the ink-on-paper (Plutarch) style is built here, not the stone wall or painted papyrus versions.

The sheets are in `/tmp/kit/cast_eg` (not in the repo). `RESULT.md` in the repo root has the short API summary and the same notes.

RUN COMPLETE


---

# RESULT: film 3 (Isis and Osiris) cast kit

## What I did
I built the cast from design.md section 5a (F1-F8) as a new module on top of film 2's rig. The module imports `cast.py` and does not edit it. It adds Egyptian dress: kilts with a pleated flap and belt, broad collars, sheath dresses, tripartite and short wigs, the white crown with atef plumes, the red crown and double crown, crook and flail, the was-sceptre and the ankh. I rendered every sheet, looked at each one, and fixed what was wrong: Set's ears, the mummy's width and the crook, the plinth floating under the mummy, the bust clipping, the lion head on the bier, the old woman losing her hood, the ferryman's pole, the bearers hiding each other, and the running legs freezing in the motion cycle.

## Files (both new; no existing file was changed)
- `films/osiris/src/cast_eg.py`: the module. Its docstring lists every public function, pose, dressing and anchor.
- `films/osiris/src/demo_cast_eg.py`: writes the contact sheets to `$KIT_OUT_DIR` or `/tmp/kit/cast_eg`. The JPEGs are not in the repo.

## Public API (short)
- `place(sk, who, pose, x, y, s, face, t0, dur, layer, mode='line'|'grey'|'ink', **dressing)` draws one figure and returns its anchors mapped to the frame, plus `end` and `fig`.
- `place_dyn(u, who, pose, x, y, ...)` gives per-frame items for walk, stride, argue, paddle, pole, bend, turn, rise and run_lid.
- `figure(who, pose, **kw)` returns a Fig.
- `WHO` and `POSES[who]` list the names and poses.
- Figures:
  - `osiris` (F1; `skin='dark'` gives the solid umber-black king of p48)
  - `osiris_dead` and `osiris_bust` (F2)
  - `goddess`, `isis`, `nephthys`, `hathor`, `neith`, `queen_byblos` (F3); Isis also takes `dress=mourning|old|girl`
  - `god(head=set|horus|anubis|thoth|ra|plain)`, plus the shortcuts `set`, `horus`, `anubis`, `thoth`, `ra`, `shu` (F4)
  - `horus_child` (F5)
  - `mortal` roles: man, guest, conspirator, ferryman, bearer, child, king_byblos, ani, ani_wife, maid; plus the busts `plutarch` and `herodotus` (F6)
- Groups:
  - `ennead()` (F7): the shared baseline is drawn first, Ra sits at the head and is larger; options `read=`, `rise=` and per-seat `poses=` (turn)
  - `judges()` (F8): 42 figures, one or more rows, inking left to right
  - `four_bearers()`, `conspirators()` (a ring with `close=`), `lead_pair()` (Horus leading Ani)
- Props drawn under the figures, also callable on their own: `seat_block`, `bier` (a lion bed), `couch_eg`, `papyrus_clump`, `plinth`.

## Checks
- All 378 who/pose combinations build. The rig's elbow log over 746 arms found 0 square elbows.
- Every seated, lying or standing-on figure draws its own seat, plinth, couch, bier or clump first.
- No accent ink is used anywhere in the cast. Osiris's dark skin is OSIRISW.
- The silhouette sheet shows each god's head as a flat ink shape 48 px high. Set, Horus, Anubis, Thoth and Ra are all distinct, and they also read in the 1/4-size phone test.

## Render cost
- Busiest frame (the Ennead plus five figures, one of them rebuilt every frame): **0.34 s/frame** at 1920x1080 on one core.
- Rebuilding one moving figure in `place_dyn`: 0.016 s.
- The contact sheets, which hold up to 22 figures, take 0.2-1.1 s each.

## Weak spots and not done
- `osiris_bust` is narrow: it is a cut-down mummy figure, so it looks more like a statuette than the Greek busts.
- The Ennead judges are simple blob silhouettes: a feather and a head, no other detail.
- The papyrus-clump umbels are crude.
- Horus the Child wears a small linen kilt rather than going bare. This is a deliberate choice for the platform.
- The swaddled infant comes from film 1, so it is Greek in style.
- `four_bearers` draws a plain box as its default chest. Pass `load=callable` to use the beasts builder's chest when it exists.
- Paddling and poling only draw the figure. Draw the skiff or ferry first, 10 layers lower; the paddle and pole run down past the ground line into the water.
- The figures are only for the paper (Plutarch) style. The wall, papyrus and relief versions belong to the stone and papyrus builders.
- Next step: chapter builders call `place` and `place_dyn` from the shot list. When `beasts` has a chest, pass it to `four_bearers(load=...)`.

# Chapter brief (shared by every chapter builder): Lost Worlds film 2, "The Bronze Age Collapse: Who Were the Sea Peoples?"

You write chapter module(s) of a ~26-minute narrated film drawn entirely in Python (ink and watercolour look) for the
owner's portfolio channel (Glow Films, playlist "Lost Worlds: Ancient Civilizations"), for adult US/UK viewers. Every
shot must be well composed, readable on a phone, MOVING (never a static slide), accurate to the narration at that
moment, and beautiful. The channel's yardstick is watch time: pictures that change with the words keep viewers.
You own your chapter(s) end to end.

## Read first (all in this repo, folder films/bronze/)
- plan/script.md: section 3 (script), 5 (5a look, 5b cast, 5c sets, 5d cards/devices, 5e shot list), 6 (opening frame
  and end card), 9 (accuracy). plan/shots.py is the machine-readable shot plan (part -> shots); plan/parts_plain.py the
  words. The plan's shots are a starting point: improve them where a better picture serves the words, but keep its
  intent and its rules (board and exhibits, thread colours, no faces for named real people, Sea Peoples as silhouettes
  with headgear, no bodies or gore, battles wide, the Medinet Habu reliefs redrawn simply, never traced).
- The kit (read every docstring; LOOK at the contact sheets in kit/):
  src/board.py (the case board, pins, suspect cards, thread, cut, verdict loop, exhibit tags A-L, AUDITED stamp, board
  cameras, map overlays, paper_map, file_card/file_shot chapter cards, title_card, quote_card, name_card, end_card,
  suspect objects). IMPORTANT: any shot that shows board pieces, tags, the stamp or colour thread must be a
  board.BoardShot (drop-in for myth.Shot), or its colour layer will not render.
  src/sets_ba.py (Thebes wall: text, cartouches that lift, reliefs, cam_oxcart; Mycenaean citadel/gate/megaron in
  lived/burned/after states; Pylos archive; Ugarit harbour and courtyard; Hattusa gate, carts leaving, empty/burned hall;
  storeroom; Ashkelon plan; Uluburun cutaway and seabed; neutral grounds). src/props_ba.py (ingots, scarab, tablets,
  bronze-forming animation, ox-cart, headgear, sediment core and its marking, tree-ring slice and its marking, plumb line
  and tilting wall, grain sack/jar, juniper beam, arrowheads, the palace machine of gears; ships: merchant, sea, egypt,
  grain, sailing and colliding). src/cast_ba.py (Egyptians live or in relief, Sea Peoples silhouettes, families and
  refugees, scribe, Hittites, porters, rowers, falls; walk cycles; groups). Plus film 1's src/sets.py helpers, cast.py,
  figs*.py, fx.py (fire, smoke, sea), cards.py (captions), myth.py (timing, Shot, drift, env).
- The engine: src/ink2.py (docstring), src/myth.py (docstring). This film's accent ink (sk.red) is VERDIGRIS.
- How a chapter module is written: film 1's films/pompeii/src/ch*.py (read one or two; don't copy pictures or wording).

## Hard rules
- Write ONLY your own module file(s) src/chN.py named in your task. Never edit ink2.py, myth.py, pal.py, board.py,
  sets_ba.py, props_ba.py, cast_ba.py, cards.py, sets.py, cast.py, fx.py or another chapter. If the kit lacks something,
  build it inside your module (helpers prefixed with your module name, e.g. ch3_relief_zoom) and say so in RESULT.md.
- Owner's review lessons (they are why earlier films failed review; apply them before anyone looks): no square
  right-angle elbows ever (a straight hanging arm under a boxy sleeve also reads as one); shots meet on clean cuts at
  sentence ends; draw a seat/ground before the figure on it; a place we return to starts fully drawn (pre=True); no
  translucent ghost figures; figures get their paper fill with their first stroke; small text appears fast and whole
  (a slow wipe reads as a cut-off word); no floating fragments at a shot start; text never overlaps text; never draw what
  the sources don't say; no freezes: every hold longer than ~3 s has camera motion AND something happening; no popping
  (a pose or item toggling on/off between frames): blend; nothing cropped by the frame edge unless on purpose.

## How a chapter module looks
src/chN.py defines `def shots(TM): return [Shot(...), ...]` (see myth.py; MODULES lists ch0, ch1, ch2, ch3, ch3b, ch4,
ch5, ch6, ch7, chend). Shot(start, draw, name='031 the wall', seed=...) or board.BoardShot(...). draw(S) fills S.sk
(Sketch at shot-local time), S.cam (tuple or function u -> (zoom, cx, cy); myth.drift, myth.env, board.push), S.dyn,
S.night. S.dur is the shot length; S.t(film_time) converts film time to shot-local time so actions land on words.
- NEVER hard-code seconds against the voice: use TM.ps(k), TM.pe(k), TM.w(k, 'phrase'), TM.we(k, 'phrase'),
  TM.sent_end(k, n). The real word timings are in src/narration.words.json (all 107 parts).
- Chapters (myth.CHAPTERS, first part -> card): 6 FILE 1, 16 FILE 2, 31 FILE 3, 55 FILE 4, 64 FILE 5, 81 FILE 6,
  92 FILE 7. A chapter's FIRST shot is its card: board.file_shot(TM.card_start(k0), n) (it runs to your next shot); your
  first picture starts at TM.card_end(k0). ch0 (p1-p5) starts at 0.0 with the opening frame of script section 6 and
  ends with the title card (TM.title_start(); board.title_card). ch3b (p44-p54) has no card: its first shot starts at
  TM.ps(44) - 0.25. chend (p104-p107) has no card: first shot at TM.ps(104) - 0.25, and it ends on board.end_card held
  for myth.END_CARD seconds after the last word. Every other shot starts at a sentence or part start
  (TM.w(k, first words) - 0.25 or TM.ps(k) - 0.25). Your last shot runs until the next module's first shot (automatic).
  New picture every 5-9 s; a hold longer than ~9 s needs camera motion AND something happening.
- Things named in the narration appear as they are named. Exhibit letters (plan) on their objects as tags.
- Performance: every frame under ~1.2 s on one core (still.py prints s/frame). Keep dyn light.

## Check your work (required)
cd films/bronze/src; python3 still.py /tmp/x.jpg --shots chN ; python3 still.py /tmp/x.jpg --sweep A B 0.5 for every
stretch with motion; python3 still.py --list. LOOK at every sheet (Read the image) and fix wrong or empty frames,
floating figures, overlaps, text collisions, square elbows, things appearing before/after they are named, weak
compositions, flicker, frames that would not read on a phone. Iterate until every frame is good. Save your final
preview sheets as films/bronze/preview/chN_*.jpg (JPEG q80, under 3 MB in total per chapter).

## RESULT.md (under 350 words)
Shot list (id, start part, what it shows), changes from the plan and why, helpers you added, s/frame of your busiest
frame, and anything another module must know.

# Chapter brief (shared by the chapter builders): Myths in Ink film 3, "Isis and Osiris: The Whole Story of Egypt's Greatest Myth"

You write ONE chapter module of a ~21-minute narrated film drawn entirely in Python (ink and watercolour look, 1920x1080,
25 fps). It goes on the owner's portfolio channel (Glow Films, playlist "Myths in Ink: World Mythology Stories") for adult
US/UK viewers: every shot must be well composed, readable on a phone, moving (never a static slide), accurate to the
narration at that moment, and beautiful. You own your chapter end to end.

Hard rules: never git commit or push; never edit shared modules (ink2.py, myth.py, pal.py, cast.py, beasts.py, sets.py,
cards.py, cards_geo.py, stone.py, cast_eg.py, props_eg.py, sets_eg.py, wall.py, cards_eg.py) or another chapter's
module. If the kit lacks something, build it inside your own module (helpers prefixed with your chapter, e.g.
ch3_pillar_cutaway) and mention it in your report. No paid tools. Preview JPEGs go in /tmp, never in the repo.

## Read first
- `films/osiris/plan/design.md` (sections 1, 4 the look, 6 shot guidance, 9 accuracy), `plan/parts_plain.py` (the
  narration; the voice reads exactly this), `plan/shots.py` (part -> planned shots: a starting point; improve them where a
  better picture serves the words, keep the intent and the look rules).
- Look rules in short: brown-black ink on cream paper, earth washes, umber nights; the ONE accent ink (sk.red, which draws
  EGYPTIAN BLUE in this film) only for the flood water that takes Osiris and brings him back (p22, p26, p29, p33, p78), the
  Eye of Horus (p49-p50, p63, p82) and card rules; Osiris's skin is the umber-black OSIRISW wash, never green; sun, fire
  and gold ochre, never red; Plutarch's telling = ink-and-wash figures on paper (+ thin Greek key strip at the bottom while
  he is the teller); Egyptian sources = the limestone wall in sunk relief (wall.py); the Contendings and Book of the Dead =
  the papyrus skin (wall.py); the film's own voice = the desk (S12) and cards; the SOURCE TAG lower left
  (cards_eg.ink_tag) shows who is speaking and changes only on a cut; the EMPTY REGISTER is never filled; nothing false is
  written in hieroglyphs; violence stated, never shown, no blood (the lid closing is the cut; the beheading is a headless
  flint statue; eyes are blue wedjat signs lifted away).
- Code: `films/osiris/src`. Engine ink2.py (docstring), myth.py (timing and shots; docstring), pal.py; this film's kit:
  cast_eg.py, props_eg.py, sets_eg.py, wall.py, cards_eg.py (read their docstrings; contact sheets: run their
  demo_*.py with KIT_OUT_DIR=/tmp/kit/<name> and LOOK at them); film 2's general helpers in cast.py, beasts.py, sets.py,
  cards.py remain importable (e.g. cards.safe_cam, cards.caption). Film 2's chapter modules are models of how a chapter is
  written: `src/ragnarok_ref/ch1.py`, `ch0.py`, `chend.py` (read one; never copy their pictures or wording).
- Owner's review lessons (apply before anyone reviews): no square right-angle elbows (arms bend naturally); shots meet on
  clean cuts; draw a seat/throne/ground before the figure on it; a place we return to starts fully drawn (pre=True); no
  translucent ghost figures; figures get their paper fill with their first stroke; a straight hanging arm under a boxy
  sleeve reads as a square elbow; small text appears fast and whole (a slow wipe reads as a cut-off word); no floating
  head fragments at a shot start; text never overlaps text (keep the lower-left 420x90 px for the source tag); cuts on
  sentence ends; a figure is never shown twice across a cut by mistake; nothing appears long before or after it is named.

## How a chapter module looks
films/osiris/src/chN.py defines `def shots(TM): return [Shot(...), ...]` (see myth.py; MODULES = ch0..ch7, chend).
- Shot(start, draw, name='021 Isis at the spring', seed=...). `draw(S)` fills S.sk (Sketch at shot-local time), S.cam
  (tuple or function u -> (zoom, cx, cy); myth.drift, myth.env), S.dyn (u -> dynamic items; must be cheap), S.night
  (float or function). S.dur is the shot length; S.t(film_time) converts film time to shot-local time.
- NEVER hard-code seconds relative to the voice: use TM.ps(k), TM.pe(k), TM.w(k, 'phrase'), TM.we(k, 'phrase'),
  TM.sent_end(k, n). If the voiced words are not in yet, times are estimated and become real later, so everything must
  follow TM.
- Chapters (myth.CHAPTERS): I p7, II p18, III p30, IV p44, V p53, VI p69. A chapter's FIRST shot is its card:
  cards_eg.chapter_shot(TM.card_start(k0), None, numeral, title) (it runs to your next shot); your first picture starts at
  TM.card_end(k0). ch0 (p1-p6: cold open and "what this film does") has no card and starts at 0.0 with the opening frame
  of design section 6. ch7 (p79-p82, "What was left out") has no card; its first shot starts at about TM.ps(79) - 0.25.
  chend draws the end card after p82. Every other shot starts at a sentence or part start (TM.w(k, first words) - 0.25
  or TM.ps(k) - 0.25). Your last shot runs until the next module's first shot (automatic). New picture every 6-12 s; a hold
  longer than ~12 s needs camera motion AND something happening.
- Drawing speed: a whole set takes up to ~20 s unless you pass dur=...; use pre=True for places already seen.
  Things named in the narration appear as they are named.
- Performance: every frame under ~1.2 s on one core (still.py prints s/frame). Keep dyn light.

## Check your work (required)
- cd films/osiris/src; python3 still.py /tmp/<you>/shots.jpg --shots chN ; --sweep A B 0.5 for every stretch with motion;
  --list. Look at the sheets yourself (Read the images) and fix: wrong or empty frames, floating figures, overlaps, text
  collisions, square elbows, things appearing before/after they are named, ugly compositions, too-dark night frames,
  flicker, the source tag wrong or missing. Iterate until every frame is good.

## Final report (RESULT.md, under 350 words)
Shot list (id, start part, what it shows), changes from the plan and why, helpers you added, s/frame of your busiest
frame, and anything another module must know.

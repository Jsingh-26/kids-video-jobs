# Kit brief, shared part (Lost Worlds film 2: The Bronze Age Collapse)

Film: a ~25 minute narrated documentary for the Glow Films YouTube channel (playlist "Lost Worlds: Ancient
Civilizations"), drawn entirely in Python in an ink-and-watercolour look, 1920x1080, 24 fps. It is the owner's portfolio
channel: the bar is "excellent", and every frame must read on a phone. Adult US/UK audience.

## The code you work in (this repo, folder films/bronze/)
- films/bronze/src is a copy of film 1's engine (Pompeii): ink2.py (drawing core; read its docstring), myth.py (shots and
  timing), pal.py (palette), cards.py and cards_geo.py (title/quote/map cards; `lw_map('med')` draws the Mediterranean
  and inks itself), sets.py (film 1's sets plus reusable helpers: pen, ln, wash, hatch, wobbly, dashed, sea, wall_block,
  door, column_ion, arch, amphora, jar, cart, tablet_prop, scroll_prop ...), cast.py and figs*.py (figure rigs), fx.py.
  Read docstrings and how film 1 used them. Film 1's chapter modules are in films/pompeii/src/ch*.py (read one to see
  how a Sketch is drawn over time; never import from films/pompeii).
- Film 1's kit contact sheets (the quality bar) were made by films/pompeii/src/demo_*.py (git history of
  films/pompeii/src has them if deleted; `git log --stat -- films/pompeii/src/demo_sets.py`).
- The film plan: films/bronze/plan/story-plan.md (sections 3 and 5 especially). A full script and shot list is being
  written in parallel and is not available to you; build what section 5 and the chapter table in section 3 name.

## Look (binding)
- Film 1's house look: warm brown-black reed-pen ink (#2B1D14) on warm cream laid paper (#F1E6D0), earth washes
  multiplied into the paper (alpha 0.3-0.6), one accent ink. Lines draw on stroke by stroke (things appear as they are
  named); the pen wobbles a little; washes bleed softly.
- This film's accent ink is VERDIGRIS (corroded bronze), about #3E8A78. Film 1's accent was ember orange.
- Thread on the case board: one colour per suspect, thick (8-12 px at 1920 wide) and readable at phone size:
  Suspect One (ships) madder red ~#B0413E, Suspect Two (earth) umber ~#7A5230, Suspect Three (sky) ochre-straw ~#C9A23A,
  Suspect Four (system) verdigris (the accent). Never more than six threads on screen until the verdict.
- People: no invented portrait faces for named real people (backs, profile silhouettes, distance). Sea Peoples are
  silhouettes with their headgear (feathered crowns, horned helmets) only; no skin tones, no "barbarian" caricature.
  Egyptians in a simple redrawn relief style (profile figures), never traced from the Medinet Habu plates.
  No bodies, no blood, no severed hands. Arms bend naturally: NEVER a stiff right-angle elbow (owner's rule).
- Things we return to must be drawable "already there" (pre=True) as well as drawing themselves in.

## Deliver
- Your module(s) with a docstring API at the top (every public function: name, parameters, what it draws, layers used).
- A demo script films/bronze/src/demo_<yours>.py that renders contact sheets (JPEG q85, each under ~400 KB) to
  films/bronze/kit/<yours>_*.jpg, including multi-frame strips for anything that moves. Render them, LOOK at every
  sheet (Read the image), and fix what looks crude, stiff, cluttered, off-model, or unreadable at phone size. Iterate.
  A piece is done when it would not embarrass the owner on his portfolio channel.
- Performance: a busy frame must render in under ~1.2 s on one core.
- RESULT.md: what exists (with the sheet names), what still looks weak, and anything the chapter builders must know.

## Rules
Work only in films/bronze/ and only in the files your task names (other kit modules are being written in parallel by
other runs: do not edit pal.py, ink2.py, myth.py, cards.py, sets.py, cast.py or another run's module; put any colour or
helper you need inside your own module). pip install what you need (numpy, pillow, scipy, shapely are used). No network
except reading public pages and downloading public-domain data (e.g. Natural Earth). No commits or pushes; your changes
come back as a patch.

"""Lost Worlds, film 1 (Pompeii): the palette. The Myths in Ink house look (warm brown-black ink #2B1D14 on warm cream
laid paper #F1E6D0, earth washes, night = an umber wash #4A382B over the same paper) with this series' accent pair:

  EMBER  #D9642B  the ACCENT INK (ink2.RED, sk.red / redfill / red=True draw it). The mountain's fire ONLY: the glow at
                  the column's base, the flames on the slope at night, the cracks in the black cloud, the line of fire on
                  the beach, the clock-strip marker, and the one thin rule on every card. Never lamps, sun, wall paint.
  ASH    #8C8882  everything the mountain puts down: pumice, ash stipple, the surge, the buried plan. White pumice = ASH
                  at 35% (PUMICE_W), grey pumice = ASH at 70% (PUMICE_G), the surge = ash mixed toward umber (SURGE).

Washes are multiplied into the paper: alpha 0.3-0.6 reads as watercolour. Old names (OCHRE ... GOLDH) are kept so the
copied card and figure code still imports. LIGHT holds the light of each part of the film (5a: 'light changes by
chapter'); sets take tod= one of its keys."""
# ---- the house earth washes (kept)
OCHRE = (206, 164, 92)      # lamplight, the eclipse-dull sun, bread crust
GOLDW = (212, 172, 84)
TERRA = (181, 88, 58)       # roof tiles, terracotta jars (NOT the accent: a dull red-brown)
OLIVE = (132, 128, 96)      # olive-grey: hills, trees
SAGE = (150, 150, 118)
UMBERW = (120, 92, 68)      # umber wash: dark cloaks, shadow, door openings
DARK = (82, 66, 56)         # deepest wash: night interiors, the black cloud
STONE = (176, 164, 144)     # tufa, plaster in shade, columns
SEA = (130, 140, 130)       # sea and water: olive-grey, never blue
SKYW = (226, 210, 180)      # a warm sky band
CREAMW = (238, 228, 206)
SKIN = (214, 172, 132)
SKIN2 = (196, 150, 110)
SKIN3 = (176, 132, 96)
LINEN = (222, 206, 178)     # tunics, sailcloth, linen strips
WINE = (140, 72, 64)        # a deep red-brown cloth (NOT the accent)
FIRE = (220, 150, 70)       # (copied code) warm wash under flames
EMBER = (168, 96, 52)       # (copied code) burnt umber-orange wash
IRON = (120, 116, 110)      # iron bands, nails, the strongbox
GOLDH = (200, 160, 70)
GREENW = (88, 128, 100)     # (copied code) unused in this film

# ---- Lost Worlds film 1
EMBER_INK = (217, 100, 43)  # #D9642B: the accent ink itself (ink2.RED); listed here for reference
EMBERW = (217, 120, 64)     # a soft ember WASH under accent lines (the column's base, flames on the slope)
ASH = (140, 136, 130)       # #8C8882
PUMICE_W = (209, 206, 201)  # white pumice: ASH at 35% over white (use as a wash at a ~0.9)
PUMICE_G = (166, 162, 157)  # grey pumice: ASH at 70%
SURGE = (118, 106, 94)      # the surge: ash grey mixed toward umber
NIGHTW = (74, 56, 43)       # #4A382B the night wash (ink2.UMBER)
VINE = (128, 150, 96)       # pale green vineyard wash: CHAPTER 1 ONLY (the green mountain, vine rows)
PLASTER = (232, 218, 192)   # whitewashed plaster (a pale warm wash)
RUST = (168, 92, 64)        # the thin rust wash of painted notices (NOT the accent ink)
BRICK = (176, 120, 88)      # brick and opus reticulatum
WOOD = (150, 112, 76)       # beams, doors, carts, hulls
HULL = (110, 86, 64)        # warship hulls (dark tarred wood)
BRONZE = (184, 134, 76)     # brazier, pans, lamps
DUSK = (214, 168, 104)      # the ochre dusk of chapter 3
DAWNW = (190, 182, 160)     # the first grey light
SMOKE = (100, 92, 84)       # brown smoke as the black thins
LEAFG = (118, 122, 84)      # pine and olive leaves (grey-olive)

# ---- light by part of the film (plan 5a). sets take tod=<key>; each entry:
#   night: ink2 night value (0 day .. 0.95 black); sky: (wash colour, alpha) laid over the sky; ground: wash over the
#   whole picture (colour, alpha) or None; ash_sky: grey coming down from the top (0..1); lamp: lamps lit
LIGHT = {
    'noon':    dict(night=0.0, sky=None, ground=None, ash_sky=0.0, lamp=False),     # clean noon paper (to p28)
    'grey':    dict(night=0.0, sky=(ASH, 0.55), ground=(ASH, 0.12), ash_sky=0.8, lamp=False),   # p29-p35
    'dusk':    dict(night=0.12, sky=(DUSK, 0.5), ground=(DUSK, 0.18), ash_sky=0.35, lamp=False),  # chapter 3
    'lamp':    dict(night=0.72, sky=None, ground=None, ash_sky=0.0, lamp=True),     # chapter 4: lamp night in umber
    'night':   dict(night=0.66, sky=None, ground=None, ash_sky=0.0, lamp=False),
    'black':   dict(night=0.93, sky=None, ground=None, ash_sky=0.0, lamp=False),    # chapter 5/6 black
    'dawn':    dict(night=0.34, sky=(DAWNW, 0.45), ground=(ASH, 0.18), ash_sky=0.5, lamp=False),  # first grey light
    'greyday': dict(night=0.08, sky=(ASH, 0.38), ground=(PUMICE_G, 0.16), ash_sky=0.4, lamp=False),  # yellow-grey day
    'modern':  dict(night=0.0, sky=None, ground=None, ash_sky=0.0, lamp=False),     # chapter 7: clean modern paper
}
